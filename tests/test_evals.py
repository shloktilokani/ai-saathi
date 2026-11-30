from pathlib import Path

import pytest

from ai_helper.evals import load_cases, main, render_transcript, rubric_criteria


def test_cases_file_is_valid():
    cases = load_cases()
    assert cases, "expected at least one eval case"
    assert len({c["id"] for c in cases}) == len(cases)


def test_rubric_has_criteria():
    criteria = rubric_criteria()
    assert "Honesty" in criteria
    assert "No fabrication" in criteria


def test_duplicate_ids_rejected(tmp_path: Path):
    bad = tmp_path / "cases.yaml"
    bad.write_text(
        "- {id: a, messages: [hi], expect: [x]}\n- {id: a, messages: [hi], expect: [x]}\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate"):
        load_cases(bad)


def test_missing_expect_rejected(tmp_path: Path):
    bad = tmp_path / "cases.yaml"
    bad.write_text("- {id: a, messages: [hi]}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="expect"):
        load_cases(bad)


def test_render_transcript_includes_expectations_and_scores():
    case = {"id": "demo", "messages": ["hi"], "expect": ["Says hello"]}
    history = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]
    text = render_transcript(case, history, "test-model", ["Honesty"])
    assert "- [ ] Says hello" in text
    assert "| Honesty |" in text
    assert "**AI Helper:**" in text


def test_list_makes_no_api_calls(capsys):
    assert main(["--list"]) == 0
    out = capsys.readouterr().out.split()
    assert out == [c["id"] for c in load_cases()]
