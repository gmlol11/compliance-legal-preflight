"""Local filesystem implementation of :class:`FileStorage`."""
import re
from pathlib import Path

from app.core.config import get_settings
from app.storage.base import FileStorage, StoredFile

_SAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")


def _sanitize_filename(filename: str) -> str:
    """Strip path components and unsafe characters from an uploaded filename."""
    name = Path(filename).name  # drop any directory parts
    name = _SAFE_FILENAME.sub("_", name).strip("._")
    return name or "upload"


class LocalFileStorage(FileStorage):
    """Stores files under ``{base_dir}/{creative_id}/{filename}``."""

    def __init__(self, base_dir: str | None = None) -> None:
        self.base_dir = Path(base_dir or get_settings().upload_dir)

    def save(self, creative_id: str, filename: str, data: bytes) -> StoredFile:
        safe_name = _sanitize_filename(filename)
        target_dir = self.base_dir / str(creative_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / safe_name

        # Avoid clobbering an existing file with the same name.
        if target_path.exists():
            stem, suffix = target_path.stem, target_path.suffix
            counter = 1
            while target_path.exists():
                target_path = target_dir / f"{stem}_{counter}{suffix}"
                counter += 1

        target_path.write_bytes(data)
        return StoredFile(storage_path=str(target_path), size_bytes=len(data))

    def read(self, storage_path: str) -> bytes:
        return Path(storage_path).read_bytes()


def get_file_storage() -> FileStorage:
    """Factory used as a FastAPI dependency / service collaborator."""
    return LocalFileStorage()
