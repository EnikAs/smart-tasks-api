"""CRUD helpers shared by route modules."""
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.security import hash_password


def get_or_404(db: Session, model: type, item_id: int):
    """Return a database object or raise an HTTP 404 error."""
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


def apply_updates(obj: Any, payload: Any) -> Any:
    """Apply only explicitly provided fields to an ORM object."""
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    return obj


def create_user(db: Session, payload: schemas.UserCreate) -> models.User:
    """Create a user with a hashed password."""
    exists = db.scalar(select(models.User).where(models.User.email == payload.email))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")
    user = models.User(
        email=payload.email,
        full_name=payload.full_name,
        role=payload.role,
        skill_level=payload.skill_level,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_project(db: Session, payload: schemas.ProjectCreate, owner_id: int) -> models.Project:
    """Create a project owned by the current user."""
    project = models.Project(**payload.model_dump(), owner_id=owner_id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def create_task(db: Session, payload: schemas.TaskCreate) -> models.Task:
    """Create a task and validate referenced rows."""
    get_or_404(db, models.Project, payload.project_id)
    if payload.assignee_id is not None:
        get_or_404(db, models.User, payload.assignee_id)
    task = models.Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def create_comment(
    db: Session, payload: schemas.CommentCreate, author_id: int
) -> models.Comment:
    """Create a comment for an existing task."""
    get_or_404(db, models.Task, payload.task_id)
    comment = models.Comment(**payload.model_dump(), author_id=author_id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
