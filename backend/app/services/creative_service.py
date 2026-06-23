"""Business logic for creatives."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.creative import Creative
from app.schemas.creative import CreativeCreate, CreativeUpdate


class CreativeService:
    def create(self, db: Session, data: CreativeCreate) -> Creative:
        creative = Creative(
            project_id=data.project_id,
            title=data.title,
            creative_type=data.creative_type,
            channel=data.channel,
            product_category=data.product_category,
            audience=data.audience,
            context_json=data.context_json or {},
            status="draft",
        )
        db.add(creative)
        db.commit()
        db.refresh(creative)
        return creative

    def list(self, db: Session) -> list[Creative]:
        return list(db.scalars(select(Creative).order_by(Creative.created_at.desc())))

    def get(self, db: Session, creative_id: uuid.UUID) -> Creative:
        creative = db.get(Creative, creative_id)
        if creative is None:
            raise NotFoundError(f"Creative {creative_id} not found")
        return creative

    def update(self, db: Session, creative_id: uuid.UUID, data: CreativeUpdate) -> Creative:
        creative = self.get(db, creative_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(creative, field, value)
        db.commit()
        db.refresh(creative)
        return creative

    def set_status(self, db: Session, creative: Creative, status: str) -> Creative:
        creative.status = status
        db.commit()
        db.refresh(creative)
        return creative
