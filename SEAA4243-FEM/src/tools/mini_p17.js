/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Vibration (Week 7), in §1 to §5 of the notes (§6 is the frame example with its own data
   and the review table: no variable to move):
     vb-sdof   §1  one spring k and one mass m -> ω, f, T and the motion over one second                              (ω² = k/m)
     vb-bar    §2  the mode n and the length of the fixed–free bar -> ω_n, f_n, the mode shape                       (the exact frequencies of §2)
     vb-mass   §3  the total mass of a bar element, consistent or lumped -> its mass matrix and what one element
                   then gives for ω_1                                                                                (Eqs (5.18), (5.23))
     vb-barfe  §4  the fixed–free bar with 1, 2, 4 or 8 elements, a mode -> ω against the exact one                   (the hand results of §4)
     vb-beam   §5  the cantilever of Worked Example 5.1 with 1, 2, 4 or 8 elements, a mode -> ω against the exact one (Table 5.2)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the
   data of Worked Example 5.1, E = 200 × 10⁶ kN/m², A = 0.04 m², ρ = 76 (so ρA = 3.04), EI = 26 666.7 kN m², L = 4 m.
   vb-barfe and vb-beam assemble [K] and the consistent [M], strike the held dofs and find each root of
   |[K] − λ[M]| = 0 by bisection on the number of negative pivots of [K] − λ[M] (they do not use the exact solution).
   src/tools/functest_mini.cjs checks the numbers against the notes (20 rad/s; 637.04, 1911.13, 3185.21; 702.44,
   653.52, 2282.98; 20.59, 130.08, 439.94, 1276.91 and Table 5.2) and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, PI = Math.PI, E = 200e6, AR = 0.04, RHO = 76, EI = E * Math.pow(0.2, 4) / 12, EA = E * AR, RA = RHO * AR, CW = Math.sqrt(E / RHO), LB = 4;
  /* the lowest `want` roots of |[K] − λ[M]| = 0 on the free dofs, by bisection on the count of negative pivots */
  function roots(K, M, free, want) {
    var m = free.length, out = [], i;
    function below(lam) {
      var A = [], i, j, t, f, neg = 0;
      for (i = 0; i < m; i++) { A.push([]); for (j = 0; j < m; j++) A[i].push(K[free[i]][free[j]] - lam * M[free[i]][free[j]]); }
      for (i = 0; i < m; i++) { if (Math.abs(A[i][i]) < 1e-12) A[i][i] = 1e-12; if (A[i][i] < 0) neg++; for (j = i + 1; j < m; j++) { f = A[j][i] / A[i][i]; if (f) for (t = i; t < m; t++) A[j][t] -= f * A[i][t]; } }
      return neg;
    }
    for (i = 1; i <= Math.min(want, m); i++) { var lo = 0, hi = 1, k; while (below(hi) < i) hi *= 2; for (k = 0; k < 70; k++) { var mid = (lo + hi) / 2; if (below(mid) >= i) hi = mid; else lo = mid; } out.push((lo + hi) / 2); }
    return out;
  }
  function zeros(n) { var a = [], i, j; for (i = 0; i < n; i++) { a.push([]); for (j = 0; j < n; j++) a[i].push(0); } return a; }
  function barFE(n) {
    var Le = LB / n, K = zeros(n + 1), M = zeros(n + 1), e, a, b, ke = [[1, -1], [-1, 1]], me = [[2, 1], [1, 2]], free = [];
    for (e = 0; e < n; e++) for (a = 0; a < 2; a++) for (b = 0; b < 2; b++) { K[e + a][e + b] += EA / Le * ke[a][b]; M[e + a][e + b] += RA * Le / 6 * me[a][b]; }
    for (e = 1; e <= n; e++) free.push(e);
    return roots(K, M, free, 3).map(Math.sqrt);
  }
  function beamFE(n) {
    var L = LB / n, K = zeros(2 * n + 2), M = zeros(2 * n + 2), e, a, b, c = EI / (L * L * L), f = RA * L / 420, free = [],
        ke = [[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]],
        me = [[156, 22 * L, 54, -13 * L], [22 * L, 4 * L * L, 13 * L, -3 * L * L], [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L * L, -22 * L, 4 * L * L]];
    for (e = 0; e < n; e++) for (a = 0; a < 4; a++) for (b = 0; b < 4; b++) { K[2 * e + a][2 * e + b] += c * ke[a][b]; M[2 * e + a][2 * e + b] += f * me[a][b]; }
    for (e = 2; e < 2 * n + 2; e++) free.push(e);
    return roots(K, M, free, 4).map(Math.sqrt);
  }
  var BL = [1.8751040687, 4.6940911330, 7.8547574382, 10.9955407349], SQ = Math.sqrt(EI / (RA * Math.pow(LB, 4)));
  function errTxt(e) { return "+" + fx(e, e < 0.1 ? 3 : 2); }
  /* rows of modes: the finite element value above the exact one, as a bar */
  function rows(g, r, W, H, nm) {
    var x0 = 70, x1 = W - 54, y0 = 30, dy = nm === 3 ? 34 : 28, i, rt, x;
    function X(q) { return x0 + (x1 - x0) * Math.min(q - 1, r.span) / r.span; }
    g.line(x0, y0 - 14, x0, y0 + (nm - 1) * dy + 14, "ink"); g.line((x0 + x1) / 2, y0 - 14, (x0 + x1) / 2, y0 + (nm - 1) * dy + 14, "grid");
    g.text(x0, H - 22, g.L(["exact", "tepat"]), "mu sm", "m"); g.text(x1, H - 22, "+" + fx(100 * r.span, 0) + "%", "mu sm", "m"); g.text((x0 + x1) / 2, H - 22, "+" + fx(50 * r.span, 0) + "%", "mu sm", "m");
    for (i = 0; i < nm; i++) {
      g.text(x0 - 10, y0 + i * dy + 4, "mode " + (i + 1), i === r.md - 1 ? "ac" : "mu sm", "e");
      if (i < r.w.length) { rt = r.w[i] / r.ex[i]; x = X(rt); g.line(x0, y0 + i * dy, x, y0 + i * dy, i === r.md - 1 ? "acc" : "mut"); g.circle(x, y0 + i * dy, i === r.md - 1 ? 5 : 3.5, i === r.md - 1 ? "dotgold" : "ring"); g.text(x + 9, y0 + i * dy + 4, errTxt(100 * (rt - 1)) + "%", i === r.md - 1 ? "num" : "mu sm"); }
      else g.text(x0 + 10, y0 + i * dy + 4, g.L(["not in this mesh", "tiada dalam mesh ini"]), "mu sm");
    }
    g.text(W / 2, H - 6, g.L(["finite element ω above the exact ω, per mode", "ω finite element di atas ω tepat, bagi setiap mode"]), "mu sm", "m");
  }

  /* ------------------------------------------------------------------ §1: one spring and one mass */
  RZMini.add("vb-sdof", {
    title: ["One spring, one mass", "Satu spring, satu jisim"],
    lead: ["The smallest vibrating system: (k − ω²m)û = 0 has a non-trivial û only if ω² = k/m. Change the stiffness and the mass; the curve is the motion over one second.",
           "Sistem bergetar yang paling kecil: (k − ω²m)û = 0 mempunyai û non-trivial hanya jika ω² = k/m. Ubah stiffness dan jisim; lengkung menunjukkan pergerakan dalam satu saat."],
    state: { k: 400, m: 1 },
    controls: [
      { k: "k", type: "range", label: ["Stiffness k", "Stiffness k"], min: 100, max: 1600, step: 50, unit: "kN/m" },
      { k: "m", type: "range", label: ["Mass m", "Jisim m"], min: 0.5, max: 8, step: 0.5, unit: "t", d: 1 }
    ],
    calc: function (s) { var lam = s.k / s.m, w = Math.sqrt(lam); return { lam: lam, w: w, f: w / (2 * PI), T: 2 * PI / w }; },
    out: function (s, r) {
      return [
        { sym: "λ = ω²", v: r.lam, d: 1, unit: "s<sup>−2</sup>", sub: "k/m" },
        { sym: "ω", v: r.w, d: 2, unit: "rad/s", sub: "√λ" },
        { sym: "f", v: r.f, d: 3, unit: "Hz", sub: "ω/2π" },
        { sym: "T", v: r.T, d: 3, unit: "s", sub: "1/f" }
      ];
    },
    height: function (W) { return 136; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, x1 = W - 20, y0 = 58, a = 34, c = [], i, t, n = 240;
      g.line(x0, y0, x1, y0, "mut"); g.line(x0, y0 - a - 6, x0, y0 + a + 6, "mut");
      for (i = 0; i <= n; i++) { t = i / n; c.push([x0 + (x1 - x0) * t, y0 - a * Math.sin(r.w * t)]); } g.poly(c, "acc");
      if (r.T < 1) { g.dim(x0, y0 + a + 16, x0 + (x1 - x0) * r.T, y0 + a + 16, "", "gold"); g.text(x0 + (x1 - x0) * r.T / 2, y0 + a + 32, "T = " + fx(r.T, 3) + " s", "num", "m"); }
      g.text(x1, y0 + a + 32, "t = 1 s", "mu sm", "e"); g.text(x0 + 6, y0 - a - 2, "u(t) = û sin ωt", "mu sm");
    },
    note: function (s, r) {
      return ["ω is in rad/s; f = ω/2π counts the cycles in a second, here " + fx(r.f, 2) + ". A stiffer spring vibrates faster, a heavier mass slower, and only their ratio matters: four times the mass halves the frequency." + (s.k === 400 && s.m === 1 ? " This is the quick check below: λ = 400 s<sup>−2</sup> gives ω = 20 rad/s, f = 3.18 Hz." : "") + " The amplitude û is not fixed by the equation, as for a buckling mode.",
              "ω adalah dalam rad/s; f = ω/2π mengira bilangan kitaran dalam satu saat, di sini " + fx(r.f, 2) + ". Spring yang lebih kaku bergetar lebih laju, jisim yang lebih berat lebih perlahan, dan hanya nisbahnya yang penting: empat kali jisim menjadikan frequency separuh." + (s.k === 400 && s.m === 1 ? " Inilah semak cepat di bawah: λ = 400 s<sup>−2</sup> memberi ω = 20 rad/s, f = 3.18 Hz." : "") + " Amplitud û tidak ditentukan oleh persamaan, sama seperti buckling mode."];
    }
  });

  /* ------------------------------------------------------------------ §2: exact frequencies of the fixed–free bar */
  RZMini.add("vb-bar", {
    title: ["The fixed–free bar: one frequency for each mode", "Bar fixed–free: satu frequency bagi setiap mode"],
    lead: ["The bar of the notes, c = √(E/ρ) = 1622.21 m/s, fixed at x = 0 and free at x = L. cos(ωL/c) = 0 allows ωL/c = π/2, 3π/2, 5π/2 …: choose the mode and change the length.",
           "Bar dalam nota, c = √(E/ρ) = 1622.21 m/s, fixed pada x = 0 dan bebas pada x = L. cos(ωL/c) = 0 membenarkan ωL/c = π/2, 3π/2, 5π/2 …: pilih mode dan ubah panjang."],
    state: { n: 1, L: 4 },
    controls: [
      { k: "n", type: "seg", label: ["Mode n", "Mode n"], opts: [[1, "1"], [2, "2"], [3, "3"]] },
      { k: "L", type: "range", label: ["Length L", "Panjang L"], min: 2, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var n = +s.n, w = (2 * n - 1) * PI * CW / (2 * s.L); return { n: n, w: w, f: w / (2 * PI) }; },
    out: function (s, r) {
      return [
        { sym: "ω<sub>" + r.n + "</sub>", v: r.w, d: 2, unit: "rad/s", sub: "(2n − 1)πc/2L" },
        { sym: "f<sub>" + r.n + "</sub>", v: r.f, d: 2, unit: "Hz", sub: "ω/2π" },
        { sym: "ω<sub>n</sub>/ω<sub>1</sub>", v: 2 * r.n - 1, d: 0, sub: "= 2n − 1" }
      ];
    },
    height: function (W) { return 138; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 44, y0 = 62, a = 30, c = [], i, t, q = (2 * r.n - 1) * PI / 2;
      g.line(x0, y0, x1, y0, "mut dash"); g.line(x0, y0 - 24, x0, y0 + 24, "ink thick"); for (i = -2; i <= 2; i++) g.line(x0, y0 + 9 * i, x0 - 7, y0 + 9 * i + 5, "mut");
      for (i = 0; i <= 80; i++) { t = i / 80; c.push([x0 + (x1 - x0) * t, y0 - a * Math.sin(q * t)]); } g.poly(c, "acc");
      for (i = 1; i < r.n; i++) g.circle(x0 + (x1 - x0) * 2 * i / (2 * r.n - 1), y0, 3.5, "dotgold");
      g.circle(x1, y0 - a * Math.sin(q), 4, "ring"); g.text(x1 + 8, y0 - a * Math.sin(q) + 4, g.L(["free", "bebas"]), "mu sm");
      g.text((x0 + x1) / 2, H - 22, "U = sin(" + (r.n === 1 ? "" : 2 * r.n - 1) + "πx/2L)", "num", "m"); g.text((x0 + x1) / 2, H - 6, g.L(["axial displacement, drawn sideways", "axial displacement, dilukis ke sisi"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The fixed end does not move and the free end carries no force, so its slope is zero: the mode is an odd number of quarter waves, and the frequencies go as 1, 3, 5 …, not 1, 4, 9 as the buckling loads did" + (s.L === 4 ? ". With L = 4 m these are the 637.04, 1911.13 and 3185.21 rad/s of the notes" : "") + ". A longer bar vibrates more slowly, in proportion to 1/L.",
              "Hujung fixed tidak bergerak dan hujung bebas tidak membawa force, jadi kecerunannya sifar: mode ialah bilangan ganjil suku gelombang, dan frequency berkadaran 1, 3, 5 …, bukan 1, 4, 9 seperti buckling load" + (s.L === 4 ? ". Dengan L = 4 m, inilah 637.04, 1911.13 dan 3185.21 rad/s dalam nota" : "") + ". Bar yang lebih panjang bergetar lebih perlahan, berkadaran dengan 1/L."];
    }
  });

  /* ------------------------------------------------------------------ §3: consistent and lumped mass of a bar element */
  RZMini.add("vb-mass", {
    title: ["Where the mass of a bar element sits", "Di mana jisim bar element diletakkan"],
    lead: ["A bar element with total mass ρAL. The consistent matrix comes from ∫ ρA N<sub>i</sub>N<sub>j</sub> dx; the lumped one puts half the mass on each node. Change the mass and the kind.",
           "Bar element dengan jumlah jisim ρAL. Consistent matrix datang daripada ∫ ρA N<sub>i</sub>N<sub>j</sub> dx; lumped matrix meletakkan separuh jisim pada setiap node. Ubah jisim dan jenis matrix."],
    state: { mt: 6, kind: "con" },
    controls: [
      { k: "kind", type: "seg", label: ["Mass matrix", "Mass matrix"], opts: [["con", ["Consistent", "Consistent"]], ["lum", ["Lumped", "Lumped"]]] },
      { k: "mt", type: "range", label: ["Total mass ρAL", "Jumlah jisim ρAL"], min: 1, max: 12, step: 0.5, unit: "t", d: 1 }
    ],
    calc: function (s) {
      var c = s.kind === "con", m11 = c ? s.mt / 3 : s.mt / 2, m12 = c ? s.mt / 6 : 0, coef = c ? Math.sqrt(3) : Math.SQRT2;
      return { m11: m11, m12: m12, sum: 2 * m11 + 2 * m12, coef: coef, err: 100 * (coef / (PI / 2) - 1), con: c };
    },
    out: function (s, r) {
      return [
        { sym: "m<sub>11</sub> · m<sub>12</sub>", v: fx(r.m11, 3) + " · " + fx(r.m12, 3), unit: "t", sub: r.con ? "ρAL/3 · ρAL/6" : "ρAL/2 · 0" },
        { sym: ["Sum of the four entries", "Jumlah empat entri"], v: r.sum, d: 3, unit: "t", tone: "good", sub: ["= ρAL: no mass is lost", "= ρAL: tiada jisim yang hilang"] },
        { sym: ["ω<sub>1</sub> from one fixed–free element", "ω<sub>1</sub> daripada satu element fixed–free"], v: fx(r.coef, 3) + " c/L", sub: ["exact 1.571 c/L · " + (r.err > 0 ? "+" : "−") + fx(Math.abs(r.err), 1) + "%", "tepat 1.571 c/L · " + (r.err > 0 ? "+" : "−") + fx(Math.abs(r.err), 1) + "%"] }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(84, (W - 150) / 2), ch = 38, gx = W - 2 * cw - 16, gy = 34, i, j, v = [[r.m11, r.m12], [r.m12, r.m11]], bx0 = 22, bx1 = gx - 30, by = 60, R = function (m) { return 5 + 13 * Math.sqrt(m / 6); };
      for (i = 0; i < 2; i++) for (j = 0; j < 2; j++) if (v[i][j] > 1e-9) g.rect(gx + j * cw, gy + i * ch, cw, ch, "block");
      for (i = 0; i <= 2; i++) { g.line(gx, gy + i * ch, gx + 2 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 2 * ch, "mut"); }
      for (i = 0; i < 2; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, "u" + "₁₂".charAt(i), "mu sm", "m"); for (j = 0; j < 2; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, fx(v[i][j], 3), "sm", "m"); }
      g.text(gx + cw, H - 8, "[m], t", "mu sm", "m");
      if (r.con) g.rect(bx0, by - 7, bx1 - bx0, 14, "mdiag"); else { g.line(bx0, by, bx1, by, "mut"); g.circle(bx0, by, R(r.m11), "dotgold"); g.circle(bx1, by, R(r.m11), "dotgold"); }
      g.circle(bx0, by, 3.5, "ring"); g.circle(bx1, by, 3.5, "ring");
      g.text(10, H - 8, g.L(r.con ? ["mass spread along the bar", "jisim tersebar di sepanjang bar"] : ["half the mass on each node", "separuh jisim pada setiap node"]), "mu sm");
    },
    note: function (s, r) {
      return r.con
        ? ["The consistent matrix uses the same shape functions as [k], so it has off-diagonal terms: the two nodes share the inertia of the mass between them." + (s.mt === 6 ? " With ρAL = 6 t, m<sub>11</sub> = 2 t and m<sub>12</sub> = 1 t (the quick check below)." : "") + " One element then gives ω<sub>1</sub> = √3 c/L, 10.3% above the exact value: consistent mass comes from above.",
           "Consistent matrix menggunakan shape function yang sama seperti [k], jadi ia mempunyai term luar pepenjuru: dua node berkongsi inersia jisim di antara mereka." + (s.mt === 6 ? " Dengan ρAL = 6 t, m<sub>11</sub> = 2 t dan m<sub>12</sub> = 1 t (semak cepat di bawah)." : "") + " Satu element kemudian memberi ω<sub>1</sub> = √3 c/L, 10.3% di atas nilai tepat: consistent mass datang dari atas."]
        : ["The lumped matrix is diagonal: cheap to use, but half the mass now sits at the fixed node where it does nothing, and the other half at the tip where it moves most. One element gives ω<sub>1</sub> = √2 c/L, 10.0% below the exact value. The text uses the consistent matrix throughout.",
           "Lumped matrix adalah pepenjuru: murah untuk digunakan, tetapi separuh jisim kini berada di node fixed di mana ia tidak berbuat apa-apa, dan separuh lagi di hujung di mana ia paling banyak bergerak. Satu element memberi ω<sub>1</sub> = √2 c/L, 10.0% di bawah nilai tepat. Teks menggunakan consistent matrix sepanjang masa."];
    }
  });

  /* ------------------------------------------------------------------ §4 and §5: the bar and the cantilever on finer meshes */
  function meshDef(beam) {
    var nm = beam ? 4 : 3;
    return {
      title: beam ? ["Worked Example 5.1 on other meshes", "Worked Example 5.1 dengan mesh lain"] : ["The fixed–free bar, element by element", "Bar fixed–free, element demi element"],
      lead: beam ? ["The cantilever of the worked example (L = 4 m, EI = 26 666.7 kN m², ρA = 3.04), assembled and solved here with consistent mass. Choose the number of elements and a mode.",
                    "Cantilever dalam worked example (L = 4 m, EI = 26 666.7 kN m², ρA = 3.04), di-assemble dan diselesaikan di sini dengan consistent mass. Pilih bilangan element dan satu mode."]
                 : ["The bar of the notes (L = 4 m, c = 1622.21 m/s), fixed at one end, assembled and solved here with consistent mass. Choose the number of elements and a mode.",
                    "Bar dalam nota (L = 4 m, c = 1622.21 m/s), fixed pada satu hujung, di-assemble dan diselesaikan di sini dengan consistent mass. Pilih bilangan element dan satu mode."],
      state: { n: beam ? 2 : 1, mode: 1 },
      controls: [
        { k: "n", type: "seg", label: ["Elements", "Element"], opts: [[1, "1"], [2, "2"], [4, "4"], [8, "8"]] },
        { k: "mode", type: "seg", label: ["Mode", "Mode"], opts: beam ? [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] : [[1, "1"], [2, "2"], [3, "3"]] }
      ],
      calc: function (s) {
        var n = +s.n, md = +s.mode, w = beam ? beamFE(n) : barFE(n), ex = [], i;
        for (i = 1; i <= nm; i++) ex.push(beam ? BL[i - 1] * BL[i - 1] * SQ : (2 * i - 1) * PI * CW / (2 * LB));
        return { n: n, md: md, w: w, ex: ex, has: md <= w.length, err: md <= w.length ? 100 * (w[md - 1] - ex[md - 1]) / ex[md - 1] : null, span: beam ? 0.9 : 0.3, free: beam ? 2 * n : n };
      },
      out: function (s, r) {
        if (!r.has) return [{ sym: "ω<sub>" + r.md + "</sub>", v: "–", tone: "bad", sub: [r.free + " free dof" + (r.free > 1 ? "s" : "") + ": " + r.free + " mode" + (r.free > 1 ? "s" : "") + " only", r.free + " dof bebas: " + r.free + " mode sahaja"] }];
        return [
          { sym: ["ω<sub>" + r.md + "</sub>, finite element", "ω<sub>" + r.md + "</sub>, finite element"], v: r.w[r.md - 1], d: 2, unit: "rad/s", sub: [r.n + " element" + (r.n > 1 ? "s" : "") + " · f = " + fx(r.w[r.md - 1] / (2 * PI), 2) + " Hz", r.n + " element · f = " + fx(r.w[r.md - 1] / (2 * PI), 2) + " Hz"] },
          { sym: ["Exact", "Tepat"], v: r.ex[r.md - 1], d: 2, unit: "rad/s", sub: beam ? "(β<sub>n</sub>L)²√(EI/ρAL⁴)" : "(2n − 1)πc/2L" },
          { sym: ["Error", "Ralat"], v: errTxt(r.err), unit: "%", tone: r.err < 1 ? "good" : "", sub: ["always from above", "sentiasa dari atas"] }
        ];
      },
      height: function (W) { return beam ? 168 : 154; },
      draw: function (g, s, r, W, H) { rows(g, r, W, H, nm); },
      note: function (s, r) {
        if (!r.has) return ["A mesh has as many modes as it has free dofs, and only the lower ones are worth reading. Add elements to see mode " + r.md + ".", "Sesuatu mesh mempunyai bilangan mode sebanyak dof bebasnya, dan hanya mode yang rendah patut dibaca. Tambah element untuk melihat mode " + r.md + "."];
        return beam
          ? ["Every frequency is above the exact one, and the error grows fast with the mode number" + (r.n === 2 ? ": with two elements, 20.59, 130.08, 439.94 and 1276.91 rad/s against 20.58, 128.98, 361.15 and 707.72, as in the notes" : "") + ". Halving the beam elements divides the error of ω<sub>1</sub> by about 16 (h⁴). Trust the lower half of the modes a mesh gives; refine for the rest.",
             "Setiap frequency berada di atas nilai tepat, dan ralat bertambah cepat dengan nombor mode" + (r.n === 2 ? ": dengan dua element, 20.59, 130.08, 439.94 dan 1276.91 rad/s berbanding 20.58, 128.98, 361.15 dan 707.72, seperti dalam nota" : "") + ". Membahagi dua beam element membahagi ralat ω<sub>1</sub> dengan kira-kira 16 (h⁴). Percayai separuh bawah mode yang diberi oleh sesuatu mesh; haluskan mesh untuk selebihnya."]
          : ["The linear bar element is stiffer than the bar, so ω is too high" + (r.n === 1 ? ": one element gives √3 c/L = 702.44 against 637.04 rad/s, +10.3%, as by hand in the notes" : r.n === 2 ? ": two elements give 653.52 and 2282.98 rad/s, +2.59% and +19.5%, as by hand in the notes" : "") + ". Halving the bar elements divides the error by 4 only (h²): the beam element, a cubic, converges much faster.",
             "Linear bar element lebih kaku daripada bar sebenar, jadi ω terlalu tinggi" + (r.n === 1 ? ": satu element memberi √3 c/L = 702.44 berbanding 637.04 rad/s, +10.3%, seperti pengiraan tangan dalam nota" : r.n === 2 ? ": dua element memberi 653.52 dan 2282.98 rad/s, +2.59% dan +19.5%, seperti pengiraan tangan dalam nota" : "") + ". Membahagi dua bar element membahagi ralat dengan 4 sahaja (h²): beam element, iaitu cubic, menumpu jauh lebih cepat."];
      }
    };
  }
  RZMini.add("vb-barfe", meshDef(false));
  RZMini.add("vb-beam", meshDef(true));
})();
