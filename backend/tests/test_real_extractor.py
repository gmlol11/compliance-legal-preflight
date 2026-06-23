"""Tests that the real extractor degrades gracefully (never raises)."""
from app.processing.real_image_extractor import RealImageContentExtractor


def test_missing_file_returns_none():
    extractor = RealImageContentExtractor()
    # Must not raise on a nonexistent path.
    assert extractor.extract("/no/such/file/banner.png") is None


def test_directory_path_returns_none(tmp_path):
    extractor = RealImageContentExtractor()
    assert extractor.extract(str(tmp_path)) is None


def test_invalid_image_bytes_returns_none(tmp_path):
    bad = tmp_path / "not-an-image.png"
    bad.write_bytes(b"this is definitely not a PNG")
    # Either Pillow is missing (guard) or decoding fails — both -> None, no crash.
    assert RealImageContentExtractor().extract(str(bad)) is None
