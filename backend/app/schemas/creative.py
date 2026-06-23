"""Creative request/response schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CreativeCreate(BaseModel):
    project_id: uuid.UUID | None = None
    title: str = Field(..., min_length=1, max_length=255)
    creative_type: str = "image"
    channel: str = "internet"
    product_category: str = "general"
    audience: str = "general"
    context_json: dict = Field(default_factory=dict)


class CreativeUpdate(BaseModel):
    """All fields optional — used for PATCH."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    project_id: uuid.UUID | None = None
    creative_type: str | None = None
    channel: str | None = None
    product_category: str | None = None
    audience: str | None = None
    status: str | None = None
    context_json: dict | None = None


class CreativeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID | None
    title: str
    creative_type: str
    channel: str
    product_category: str
    audience: str
    status: str
    context_json: dict
    created_at: datetime
    updated_at: datetime
