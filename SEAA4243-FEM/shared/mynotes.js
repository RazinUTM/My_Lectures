/* My notes: the student's own notes beside the notes sections, the worked examples and the slides, and
   "My notebook" (Buku Nota Saya), which gathers them in course order for revision.
   T&L app template, version 0.1 (30 Nov 2026), a prototype on SEAA 4243 Parts 1-2 at the lecturer's request.
   Source of record: My_Lectures/SEAA4243-FEM/shared/mynotes.js. Change it here first; copies follow if the
   prototype is adopted.

   One self-contained file with no dependencies, inlined by sitelib.page() as its own script after the engine
   (and after annotate.js and rz-share.js) on the pages whose window.COURSE carries a "mynotes" entry:
     part page   {root: "../", page: "<folder>", title: [en, ms], book: "../notebook.html"}
     notebook    {root: "", mode: "page"}     renders the notebook in #mnbook
     course home {root: "", mode: "home", book: "notebook.html"}   fills #mnhome; window.RZNotes.merge for import
   It reads the page and changes nothing in the engine; it uses window.RZ.goTo (the Dr RJ hook) to jump to a
   note on the same page, window.COURSE_API.saveFile for the backup file, and COURSE_API.state.slide for the
   slide in view.

   Where a note can be written (one note per place):
     every notes section   section.nsec in #v-notes      id p<part>/notes/<section id>
     every worked example  section.xsec in #v-examples   id p<part>/examples/<example id>
     the slide in view     the slide bar of #v-slides    id p<part>/slides/<slide number, from 1>
   A note is plain text (kept as typed, line breaks included) with two marks the student may set: Important
   (star) and Not clear yet (?). It is tied to the place by its id, never to screen coordinates, so it stays
   with its section whatever the screen width, language, text size or theme. With each note the place's title
   and the part's title are kept, in both languages, so that the notebook can list a note without opening its
   page, and a note still has a heading if the lecturer later renames or removes the section.

   Storage: one localStorage key per course, "<prefix>-mynotes-v1" = {v: 1, notes: {id: note}, backup: time of
   the last backup file, pa: persistent storage asked}. Every save reads the key afresh, changes one note and
   writes it back, so two pages open in two tabs do not overwrite each other's notes; the "storage" event
   refreshes the other tab. A note left with no text and no mark is removed. If the key cannot be read as JSON
   it is copied once to "<prefix>-mynotes-v1-broken" before anything is written over it. Notes never leave the
   browser: the only way out is the backup file the student saves, and the only way in is a file the student
   imports (merged note by note, the newer edit winning; every field is checked and limited, and the text is
   shown as text, never as HTML). The course home's progress export carries the key too (its prefix is the
   course's), and its import merges it through window.RZNotes.merge instead of replacing it.

   Known limits of the prototype: a note deleted on one device comes back from an older backup imported later
   (no tombstones); the browser may clear its storage (private windows, "clear browsing data", Safari after
   seven days without a visit unless the page is on the Home Screen), which is why the notebook keeps asking
   for a backup; no sketches, no equations typeset in the note.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var D = document, H = D.documentElement, C = window.COURSE || {}, M = C.mynotes;
  if (!M || window.RZNotes || !D.body) return;

  var PFX = String(C.prefix || "seaa4243"), KEY = PFX + "-mynotes-v1";
  var MAXLEN = 20000, MAXFILE = 5e6, STALE = 14 * 864e5;
  var VORDER = { notes: 0, examples: 1, slides: 2 };
  var IDRE = /^p(\d{1,2})\/(notes|examples|slides)\/([A-Za-z0-9_-]{1,40})$/;
  var PART = +C.part || 0, PAGE = String(M.page || ""), ROOT = String(M.root || ""), MODE = M.mode || "part";

  /* ---------- small helpers ---------- */
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || D).querySelectorAll(s)); }
  function isMs() { return H.getAttribute("data-lang") === "ms"; }
  function L(en, ms) { return isMs() ? ms : en; }
  function bi(en, ms) { return '<span class="en">' + en + '</span><span class="ms">' + ms + '</span>'; }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function el(tag, cls, html) { var x = D.createElement(tag); if (cls) x.className = cls; if (html != null) x.innerHTML = html; return x; }
  function btn(cls, html) { var b = el("button", cls, html); b.type = "button"; return b; }
  function tip(x, en, ms) { x.setAttribute("data-mn-tt-en", en); x.setAttribute("data-mn-tt-ms", ms); var t = L(en, ms); x.title = t; x.setAttribute("aria-label", t); }
  function ph(x, en, ms) { x.setAttribute("data-mn-ph-en", en); x.setAttribute("data-mn-ph-ms", ms); x.placeholder = L(en, ms); }
  function relabel(root) {
    $$("[data-mn-tt-en]", root).forEach(function (x) { var t = L(x.getAttribute("data-mn-tt-en"), x.getAttribute("data-mn-tt-ms")); if (!x.hasAttribute("data-mn-notitle")) x.title = t; x.setAttribute("aria-label", t); });
    $$("[data-mn-ph-en]", root).forEach(function (x) { x.placeholder = L(x.getAttribute("data-mn-ph-en"), x.getAttribute("data-mn-ph-ms")); });
  }
  function norm(s) { return String(s || "").replace(/\s+/g, " ").trim(); }
  function now() { return Date.now(); }
  function hhmm(t) { var d = new Date(t); return (d.getHours() < 10 ? "0" : "") + d.getHours() + ":" + (d.getMinutes() < 10 ? "0" : "") + d.getMinutes(); }
  function day(t, lang) { try { return new Date(t).toLocaleDateString(lang === "ms" ? "ms-MY" : "en-GB", { day: "numeric", month: "short", year: "numeric" }); } catch (e) { return new Date(t).toISOString().slice(0, 10); } }
  function biDay(t) { return bi(day(t, "en"), day(t, "ms")); }
  function href(n) { return ROOT + n.page + "/index.html#" + n.view + "-" + n.anchor; }

  /* ---------- the store ---------- */
  function str(v, n) { return typeof v === "string" ? v.slice(0, n) : ""; }
  function pair(v) { return Array.isArray(v) ? [norm(str(v[0], 300)), norm(str(v[1], 300))] : ["", ""]; }
  function num(v) { return typeof v === "number" && isFinite(v) && v >= 0 ? v : 0; }
  function stamp(v) { return Math.min(num(v), now()); }   /* a clock or a file from the future cannot block later edits */
  /* every note that enters the store, from this page, from storage or from a file, passes here */
  function cleanNote(id, n) {
    var m = IDRE.exec(String(id));
    if (!m || !n || typeof n !== "object") return null;
    var o = { page: str(n.page, 80).replace(/[^A-Za-z0-9_-]/g, ""), view: m[2], anchor: m[3], part: +m[1],
      ord: num(n.ord), t: pair(n.t), pt: pair(n.pt), text: str(n.text, MAXLEN), star: n.star === true, q: n.q === true, c: stamp(n.c), u: stamp(n.u) };
    if (!o.page || (!o.text.trim() && !o.star && !o.q)) return null;
    return o;
  }
  function cleanStore(o) {
    var d = { v: 1, notes: {}, backup: 0, pa: false };
    if (!o || typeof o !== "object") return d;
    d.backup = stamp(o.backup); d.pa = o.pa === true;
    var ns = o.notes && typeof o.notes === "object" ? o.notes : {};
    Object.keys(ns).forEach(function (id) { var c = cleanNote(id, ns[id]); if (c) d.notes[id] = c; });
    return d;
  }
  var storeOk = true;
  function read() {
    var raw = null;
    try { raw = localStorage.getItem(KEY); } catch (e) { storeOk = false; return cleanStore(null); }
    if (!raw) return cleanStore(null);
    try { return cleanStore(JSON.parse(raw)); }
    catch (e) {                                      /* keep what could not be read before anything is written over it */
      var d = cleanStore(null), k, i;
      try {
        for (i = 1; i <= 3; i++) { k = KEY + "-broken" + (i > 1 ? "-" + i : ""); if (localStorage.getItem(k) === raw) break; if (!localStorage.getItem(k)) { localStorage.setItem(k, raw); break; } }
        if (i > 3) d.broken = true;                  /* three copies kept already: write nothing over this one */
      } catch (e2) { d.broken = true; }              /* the copy could not be made: write nothing over the original */
      return d;
    }
  }
  function write(d) { if (d.broken) { storeOk = false; return false; } try { localStorage.setItem(KEY, JSON.stringify(d)); storeOk = true; return true; } catch (e) { storeOk = false; return false; } }
  /* read afresh, change one note, write back: another tab's notes are never overwritten */
  function put(id, note) {
    var d = read();
    if (note) d.notes[id] = note; else delete d.notes[id];
    if (!write(d)) return null;
    if (note && !d.pa) askPersist(d);
    return d;
  }
  function askPersist(d) {
    d.pa = true; write(d);
    try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {}); } catch (e) {}
  }
  function list(d) {
    return Object.keys(d.notes).map(function (id) { var n = d.notes[id]; n.id = id; return n; }).sort(function (a, b) {
      return a.part - b.part || VORDER[a.view] - VORDER[b.view] || a.ord - b.ord || (a.anchor < b.anchor ? -1 : a.anchor > b.anchor ? 1 : 0);
    });
  }
  /* merge notes from a file or another store: per note, the newer edit wins */
  function merge(src) {
    var inc = cleanStore(src), d = read(), r = { added: 0, updated: 0, same: 0, ok: true };
    Object.keys(inc.notes).forEach(function (id) {
      var a = inc.notes[id], b = d.notes[id];
      if (!b) { d.notes[id] = a; r.added++; } else if (a.u > b.u) { d.notes[id] = a; r.updated++; } else r.same++;
    });
    if (r.added || r.updated) r.ok = write(d);
    if (r.ok) syncAll();
    return r;
  }
  /* the notes inside any of the three file shapes this module accepts */
  function notesOfFile(j) {
    if (!j || typeof j !== "object") return null;
    if (j.course != null && (typeof j.course !== "string" || !j.course)) return null;
    if (j.course && j.course.toLowerCase() !== PFX.toLowerCase()) return null;
    if (j.format === "rz-mynotes" && j.data && typeof j.data === "object") return j.data;
    if (j.data && typeof j.data === "object" && j.data[KEY]) return j.data[KEY];    /* the course home's progress export */
    if (j.notes && typeof j.notes === "object") return j;                           /* the store itself */
    return null;
  }

  /* ---------- styles (the page's colour tokens when they exist) ---------- */
  var css = el("style");
  css.textContent =
    ":root{--mn-bg:#fff8d6;--mn-line:#ead27a;--mn-edge:#d4a400;--mn-star:#8a6a00;--mn-q:#1463d6;--mn-qbg:#e3eeff}" +
    "@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--mn-bg:#2b2714;--mn-line:#5b5021;--mn-edge:#c9a227;--mn-star:#c9a227;--mn-q:#8db8ff;--mn-qbg:#1c2a44}}" +
    ":root[data-theme=dark]{--mn-bg:#2b2714;--mn-line:#5b5021;--mn-edge:#c9a227;--mn-star:#c9a227;--mn-q:#8db8ff;--mn-qbg:#1c2a44}" +
    ".mn-bar{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;margin:2px 0 10px}" +
    ".mn-btn{display:inline-flex;align-items:center;gap:6px;min-height:30px;padding:3px 12px;border:1px dashed var(--line,#ccc);border-radius:999px;background:transparent;color:var(--muted,#666);font:500 calc(13px*var(--ts,1)) var(--font-ui,system-ui,sans-serif);cursor:pointer}" +
    ".mn-btn:hover{border-color:var(--mn-edge);color:var(--fg,#222)}" +
    ".mn-btn svg,.mn-hbtn svg{width:16px;height:16px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}" +
    ".mn-btn[data-has='1']{border-style:solid;border-color:var(--mn-edge);background:var(--mn-bg);color:var(--fg,#222)}" +
    ".mn-mk{display:inline;border:0;padding:0;font-weight:700}.mn-mk.mn-sm{color:var(--mn-star)}.mn-mk.mn-qm{color:var(--mn-q)}" +
    ".mn-card{margin:0 0 16px;padding:10px 12px 8px;border:1px solid var(--mn-line);border-left:4px solid var(--mn-edge);border-radius:10px;background:var(--mn-bg);color:var(--fg,#222);font-family:var(--font-ui,system-ui,sans-serif)}" +
    ".mn-card[hidden]{display:none}" +
    ".mn-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:0 0 6px}" +
    ".mn-head b{font-size:calc(13px*var(--ts,1));letter-spacing:.02em}" +
    ".mn-tags{display:inline-flex;flex-wrap:wrap;gap:6px}" +
    ".mn-tag{min-height:28px;padding:2px 10px;border:1px solid var(--line,#ccc);border-radius:999px;background:var(--panel,#fff);color:var(--fg,#222);font:500 calc(12.5px*var(--ts,1)) var(--font-ui,system-ui,sans-serif);cursor:pointer}" +
    ".mn-tag[data-tag=star][aria-pressed=true]{background:var(--mn-edge);border-color:var(--mn-edge);color:#1d1406}" +
    ".mn-tag[data-tag=q][aria-pressed=true]{background:var(--mn-qbg);border-color:var(--mn-q);color:var(--mn-q)}" +
    ".mn-text{display:block;width:100%;min-height:4.8em;max-height:60vh;resize:vertical;padding:8px 10px;border:1px solid var(--mn-line);border-radius:8px;background:var(--panel,#fff);color:var(--fg,#222);font:calc(15px*var(--ts,1))/1.5 var(--font-ui,system-ui,sans-serif)}" +
    ".mn-text:focus{outline:2px solid var(--mn-star);outline-offset:1px}" +
    ".mn-print{display:none;white-space:pre-wrap;font:calc(14px*var(--ts,1))/1.5 var(--font-ui,system-ui,sans-serif)}" +
    ".mn-foot{display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;margin:6px 0 0;font-size:calc(12.5px*var(--ts,1));color:var(--muted,#666)}" +
    ".mn-st{flex:1 1 auto;min-width:12em}.mn-st[data-bad]{color:var(--bad,#b42318);font-weight:600}" +
    ".mn-link{border:0;background:none;padding:4px 0;color:var(--accent,#830f3e);font:inherit;text-decoration:underline;cursor:pointer}" +
    ".mn-link.mn-armed{color:var(--bad,#b42318);font-weight:600}" +
    ".mn-hbtn{display:inline-flex;align-items:center;gap:6px}" +
    ".mn-hbtn .mn-n{min-width:1.6em;padding:0 5px;border-radius:999px;background:var(--mn-edge);color:#1d1406;font-size:11.5px;line-height:1.55;text-align:center}" +
    ".mn-hbtn .mn-n:empty{display:none}" +
    "@media (max-width:600px){.mn-hbtn .mn-l{display:none}.mn-hbtn{padding:0 8px}.tools .hsearch{min-width:64px}}" +
    ".mn-flash{outline:3px solid var(--mn-star);outline-offset:3px}" +
    /* the notebook */
    ".mn-book{font-family:var(--font-ui,system-ui,sans-serif);color:var(--fg,#222)}" +
    ".mn-sum{margin:0 0 4px;font-size:calc(15px*var(--ts,1))}.mn-sum b{font-size:calc(17px*var(--ts,1))}" +
    ".mn-bk{margin:0 0 12px;padding:8px 10px;border-radius:8px;background:var(--panel2,#f6f6f6);border:1px solid var(--line,#ddd);font-size:calc(13.5px*var(--ts,1));color:var(--muted,#555)}" +
    ".mn-bk.warn{background:var(--mn-bg);border-color:var(--mn-edge);color:var(--fg,#222)}" +
    ".mn-tools{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin:0 0 10px}" +
    ".mn-q{flex:1 1 220px;min-width:0;height:34px;padding:0 10px;border:1px solid var(--line,#ccc);border-radius:8px;background:var(--panel,#fff);color:var(--fg,#222);font:inherit}" +
    ".mn-acts{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}" +
    ".mn-ph{margin:18px 0 8px;padding:0 0 4px;border-bottom:2px solid var(--line,#ddd);font-size:calc(16px*var(--ts,1))}" +
    ".mn-item{margin:0 0 10px;padding:10px 12px;border:1px solid var(--mn-line);border-left:4px solid var(--mn-edge);border-radius:10px;background:var(--mn-bg);break-inside:avoid}" +
    ".mn-ih{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:baseline;margin:0 0 4px}" +
    ".mn-kind{font-size:calc(11.5px*var(--ts,1));font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:var(--muted,#666)}" +
    ".mn-ih a{font-weight:600;color:var(--fg,#222)}" +
    ".mn-it{white-space:pre-wrap;overflow-wrap:anywhere;font-size:calc(15px*var(--ts,1));line-height:1.5}" +
    ".mn-it:empty{display:none}" +
    ".mn-im{display:flex;flex-wrap:wrap;gap:4px 14px;margin:6px 0 0;font-size:calc(12.5px*var(--ts,1));color:var(--muted,#666)}" +
    ".mn-empty{padding:14px;border:1px dashed var(--line,#ccc);border-radius:10px;color:var(--muted,#555)}" +
    ".mn-priv{margin:16px 0 0;font-size:calc(13px*var(--ts,1));color:var(--muted,#555)}" +
    ".mn-dlg{width:min(880px,calc(100vw - 16px));max-height:calc(100vh - 32px);padding:0;border:1px solid var(--line,#ccc);border-radius:14px;background:var(--panel,#fff);color:var(--fg,#222)}" +
    ".mn-dlg::backdrop{background:rgba(0,0,0,.5)}" +
    ".mn-dh{position:sticky;top:0;z-index:1;display:flex;align-items:center;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line,#ddd);background:var(--panel,#fff)}" +
    ".mn-dh h2{flex:1;margin:0;font-size:calc(18px*var(--ts,1))}" +
    ".mn-db{padding:14px 16px 18px}" +
    "@media print{" +
    ".mn-bar,.mn-foot,.mn-text,.mn-hbtn,.mn-dlg,.mn-tools,.mn-acts,.mn-im .mn-act,.mn-bk{display:none!important}" +
    ".mn-print{display:block!important}.mn-card:not([data-has='1']){display:none!important}.mn-card[data-has='1'][hidden]{display:block!important}" +
    ".mn-card,.mn-item{background:#fff!important;border-color:#999!important;color:#000!important}" +
    ".mn-ih a{color:#000!important;text-decoration:none}.mn-tag[aria-pressed=false]{display:none!important}}";
  D.head.appendChild(css);

  var ICON_NOTE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h10l4 4v12H5z"/><path d="M15 4v4h4"/><path d="M8.5 12h7M8.5 15.5h5"/></svg>';
  var ICON_BOOK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4.5h11a2 2 0 0 1 2 2V20H7a2 2 0 0 1-2-2z"/><path d="M5 18a2 2 0 0 1 2-2h11"/><path d="M9 8.5h5.5"/></svg>';
  var KIND = { notes: ["Notes", "Nota"], examples: ["Example", "Contoh"], slides: ["Slide", "Slide"] };
  var WHAT = { notes: ["this section", "seksyen ini"], examples: ["this example", "contoh ini"], slides: ["this slide", "slide ini"] };
  function marks(n) { return (n.star ? '<span class="mn-mk mn-sm" aria-hidden="true">★</span>' : "") + (n.q ? '<span class="mn-mk mn-qm" aria-hidden="true">?</span>' : ""); }

  /* ---------- places on a part page, and their cards ---------- */
  var places = [], byId = {};
  function titleOf(h) {
    var a = h.cloneNode(true), b = h.cloneNode(true);
    $$(".ms", a).forEach(function (x) { x.remove(); }); $$(".en", b).forEach(function (x) { x.remove(); });
    return [norm(a.textContent), norm(b.textContent)];
  }
  function addPlace(id, view, anchor, ord, title, after, what) {
    var p = { id: "p" + PART + "/" + view + "/" + anchor, view: view, anchor: anchor, ord: ord, title: title, what: what };
    p.bar = el("div", "mn-bar"); p.btn = btn("mn-btn"); p.bar.appendChild(p.btn);
    p.card = makeCard(p); p.card.hidden = true;
    after.parentNode.insertBefore(p.bar, after.nextSibling); p.bar.parentNode.insertBefore(p.card, p.bar.nextSibling);
    p.btn.setAttribute("aria-controls", p.card.id = "mn-" + p.id.replace(/\//g, "-"));
    p.btn.addEventListener("click", function () { toggle(p); });
    places.push(p); byId[p.id] = p; return p;
  }
  function makeCard(p) {
    var c = el("div", "mn-card"); c.setAttribute("role", "group");
    var head = el("div", "mn-head", "<b>" + bi("My note", "Nota saya") + "</b>"), tags = el("span", "mn-tags");
    head.firstChild.id = "mnh-" + p.id.replace(/\//g, "-"); c.setAttribute("aria-labelledby", head.firstChild.id);
    p.tStar = btn("mn-tag", bi("★ Important", "★ Penting")); p.tStar.setAttribute("data-tag", "star");
    p.tQ = btn("mn-tag", bi("? Not clear yet", "? Belum faham")); p.tQ.setAttribute("data-tag", "q");
    tags.appendChild(p.tStar); tags.appendChild(p.tQ); head.appendChild(tags); c.appendChild(head);
    p.ta = el("textarea", "mn-text"); p.ta.rows = 3; p.ta.setAttribute("spellcheck", "true"); p.ta.maxLength = MAXLEN;   /* what is shown is what is stored */
    nameTa(p); ph(p.ta, "Write your note here: a summary in your own words, a question for class, a tip for the examination…", "Tulis nota anda di sini: ringkasan dengan ayat sendiri, soalan untuk kelas, tip untuk peperiksaan…");
    c.appendChild(p.ta); p.pr = el("div", "mn-print"); c.appendChild(p.pr);
    var foot = el("div", "mn-foot"); p.st = el("span", "mn-st"); p.st.setAttribute("aria-live", "polite");
    p.del = btn("mn-link", bi("Delete note", "Padam nota")); p.bk = btn("mn-link", bi("My notebook", "Buku Nota Saya"));
    p.cls = btn("mn-link", bi("Close", "Tutup"));
    foot.appendChild(p.st); foot.appendChild(p.cls); foot.appendChild(p.del); foot.appendChild(p.bk); c.appendChild(foot);
    p.tStar.addEventListener("click", function () { mark(p, "star"); });
    p.tQ.addEventListener("click", function () { mark(p, "q"); });
    p.ta.addEventListener("input", function () { grow(p.ta); p.dirty = true; say(p, "saving"); clearTimeout(p.timer); p.timer = setTimeout(function () { commit(p); }, 500); });
    /* keys typed or pressed on a note's controls are the note's own: never page the slides behind it */
    own(c); own(p.btn);
    p.ta.addEventListener("blur", function () { if (p.dirty) commit(p); });
    p.cls.addEventListener("click", function () { if (p.dirty) commit(p); p.card.hidden = true; syncBtn(p); p.btn.focus(); });
    p.del.addEventListener("click", function () { delNote(p); });
    p.bk.addEventListener("click", function () { if (p.dirty) commit(p); openBook(p.bk); });
    return c;
  }
  var PAGEKEYS = /^(Arrow(Left|Right|Up|Down)|Page(Up|Down)|Home|End| |Spacebar)$/;
  function own(x) { x.addEventListener("keydown", function (e) { if (PAGEKEYS.test(e.key)) e.stopPropagation(); }); }   /* the slide viewer's keys only: "/", Escape and the rest still reach the page */
  function nameTa(p) { tip(p.ta, "My note for " + (p.title[0] || p.what[0]), "Nota saya untuk " + (p.title[1] || p.title[0] || p.what[1])); p.ta.removeAttribute("title"); p.ta.setAttribute("data-mn-notitle", ""); }
  function grow(ta) { if (!ta.offsetParent) return; ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, Math.max(120, innerHeight * 0.6)) + "px"; }
  function noteOf(p) { return read().notes[p.id] || null; }
  function build(p, base) {          /* the note as it now stands on the card, ready to store (or null: nothing left) */
    var t = p.ta.value.slice(0, MAXLEN), star = p.tStar.getAttribute("aria-pressed") === "true", q = p.tQ.getAttribute("aria-pressed") === "true";
    if (!t.trim() && !star && !q) return null;
    var tm = now();
    return { page: PAGE, ord: p.ord, t: p.title.slice(), pt: (M.title || ["", ""]).slice(), text: t, star: star, q: q, c: base && base.c || tm, u: tm };
  }
  function commit(p) {
    clearTimeout(p.timer); p.dirty = false;
    var base = noteOf(p), n = cleanNote(p.id, build(p, base));
    if (!n && !base) { say(p, "empty"); syncBtn(p); return; }
    var d = put(p.id, n);
    if (!d) { p.dirty = true; say(p, read().broken ? "broken" : "fail"); return; }
    p.u = n ? n.u : 0; say(p, n ? (p.ta.value.length >= MAXLEN ? "full" : "saved") : "removed"); syncBtn(p); countBadge(d);
    if (p === slideP && !following) followSlide();       /* a slide note that could not be saved held the card back: catch up now */
  }
  function mark(p, k) {
    if (!p.dirty) { var n = noteOf(p); if ((n ? n.u : 0) !== p.u) fill(p, n); }   /* never write a stale card over a newer note */
    var b = k === "star" ? p.tStar : p.tQ; b.setAttribute("aria-pressed", String(b.getAttribute("aria-pressed") !== "true")); commit(p);
  }
  var delArm = null;
  function delNote(p) {
    if (delArm !== p) {
      if (delArm) disarm(delArm);
      delArm = p; p.del.classList.add("mn-armed"); p.del.innerHTML = bi("Tap again to delete", "Tekan sekali lagi untuk memadam");
      p.delT = setTimeout(function () { disarm(p); }, 4000); return;
    }
    disarm(p); clearTimeout(p.timer); p.dirty = false;
    var d = put(p.id, null); if (!d) { say(p, "fail"); return; }
    fill(p, null); say(p, "removed"); countBadge(d); p.card.hidden = true; syncBtn(p); p.btn.focus();
  }
  function disarm(p) { clearTimeout(p.delT); if (delArm === p) delArm = null; p.del.classList.remove("mn-armed"); p.del.innerHTML = bi("Delete note", "Padam nota"); }
  function say(p, s) {
    p.st.removeAttribute("data-bad");
    if (s === "saving") p.st.innerHTML = bi("Saving…", "Menyimpan…");
    else if (s === "saved") p.st.innerHTML = bi("Saved in this browser · " + hhmm(now()), "Disimpan dalam pelayar ini · " + hhmm(now()));
    else if (s === "removed") p.st.innerHTML = bi("Note deleted.", "Nota dipadam.");
    else if (s === "full") { p.st.setAttribute("data-bad", "1"); p.st.innerHTML = bi("Saved, and full: a note keeps at most 20,000 characters.", "Disimpan, dan penuh: satu nota menyimpan paling banyak 20,000 aksara."); }
    else if (s === "empty") p.st.innerHTML = bi("Kept in this browser only.", "Disimpan dalam pelayar ini sahaja.");
    else if (s === "broken") { p.st.setAttribute("data-bad", "1"); p.st.innerHTML = bi("Not saved: the notes already stored in this browser could not be read. Open My notebook to keep a copy of them and start again.", "Tidak disimpan: nota yang sudah disimpan dalam pelayar ini tidak dapat dibaca. Buka Buku Nota Saya untuk menyimpan salinannya dan mula semula."); }
    else if (s === "fail") { p.st.setAttribute("data-bad", "1"); p.st.innerHTML = bi("Not saved: this browser's storage is full or blocked. Copy your text somewhere safe.", "Tidak disimpan: storan pelayar ini penuh atau disekat. Salin teks anda ke tempat yang selamat."); }
  }
  function fill(p, n) {                 /* the card shows the stored note (or a blank one) */
    p.prevText = p.ta.value; p.ta.value = n ? n.text : ""; p.pr.textContent = n ? n.text : "";
    p.tStar.setAttribute("aria-pressed", String(!!(n && n.star))); p.tQ.setAttribute("aria-pressed", String(!!(n && n.q)));
    p.u = n ? n.u : 0; p.card.setAttribute("data-has", n ? "1" : "0");
  }
  function syncBtn(p) {
    var n = noteOf(p); p.card.setAttribute("data-has", n ? "1" : "0"); p.pr.textContent = n ? n.text : "";
    p.btn.setAttribute("data-has", n ? "1" : "0"); p.btn.setAttribute("aria-expanded", String(!p.card.hidden));
    p.btn.innerHTML = ICON_NOTE + (n ? bi("My note", "Nota saya") + marks(n) : bi("+ My note", "+ Nota saya"));
    tip(p.btn, n ? "Show or hide my note for " + p.what[0] : "Add my note for " + p.what[0], n ? "Papar atau sembunyi nota saya untuk " + p.what[1] : "Tulis nota saya sendiri untuk " + p.what[1]);
  }
  function toggle(p) {
    if (p.card.hidden) {
      if (!p.dirty) fill(p, noteOf(p));
      p.card.hidden = false; grow(p.ta); syncBtn(p);
      if (!p.st.innerHTML) say(p, "empty");
      p.ta.focus();
    } else { if (p.dirty) commit(p); p.card.hidden = true; syncBtn(p); }
  }
  /* another tab changed the store: refresh every card that is not being typed in */
  function syncAll() {
    var d = read();
    places.forEach(function (p) {
      var n = d.notes[p.id] || null;
      if (!p.dirty) {                  /* a card with nothing unsaved always shows the stored note, focused or not */
        if ((n ? n.u : 0) !== p.u) {
          var f = D.activeElement === p.ta, a = p.ta.selectionStart, b = p.ta.selectionEnd;
          fill(p, n); grow(p.ta);
          if (f) { try { var e = p.ta.value.length; if (p.prevText !== p.ta.value) p.ta.setSelectionRange(e, e); else p.ta.setSelectionRange(Math.min(a, e), Math.min(b, e)); } catch (x) {} }   /* new text under the caret: the caret goes to its end */
        }
        if (n && p.card.hidden && !p.closedByUser) p.card.hidden = false;
      }
      syncBtn(p);
    });
    countBadge(d); if (bookRoot && snap() !== bookSnap) renderBook();
    if (homeEl) paintHome();
  }

  /* the slide in view: one place whose anchor follows the slide */
  var slideP = null, following = false;
  function slideNo() { var api = window.COURSE_API, s = api && api.state ? +api.state.slide : NaN; if (!isFinite(s)) { var m = /^(\d+)/.exec(($("#svcount") || {}).textContent || ""); s = m ? +m[1] - 1 : 0; } return Math.max(0, s); }
  function slideTitle(i) { var t = (C.slideTitles || [])[i] || ""; return ["Slide " + (i + 1) + (t ? " · " + t : ""), "Slide " + (i + 1) + (t ? " · " + t : "")]; }
  function followSlide() {
    if (!slideP) return; var i = slideNo(), id = "p" + PART + "/slides/" + (i + 1);
    if (id === slideP.id) return;
    if (slideP.dirty) { following = true; commit(slideP); following = false; if (slideP.dirty) return; }   /* not saved (storage full): keep the text and its warning on screen */
    if (delArm === slideP) disarm(slideP);                             /* an armed Delete belongs to the slide it was armed on */
    delete byId[slideP.id]; slideP.id = id; slideP.anchor = String(i + 1); slideP.ord = i; slideP.title = slideTitle(i); byId[id] = slideP;
    nameTa(slideP); var n = noteOf(slideP); fill(slideP, n); slideP.st.innerHTML = ""; slideP.closedByUser = false;
    slideP.card.hidden = !n; syncBtn(slideP); grow(slideP.ta);
  }

  function initPart() {
    $$("#v-notes section.nsec").forEach(function (s, i) {
      var h = $("h2", s); if (!h || !s.id) return;
      var after = h.nextElementSibling && h.nextElementSibling.classList.contains("readtime") ? h.nextElementSibling : h;
      addPlace(s.id, "notes", s.id, i, titleOf(h), after, WHAT.notes);
    });
    $$("#v-examples section.xsec").forEach(function (s, i) {
      var hd = $(".xhead", s), h = $("h2", s); if (!h || !s.id) return;
      addPlace(s.id, "examples", s.id, i, titleOf(h), hd || h, WHAT.examples);
    });
    var sb = $("#v-slides .slidebar"), scrub = $("#v-slides .sscrub") || $("#svstage");
    if (sb && scrub) {
      var i = slideNo();
      slideP = addPlace("", "slides", String(i + 1), i, slideTitle(i), scrub, WHAT.slides);
      sb.appendChild(slideP.btn); slideP.bar.remove();
      var cnt = $("#svcount"); if (cnt && window.MutationObserver) new MutationObserver(followSlide).observe(cnt, { childList: true, characterData: true, subtree: true });
    }
    var d = read();
    places.forEach(function (p) { var n = d.notes[p.id] || null; fill(p, n); p.card.hidden = !n; syncBtn(p); });
    /* a card the student closes stays closed until the page is opened again */
    places.forEach(function (p) { p.cls.addEventListener("click", function () { p.closedByUser = true; }); p.btn.addEventListener("click", function () { p.closedByUser = p.card.hidden; }); });
    /* the tall cards of sections in a hidden view are sized when the view opens */
    D.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".tab, [data-goto]")) setTimeout(function () { places.forEach(function (p) { if (!p.card.hidden) grow(p.ta); }); }, 60); });
    window.addEventListener("pagehide", function () { places.forEach(function (p) { if (p.dirty) commit(p); }); });
    D.addEventListener("visibilitychange", function () { if (D.visibilityState === "hidden") places.forEach(function (p) { if (p.dirty) commit(p); }); else syncAll(); });
    headerButton(d);
  }

  /* ---------- the header button and the notebook in a dialog (part pages) ---------- */
  var hbtn = null, dlg = null, bookRoot = null, bookOpts = null;
  function headerButton(d) {
    var tools = $("header.top .tools"); if (!tools) return;
    hbtn = btn("toolbtn mn-hbtn", ICON_BOOK + '<span class="mn-l">' + bi("My notebook", "Buku Nota Saya") + '</span><span class="mn-n"></span>');
    hbtn.id = "mnbookbtn"; tip(hbtn, "My notebook: all my notes for this course", "Buku Nota Saya: semua nota saya untuk kursus ini");
    hbtn.setAttribute("aria-haspopup", "dialog");
    var pr = $(".prefs", tools); tools.insertBefore(hbtn, pr || null);
    hbtn.addEventListener("click", function () { openBook(hbtn); });
    countBadge(d);
  }
  function countBadge(d) { if (!hbtn) return; var k = Object.keys((d || read()).notes).length; $(".mn-n", hbtn).textContent = k ? String(k) : ""; }
  function openBook(from) {
    if (typeof HTMLDialogElement !== "function") { if (M.book) location.href = M.book; return; }
    if (!dlg) {
      dlg = el("dialog", "mn-dlg"); dlg.setAttribute("aria-labelledby", "mn-dt");
      var hd = el("div", "mn-dh", '<h2 id="mn-dt">' + bi("My notebook", "Buku Nota Saya") + "</h2>"), x = btn("iconbtn", "✕"); tip(x, "Close", "Tutup");
      hd.appendChild(x); dlg.appendChild(hd); var body = el("div", "mn-db"); dlg.appendChild(body); D.body.appendChild(dlg);
      x.addEventListener("click", function () { dlg.close(); });
      dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
      dlg.addEventListener("close", function () { bookRoot = null; var f = dlg._from; if (!f || !f.isConnected || !f.getClientRects().length) f = hbtn; if (f && f.focus) f.focus(); });
      dlg._body = body; own(dlg);
    }
    dlg._from = from || hbtn; bookRoot = dlg._body; bookOpts = { dialog: true };
    renderBook(); relabel(dlg); dlg.showModal();
    var q = $(".mn-q", dlg); if (q && !matchMedia("(pointer:coarse)").matches) q.focus();
  }

  /* ---------- the notebook: one renderer for the dialog and the notebook page ---------- */
  var filter = "all", query = "", bookSnap = null;
  function snap() { var raw = null; try { raw = localStorage.getItem(KEY); } catch (e) {} return String(raw) + "|" + rescues().length; }
  /* what this browser holds under the rescue keys */
  function rescues() {
    var out = [];
    try { [KEY + "-broken", KEY + "-broken-2", KEY + "-broken-3"].forEach(function (k) { var v = localStorage.getItem(k); if (v) out.push([k, v]); }); } catch (e) {}
    return out;
  }
  function renderBook() {
    if (!bookRoot) return;
    bookSnap = snap();
    var d = read(), all = list(d), nS = 0, nQ = 0, rs = rescues();
    all.forEach(function (n) { if (n.star) nS++; if (n.q) nQ++; });
    var keepQ = $(".mn-q", bookRoot), hadFocus = keepQ && D.activeElement === keepQ, caret = hadFocus ? keepQ.selectionStart : 0;
    var qq = query.toLowerCase();
    var shown = all.filter(function (n) {
      if (filter === "star" && !n.star) return false; if (filter === "q" && !n.q) return false;
      if (!qq) return true;
      return (n.text + " " + n.t.join(" ") + " " + n.pt.join(" ")).toLowerCase().indexOf(qq) >= 0;
    });
    var h = "";
    h += '<p class="mn-sum"><b>' + all.length + "</b> " + bi(all.length === 1 ? "note" : "notes", "nota") +
      " · ★ " + bi(nS + " important", nS + " penting") + " · ? " + bi(nQ + " not clear yet", nQ + " belum faham") + "</p>";
    var stale = all.length && (!d.backup || now() - d.backup > STALE);
    h += '<p class="mn-bk' + (stale ? " warn" : "") + '">' + (d.backup
      ? bi("Last backup file: " + day(d.backup, "en") + ".", "Fail backup terakhir: " + day(d.backup, "ms") + ".")
      : bi("No backup file yet.", "Belum ada fail backup.")) + " " +
      bi("Your notes are kept in this browser only. Save a backup file now and then (keep it in Google Drive or OneDrive, or e-mail it to yourself), and import it on another device or after the browser has been cleared.",
        "Nota anda disimpan dalam pelayar ini sahaja. Simpan fail backup sekali-sekala (letak di Google Drive atau OneDrive, atau e-mel kepada diri sendiri), dan import fail itu pada peranti lain atau selepas pelayar dikosongkan.") + "</p>";
    if (rs.length || d.broken) h += '<div class="mn-bk warn mn-rescue"><p style="margin:0 0 8px">' + (d.broken
        ? bi("The notes stored in this browser could not be read, so nothing can be saved until you start again. Download a copy first: it holds the unreadable notes as text, and your lecturer can help you recover them.", "Nota yang disimpan dalam pelayar ini tidak dapat dibaca, jadi tiada apa yang boleh disimpan sehingga anda mula semula. Muat turun salinan dahulu: ia mengandungi nota yang tidak dapat dibaca itu sebagai teks, dan pensyarah anda boleh membantu memulihkannya.")
        : bi("Some notes stored earlier in this browser could not be read. A copy was kept: download it if you want them back.", "Sebahagian nota yang disimpan lebih awal dalam pelayar ini tidak dapat dibaca. Satu salinan disimpan: muat turun salinan itu jika anda mahu nota tersebut kembali.")) + "</p>" +
      '<button type="button" class="btn ghost mn-rdl">' + bi("Download the copy (.txt)", "Muat turun salinan (.txt)") + "</button>" +
      (d.broken ? ' <button type="button" class="btn ghost mn-rnew" disabled>' + bi("Start again with an empty notebook", "Mula semula dengan buku nota kosong") + "</button>" : "") + "</div>";
    h += '<div class="mn-tools"><input class="mn-q" type="search" autocomplete="off" data-mn-ph-en="Search my notes" data-mn-ph-ms="Cari dalam nota saya">' +
      '<div class="seg mn-filter" role="group">' +
      '<button type="button" data-f="all" aria-pressed="' + (filter === "all") + '">' + bi("All", "Semua") + "</button>" +
      '<button type="button" data-f="star" aria-pressed="' + (filter === "star") + '">' + bi("★ Important", "★ Penting") + "</button>" +
      '<button type="button" data-f="q" aria-pressed="' + (filter === "q") + '">' + bi("? Not clear yet", "? Belum faham") + "</button></div></div>";
    h += '<div class="mn-acts"><button type="button" class="btn ghost mn-exp"><span class="dl" aria-hidden="true">⤓</span> ' + bi("Save a backup file", "Simpan fail backup") + "</button>" +
      '<button type="button" class="btn ghost mn-implab">' + bi("Import a backup file…", "Import fail backup…") + '</button><input type="file" class="mn-imp" accept="application/json,.json" hidden>' +
      (bookOpts.dialog ? (M.book ? '<a class="btn ghost" href="' + esc(M.book) + '">' + bi("Open as a page (print, PDF)", "Buka sebagai halaman (cetak, PDF)") + "</a>" : "")
        : '<button type="button" class="btn ghost mn-print-btn">' + bi("Print or save as PDF", "Cetak atau simpan sebagai PDF") + "</button>") +
      '<span class="savemsg mn-msg" aria-live="polite"></span></div>';
    if (!all.length) h += '<p class="mn-empty">' + bi("No notes yet. Open a part of the course and press “+ My note” beside a notes section, a worked example or the slide in view. Everything you write appears here, in course order.",
      "Belum ada nota. Buka satu bahagian kursus dan tekan “+ Nota saya” di tepi seksyen nota, contoh atau slide yang sedang dipaparkan. Semua yang anda tulis akan muncul di sini, mengikut susunan kursus.") + "</p>";
    else if (!shown.length) h += '<p class="mn-empty">' + bi("No note matches.", "Tiada nota yang sepadan.") + "</p>";
    var lastPart = null;
    shown.forEach(function (n) {
      if (n.part !== lastPart) { lastPart = n.part; h += '<h3 class="mn-ph">' + (n.pt[0] ? bi(esc(n.pt[0]), esc(n.pt[1] || n.pt[0])) : bi("Part " + n.part, "Bahagian " + n.part)) + "</h3>"; }
      var tt = n.t[0] ? bi(esc(n.t[0]), esc(n.t[1] || n.t[0])) : esc(n.anchor);
      h += '<article class="mn-item" data-id="' + esc(n.id) + '"><div class="mn-ih"><span class="mn-kind">' + bi(KIND[n.view][0], KIND[n.view][1]) + "</span>" +
        '<a href="' + esc(href(n)) + '" data-mn-go="' + esc(n.id) + '">' + tt + "</a>" + marks(n) +
        (n.star ? '<span class="vh">' + bi("Important", "Penting") + "</span>" : "") + (n.q ? '<span class="vh">' + bi("Not clear yet", "Belum faham") + "</span>" : "") + "</div>" +
        '<div class="mn-it">' + esc(n.text) + "</div>" +
        '<div class="mn-im"><span>' + bi("Updated ", "Dikemas kini ") + biDay(n.u) + "</span>" +
        '<a class="mn-act" href="' + esc(href(n)) + '" data-mn-go="' + esc(n.id) + '">' + bi("Open there →", "Buka di sana →") + "</a>" +
        '<button type="button" class="mn-link mn-act mn-bdel">' + bi("Delete", "Padam") + "</button></div></article>";
    });
    h += '<p class="mn-priv">' + bi("Only you see these notes: they are stored in this browser and are never sent anywhere. They are not marked and not seen by the lecturer. On an iPhone or iPad, add the course page to the Home Screen, or Safari may clear the notes after some weeks without a visit.",
      "Hanya anda yang melihat nota ini: ia disimpan dalam pelayar ini dan tidak dihantar ke mana-mana. Ia tidak dinilai dan tidak dilihat oleh pensyarah. Pada iPhone atau iPad, tambah halaman kursus ke Home Screen, jika tidak Safari mungkin memadam nota selepas beberapa minggu tanpa lawatan.") + "</p>";
    bookRoot.innerHTML = '<div class="mn-book">' + h + "</div>";
    relabel(bookRoot);
    var q = $(".mn-q", bookRoot); q.value = query;
    if (hadFocus) { q.focus(); try { q.setSelectionRange(caret, caret); } catch (e) {} }
    q.addEventListener("input", function () { query = q.value; renderBook(); });
    $$(".mn-filter button", bookRoot).forEach(function (b) { b.addEventListener("click", function () { filter = b.getAttribute("data-f"); renderBook(); var nb = $('.mn-filter button[data-f="' + filter + '"]', bookRoot); if (nb) nb.focus(); }); });
    $(".mn-exp", bookRoot).addEventListener("click", function () { exportFile(this, $(".mn-msg", bookRoot)); });
    $(".mn-imp", bookRoot).addEventListener("change", function () { importFile(this, $(".mn-msg", bookRoot)); });
    $(".mn-implab", bookRoot).addEventListener("click", function () { $(".mn-imp", bookRoot).click(); });
    var pb = $(".mn-print-btn", bookRoot); if (pb) pb.addEventListener("click", function () { window.print(); });
    var rdl = $(".mn-rdl", bookRoot), rnew = $(".mn-rnew", bookRoot);
    if (rdl) rdl.addEventListener("click", function () {
      var raw = null; try { raw = localStorage.getItem(KEY); } catch (e) {}
      var parts = rescues().concat(d.broken && raw ? [[KEY, raw]] : []).map(function (x) { return "===== " + x[0] + " =====\n" + x[1] + "\n"; });
      var blob = new Blob([parts.join("\n")], { type: "text/plain" }), name = PFX + "-my-notes-unreadable-" + new Date().toISOString().slice(0, 10) + ".txt";
      var u = URL.createObjectURL(blob), a = el("a"); a.href = u; a.download = name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000);
      var m = $(".mn-msg", bookRoot); if (m) m.innerHTML = bi("Download started: " + name + ".", "Muat turun bermula: " + name + ".");
      if (rnew) rnew.disabled = false;                 /* starting again is offered only once the copy has been taken */
    });
    if (rnew) rnew.addEventListener("click", function () {
      if (!rnew.classList.contains("mn-armed")) { rnew.classList.add("mn-armed"); rnew.innerHTML = bi("Tap again to start again", "Tekan sekali lagi untuk mula semula"); return; }
      try { localStorage.setItem(KEY, JSON.stringify({ v: 1, notes: {}, backup: 0, pa: false })); } catch (e) {}   /* the unreadable store is replaced only now, after the download */
      syncAll(); renderBook();
    });
    $$("[data-mn-go]", bookRoot).forEach(function (a) { a.addEventListener("click", function (e) { goNote(e, a.getAttribute("data-mn-go")); }); });
    $$(".mn-bdel", bookRoot).forEach(function (b) {
      b.addEventListener("click", function () {
        var id = b.closest(".mn-item").getAttribute("data-id");
        if (!b.classList.contains("mn-armed")) { b.classList.add("mn-armed"); b.innerHTML = bi("Tap again to delete", "Tekan sekali lagi untuk memadam"); setTimeout(function () { if (b.isConnected) { b.classList.remove("mn-armed"); b.innerHTML = bi("Delete", "Padam"); } }, 4000); return; }
        if (put(id, null)) syncAll(); else { var m = $(".mn-msg", bookRoot); if (m) m.innerHTML = bi("Could not delete: the browser's storage is blocked.", "Tidak dapat dipadam: storan pelayar disekat."); }
      });
    });
  }
  /* a note on this page: close the dialog and go there (the Dr RJ hook); elsewhere the link opens that page */
  function goNote(e, id) {
    var m = IDRE.exec(id); if (!m || MODE !== "part" || +m[1] !== PART || !window.RZ || !window.RZ.goTo) return;
    e.preventDefault(); if (dlg && dlg.open) dlg.close();
    window.RZ.goTo(m[2], m[3]);
    setTimeout(function () {
      var p = m[2] === "slides" ? slideP : byId[id]; if (!p) return;
      if (m[2] === "slides") followSlide();
      p.closedByUser = false; if (p.card.hidden) { fill(p, noteOf(p)); p.card.hidden = false; syncBtn(p); }
      grow(p.ta); if (m[2] === "slides") p.card.scrollIntoView({ block: "nearest" });
      p.card.classList.add("mn-flash"); setTimeout(function () { p.card.classList.remove("mn-flash"); }, 1600);
    }, m[2] === "slides" ? 120 : 600);
  }
  function exportFile(b, msg) {
    var d = read(), out = { format: "rz-mynotes", v: 1, course: PFX, exported: new Date().toISOString(), data: { v: 1, notes: d.notes } };
    var blob = new Blob([JSON.stringify(out, null, 1)], { type: "application/json" }), name = PFX + "-my-notes-" + new Date().toISOString().slice(0, 10) + ".json";
    /* the backup date is set only when the file was saved or its download started (COURSE_API.saveFile's own words) */
    var done = function (said) { var d2 = read(); d2.backup = now(); write(d2); renderBook(); var m = $(".mn-msg", bookRoot); if (m) m.innerHTML = said || bi("Download started: " + name + ".", "Muat turun bermula: " + name + "."); };
    var api = window.COURSE_API;
    if (api && api.saveFile) {
      var r = api.saveFile(blob, name, msg, b);
      if (r && r.then) r.then(function () { var en = $(".en", msg); if (en && /^(Saved|Download started)/.test(en.textContent)) done(msg.innerHTML); }, function () {});
    } else { var u = URL.createObjectURL(blob), a = el("a"); a.href = u; a.download = name; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); done(); }
  }
  function importFile(inp, msg) {
    var f = inp.files && inp.files[0]; inp.value = ""; if (!f) return;
    if (f.size > MAXFILE) { msg.innerHTML = bi("This file is too large to be a notes backup.", "Fail ini terlalu besar untuk menjadi fail backup nota."); return; }
    var r = new FileReader();
    r.onload = function () {
      var j = null, src = null; try { j = JSON.parse(r.result); src = notesOfFile(j); } catch (e) {}
      if (!src) { msg.innerHTML = bi("This is not a notes backup of this course.", "Ini bukan fail backup nota bagi kursus ini."); return; }
      var res = merge(src);
      if (!res.ok) { msg.innerHTML = bi("Not imported: this browser's storage is full or blocked.", "Tidak diimport: storan pelayar ini penuh atau disekat."); return; }
      var m = $(".mn-msg", bookRoot) || msg;
      m.innerHTML = bi("Imported: " + res.added + " new, " + res.updated + " updated, " + res.same + " already up to date.", "Diimport: " + res.added + " baharu, " + res.updated + " dikemas kini, " + res.same + " sudah terkini.");
    };
    r.onerror = function () { msg.innerHTML = bi("The file could not be read.", "Fail tidak dapat dibaca."); };
    r.readAsText(f);
  }

  /* ---------- the course home: a line under the notebook link ---------- */
  var homeEl = null;
  function paintHome() {
    if (!homeEl) return; var all = list(read()), s = 0, q = 0; all.forEach(function (n) { if (n.star) s++; if (n.q) q++; });
    homeEl.innerHTML = all.length ? bi("You have " + all.length + (all.length === 1 ? " note" : " notes") + " (★ " + s + ", ? " + q + ").", "Anda ada " + all.length + " nota (★ " + s + ", ? " + q + ").")
      : bi("No notes yet.", "Belum ada nota.");
  }

  /* ---------- go ---------- */
  function markBackup() { var d = read(); d.backup = now(); if (write(d)) syncAll(); }
  window.RZNotes = { key: KEY, merge: merge, notesOfFile: notesOfFile, markBackup: markBackup, list: function () { return list(read()); }, version: "0.1" };
  if (MODE === "page") { bookRoot = $("#mnbook"); bookOpts = { dialog: false }; renderBook(); }
  else if (MODE === "home") { homeEl = $("#mnhome"); paintHome(); }
  else initPart();
  window.addEventListener("storage", function (e) { if (e.key === KEY || e.key === null) syncAll(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) syncAll(); });
  if (window.MutationObserver) new MutationObserver(function () { relabel(D); if (bookRoot) renderBook(); }).observe(H, { attributes: true, attributeFilter: ["data-lang"] });
})();
