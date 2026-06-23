"""Business logic for creative file uploads."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.models.creative import CreativeFile
from app.services.creative_service import CreativeService
from app.storage.base import FileStorage
from app.storage.local_storage import get_file_storage


class FileService:
    def __init__(
        self,
        storage: FileStorage | None = None,
        creative_service: CreativeService | None = None,
    ) -> None:
        self.storage = storage or get_file_storage()
        self.creative_service = creative_service or CreativeService()

    def save_upload(
        self,
        db: Session,
        creative_id: uuid.UUID,
        filename: str,
        mime_type: str,
        data: bytes,
    ) -> CreativeFile:
        # Validate creative exists (raises NotFoundError otherwise).
        creative = self.creative_service.get(db, creative_id)

        if not data:
            raise ValidationError("Uploaded file is empty")

        stored = self.storage.save(str(creative_id), filename, data)

        creative_file = CreativeFile(
            creative_id=creative_id,
            filename=filename,
            mime_type=mime_type or "application/octet-stream",
            storage_path=stored.storage_path,
            size_bytes=stored.size_bytes,
        )
        db.add(creative_file)

        # Move the creative to "uploaded" once it has a file.
        creative.status = "uploaded"

        db.commit()
        db.refresh(creative_file)
        return creative_file

    def list_for_creative(self, db: Session, creative_id: uuid.UUID) -> list[CreativeFile]:
        return list(
            db.scalars(
                select(CreativeFile)
                .where(CreativeFile.creative_id == creative_id)
                .order_by(CreativeFile.created_at.desc())
            )
        )

    def has_file(self, db: Session, creative_id: uuid.UUID) -> bool:
        return (
            db.scalar(
                select(CreativeFile.id).where(CreativeFile.creative_id == creative_id).limit(1)
            )
            is not None
        )
