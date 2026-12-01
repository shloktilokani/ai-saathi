# Changelog

All notable changes to this project are recorded here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow `pyproject.toml`.

## [Unreleased]

### Fixed
- Web page froze ("Could not reach AI Saathi") when a reply streamed a table header before its
  divider line: the markdown renderer looped forever. Now covered by a test that renders every
  partial reply.

### Changed
- Runs on a local Ollama model instead of the Claude API (`ollama` client replaces `anthropic`).
  No API key needed; default model `gemma4:12b` (`AI_SAATHI_MODEL` to change). The CLI streams replies.
- The bot replies in the user's language (English, Hindi or Hinglish).

### Added
- Guided start on the web page: consent checkbox (nothing is saved unless ticked), work-area buttons
  (finance, government office, software, office roles, or your own words), tap-to-select example
  tasks from `content/fields.yaml`, and suggested-reply buttons. Typing is always possible.
- Local web app (`ai-saathi-web`, FastAPI + hand-written page): streamed chat replies, Start over,
  large-text layout. Listens on 127.0.0.1 only; host-header check, strict Content-Security-Policy,
  HttpOnly SameSite cookie, no external scripts.
- `ChatModel` interface with a labelled fake model (practice mode) so features can be built and
  tested without a model server; `AI_SAATHI_BACKEND=ollama` switches to the real model.
- `python -m ai_saathi.evals --model <name>` to compare models; transcripts record reply speed.
- Eval cases for a finance professional, a state government employee and a message in Hindi.

### Changed
- Renamed the product to **AI Saathi** (AI साथी, "AI companion"): package `ai_helper` → `ai_saathi`,
  distribution and command `ai-helper` → `ai-saathi`, env var `AI_HELPER_MODEL` → `AI_SAATHI_MODEL`.
  The bot now introduces itself as AI Saathi (system prompt, CLI, eval transcripts).
- README: name meaning, clone steps, contributing workflow.

## [0.1.0] – 2026-12-01 — Initial setup

### Added
- Concept docs (`docs/`), task taxonomy, conversation flow, roadmap and decisions log.
- System prompt v0 (`prompts/system_prompt.md`) with curated worked-example injection.
- First curated role: Junior Software Developer (`content/roles/`).
- CLI chat loop (`python -m ai_helper.cli`, or `ai-helper`).
- Eval runner (`python -m ai_helper.evals`) writing transcripts to `evals/runs/`.
- Tests for content structure and eval cases; ruff lint config.
- Engineering skills library (35 skills) installed from Claude_Skills via `skillpack`.
- Claude Code settings: secrets deny, read-only git, skill routing/drift hooks, project-memory hooks.
- Slash commands `/new-role`, `/review-prompt`, `/run-evals`.
- `.ai/` project memory, `.env.example`, `.gitignore`, `.gitattributes`, CI workflow files.
- GitHub controls: tiered agent permissions for `git`/`gh` (read-only allowed, writes ask,
  irreversible operations denied); workflows pinned to action commit SHAs; Dependabot;
  PR template; CODEOWNERS.
