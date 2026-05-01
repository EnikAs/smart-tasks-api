"""Comment CRUD endpoints."""
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/comments", tags=["comments"])


@router.post("/", response_model=schemas.CommentRead, status_code=status.HTTP_201_CREATED)
def create_comment(
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
) -> models.Comment:
    """Create a task comment."""
    return crud.create_comment(db, payload, current_user.id)


@router.get("/", response_model=list[schemas.CommentRead])
def list_comments(task_id: int | None = None, db: Session = Depends(get_db)):
    """List comments, optionally filtered by task."""
    query = select(models.Comment)
    if task_id is not None:
        query = query.where(models.Comment.task_id == task_id)
    return db.scalars(query.order_by(models.Comment.id)).all()


@router.get("/{comment_id}", response_model=schemas.CommentRead)
def get_comment(comment_id: int, db: Session = Depends(get_db)) -> models.Comment:
    """Return one comment by id."""
    return crud.get_or_404(db, models.Comment, comment_id)


@router.patch("/{comment_id}", response_model=schemas.CommentRead)
def update_comment(
    comment_id: int,
    payload: schemas.CommentUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> models.Comment:
    """Partially update a comment."""
    comment = crud.get_or_404(db, models.Comment, comment_id)
    comment.text = payload.text
    db.commit()
    db.refresh(comment)
    return comment


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    """Delete a comment."""
    comment = crud.get_or_404(db, models.Comment, comment_id)
    db.delete(comment)
    db.commit()
