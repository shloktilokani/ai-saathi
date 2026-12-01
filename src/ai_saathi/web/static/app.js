// AI Saathi page: welcome + consent → work area → tasks → conversation.
"use strict";

(function () {
  const $ = (id) => document.getElementById(id);
  const steps = { welcome: $("step-welcome"), field: $("step-field"), tasks: $("step-tasks") };
  const log = $("log");
  const form = $("composer");
  const input = $("input");
  const send = $("send");
  const restart = $("restart");
  const suggestions = $("suggestions");
  const dock = $("dock"); // pinned footer: suggestion buttons + message box

  let fields = [];
  let otherId = "other";
  let chosenField = null; // { id, label, tasks } or { id: "other", label: <own words> }
  let busy = false;

  // ---------- navigation ----------
  function show(stepName) {
    Object.entries(steps).forEach(([name, el]) => { el.hidden = name !== stepName; });
    const chatting = stepName === "chat";
    log.hidden = !chatting;
    dock.hidden = !chatting;
    suggestions.hidden = true;
    restart.hidden = stepName === "welcome";
    const focusTarget = chatting ? input : (steps[stepName] || document.body).querySelector("h2");
    if (focusTarget) { focusTarget.setAttribute("tabindex", "-1"); focusTarget.focus(); }
  }

  // ---------- messages ----------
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
    suggestions.querySelectorAll("button").forEach((b) => { b.disabled = value; });
  }

  async function streamInto(url, payload) {
    setBusy(true);
    suggestions.hidden = true;
    const bubble = addMessage("bot", "…");
    let ok = false;
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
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
      ok = true;
    } catch (err) {
      bubble.className = "msg error";
      bubble.textContent = "Could not reach AI Saathi. Is it still running?";
    } finally {
      setBusy(false);
      suggestions.hidden = !ok;
      input.focus();
    }
  }

  function sendMessage(text) {
    addMessage("user", text);
    return streamInto("/api/chat", { message: text });
  }

  // ---------- step 1: welcome ----------
  async function newSession(consent) {
    const res = await fetch("/api/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ consent }),
    });
    const info = await res.json();
    $("practice").hidden = !info.practice;
  }

  $("begin").addEventListener("click", async () => {
    await newSession($("consent").checked);
    log.replaceChildren();
    show("field");
  });

  // ---------- step 2: work area ----------
  function renderFields() {
    const box = $("field-choices");
    box.replaceChildren();
    [...fields, { id: otherId, label: "Other" }].forEach((f) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "choice";
      b.textContent = f.label;
      b.addEventListener("click", () => {
        if (f.id === otherId) {
          $("other-box").hidden = false;
          $("other-field").focus();
          return;
        }
        chosenField = f;
        renderTasks();
        show("tasks");
      });
      box.appendChild(b);
    });
  }

  $("other-next").addEventListener("click", () => {
    const own = $("other-field").value.trim();
    if (!own) { $("other-field").focus(); return; }
    chosenField = { id: otherId, label: own, tasks: [] };
    renderTasks();
    show("tasks");
  });
  $("other-field").addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); $("other-next").click(); }
  });

  $("skip-to-chat").addEventListener("click", () => {
    show("chat");
    addMessage("bot", "Tell me what you do at work, and the 3–5 tasks that take most of your week. " +
      "You can write in English, Hindi or Hinglish.");
  });

  // ---------- step 3: tasks ----------
  function renderTasks() {
    const box = $("task-choices");
    box.replaceChildren();
    $("own-tasks").value = "";
    $("tasks-error").hidden = true;
    (chosenField.tasks || []).forEach((task) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "choice toggle";
      b.textContent = task;
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", () => {
        b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") === "true" ? "false" : "true");
      });
      box.appendChild(b);
    });
    $("task-choices").hidden = !(chosenField.tasks || []).length;
  }

  $("tasks-back").addEventListener("click", () => show("field"));

  $("tasks-next").addEventListener("click", () => {
    const picked = [...$("task-choices").querySelectorAll('[aria-pressed="true"]')].map((b) => b.textContent);
    const own = $("own-tasks").value.split("\n").map((t) => t.trim()).filter(Boolean);
    const tasks = [...picked, ...own].slice(0, 10);
    if (!tasks.length) {
      $("tasks-error").textContent = "Please choose or write at least one task.";
      $("tasks-error").hidden = false;
      return;
    }
    show("chat");
    // Same wording the server sends to the model (compose_intro), so the person sees what was sent.
    const area = chosenField.intro || chosenField.label;
    addMessage("user", `I work in ${area}. The tasks that take most of my week are:\n` +
      tasks.map((t) => `- ${t}`).join("\n"));
    streamInto("/api/start", {
      field_id: chosenField.id,
      other_field: chosenField.id === otherId ? chosenField.label : "",
      tasks,
    });
  });

  // ---------- step 4: conversation ----------
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (!text || busy) return;
    input.value = "";
    sendMessage(text);
  });

  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      form.requestSubmit();
    }
  });

  suggestions.addEventListener("click", (event) => {
    const say = event.target.closest("button")?.dataset.say;
    if (say && !busy) sendMessage(say);
  });

  restart.addEventListener("click", () => {
    if (busy) return;
    $("consent").checked = false;
    $("other-box").hidden = true;
    $("other-field").value = "";
    log.replaceChildren();
    show("welcome");
  });

  // ---------- boot ----------
  fetch("/api/fields")
    .then((r) => r.json())
    .then((data) => { fields = data.fields; otherId = data.other_id; renderFields(); });
  show("welcome");
})();
