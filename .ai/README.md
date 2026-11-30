# .ai/ — project memory

Persistent context for humans and AI agents working on this repo (`documentation-maintainer` skill).
`memory.md` is loaded into every Claude Code session by a SessionStart hook.

| File | Kind | Purpose |
|---|---|---|
| `memory.md` | kept current (append-only) | Dated decisions, conventions, gotchas, dead ends |
| `tasks.md` | kept current (edited in place) | What is in flight, next, and blocked |
| `milestones/YYYY-MM-DD-<name>.md` | point-in-time | One file per significant milestone: what shipped, why, alternatives, follow-ups |

Product decisions also go to `docs/decisions.md`. Never record credentials here.
