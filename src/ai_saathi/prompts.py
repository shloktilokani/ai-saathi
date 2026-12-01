"""Loads the system prompt and injects curated role examples."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPT_FILE = ROOT / "prompts" / "system_prompt.md"
ROLES_DIR = ROOT / "content" / "roles"
PLACEHOLDER = "{{WORKED_EXAMPLES}}"


def load_worked_examples() -> str:
    """Concatenate all curated role files into one prompt section."""
    files = sorted(ROLES_DIR.glob("*.md"))
    if not files:
        return "## Worked examples\n(none available)"
    parts = ["## Worked examples"]
    parts += [f.read_text(encoding="utf-8").strip() for f in files]
    return "\n\n".join(parts)


def build_system_prompt() -> str:
    template = PROMPT_FILE.read_text(encoding="utf-8")
    return template.replace(PLACEHOLDER, load_worked_examples())
