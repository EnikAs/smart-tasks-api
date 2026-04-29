"""Pydantic schemas used by FastAPI endpoints."""
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

Email = Annotated[str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]


class Token(BaseModel):
    """Access token response."""

    access_token: str
    token_type: str = "bearer"


class UserBase(BaseModel):
    """Shared user fields."""

    email: Email
    full_name: str = Field(min_length=2, max_length=120)
    role: str = Field(default="developer", pattern="^(developer|manager|qa)$")
    skill_level: int = Field(default=1, ge=1, le=10)


class UserCreate(UserBase):
    """User registration payload."""

    password: str = Field(min_length=8, max_length=80)

    @field_validator("password")
    @classmethod
    def password_has_digit(cls, value: str) -> str:
        """Require at least one digit in a password."""
        if not any(char.isdigit() for char in value):
            raise ValueError("password must contain at least one digit")
        return value


class UserUpdate(BaseModel):
    """User partial update payload."""

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: str | None = Field(default=None, pattern="^(developer|manager|qa)$")
    skill_level: int | None = Field(default=None, ge=1, le=10)
    is_active: bool | None = None


class UserRead(UserBase):
    """User representation returned by API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class ProjectBase(BaseModel):
    """Shared project fields."""

    title: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)


class ProjectCreate(ProjectBase):
    """Project creation payload."""


class ProjectUpdate(BaseModel):
    """Project partial update payload."""

    title: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)


class ProjectRead(ProjectBase):
    """Project representation returned by API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime


class TaskBase(BaseModel):
    """Shared task fields."""

    title: str = Field(min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)
    difficulty: int = Field(default=1, ge=1, le=10)
    estimated_hours: int = Field(default=1, ge=1, le=200)
    status: str = Field(default="todo", pattern="^(todo|in_progress|done)$")


class TaskCreate(TaskBase):
    """Task creation payload."""

    project_id: int
    assignee_id: int | None = None


class TaskUpdate(BaseModel):
    """Task partial update payload."""

    title: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    difficulty: int | None = Field(default=None, ge=1, le=10)
    estimated_hours: int | None = Field(default=None, ge=1, le=200)
    status: str | None = Field(default=None, pattern="^(todo|in_progress|done)$")
    assignee_id: int | None = None


class TaskRead(TaskBase):
    """Task representation returned by API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    assignee_id: int | None
    created_at: datetime


class CommentCreate(BaseModel):
    """Comment creation payload."""

    task_id: int
    text: str = Field(min_length=2, max_length=1000)


class CommentUpdate(BaseModel):
    """Comment partial update payload."""

    text: str = Field(min_length=2, max_length=1000)


class CommentRead(BaseModel):
    """Comment representation returned by API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    author_id: int
    text: str
    created_at: datetime


class RecommendationRequest(BaseModel):
    """Input for task assignment recommendation."""

    task_id: int
    candidate_ids: list[int] | None = None


class CandidateScore(BaseModel):
    """Detailed score for one recommended assignee."""

    user_id: int
    full_name: str
    skill_level: int
    active_load_hours: int
    score: float
    explanation: str


class RecommendationResponse(BaseModel):
    """Recommendation response with ranked candidates."""

    task_id: int
    best_candidate: CandidateScore
    candidates: list[CandidateScore]
