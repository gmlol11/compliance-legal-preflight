"""ExtractedContent and DetectedClaim schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExtractedContentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    ocr_text: str
    headlines: list
    cta: list
    legal_text: str | None
    visual_description: str
    detected_objects: list
    brand_mentions: list
    readability_json: dict
    confidence: float
    created_at: datetime


class DetectedClaimRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    text: str
    claim_type: str
    requires_evidence: bool
    evidence_found: bool
    risk_level: str
    confidence: float
    created_at: datetime
