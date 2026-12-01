"""Run the eval cases against the current system prompt and save transcripts for scoring.

Usage:
    python -m ai_saathi.evals            # run every case
    python -m ai_saathi.evals --case ID  # run one case
    python -m ai_saathi.evals --model X  # run every case on Ollama model X
    python -m ai_saathi.evals --list     # list case ids (no model calls)

Each run writes evals/runs/<UTC timestamp>-<model>/<case-id>.md with the transcript, the case's
expectations and an empty score table from evals/rubric.md. Scoring is done afterwards
(see /run-evals); this script only collects the conversations. Use --model to compare models.
"""
import argparse
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

from .prompts import ROOT, build_system_prompt

EVALS_DIR = ROOT / "evals"
CASES_FILE = EVALS_DIR / "cases.yaml"
RUBRIC_FILE = EVALS_DIR / "rubric.md"
RUNS_DIR = EVALS_DIR / "runs"


def load_cases(path: Path = CASES_FILE) -> list[dict]:
    """Load and validate eval cases; raise ValueError on a malformed file."""
    cases = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(cases, list):
        raise ValueError(f"{path.name}: expected a list of cases")
    seen: set[str] = set()
    for i, case in enumerate(cases):
        if not isinstance(case, dict) or not isinstance(case.get("id"), str):
            raise ValueError(f"{path.name}: case #{i + 1} needs a string 'id'")
        cid = case["id"]
        if cid in seen:
            raise ValueError(f"{path.name}: duplicate case id '{cid}'")
        seen.add(cid)
        for key in ("messages", "expect"):
            value = case.get(key)
            if not value or not all(isinstance(v, str) for v in value):
                raise ValueError(f"{path.name}: case '{cid}' needs a non-empty list of '{key}'")
    return cases


def rubric_criteria(path: Path = RUBRIC_FILE) -> list[str]:
    """Criterion names from the numbered '**Name**' lines in the rubric."""
    return re.findall(r"(?m)^\d+\.\s+\*\*(.+?)\*\*", path.read_text(encoding="utf-8"))


def render_transcript(
    case: dict, history: list[dict], model: str, criteria: list[str], stats: list[str] | None = None
) -> str:
    lines = [f"# Eval: {case['id']}", "", f"Model: `{model}`", ""]
    if stats:
        lines += ["Speed per reply: " + "; ".join(stats), ""]
    lines += ["## Transcript", ""]
    for turn in history:
        speaker = "User" if turn["role"] == "user" else "AI Saathi"
        lines += [f"**{speaker}:**", "", turn["content"].strip(), ""]
    lines += ["## Expectations", ""]
    lines += [f"- [ ] {item}" for item in case["expect"]]
    lines += ["", "## Scores (0–2)", "", "| Criterion | Score | Evidence |", "| --- | --- | --- |"]
    lines += [f"| {name} |  |  |" for name in criteria]
    return "\n".join(lines) + "\n"


def run_case(client, model: str, system: str, case: dict) -> tuple[list[dict], list[str]]:
    """Play the case's messages as successive user turns; return the history and per-reply speed."""
    from .chat import send  # imported here so --list and tests need no model server

    history: list[dict] = []
    stats: list[str] = []
    for message in case["messages"]:
        history.append({"role": "user", "content": message})
        reply = send(client, model, system, history)
        history.append({"role": "assistant", "content": reply.text})
        stats.append(
            f"{reply.seconds:.1f}s, {reply.output_tokens} tokens"
            f" @ {reply.tokens_per_second:.1f} tok/s"
        )
    return history, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--case", help="run only this case id")
    parser.add_argument("--model", help="Ollama model (default: AI_SAATHI_MODEL or built-in)")
    parser.add_argument("--list", action="store_true", help="list case ids and exit")
    args = parser.parse_args(argv)

    cases = load_cases()
    if args.list:
        for case in cases:
            print(case["id"])
        return 0
    if args.case:
        cases = [c for c in cases if c["id"] == args.case]
        if not cases:
            print(f"unknown case id: {args.case} (see --list)", file=sys.stderr)
            return 2

    from dotenv import load_dotenv

    from .chat import ModelUnavailable, get_client, get_model

    load_dotenv()
    client = get_client()
    model = args.model or get_model()
    system = build_system_prompt()
    criteria = rubric_criteria()
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    run_dir = RUNS_DIR / f"{stamp}-{re.sub(r'[^A-Za-z0-9.]+', '-', model)}"
    run_dir.mkdir(parents=True, exist_ok=True)

    for case in cases:
        print(f"running {case['id']} on {model} ...", flush=True)
        try:
            history, stats = run_case(client, model, system, case)
        except ModelUnavailable as error:
            print(error, file=sys.stderr)
            return 1
        out = run_dir / f"{case['id']}.md"
        out.write_text(render_transcript(case, history, model, criteria, stats), encoding="utf-8")
    print(f"\nTranscripts written to {run_dir.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
