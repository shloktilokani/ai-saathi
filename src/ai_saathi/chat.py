"""Single place that talks to the language model, a local Ollama server.

Shared by the CLI, the web UI and the eval runner. Everything stays on this machine: no API key,
and no conversation leaves the laptop.
"""
import os
import time
from collections.abc import Iterator
from dataclasses import dataclass

from ollama import Client, ResponseError

# Provisional default until the model comparison (evals with --model) picks one.
DEFAULT_MODEL = "gemma4:12b"
# The system prompt is ~1k tokens and a full conversation a few thousand more. Ollama's own default
# context is smaller and would silently drop the start of the system prompt in long chats.
NUM_CTX = 16384


class ModelUnavailable(RuntimeError):
    """Ollama is not running, or the requested model has not been downloaded."""


@dataclass
class Reply:
    text: str
    seconds: float  # wall-clock time for the whole reply, including model load
    output_tokens: int
    tokens_per_second: float


def get_model() -> str:
    """Model from AI_SAATHI_MODEL, falling back to the default when unset or empty."""
    return os.getenv("AI_SAATHI_MODEL") or DEFAULT_MODEL


def get_client() -> Client:
    """Client for the local Ollama server (honours OLLAMA_HOST if set)."""
    return Client()


def build_request(model: str, system: str, history: list[dict]) -> dict:
    """Arguments for Client.chat. Thinking is off: it slows replies and adds little here."""
    return {
        "model": model,
        "messages": [{"role": "system", "content": system}, *history],
        "think": False,
        "options": {"num_ctx": NUM_CTX},
    }


def _unavailable(error: Exception, model: str) -> ModelUnavailable:
    if isinstance(error, ResponseError) and error.status_code == 404:
        return ModelUnavailable(f"The model '{model}' is not downloaded. Run: ollama pull {model}")
    return ModelUnavailable("Ollama is not running. Start the Ollama app, then try again.")


def send(client: Client, model: str, system: str, history: list[dict]) -> Reply:
    """Send the conversation so far and return the full reply with timing stats."""
    start = time.perf_counter()
    try:
        response = client.chat(**build_request(model, system, history))
    except (ConnectionError, ResponseError) as error:
        raise _unavailable(error, model) from error
    seconds = time.perf_counter() - start
    tokens = response.eval_count or 0
    rate = tokens / (response.eval_duration / 1e9) if response.eval_duration else 0.0
    return Reply(response.message.content or "", seconds, tokens, rate)


def stream(client: Client, model: str, system: str, history: list[dict]) -> Iterator[str]:
    """Yield the reply piece by piece as the model writes it."""
    try:
        for chunk in client.chat(**build_request(model, system, history), stream=True):
            if chunk.message.content:
                yield chunk.message.content
    except (ConnectionError, ResponseError) as error:
        raise _unavailable(error, model) from error
