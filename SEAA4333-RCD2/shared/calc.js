/* Calculators: a calc sheet that works itself out again when a value is changed. SEAA 4333, version 1.2 (14 Dec 2026).

   Why (the lecturer, 14 Dec 2026): a Calculator tab beside the Explorer. The Explorer is for seeing what a
   variable does; a calculator is for a student's own numbers: type the data of a problem into the boxes, read
   every step of the working in the form of the worked examples (Ref | Calculations | Output), and check a hand
   calculation against it line by line.

   What this file is: the frame every calculator stands in. It draws part 0 of the sheet, the given data, as
   boxes and buttons; it calls the calculator's own run(S, values) whenever a value changes; and it sets out the
   steps that run() adds to the sheet S, in the same markup as the calc sheets of the Examples
   (shared/calcsheet.py, styled by shared/calcsheet.css; the boxes by shared/calc.css). The calculators
   themselves are in files of their own (shared/calc_column.js, calc_loads.js, calc_design.js, calc_biaxial.js).

   How a calculator is written (the same step words as shared/calcsheet.py, so the two read alike):
       RZCalc.add({ id: "cal1", inputs: [...], presets: [...], run: function (S, v) {
         S.part("Section", "Section");
         S.calc("Ac", "A_c", v.b * v.h, RZCalc.fix(0), "mm2", { ref: "Statics", en: "Area", ms: "Luas",
                lines: ["b\\,h", "@b@ \\times @h@"] });          // @name@: the value as the sheet shows it
       } });
   and the page holds <section data-calc="cal1"> with <div class="calc-mount"></div> inside it.
   S.x holds every value at full precision; the sheet shows them rounded and says so.
   Also: S.limit (a floor on a value), S.compare (two values and the verdict that follows), S.text (a step in
   words, with S.grid for a table inside it), S.summary (the closing table, repeated above the working as the
   result) and S.stop (no answer: say why and end the sheet there).

   The equations are typeset in the browser by KaTeX, which is not part of the page: it is fetched once, from
   the folder named in data-katex on the view, the first time a calculator comes on screen. Until it arrives,
   and if it cannot be fetched, the working shows as its LaTeX source, so the numbers are never missing.

   The values typed are kept in the browser under the key that the view names (data-calc-store): one key for the
   course, so that the pages of every Unit show the same calculator with the same values. Where the view names
   none, they are kept with the Unit's progress (window.COURSE_API.state.calc), when the engine is there.
   No other dependency. Keep closing script, head and body tags out of the strings (the tutor injector).

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var D = document, API = window.COURSE_API || null, ST = (API && API.state) || {};
  /* the values typed: under the course's own key where the view names one (the same calculator in every Unit), else with the Unit's progress */
  var STORE = (function () { var h = D.querySelector("[data-calc-store]"); return h ? h.getAttribute("data-calc-store") : ""; })();
  var kept = (function () {
    if (!STORE) return ST.calc && typeof ST.calc === "object" ? ST.calc : (ST.calc = {});
    try { var o = JSON.parse(localStorage.getItem(STORE)); if (o && typeof o === "object") return o; } catch (e) {}
    return {};
  })();
  function keep() { if (!STORE) { if (API && API.save) API.save(); return; } try { localStorage.setItem(STORE, JSON.stringify(kept)); } catch (e) {} }
  var DEFS = {}, MOUNTS = {}, SUP = { "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "-": "⁻" };
  var UNITS = { "": ["", ""], mm: ["\\text{mm}", "mm"], mm2: ["\\text{mm}^2", "mm²"], mm3: ["\\text{mm}^3", "mm³"], mm4: ["\\text{mm}^4", "mm⁴"], m: ["\\text{m}", "m"],
    kN: ["\\text{kN}", "kN"], kNm: ["\\text{kN m}", "kN m"], "N/mm2": ["\\text{N/mm}^2", "N/mm²"], "kN/m": ["\\text{kN/m}", "kN/m"], "kN/m3": ["\\text{kN/m}^3", "kN/m³"], "1/mm": ["\\text{mm}^{-1}", "mm⁻¹"],
    "%": ["\\%", "%"], d: ["\\text{days}", "d"] };
  var GREEK = { "\\lambda": "λ", "\\varphi": "φ", "\\phi": "φ", "\\omega": "ω", "\\sum": "Σ", "\\textstyle": "", "\\beta": "β", "\\alpha": "α", "\\gamma": "γ", "\\infty": "∞" };
  function bi(en, ms) { return ms == null || ms === en ? en : '<span class="en">' + en + '</span><span class="ms">' + ms + "</span>"; }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;"); }

  /* ---------- number formats: {tex(v), html(v)} ---------- */
  function digits(v, dec, trim) {                        /* "75 000" is grouped by the caller; "-0" never shows */
    var s = (Math.abs(v) < 0.5 * Math.pow(10, -dec) ? 0 : v).toFixed(dec);
    if (trim && s.indexOf(".") >= 0) s = s.replace(/0+$/, "").replace(/\.$/, "");
    return s;
  }
  function group(s, sep) { var m = /^(-?)(\d+)(\.\d+)?$/.exec(s); if (!m || m[2].length < 5) return s; return m[1] + m[2].replace(/\B(?=(\d{3})+$)/g, sep) + (m[3] || ""); }
  function fmt(str) { return { tex: function (v) { return v === Infinity ? "\\infty" : group(str(v), "\\,"); }, html: function (v) { return v === Infinity ? "∞" : group(str(v), " ").replace("-", "−"); } }; }
  function fix(dec, trim) { return fmt(function (v) { return digits(v, dec, trim); }); }
  function sigDec(v, n) { return v === 0 || !isFinite(v) ? 0 : Math.max(0, n - 1 - Math.floor(Math.log10(Math.abs(v)) + 1e-12)); }
  function sig(n) { return fmt(function (v) { return digits(v, sigDec(v, n)); }); }
  function eng(exp, n) {                                  /* a mantissa of n figures times a fixed power of ten: 0.5625 × 10⁹ */
    function m(v) { var q = v / Math.pow(10, exp); return digits(q, sigDec(q, n)); }
    return { tex: function (v) { return v === Infinity ? "\\infty" : m(v) + " \\times 10^{" + exp + "}"; },
      html: function (v) { return v === Infinity ? "∞" : (m(v) + " × 10" + String(exp).replace(/[-\d]/g, function (c) { return SUP[c]; })).replace("-", "−"); } };
  }
  function symHtml(tex) {                                 /* a symbol as the page writes symbols in running text: l_{0,z} -> l<sub>0,z</sub> */
    var s = tex; Object.keys(GREEK).forEach(function (k) { s = s.split(k).join(GREEK[k]); });
    s = s.replace(/\\(?:text|mathrm)\{([^{}]*)\}/g, "$1").replace(/\\[,;:! ]/g, " ").replace(/_\{([^{}]*)\}/g, "<sub>$1</sub>").replace(/_(\w)/g, "<sub>$1</sub>")
      .replace(/\^\{([^{}]*)\}/g, "<sup>$1</sup>").replace(/\^(\w)/g, "<sup>$1</sup>");
    return s.replace(/\s+/g, " ").replace(/^ | $/g, "");
  }

  /* ---------- the sheet a calculator fills in ---------- */
  function Sheet(id) { this.id = id; this.x = {}; this.v = {}; this.parts = []; this.flags = {}; this.last = ""; this.halt = null; this.top = ""; }
  var P = Sheet.prototype;
  /* a value without a step of its own: a given value, or one that a step in words sets */
  P.set = function (name, tex, val, f, unit, src, html, desc) {
    this.x[name] = val; this.v[name] = { tex: tex, val: val, f: f || fix(0), unit: unit || "", src: src || ["given"], html: html || symHtml(tex), desc: desc || ["", ""] }; return val; };
  P.n = function (val, f) { return (typeof f === "number" ? fix(f) : f).tex(val); };          /* a number worked out inside a line */
  P.eqTex = function (name, f) { var a = this.v[name], u = UNITS[a.unit][0]; return a.tex + " = " + (f || a.f).tex(a.val) + (u ? "\\ " + u : ""); };
  P.eqHtml = function (name, f) { var a = this.v[name], u = UNITS[a.unit][1]; return a.html + " = " + (f || a.f).html(a.val) + (u ? " " + u : ""); };
  P.src = function (name) { var s = this.v[name].src; return s[0] === "given" ? bi("given", "diberi") : s[0] === "step" ? bi("step " + s[1], "langkah " + s[1]) : s[1]; };
  P.fill = function (line, used) { var me = this; return line.replace(/@([A-Za-z0-9_]+)@/g, function (_, k) {
    if (!me.v[k]) throw new Error("calc " + me.id + ": @" + k + "@ is not defined yet"); if (used.indexOf(k) < 0) used.push(k); return me.v[k].f.tex(me.v[k].val); }); };
  P.eq = function (tex, out) { return '<div class="eqwrap cs-kx' + (out ? " cs-o" : "") + '" data-tex="' + esc(tex) + '"' + (out ? ' aria-hidden="true"' : "") + "></div>"; };
  P.where = function (used) { var me = this; if (!used.length) return "";
    return '<p class="cs-where"><span class="cs-wl">' + bi("where", "dengan") + "</span>" + used.map(function (k) {
      return '<span class="cs-chip"><span>' + me.eqHtml(k) + "</span><small>" + me.src(k) + "</small></span>"; }).join("") + "</p>"; };
  P.why = function (w) { return w ? '<p class="cs-why"><span class="cs-wy">' + bi("Why", "Mengapa") + "</span>" + bi(w[0], w[1]) + "</p>" : ""; };
  P.part = function (en, ms) { this.parts.push({ n: this.parts.length + 1, k: 0, en: en, ms: ms, rows: [] }); };
  P.row = function (ref, o, body, out) {
    var p = this.parts[this.parts.length - 1]; p.k++; var no = p.n + "." + p.k; this.last = no;
    p.rows.push('<div class="cs-row" id="' + this.id + "-" + p.n + "-" + p.k + '"><p class="cs-ref">' + (ref || "") + '</p><div class="cs-calc"><h5 class="cs-t"><span class="cs-no">' + no +
      "</span><span>" + bi(o.en, o.ms) + "</span></h5>" + body + '</div><div class="cs-out">' + (out || "") + "</div></div>");
    return no; };
  /* name = val: the working after "symbol =" in o.lines (the first in symbols, the others with numbers), then the boxed result */
  P.calc = function (name, tex, val, f, unit, o) {
    var used = [], me = this, lines = o.lines.map(function (l) { return me.fill(l, used); }), u = UNITS[unit || ""][0];
    var rows = [tex + " &= " + lines[0]].concat(lines.slice(1).map(function (l) { return "&= " + l; }), ["&= \\boxed{" + f.tex(val) + "}" + (u ? "\\ " + u : "")]);
    var where = this.where(used);
    this.set(name, tex, val, f, unit, ["step", "?"], o.html, [o.en, o.ms]);
    var no = this.row(o.ref, o, this.eq("\\begin{aligned}" + rows.join("\\\\[7pt] ") + "\\end{aligned}") + where + this.why(o.why), this.eq(this.eqTex(name), true));
    this.v[name].src = ["step", no]; return val; };
  /* a lower limit on the value `of`; defines `name` */
  P.limit = function (name, tex, of, bound, o) {
    var a = this.v[of], hit = a.val < bound, bf = fix(1, true), val = hit ? bound : a.val;
    var line = this.eq(this.eqTex(of) + " \\;" + (hit ? "<" : "\\ge") + "\\; " + bf.tex(bound)), chip = '<p class="cs-where"><span class="cs-wl">' + bi("where", "dengan") +
      '</span><span class="cs-chip"><span>' + this.eqHtml(of) + "</span><small>" + this.src(of) + "</small></span></p>";
    this.set(name, tex, val, hit ? bf : a.f, a.unit, ["step", "?"], o.html, a.desc);
    var box = hit ? '<p class="cs-box warn"><b>' + bi("Limit reached.", "Had dicapai.") + "</b> " + bi("Use", "Guna") + " " + this.eqHtml(name) + ".</p>"
      : '<p class="cs-box ok"><b>' + bi("Limit not reached.", "Had tidak dicapai.") + "</b> " + bi("Keep", "Kekalkan") + " " + this.eqHtml(name) + ".</p>";
    var tag = hit ? '<span class="cs-tag warn">' + bi("limit reached", "had dicapai") + "</span>" : '<span class="cs-tag">' + bi("limit not reached", "had tidak dicapai") + "</span>";
    var no = this.row(o.ref, o, line + chip + box + this.why(o.why), this.eq(this.eqTex(name), true) + tag);
    this.v[name].src = ["step", no]; this.flags[name] = hit; return hit; };
  /* lhs against rhs, each [LaTeX with @name@, value]; o.above / o.below: {box: [en, ms], out: [en, ms], kind, sets: [[name, tex, val, f, unit]], outVar} */
  P.compare = function (flag, lhs, rhs, o) {
    var used = [], lt = this.fill(lhs[0], used), rt = this.fill(rhs[0], used), big = lhs[1] > rhs[1], c = big ? o.above : o.below, me = this;
    var body = this.eq(lt + " \\;" + (big ? ">" : "\\le") + "\\; " + rt) + this.where(used) + '<p class="cs-box ' + (c.kind || "info") + '">' + bi(c.box[0], c.box[1]) + "</p>" + this.why(o.why);
    (c.sets || []).forEach(function (s) { me.set(s[0], s[1], s[2], s[3], s[4], ["step", "?"], null, [o.en, o.ms]); });
    var no = this.row(o.ref, o, body, c.outVar ? this.eq(this.eqTex(c.outVar), true) : '<p class="cs-verdict' + (c.kind ? " " + c.kind : "") + '">' + bi(c.out[0], c.out[1]) + "</p>");
    (c.sets || []).forEach(function (s) { me.v[s[0]].src = ["step", no]; });
    this.flags[flag] = big; return big; };
  /* a table for a step in words: head and rows are arrays of HTML cells; a row may carry a class as rows[k].cls */
  P.grid = function (head, rows) {
    return '<div class="tbl"><table class="cs-grid"><thead><tr>' + head.map(function (h) { return "<th>" + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) { return "<tr" + (r.cls ? ' class="' + r.cls + '"' : "") + ">" + r.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>"; };
  /* a step in words; o.sets and o.outVar as above, or o.out: [en, ms]; o.table: a table under the words (P.grid); o.box: [en, ms] with o.kind */
  P.text = function (o) {
    var me = this; (o.sets || []).forEach(function (s) { me.set(s[0], s[1], s[2], s[3], s[4], ["step", "?"], s[5], [o.en, o.ms]); });
    var no = this.row(o.ref, o, (o.body ? '<p class="cs-p">' + bi(o.body[0], o.body[1]) + "</p>" : "") + (o.table || "") +
      (o.box ? '<p class="cs-box ' + (o.kind || "info") + '">' + bi(o.box[0], o.box[1]) + "</p>" : "") + this.why(o.why),
      o.outVar ? this.eq(this.eqTex(o.outVar), true) : o.out ? '<p class="cs-verdict' + (o.kind ? " " + o.kind : "") + '">' + bi(o.out[0], o.out[1]) + "</p>" : "");
    (o.sets || []).forEach(function (s) { me.v[s[0]].src = ["step", no]; }); return no; };
  /* the closing table: names of values, or [[en, ms] what, [en, ms] verdict, step]. The same table is shown above the
     working as the result, so that the effect of a changed value is seen without scrolling through the steps. */
  P.summary = function (rows) {
    var t = this.table(rows);
    this.top = '<div class="cs-given calc-res"><h4><span class="xn">=</span> ' + bi("Result", "Hasil") + '</h4><div class="cs-gl">' + t + "</div></div>";
    this.row("", { en: "Summary", ms: "Ringkasan" }, t, ""); };
  P.table = function (rows) {
    var me = this, trs = rows.map(function (r) {
      if (typeof r === "string") { var a = me.v[r], u = UNITS[a.unit][1]; return '<tr><td class="s">' + a.html + '</td><td class="d">' + bi(a.desc[0], a.desc[1]) + '</td><td class="v">' + a.f.html(a.val) + (u ? " " + u : "") + '</td><td class="w">' + me.src(r) + "</td></tr>"; }
      return '<tr class="vd"><td class="s"></td><td class="d">' + bi(r[0][0], r[0][1]) + '</td><td class="v t">' + bi(r[1][0], r[1][1]) + '</td><td class="w">' + bi("step " + r[2], "langkah " + r[2]) + "</td></tr>"; });
    return '<div class="tbl"><table class="cs-sum"><tbody>' + trs.join("") + "</tbody></table></div>"; };
  /* the calculation cannot go on (a mechanism, a height that is not positive): say why and stop */
  P.stop = function (en, ms) { this.halt = [en, ms]; throw { calcStop: true }; };
  P.html = function () {
    return this.top + this.parts.map(function (p) { return '<div class="cs-sec" data-part="' + p.n + '"><h4><span class="xn">' + p.n + "</span> " + bi(p.en, p.ms) + '</h4><div class="bd">' + p.rows.join("") + "</div></div>"; }).join("") +
      (this.halt ? '<p class="calc-msg stop">' + bi(this.halt[0], this.halt[1]) + "</p>" : ""); };

  /* ---------- KaTeX, fetched once when a calculator first comes on screen ---------- */
  var kx = 0, waiting = [];                               /* 0 not asked, 1 on its way, 2 here, 3 could not be fetched */
  function typeset(root) {
    Array.prototype.forEach.call(root.querySelectorAll(".cs-kx[data-tex]:not([data-done])"), function (e) {
      var tex = e.getAttribute("data-tex");
      if (kx === 2) { try { window.katex.render(tex, e, { displayMode: true, throwOnError: false, strict: "ignore" }); e.setAttribute("data-done", "1"); return; } catch (err) {} }
      e.textContent = tex; e.classList.add("raw"); if (kx === 3) e.setAttribute("data-done", "1");
    });
  }
  function katexBase() { var h = D.querySelector("[data-katex]"); return h ? h.getAttribute("data-katex") : ""; }
  function wantKatex(cb) {
    if (window.katex) kx = 2;
    if (kx >= 2) { cb(); return; }
    waiting.push(cb); if (kx === 1) return; kx = 1;
    var base = katexBase(), done = function (ok) { kx = ok && window.katex ? 2 : 3; waiting.splice(0).forEach(function (f) { f(); }); };
    if (!base) { done(false); return; }
    var l = D.createElement("link"); l.rel = "stylesheet"; l.href = base + "katex.min.css"; D.head.appendChild(l);
    var s = D.createElement("script"); s.src = base + "katex.min.js"; s.onload = function () { done(true); }; s.onerror = function () { done(false); }; D.head.appendChild(s);
  }

  /* ---------- part 0: the given data as boxes and buttons ---------- */
  function rangeText(i) { var f = fix(i.dec || 0, true); return f.html(i.min) + " – " + f.html(i.max); }
  function formHtml(def) {
    var id = def.id, rows = def.inputs.map(function (i) {
      if (i.type === "head") return '<p class="cs-g calc-gh"><span>' + bi(i.en, i.ms) + "</span></p>";
      if (i.type === "const") return '<p class="cs-g" data-const="' + i.k + '"><span class="cs-gs">' + (i.html || symHtml(i.tex)) + '</span><span class="cs-gd">' + bi(i.en, i.ms) +
        '</span><span class="cs-gv">' + fix(i.dec || 0).html(i.val) + (i.unit ? " <small>" + UNITS[i.unit][1] + "</small>" : "") + '</span><span class="cs-gr">' + i.src + "</span></p>";
      var lab = id + "-l-" + i.k, desc = '<span class="cs-gd" id="' + lab + '">' + bi(i.en, i.ms) + "</span>";
      if (i.type === "seg") return '<p class="cs-g calc-g calc-gseg" data-k="' + i.k + '"><span class="cs-gs"></span>' + desc + '<span class="seg calc-seg" role="group" aria-labelledby="' + lab + '">' +
        i.opts.map(function (o) { return '<button type="button" data-v="' + o[0] + '" aria-pressed="false">' + bi(o[1], o[2]) + "</button>"; }).join("") + "</span></p>";
      return '<p class="cs-g calc-g" data-k="' + i.k + '"><span class="cs-gs">' + (i.html || symHtml(i.tex)) + "</span>" + desc +
        '<span class="cs-gv"><input type="number" inputmode="decimal" id="' + id + "-" + i.k + '" min="' + i.min + '" max="' + i.max + '" step="' + (i.step || "any") + '" aria-labelledby="' + lab + '">' +
        (i.unit ? " <small>" + UNITS[i.unit][1] + "</small>" : "") + '</span><span class="cs-gr">' + rangeText(i) + "</span></p>";
    }).join("");
    var pre = (def.presets || []).map(function (p, k) { return '<button type="button" class="btn ghost" data-preset="' + k + '">' + bi(p.en, p.ms) + "</button>"; }).join("");
    return '<div class="calc-top">' + (pre ? '<div class="calc-pre"><span class="calc-pl">' + bi("Start from", "Mula daripada") + "</span>" + pre + "</div>" : "") +
      '<p class="calc-note">' + bi("Change any value below: the working follows at once. Values are carried at full precision and shown rounded, so a hand calculation with the rounded values can differ in the last figure.",
        "Tukar mana-mana nilai di bawah: jalan kerja mengikut serta-merta. Nilai dibawa pada kejituan penuh dan dipaparkan dibundarkan, jadi kiraan tangan dengan nilai yang dibundarkan boleh berbeza pada angka terakhir.") + "</p></div>" +
      '<div class="cs calc-cs" id="' + id + '-cs"><div class="cs-head" aria-hidden="true"><span>Ref.</span><span>' + bi("Calculations", "Pengiraan") + "</span><span>Output</span></div>" +
      '<div class="cs-given"><h4><span class="xn">0</span> ' + bi("Given data", "Data yang diberi") + '</h4><div class="cs-gl">' + rows + "</div>" +
      '<p class="calc-msg bad" hidden>' + bi("Check the values marked in red: each must lie in the range shown beside it.", "Semak nilai yang ditanda merah: setiap satu mesti berada dalam julat yang ditunjukkan di sebelahnya.") + "</p></div>" +
      '<div class="calc-body" aria-live="polite"></div></div>';
  }
  function mount(def, sec) {
    var host = sec.querySelector(".calc-mount"); if (!host || MOUNTS[def.id]) return;
    host.innerHTML = formHtml(def);
    var m = MOUNTS[def.id] = { def: def, sec: sec, host: host, body: host.querySelector(".calc-body"), msg: host.querySelector(".calc-msg.bad"), vals: {}, t: 0 };
    var start = (def.presets && def.presets[0] ? def.presets[0].v : {}), saved = kept[def.id] || {};
    def.inputs.forEach(function (i) { if (i.k && i.type !== "const") m.vals[i.k] = saved[i.k] != null ? saved[i.k] : start[i.k]; });
    host.addEventListener("input", function (ev) { var r = ev.target.closest ? ev.target.closest(".calc-g") : null; if (!r) return; m.vals[r.getAttribute("data-k")] = ev.target.value === "" ? NaN : +ev.target.value; soon(m); });
    host.addEventListener("click", function (ev) {
      var b = ev.target.closest ? ev.target.closest("button") : null; if (!b || !host.contains(b)) return;
      if (b.hasAttribute("data-preset")) { setVals(m, def.presets[+b.getAttribute("data-preset")].v); return; }
      var r = b.closest(".calc-gseg"); if (r) { m.vals[r.getAttribute("data-k")] = b.getAttribute("data-v"); paintForm(m); run(m); }
    });
    paintForm(m); run(m);
  }
  function paintForm(m) {                                 /* the boxes and buttons show m.vals (a box being typed in is left alone) */
    m.def.inputs.forEach(function (i) {
      if (!i.k || i.type === "const") return; var r = m.host.querySelector('.calc-g[data-k="' + i.k + '"]');
      if (i.type === "seg") Array.prototype.forEach.call(r.querySelectorAll("button"), function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-v") === String(m.vals[i.k]))); });
      else { var e = r.querySelector("input"); if (e !== D.activeElement && isFinite(m.vals[i.k])) e.value = m.vals[i.k]; }
    });
  }
  function setVals(m, v) { Object.keys(v).forEach(function (k) { m.vals[k] = v[k]; }); var a = D.activeElement; if (a && m.host.contains(a) && a.blur) a.blur(); paintForm(m); run(m); }
  function soon(m) { clearTimeout(m.t); m.t = setTimeout(function () { run(m); }, 140); }
  function run(m) {
    var bad = 0, def = m.def;
    def.inputs.forEach(function (i) {
      if (!i.k || i.type === "seg" || i.type === "const") return; var v = m.vals[i.k], ok = typeof v === "number" && isFinite(v) && v >= i.min && v <= i.max, r = m.host.querySelector('.calc-g[data-k="' + i.k + '"]');
      r.classList.toggle("bad", !ok); r.querySelector("input").setAttribute("aria-invalid", String(!ok)); if (!ok) bad++;
    });
    m.msg.hidden = !bad;
    if (bad) { m.body.innerHTML = ""; m.sheet = null; return; }
    kept[def.id] = JSON.parse(JSON.stringify(m.vals)); keep();
    var S = new Sheet(def.id);
    def.inputs.forEach(function (i) {                     /* a value shows as it was typed (to three decimals); a fixed one with its source */
      if (i.type === "const") S.set(i.k, i.tex, i.val, fix(i.dec || 0), i.unit, ["ref", i.src], i.html, [i.en, i.ms]);
      else if (i.k && i.type !== "seg") S.set(i.k, i.tex, m.vals[i.k], fix(3, true), i.unit, ["given"], i.html, [i.en, i.ms]); });
    try { def.run(S, m.vals); } catch (e) { if (!e || !e.calcStop) { S.halt = ["The calculation stopped: " + esc(e && e.message ? e.message : e), null]; if (window.console) console.error(e); } }
    m.sheet = S; m.body.innerHTML = S.html();
    if (kx >= 2 || !m.sec.offsetParent) typeset(m.body); else { typeset(m.body); wantKatex(function () { retype(m); }); }
  }
  function retype(m) { Array.prototype.forEach.call(m.body.querySelectorAll(".cs-kx"), function (e) { if (e.classList.contains("raw")) { e.removeAttribute("data-done"); e.classList.remove("raw"); } }); typeset(m.body); }
  /* a calculator that comes on screen for the first time fetches KaTeX and is typeset */
  function seen() { Object.keys(MOUNTS).forEach(function (k) { var m = MOUNTS[k]; if (m.sec.offsetParent && kx < 2) wantKatex(function () { Object.keys(MOUNTS).forEach(function (j) { retype(MOUNTS[j]); }); }); }); }
  function mountAll() { Array.prototype.forEach.call(D.querySelectorAll("section[data-calc]"), function (sec) { var d = DEFS[sec.getAttribute("data-calc")]; if (d) mount(d, sec); }); seen(); }
  if (window.MutationObserver) { var mo = new MutationObserver(seen); Array.prototype.forEach.call(D.querySelectorAll(".view, section[data-calc]"), function (n) { mo.observe(n, { attributes: true, attributeFilter: ["hidden", "class"] }); }); }

  window.RZCalc = { version: "1.2", fix: fix, sig: sig, eng: eng, bi: bi, sym: symHtml,
    add: function (def) { DEFS[def.id] = def; mountAll(); },
    set: function (id, v) { var m = MOUNTS[id]; if (m) setVals(m, v); },
    values: function (id) { var m = MOUNTS[id]; return m ? JSON.parse(JSON.stringify(m.vals)) : null; },
    sheet: function (id) { var m = MOUNTS[id]; return m ? m.sheet : null; } };
})();
