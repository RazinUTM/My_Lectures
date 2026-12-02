/* My slide ink (Conteng saya): the student writes on the slides with a pen, a finger or the mouse, and the ink is
   kept, slide by slide, so that the slides with their own writing can be seen again, printed or saved as a PDF
   before the examination, as the students used to do on the PDF of the slides.
   T&L app template, version 0.1 (30 Nov 2026), a prototype on SEAA 4243 Parts 1-2 at the lecturer's request; it
   replaces the typed "My notes" of the same day, which the lecturer found more complex than needed.
   Source of record: My_Lectures/SEAA4243-FEM/shared/slideink.js. Change it here first; copies follow if the
   prototype is adopted.

   One self-contained file with no dependencies, inlined by sitelib.page() as the last script on the pages whose
   window.COURSE carries a "slideink" entry:
     part page    {mode: "part", parts: [[n, folder, title_en, title_ms], ...]}
     course home  {mode: "home", parts: [...]}   fills #ikhome; window.RZInk.merge for the progress import
   On a part page it adds a row under the slide bar (Conteng saya · Buku Nota Saya, and the tools while writing) and
   an ink layer over the slide. It reads the engine's state (COURSE_API.state.slide, #svcount, the slides in #svcv)
   and turns slides through window.RZ.goSlide; it changes nothing in the engine.

   Why on the slides only: a slide has a fixed size (1920 x 1080, scaled to the screen), so ink kept in slide
   coordinates lies on the same words on every screen. Ink on the notes would drift as the text reflows with the
   screen width, the language and the text size.

   The ink: an SVG layer with viewBox 0 0 1920 1080 over the slide frame. A stroke is a pen (r, b, k, w, g) or the
   highlighter (y) and its points in slide units, thinned while drawn and simplified when the pen lifts. The eraser
   removes a whole stroke. Undo takes back a stroke, an erasure or a "Clear this slide". While writing, a click or a
   swipe on the slide no longer turns it; the arrow keys and the buttons still do. A pen, once seen, makes touches
   on the slide ignored (the palm). Esc ends writing; Ctrl/Cmd+Z is Undo.

   Storage: one localStorage key per course, "<prefix>-slideink-v1" = {v: 1, s: {"p<part>/<slide no.>": {k:
   [strokes], u: last change, t: slide title}}, backup: last backup file, pa: persistent storage asked}. Every save
   reads the key afresh and changes one slide, so two tabs do not overwrite each other; the "storage" event
   redraws. An unreadable key is copied to "<key>-broken" before anything is written over it, and if the copy
   cannot be made nothing is written. Ink never leaves the browser except in the backup file the student saves;
   an imported file is merged slide by slide (the newer change wins), and every value in it is checked and limited.
   The course home's progress export carries the key (its prefix is the course's); its import merges it through
   window.RZInk.merge, and "Erase all progress" keeps it.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var D = document, H = D.documentElement, C = window.COURSE || {}, M = C.slideink;
  if (!M || window.RZInk || !D.body) return;

  var PFX = String(C.prefix || "seaa4243"), KEY = PFX + "-slideink-v1", PART = +C.part || 0, MODE = M.mode || "part";
  var PARTS = Array.isArray(M.parts) ? M.parts : [];
  var W = 1920, HT = 1080, NS = "http://www.w3.org/2000/svg", STALE = 14 * 864e5, MAXFILE = 8e6;
  var PENS = { r: { c: "#e0202c", w: 6, a: 1 }, b: { c: "#1463d6", w: 6, a: 1 }, k: { c: "#151515", w: 6, a: 1 }, w: { c: "#ffffff", w: 6, a: 1 }, g: { c: "#12964a", w: 6, a: 1 }, y: { c: "#ffd400", w: 30, a: 0.4 } };
  var PEN_NAMES = { r: ["Red pen", "Pen merah"], b: ["Blue pen", "Pen biru"], k: ["Black pen", "Pen hitam"], w: ["White pen (for dark slides)", "Pen putih (untuk slide gelap)"], g: ["Green pen", "Pen hijau"], y: ["Highlighter", "Penanda"] };
  var IDRE = /^p(\d{1,2})\/(\d{1,3})$/;

  /* ---------- small helpers ---------- */
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); }
  function isMs() { return H.getAttribute("data-lang") === "ms"; }
  function L(en, ms) { return isMs() ? ms : en; }
  function bi(en, ms) { return '<span class="en">' + en + '</span><span class="ms">' + ms + '</span>'; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function el(tag, cls, html) { var x = D.createElement(tag); if (cls) x.className = cls; if (html != null) x.innerHTML = html; return x; }
  function btn(cls, html) { var b = el("button", cls, html); b.type = "button"; return b; }
  function tip(x, en, ms) { x.setAttribute("data-ik-tt-en", en); x.setAttribute("data-ik-tt-ms", ms); var t = L(en, ms); x.title = t; x.setAttribute("aria-label", t); }
  function relabel(root) { $$("[data-ik-tt-en]", root).forEach(function (x) { var t = L(x.getAttribute("data-ik-tt-en"), x.getAttribute("data-ik-tt-ms")); x.title = t; x.setAttribute("aria-label", t); }); }
  function now() { return Date.now(); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function day(t, lang) { try { return new Date(t).toLocaleDateString(lang === "ms" ? "ms-MY" : "en-GB", { day: "numeric", month: "short", year: "numeric" }); } catch (e) { return new Date(t).toISOString().slice(0, 10); } }
  var PAGEKEYS = /^(Arrow(Left|Right|Up|Down)|Page(Up|Down)|Home|End| |Spacebar)$/;
  function own(x) { x.addEventListener("keydown", function (e) { if (PAGEKEYS.test(e.key)) e.stopPropagation(); }); }   /* keys on these controls never turn the slide */

  /* ---------- the store ---------- */
  function num(v) { return typeof v === "number" && isFinite(v) && v >= 0 ? v : 0; }
  function stamp(v) { return Math.min(num(v), now()); }
  function cleanStroke(k) {
    if (!k || typeof k !== "object" || typeof k.c !== "string" || !PENS.hasOwnProperty(k.c) || !Array.isArray(k.p)) return null;
    var p = [], n = Math.min(k.p.length, 4000) & ~1;
    for (var i = 0; i < n; i += 2) {
      var x = k.p[i], y = k.p[i + 1];
      if (typeof x !== "number" || typeof y !== "number" || !isFinite(x) || !isFinite(y)) return null;
      p.push(clamp(Math.round(x), -40, W + 40), clamp(Math.round(y), -40, HT + 40));
    }
    return p.length >= 2 ? { c: k.c, p: p } : null;
  }
  function cleanSlide(id, o) {
    if (!IDRE.test(String(id)) || !o || typeof o !== "object" || !Array.isArray(o.k)) return null;
    var k = o.k.slice(0, 800).map(cleanStroke).filter(Boolean);
    return k.length ? { k: k, u: stamp(o.u), t: typeof o.t === "string" ? o.t.slice(0, 200) : "" } : null;
  }
  function cleanStore(o) {
    var d = { v: 1, s: {}, backup: 0, pa: false };
    if (!o || typeof o !== "object") return d;
    d.backup = stamp(o.backup); d.pa = o.pa === true;
    var ss = o.s && typeof o.s === "object" ? o.s : {};
    Object.keys(ss).forEach(function (id) { var c = cleanSlide(id, ss[id]); if (c) d.s[id] = c; });
    return d;
  }
  function read() {
    var raw = null;
    try { raw = localStorage.getItem(KEY); } catch (e) { var b = cleanStore(null); b.broken = true; return b; }
    if (!raw) return cleanStore(null);
    try { return cleanStore(JSON.parse(raw)); }
    catch (e) {                                /* keep what could not be read before anything is written over it */
      var d = cleanStore(null);
      try { var k0 = localStorage.getItem(KEY + "-broken"); if (k0 !== raw) { if (k0) d.broken = true; else localStorage.setItem(KEY + "-broken", raw); } }
      catch (e2) { d.broken = true; }
      return d;
    }
  }
  function write(d) { if (d.broken) return false; try { localStorage.setItem(KEY, JSON.stringify({ v: 1, s: d.s, backup: d.backup, pa: d.pa })); return true; } catch (e) { return false; } }
  function putSlide(id, strokes, title) {
    var d = read();
    if (strokes && strokes.length) d.s[id] = { k: strokes.map(function (s) { return { c: s.c, p: s.p }; }), u: now(), t: title || "" };
    else delete d.s[id];
    if (!write(d)) return null;
    if (!d.pa) { d.pa = true; write(d); try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {}); } catch (e) {} }
    return d;
  }
  function merge(src) {
    var inc = cleanStore(src), d = read(), r = { added: 0, updated: 0, same: 0, ok: true };
    Object.keys(inc.s).forEach(function (id) { var a = inc.s[id], b = d.s[id]; if (!b) { d.s[id] = a; r.added++; } else if (a.u > b.u) { d.s[id] = a; r.updated++; } else r.same++; });
    if (r.added || r.updated) r.ok = write(d);
    if (r.ok) refreshAll();
    return r;
  }
  function dataOfFile(j) {
    if (!j || typeof j !== "object") return null;
    if (j.course != null && (typeof j.course !== "string" || j.course.toLowerCase() !== PFX.toLowerCase())) return null;
    if (j.format === "rz-slideink" && j.data && typeof j.data === "object") return j.data;
    if (j.data && typeof j.data === "object" && j.data[KEY]) return j.data[KEY];   /* the course home's progress export */
    if (j.s && typeof j.s === "object") return j;                                  /* the store itself */
    return null;
  }
  function markBackup() { var d = read(); d.backup = now(); if (write(d)) refreshAll(); }
  function countByPart(d) { var c = {}; Object.keys(d.s).forEach(function (id) { var p = +IDRE.exec(id)[1]; c[p] = (c[p] || 0) + 1; }); return c; }
  function firstSlide(d, part) { var best = null; Object.keys(d.s).forEach(function (id) { var m = IDRE.exec(id); if (+m[1] === part && (best === null || +m[2] < best)) best = +m[2]; }); return best; }

  /* ---------- drawing ---------- */
  function pathD(p) {
    if (p.length === 2) return "M" + p[0] + " " + p[1] + "l0.1 0";
    if (p.length === 4) return "M" + p[0] + " " + p[1] + "L" + p[2] + " " + p[3];
    var d = "M" + p[0] + " " + p[1], i;
    for (i = 2; i < p.length - 2; i += 2) d += "Q" + p[i] + " " + p[i + 1] + " " + ((p[i] + p[i + 2]) / 2) + " " + ((p[i + 1] + p[i + 3]) / 2);
    return d + "L" + p[p.length - 2] + " " + p[p.length - 1];
  }
  function strokeEl(s) {
    var pen = PENS[s.c], e = D.createElementNS(NS, "path");
    e.setAttribute("d", pathD(s.p)); e.setAttribute("fill", "none"); e.setAttribute("stroke", pen.c); e.setAttribute("stroke-width", pen.w);
    e.setAttribute("stroke-linecap", "round"); e.setAttribute("stroke-linejoin", "round"); if (pen.a < 1) e.setAttribute("stroke-opacity", pen.a);
    return e;
  }
  function inkSvg(strokes) {
    var s = D.createElementNS(NS, "svg"); s.setAttribute("viewBox", "0 0 " + W + " " + HT); s.setAttribute("preserveAspectRatio", "none"); s.setAttribute("class", "ik-ink"); s.setAttribute("aria-hidden", "true");
    strokes.filter(function (k) { return k.c === "y"; }).concat(strokes.filter(function (k) { return k.c !== "y"; })).forEach(function (k) { s.appendChild(strokeEl(k)); });   /* highlighter under the pens */
    return s;
  }
  /* Ramer-Douglas-Peucker on a flat [x, y, x, y, ...] list */
  function simplify(p, eps) {
    var n = p.length / 2; if (n < 3) return p;
    var keep = new Uint8Array(n); keep[0] = keep[n - 1] = 1;
    (function rdp(a, b) {
      var ax = p[2 * a], ay = p[2 * a + 1], bx = p[2 * b], by = p[2 * b + 1], dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy, mi = -1, md = eps * eps;
      for (var i = a + 1; i < b; i++) {
        var px = p[2 * i] - ax, py = p[2 * i + 1] - ay, t = l2 ? clamp((px * dx + py * dy) / l2, 0, 1) : 0, qx = px - t * dx, qy = py - t * dy, dd = qx * qx + qy * qy;
        if (dd > md) { md = dd; mi = i; }
      }
      if (mi > 0) { keep[mi] = 1; rdp(a, mi); rdp(mi, b); }
    })(0, n - 1);
    var out = []; for (var i = 0; i < n; i++) if (keep[i]) out.push(p[2 * i], p[2 * i + 1]);
    return out;
  }
  function near(s, x, y, r) {
    var p = s.p, rr = r + PENS[s.c].w / 2, r2 = rr * rr;
    if (p.length === 2) { var ex = p[0] - x, ey = p[1] - y; return ex * ex + ey * ey <= r2; }
    for (var i = 0; i + 3 < p.length; i += 2) {
      var ax = p[i], ay = p[i + 1], dx = p[i + 2] - ax, dy = p[i + 3] - ay, l2 = dx * dx + dy * dy, t = l2 ? clamp(((x - ax) * dx + (y - ay) * dy) / l2, 0, 1) : 0, qx = ax + t * dx - x, qy = ay + t * dy - y;
      if (qx * qx + qy * qy <= r2) return true;
    }
    return false;
  }

  /* ---------- styles ---------- */
  var css = el("style");
  css.textContent =
    ".ik-ctl{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:8px 0 4px}" +
    ".ik-ctl .btn[aria-pressed=true]{background:var(--accent,#830f3e);border-color:var(--accent,#830f3e);color:var(--accent-fg,#fff)}" +
    ".ik-n{display:inline-block;min-width:1.5em;margin-left:4px;padding:0 5px;border-radius:999px;background:var(--gold,#e3a130);color:#1d1406;font-size:11.5px;line-height:1.6;text-align:center}.ik-n:empty{display:none}" +
    ".ik-tools{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:4px 8px;border:1px solid var(--line,#ccc);border-radius:10px;background:var(--panel,#fff)}.ik-tools[hidden]{display:none}" +
    ".ik-sw{width:34px;height:34px;padding:0;border:2px solid transparent;border-radius:50%;background:var(--panel,#fff);cursor:pointer;display:inline-flex;align-items:center;justify-content:center}" +
    ".ik-sw i{display:block;width:20px;height:20px;border-radius:50%;box-shadow:0 0 0 1px rgba(0,0,0,.25)}.ik-sw[data-pen=y] i{width:24px;height:12px;border-radius:3px}" +
    ".ik-sw[aria-pressed=true]{border-color:var(--fg,#222)}" +
    ".ik-tb{min-height:34px;padding:0 10px;border:1px solid var(--line,#ccc);border-radius:8px;background:var(--panel,#fff);color:var(--fg,#222);font:500 calc(13px*var(--ts,1)) var(--font-ui,system-ui,sans-serif);cursor:pointer}" +
    ".ik-tb[aria-pressed=true]{background:var(--fg,#222);color:var(--panel,#fff)}.ik-tb:disabled{opacity:.45;cursor:default}.ik-tb.ik-armed{border-color:var(--bad,#b42318);color:var(--bad,#b42318);font-weight:600}" +
    ".ik-sep{width:1px;align-self:stretch;background:var(--line,#ccc);margin:2px 2px}" +
    ".ik-st{font-size:calc(12.5px*var(--ts,1));color:var(--muted,#666)}.ik-st[data-bad]{color:var(--bad,#b42318);font-weight:600}" +
    ".ik-layer{position:absolute;left:0;top:0;width:100%;height:100%;z-index:2;pointer-events:none;overflow:visible}" +
    ".frame.ik-on .ik-layer{pointer-events:auto;cursor:crosshair;touch-action:none}" +
    ".frame.ik-on{box-shadow:0 0 0 3px var(--gold,#e3a130)}" +
    ".ik-float{position:absolute;top:8px;left:50%;transform:translateX(-50%);z-index:5;margin:0;padding:6px 8px;border-radius:12px;background:rgba(255,255,255,.94);box-shadow:0 2px 12px rgba(0,0,0,.35);max-width:calc(100% - 16px)}" +
    ".ik-thumb{position:relative;overflow:hidden;aspect-ratio:16/9;border:1px solid var(--line,#ccc);border-radius:6px;background:#fbfbf8}" +
    ".ik-thumb .cv{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;pointer-events:none}" +
    ".ik-thumb .cv .sl{display:block!important;position:absolute;inset:0;width:1920px;height:1080px}" +
    ".ik-thumb .ik-ink,.ik-pp .ik-ink{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}" +
    ".ik-dlg{width:min(980px,calc(100vw - 16px));max-height:calc(100vh - 32px);padding:0;border:1px solid var(--line,#ccc);border-radius:14px;background:var(--panel,#fff);color:var(--fg,#222)}" +
    ".ik-dlg::backdrop{background:rgba(0,0,0,.5)}" +
    ".ik-dh{position:sticky;top:0;z-index:1;display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line,#ddd);background:var(--panel,#fff)}.ik-dh h2{flex:1;margin:0;font-size:calc(18px*var(--ts,1))}" +
    ".ik-db{padding:14px 16px 18px;font-family:var(--font-ui,system-ui,sans-serif)}" +
    ".ik-bk{margin:0 0 12px;padding:8px 10px;border-radius:8px;border:1px solid var(--line,#ddd);background:var(--panel2,#f6f6f6);font-size:calc(13.5px*var(--ts,1));color:var(--muted,#555)}.ik-bk.warn{border-color:var(--gold,#e3a130);background:var(--note-bg,#fff4e0);color:var(--fg,#222)}" +
    ".ik-acts{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}" +
    ".ik-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}" +
    ".ik-card{display:flex;flex-direction:column;gap:6px;padding:0;border:0;background:none;color:var(--fg,#222);text-align:left;font:inherit;cursor:pointer}" +
    ".ik-card:hover .ik-thumb,.ik-card:focus-visible .ik-thumb{outline:3px solid var(--accent,#830f3e);outline-offset:1px}" +
    ".ik-cap{font-size:calc(13px*var(--ts,1));line-height:1.35}.ik-cap b{font-variant-numeric:tabular-nums}" +
    ".ik-empty{padding:14px;border:1px dashed var(--line,#ccc);border-radius:10px;color:var(--muted,#555)}" +
    ".ik-other{margin:16px 0 0;font-size:calc(14px*var(--ts,1))}.ik-priv{margin:14px 0 0;font-size:calc(13px*var(--ts,1));color:var(--muted,#555)}" +
    ".ik-print{display:none}" +
    "@media print{html.ik-printing body>*:not(.ik-print){display:none!important}html.ik-printing .ik-print{display:block!important}" +
    ".ik-pp{break-after:page;page-break-after:always;margin:0}.ik-pp:last-child{break-after:auto;page-break-after:auto}" +
    ".ik-pp p{margin:0 0 4px;font:12px var(--font-ui,sans-serif);color:#333}.ik-pp .ik-thumb{border:1px solid #999}" +
    ".ik-ctl,.ik-layer{display:none!important}}";
  D.head.appendChild(css);

  var ICON_PEN = '<span aria-hidden="true">✎</span> ';

  /* ---------- the course home: one line per part ---------- */
  var homeEl = null;
  function paintHome() {
    if (!homeEl) return;
    var d = read(), c = countByPart(d), parts = PARTS.filter(function (p) { return c[p[0]]; });
    homeEl.innerHTML = parts.length ? parts.map(function (p) {
      var f = firstSlide(d, p[0]);
      return '<a href="' + esc(p[1]) + "/index.html#slides-" + f + '">' + bi(esc(p[2]), esc(p[3])) + "</a>: " + bi(c[p[0]] + (c[p[0]] === 1 ? " slide" : " slides"), c[p[0]] + " slide");
    }).join(" · ") : bi("No slide written on yet.", "Belum ada slide yang diconteng.");
  }

  /* ---------- a part page ---------- */
  var frame = null, layer = null, ctl = null, tools = null, tbtn = null, bbtn = null, st = null, uBtn = null, clrBtn = null;
  var on = false, tool = "r", cur = { id: "", k: [] }, live = null, liveEl = null, activeId = null, erasing = null, penSeen = false, undos = {}, raf = 0;

  function slideNo() {
    var api = window.COURSE_API, s = api && api.state ? +api.state.slide : NaN;
    if (!isFinite(s)) { var m = /^(\d+)/.exec(($("#svcount") || {}).textContent || ""); s = m ? +m[1] - 1 : 0; }
    return Math.max(0, s);
  }
  function slideId(i) { return "p" + PART + "/" + (i + 1); }
  function slideTitle(i) { return ((C.slideTitles || [])[i] || "").slice(0, 200); }
  function loadCur() { var i = slideNo(), id = slideId(i), s = read().s[id]; cur = { id: id, i: i, k: s ? s.k.slice() : [] }; draw(); syncTools(); }
  function draw() {
    if (!layer) return;
    while (layer.firstChild) layer.removeChild(layer.firstChild);
    cur.k.filter(function (k) { return k.c === "y"; }).concat(cur.k.filter(function (k) { return k.c !== "y"; })).forEach(function (k) { layer.appendChild(strokeEl(k)); });
    if (live) { liveEl = strokeEl(live); layer.appendChild(liveEl); }
  }
  function say(s) {
    if (!st) return; st.removeAttribute("data-bad");
    if (s === "saved") st.innerHTML = bi("Saved in this browser", "Disimpan dalam pelayar ini");
    else if (s === "fail") { st.setAttribute("data-bad", "1"); st.innerHTML = bi("Not saved: this browser's storage is full or blocked.", "Tidak disimpan: storan pelayar ini penuh atau disekat."); }
    else st.innerHTML = "";
  }
  function save() {
    var d = putSlide(cur.id, cur.k, slideTitle(cur.i));
    if (!d) { say("fail"); return; }
    say("saved"); countBadge(d);
  }
  function hist() { return undos[cur.id] || (undos[cur.id] = []); }
  function syncTools() {
    if (!tools) return;
    $$(".ik-sw", tools).forEach(function (b) { b.setAttribute("aria-pressed", String(tool === b.getAttribute("data-pen"))); });
    $(".ik-er", tools).setAttribute("aria-pressed", String(tool === "e"));
    uBtn.disabled = !hist().length; clrBtn.disabled = !cur.k.length;
    if (clrBtn.disabled) disarmClear();
  }
  function pos(e) { var r = layer.getBoundingClientRect(); return [Math.round((e.clientX - r.left) * W / r.width), Math.round((e.clientY - r.top) * HT / r.height)]; }
  function setOn(v) {
    if (v === on) return; if (!v) finish();
    on = v; frame.classList.toggle("ik-on", on); tools.hidden = !on; tbtn.setAttribute("aria-pressed", String(on));
    if (on) { loadCur(); if (!st.innerHTML) say(""); } else say("");
  }
  function eraseAt(x, y) {
    for (var i = cur.k.length - 1; i >= 0; i--) if (near(cur.k[i], x, y, 16)) { erasing.push({ i: i, s: cur.k[i] }); cur.k.splice(i, 1); }
  }
  function finish() {
    if (live) {
      live.p = simplify(live.p, 1.4); cur.k.push(live); hist().push({ a: "add", s: live });
      live = null; liveEl = null; save(); draw();
    } else if (erasing) {
      if (erasing.length) { hist().push({ a: "erase", gone: erasing }); save(); }
      erasing = null; draw();
    }
    activeId = null; syncTools();
  }
  function undo() {
    var h = hist(), a = h.pop(); if (!a) return;
    if (a.a === "add") { var i = cur.k.indexOf(a.s); if (i >= 0) cur.k.splice(i, 1); }
    else if (a.a === "erase") { for (var j = a.gone.length - 1; j >= 0; j--) cur.k.splice(Math.min(a.gone[j].i, cur.k.length), 0, a.gone[j].s); }
    else if (a.a === "clear") cur.k = a.all.slice();
    save(); draw(); syncTools();
  }
  var clrArm = 0;
  function disarmClear() { clearTimeout(clrArm); clrArm = 0; if (clrBtn) { clrBtn.classList.remove("ik-armed"); clrBtn.innerHTML = bi("Clear this slide", "Padam conteng slide ini"); } }
  function clearSlide() {
    if (!clrArm) { clrBtn.classList.add("ik-armed"); clrBtn.innerHTML = bi("Tap again to clear", "Tekan sekali lagi untuk memadam"); clrArm = setTimeout(disarmClear, 4000); return; }
    disarmClear(); finish(); if (!cur.k.length) return;
    hist().push({ a: "clear", all: cur.k.slice() }); cur.k = []; save(); draw(); syncTools();
  }
  function onSlideChange() {
    if (!layer) return;
    var id = slideId(slideNo()); if (id === cur.id) return;
    finish(); disarmClear(); say(""); loadCur();
  }
  function refreshAll() {
    if (homeEl) paintHome();
    if (layer && activeId === null) {
      var s = read().s[cur.id], k = s ? s.k : [];
      if (JSON.stringify(k) !== JSON.stringify(cur.k.map(function (x) { return { c: x.c, p: x.p }; }))) { cur.k = k.slice(); undos[cur.id] = []; draw(); syncTools(); }
      countBadge();
    }
    if (dlg && dlg.open) renderBook();
  }
  function countBadge(d) { if (!bbtn) return; var n = Object.keys((d || read()).s).filter(function (id) { return +IDRE.exec(id)[1] === PART; }).length; $(".ik-n", bbtn).textContent = n ? String(n) : ""; }

  function initPart() {
    frame = $("#svframe"); var bar = $("#v-slides .slidebar"), stage = $("#svstage");
    if (!frame || !bar || !stage) return;
    layer = D.createElementNS(NS, "svg"); layer.setAttribute("viewBox", "0 0 " + W + " " + HT); layer.setAttribute("preserveAspectRatio", "none"); layer.setAttribute("class", "ik-layer"); layer.setAttribute("aria-hidden", "true");
    frame.appendChild(layer);

    ctl = el("div", "ik-ctl");
    ctl.addEventListener("keydown", function (e) { if (e.key === " " || e.key === "Spacebar") e.stopPropagation(); });   /* Space presses the tool; the arrows still turn the slide */
    tbtn = btn("btn ghost ik-toggle", ICON_PEN + bi("My ink", "Conteng saya")); tbtn.id = "ikbtn"; tbtn.setAttribute("aria-pressed", "false");
    tip(tbtn, "Write on the slides with a pen, a finger or the mouse; it is kept in this browser", "Conteng atas slide dengan pen, jari atau mouse; ia disimpan dalam pelayar ini");
    bbtn = btn("btn ghost ik-bookbtn", bi("My notebook", "Buku Nota Saya") + '<span class="ik-n"></span>'); bbtn.id = "ikbook"; bbtn.setAttribute("aria-haspopup", "dialog");
    tip(bbtn, "My notebook: the slides I have written on, to see again, print or save as a PDF", "Buku Nota Saya: slide yang saya conteng, untuk dilihat semula, dicetak atau disimpan sebagai PDF");
    tools = el("div", "ik-tools"); tools.hidden = true; tools.setAttribute("role", "toolbar"); tip(tools, "Ink tools", "Alat conteng");
    Object.keys(PENS).forEach(function (k) { var b = btn("ik-sw", '<i style="background:' + PENS[k].c + (PENS[k].a < 1 ? ";opacity:.75" : "") + '"></i>'); b.setAttribute("data-pen", k); tip(b, PEN_NAMES[k][0], PEN_NAMES[k][1]); b.addEventListener("click", function () { tool = k; syncTools(); }); tools.appendChild(b); });
    tools.appendChild(el("span", "ik-sep"));
    var er = btn("ik-tb ik-er", bi("Eraser", "Pemadam")); tip(er, "Eraser: touch a line to remove it", "Pemadam: sentuh satu garisan untuk membuangnya"); er.addEventListener("click", function () { tool = "e"; syncTools(); }); tools.appendChild(er);
    uBtn = btn("ik-tb ik-undo", bi("Undo", "Buat asal")); tip(uBtn, "Undo (Ctrl+Z)", "Buat asal (Ctrl+Z)"); uBtn.addEventListener("click", undo); tools.appendChild(uBtn);
    clrBtn = btn("ik-tb ik-clr", bi("Clear this slide", "Padam conteng slide ini")); clrBtn.addEventListener("click", clearSlide); tools.appendChild(clrBtn);
    st = el("span", "ik-st"); st.setAttribute("aria-live", "polite"); tools.appendChild(st);
    var done = btn("ik-tb ik-done", bi("Done", "Selesai")); tip(done, "Stop writing (Esc)", "Berhenti menconteng (Esc)"); done.addEventListener("click", function () { setOn(false); tbtn.focus(); }); tools.appendChild(done);
    ctl.appendChild(tbtn); ctl.appendChild(bbtn); ctl.appendChild(tools);
    bar.parentNode.insertBefore(ctl, bar.nextSibling);
    tbtn.addEventListener("click", function () { setOn(!on); });
    bbtn.addEventListener("click", function () { setOn(false); openBook(); });

    /* writing on the slide: one pointer at a time; the slide's own click and swipe are held back while writing */
    layer.addEventListener("pointerdown", function (e) {
      if (!on || activeId !== null || (e.pointerType === "mouse" && e.button !== 0)) return;
      if (e.pointerType === "pen") penSeen = true; else if (e.pointerType === "touch" && penSeen) return;   /* the palm, once a pen has been used */
      e.preventDefault(); e.stopPropagation(); try { layer.setPointerCapture(e.pointerId); } catch (x) {}
      activeId = e.pointerId; disarmClear(); var p = pos(e);
      if (tool === "e") { erasing = []; eraseAt(p[0], p[1]); draw(); }
      else { live = { c: tool, p: [p[0], p[1]] }; liveEl = strokeEl(live); layer.appendChild(liveEl); }
    });
    layer.addEventListener("pointermove", function (e) {
      if (e.pointerId !== activeId) return; e.preventDefault(); e.stopPropagation();
      var evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e]; if (!evs.length) evs = [e];
      evs.forEach(function (ev) {
        var p = pos(ev);
        if (live) { var n = live.p.length, dx = p[0] - live.p[n - 2], dy = p[1] - live.p[n - 1]; if (dx * dx + dy * dy >= 9) live.p.push(p[0], p[1]); }
        else if (erasing) { var before = cur.k.length; eraseAt(p[0], p[1]); if (cur.k.length !== before) draw(); }
      });
      if (live && !raf) raf = requestAnimationFrame(function () { raf = 0; if (liveEl && live) liveEl.setAttribute("d", pathD(live.p)); });
    });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(function (t) { layer.addEventListener(t, function (e) { if (e.pointerId === activeId) { e.stopPropagation(); finish(); } }); });
    ["click", "touchstart", "touchend", "mousedown"].forEach(function (t) { layer.addEventListener(t, function (e) { if (on) e.stopPropagation(); }, { passive: true }); });
    layer.addEventListener("contextmenu", function (e) { if (on) e.preventDefault(); });

    D.addEventListener("keydown", function (e) {
      if (!on || (dlg && dlg.open)) return;
      if (e.key === "Escape") { setOn(false); }
      else if ((e.ctrlKey || e.metaKey) && !e.shiftKey && (e.key === "z" || e.key === "Z")) { e.preventDefault(); undo(); }
    });
    /* leaving the Slides view ends writing */
    D.addEventListener("click", function (e) { var t = e.target.closest && e.target.closest(".tab"); if (t && t.getAttribute("data-view") !== "slides") setOn(false); });
    var cnt = $("#svcount"); if (cnt && window.MutationObserver) new MutationObserver(onSlideChange).observe(cnt, { childList: true, characterData: true, subtree: true });
    /* in full screen the row goes onto the slide, so writing works there too */
    D.addEventListener("fullscreenchange", function () {
      var fs = D.fullscreenElement === stage;
      if (fs) { stage.appendChild(ctl); ctl.classList.add("ik-float"); }
      else if (ctl.parentNode === stage) { ctl.classList.remove("ik-float"); bar.parentNode.insertBefore(ctl, bar.nextSibling); }
    });
    window.addEventListener("pagehide", finish);
    loadCur(); countBadge();
  }

  /* ---------- My notebook: the slides of this part that carry ink ---------- */
  var dlg = null;
  function liveSlides() { return $$("#svcv .sl"); }
  function slideBox(i, width, strokes) {
    var box = el("div", "ik-thumb"); box.style.width = width + "px";
    var cv = el("div", "cv"); cv.style.transform = "scale(" + (width / W) + ")";
    var src = liveSlides()[i];
    if (src) { var c = src.cloneNode(true); c.classList.add("on"); c.removeAttribute("id"); $$("[id]", c).forEach(function (x) { x.removeAttribute("id"); }); cv.appendChild(c); }
    box.appendChild(cv); if (strokes && strokes.length) box.appendChild(inkSvg(strokes));
    return box;
  }
  function openBook() {
    if (typeof HTMLDialogElement !== "function") return;
    if (!dlg) {
      dlg = el("dialog", "ik-dlg"); dlg.setAttribute("aria-labelledby", "ik-dt"); own(dlg);
      var hd = el("div", "ik-dh", '<h2 id="ik-dt">' + bi("My notebook", "Buku Nota Saya") + "</h2>"), x = btn("iconbtn", "✕"); tip(x, "Close", "Tutup");
      hd.appendChild(x); dlg.appendChild(hd); dlg._b = el("div", "ik-db"); dlg.appendChild(dlg._b); D.body.appendChild(dlg);
      x.addEventListener("click", function () { dlg.close(); });
      dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
      dlg.addEventListener("close", function () { if (bbtn) bbtn.focus(); });
    }
    renderBook(); relabel(dlg); dlg.showModal();
  }
  function renderBook() {
    var b = dlg._b, d = read(), mine = Object.keys(d.s).filter(function (id) { return +IDRE.exec(id)[1] === PART; }).map(function (id) { return +IDRE.exec(id)[2]; }).sort(function (a, c) { return a - c; });
    var all = Object.keys(d.s).length, stale = all && (!d.backup || now() - d.backup > STALE), h = "";
    h += '<p style="margin:0 0 8px">' + (mine.length ? bi("You have written on <b>" + mine.length + "</b> " + (mine.length === 1 ? "slide" : "slides") + " of this part.", "Anda telah menconteng <b>" + mine.length + "</b> slide dalam bahagian ini.")
      : bi("No slide of this part has your ink yet. Press “✎ My ink” under the slide and write on it.", "Belum ada slide dalam bahagian ini yang anda conteng. Tekan “✎ Conteng saya” di bawah slide dan conteng di atasnya.")) + "</p>";
    h += '<p class="ik-bk' + (stale ? " warn" : "") + '">' + (d.backup ? bi("Last backup file: " + day(d.backup, "en") + ".", "Fail backup terakhir: " + day(d.backup, "ms") + ".") : bi("No backup file yet.", "Belum ada fail backup.")) + " " +
      bi("Your ink is kept in this browser only. Save a backup file now and then (keep it in Google Drive or OneDrive, or e-mail it to yourself), and import it on another device or after the browser has been cleared.",
        "Conteng anda disimpan dalam pelayar ini sahaja. Simpan fail backup sekali-sekala (letak di Google Drive atau OneDrive, atau e-mel kepada diri sendiri), dan import fail itu pada peranti lain atau selepas pelayar dikosongkan.") + "</p>";
    h += '<div class="ik-acts">' +
      '<button type="button" class="btn ik-pr1"' + (mine.length ? "" : " disabled") + ">" + bi("Print the slides I wrote on (PDF)", "Cetak slide yang saya conteng (PDF)") + "</button>" +
      '<button type="button" class="btn ghost ik-pra">' + bi("Print all slides, with my ink (PDF)", "Cetak semua slide, dengan conteng saya (PDF)") + "</button>" +
      '<button type="button" class="btn ghost ik-exp"><span class="dl" aria-hidden="true">⤓</span> ' + bi("Save a backup file", "Simpan fail backup") + "</button>" +
      '<button type="button" class="btn ghost ik-implab">' + bi("Import a backup file…", "Import fail backup…") + '</button><input type="file" class="ik-imp" accept="application/json,.json" hidden>' +
      '<span class="savemsg ik-msg" aria-live="polite"></span></div>';
    b.innerHTML = h;
    var grid = el("div", "ik-grid");
    mine.forEach(function (n) {
      var card = btn("ik-card"); card.setAttribute("data-slide", n);
      card.appendChild(slideBox(n - 1, 220, d.s["p" + PART + "/" + n].k));
      var t = slideTitle(n - 1) || d.s["p" + PART + "/" + n].t;
      card.appendChild(el("span", "ik-cap", "<b>" + n + "</b> · " + esc(t)));
      tip(card, "Go to slide " + n, "Pergi ke slide " + n);
      card.addEventListener("click", function () { dlg.close(); if (window.RZ && window.RZ.goSlide) window.RZ.goSlide(n - 1); });
      grid.appendChild(card);
    });
    if (mine.length) b.appendChild(grid);
    var c = countByPart(d), others = PARTS.filter(function (p) { return p[0] !== PART && c[p[0]]; });
    if (others.length) {
      var o = el("p", "ik-other", "<b>" + bi("Other parts:", "Bahagian lain:") + "</b> " + others.map(function (p) {
        return '<a href="../' + esc(p[1]) + "/index.html#slides-" + firstSlide(d, p[0]) + '">' + bi(esc(p[2]), esc(p[3])) + "</a> (" + bi(c[p[0]] + (c[p[0]] === 1 ? " slide" : " slides"), c[p[0]] + " slide") + ")";
      }).join(" · "));
      b.appendChild(o);
    }
    b.appendChild(el("p", "ik-priv", bi("Only you see this ink: it is stored in this browser and is never sent anywhere. It is not marked and not seen by the lecturer. On an iPhone or iPad, add the course page to the Home Screen, or Safari may clear it after some weeks without a visit.",
      "Hanya anda yang melihat conteng ini: ia disimpan dalam pelayar ini dan tidak dihantar ke mana-mana. Ia tidak dinilai dan tidak dilihat oleh pensyarah. Pada iPhone atau iPad, tambah halaman kursus ke Home Screen, jika tidak Safari mungkin memadamnya selepas beberapa minggu tanpa lawatan.")));
    relabel(b);
    $(".ik-pr1", b).addEventListener("click", function () { printSlides(false); });
    $(".ik-pra", b).addEventListener("click", function () { printSlides(true); });
    $(".ik-exp", b).addEventListener("click", function () { exportFile(this, $(".ik-msg", b)); });
    $(".ik-implab", b).addEventListener("click", function () { $(".ik-imp", b).click(); });
    $(".ik-imp", b).addEventListener("change", function () { importFile(this, $(".ik-msg", b)); });
  }
  function partName() { for (var i = 0; i < PARTS.length; i++) if (PARTS[i][0] === PART) return L(PARTS[i][2], PARTS[i][3]); return "SEAA 4243"; }
  /* print: one slide per page (landscape), the slide as it is with the ink over it */
  function printSlides(all) {
    var d = read(), n = liveSlides().length || (C.slides || 0), list = [];
    for (var i = 0; i < n; i++) { var s = d.s[slideId(i)]; if (all || s) list.push([i, s ? s.k : []]); }
    if (!list.length) return;
    $$(".ik-print, style.ik-page").forEach(function (x) { x.remove(); });   /* what an earlier print left behind */
    var box = el("div", "ik-print"), pg = el("style"); pg.className = "ik-page";
    pg.textContent = "@page{size:A4 landscape;margin:10mm}";
    list.forEach(function (x) {
      var p = el("div", "ik-pp"); p.appendChild(el("p", null, esc(partName()) + " · Slide " + (x[0] + 1) + (slideTitle(x[0]) ? " · " + esc(slideTitle(x[0])) : "")));
      p.appendChild(slideBox(x[0], 1000, x[1])); box.appendChild(p);
    });
    D.body.appendChild(box); D.head.appendChild(pg); H.classList.add("ik-printing");
    if (dlg && dlg.open) dlg.close();
    var gone = false;
    function clean() { if (gone) return; gone = true; H.classList.remove("ik-printing"); box.remove(); pg.remove(); window.removeEventListener("afterprint", clean); }
    window.addEventListener("afterprint", clean);
    setTimeout(function () { window.print(); setTimeout(clean, 60000); }, 300);   /* a moment for the cloned images to be laid out */
  }
  function exportFile(b, msg) {
    var d = read(), out = { format: "rz-slideink", v: 1, course: PFX, exported: new Date().toISOString(), data: { v: 1, s: d.s } };
    var blob = new Blob([JSON.stringify(out)], { type: "application/json" }), name = PFX + "-my-slide-ink-" + new Date().toISOString().slice(0, 10) + ".json";
    var api = window.COURSE_API;
    var done = function (said) { markBackup(); var m = dlg && dlg.open ? $(".ik-msg", dlg) : msg; if (m) m.innerHTML = said; };
    if (api && api.saveFile) {
      var r = api.saveFile(blob, name, msg, b);
      if (r && r.then) r.then(function () { var en = $(".en", msg); if (en && /^(Saved|Download started)/.test(en.textContent)) done(msg.innerHTML); }, function () {});
    } else { var u = URL.createObjectURL(blob), a = el("a"); a.href = u; a.download = name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); done(bi("Download started: " + name + ".", "Muat turun bermula: " + name + ".")); }
  }
  function importFile(inp, msg) {
    var f = inp.files && inp.files[0]; inp.value = ""; if (!f) return;
    if (f.size > MAXFILE) { msg.innerHTML = bi("This file is too large to be an ink backup.", "Fail ini terlalu besar untuk menjadi fail backup conteng."); return; }
    var r = new FileReader();
    r.onload = function () {
      var src = null; try { src = dataOfFile(JSON.parse(r.result)); } catch (e) {}
      if (!src) { msg.innerHTML = bi("This is not an ink backup of this course.", "Ini bukan fail backup conteng bagi kursus ini."); return; }
      var res = merge(src), m = dlg && dlg.open ? $(".ik-msg", dlg) : msg;
      m.innerHTML = res.ok ? bi("Imported: " + res.added + " new, " + res.updated + " updated, " + res.same + " already up to date.", "Diimport: " + res.added + " baharu, " + res.updated + " dikemas kini, " + res.same + " sudah terkini.")
        : bi("Not imported: this browser's storage is full or blocked.", "Tidak diimport: storan pelayar ini penuh atau disekat.");
    };
    r.onerror = function () { msg.innerHTML = bi("The file could not be read.", "Fail tidak dapat dibaca."); };
    r.readAsText(f);
  }

  /* ---------- go ---------- */
  window.RZInk = { key: KEY, merge: merge, dataOfFile: dataOfFile, markBackup: markBackup, version: "0.1" };
  if (MODE === "home") { homeEl = $("#ikhome"); paintHome(); }
  else initPart();
  window.addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) refreshAll(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) refreshAll(); });
  if (window.MutationObserver) new MutationObserver(function () { relabel(D); if (dlg && dlg.open) renderBook(); }).observe(H, { attributes: true, attributeFilter: ["data-lang"] });
})();
