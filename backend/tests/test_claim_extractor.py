"""Tests for the rule-based claim extractor."""
from app.processing.claim_extractor import RuleBasedClaimExtractor

extractor = RuleBasedClaimExtractor()


def _types(text: str) -> set[str]:
    return {c.claim_type for c in extractor.extract(text)}


def test_extracts_cta():
    assert "call_to_action" in _types("Оформите карту сегодня")


def test_extracts_financial():
    assert "financial" in _types("Кэшбэк до 30% по карте")


def test_extracts_discount():
    assert "discount" in _types("Скидка 50% только сегодня")


def test_extracts_guarantee():
    assert "guarantee" in _types("Гарантируем результат")


def test_extracts_superiority():
    assert "superiority" in _types("Лучший сервис для бизнеса")


def test_extracts_medical():
    assert "medical" in _types("Имеются противопоказания")


def test_acceptance_combo_text():
    types = _types("Карта с кэшбэком до 30%. Оформите сегодня")
    assert "financial" in types
    assert "discount" in types
    assert "call_to_action" in types


def test_guarantee_100_percent_not_discount():
    assert _types("Гарантия 100%") == {"guarantee"}
    assert _types("Гарантируем 100% результат") == {"guarantee"}


def test_discount_100_percent_still_discount():
    types = _types("Скидка 100%")
    assert "discount" in types
    assert "guarantee" not in types


def test_cashback_percent_still_financial_and_discount():
    types = _types("Кэшбэк до 30%")
    assert "financial" in types
    assert "discount" in types
    assert "guarantee" not in types


def test_100_percent_natural_not_discount():
    types = _types("100% натуральный состав")
    assert "other" in types
    assert "discount" not in types
    assert "guarantee" not in types


def test_no_duplicate_claims():
    claims = extractor.extract("Скидка 50%. Скидка 50%. Скидка 50%.")
    keys = [(c.claim_type, c.text.lower()) for c in claims]
    assert len(keys) == len(set(keys))


def test_empty_text_returns_no_claims():
    assert extractor.extract("") == []
    assert extractor.extract(None) == []
    assert extractor.extract("   \n  ") == []


def test_requires_evidence_rules():
    guarantee = next(
        c for c in extractor.extract("Гарантируем результат") if c.claim_type == "guarantee"
    )
    assert guarantee.requires_evidence is True
    assert guarantee.evidence_found is False
    assert guarantee.risk_level == "high"

    cta = next(
        c for c in extractor.extract("Оформить") if c.claim_type == "call_to_action"
    )
    assert cta.requires_evidence is False
    assert cta.risk_level == "low"


def test_discount_with_number_requires_evidence():
    discount = next(
        c for c in extractor.extract("Скидка 50%") if c.claim_type == "discount"
    )
    assert discount.requires_evidence is True


def test_match_confidence_is_high():
    claims = extractor.extract("Лучший банк №1")
    assert claims
    assert all(c.confidence == 0.85 for c in claims)
