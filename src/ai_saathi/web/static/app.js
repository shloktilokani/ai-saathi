// Chat page: start a session, send messages, show replies as they stream in.
"use strict";

(function () {
  const log = document.getElementById("log");
  const form = document.getElementById("composer");
  const input = document.getElementById("input");
  const send = document.getElementById("send");
  const restart = document.getElementById("restart");
  const practice = document.getElementById("practice");

  let busy = false;

  function addMessage(kind, text) {
    const el = document.createElement("div");
    el.className = `msg ${kind}`;
    if (kind === "bot") el.innerHTML = window.renderMarkdown(text);
    else el.textContent = text;
    log.appendChild(el);
    el.scrollIntoView({ block: "end", behavior: "smooth" });
    return el;
  }

  function setBusy(value) {
    busy = value;
    send.disabled = value;
    restart.disabled = value;
    send.textContent = value ? "Thinking…" : "Send";
  }

  async function startSession() {
    log.replaceChildren();
    const res = await fetch("/api/session", { method: "POST" });
    const info = await res.json();
    practice.hidden = !info.practice;
    addMessage("bot", "Hello! Tell me what you do at work, and the 3–5 tasks that take most of your week. " +
      "You can write in English, Hindi or Hinglish.");
    input.focus();
  }

  async function sendMessage(text) {
    addMessage("user", text);
    setBusy(true);
    const bubble = addMessage("bot", "…");
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text }),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        bubble.className = "msg error";
        bubble.textContent = data.error || "Something went wrong. Please try again.";
        return;
      }
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let reply = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        reply += decoder.decode(value, { stream: true });
        bubble.innerHTML = window.renderMarkdown(reply);
        bubble.scrollIntoView({ block: "end" });
      }
    } catch (err) {
      bubble.className = "msg error";
      bubble.textContent = "Could not reach AI Saathi. Is it still running?";
    } finally {
      setBusy(false);
      input.focus();
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text || busy) return;
    input.value = "";
    sendMessage(text);
  });

  // Enter sends; Shift+Enter makes a new line.
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      form.requestSubmit();
    }
  });

  restart.addEventListener("click", () => { if (!busy) startSession(); });

  startSession();
})();
