"""Creative and CreativeFile models."""
import uuid

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import CreatedAtMixin, TimestampMixin, UUIDMixin


class Creative(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "creatives"

    project_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("projects.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    creative_type: Mapped[str] = mapped_column(String(50), nullable=False, default="image")
    channel: Mapped[str] = mapped_column(String(50), nullable=False, default="internet")
    product_category: Mapped[str] = mapped_column(String(100), nullable=False, default="general")
    audience: Mapped[str] = mapped_column(String(50), nullable=False, default="general")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="draft")
    context_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    files: Mapped[list["CreativeFile"]] = relationship(
        back_populates="creative", cascade="all, delete-orphan"
    )


class CreativeFile(UUIDMixin, CreatedAtMixin, Base):
    __tablename__ = "creative_files"

    creative_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False
    )
    filename: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)

    creative: Mapped["Creative"] = relationship(back_populates="files")
