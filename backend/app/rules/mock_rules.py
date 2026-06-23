"""Mock legal rules engine.

Returns a fixed set of legal check results. A real engine would load versioned
``LegalRule`` records, match them against extracted content/claims, and produce
these results dynamically. The output shape is intentionally stable so the
scoring and report layers don't change when the real engine lands.
"""
from dataclasses import dataclass, field

from app.processing.mock_extractor import ExtractionResult


@dataclass
class LegalCheckData:
    rule_id: str
    status: str
    severity: str
    confidence: float
    message: str
    recommendation: str = ""
    evidence_json: dict = field(default_factory=dict)


class MockRulesEngine:
    """Applies a fixed set of compliance checks to the extracted content."""

    def evaluate(self, creative, extraction: ExtractionResult) -> list[LegalCheckData]:  # noqa: ANN001
        return [
            LegalCheckData(
                rule_id="ad_label_presence",
                status="passed",
                severity="medium",
                confidence=0.9,
                message='Обнаружена пометка "Реклама".',
                recommendation="",
                evidence_json={"matched_text": "Реклама"},
            ),
            LegalCheckData(
                rule_id="legal_text_readability",
                status="potential_issue",
                severity="medium",
                confidence=0.7,
                message="Legal/disclaimer обнаружен, но может быть недостаточно читаемым.",
                recommendation=(
                    "Проверить размер, контрастность и длительность показа legal/disclaimer."
                ),
                evidence_json={"issues": extraction.content.readability_json.get("issues", [])},
            ),
            LegalCheckData(
                rule_id="financial_claim_requires_review",
                status="human_review_required",
                severity="high",
                confidence=0.75,
                message=(
                    "Обнаружено финансовое утверждение, требующее проверки "
                    "условий и подтверждений."
                ),
                recommendation=(
                    "Перед размещением направить материал на ручную юридическую проверку."
                ),
                evidence_json={
                    "claims": [c.text for c in extraction.claims if c.claim_type == "financial"]
                },
            ),
        ]
