// Minimal, safe markdown renderer for the bot's replies (no external library, no CDN).
// Safety: every piece of text is HTML-escaped before any markup is added, so model output can
// never inject tags or scripts. Supports what the system prompt asks for: paragraphs, headings,
// bold/italic, inline code, bullet and numbered lists, block quotes and pipe tables.
"use strict";

(function () {
  function escapeHtml(text) {
    return text
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function inline(text) {
    return escapeHtml(text)
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>");
  }

  function cells(row) {
    return row.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
  }

  const isTableRow = (line) => /^\s*\|.*\|\s*$/.test(line);
  const isDivider = (line) => /^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$/.test(line);

  function render(source) {
    const lines = source.replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let i = 0;
    while (i < lines.length) {
      const line = lines[i];
      if (!line.trim()) { i++; continue; }

      if (isTableRow(line) && i + 1 < lines.length && isDivider(lines[i + 1])) {
        const head = cells(line).map((c) => `<th>${inline(c)}</th>`).join("");
        i += 2;
        const rows = [];
        while (i < lines.length && isTableRow(lines[i])) {
          rows.push("<tr>" + cells(lines[i]).map((c) => `<td>${inline(c)}</td>`).join("") + "</tr>");
          i++;
        }
        out.push(`<div class="table-wrap"><table><thead><tr>${head}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`);
        continue;
      }

      const heading = line.match(/^(#{1,4})\s+(.*)$/);
      if (heading) {
        const level = Math.min(heading[1].length + 1, 4);
        out.push(`<h${level}>${inline(heading[2])}</h${level}>`);
        i++;
        continue;
      }

      if (/^\s*[-*]\s+/.test(line) || /^\s*\d+[.)]\s+/.test(line)) {
        const ordered = /^\s*\d+[.)]\s+/.test(line);
        const pattern = ordered ? /^\s*\d+[.)]\s+/ : /^\s*[-*]\s+/;
        const items = [];
        while (i < lines.length && pattern.test(lines[i])) {
          items.push(`<li>${inline(lines[i].replace(pattern, ""))}</li>`);
          i++;
        }
        const tag = ordered ? "ol" : "ul";
        out.push(`<${tag}>${items.join("")}</${tag}>`);
        continue;
      }

      // A table row without its "| --- |" divider (yet): happens while a reply is still
      // streaming in. Show it as plain text; the next render will draw the full table.
      if (isTableRow(line)) {
        out.push(`<p>${inline(line)}</p>`);
        i++;
        continue;
      }

      if (/^\s*>\s?/.test(line)) {
        const quoted = [];
        while (i < lines.length && /^\s*>\s?/.test(lines[i])) {
          quoted.push(inline(lines[i].replace(/^\s*>\s?/, "")));
          i++;
        }
        out.push(`<blockquote>${quoted.join("<br>")}</blockquote>`);
        continue;
      }

      const para = [];
      while (i < lines.length && lines[i].trim() && !isTableRow(lines[i]) &&
             !/^(#{1,4})\s+/.test(lines[i]) && !/^\s*([-*]|\d+[.)])\s+/.test(lines[i]) &&
             !/^\s*>/.test(lines[i])) {
        para.push(inline(lines[i]));
        i++;
      }
      if (!para.length) { // never stall on a line no branch claimed
        para.push(inline(lines[i]));
        i++;
      }
      out.push(`<p>${para.join("<br>")}</p>`);
    }
    return out.join("");
  }

  window.renderMarkdown = render;
})();
