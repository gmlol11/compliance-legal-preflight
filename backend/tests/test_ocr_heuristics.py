"""Tests for the OCR text heuristics (no Pillow/Tesseract needed)."""
from app.processing.real_image_extractor import (
    extract_cta,
    extract_headlines,
    extract_legal_text,
    split_lines,
)


def test_split_lines_strips_and_drops_empty():
    assert split_lines("Заголовок\n\n   CTA  \n\n") == ["Заголовок", "CTA"]


def test_extract_headlines_takes_first_two():
    lines = ["Карта с кэшбэком до 30%", "Лучшее предложение", "прочий текст"]
    assert extract_headlines(lines) == [
        "Карта с кэшбэком до 30%",
        "Лучшее предложение",
    ]


def test_extract_cta_matches_keywords_case_insensitive():
    lines = [
        "Карта с кэшбэком до 30%",
        "Оформить сегодня",
        "УЗНАТЬ подробнее",
        "Просто абзац текста",
    ]
    cta = extract_cta(lines)
    assert "Оформить сегодня" in cta
    assert "УЗНАТЬ подробнее" in cta
    assert "Просто абзац текста" not in cta


def test_extract_legal_text_matches_keywords():
    lines = [
        "Карта с кэшбэком до 30%",
        "Реклама. ООО «Банк», ИНН 1234567890",
        "Подробные условия на сайте",
    ]
    legal = extract_legal_text(lines)
    assert legal is not None
    assert "Реклама" in legal
    assert "Подробные условия на сайте" in legal
    # A pure marketing line must not leak into legal text.
    assert "кэшбэком" not in legal


def test_extract_legal_text_none_when_absent():
    assert extract_legal_text(["Только заголовок", "И ещё строка"]) is None
