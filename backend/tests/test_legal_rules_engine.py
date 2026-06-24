"""Tests for the structured LegalRulesEngine v1."""
import types

from app.processing.mock_extractor import ClaimData, ExtractedContentData
from app.rules.legal_rules_engine import LegalRulesEngine

engine = LegalRulesEngine()


def _creative(channel: str = "internet"):
    return types.SimpleNamespace(channel=channel, product_category="general")


def _content(ocr_text: str = "", legal_text: str | None = None, readability: str | None = None):
    readability_json: dict = {}
    if legal_text is not None or readability is not None:
        readability_json = {
            "legal_present": legal_text is not None,
            "legal_readability": readability,
        }
    return ExtractedContentData(
        ocr_text=ocr_text,
        headlines=[],
        cta=[],
        legal_text=legal_text,
        visual_description="",
        detected_objects=[],
        brand_mentions=[],
        readability_json=readability_json,
        confidence=0.8,
    )


def _by_id(results):
    return {r.rule_id: r for r in results}


def test_ad_label_passed_when_present():
    res = _by_id(engine.evaluate(_creative("internet"), _content("Реклама. Карта"), []))
    assert res["ad_label_presence"].status == "passed"


def test_ad_label_failed_when_missing_on_internet():
    res = _by_id(engine.evaluate(_creative("internet"), _content("Купите карту сегодня"), []))
    assert res["ad_label_presence"].status == "failed"


def test_ad_label_potential_issue_when_missing_offline():
    res = _by_id(engine.evaluate(_creative("print"), _content("Купите карту сегодня"), []))
    assert res["ad_label_presence"].status == "potential_issue"


def test_erid_failed_when_missing_on_internet():
    res = _by_id(engine.evaluate(_creative("internet"), _content("Реклама"), []))
    assert res["erid_presence_for_internet"].status in ("failed", "potential_issue")


def test_erid_passed_when_present():
    res = _by_id(engine.evaluate(_creative("social"), _content("Реклама erid: xyz"), []))
    assert res["erid_presence_for_internet"].status == "passed"


def test_erid_not_applicable_offline():
    res = _by_id(engine.evaluate(_creative("outdoor"), _content("Реклама"), []))
    assert "erid_presence_for_internet" not in res


def test_advertiser_info_passed_when_present():
    res = _by_id(engine.evaluate(_creative(), _content("Реклама. ООО «Ромашка», ИНН 1234567890"), []))
    assert res["advertiser_info_presence"].status == "passed"


def test_superiority_claim_creates_evidence_check():
    claims = [ClaimData("Лучший сервис", "superiority", True, False, "high")]
    res = _by_id(engine.evaluate(_creative(), _content("Реклама"), claims))
    assert "superiority_claim_requires_evidence" in res
    assert res["superiority_claim_requires_evidence"].status == "potential_issue"


def test_guarantee_claim_creates_evidence_check():
    claims = [ClaimData("Гарантия", "guarantee", True, False, "high")]
    res = _by_id(engine.evaluate(_creative(), _content("Реклама"), claims))
    assert "guarantee_claim_requires_evidence" in res


def test_financial_claim_requires_human_review():
    claims = [ClaimData("Кэшбэк", "financial", True, False, "high")]
    res = _by_id(engine.evaluate(_creative(), _content("Реклама"), claims))
    assert res["financial_claim_requires_review"].status == "human_review_required"


def test_medical_claim_requires_human_review():
    claims = [ClaimData("Лечит", "medical", True, False, "high")]
    res = _by_id(engine.evaluate(_creative(), _content("Реклама"), claims))
    assert res["medical_claim_requires_review"].status == "human_review_required"


def test_promo_claim_creates_conditions_check():
    claims = [ClaimData("Скидка 50%", "discount", True, False, "medium")]
    res = _by_id(engine.evaluate(_creative(), _content("Реклама"), claims))
    assert "promo_conditions_presence" in res


def test_readability_potential_issue_for_medium():
    content = _content("Реклама", legal_text="Подробные условия", readability="medium")
    res = _by_id(engine.evaluate(_creative(), content, []))
    assert res["legal_text_readability"].status == "potential_issue"


def test_neutral_text_returns_base_checks_without_crashing():
    res = _by_id(engine.evaluate(_creative("print"), _content("Просто описание товара"), []))
    assert "ad_label_presence" in res
    assert "advertiser_info_presence" in res
    assert "legal_text_presence" in res
    # No claim-triggered checks for neutral text.
    assert "financial_claim_requires_review" not in res
    assert "medical_claim_requires_review" not in res


def test_every_check_has_title():
    results = engine.evaluate(_creative(), _content("Купить сейчас"), [])
    assert results
    assert all(r.title for r in results)
