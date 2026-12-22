/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Beam Element (Week 3), in §1, §2 and §4 to §6 of the notes (§3 is the derivation with two
   integrations by parts: no variable to move):
     bm-exact    §1  P, q and a section x of Worked Example 3.1 -> w, M, V there and the two reactions            (Eq. (3.52))
     bm-hermite  §2  a point x/L in one element over the cantilever -> N_1 ... N_4, N_1 + N_3, w = N_i d_i against
                     the exact w                                                                                   (Eqs (3.18), (3.19))
     bm-load     §4  a uniform load or a point load at a on an element -> the four equivalent nodal loads and the
                     two checks of the notes                                                                       (Eq. (3.45))
     bm-assem    §5  two elements of lengths L_1, L_2 -> K_33, K_34, K_44 at the shared node                        (Eq. (3.48))
     bm-recover  §6  the cantilever with 1, 2, 4 or 8 elements -> EI d^2w/dx^2 and EI d^3w/dx^3 at the wall against
                     the end forces b_2 and b_1                                                                    (Eqs (3.65), (3.66))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Signs of the notes: w, q and P
   positive upward, M sagging, V = dM/dx, rotation and couples positive anticlockwise. Fixed and said on the page:
   the cantilever of Worked Example 3.1, EI = 26 660 kN m², L = 4 m. bm-recover assembles and solves the elements in
   the browser; it does not use the exact solution. src/tools/functest_mini.cjs checks the numbers against the notes
   (−2.101 and −6.402 × 10⁻³ m, −14 kN m, 13 kN and 36 kN m; N_2 = L/8; −2, −0.67, −2, 0.67; 8.00, 0, 10.66 × 10⁴;
   −35.33 and −33.33 kN m, 11 kN) and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, EI = 26660, LB = 4;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrowV(g, x, yTail, yTip, cls) { var s = yTip > yTail ? 1 : -1; g.line(x, yTail, x, yTip - 2 * s, cls || "acc"); g.poly([[x - 4, yTip - 8 * s], [x, yTip - s], [x + 4, yTip - 8 * s]], cls || "acc"); }
  function couple(g, cx, cy, ccw, cls) {
    g.path("M" + (cx - 11) + "," + (cy + 3) + " A 11.5 11.5 0 1 1 " + (cx + 11) + "," + (cy + 3), cls || "acc");
    var x = ccw ? cx - 11 : cx + 11; g.poly([[x - 4.5, cy - 3], [x, cy + 5], [x + 4.5, cy - 3]], cls || "acc");
  }
  function herm(t, L) { return [1 - 3 * t * t + 2 * t * t * t, L * (t - 2 * t * t + t * t * t), 3 * t * t - 2 * t * t * t, L * (-t * t + t * t * t)]; }
  /* the exact cantilever: fixed at x = 0, uniform q and a tip load P (both positive upward) */
  function cant(P, q) {
    return { M: function (x) { return P * (LB - x) + q * (LB - x) * (LB - x) / 2; }, V: function (x) { return -P - q * (LB - x); },
             w: function (x) { return (P * (LB * x * x / 2 - x * x * x / 6) + q * (LB * LB * x * x / 4 - LB * x * x * x / 6 + x * x * x * x / 24)) / EI; },
             th: function (x) { return (P * (LB * x - x * x / 2) + q * (LB * LB * x / 2 - LB * x * x / 2 + x * x * x / 6)) / EI; } };
  }

  /* ------------------------------------------------------------------ §1: the exact solution */
  RZMini.add("bm-exact", {
    title: ["The exact cantilever, at any section", "Cantilever tepat, pada sebarang keratan"],
    lead: ["The cantilever of Worked Example 3.1: EI = 26 660 kN m², L = 4 m, fixed at x = 0. Loads are positive upward, so a downward load is negative. Change P and q, and move the section x.",
           "Cantilever dalam Worked Example 3.1: EI = 26 660 kN m², L = 4 m, fixed pada x = 0. Load positif ke atas, jadi load ke bawah bernilai negatif. Ubah P dan q, dan gerakkan keratan x."],
    state: { P: -5, q: -2, x: 2 },
    controls: [
      { k: "x", type: "range", label: ["Section x", "Keratan x"], min: 0, max: 4, step: 0.25, unit: "m", d: 2 },
      { k: "P", type: "range", label: ["Tip load P", "Tip load P"], min: -10, max: 0, step: 1, unit: "kN" },
      { k: "q", type: "range", label: ["Uniform load q", "Load seragam q"], min: -4, max: 0, step: 0.5, unit: "kN/m", d: 1 }
    ],
    calc: function (s) { var c = cant(s.P, s.q); c.wx = 1e3 * c.w(s.x); c.Mx = c.M(s.x); c.Vx = c.V(s.x); c.B1 = c.V(0); c.B2 = -c.M(0); c.wL = 1e3 * c.w(LB); return c; },
    out: function (s, r) {
      return [
        { sym: "w(x)", v: r.wx, d: 3, unit: "× 10<sup>−3</sup> m", sub: ["at x = " + fx(s.x, 2) + " m", "pada x = " + fx(s.x, 2) + " m"] },
        { sym: "M(x)", v: r.Mx, d: 2, unit: "kN m", sub: ["= EI d²w/dx², sagging positive", "= EI d²w/dx², sagging positif"] },
        { sym: "V(x)", v: r.Vx, d: 2, unit: "kN", sub: "= dM/dx" },
        { sym: "B<sub>1</sub> · B<sub>2</sub>", v: sg(r.B1, 2) + " · " + sg(r.B2, 2), unit: "kN · kN m", sub: ["the reactions: V(0) and −M(0)", "reaction: V(0) dan −M(0)"] }
      ];
    },
    height: function (W) { return 232; },
    draw: function (g, s, r, W, H) {
      var x0 = 50, x1 = W - 70, wa = 26, ma = 122, hp = 74, c = [], m = [[0, 0]], i, xs = x0 + (x1 - x0) * s.x / LB, x;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function YW(w) { return wa - hp * w / 14; } function YM(M) { return ma - hp * M / 80; }
      g.line(x0, wa, x1, wa, "mut"); g.line(x0, wa - 12, x0, wa + 16, "ink thick");
      for (i = 0; i <= 40; i++) { x = LB * i / 40; c.push([X(x), YW(1e3 * r.w(x))]); m.push([X(x), YM(r.M(x))]); }
      m[0] = [x0, ma]; m.push([x1, ma]); g.poly(m, "mdiag"); g.line(x0, ma, x1, ma, "mut"); g.poly(c, "acc");
      g.text(x1 + 6, YW(r.wL) + 4, sg(r.wL, 3), "ac"); g.text(x1 + 6, YW(r.wL) + 18, "× 10⁻³ m", "mu sm"); g.text(x1 - 4, wa - 8, "w(x)", "mu sm", "e");
      g.text(x0 - 6, YM(r.M(0)) + 4, sg(r.M(0), 1), "num", "e"); g.text(x1 - 4, ma - 8, "M(x), kN m", "mu sm", "e");
      g.line(xs, wa - 8, xs, ma + hp, "gold dash"); g.circle(xs, YW(r.wx), 4.5, "dotgold"); g.circle(xs, YM(r.Mx), 4.5, "dotgold");
      if (xs > x0 + 52) g.text(x0, H - 8, "0", "mu sm", "m"); if (xs < x1 - 70) g.text(x1, H - 8, "4 m", "mu sm", "m"); g.text(Math.min(x1 - 30, Math.max(x0 + 30, xs)), H - 8, "x = " + fx(s.x, 2), "num", "m");
    },
    note: function (s, r) {
      if (s.P === 0 && s.q === 0) return ["No load: no moment, no shear and no deflection. Give the beam a load.", "Tiada load: tiada moment, tiada shear dan tiada deflection. Berikan load kepada beam."];
      return ["M at a section is the moment of the loads to its right, P(L − x) + q(L − x)²/2, so it is largest at the wall and zero at the free tip; V is its slope. The two things the wall must supply are the natural quantities there: B<sub>1</sub> = V(0) = " + sg(r.B1, 2) + " kN and B<sub>2</sub> = −M(0) = " + sg(r.B2, 2) + " kN m" + (s.P === -5 && s.q === -2 ? ", the 13 kN and 36 kN m of the worked example." : "."),
              "M pada satu keratan ialah moment bagi load di sebelah kanannya, P(L − x) + q(L − x)²/2, jadi ia paling besar di dinding dan sifar di hujung bebas; V ialah slope-nya. Dua perkara yang mesti dibekalkan oleh dinding ialah natural quantity di situ: B<sub>1</sub> = V(0) = " + sg(r.B1, 2) + " kN dan B<sub>2</sub> = −M(0) = " + sg(r.B2, 2) + " kN m" + (s.P === -5 && s.q === -2 ? ", iaitu 13 kN dan 36 kN m dalam worked example." : ".")];
    }
  });

  /* ------------------------------------------------------------------ §2: the Hermite shape functions */
  var CW = cant(-5, -2), DH = [0, 0, CW.w(LB), CW.th(LB)];
  RZMini.add("bm-hermite", {
    title: ["Four shape functions at a point", "Empat shape function pada satu titik"],
    lead: ["One element over the whole cantilever of the worked example (L = 4 m), with the exact deflection and rotation at its nodes: 0 and 0 at the wall, −6.402 × 10<sup>−3</sup> m and −2.301 × 10<sup>−3</sup> rad at the tip. Move the point, and choose which N<sub>i</sub> to see in colour.",
           "Satu element bagi seluruh cantilever dalam worked example (L = 4 m), dengan deflection dan rotation tepat pada node-nya: 0 dan 0 di dinding, −6.402 × 10<sup>−3</sup> m dan −2.301 × 10<sup>−3</sup> rad di hujung. Gerakkan titik, dan pilih N<sub>i</sub> yang mahu dilihat dalam warna."],
    state: { t: 0.5, i: 2 },
    controls: [
      { k: "i", type: "seg", label: ["Shape function in colour", "Shape function dalam warna"], opts: [[1, "N₁"], [2, "N₂"], [3, "N₃"], [4, "N₄"]] },
      { k: "t", type: "range", label: ["Point x/L", "Titik x/L"], min: 0, max: 1, step: 0.05, d: 2 }
    ],
    calc: function (s) {
      var N = herm(s.t, LB), w = 0, j; for (j = 0; j < 4; j++) w += N[j] * DH[j];
      return { N: N, w: 1e3 * w, ex: 1e3 * CW.w(s.t * LB) };
    },
    out: function (s, r) {
      var same = Math.abs(r.w - r.ex) < 5e-4;
      return [
        { sym: "N<sub>1</sub> · N<sub>2</sub> · N<sub>3</sub> · N<sub>4</sub>", v: r.N.map(function (v) { return sg(v, 3); }).join(" · "), sub: ["N<sub>2</sub> and N<sub>4</sub> in m, for L = 4 m", "N<sub>2</sub> dan N<sub>4</sub> dalam m, bagi L = 4 m"] },
        { sym: "N<sub>1</sub> + N<sub>3</sub>", v: r.N[0] + r.N[2], d: 3, tone: "good", sub: ["1 at every point", "1 pada setiap titik"] },
        { sym: "w = ΣN<sub>i</sub>d<sub>i</sub>", v: r.w, d: 3, unit: "× 10<sup>−3</sup> m", sub: ["the element’s value", "nilai daripada element"] },
        { sym: ["Exact w", "w tepat"], v: r.ex, d: 3, unit: "× 10<sup>−3</sup> m", tone: same ? "good" : "", sub: same ? ["equal: this point is a node", "sama: titik ini ialah node"] : ["the cubic is " + fx(100 * (r.ex - r.w) / r.ex, 1) + "% short here", "cubic ini kurang " + fx(100 * (r.ex - r.w) / r.ex, 1) + "% di sini"] }
      ];
    },
    height: function (W) { return 236; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, x1 = W - 40, na = 24, nb = 92, wa = 128, hp = 70, j, i, t, c, xs = x0 + (x1 - x0) * s.t, sel = +s.i - 1;
      function X(t) { return x0 + (x1 - x0) * t; } function YN(v) { return nb - (nb - na) * v; } function YW(w) { return wa - hp * w / 7; }
      g.line(x0, nb, x1, nb, "mut"); g.line(x0, na, x1, na, "grid");
      for (j = 0; j < 4; j++) { if (j === sel) continue; c = []; for (i = 0; i <= 40; i++) { t = i / 40; c.push([X(t), YN(herm(t, 1)[j])]); } g.poly(c, "mut"); }
      c = []; for (i = 0; i <= 40; i++) { t = i / 40; c.push([X(t), YN(herm(t, 1)[sel])]); } g.poly(c, "acc");
      g.text(x0 - 6, na + 4, "1", "mu sm", "e"); g.text(x0 - 6, nb + 4, "0", "mu sm", "e"); g.text(x1 - 2, na - 8, g.L(["N₂, N₄ drawn for L = 1", "N₂, N₄ dilukis bagi L = 1"]), "mu sm", "e"); g.text(x0 + 2, na - 8, "N" + "₁₂₃₄".charAt(sel), "ac");
      g.line(x0, wa, x1, wa, "mut"); g.line(x0, wa - 10, x0, wa + 14, "ink thick");
      c = []; for (i = 0; i <= 40; i++) c.push([X(i / 40), YW(1e3 * CW.w(LB * i / 40))]); g.poly(c, "mut dash");
      c = []; for (i = 0; i <= 40; i++) { t = i / 40; var N = herm(t, LB), w = 0; for (j = 0; j < 4; j++) w += N[j] * DH[j]; c.push([X(t), YW(1e3 * w)]); } g.poly(c, "acc");
      g.circle(x0, wa, 4, "ring"); g.circle(x1, YW(1e3 * DH[2]), 4, "ring"); g.text(x1 - 6, wa - 8, "w(x)", "mu sm", "e");
      g.line(xs, na, xs, wa + hp, "gold dash"); g.circle(xs, YN(herm(s.t, 1)[sel]), 4, "dotgold"); g.circle(xs, YW(r.w), 4.5, "dotgold");
      g.text(x0, H - 8, "0", "mu sm", "m"); g.text(x1, H - 8, "L", "mu sm", "m"); g.text(Math.min(x1 - 36, Math.max(x0 + 36, xs)), H - 8, "x/L = " + fx(s.t, 2), "num", "m");
    },
    note: function (s, r) {
      var i = +s.i;
      return i === 1 || i === 3
        ? ["N<sub>" + i + "</sub> carries the deflection of node " + (i === 1 ? 1 : 2) + ": its value is 1 there, its slope is 0 at both nodes, and it is 0 at the other node. N<sub>1</sub> and N<sub>3</sub> add to 1, so a rigid lift of both nodes lifts every point by the same amount.",
           "N<sub>" + i + "</sub> membawa deflection bagi node " + (i === 1 ? 1 : 2) + ": nilainya 1 di situ, slope-nya 0 pada kedua-dua node, dan nilainya 0 pada node yang satu lagi. N<sub>1</sub> dan N<sub>3</sub> berjumlah 1, jadi mengangkat kedua-dua node secara rigid mengangkat setiap titik dengan jumlah yang sama."]
        : ["N<sub>" + i + "</sub> carries the rotation of node " + (i === 2 ? 1 : 2) + ": its value is 0 at both nodes and its slope is 1 at its own node, 0 at the other. It has the unit of length, which is why it is drawn for L = 1; at mid-length N<sub>2</sub> = L/8 and N<sub>4</sub> = −L/8.",
           "N<sub>" + i + "</sub> membawa rotation bagi node " + (i === 2 ? 1 : 2) + ": nilainya 0 pada kedua-dua node dan slope-nya 1 pada node sendiri, 0 pada node yang satu lagi. Unitnya ialah panjang, sebab itu ia dilukis bagi L = 1; di tengah panjang N<sub>2</sub> = L/8 dan N<sub>4</sub> = −L/8."];
    }
  });

  /* ------------------------------------------------------------------ §4: equivalent nodal loads */
  RZMini.add("bm-load", {
    title: ["Where the load on an element goes", "Ke mana load pada element pergi"],
    lead: ["One beam element of length L. Choose a uniform load q or a point load P at x = a (negative is downward): node i takes q<sub>i</sub> = ∫ qN<sub>i</sub> dx, two forces and two couples.",
           "Satu beam element sepanjang L. Pilih load seragam q atau point load P pada x = a (negatif bermaksud ke bawah): node i mengambil q<sub>i</sub> = ∫ qN<sub>i</sub> dx, iaitu dua force dan dua couple."],
    state: { load: "uni", mag: -10, L: 3, a: 0.5 },
    controls: [
      { k: "load", type: "seg", label: ["Load", "Load"], opts: [["uni", ["Uniform q", "Seragam q"]], ["pt", ["Point load P", "Point load P"]]] },
      { k: "mag", type: "range", label: ["q (kN/m) or P (kN)", "q (kN/m) atau P (kN)"], min: -20, max: -1, step: 1 },
      { k: "L", type: "range", label: ["Element length L", "Panjang element L"], min: 1, max: 6, step: 0.5, unit: "m", d: 1 },
      { k: "a", type: "range", label: ["Position of P, a/L", "Kedudukan P, a/L"], min: 0, max: 1, step: 0.05, d: 2, show: function (s) { return s.load === "pt"; } }
    ],
    calc: function (s) {
      var u = s.load === "uni", m = s.mag, L = s.L, N = herm(s.a, L), q = u ? [m * L / 2, m * L * L / 12, m * L / 2, -m * L * L / 12] : N.map(function (v) { return m * v; });
      return { q: q, total: u ? m * L : m, mom: u ? m * L * L / 2 : m * s.a * L, uni: u };
    },
    out: function (s, r) {
      return [
        { sym: ["Forces q<sub>1</sub> · q<sub>3</sub>", "Force q<sub>1</sub> · q<sub>3</sub>"], v: sg(r.q[0], 2) + " · " + sg(r.q[2], 2), unit: "kN", sub: r.uni ? "qL/2 · qL/2" : "P N<sub>1</sub>(a) · P N<sub>3</sub>(a)" },
        { sym: ["Couples q<sub>2</sub> · q<sub>4</sub>", "Couple q<sub>2</sub> · q<sub>4</sub>"], v: sg(r.q[1], 2) + " · " + sg(r.q[3], 2), unit: "kN m", sub: r.uni ? "qL²/12 · −qL²/12" : "P N<sub>2</sub>(a) · P N<sub>4</sub>(a)" },
        { sym: "q<sub>1</sub> + q<sub>3</sub>", v: sg(r.q[0] + r.q[2], 2), unit: "kN", tone: "good", sub: ["= the total load", "= jumlah load"] },
        { sym: "q<sub>2</sub> + q<sub>4</sub> + L q<sub>3</sub>", v: sg(r.q[1] + r.q[3] + s.L * r.q[2], 2), unit: "kN m", tone: "good", sub: ["= its moment about node 1", "= moment-nya terhadap node 1"] }
      ];
    },
    height: function (W) { return 184; },
    draw: function (g, s, r, W, H) {
      var x0 = 58, x1 = W - 58, yb = 70, i, x, fm = Math.max(Math.abs(r.q[0]), Math.abs(r.q[2]), 1e-9), xa = x0 + (x1 - x0) * s.a, n;
      if (r.uni) { g.rect(x0, yb - 34, x1 - x0, 24, "mdiag"); for (i = 0; i <= 6; i++) { x = x0 + (x1 - x0) * i / 6; arrowV(g, x, yb - 32, yb - 10, "mut"); } g.text(x1, yb - 40, "q = " + sg(s.mag, 0) + " kN/m", "mu sm", "e"); }
      else { arrowV(g, xa, yb - 40, yb - 6, "ink"); g.text(Math.min(x1 - 30, Math.max(x0 + 30, xa)), yb - 46, "P = " + sg(s.mag, 0) + " kN", "mu sm", "m"); }
      g.line(x0, yb, x1, yb, "ink thick");
      for (n = 0; n < 2; n++) {
        x = n ? x1 : x0; var f = r.q[2 * n], c = r.q[2 * n + 1];
        g.circle(x, yb, 4.5, "ring");
        if (Math.abs(f) > 1e-9) arrowV(g, x, yb + 12, yb + 22 + 26 * Math.abs(f) / fm, "acc");
        if (Math.abs(c) > 1e-9) couple(g, x + (n ? 26 : -26), yb + 30, c > 0, "gold thick");
        g.text(x, H - 26, sg(f, 2) + " kN", "ac", "m"); g.text(x, H - 9, sg(c, 2) + " kN m", "num", "m");
      }
      g.text((x0 + x1) / 2, H - 26, "L = " + fx(s.L, 1) + " m", "mu sm", "m"); g.text((x0 + x1) / 2, H - 9, g.L(["node 1 · node 2", "node 1 · node 2"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (r.uni) return ["A uniform load gives half of itself to each node, and a pair of couples ±qL²/12: the fixed-end forces of structural analysis with their signs reversed. The couples add to zero but are needed for the second check: without them the nodal loads would have the right total and the wrong moment.",
                         "Load seragam memberi separuh daripadanya kepada setiap node, dan sepasang couple ±qL²/12: fixed-end force daripada analisis struktur dengan tanda diterbalikkan. Couple itu berjumlah sifar tetapi diperlukan untuk semakan kedua: tanpanya nodal load mempunyai jumlah yang betul tetapi moment yang salah."];
      if (s.a === 0 || s.a === 1) return ["The load stands on a node: that node takes all of it and there are no couples, because every N<sub>i</sub> is 0 or 1 at a node (and N<sub>2</sub>, N<sub>4</sub> are 0 there). A point load at a node needs no equivalent load at all.",
                                         "Load berada di atas node: node itu mengambil semuanya dan tiada couple, kerana setiap N<sub>i</sub> bernilai 0 atau 1 pada node (dan N<sub>2</sub>, N<sub>4</sub> bernilai 0 di situ). Point load di node tidak memerlukan equivalent load langsung."];
      return ["For a point load the integral picks the shape functions at the load: q<sub>i</sub> = P N<sub>i</sub>(a). The nearer node takes the larger force" + (s.a === 0.5 ? "; at mid-length it is P/2 each with couples ±PL/8" : "") + ". Both checks hold wherever the load stands.",
              "Bagi point load, integral mengambil nilai shape function di kedudukan load: q<sub>i</sub> = P N<sub>i</sub>(a). Node yang lebih dekat mengambil force yang lebih besar" + (s.a === 0.5 ? "; di tengah panjang ia P/2 setiap satu dengan couple ±PL/8" : "") + ". Kedua-dua semakan dipenuhi di mana sahaja load berada."];
    }
  });

  /* ------------------------------------------------------------------ §5: the shared node of two elements */
  RZMini.add("bm-assem", {
    title: ["What two elements give to their shared node", "Apa yang dua element beri kepada node yang dikongsi"],
    lead: ["Two beam elements with EI = 26 660 kN m² meet at node 2, whose dofs are D<sub>3</sub> (deflection) and D<sub>4</sub> (rotation). With L<sub>1</sub> = L<sub>2</sub> = 2 m this is Worked Example 3.1. Change the two lengths.",
           "Dua beam element dengan EI = 26 660 kN m² bertemu di node 2, yang dof-nya ialah D<sub>3</sub> (deflection) dan D<sub>4</sub> (rotation). Dengan L<sub>1</sub> = L<sub>2</sub> = 2 m, inilah Worked Example 3.1. Ubah dua panjang itu."],
    state: { L1: 2, L2: 2 },
    controls: [
      { k: "L1", type: "range", label: ["Element 1, L<sub>1</sub>", "Element 1, L<sub>1</sub>"], min: 1, max: 4, step: 0.5, unit: "m", d: 1 },
      { k: "L2", type: "range", label: ["Element 2, L<sub>2</sub>", "Element 2, L<sub>2</sub>"], min: 1, max: 4, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var e = function (L) { return [12 * EI / (L * L * L) / 1e4, 6 * EI / (L * L) / 1e4, 4 * EI / L / 1e4]; }, a = e(s.L1), b = e(s.L2);
      return { a: a, b: b, K33: a[0] + b[0], K34: -a[1] + b[1], K44: a[2] + b[2] };
    },
    out: function (s, r) {
      var z = Math.abs(r.K34) < 5e-3;
      return [
        { sym: "K<sub>33</sub>", v: r.K33, d: 2, unit: "× 10<sup>4</sup> kN/m", sub: "12EI/L<sub>1</sub>³ + 12EI/L<sub>2</sub>³" },
        { sym: "K<sub>34</sub>", v: sg(r.K34, 2), unit: "× 10<sup>4</sup> kN", tone: z ? "good" : "", sub: "−6EI/L<sub>1</sub>² + 6EI/L<sub>2</sub>²" },
        { sym: "K<sub>44</sub>", v: r.K44, d: 2, unit: "× 10<sup>4</sup> kN m", sub: "4EI/L<sub>1</sub> + 4EI/L<sub>2</sub>" }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var x0 = 34, x1 = W - 34, yb = 34, xm = x0 + (x1 - x0) * s.L1 / (s.L1 + s.L2), xa = W / 4 + 6, xb = 3 * W / 4 - 6;
      g.line(x0, yb, x1, yb, "ink thick"); g.circle(x0, yb, 4, "ring"); g.circle(x1, yb, 4, "ring"); g.circle(xm, yb, 5.5, "dotgold");
      g.text((x0 + xm) / 2, yb - 9, fx(s.L1, 1) + " m", "mu sm", "m"); g.text((xm + x1) / 2, yb - 9, fx(s.L2, 1) + " m", "mu sm", "m"); g.text(xm, yb + 20, "D₃, D₄", "ac", "m");
      g.text(xa, 76, g.L(["element 1 gives", "element 1 memberi"]), "mu sm", "m"); g.text(xb, 76, g.L(["element 2 gives", "element 2 memberi"]), "mu sm", "m");
      g.text(xa, 96, "k₃₃ = " + fx(r.a[0], 2), "", "m"); g.text(xb, 96, "k₁₁ = " + fx(r.b[0], 2), "", "m");
      g.text(xa, 114, "k₃₄ = −" + fx(r.a[1], 2), "", "m"); g.text(xb, 114, "k₁₂ = +" + fx(r.b[1], 2), "", "m");
      g.text(xa, 132, "k₄₄ = " + fx(r.a[2], 2), "", "m"); g.text(xb, 132, "k₂₂ = " + fx(r.b[2], 2), "", "m");
      g.text(W / 2, H - 3, "× 10⁴", "mu sm", "m");
    },
    note: function (s, r) {
      return s.L1 === s.L2
        ? ["Node 2 is the right end of element 1 and the left end of element 2, so each entry is a sum of two. With equal lengths the two sway terms, −6EI/L² and +6EI/L², cancel: K<sub>34</sub> = 0" + (s.L1 === 2 ? ", with K<sub>33</sub> = 8.00 and K<sub>44</sub> = 10.66 × 10<sup>4</sup> as in (3.56)–(3.58)." : "."),
           "Node 2 ialah hujung kanan element 1 dan hujung kiri element 2, jadi setiap entri ialah hasil tambah dua nilai. Dengan panjang yang sama, dua term sway, −6EI/L² dan +6EI/L², saling membatalkan: K<sub>34</sub> = 0" + (s.L1 === 2 ? ", dengan K<sub>33</sub> = 8.00 dan K<sub>44</sub> = 10.66 × 10<sup>4</sup> seperti dalam (3.56)–(3.58)." : ".")]
        : ["With unequal lengths the sway terms no longer cancel, because 6EI/L² is larger for the shorter element: K<sub>34</sub> = " + sg(r.K34, 2) + " × 10<sup>4</sup> kN. A deflection of node 2 now calls for a couple there, and a rotation for a force. K<sub>34</sub> = 0 in the worked example is a result of its equal elements, not a rule.",
           "Dengan panjang yang tidak sama, term sway tidak lagi saling membatalkan, kerana 6EI/L² lebih besar bagi element yang lebih pendek: K<sub>34</sub> = " + sg(r.K34, 2) + " × 10<sup>4</sup> kN. Deflection pada node 2 kini memerlukan couple di situ, dan rotation memerlukan force. K<sub>34</sub> = 0 dalam worked example ialah hasil daripada element yang sama panjang, bukan satu peraturan."];
    }
  });

  /* ------------------------------------------------------------------ §6: EI d^2w/dx^2 against the end forces */
  function beamFE(n, P, q) {     /* n elements on the cantilever: assemble, strike D1 and D2, solve by Gauss elimination */
    var Le = LB / n, nd = 2 * (n + 1), K = [], R = [], i, j, e, a, b, f, D = [], m, t,
        c = EI / (Le * Le * Le), ke = [[12 * c, 6 * Le * c, -12 * c, 6 * Le * c], [6 * Le * c, 4 * Le * Le * c, -6 * Le * c, 2 * Le * Le * c], [-12 * c, -6 * Le * c, 12 * c, -6 * Le * c], [6 * Le * c, 2 * Le * Le * c, -6 * Le * c, 4 * Le * Le * c]],
        qe = [q * Le / 2, q * Le * Le / 12, q * Le / 2, -q * Le * Le / 12];
    for (i = 0; i < nd; i++) { K.push([]); R.push(0); for (j = 0; j < nd; j++) K[i].push(0); }
    for (e = 0; e < n; e++) for (a = 0; a < 4; a++) { R[2 * e + a] += qe[a]; for (b = 0; b < 4; b++) K[2 * e + a][2 * e + b] += ke[a][b]; }
    R[nd - 2] += P;
    var A = [], B = []; for (i = 2; i < nd; i++) { A.push(K[i].slice(2)); B.push(R[i]); } m = nd - 2;
    for (i = 0; i < m; i++) for (j = i + 1; j < m; j++) { f = A[j][i] / A[i][i]; if (f) { for (t = i; t < m; t++) A[j][t] -= f * A[i][t]; B[j] -= f * B[i]; } }
    for (i = m - 1; i >= 0; i--) { f = B[i]; for (t = i + 1; t < m; t++) f -= A[i][t] * D[t + 2]; D[i + 2] = f / A[i][i]; }
    D[0] = 0; D[1] = 0;
    var el = [], d, k;
    for (e = 0; e < n; e++) {
      d = D.slice(2 * e, 2 * e + 4); b = [0, 0, 0, 0]; for (a = 0; a < 4; a++) { for (k = 0; k < 4; k++) b[a] += ke[a][k] * d[k]; b[a] -= qe[a]; }
      el.push({ M0: EI * (-6 * d[0] / (Le * Le) - 4 * d[1] / Le + 6 * d[2] / (Le * Le) - 2 * d[3] / Le), ML: EI * (6 * d[0] / (Le * Le) + 2 * d[1] / Le - 6 * d[2] / (Le * Le) + 4 * d[3] / Le),
                V: EI * (12 * d[0] / (Le * Le * Le) + 6 * d[1] / (Le * Le) - 12 * d[2] / (Le * Le * Le) + 6 * d[3] / (Le * Le)), b: b });
    }
    return { Le: Le, D: D, el: el };
  }
  RZMini.add("bm-recover", {
    title: ["The moment at the wall: from the field, or from the end forces?", "Moment di dinding: daripada field, atau daripada end force?"],
    lead: ["The cantilever of the worked example, assembled and solved here. Change the number of elements and the loads, and compare EI d²w/dx² of the FE field with the end force b<sub>2</sub> of element 1.",
           "Cantilever dalam worked example, di-assemble dan diselesaikan di sini. Ubah bilangan element dan load, dan bandingkan EI d²w/dx² daripada field FE dengan end force b<sub>2</sub> bagi element 1."],
    state: { n: 2, P: -5, q: -2 },
    controls: [
      { k: "n", type: "seg", label: ["Elements", "Element"], opts: [[1, "1"], [2, "2"], [4, "4"], [8, "8"]] },
      { k: "P", type: "range", label: ["Tip load P", "Tip load P"], min: -10, max: 0, step: 1, unit: "kN" },
      { k: "q", type: "range", label: ["Uniform load q", "Load seragam q"], min: -4, max: 0, step: 0.5, unit: "kN/m", d: 1 }
    ],
    calc: function (s) { var n = +s.n, r = beamFE(n, s.P, s.q), c = cant(s.P, s.q); r.n = n; r.c = c; r.M0 = c.M(0); r.V0 = c.V(0); r.Mh = r.el[0].M0; r.Vh = r.el[0].V; r.b1 = r.el[0].b[0]; r.b2 = r.el[0].b[1]; return r; },
    out: function (s, r) {
      var dm = Math.abs(r.Mh - r.M0), dv = Math.abs(r.Vh - r.V0);
      return [
        { sym: ["EI d²w/dx² at the wall", "EI d²w/dx² di dinding"], v: r.Mh, d: 2, unit: "kN m", tone: dm < 0.005 ? "good" : "", sub: dm < 0.005 ? ["equal to the exact M(0)", "sama dengan M(0) tepat"] : ["exact M(0) = " + sg(r.M0, 2) + " · off by " + fx(dm, 2), "M(0) tepat = " + sg(r.M0, 2) + " · beza " + fx(dm, 2)] },
        { sym: ["−b<sub>2</sub> of element 1", "−b<sub>2</sub> bagi element 1"], v: sg(-r.b2, 2), unit: "kN m", tone: "good", sub: ["= M(0), exact on every mesh", "= M(0), tepat pada setiap mesh"] },
        { sym: ["EI d³w/dx³ at the wall", "EI d³w/dx³ di dinding"], v: r.Vh, d: 2, unit: "kN", tone: dv < 0.005 ? "good" : "", sub: dv < 0.005 ? ["equal to the exact V(0)", "sama dengan V(0) tepat"] : ["exact V(0) = " + sg(r.V0, 2) + " · off by " + fx(dv, 2), "V(0) tepat = " + sg(r.V0, 2) + " · beza " + fx(dv, 2)] },
        { sym: ["b<sub>1</sub> of element 1", "b<sub>1</sub> bagi element 1"], v: sg(r.b1, 2), unit: "kN", tone: "good", sub: ["= V(0), exact on every mesh", "= V(0), tepat pada setiap mesh"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var x0 = 52, x1 = W - 30, ya = 40, hp = 116, i, c = [], xa, xb, e;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function Y(M) { return ya - hp * M / 80; }
      g.line(x0, ya, x1, ya, "mut"); g.line(x0, ya - 10, x0, ya + hp, "ink thick");
      for (i = 0; i <= 40; i++) c.push([X(LB * i / 40), Y(r.c.M(LB * i / 40))]); g.poly(c, "mut dash");
      for (e = 0; e < r.n; e++) { xa = X(e * r.Le); xb = X((e + 1) * r.Le); g.line(xa, Y(r.el[e].M0), xb, Y(r.el[e].ML), "acc"); g.line(xb, ya - 4, xb, ya + 4, "ink"); g.circle(xb, Y(r.c.M((e + 1) * r.Le)), r.n > 4 ? 2.5 : 3.5, "dotgold"); }
      g.circle(x0, Y(r.M0), 4.5, "dotgold"); g.text(x0 - 6, Y(r.M0) + 4, sg(r.M0, 1), "num", "e");
      var lab = g.text(W - 8, 14, g.L(["dashed: exact M · line: EI d²w/dx² · dots: from {b}", "putus-putus: M tepat · garis: EI d²w/dx² · titik: daripada {b}"]), "mu sm", "e");
      if (lab.getComputedTextLength() > W - 16) { lab.setAttribute("textLength", W - 16); lab.setAttribute("lengthAdjust", "spacingAndGlyphs"); }   // the longer Malay label on a phone
      g.text(x0, H - 8, "0", "mu sm", "m"); g.text(x1, H - 8, "4 m", "mu sm", "m"); g.text((x0 + x1) / 2, H - 8, r.n + " × " + fx(r.Le, 1) + " m", "num", "m");
    },
    note: function (s, r) {
      if (s.q === 0) return ["With a tip load alone the exact w is a cubic, the element is a cubic too, and everything is exact with one element: EI d²w/dx² = M and EI d³w/dx³ = V everywhere.",
                             "Dengan tip load sahaja, w tepat ialah cubic, element juga cubic, dan semuanya tepat dengan satu element: EI d²w/dx² = M dan EI d³w/dx³ = V di mana-mana."];
      return ["EI d²w/dx² is a straight line in each element where the exact moment is a parabola: right on average, and off at each element end by the fixed-end moment |q|L<sub>e</sub>²/12 = " + fx(Math.abs(s.q) * r.Le * r.Le / 12, 2) + " kN m. Halving the elements divides that error by four; the shear from EI d³w/dx³ improves only by two. The end forces from {b} = [k]{d} − {q} need no refinement" + (r.n === 2 && s.P === -5 && s.q === -2 ? ": −35.33 against −36 kN m, as in the notes." : "."),
              "EI d²w/dx² ialah garis lurus dalam setiap element sedangkan moment tepat ialah parabola: betul secara purata, dan berbeza di setiap hujung element sebanyak fixed-end moment |q|L<sub>e</sub>²/12 = " + fx(Math.abs(s.q) * r.Le * r.Le / 12, 2) + " kN m. Membahagi dua element membahagi ralat itu dengan empat; shear daripada EI d³w/dx³ bertambah baik hanya dengan faktor dua. End force daripada {b} = [k]{d} − {q} tidak memerlukan mesh yang lebih halus" + (r.n === 2 && s.P === -5 && s.q === -2 ? ": −35.33 berbanding −36 kN m, seperti dalam nota." : ".")];
    }
  });
})();
