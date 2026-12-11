/* SHAHANA portfolio interactions */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- Starfield (canvas) with parallax ----
  const cv = $("#stars"), cx = cv.getContext("2d"); let stars = [], px = 0, py = 0;
  function sizeStars() {
    cv.width = innerWidth; cv.height = innerHeight;
    stars = Array.from({length: Math.min(220, innerWidth / 5)}, () => ({x: Math.random() * cv.width, y: Math.random() * cv.height,
      r: Math.random() * 1.4 + .3, d: Math.random() * .9 + .1, t: Math.random() * 6}));
  }
  function drawStars(t) {
    cx.clearRect(0, 0, cv.width, cv.height);
    for (const s of stars) {
      const a = .45 + .55 * Math.sin(t / 900 + s.t);
      cx.fillStyle = `rgba(${s.d > .6 ? "109,234,255" : "244,241,255"},${a})`;
      cx.beginPath(); cx.arc((s.x + px * s.d * 30 + cv.width) % cv.width, (s.y + py * s.d * 30 + cv.height) % cv.height, s.r, 0, 7); cx.fill();
    }
    if (!reduce) requestAnimationFrame(drawStars);
  }
  addEventListener("resize", sizeStars); sizeStars(); requestAnimationFrame(drawStars);

  // ---- Mouse tilt of the glass box + parallax of background ----
  const glass = $("#glass"), neb = $(".nebula"), planets = $$(".planet");
  addEventListener("mousemove", e => {
    const x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5; px = x; py = y;
    if (reduce || innerWidth < 860) return;
    glass.style.transform = `rotateY(${x * 7}deg) rotateX(${-y * 5}deg)`;
    neb.style.transform = `translate(${x * -30}px,${y * -30}px)`;
    planets.forEach((p, i) => p.style.transform = `translate(${x * (i + 1) * -24}px,${y * (i + 1) * -24}px)`);
  });
  glass.addEventListener("mouseleave", () => glass.style.transform = "");

  // 3D tilt on project cards
  $$(".card").forEach(c => {
    c.addEventListener("mousemove", e => {
      if (reduce) return; const r = c.getBoundingClientRect();
      c.style.transform = `rotateY(${((e.clientX - r.left) / r.width - .5) * 14}deg) rotateX(${-((e.clientY - r.top) / r.height - .5) * 14}deg) translateZ(8px)`;
    });
    c.addEventListener("mouseleave", () => c.style.transform = "");
  });

  // ---- Section navigation ----
  const views = $$(".view"), links = $$("[data-go]"), nav = $("#nav"), glow = $("#navGlow"), burger = $("#burger");
  function go(id) {
    if (!$("#" + id)) id = "home";
    views.forEach(v => v.classList.toggle("active", v.id === id));
    $$("nav a").forEach(a => a.classList.toggle("on", a.dataset.go === id));
    const on = $("nav a.on");
    if (on) { glow.style.opacity = 1; glow.style.left = on.offsetLeft + "px"; glow.style.width = on.offsetWidth + "px"; } else glow.style.opacity = 0;
    $("#" + id).scrollTop = 0;
    nav.classList.remove("open"); burger.setAttribute("aria-expanded", "false");
  }
  links.forEach(a => a.addEventListener("click", e => { e.preventDefault(); history.replaceState(null, "", "#" + a.dataset.go); go(a.dataset.go); }));
  burger.addEventListener("click", () => burger.setAttribute("aria-expanded", nav.classList.toggle("open")));
  addEventListener("hashchange", () => go(location.hash.slice(1)));
  addEventListener("resize", () => go($(".view.active").id));
  go(location.hash.slice(1) || "home");

  // ---- Skills: explosion reveal ----
  const burst = $("#burst");
  function explode(btn) {
    const sec = $("#skills"), b = btn.getBoundingClientRect(), s = sec.getBoundingClientRect();
    burst.style.left = (b.left + b.width / 2 - s.left) + "px"; burst.style.top = (b.top + b.height / 2 - s.top + sec.scrollTop) + "px";
    burst.innerHTML = '<span class="shock"></span>';
    if (reduce) return;
    for (let i = 0; i < 44; i++) {
      const a = Math.random() * 6.28, d = 80 + Math.random() * 220, p = document.createElement("i");
      p.style.cssText = `--x:${Math.cos(a) * d}px;--y:${Math.sin(a) * d}px;--c:${i % 2 ? "#6DEAFF" : "#A77BFF"}`; burst.append(p);
    }
    setTimeout(() => burst.innerHTML = "", 1000);
  }
  $$("[data-skill]").forEach(btn => btn.addEventListener("click", () => {
    explode(btn);
    $$(".holo-panel").forEach(p => p.hidden = true);
    setTimeout(() => { const p = $("#panel-" + btn.dataset.skill); p.hidden = false; p.scrollIntoView({behavior: "smooth", block: "nearest"}); }, reduce ? 0 : 250);
  }));
  $$("[data-close]").forEach(x => x.addEventListener("click", () => x.parentElement.hidden = true));

  // ---- Contact form: frontend validation, then POST to Flask ----
  const form = $("#contactForm"), status = $("#formStatus"), mail = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
  form.addEventListener("submit", async e => {
    e.preventDefault(); const d = Object.fromEntries(new FormData(form)); let bad = [];
    for (const k in d) d[k] = d[k].trim();
    if (!d.name) bad.push("name"); if (!mail.test(d.email)) bad.push("email");
    if (!d.subject) bad.push("subject"); if (d.message.length < 5) bad.push("message");
    $$("input,textarea", form).forEach(i => i.classList.toggle("bad", bad.includes(i.name)));
    status.className = "err";
    if (bad.length) { status.textContent = "Please fix: " + bad.join(", ") + "."; return; }
    try {
      const r = await fetch("/api/contact", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)});
      const j = await r.json(); if (!j.ok) throw 0;
      status.className = "ok"; status.textContent = "Message sent. Thank you!"; form.reset();
    } catch { status.textContent = "Could not send. The backend may be offline, and nothing was stored."; }
  });
})();
