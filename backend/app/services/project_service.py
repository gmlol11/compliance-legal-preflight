"""Business logic for projects."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.project import Project
from app.schemas.project import ProjectCreate


class ProjectService:
    def create(self, db: Session, data: ProjectCreate) -> Project:
        project = Project(
            title=data.title,
            client_name=data.client_name,
            description=data.description,
        )
        db.add(project)
        db.commit()
        db.refresh(project)
        return project

    def list(self, db: Session) -> list[Project]:
        return list(db.scalars(select(Project).order_by(Project.created_at.desc())))

    def get(self, db: Session, project_id: uuid.UUID) -> Project:
        project = db.get(Project, project_id)
        if project is None:
            raise NotFoundError(f"Project {project_id} not found")
        return project
