"""Task CRUD and recommendation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import business, crud, models, schemas
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=schemas.TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: schemas.TaskCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> models.Task:
    """Create a task."""
    return crud.create_task(db, payload)


@router.get("/", response_model=list[schemas.TaskRead])
def list_tasks(
    project_id: int | None = None,
    status_filter: str | None = None,
    db: Session = Depends(get_db),
):
    """List tasks with optional filters by project and status."""
    query = select(models.Task)
    if project_id is not None:
        query = query.where(models.Task.project_id == project_id)
    if status_filter is not None:
        query = query.where(models.Task.status == status_filter)
    return db.scalars(query.order_by(models.Task.id)).all()


@router.get("/{task_id}", response_model=schemas.TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)) -> models.Task:
    """Return one task by id."""
    return crud.get_or_404(db, models.Task, task_id)


@router.patch("/{task_id}", response_model=schemas.TaskRead)
def update_task(
    task_id: int,
    payload: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> models.Task:
    """Partially update a task."""
    task = crud.get_or_404(db, models.Task, task_id)
    data = payload.model_dump(exclude_unset=True)
    if data.get("assignee_id") is not None:
        crud.get_or_404(db, models.User, data["assignee_id"])
    for key, value in data.items():
        setattr(task, key, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> None:
    """Delete a task."""
    task = crud.get_or_404(db, models.Task, task_id)
    db.delete(task)
    db.commit()


@router.post("/recommend-assignee", response_model=schemas.RecommendationResponse)
def recommend_assignee(
    payload: schemas.RecommendationRequest,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
) -> schemas.RecommendationResponse:
    """Recommend the best assignee using skill and workload scoring."""
    task = crud.get_or_404(db, models.Task, payload.task_id)
    query = select(models.User).where(models.User.is_active.is_(True))
    if payload.candidate_ids:
        query = query.where(models.User.id.in_(payload.candidate_ids))
    candidates = db.scalars(query.order_by(models.User.id)).all()
    if not candidates:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No candidates found")
    return business.recommend_assignee(db, task, candidates)
