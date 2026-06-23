"""Human review decision endpoints."""
import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.review import ReviewDecisionCreate, ReviewDecisionRead
from app.services.review_service import ReviewService

router = APIRouter(prefix="/creatives", tags=["review"])
service = ReviewService()


@router.post(
    "/{creative_id}/review-decisions",
    response_model=ReviewDecisionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_review_decision(
    creative_id: uuid.UUID,
    payload: ReviewDecisionCreate,
    db: Session = Depends(get_db),
) -> ReviewDecisionRead:
    return service.create_decision(db, creative_id, payload)
