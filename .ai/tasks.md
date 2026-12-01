# Tasks

Living status — update in place. Roadmap context: `docs/roadmap.md`.

## In flight — v1 web app (real model last; fake model until then)
- [x] Web skeleton: FastAPI app, `ai-saathi-web`, fake/real model interface, streamed chat page.
- [ ] Guided start: consent checkbox, field and task buttons (`content/fields.yaml`), suggested replies.
- [ ] Summary card: structured summary (JSON schema), copy prompt, print / save as PDF.
- [ ] Feedback + review page: SQLite store gated on consent, 3 questions, `/review`, delete.
- [ ] Real model: download `gemma4:12b` + `qwen3.5:9b`, 3-model comparison, prompt fix (skip intake
      when role and tasks are given; one question at a time), set default, switch backend to ollama.

## Next (after v1)
- Sessions with the first testers (finance; state government).
- Curated roles for their two fields, each confirmed by that tester (`validated_by`).
- Review tone and structure of the Junior Software Developer example.

## Blocked / waiting on the user
- Plug the laptop in for model comparison runs (on battery they are slower and drain it).
