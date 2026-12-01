"""Checks for the page's markdown renderer (web/static/markdown.js), run with Node.

The renderer draws every partial reply while it streams in, so it must handle text cut off at any
point (a table header before its divider once caused an endless loop) and must never let model
text through as HTML.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RENDERER = ROOT / "src" / "ai_saathi" / "web" / "static" / "markdown.js"
FAKE_REPLY = ROOT / "src" / "ai_saathi" / "fake_reply.md"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")

SCRIPT = """
global.window = {};
require(process.argv[1]);
const render = window.renderMarkdown;
const reply = require("fs").readFileSync(process.argv[2], "utf8");
const out = {};
// Every prefix of the reply, as the page sees it while streaming.
for (let n = 0; n <= reply.length; n++) render(reply.slice(0, n));
out.prefixes = reply.length + 1;
const full = render(reply);
out.rows = (full.match(/<tr>/g) || []).length;
out.lone_header = render("| Task | Category |");
const evil = render(
  "<script>alert(1)</script>\\n| <img src=x onerror=alert(1)> | b |\\n| --- | --- |"
);
out.raw_tags = /<(script|img)[ >]/.test(evil);
out.hindi = render("| काम |\\n| --- |\\n| चिट्ठी |").includes("<td>चिट्ठी</td>");
console.log(JSON.stringify(out));
"""


def run_renderer() -> dict:
    result = subprocess.run(
        ["node", "-e", SCRIPT, str(RENDERER), str(FAKE_REPLY)],
        capture_output=True, text=True, timeout=30, check=True,
    )
    return json.loads(result.stdout)


def test_renderer_handles_every_streaming_prefix_and_is_safe():
    out = run_renderer()
    assert out["prefixes"] > 100
    assert out["rows"] == 5  # header + 4 task rows of the fake reply
    assert out["lone_header"] == "<p>| Task | Category |</p>"
    assert out["raw_tags"] is False
    assert out["hindi"] is True
