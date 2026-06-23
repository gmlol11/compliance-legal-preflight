"""Pytest fixtures.

Configures a throwaway SQLite database BEFORE the app (and its engine) are
imported, so tests never touch Postgres or external services.
"""
import os
import tempfile

# Must be set before any `app.*` import (engine is built at import time).
_db_fd, _db_path = tempfile.mkstemp(suffix=".db", prefix="clp_test_")
os.close(_db_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp(prefix="clp_test_uploads_")
os.environ.setdefault("USE_REAL_OCR", "false")

import pytest  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _create_schema():
    from app.core.database import Base, engine
    import app.models  # noqa: F401  (register models on metadata)

    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture()
def db():
    from app.core.database import SessionLocal

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def creative_with_file(db):
    """A persisted creative that already has an uploaded file."""
    from app.schemas.creative import CreativeCreate
    from app.services.creative_service import CreativeService
    from app.services.file_service import FileService

    creative = CreativeService().create(
        db, CreativeCreate(title="Test creative", product_category="financial")
    )
    FileService().save_upload(
        db,
        creative_id=creative.id,
        filename="banner.png",
        mime_type="image/png",
        data=b"\x89PNG\r\n\x1a\nfake-bytes",
    )
    return creative
