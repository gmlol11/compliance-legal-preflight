"""Report schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.extracted_content import DetectedClaimRead, ExtractedContentRead
from app.schemas.legal_check import LegalCheckResultRead, RiskAssessmentRead


class ReportRead(BaseModel):
    """Full report payload returned to the frontend report page."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    markdown: str
    json_payload: dict
    created_at: datetime


class ReportDetail(BaseModel):
    """Aggregated view assembled for the report page.

    Combines the stored report with the structured analysis artifacts so the
    frontend can render badges, tables and lists from a single request.
    """

    creative_id: uuid.UUID
    analysis_job_id: uuid.UUID
    risk: RiskAssessmentRead
    extracted_content: ExtractedContentRead | None
    claims: list[DetectedClaimRead]
    legal_checks: list[LegalCheckResultRead]
    recommendations: list[str]
    markdown: str
    json_payload: dict
