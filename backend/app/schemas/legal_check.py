"""LegalCheckResult and RiskAssessment schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LegalCheckResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    rule_id: str
    status: str
    severity: str
    confidence: float
    message: str
    recommendation: str
    evidence_json: dict
    created_at: datetime


class RiskAssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    risk_score: int
    risk_level: str
    confidence_score: int
    human_review_required: bool
    summary: str
    factors_json: list
    created_at: datetime
