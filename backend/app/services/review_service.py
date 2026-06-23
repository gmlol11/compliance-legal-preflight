"""Business logic for human review decisions."""
import uuid

from sqlalchemy.orm import Session

from app.models.review import ReviewDecision
from app.schemas.review import ReviewDecisionCreate
from app.services.creative_service import CreativeService

# Maps a review decision to the resulting creative status.
_DECISION_TO_STATUS = {
    "approved": "approved",
    "rejected": "rejected",
    "needs_changes": "needs_changes",
    "legal_review_required": "legal_review_required",
}


class ReviewService:
    def __init__(self, creative_service: CreativeService | None = None) -> None:
        self.creative_service = creative_service or CreativeService()

    def create_decision(
        self, db: Session, creative_id: uuid.UUID, data: ReviewDecisionCreate
    ) -> ReviewDecision:
        creative = self.creative_service.get(db, creative_id)

        decision = ReviewDecision(
            creative_id=creative_id,
            decision=data.decision,
            comment=data.comment or "",
            reviewer_name=data.reviewer_name,
        )
        db.add(decision)

        new_status = _DECISION_TO_STATUS.get(data.decision)
        if new_status:
            creative.status = new_status

        db.commit()
        db.refresh(decision)
        return decision
