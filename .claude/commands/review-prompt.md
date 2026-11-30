---
description: Review the system prompt against the project principles and eval rubric
---

Review `prompts/system_prompt.md` (read-only unless the user asks for edits).

1. Read `CLAUDE.md` (Principles), `docs/conversation-flow.md`, `docs/taxonomy.md`,
   `evals/rubric.md` and `evals/cases.yaml`.
2. For each principle and rubric criterion, say whether the prompt clearly instructs it, partially
   does, or misses it — quote the relevant line.
3. Check that each eval case's `expect` items are actually supported by an instruction in the prompt.
4. Flag ambiguity, contradictions, instructions that invite hype or fabrication, and anything that
   would make the bot ask more than one question at a time.
5. Output: a short findings table (issue | evidence | suggested wording), most important first.
   Propose edits as diffs; do not apply them without approval.
6. If edits are applied, remind the user that `/run-evals` must follow.
