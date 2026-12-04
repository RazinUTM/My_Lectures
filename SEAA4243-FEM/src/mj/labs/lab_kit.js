/* lab_kit.js — shared kit of the layered Explorers (1 Foundation · 2 Derivation · 3 Beyond the text).
   Language (follows the course preference, with its own BM/EN button), theme, tasks that tick themselves,
   a chart with draggable handles, the physics of the text's bar, and for Weeks 3–7 small matrices, two eigen-solvers,
   the Hermite shape functions and drawings in x–y. Needs lab_ui.js (UI). */
var K = (function () {
  "use strict";
  var PREFS = "seaa4243-prefs", root = document.documentElement, LAB = null, render = function () {};
  function ld(k) { try { return JSON.parse(localStorage.getItem(k) || "{}") || {}; } catch (e) { return {}; } }
  var lang = ld(PREFS).lang === "ms" ? "ms" : "en";

  /* ---- language: <tag data-bm="Malay">English</tag> in the page, K.t(en, ms) in the script ---- */
  function t(en, ms) { return lang === "ms" && ms != null ? ms : en; }
  function applyLang() {
    root.setAttribute("data-lang", lang);
    UI.$$("[data-bm]").forEach(function (n) { if (n._en == null) n._en = n.innerHTML; n.innerHTML = lang === "ms" ? n.getAttribute("data-bm") : n._en; });
    var b = UI.$("#k-lang"); if (b) { b.textContent = lang === "ms" ? "EN" : "BM"; b.setAttribute("aria-label", lang === "ms" ? "Language: English" : "Bahasa: Melayu"); b.title = b.getAttribute("aria-label"); }
  }
  function applyTheme() { var th = ld(PREFS).theme; if (th === "dark" || th === "light") root.setAttribute("data-theme", th); else root.removeAttribute("data-theme"); }
  function setLang(l) {
    lang = l === "ms" ? "ms" : "en";
    var p = ld(PREFS); p.lang = lang; try { localStorage.setItem(PREFS, JSON.stringify(p)); } catch (e) {}
    applyLang(); render();
  }

  /* ---- tasks: ticks from this browser's record; a milestone counts only after the student has acted ---- */
  var acted = false;
  ["pointerdown", "keydown", "change", "input"].forEach(function (ev) { document.addEventListener(ev, function (e) { if (e.isTrusted !== false) acted = true; }, true); });
  function ticks() { var rec = ld("seaa4243-lab-" + LAB); UI.$$(".tasks li[data-ms]").forEach(function (li) { li.classList.toggle("done", !!rec[li.getAttribute("data-ms")]); }); }
  function done(id) { if (!acted || !LAB) return; UI.milestone(LAB, id); ticks(); }

  /* ---- start: K.init({ lab: "bar-knob", render: fn }) ---- */
  function init(o) {
    LAB = o.lab; render = o.render;
    var top = UI.$("header.top");
    if (top && !UI.$("#k-lang")) { var b = UI.el("button", { id: "k-lang", class: "ghost", type: "button" }); b.addEventListener("click", function () { setLang(lang === "ms" ? "en" : "ms"); }); top.appendChild(b); }
    applyTheme(); applyLang(); ticks();
    window.addEventListener("storage", function (e) {
      if (e.key === PREFS) { var l = ld(PREFS).lang === "ms" ? "ms" : "en"; applyTheme(); if (l !== lang) { lang = l; applyLang(); render(); } }
      else ticks();
    });
    UI.onTheme(function () { render(); });
    var host = UI.$(".viewer") || document.body, lastW = 0, onR = UI.debounce(function () { var w = host.clientWidth; if (w !== lastW) { lastW = w; render(); } }, 80);
    if (window.ResizeObserver) new ResizeObserver(onR).observe(host); else window.addEventListener("resize", onR);
    /* tell a part page which Explorer its frame is showing (the student may follow a link from one layer to the next) */
    try { if (window.parent && window.parent !== window) window.parent.postMessage({ type: "seaa4243-lab-hello", lab: LAB }, "*"); } catch (e) {}
    render();
  }

  /* ---- tabs inside an Explorer, routed by its own location.hash ---- */
  function tabs(ids, onShow) {
    var btns = UI.$$(".tabs .tab"), cur = ids[0];
    function show(id) {
      if (ids.indexOf(id) < 0) id = ids[0]; cur = id;
      btns.forEach(function (b) { var on = b.getAttribute("data-tab") === id; b.setAttribute("aria-selected", String(on)); b.tabIndex = on ? 0 : -1; });
      UI.$$("[data-for]").forEach(function (g) { g.hidden = g.getAttribute("data-for").split(" ").indexOf(id) < 0; });
      if (location.hash !== "#" + id) try { history.replaceState(null, "", "#" + id); } catch (e) {}
      onShow(id);
    }
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () { show(b.getAttribute("data-tab")); });
      b.addEventListener("keydown", function (e) { if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return; var n = btns[(i + (e.key === "ArrowRight" ? 1 : btns.length - 1)) % btns.length]; n.focus(); show(n.getAttribute("data-tab")); });
    });
    window.addEventListener("hashchange", function () { show((location.hash || "").slice(1)); });
    return { show: show, cur: function () { return cur; }, start: function () { show((location.hash || "").slice(1) || ids[0]); } };
  }

  /* ---- numbers ---- */
  var GX = [-0.9602898564975363, -0.7966664774136267, -0.5255324099163290, -0.1834346424956498, 0.1834346424956498, 0.5255324099163290, 0.7966664774136267, 0.9602898564975363];
  var GW = [0.1012285362903763, 0.2223810344533745, 0.3137066458778873, 0.3626837833783620, 0.3626837833783620, 0.3137066458778873, 0.2223810344533745, 0.1012285362903763];
  function gauss(f, a, b) { var s = 0; for (var i = 0; i < 8; i++) s += GW[i] * f(0.5 * (b - a) * GX[i] + 0.5 * (b + a)); return 0.5 * (b - a) * s; }
  function integ(f, a, b, n) { n = n || 8; var h = (b - a) / n, s = 0; for (var k = 0; k < n; k++) s += gauss(f, a + k * h, a + (k + 1) * h); return s; }
  function solve(A, b) {   /* Gaussian elimination with partial pivoting; A, b copied */
    var n = b.length, M = A.map(function (r, i) { return r.slice().concat([b[i]]); }), i, j, k;
    for (k = 0; k < n; k++) {
      var p = k; for (i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[p][k])) p = i;
      var tmp = M[k]; M[k] = M[p]; M[p] = tmp;
      for (i = k + 1; i < n; i++) { var f = M[i][k] / M[k][k]; for (j = k; j <= n; j++) M[i][j] -= f * M[k][j]; }
    }
    var x = new Array(n); for (i = n - 1; i >= 0; i--) { var s = M[i][n]; for (j = i + 1; j < n; j++) s -= M[i][j] * x[j]; x[i] = s / M[i][i]; }
    return x;
  }
  /* Gauss–Legendre points and weights on [-1, 1], n = 1 … 6 */
  var GL = { 1: [[0], [2]], 2: [[-0.5773502691896257, 0.5773502691896257], [1, 1]],
    3: [[-0.7745966692414834, 0, 0.7745966692414834], [0.5555555555555556, 0.8888888888888888, 0.5555555555555556]],
    4: [[-0.8611363115940526, -0.3399810435848563, 0.3399810435848563, 0.8611363115940526], [0.3478548451374538, 0.6521451548625461, 0.6521451548625461, 0.3478548451374538]],
    5: [[-0.9061798459386640, -0.5384693101056831, 0, 0.5384693101056831, 0.9061798459386640], [0.2369268850561891, 0.4786286704993665, 0.5688888888888889, 0.4786286704993665, 0.2369268850561891]],
    6: [[-0.9324695142031521, -0.6612093864662645, -0.2386191860831969, 0.2386191860831969, 0.6612093864662645, 0.9324695142031521], [0.1713244923791704, 0.3607615730481386, 0.4679139345726910, 0.4679139345726910, 0.3607615730481386, 0.1713244923791704]] };

  /* ---- the text's bar: fixed at x = 0, end load P at x = L, axial load q(x) along +x ---- */
  var DEF = { load: "uniform", E: 200e6, A: 0.04, L: 5, P: 10, q0: 2 };
  var LOADS = [["uniform", "uniform", "uniform"], ["triangular", "triangular", "triangular"], ["parabolic", "parabolic", "parabolic"], ["sine", "sine", "sine"]];
  function bar(S) {
    var L = S.L, q0 = S.q0, P = S.P, EA = S.E * S.A, ld_ = S.load;
    function q(x) { var s = x / L; return q0 * (ld_ === "uniform" ? 1 : ld_ === "triangular" ? s : ld_ === "parabolic" ? s * s : Math.sin(Math.PI * s)); }
    function Q(x) { var s = x / L; return q0 * ({ uniform: x, triangular: x * s / 2, parabolic: x * s * s / 3, sine: L / Math.PI * (1 - Math.cos(Math.PI * s)) })[ld_]; }   /* ∫0^x q */
    function G(x) { var s = x / L; return q0 * ({ uniform: x * x / 2, triangular: x * x * s / 6, parabolic: x * x * s * s / 12, sine: L / Math.PI * (x - L / Math.PI * Math.sin(Math.PI * s)) })[ld_]; }   /* ∫0^x Q */
    var Qt = Q(L);
    return { L: L, P: P, EA: EA, q: q, Q: Q, G: G, Qt: Qt, M1: L * Qt - G(L),   /* total load, and its first moment ∫ x q dx */
             F: function (x) { return P + Qt - Q(x); }, u: function (x) { return ((P + Qt) * x - G(x)) / EA; } };
  }
  var QNAME = { uniform: "q₀", triangular: "q₀x/L", parabolic: "q₀(x/L)²", sine: "q₀ sin(πx/L)" };

  /* ---- formatting ---- */
  function sup(e) { var map = { "-": "⁻", "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹" }; return String(e).split("").map(function (c) { return map[c]; }).join(""); }
  function sub(n) { return String(n).split("").map(function (c) { return "₀₁₂₃₄₅₆₇₈₉"[+c]; }).join(""); }
  function minus(s) { return String(s).replace(/-/g, "−"); }
  function trimz(s) { return s.indexOf(".") >= 0 ? s.replace(/0+$/, "").replace(/\.$/, "") : s; }
  /* a number to `sig` significant figures; small and large ones as m×10ⁿ */
  function num(v, sig) {
    sig = sig || 4; if (v == null || !isFinite(v)) return "—"; if (v === 0) return "0";
    var e = Math.floor(Math.log10(Math.abs(v)));
    if (e >= -3 && e <= 4) return minus(trimz((+v.toPrecision(sig)).toFixed(Math.max(0, sig - 1 - e))));
    var m = +(v / Math.pow(10, e)).toPrecision(sig); if (Math.abs(m) >= 10) { m /= 10; e += 1; }
    return minus(m + "×10" + sup(e));
  }
  function fix(v, d) { var s = (+v).toFixed(d); return minus(/^-0(\.0*)?$/.test(s) ? s.slice(1) : s); }
  function zero(v, scale) { return Math.abs(v) < 1e-10 * (scale || 1) ? 0 : v; }
  function pct(a, e) { if (Math.abs(e) < 1e-300) return "—"; var p = 100 * (a - e) / e; return Math.abs(p) < 0.0005 ? t("exact", "exact") : (p > 0 ? "+" : "−") + Math.abs(p).toFixed(Math.abs(p) < 0.1 ? 3 : Math.abs(p) < 10 ? 2 : 1) + "%"; }
  function ro(host, k, v, s, cls) { var d = UI.el("div", { class: "ro" + (cls ? " " + cls : "") }); d.appendChild(UI.el("span", { class: "k" }, k)); var vv = UI.el("span", { class: "v" }); vv.innerHTML = v; d.appendChild(vv); var ss = UI.el("span", { class: "s" }); ss.innerHTML = s || ""; d.appendChild(ss); host.appendChild(d); }
  function table(host, head, rows, cls) {
    host.innerHTML = ""; var wrap = UI.el("div", { class: "table-wrap" }), tb = UI.el("table", cls ? { class: cls } : null), tr = UI.el("tr");
    head.forEach(function (h) { var th = UI.el("th", { scope: "col" }); th.innerHTML = h; tr.appendChild(th); }); tb.appendChild(tr);
    rows.forEach(function (r) { var row = UI.el("tr"); if (r.cls) row.className = r.cls; (r.cells || r).forEach(function (c) { var td = UI.el("td"); td.innerHTML = c; row.appendChild(td); }); tb.appendChild(row); });
    wrap.appendChild(tb); host.appendChild(wrap); return tb;
  }
  /* a labelled slider: K.slider("#host", { label, min, max, step, value, fmt, on }) → { set(v) } */
  function slider(host, o) {
    host = typeof host === "string" ? UI.$(host) : host; host.innerHTML = ""; host.classList.add("slider");
    var id = "sl-" + (host.id || Math.random().toString(36).slice(2)), lab = UI.el("label", { for: id }); lab.innerHTML = o.label;
    var inp = UI.el("input", { type: "range", id: id, min: o.min, max: o.max, step: o.step, value: o.value }), out = UI.el("output", { for: id });
    function show(v) { out.innerHTML = o.fmt ? o.fmt(v) : String(v); }
    inp.addEventListener("input", function () { show(+inp.value); o.on(+inp.value); });
    host.appendChild(lab); host.appendChild(inp); host.appendChild(out); show(+o.value);
    return { set: function (v) { inp.value = v; show(v); }, el: inp };
  }

  /* ---- chart on a canvas ------------------------------------------------------------------------------
     o = { x: [x0, x1], xlabel, ylabel, unit, h (px) | aspect, top (px kept free above the chart),
           lines: [{ f | pts: [[x, y] …], color, lw, dash, n }], fills: [{ f, x0, x1, pos, neg }]  (area between f and 0),
           dots: [{ x, y, color, kind: "o" | "sq" | "ring", r, label, at }], vlines: [{ x, color, dash, label }],
           hlines: [{ y, color, dash, label }], bands: [{ x0, x1, color }], yzero: bool, yrange: [lo, hi], xticks: [..] }
     returns { ctx, W, H, X, Y, ix, iy, c0, c1, ml, mr, lab } — c0, c1 are the top and the bottom of the chart area */
  function niceStep(raw) { var p = Math.pow(10, Math.floor(Math.log10(Math.abs(raw) || 1))), f = raw / p; return (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p; }
  function Labels(ctx) { this.ctx = ctx; this.box = []; }
  Labels.prototype.put = function (s, x, y, color, align, size, force) {
    var ctx = this.ctx; size = size || 13; ctx.font = "600 " + size + "px IBM Plex Sans, system-ui, sans-serif";
    var w = ctx.measureText(s).width, x0 = align === "right" ? x - w : align === "left" ? x : x - w / 2, r = [x0 - 2, y - size / 2 - 2, x0 + w + 2, y + size / 2 + 2];
    if (!force && this.box.some(function (b) { return r[0] < b[2] && r[2] > b[0] && r[1] < b[3] && r[3] > b[1]; })) return false;
    this.box.push(r); UI.halo(ctx, s, x, y, color, align || "center", size, 600); return true;
  };
  function sample(l, x0, x1) {
    if (l.pts) return l.pts;
    var n = l.n || 200, a = l.x0 != null ? l.x0 : x0, b = l.x1 != null ? l.x1 : x1, p = [];
    for (var i = 0; i <= n; i++) { var x = a + (b - a) * i / n; p.push([x, l.f(x)]); }
    return p;
  }
  function chart(cv, o) {
    var w0 = Math.max(240, Math.floor(cv.parentElement.clientWidth)), top = o.top || 0;
    var hh = o.h ? o.h + top : Math.round(Math.min(o.maxh || 460, Math.max(w0 / (o.aspect || 1.7), 250))) + top;
    var f = UI.fitCanvas(cv, w0 / hh, hh), ctx = f.ctx, W = f.w, H = f.h;
    var ink = UI.css("--ink"), muted = UI.css("--muted");
    ctx.clearRect(0, 0, W, H);
    var x0 = o.x[0], x1 = o.x[1], lines = (o.lines || []).map(function (l) { return { l: l, p: sample(l, x0, x1) }; });
    var fills = (o.fills || []).map(function (l) { return { l: l, p: sample({ f: l.f, x0: l.x0, x1: l.x1, n: l.n }, x0, x1) }; });
    var ys = []; lines.concat(fills).forEach(function (s) { s.p.forEach(function (q) { if (isFinite(q[1])) ys.push(q[1]); }); });
    (o.dots || []).forEach(function (d) { if (isFinite(d.y)) ys.push(d.y); }); (o.hlines || []).forEach(function (h) { ys.push(h.y); });
    var lo = Math.min.apply(null, ys), hi = Math.max.apply(null, ys);
    if (o.yzero !== false) { lo = Math.min(lo, 0); hi = Math.max(hi, 0); }
    if (o.yrange) { lo = o.yrange[0]; hi = o.yrange[1]; }
    else { if (!(hi - lo > 1e-14 * Math.max(1e-300, Math.abs(hi), Math.abs(lo)))) { var m0 = Math.abs(hi) || 1; hi += 0.5 * m0; lo -= 0.5 * m0; } var pad = (hi - lo) * 0.09; lo -= pad; hi += pad; }
    var dmax = Math.max(Math.abs(lo), Math.abs(hi)), e10 = 0; if (dmax > 0) { var ee = Math.floor(Math.log10(dmax)); if (ee < -2 || ee > 4) e10 = ee; }
    var sc = Math.pow(10, e10), c0 = top + 14, c1 = H - 38, st = niceStep((hi - lo) / Math.max(3, Math.min(6, Math.floor((c1 - c0) / 44)))), ticks = [];
    var tdec = Math.max(0, -Math.floor(Math.log10(st / sc) + 1e-9)), tf = function (v) { return fix(v / sc, tdec); };
    for (var yt = Math.ceil(lo / st - 1e-9) * st; yt <= hi + 1e-9 * st; yt += st) ticks.push(Math.abs(yt) < st * 1e-6 ? 0 : yt);
    ctx.font = "12px IBM Plex Sans, system-ui, sans-serif";
    var tw = Math.max.apply(null, ticks.map(function (v) { return ctx.measureText(tf(v)).width; }).concat([10]));
    var ml = Math.max(46, Math.ceil(tw) + 32), mr = o.mr != null ? o.mr : 18;
    var X = function (x) { return ml + (x - x0) / (x1 - x0) * (W - ml - mr); }, Y = function (v) { return c1 - (v - lo) / (hi - lo) * (c1 - c0); };
    (o.bands || []).forEach(function (b) { ctx.fillStyle = b.color; ctx.globalAlpha = b.alpha || 0.14; ctx.fillRect(X(b.x0), c0, X(b.x1) - X(b.x0), c1 - c0); ctx.globalAlpha = 1; });
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ticks.forEach(function (v) { ctx.strokeStyle = UI.css("--grid"); ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(ml, Y(v)); ctx.lineTo(W - mr, Y(v)); ctx.stroke(); ctx.fillStyle = muted; ctx.fillText(tf(v), ml - 6, Y(v)); });
    ctx.textAlign = "center"; ctx.textBaseline = "top";
    var xt = o.xticks; if (!xt) { var xs_ = niceStep((x1 - x0) / 5); if ((W - ml - mr) / ((x1 - x0) / xs_) < 34) xs_ *= 2; xt = []; for (var v = Math.ceil(x0 / xs_ - 1e-9) * xs_; v <= x1 + 1e-9; v += xs_) xt.push(+v.toPrecision(12)); }
    xt.forEach(function (v) { ctx.fillStyle = muted; ctx.fillText(minus(String(v)), X(v), c1 + 6); });
    if (o.xlabel) ctx.fillText(o.xlabel, (ml + W - mr) / 2, c1 + 21);
    var yz = Math.max(lo, Math.min(hi, 0)); ctx.strokeStyle = UI.css("--axis"); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(ml, Y(yz)); ctx.lineTo(W - mr, Y(yz)); ctx.stroke();
    ctx.save(); ctx.beginPath(); ctx.rect(ml - 1, c0 - 6, W - ml - mr + 2, c1 - c0 + 12); ctx.clip();
    fills.forEach(function (s) {
      [[1, s.l.pos || UI.css("--accent")], [-1, s.l.neg || UI.css("--teal")]].forEach(function (sg) {
        var p = s.p; ctx.fillStyle = sg[1]; ctx.globalAlpha = s.l.alpha || 0.2; ctx.beginPath(); ctx.moveTo(X(p[0][0]), Y(0));
        p.forEach(function (q) { ctx.lineTo(X(q[0]), Y(sg[0] > 0 ? Math.max(0, q[1]) : Math.min(0, q[1]))); });
        ctx.lineTo(X(p[p.length - 1][0]), Y(0)); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1; });
    });
    (o.vlines || []).forEach(function (l) { ctx.strokeStyle = l.color || UI.css("--axis"); ctx.lineWidth = l.lw || 1.4; ctx.setLineDash(l.dash || [4, 4]); ctx.beginPath(); ctx.moveTo(X(l.x), c0 - 4); ctx.lineTo(X(l.x), c1); ctx.stroke(); ctx.setLineDash([]); });
    (o.hlines || []).forEach(function (l) { ctx.strokeStyle = l.color || UI.css("--axis"); ctx.lineWidth = l.lw || 1.4; ctx.setLineDash(l.dash || [4, 4]); ctx.beginPath(); ctx.moveTo(ml, Y(l.y)); ctx.lineTo(W - mr, Y(l.y)); ctx.stroke(); ctx.setLineDash([]); });
    lines.forEach(function (s) {
      ctx.strokeStyle = s.l.color || ink; ctx.lineWidth = s.l.lw || 2.4; ctx.setLineDash(s.l.dash || []); ctx.lineJoin = "round"; ctx.beginPath();
      var pen = false; s.p.forEach(function (q) { if (!isFinite(q[1])) { pen = false; return; } if (pen) ctx.lineTo(X(q[0]), Y(q[1])); else { ctx.moveTo(X(q[0]), Y(q[1])); pen = true; } });
      ctx.stroke(); ctx.setLineDash([]);
    });
    ctx.restore();
    (o.dots || []).forEach(function (d) {
      var r = d.r || 5, px = X(d.x), py = Y(d.y); ctx.beginPath(); if (d.kind === "sq") ctx.rect(px - r, py - r, 2 * r, 2 * r); else ctx.arc(px, py, r, 0, 2 * Math.PI);
      ctx.fillStyle = d.kind === "ring" ? UI.css("--surface") : d.color || ink; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = d.kind === "ring" ? d.color || ink : UI.css("--surface"); ctx.stroke();
    });
    var LB = new Labels(ctx);
    (o.dots || []).forEach(function (d) { if (d.label) LB.put(d.label, X(d.x) + (d.at === "left" ? -10 : d.at === "right" ? 10 : 0), Y(d.y) + (d.at === "below" ? 16 : d.at === "left" || d.at === "right" ? 0 : -15), d.color || ink, d.at === "left" ? "right" : d.at === "right" ? "left" : "center", 12.5, d.force); });
    (o.vlines || []).forEach(function (l) { if (l.label) LB.put(l.label, Math.max(ml + 4, Math.min(W - mr - 4, X(l.x))), c0 + 4, l.color || muted, X(l.x) > W - mr - 50 ? "right" : X(l.x) < ml + 50 ? "left" : "center", 12.5); });
    (o.hlines || []).forEach(function (l) { if (l.label) LB.put(l.label, W - mr - 4, Y(l.y) - 9, l.color || muted, "right", 12.5); });
    if (o.ylabel) { var yl = o.ylabel + " (" + (e10 ? "×10" + sup(e10) + " " : "") + (o.unit || "") + ")"; if (!o.unit && !e10) yl = o.ylabel;
      ctx.save(); ctx.translate(13, (c0 + c1) / 2); ctx.rotate(-Math.PI / 2); ctx.fillStyle = muted; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = "12px IBM Plex Sans, system-ui, sans-serif"; ctx.fillText(yl, 0, 0); ctx.restore(); }
    return { ctx: ctx, W: W, H: H, X: X, Y: Y, ix: function (px) { return x0 + (px - ml) / (W - ml - mr) * (x1 - x0); }, iy: function (py) { return lo + (c1 - py) / (c1 - c0) * (hi - lo); }, c0: c0, c1: c1, ml: ml, mr: mr, lab: LB, lo: lo, hi: hi };
  }
  /* a handle drawn on a chart: a grip the student can drag */
  function grip(ctx, x, y, color, dir) {
    ctx.beginPath(); ctx.arc(x, y, 9, 0, 2 * Math.PI); ctx.fillStyle = color; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = UI.css("--surface"); ctx.stroke();
    ctx.strokeStyle = UI.css("--surface"); ctx.lineWidth = 1.6; ctx.beginPath();
    if (dir === "y") { ctx.moveTo(x - 3, y - 1.5); ctx.lineTo(x, y - 5); ctx.lineTo(x + 3, y - 1.5); ctx.moveTo(x - 3, y + 1.5); ctx.lineTo(x, y + 5); ctx.lineTo(x + 3, y + 1.5); }
    else { ctx.moveTo(x - 1.5, y - 3); ctx.lineTo(x - 5, y); ctx.lineTo(x - 1.5, y + 3); ctx.moveTo(x + 1.5, y - 3); ctx.lineTo(x + 5, y); ctx.lineTo(x + 1.5, y + 3); }
    ctx.stroke();
  }
  /* dragging on a canvas: hit(px, py) → an id or null; move(id, px, py). A touch that starts on a handle does not scroll the page. */
  function drag(cv, hit, move, end) {
    var cur = null;
    function pos(e) { var r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    cv.addEventListener("touchstart", function (e) { var tc = e.touches[0], r = cv.getBoundingClientRect(); if (hit(tc.clientX - r.left, tc.clientY - r.top) != null) e.preventDefault(); }, { passive: false });
    cv.addEventListener("pointerdown", function (e) { var p = pos(e); cur = hit(p[0], p[1]); if (cur != null) { try { cv.setPointerCapture(e.pointerId); } catch (x) {} e.preventDefault(); move(cur, p[0], p[1]); } });
    cv.addEventListener("pointermove", function (e) { var p = pos(e); if (cur != null) { move(cur, p[0], p[1]); e.preventDefault(); } else cv.style.cursor = hit(p[0], p[1]) != null ? "grab" : ""; });
    function up() { if (cur != null && end) end(cur); cur = null; }
    cv.addEventListener("pointerup", up); cv.addEventListener("pointercancel", up);
  }
  /* the bar drawn above a chart, on the chart's own x scale: wall, bar, load arrows, end load */
  function arrowH(ctx, x1, y, x2, color, lw) { var d = x2 > x1 ? 1 : -1; ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2 - d * 5, y); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x2, y); ctx.lineTo(x2 - d * 8, y - 4); ctx.lineTo(x2 - d * 8, y + 4); ctx.closePath(); ctx.fill(); }
  function wall(ctx, x, yc, half, side, ink) {
    ctx.strokeStyle = ink; ctx.lineWidth = 2.6; ctx.beginPath(); ctx.moveTo(x, yc - half); ctx.lineTo(x, yc + half); ctx.stroke();
    ctx.lineWidth = 1; for (var h = -half + 2; h < half; h += 8) { ctx.beginPath(); ctx.moveTo(x + side * 10, yc + h + 8); ctx.lineTo(x, yc + h); ctx.stroke(); }
  }
  function barSketch(g, B, yb, o) {
    o = o || {}; var ctx = g.ctx, ink = UI.css("--ink"), teal = UI.css("--teal"), acc = UI.css("--accent"), X = g.X, L = B.L;
    ctx.fillStyle = UI.css("--panel"); ctx.strokeStyle = ink; ctx.lineWidth = 1.6; ctx.fillRect(X(0), yb - 9, X(L) - X(0), 18); ctx.strokeRect(X(0), yb - 9, X(L) - X(0), 18);
    wall(ctx, X(0), yb, 24, -1, ink);
    var qm = 0, k; for (k = 0; k <= 20; k++) qm = Math.max(qm, Math.abs(B.q(k / 20 * L)));
    if (qm > 0) { for (k = 0; k < 14; k++) { var xa = (k + 0.5) / 14 * L, len = 26 * B.q(xa) / qm; if (Math.abs(len) < 2) continue; arrowH(ctx, X(xa) - len / 2, yb - 20, X(xa) + len / 2, teal, 1.5); }
      if (!o.noq) g.lab.put("q(x)", X(L * 0.5), yb - 35, teal, "center", 13, true); }
    if (B.P && !o.noP) { arrowH(ctx, X(L), yb, X(L) + Math.min(44, g.mr - 4), acc, 2.6); g.lab.put("P", X(L) + Math.min(30, g.mr - 12), yb - 14, acc, "center", 13, true); }
  }

  /* ---- small dense matrices (arrays of rows), for the Explorers of Weeks 3–7 ---- */
  function zeros(n, m) { var a = []; for (var i = 0; i < n; i++) { a.push([]); for (var j = 0; j < (m == null ? n : m); j++) a[i].push(0); } return a; }
  function mT(A) { return A[0].map(function (_, j) { return A.map(function (r) { return r[j]; }); }); }
  function mmul(A, B_) { return A.map(function (r) { return B_[0].map(function (_, j) { var s = 0; for (var k = 0; k < r.length; k++) s += r[k] * B_[k][j]; return s; }); }); }
  function mvec(A, x) { return A.map(function (r) { var s = 0; for (var k = 0; k < r.length; k++) s += r[k] * x[k]; return s; }); }
  function dot(a, b) { var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function sub2(A, idx) { return idx.map(function (i) { return idx.map(function (j) { return A[i][j]; }); }); }   /* rows and columns idx of A */
  function det(A) {
    var n = A.length, M = A.map(function (r) { return r.slice(); }), d = 1, i, j, k;
    for (k = 0; k < n; k++) { var p = k; for (i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[p][k])) p = i;
      if (M[p][k] === 0) return 0; if (p !== k) { var t_ = M[k]; M[k] = M[p]; M[p] = t_; d = -d; }
      d *= M[k][k]; for (i = k + 1; i < n; i++) { var f = M[i][k] / M[k][k]; for (j = k; j < n; j++) M[i][j] -= f * M[k][j]; } }
    return d;
  }
  /* symmetric eigenproblem by cyclic Jacobi: { val: ascending, vec: vec[k] is the unit eigenvector of val[k] } */
  function eigsym(A) {
    var n = A.length, a = A.map(function (r) { return r.slice(); }), V = zeros(n), i, j, k, sweep;
    for (i = 0; i < n; i++) V[i][i] = 1;
    for (sweep = 0; sweep < 100; sweep++) {
      var off = 0, dia = 0; for (i = 0; i < n; i++) { dia += a[i][i] * a[i][i]; for (j = i + 1; j < n; j++) off += a[i][j] * a[i][j]; }
      if (off <= 1e-30 * (dia + off) || off === 0) break;
      for (i = 0; i < n - 1; i++) for (j = i + 1; j < n; j++) {
        if (a[i][j] === 0) continue;
        var th = (a[j][j] - a[i][i]) / (2 * a[i][j]), t_ = (th >= 0 ? 1 : -1) / (Math.abs(th) + Math.sqrt(th * th + 1)), c = 1 / Math.sqrt(t_ * t_ + 1), s = t_ * c;
        for (k = 0; k < n; k++) { var aki = a[k][i], akj = a[k][j]; a[k][i] = c * aki - s * akj; a[k][j] = s * aki + c * akj; }
        for (k = 0; k < n; k++) { var aik = a[i][k], ajk = a[j][k]; a[i][k] = c * aik - s * ajk; a[j][k] = s * aik + c * ajk; }
        for (k = 0; k < n; k++) { var vki = V[k][i], vkj = V[k][j]; V[k][i] = c * vki - s * vkj; V[k][j] = s * vki + c * vkj; }
      }
    }
    var ord = []; for (i = 0; i < n; i++) ord.push(i); ord.sort(function (p, q) { return a[p][p] - a[q][q]; });
    return { val: ord.map(function (i) { return a[i][i]; }), vec: ord.map(function (i) { return V.map(function (r) { return r[i]; }); }) };
  }
  /* [A]{x} = λ[B]{x}, A symmetric, B symmetric positive definite: B = C Cᵀ, then C⁻¹ A C⁻ᵀ y = λ y.
     { val: ascending, vec: vec[k] with {x}ᵀ[B]{x} = 1 } */
  function geneig(A, B_) {
    var n = A.length, C = zeros(n), i, j, k, s;
    for (i = 0; i < n; i++) for (j = 0; j <= i; j++) { s = B_[i][j]; for (k = 0; k < j; k++) s -= C[i][k] * C[j][k]; if (i === j) { if (!(s > 0)) throw new Error("geneig: [B] is not positive definite"); C[i][i] = Math.sqrt(s); } else C[i][j] = s / C[j][j]; }
    function fsub(b) { var y = new Array(n); for (var i = 0; i < n; i++) { var s = b[i]; for (var k = 0; k < i; k++) s -= C[i][k] * y[k]; y[i] = s / C[i][i]; } return y; }
    function bsubT(b) { var y = new Array(n); for (var i = n - 1; i >= 0; i--) { var s = b[i]; for (var k = i + 1; k < n; k++) s -= C[k][i] * y[k]; y[i] = s / C[i][i]; } return y; }
    var W = mT(mT(A).map(fsub)).map(fsub);          /* C⁻¹ A C⁻ᵀ, column by column and then row by row */
    for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) W[i][j] = W[j][i] = 0.5 * (W[i][j] + W[j][i]);
    var e = eigsym(W); return { val: e.val, vec: e.vec.map(bsubT) };
  }
  /* Hermite shape functions of the two-node beam element, (3.19): hermite(L, x, d) → [N1, N2, N3, N4] or their d-th derivative */
  function hermite(L, x, d) {
    var s = x / L;
    if (!d) return [1 - 3 * s * s + 2 * s * s * s, x * (1 - 2 * s + s * s), 3 * s * s - 2 * s * s * s, x * (s * s - s)];
    if (d === 1) return [(-6 * s + 6 * s * s) / L, 1 - 4 * s + 3 * s * s, (6 * s - 6 * s * s) / L, 3 * s * s - 2 * s];
    if (d === 2) return [(-6 + 12 * s) / (L * L), (-4 + 6 * s) / L, (6 - 12 * s) / (L * L), (6 * s - 2) / L];
    if (d === 3) return [12 / (L * L * L), 6 / (L * L), -12 / (L * L * L), 6 / (L * L)];
    return [0, 0, 0, 0];
  }
  function kBeam(EI, L) { var a = EI / (L * L * L); return [[12 * a, 6 * L * a, -12 * a, 6 * L * a], [6 * L * a, 4 * L * L * a, -6 * L * a, 2 * L * L * a], [-12 * a, -6 * L * a, 12 * a, -6 * L * a], [6 * L * a, 2 * L * L * a, -6 * L * a, 4 * L * L * a]]; }

  /* ---- a drawing in x–y with equal scales (trusses, frames, a column): K.scene(cv, [x0, y0, x1, y1], { h | aspect, maxh, pad })
     returns { ctx, W, H, X, Y, s (px per unit), inv(px, py) → [x, y], lab } ---- */
  function scene(cv, box, o) {
    o = o || {}; var w0 = Math.max(240, Math.floor(cv.parentElement.clientWidth));
    var hh = o.h || Math.round(Math.min(o.maxh || 460, Math.max(w0 / (o.aspect || 1.6), 240)));
    var f = UI.fitCanvas(cv, w0 / hh, hh), ctx = f.ctx, W = f.w, H = f.h, pad = o.pad == null ? 34 : o.pad;
    ctx.clearRect(0, 0, W, H);
    var s = Math.min((W - 2 * pad) / (box[2] - box[0]), (H - 2 * pad) / (box[3] - box[1]));
    var ox = (W - s * (box[2] - box[0])) / 2 - s * box[0], oy = (H + s * (box[3] - box[1])) / 2 + s * box[1];
    return { ctx: ctx, W: W, H: H, s: s, X: function (x) { return ox + s * x; }, Y: function (y) { return oy - s * y; },
             inv: function (px, py) { return [(px - ox) / s, (oy - py) / s]; }, lab: new Labels(ctx) };
  }
  /* an arrow between two points in pixels */
  function arrow(ctx, x1, y1, x2, y2, color, lw, head) {
    var dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy); if (len < 0.5) return; var ux = dx / len, uy = dy / len, h = Math.min(head || 9, len);
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw || 2; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2 - ux * h * 0.6, y2 - uy * h * 0.6); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x2, y2); ctx.lineTo(x2 - ux * h - uy * h * 0.45, y2 - uy * h + ux * h * 0.45); ctx.lineTo(x2 - ux * h + uy * h * 0.45, y2 - uy * h - ux * h * 0.45); ctx.closePath(); ctx.fill();
  }
  /* a couple: an arc with an arrow head, counter-clockwise when ccw is true */
  function couple(ctx, x, y, r, ccw, color, lw) {
    var a0 = ccw ? Math.PI * 0.25 : -Math.PI * 0.25, a1 = ccw ? -Math.PI * 1.15 : Math.PI * 1.15;
    ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = lw || 2; ctx.beginPath(); ctx.arc(x, y, r, a0, a1, ccw); ctx.stroke();
    var ex = x + r * Math.cos(a1), ey = y + r * Math.sin(a1), tx = (ccw ? 1 : -1) * Math.sin(a1), ty = (ccw ? -1 : 1) * Math.cos(a1);
    ctx.beginPath(); ctx.moveTo(ex + tx * 8, ey + ty * 8); ctx.lineTo(ex - ty * 4.5, ey + tx * 4.5); ctx.lineTo(ex + ty * 4.5, ey - tx * 4.5); ctx.closePath(); ctx.fill();
  }
  /* a support at a point in pixels: "pin" (triangle), "roller" (triangle on wheels), "fixed" (hatched line across direction ang, radians) */
  function support(ctx, x, y, kind, ang) {
    var ink = UI.css("--ink"); ctx.save(); ctx.translate(x, y); ctx.rotate(ang || 0); ctx.strokeStyle = ink; ctx.fillStyle = UI.css("--panel"); ctx.lineWidth = 1.6;
    if (kind === "fixed") { ctx.lineWidth = 2.6; ctx.beginPath(); ctx.moveTo(-16, 0); ctx.lineTo(16, 0); ctx.stroke(); ctx.lineWidth = 1; for (var h = -14; h <= 14; h += 7) { ctx.beginPath(); ctx.moveTo(h, 0); ctx.lineTo(h - 6, 9); ctx.stroke(); } }
    else { ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-10, 15); ctx.lineTo(10, 15); ctx.closePath(); ctx.fill(); ctx.stroke();
      if (kind === "roller") { ctx.beginPath(); ctx.arc(-5, 19, 3.2, 0, 2 * Math.PI); ctx.moveTo(8.2, 19); ctx.arc(5, 19, 3.2, 0, 2 * Math.PI); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-14, 23.5); ctx.lineTo(14, 23.5); ctx.stroke(); }
      else { ctx.beginPath(); ctx.moveTo(-14, 15); ctx.lineTo(14, 15); ctx.stroke(); } }
    ctx.restore();
  }
  /* a matrix as a grid of cells: K.cells(host, M, { fmt, rows: [labels], cols: [labels], pick: fn(i, j), hit: [i, j] | fn(i, j) → bool, name }) */
  function cells(host, M, o) {
    o = o || {}; host = typeof host === "string" ? UI.$(host) : host; host.innerHTML = "";
    var wrap = UI.el("div", { class: "table-wrap" }), tb = UI.el("table", { class: "cells" }), fmt_ = o.fmt || function (v) { return num(v, 4); };
    if (o.name) tb.setAttribute("aria-label", o.name);
    if (o.cols) { var hr = UI.el("tr"); if (o.rows) hr.appendChild(UI.el("th")); o.cols.forEach(function (c) { var th = UI.el("th", { scope: "col" }); th.innerHTML = c; hr.appendChild(th); }); tb.appendChild(hr); }
    M.forEach(function (r, i) {
      var tr = UI.el("tr"); if (o.rows) { var th = UI.el("th", { scope: "row" }); th.innerHTML = o.rows[i]; tr.appendChild(th); }
      r.forEach(function (v, j) {
        var td = UI.el("td"); td.innerHTML = typeof v === "string" ? v : fmt_(v, i, j);
        var on = typeof o.hit === "function" ? o.hit(i, j) : o.hit && o.hit[0] === i && o.hit[1] === j; if (on) td.classList.add("hit");
        if (o.pick) { td.classList.add("pick"); td.tabIndex = 0; td.setAttribute("role", "button"); td.addEventListener("click", function () { o.pick(i, j); }); td.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); o.pick(i, j); } }); }
        tr.appendChild(td); });
      tb.appendChild(tr); });
    wrap.appendChild(tb); host.appendChild(wrap); return tb;
  }

  return { init: init, t: t, lang: function () { return lang; }, setLang: setLang, done: done, ticks: ticks, tabs: tabs,
           gauss: gauss, integ: integ, solve: solve, GL: GL, DEF: DEF, LOADS: LOADS, QNAME: QNAME, bar: bar,
           sup: sup, sub: sub, minus: minus, num: num, fix: fix, zero: zero, pct: pct, ro: ro, table: table, slider: slider,
           chart: chart, grip: grip, drag: drag, arrowH: arrowH, wall: wall, barSketch: barSketch, niceStep: niceStep,
           zeros: zeros, mT: mT, mmul: mmul, mvec: mvec, dot: dot, sub2: sub2, det: det, eigsym: eigsym, geneig: geneig, hermite: hermite, kBeam: kBeam,
           scene: scene, arrow: arrow, couple: couple, support: support, cells: cells };
})();
