"""AnalysisJob schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AnalysisJobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    status: str
    started_at: datetime | None
    completed_at: datetime | None
    error_message: str | None
    pipeline_version: str
    created_at: datetime


class AnalysisStartResponse(BaseModel):
    analysis_job_id: uuid.UUID
    status: str
