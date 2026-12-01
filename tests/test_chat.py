"""chat.py tests with a fake Ollama client: no model server needed."""
from types import SimpleNamespace

import pytest
from ollama import ResponseError

from ai_saathi.chat import NUM_CTX, ModelUnavailable, build_request, get_model, send, stream


class FakeClient:
    def __init__(self, error: Exception | None = None):
        self.error = error
        self.calls: list[dict] = []

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        if kwargs.get("stream"):
            pieces = ["Hel", "", "lo"]
            return iter(SimpleNamespace(message=SimpleNamespace(content=p)) for p in pieces)
        return SimpleNamespace(
            message=SimpleNamespace(content="Hello"), eval_count=10, eval_duration=500_000_000
        )


HISTORY = [{"role": "user", "content": "hi"}]


def test_request_has_system_prompt_context_and_no_thinking():
    req = build_request("m", "SYSTEM", HISTORY)
    assert req["model"] == "m"
    assert req["messages"][0] == {"role": "system", "content": "SYSTEM"}
    assert req["messages"][1:] == HISTORY
    assert req["think"] is False
    assert req["options"]["num_ctx"] == NUM_CTX


def test_send_returns_text_and_speed():
    reply = send(FakeClient(), "m", "S", HISTORY)
    assert reply.text == "Hello"
    assert reply.output_tokens == 10
    assert reply.tokens_per_second == pytest.approx(20.0)


def test_stream_yields_non_empty_pieces():
    client = FakeClient()
    assert list(stream(client, "m", "S", HISTORY)) == ["Hel", "lo"]
    assert client.calls[0]["stream"] is True


def test_missing_model_gives_pull_instruction():
    client = FakeClient(ResponseError("model 'x' not found", 404))
    with pytest.raises(ModelUnavailable, match="ollama pull x"):
        send(client, "x", "S", HISTORY)


def test_server_down_gives_plain_message():
    with pytest.raises(ModelUnavailable, match="not running"):
        list(stream(FakeClient(ConnectionError("refused")), "m", "S", HISTORY))


def test_model_env_override(monkeypatch):
    monkeypatch.setenv("AI_SAATHI_MODEL", "qwen3.5:9b")
    assert get_model() == "qwen3.5:9b"
    monkeypatch.setenv("AI_SAATHI_MODEL", "")
    assert get_model() == "gemma4:12b"
