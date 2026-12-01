# Decisions log

Format: date — decision — reason.

- Format is an interactive chatbot, not a content library or workshop — personalised, concrete advice.
- Reassurance tone is calm and factual — evidence builds more trust than cheerleading.
- Start with tech / AI-adjacent roles — most direct way to validate advice.
- Hybrid content strategy: curated examples per initial role, live reasoning with the taxonomy as fallback.
- Concept is refined before building a prototype — no UI yet.
- Four-category taxonomy used as the working draft — to be tested and refined.
- 2026-12-01 — Engineering setup follows the Claude_Skills library (35 curated skills, `.ai/` memory, read-only agent git) — consistent agent behaviour across projects; details in `.ai/milestones/2026-12-01-initial-setup.md`.
- 2026-12-01 — Evals are collected by a script and scored against the rubric afterwards — keeps transcripts reproducible and scoring reviewable.
- 2026-12-01 — Product renamed to AI Saathi (AI साथी, "AI companion"), matching the GitHub repo — a Hindi, AI-related name that states the product's message: AI as a companion, not a replacement.
- 2026-12-01 — Goal is real use and adoption of AI, starting with two testers: a finance professional and a state government employee — the people the product is for, not a demo audience.
- 2026-12-01 — Run on a local Ollama model, Ollama only (Claude API path removed) — no API key or per-message cost, and testers' conversations never leave the laptop. Default model chosen by a measured comparison (see `.ai/milestones/`), not by reputation.
- 2026-12-01 — Reply in the user's language (English, Hindi or Hinglish), same four categories in every language — the first testers may prefer Hindi.
- 2026-12-01 — A local web app (FastAPI + hand-written HTML), overriding "no framework until the CLI is tested" — non-technical testers cannot be expected to use a terminal. Gradio was considered first but dropped once v1 grew to a guided start, a printable summary card, feedback and a review page.
- 2026-12-01 — v1 scope: guided chat (tap-to-answer field and task choices, typing always allowed), saveable summary card, 3-question feedback, private review page; English interface; laptop browser only; per-session consent before anything is saved. The real model is integrated last; features are built against a fake model.

## Open
- Review of the Junior Software Developer example (tone and structure).
- ~~More roles before prototype, or prototype now with one role as seed.~~ Resolved 2026-12-01: prototype now; write curated roles for the testers' jobs after their first sessions.
