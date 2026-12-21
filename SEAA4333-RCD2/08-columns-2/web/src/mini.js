/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 8 (Columns II: the short column), one per section of the notes:
     u8-med    §1  axial force, end moment, l0, h -> e_i, M02, N e0 and the design moment   (Eqs (8.1) to (8.3))
     u8-nm1    §2  neutral axis depth x -> strains, bar forces and one point (N, M)          (Eqs (8.4) to (8.6))
     u8-nm     §3  a design point on the N-M interaction diagram of the section              (Eqs (8.7), (8.8))
     u8-chart  §4  N, M and the section size on the design chart -> nu, mu, omega, A_s       (Eq. (8.9))
     u8-bars   §5  A_s,min and A_s,max, and the bars to provide                              (Eq. (8.10))
     u8-links  §6  link size and spacing from the bars and the column side                   (Eq. (8.12))
   The framework is ../../shared/mini.js. The strain compatibility below is the Column Lab's (labs/column.html:
   nmAt, solveX8, mrd8, asReq8, chartCurves), ported line for line; web/functest_mini.cjs checks these figures
   against the Lab and against the worked numbers of the notes. §2 to §4 use the section of Worked Example 8.1:
   400 x 400, C30/37, B500, d2 = 44 mm, 4H16. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, INF = Infinity;

  /* ---------- strain compatibility (course method): mm, N/mm2; N in kN, M in kN m about the centre of the section ---------- */
  var ES = 200000, FYK = 500, FYD = 0.87 * FYK, EYD = FYD / ES, XBALR = 0.0035 / (0.0035 + EYD);
  function nmAt(x, H, B, bars, fck) {
    var s = Math.min(0.8 * x, H), Fc = 0.567 * fck * B * s, N = Fc, M = Fc * (H / 2 - s / 2), lay = [];
    bars.forEach(function (b) { var y = b[0], A = b[1], e = x <= H ? 0.0035 * (x - y) / x : 0.002 * (x - y) / (x - 3 * H / 7);
      var sg = Math.max(-FYD, Math.min(FYD, ES * e)); N += sg * A; M += sg * A * (H / 2 - y); lay.push({ y: y, A: A, e: e, sg: sg, F: sg * A / 1e3 }); });
    return { x: x, s: s, Fc: Fc / 1e3, N: N / 1e3, M: M / 1e6, lay: lay };
  }
  function solveX(N, H, B, bars, fck) {
    var lo = 1e-6, hi = 1e4 * H, k, m;
    if (N < nmAt(lo, H, B, bars, fck).N || N > nmAt(hi, H, B, bars, fck).N) return null;
    for (k = 0; k < 120; k++) { m = (lo + hi) / 2; if (nmAt(m, H, B, bars, fck).N < N) lo = m; else hi = m; }
    return (lo + hi) / 2;
  }
  function mrd(N, H, B, bars, fck) { var x = solveX(N, H, B, bars, fck); return x === null ? null : nmAt(x, H, B, bars, fck); }
  function twoLayer(H, d2, As) { return [[d2, As / 2], [H - d2, As / 2]]; }
  function asReq(N, M, H, B, d2, fck) {
    var cap = function (A) { var r = mrd(N, H, B, twoLayer(H, d2, A), fck); return r ? r.M : -1e18; }, lo = 0, hi = 0.2 * B * H, k, m;
    if (cap(0) >= M) return 0; if (cap(hi) < M) return INF;
    for (k = 0; k < 60; k++) { m = (lo + hi) / 2; if (cap(m) < M) lo = m; else hi = m; }
    return hi;
  }
  function barA(d) { return Math.PI * d * d / 4; }
  var SEC = { H: 400, B: 400, d2: 44, fck: 30 };            // Worked Example 8.1
  function secBars(phi) { var A = 2 * barA(phi); return [[SEC.d2, A], [SEC.H - SEC.d2, A]]; }
  var XBAL = XBALR * (SEC.H - SEC.d2);
  var BARSEG = [16, 20, 25, 32].map(function (d) { return [d, "4H" + d]; });

  /* ------------------------------------------------------------------ §1: the design moment */
  RZMini.add("u8-med", {
    title: ["The design moment M<sub>Ed</sub>", "Design moment M<sub>Ed</sub>"],
    lead: ["Starts on Worked Example 8.1. Change the axial force and the end moment: when does the minimum N<sub>Ed</sub>e<sub>0</sub> take over from M<sub>02</sub>?",
           "Bermula dengan Worked Example 8.1. Ubah axial force dan end moment: bilakah nilai minimum N<sub>Ed</sub>e<sub>0</sub> mengambil alih daripada M<sub>02</sub>?"],
    state: { N: 2400, M: 90, l0: 1806, h: 400 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 4000, step: 50, unit: "kN" },
      { k: "M", type: "range", label: ["Larger end moment", "End moment yang lebih besar"], min: 0, max: 200, step: 1, unit: "kN m" },
      { k: "l0", type: "range", label: ["Effective length l<sub>0</sub>", "Effective length l<sub>0</sub>"], min: 1500, max: 6000, step: 2, unit: "mm" },
      { k: "h", type: "range", label: ["Depth h in the plane of bending", "Kedalaman h dalam satah bending"], min: 200, max: 800, step: 25, unit: "mm" }
    ],
    calc: function (s) { var ei = s.l0 / 400, Mi = s.N * ei / 1000, M02 = s.M + Mi, e0 = Math.max(s.h / 30, 20), Mmin = s.N * e0 / 1000; return { ei: ei, Mi: Mi, M02: M02, e0: e0, Mmin: Mmin, MEd: Math.max(M02, Mmin), min: Mmin > M02 }; },
    out: function (s, r) {
      return [
        { sym: "e<sub>i</sub>", v: r.ei, d: 1, unit: "mm", sub: "l<sub>0</sub>/400" },
        { sym: "M<sub>02</sub>", v: r.M02, d: 1, unit: "kN m", sub: "= " + fx(s.M, 0) + " + " + fx(r.Mi, 1) },
        { sym: "N<sub>Ed</sub>e<sub>0</sub>", v: r.Mmin, d: 1, unit: "kN m", sub: "e<sub>0</sub> = " + fx(r.e0, 1) + " mm" },
        { sym: "M<sub>Ed</sub>", v: fx(r.MEd, 1) + " kN m", tone: r.min ? "bad" : "good", sub: r.min ? ["the minimum governs", "nilai minimum menentukan"] : ["M<sub>02</sub> governs", "M<sub>02</sub> menentukan"] }
      ];
    },
    height: function () { return 150; },
    draw: function (g, s, r, W, H) {
      var x0 = 14, x1 = W - 70, top = Math.max(r.M02, r.Mmin, 60), X = function (v) { return x0 + (x1 - x0) * v / top; };
      g.text(x0, 24, g.L(["M₀₂ = end moment + N·eᵢ", "M₀₂ = end moment + N·eᵢ"]), "mu sm");
      g.rect(x0, 32, x1 - x0, 20, "track"); g.rect(x0, 32, X(s.M) - x0, 20, "barmut"); g.rect(X(s.M), 32, X(r.M02) - X(s.M), 20, r.min ? "barmut2" : "baracc");
      g.text(X(r.M02) + 6, 47, fx(r.M02, 1), "num");
      g.text(x0, 92, g.L(["minimum: N·e₀, with e₀ = max(h/30; 20 mm)", "minimum: N·e₀, dengan e₀ = max(h/30; 20 mm)"]), "mu sm");
      g.rect(x0, 100, x1 - x0, 20, "track"); g.rect(x0, 100, X(r.Mmin) - x0, 20, r.min ? "baracc" : "barmut");
      g.text(X(r.Mmin) + 6, 115, fx(r.Mmin, 1), "num");
      var xm = X(r.MEd); g.line(xm, 26, xm, 126, "ink dash"); g.text(Math.min(xm + 4, W - 62), 140, "= MEd", "ac");
    },
    note: function (s, r) {
      return r.min ? ["The minimum governs: N<sub>Ed</sub>e<sub>0</sub> = " + fx(r.Mmin, 1) + " kN m is larger than M<sub>02</sub> = " + fx(r.M02, 1) + " kN m. This is usual for an interior column with a large axial force and small end moments. e<sub>i</sub> and e<sub>0</sub> are not added together.",
                      "Nilai minimum menentukan: N<sub>Ed</sub>e<sub>0</sub> = " + fx(r.Mmin, 1) + " kN m lebih besar daripada M<sub>02</sub> = " + fx(r.M02, 1) + " kN m. Ini biasa bagi column dalaman dengan axial force yang besar dan end moment yang kecil. e<sub>i</sub> dan e<sub>0</sub> tidak dijumlahkan."]
                   : ["M<sub>02</sub> governs: the end moment plus the imperfection moment N<sub>Ed</sub>l<sub>0</sub>/400 = " + fx(r.Mi, 1) + " kN m is above the minimum N<sub>Ed</sub>e<sub>0</sub> = " + fx(r.Mmin, 1) + " kN m, which is only a floor.",
                      "M<sub>02</sub> menentukan: end moment bersama imperfection moment N<sub>Ed</sub>l<sub>0</sub>/400 = " + fx(r.Mi, 1) + " kN m melebihi nilai minimum N<sub>Ed</sub>e<sub>0</sub> = " + fx(r.Mmin, 1) + " kN m, yang hanya had bawah."];
    }
  });

  /* ------------------------------------------------------------------ §2: one neutral axis depth, one point (N, M) */
  RZMini.add("u8-nm1", {
    title: ["Strain compatibility: one x, one point (N, M)", "Strain compatibility: satu x, satu titik (N, M)"],
    lead: ["Section 400 × 400, C30/37, d<sub>2</sub> = 44 mm. Move the neutral axis: the strains set the bar stresses, the forces add up to N and their moments to M.",
           "Section 400 × 400, C30/37, d<sub>2</sub> = 44 mm. Gerakkan neutral axis: strain menentukan stress pada bar, daya dijumlahkan menjadi N dan moment-nya menjadi M."],
    state: { x: XBAL, phi: 16 },          // the balance depth 0.617d = 219.6 mm, the point worked in the notes
    controls: [
      { k: "x", type: "range", label: ["Neutral axis depth x", "Kedalaman neutral axis x"], min: 20, max: 800, step: 0.4, unit: "mm", d: 1 },
      { type: "jump", label: ["Go to", "Pergi ke"], opts: [
        [["x = h", "x = h"], function (s) { s.x = SEC.H; }],
        [["Balance", "Balance"], function (s) { s.x = XBAL; }],
        [["N = 0", "N = 0"], function (s) { s.x = solveX(0, SEC.H, SEC.B, secBars(s.phi), SEC.fck); }]] },
      { k: "phi", type: "seg", label: ["Bars", "Bar"], opts: BARSEG }
    ],
    calc: function (s) { var r = nmAt(s.x, SEC.H, SEC.B, secBars(s.phi), SEC.fck); r.etop = s.x <= SEC.H ? 0.0035 : 0.002 * s.x / (s.x - 3 * SEC.H / 7); r.ebot = s.x <= SEC.H ? 0.0035 * (s.x - SEC.H) / s.x : 0.002 * (s.x - SEC.H) / (s.x - 3 * SEC.H / 7); return r; },
    out: function (s, r) {
      var t = r.lay[0], b = r.lay[1], yl = function (q) { return Math.abs(q.sg) >= FYD - 1e-9; };
      return [
        { sym: "F<sub>c</sub>", v: r.Fc, d: 1, unit: "kN", sub: "s = " + fx(r.s, 1) + " mm" },
        { sym: "F<sub>sc</sub>", v: t.F, d: 1, unit: "kN", sub: (yl(t) ? ["yields", "yield"] : ["elastic", "elastic"]) },
        { sym: "F<sub>s</sub>", v: -b.F, d: 1, unit: "kN", sub: b.F > 0 ? ["in compression", "dalam compression"] : (yl(b) ? ["tension, yields", "tension, yield"] : ["tension, elastic", "tension, elastic"]) },
        { sym: "N", v: r.N, d: 0, unit: "kN" },
        { sym: "M", v: r.M, d: 1, unit: "kN m" }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 230; },
    draw: function (g, s, r, W, H) {
      var top = 26, hh = H - 56, sc = hh / SEC.H, Y = function (y) { return top + y * sc; }, sx = 16, sw = W < 380 ? 54 : 80;
      g.rect(sx, top, sw, hh, "conc"); g.rect(sx, top, sw, r.s * sc, "block");
      [SEC.d2, SEC.H - SEC.d2].forEach(function (y) { g.circle(sx + 12, Y(y), 4, "bar"); g.circle(sx + sw - 12, Y(y), 4, "bar"); });
      g.text(sx + sw / 2, H - 10, "400 × 400", "mu sm", "m");
      var ax = sx + sw + (W < 380 ? 96 : 150), lim = 0.006, px = (W < 380 ? 62 : 100) / 0.0035, E = function (e) { return ax + Math.max(-lim, Math.min(lim, e)) * px; };
      g.line(ax, top - 8, ax, top + hh + 8, "mut");
      var pts = [[ax, Y(0)], [E(r.etop), Y(0)]];
      if (r.ebot < -lim) { var yc = s.x * (1 + lim / 0.0035); pts.push([E(-lim), Y(yc)]); pts.push([E(-lim), Y(SEC.H)]); } else pts.push([E(r.ebot), Y(SEC.H)]);
      pts.push([ax, Y(SEC.H)]); pts.push([ax, Y(0)]); g.poly(pts, "mdiag");
      if (s.x <= SEC.H) { g.line(sx - 6, Y(s.x), E(0) + 8, Y(s.x), "acc dash thin"); g.text(sx + sw + 6, Y(s.x) - 5, "x = " + fx(s.x, 1), "ac"); }
      else g.text(sx + sw + 6, top + hh + 2, g.L(["x below the section", "x di bawah section"]), "ac sm");
      g.text(E(r.etop) + 5, Y(0) + 11, fx(r.etop, 4), "num");
      r.lay.forEach(function (q, i) {
        var y = Y(q.y), yld = Math.abs(q.sg) >= FYD - 1e-9; g.line(ax, y, E(q.e), y, yld ? "gold thick" : "ink");
        var lab = (i ? "εs " : "εsc ") + fx(q.e, 5) + (yld ? " ✓" : ""), right = q.e >= 0;
        g.text(right ? Math.max(E(q.e), ax) + 5 : ax + 5, y + (i ? -6 : 17), lab, yld ? "ac sm" : "mu sm");
      });
      g.text(ax + 4, top - 12, g.L(["strain: compression →", "strain: compression →"]), "mu sm");
      if (r.ebot < -lim) g.text(E(-lim) - 2, Y(SEC.H) + 14, "←", "mu sm", "m");
    },
    note: function (s, r) {
      var st = s.x > SEC.H ? ["The neutral axis is below the section: all of it is in compression, and the strain diagram pivots on 0.002 at 3h/7 (EC2 Figure 6.1).", "Neutral axis berada di bawah section: keseluruhannya dalam compression, dan strain diagram berpaksi pada 0.002 di 3h/7 (EC2 Figure 6.1)."]
        : s.x > XBAL + 0.05 ? ["x is deeper than the balance depth " + fx(XBAL, 1) + " mm: the concrete reaches 0.0035 before the tension bars yield (compression controls).", "x lebih dalam daripada balance depth " + fx(XBAL, 1) + " mm: konkrit mencapai 0.0035 sebelum tension bar yield (compression controls)."]
        : s.x < XBAL - 0.05 ? ["x is shallower than the balance depth " + fx(XBAL, 1) + " mm: the tension bars yield before the concrete crushes (tension controls).", "x lebih cetek daripada balance depth " + fx(XBAL, 1) + " mm: tension bar yield sebelum konkrit hancur (tension controls)."]
        : ["The balance point: 0.0035 at the face just as the tension bars reach ε<sub>yd</sub> = 0.00217. M is the largest the section can carry.", "Balance point: 0.0035 pada muka tepat ketika tension bar mencapai ε<sub>yd</sub> = 0.00217. M ialah yang terbesar yang boleh dibawa oleh section."];
      return [st[0] + " N = F<sub>c</sub> + F<sub>sc</sub> − F<sub>s</sub>.", st[1] + " N = F<sub>c</sub> + F<sub>sc</sub> − F<sub>s</sub>."];
    }
  });

  /* ------------------------------------------------------------------ §3: the N-M interaction diagram and a design point */
  var curveCache = {};
  function curve(phi) {
    if (curveCache[phi]) return curveCache[phi];
    var bars = secBars(phi), pts = [], i, n = 140, x0 = solveX(0, SEC.H, SEC.B, bars, SEC.fck), r;
    for (i = 0; i <= n; i++) { r = nmAt(x0 * Math.pow(1e4 * SEC.H / x0, Math.pow(i / n, 3)), SEC.H, SEC.B, bars, SEC.fck); pts.push([Math.max(0, r.M), r.N]); }
    var c = { pts: pts, N0: pts[n][1], bal: nmAt(XBAL, SEC.H, SEC.B, bars, SEC.fck) }; c.Mmax = c.bal.M; return (curveCache[phi] = c);
  }
  RZMini.add("u8-nm", {
    title: ["The N–M interaction diagram", "N–M interaction diagram"],
    lead: ["The curve of the 400 × 400 section. Move the design point (M<sub>Ed</sub>, N<sub>Ed</sub>): inside the curve is safe. Does more axial force raise or lower the moment capacity?",
           "Lengkung bagi section 400 × 400. Gerakkan design point (M<sub>Ed</sub>, N<sub>Ed</sub>): di dalam lengkung adalah selamat. Adakah axial force yang lebih besar menaikkan atau menurunkan moment capacity?"],
    state: { N: 2400, M: 100.8, phi: 16 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 0, max: 4000, step: 25, unit: "kN" },
      { k: "M", type: "range", label: ["Design moment M<sub>Ed</sub>", "Design moment M<sub>Ed</sub>"], min: 0, max: 350, step: 0.2, unit: "kN m", d: 1 },
      { k: "phi", type: "seg", label: ["Bars", "Bar"], opts: BARSEG }
    ],
    calc: function (s) { var c = curve(s.phi), r = mrd(s.N, SEC.H, SEC.B, secBars(s.phi), SEC.fck), MRd = r ? Math.max(0, r.M) : 0; return { c: c, MRd: MRd, safe: !!r && s.M <= MRd + 1e-9, over: !r, tens: s.N < c.bal.N }; },
    out: function (s, r) {
      return [
        { sym: ["M<sub>Rd</sub> at N<sub>Ed</sub>", "M<sub>Rd</sub> pada N<sub>Ed</sub>"], v: r.MRd, d: 1, unit: "kN m", sub: r.tens ? ["tension controls", "tension controls"] : ["compression controls", "compression controls"] },
        { sym: ["Balance", "Balance"], v: r.c.bal.N, d: 0, unit: "kN", sub: "M = " + fx(r.c.Mmax, 1) + " kN m" },
        { sym: ["Verdict", "Keputusan"], v: r.safe ? "Safe" : "Not safe", tone: r.safe ? "good" : "bad", sub: r.over ? "N<sub>Ed</sub> > N<sub>0</sub>" : "M<sub>Ed</sub> = " + fx(s.M, 1) + (r.safe ? " ≤ " : " > ") + fx(r.MRd, 1) }
      ];
    },
    height: function (W) { return W < 380 ? 250 : 300; },
    draw: function (g, s, r, W, H) {
      var l = 46, rt = 16, t = 14, b = 36, Mt = Math.max(250, Math.ceil(Math.max(r.c.Mmax, s.M) / 50) * 50 + 50), Nt = Math.max(3500, Math.ceil(Math.max(r.c.N0, s.N) / 500) * 500 + 500);
      var X = function (m) { return l + (W - l - rt) * m / Mt; }, Y = function (n) { return H - b - (H - t - b) * n / Nt; }, v;
      for (v = 0; v <= Nt; v += 1000) { g.line(l, Y(v), W - rt, Y(v), "grid"); g.text(l - 6, Y(v) + 4, String(v), "mu sm", "e"); }
      for (v = 0; v <= Mt; v += (W < 380 ? 100 : 50)) { g.line(X(v), t, X(v), H - b, "grid"); g.text(X(v), H - b + 15, String(v), "mu sm", "m"); }
      g.text(W - rt, H - 6, "M (kN m)", "mu sm", "e"); g.text(l + 6, t + 13, "N (kN)", "mu sm");
      g.poly(r.c.pts.map(function (p) { return [X(p[0]), Y(p[1])]; }), "acc");
      g.line(l, Y(r.c.bal.N), X(r.c.Mmax), Y(r.c.bal.N), "gold dash thin"); g.circle(X(r.c.Mmax), Y(r.c.bal.N), 4.5, "dotgold");
      g.text(X(r.c.Mmax) - 8, Y(r.c.bal.N) + 16, "balance", "mu sm", "e");
      if (!r.over) { g.line(X(Math.min(s.M, r.MRd)), Y(s.N), X(Math.max(s.M, r.MRd)), Y(s.N), r.safe ? "goodl dash" : "badl dash"); g.line(X(r.MRd), Y(s.N) - 5, X(r.MRd), Y(s.N) + 5, "ink thick"); }
      g.circle(X(s.M), Y(s.N), 6.5, r.safe ? "dotgood" : "dotbad");
      var lab = "(" + fx(s.M, 1) + "; " + fx(s.N, 0) + ")", right = X(s.M) < W - 110;
      g.text(X(s.M) + (right ? 10 : -10), Y(s.N) - 9, lab, "num", right ? "s" : "e");
    },
    note: function (s, r) {
      if (r.over) return ["N<sub>Ed</sub> is above the squash load N<sub>0</sub> = " + fx(r.c.N0, 0) + " kN: the section cannot carry it even with no moment.", "N<sub>Ed</sub> melebihi squash load N<sub>0</sub> = " + fx(r.c.N0, 0) + " kN: section tidak dapat membawanya walaupun tanpa moment."];
      return r.tens ? ["Below the balance load (" + fx(r.c.bal.N, 0) + " kN) tension controls: more axial force holds the section together and M<sub>Rd</sub> rises. Here a smaller N<sub>Ed</sub> is the more severe case.",
                       "Di bawah balance load (" + fx(r.c.bal.N, 0) + " kN), tension controls: axial force yang lebih besar memegang section dan M<sub>Rd</sub> meningkat. Di sini, N<sub>Ed</sub> yang lebih kecil ialah kes yang lebih kritikal."]
                    : ["Above the balance load (" + fx(r.c.bal.N, 0) + " kN) compression controls: the axial force uses up the concrete and M<sub>Rd</sub> falls as N<sub>Ed</sub> grows.",
                       "Di atas balance load (" + fx(r.c.bal.N, 0) + " kN), compression controls: axial force menggunakan kapasiti konkrit dan M<sub>Rd</sub> menurun apabila N<sub>Ed</sub> bertambah."];
    }
  });

  /* ------------------------------------------------------------------ §4: the design chart */
  var chartCache = {};
  function chartCurves(d2h) {
    if (chartCache[d2h]) return chartCache[d2h];
    var out = {}, i, j;
    for (i = 0; i <= 5; i++) { var om = i / 5, As = om * 1e6 * 30 / FYK, bars = twoLayer(1000, d2h * 1000, As), pts = [], c = [];
      for (j = 0; j <= 160; j++) { var r = nmAt(1000 * Math.pow(10, -2.3 + j * 4.3 / 160), 1000, 1000, bars, 30); pts.push([r.M * 1e6 / (1e9 * 30), r.N * 1e3 / (1e6 * 30)]); }
      pts.push([0, 0.567 + 0.8 * om]);
      for (j = 1; j < pts.length; j++) { var a = pts[j - 1], b = pts[j]; if (a[1] < 0 && b[1] >= 0) { var t = -a[1] / (b[1] - a[1]); c.push([a[0] + t * (b[0] - a[0]), 0]); } if (b[1] >= 0) c.push(b); }
      out[om.toFixed(1)] = c; }
    return (chartCache[d2h] = out);
  }
  RZMini.add("u8-chart", {
    title: ["The design chart: ν, μ and ω", "Design chart: ν, μ dan ω"],
    lead: ["A square column b = h in C30/37 with B500 bars. Change the loads and the size: the point moves on the chart, and ω gives A<sub>s</sub>. Starts on Worked Example 8.1.",
           "Column segi empat sama b = h, C30/37 dengan bar B500. Ubah beban dan saiz: titik bergerak pada chart, dan ω memberi A<sub>s</sub>. Bermula dengan Worked Example 8.1."],
    state: { N: 2400, M: 100.8, h: 400, d2h: 0.15 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 5000, step: 50, unit: "kN" },
      { k: "M", type: "range", label: ["Design moment M<sub>Ed</sub>", "Design moment M<sub>Ed</sub>"], min: 0, max: 600, step: 0.2, unit: "kN m", d: 1 },
      { k: "h", type: "range", label: ["Section b = h", "Section b = h"], min: 250, max: 600, step: 25, unit: "mm" },
      { k: "d2h", type: "seg", label: ["Chart d<sub>2</sub>/h", "Chart d<sub>2</sub>/h"], opts: [[0.1, "0.10"], [0.15, "0.15"], [0.2, "0.20"]] }
    ],
    calc: function (s) { var nu = s.N * 1e3 / (s.h * s.h * 30), mu = s.M * 1e6 / (s.h * s.h * s.h * 30), As = asReq(s.N, s.M, s.h, s.h, s.d2h * s.h, 30); return { nu: nu, mu: mu, As: As, om: As * FYK / (s.h * s.h * 30) }; },
    out: function (s, r) {
      return [
        { sym: "ν", v: r.nu, d: 2, sub: "N<sub>Ed</sub>/(bhf<sub>ck</sub>)" },
        { sym: "μ", v: r.mu, d: 4, sub: "M<sub>Ed</sub>/(bh²f<sub>ck</sub>)" },
        { sym: "ω", v: isFinite(r.om) ? r.om : "> 1", d: 2, sub: ["from the chart", "daripada chart"] },
        { sym: "A<sub>s</sub>", v: isFinite(r.As) ? r.As : "–", d: 0, unit: isFinite(r.As) ? "mm²" : "", sub: "ωbhf<sub>ck</sub>/f<sub>yk</sub>" }
      ];
    },
    height: function (W) { return W < 380 ? 260 : 310; },
    draw: function (g, s, r, W, H) {
      var l = 40, rt = 14, t = 14, b = 36, mt = 0.5, nt = 1.4, X = function (m) { return l + (W - l - rt) * Math.min(m, mt) / mt; }, Y = function (n) { return H - b - (H - t - b) * Math.min(n, nt) / nt; }, v, C = chartCurves(s.d2h), k;
      for (v = 0; v <= 14; v += 2) { g.line(l, Y(v / 10), W - rt, Y(v / 10), "grid"); g.text(l - 6, Y(v / 10) + 4, (v / 10).toFixed(1), "mu sm", "e"); }
      for (v = 0; v <= 5; v++) { g.line(X(v / 10), t, X(v / 10), H - b, "grid"); g.text(X(v / 10), H - b + 15, (v / 10).toFixed(1), "mu sm", "m"); }
      g.text(W - rt, H - 6, "μ = M/(bh²fck)", "mu sm", "e"); g.text(W - rt - 4, t + 13, "ν = N/(bhfck)", "mu sm", "e");
      for (k in C) { var pts = C[k].filter(function (p) { return p[0] <= mt; }).map(function (p) { return [X(p[0]), Y(p[1])]; }); g.poly(pts, k === "0.0" ? "mut" : "acc thin");
        var q = C[k].reduce(function (a, p) { return p[0] > a[0] && p[0] <= mt ? p : a; }, [0, 0]); g.text(X(q[0]) + 3, Y(q[1]) + 4, (k === "0.0" ? "ω = 0" : (+k).toFixed(1)), "mu sm"); }
      var inside = r.nu <= nt && r.mu <= mt; g.circle(X(r.mu), Y(r.nu), 6.5, isFinite(r.As) && inside ? "dotgood" : "dotbad");
      g.text(X(r.mu) + (X(r.mu) < W - 120 ? 10 : -10), Y(r.nu) - 9, "(" + fx(r.mu, 3) + "; " + fx(r.nu, 2) + ")", "num", X(r.mu) < W - 120 ? "s" : "e");
    },
    note: function (s, r) {
      if (!isFinite(r.As)) return ["The point is outside the chart: no amount of steel up to ω = 1 carries it. Make the section larger.", "Titik berada di luar chart: tiada jumlah steel sehingga ω = 1 yang dapat membawanya. Besarkan section."];
      if (r.As === 0) return ["The point lies inside the ω = 0 curve: the concrete alone carries it. Provide A<sub>s,min</sub> (§5).", "Titik berada di dalam lengkung ω = 0: konkrit sahaja sudah mencukupi. Sediakan A<sub>s,min</sub> (§5)."];
      return ["ω = " + fx(r.om, 2) + " is computed here; read by eye on the printed chart it is good to about ±0.02, so finish with the direct check. A larger section moves the point down and to the left: ν falls with h², μ with h³.",
              "ω = " + fx(r.om, 2) + " dikira di sini; dibaca dengan mata pada chart bercetak, ketepatannya lebih kurang ±0.02, maka akhiri dengan semakan terus. Section yang lebih besar menggerakkan titik ke bawah dan ke kiri: ν menurun dengan h², μ dengan h³."];
    }
  });

  /* ------------------------------------------------------------------ §5: A_s,min, A_s,max and the bars */
  var SETS = [[4, 12], [4, 16], [4, 20], [4, 25], [8, 20], [4, 32], [8, 25], [8, 32], [12, 32]].map(function (q) { return { name: q[0] + "H" + q[1], A: Math.round(q[0] * barA(q[1])) }; });
  RZMini.add("u8-bars", {
    title: ["A<sub>s,min</sub>, A<sub>s,max</sub> and the bars", "A<sub>s,min</sub>, A<sub>s,max</sub> dan bar"],
    lead: ["A square column b = h with B500 bars. The chart asks for an area; the limits of EC2 9.5.2 decide what you provide.",
           "Column segi empat sama b = h dengan bar B500. Chart meminta satu luas; had EC2 9.5.2 menentukan apa yang anda sediakan."],
    state: { N: 2400, h: 400, req: 768 },
    controls: [
      { k: "N", type: "range", label: ["Axial force N<sub>Ed</sub>", "Axial force N<sub>Ed</sub>"], min: 200, max: 5000, step: 50, unit: "kN" },
      { k: "h", type: "range", label: ["Section b = h", "Section b = h"], min: 250, max: 600, step: 25, unit: "mm" },
      { k: "req", type: "range", label: ["A<sub>s</sub> from the chart", "A<sub>s</sub> daripada chart"], min: 0, max: 8000, step: 4, unit: "mm²" }
    ],
    calc: function (s) { var Ac = s.h * s.h, a = 0.10 * s.N * 1e3 / FYD, b = 0.002 * Ac, mn = Math.max(a, b), mx = 0.04 * Ac, need = Math.max(s.req, mn), set = null, i; for (i = 0; i < SETS.length; i++) if (SETS[i].A >= need) { set = SETS[i]; break; }
      return { a: a, b: b, mn: mn, mx: mx, need: need, set: set, ok: !!set && set.A <= mx, minGov: mn > s.req }; },
    out: function (s, r) {
      return [
        { sym: "A<sub>s,min</sub>", v: r.mn, d: 0, unit: "mm²", sub: r.a >= r.b ? "0.10N<sub>Ed</sub>/f<sub>yd</sub>" : "0.002A<sub>c</sub>" },
        { sym: "A<sub>s,max</sub>", v: r.mx, d: 0, unit: "mm²", sub: "0.04A<sub>c</sub>" },
        { sym: ["Provide", "Sediakan"], v: r.ok ? r.set.name : "–", tone: r.ok ? "good" : "bad", sub: r.ok ? r.set.A + " mm² ≥ " + fx(r.need, 0) + " (" + fx(100 * r.set.A / (s.h * s.h), 2) + " %)" : ["more than 4 %: enlarge the section", "melebihi 4 %: besarkan section"] }
      ];
    },
    height: function () { return 120; },
    draw: function (g, s, r, W, H) {
      var x0 = 14, x1 = W - 14, top = Math.max(r.mx * 1.15, r.need * 1.05), X = function (v) { return x0 + (x1 - x0) * Math.min(v, top) / top; }, y = 52;
      g.rect(x0, y, x1 - x0, 16, "zbad"); g.rect(X(r.mn), y, X(r.mx) - X(r.mn), 16, "zgood");
      g.text(X(r.mn), y - 6, "min " + fx(r.mn, 0), "mu sm", X(r.mn) > x1 - 60 ? "e" : "s"); g.text(X(r.mx), y - 6, "max " + fx(r.mx, 0), "mu sm", "e");
      g.line(X(s.req), y - 4, X(s.req), y + 20, "ink thick"); g.text(X(s.req), y + 34, g.L(["chart ", "chart "]) + s.req, "num", X(s.req) > x1 - 70 ? "e" : X(s.req) < x0 + 40 ? "s" : "m");
      if (r.set) { g.circle(X(r.set.A), y + 8, 6.5, r.ok ? "dotgood" : "dotbad"); g.text(X(r.set.A), y + 52, r.set.name + " = " + r.set.A, "num", X(r.set.A) > x1 - 70 ? "e" : X(r.set.A) < x0 + 50 ? "s" : "m"); }
      g.text(x0, 18, g.L(["allowed range of A_s (mm²)", "julat A_s yang dibenarkan (mm²)"]), "mu sm");
    },
    note: function (s, r) {
      if (!r.ok) return ["The steel needed is more than 4 % of the section (EC2 9.5.2(3)): the bars would not leave room for the concrete. Enlarge the column.", "Steel yang diperlukan melebihi 4 % daripada section (EC2 9.5.2(3)): bar tidak meninggalkan ruang untuk konkrit. Besarkan column."];
      return r.minGov ? ["The chart asks for less than A<sub>s,min</sub>, so the minimum governs: " + (r.a >= r.b ? "0.10N<sub>Ed</sub>/f<sub>yd</sub> = " + fx(r.a, 0) + " mm², the term of a heavily loaded column." : "0.002A<sub>c</sub> = " + fx(r.b, 0) + " mm², the term of a lightly loaded column.") + " At least 4 bars of at least 12 mm.",
                         "Chart meminta kurang daripada A<sub>s,min</sub>, maka nilai minimum menentukan: " + (r.a >= r.b ? "0.10N<sub>Ed</sub>/f<sub>yd</sub> = " + fx(r.a, 0) + " mm², sebutan bagi column yang dibebani berat." : "0.002A<sub>c</sub> = " + fx(r.b, 0) + " mm², sebutan bagi column yang dibebani ringan.") + " Sekurang-kurangnya 4 bar bersaiz sekurang-kurangnya 12 mm."]
                      : ["The chart governs: provide at least " + fx(s.req, 0) + " mm², within A<sub>s,min</sub> and A<sub>s,max</sub>. Then finish with the direct check for the bars chosen.", "Chart menentukan: sediakan sekurang-kurangnya " + fx(s.req, 0) + " mm², di antara A<sub>s,min</sub> dan A<sub>s,max</sub>. Kemudian akhiri dengan semakan terus bagi bar yang dipilih."];
    }
  });

  /* ------------------------------------------------------------------ §6: links */
  var PH = [12, 16, 20, 25, 32, 40];
  RZMini.add("u8-links", {
    title: ["Links: size and spacing", "Link: saiz dan spacing"],
    lead: ["The largest bar sets the link size; the smallest bar and the column side set the spacing. Starts on Worked Example 8.1 (4H16, 400 × 400).",
           "Bar terbesar menentukan saiz link; bar terkecil dan sisi column menentukan spacing. Bermula dengan Worked Example 8.1 (4H16, 400 × 400)."],
    state: { pmax: 16, pmin: 16, b: 400 },
    controls: [
      { k: "pmax", type: "seg", label: ["Largest bar φ<sub>max</sub>", "Bar terbesar φ<sub>max</sub>"], opts: PH.map(function (d) { return [d, "H" + d]; }) },
      { k: "pmin", type: "seg", label: ["Smallest bar φ<sub>min</sub>", "Bar terkecil φ<sub>min</sub>"], opts: PH.slice(0, 5).map(function (d) { return [d, "H" + d]; }) },
      { k: "b", type: "range", label: ["Smaller side of the column b", "Sisi column yang lebih kecil, b"], min: 200, max: 600, step: 25, unit: "mm" }
    ],
    calc: function (s) { var pmin = Math.min(s.pmin, s.pmax), need = Math.max(6, s.pmax / 4), link = need <= 6 ? 6 : need <= 8 ? 8 : need <= 10 ? 10 : 12, a = 20 * pmin, sm = Math.min(a, s.b, 400), s6 = 0.6 * sm, fl = function (v) { return Math.floor(v / 25 + 1e-9) * 25; };
      return { pmin: pmin, need: need, link: link, sm: sm, s6: s6, sp: fl(sm), sp6: fl(s6), gov: sm === a ? "20φ<sub>min</sub>" : sm === s.b ? "b" : "400 mm", laps: s.pmax > 14 }; },
    out: function (s, r) {
      return [
        { sym: "φ<sub>link</sub>", v: "H" + r.link, sub: "≥ max(6; " + s.pmax + "/4) = " + fx(r.need, r.need % 1 ? 2 : 0) },
        { sym: "s<sub>cl,max</sub>", v: r.sm, d: 0, unit: "mm", sub: r.gov },
        { sym: ["Near beams and slabs", "Berhampiran beam dan slab"], v: r.s6, d: 0, unit: "mm", sub: "0.6 s<sub>cl,max</sub>" },
        { sym: ["Use", "Guna"], v: "H" + r.link + "-" + r.sp, tone: "good", sub: ["closer zones: H" + r.link + "-" + r.sp6, "zon rapat: H" + r.link + "-" + r.sp6] }
      ];
    },
    height: function (W) { return W < 380 ? 230 : 250; },
    draw: function (g, s, r, W, H) {
      var Hc = 3000, top = 22, sc = (H - 44) / Hc, cw = Math.max(26, s.b * sc * 1.6), cx = W < 380 ? 70 : 110, zone = Math.max(s.b, 400) , y, Y = function (v) { return top + v * sc; };
      g.rect(cx - cw / 2 - 40, top - 10, cw + 80, 10, "conc"); g.rect(cx - cw / 2 - 40, Y(Hc), cw + 80, 10, "conc");
      g.rect(cx - cw / 2, top, cw, Hc * sc, "colbox");
      g.line(cx - cw / 2 + 5, top, cx - cw / 2 + 5, Y(Hc), "mut"); g.line(cx + cw / 2 - 5, top, cx + cw / 2 - 5, Y(Hc), "mut");
      zone = s.b;                                                         // square column: the larger dimension is b
      var lv = [], v;
      for (v = 50; v <= zone + 1e-9; v += r.sp6) lv.push([v, 1]);
      var last = lv.length ? lv[lv.length - 1][0] : 50;
      for (v = last + r.sp; v < Hc - zone - 1e-9; v += r.sp) lv.push([v, 0]);
      for (v = Hc - 50; v >= Hc - zone - 1e-9; v -= r.sp6) lv.push([v, 1]);
      lv.forEach(function (q) { g.line(cx - cw / 2 + 2, Y(q[0]), cx + cw / 2 - 2, Y(q[0]), q[1] ? "acc thin" : "ink"); });
      var xr = cx + cw / 2 + 52;
      g.dim(xr, Y(0), xr, Y(zone), "H" + r.link + "-" + r.sp6, "acc");
      g.dim(xr, Y(zone), xr, Y(Hc - zone), "H" + r.link + "-" + r.sp, "mut");
      g.dim(xr, Y(Hc - zone), xr, Y(Hc), "H" + r.link + "-" + r.sp6, "acc");
      g.text(6, H - 6, g.L(["3.0 m clear, drawn to scale", "3.0 m clear, mengikut skala"]), "mu sm");
    },
    note: function (s, r) {
      var a = s.pmin > s.pmax ? ["The smallest bar cannot be larger than the largest: H" + r.pmin + " is used for both. ", "Bar terkecil tidak boleh lebih besar daripada bar terbesar: H" + r.pmin + " digunakan untuk kedua-duanya. "] : ["", ""];
      return [a[0] + "s<sub>cl,max</sub> = min(20 × " + r.pmin + "; " + s.b + "; 400) = " + fx(r.sm, 0) + " mm, rounded down to " + r.sp + ". The spacing closes to 0.6 of this within the larger column dimension of a beam or slab" + (r.laps ? ", and at laps because the largest bar is over 14 mm." : "; at laps it stays, because the largest bar is not over 14 mm."),
              a[1] + "s<sub>cl,max</sub> = min(20 × " + r.pmin + "; " + s.b + "; 400) = " + fx(r.sm, 0) + " mm, dibundarkan ke bawah kepada " + r.sp + ". Spacing dirapatkan kepada 0.6 daripada nilai ini dalam jarak dimensi column yang lebih besar dari beam atau slab" + (r.laps ? ", dan di lap kerana bar terbesar melebihi 14 mm." : "; di lap ia kekal, kerana bar terbesar tidak melebihi 14 mm.")];
    }
  });
})();
