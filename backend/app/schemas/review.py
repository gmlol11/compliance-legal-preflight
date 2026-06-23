"""ReviewDecision schemas."""
import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

DecisionType = Literal["approved", "rejected", "needs_changes", "legal_review_required"]


class ReviewDecisionCreate(BaseModel):
    decision: DecisionType
    comment: str = ""
    reviewer_name: str | None = None


class ReviewDecisionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    creative_id: uuid.UUID
    decision: str
    comment: str
    reviewer_name: str | None
    created_at: datetime
