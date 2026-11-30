from pathlib import Path

from ai_helper.prompts import PLACEHOLDER, ROLES_DIR, build_system_prompt

SECTIONS = [
    "## Automate fully",
    "## AI-assisted draft",
    "## AI as thinking partner",
    "## Human-only (for now)",
    "## Reassurance note",
    "## Try today",
]


def test_role_files_have_all_sections():
    files = list(Path(ROLES_DIR).glob("*.md"))
    assert files, "expected at least one curated role"
    for f in files:
        text = f.read_text(encoding="utf-8")
        for section in SECTIONS:
            assert section in text, f"{f.name} missing {section}"


def test_system_prompt_injects_examples():
    prompt = build_system_prompt()
    assert PLACEHOLDER not in prompt
    assert "Junior Software Developer" in prompt
