"""Mock legal rules engine (claim-aware).

Produces legal check results from the extracted content + detected claims. The
base checks (ad label, legal readability) always run; claim-specific checks are
added when the corresponding claim types are present. The output shape is stable
so scoring and report layers don't change when a real rules engine lands.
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
    """Applies compliance checks driven by the extracted content and claims."""

    def evaluate(self, creative, extraction: ExtractionResult) -> list[LegalCheckData]:  # noqa: ANN001
        content = extraction.content
        claims = extraction.claims
        claim_types = {c.claim_type for c in claims}
        checks: list[LegalCheckData] = []

        # --- base checks --------------------------------------------------
        has_ad_label = "реклама" in (content.ocr_text or "").lower()
        checks.append(
            LegalCheckData(
                rule_id="ad_label_presence",
                status="passed" if has_ad_label else "potential_issue",
                severity="medium",
                confidence=0.9,
                message=(
                    'Обнаружена пометка "Реклама".'
                    if has_ad_label
                    else 'Пометка "Реклама" не обнаружена в тексте.'
                ),
                recommendation=(
                    "" if has_ad_label else "Добавить обязательную пометку «Реклама»."
                ),
                evidence_json={"found": has_ad_label},
            )
        )

        legal_present = bool(content.legal_text) or bool(
            content.readability_json.get("legal_present")
        )
        if legal_present:
            checks.append(
                LegalCheckData(
                    rule_id="legal_text_readability",
                    status="potential_issue",
                    severity="medium",
                    confidence=0.7,
                    message="Legal/disclaimer обнаружен, но может быть недостаточно читаемым.",
                    recommendation=(
                        "Проверить размер, контрастность и длительность показа legal/disclaimer."
                    ),
                    evidence_json={"issues": content.readability_json.get("issues", [])},
                )
            )
        else:
            checks.append(
                LegalCheckData(
                    rule_id="legal_text_readability",
                    status="not_enough_information",
                    severity="medium",
                    confidence=0.6,
                    message="Legal/disclaimer не обнаружен в тексте.",
                    recommendation="Убедиться, что обязательный disclaimer присутствует и читаем.",
                    evidence_json={},
                )
            )

        # --- claim-driven checks -----------------------------------------
        if "financial" in claim_types:
            checks.append(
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
                    evidence_json={"claims": self._texts(claims, "financial")},
                )
            )

        if "medical" in claim_types:
            checks.append(
                LegalCheckData(
                    rule_id="medical_claim_requires_review",
                    status="human_review_required",
                    severity="high",
                    confidence=0.75,
                    message=(
                        "Обнаружено медицинское утверждение; требуется проверка "
                        "обязательных предупреждений и противопоказаний."
                    ),
                    recommendation=(
                        "Направить на юридическую проверку; убедиться в наличии "
                        "предупреждения о противопоказаниях."
                    ),
                    evidence_json={"claims": self._texts(claims, "medical")},
                )
            )

        if claim_types & {"superiority", "guarantee"}:
            checks.append(
                LegalCheckData(
                    rule_id="claim_requires_evidence",
                    status="potential_issue",
                    severity="high",
                    confidence=0.7,
                    message=(
                        "Обнаружены превосходные/гарантийные утверждения, "
                        "требующие документального подтверждения."
                    ),
                    recommendation=(
                        "Подготовить доказательства (исследования, сравнения, "
                        "источники) для заявленных преимуществ/гарантий."
                    ),
                    evidence_json={
                        "claims": self._texts(claims, "superiority")
                        + self._texts(claims, "guarantee")
                    },
                )
            )

        if claim_types & {"discount", "promo"}:
            checks.append(
                LegalCheckData(
                    rule_id="promo_conditions_check",
                    status="potential_issue",
                    severity="medium",
                    confidence=0.7,
                    message=(
                        "Обнаружены акции/скидки; необходимо раскрыть условия "
                        "и срок действия предложения."
                    ),
                    recommendation=(
                        "Указать полные условия акции/скидки, сроки и ограничения."
                    ),
                    evidence_json={
                        "claims": self._texts(claims, "discount")
                        + self._texts(claims, "promo")
                    },
                )
            )

        return checks

    @staticmethod
    def _texts(claims, claim_type: str) -> list[str]:  # noqa: ANN001
        return [c.text for c in claims if c.claim_type == claim_type]
