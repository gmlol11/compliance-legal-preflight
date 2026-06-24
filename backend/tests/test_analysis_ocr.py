"""Tests for OCR integration + fallback in MockAnalysisService."""
from app.processing.mock_extractor import ExtractedContentData
from app.services.analysis_service import MockAnalysisService


class _FakeExtractor:
    """Stand-in for RealImageContentExtractor with controllable behavior."""

    def __init__(self, result=None, exc=None):
        self.result = result
        self.exc = exc
        self.calls = 0

    def extract(self, _path):
        self.calls += 1
        if self.exc is not None:
            raise self.exc
        return self.result


def _ocr_result() -> ExtractedContentData:
    return ExtractedContentData(
        ocr_text="РЕАЛЬНЫЙ OCR ТЕКСТ\nОформить сейчас\nРеклама",
        headlines=["РЕАЛЬНЫЙ OCR ТЕКСТ"],
        cta=["Оформить сейчас"],
        legal_text="Реклама",
        visual_description="",
        detected_objects=[],
        brand_mentions=[],
        readability_json={"source": "ocr"},
        confidence=0.6,
    )


def test_ocr_disabled_uses_mock(db, creative_with_file):
    fake = _FakeExtractor(result=_ocr_result())
    svc = MockAnalysisService(use_real_ocr=False, real_extractor=fake)

    job = svc.run(db, creative_with_file.id)
    content = svc.get_extracted_for_job(db, job.id)

    assert "кэшбэк" in content.ocr_text.lower()  # mock text
    assert fake.calls == 0  # real extractor never invoked when disabled


def test_ocr_enabled_overrides_text_fields(db, creative_with_file):
    fake = _FakeExtractor(result=_ocr_result())
    svc = MockAnalysisService(use_real_ocr=True, real_extractor=fake)

    job = svc.run(db, creative_with_file.id)
    content = svc.get_extracted_for_job(db, job.id)

    assert content.ocr_text.startswith("РЕАЛЬНЫЙ OCR ТЕКСТ")
    assert content.headlines == ["РЕАЛЬНЫЙ OCR ТЕКСТ"]
    assert content.cta == ["Оформить сейчас"]
    assert content.legal_text == "Реклама"
    # Non-text fields still come from the mock (OCR can't infer them).
    assert content.detected_objects  # mock objects preserved


def test_ocr_failure_falls_back_to_mock(db, creative_with_file):
    fake = _FakeExtractor(exc=RuntimeError("boom"))
    svc = MockAnalysisService(use_real_ocr=True, real_extractor=fake)

    job = svc.run(db, creative_with_file.id)
    content = svc.get_extracted_for_job(db, job.id)

    assert job.status == "completed"  # analysis did not crash
    assert "кэшбэк" in content.ocr_text.lower()  # mock fallback


def test_ocr_empty_result_falls_back_to_mock(db, creative_with_file):
    fake = _FakeExtractor(result=None)
    svc = MockAnalysisService(use_real_ocr=True, real_extractor=fake)

    job = svc.run(db, creative_with_file.id)
    content = svc.get_extracted_for_job(db, job.id)

    assert "кэшбэк" in content.ocr_text.lower()


def test_default_flow_produces_rule_based_claims(db, creative_with_file):
    """Even without real OCR, claims are extracted from the mock ocr_text."""
    svc = MockAnalysisService(use_real_ocr=False)

    job = svc.run(db, creative_with_file.id)
    claims = svc.get_claims(db, job.id)
    types = {c.claim_type for c in claims}

    assert "financial" in types
    assert "call_to_action" in types


def test_claims_fall_back_to_mock_when_no_rule_match(db, creative_with_file):
    """OCR text without any claim keywords keeps the previous (mock) claims."""
    fake = _FakeExtractor(
        result=ExtractedContentData(
            ocr_text="Просто нейтральное описание изображения без ключевых слов",
            headlines=[],
            cta=[],
            legal_text=None,
            visual_description="",
            detected_objects=[],
            brand_mentions=[],
            readability_json={},
            confidence=0.6,
        )
    )
    svc = MockAnalysisService(use_real_ocr=True, real_extractor=fake)

    job = svc.run(db, creative_with_file.id)
    claims = svc.get_claims(db, job.id)
    texts = {c.text for c in claims}

    # The mock claims survive because rule extraction found nothing.
    assert "Кэшбэк до 30%" in texts


def test_higher_risk_for_financial_text_than_neutral(db):
    """End-to-end: a financial/medical creative scores higher than a neutral one."""
    from app.schemas.creative import CreativeCreate
    from app.services.creative_service import CreativeService
    from app.services.file_service import FileService

    def _make(ocr_text: str):
        creative = CreativeService().create(db, CreativeCreate(title="c"))
        FileService().save_upload(db, creative.id, "f.png", "image/png", b"bytes")
        fake = _FakeExtractor(
            result=ExtractedContentData(
                ocr_text=ocr_text,
                headlines=[],
                cta=[],
                legal_text=None,
                visual_description="",
                detected_objects=[],
                brand_mentions=[],
                readability_json={},
                confidence=0.7,
            )
        )
        svc = MockAnalysisService(use_real_ocr=True, real_extractor=fake)
        job = svc.run(db, creative.id)
        return svc.get_risk(db, job.id)

    neutral = _make("Оформите заявку онлайн")
    risky = _make("Лечит болезни. Кредит без риска. Гарантия результата.")

    assert risky.risk_score > neutral.risk_score
