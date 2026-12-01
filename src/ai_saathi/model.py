"""The model behind the web app: one small interface, two implementations.

- FakeModel: canned replies, so every feature can be built and tested without a model server.
- OllamaModel: the real local model, through chat.py.

AI_SAATHI_BACKEND picks one: "fake" (default while v1 is being built) or "ollama".
"""
import os
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Protocol

from .chat import get_client, get_model, stream

# Canned reply kept in a markdown file: table rows are too long for code lines.
FAKE_REPLY = (Path(__file__).parent / "fake_reply.md").read_text(encoding="utf-8")


class ChatModel(Protocol):
    name: str

    def stream(self, system: str, history: list[dict]) -> Iterator[str]:
        """Yield the reply to the conversation so far, piece by piece."""
        ...


class FakeModel:
    """Canned, clearly labelled replies. `delay` makes streaming visible in the browser."""

    name = "fake"

    def __init__(self, delay: float = 0.02):
        self.delay = delay

    def stream(self, system: str, history: list[dict]) -> Iterator[str]:
        for word in FAKE_REPLY.split(" "):
            if self.delay:
                time.sleep(self.delay)
            yield word + " "


class OllamaModel:
    """The real local model."""

    def __init__(self, model: str | None = None):
        self.name = model or get_model()
        self._client = get_client()

    def stream(self, system: str, history: list[dict]) -> Iterator[str]:
        return stream(self._client, self.name, system, history)


def get_backend() -> ChatModel:
    """The model selected by AI_SAATHI_BACKEND."""
    backend = (os.getenv("AI_SAATHI_BACKEND") or "fake").strip().lower()
    if backend == "fake":
        return FakeModel()
    if backend == "ollama":
        return OllamaModel()
    raise ValueError(f"AI_SAATHI_BACKEND must be 'fake' or 'ollama', not '{backend}'")
