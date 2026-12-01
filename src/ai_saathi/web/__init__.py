"""Local web app: the chat page for testers.

Runs only on this laptop (127.0.0.1). Start it with `ai-saathi-web`.
"""
import os
import secrets
import threading
import webbrowser
from dataclasses import dataclass, field
from pathlib import Path

from fastapi import Cookie, FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..chat import ModelUnavailable
from ..model import ChatModel, get_backend
from ..prompts import build_system_prompt

STATIC_DIR = Path(__file__).parent / "static"
COOKIE = "saathi_session"
MAX_MESSAGE_CHARS = 4000
HOST = "127.0.0.1"

# Strict: only this app's own files, no inline script, no external sources (no CDNs, no tracking).
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


@dataclass
class Session:
    history: list[dict] = field(default_factory=list)


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


def create_app(model: ChatModel | None = None) -> FastAPI:
    """Build the app. Tests pass a model; normal use picks it from AI_SAATHI_BACKEND."""
    model = model or get_backend()
    system = build_system_prompt()
    sessions: dict[str, Session] = {}

    app = FastAPI(title="AI Saathi", docs_url=None, redoc_url=None, openapi_url=None)
    # Only answer requests addressed to this machine by name: blocks DNS-rebinding attacks where a
    # website in the same browser tries to reach the local app.
    allowed = ["127.0.0.1", "localhost", "testserver"]  # testserver: FastAPI TestClient
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.update(SECURITY_HEADERS)
        return response

    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @app.post("/api/session")
    def new_session() -> JSONResponse:
        """Start a fresh conversation (also used by "Start over")."""
        sid = secrets.token_urlsafe(24)
        sessions[sid] = Session()
        response = JSONResponse({"model": model.name, "practice": model.name == "fake"})
        response.set_cookie(COOKIE, sid, httponly=True, samesite="strict")
        return response

    @app.post("/api/chat", response_model=None)
    def chat(body: ChatIn, saathi_session: str | None = Cookie(default=None)) -> Response:
        session = sessions.get(saathi_session or "")
        if session is None:
            return JSONResponse({"error": "Please start a new conversation."}, status_code=409)
        message = body.message.strip()
        if not message:
            return JSONResponse({"error": "Please type a message."}, status_code=422)

        history = [*session.history, {"role": "user", "content": message}]
        pieces = model.stream(system, history)
        try:
            # Pull the first piece before replying, so "Ollama is not running" becomes a clear
            # error response instead of a half-sent stream.
            first = next(pieces, "")
        except ModelUnavailable as error:
            return JSONResponse({"error": str(error)}, status_code=503)

        def body_stream():
            parts = [first]
            yield first
            for piece in pieces:
                parts.append(piece)
                yield piece
            # Only a complete exchange enters the history.
            session.history = [*history, {"role": "assistant", "content": "".join(parts)}]

        return StreamingResponse(body_stream(), media_type="text/plain; charset=utf-8")

    return app


def main() -> None:
    """Entry point for `ai-saathi-web`: serve on this laptop only and open the browser."""
    import uvicorn
    from dotenv import load_dotenv

    load_dotenv()
    port = int(os.getenv("AI_SAATHI_PORT") or 8000)
    url = f"http://{HOST}:{port}"
    print(f"AI Saathi is running at {url} (press Ctrl+C to stop)")
    threading.Timer(1.0, webbrowser.open, args=[url]).start()
    uvicorn.run(create_app(), host=HOST, port=port, log_level="warning")
