"""Mock content extraction.

Stands in for the future OCR + vision + LLM extraction pipeline. It returns a
realistic, deterministic payload so the rest of the system (rules, scoring,
report) can be exercised end-to-end without any AI integration.

Replace :class:`MockContentExtractor` with a real implementation later; keep
the return shapes identical so downstream services don't change.
"""
from dataclasses import dataclass, field


@dataclass
class ExtractedContentData:
    ocr_text: str
    headlines: list[str]
    cta: list[str]
    legal_text: str | None
    visual_description: str
    detected_objects: list[str]
    brand_mentions: list[str]
    readability_json: dict
    confidence: float


@dataclass
class ClaimData:
    text: str
    claim_type: str
    requires_evidence: bool
    evidence_found: bool
    risk_level: str
    confidence: float = 0.8


@dataclass
class ExtractionResult:
    content: ExtractedContentData
    claims: list[ClaimData] = field(default_factory=list)


class MockContentExtractor:
    """Produces fixed, realistic extraction output for a financial banner."""

    def extract(self, creative) -> ExtractionResult:  # noqa: ANN001 - ORM object
        content = ExtractedContentData(
            ocr_text=(
                "Карта с кэшбэком до 30%. Оформите сегодня. "
                "Реклама. Подробные условия на сайте."
            ),
            headlines=["Карта с кэшбэком до 30%"],
            cta=["Оформите сегодня"],
            legal_text="Подробные условия на сайте.",
            visual_description=(
                "Рекламный баннер финансового продукта с изображением "
                "банковской карты и CTA."
            ),
            detected_objects=["bank_card", "money", "cta_button"],
            brand_mentions=[],
            readability_json={
                "legal_present": True,
                "legal_readability": "medium",
                "issues": ["small_text"],
            },
            confidence=0.82,
        )

        claims = [
            ClaimData(
                text="Кэшбэк до 30%",
                claim_type="financial",
                requires_evidence=True,
                evidence_found=False,
                risk_level="medium",
                confidence=0.8,
            ),
            ClaimData(
                text="Оформите сегодня",
                claim_type="call_to_action",
                requires_evidence=False,
                evidence_found=False,
                risk_level="low",
                confidence=0.9,
            ),
        ]

        return ExtractionResult(content=content, claims=claims)
