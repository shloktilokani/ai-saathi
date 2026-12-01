# Project memory

Append dated entries; supersede old ones explicitly rather than rewriting them.

## 2026-12-01 — Initial setup
- Engineering skills come from the Claude_Skills master (`/Users/shloktilokani/Projects/Claude_Skills`)
  via `python3 tools/skillpack install|check|update --target <this repo>`. A curated 35-skill subset
  is installed and remembered in `.claude/skills/.skillpack-manifest.json`; excluded on purpose:
  GCP, database, frontend/mobile, ops/SRE, data/ML-ops. Project facts go only in tailoring blocks
  (see `_orchestrator`'s block). Never edit a skill outside its tailoring block.
- The user does all git and GitHub work. Agent git is read-only by `.claude/settings.json`. The repo
  was `git init`-ed locally with no commits and no remote.
- `ANTHROPIC_API_KEY` lives in `.env`, which agents are denied from reading. Tests make no API calls.
- Evals: `python -m ai_helper.evals` writes transcripts to `evals/runs/<UTC timestamp>/`, which is
  gitignored; scoring against `evals/rubric.md` is done afterwards (`/run-evals`).
- `prompts.py` finds `prompts/` and `content/` relative to the source tree (`parents[2]`), so the
  package must be installed editable (`pip install -e`). A non-editable install would not find them.
- Gotcha: a permission deny rule `Read(.env.*)` also matches `.env.example` and beats any allow
  rule. Deny explicit variants (`.env.local`, `.env.production`, ...) instead.
- Package name is `ai_helper`; folder is `AI_Adapter`. Rename left undecided.

## 2026-12-01 — GitHub controls (supersedes "agent git is read-only" above)
- Agent git/gh access is now tiered: read-only allowed; all writes ask (local ones too); irreversible
  operations and token display denied. Rules live in `.claude/settings.json`; summary in the
  `github-operations` tailoring block.
- Attribution policy: no Claude attribution in commits or PRs (user decision).
- Gotchas: `ask` beats `allow`, so a catch-all `ask: Bash(gh *)` would also prompt read-only
  commands. Unlisted commands in auto mode may run without a prompt, so writes are listed explicitly.
  `git branch <name>` and `git config <key> <value>` are not listed (patterns would also catch the
  read-only forms); create branches with `git switch -c`, which asks.
- GitHub repo: `shloktilokani/ai-saathi` (public). "AI Saathi" (AI साथी, "AI companion") was chosen
  by the user for the repo; the product/package name `ai_helper` is unchanged for now.
- `main` protection: PR required with 0 approvals (a solo owner cannot approve their own PR),
  required status checks, linear history, no force-push or deletion, enforced for admins.
- Repo security (2026-12-01): secret scanning and repo-level push protection were already on by
  default (free for public repos); private vulnerability reporting enabled. Paid GitHub Secret
  Protection / Code Security are not used (they need a Team or Enterprise plan).
- Local development happens on `dev`; changes reach the protected `main` only through a PR.
- Branch flow: `dev` → `main` PRs use rebase merge; auto-delete of merged branches is off so `dev`
  is kept. Details in the `github-operations` tailoring block.

## 2026-12-01 — Branch flow (supersedes the `dev` entries above)
- Short-lived branches per task (`feat/…`, `fix/…`, `docs/…`) from `main`, PR, squash merge,
  auto-delete on. The long-lived `dev` branch was removed after PR #1.
- Why: GitHub rebase merge also rewrites commit IDs (only content is preserved), so `dev` diverged
  from `main` immediately after PR #1 and could only be realigned with a force-push, which is denied.
- Gotcha: `git fetch origin main:main` matches the allowed `git fetch*` rule but writes the local
  `main` ref; use `git switch main` + `git pull --ff-only` (both ask) instead.

## 2026-12-01 — Renamed to AI Saathi (supersedes the `ai_helper` names above)
- Product/bot: AI Saathi. Package `ai_saathi` (`src/ai_saathi/`), distribution and command
  `ai-saathi`, env var `AI_SAATHI_MODEL`. Evals: `python -m ai_saathi.evals`.
- Earlier entries, the 0.1.0 changelog entry and the initial-setup milestone keep the old names on
  purpose (they are history). Local folder is still `AI_Adapter`; a fresh clone is `ai-saathi`.
- After renaming a package in an editable install: `pip uninstall ai-helper`, delete the stale
  `src/ai_helper.egg-info`, then `pip install -e ".[dev]"`.

## 2026-12-01 — Local model (supersedes the Claude API / ANTHROPIC_API_KEY notes above)
- Model runs locally via Ollama (`ollama` Python client, `chat.py` only). No API key. `think=False`
  on every request (safe even for models without a thinking mode, verified on llama3.2);
  `num_ctx=16384` because Ollama's default context is smaller than a full conversation.
- Laptop: Apple M5 Pro, 24 GB unified memory, 16-core GPU. macOS lets the GPU use ~16 GB, so
  models over ~14 GB download size (gemma4:26b/31b, qwen3.8:27b, qwen3:30b) don't fit.
  Measured: qwen3:8b ~29 tok/s output, ~620 tok/s prompt; system prompt ~1k tokens.
- First testers: user's father (finance) and mother (state government employee); goal is real
  adoption. Bot replies in the user's language. UI: local FastAPI web app
  (Gradio dropped; see `docs/decisions.md`). Full v1 plan: guided start, summary card, feedback,
  review page, real model last.

## 2026-12-01 — Web app skeleton
- `model.py`: `ChatModel` protocol; `FakeModel` (canned reply in `fake_reply.md`, labelled "Practice
  mode") and `OllamaModel` (wraps `chat.stream`). `AI_SAATHI_BACKEND` picks; default `fake` until the
  real-model milestone. CLI and evals still call `chat.py` directly (always the real model).
- `web/__init__.py`: `create_app(model)` (tests inject a model). Sessions in memory, keyed by an
  HttpOnly SameSite=strict cookie. The first model chunk is pulled before responding so
  `ModelUnavailable` becomes a 503 JSON error, not a broken stream. History is updated only after a
  complete reply.
- Security for a localhost app: bind 127.0.0.1; TrustedHostMiddleware (DNS rebinding); strict CSP
  (no inline script, no external sources) so all JS lives in `web/static/*.js`; API docs disabled.
- `web/static/markdown.js` escapes all text before adding markup (tested with node: injected
  script/img/iframe come out as text; tables and Hindi render).

## 2026-12-01 — Guided start, and two front-end gotchas
- Guided start: `/api/fields` (from `content/fields.yaml`, validated by `fields.load_fields`),
  `/api/start` composes the first message with `fields.compose_intro` ("I work in X. The tasks
  that take most of my week are: - …") so the bot can skip intake. Consent is stored on the session
  (`Session.consent`) for the storage milestone. Don't name a dataclass attribute `field`: it
  shadows `dataclasses.field` inside the class.
- Gotcha: the page re-renders markdown on every streamed chunk, so the renderer must handle any
  prefix. A table header before its divider caused an endless loop (out of memory). Fixed; the
  test in `tests/test_markdown_js.py` renders every prefix of the fake reply.
- Gotcha: CSS `display: flex/grid` beats the browser's `[hidden]` rule; `app.css` forces
  `[hidden] { display: none !important; }`.
- Browser testing without installing anything: Playwright's cached headless Chromium at
  `~/Library/Caches/ms-playwright/chromium_headless_shell-1254/…/chrome-headless-shell`, driven by
  Node 26's built-in WebSocket over the DevTools protocol (no Chrome installed on this Mac).
