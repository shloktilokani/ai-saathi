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
from ..fields import MAX_TASKS, MAX_TEXT, OTHER_ID, compose_intro, load_fields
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
    consent: bool = False  # saving is allowed only when the person ticked the box (used from M4)
    work_area: str | None = None  # work area label from the guided start, if used
    history: list[dict] = field(default_factory=list)


class SessionIn(BaseModel):
    consent: bool = False


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


class StartIn(BaseModel):
    field_id: str = Field(min_length=1, max_length=50)
    other_field: str = Field(default="", max_length=MAX_TEXT)  # only for field_id "other"
    tasks: list[str] = Field(default_factory=list, max_length=MAX_TASKS)


def create_app(model: ChatModel | None = None) -> FastAPI:
    """Build the app. Tests pass a model; normal use picks it from AI_SAATHI_BACKEND."""
    model = model or get_backend()
    system = build_system_prompt()
    fields = {f["id"]: f for f in load_fields()}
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

    @app.get("/api/fields")
    def list_fields() -> JSONResponse:
        """Work areas and example tasks for the guided start."""
        items = [
            {"id": f["id"], "label": f["label"], "intro": f["intro"], "tasks": f["tasks"]}
            for f in fields.values()
        ]
        return JSONResponse({"fields": items, "other_id": OTHER_ID})

    @app.post("/api/session")
    def new_session(body: SessionIn | None = None) -> JSONResponse:
        """Start a fresh conversation (also used by "Start over")."""
        sid = secrets.token_urlsafe(24)
        consent = bool(body and body.consent)
        sessions[sid] = Session(consent=consent)
        response = JSONResponse(
            {"model": model.name, "practice": model.name == "fake", "consent": consent}
        )
        response.set_cookie(COOKIE, sid, httponly=True, samesite="strict")
        return response

    def reply(session: Session, message: str) -> Response:
        """Stream the model's reply to `message`; history is updated only once it completes."""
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
            session.history = [*history, {"role": "assistant", "content": "".join(parts)}]

        return StreamingResponse(body_stream(), media_type="text/plain; charset=utf-8")

    def error(message: str, status: int) -> JSONResponse:
        return JSONResponse({"error": message}, status_code=status)

    @app.post("/api/start", response_model=None)
    def guided_start(body: StartIn, saathi_session: str | None = Cookie(default=None)) -> Response:
        """Turn the guided choices (work area + tasks) into the first message of the chat."""
        session = sessions.get(saathi_session or "")
        if session is None:
            return error("Please start a new conversation.", 409)
        if session.history:
            return error("This conversation has already started.", 409)
        if body.field_id == OTHER_ID:
            work_area = body.other_field.strip()
            if not work_area:
                return error("Please write what kind of work you do.", 422)
        elif body.field_id in fields:
            work_area = fields[body.field_id]["intro"]
        else:
            return error("Unknown work area.", 422)
        tasks = [t.strip() for t in body.tasks if t.strip()]
        if not tasks:
            return error("Please choose or write at least one task.", 422)
        if any(len(t) > MAX_TEXT for t in tasks):
            return error(f"Please keep each task under {MAX_TEXT} characters.", 422)
        session.work_area = (
            work_area if body.field_id == OTHER_ID else fields[body.field_id]["label"]
        )
        return reply(session, compose_intro(work_area, tasks))

    @app.post("/api/chat", response_model=None)
    def chat(body: ChatIn, saathi_session: str | None = Cookie(default=None)) -> Response:
        session = sessions.get(saathi_session or "")
        if session is None:
            return error("Please start a new conversation.", 409)
        message = body.message.strip()
        if not message:
            return error("Please type a message.", 422)
        return reply(session, message)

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
