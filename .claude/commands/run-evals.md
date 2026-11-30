---
description: Run the eval cases against the current prompt and score them with the rubric
argument-hint: "[case-id]"
---

Run and score the evals.

1. Run `python -m ai_helper.evals` (or `python -m ai_helper.evals --case $ARGUMENTS` if a case id
   was given). It needs `ANTHROPIC_API_KEY` in `.env`; if it fails for that reason, stop and ask the
   user to set it — never read `.env`.
2. The runner prints the run folder (`evals/runs/<timestamp>/`). Read each `<case-id>.md` transcript.
3. Score every case 0–2 on each criterion in `evals/rubric.md`, citing the transcript line that
   justifies each score, and check each `expect` item.
4. Write the scores into each transcript's score table and add `evals/runs/<timestamp>/summary.md`
   with a per-case table, averages, and pass/fail (average >= 1.5 and no 0 on Honesty or
   No fabrication).
5. Report: pass/fail per case, the worst failures with quotes, and suggested prompt changes.
   Note in `.ai/memory.md` if the result changes a decision.
