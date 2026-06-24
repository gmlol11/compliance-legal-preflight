"""Tests that risk score reacts to claim types."""
from app.processing.mock_extractor import ClaimData, ExtractedContentData, ExtractionResult
from app.scoring.risk_scoring import RiskScoringService

scorer = RiskScoringService()


def _extraction(*claims: ClaimData) -> ExtractionResult:
    content = ExtractedContentData(
        ocr_text="text",
        headlines=[],
        cta=[],
        legal_text=None,
        visual_description="",
        detected_objects=[],
        brand_mentions=[],
        readability_json={},
        confidence=0.8,
    )
    return ExtractionResult(content=content, claims=list(claims))


def test_financial_and_medical_raise_score_above_cta():
    cta = scorer.score(
        None, _extraction(ClaimData("Оформить", "call_to_action", False, False, "low")), []
    )
    financial = scorer.score(
        None, _extraction(ClaimData("Кэшбэк", "financial", True, False, "high")), []
    )
    medical = scorer.score(
        None, _extraction(ClaimData("Лечит", "medical", True, False, "high")), []
    )

    assert financial.risk_score > cta.risk_score
    assert medical.risk_score > cta.risk_score
    assert medical.risk_score >= financial.risk_score


def test_score_capped_at_100():
    many = _extraction(
        ClaimData("a", "medical", True, False, "high"),
        ClaimData("b", "financial", True, False, "high"),
        ClaimData("c", "guarantee", True, False, "high"),
        ClaimData("d", "superiority", True, False, "high"),
        ClaimData("e", "discount", True, False, "medium"),
    )
    result = scorer.score(None, many, [])
    assert result.risk_score <= 100
