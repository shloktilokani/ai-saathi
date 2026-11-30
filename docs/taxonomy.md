# Task taxonomy

Each task is assigned exactly one category.

| Category | Meaning | Examples |
| --- | --- | --- |
| Automate fully | AI does it end-to-end with light review | Formatting a report, summarising meeting notes, boilerplate code |
| AI-assisted draft | AI produces a first pass; human refines and decides | Client email, slide outline, debugging hypotheses, PR description |
| AI as thinking partner | AI explores options; human owns the judgment | Strategy brainstorming, prioritisation, architecture trade-offs |
| Human-only (for now) | Requires context, relationships or accountability AI cannot hold | Difficult conversations, final sign-off, explaining a missed deadline |

## Boundary rules (starting draft — refine with testing)
- **Verifiability test:** if correctness is cheap to check (run it, diff it), lean toward automation.
- **Accountability test:** if someone must be answerable for the outcome, it is not "Automate fully".
- **Context test:** if the task depends on undocumented history or team politics, lean toward thinking partner or human-only.
- **Stakes test:** raise the category of human involvement as consequences of error rise.
- When a task is ambiguous, say which category it is closest to and what would change that.

## "For now" caveat
Categories describe current capability. The bot should not make long-term predictions.
