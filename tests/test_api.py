"""Integration tests for Smart Tasks API."""
from fastapi.testclient import TestClient


def test_register_login_and_me(client: TestClient) -> None:
    """User can register, login and access a protected profile endpoint."""
    response = client.post(
        "/auth/register",
        json={
            "email": "user@example.com",
            "full_name": "Regular User",
            "password": "Secret123",
            "role": "developer",
            "skill_level": 5,
        },
    )
    assert response.status_code == 201
    assert response.json()["email"] == "user@example.com"

    login = client.post(
        "/auth/login", data={"username": "user@example.com", "password": "Secret123"}
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["full_name"] == "Regular User"


def test_validation_rejects_bad_payload(client: TestClient) -> None:
    """Registration rejects invalid email and weak password."""
    response = client.post(
        "/auth/register",
        json={
            "email": "not-an-email",
            "full_name": "A",
            "password": "short",
            "role": "hacker",
            "skill_level": 99,
        },
    )
    assert response.status_code == 422


def test_project_task_comment_crud(client: TestClient, auth_headers: dict[str, str]) -> None:
    """CRUD flow works for projects, tasks and comments."""
    project = client.post(
        "/projects/",
        json={"title": "Website redesign", "description": "Public landing update"},
        headers=auth_headers,
    )
    assert project.status_code == 201
    project_id = project.json()["id"]

    task = client.post(
        "/tasks/",
        json={
            "title": "Create API",
            "description": "Implement REST endpoints",
            "difficulty": 7,
            "estimated_hours": 12,
            "project_id": project_id,
        },
        headers=auth_headers,
    )
    assert task.status_code == 201
    task_id = task.json()["id"]

    updated_task = client.patch(
        f"/tasks/{task_id}", json={"status": "in_progress"}, headers=auth_headers
    )
    assert updated_task.status_code == 200
    assert updated_task.json()["status"] == "in_progress"

    comment = client.post(
        "/comments/",
        json={"task_id": task_id, "text": "Need OpenAPI demo in presentation"},
        headers=auth_headers,
    )
    assert comment.status_code == 201
    comment_id = comment.json()["id"]

    listed = client.get(f"/comments/?task_id={task_id}")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    deleted = client.delete(f"/comments/{comment_id}", headers=auth_headers)
    assert deleted.status_code == 204


def test_manager_only_user_crud(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Manager can list and update users; anonymous user cannot."""
    denied = client.get("/users/")
    assert denied.status_code == 401

    users = client.get("/users/", headers=auth_headers)
    assert users.status_code == 200
    assert users.json()[0]["role"] == "manager"

    user_id = users.json()[0]["id"]
    updated = client.patch(
        f"/users/{user_id}", json={"skill_level": 9}, headers=auth_headers
    )
    assert updated.status_code == 200
    assert updated.json()["skill_level"] == 9


def test_recommend_assignee_prefers_skilled_available_user(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    """Recommendation ranks candidates by skill match and workload."""
    developer = client.post(
        "/auth/register",
        json={
            "email": "dev@example.com",
            "full_name": "Strong Developer",
            "password": "Developer1",
            "role": "developer",
            "skill_level": 8,
        },
    ).json()
    overloaded = client.post(
        "/auth/register",
        json={
            "email": "busy@example.com",
            "full_name": "Busy Developer",
            "password": "Developer1",
            "role": "developer",
            "skill_level": 8,
        },
    ).json()
    project = client.post(
        "/projects/",
        json={"title": "Mobile backend", "description": "API for mobile app"},
        headers=auth_headers,
    ).json()
    client.post(
        "/tasks/",
        json={
            "title": "Legacy migration",
            "difficulty": 8,
            "estimated_hours": 35,
            "project_id": project["id"],
            "assignee_id": overloaded["id"],
        },
        headers=auth_headers,
    )
    target = client.post(
        "/tasks/",
        json={
            "title": "Payment endpoint",
            "difficulty": 8,
            "estimated_hours": 10,
            "project_id": project["id"],
        },
        headers=auth_headers,
    ).json()

    recommendation = client.post(
        "/tasks/recommend-assignee",
        json={"task_id": target["id"], "candidate_ids": [developer["id"], overloaded["id"]]},
        headers=auth_headers,
    )

    assert recommendation.status_code == 200
    body = recommendation.json()
    assert body["best_candidate"]["user_id"] == developer["id"]
    assert body["candidates"][0]["score"] > body["candidates"][1]["score"]
