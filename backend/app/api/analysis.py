"""Analysis endpoints."""
import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analysis import AnalysisJobRead, AnalysisStartResponse
from app.services.analysis_service import MockAnalysisService

router = APIRouter(tags=["analysis"])
service = MockAnalysisService()


@router.post(
    "/creatives/{creative_id}/analyze",
    response_model=AnalysisStartResponse,
    status_code=status.HTTP_201_CREATED,
)
def analyze_creative(
    creative_id: uuid.UUID, db: Session = Depends(get_db)
) -> AnalysisStartResponse:
    # MVP runs the mock pipeline synchronously and returns the finished job.
    job = service.run(db, creative_id)
    return AnalysisStartResponse(analysis_job_id=job.id, status=job.status)


@router.get("/analysis-jobs/{analysis_job_id}", response_model=AnalysisJobRead)
def get_analysis_job(
    analysis_job_id: uuid.UUID, db: Session = Depends(get_db)
) -> AnalysisJobRead:
    return service.get_job(db, analysis_job_id)
