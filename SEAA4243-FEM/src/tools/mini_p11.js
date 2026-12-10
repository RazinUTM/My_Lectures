/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Bar Element, Part 1 (Week 1), in §3 to §5 of the notes (§1 is the idea, §2 has the Slice
   Explorer beside it and §6 is the pipeline: no variable to move):
     b1-exact    §3  P, q and a section x of the worked example -> F(x), u(x), u(L), F(0)                         (Eq. (1.4))
     b1-colloc   §4  the collocation point of a quadratic guess under the parabolic load of §5 -> a_3, the area
                     left under R, the force at the support, the tip displacement
     b1-weight   §5  one weight, 1, x or x², on the same guess -> the two areas of w R, a_3, the force at the
                     support, the tip displacement                                                                (Eq. (1.23))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the bar
   of Worked Examples 1.1 and 1.2, EA = 8 × 10⁶ kN and L = 5 m; in §4 and §5 the load q = q0 x²/L² and the guess
   u = a1 + a2 x + a3 x², with a1 and a2 from the two boundary conditions. src/tools/functest_mini.cjs checks the
   numbers against the notes (9.375 × 10⁻⁶ m, 20 kN; 12.50 against 13.33 kN, −10.0 % and −6.7 %) and against the
   formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, EA = 8e6, LB = 5;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function pct(v, ex) { var e = 100 * (v - ex) / ex; return Math.abs(e) < 0.05 ? null : (e > 0 ? "+" : "−") + fx(Math.abs(e), 1) + "%"; }
  function cmp(v, ex, d, unit) {
    var p = pct(v, ex);
    unit = unit ? " " + unit : "";
    return p ? ["exact " + fx(ex, d) + unit + " · " + p, "tepat " + fx(ex, d) + unit + " · " + p] : ["equal to the exact value", "sama dengan nilai tepat"];
  }
  /* the two areas of a curve f on [0, L] that crosses zero once, at xz: negative before, positive after */
  function areas(g, f, xz, X, Y, y0) {
    var a = [[X(0), y0]], b = [[X(xz), y0]], i, N = 30, x;
    for (i = 0; i <= N; i++) { x = xz * i / N; a.push([X(x), Y(f(x))]); } a.push([X(xz), y0]);
    for (i = 0; i <= N; i++) { x = xz + (LB - xz) * i / N; b.push([X(x), Y(f(x))]); } b.push([X(LB), y0]);
    if (xz > 0.01) g.poly(a, "conc"); if (xz < LB - 0.01) g.poly(b, "mdiag");
  }

  /* ------------------------------------------------------------------ §3: the exact solution */
  RZMini.add("b1-exact", {
    title: ["The exact solution, at any section", "Penyelesaian tepat, pada sebarang keratan"],
    lead: ["The bar of the worked example: EA = 8 × 10<sup>6</sup> kN, L = 5 m, fixed at x = 0. Change the end load P and the distributed load q, and move the section x.",
           "Bar dalam worked example: EA = 8 × 10<sup>6</sup> kN, L = 5 m, tetap pada x = 0. Ubah end load P dan distributed load q, dan gerakkan keratan x."],
    state: { P: 10, q: 2, x: 2.5 },
    controls: [
      { k: "x", type: "range", label: ["Section x", "Keratan x"], min: 0, max: 5, step: 0.25, unit: "m", d: 2 },
      { k: "P", type: "range", label: ["End load P", "End load P"], min: 0, max: 20, step: 1, unit: "kN" },
      { k: "q", type: "range", label: ["Distributed load q", "Distributed load q"], min: 0, max: 4, step: 0.5, unit: "kN/m", d: 1 }
    ],
    calc: function (s) {
      var F = function (x) { return s.P + s.q * (LB - x); }, u = function (x) { return 1e6 * ((s.P + s.q * LB) * x - s.q * x * x / 2) / EA; };
      return { F: F, u: u, Fx: F(s.x), ux: u(s.x), uL: u(LB), F0: F(0) };
    },
    out: function (s, r) {
      return [
        { sym: "F(x)", v: r.Fx, d: 2, unit: "kN", sub: ["P + q(L − x), at x = " + fx(s.x, 2) + " m", "P + q(L − x), pada x = " + fx(s.x, 2) + " m"] },
        { sym: "u(x)", v: r.ux, d: 3, unit: "× 10<sup>−6</sup> m", sub: "(P + qL)x/EA − qx²/2EA" },
        { sym: "u(L)", v: r.uL, d: 3, unit: "× 10<sup>−6</sup> m", sub: ["the tip displacement", "tip displacement"] },
        { sym: "F(0)", v: r.F0, d: 2, unit: "kN", sub: ["= P + qL, the whole load", "= P + qL, keseluruhan load"] }
      ];
    },
    height: function (W) { return 232; },
    draw: function (g, s, r, W, H) {
      var x0 = 46, x1 = W - 74, fa = 20, fb = 92, ua = 116, ub = 200, pts = [], i, N = 40, xs = x0 + (x1 - x0) * s.x / LB;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function YF(F) { return fb - (fb - fa) * F / 40; } function YU(u) { return ub - (ub - ua) * u / 20; }
      g.poly([[x0, fb], [x0, YF(r.F0)], [x1, YF(s.P)], [x1, fb]], "mdiag"); g.line(x0, fb, x1, fb, "mut"); g.line(x0, fa - 6, x0, fb, "ink thick");
      g.text(x0 - 6, YF(r.F0) + 4, fx(r.F0, 1), "num", "e"); g.text(x1 + 6, YF(s.P) + 4, fx(s.P, 1) + " kN", "num"); g.text(x1 - 4, fa + 4, "F(x)", "mu sm", "e");
      g.line(x0, ub, x1, ub, "mut"); g.line(x0, ua - 6, x0, ub, "ink thick");
      for (i = 0; i <= N; i++) pts.push([X(LB * i / N), YU(r.u(LB * i / N))]); g.poly(pts, "acc");
      g.text(x1 + 6, YU(r.uL) + 4, fx(r.uL, 3), "ac"); g.text(x1 + 6, YU(r.uL) + 18, "× 10⁻⁶ m", "mu sm"); g.text(x0 + 7, ua + 2, "u(x)", "mu sm");
      g.line(xs, fa - 4, xs, ub, "gold dash"); g.circle(xs, YF(r.Fx), 4.5, "dotgold"); g.circle(xs, YU(r.ux), 4.5, "dotgold");
      if (xs > x0 + 52) g.text(x0, H - 8, "0", "mu sm", "m"); if (xs < x1 - 70) g.text(x1, H - 8, "5 m", "mu sm", "m"); g.text(Math.min(x1 - 30, Math.max(x0 + 30, xs)), H - 8, "x = " + fx(s.x, 2), "num", "m");
    },
    note: function (s, r) {
      if (s.q === 0) return ["With q = 0 the same force, P = " + fx(s.P, 0) + " kN, crosses every section, so u is a straight line and u(L) = PL/EA: the elongation formula of Mechanics of Materials.",
                             "Dengan q = 0, force yang sama, P = " + fx(s.P, 0) + " kN, melintasi setiap keratan, jadi u ialah garis lurus dan u(L) = PL/EA: formula pemanjangan daripada Mekanik Bahan."];
      return ["F at a section is the end load plus the distributed load still to its right. The slope of u is the strain, du/dx = F/EA, so u is steepest at the support, where F = " + fx(r.F0, 1) + " kN, and flattest at the tip, where F = P = " + fx(s.P, 0) + " kN" + (s.P === 0 ? " (a free end: zero slope)" : "") + ".",
              "F pada satu keratan ialah end load ditambah distributed load yang masih di sebelah kanannya. Kecerunan u ialah strain, du/dx = F/EA, jadi u paling curam di support, di mana F = " + fx(r.F0, 1) + " kN, dan paling landai di hujung, di mana F = P = " + fx(s.P, 0) + " kN" + (s.P === 0 ? " (hujung bebas: kecerunan sifar)" : "") + "."];
    }
  });

  /* ------------------------------------------------------------------ §4 and §5: the parabolic load and a quadratic guess */
  var PP = 10, Q0 = 2;                                   /* the numbers of §5: P = 10 kN, q0 = 2 kN/m */
  function exact(P, q0) { return { F0: P + q0 * LB / 3, uL: 1e6 * (P * LB + q0 * LB * LB / 4) / EA }; }

  RZMini.add("b1-colloc", {
    title: ["Does it matter where we collocate?", "Adakah titik collocation itu penting?"],
    lead: ["Worked Example 1.1 was exact because its guess could hold the answer. Take the case of §5 instead: the parabolic load q = q<sub>0</sub>x²/L² (q<sub>0</sub> = 2 kN/m, P = 10 kN) and a quadratic guess, so one constant a<sub>3</sub> is left and one collocation point x<sub>c</sub> fixes it. Move the point.",
           "Worked Example 1.1 tepat kerana guess-nya dapat memuatkan jawapan. Ambil pula kes §5: parabolic load q = q<sub>0</sub>x²/L² (q<sub>0</sub> = 2 kN/m, P = 10 kN) dan guess kuadratik, jadi tinggal satu pemalar a<sub>3</sub> dan satu titik collocation x<sub>c</sub> menentukannya. Gerakkan titik itu."],
    state: { t: 0.5 },
    controls: [
      { k: "t", type: "range", label: ["Collocation point x<sub>c</sub>/L", "Titik collocation x<sub>c</sub>/L"], min: 0.2, max: 1, step: 0.01, d: 2 },
      { type: "jump", label: ["Named points", "Titik bernama"], opts: [[["L/2 (the notes)", "L/2 (nota)"], function (s) { s.t = 0.5; }], ["L/√3", function (s) { s.t = 1 / Math.sqrt(3); }], ["L/√2", function (s) { s.t = Math.SQRT1_2; }]] }
    ],
    calc: function (s) {
      var t2 = s.t * s.t, ex = exact(PP, Q0), R = function (x) { return Q0 * (x * x / (LB * LB) - t2); };
      return { R: R, a3: -1e8 * Q0 * t2 / (2 * EA), neg: -2 * Q0 * LB * t2 * s.t / 3, net: Q0 * LB * (1 / 3 - t2), F0: PP + Q0 * LB * t2, uL: 1e6 * (PP * LB + Q0 * LB * LB * t2 / 2) / EA, ex: ex, xc: s.t * LB };
    },
    out: function (s, r) {
      var z = Math.abs(r.net) < 0.02;
      return [
        { sym: "a<sub>3</sub>", v: r.a3, d: 3, unit: "× 10<sup>−8</sup> m<sup>−1</sup>", sub: ["from R(x<sub>c</sub>) = 0", "daripada R(x<sub>c</sub>) = 0"] },
        { sym: ["Area under R", "Luas di bawah R"], v: sg(r.net, 3), unit: "kN", tone: z ? "good" : "", sub: sg(r.neg, 3) + " + " + fx(Math.max(0, r.net - r.neg), 3) },
        { sym: ["Force at the support", "Force di support"], v: r.F0, d: 2, unit: "kN", tone: pct(r.F0, r.ex.F0) ? "" : "good", sub: cmp(r.F0, r.ex.F0, 2, "kN") },
        { sym: "u(L)", v: r.uL, d: 3, unit: "× 10<sup>−6</sup> m", tone: pct(r.uL, r.ex.uL) ? "" : "good", sub: cmp(r.uL, r.ex.uL, 3, "") }
      ];
    },
    height: function (W) { return 188; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 44, y0 = 86, h = 58, xc = x0 + (x1 - x0) * s.t;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function Y(v) { return y0 - h * v / Q0; }
      areas(g, r.R, r.xc, X, Y, y0); g.line(x0, y0, x1, y0, "ink"); g.line(x0, y0 - h - 8, x0, y0 + h + 8, "mut");
      var c = [], i; for (i = 0; i <= 40; i++) c.push([X(LB * i / 40), Y(r.R(LB * i / 40))]); g.poly(c, "acc");
      g.circle(xc, y0, 5, "dotgold"); g.text(Math.min(x1 - 40, Math.max(x0 + 40, xc)), y0 - 10, "R = 0", "ac", "m");
      g.text(x0 + 6, Y(r.R(0)) + 15, sg(r.neg, 2), "num");
      if (s.t < 0.97) g.text(x1 - 6, y0 + 17, "+" + fx(r.net - r.neg, 2), "num", "e");
      g.text(x0 + 6, y0 - h - 2, "R(x), kN/m", "mu sm"); g.text(x0, H - 6, "0", "mu sm", "m"); if (xc < x1 - 84) g.text(x1, H - 6, "5 m", "mu sm", "m");
      g.text(Math.min(x1 - 44, Math.max(x0 + 44, xc)), H - 6, "x_c = " + fx(r.xc, 2) + " m", "num", "m");
    },
    note: function (s, r) {
      if (Math.abs(s.t - 1 / Math.sqrt(3)) < 0.006)
        return ["At x<sub>c</sub> = L/√3 the two areas cancel, so the bar as a whole is in equilibrium and the force at the support is exact: this point gives the same a<sub>3</sub> as the weight 1 of §5. But nothing in collocation told us to choose it, and the tip is still 6.7% low.",
                "Pada x<sub>c</sub> = L/√3 dua luas itu saling membatalkan, jadi bar secara keseluruhan berada dalam equilibrium dan force di support adalah tepat: titik ini memberi a<sub>3</sub> yang sama seperti weight 1 dalam §5. Tetapi tiada apa dalam collocation yang menyuruh kita memilihnya, dan tip displacement masih 6.7% lebih rendah."];
      if (Math.abs(s.t - Math.SQRT1_2) < 0.006)
        return ["At x<sub>c</sub> = L/√2 the tip displacement is exact, but the force at the support is 15.00 kN, 12.5% high. One point cannot serve both: the answer of collocation depends on where we choose to look.",
                "Pada x<sub>c</sub> = L/√2 tip displacement adalah tepat, tetapi force di support ialah 15.00 kN, 12.5% lebih tinggi. Satu titik tidak dapat memenuhi kedua-duanya: jawapan collocation bergantung pada titik yang kita pilih."];
      return ["R is zero at x<sub>c</sub> only: negative before it, positive after it. The area left under R, " + sg(r.net, 3) + " kN, is exactly the force " + (r.net > 0 ? "missing" : "in excess") + " at the support: " + fx(r.F0, 2) + " against " + fx(r.ex.F0, 2) + " kN. Collocation looks at one point and does not see this." + (Math.abs(s.t - 0.5) < 0.006 ? " This is the case of the notes: reaction 12.50 kN, tip 10.0% low." : ""),
              "R sifar pada x<sub>c</sub> sahaja: negatif sebelumnya, positif selepasnya. Luas yang tinggal di bawah R, " + sg(r.net, 3) + " kN, ialah tepat force yang " + (r.net > 0 ? "kurang" : "berlebihan") + " di support: " + fx(r.F0, 2) + " berbanding " + fx(r.ex.F0, 2) + " kN. Collocation melihat satu titik sahaja dan tidak nampak perkara ini." + (Math.abs(s.t - 0.5) < 0.006 ? " Inilah kes dalam nota: reaction 12.50 kN, tip displacement 10.0% lebih rendah." : "")];
    }
  });

  RZMini.add("b1-weight", {
    title: ["One weight, one equation: what each weight keeps exact", "Satu weight, satu persamaan: apa yang setiap weight kekalkan tepat"],
    lead: ["The same parabolic load q = q<sub>0</sub>x²/L² and quadratic guess. Now a<sub>3</sub> comes from one weighted residual, ∫ w R dx = 0. Choose the weight, and change the loads.",
           "Parabolic load q = q<sub>0</sub>x²/L² dan guess kuadratik yang sama. Sekarang a<sub>3</sub> diperoleh daripada satu weighted residual, ∫ w R dx = 0. Pilih weight, dan ubah load."],
    state: { n: 0, P: 10, q0: 2 },
    controls: [
      { k: "n", type: "seg", label: ["Weight w", "Weight w"], opts: [[0, "w = 1"], [1, "w = x"], [2, "w = x²"]] },
      { k: "P", type: "range", label: ["End load P", "End load P"], min: 0, max: 20, step: 1, unit: "kN" },
      { k: "q0", type: "range", label: ["Load intensity q<sub>0</sub>", "Keamatan load q<sub>0</sub>"], min: 0.5, max: 4, step: 0.5, unit: "kN/m", d: 1 }
    ],
    calc: function (s) {
      var n = +s.n, c2 = (n + 1) / (n + 3), xz = LB * Math.sqrt(c2), f = function (x) { return Math.pow(x, n) * s.q0 * (x * x / (LB * LB) - c2); },
          G = function (x) { return s.q0 * (Math.pow(x, n + 3) / ((n + 3) * LB * LB) - c2 * Math.pow(x, n + 1) / (n + 1)); };
      return { n: n, f: f, xz: xz, A: -G(xz), a3: -1e8 * s.q0 * c2 / (2 * EA), F0: s.P + s.q0 * LB * c2, uL: 1e6 * (s.P * LB + s.q0 * LB * LB * c2 / 2) / EA, ex: exact(s.P, s.q0), fmax: Math.max(Math.abs(f(LB)), Math.abs(f(n ? xz * Math.sqrt(n / (n + 2)) : 0))) };
    },
    out: function (s, r) {
      return [
        { sym: ["Areas of w R", "Luas w R"], v: "−" + fx(r.A, 3) + " + " + fx(r.A, 3), unit: ["kN", "kN m", "kN m²"][r.n], sub: ["= 0: they cancel, ∫ w R dx = 0", "= 0: saling membatalkan, ∫ w R dx = 0"] },
        { sym: "a<sub>3</sub>", v: r.a3, d: 3, unit: "× 10<sup>−8</sup> m<sup>−1</sup>", sub: ["−q<sub>0</sub>/6EA", "−q<sub>0</sub>/4EA", "−3q<sub>0</sub>/10EA"][r.n] },
        { sym: ["Force at the support", "Force di support"], v: r.F0, d: 2, unit: "kN", tone: pct(r.F0, r.ex.F0) ? "" : "good", sub: cmp(r.F0, r.ex.F0, 2, "kN") },
        { sym: "u(L)", v: r.uL, d: 3, unit: "× 10<sup>−6</sup> m", tone: pct(r.uL, r.ex.uL) ? "" : "good", sub: cmp(r.uL, r.ex.uL, 3, "") }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 44, y0 = 96, h = 62, xz = x0 + (x1 - x0) * r.xz / LB, c = [], i;
      function X(x) { return x0 + (x1 - x0) * x / LB; } function Y(v) { return y0 - h * v / r.fmax; }
      areas(g, r.f, r.xz, X, Y, y0); g.line(x0, y0, x1, y0, "ink"); g.line(x0, y0 - h - 8, x0, y0 + h * 0.75, "mut");
      for (i = 0; i <= 40; i++) c.push([X(LB * i / 40), Y(r.f(LB * i / 40))]); g.poly(c, "acc");
      g.circle(xz, y0, 4.5, "dotgold");
      var xm = r.n ? r.xz * Math.sqrt(r.n / (r.n + 2)) : 0;
      g.text(Math.max(x0 + 26, X(xm)), Y(r.f(xm)) + 15, "−" + fx(r.A, 2), "num", "m"); g.text(x1 - 6, y0 + 17, "+" + fx(r.A, 2), "num", "e");
      g.text(x0 + 6, y0 - h - 2, ["w R = R", "w R = x R", "w R = x² R"][r.n], "mu sm"); g.text(x0, H - 6, "0", "mu sm", "m"); if (xz < x1 - 84) g.text(x1, H - 6, "5 m", "mu sm", "m");
      g.text(Math.min(x1 - 34, xz), H - 6, "x = " + fx(r.xz, 2) + " m", "num", "m"); g.text(xz, y0 - 10, "R = 0", "ac", "m");
    },
    note: function (s, r) {
      return [
        ["Weight 1: the equation is ∫ R dx = 0, the equilibrium of the whole bar. The force at the support is exact, " + fx(r.F0, 2) + " kN = P + q<sub>0</sub>L/3, for any P and q<sub>0</sub>; the tip displacement is not" + (s.P === 10 && s.q0 === 2 ? " (6.7% low, as in the notes)" : "") + ".",
         "Weight 1: persamaannya ialah ∫ R dx = 0, iaitu equilibrium seluruh bar. Force di support adalah tepat, " + fx(r.F0, 2) + " kN = P + q<sub>0</sub>L/3, bagi sebarang P dan q<sub>0</sub>; tip displacement pula tidak" + (s.P === 10 && s.q0 === 2 ? " (6.7% lebih rendah, seperti dalam nota)" : "") + "."],
        ["Weight x: the equation balances the moment of the residual about x = 0, and that makes the tip displacement exact for any P and q<sub>0</sub>. The price is the force at the support: " + fx(r.F0, 2) + " against " + fx(r.ex.F0, 2) + " kN. With one constant, one weight keeps one thing exact.",
         "Weight x: persamaannya mengimbangkan moment residual terhadap x = 0, dan itu menjadikan tip displacement tepat bagi sebarang P dan q<sub>0</sub>. Harganya ialah force di support: " + fx(r.F0, 2) + " berbanding " + fx(r.ex.F0, 2) + " kN. Dengan satu pemalar, satu weight mengekalkan satu perkara sahaja yang tepat."],
        ["Weight x² alone keeps neither exact: it pushes the zero of R towards the tip, x = " + fx(r.xz, 2) + " m. In Worked Example 1.2 the three weights 1, x and x² are used together, one equation each, with three constants to find.",
         "Weight x² sahaja tidak mengekalkan mana-mana satu pun tepat: ia menolak titik sifar R ke arah hujung, x = " + fx(r.xz, 2) + " m. Dalam Worked Example 1.2 tiga weight 1, x dan x² digunakan bersama, satu persamaan setiap satu, dengan tiga pemalar untuk dicari."]
      ][r.n].slice();
    }
  });
})();
