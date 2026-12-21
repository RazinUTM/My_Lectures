/* Sub-tabs: one section of a long tab at a time. SEAA 4333, version 1.2 (14 Dec 2026).

   Why (the lecturer, 14 Dec 2026): on a phone the Notes of a Unit are about 20 screens long and the second worked
   example sits far below the first; to reach a section while talking with a student, both scroll a long way.
   With sub-tabs the tab shows one section (or one example), and a row of buttons that stays under the tab bar
   leads to the others in one tap.

   What the page needs: an empty marker as a direct child of the view, where the row should be:
       <nav class="subnav" data-sub="nsec" data-prefix="§" data-titles="1" aria-label="Sections of the notes"></nav>
   data-sub     the class of the view's sections that become the sub-tabs (section.nsec, section.xsec, section.csec)
   data-prefix  put before the number of a heading "3. Effective length": the button reads §3
   data-titles  the button of the section on screen also shows its title ("always": on a phone too)
   data-all     "0": no All button (five calculators one under the other serve no one)
   data-start   the section a reader meets first, where the first is not the one (the Calculator tab of Unit 8
                opens on calculator 3); the address and the reader's own last choice come before it
   data-fold    a control inside a section that folds it back (the "Hide the steps again" of an example): it is
                pressed when the reader comes to that section by the row or by Previous / Next, so that an
                example opens with its steps hidden every time (the lecturer, 14 Dec 2026)
   Without this file every section shows, one under the other, as before.

   What it does:
   - a button per section and "All" (the whole tab, as before); the last choice is kept with the Unit's progress;
   - Previous and Next under the section on screen;
   - the address follows (#notes-n3), so a reload, a shared link and the QR code open the same section;
   - a section that is not on screen opens by itself when the page goes to something inside it: a link, the
     contents list, the search box, Dr RJ's "Go to", "Back to Notes" from the Explorer, a "Continue" button;
   - printing shows every section;
   - the ink of the annotation toolbar stays with the section it was written on.

   How it meets the engine (shared/course.js), which it does not change:
   - Every move of the engine to a place on the page ends in element.scrollIntoView(). This file wraps that one
     method: before the scroll, the section that holds the element is put on screen. When sub-tabs move into the
     engine, show() and goEl() call reveal() themselves and the wrapper goes.
   - The choice is kept in the engine's own state (window.COURSE_API.state.sub), when the engine is there.
   - annotate.js keeps one layer of ink per view and per slide; it finds the slide by ".slide.on" inside the view.
     A hidden marker of that class, whose place among its siblings is the number of the section on screen, gives
     each section its own layer without a change to annotate.js. Two things keep the marker from being taken for
     a slide: it carries the class only while its own tab is on screen, and while annotation is on the keys that
     turn a slide (arrows, Page Up, Page Down) are held back in these tabs, as annotate.js does where there is no
     slide. This is a stopgap for the trial on one Unit: annotate.js is one file for three courses, and the proper
     way is a hook of its own there (a name for the screen in hand, read from the view), made when sub-tabs go to
     the other pages; then the marker and the key guard go.

   Versions. 1.0 (14 Dec 2026): the Notes and the Examples of Unit 7. 1.1 (14 Dec 2026): data-fold (an example
   opens with its steps hidden), data-all="0" and data-titles="always" (the Calculator view, section.csec).
   1.2 (14 Dec 2026): data-start.

   No dependencies. Keep closing script, head and body tags out of the strings (the tutor injector looks for them).

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var D = document, H = D.documentElement;
  var bars = Array.prototype.slice.call(D.querySelectorAll("nav.subnav[data-sub]"));
  if (!bars.length || !Element.prototype.closest) return;
  var API = window.COURSE_API || null, ST = (API && API.state) || {}, kept = ST.sub && typeof ST.sub === "object" ? ST.sub : (ST.sub = {});
  var nav = D.getElementById("navwrap"), scrollInto = Element.prototype.scrollIntoView, groups = [];
  function bi(en, ms) { return ms && ms !== en ? '<span class="en">' + en + '</span><span class="ms">' + ms + "</span>" : en; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;"); }
  function mk(tag, cls, html) { var e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }

  /* the words of a button, from the heading of its section: "3. <en>…</en><ms>…</ms>" or "<en>Example 1 · …</en><ms>Contoh 1 · …</ms>" */
  function words(h, prefix) {
    var en = h.querySelector(".en"), ms = h.querySelector(".ms"), lead = "";
    for (var n = h.firstChild; n && n.nodeType === 3; n = n.nextSibling) lead += n.textContent;
    lead = lead.replace(/[.\s]+$/, "").replace(/^\s+/, "");
    if (lead) return { s: [esc(prefix + lead), esc(prefix + lead)], t: [en ? en.innerHTML : "", ms ? ms.innerHTML : (en ? en.innerHTML : "")] };
    function cut(x) { x = x.replace(/\s+/g, " ").replace(/^ | $/g, ""); var i = x.indexOf(" · "); return i < 0 ? [x, ""] : [x.slice(0, i), x.slice(i + 3)]; }
    var a = cut((en || h).textContent), b = ms ? cut(ms.textContent) : a;
    return { s: [esc(prefix + a[0]), esc(prefix + b[0])], t: [esc(a[1]), esc(b[1])] };
  }

  bars.forEach(function (bar) {
    var view = bar.closest(".view"), items = view ? Array.prototype.slice.call(view.querySelectorAll("section." + bar.getAttribute("data-sub"))) : [];
    if (items.length < 2) { bar.hidden = true; return; }
    var g = { view: view.getAttribute("data-view"), el: view, bar: bar, items: [], on: null }, prefix = bar.getAttribute("data-prefix") || "";
    items.forEach(function (sec, i) {
      var h = sec.querySelector("h2"), w = h ? words(h, prefix) : { s: [String(i + 1), String(i + 1)], t: ["", ""] };
      var b = mk("button", "sc", '<span class="sn">' + bi(w.s[0], w.s[1]) + '</span><span class="st">' + bi(w.t[0], w.t[1]) + "</span>");
      b.type = "button"; b.setAttribute("data-id", sec.id);
      bar.appendChild(b); g.items.push({ id: sec.id, el: sec, chip: b, w: w });
    });
    g.all = bar.getAttribute("data-all") === "0" ? null : mk("button", "sc all", bi("All", "Semua"));
    if (g.all) { g.all.type = "button"; g.all.setAttribute("data-id", "all"); bar.appendChild(g.all); }
    /* Previous and Next, under the sections (outside them, so that their words are not part of any section) */
    g.pn = mk("nav", "subpn"); g.pn.setAttribute("aria-label", "Previous and next");
    var last = items[items.length - 1]; last.parentNode.insertBefore(g.pn, last.nextSibling);
    /* for annotate.js: the place of ".slide.on" among its siblings is the number of the section on screen (0: all) */
    g.ctx = mk("span", "subctx"); g.ctx.hidden = true; g.ctx.setAttribute("aria-hidden", "true");
    for (var k = 0; k <= items.length; k++) g.ctx.appendChild(D.createElement("i"));
    view.appendChild(g.ctx);
    view.classList.add("has-sub");
    groups.push(g);

    bar.addEventListener("click", function (ev) { var b = ev.target.closest ? ev.target.closest(".sc") : null; if (b && bar.contains(b)) pick(g, b.getAttribute("data-id")); });
    bar.addEventListener("keydown", function (ev) {
      if (ev.key !== "ArrowRight" && ev.key !== "ArrowLeft") return;
      var all = Array.prototype.slice.call(bar.querySelectorAll(".sc")), i = all.indexOf(D.activeElement); if (i < 0) return;
      var n = all[(i + (ev.key === "ArrowRight" ? 1 : all.length - 1)) % all.length]; n.focus(); pick(g, n.getAttribute("data-id")); ev.preventDefault();
    });
    g.pn.addEventListener("click", function (ev) { var b = ev.target.closest ? ev.target.closest("button[data-id]") : null; if (b) pick(g, b.getAttribute("data-id")); });
    /* a section marked as read (or an example opened to the end) shows on its button */
    if (window.MutationObserver) g.items.forEach(function (it) { new MutationObserver(function () { marks(g); }).observe(it.el, { attributes: true, attributeFilter: ["class"] }); });
  });
  if (!groups.length) return;

  /* for annotate.js (see the header): the marker of the section on screen, only while this tab is on screen */
  function inkMark(g) { var i = g.on === "all" || g.on == null ? -1 : find(g, g.on), live = !g.el.hidden;
    Array.prototype.forEach.call(g.ctx.children, function (c, k) { c.className = live && k === i + 1 ? "slide on" : ""; }); }
  function find(g, id) { for (var i = 0; i < g.items.length; i++) if (g.items[i].id === id) return i; return -1; }
  function marks(g) { g.items.forEach(function (it) { it.chip.classList.toggle("isread", it.el.classList.contains("isread")); }); }
  function card(it, cls, en, ms) {
    return '<button type="button" class="' + cls + '" data-id="' + it.id + '"><span class="pk">' + bi(en, ms) + "</span><b>" + bi(it.w.s[0], it.w.s[1]) +
      (it.w.t[0] ? " · " + bi(it.w.t[0], it.w.t[1]) : "") + "</b></button>";
  }
  /* put one section (or "all") on screen; nothing else moves */
  function set(g, id) {
    if (id === "all" && !g.all) id = null;
    var i = id === "all" ? -1 : find(g, id); if (id !== "all" && i < 0) { i = 0; id = g.items[0].id; }
    g.on = id;
    g.items.forEach(function (it, k) { var on = i < 0 || k === i; it.el.classList.toggle("sub-off", !on); it.chip.setAttribute("aria-current", String(k === i)); });
    if (g.all) g.all.setAttribute("aria-current", String(i < 0));
    g.el.classList.toggle("sub-all", i < 0);
    var noun = { xsec: ["example", "contoh"], csec: ["calculator", "kalkulator"] }[g.bar.getAttribute("data-sub")] || ["section", "seksyen"];
    g.pn.innerHTML = i < 0 ? "" : (i > 0 ? card(g.items[i - 1], "pprev", "Previous " + noun[0], noun[1].charAt(0).toUpperCase() + noun[1].slice(1) + " sebelumnya") : '<span class="pprev"></span>') +
      (i < g.items.length - 1 ? card(g.items[i + 1], "pnext", "Next " + noun[0], noun[1].charAt(0).toUpperCase() + noun[1].slice(1) + " seterusnya") : '<span class="pnext"></span>');
    inkMark(g);
    marks(g);
    if (kept[g.view] !== id) { kept[g.view] = id; if (API && API.save) API.save(); }
    showChip(g);
    /* the engine's own listeners follow a change of layout by this event (equation fades, the settings buttons) */
    try { window.dispatchEvent(new Event("resize")); } catch (e) {}
  }
  function showChip(g) {                                 /* the row scrolls sideways on a phone: keep the current button in sight */
    var c = g.bar.querySelector('.sc[aria-current="true"]'); if (!c || !g.bar.clientWidth) return;
    var br = g.bar.getBoundingClientRect(), cr = c.getBoundingClientRect();
    if (cr.left < br.left) g.bar.scrollLeft += cr.left - br.left - 8; else if (cr.right > br.right) g.bar.scrollLeft += cr.right - br.right + 8;
  }
  /* a button of the row, or Previous / Next: show the section from its top, and let the address follow */
  function pick(g, id) {
    var was = g.on; set(g, id);
    var fold = g.bar.getAttribute("data-fold"), k = g.on === was ? -1 : find(g, g.on);
    if (fold && k >= 0) { var f = g.items[k].el.querySelector(fold); if (f && !f.hidden) f.click(); }   /* the section opens folded */
    if (g.el.hidden) return;                             /* another tab is on screen: only the choice changes */
    try { history.replaceState(null, "", "#" + g.view + (g.on === "all" ? "" : "-" + g.on)); } catch (e) {}
    var i = find(g, g.on === "all" ? was : g.on), to = i < 0 ? g.el : g.items[i].el;
    scrollInto.call(to, { block: "start", behavior: "auto" });
  }
  /* the engine is about to scroll to `node`: if it is inside a section that is not on screen, show that section */
  function reveal(node) {
    var off = node && node.closest ? node.closest(".sub-off") : null; if (!off) return;
    for (var k = 0; k < groups.length; k++) { var i = find(groups[k], off.id); if (i >= 0 && groups[k].items[i].el === off) { set(groups[k], off.id); return; } }
  }
  Element.prototype.scrollIntoView = function () { try { reveal(this); } catch (e) {} return scrollInto.apply(this, arguments); };

  /* the height of the tab bar and of the row, for the sticky positions and the scroll offsets (subtabs.css) */
  function measure() {
    if (nav) H.style.setProperty("--nav-h", Math.round(nav.getBoundingClientRect().height) + "px");
    groups.forEach(function (g) { var h = g.bar.getBoundingClientRect().height; if (h > 0) { H.style.setProperty("--sub-h", Math.round(h) + "px"); showChip(g); } });
  }
  if (window.MutationObserver) groups.forEach(function (g) { new MutationObserver(function () { inkMark(g); }).observe(g.el, { attributes: true, attributeFilter: ["hidden"] }); });
  var PAGING = { ArrowLeft: 1, ArrowRight: 1, PageUp: 1, PageDown: 1 };
  window.addEventListener("keydown", function (e) {      /* registered before annotate.js, so it runs first */
    if (!PAGING[e.key] || e.ctrlKey || e.metaKey || e.altKey || !window.RZAnnotate || !window.RZAnnotate.isOn()) return;
    var v = D.querySelector(".view:not([hidden])"), t = e.target; if (!v || !v.classList.contains("has-sub")) return;
    if (t && t.nodeType === 1 && t.tagName === "INPUT" && t.type === "range" && t.closest(".rzan")) return;   /* a slider of the toolbar keeps its arrows */
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);
  window.addEventListener("resize", measure);
  if (window.ResizeObserver) { var ro = new ResizeObserver(measure); if (nav) ro.observe(nav); groups.forEach(function (g) { ro.observe(g.bar); }); }

  /* start: the section named in the address, else the one kept with the progress, else the one the row names (data-start), else the first */
  var m = /^([a-z]+)(?:[-\/](.+))?$/.exec(decodeURIComponent(location.hash.replace("#", "")));
  groups.forEach(function (g) {
    var id = kept[g.view], t = m && m[1] === g.view && m[2] ? D.getElementById(m[2]) : null, sec = t && t.closest ? t.closest("section." + g.bar.getAttribute("data-sub")) : null;
    if (sec && find(g, sec.id) >= 0) id = sec.id;
    set(g, id || g.bar.getAttribute("data-start") || g.items[0].id);
  });
  measure();
  window.RZSubtabs = { version: "1.2", reveal: reveal, show: function (view, id) { groups.forEach(function (g) { if (g.view === view) pick(g, id); }); },
    current: function (view) { for (var k = 0; k < groups.length; k++) if (groups[k].view === view) return groups[k].on; return null; } };
})();
