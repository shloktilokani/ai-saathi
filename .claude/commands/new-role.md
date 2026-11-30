---
description: Draft a new curated role file in content/roles/ from the template
argument-hint: <role name>
---

Draft a curated role file for: **$ARGUMENTS**

1. Read `CLAUDE.md`, `docs/taxonomy.md`, `content/_template.md`, and the existing files in
   `content/roles/` (match their tone, depth and table shape).
2. Derive a kebab-case slug from the role name and create `content/roles/<slug>.md` from
   `content/_template.md`. Do not overwrite an existing file — stop and say so instead.
3. Fill every section: Typical week, the four taxonomy sections (8–12 tasks in total, each with a
   task-specific "Why" that applies the boundary rules), Reassurance note (2–4 calm, factual
   sentences), Try today (one copy-pasteable prompt tied to a real task).
4. Keep `status: draft` and `validated_by: ""` — only a person in the role can validate it.
5. Never invent statistics, studies or sources.
6. Run `pytest` and fix any missing section.
7. Because this changes the prompt's worked examples, remind the user to run `/run-evals`.
