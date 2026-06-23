"""ReviewDecision model."""
import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CreatedAtMixin, UUIDMixin


class ReviewDecision(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "review_decisions"

    creative_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False
    )
    decision: Mapped[str] = mapped_column(String(50), nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False, default="")
    reviewer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
