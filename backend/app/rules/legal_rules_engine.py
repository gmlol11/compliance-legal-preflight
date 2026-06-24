"""Structured legal rules engine (v1).

Applies the declarative rules from :mod:`app.rules.seed_rules` against the
creative context, extracted content and detected claims, producing
``LegalCheckResult``-like objects (:class:`LegalCheckData`).

Behaviour is driven by the rule data:

* claim-triggered rules fire when one of their ``trigger.claim_types`` is
  present (``human_review_required`` if the rule's ``human_review_default`` is
  set, otherwise ``potential_issue``);
* presence rules (ad label, advertiser info, erid, legal text) check for their
  keywords / fields in the OCR + legal text;
* readability uses ``ExtractedContent.readability_json``;
* channel scoping (e.g. erid only for internet/social) comes from each rule's
  ``channels``.

Always returns at least the base checks (ad label, advertiser info, legal
text), so the analysis flow never ends up with an empty rule set.
"""
from dataclasses import dataclass, field

from app.rules.seed_rules import SEED_RULES

_INTERNET_CHANNELS = {"internet", "social"}

# Per-rule confidence in the engine's own determination.
_CONFIDENCE = {
    "ad_label_presence": 0.9,
    "advertiser_info_presence": 0.8,
    "erid_presence_for_internet": 0.85,
    "legal_text_presence": 0.85,
    "legal_text_readability": 0.7,
    "superiority_claim_requires_evidence": 0.75,
    "guarantee_claim_requires_evidence": 0.75,
    "promo_conditions_presence": 0.7,
    "financial_claim_requires_review": 0.75,
    "medical_claim_requires_review": 0.75,
}


@dataclass
class LegalCheckData:
    rule_id: str
    status: str
    severity: str
    confidence: float
    message: str
    recommendation: str = ""
    evidence_json: dict = field(default_factory=dict)
    title: str = ""


@dataclass
class _Ctx:
    channel: str
    claim_types: set[str]
    claims: list
    content: object
    text: str


def _content_text(content) -> str:  # noqa: ANN001
    parts = [getattr(content, "ocr_text", "") or "", getattr(content, "legal_text", "") or ""]
    return " ".join(parts).lower()


class LegalRulesEngine:
    """Rule engine driven by a seed pack (defaults to :data:`SEED_RULES`)."""

    def __init__(self, rules: list[dict] | None = None) -> None:
        self.rules = rules if rules is not None else SEED_RULES

    def evaluate(self, creative, content, claims) -> list[LegalCheckData]:  # noqa: ANN001
        channel = (getattr(creative, "channel", None) or "any").lower()
        ctx = _Ctx(
            channel=channel,
            claim_types={getattr(c, "claim_type", None) for c in claims},
            claims=list(claims),
            content=content,
            text=_content_text(content),
        )

        results: list[LegalCheckData] = []
        for rule in self.rules:
            if not self._applies(rule, channel):
                continue
            result = self._evaluate_rule(rule, ctx)
            if result is not None:
                results.append(result)
        return results

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _applies(rule: dict, channel: str) -> bool:
        channels = rule.get("channels", ["any"])
        return "any" in channels or channel in channels

    def _result(
        self,
        rule: dict,
        status: str,
        *,
        evidence: dict | None = None,
        message: str | None = None,
    ) -> LegalCheckData:
        passed = status in ("passed", "not_applicable")
        if message is None:
            message = (
                f"{rule['title']}: требование выполнено."
                if status == "passed"
                else rule["message_template"]
            )
        return LegalCheckData(
            rule_id=rule["rule_id"],
            title=rule.get("title", ""),
            status=status,
            severity=rule["severity"],
            confidence=_CONFIDENCE.get(rule["rule_id"], 0.8),
            message=message,
            recommendation="" if passed else rule.get("recommendation_template", ""),
            evidence_json=evidence or {},
        )

    @staticmethod
    def _keyword_found(text: str, keywords: list[str]) -> str | None:
        for kw in keywords:
            if kw.lower() in text:
                return kw
        return None

    # ----------------------------------------------------------------- dispatch
    def _evaluate_rule(self, rule: dict, ctx: _Ctx) -> LegalCheckData | None:
        # Claim-triggered rules are fully data-driven.
        trigger_claim_types = set(rule["trigger"].get("claim_types") or [])
        if trigger_claim_types:
            return self._eval_claim_trigger(rule, ctx, trigger_claim_types)

        handler = {
            "ad_label_presence": self._eval_ad_label,
            "advertiser_info_presence": self._eval_advertiser_info,
            "erid_presence_for_internet": self._eval_erid,
            "legal_text_presence": self._eval_legal_presence,
            "legal_text_readability": self._eval_readability,
        }.get(rule["rule_id"])
        return handler(rule, ctx) if handler else None

    def _eval_claim_trigger(
        self, rule: dict, ctx: _Ctx, trigger_types: set[str]
    ) -> LegalCheckData | None:
        matched = ctx.claim_types & trigger_types
        if not matched:
            return None
        status = "human_review_required" if rule["human_review_default"] else "potential_issue"
        texts = [c.text for c in ctx.claims if getattr(c, "claim_type", None) in trigger_types]
        return self._result(rule, status, evidence={"claim_types": sorted(matched), "claims": texts})

    def _eval_ad_label(self, rule: dict, ctx: _Ctx) -> LegalCheckData:
        found = self._keyword_found(ctx.text, rule["trigger"]["keywords"])
        if found:
            return self._result(rule, "passed", evidence={"matched": found})
        # Missing ad label is a hard fail for internet/social, otherwise a flag.
        status = "failed" if ctx.channel in _INTERNET_CHANNELS else "potential_issue"
        return self._result(rule, status, evidence={"matched": None})

    def _eval_advertiser_info(self, rule: dict, ctx: _Ctx) -> LegalCheckData:
        found = self._keyword_found(ctx.text, rule["trigger"]["keywords"])
        if found:
            return self._result(rule, "passed", evidence={"matched": found})
        return self._result(rule, "potential_issue", evidence={"matched": None})

    def _eval_erid(self, rule: dict, ctx: _Ctx) -> LegalCheckData:
        # Reached only for internet/social channels (see _applies).
        found = self._keyword_found(ctx.text, rule["trigger"]["keywords"])
        if found:
            return self._result(rule, "passed", evidence={"matched": found})
        return self._result(rule, "failed", evidence={"matched": None})

    def _eval_legal_presence(self, rule: dict, ctx: _Ctx) -> LegalCheckData:
        if getattr(ctx.content, "legal_text", None):
            return self._result(rule, "passed", evidence={"legal_text_present": True})
        return self._result(rule, "potential_issue", evidence={"legal_text_present": False})

    def _eval_readability(self, rule: dict, ctx: _Ctx) -> LegalCheckData | None:
        readability_json = getattr(ctx.content, "readability_json", {}) or {}
        legal_present = bool(getattr(ctx.content, "legal_text", None)) or bool(
            readability_json.get("legal_present")
        )
        if not legal_present:
            # legal_text_presence already covers the "missing" case.
            return None
        readability = readability_json.get("legal_readability")
        if readability == "high":
            return self._result(rule, "passed", evidence={"legal_readability": readability})
        if readability in ("low", "medium", "unreadable"):
            return self._result(
                rule, "potential_issue", evidence={"legal_readability": readability}
            )
        # Unknown readability (e.g. from raw OCR) — not enough information.
        return self._result(
            rule,
            "not_enough_information",
            evidence={"legal_readability": readability or "unknown"},
            message="Legal/disclaimer обнаружен, но его читаемость не удалось оценить.",
        )
