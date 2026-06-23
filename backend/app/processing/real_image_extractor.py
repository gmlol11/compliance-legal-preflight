"""Real image OCR extraction (experimental).

Extracts text from an uploaded image with Pillow + Tesseract (pytesseract) and
derives headlines / CTA / legal text with simple heuristics. The result is
shape-compatible with :class:`ExtractedContentData` from the mock extractor, so
the analysis pipeline can transparently swap it in.

Design notes:
* Pillow / pytesseract are imported defensively — the module is importable even
  when they (or the tesseract binary) are absent. In that case extraction
  returns ``None`` and the caller falls back to the mock extractor.
* Nothing here raises on a missing/unreadable file: failures are logged and
  surfaced as ``None`` so analysis never crashes because of OCR.
"""
from __future__ import annotations

import logging
from pathlib import Path

from app.core.config import get_settings
from app.processing.mock_extractor import ExtractedContentData

logger = logging.getLogger(__name__)

try:  # Pillow
    from PIL import Image
except Exception:  # noqa: BLE001 - optional dependency
    Image = None  # type: ignore[assignment]

try:  # pytesseract
    import pytesseract
except Exception:  # noqa: BLE001 - optional dependency
    pytesseract = None  # type: ignore[assignment]


# Keyword heuristics (matched case-insensitively against OCR lines).
CTA_KEYWORDS = (
    "оформить",
    "купить",
    "подробнее",
    "заказать",
    "получить",
    "узнать",
    "перейти",
)
LEGAL_KEYWORDS = (
    "подробные условия",
    "реклама",
    "erid",
    "ооо",
    "инн",
    "не является",
    "имеются противопоказания",
)


def split_lines(text: str) -> list[str]:
    """Return non-empty, stripped lines from raw OCR text."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def extract_headlines(lines: list[str]) -> list[str]:
    """Heuristic: the first 1-2 non-empty lines are treated as headlines."""
    return lines[:2]


def extract_cta(lines: list[str]) -> list[str]:
    """Heuristic: lines containing a known call-to-action keyword."""
    return [line for line in lines if any(kw in line.lower() for kw in CTA_KEYWORDS)]


def extract_legal_lines(lines: list[str]) -> list[str]:
    """Heuristic: lines containing a known legal/disclaimer keyword."""
    return [line for line in lines if any(kw in line.lower() for kw in LEGAL_KEYWORDS)]


def extract_legal_text(lines: list[str]) -> str | None:
    legal = extract_legal_lines(lines)
    return " ".join(legal) if legal else None


class RealImageContentExtractor:
    def __init__(
        self,
        languages: str | None = None,
        tesseract_cmd: str | None = None,
        upscale: bool = True,
    ) -> None:
        settings = get_settings()
        self.languages = languages or settings.ocr_languages
        self.upscale = upscale
        cmd = tesseract_cmd or settings.tesseract_cmd
        if cmd and pytesseract is not None:
            pytesseract.pytesseract.tesseract_cmd = cmd

    @property
    def available(self) -> bool:
        return Image is not None and pytesseract is not None

    def extract(self, file_path: str | Path) -> ExtractedContentData | None:
        """Run OCR on ``file_path``; return ``None`` on any failure/empty text."""
        if not self.available:
            logger.warning(
                "Real OCR requested but Pillow/pytesseract is unavailable; "
                "falling back to mock."
            )
            return None

        path = Path(file_path)
        if not path.exists() or not path.is_file():
            logger.warning("OCR source file not found: %s", file_path)
            return None

        try:
            with Image.open(path) as raw:
                image = self._preprocess(raw)
            text = self._run_ocr(image)
        except Exception as exc:  # noqa: BLE001 - OCR must never crash analysis
            logger.exception("OCR failed for %s: %s", file_path, exc)
            return None

        text = (text or "").strip()
        if not text:
            logger.info("OCR produced no text for %s", file_path)
            return None

        lines = split_lines(text)
        legal_text = extract_legal_text(lines)
        return ExtractedContentData(
            ocr_text=text,
            headlines=extract_headlines(lines),
            cta=extract_cta(lines),
            legal_text=legal_text,
            visual_description="",
            detected_objects=[],
            brand_mentions=[],
            readability_json={
                "legal_present": legal_text is not None,
                "legal_readability": "unknown",
                "issues": [],
                "source": "ocr",
            },
            confidence=0.6,
        )

    # ----------------------------------------------------------------- internals
    def _preprocess(self, image):  # noqa: ANN001 - PIL.Image
        # Grayscale tends to give Tesseract cleaner input than full RGB.
        image = image.convert("L")
        if self.upscale:
            # Upscale x2 to help with small legal/disclaimer text.
            image = image.resize((image.width * 2, image.height * 2))
        return image

    def _run_ocr(self, image) -> str:  # noqa: ANN001 - PIL.Image
        langs = self._available_languages()
        if langs:
            return pytesseract.image_to_string(image, lang=langs)
        return pytesseract.image_to_string(image)

    def _available_languages(self) -> str | None:
        """Return the subset of requested languages that Tesseract has installed.

        Falls back to ``None`` (Tesseract default) when none are available, and
        to the requested string if language enumeration is unsupported.
        """
        requested = [lang for lang in self.languages.split("+") if lang]
        try:
            installed = set(pytesseract.get_languages(config=""))
        except Exception:  # noqa: BLE001 - older tesseract may not support listing
            return "+".join(requested) if requested else None
        usable = [lang for lang in requested if lang in installed]
        return "+".join(usable) if usable else None


def merge_ocr_into_content(
    base: ExtractedContentData, ocr: ExtractedContentData | None
) -> ExtractedContentData:
    """Overlay OCR-derived text fields onto a (mock) base content object.

    Only ``ocr_text`` / ``headlines`` / ``cta`` / ``legal_text`` are taken from
    OCR (when present). Visual/object/readability stay from the base since OCR
    can't infer them. Returns ``base`` unchanged when ``ocr`` is empty.
    """
    if ocr is None or not (ocr.ocr_text or "").strip():
        return base
    base.ocr_text = ocr.ocr_text
    base.headlines = ocr.headlines or base.headlines
    base.cta = ocr.cta or base.cta
    if ocr.legal_text:
        base.legal_text = ocr.legal_text
    return base
