/* Visual effects: floating particles, card tilt, click ripple, intro animation, toasts. */
(function () {
  "use strict";
  const C = (window.Cordx = window.Cordx || {});
  const root = document.documentElement;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const animOn = () => root.dataset.anim !== "off" && !reduced.matches;
  C.animOn = animOn;

  C.icons = function () {
    if (window.lucide) window.lucide.createIcons();
  };

  /* ---------- Floating particles ---------- */
  const canvas = document.getElementById("particles");
  const ctx = canvas ? canvas.getContext("2d") : null;
  let particles = [], W = 0, H = 0, dpr = 1, raf = 0;

  function sizeCanvas() {
    if (!canvas) return;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.width = Math.floor(window.innerWidth * dpr);
    H = canvas.height = Math.floor(window.innerHeight * dpr);
    const count = Math.round(Math.min(64, window.innerWidth / 24));
    particles = Array.from({ length: count }, () => ({
      x: Math.random() * W, y: Math.random() * H,
      r: (Math.random() * 1.3 + 0.4) * dpr,
      vx: (Math.random() - 0.5) * 0.14 * dpr,
      vy: -(Math.random() * 0.2 + 0.04) * dpr,
      a: Math.random() * 0.45 + 0.12,
      c: Math.random() < 0.5 ? "100,139,255" : "164,119,255",
    }));
  }

  function frame() {
    raf = 0;
    if (!ctx || !animOn()) { if (ctx) ctx.clearRect(0, 0, W, H); return; }
    raf = requestAnimationFrame(frame);
    if (document.hidden) return;
    ctx.clearRect(0, 0, W, H);
    for (const p of particles) {
      p.x += p.vx; p.y += p.vy;
      if (p.y < -5) { p.y = H + 5; p.x = Math.random() * W; }
      if (p.x < -5) p.x = W + 5; else if (p.x > W + 5) p.x = -5;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(" + p.c + "," + p.a + ")";
      ctx.fill();
    }
  }
  function startParticles() { if (!raf && ctx) raf = requestAnimationFrame(frame); }

  C.setAnimations = function (on) {
    root.dataset.anim = on ? "on" : "off";
    try { localStorage.setItem("cordx-anim", on ? "1" : "0"); } catch (e) {}
    startParticles();
  };

  /* ---------- Grid spotlight: the background grid lights up around the pointer ---------- */
  const lit = document.getElementById("gridLit");
  let spotRaf = 0, sx = 0, sy = 0;
  document.addEventListener("pointermove", function (e) {
    if (e.pointerType === "touch" || !lit) return;
    sx = e.clientX; sy = e.clientY;
    root.classList.add("spot");
    if (!spotRaf) spotRaf = requestAnimationFrame(function () {
      spotRaf = 0;
      lit.style.setProperty("--cx", sx + "px");
      lit.style.setProperty("--cy", sy + "px");
    });
  }, { passive: true });
  root.addEventListener("mouseleave", function () { root.classList.remove("spot"); });

  /* ---------- Card tilt with a light that follows the pointer ---------- */
  let tiltEl = null;
  function resetTilt(el) {
    el.style.setProperty("--rx", "0deg");
    el.style.setProperty("--ry", "0deg");
  }
  document.addEventListener("pointermove", function (e) {
    if (e.pointerType === "touch" || !animOn()) return;
    const el = e.target.closest ? e.target.closest(".tilt") : null;
    if (tiltEl && tiltEl !== el) resetTilt(tiltEl);
    tiltEl = el;
    if (!el) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
    el.style.setProperty("--ry", ((x - 0.5) * 9).toFixed(2) + "deg");
    el.style.setProperty("--rx", ((0.5 - y) * 7).toFixed(2) + "deg");
    el.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
    el.style.setProperty("--my", (y * 100).toFixed(1) + "%");
  }, { passive: true });
  root.addEventListener("mouseleave", function () { if (tiltEl) resetTilt(tiltEl); });

  /* ---------- Click ripple ---------- */
  document.addEventListener("pointerdown", function (e) {
    if (!animOn()) return;
    const host = e.target.closest ? e.target.closest(".btn, .icon-btn, .send-btn, .card, .chip") : null;
    if (!host || host.disabled) return;
    const r = host.getBoundingClientRect();
    const dot = document.createElement("span");
    dot.className = "ripple";
    dot.style.left = e.clientX - r.left + "px";
    dot.style.top = e.clientY - r.top + "px";
    host.appendChild(dot);
    dot.addEventListener("animationend", function () { dot.remove(); });
  });

  /* ---------- One orchestrated intro ---------- */
  C.intro = function () {
    if (!window.gsap || !animOn()) return;
    const g = window.gsap;
    const tl = g.timeline({ defaults: { ease: "power3.out" } });
    tl.from(".sidebar", { x: -36, autoAlpha: 0, duration: 0.7, clearProps: "all" }, 0)
      .from("#heroTitle span", { y: 56, autoAlpha: 0, rotateX: -50, duration: 0.9, stagger: 0.08, clearProps: "all" }, 0.1)
      .from(".hero-tag, .hero-sub", { y: 16, autoAlpha: 0, duration: 0.7, stagger: 0.1, clearProps: "all" }, 0.65)
      .from(".composer", { y: 26, autoAlpha: 0, scale: 0.97, duration: 0.8, clearProps: "all" }, 0.8)
      .from(".card", { y: 22, autoAlpha: 0, duration: 0.6, stagger: 0.06, clearProps: "all" }, 1.0);
  };

  /* ---------- Toasts ---------- */
  C.toast = function (message, type) {
    const host = document.getElementById("toasts");
    if (!host) return;
    const t = document.createElement("div");
    t.className = "toast glass " + (type || "");
    t.setAttribute("role", type === "err" ? "alert" : "status");
    t.innerHTML = '<i data-lucide="' + (type === "err" ? "triangle-alert" : "check") + '"></i><span></span>';
    t.querySelector("span").textContent = message;
    host.appendChild(t);
    C.icons();
    setTimeout(function () { t.style.transition = "opacity .3s"; t.style.opacity = "0"; setTimeout(function () { t.remove(); }, 320); }, type === "err" ? 5200 : 2200);
  };

  C.copyText = async function (text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) {
      const ta = document.createElement("textarea");
      ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      let ok = false;
      try { ok = document.execCommand("copy"); } catch (err) {}
      ta.remove();
      return ok;
    }
  };

  window.addEventListener("resize", function () { sizeCanvas(); });
  document.addEventListener("visibilitychange", startParticles);
  reduced.addEventListener && reduced.addEventListener("change", startParticles);
  sizeCanvas();
  startParticles();
})();
