# Tasks

Living status — update in place. Roadmap context: `docs/roadmap.md`.

## In flight
- (none) — GitHub setup finished 2026-12-01: `shloktilokani/ai-saathi`, `main` protected.
  From now on every change goes through a branch (`git switch -c …`) and a PR.

## Next
- Run `/run-evals` after the AI Saathi rename (the system prompt changed: bot name only).
- Review tone and structure of the Junior Software Developer example (Milestone 0).
- Decide: draft 2–3 more roles first, or prototype now with one role (Milestone 0).
- First real eval run with `/run-evals` and record the baseline (Milestone 1).
- Expand `evals/cases.yaml` from 7 to 10 cases (Milestone 1).
- Test the CLI with 5–10 real people (Milestone 1).

## Blocked / waiting on the user
- Create `.env` from `.env.example` with `ANTHROPIC_API_KEY` (needed for CLI and evals).
  If `.env` sets `AI_HELPER_MODEL`, rename it to `AI_SAATHI_MODEL`.
