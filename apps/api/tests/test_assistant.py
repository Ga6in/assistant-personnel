import pytest
from fastapi.testclient import TestClient
from mistralai import agents

from api.deps import CallerContext, get_caller_context
from api.routers.api.v1 import assistant as assistant_module

from conftest import build_app


class FakeSession:
    async def run(self, message: str):
        assert message == "Bonjour"
        return agents.Completed(
            session_id="session-1",
            turn_id="turn-1",
            cursor="cursor-1",
            text="Bonjour ! Que pouvez-vous faire ?",
            output=None,
        )


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    app = build_app()
    app.dependency_overrides[get_caller_context] = lambda: CallerContext(
        owner_id="user-1", server_url="", token=""
    )

    async def fake_get_session(owner_id: str) -> FakeSession:
        assert owner_id == "user-1"
        return FakeSession()

    monkeypatch.setattr(assistant_module, "get_session", fake_get_session)
    return TestClient(app)


def test_chat_with_assistant(client: TestClient) -> None:
    response = client.post("/api/v1/assistant", json={"message": "Bonjour"})
    assert response.status_code == 200
    assert response.json() == {"response": "Bonjour ! Que pouvez-vous faire ?"}
