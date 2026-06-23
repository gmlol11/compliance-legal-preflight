"""Storage abstraction.

Defines the interface used by the rest of the app to persist creative files.
For the MVP only :class:`LocalFileStorage` is implemented; an S3-backed
implementation can be added later without touching callers.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class StoredFile:
    storage_path: str
    size_bytes: int


class FileStorage(ABC):
    @abstractmethod
    def save(self, creative_id: str, filename: str, data: bytes) -> StoredFile:
        """Persist file bytes and return its storage location and size."""

    @abstractmethod
    def read(self, storage_path: str) -> bytes:
        """Read previously stored file bytes."""
