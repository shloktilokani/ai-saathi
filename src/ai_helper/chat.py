"""Single place that talks to the Claude API, shared by the CLI and the eval runner."""
import os

from anthropic import Anthropic

DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_TOKENS = 1500


def get_model() -> str:
    """Model from AI_HELPER_MODEL, falling back to the default when unset or empty."""
    return os.getenv("AI_HELPER_MODEL") or DEFAULT_MODEL


def send(client: Anthropic, model: str, system: str, history: list[dict]) -> str:
    """Send the conversation so far and return the assistant's text reply."""
    response = client.messages.create(
        model=model, max_tokens=MAX_TOKENS, system=system, messages=history
    )
    return "".join(b.text for b in response.content if b.type == "text")
