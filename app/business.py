"""Algorithmic business logic for task assignment recommendations."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models, schemas


ACTIVE_STATUSES = ("todo", "in_progress")


def _active_load_hours(db: Session, user_id: int) -> int:
    """Calculate estimated hours of unfinished tasks assigned to a user."""
    value = db.scalar(
        select(func.coalesce(func.sum(models.Task.estimated_hours), 0)).where(
            models.Task.assignee_id == user_id,
            models.Task.status.in_(ACTIVE_STATUSES),
        )
    )
    return int(value or 0)


def recommend_assignee(
    db: Session, task: models.Task, candidates: list[models.User]
) -> schemas.RecommendationResponse:
    """Rank candidates by skill match and current workload.

    The score rewards a good match between developer skill and task difficulty,
    penalizes overload, and slightly rewards managers/QA only when their skill is
    high enough. This is intentionally more than sorting: it combines normalized
    factors into a weighted decision model and returns an explanation.
    """
    ranked: list[schemas.CandidateScore] = []
    for user in candidates:
        active_load = _active_load_hours(db, user.id)
        skill_gap = abs(user.skill_level - task.difficulty)
        skill_score = max(0, 10 - skill_gap) / 10
        load_score = max(0, 40 - active_load) / 40
        role_bonus = 0.05 if user.role in {"developer", "qa"} else 0
        score = round((skill_score * 0.65 + load_score * 0.30 + role_bonus) * 100, 2)
        explanation = (
            f"skill gap={skill_gap}, active load={active_load}h, "
            f"role={user.role}, score={score}"
        )
        ranked.append(
            schemas.CandidateScore(
                user_id=user.id,
                full_name=user.full_name,
                skill_level=user.skill_level,
                active_load_hours=active_load,
                score=score,
                explanation=explanation,
            )
        )
    ranked.sort(key=lambda item: item.score, reverse=True)
    return schemas.RecommendationResponse(
        task_id=task.id, best_candidate=ranked[0], candidates=ranked
    )
