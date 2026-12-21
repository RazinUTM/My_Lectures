/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 9 (Columns III: the slender column), one per section of the notes:
     u9-so      §1  axial force, first-order moment and deflection -> M = N(e1 + e2)            (Eq. (9.1))
     u9-nc      §2  nominal curvature: l0, h, K_r, N -> 1/r0, K_phi, e2, M2                     (Eqs (9.2) to (9.5))
     u9-med     §3  the candidates of the design moment, braced and unbraced                     (Eqs (9.6) to (9.8))
     u9-kr      §4  K_r from the axial force and the steel                                       (Eq. (9.3))
     u9-screen  §5  the screening for biaxial bending                                            (Eq. (9.9))
     u9-biax    §6  the biaxial check, EC2 Eq. 5.39                                              (Eq. (9.11))
   The framework is ../../shared/mini.js. Starting values are Worked Example 9.1 (300 x 300, C30/37, d = 254 mm,
   l0 = 5.0 m, N_Ed = 1000 kN). web/functest_mini.cjs checks the numbers against the notes and the Column Lab (aExp9). */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, FCD = 17.0, FYD = 435, EYD = 0.002175;

  /* ------------------------------------------------------------------ §1: the second-order moment */
  RZMini.add("u9-so", {
    title: ["The second-order moment", "Second-order moment"],
    lead: ["The axial load acts on the deflected column. Change the load and the deflection: how much does the deflection add to the moment?",
           "Axial load bertindak pada column yang telah melentur. Ubah beban dan deflection: berapa banyakkah deflection menambah moment?"],
    state: { N: 1000, M1: 50, e2: 30 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 3000, step: 50, unit: "kN" },
      { k: "M1", type: "range", label: ["First-order moment N<sub>Ed</sub>e<sub>1</sub>", "First-order moment N<sub>Ed</sub>e<sub>1</sub>"], min: 0, max: 200, step: 1, unit: "kN m" },
      { k: "e2", type: "range", label: ["Deflection e<sub>2</sub>", "Deflection e<sub>2</sub>"], min: 0, max: 100, step: 1, unit: "mm" }
    ],
    calc: function (s) { var M2 = s.N * s.e2 / 1000; return { M2: M2, M: s.M1 + M2, pct: s.M1 > 0 ? 100 * M2 / s.M1 : Infinity }; },
    out: function (s, r) {
      return [
        { sym: "M<sub>2</sub> = N<sub>Ed</sub>e<sub>2</sub>", v: r.M2, d: 1, unit: "kN m" },
        { sym: "M = N<sub>Ed</sub>(e<sub>1</sub> + e<sub>2</sub>)", v: r.M, d: 1, unit: "kN m", sub: "= " + fx(s.M1, 0) + " + " + fx(r.M2, 1) },
        { sym: ["Added by the deflection", "Ditambah oleh deflection"], v: isFinite(r.pct) ? r.pct : "–", d: 0, unit: isFinite(r.pct) ? "%" : "", tone: r.pct > 10 ? "bad" : "good", sub: r.pct > 10 ? ["more than 10 %: it counts", "melebihi 10 %: perlu diambil kira"] : ["under 10 %: may be ignored", "di bawah 10 %: boleh diabaikan"] }
      ];
    },
    height: function (W) { return W < 380 ? 190 : 210; },
    draw: function (g, s, r, W, H) {
      var cx = W < 380 ? 70 : 110, t = 34, b = H - 26, amp = Math.min(60, s.e2 * 0.6), pts = [], i;
      g.line(cx, t, cx, b, "mut dash");
      for (i = 0; i <= 40; i++) pts.push([cx + amp * Math.sin(Math.PI * i / 40), t + (b - t) * i / 40]);
      g.poly(pts, "acc"); g.line(cx, t - 22, cx, t - 3, "ink thick"); g.poly([[cx - 5, t - 10], [cx, t - 2], [cx + 5, t - 10]], "ink"); g.text(cx + 8, t - 12, "N", "num");
      g.line(cx, b + 3, cx, b + 20, "ink thick"); g.poly([[cx - 5, b + 10], [cx, b + 2], [cx + 5, b + 10]], "ink");
      if (amp > 6) { var ym = (t + b) / 2; g.dim(cx, ym, cx + amp, ym, "", "gold"); g.text(cx + amp + 6, ym + 4, "e₂ = " + s.e2 + " mm", "mu sm"); }
      var x0 = cx + (W < 380 ? 96 : 150), x1 = W - 60, top = Math.max(r.M, 60), X = function (v) { return x0 + (x1 - x0) * v / top; }, y = H / 2 - 16;
      g.text(x0, y - 8, g.L(W < 380 ? ["moment (kN m)", "moment (kN m)"] : ["moment at mid-height (kN m)", "moment di mid-height (kN m)"]), "mu sm");
      g.rect(x0, y, x1 - x0, 22, "track"); g.rect(x0, y, X(s.M1) - x0, 22, "barmut"); g.rect(X(s.M1), y, X(r.M) - X(s.M1), 22, "baracc"); g.text(X(r.M) + 6, y + 16, fx(r.M, 1), "num");
      g.text(x0, y + 38, "N·e₁", "mu sm"); if (r.M2 > 0) g.text(Math.max(X(s.M1), x0 + 34), y + 38, "+ N·e₂", "ac sm");
    },
    note: function (s, r) {
      return ["The deflection gives the load a lever arm: M<sub>2</sub> = " + fx(s.N, 0) + " × " + fx(s.e2 / 1000, 3) + " = " + fx(r.M2, 1) + " kN m on top of the first-order moment. The extra moment bends the column further, so in a slender column it cannot be ignored.",
              "Deflection memberi lever arm kepada beban: M<sub>2</sub> = " + fx(s.N, 0) + " × " + fx(s.e2 / 1000, 3) + " = " + fx(r.M2, 1) + " kN m sebagai tambahan kepada first-order moment. Moment tambahan ini melenturkan column lagi, maka bagi column slender ia tidak boleh diabaikan."];
    }
  });

  /* ------------------------------------------------------------------ §2: nominal curvature */
  RZMini.add("u9-nc", {
    title: ["Nominal curvature: e<sub>2</sub> and M<sub>2</sub>", "Nominal curvature: e<sub>2</sub> dan M<sub>2</sub>"],
    lead: ["A square column in C30/37, d = h − 46 mm, φ<sub>ef</sub> = 1.143 (Worked Example 9.1). Change the length, the section and K<sub>r</sub>: what makes the deflection grow?",
           "Column segi empat sama, C30/37, d = h − 46 mm, φ<sub>ef</sub> = 1.143 (Worked Example 9.1). Ubah panjang, section dan K<sub>r</sub>: apakah yang membesarkan deflection?"],
    state: { l0: 5, h: 300, Kr: 0.724, N: 1000 },
    controls: [
      { k: "l0", type: "range", label: ["Effective length l<sub>0</sub>", "Effective length l<sub>0</sub>"], min: 2, max: 8, step: 0.1, unit: "m", d: 1 },
      { k: "h", type: "range", label: ["Section b = h", "Section b = h"], min: 200, max: 600, step: 25, unit: "mm" },
      { k: "Kr", type: "range", label: ["K<sub>r</sub> (axial load)", "K<sub>r</sub> (axial load)"], min: 0.3, max: 1, step: 0.002, d: 3 },
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 3000, step: 50, unit: "kN" }
    ],
    calc: function (s) { var d = s.h - 46, r0 = EYD / (0.45 * d), lam = s.l0 * 1000 / (s.h / Math.sqrt(12)), beta = 0.35 + 30 / 200 - lam / 150, Kphi = Math.max(1, 1 + beta * 1.143), e2 = s.Kr * Kphi * r0 * Math.pow(s.l0 * 1000, 2) / 10;
      return { d: d, r0: r0, lam: lam, beta: beta, Kphi: Kphi, e2: e2, M2: s.N * e2 / 1000 }; },
    out: function (s, r) {
      return [
        { sym: "1/r<sub>0</sub>", v: r.r0 * 1e5, d: 3, unit: "×10⁻⁵/mm", sub: "ε<sub>yd</sub>/(0.45d), d = " + r.d },
        { sym: "K<sub>φ</sub>", v: r.Kphi, d: 3, sub: "β = " + fx(r.beta, 3) + ", λ = " + fx(r.lam, 1) },
        { sym: "e<sub>2</sub>", v: r.e2, d: 1, unit: "mm", sub: "K<sub>r</sub>K<sub>φ</sub>(1/r<sub>0</sub>)l<sub>0</sub>²/10" },
        { sym: "M<sub>2</sub>", v: r.M2, d: 1, unit: "kN m", sub: "N<sub>Ed</sub>e<sub>2</sub>" }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 230; },
    draw: function (g, s, r, W, H) {
      var cx = W * 0.3, sc = (H - 50) / 8, len = s.l0 * sc, t = (H - len) / 2, b = t + len, amp = Math.min(W * 0.3, r.e2 * 0.9), pts = [], i;
      g.line(cx, t, cx, b, "mut dash");
      for (i = 0; i <= 40; i++) pts.push([cx + amp * Math.sin(Math.PI * i / 40), t + len * i / 40]);
      g.poly(pts, "acc"); g.poly([[cx, t], [cx - 8, t - 12], [cx + 8, t - 12], [cx, t]], "ink"); g.poly([[cx, b], [cx - 8, b + 12], [cx + 8, b + 12], [cx, b]], "ink");
      g.dim(cx - 30, t, cx - 30, b, "l₀ = " + fx(s.l0, 1) + " m", "mut", "l");
      var ym = (t + b) / 2; if (amp > 5) g.dim(cx, ym, cx + amp, ym, "", "gold");
      g.text(cx + amp + 8, ym + 4, "e₂ = " + fx(r.e2, 1) + " mm", "ac");
      g.text(cx + amp + 8, ym + 22, g.L(["sine shape: e₂ = (1/r)·l₀²/10", "bentuk sine: e₂ = (1/r)·l₀²/10"]), "mu sm");
    },
    note: function (s, r) {
      return ["e<sub>2</sub> grows with the square of l<sub>0</sub> and falls with a deeper section (a smaller curvature 1/r<sub>0</sub>). " + (r.beta <= 0 ? "Here β ≤ 0 (λ above about 75), so K<sub>φ</sub> = 1: creep is not added." : "Creep adds " + fx(100 * (r.Kphi - 1), 0) + " % (K<sub>φ</sub>).") + " K<sub>r</sub> = 1 is the safe first pass; the loop of §4 lowers it.",
              "e<sub>2</sub> bertambah dengan kuasa dua l<sub>0</sub> dan berkurang dengan section yang lebih dalam (curvature 1/r<sub>0</sub> yang lebih kecil). " + (r.beta <= 0 ? "Di sini β ≤ 0 (λ melebihi lebih kurang 75), maka K<sub>φ</sub> = 1: creep tidak ditambah." : "Creep menambah " + fx(100 * (r.Kphi - 1), 0) + " % (K<sub>φ</sub>).") + " K<sub>r</sub> = 1 ialah pusingan pertama yang selamat; gelung §4 merendahkannya."];
    }
  });

  /* ------------------------------------------------------------------ §3: the design moment, braced and unbraced */
  RZMini.add("u9-med", {
    title: ["Design moment: which candidate governs?", "Design moment: calon manakah yang menentukan?"],
    lead: ["Worked Example 9.1: N<sub>Ed</sub>e<sub>i</sub> = 12.5 kN m and N<sub>Ed</sub>e<sub>0</sub> = 20.0 kN m are kept. Change the end moments, the curvature and M<sub>2</sub>, and watch the governing candidate change.",
           "Worked Example 9.1: N<sub>Ed</sub>e<sub>i</sub> = 12.5 kN m dan N<sub>Ed</sub>e<sub>0</sub> = 20.0 kN m dikekalkan. Ubah end moment, curvature dan M<sub>2</sub>, dan perhatikan calon yang menentukan berubah."],
    state: { fr: "braced", cv: "single", Ma: 40, Mb: 40, M2: 39 },
    controls: [
      { k: "fr", type: "seg", label: ["Frame", "Frame"], opts: [["braced", "Braced"], ["unbraced", "Unbraced"]] },
      { k: "cv", type: "seg", label: ["End moments", "End moment"], opts: [["single", ["Single curvature", "Single curvature"]], ["double", ["Double curvature", "Double curvature"]]], show: function (s) { return s.fr === "braced"; } },
      { k: "Ma", type: "range", label: ["Larger end moment |M|<sub>max</sub>", "End moment lebih besar |M|<sub>max</sub>"], min: 0, max: 150, step: 1, unit: "kN m" },
      { k: "Mb", type: "range", label: ["Smaller end moment |M|<sub>min</sub>", "End moment lebih kecil |M|<sub>min</sub>"], min: 0, max: 150, step: 1, unit: "kN m", show: function (s) { return s.fr === "braced"; } },
      { k: "M2", type: "range", label: ["Second-order moment M<sub>2</sub>", "Second-order moment M<sub>2</sub>"], min: 0, max: 100, step: 0.5, unit: "kN m", d: 1 }
    ],
    calc: function (s) {
      var Ni = 12.5, N0 = 20, mx = Math.max(s.Ma, s.Mb), mn = Math.min(s.Ma, s.Mb), M02 = mx + Ni, M01 = mn + Ni, M0e = Math.max(0.6 * mx + (s.cv === "double" ? -0.4 : 0.4) * mn + Ni, 0.4 * M02);
      var c = s.fr === "braced" ? [["M₀₂", M02], ["M₀ₑ + M₂", M0e + s.M2], ["M₀₁ + 0.5M₂", M01 + 0.5 * s.M2], ["N·e₀", N0]] : [["M₀₂ + M₂", M02 + s.M2], ["N·e₀", N0]];
      var g = c.reduce(function (a, b) { return b[1] > a[1] ? b : a; });
      return { M02: M02, M01: M01, M0e: M0e, c: c, MEd: g[1], gov: g[0] };
    },
    out: function (s, r) {
      var o = [{ sym: "M<sub>02</sub>", v: r.M02, d: 1, unit: "kN m" }];
      if (s.fr === "braced") o.push({ sym: "M<sub>0e</sub>", v: r.M0e, d: 1, unit: "kN m", sub: s.cv === "double" ? "0.6 − 0.4" : "0.6 + 0.4" });
      o.push({ sym: "M<sub>Ed</sub>", v: fx(r.MEd, 1) + " kN m", tone: "good", sub: [r.gov + " governs", r.gov + " menentukan"] });
      return o;
    },
    height: function (W, s) { return 172; },
    draw: function (g, s, r, W, H) {
      var x0 = W < 380 ? 104 : 130, x1 = W - 56, top = Math.max(r.MEd, 60), X = function (v) { return x0 + (x1 - x0) * v / top; }, n = r.c.length, gap = Math.min(38, (H - 16) / n), y0 = (H - gap * n) / 2 + 6;
      r.c.forEach(function (q, i) { var y = y0 + i * gap, gov = q[0] === r.gov;
        g.text(x0 - 8, y + 14, q[0], gov ? "ac" : "mu", "e"); g.rect(x0, y, x1 - x0, 18, "track"); g.rect(x0, y, X(q[1]) - x0, 18, gov ? "baracc" : "barmut"); g.text(X(q[1]) + 6, y + 14, fx(q[1], 1), "num"); });
    },
    note: function (s, r) {
      if (s.fr === "unbraced") return ["Unbraced: the ends sway, so the whole of M<sub>2</sub> adds to the larger end moment: M<sub>Ed</sub> = max(M<sub>02</sub> + M<sub>2</sub>, N<sub>Ed</sub>e<sub>0</sub>).", "Unbraced: hujung column sway, maka keseluruhan M<sub>2</sub> ditambah kepada end moment yang lebih besar: M<sub>Ed</sub> = max(M<sub>02</sub> + M<sub>2</sub>, N<sub>Ed</sub>e<sub>0</sub>)."];
      var t = { "M₀₂": ["The end governs: M<sub>2</sub> is zero at a braced end, and here the end moment is larger than the mid-height sum.", "Hujung menentukan: M<sub>2</sub> sifar di hujung braced, dan di sini end moment lebih besar daripada jumlah di mid-height."],
                "M₀ₑ + M₂": ["Mid-height governs: the equivalent first-order moment M<sub>0e</sub> plus the full M<sub>2</sub>. Usual in single curvature.", "Mid-height menentukan: equivalent first-order moment M<sub>0e</sub> bersama M<sub>2</sub> penuh. Biasa dalam single curvature."],
                "M₀₁ + 0.5M₂": ["M<sub>01</sub> + 0.5M<sub>2</sub> governs: it can in double curvature when M<sub>2</sub> is large (from BS 8110, through the RDF).", "M<sub>01</sub> + 0.5M<sub>2</sub> menentukan: ini boleh berlaku dalam double curvature apabila M<sub>2</sub> besar (daripada BS 8110, melalui RDF)."],
                "N·e₀": ["The minimum N<sub>Ed</sub>e<sub>0</sub> governs: the end moments and M<sub>2</sub> are small.", "Nilai minimum N<sub>Ed</sub>e<sub>0</sub> menentukan: end moment dan M<sub>2</sub> kecil."] }[r.gov];
      return t;
    }
  });

  /* ------------------------------------------------------------------ §4: K_r */
  var AC = 300 * 300;
  RZMini.add("u9-kr", {
    title: ["K<sub>r</sub>: the axial load and the steel", "K<sub>r</sub>: axial load dan steel"],
    lead: ["Column 300 × 300, C30/37 (Worked Example 9.1, pass 4). K<sub>r</sub> needs the steel, and the steel needs K<sub>r</sub>: change both and see why the loop settles.",
           "Column 300 × 300, C30/37 (Worked Example 9.1, pusingan 4). K<sub>r</sub> memerlukan steel, dan steel memerlukan K<sub>r</sub>: ubah kedua-duanya dan lihat mengapa gelung itu stabil."],
    state: { N: 1000, As: 1123 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 2200, step: 10, unit: "kN" },
      { k: "As", type: "range", label: ["Steel area A<sub>s</sub>", "Luas steel A<sub>s</sub>"], min: 0, max: 3600, step: 1, unit: "mm²" }
    ],
    calc: function (s) { var n = s.N * 1e3 / (AC * FCD), om = s.As * FYD / (AC * FCD), nu = 1 + om, Kr = Math.max(0, Math.min(1, (nu - n) / (nu - 0.4))); return { n: n, om: om, nu: nu, Kr: Kr }; },
    out: function (s, r) {
      return [
        { sym: "n", v: r.n, d: 3, sub: "N<sub>Ed</sub>/(A<sub>c</sub>f<sub>cd</sub>)" },
        { sym: "ω", v: r.om, d: 3, sub: "A<sub>s</sub>f<sub>yd</sub>/(A<sub>c</sub>f<sub>cd</sub>)" },
        { sym: "K<sub>r</sub>", v: r.Kr, d: 3, sub: "(n<sub>u</sub> − n)/(n<sub>u</sub> − 0.4), n<sub>u</sub> = " + fx(r.nu, 3) }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 220; },
    draw: function (g, s, r, W, H) {
      var l = 40, rt = 16, t = 16, b = 36, nt = 2.4, X = function (n) { return l + (W - l - rt) * Math.min(n, nt) / nt; }, Y = function (k) { return H - b - (H - t - b) * k; }, v;
      for (v = 0; v <= 10; v += 2) { g.line(l, Y(v / 10), W - rt, Y(v / 10), "grid"); g.text(l - 6, Y(v / 10) + 4, (v / 10).toFixed(1), "mu sm", "e"); }
      for (v = 0; v <= 24; v += 4) { g.line(X(v / 10), t, X(v / 10), H - b, "grid"); g.text(X(v / 10), H - b + 15, (v / 10).toFixed(1), "mu sm", "m"); }
      g.text(W - rt, H - 6, "n = N/(Ac·fcd)", "mu sm", "e"); g.text(l + 6, t + 13, "Kr", "mu sm");
      g.poly([[X(0), Y(1)], [X(0.4), Y(1)], [X(r.nu), Y(0)]], "acc");
      g.line(X(0.4), Y(1), X(0.4), Y(0), "gold dash thin"); g.text(X(0.4) + 4, Y(0) - 6, "n_bal = 0.4", "mu sm"); g.text(X(r.nu), Y(0) - 6, "n_u", "mu sm", r.nu > nt - 0.3 ? "e" : "m");
      g.circle(X(r.n), Y(r.Kr), 6.5, "dotgold"); g.text(X(r.n) + 10, Y(r.Kr) - 8, "(" + fx(r.n, 2) + "; " + fx(r.Kr, 3) + ")", "num");
    },
    note: function (s, r) {
      return r.n <= 0.4 ? ["n is at or below n<sub>bal</sub> = 0.4: the tension bars yield at failure, the full curvature develops and K<sub>r</sub> = 1.", "n berada pada atau di bawah n<sub>bal</sub> = 0.4: tension bar yield ketika gagal, curvature penuh terbentuk dan K<sub>r</sub> = 1."]
        : ["A heavier load moves the point down the line: the column crushes before its tension bars yield, so the curvature, and M<sub>2</sub>, are smaller. More steel raises n<sub>u</sub> and lifts K<sub>r</sub> a little: recompute M<sub>2</sub> for the bars provided.",
           "Beban yang lebih berat menggerakkan titik ke bawah garisan: column hancur sebelum tension bar yield, maka curvature dan M<sub>2</sub> lebih kecil. Lebih banyak steel menaikkan n<sub>u</sub> dan menaikkan sedikit K<sub>r</sub>: kira semula M<sub>2</sub> bagi bar yang disediakan."];
    }
  });

  /* ------------------------------------------------------------------ §5: the screening */
  RZMini.add("u9-screen", {
    title: ["Screening: is a biaxial check needed?", "Saringan: adakah semakan biaxial diperlukan?"],
    lead: ["The same l<sub>0</sub> about both axes, so λ<sub>y</sub>/λ<sub>z</sub> = h/b. Change the two design moments and the section: both conditions must hold for separate designs. Starts on Worked Example 9.1.",
           "l<sub>0</sub> yang sama pada kedua-dua paksi, maka λ<sub>y</sub>/λ<sub>z</sub> = h/b. Ubah kedua-dua design moment dan section: kedua-dua syarat mesti dipenuhi untuk design berasingan. Bermula dengan Worked Example 9.1."],
    state: { Mz: 94.9, My: 54.9, h: 300, b: 300 },
    controls: [
      { k: "Mz", type: "range", label: ["M<sub>Ed,z</sub>", "M<sub>Ed,z</sub>"], min: 1, max: 200, step: 0.1, unit: "kN m", d: 1 },
      { k: "My", type: "range", label: ["M<sub>Ed,y</sub>", "M<sub>Ed,y</sub>"], min: 1, max: 200, step: 0.1, unit: "kN m", d: 1 },
      { k: "h", type: "range", label: ["Depth h (bending about z)", "Kedalaman h (bending pada paksi z)"], min: 200, max: 800, step: 25, unit: "mm" },
      { k: "b", type: "range", label: ["Width b (bending about y)", "Lebar b (bending pada paksi y)"], min: 200, max: 800, step: 25, unit: "mm" }
    ],
    calc: function (s) { var lr = s.h / s.b, er = (s.Mz / s.h) / (s.My / s.b), c1 = lr <= 2 && 1 / lr <= 2, c2 = er <= 0.2 || 1 / er <= 0.2; return { lr: lr, er: er, c1: c1, c2: c2, sep: c1 && c2 }; },
    out: function (s, r) {
      return [
        { sym: "λ<sub>y</sub>/λ<sub>z</sub>", v: r.lr, d: 2, sub: r.c1 ? ["between 0.5 and 2: holds", "antara 0.5 dan 2: dipenuhi"] : ["outside 0.5 to 2: fails", "di luar 0.5 hingga 2: gagal"] },
        { sym: "(e<sub>y</sub>/h)/(e<sub>z</sub>/b)", v: r.er, d: 2, sub: r.c2 ? ["≤ 0.2 or ≥ 5: holds", "≤ 0.2 atau ≥ 5: dipenuhi"] : ["between 0.2 and 5: fails", "antara 0.2 dan 5: gagal"] },
        { sym: ["Verdict", "Keputusan"], v: r.sep ? "Separate" : "Biaxial", tone: r.sep ? "good" : "bad", sub: r.sep ? ["design each axis on its own", "design setiap paksi berasingan"] : ["check with EC2 Eq. 5.39 (§6)", "semak dengan EC2 Eq. 5.39 (§6)"] }
      ];
    },
    height: function (W) { return W < 380 ? 220 : 240; },
    draw: function (g, s, r, W, H) {
      var l = 36, t = 14, b = 34, sz = Math.min(W - l - 20, H - t - b), x0 = l, y0 = t + sz, top = Math.max(s.Mz / s.h, s.My / s.b) * 1.25, X = function (v) { return x0 + sz * v / top; }, Y = function (v) { return y0 - sz * v / top; };
      g.poly([[x0, y0], [X(top), y0], [X(top), Y(0.2 * top)], [x0, y0]], "zgood"); g.poly([[x0, y0], [x0, Y(top)], [X(0.2 * top), Y(top)], [x0, y0]], "zgood");
      g.line(x0, y0, X(top), y0, "ink"); g.line(x0, y0, x0, Y(top), "ink");
      g.text(X(top), y0 + 16, "e_z/b = M_y/b", "mu sm", "e"); g.text(x0 + 4, t + 10, "e_y/h = M_z/h", "mu sm");
      g.text(X(top) - 4, Y(0.08 * top), g.L(["y dominates", "y dominan"]), "good sm", "e"); g.text(X(0.03 * top) + 2, Y(top * 0.7), g.L(["z dominates", "z dominan"]), "good sm");
      var px = X(s.My / s.b), py = Y(s.Mz / s.h); g.line(x0, y0, px, py, "mut dash"); g.circle(px, py, 6.5, r.c2 ? "dotgood" : "dotbad");
      if (W - (x0 + sz) > 120) { g.text(x0 + sz + 14, t + 30, g.L(["shaded: one moment", "berlorek: satu moment"]), "mu sm"); g.text(x0 + sz + 14, t + 45, g.L(["dominates (ratio ≤ 0.2)", "dominan (nisbah ≤ 0.2)"]), "mu sm"); }
    },
    note: function (s, r) {
      if (r.sep) return ["Both conditions hold: one axis dominates, and the two separate designs are enough (EC2 5.8.9(3)).", "Kedua-dua syarat dipenuhi: satu paksi dominan, dan dua design berasingan sudah mencukupi (EC2 5.8.9(3))."];
      var w = !r.c1 && !r.c2 ? ["both conditions fail", "kedua-dua syarat gagal"] : !r.c1 ? ["the slenderness ratios differ by more than 2", "nisbah slenderness berbeza lebih daripada 2"] : ["neither moment dominates", "tiada moment yang dominan"];
      return ["A biaxial check is needed: " + w[0] + ". Both conditions must hold for separate designs; go on to the estimate and Eq. 5.39 of §6.", "Semakan biaxial diperlukan: " + w[1] + ". Kedua-dua syarat mesti dipenuhi untuk design berasingan; teruskan kepada anggaran dan Eq. 5.39 dalam §6."];
    }
  });

  /* ------------------------------------------------------------------ §6: EC2 Eq. 5.39 */
  function aExp(r) { return r <= 0.1 ? 1 : r >= 1 ? 2 : r <= 0.7 ? 1 + (r - 0.1) / 0.6 * 0.5 : 1.5 + (r - 0.7) / 0.3 * 0.5; }
  RZMini.add("u9-biax", {
    title: ["The biaxial check, EC2 Eq. 5.39", "Semakan biaxial, EC2 Eq. 5.39"],
    lead: ["Each axis uses a share of its resistance, M<sub>Ed</sub>/M<sub>Rd</sub>. Change the two shares and the axial load: the point must stay inside the curve.",
           "Setiap paksi menggunakan sebahagian daripada resistance-nya, M<sub>Ed</sub>/M<sub>Rd</sub>. Ubah kedua-dua bahagian itu dan axial load: titik mesti kekal di dalam lengkung."],
    state: { uz: 0.75, uy: 0.4, nr: 0.7 },
    controls: [
      { k: "uz", type: "range", label: ["M<sub>Ed,z</sub>/M<sub>Rd,z</sub>", "M<sub>Ed,z</sub>/M<sub>Rd,z</sub>"], min: 0, max: 1.2, step: 0.01, d: 2 },
      { k: "uy", type: "range", label: ["M<sub>Ed,y</sub>/M<sub>Rd,y</sub>", "M<sub>Ed,y</sub>/M<sub>Rd,y</sub>"], min: 0, max: 1.2, step: 0.01, d: 2 },
      { k: "nr", type: "range", label: ["N<sub>Ed</sub>/N<sub>Rd</sub>", "N<sub>Ed</sub>/N<sub>Rd</sub>"], min: 0, max: 1, step: 0.01, d: 2 }
    ],
    calc: function (s) { var a = aExp(s.nr), sum = Math.pow(s.uz, a) + Math.pow(s.uy, a); return { a: a, sum: sum, ok: sum <= 1 + 1e-9 }; },
    out: function (s, r) {
      return [
        { sym: "a", v: r.a, d: 2, sub: ["from N<sub>Ed</sub>/N<sub>Rd</sub>", "daripada N<sub>Ed</sub>/N<sub>Rd</sub>"] },
        { sym: ["Sum", "Jumlah"], v: r.sum, d: 2, sub: fx(s.uz, 2) + "<sup>a</sup> + " + fx(s.uy, 2) + "<sup>a</sup>" },
        { sym: ["Verdict", "Keputusan"], v: r.ok ? "OK" : "Not OK", tone: r.ok ? "good" : "bad", sub: r.ok ? "≤ 1" : ["> 1: more steel or a larger section", "> 1: tambah steel atau besarkan section"] }
      ];
    },
    height: function (W) { return W < 380 ? 240 : 260; },
    draw: function (g, s, r, W, H) {
      var l = 38, t = 14, b = 34, sz = Math.min(W - l - 20, H - t - b), x0 = l, y0 = t + sz, top = 1.2, X = function (v) { return x0 + sz * v / top; }, Y = function (v) { return y0 - sz * v / top; }, v, i;
      for (v = 0; v <= 12; v += 2) { g.line(X(v / 10), y0, X(v / 10), Y(top), "grid"); g.line(x0, Y(v / 10), X(top), Y(v / 10), "grid"); g.text(X(v / 10), y0 + 15, (v / 10).toFixed(1), "mu sm", "m"); g.text(x0 - 6, Y(v / 10) + 4, (v / 10).toFixed(1), "mu sm", "e"); }
      var cur = function (a, cls) { var pts = []; for (i = 0; i <= 60; i++) { var u = i / 60; pts.push([X(u), Y(Math.pow(1 - Math.pow(u, a), 1 / a))]); } g.poly(pts, cls); };
      cur(1, "mut dash"); cur(2, "mut dash"); cur(r.a, "acc");
      g.text(X(0.5) - 4, Y(0.5) + 14, "a = 1", "mu sm", "e"); g.text(X(0.72) + 4, Y(0.72) - 4, "a = 2", "mu sm");
      g.text(X(top), y0 + 30, "M_Ed,y / M_Rd,y", "mu sm", "e"); g.text(x0 + 4, t + 10, "M_Ed,z / M_Rd,z", "mu sm");
      g.circle(X(s.uy), Y(s.uz), 6.5, r.ok ? "dotgood" : "dotbad");
      if (W - (x0 + sz) > 130) { g.text(x0 + sz + 14, t + 30, "a = " + fx(r.a, 2), "ac"); g.text(x0 + sz + 14, t + 48, g.L(["inside the curve: safe", "di dalam lengkung: selamat"]), "mu sm"); }
    },
    note: function (s, r) {
      return ["a = " + fx(r.a, 2) + ": the higher the axial load, the rounder the curve and the more of both moments the section carries together. At N<sub>Ed</sub>/N<sub>Rd</sub> ≤ 0.1 the shares simply add (a = 1), the most severe case.",
              "a = " + fx(r.a, 2) + ": semakin tinggi axial load, semakin bulat lengkung dan semakin banyak kedua-dua moment dapat dibawa bersama oleh section. Pada N<sub>Ed</sub>/N<sub>Rd</sub> ≤ 0.1, kedua-dua bahagian hanya dijumlahkan (a = 1), iaitu kes yang paling kritikal."];
    }
  });
})();
