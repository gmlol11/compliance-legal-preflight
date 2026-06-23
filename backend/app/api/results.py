"""Analysis result endpoints: extracted content and report."""
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import NotFoundError
from app.schemas.extracted_content import ExtractedContentRead
from app.schemas.report import ReportDetail
from app.services.analysis_service import MockAnalysisService

router = APIRouter(prefix="/creatives", tags=["results"])
service = MockAnalysisService()


@router.get("/{creative_id}/extracted-content", response_model=ExtractedContentRead)
def get_extracted_content(
    creative_id: uuid.UUID, db: Session = Depends(get_db)
) -> ExtractedContentRead:
    return service.get_extracted_content(db, creative_id)


@router.get("/{creative_id}/report", response_model=ReportDetail)
def get_report(creative_id: uuid.UUID, db: Session = Depends(get_db)) -> ReportDetail:
    report = service.get_report(db, creative_id)
    job_id = report.analysis_job_id

    risk = service.get_risk(db, job_id)
    if risk is None:
        raise NotFoundError("Risk assessment missing for this report")

    extracted = service.get_extracted_for_job(db, job_id)
    claims = service.get_claims(db, job_id)
    checks = service.get_legal_checks(db, job_id)
    recommendations = report.json_payload.get("recommendations", [])

    return ReportDetail(
        creative_id=creative_id,
        analysis_job_id=job_id,
        risk=risk,
        extracted_content=extracted,
        claims=claims,
        legal_checks=checks,
        recommendations=recommendations,
        markdown=report.markdown,
        json_payload=report.json_payload,
    )
