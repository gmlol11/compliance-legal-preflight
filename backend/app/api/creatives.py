"""Creative endpoints (metadata CRUD)."""
import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.creative import CreativeCreate, CreativeRead, CreativeUpdate
from app.services.creative_service import CreativeService

router = APIRouter(prefix="/creatives", tags=["creatives"])
service = CreativeService()


@router.post("", response_model=CreativeRead, status_code=status.HTTP_201_CREATED)
def create_creative(payload: CreativeCreate, db: Session = Depends(get_db)) -> CreativeRead:
    return service.create(db, payload)


@router.get("", response_model=list[CreativeRead])
def list_creatives(db: Session = Depends(get_db)) -> list[CreativeRead]:
    return service.list(db)


@router.get("/{creative_id}", response_model=CreativeRead)
def get_creative(creative_id: uuid.UUID, db: Session = Depends(get_db)) -> CreativeRead:
    return service.get(db, creative_id)


@router.patch("/{creative_id}", response_model=CreativeRead)
def update_creative(
    creative_id: uuid.UUID, payload: CreativeUpdate, db: Session = Depends(get_db)
) -> CreativeRead:
    return service.update(db, creative_id, payload)
