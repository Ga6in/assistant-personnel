from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from api.deps import CallerContext, get_caller_context
from db.accessors import task as task_store
from db.models.task import Task

from conftest import build_app


def make_task(**overrides) -> Task:
    values = {
        "id": uuid4(),
        "owner_id": "user-1",
        "title": "Préparer la réunion",
        "completed": False,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }
    values.update(overrides)
    return Task(**values)


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    app = build_app()
    app.dependency_overrides[get_caller_context] = lambda: CallerContext(
        owner_id="user-1", server_url="", token=""
    )
    return TestClient(app)


def test_list_tasks(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = make_task()

    async def fake_list(owner_id: str) -> list[Task]:
        assert owner_id == "user-1"
        return [task]

    monkeypatch.setattr(task_store, "list_tasks", fake_list)
    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    assert response.json()[0]["title"] == "Préparer la réunion"
    assert "owner_id" not in response.json()[0]


def test_create_task(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = make_task(title="Nouvelle tâche")

    async def fake_create(owner_id: str, title: str) -> Task:
        assert owner_id == "user-1"
        assert title == "Nouvelle tâche"
        return task

    monkeypatch.setattr(task_store, "create_task", fake_create)
    response = client.post("/api/v1/tasks", json={"title": "Nouvelle tâche"})
    assert response.status_code == 201
    assert response.json()["title"] == "Nouvelle tâche"


def test_update_task(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = make_task(completed=True)

    async def fake_update(
        owner_id: str,
        task_id,
        *,
        title: str | None = None,
        completed: bool | None = None,
    ) -> Task | None:
        assert owner_id == "user-1"
        assert task_id == task.id
        assert completed is True
        return task

    monkeypatch.setattr(task_store, "update_task", fake_update)
    response = client.patch(f"/api/v1/tasks/{task.id}", json={"completed": True})
    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_delete_task(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = make_task()

    async def fake_delete(owner_id: str, task_id) -> bool:
        assert owner_id == "user-1"
        assert task_id == task.id
        return True

    monkeypatch.setattr(task_store, "delete_task", fake_delete)
    response = client.delete(f"/api/v1/tasks/{task.id}")
    assert response.status_code == 200
    assert response.json() == {"deleted": True}
