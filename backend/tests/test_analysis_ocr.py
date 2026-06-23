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
