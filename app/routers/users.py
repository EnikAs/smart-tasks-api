"""User CRUD endpoints."""
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.database import get_db
from app.dependencies import require_manager

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/", response_model=list[schemas.UserRead])
def list_users(db: Session = Depends(get_db), _: models.User = Depends(require_manager)):
    """List users. Manager-only endpoint."""
    return db.scalars(select(models.User).order_by(models.User.id)).all()


@router.get("/{user_id}", response_model=schemas.UserRead)
def get_user(
    user_id: int, db: Session = Depends(get_db), _: models.User = Depends(require_manager)
) -> models.User:
    """Return one user by id."""
    return crud.get_or_404(db, models.User, user_id)


@router.patch("/{user_id}", response_model=schemas.UserRead)
def update_user(
    user_id: int,
    payload: schemas.UserUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(require_manager),
) -> models.User:
    """Partially update a user."""
    user = crud.get_or_404(db, models.User, user_id)
    crud.apply_updates(user, payload)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, db: Session = Depends(get_db), _: models.User = Depends(require_manager)
) -> None:
    """Delete a user."""
    user = crud.get_or_404(db, models.User, user_id)
    db.delete(user)
    db.commit()
