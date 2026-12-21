/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Buckling (Week 6), in §2 to §6 of the notes (§1 says what an eigenproblem is: no variable
   to move):
     bk-euler  §2  the mode number n and the length of a pinned column -> P_n = n²π²EI/L², its ratio to P_1, the mode   (the Euler result of §2)
     bk-kg     §3  the element length -> the sixteen entries of [k_G]                                                   (Eq. (5.82))
     bk-amp    §4  P/P_cr of a column with a small lateral load -> the amplification 1/(1 − P/P_cr)                      (the formula of §4)
     bk-mesh   §5  the pinned column of Worked Example 5.2 with 1, 2, 4 or 8 elements, a mode -> the FE load against
                   the exact one                                                                                        (Table 5.3)
     bk-K      §6  the end conditions and the length -> K, the effective length, P_cr                                    (the effective-length formula of §6)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page:
   EI = 26 666.7 kN m² (Worked Example 5.2); in §5 L = 4 m. bk-mesh assembles [K] and [K_G], strikes the two end
   deflections and finds each root of |[K] − P[K_G]| = 0 by bisection on the number of negative pivots of
   [K] − P[K_G] (it does not use the exact solution). src/tools/functest_mini.cjs checks the numbers against the
   notes (16 449.3 kN; 0.6, 0.1, 0.2667; 16 573.1, 80 000, 214 538, 400 000 kN and the rest of Table 5.3) and against
   the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, EI = 200e6 * Math.pow(0.2, 4) / 12, PI = Math.PI;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function kN(v) { var t = fx(v, v < 1e5 ? 1 : 0), p = t.split("."); return p[0].replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + (p[1] ? "." + p[1] : ""); }   /* a no-break space between the thousands */

  /* ------------------------------------------------------------------ §2: Euler's loads of a pinned column */
  RZMini.add("bk-euler", {
    title: ["A pinned column: one load for each mode", "Tiang pinned: satu load bagi setiap mode"],
    lead: ["A column pinned at both ends, EI = 26 666.7 kN m² as in Worked Example 5.2. sin kL = 0 allows kL = π, 2π, 3π …: choose the mode n and change the length.",
           "Tiang yang pinned pada kedua-dua hujung, EI = 26 666.7 kN m² seperti dalam Worked Example 5.2. sin kL = 0 membenarkan kL = π, 2π, 3π …: pilih mode n dan ubah panjang."],
    state: { n: 1, L: 4 },
    controls: [
      { k: "n", type: "seg", label: ["Mode n", "Mode n"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] },
      { k: "L", type: "range", label: ["Length L", "Panjang L"], min: 2, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var n = +s.n; return { n: n, P: n * n * PI * PI * EI / (s.L * s.L), P1: PI * PI * EI / (s.L * s.L) }; },
    out: function (s, r) {
      return [
        { sym: "P<sub>" + r.n + "</sub>", v: kN(r.P), unit: "kN", sub: "n²π²EI/L²" },
        { sym: "P<sub>n</sub>/P<sub>1</sub>", v: r.n * r.n, d: 0, sub: ["= n²", "= n²"] },
        { sym: ["Half-wave length", "Panjang separuh gelombang"], v: s.L / r.n, d: 3, unit: "m", sub: "L/n" }
      ];
    },
    height: function (W) { return 138; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 44, y0 = 62, a = 30, c = [], i, t;
      g.line(x0, y0, x1, y0, "mut dash");
      for (i = 0; i <= 80; i++) { t = i / 80; c.push([x0 + (x1 - x0) * t, y0 - a * Math.sin(r.n * PI * t)]); } g.poly(c, "acc");
      for (i = 1; i < r.n; i++) g.circle(x0 + (x1 - x0) * i / r.n, y0, 3.5, "dotgold");
      g.poly([[x0, y0], [x0 - 8, y0 + 12], [x0 + 8, y0 + 12], [x0, y0]], "mut"); g.poly([[x1, y0], [x1 - 8, y0 + 12], [x1 + 8, y0 + 12], [x1, y0]], "mut"); g.circle(x0, y0, 4, "ring"); g.circle(x1, y0, 4, "ring");
      g.text(x0 - 8, y0 - 12, "P →", "mu sm", "e"); g.text(x1 + 8, y0 - 12, "← P", "mu sm");
      g.text((x0 + x1) / 2, H - 22, "w = a₁ sin(" + (r.n === 1 ? "" : r.n) + "πx/L)", "num", "m"); g.text((x0 + x1) / 2, H - 6, g.L(["a₁ is any value: the amplitude is not fixed", "a₁ sebarang nilai: amplitud tidak ditentukan"]), "mu sm", "m");
    },
    note: function (s, r) {
      return r.n === 1
        ? ["The lowest load is the critical load: P<sub>cr</sub> = π²EI/L² = " + kN(r.P) + " kN" + (s.L === 4 ? ", the 16 449.3 kN of Worked Example 5.2" : "") + ". Doubling the length divides it by four. The ODE gives the shape and the load, never the amplitude.",
           "Load terendah ialah critical load: P<sub>cr</sub> = π²EI/L² = " + kN(r.P) + " kN" + (s.L === 4 ? ", iaitu 16 449.3 kN dalam Worked Example 5.2" : "") + ". Menggandakan panjang membahaginya dengan empat. ODE memberi bentuk dan load, tetapi tidak pernah amplitud."]
        : ["Mode " + r.n + " has " + r.n + " half-waves and needs " + (r.n * r.n) + " times the load of mode 1: each half-wave is a pinned column of length L/n. A real column reaches P<sub>1</sub> first, so the higher modes matter only if something holds the column at the gold points.",
           "Mode " + r.n + " mempunyai " + r.n + " separuh gelombang dan memerlukan " + (r.n * r.n) + " kali load mode 1: setiap separuh gelombang ialah tiang pinned sepanjang L/n. Tiang sebenar mencapai P<sub>1</sub> dahulu, jadi mode yang lebih tinggi hanya penting jika ada sesuatu yang menahan tiang pada titik emas itu."];
    }
  });

  /* ------------------------------------------------------------------ §3: the stress stiffness matrix */
  RZMini.add("bk-kg", {
    title: ["The stress stiffness matrix for your length", "Stress stiffness matrix bagi panjang anda"],
    lead: ["[k<sub>G</sub>] of (5.82) has no EI in it and no force: only the element length. Change L and read the sixteen entries.",
           "[k<sub>G</sub>] dalam (5.82) tidak mengandungi EI dan tiada force: hanya panjang element. Ubah L dan baca enam belas entrinya."],
    state: { L: 2 },
    controls: [{ k: "L", type: "range", label: ["Element length L", "Panjang element L"], min: 1, max: 6, step: 0.5, unit: "m", d: 1 }],
    calc: function (s) {
      var L = s.L, f = 1 / (30 * L), m = [[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L], [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]];
      return { k: m.map(function (row) { return row.map(function (v) { return v * f; }); }) };
    },
    out: function (s, r) {
      return [
        { sym: "k<sub>G11</sub>", v: r.k[0][0], d: 4, unit: "m<sup>−1</sup>", sub: "36/30L = 6/5L" },
        { sym: "k<sub>G12</sub>", v: r.k[0][1], d: 4, sub: ["3L/30L = 1/10, for every L", "3L/30L = 1/10, bagi setiap L"] },
        { sym: "k<sub>G22</sub> · k<sub>G24</sub>", v: sg(r.k[1][1], 4) + " · " + sg(r.k[1][3], 4), unit: "m", sub: "2L/15 · −L/30" }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(70, (W - 40) / 4), ch = 34, gx = (W - 4 * cw) / 2, gy = 30, i, j, lab = ["w₁", "θ₁", "w₂", "θ₂"];
      for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) if ((i % 2) && (j % 2)) g.rect(gx + j * cw, gy + i * ch, cw, ch, "block");
      for (i = 0; i <= 4; i++) { g.line(gx, gy + i * ch, gx + 4 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 4 * ch, "mut"); }
      for (i = 0; i < 4; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, lab[i], "mu sm", "m"); for (j = 0; j < 4; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(r.k[i][j], 4), "sm", "m"); }
      g.text(W / 2, H - 8, g.L(["shaded: the rotation–rotation entries", "berlorek: entri rotation–rotation"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The pattern of signs is that of [k], but the entries come from (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx), not from (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²). Multiplied by P in kN, k<sub>G11</sub> becomes kN/m like k<sub>11</sub>, so P[k<sub>G</sub>] is what a compressive load takes away from the stiffness. " + (s.L === 2 ? "With L = 2 m these are the entries of (5.85): 0.6, 0.1, 0.2667 and −0.0667." : "A longer element loses more rotational stiffness (2L/15) and less translational stiffness (6/5L)."),
              "Corak tandanya sama seperti [k], tetapi entrinya datang daripada (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx), bukan daripada (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²). Didarab dengan P dalam kN, k<sub>G11</sub> menjadi kN/m seperti k<sub>11</sub>, jadi P[k<sub>G</sub>] ialah apa yang diambil oleh compressive load daripada stiffness. " + (s.L === 2 ? "Dengan L = 2 m, inilah entri (5.85): 0.6, 0.1, 0.2667 dan −0.0667." : "Element yang lebih panjang kehilangan lebih banyak rotational stiffness (2L/15) dan kurang translational stiffness (6/5L).")];
    }
  });

  /* ------------------------------------------------------------------ §4: the amplification near the critical load */
  RZMini.add("bk-amp", {
    title: ["Why the column lets go: the amplification", "Mengapa tiang melepaskan: amplification"],
    lead: ["A pinned column with a small lateral load deflects by w<sub>0</sub>. Now add the axial load P and raise it towards P<sub>cr</sub>.",
           "Tiang pinned dengan lateral load yang kecil terpesong sebanyak w<sub>0</sub>. Sekarang tambah axial load P dan naikkannya menghampiri P<sub>cr</sub>."],
    state: { r: 0.8 },
    controls: [{ k: "r", type: "range", label: ["P/P<sub>cr</sub>", "P/P<sub>cr</sub>"], min: 0, max: 0.99, step: 0.01, d: 2 }],
    calc: function (s) { return { amp: 1 / (1 - s.r), left: 100 * (1 - s.r) }; },
    out: function (s, r) {
      return [
        { sym: "w/w<sub>0</sub>", v: r.amp, d: 2, tone: r.amp >= 10 ? "bad" : "", sub: "≈ 1/(1 − P/P<sub>cr</sub>)" },
        { sym: ["Stiffness left", "Stiffness yang tinggal"], v: r.left, d: 0, unit: "%", sub: ["of the stiffness with P = 0", "daripada stiffness dengan P = 0"] }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var x0 = 46, x1 = W - 28, yb = H - 34, ya = 18, c = [], i, t, v, top = 20, xs = x0 + (x1 - x0) * s.r, ys;
      function Y(a) { return yb - (yb - ya) * Math.min(a, top) / top; }
      g.line(x0, yb, x1, yb, "mut"); g.line(x0, ya, x0, yb, "mut"); g.line(x1, ya, x1, yb, "badl dash"); g.line(x0, Y(1), x1, Y(1), "grid");
      for (i = 0; i <= 95; i++) { t = i / 100; c.push([x0 + (x1 - x0) * t, Y(1 / (1 - t))]); } g.poly(c, "acc");
      ys = Y(r.amp); g.line(xs, yb, xs, ys, "gold dash"); g.circle(xs, ys, 5, "dotgold");
      g.text(Math.max(x0 + 52, xs - 9), Math.max(ya + 10, ys - 9), "× " + fx(r.amp, 2), "ac", "e");
      g.text(x0 - 6, Y(1) + 4, "1", "mu sm", "e"); g.text(x0 - 6, Y(10) + 4, "10", "mu sm", "e"); g.text(x0 - 6, ya + 6, "20", "mu sm", "e"); g.line(x0 - 3, Y(10), x0 + 3, Y(10), "mut");
      g.text(x0, H - 18, "0", "mu sm", "m"); g.text(x1, H - 18, "P = P_cr", "mu sm", "e"); g.text((x0 + x1) / 2, H - 4, "P/P_cr = " + fx(s.r, 2), "num", "m");
    },
    note: function (s, r) {
      return s.r === 0
        ? ["With no axial load the deflection is w<sub>0</sub>, the ordinary beam answer. Raise P.", "Tanpa axial load, deflection ialah w<sub>0</sub>, iaitu jawapan beam biasa. Naikkan P."]
        : ["At P = " + fx(s.r, 2) + " P<sub>cr</sub> the column keeps " + fx(r.left, 0) + "% of its lateral stiffness, so the same small load bends it " + fx(r.amp, 2) + " times as much" + (s.r === 0.8 ? " (the quick check below)" : "") + ". As P reaches P<sub>cr</sub> the stiffness [K] − P[K<sub>G</sub>] becomes singular: a deflection can then exist with no lateral load at all, which is the non-trivial solution of the eigenproblem.",
           "Pada P = " + fx(s.r, 2) + " P<sub>cr</sub>, tiang mengekalkan " + fx(r.left, 0) + "% daripada lateral stiffness-nya, jadi load kecil yang sama melenturkannya " + fx(r.amp, 2) + " kali lebih banyak" + (s.r === 0.8 ? " (semak cepat di bawah)" : "") + ". Apabila P mencapai P<sub>cr</sub>, stiffness [K] − P[K<sub>G</sub>] menjadi singular: deflection boleh wujud tanpa sebarang lateral load, iaitu penyelesaian non-trivial bagi eigenproblem."];
    }
  });

  /* ------------------------------------------------------------------ §5: Worked Example 5.2 on other meshes */
  function roots(n, L) {     /* n beam elements on a pinned column: the four lowest roots of |[K] − P[K_G]| = 0, by bisection */
    var Le = L / n, nd = 2 * (n + 1), K = [], G = [], i, j, e, a, b, c = EI / (Le * Le * Le), f = 1 / (30 * Le),
        ke = [[12 * c, 6 * Le * c, -12 * c, 6 * Le * c], [6 * Le * c, 4 * Le * Le * c, -6 * Le * c, 2 * Le * Le * c], [-12 * c, -6 * Le * c, 12 * c, -6 * Le * c], [6 * Le * c, 2 * Le * Le * c, -6 * Le * c, 4 * Le * Le * c]],
        ge = [[36 * f, 3 * Le * f, -36 * f, 3 * Le * f], [3 * Le * f, 4 * Le * Le * f, -3 * Le * f, -Le * Le * f], [-36 * f, -3 * Le * f, 36 * f, -3 * Le * f], [3 * Le * f, -Le * Le * f, -3 * Le * f, 4 * Le * Le * f]], free = [], m, out = [];
    for (i = 0; i < nd; i++) { K.push([]); G.push([]); for (j = 0; j < nd; j++) { K[i].push(0); G[i].push(0); } if (i !== 0 && i !== nd - 2) free.push(i); }
    for (e = 0; e < n; e++) for (a = 0; a < 4; a++) for (b = 0; b < 4; b++) { K[2 * e + a][2 * e + b] += ke[a][b]; G[2 * e + a][2 * e + b] += ge[a][b]; }
    m = free.length;
    function below(P) {      /* how many roots lie below P: the number of negative pivots of [K] − P[K_G] */
      var A = [], i, j, t, f, neg = 0;
      for (i = 0; i < m; i++) { A.push([]); for (j = 0; j < m; j++) A[i].push(K[free[i]][free[j]] - P * G[free[i]][free[j]]); }
      for (i = 0; i < m; i++) { if (Math.abs(A[i][i]) < 1e-9) A[i][i] = 1e-9; if (A[i][i] < 0) neg++; for (j = i + 1; j < m; j++) { f = A[j][i] / A[i][i]; if (f) for (t = i; t < m; t++) A[j][t] -= f * A[i][t]; } }
      return neg;
    }
    for (i = 1; i <= Math.min(4, m); i++) {
      var lo = 0, hi = 1e4, k; while (below(hi) < i) hi *= 2;
      for (k = 0; k < 60; k++) { var mid = (lo + hi) / 2; if (below(mid) >= i) hi = mid; else lo = mid; }
      out.push((lo + hi) / 2);
    }
    return out;
  }
  RZMini.add("bk-mesh", {
    title: ["Worked Example 5.2 on other meshes", "Worked Example 5.2 dengan mesh lain"],
    lead: ["The pinned column of the worked example (L = 4 m), assembled and solved here. Choose the number of elements and a mode, and compare the finite element load with Euler’s.",
           "Tiang pinned dalam worked example (L = 4 m), di-assemble dan diselesaikan di sini. Pilih bilangan element dan satu mode, dan bandingkan load finite element dengan load Euler."],
    state: { n: 2, mode: 1 },
    controls: [
      { k: "n", type: "seg", label: ["Elements", "Element"], opts: [[1, "1"], [2, "2"], [4, "4"], [8, "8"]] },
      { k: "mode", type: "seg", label: ["Mode", "Mode"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] }
    ],
    calc: function (s) {
      var n = +s.n, md = +s.mode, P = roots(n, 4), ex = [1, 2, 3, 4].map(function (i) { return i * i * PI * PI * EI / 16; });
      return { n: n, md: md, P: P, ex: ex, has: md <= P.length, err: md <= P.length ? 100 * (P[md - 1] - ex[md - 1]) / ex[md - 1] : null };
    },
    out: function (s, r) {
      if (!r.has) return [{ sym: "P<sub>" + r.md + "</sub>", v: "–", tone: "bad", sub: ["one element has two free dofs: two modes only", "satu element mempunyai dua dof bebas: dua mode sahaja"] }];
      return [
        { sym: ["P<sub>" + r.md + "</sub>, finite element", "P<sub>" + r.md + "</sub>, finite element"], v: kN(r.P[r.md - 1]), unit: "kN", sub: [r.n + " element" + (r.n > 1 ? "s" : "") + ", " + (2 * r.n) + " free dofs", r.n + " element, " + (2 * r.n) + " dof bebas"] },
        { sym: ["Exact", "Tepat"], v: kN(r.ex[r.md - 1]), unit: "kN", sub: "n²π²EI/L²" },
        { sym: ["Error", "Ralat"], v: "+" + fx(r.err, r.err < 0.1 ? 4 : 2), unit: "%", tone: r.err < 1 ? "good" : "", sub: ["always from above", "sentiasa dari atas"] }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var x0 = 70, x1 = W - 50, y0 = 30, dy = 28, i, rt, x;
      function X(q) { return x0 + (x1 - x0) * Math.min(q - 1, 0.6) / 0.6; }
      g.line(x0, y0 - 14, x0, y0 + 3 * dy + 14, "ink"); g.text(x0, H - 22, g.L(["exact", "tepat"]), "mu sm", "m"); g.text(x1, H - 22, "+60%", "mu sm", "m"); g.text((x0 + x1) / 2, H - 22, "+30%", "mu sm", "m"); g.line((x0 + x1) / 2, y0 - 14, (x0 + x1) / 2, y0 + 3 * dy + 14, "grid");
      for (i = 0; i < 4; i++) {
        g.text(x0 - 10, y0 + i * dy + 4, "mode " + (i + 1), i === r.md - 1 ? "ac" : "mu sm", "e");
        if (i < r.P.length) { rt = r.P[i] / r.ex[i]; x = X(rt); g.line(x0, y0 + i * dy, x, y0 + i * dy, i === r.md - 1 ? "acc" : "mut"); g.circle(x, y0 + i * dy, i === r.md - 1 ? 5 : 3.5, i === r.md - 1 ? "dotgold" : "ring"); g.text(x + 9, y0 + i * dy + 4, "+" + fx(100 * (rt - 1), rt - 1 < 0.001 ? 3 : 2) + "%", i === r.md - 1 ? "num" : "mu sm"); }
        else g.text(x0 + 10, y0 + i * dy + 4, g.L(["not in this mesh", "tiada dalam mesh ini"]), "mu sm");
      }
      g.text(W / 2, H - 6, g.L(["finite element load above the exact load, per mode", "load finite element di atas load tepat, bagi setiap mode"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.has) return ["With one element only θ<sub>1</sub> and θ<sub>2</sub> are free, so the reduced problem is 2 × 2 and has two roots: 12EI/L² and 60EI/L². A mesh can show only as many modes as it has free dofs.",
                          "Dengan satu element, hanya θ<sub>1</sub> dan θ<sub>2</sub> yang bebas, jadi reduced problem ialah 2 × 2 dan mempunyai dua punca: 12EI/L² dan 60EI/L². Sesuatu mesh hanya dapat menunjukkan bilangan mode sebanyak dof bebasnya."];
      return ["Every finite element load is above the exact one: the cubic elements make the column stiffer than it is. The lowest mode is caught first and the higher modes need more elements" + (r.n === 2 ? "; with two elements these are the 16 573.1, 80 000, 214 538 and 400 000 kN of the notes" : "") + ". Halving the elements divides the error of mode 1 by about 16.",
              "Setiap load finite element berada di atas load tepat: cubic element menjadikan tiang lebih kaku daripada yang sebenar. Mode terendah ditangkap dahulu dan mode yang lebih tinggi memerlukan lebih banyak element" + (r.n === 2 ? "; dengan dua element, inilah 16 573.1, 80 000, 214 538 dan 400 000 kN dalam nota" : "") + ". Membahagi dua element membahagi ralat mode 1 dengan kira-kira 16."];
    }
  });

  /* ------------------------------------------------------------------ §6: the effective length */
  var KL = 4.493409457909064, ENDS = {
    pp: { K: 1, w: function (t) { return Math.sin(PI * t); }, en: "pinned–pinned", ms: "pinned–pinned" },
    ff: { K: 2, w: function (t) { return 1 - Math.cos(PI * t / 2); }, en: "fixed–free", ms: "fixed–free" },
    fp: { K: 0.699, w: function (t) { return (Math.sin(KL * t) - KL * Math.cos(KL * t) + KL * (1 - t)) / 6.3; }, en: "fixed–pinned", ms: "fixed–pinned" },
    fx: { K: 0.5, w: function (t) { return (1 - Math.cos(2 * PI * t)) / 2; }, en: "fixed–fixed", ms: "fixed–fixed" }
  };
  RZMini.add("bk-K", {
    title: ["End conditions and the effective length", "Keadaan hujung dan effective length"],
    lead: ["One column, EI = 26 666.7 kN m², with four ways of holding its ends (base first). Choose the ends and change the length.",
           "Satu tiang, EI = 26 666.7 kN m², dengan empat cara menahan hujungnya (tapak dahulu). Pilih keadaan hujung dan ubah panjang."],
    state: { e: "ff", L: 6 },
    controls: [
      { k: "e", type: "seg", label: ["Ends (base–top)", "Hujung (tapak–atas)"], opts: [["pp", "pinned–pinned"], ["ff", "fixed–free"], ["fp", "fixed–pinned"], ["fx", "fixed–fixed"]] },
      { k: "L", type: "range", label: ["Length L", "Panjang L"], min: 2, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var c = ENDS[s.e], Le = c.K * s.L; return { c: c, Le: Le, P: PI * PI * EI / (Le * Le), rel: 1 / (c.K * c.K) }; },
    out: function (s, r) {
      return [
        { sym: "K", v: r.c.K, d: 3, sub: [r.c.en, r.c.ms] },
        { sym: "L<sub>eff</sub> = KL", v: r.Le, d: 2, unit: "m", sub: ["the pinned column that buckles at the same load", "tiang pinned yang buckle pada load yang sama"] },
        { sym: "P<sub>cr</sub>", v: kN(r.P), unit: "kN", sub: "π²EI/(KL)²" },
        { sym: ["Against pinned–pinned", "Berbanding pinned–pinned"], v: "× " + fx(r.rel, 2), sub: "1/K²" }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2 - 20, yb = H - 30, yt = 22, a = 34, c = [], i, t, e = s.e, xt = cx + a * r.c.w(1);
      g.line(cx, yb, cx, yt, "mut dash");
      for (i = 0; i <= 60; i++) { t = i / 60; c.push([cx + a * r.c.w(t), yb - (yb - yt) * t]); } g.poly(c, "acc");
      if (e === "pp") { g.poly([[cx, yb], [cx - 9, yb + 12], [cx + 9, yb + 12], [cx, yb]], "mut"); g.circle(cx, yb, 4, "ring"); }
      else { g.line(cx - 16, yb, cx + 16, yb, "ink thick"); for (i = -2; i <= 2; i++) g.line(cx + 7 * i, yb, cx + 7 * i - 5, yb + 8, "mut"); }
      if (e === "pp" || e === "fp") { g.circle(xt, yt, 4, "ring"); g.line(xt + 6, yt - 9, xt + 6, yt + 9, "mut"); }
      if (e === "fx") { g.line(cx - 16, yt, cx + 16, yt, "ink thick"); for (i = -2; i <= 2; i++) g.line(cx + 7 * i, yt, cx + 7 * i + 5, yt - 8, "mut"); }
      if (e === "ff") g.circle(xt, yt, 4, "dotgold");
      g.text(xt + (e === "ff" ? 12 : 16), yt + 4, "P ↓", "mu sm");
      g.text(cx + 70, (yb + yt) / 2 - 8, "L = " + fx(s.L, 1) + " m", "mu sm"); g.text(cx + 70, (yb + yt) / 2 + 10, "KL = " + fx(r.Le, 2) + " m", "ac");
      g.text(W / 2, H - 6, g.L(["the buckling mode (amplitude not to scale)", "buckling mode (amplitud bukan mengikut skala)"]), "mu sm", "m");
    },
    note: function (s, r) {
      return { pp: ["The reference case: one half sine wave between the pins, K = 1.", "Kes rujukan: satu separuh gelombang sinus di antara dua pin, K = 1."],
               ff: ["A flagpole: the mode is a quarter wave, half of the half-wave of a pinned column twice as long. So K = 2, L<sub>eff</sub> = 2L" + (s.L === 6 ? " = 12 m (the quick check below)" : "") + ", and the column carries a quarter of the pinned load.", "Seperti tiang bendera: mode-nya ialah suku gelombang, iaitu separuh daripada separuh gelombang bagi tiang pinned yang dua kali lebih panjang. Jadi K = 2, L<sub>eff</sub> = 2L" + (s.L === 6 ? " = 12 m (semak cepat di bawah)" : "") + ", dan tiang membawa satu perempat daripada load pinned."],
               fp: ["The fixed base stiffens the column: the part between the pin and the point of zero moment behaves as a pinned column of length 0.699L, so P<sub>cr</sub> is about twice the pinned load.", "Tapak fixed menjadikan tiang lebih kaku: bahagian di antara pin dan titik moment sifar berkelakuan seperti tiang pinned sepanjang 0.699L, jadi P<sub>cr</sub> kira-kira dua kali load pinned."],
               fx: ["Both ends held against rotation: the middle half of the column, between the two points of zero moment, is a pinned column of length L/2. K = 0.5 and P<sub>cr</sub> is four times the pinned load.", "Kedua-dua hujung ditahan daripada berputar: separuh tengah tiang, di antara dua titik moment sifar, ialah tiang pinned sepanjang L/2. K = 0.5 dan P<sub>cr</sub> empat kali load pinned."] }[s.e];
    }
  });
})();
