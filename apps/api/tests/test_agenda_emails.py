from typing import Any

import pytest
from fastapi.testclient import TestClient

from api.deps import CallerContext, get_caller_context
from api.routers.api.v1 import agenda as agenda_module
from api.routers.api.v1 import emails as emails_module

from conftest import build_app


@pytest.fixture
def client() -> TestClient:
    app = build_app()
    app.dependency_overrides[get_caller_context] = lambda: CallerContext(
        owner_id="user-1", server_url="", token=""
    )
    return TestClient(app)


def test_list_agenda(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, Any]] = []

    async def fake_call(client, *, connector: str, tool: str, arguments: dict[str, Any]):
        calls.append({"connector": connector, "tool": tool, "arguments": arguments})
        return {
            "events": [
                {
                    "id": "event-1",
                    "summary": "Réunion",
                    "start": {"dateTime": "2026-12-28T09:00:00Z"},
                    "end": {"dateTime": "2026-12-28T10:00:00Z"},
                    "htmlLink": "https://calendar.google.com/event",
                }
            ]
        }

    monkeypatch.setattr(agenda_module, "call_connector", fake_call)
    response = client.get("/api/v1/agenda", params={"timeZone": "Europe/Paris"})
    assert response.status_code == 200
    assert response.json()["events"][0]["summary"] == "Réunion"
    assert response.json()["events"][0]["start"]["dateTime"] == "2026-12-28T09:00:00Z"
    assert calls[0]["connector"] == "google_calendar"
    assert calls[0]["tool"] == "list_events"
    assert calls[0]["arguments"]["timeZone"] == "Europe/Paris"


def test_create_agenda_event(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, Any]] = []

    async def fake_call(client, *, connector: str, tool: str, arguments: dict[str, Any]):
        calls.append({"connector": connector, "tool": tool, "arguments": arguments})
        return {
            "id": "event-2",
            "summary": arguments["summary"],
            "start": {"dateTime": arguments["startTime"]},
            "end": {"dateTime": arguments["endTime"]},
        }

    monkeypatch.setattr(agenda_module, "call_connector", fake_call)
    response = client.post(
        "/api/v1/agenda",
        json={
            "summary": "Déjeuner",
            "startTime": "2026-12-28T12:00:00Z",
            "endTime": "2026-12-28T13:00:00Z",
            "timeZone": "Europe/Paris",
        },
    )
    assert response.status_code == 201
    assert response.json()["id"] == "event-2"
    assert calls[0]["tool"] == "create_event"
    assert calls[0]["arguments"]["summary"] == "Déjeuner"


def test_update_agenda_event(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[dict[str, Any]] = []

    async def fake_call(client, *, connector: str, tool: str, arguments: dict[str, Any]):
        calls.append({"connector": connector, "tool": tool, "arguments": arguments})
        return {
            "id": arguments["eventId"],
            "summary": arguments["summary"],
            "start": {"dateTime": "2026-12-28T09:00:00Z"},
            "end": {"dateTime": "2026-12-28T10:00:00Z"},
        }

    monkeypatch.setattr(agenda_module, "call_connector", fake_call)
    response = client.patch(
        "/api/v1/agenda/event-1", json={"summary": "Réunion déplacée"}
    )
    assert response.status_code == 200
    assert response.json()["summary"] == "Réunion déplacée"
    assert calls[0]["tool"] == "update_event"
    assert calls[0]["arguments"]["eventId"] == "event-1"


def test_list_emails_uses_latest_message(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def fake_call(client, *, connector: str, tool: str, arguments: dict[str, Any]):
        assert connector == "gmail"
        assert tool == "search_threads"
        assert arguments["query"] == "in:inbox"
        return {
            "threads": [
                {
                    "id": "thread-1",
                    "messages": [
                        {"sender": "ancien@example.com", "subject": "Ancien"},
                        {
                            "sender": "nouveau@example.com",
                            "subject": "Sujet important",
                            "date": "2026-12-28T08:00:00Z",
                        },
                    ],
                }
            ]
        }

    monkeypatch.setattr(emails_module, "call_connector", fake_call)
    response = client.get("/api/v1/emails")
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": "thread-1",
            "sender": "nouveau@example.com",
            "subject": "Sujet important",
            "date": "2026-12-28T08:00:00Z",
        }
    ]
