"""Web app tests with the fake model: no model server needed."""
import pytest
from fastapi.testclient import TestClient

from ai_saathi.chat import ModelUnavailable
from ai_saathi.model import FakeModel
from ai_saathi.web import COOKIE, create_app


class RecordingModel(FakeModel):
    """Fake model that remembers the history it was given."""

    def __init__(self):
        super().__init__(delay=0)
        self.seen: list[list[dict]] = []

    def stream(self, system, history):
        self.seen.append(list(history))
        yield "Hello "
        yield "there"


class DownModel:
    name = "down"

    def stream(self, system, history):
        raise ModelUnavailable("Ollama is not running. Start the Ollama app, then try again.")
        yield  # pragma: no cover  (makes this a generator)


@pytest.fixture
def model():
    return RecordingModel()


@pytest.fixture
def client(model):
    return TestClient(create_app(model))


def start(client):
    res = client.post("/api/session")
    assert res.status_code == 200
    return res


def test_page_and_assets_served_with_security_headers(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "AI Saathi" in page.text
    assert "default-src 'self'" in page.headers["content-security-policy"]
    assert page.headers["x-content-type-options"] == "nosniff"
    for asset in ("/static/app.js", "/static/markdown.js", "/static/app.css"):
        assert client.get(asset).status_code == 200


def test_session_cookie_is_httponly_and_samesite(client):
    cookie = start(client).headers["set-cookie"]
    assert cookie.startswith(f"{COOKIE}=")
    assert "HttpOnly" in cookie
    assert "SameSite=strict" in cookie


def test_session_reports_practice_mode_and_no_consent_by_default(client):
    assert start(client).json() == {"model": "fake", "practice": True, "consent": False}


def test_session_records_consent(client):
    res = client.post("/api/session", json={"consent": True})
    assert res.json()["consent"] is True


def test_fields_endpoint_lists_work_areas(client):
    data = client.get("/api/fields").json()
    ids = [f["id"] for f in data["fields"]]
    assert {"finance", "government", "software", "office"} <= set(ids)
    assert data["other_id"] == "other"
    assert all(f["tasks"] for f in data["fields"])


def test_guided_start_sends_composed_intro(client, model):
    start(client)
    res = client.post(
        "/api/start",
        json={
            "field_id": "government",
            "tasks": ["Drafting official letters", " ", "Maintaining files"],
        },
    )
    assert res.status_code == 200
    assert res.text == "Hello there"
    first = model.seen[0][0]["content"]
    assert first.startswith("I work in a government office.")
    assert "- Drafting official letters\n- Maintaining files" in first


def test_guided_start_other_field_uses_own_words(client, model):
    start(client)
    res = client.post(
        "/api/start", json={"field_id": "other", "other_field": "a hospital", "tasks": ["Rosters"]}
    )
    assert res.status_code == 200
    assert model.seen[0][0]["content"].startswith("I work in a hospital.")


@pytest.mark.parametrize(
    "body",
    [
        {"field_id": "nope", "tasks": ["x"]},
        {"field_id": "finance", "tasks": []},
        {"field_id": "finance", "tasks": ["  "]},
        {"field_id": "other", "other_field": " ", "tasks": ["x"]},
        {"field_id": "finance", "tasks": ["x" * 201]},
        {"field_id": "finance", "tasks": ["x"] * 11},
    ],
)
def test_guided_start_rejects_bad_choices(client, body):
    start(client)
    assert client.post("/api/start", json=body).status_code == 422


def test_guided_start_only_once_per_conversation(client):
    start(client)
    body = {"field_id": "finance", "tasks": ["Reports"]}
    assert client.post("/api/start", json=body).status_code == 200
    assert client.post("/api/start", json=body).status_code == 409


def test_chat_streams_reply_and_keeps_history(client, model):
    start(client)
    first = client.post("/api/chat", json={"message": "I work in finance."})
    assert first.status_code == 200
    assert first.text == "Hello there"
    client.post("/api/chat", json={"message": "Tell me more"})
    assert model.seen[1] == [
        {"role": "user", "content": "I work in finance."},
        {"role": "assistant", "content": "Hello there"},
        {"role": "user", "content": "Tell me more"},
    ]


def test_start_over_resets_history(client, model):
    start(client)
    client.post("/api/chat", json={"message": "first"})
    start(client)
    client.post("/api/chat", json={"message": "second"})
    assert model.seen[-1] == [{"role": "user", "content": "second"}]


def test_chat_without_session_is_refused(client):
    res = client.post("/api/chat", json={"message": "hi"})
    assert res.status_code == 409


@pytest.mark.parametrize("message", ["", "   ", "x" * 4001])
def test_empty_or_oversized_message_rejected(client, message):
    start(client)
    assert client.post("/api/chat", json={"message": message}).status_code == 422


def test_model_down_gives_clear_error():
    client = TestClient(create_app(DownModel()))
    start(client)
    res = client.post("/api/chat", json={"message": "hi"})
    assert res.status_code == 503
    assert "not running" in res.json()["error"]


def test_foreign_host_header_rejected(client):
    """DNS-rebinding guard: requests addressed to another host name are refused."""
    res = client.get("/", headers={"Host": "evil.example"})
    assert res.status_code == 400


def test_api_docs_disabled(client):
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404
