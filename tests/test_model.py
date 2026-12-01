import pytest

from ai_saathi.model import FAKE_REPLY, FakeModel, OllamaModel, get_backend


def test_default_backend_is_fake(monkeypatch):
    monkeypatch.delenv("AI_SAATHI_BACKEND", raising=False)
    assert isinstance(get_backend(), FakeModel)


def test_ollama_backend_selected(monkeypatch):
    monkeypatch.setenv("AI_SAATHI_BACKEND", "Ollama")
    monkeypatch.setenv("AI_SAATHI_MODEL", "some-model:1b")
    backend = get_backend()
    assert isinstance(backend, OllamaModel)
    assert backend.name == "some-model:1b"


def test_unknown_backend_rejected(monkeypatch):
    monkeypatch.setenv("AI_SAATHI_BACKEND", "cloud")
    with pytest.raises(ValueError, match="fake' or 'ollama"):
        get_backend()


def test_fake_model_streams_its_labelled_reply():
    text = "".join(FakeModel(delay=0).stream("system", [{"role": "user", "content": "hi"}]))
    assert text.strip() == FAKE_REPLY.strip()
    assert "Practice mode" in text
