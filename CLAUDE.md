# AI Saathi — Claude Code project guide

## What this is
An interactive chatbot that helps people (primarily early-career professionals) understand how to use AI in their day-to-day work. Core message: **AI is a support tool, not a replacement.** The bot takes a person's real tasks, classifies them by automation potential, and gives them something concrete to try today.

This is a personal project. Optimise for clarity, honesty and fast learning, not infrastructure.

## Principles (do not violate)
1. **Specific beats generic.** Advice must reference the person's actual tasks, never "AI can help with many things".
2. **Calm and factual.** Reassurance comes from evidence about what AI can and cannot do, not from cheerleading or hype. No minimising of real automation risk.
3. **Honest about limits.** If a task is highly automatable, say so plainly.
4. **Always end with a next action** the user can try in about 10 minutes.
5. **Never invent statistics, studies or sources.** If unsure, say so.

## Task taxonomy
Every task a user describes is classified into exactly one category:

| Category | Meaning |
| --- | --- |
| Automate fully | AI does it end-to-end with light review |
| AI-assisted draft | AI produces a first pass; human refines and decides |
| AI as thinking partner | AI helps explore options; human owns the judgment |
| Human-only (for now) | Needs context, relationships or accountability AI cannot hold |

Details and boundary rules: `docs/taxonomy.md`.

## Conversation flow
Intake (3–4 questions max) → personalised task map → reassurance note → "try this today" prompt. Spec: `docs/conversation-flow.md`.

## Content strategy (hybrid)
- Curated worked examples live in `content/roles/` (target 8–12 tasks per role). They anchor quality.
- The bot reasons live for roles with no curated file, using the taxonomy as scaffolding.
- Live answers that prove good are candidates to be promoted into curated content.
- Starting niche: tech / AI-adjacent roles. First role: Junior Software Developer.

## Repo layout
- `prompts/` — system prompt and prompt fragments (versioned in git; treat as code)
- `content/roles/` — curated role examples, one file each, based on `content/_template.md`
- `content/fields.yaml` — work areas and example tasks for the web app's guided start (`fields.py` validates it and builds the first message)
- `src/ai_saathi/` — Python package: `prompts.py` (loader), `chat.py` (the only place that calls the local Ollama model), `model.py` (`ChatModel` interface: `FakeModel` for building/tests, `OllamaModel`), `web/` (FastAPI app + `static/` page), `cli.py` (terminal chat), `evals.py` (eval runner)
- `evals/` — test conversations, the scoring rubric, and gitignored run transcripts in `evals/runs/`
- `tests/` — structural tests for content, prompts and eval cases (no API calls)
- `docs/` — product brief, taxonomy, conversation flow, roadmap, decisions log
- `.ai/` — project memory: `memory.md` (dated decisions/gotchas), `tasks.md` (live status), `milestones/`
- `.claude/commands/` — `/new-role`, `/review-prompt`, `/run-evals`
- `.claude/skills/` — engineering skills installed by `skillpack` from Claude_Skills; edit only inside `project-tailoring` blocks
- `.claude/settings.json` — secrets deny, read-only git, routing/drift/memory hooks

## Commands
- Install: `pip install -e ".[dev]"` (editable install is required: `prompts.py` reads `prompts/` and `content/` from the repo)
- Run web app: `ai-saathi-web` (http://127.0.0.1:8000; `AI_SAATHI_BACKEND=fake|ollama`, default `fake` until the real model is integrated at the end of v1)
- Run terminal chat: `python -m ai_saathi.cli` (or `ai-saathi`; always the real model)
- Tests: `pytest`
- Lint: `ruff check .`
- Evals: `python -m ai_saathi.evals` (`--list`, `--case ID`); score with `/run-evals`
- Model: a local Ollama model (default `gemma4:12b`; `ollama pull <model>` first). Optional `.env` (from `.env.example`) sets `AI_SAATHI_MODEL` / `OLLAMA_HOST`. Never read or commit `.env`.
- Compare models: `python -m ai_saathi.evals --model <name>`.
- Git/GitHub permissions (`.claude/settings.json`): read-only `git`/`gh` commands run freely; every command that changes anything (local or remote, including all `gh api`) asks the user first; force-push, `reset --hard`, `git clean`, history rewrites, `gh repo delete`, `gh api` DELETE and token display are denied outright.
- Commits and PRs carry no Claude attribution lines (no `Co-Authored-By`, no "Generated with" footer).
- Branches: one short-lived branch per task from `main` (`feat/…`, `fix/…`, `docs/…`), PR into protected `main`, squash merge; no long-lived `dev`.

## Conventions
- Python 3.11+, type hints, small functions. Web UI: a small FastAPI app with hand-written HTML/CSS/JS, no build step and no external CDNs (decided 2026-12-01 for testing with real people). Bound to 127.0.0.1 only.
- The bot replies in the user's language (English, Hindi or Hinglish); keep the four categories identical in every language.
- Any change to `prompts/` must be followed by a run of the eval cases in `evals/` (see `/run-evals`).
- Content files must contain all four taxonomy sections; `pytest` enforces this.
- Record meaningful product decisions in `docs/decisions.md` (short ADR style).
- Prefer plan-first: for anything beyond a small edit, propose a plan and wait for approval.

## Open decisions (resolve before building a UI)
1. Does the tone and structure of the Junior Software Developer example feel right?
2. Draft 2–3 more roles first, or start prototyping with one role as the seed?
3. Later (v2, not now): web UI, and whether to move to a multi-agent setup (intake / mapping / myth-check).

Keep `docs/decisions.md` updated as these get answered.

<!-- BEGIN skillpack (generated; edit outside this block; re-run skillpack to refresh) -->
## Engineering skills library

Skills live in `.claude/skills/` and are listed to you automatically.

1. **Route first.** For any non-trivial task, read `.claude/skills/_orchestrator/SKILL.md` and apply its 3-signal routing (task keywords, files touched, detected stack): load a skill when 2 of 3 signals point to it.
2. **Always apply the constitution:** `agent-operating-principles` (investigate before building; evidence over recall) and `agent-verification-and-guardrails` (observed red-to-green tests; a *not verified* section in every completion report; permission tiers).
3. **Non-negotiable:** `codebase-security-auditor` applies on any single signal. Secrets, credentials, PII, and proprietary code never leave the machine without the user's explicit, specific confirmation.
4. **When several skills apply,** weigh them internally and give one synthesized answer. Tiebreak: production safety/data integrity > user-facing correctness > security hardening > performance > convenience.
5. **Ask before Red-tier actions:** merges to main, production deploys, schema migrations, live-database writes, deleting data, IAM/secret changes, public contract changes. Never weaken or delete tests to get green.
6. **Project tailoring** lives only between `<!-- project-tailoring:begin -->` and `<!-- project-tailoring:end -->` at the end of a SKILL.md, or in the skill's `project/` folder. `skillpack` preserves both when it updates skills.

<!-- END skillpack -->
