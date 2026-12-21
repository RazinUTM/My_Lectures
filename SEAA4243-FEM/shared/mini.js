/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   mini.js: mini-Explorers inside the Notes (the lecturer's request, 9 Dec 2026).

   What. A small interactive figure that sits in a notes section, next to the equation it belongs to: two to
   five controls (sliders and choices), one drawing, and the two to four numbers that the equation gives, each
   with the value it had before the last change. The lecturer moves a slider while teaching and the class sees
   the effect without leaving the Notes tab; a student does the same on a phone.

   Why it is separate from the Explorer (labs/*.html). The Explorer is the full tool, with tasks that count
   toward progress; a mini-Explorer shows ONE idea of ONE section and counts toward nothing. Going to another
   tab in the middle of a lecture lost students; this keeps the reading and the trying in one place.

   How a page uses it.
   1. The notes carry an empty marker where the figure belongs:   <div class="mini" data-mini="u7-kl0"></div>
   2. The Unit's own script (web/src/mini.js) defines the figure:  RZMini.add("u7-kl0", { ... })   (fields below)
   3. build_page.py puts this file and then the Unit's script into the page, each as its own inline script after
      the engine. There is no hook in the engine (course.js): this file finds the markers itself.

   A definition:
     title: [en, ms]            the heading of the box
     lead:  [en, ms]            one or two sentences: what to move and what to watch (HTML allowed)
     state: {key: value}        the starting values (Reset returns to them)
     controls: [ {k, type: "range", label: [en, ms], min, max, step, unit, d}      d = decimals shown
                 {k, type: "seg",   label: [en, ms], opts: [[value, [en, ms]], ...]}
                 {type: "jump",     label: [en, ms], opts: [[[en, ms], function (s) {...}], ...]} ]   buttons that set the state to a named point
               a control may carry show(s): false hides it for the present state
     calc(s) -> r               the numbers, from the state
     out(s, r) -> [ {sym, v, d, unit, sub, tone} ]   the readouts: sym and sub may be HTML or [en, ms];
                                v a number (shown with d decimals, compared with its value before the change),
                                a string or a pair [en, ms]; tone "good" | "bad" colours the box
     height(W) -> px            height of the drawing for a width W in px (default 220)
     draw(g, s, r, W, H)        the drawing, in real pixels (so text keeps its size at every width);
                                g has line, rect, path, circle, text, poly and L([en, ms]): see pen() below
     note(s, r) -> [en, ms]     one sentence under the figure that says what the present state shows

   Rules kept here so that every figure behaves the same: both languages (it follows the page's BM/EN button),
   colours from the page's CSS variables (light and dark), phone first (one column; controls at least 40 px
   high; the drawing and the numbers come before the controls), nothing stored, nothing sent, hidden in print.
   Keep closing script, head and body tags out of the strings of this file (the tutor injector finds its
   places by them).

   Versions. 1.0 (9 Dec 2026): first version, for SEAA 4333 Unit 7.
             1.1 (10 Dec 2026): control type "jump" (Unit 8: the key points of the N-M curve).
             1.2 (10 Dec 2026): the value v of a readout may be a pair [en, ms] (Unit 10: verdicts in words). */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg", defs = {}, live = [], seq = 0;
  function ms() { return document.documentElement.getAttribute("data-lang") === "ms"; }
  function L(p) { return p == null ? "" : typeof p === "string" ? p : p[ms() ? 1 : 0]; }
  function fx(v, d) { return !isFinite(v) ? "∞" : (+v).toFixed(d == null ? 0 : d).replace("-", "−"); }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function copy(o) { var c = {}, k; for (k in o) c[k] = o[k]; return c; }

  /* the pen of a drawing: thin wrappers that create SVG elements with a class (styled in course.css, .mini svg ...) */
  function pen(svg) {
    function mk(tag, at, cls) { var e = document.createElementNS(NS, tag), k; for (k in at) e.setAttribute(k, at[k]); if (cls) e.setAttribute("class", cls); svg.appendChild(e); return e; }
    function r1(v) { return Math.round(v * 10) / 10; }
    return {
      L: L, fx: fx,
      line: function (x1, y1, x2, y2, cls) { return mk("line", { x1: r1(x1), y1: r1(y1), x2: r1(x2), y2: r1(y2) }, cls || "ink"); },
      rect: function (x, y, w, h, cls) { return mk("rect", { x: r1(x), y: r1(y), width: r1(Math.max(0, w)), height: r1(Math.max(0, h)) }, cls || "conc"); },
      circle: function (x, y, r, cls) { return mk("circle", { cx: r1(x), cy: r1(y), r: r }, cls || "dot"); },
      path: function (d, cls) { return mk("path", { d: d }, cls || "ink"); },
      poly: function (pts, cls) { return mk("path", { d: pts.map(function (p, i) { return (i ? "L" : "M") + r1(p[0]) + "," + r1(p[1]); }).join("") }, cls || "ink"); },
      /* anchor: "s" start (default), "m" middle, "e" end */
      text: function (x, y, str, cls, anchor) { var t = mk("text", { x: r1(x), y: r1(y), "text-anchor": anchor === "m" ? "middle" : anchor === "e" ? "end" : "start" }, cls || ""); t.textContent = str; return t; },
      /* a dimension line with end ticks and a label beside it (vertical when x1 === x2) */
      dim: function (x1, y1, x2, y2, label, cls, side) {
        var c = cls || "mut", v = Math.abs(x1 - x2) < 0.5; this.line(x1, y1, x2, y2, c);
        if (v) { this.line(x1 - 4, y1, x1 + 4, y1, c); this.line(x2 - 4, y2, x2 + 4, y2, c); if (label) this.text(x1 + (side === "l" ? -7 : 7), (y1 + y2) / 2 + 4, label, c === "acc" ? "ac" : "mu", side === "l" ? "e" : "s"); }
        else { this.line(x1, y1 - 4, x1, y1 + 4, c); this.line(x2, y2 - 4, x2, y2 + 4, c); if (label) this.text((x1 + x2) / 2, y1 - 7, label, c === "acc" ? "ac" : "mu", "m"); }
      }
    };
  }

  function mount(box) {
    var def = defs[box.getAttribute("data-mini")]; if (!def || box.__mini) return;
    var s = copy(def.state), was = null, lastK = null, lastT = 0, W0 = 0, uid = "mini" + (++seq);
    var sec = box.closest ? box.closest("section.nsec") : null;
    if (!box.id) { var base = "mini-" + (sec ? sec.id : uid), id = base, n = 2; while (document.getElementById(id)) id = base + "-" + n++; box.id = id; }
    var head, lead, fig, svg, outs, ctl, note, rows = [];

    function build() {
      box.textContent = ""; rows = [];
      head = el("div", "mh", '<span class="mk">' + L(["Try it here", "Cuba di sini"]) + '</span><span class="mt">' + L(def.title) + "</span>");
      var rb = el("button", "mreset", L(["Reset", "Set semula"])); rb.type = "button"; rb.addEventListener("click", function () { s = copy(def.state); was = null; lastK = null; sync(); render(); });
      head.appendChild(rb); box.appendChild(head);
      if (def.lead) { lead = el("p", "ml", L(def.lead)); box.appendChild(lead); }
      var grid = el("div", "mg"), left = el("div", "mleft"), right = el("div", "mright");
      fig = el("div", "mfig"); svg = document.createElementNS(NS, "svg"); svg.setAttribute("role", "img"); fig.appendChild(svg); left.appendChild(fig);
      outs = el("div", "mout"); outs.setAttribute("aria-live", "polite"); left.appendChild(outs);
      ctl = el("div", "mctl");
      def.controls.forEach(function (c, i) {
        var row = el("div", "mc " + (c.type === "range" ? "mrange" : "mchoice")), cid = uid + "c" + i;
        if (c.type === "range") {
          var lab = el("label", "", L(c.label)); lab.htmlFor = cid; var val = el("output", "mv"); val.htmlFor = cid;
          var inp = el("input"); inp.type = "range"; inp.id = cid; inp.min = c.min; inp.max = c.max; inp.step = c.step;
          inp.addEventListener("input", function () { var v = parseFloat(inp.value); if (isFinite(v)) change(c.k, v); });
          row.appendChild(lab); row.appendChild(val); row.appendChild(inp); rows.push({ c: c, row: row, inp: inp, val: val });
        } else if (c.type === "jump") {
          var cj = el("span", "ml2", L(c.label)), sj = el("div", "mseg"); sj.setAttribute("role", "group"); sj.setAttribute("aria-label", cj.textContent);
          c.opts.forEach(function (o, j) { var b = el("button", "", L(o[0])); b.type = "button"; b.addEventListener("click", function () { var now = Date.now(); if (lastK !== "jump" + i + "." + j || now - lastT > 1500) was = snapshot(); lastK = "jump" + i + "." + j; lastT = now; o[1](s); sync(); render(); }); sj.appendChild(b); });
          row.appendChild(cj); row.appendChild(sj); rows.push({ c: c, row: row });
        } else {
          var cap = el("span", "ml2", L(c.label)), seg = el("div", "mseg"); seg.setAttribute("role", "group"); seg.setAttribute("aria-label", cap.textContent);
          var btns = c.opts.map(function (o) { var b = el("button", "", L(o[1])); b.type = "button"; b.addEventListener("click", function () { if (s[c.k] !== o[0]) change(c.k, o[0]); }); seg.appendChild(b); return { b: b, v: o[0] }; });
          row.appendChild(cap); row.appendChild(seg); rows.push({ c: c, row: row, btns: btns });
        }
        ctl.appendChild(row);
      });
      right.appendChild(ctl); grid.appendChild(left); grid.appendChild(right); box.appendChild(grid);
      note = el("p", "mnote"); box.appendChild(note);
      sync(); render();
    }
    function snapshot() { var o = {}; def.out(s, def.calc(s)).forEach(function (q, i) { o[i] = q.v; }); return o; }
    function change(k, v) {
      var now = Date.now(); if (k !== lastK || now - lastT > 1500) was = snapshot();      // one gesture: one control, moved without a pause
      lastK = k; lastT = now; s[k] = v; sync(); render();
    }
    function sync() {
      rows.forEach(function (r) {
        var c = r.c; r.row.hidden = !!(c.show && !c.show(s));
        if (r.inp) { r.inp.value = s[c.k]; r.val.textContent = fx(s[c.k], c.d || 0) + (c.unit ? " " + c.unit : ""); }
        else if (r.btns) r.btns.forEach(function (b) { b.b.setAttribute("aria-pressed", String(b.v === s[c.k])); });
      });
    }
    function render() {
      var r = def.calc(s), list = def.out(s, r), html = "";
      list.forEach(function (q, i) {
        var num = typeof q.v === "number", txt = num ? fx(q.v, q.d) : L(q.v), w = "";
        if (was && num && typeof was[i] === "number" && fx(was[i], q.d) !== txt) w = '<span class="w ' + (q.v > was[i] ? "up" : "dn") + '">' + (q.v > was[i] ? "▲ " : "▼ ") + L(["was ", "sebelum ini "]) + fx(was[i], q.d) + "</span>";
        html += '<div class="mo' + (q.tone ? " " + q.tone : "") + '"><span class="s">' + L(q.sym) + "</span><b>" + txt + (q.unit ? " <small>" + L(q.unit) + "</small>" : "") + "</b>" + w + (q.sub ? '<span class="sub">' + L(q.sub) + "</span>" : "") + "</div>";
      });
      outs.innerHTML = html;
      note.innerHTML = def.note ? L(def.note(s, r)) : ""; note.hidden = !def.note;
      draw(r);
    }
    function draw(r) {
      var W = Math.round(fig.clientWidth); if (!W) return; W0 = W;
      var H = Math.round(def.height ? def.height(W) : 220);
      svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.textContent = "";
      def.draw(pen(svg), s, r || def.calc(s), W, H);
      svg.setAttribute("aria-label", (note.textContent || L(def.title)).trim());
    }
    build();
    if ("ResizeObserver" in window) new ResizeObserver(function () { var W = Math.round(fig.clientWidth); if (W && W !== W0) draw(); }).observe(box);
    else window.addEventListener("resize", function () { draw(); });
    box.__mini = { rebuild: build, state: function () { return copy(s); }, set: function (k, v) { change(k, v); } };
    live.push(box.__mini);
  }
  function mountAll() { var a = document.querySelectorAll(".mini[data-mini]"), i; for (i = 0; i < a.length; i++) mount(a[i]); }

  window.RZMini = { add: function (id, def) { defs[id] = def; mountAll(); }, mount: mountAll, fx: fx };
  /* the page's BM/EN button sets data-lang on the root element: every figure is built again in the new language */
  if ("MutationObserver" in window) new MutationObserver(function () { live.forEach(function (m) { m.rebuild(); }); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });
})();
