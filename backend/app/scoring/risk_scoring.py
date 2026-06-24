"""Risk and confidence scoring.

Risk and confidence are computed separately, as described in the docs:

* risk score   -> potential severity/probability of a compliance problem (0-100)
* confidence   -> how confident the system is in its own analysis (0-100)

This is a transparent, rule-of-thumb scorer over the (currently mocked)
extraction + legal-check inputs. It is deliberately deterministic so the report
is reproducible, and isolated so it can be swapped/extended independently.
"""
from dataclasses import dataclass, field

from app.processing.mock_extractor import ExtractionResult
from app.rules.legal_rules_engine import LegalCheckData

# Risk bands (matches docs/07-risk-scoring.md and README).
_RISK_BANDS = [(20, "low"), (50, "medium"), (75, "high"), (100, "critical")]

# Points contributed by a legal check, by status.
_CHECK_POINTS = {
    "passed": 0,
    "not_applicable": 0,
    "not_enough_information": 5,
    "potential_issue": 10,
    "failed": 15,
    "human_review_required": 20,
}

# Extra points added to a non-passing check based on its severity.
_SEVERITY_BONUS = {"low": 0, "medium": 0, "high": 5, "critical": 10}

# Points contributed by a claim, by claim type. Regulated/financial claims
# weigh more; CTA/factual add nothing.
_CLAIM_TYPE_POINTS = {
    "financial": 25,
    "medical": 30,
    "guarantee": 20,
    "superiority": 20,
    "discount": 10,
    "price": 10,
    "promo": 10,
    "call_to_action": 0,
    "factual": 0,
    "other": 5,
}


@dataclass
class RiskResult:
    risk_score: int
    risk_level: str
    confidence_score: int
    human_review_required: bool
    summary: str
    factors_json: list = field(default_factory=list)


def _level_for_score(score: int) -> str:
    for threshold, level in _RISK_BANDS:
        if score <= threshold:
            return level
    return "critical"


class RiskScoringService:
    def score(
        self,
        creative,  # noqa: ANN001 - ORM object
        extraction: ExtractionResult,
        checks: list[LegalCheckData],
    ) -> RiskResult:
        factors: list[dict] = []
        risk_score = 0

        for check in checks:
            points = _CHECK_POINTS.get(check.status, 10)
            if check.status not in ("passed", "not_applicable"):
                points += _SEVERITY_BONUS.get(check.severity, 0)
            if points:
                risk_score += points
                factors.append(
                    {
                        "type": "legal_check",
                        "rule_id": check.rule_id,
                        "status": check.status,
                        "severity": check.severity,
                        "points": points,
                    }
                )

        for claim in extraction.claims:
            points = _CLAIM_TYPE_POINTS.get(claim.claim_type, 5)
            if claim.requires_evidence and not claim.evidence_found:
                detail = "requires evidence, none found"
            else:
                detail = claim.claim_type
            if points:
                risk_score += points
            factors.append(
                {
                    "type": "claim",
                    "text": claim.text,
                    "claim_type": claim.claim_type,
                    "risk_level": claim.risk_level,
                    "points": points,
                    "detail": detail,
                }
            )

        risk_score = max(0, min(100, risk_score))
        risk_level = _level_for_score(risk_score)

        # Confidence: mean of the check confidences, scaled to 0-100.
        if checks:
            confidence_score = round(sum(c.confidence for c in checks) / len(checks) * 100)
        else:
            confidence_score = round(extraction.content.confidence * 100)

        human_review_required = (
            any(c.status == "human_review_required" for c in checks)
            or risk_level in ("high", "critical")
            or (risk_level == "medium" and confidence_score < 60)
        )

        summary = self._build_summary(
            extraction, checks, risk_level, human_review_required
        )

        return RiskResult(
            risk_score=risk_score,
            risk_level=risk_level,
            confidence_score=confidence_score,
            human_review_required=human_review_required,
            summary=summary,
            factors_json=factors,
        )

    @staticmethod
    def _build_summary(
        extraction: ExtractionResult,
        checks: list[LegalCheckData],
        risk_level: str,
        human_review_required: bool,
    ) -> str:
        parts: list[str] = []
        claim_types = {c.claim_type for c in extraction.claims}

        financial_claims = [
            c.text for c in extraction.claims if c.claim_type == "financial"
        ]
        if financial_claims:
            parts.append(
                "Креатив содержит финансовое предложение и claim: "
                + ", ".join(financial_claims) + "."
            )
        if "medical" in claim_types:
            parts.append("Обнаружено медицинское утверждение.")
        if claim_types & {"superiority", "guarantee"}:
            parts.append(
                "Обнаружены превосходные/гарантийные утверждения, требующие подтверждения."
            )
        if claim_types & {"discount", "promo"}:
            parts.append("Присутствует акция/скидка — нужно раскрыть условия.")

        ad_label_passed = any(
            c.rule_id == "ad_label_presence" and c.status == "passed" for c in checks
        )
        if ad_label_passed:
            parts.append("Пометка рекламы обнаружена.")

        if extraction.content.readability_json.get("legal_present"):
            readability = extraction.content.readability_json.get("legal_readability")
            if readability in ("low", "medium", "unreadable"):
                parts.append(
                    "Legal присутствует, но есть риск недостаточной читаемости."
                )
            else:
                parts.append("Legal присутствует.")

        if human_review_required:
            parts.append("Требуется проверка условий предложения и ручная юридическая проверка.")

        if not parts:
            parts.append(f"Итоговый уровень риска: {risk_level}.")

        return " ".join(parts)
