/* App shell: sidebar, history, topics, theme, settings, modals and shortcuts. */
(function () {
  "use strict";
  const C = window.Cordx;
  const root = document.documentElement;
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.prototype.slice.call((r || document).querySelectorAll(s));
  let searchTimer = 0;

  /* ---------- Sidebar: history ---------- */
  async function refreshList() {
    const q = $("#searchChats").value.trim();
    let data;
    try { data = await C.api("/api/conversations" + (q ? "?q=" + encodeURIComponent(q) : "")); } catch (e) { return; }
    const list = $("#chatList");
    list.innerHTML = "";
    const activeId = C.chat.currentId();
    data.conversations.forEach(function (c) {
      const li = document.createElement("li");
      li.className = "chat-item" + (c.id === activeId ? " active" : "");
      const open = document.createElement("button");
      open.className = "chat-open";
      open.textContent = c.title;
      open.title = c.title;
      if (c.id === activeId) open.setAttribute("aria-current", "true");
      open.addEventListener("click", function () { C.chat.load(c.id); closeSidebar(); });
      const del = document.createElement("button");
      del.className = "icon-btn chat-del";
      del.setAttribute("aria-label", "Delete conversation: " + c.title);
      del.innerHTML = '<i data-lucide="trash-2"></i>';
      del.addEventListener("click", async function () {
        const ok = await confirmBox("Delete this conversation?", "\u201C" + c.title + "\u201D and its messages will be removed permanently.", "Delete");
        if (ok) C.chat.remove(c.id);
      });
      li.append(open, del);
      list.appendChild(li);
    });
    const empty = $("#chatListEmpty");
    empty.hidden = data.conversations.length > 0;
    empty.textContent = q ? "No conversations match your search." : "No conversations yet. Ask your first question.";
    C.icons();
  }
  C.onConversationsChanged = refreshList;

  /* ---------- Sidebar: topics ---------- */
  async function loadTopics() {
    let data;
    try { data = await C.api("/api/topics"); } catch (e) { return; }
    const host = $("#topics");
    host.innerHTML = "";
    data.topics.forEach(function (t) {
      const d = document.createElement("details");
      const s = document.createElement("summary");
      s.innerHTML = '<i data-lucide="chevron-right"></i><span></span>';
      s.lastChild.textContent = t.name;
      const links = document.createElement("div");
      links.className = "topic-links";
      t.entries.forEach(function (e) {
        const b = document.createElement("button");
        b.textContent = e.title;
        b.addEventListener("click", function () { closeSidebar(); C.chat.send(e.question); });
        links.appendChild(b);
      });
      d.append(s, links);
      host.appendChild(d);
    });
    C.icons();
  }

  function openSidebar() { $("#app").classList.add("sidebar-open"); document.body.classList.add("sidebar-open"); }
  function closeSidebar() { $("#app").classList.remove("sidebar-open"); document.body.classList.remove("sidebar-open"); }

  /* ---------- Theme ---------- */
  function setTheme(theme, save, announce) {
    root.classList.add("theme-anim");
    root.dataset.theme = theme;
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.content = theme === "dark" ? "#080B12" : "#EDF0FA";
    $$("#themeSeg button").forEach(function (b) { b.classList.toggle("on", b.dataset.themeSet === theme); });
    try { localStorage.setItem("cordx-theme", theme); } catch (e) {}
    if (save !== false) C.api("/api/preferences", { method: "POST", body: { theme: theme } }).catch(function () {});
    if (announce) C.toast((theme === "dark" ? "Dark" : "Light") + " theme on", "ok");
    setTimeout(function () { root.classList.remove("theme-anim"); }, 700);
  }

  /* ---------- Modals ---------- */
  let confirmResolve = null;
  const openModals = function () { return $$(".modal-backdrop").filter(function (m) { return !m.hidden; }); };
  function openModal(id) {
    const m = $("#" + id);
    m._prev = document.activeElement;
    m.hidden = false;
    const f = $("button, [href], input", m);
    if (f) f.focus();
    if (window.gsap && C.animOn()) window.gsap.from(m.querySelector(".modal"), { scale: 0.96, y: 12, duration: 0.3, ease: "power3.out", clearProps: "all" });
    C.icons();
  }
  function resolveConfirm(value) {
    const r = confirmResolve; confirmResolve = null;
    $("#modalConfirm").hidden = true;
    if (r) r(value);
  }
  function closeModal(m) {
    if (!m || m.hidden) return false;
    if (m.id === "modalConfirm") resolveConfirm(false); else m.hidden = true;
    if (m._prev && m._prev.focus) m._prev.focus();
    return true;
  }
  function closeTop() { const o = openModals(); return o.length ? closeModal(o[o.length - 1]) : false; }
  function confirmBox(title, text, okLabel) {
    $("#confirmTitle").textContent = title;
    $("#confirmText").textContent = text;
    $("#confirmOk").textContent = okLabel || "Confirm";
    openModal("modalConfirm");
    return new Promise(function (resolve) { confirmResolve = resolve; });
  }
  C.confirm = confirmBox;

  function setLoading(v, announce) {
    try { localStorage.setItem("cordx-loading", v); } catch (e) {}
    $$("#loadSeg button").forEach(function (b) { b.classList.toggle("on", b.dataset.load === v); });
    if (announce) {
      C.api("/api/preferences", { method: "POST", body: { loading: v } }).catch(function () {});
      C.toast("Loading time set to " + v, "ok");
    }
  }

  function syncSwitches() {
    $("#animSwitch").setAttribute("aria-checked", String(root.dataset.anim !== "off"));
  }

  async function loadHealth() {
    try {
      const h = await C.api("/api/health");
      const llm = h.llm;
      $("#engineStatus").textContent = llm.enabled
        ? "AI model connected (" + llm.provider + ", " + llm.model + "). Answers combine the knowledge base with AI."
        : "Knowledge base only (" + h.kb.entries + " entries). Add an API key to .env to answer any Python question.";
      $("#statTopics").textContent = h.kb.entries;
      $("#statCats").textContent = h.kb.topics;
      $("#statEngine").textContent = h.search.indexOf("sbert") >= 0 ? "Neural" : "TF-IDF";
      $("#aboutVer").textContent = "CORDX 1.0 \u00B7 Flask, SQLite and scikit-learn \u00B7 " + (llm.enabled ? "AI model connected" : "knowledge base mode");
    } catch (e) {
      $("#engineStatus").textContent = "Server not reachable.";
    }
  }

  /* ---------- Init ---------- */
  function init() {
    C.chat.init();
    C.icons();
    setTheme(root.dataset.theme || "dark", false);
    setLoading((function () { try { return localStorage.getItem("cordx-loading") || "normal"; } catch (e) { return "normal"; } })(), false);

    // composer
    const prompt = $("#prompt");
    prompt.addEventListener("input", C.composer.autosize);
    prompt.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); C.chat.send(); }
    });
    $("#composer").addEventListener("submit", function (e) { e.preventDefault(); C.chat.send(); });
    $("#clearInput").addEventListener("click", function () { C.composer.set(""); C.composer.focus(); });
    $$(".card").forEach(function (c) { c.addEventListener("click", function () { C.chat.send(c.dataset.prompt); }); });

    // sidebar
    $("#newChat").addEventListener("click", function () { C.chat.newChat(); closeSidebar(); });
    $("#menuBtn").addEventListener("click", openSidebar);
    $("#sidebarClose").addEventListener("click", closeSidebar);
    $("#scrim").addEventListener("click", closeSidebar);
    $("#searchChats").addEventListener("input", function () { clearTimeout(searchTimer); searchTimer = setTimeout(refreshList, 180); });

    // top bar
    $("#themeBtn").addEventListener("click", function () { setTheme(root.dataset.theme === "dark" ? "light" : "dark", true, true); });
    $("#clearChat").addEventListener("click", async function () {
      if (await confirmBox("Clear this chat?", "All messages in this conversation will be removed. The conversation itself stays in your history.", "Clear chat")) C.chat.clear();
    });
    $("#deleteChat").addEventListener("click", async function () {
      if (await confirmBox("Delete this conversation?", "It will be removed permanently from your history.", "Delete")) C.chat.remove();
    });
    const exportBtn = $("#exportBtn"), exportMenu = $("#exportMenu");
    function toggleMenu(show) { exportMenu.hidden = !show; exportBtn.setAttribute("aria-expanded", String(show)); }
    exportBtn.addEventListener("click", function (e) { e.stopPropagation(); toggleMenu(exportMenu.hidden); });
    $$("[data-export]").forEach(function (b) { b.addEventListener("click", function () { C.chat.exportChat(b.dataset.export); toggleMenu(false); }); });
    document.addEventListener("click", function () { toggleMenu(false); });

    // modals
    $("#openSettings").addEventListener("click", function () { closeSidebar(); syncSwitches(); loadHealth(); openModal("modalSettings"); });
    $("#openAbout").addEventListener("click", function () { closeSidebar(); loadHealth(); openModal("modalAbout"); });
    $$(".modal-backdrop").forEach(function (m) { m.addEventListener("mousedown", function (e) { if (e.target === m) closeModal(m); }); });
    $$("[data-close]").forEach(function (b) { b.addEventListener("click", function () { closeModal(b.closest(".modal-backdrop")); }); });
    $("#confirmOk").addEventListener("click", function () { resolveConfirm(true); });
    $("#confirmCancel").addEventListener("click", function () { closeModal($("#modalConfirm")); });
    $$("[data-load]").forEach(function (b) { b.addEventListener("click", function () { setLoading(b.dataset.load, true); }); });
    $$("[data-ask]").forEach(function (b) { b.addEventListener("click", function () { closeModal($("#modalAbout")); C.chat.send(b.dataset.ask); }); });
    $$("[data-theme-set]").forEach(function (b) { b.addEventListener("click", function () { setTheme(b.dataset.themeSet, true, true); }); });
    $("#animSwitch").addEventListener("click", function () {
      C.setAnimations(root.dataset.anim === "off"); syncSwitches();
      C.toast("Animations " + (root.dataset.anim === "off" ? "off" : "on"), "ok");
      C.api("/api/preferences", { method: "POST", body: { animations: root.dataset.anim !== "off" } }).catch(function () {});
    });
    $("#deleteAll").addEventListener("click", async function () {
      if (!(await confirmBox("Delete all conversations?", "Every saved chat will be removed from this device. This can't be undone.", "Delete all"))) return;
      try {
        const data = await C.api("/api/conversations");
        for (const c of data.conversations) await C.api("/api/conversations/" + c.id, { method: "DELETE" });
        C.chat.newChat();
        C.toast("All conversations deleted", "ok");
      } catch (e) { C.toast(e.message, "err"); }
    });

    // keyboard: Esc closes things, Ctrl/Cmd+K searches, "/" focuses the box, Tab stays inside modals
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        if (closeTop()) return;
        if (!exportMenu.hidden) return toggleMenu(false);
        closeSidebar();
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault(); openSidebar(); $("#searchChats").focus();
      } else if (e.key === "/" && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName) && $$(".modal-backdrop").every(function (m) { return m.hidden; })) {
        e.preventDefault(); C.composer.focus();
      } else if (e.key === "Tab") {
        const open = openModals().pop();
        if (!open) return;
        const f = $$("button:not([disabled]), [href], input", open).filter(function (n) { return n.offsetParent !== null; });
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });

    // stored preferences, history, topics
    C.api("/api/preferences").then(function (d) {
      const p = d.preferences || {};
      if (p.theme && p.theme !== root.dataset.theme) setTheme(p.theme, false);
      if (p.loading) setLoading(p.loading, false);
      if (p.animations === false && root.dataset.anim !== "off") C.setAnimations(false);
    }).catch(function () {});
    refreshList();
    loadTopics();
    C.intro();
    C.composer.focus();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
