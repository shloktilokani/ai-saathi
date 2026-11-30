# 2026-12-01 — Initial setup

## What shipped
- Claude_Skills library installed (35 curated skills) with `skillpack`; orchestrator tailored.
- `.claude/`: settings (secrets deny, read-only git, routing/drift/memory hooks), hooks, slash
  commands `/new-role`, `/review-prompt`, `/run-evals`.
- Eval runner `python -m ai_helper.evals`; shared API call in `ai_helper/chat.py`.
- `.gitignore`, `.gitattributes`, `CHANGELOG.md`, ruff config, CI workflows (`ci.yml`, `security.yml`).
- `.ai/` memory layer; README/CLAUDE.md updated to match the real layout.

## Why this way
- Existing layout (`prompts/`, `content/`, `evals/`, `docs/`, `src/`) was already clean and is what
  `prompts.py` relies on, so it was kept; the setup added what docs promised but did not exist.
- Curated skills rather than all 71: routing noise from irrelevant skills (GCP, DB, mobile) costs
  more than re-adding one later with `--skills`.

## Alternatives rejected
- Moving `prompts/` and `content/` into package data: a bigger change than an initial setup needs,
  and these files are edited by people, not shipped yet.
- Installing all skills, or only core + process skills.

## Follow-ups
- Pin action SHAs in `.github/workflows/*.yml` before the first push.
- Decide whether to rename the folder or package (`AI_Adapter` vs `ai_helper`).
