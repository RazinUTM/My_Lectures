/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 7 (Columns I), one per idea, each in the notes section it belongs to:
     u7-ends  §3  end conditions -> buckled shape, l0 and the buckling load            (EC2 Figure 5.7, Eq. (7.1))
     u7-kl0   §4  beams at the ends -> k, clear height l and l0                        (Eqs (7.2) to (7.4))
     u7-lam   §5  l0 and the section -> slenderness ratio about each axis              (Eqs (7.5), (7.6))
     u7-lim   §6  axial force and moment ratio -> slenderness limit and the verdict    (Eqs (7.7) to (7.9))
   The framework is ../../shared/mini.js (what a definition holds is described there). The formulas are the
   ones of the notes and of the Column Lab (labs/column.html: fB, l0Braced, l0Unbraced, axisCalc);
   web/functest_mini.cjs checks these numbers against the Lab and against the worked lines of the notes.
   Starting values: §4 and §5 open on course notes Example 1 (column 275 x 350, storey 5.0 m, the worked line
   of §4); §6 opens on Worked Example 7.1 (250 x 300, C30/37, N_Ed = 1200 kN, moments 60 and 35 kN m). */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, PI = Math.PI;

  /* ------------------------------------------------------------------ §3: end conditions, l0 and N_cr */
  var A_FP = 4.493409;                                    // tan(a) = a: fixed at the base, pinned at the top
  function yFP(x) { return Math.sin(A_FP * x) - A_FP * Math.cos(A_FP * x) + A_FP * (1 - x); }
  var FPMAX = (function () { var m = 0, i; for (i = 0; i <= 200; i++) m = Math.max(m, Math.abs(yFP(i / 200))); return m; })();
  /* beta = l0/l; y(x): buckled shape for x = height/l (0 at the base), also outside 0..1 where the effective length
     reaches beyond the column; p: the two points of zero moment, in x; bot, top: how each end is drawn */
  var ENDS = {
    pp: { beta: 1, y: function (x) { return Math.sin(PI * x); }, p: [0, 1], bot: "pin", top: "pin", sway: false,
          name: ["Pinned · pinned", "Pinned · pinned"] },
    fp: { beta: 0.699, y: function (x) { return yFP(x) / FPMAX; }, p: [Math.atan(A_FP) / A_FP, 1], bot: "fix", top: "pin", sway: false,
          name: ["Fixed · pinned", "Fixed · pinned"] },
    fx: { beta: 0.5, y: function (x) { return (1 - Math.cos(2 * PI * x)) / 2; }, p: [0.25, 0.75], bot: "fix", top: "fix", sway: false,
          name: ["Fixed · fixed", "Fixed · fixed"] },
    fs: { beta: 1, y: function (x) { return (1 - Math.cos(PI * x)) / 2; }, p: [0.5, 1.5], bot: "fix", top: "slide", sway: true,
          name: ["Fixed · fixed, sways", "Fixed · fixed, sway"] },
    ff: { beta: 2, y: function (x) { return 1 - Math.cos(PI * x / 2); }, p: [-1, 1], bot: "fix", top: "free", sway: true,
          name: ["Fixed · free", "Fixed · free"] }
  };
  function support(g, kind, x, y, up) {                    // up = +1: the support is below the column end; -1: above
    var d = up;
    if (kind === "fix") { g.line(x - 20, y, x + 20, y, "ink thick"); for (var i = -2; i <= 2; i++) g.line(x + i * 8 + 4, y, x + i * 8 - 2, y + 7 * d, "mut"); }
    else if (kind === "pin") { g.poly([[x, y], [x - 9, y + 13 * d], [x + 9, y + 13 * d], [x, y]], "ink"); g.line(x - 15, y + 13 * d, x + 15, y + 13 * d, "ink"); }
    else if (kind === "slide") { g.line(x - 20, y, x + 20, y, "ink thick"); g.circle(x - 11, y + 5 * d, 3.5, "ring"); g.circle(x + 11, y + 5 * d, 3.5, "ring"); g.line(x - 24, y + 9.5 * d, x + 24, y + 9.5 * d, "mut"); }
  }
  RZMini.add("u7-ends", {
    title: ["End conditions, effective length and buckling load", "Keadaan hujung, effective length dan buckling load"],
    lead: ["Pick how the ends are held and change the height. Watch the two points of zero moment: l<sub>0</sub> is the distance between them, and N<sub>cr</sub> falls with its square.",
           "Pilih cara hujung column dipegang dan ubah ketinggiannya. Perhatikan dua titik zero moment: l<sub>0</sub> ialah jarak di antaranya, dan N<sub>cr</sub> menurun dengan kuasa duanya."],
    state: { c: "pp", l: 4 },
    controls: [
      { k: "c", type: "seg", label: ["Ends (base · top)", "Hujung (bawah · atas)"], opts: ["pp", "fp", "fx", "fs", "ff"].map(function (k) { return [k, ENDS[k].name]; }) },
      { k: "l", type: "range", label: ["Clear height l", "Clear height l"], min: 2, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var e = ENDS[s.c], l0 = e.beta * s.l; return { e: e, l0: l0, ratio: 16 / (l0 * l0) }; },
    out: function (s, r) {
      return [
        { sym: "l<sub>0</sub>", v: r.l0, d: 2, unit: "m", sub: "= " + fx(r.e.beta, r.e.beta === 0.699 ? 2 : 1) + " l" },
        { sym: "N<sub>cr</sub>", v: r.ratio, d: 2, unit: "×", sub: ["of a 4 m pin-ended column", "column pin-ended 4 m"] }
      ];
    },
    height: function (W) { return W < 380 ? 216 : 300; },
    draw: function (g, s, r, W, H) {
      var e = r.e, lo = Math.min(0, e.p[0]), hi = Math.max(1, e.p[1]), pad = W < 380 ? 20 : 26;
      var sc = (H - 2 * pad) / Math.max(8, (hi - lo) * s.l);              // px per metre: grows with l until the picture must shrink
      var span = (hi - lo) * s.l * sc, yTop = (H - span) / 2;            // y of x = hi
      var Y = function (x) { return yTop + (hi - x) * s.l * sc; };
      var cx = W * 0.4, amp = Math.min(38, W * 0.1), X = function (x) { return cx + amp * e.y(x); };
      g.line(cx, Y(0), cx, Y(1), "mut dash");                             // the column before it buckles
      var seg = function (a, b, cls) { var pts = [], n = 60, i; for (i = 0; i <= n; i++) { var x = a + (b - a) * i / n; pts.push([X(x), Y(x)]); } g.poly(pts, cls); };
      if (lo < 0) seg(lo, 0, "acc dash thin"); if (hi > 1) seg(1, hi, "acc dash thin");
      seg(0, 1, "acc");
      support(g, e.bot, cx, Y(0), 1);
      if (e.top !== "free") support(g, e.top, X(1), Y(1), -1);
      g.dim(cx - 46, Y(0), cx - 46, Y(1), "l = " + fx(s.l, 1) + " m", "mut", "l");
      var xd = cx + amp + 30;
      e.p.forEach(function (p) { g.line(X(p), Y(p), xd, Y(p), "gold dash thin"); g.circle(X(p), Y(p), 4.5, "dotgold"); });
      g.dim(xd, Y(e.p[1]), xd, Y(e.p[0]), "l₀ = " + fx(r.l0, 2) + " m", "acc");
      if (lo < 0 || hi > 1) g.text(xd + 7, (Y(e.p[0]) + Y(e.p[1])) / 2 + 20, g.L(["(reaches beyond", "(melepasi"]), "mu sm"), g.text(xd + 7, (Y(e.p[0]) + Y(e.p[1])) / 2 + 34, g.L(["the column)", "column)"]), "mu sm");
      if (e.sway) g.text(X(1) + 12, Y(1) - 8, "sway →", "mu sm");
    },
    note: function (s, r) {
      var e = r.e, k = fx(1 / (e.beta * e.beta), e.beta === 0.699 ? 1 : 2).replace(/\.00$/, "").replace(/(\.\d)0$/, "$1");
      var a = e.sway ? ["An end that can sway: l<sub>0</sub> is never shorter than l (unbraced, l<sub>0</sub> ≥ l). ", "Hujung yang boleh sway: l<sub>0</sub> tidak pernah lebih pendek daripada l (unbraced, l<sub>0</sub> ≥ l). "]
                     : ["Ends held in line: l<sub>0</sub> lies between 0.5l and l (braced). ", "Hujung kekal sebaris: l<sub>0</sub> berada di antara 0.5l dan l (braced). "];
      return [a[0] + "With the same height this column carries " + k + " × the buckling load of the pin-ended one.",
              a[1] + "Pada ketinggian yang sama, column ini membawa " + k + " × buckling load column pin-ended."];
    }
  });

  /* ------------------------------------------------------------------ §4: beams -> k -> l0 (one axis, k1 = k2) */
  var COL = { b: 275, H: 5000, bw: 250 };                 // course notes Example 1: column width, storey height, beam width
  function fB(k) { return isFinite(k) ? 1 + k / (0.45 + k) : 2; }
  function fU(k) { return isFinite(k) ? 1 + k / (1 + k) : 2; }
  function kl0(s) {
    var l = s.n ? COL.H - s.hb : COL.H, Kc = COL.b * Math.pow(s.h, 3) / 12 / l, Ib = COL.bw * Math.pow(s.hb, 3) / 12;
    var SKb = s.n * Ib / (s.L * 1000), kraw = s.n ? Kc / (2 * SKb) : Infinity, k = Math.max(0.1, kraw), l0, ta = 0, tb = 0;
    if (s.brace === "braced") l0 = 0.5 * l * fB(k);                                   // (7.2) with k1 = k2
    else { ta = isFinite(k) ? Math.sqrt(1 + 5 * k) : Infinity; tb = fU(k) * fU(k); l0 = l * Math.max(ta, tb); }   // (7.3) with k1 = k2
    return { l: l, Kc: Kc, SKb: SKb, kraw: kraw, k: k, l0: l0, ta: ta, tb: tb };
  }
  RZMini.add("u7-kl0", {
    title: ["Beams, k and l<sub>0</sub>", "Beam, k dan l<sub>0</sub>"],
    lead: ["Column 275 × 350 in a 5.0 m storey, with the same beams (250 wide) at both floors, so k<sub>1</sub> = k<sub>2</sub> = k. Change the beams and watch k, the clear height l and l<sub>0</sub>.",
           "Column 275 × 350 dalam tingkat 5.0 m, dengan beam yang sama (lebar 250) di kedua-dua lantai, maka k<sub>1</sub> = k<sub>2</sub> = k. Ubah beam dan perhatikan k, clear height l dan l<sub>0</sub>."],
    state: { brace: "braced", n: 2, hb: 500, L: 6, h: 350 },
    controls: [
      { k: "brace", type: "seg", label: ["Frame", "Frame"], opts: [["braced", ["Braced", "Braced"]], ["unbraced", ["Unbraced", "Unbraced"]]] },
      { k: "n", type: "seg", label: ["Beams at each floor", "Beam pada setiap lantai"], opts: [[0, ["None", "Tiada"]], [1, ["One side", "Satu sisi"]], [2, ["Both sides", "Dua sisi"]]] },
      { k: "hb", type: "range", label: ["Beam depth", "Kedalaman beam"], min: 300, max: 900, step: 25, unit: "mm", show: function (s) { return s.n > 0; } },
      { k: "L", type: "range", label: ["Beam span", "Span beam"], min: 3, max: 10, step: 0.5, unit: "m", d: 1, show: function (s) { return s.n > 0; } },
      { k: "h", type: "range", label: ["Column depth h (in this plane)", "Kedalaman column h (dalam satah ini)"], min: 200, max: 600, step: 25, unit: "mm" }
    ],
    calc: kl0,
    out: function (s, r) {
      var ks = !s.n ? ["no beam", "tiada beam"] : r.kraw < 0.1 ? ["(7.4) gives " + fx(r.kraw, 3) + ": raised to 0.1", "(7.4) memberi " + fx(r.kraw, 3) + ": dinaikkan ke 0.1"] : ["(7.4)", "(7.4)"];
      return [
        { sym: "k", v: r.k, d: 3, sub: ks },
        { sym: "l", v: r.l, d: 0, unit: "mm", sub: s.n ? "= 5000 − " + s.hb : "= H" },
        { sym: "l<sub>0</sub>", v: r.l0, d: 0, unit: isFinite(r.l0) ? "mm" : "", sub: isFinite(r.l0) ? "= " + fx(r.l0 / r.l, 2) + " l" : ["a mechanism", "mekanisme"] }
      ];
    },
    height: function (W) { return W < 380 ? 216 : 280; },
    draw: function (g, s, r, W, H) {
      var sc = (H - 74) / COL.H, y0 = 24, y1 = y0 + COL.H * sc, hb = s.n ? s.hb * sc : 0, cw = Math.max(8, s.h * sc * 1.3);
      var narrow = W < 380, cx = narrow ? W * 0.36 : W * 0.38, half = Math.min(cx - 10, narrow ? 96 : 150), bl = Math.max(26, half * (0.35 + 0.65 * (s.L - 3) / 7));
      var sway = s.brace === "unbraced" ? 14 : 0;
      [y0, y1].forEach(function (y, i) {                                   // the two floors: beams, their depth to scale
        var dx = i === 0 ? sway : 0;
        if (s.n >= 1) g.rect(cx - cw / 2 - bl + dx, y, bl, hb, "conc");
        if (s.n >= 2) g.rect(cx + cw / 2 + dx, y, bl, hb, "conc");
        if (!s.n) g.line(cx - half + dx, y, cx + half + dx, y, "mut dash");
      });
      var yt = y0 + hb, yb = y1;                                           // the clear height: soffit of the upper beams to the lower floor
      g.poly([[cx - cw / 2 + sway, y0 - 14], [cx - cw / 2 + sway, yt], [cx - cw / 2, yb], [cx - cw / 2, yb + hb + 12]], "colm");
      g.poly([[cx + cw / 2 + sway, y0 - 14], [cx + cw / 2 + sway, yt], [cx + cw / 2, yb], [cx + cw / 2, yb + hb + 12]], "colm");
      /* buckled shape, schematic: between the ideal shapes, by how far l0/l is from them */
      var beta = isFinite(r.l0) ? r.l0 / r.l : 3, pts = [], i, amp = 13;
      for (i = 0; i <= 50; i++) {
        var x = i / 50, y;
        if (s.brace === "braced") { var w = Math.min(1, Math.max(0, (1 - beta) / 0.5)); y = (1 - w) * Math.sin(PI * x) + w * (1 - Math.cos(2 * PI * x)) / 2; pts.push([cx + amp * y, yb - x * (yb - yt)]); }
        else { var u = Math.min(1, 1 / beta); y = u * (1 - Math.cos(PI * x)) / 2 + (1 - u) * x; pts.push([cx + sway * y + (1 - u) * 0, yb - x * (yb - yt)]); }
      }
      g.poly(pts, "acc");
      var xr = cx + half + (narrow ? 16 : 26);
      g.dim(xr, yt, xr, yb, narrow ? "l" : "l = " + fx(r.l, 0), "mut");
      var xo = xr + (narrow ? 30 : 86), mid = (yt + yb) / 2, len = isFinite(r.l0) ? r.l0 * sc : 1e4, top = Math.max(4, mid - len / 2), bot = Math.min(H - 4, mid + len / 2), cut = len / 2 > mid - 4;
      g.line(xo, top, xo, bot, "acc thick");
      if (!cut) { g.line(xo - 5, top, xo + 5, top, "acc"); g.line(xo - 5, bot, xo + 5, bot, "acc"); }
      else { g.poly([[xo - 5, top + 7], [xo, top], [xo + 5, top + 7]], "acc"); g.poly([[xo - 5, bot - 7], [xo, bot], [xo + 5, bot - 7]], "acc"); }
      g.text(xo + 8, mid + 4, narrow ? "l₀" : "l₀ = " + fx(r.l0, 0), "ac");
      if (s.n && !narrow) g.text(cx - cw / 2 - 8, Math.min(H - 5, yb + hb + 14), g.L(["beam ", "beam "]) + COL.bw + " × " + s.hb + ", " + fx(s.L, 1) + " m", "mu sm", "e");
      if (sway) g.text(cx + cw / 2 + sway + 8, y0 - 6, "sway →", "mu sm");
    },
    note: function (s, r) {
      if (!s.n) return s.brace === "braced"
        ? ["No beam: nothing holds the ends against rotation, so k = ∞ and l<sub>0</sub> = l, the pin-ended column. The clear height is the full storey.", "Tiada beam: tiada apa yang menahan hujung daripada berputar, maka k = ∞ dan l<sub>0</sub> = l, iaitu column pin-ended. Clear height ialah keseluruhan tingkat."]
        : ["No beam and a frame that sways: nothing holds the column, l<sub>0</sub> = ∞. An unbraced column needs stiff beams.", "Tiada beam dan frame yang sway: tiada apa yang menahan column, l<sub>0</sub> = ∞. Column unbraced memerlukan beam yang kaku."];
      var tail = s.brace === "unbraced" ? [" Unbraced: the " + (r.ta >= r.tb ? "first" : "second") + " term of (7.3) governs, and l<sub>0</sub> is longer than l.", " Unbraced: sebutan " + (r.ta >= r.tb ? "pertama" : "kedua") + " dalam (7.3) menentukan, dan l<sub>0</sub> lebih panjang daripada l."] : ["", ""];
      if (r.kraw < 0.1) return ["The beams are much stiffer than the column: k stays at its floor of 0.1. Deeper beams now shorten l<sub>0</sub> only through the clear height l." + tail[0],
                                "Beam jauh lebih kaku daripada column: k kekal pada had minimum 0.1. Beam yang lebih dalam kini memendekkan l<sub>0</sub> hanya melalui clear height l." + tail[1]];
      return ["k = (I/l)<sub>column</sub>/Σ2(I/l)<sub>beam</sub> = " + fx(r.Kc / 1e5, 2) + "/(2 × " + fx(r.SKb / 1e5, 2) + "), in 10⁵ mm³. Deeper, shorter or more beams lower k and shorten l<sub>0</sub>; a deeper column raises k." + tail[0],
              "k = (I/l)<sub>column</sub>/Σ2(I/l)<sub>beam</sub> = " + fx(r.Kc / 1e5, 2) + "/(2 × " + fx(r.SKb / 1e5, 2) + "), dalam 10⁵ mm³. Beam yang lebih dalam, lebih pendek atau lebih banyak merendahkan k dan memendekkan l<sub>0</sub>; column yang lebih dalam menaikkan k." + tail[1]];
    }
  });

  /* ------------------------------------------------------------------ §5: slenderness ratio about each axis */
  RZMini.add("u7-lam", {
    title: ["Slenderness ratio about each axis", "Slenderness ratio pada setiap paksi"],
    lead: ["One effective length, two axes. Change l<sub>0</sub> and the section: about which axis is the column more slender?",
           "Satu effective length, dua paksi. Ubah l<sub>0</sub> dan keratan: pada paksi manakah column lebih slender?"],
    state: { l0: 2795, b: 275, h: 350 },
    controls: [
      { k: "l0", type: "range", label: ["Effective length l<sub>0</sub>", "Effective length l<sub>0</sub>"], min: 2000, max: 8000, step: 5, unit: "mm" },
      { k: "b", type: "range", label: ["Width b", "Lebar b"], min: 200, max: 600, step: 25, unit: "mm" },
      { k: "h", type: "range", label: ["Depth h", "Kedalaman h"], min: 200, max: 800, step: 25, unit: "mm" }
    ],
    calc: function (s) { var iz = s.h / Math.sqrt(12), iy = s.b / Math.sqrt(12); return { iz: iz, iy: iy, lz: s.l0 / iz, ly: s.l0 / iy }; },
    out: function (s, r) {
      return [
        { sym: ["λ about z", "λ pada paksi z"], v: r.lz, d: 1, sub: "i = h/√12 = " + fx(r.iz, 1) + " mm" },
        { sym: ["λ about y", "λ pada paksi y"], v: r.ly, d: 1, sub: "i = b/√12 = " + fx(r.iy, 1) + " mm" }
      ];
    },
    height: function (W) { return W < 380 ? 176 : 220; },
    draw: function (g, s, r, W, H) {
      var box = Math.min(H - 56, W * 0.34), sc = box / 800, bw = s.b * sc, hh = s.h * sc, cx = 60 + box * 0.75 / 2, cy = H / 2 + 4;
      g.rect(cx - bw / 2, cy - hh / 2, bw, hh, "conc");
      g.line(cx - bw / 2 - 14, cy, cx + bw / 2 + 14, cy, "mut dash"); g.text(cx + bw / 2 + 17, cy + 4, "z", "mu");
      g.line(cx, cy - hh / 2 - 12, cx, cy + hh / 2 + 12, "mut dash"); g.text(cx + 4, cy - hh / 2 - 12, "y", "mu");
      g.text(cx, cy + hh / 2 + 26, "b = " + s.b, "mu sm", "m"); g.text(cx - bw / 2 - 18, cy - 5, "h =", "mu sm", "e"); g.text(cx - bw / 2 - 18, cy + 10, String(s.h), "mu sm", "e");
      var x0 = cx + box * 0.75 / 2 + 34, x1 = W - 52, top = Math.max(r.lz, r.ly, 60), bar = function (y, v, lab) {
        g.text(x0, y - 6, lab, "mu sm"); g.rect(x0, y, x1 - x0, 14, "track"); g.rect(x0, y, (x1 - x0) * v / top, 14, v === Math.max(r.lz, r.ly) ? "baracc" : "barmut"); g.text(x1 + 6, y + 12, fx(v, 1), "num"); };
      bar(cy - 44, r.lz, g.L(["about z: l₀ ÷ 0.289h", "paksi z: l₀ ÷ 0.289h"]));
      bar(cy + 22, r.ly, g.L(["about y: l₀ ÷ 0.289b", "paksi y: l₀ ÷ 0.289b"]));
    },
    note: function (s, r) {
      var wall = s.h > 4 * s.b || s.b > 4 * s.h ? [" With one side more than 4 times the other, EC2 5.3.1(7) treats the member as a wall.", " Dengan satu sisi melebihi 4 kali sisi yang lain, EC2 5.3.1(7) menganggap anggota ini sebagai wall."] : ["", ""];
      if (s.b === s.h) return ["A square section: the same i and the same λ about both axes (for the same l<sub>0</sub>).", "Keratan segi empat sama: i dan λ adalah sama pada kedua-dua paksi (bagi l<sub>0</sub> yang sama)."];
      var ax = s.b < s.h ? "y" : "z", sd = s.b < s.h ? "b" : "h";
      return ["The column is more slender about " + ax + ": the shorter side " + sd + " gives the smaller i. λ grows in step with l<sub>0</sub>; a thicker section lowers it. Check both axes." + wall[0],
              "Column lebih slender pada paksi " + ax + ": sisi yang lebih pendek, " + sd + ", memberi i yang lebih kecil. λ bertambah seiring dengan l<sub>0</sub>; keratan yang lebih tebal merendahkannya. Semak kedua-dua paksi." + wall[1]];
    }
  });

  /* ------------------------------------------------------------------ §6: slenderness limit and the verdict */
  var WE = { Ac: 250 * 300, fcd: 17.0 };                  // Worked Example 7.1: 250 x 300, C30/37 (f_cd = 0.567 x 30)
  RZMini.add("u7-lim", {
    title: ["Slenderness limit: short or slender?", "Slenderness limit: short atau slender?"],
    lead: ["Column 250 × 300, C30/37, A = 0.7, B = 1.1 (Worked Example 7.1, about z). Change the axial force, the ratio of the end moments and the column’s λ: when does it cross the limit?",
           "Column 250 × 300, C30/37, A = 0.7, B = 1.1 (Worked Example 7.1, pada paksi z). Ubah axial force, nisbah end moment dan λ column: bilakah ia melepasi had?"],
    state: { N: 1200, rm: -0.58, lam: 36.8 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 150, max: 1500, step: 25, unit: "kN" },
      { k: "rm", type: "range", label: ["Moment ratio r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>", "Nisbah moment r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>"], min: -1, max: 1, step: 0.01, d: 2 },
      { k: "lam", type: "range", label: ["Slenderness of the column, λ", "Slenderness column, λ"], min: 10, max: 100, step: 0.1, d: 1 }
    ],
    calc: function (s) { var n = s.N * 1000 / (WE.Ac * WE.fcd), C = 1.7 - s.rm, lim = 20 * 0.7 * 1.1 * C / Math.sqrt(n); return { n: n, C: C, lim: lim, slender: s.lam > lim }; },
    out: function (s, r) {
      return [
        { sym: "n", v: r.n, d: 3, sub: "N<sub>Ed</sub>/(A<sub>c</sub>f<sub>cd</sub>)" },
        { sym: "C", v: r.C, d: 2, sub: "1.7 − r<sub>m</sub>" },
        { sym: "λ<sub>lim</sub>", v: r.lim, d: 1, sub: "15.4 C/√n" },
        { sym: ["Verdict", "Keputusan"], v: r.slender ? "Slender" : "Non-slender", tone: r.slender ? "bad" : "good", sub: "λ = " + fx(s.lam, 1) + (r.slender ? " > " : " ≤ ") + fx(r.lim, 1) }
      ];
    },
    height: function (W) { return W < 380 ? 236 : 210; },
    draw: function (g, s, r, W, H) {
      var narrow = W < 380, a = 30;
      /* left: the column and its first-order moment diagram, M02 at the top, M01 = rm M02 at the bottom */
      var cx = narrow ? 58 : 76, yt = narrow ? 16 : 30, yb = narrow ? 92 : H - 34;
      g.line(cx, yt, cx, yb, "ink thick");
      g.poly([[cx, yt], [cx + a, yt], [cx + a * s.rm, yb], [cx, yb], [cx, yt]], "mdiag");
      g.text(cx + a + 5, yt + 4, "M₀₂", "mu sm"); g.text(cx + a * s.rm + (s.rm < 0 ? -5 : 5), yb + 4, "M₀₁", "mu sm", s.rm < 0 ? "e" : "s");
      g.text(cx, yb + 22, g.L(s.rm > 0 ? ["single curvature", "single curvature"] : s.rm < 0 ? ["double curvature", "double curvature"] : ["M₀₁ = 0", "M₀₁ = 0"]), "mu sm", "m");
      /* right (below on a phone): the scale of λ with the limit */
      var x0 = narrow ? 14 : cx + 120, x1 = W - 18, y = narrow ? H - 62 : H / 2 - 8, top = Math.max(100, Math.ceil(r.lim / 20) * 20 + 20), X = function (v) { return x0 + (x1 - x0) * Math.min(v, top) / top; };
      g.rect(x0, y, X(r.lim) - x0, 16, "zgood"); g.rect(X(r.lim), y, x1 - X(r.lim), 16, "zbad");
      for (var v = 0; v <= top; v += 20) { g.line(X(v), y + 16, X(v), y + 21, "mut"); g.text(X(v), y + 34, String(v), "mu sm", "m"); }
      g.line(X(r.lim), y - 8, X(r.lim), y + 20, "ink thick");
      var nearEdge = X(r.lim) > x1 - 70;
      g.text(X(r.lim) + (nearEdge ? -5 : 5), y - 26, "λlim = " + fx(r.lim, 1), "num", nearEdge ? "e" : "s");
      g.text(x0 + 4, y - 6, g.L(["non-slender", "non-slender"]), "good sm"); if (X(r.lim) < x1 - 56) g.text(x1 - 2, y - 6, "slender", "bad sm", "e");
      g.circle(X(s.lam), y + 8, 6.5, r.slender ? "dotbad" : "dotgood");
      g.text(X(s.lam), y + 52, "λ = " + fx(s.lam, 1), "num", X(s.lam) > x1 - 40 ? "e" : X(s.lam) < x0 + 40 ? "s" : "m");
    },
    note: function (s, r) {
      var c = s.rm < 0 ? ["Double curvature (r<sub>m</sub> negative): the deflection stays small, C = " + fx(r.C, 2) + " is above 1.7 and the limit rises.", "Double curvature (r<sub>m</sub> negatif): deflection kekal kecil, C = " + fx(r.C, 2) + " melebihi 1.7 dan had meningkat."]
                       : s.rm > 0 ? ["Single curvature (r<sub>m</sub> positive): the column bulges most, C = " + fx(r.C, 2) + " is below 1.7 and the limit falls.", "Single curvature (r<sub>m</sub> positif): column paling melengkung, C = " + fx(r.C, 2) + " kurang daripada 1.7 dan had menurun."]
                       : ["M<sub>01</sub> = 0: C = 1.7.", "M<sub>01</sub> = 0: C = 1.7."];
      return [c[0] + " A larger N<sub>Ed</sub> raises n, and the limit falls with 1/√n: the harder the column is pushed, the sooner it counts as slender.",
              c[1] + " N<sub>Ed</sub> yang lebih besar menaikkan n, dan had menurun dengan 1/√n: semakin kuat column ditekan, semakin awal ia dikira slender."];
    }
  });
})();
