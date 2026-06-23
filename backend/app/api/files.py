"""Creative file upload endpoints."""
import uuid

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.creative_file import CreativeFileRead, FileUploadResponse
from app.services.file_service import FileService

router = APIRouter(prefix="/creatives", tags=["files"])
service = FileService()


@router.post(
    "/{creative_id}/files",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_file(
    creative_id: uuid.UUID,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> FileUploadResponse:
    data = file.file.read()
    creative_file = service.save_upload(
        db,
        creative_id=creative_id,
        filename=file.filename or "upload",
        mime_type=file.content_type or "application/octet-stream",
        data=data,
    )
    return FileUploadResponse(
        file_id=creative_file.id,
        creative_id=creative_file.creative_id,
        filename=creative_file.filename,
        mime_type=creative_file.mime_type,
        size_bytes=creative_file.size_bytes,
    )


@router.get("/{creative_id}/files", response_model=list[CreativeFileRead])
def list_files(creative_id: uuid.UUID, db: Session = Depends(get_db)) -> list[CreativeFileRead]:
    return service.list_for_creative(db, creative_id)
