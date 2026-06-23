"""CreativeFile response schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CreativeFileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    filename: str
    mime_type: str
    storage_path: str
    size_bytes: int
    width: int | None
    height: int | None
    duration_seconds: float | None
    created_at: datetime


class FileUploadResponse(BaseModel):
    """Compact upload response matching the API contract."""

    file_id: uuid.UUID
    creative_id: uuid.UUID
    filename: str
    mime_type: str
    size_bytes: int
