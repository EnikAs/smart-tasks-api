"""Pytest fixtures for API tests."""
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ["SECRET_KEY"] = "test-secret"

from app.database import Base, get_db  # noqa: E402  pylint: disable=wrong-import-position
from app.main import app  # noqa: E402  pylint: disable=wrong-import-position

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def prepare_database():
    """Create a fresh database for every test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    """Yield a test database session."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client() -> TestClient:
    """Return a TestClient instance."""
    return TestClient(app)


@pytest.fixture
def manager_token(client: TestClient) -> str:
    """Register and authenticate a manager user."""
    client.post(
        "/auth/register",
        json={
            "email": "manager@example.com",
            "full_name": "Main Manager",
            "password": "Password1",
            "role": "manager",
            "skill_level": 8,
        },
    )
    response = client.post(
        "/auth/login", data={"username": "manager@example.com", "password": "Password1"}
    )
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(manager_token: str) -> dict[str, str]:
    """Return authorization headers for a manager."""
    return {"Authorization": f"Bearer {manager_token}"}
