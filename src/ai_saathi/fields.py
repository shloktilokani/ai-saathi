"""Work areas and example tasks for the guided start, and the opening message built from them."""
from pathlib import Path

import yaml

from .prompts import ROOT

FIELDS_FILE = ROOT / "content" / "fields.yaml"
OTHER_ID = "other"
MAX_TASKS = 10
MAX_TEXT = 200


def load_fields(path: Path = FIELDS_FILE) -> list[dict]:
    """Load and validate the field list; raise ValueError on a malformed file."""
    fields = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(fields, list) or not fields:
        raise ValueError(f"{path.name}: expected a non-empty list of fields")
    seen: set[str] = set()
    for field in fields:
        fid = field.get("id") if isinstance(field, dict) else None
        if not isinstance(fid, str) or not fid or fid == OTHER_ID:
            raise ValueError(f"{path.name}: every field needs an id (and '{OTHER_ID}' is reserved)")
        if fid in seen:
            raise ValueError(f"{path.name}: duplicate field id '{fid}'")
        seen.add(fid)
        for key in ("label", "intro"):
            if not isinstance(field.get(key), str) or not field[key].strip():
                raise ValueError(f"{path.name}: field '{fid}' needs a '{key}'")
        tasks = field.get("tasks")
        if not isinstance(tasks, list) or not 4 <= len(tasks) <= 8:
            raise ValueError(f"{path.name}: field '{fid}' needs 4-8 example tasks")
        if not all(isinstance(t, str) and t.strip() for t in tasks):
            raise ValueError(f"{path.name}: field '{fid}' has an empty task")
    return fields


def compose_intro(work_area: str, tasks: list[str]) -> str:
    """The first user message, written the way a person would describe their week.

    Giving the role and the tasks together lets the bot go straight to the task map
    instead of asking intake questions the person has already answered.
    """
    lines = [f"I work in {work_area.strip()}. The tasks that take most of my week are:"]
    lines += [f"- {task.strip()}" for task in tasks]
    return "\n".join(lines)
