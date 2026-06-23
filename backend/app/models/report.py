"""Report model."""
import uuid

from sqlalchemy import ForeignKey, Text
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CreatedAtMixin, UUIDMixin


class Report(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "reports"

    creative_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False
    )
    analysis_job_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_jobs.id", ondelete="CASCADE"), nullable=False
    )
    markdown: Mapped[str] = mapped_column(Text, nullable=False, default="")
    json_payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
