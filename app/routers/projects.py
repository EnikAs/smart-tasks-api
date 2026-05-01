"""Project CRUD endpoints."""
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/", response_model=schemas.ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> models.Project:
    """Create a project for the current user."""
    return crud.create_project(db, payload, current_user.id)


@router.get("/", response_model=list[schemas.ProjectRead])
def list_projects(db: Session = Depends(get_db)):
    """List all projects."""
    return db.scalars(select(models.Project).order_by(models.Project.id)).all()


@router.get("/{project_id}", response_model=schemas.ProjectRead)
def get_project(project_id: int, db: Session = Depends(get_db)) -> models.Project:
    """Return one project by id."""
    return crud.get_or_404(db, models.Project, project_id)


@router.patch("/{project_id}", response_model=schemas.ProjectRead)
def update_project(
    project_id: int,
    payload: schemas.ProjectUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> models.Project:
    """Partially update a project."""
    project = crud.get_or_404(db, models.Project, project_id)
    crud.apply_updates(project, payload)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    """Delete a project."""
    project = crud.get_or_404(db, models.Project, project_id)
    db.delete(project)
    db.commit()
