"""ExtractedContent and DetectedClaim models."""
import uuid

from sqlalchemy import Boolean, Float, ForeignKey, String, Text
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import CreatedAtMixin, UUIDMixin


class ExtractedContent(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "extracted_contents"

    creative_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False
    )
    analysis_job_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_jobs.id", ondelete="CASCADE"), nullable=False
    )
    ocr_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    headlines: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    cta: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    legal_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    visual_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    detected_objects: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    brand_mentions: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    readability_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class DetectedClaim(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "detected_claims"

    creative_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False
    )
    analysis_job_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_jobs.id", ondelete="CASCADE"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    claim_type: Mapped[str] = mapped_column(String(50), nullable=False)
    requires_evidence: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    evidence_found: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    risk_level: Mapped[str] = mapped_column(String(50), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
