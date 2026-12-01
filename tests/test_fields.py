from pathlib import Path

import pytest

from ai_saathi.fields import compose_intro, load_fields


def test_fields_file_is_valid():
    fields = load_fields()
    assert len(fields) >= 4
    assert len({f["id"] for f in fields}) == len(fields)


@pytest.mark.parametrize(
    "yaml_text, problem",
    [
        ("- {id: a, label: A, intro: a, tasks: [1, 2, 3]}", "4-8"),
        ("- {id: other, label: O, intro: o, tasks: [a, b, c, d]}", "reserved"),
        (
            "- {id: a, label: A, intro: a, tasks: [a, b, c, d]}\n"
            "- {id: a, label: B, intro: b, tasks: [a, b, c, d]}",
            "duplicate",
        ),
        ("- {id: a, label: ' ', intro: a, tasks: [a, b, c, d]}", "label"),
    ],
)
def test_bad_fields_file_rejected(tmp_path: Path, yaml_text, problem):
    path = tmp_path / "fields.yaml"
    path.write_text(yaml_text, encoding="utf-8")
    with pytest.raises(ValueError, match=problem):
        load_fields(path)


def test_compose_intro_lists_tasks():
    text = compose_intro(" finance and accounts ", ["Reports", "Payments"])
    assert text == (
        "I work in finance and accounts. The tasks that take most of my week are:\n"
        "- Reports\n- Payments"
    )
