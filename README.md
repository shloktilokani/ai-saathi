# AI Saathi (AI साथी)

*Saathi* (साथी) is Hindi for "companion". AI Saathi is an interactive chatbot that helps people
understand how to use AI in their day-to-day work: as a companion that supports them, not a
replacement.

## Status
Concept refined; scaffolding in place. First seed role: Junior Software Developer. No UI yet — a CLI prototype is included for testing the conversation with real people.

## Quick start
```bash
git clone https://github.com/shloktilokani/ai-saathi.git && cd ai-saathi
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
ollama pull gemma4:12b         # the local model (install Ollama first: https://ollama.com)
python -m ai_saathi.cli        # or: ai-saathi
pytest
ruff check .
python -m ai_saathi.evals      # run eval cases; transcripts go to evals/runs/ (--list, --case ID)
```

AI Saathi runs entirely on your machine with a local [Ollama](https://ollama.com) model: no API key,
no cost per message, and conversations never leave the laptop. To use a different model, copy
`.env.example` to `.env` and set `AI_SAATHI_MODEL`. It replies in the language you write in
(English, Hindi or Hinglish).

## How it works
1. **Intake** — role, a typical week, and what the person has tried with AI.
2. **Task map** — each task classified: Automate fully / AI-assisted draft / AI as thinking partner / Human-only (for now).
3. **Reassurance note** — calm, factual, evidence-led.
4. **Try today** — one concrete prompt or workflow to test in ~10 minutes.

See `docs/` for the product brief, taxonomy and roadmap.

## Where things are

| Path | What it is |
|---|---|
| `src/ai_saathi/` | Package: `prompts.py` (prompt loader), `chat.py` (API call), `cli.py` (chat loop), `evals.py` (eval runner) |
| `prompts/` | System prompt — treat as code; re-run evals after any change |
| `content/roles/` | Curated role examples, one per file, from `content/_template.md` |
| `evals/` | `cases.yaml`, `rubric.md`, and local run transcripts in `runs/` (gitignored) |
| `tests/` | Content structure and eval-case tests (no API calls) |
| `docs/` | Product brief, taxonomy, conversation flow, roadmap, decisions log |
| `.ai/` | Project memory for humans and agents: `memory.md`, `tasks.md`, `milestones/` |
| `.claude/` | Claude Code settings, hooks, slash commands, and installed skills |
| `.github/` | CI and security workflows (actions pinned to commit SHAs), Dependabot, PR template, CODEOWNERS |
| `CHANGELOG.md` | What changed |

## Contributing
`main` is protected: every change goes through a pull request, and the `test`, actionlint and
gitleaks checks must pass.

1. Branch from an up-to-date `main`: `git switch -c feat/<short-name>` (or `fix/…`, `docs/…`).
2. Open a PR into `main` and fill in the template.
3. **Squash and merge**. GitHub deletes the branch; delete your local copy with `git branch -D`.

## Using Claude Code
From the repository root:
```bash
claude
```
Then try: `Read CLAUDE.md and docs/roadmap.md, then propose a plan for Milestone 1.`

Useful slash commands: `/new-role <role name>`, `/review-prompt`, `/run-evals`.

Engineering skills in `.claude/skills/` are installed from the Claude_Skills master library. Edit a
skill only inside its `project-tailoring` block. From the Claude_Skills clone:

```bash
python3 tools/skillpack check  --target /path/to/ai-saathi   # drift report (read-only)
python3 tools/skillpack update --target /path/to/ai-saathi   # pull updates, keep tailoring
```
