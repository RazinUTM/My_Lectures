/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Bar Element, Part 2 (Week 2), in §2 and §4 to §6 of the notes (§1 lists what Galerkin
   changes and §3 has the Weak Form Explorer beside it: no variable to move):
     b2-shape   §2  a point x/L in one linear or quadratic element -> N_i, their sum, u = N_i u_i against the exact u   (Eqs (2.16), (2.20))
     b2-load    §4  a uniform or triangular load on a linear or quadratic element -> the equivalent nodal loads, their
                    sum, k_11                                                                                            (Eqs (2.41), (2.42b), (2.43b))
     b2-assem   §5  two linear elements with stiffnesses k_1, k_2 and a tip load -> [K], K_22, U_2, U_3, the reaction   (Eqs (2.44b), (2.50))
     b2-mesh    §6  the bar of Worked Example 2.1 with 1, 2, 4 or 8 linear elements -> the tip displacement, EA du/dx
                    in element 1, the end force from {b}, the stress in element 1
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the bar
   of Worked Example 2.1, EA = 8 × 10⁶ kN, L = 5 m, A = 0.04 m² (§2 uses its exact nodal displacements for P = 10 kN,
   q = 2 kN/m; §5 has a tip load only). b2-mesh assembles and solves the elements in the browser; it does not use the
   exact solution. src/tools/functest_mini.cjs checks the numbers against the notes (N = 0.375, 0.750, −0.125 and
   2.93 × 10⁻⁶ m at L/4; 2.5 and 2.5 kN; 0.833, 3.333, 0.833 kN; 5.47 and 9.38 × 10⁻⁶ m; 17.5 kN, −20 kN, 437.5 kN/m²)
   and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, EA = 8e6, LB = 5, AREA = 0.04;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrowH(g, xTail, xTip, y, cls) { var s = xTip > xTail ? 1 : -1; g.line(xTail, y, xTip - 2 * s, y, cls || "acc"); g.poly([[xTip - 8 * s, y - 4], [xTip - s, y], [xTip - 8 * s, y + 4]], cls || "acc"); }
  function ue(x) { return (20 * x - x * x) / 8; }                 /* exact u of the worked example, in 10⁻⁶ m: P = 10, q = 2 */
  function shape(el, t) { return el === "quad" ? [(1 - 2 * t) * (1 - t), 4 * t * (1 - t), t * (2 * t - 1)] : [1 - t, t]; }

  /* ------------------------------------------------------------------ §2: shape functions */
  RZMini.add("b2-shape", {
    title: ["Shape functions at a point", "Shape function pada satu titik"],
    lead: ["One element over the whole bar of the worked example (L = 5 m), with the exact displacements at its nodes: 0 and 9.375 × 10<sup>−6</sup> m, and 5.469 × 10<sup>−6</sup> m at the mid-node of the quadratic element. Choose the element and move the point.",
           "Satu element bagi seluruh bar dalam worked example (L = 5 m), dengan displacement tepat pada node-nya: 0 dan 9.375 × 10<sup>−6</sup> m, dan 5.469 × 10<sup>−6</sup> m pada mid-node bagi quadratic element. Pilih element dan gerakkan titik."],
    state: { el: "quad", t: 0.25 },
    controls: [
      { k: "el", type: "seg", label: ["Element", "Element"], opts: [["lin", ["Linear, 2 nodes", "Linear, 2 node"]], ["quad", ["Quadratic, 3 nodes", "Kuadratik, 3 node"]]] },
      { k: "t", type: "range", label: ["Point x/L", "Titik x/L"], min: 0, max: 1, step: 0.05, d: 2 }
    ],
    calc: function (s) {
      var N = shape(s.el, s.t), U = s.el === "quad" ? [0, ue(2.5), ue(5)] : [0, ue(5)], u = 0, i;
      for (i = 0; i < N.length; i++) u += N[i] * U[i];
      return { N: N, U: U, u: u, ex: ue(s.t * LB), sum: N.reduce(function (a, b) { return a + b; }, 0), node: N.some(function (v) { return Math.abs(v - 1) < 1e-9; }) };
    },
    out: function (s, r) {
      var same = Math.abs(r.u - r.ex) < 5e-4;
      return [
        { sym: s.el === "quad" ? "N<sub>1</sub> · N<sub>2</sub> · N<sub>3</sub>" : "N<sub>1</sub> · N<sub>2</sub>", v: r.N.map(function (v) { return sg(v, 3); }).join(" · "), sub: ["at x = " + fx(s.t * LB, 2) + " m", "pada x = " + fx(s.t * LB, 2) + " m"] },
        { sym: "ΣN<sub>i</sub>", v: r.sum, d: 3, tone: "good", sub: ["1 at every point", "1 pada setiap titik"] },
        { sym: "u = ΣN<sub>i</sub>u<sub>i</sub>", v: r.u, d: 3, unit: "× 10<sup>−6</sup> m", sub: ["the element’s value", "nilai daripada element"] },
        { sym: ["Exact u", "u tepat"], v: r.ex, d: 3, unit: "× 10<sup>−6</sup> m", tone: same ? "good" : "", sub: same ? (s.el === "quad" ? ["equal everywhere: the exact u is a quadratic", "sama di mana-mana: u tepat ialah kuadratik"] : ["equal: this point is a node", "sama: titik ini ialah node"]) : ["the element is " + fx(100 * (r.ex - r.u) / r.ex, 1) + "% low here", "element " + fx(100 * (r.ex - r.u) / r.ex, 1) + "% lebih rendah di sini"] }
      ];
    },
    height: function (W) { return 236; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, x1 = W - 40, na = 22, nb = 100, ua = 128, ub = 206, i, j, t, c, xs = x0 + (x1 - x0) * s.t, cls = ["ink", "acc", "gold thick"], n = r.N.length, tn = n === 3 ? [0, 0.5, 1] : [0, 1];
      function X(t) { return x0 + (x1 - x0) * t; } function YN(v) { return nb - (nb - na) * v; } function YU(u) { return ub - (ub - ua) * u / 10; }
      g.line(x0, nb, x1, nb, "mut"); g.line(x0, na, x1, na, "grid");
      for (j = 0; j < n; j++) { c = []; for (i = 0; i <= 40; i++) { t = i / 40; c.push([X(t), YN(shape(s.el, t)[j])]); } g.poly(c, n === 2 && j === 1 ? "acc" : cls[j]); }
      g.text(x0 + 4, na - 7, "N₁", "sm"); if (n === 3) { g.text(X(0.5), na - 7, "N₂", "ac", "m"); g.text(x1 - 4, na - 7, "N₃", "sm", "e"); } else g.text(x1 - 4, na - 7, "N₂", "ac", "e");
      g.text(x0 - 6, na + 4, "1", "mu sm", "e"); g.text(x0 - 6, nb + 4, "0", "mu sm", "e");
      g.line(x0, ub, x1, ub, "mut"); c = []; for (i = 0; i <= 40; i++) c.push([X(i / 40), YU(ue(LB * i / 40))]); g.poly(c, "mut dash");
      c = []; for (i = 0; i <= 40; i++) { t = i / 40; var N = shape(s.el, t), u = 0; for (j = 0; j < n; j++) u += N[j] * r.U[j]; c.push([X(t), YU(u)]); } g.poly(c, "acc");
      for (j = 0; j < n; j++) { g.circle(X(tn[j]), YU(r.U[j]), 4, "ring"); g.circle(X(tn[j]), nb, 3, "ring"); }
      g.text(x0 + 6, ua + 2, "u(x)", "mu sm"); g.line(xs, na, xs, ub, "gold dash");
      for (j = 0; j < n; j++) g.circle(xs, YN(r.N[j]), 3.5, "dotgold"); g.circle(xs, YU(r.u), 4.5, "dotgold");
      g.text(x0, H - 8, "0", "mu sm", "m"); g.text(x1, H - 8, "L", "mu sm", "m"); g.text(Math.min(x1 - 36, Math.max(x0 + 36, xs)), H - 8, "x/L = " + fx(s.t, 2), "num", "m");
    },
    note: function (s, r) {
      if (r.node) return ["On a node: its own N is 1 and the others are 0 (the Kronecker delta property), so u there is the nodal value itself. That is what makes u<sub>i</sub> a displacement an engineer can read.",
                          "Di atas node: N miliknya ialah 1 dan yang lain 0 (sifat Kronecker delta), jadi u di situ ialah nilai nodal itu sendiri. Itulah yang menjadikan u<sub>i</sub> satu displacement yang boleh dibaca oleh jurutera."];
      if (s.el === "quad") return ["Three weights that add to 1. " + (r.N[0] < 0 || r.N[2] < 0 ? "One of them is negative here: a shape function is a weight, not a fraction of length. " : "") + "With three nodes the element can follow a parabola, and the exact u of this bar is one, so the two curves coincide.",
                                   "Tiga weight yang berjumlah 1. " + (r.N[0] < 0 || r.N[2] < 0 ? "Satu daripadanya negatif di sini: shape function ialah weight, bukan pecahan panjang. " : "") + "Dengan tiga node, element dapat mengikut parabola, dan u tepat bagi bar ini ialah parabola, jadi dua lengkung itu bertindih."];
      return ["Each N is a straight line from 1 at its own node to 0 at the other, so between the nodes the element’s u is a straight line joining two points of the exact curve (dashed): right at the nodes, low in between, and most at mid-length.",
              "Setiap N ialah garis lurus dari 1 pada node miliknya ke 0 pada node yang satu lagi, jadi di antara node, u bagi element ialah garis lurus yang menyambung dua titik pada lengkung tepat (garis putus-putus): betul pada node, lebih rendah di antaranya, dan paling banyak di tengah panjang."];
    }
  });

  /* ------------------------------------------------------------------ §4: equivalent nodal loads and k11 */
  var FR = { lin: { uni: [[1, 2], [1, 2]], tri: [[1, 6], [1, 3]] }, quad: { uni: [[1, 6], [2, 3], [1, 6]], tri: [[0, 1], [1, 3], [1, 6]] } };
  function frac(f, sym) { return f[0] === 0 ? "0" : (f[0] === 1 ? "" : f[0]) + sym + "L/" + f[1]; }
  RZMini.add("b2-load", {
    title: ["Where the distributed load goes", "Ke mana distributed load pergi"],
    lead: ["One element of length L with EA = 8 × 10<sup>6</sup> kN. Choose the element and the load, and change q and L: each node takes q<sub>i</sub> = ∫ qN<sub>i</sub> dx.",
           "Satu element sepanjang L dengan EA = 8 × 10<sup>6</sup> kN. Pilih element dan load, dan ubah q dan L: setiap node mengambil q<sub>i</sub> = ∫ qN<sub>i</sub> dx."],
    state: { el: "lin", load: "uni", q: 2, L: 2.5 },
    controls: [
      { k: "el", type: "seg", label: ["Element", "Element"], opts: [["lin", ["Linear", "Linear"]], ["quad", ["Quadratic", "Kuadratik"]]] },
      { k: "load", type: "seg", label: ["Load", "Load"], opts: [["uni", ["Uniform q", "Seragam q"]], ["tri", ["Triangular, 0 to q<sub>0</sub>", "Segi tiga, 0 ke q<sub>0</sub>"]]] },
      { k: "q", type: "range", label: ["Intensity q or q<sub>0</sub>", "Keamatan q atau q<sub>0</sub>"], min: 0.5, max: 6, step: 0.5, unit: "kN/m", d: 1 },
      { k: "L", type: "range", label: ["Element length L", "Panjang element L"], min: 1, max: 5, step: 0.25, unit: "m", d: 2 }
    ],
    calc: function (s) {
      var f = FR[s.el][s.load], qi = f.map(function (v) { return v[0] / v[1] * s.q * s.L; });
      return { f: f, qi: qi, sum: qi.reduce(function (a, b) { return a + b; }, 0), total: (s.load === "uni" ? 1 : 0.5) * s.q * s.L, k11: (s.el === "quad" ? 7 / 3 : 1) * EA / s.L / 1e6 };
    },
    out: function (s, r) {
      var sym = s.load === "uni" ? "q" : "q₀";
      return [
        { sym: ["Nodal loads {q}", "Nodal load {q}"], v: r.qi.map(function (v) { return fx(v, 3); }).join(" · "), unit: "kN", sub: r.f.map(function (v) { return frac(v, sym); }).join(" · ") },
        { sym: "Σq<sub>i</sub>", v: r.sum, d: 3, unit: "kN", tone: "good", sub: ["= the total load, " + (s.load === "uni" ? "qL" : "q<sub>0</sub>L/2"), "= jumlah load, " + (s.load === "uni" ? "qL" : "q<sub>0</sub>L/2")] },
        { sym: "k<sub>11</sub>", v: r.k11, d: 2, unit: "× 10<sup>6</sup> kN/m", sub: s.el === "quad" ? "7EA/3L" : "EA/L" }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var x0 = 50, x1 = W - 50, yb = 84, hq = 16 + 34 * s.q / 6, n = r.qi.length, tn = n === 3 ? [0, 0.5, 1] : [0, 1], j, mx = Math.max.apply(null, r.qi), x, len, i;
      if (s.load === "uni") g.poly([[x0, yb - 8], [x0, yb - 8 - hq], [x1, yb - 8 - hq], [x1, yb - 8]], "mdiag"); else g.poly([[x0, yb - 8], [x1, yb - 8 - hq], [x1, yb - 8]], "mdiag");
      for (i = 1; i <= 4; i++) { x = x0 + (x1 - x0) * i / 5; arrowH(g, x - 12, x + 10, yb - 8 - (s.load === "uni" ? hq : hq * i / 5) / 2, "mut"); }
      g.text(x1 - 4, yb - 14 - hq, (s.load === "uni" ? "q = " : "q₀ = ") + fx(s.q, 1) + " kN/m", "mu sm", "e");
      g.line(x0, yb, x1, yb, "ink thick");
      for (j = 0; j < n; j++) {
        x = x0 + (x1 - x0) * tn[j]; g.circle(x, yb, 4.5, "ring"); len = 10 + 30 * r.qi[j] / mx;
        if (r.qi[j] > 1e-9) arrowH(g, x - len / 2, x + len / 2, yb + 22, "acc");
        g.text(x, yb + 44, fx(r.qi[j], 3), "ac", "m"); g.text(x, yb + 60, frac(r.f[j], s.load === "uni" ? "q" : "q₀"), "mu sm", "m");
      }
      g.dim(x0, H - 6, x1, H - 6, "", "mut"); g.text((x0 + x1) / 2, H - 10, "L = " + fx(s.L, 2) + " m", "mu sm", "m");
    },
    note: function (s, r) {
      var k = s.el + s.load;
      return { linuni: ["A uniform load on a linear element is shared equally, qL/2 to each node. With q = 2 kN/m and L = 2.5 m that is the 2.5 kN of Worked Example 2.1.", "Load seragam pada linear element dikongsi sama rata, qL/2 bagi setiap node. Dengan q = 2 kN/m dan L = 2.5 m, itulah 2.5 kN dalam Worked Example 2.1."],
               lintri: ["The triangular load rises towards node 2, and node 2 takes twice the share of node 1: q<sub>0</sub>L/6 and q<sub>0</sub>L/3. The two shares still add up to the total, q<sub>0</sub>L/2.", "Load segi tiga meningkat ke arah node 2, dan node 2 mengambil dua kali bahagian node 1: q<sub>0</sub>L/6 dan q<sub>0</sub>L/3. Dua bahagian itu tetap berjumlah sama dengan jumlah load, q<sub>0</sub>L/2."],
               quaduni: ["The mid-node function covers the largest area, so the mid-node takes two thirds of a uniform load and each end one sixth. The element is also stiffer to move at an end node: k<sub>11</sub> = 7EA/3L.", "Fungsi mid-node meliputi luas terbesar, jadi mid-node mengambil dua pertiga daripada load seragam dan setiap hujung satu perenam. Element ini juga lebih kaku apabila node hujungnya digerakkan: k<sub>11</sub> = 7EA/3L."],
               quadtri: ["Node 1 takes nothing: where the load is small N<sub>1</sub> is positive, and where the load is large N<sub>1</sub> is negative, and the two parts of ∫ qN<sub>1</sub> dx cancel. The shares still add up to q<sub>0</sub>L/2.", "Node 1 tidak mengambil apa-apa: di tempat load kecil N<sub>1</sub> positif, dan di tempat load besar N<sub>1</sub> negatif, dan dua bahagian ∫ qN<sub>1</sub> dx itu saling membatalkan. Semua bahagian tetap berjumlah q<sub>0</sub>L/2."] }[k];
    }
  });

  /* ------------------------------------------------------------------ §5: assembly of two elements, and the support */
  RZMini.add("b2-assem", {
    title: ["Two elements into one matrix", "Dua element ke dalam satu matrix"],
    lead: ["Two linear elements in a row, fixed at node 1, with a load P at node 3 and no distributed load. Each has its own stiffness k = EA/L<sub>e</sub>, in 10<sup>6</sup> kN/m; 3.2 is the element of Worked Example 2.1. Change k<sub>1</sub>, k<sub>2</sub> and P.",
           "Dua linear element sebaris, tetap pada node 1, dengan load P pada node 3 dan tanpa distributed load. Setiap satu mempunyai stiffness sendiri k = EA/L<sub>e</sub>, dalam 10<sup>6</sup> kN/m; 3.2 ialah element dalam Worked Example 2.1. Ubah k<sub>1</sub>, k<sub>2</sub> dan P."],
    state: { k1: 3.2, k2: 3.2, P: 10 },
    controls: [
      { k: "k1", type: "range", label: ["Element 1, k<sub>1</sub>", "Element 1, k<sub>1</sub>"], min: 0.8, max: 8, step: 0.4, unit: "× 10⁶ kN/m", d: 1 },
      { k: "k2", type: "range", label: ["Element 2, k<sub>2</sub>", "Element 2, k<sub>2</sub>"], min: 0.8, max: 8, step: 0.4, unit: "× 10⁶ kN/m", d: 1 },
      { k: "P", type: "range", label: ["Load at node 3, P", "Load pada node 3, P"], min: 0, max: 20, step: 1, unit: "kN" }
    ],
    calc: function (s) {
      var K = [[s.k1, -s.k1, 0], [-s.k1, s.k1 + s.k2, -s.k2], [0, -s.k2, s.k2]], U2 = s.P / s.k1, U3 = U2 + s.P / s.k2;
      return { K: K, U2: U2, U3: U3, B1: K[0][1] * U2 + K[0][2] * U3 };
    },
    out: function (s, r) {
      return [
        { sym: "K<sub>22</sub>", v: r.K[1][1], d: 1, unit: "× 10<sup>6</sup> kN/m", sub: "k<sup>1</sup><sub>22</sub> + k<sup>2</sup><sub>11</sub> = k<sub>1</sub> + k<sub>2</sub>" },
        { sym: "U<sub>2</sub>", v: r.U2, d: 3, unit: "× 10<sup>−6</sup> m", sub: "P/k<sub>1</sub>" },
        { sym: "U<sub>3</sub>", v: r.U3, d: 3, unit: "× 10<sup>−6</sup> m", sub: "P/k<sub>1</sub> + P/k<sub>2</sub>" },
        { sym: ["Reaction B<sub>1</sub>", "Reaction B<sub>1</sub>"], v: sg(r.B1, 2), unit: "kN", tone: "good", sub: ["the struck row: K<sub>12</sub>U<sub>2</sub> = −P", "baris yang dibuang: K<sub>12</sub>U<sub>2</sub> = −P"] }
      ];
    },
    height: function (W) { return 186; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(76, (W - 96) / 3), ch = 36, gx = (W - 3 * cw) / 2, gy = 34, i, j;
      g.rect(gx, gy, 2 * cw, 2 * ch, "block"); g.rect(gx + cw, gy + ch, 2 * cw, 2 * ch, "conc"); g.rect(gx + cw, gy + ch, cw, ch, "mdiag");
      for (i = 0; i <= 3; i++) { g.line(gx, gy + i * ch, gx + 3 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 3 * ch, "mut"); }
      for (i = 0; i < 3; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, "U" + "₁₂₃".charAt(i), "mu sm", "m"); for (j = 0; j < 3; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(r.K[i][j], 1), i === 1 && j === 1 ? "ac" : "num", "m"); }
      g.line(gx - 6, gy + ch * 0.22, gx + 3 * cw + 6, gy + ch * 0.22, "badl"); g.line(gx + cw * 0.17, gy - 4, gx + cw * 0.17, gy + 3 * ch + 6, "badl");
      g.text(gx - 8, gy + ch * 1.5 + 4, g.L(["el. 1", "el. 1"]), "mu sm", "e"); g.text(gx + 3 * cw + 8, gy + ch * 2.5 + 4, g.L(["el. 2", "el. 2"]), "mu sm");
      g.text(W / 2, H - 22, g.L(["[K] × 10⁶ kN/m · row and column 1 struck out: U₁ = 0", "[K] × 10⁶ kN/m · baris dan lajur 1 dibuang: U₁ = 0"]), "mu sm", "m");
      g.text(W / 2, H - 6, g.L(["left to solve: rows and columns 2 and 3", "yang tinggal untuk diselesaikan: baris dan lajur 2 dan 3"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["Node 2 belongs to both elements, so their stiffnesses add there: K<sub>22</sub> = " + fx(s.k1, 1) + " + " + fx(s.k2, 1) + " = " + fx(r.K[1][1], 1) + ". Every row of [K] still adds to zero, which is why it is singular until row and column 1 are struck out. " + (s.k1 === s.k2 ? "With equal elements each stretches by the same amount, P/k." : "The stiffer element stretches less: " + fx(s.P / Math.max(s.k1, s.k2), 3) + " against " + fx(s.P / Math.min(s.k1, s.k2), 3) + " × 10<sup>−6</sup> m.") + " The struck row then returns the reaction, −P, whatever k<sub>1</sub> and k<sub>2</sub> are.",
              "Node 2 dimiliki oleh kedua-dua element, jadi stiffness kedua-duanya dijumlahkan di situ: K<sub>22</sub> = " + fx(s.k1, 1) + " + " + fx(s.k2, 1) + " = " + fx(r.K[1][1], 1) + ". Setiap baris [K] masih berjumlah sifar, sebab itulah ia singular sehingga baris dan lajur 1 dibuang. " + (s.k1 === s.k2 ? "Dengan element yang sama, setiap satu memanjang dengan jumlah yang sama, P/k." : "Element yang lebih kaku memanjang lebih sedikit: " + fx(s.P / Math.max(s.k1, s.k2), 3) + " berbanding " + fx(s.P / Math.min(s.k1, s.k2), 3) + " × 10<sup>−6</sup> m.") + " Baris yang dibuang kemudian memulangkan reaction, −P, walau apa pun nilai k<sub>1</sub> dan k<sub>2</sub>."];
    }
  });

  /* ------------------------------------------------------------------ §6: Worked Example 2.1 on finer meshes */
  function solve(n, P, q) {      /* n linear elements on the cantilever bar: assemble, strike row and column 1, solve (Thomas) */
    var Le = LB / n, k = EA / Le, d = [], R = [], U = [0], i, m, c = [], F = [];
    for (i = 1; i <= n; i++) { d.push(i < n ? 2 * k : k); R.push(i < n ? q * Le : q * Le / 2 + P); }
    c[0] = -k / d[0]; R[0] = R[0] / d[0];
    for (i = 1; i < n; i++) { m = d[i] + k * c[i - 1]; c[i] = -k / m; R[i] = (R[i] + k * R[i - 1]) / m; }
    for (i = n - 2; i >= 0; i--) R[i] -= c[i] * R[i + 1];
    for (i = 0; i < n; i++) U.push(R[i]);
    for (i = 0; i < n; i++) F.push(k * (U[i + 1] - U[i]));
    return { Le: Le, U: U, F: F, b1: k * (U[0] - U[1]) - q * Le / 2 };
  }
  RZMini.add("b2-mesh", {
    title: ["Worked Example 2.1 on a finer mesh", "Worked Example 2.1 dengan mesh yang lebih halus"],
    lead: ["The bar of the worked example (EA = 8 × 10<sup>6</sup> kN, L = 5 m, A = 0.04 m²), assembled and solved here with linear elements. Change the number of elements and the two loads.",
           "Bar dalam worked example (EA = 8 × 10<sup>6</sup> kN, L = 5 m, A = 0.04 m²), di-assemble dan diselesaikan di sini dengan linear element. Ubah bilangan element dan dua load itu."],
    state: { n: 2, P: 10, q: 2 },
    controls: [
      { k: "n", type: "seg", label: ["Linear elements", "Linear element"], opts: [[1, "1"], [2, "2"], [4, "4"], [8, "8"]] },
      { k: "P", type: "range", label: ["End load P", "End load P"], min: 0, max: 20, step: 1, unit: "kN" },
      { k: "q", type: "range", label: ["Distributed load q", "Distributed load q"], min: 0, max: 4, step: 0.5, unit: "kN/m", d: 1 }
    ],
    calc: function (s) {
      var n = +s.n, r = solve(n, s.P, s.q); r.n = n; r.F0 = s.P + s.q * LB; r.uL = 1e6 * (s.P * LB + s.q * LB * LB / 2) / EA; r.tip = 1e6 * r.U[n]; r.low = r.F0 > 0 ? 100 * (r.F0 - r.F[0]) / r.F0 : 0;
      return r;
    },
    out: function (s, r) {
      var same = r.low < 0.05;
      return [
        { sym: ["U at the tip", "U di hujung"], v: r.tip, d: 3, unit: "× 10<sup>−6</sup> m", tone: "good", sub: ["= the exact u(L): nodal values are exact", "= u(L) tepat: nilai nodal adalah tepat"] },
        { sym: ["EA du/dx, element 1", "EA du/dx, element 1"], v: r.F[0], d: 2, unit: "kN", tone: same ? "good" : "", sub: same ? ["equal to the exact F(0)", "sama dengan F(0) tepat"] : ["exact F(0) = " + fx(r.F0, 2) + " kN · " + fx(r.low, 1) + "% low", "F(0) tepat = " + fx(r.F0, 2) + " kN · " + fx(r.low, 1) + "% lebih rendah"] },
        { sym: ["b<sub>1</sub> from {b} = [k]{u} − {q}", "b<sub>1</sub> daripada {b} = [k]{u} − {q}"], v: sg(r.b1, 2), unit: "kN", tone: "good", sub: ["the reaction: exact on every mesh", "reaction: tepat pada setiap mesh"] },
        { sym: ["σ, element 1", "σ, element 1"], v: r.F[0] / AREA, d: 1, unit: "kN/m²", sub: "EA du/dx ÷ A" }
      ];
    },
    height: function (W) { return 200; },
    draw: function (g, s, r, W, H) {
      var x0 = 46, x1 = W - 66, yb = 168, ya = 40, i, xa, xb, y;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function Y(F) { return yb - (yb - ya) * F / 40; }
      g.line(x0, yb, x1, yb, "mut"); g.line(x0, ya - 6, x0, yb, "ink thick");
      g.line(X(0), Y(r.F0), X(LB), Y(s.P), "mut dash");
      for (i = 0; i < r.n; i++) {
        xa = X(i * r.Le); xb = X((i + 1) * r.Le); y = Y(r.F[i]); g.rect(xa, y, xb - xa, yb - y, "mdiag"); g.line(xa, y, xb, y, "acc");
        if (r.n <= 4) g.circle((xa + xb) / 2, y, 3.5, "dotgold");
        g.line(xb, yb - 4, xb, yb + 4, "ink");
      }
      g.text(x0 - 6, Y(r.F0) + 4, fx(r.F0, 1), "mu sm", "e"); g.text(x1 + 6, Y(s.P) + 4, fx(s.P, 1) + " kN", "mu sm");
      if (X(r.Le) - x0 >= 56) g.text(X(r.Le / 2), Y(r.F[0]) + 16, fx(r.F[0], 2), "ac", "m");
      g.text(W - 8, 14, g.L(["dashed: exact F(x) · steps: EA du/dx", "putus-putus: F(x) tepat · tangga: EA du/dx"]), "mu sm", "e");
      g.text(x0, H - 8, "0", "mu sm", "m"); g.text(x1, H - 8, "5 m", "mu sm", "m"); g.text((x0 + x1) / 2, H - 8, r.n + " × " + fx(r.Le, 3).replace(/0+$/, "").replace(/\.$/, "") + " m", "num", "m");
    },
    note: function (s, r) {
      if (s.q === 0) return ["With no distributed load the force is the same at every section, a linear element holds that exactly, and one element is enough: EA du/dx = P = " + fx(s.P, 0) + " kN on every mesh.",
                             "Tanpa distributed load, force adalah sama pada setiap keratan, linear element dapat memuatkannya dengan tepat, dan satu element sudah cukup: EA du/dx = P = " + fx(s.P, 0) + " kN pada setiap mesh."];
      return ["Each element carries one constant force, the exact force at its own midpoint, so at the support EA du/dx is low by qL<sub>e</sub>/2 = " + fx(s.q * r.Le / 2, 3) + " kN. Halving the elements halves that error. The nodal displacements and the end force from the element equation are exact on every mesh" + (r.n === 2 && s.P === 10 && s.q === 2 ? ": this is Worked Example 2.1, with 17.5 kN against 20 kN." : "."),
              "Setiap element membawa satu force malar, iaitu force tepat pada titik tengahnya sendiri, jadi di support EA du/dx lebih rendah sebanyak qL<sub>e</sub>/2 = " + fx(s.q * r.Le / 2, 3) + " kN. Membahagi dua element membahagi dua ralat itu. Nodal displacement dan end force daripada persamaan element adalah tepat pada setiap mesh" + (r.n === 2 && s.P === 10 && s.q === 2 ? ": inilah Worked Example 2.1, dengan 17.5 kN berbanding 20 kN." : ".")];
    }
  });
})();
