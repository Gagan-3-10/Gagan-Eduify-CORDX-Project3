/* Chat: server calls, Markdown rendering, message actions. */
(function () {
  "use strict";
  const C = (window.Cordx = window.Cordx || {});
  const $ = (s, r) => (r || document).querySelector(s);
  const state = { convId: null, sending: false, regen: 0, title: "" };
  let els = {};

  const AVATAR = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M21 10.6A7 7 0 1 0 21 21.4" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/></svg>';

  /* ---------- API ---------- */
  async function api(path, opts) {
    opts = opts || {};
    let res;
    try {
      res = await fetch(path, {
        method: opts.method || "GET",
        headers: opts.body ? { "Content-Type": "application/json" } : undefined,
        body: opts.body ? JSON.stringify(opts.body) : undefined,
      });
    } catch (e) {
      throw new Error("CORDX can't reach its server. Check that it is still running, then try again.");
    }
    let data = null;
    try { data = await res.json(); } catch (e) {}
    if (!res.ok) throw new Error((data && data.error) || "Something went wrong (" + res.status + "). Please try again.");
    return data;
  }
  C.api = api;

  /* ---------- Markdown ---------- */
  function escapeHtml(s) {
    return s.replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  }
  function renderMarkdown(text) {
    if (window.marked && window.DOMPurify) {
      return window.DOMPurify.sanitize(window.marked.parse(text, { gfm: true, breaks: false }));
    }
    return "<p>" + escapeHtml(text).replace(/\n/g, "<br>") + "</p>"; // safe fallback if a CDN script is blocked
  }

  function enhance(container) {
    container.querySelectorAll("table").forEach(function (t) {
      const w = document.createElement("div");
      w.className = "table-wrap";
      t.replaceWith(w);
      w.appendChild(t);
    });
    container.querySelectorAll("pre").forEach(function (pre) {
      const code = pre.querySelector("code");
      if (!code) return;
      const lang = ((code.className.match(/language-([\w+-]+)/) || [])[1] || "code").toLowerCase();
      const raw = code.textContent;
      if (window.hljs) { try { window.hljs.highlightElement(code); } catch (e) {} }
      const wrap = document.createElement("div");
      wrap.className = "code-block";
      const head = document.createElement("div");
      head.className = "code-head";
      head.innerHTML = "<span></span>" + '<button type="button" class="copy-code" aria-label="Copy code"><i data-lucide="copy"></i><b>Copy</b></button>';
      head.firstChild.textContent = lang === "text" || lang === "code" ? lang : lang;
      head.querySelector("button").addEventListener("click", async function (e) {
        const btn = e.currentTarget;
        const ok = await C.copyText(raw);
        if (!ok) return C.toast("Couldn't copy. Select the code and copy it manually.", "err");
        btn.classList.add("done");
        btn.querySelector("b").textContent = "Copied";
        setTimeout(function () { btn.classList.remove("done"); btn.querySelector("b").textContent = "Copy"; }, 1600);
      });
      pre.replaceWith(wrap);
      wrap.append(head, pre);
    });
  }

  /* ---------- Message elements ---------- */
  const SOURCES = {
    knowledge_base: { icon: "book-check", cls: "kb", text: function (m) { return "Verified knowledge base" + (m.confidence ? " · " + Math.round(m.confidence * 100) + "% match" : ""); } },
    ai_with_kb: { icon: "sparkles", cls: "ai", text: function () { return "AI answer, grounded in the knowledge base"; } },
    ai_generated: { icon: "sparkles", cls: "ai", text: function () { return "AI generated. Double-check important details."; } },
    static_analysis: { icon: "scan-search", cls: "kb", text: function () { return "Code check. Your code was not run."; } },
    fallback: { icon: "circle-help", cls: "warn", text: function () { return "Not in the knowledge base"; } },
    error: { icon: "triangle-alert", cls: "err", text: function () { return "Couldn't answer"; } },
  };

  function iconBtn(cls, icon, label) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "icon-btn " + cls;
    b.title = label;
    b.setAttribute("aria-label", label);
    b.innerHTML = '<i data-lucide="' + icon + '"></i>';
    return b;
  }

  function userEl(m) {
    const d = document.createElement("div");
    d.className = "msg user";
    if (m.id) d.dataset.id = m.id;
    const b = document.createElement("div");
    b.className = "bubble";
    b.textContent = m.content;
    d.appendChild(b);
    return d;
  }

  function assistantEl(m, animate) {
    const meta = m.meta || {};
    const d = document.createElement("div");
    d.className = "msg assistant" + (animate ? "" : " static") + (meta.source === "error" ? " error-msg" : "");
    d.dataset.id = m.id;

    const av = document.createElement("div");
    av.className = "avatar";
    av.innerHTML = AVATAR;

    const body = document.createElement("div");
    body.className = "msg-body";
    const md = document.createElement("div");
    md.className = "md" + (animate ? " reveal" : "");
    md.innerHTML = renderMarkdown(m.content);
    enhance(md);
    if (animate) Array.prototype.forEach.call(md.children, function (el, i) { el.style.animationDelay = Math.min(i, 14) * 55 + "ms"; });
    body.appendChild(md);

    const foot = document.createElement("div");
    foot.className = "msg-foot";
    const src = SOURCES[meta.source];
    if (src) {
      const s = document.createElement("span");
      s.className = "source " + src.cls;
      s.innerHTML = '<i data-lucide="' + src.icon + '"></i><span></span>';
      s.lastChild.textContent = src.text(meta);
      foot.appendChild(s);
    }
    const actions = document.createElement("div");
    actions.className = "actions";
    const copy = iconBtn("", "copy", "Copy response");
    const regen = iconBtn("regen", "refresh-cw", "Regenerate response");
    const up = iconBtn("up" + (m.feedback === 1 ? " on" : ""), "thumbs-up", "Good answer");
    const down = iconBtn("down" + (m.feedback === -1 ? " on" : ""), "thumbs-down", "Poor answer");
    actions.append(copy, regen, up, down);
    foot.appendChild(actions);
    body.appendChild(foot);

    copy.addEventListener("click", async function () {
      const ok = await C.copyText(m.content);
      C.toast(ok ? "Response copied" : "Couldn't copy the response", ok ? "ok" : "err");
    });
    regen.addEventListener("click", regenerate);
    async function vote(val, btn, other) {
      const next = m.feedback === val ? 0 : val;
      try {
        await api("/api/messages/" + m.id + "/feedback", { method: "POST", body: { value: next } });
        m.feedback = next;
        btn.classList.toggle("on", next === val);
        other.classList.remove("on");
        if (next) C.toast("Thanks for the feedback", "ok");
      } catch (e) { C.toast(e.message, "err"); }
    }
    up.addEventListener("click", function () { vote(1, up, down); });
    down.addEventListener("click", function () { vote(-1, down, up); });

    if (meta.follow_ups && meta.follow_ups.length) {
      const f = document.createElement("div");
      f.className = "followups";
      meta.follow_ups.forEach(function (q) {
        const c = document.createElement("button");
        c.type = "button";
        c.className = "chip";
        c.textContent = q;
        c.addEventListener("click", function () { send(q); });
        f.appendChild(c);
      });
      body.appendChild(f);
    }

    d.append(av, body);
    return d;
  }

  const STAGES = ["Understanding your question...", "Searching the knowledge base...", "Checking examples and details...", "Preparing your answer..."];
  const LOADING = { short: 1500, normal: 3000, long: 5000 }; // minimum time the loading state stays visible
  function loadingMs() {
    let k = "normal";
    try { k = localStorage.getItem("cordx-loading") || "normal"; } catch (e) {}
    return LOADING[k] || LOADING.normal;
  }
  const sleep = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  function thinkingEl(ms) {
    const d = document.createElement("div");
    d.className = "msg assistant thinking-row";
    d.innerHTML = '<div class="avatar">' + AVATAR + '</div><div class="thinking glass" role="status" aria-live="polite">' +
      '<div class="think-head"><span class="dots"><i></i><i></i><i></i></span><span class="think-label"></span></div>' +
      '<div class="skeleton"><i></i><i></i><i></i></div></div>';
    const label = d.querySelector(".think-label");
    let i = 0;
    label.textContent = STAGES[0];
    d._timer = setInterval(function () { i = Math.min(i + 1, STAGES.length - 1); label.textContent = STAGES[i]; }, Math.max(600, Math.round((ms || 3000) / STAGES.length)));
    return d;
  }
  function stopThinking(el) {
    if (el._timer) clearInterval(el._timer);
    el.remove();
  }

  /* ---------- View helpers ---------- */
  function markLast() {
    els.inner.querySelectorAll(".msg.is-last").forEach(function (n) { n.classList.remove("is-last"); });
    const all = els.inner.querySelectorAll(".msg.assistant:not(.thinking-row)");
    if (all.length) all[all.length - 1].classList.add("is-last");
  }
  function scrollBottom() { els.messages.scrollTop = els.messages.scrollHeight; }
  function append(node) {
    els.inner.appendChild(node);
    C.icons();
    markLast();
    scrollBottom();
  }
  function setView(v) {
    els.app.dataset.view = v;
    els.title.textContent = v === "chat" ? state.title || "New chat" : "";
  }
  function setSending(on) {
    state.sending = on;
    els.send.disabled = on;
    els.send.classList.toggle("busy", on);
    els.app.classList.toggle("loading", on);
  }

  const composer = {
    get: function () { return els.prompt.value; },
    set: function (v) { els.prompt.value = v; composer.autosize(); },
    focus: function () { els.prompt.focus({ preventScroll: true }); },
    autosize: function () {
      els.prompt.style.height = "auto";
      els.prompt.style.height = Math.min(els.prompt.scrollHeight, 200) + "px";
      $("#clearInput").hidden = !els.prompt.value;
    },
  };
  C.composer = composer;

  /* ---------- Actions ---------- */
  async function send(text) {
    text = (text == null ? composer.get() : text).trim();
    if (!text || state.sending) return;
    setSending(true);
    setView("chat");
    const mine = userEl({ content: text });
    append(mine);
    composer.set("");
    const wait = loadingMs();
    const think = thinkingEl(wait);
    append(think);
    const t0 = Date.now();
    try {
      const data = await api("/api/chat", { method: "POST", body: { message: text, conversation_id: state.convId } });
      await sleep(wait - (Date.now() - t0));
      stopThinking(think);
      state.convId = data.conversation.id;
      state.title = data.conversation.title;
      state.regen = 0;
      mine.dataset.id = data.user_message.id;
      els.title.textContent = state.title;
      append(assistantEl(data.assistant_message, true));
      if (C.onConversationsChanged) C.onConversationsChanged();
    } catch (err) {
      stopThinking(think);
      mine.remove();
      composer.set(text);
      C.toast(err.message, "err");
      if (!state.convId && !els.inner.children.length) setView("home");
    } finally {
      setSending(false);
      markLast();
      if (window.matchMedia("(hover: hover)").matches) composer.focus();
    }
  }

  async function regenerate() {
    if (state.sending || !state.convId) return;
    setSending(true);
    const last = els.inner.querySelector(".msg.assistant.is-last");
    if (last) last.remove();
    const wait = loadingMs();
    const think = thinkingEl(wait);
    append(think);
    const t0 = Date.now();
    try {
      state.regen += 1;
      const data = await api("/api/chat", { method: "POST", body: { conversation_id: state.convId, regenerate: true, variant: state.regen } });
      await sleep(wait - (Date.now() - t0));
      stopThinking(think);
      append(assistantEl(data.assistant_message, true));
    } catch (err) {
      stopThinking(think);
      C.toast(err.message, "err");
      await load(state.convId, true);
    } finally {
      setSending(false);
      markLast();
    }
  }

  async function load(id, quiet) {
    try {
      const data = await api("/api/conversations/" + id);
      state.convId = data.conversation.id;
      state.title = data.conversation.title;
      state.regen = 0;
      els.inner.innerHTML = "";
      data.messages.forEach(function (m) {
        els.inner.appendChild(m.role === "user" ? userEl(m) : assistantEl(m, false));
      });
      setView(data.messages.length ? "chat" : "home");
      C.icons();
      markLast();
      scrollBottom();
      if (C.onConversationsChanged && !quiet) C.onConversationsChanged();
    } catch (err) {
      C.toast(err.message, "err");
      if (C.onConversationsChanged) C.onConversationsChanged();
      newChat();
    }
  }

  function newChat() {
    state.convId = null;
    state.title = "";
    state.regen = 0;
    els.inner.innerHTML = "";
    composer.set("");
    setView("home");
    if (C.onConversationsChanged) C.onConversationsChanged();
    composer.focus();
  }

  async function clearChat() {
    if (!state.convId) return;
    try {
      await api("/api/conversations/" + state.convId + "/clear", { method: "POST" });
      els.inner.innerHTML = "";
      state.title = "";
      setView("home");
      C.toast("Chat cleared", "ok");
      if (C.onConversationsChanged) C.onConversationsChanged();
    } catch (err) { C.toast(err.message, "err"); }
  }

  async function deleteChat(id) {
    id = id || state.convId;
    if (!id) return;
    try {
      await api("/api/conversations/" + id, { method: "DELETE" });
      if (id === state.convId) newChat(); else if (C.onConversationsChanged) C.onConversationsChanged();
      C.toast("Conversation deleted", "ok");
    } catch (err) { C.toast(err.message, "err"); }
  }

  function exportChat(fmt) {
    if (!state.convId) return;
    window.location.href = "/api/conversations/" + state.convId + "/export?format=" + encodeURIComponent(fmt);
  }

  C.chat = {
    init: function () {
      els = { app: $("#app"), messages: $("#messages"), inner: $("#messagesInner"), prompt: $("#prompt"), send: $("#sendBtn"), title: $("#convoTitle") };
    },
    send: send, load: load, newChat: newChat, clear: clearChat, remove: deleteChat, exportChat: exportChat,
    currentId: function () { return state.convId; },
    hasMessages: function () { return !!(els.inner && els.inner.children.length); },
  };
})();
