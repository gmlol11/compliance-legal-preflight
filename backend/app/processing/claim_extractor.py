"""Rule-based advertising claim extraction from OCR text.

This is a deterministic, keyword/regex MVP — **not** an LLM. It splits the OCR
text into fragments (lines + sentences), classifies each fragment against
keyword/regex dictionaries, and emits :class:`ClaimData` objects compatible with
the ``DetectedClaim`` model.

A fragment can yield several claims (e.g. "Карта с кэшбэком до 30%" →
financial + discount). Results are de-duplicated by (claim_type, normalized
text). When no fragment matches, an empty list is returned and the caller keeps
its previous (mock) claims.
"""
from __future__ import annotations

import re

from app.processing.mock_extractor import ClaimData

# --- claim types ------------------------------------------------------------
PRICE = "price"
DISCOUNT = "discount"
GUARANTEE = "guarantee"
SUPERIORITY = "superiority"
FINANCIAL = "financial"
MEDICAL = "medical"
PROMO = "promo"
CALL_TO_ACTION = "call_to_action"
FACTUAL = "factual"
OTHER = "other"


def _patterns(*raw: str) -> list[re.Pattern[str]]:
    return [re.compile(p, re.IGNORECASE) for p in raw]


GUARANTEE_CONTEXT_PATTERNS = _patterns(
    r"гарант",  # гарантия / гарантируем / гарантированный
    r"100\s*%\s*результат",
    r"результат",
    r"без\s+риск",
    r"\bточно\b",
)

# Ordered so the "strongest"/most regulated categories come first. Every
# matching category emits a claim, so order only affects emission order.
CATEGORY_RULES: list[tuple[str, list[re.Pattern[str]]]] = [
    (
        MEDICAL,
        _patterns(
            r"\bлеч",  # лечит, лечение, лечу
            r"симптом",
            r"\bврач",
            r"клиническ",  # клинически доказано
            r"противопоказ",  # противопоказания / имеются противопоказания
            r"здоров",
            r"препарат",
            r"лекарств",
            r"\bбад\b",
        ),
    ),
    (
        FINANCIAL,
        _patterns(
            r"кредит",
            r"\bзайм",
            r"ипотек",
            r"рассрочк",
            r"\bвклад",
            r"доходност",
            r"\bставк",
            r"к[эе]шб[эе]к",  # кэшбэк / кешбэк
            r"\bкарт",  # карта / карту / карте
            r"инвестиц",
            r"прибыл",
            r"\b0\s*%",
        ),
    ),
    (GUARANTEE, GUARANTEE_CONTEXT_PATTERNS),
    (
        SUPERIORITY,
        _patterns(
            r"лучш",
            r"№\s*1",
            r"номер\s*1",
            r"самый\s+выгод",
            r"лидер",
            r"\bперв",  # первый / первая
            r"максимальн",
        ),
    ),
    (
        DISCOUNT,
        _patterns(
            r"скидк",
            r"распродаж",
            r"выгод",
            r"-\s*\d+\s*%",
            r"до\s*\d+\s*%",
            r"\d+\s*%\s*(скидк|выгод|к[эе]шб[эе]к|бонус)",
        ),
    ),
    (
        PROMO,
        _patterns(
            r"акци",
            r"промокод",
            r"только\s+сегодня",
            r"до\s+конца",
            r"бесплатн",
        ),
    ),
    (
        PRICE,
        _patterns(
            r"\bцен[аыуе]",
            r"стоимост",
            r"\d+\s*руб",
            r"\d+\s*₽",
            r"рубл",
            r"\bот\s+\d",
        ),
    ),
    (
        CALL_TO_ACTION,
        _patterns(
            r"куп",  # купить / купите
            r"заказ",  # заказать / заказ
            r"оформ",  # оформить / оформите
            r"получ",  # получить / получите
            r"перей",  # перейти / перейдите
            r"переход",
            r"узна",  # узнать / узнайте
            r"забронир",
            r"заявк",  # оставить заявку
            r"подключ",
        ),
    ),
]

_HIGH_RISK = {MEDICAL, FINANCIAL, GUARANTEE, SUPERIORITY}
_MEDIUM_RISK = {DISCOUNT, PRICE, PROMO}
_NUMERIC_EVIDENCE = {DISCOUNT, PRICE}
_PERCENT_OR_PRICE_RE = re.compile(r"\d+\s*%|\d+\s*(руб|₽)", re.IGNORECASE)

_SENTENCE_SPLIT = re.compile(r"[.!?\n]+")
_NUMBER_RE = re.compile(r"\d")
_HAS_SIGNAL_RE = _PERCENT_OR_PRICE_RE
_PERCENT_RE = re.compile(r"\d+\s*%")
_WS_RE = re.compile(r"\s+")


def _fragments(text: str) -> list[str]:
    frags: list[str] = []
    for raw in _SENTENCE_SPLIT.split(text):
        fragment = raw.strip()
        if len(fragment) >= 2:
            frags.append(fragment)
    return frags


def _risk_level(claim_type: str) -> str:
    if claim_type in _HIGH_RISK:
        return "high"
    if claim_type in _MEDIUM_RISK:
        return "medium"
    return "low"


def _requires_evidence(claim_type: str, has_number: bool) -> bool:
    if claim_type in {SUPERIORITY, GUARANTEE, FINANCIAL, MEDICAL}:
        return True
    if claim_type in _NUMERIC_EVIDENCE and has_number:
        return True
    return False


def _has_guarantee_percent_context(fragment: str) -> bool:
    return bool(_PERCENT_RE.search(fragment)) and any(
        pat.search(fragment) for pat in GUARANTEE_CONTEXT_PATTERNS
    )


class RuleBasedClaimExtractor:
    """Extracts advertising claims from OCR text using keyword/regex rules."""

    def extract(self, ocr_text: str | None) -> list[ClaimData]:
        if not ocr_text or not ocr_text.strip():
            return []

        claims: list[ClaimData] = []
        seen: set[tuple[str, str]] = set()

        for fragment in _fragments(ocr_text):
            has_number = bool(_NUMBER_RE.search(fragment))
            matched_types = [
                claim_type
                for claim_type, patterns in CATEGORY_RULES
                if any(pat.search(fragment) for pat in patterns)
            ]

            if _has_guarantee_percent_context(fragment):
                matched_types = [
                    claim_type
                    for claim_type in matched_types
                    if claim_type not in {DISCOUNT, PROMO}
                ]
                if GUARANTEE not in matched_types:
                    matched_types.append(GUARANTEE)

            if not matched_types:
                # Fallback: a fragment with a clear numeric signal but no known
                # category is recorded as a low-confidence "other" claim.
                if _HAS_SIGNAL_RE.search(fragment):
                    self._add(claims, seen, fragment, OTHER, has_number, confidence=0.65)
                continue

            for claim_type in matched_types:
                self._add(claims, seen, fragment, claim_type, has_number, confidence=0.85)

        return claims

    @staticmethod
    def _add(
        claims: list[ClaimData],
        seen: set[tuple[str, str]],
        text: str,
        claim_type: str,
        has_number: bool,
        confidence: float,
    ) -> None:
        key = (claim_type, _WS_RE.sub(" ", text.strip()).lower())
        if key in seen:
            return
        seen.add(key)
        claims.append(
            ClaimData(
                text=text,
                claim_type=claim_type,
                requires_evidence=_requires_evidence(claim_type, has_number),
                evidence_found=False,
                risk_level=_risk_level(claim_type),
                confidence=confidence,
            )
        )
