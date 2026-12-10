/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Lab S2 Influence Lines, in §3, §5, §6 and §7 of the notes (§4 already has its Müller–Breslau
   demonstration; §1, §2 and §8 have no variable to move):
     s2-arm     §3  the length c of the cantilever BC and the position of the unit load -> η_A, η_B, η_C, the two
                    numbers −c/250 and 1 + c/250 that the model's 190 mm turns into −0.76 and 1.76                (Steps 1 to 3)
     s2-udl     §5  a response, and a uniformly distributed load w from a to b -> the area under its influence
                    line over the loaded length (positive and negative parts) and R = w × area                    (Section 5.2, Worked example 2)
     s2-reduce  §6  a gauge, a halt and a reading in divisions under the 2.5 kg mass -> η_test, η_theory, the
                    difference, and the percentage where it means something                                       (the data reduction of §6)
     s2-error   §7  a placement error, a gauge error, the member and an ordinate -> the two terms of the table,
                    their sum in quadrature and what it is as a percentage of the ordinate                        (the table of §7)
   The framework is mini.js (a copy of SEAA4243-FEM/shared/mini.js). Fixed and said on the page: spans AB = CD = EF =
   250 mm; one gauge division = 0.05 kgf; Test 1 uses the 2.5 kg mass. The figures do not repeat the Explorer tab
   (reactions for a load group, the explanation of each ordinate, the critical position, the net areas): each one
   changes something the Explorer keeps fixed. web/functest_mini.cjs checks the numbers against the notes (−0.76,
   1.76; +125, −72.2, −95.0, −42.2 mm, 1.25, −1.67, −0.42 kgf, 607.2 mm; 0.02 per division, 10 % at halt 2; ±0.020,
   ±0.015, ±0.03, 3 % and 15 %) and against formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, L = 250, xB = 250, xC = 440, xD = 690, xE = 880, xF = 1130,
    HALTS = [["A", 0], ["1", 100], ["2", 200], ["B", 250], ["3", 300], ["4", 400], ["C", 440], ["5", 500], ["6", 600], ["D", 690], ["7", 700], ["8", 800], ["E", 880], ["9", 900], ["10", 1000], ["11", 1100], ["F", 1130]];
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function pm(v, d) { var t = fx(Math.abs(v), d); return (+t === 0 ? "" : v < 0 ? "−" : "+") + t; }
  function RC(x) { return x >= xC && x <= xD ? (xD - x) / L : 0; }
  function RD(x) { return x >= xC && x <= xD ? (x - xC) / L : 0; }
  var IL = {
    A: function (x) { return x <= xC ? (xB - x) / L : x <= xD ? -(xC - xB) / L * RC(x) : 0; },
    B: function (x) { return x <= xC ? x / L : x <= xD ? (xC / L) * RC(x) : 0; },
    E: function (x) { return x >= xD ? (xF - x) / L : x >= xC ? ((xF - xD) / L) * RD(x) : 0; }
  };
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, n = Math.sqrt(dx * dx + dy * dy); if (n < 3) return; dx /= n; dy /= n;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 7 * dx + 3.5 * dy, y1 - 7 * dy - 3.5 * dx], [x1, y1], [x1 - 7 * dx - 3.5 * dy, y1 - 7 * dy + 3.5 * dx]], cls || "acc");
  }
  function tri(g, x, y) { g.poly([[x, y + 2], [x - 6, y + 12], [x + 6, y + 12], [x, y + 2]], "ink"); }
  /* the bridge of the model as a line with its supports and hinges, on the scale X */
  function bridge(g, X, y) {
    g.line(X(0), y, X(xF), y, "ink thick"); [0, xB, xE, xF].forEach(function (x) { tri(g, X(x), y); });
    [xC, xD].forEach(function (x) { g.circle(X(x), y, 3.5, "ring"); });
    [["A", 0], ["B", xB], ["C", xC], ["D", xD], ["E", xE], ["F", xF]].forEach(function (p) { g.text(X(p[1]), y + 25, p[0], "mu sm", "m"); });
  }

  /* ------------------------------------------------------------------ §3: where −0.76 and 1.76 come from */
  RZMini.add("s2-arm", {
    title: ["Where −0.76 and 1.76 come from", "Dari mana datangnya −0.76 dan 1.76"],
    lead: ["Beam ABC and the suspended span, with the length c of the cantilever BC free to change. Move the unit load and change c; in the model c = 190 mm.",
           "Beam ABC dan suspended span, dengan panjang c bagi cantilever BC boleh diubah. Gerakkan unit load dan ubah c; dalam model, c = 190 mm."],
    state: { c: 190, x: 440 },
    controls: [
      { k: "c", type: "range", label: ["Cantilever BC, c", "Cantilever BC, c"], min: 0, max: 250, step: 10, unit: "mm" },
      { k: "x", type: "range", label: ["Unit load at x, from A", "Unit load pada x, dari A"], min: 0, max: 750, step: 10, unit: "mm" }
    ],
    calc: function (s) {
      var c = s.c, tc = 250 + c, td = tc + 250, x = Math.min(s.x, td), on = x <= tc ? "ABC" : "CD", hc = on === "CD" ? (td - x) / L : 0, hd = on === "CD" ? (x - tc) / L : 0;
      return { tc: tc, td: td, x: x, on: on, hc: hc, hd: hd, a: on === "ABC" ? (L - x) / L : -(c / L) * hc, b: on === "ABC" ? x / L : (1 + c / L) * hc, fa: -c / L, fb: 1 + c / L };
    },
    out: function (s, r) {
      return [
        { sym: "η<sub>A</sub>", v: sg(r.a, 3), sub: r.on === "ABC" ? "(250 − x)/250" : ["−c/250 × η<sub>C</sub>", "−c/250 × η<sub>C</sub>"], tone: r.a < -1e-9 ? "bad" : "" },
        { sym: "η<sub>B</sub>", v: sg(r.b, 3), sub: r.on === "ABC" ? "x/250" : "(1 + c/250) × η<sub>C</sub>" },
        { sym: ["η<sub>C</sub> · load on " + r.on, "η<sub>C</sub> · load pada " + r.on], v: sg(r.hc, 3), sub: r.on === "ABC" ? ["the suspended span is unloaded", "suspended span tidak dibebani"] : ["lever rule on CD", "lever rule pada CD"] },
        { sym: ["At the tip C: η<sub>A</sub> · η<sub>B</sub>", "Di hujung C: η<sub>A</sub> · η<sub>B</sub>"], v: sg(r.fa, 2) + " · " + sg(r.fb, 2), tone: "good", sub: "−c/250 · 1 + c/250" }
      ];
    },
    height: function (W) { return 188; },
    draw: function (g, s, r, W, H) {
      var x0 = 22, x1 = W - 16, X = function (x) { return x0 + (x1 - x0) * x / 750; }, yb = 40, y0 = 128, K = 26, Y = function (v) { return y0 - K * v; },
        A = [[0, 1], [r.tc, r.fa], [r.td, 0]], B = [[0, 0], [r.tc, r.fb], [r.td, 0]], P = function (q) { return [X(q[0]), Y(q[1])]; };
      g.line(X(0), yb, X(r.tc), yb, "ink thick"); g.line(X(r.tc), yb, X(r.td), yb, "ink"); tri(g, X(0), yb); tri(g, X(250), yb);
      g.circle(X(r.tc), yb, 3.5, "ring"); g.circle(X(r.td), yb, 3.5, "ring");
      [["A", 0], ["B", 250], ["C", r.tc], ["D", r.td]].forEach(function (p) { g.text(X(p[1]), yb + 26, p[0], "mu sm", "m"); });
      arrow(g, X(r.x), yb - 28, X(r.x), yb - 3); g.text(X(r.x) + (r.x > 600 ? -6 : 6), yb - 20, "1", "ac sm", r.x > 600 ? "e" : "s");
      g.line(x0, y0, x1, y0, "mut"); g.line(X(r.x), yb + 4, X(r.x), Y(Math.min(r.a, 0)) , "grid");
      g.poly(B.map(P), "goodl"); g.poly(A.map(P), "acc");
      g.circle(X(r.x), Y(r.b), 4, "ring"); g.circle(X(r.x), Y(r.a), 4.5, "dotgold");
      g.text(x0 - 4, Y(1) + 4, "1", "mu sm", "e"); g.text(X(r.tc) + 8, Y(r.fb) + 4, sg(r.fb, 2), "sm"); if (s.c > 0) g.text(X(r.tc), Y(r.fa) + 14, sg(r.fa, 2), "ac sm", "m");
      g.text(W / 2, H - 5, g.L(["blue: ηA · green: ηB · the kink is at the hinge C", "biru: ηA · hijau: ηB · bengkok berada di hinge C"]), "mu sm", "m");
    },
    note: function (s, r) {
      var c = s.c, e0 = c === 0 ? " With c = 0 the tip is at B: nothing pulls A down, and B never carries more than the load." : "", m0 = c === 0 ? " Dengan c = 0, hujung berada di B: tiada apa yang menarik A ke bawah, dan B tidak pernah membawa lebih daripada load." : "";
      return ["ABC is one rigid beam on A and B, so the line of Step 1 does not stop at B: at the tip, η_A = (250 − x_C)/250 = −c/250 = " + sg(r.fa, 2) + " and η_B = x_C/250 = 1 + c/250 = " + sg(r.fb, 2) + ". For a load on CD these two numbers multiply the hinge force η_C (Step 3). A longer arm means more uplift at A and more than the whole load on B; the two always add up to the share that reaches ABC." + e0,
              "ABC ialah satu beam tegar di atas A dan B, jadi garis Step 1 tidak berhenti di B: di hujung, η_A = (250 − x_C)/250 = −c/250 = " + sg(r.fa, 2) + " dan η_B = x_C/250 = 1 + c/250 = " + sg(r.fb, 2) + ". Bagi load pada CD, dua nombor ini didarab dengan hinge force η_C (Step 3). Arm yang lebih panjang bermaksud lebih banyak uplift di A dan lebih daripada keseluruhan load pada B; jumlah kedua-duanya sentiasa sama dengan bahagian yang sampai ke ABC." + m0];
    }
  });

  /* ------------------------------------------------------------------ §5: a distributed load on part of the model */
  var VX = [0, xB, xC, xD, xE, xF];
  /* the influence line f between lo and hi as points, split at its vertices and zero crossings */
  function pieces(f, lo, hi) {
    var xs = [lo], i, pts = [], x, v, p, xz;
    for (i = 0; i < VX.length; i++) if (VX[i] > lo && VX[i] < hi) xs.push(VX[i]);
    xs.push(hi);
    for (i = 0; i < xs.length; i++) { x = xs[i]; v = f(x); if (pts.length) { p = pts[pts.length - 1]; if ((p[1] > 1e-12 && v < -1e-12) || (p[1] < -1e-12 && v > 1e-12)) { xz = p[0] + (x - p[0]) * p[1] / (p[1] - v); pts.push([xz, 0]); } } pts.push([x, v]); }
    return pts;
  }
  function areas(f, lo, hi) { var p = pieces(f, lo, hi), i, a, pos = 0, neg = 0; for (i = 1; i < p.length; i++) { a = 0.5 * (p[i][1] + p[i - 1][1]) * (p[i][0] - p[i - 1][0]); if (a > 0) pos += a; else neg += a; } return { pos: pos, neg: neg, net: pos + neg, pts: p }; }
  RZMini.add("s2-udl", {
    title: ["Load one length, read the area", "Bebankan satu bahagian, baca area"],
    lead: ["A uniformly distributed load w from a to b on the model. Choose the response and move the two ends of the load.",
           "Uniformly distributed load w dari a hingga b pada model. Pilih response dan gerakkan dua hujung load."],
    state: { key: "A", a: 0, b: 250, w: 0.01 },
    controls: [
      { k: "key", type: "seg", label: ["Response", "Response"], opts: [["A", "R<sub>A</sub>"], ["B", "R<sub>B</sub>"], ["E", "R<sub>E</sub>"]] },
      { k: "a", type: "range", label: ["Load starts at a", "Load bermula pada a"], min: 0, max: 1130, step: 10, unit: "mm" },
      { k: "b", type: "range", label: ["Load ends at b", "Load berakhir pada b"], min: 0, max: 1130, step: 10, unit: "mm" },
      { k: "w", type: "range", label: ["Intensity w", "Keamatan w"], min: 0.005, max: 0.03, step: 0.005, unit: "kg/mm", d: 3 },
      { type: "jump", label: ["Worked example 2", "Worked example 2"], opts: [[["AB only", "AB sahaja"], function (s) { s.key = "A"; s.a = 0; s.b = 250; s.w = 0.01; }], [["BC and CD", "BC dan CD"], function (s) { s.key = "A"; s.a = 250; s.b = 690; s.w = 0.01; }], [["Whole model", "Seluruh model"], function (s) { s.key = "A"; s.a = 0; s.b = 1130; s.w = 0.01; }]] }
    ],
    calc: function (s) { var lo = Math.min(s.a, s.b), hi = Math.max(s.a, s.b), r = areas(IL[s.key], lo, hi); r.lo = lo; r.hi = hi; r.R = s.w * r.net; return r; },
    out: function (s, r) {
      return [
        { sym: ["Area from a to b", "Area dari a hingga b"], v: sg(r.net, 1), unit: "mm", sub: ["positive " + pm(r.pos, 1) + " · negative " + sg(r.neg, 1), "positif " + pm(r.pos, 1) + " · negatif " + sg(r.neg, 1)] },
        { sym: "R<sub>" + s.key + "</sub> = w × area", v: sg(r.R, 2), unit: "kgf", tone: r.R < -5e-3 ? "bad" : r.R > 5e-3 ? "good" : "", sub: [fx(s.w * (r.hi - r.lo), 2) + " kg on the model", fx(s.w * (r.hi - r.lo), 2) + " kg pada model"] }
      ];
    },
    height: function (W) { return 178; },
    draw: function (g, s, r, W, H) {
      var x0 = 16, x1 = W - 16, X = function (x) { return x0 + (x1 - x0) * x / xF; }, yb = 46, y0 = 122, K = 24, Y = function (v) { return y0 - K * v; }, f = IL[s.key], i, p, q, all = pieces(f, 0, xF), n;
      if (r.hi > r.lo) { g.rect(X(r.lo), yb - 16, X(r.hi) - X(r.lo), 10, "block"); n = Math.max(2, Math.round((X(r.hi) - X(r.lo)) / 22)); for (i = 0; i <= n; i++) { p = X(r.lo) + (X(r.hi) - X(r.lo)) * i / n; g.line(p, yb - 6, p, yb - 1, "acc"); } g.text((X(r.lo) + X(r.hi)) / 2, yb - 21, "w", "ac sm", "m"); }
      bridge(g, X, yb);
      g.line(x0, y0, x1, y0, "mut");
      for (i = 1; i < r.pts.length; i++) { p = r.pts[i - 1]; q = r.pts[i]; if (Math.abs(p[1]) + Math.abs(q[1]) > 1e-9) g.path("M" + X(p[0]).toFixed(1) + "," + y0 + "L" + X(p[0]).toFixed(1) + "," + Y(p[1]).toFixed(1) + "L" + X(q[0]).toFixed(1) + "," + Y(q[1]).toFixed(1) + "L" + X(q[0]).toFixed(1) + "," + y0 + "Z", p[1] + q[1] > 0 ? "zgood" : "zbad"); }
      g.poly(all.map(function (q) { return [X(q[0]), Y(q[1])]; }), "acc");
      g.text(x0, Y(1) - 16 < yb + 18 ? y0 + 30 : Y(1) - 4, "η" + s.key, "ac sm");
      g.text(W / 2, H - 5, g.L(["shaded: the area that counts · green positive · red negative", "berlorek: area yang dikira · hijau positif · merah negatif"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["A distributed load is a row of small loads w dx, each multiplied by the ordinate under it, so R = w × (area under the influence line over the loaded length). Positive and negative parts cancel: for the largest R load only the lengths where the line is positive, for the most negative R only where it is negative. For R_A: +125 mm over AB, −72.2 mm over BC, −95.0 mm over CD, nothing over DEF.",
              "Distributed load ialah satu barisan load kecil w dx, setiap satunya didarab dengan ordinate di bawahnya, jadi R = w × (area di bawah influence line sepanjang bahagian yang dibebankan). Bahagian positif dan negatif saling membatalkan: untuk R terbesar, bebankan hanya bahagian yang garisnya positif; untuk R paling negatif, hanya bahagian yang garisnya negatif. Bagi R_A: +125 mm pada AB, −72.2 mm pada BC, −95.0 mm pada CD, tiada apa-apa pada DEF."];
    }
  });

  /* ------------------------------------------------------------------ §6: from a reading to an ordinate */
  RZMini.add("s2-reduce", {
    title: ["From a gauge reading to an ordinate", "Dari bacaan gauge kepada ordinate"],
    lead: ["Test 1: the 2.5 kg mass stands at a halt and a gauge is read in divisions. Choose the gauge and the halt, and change the reading.",
           "Test 1: jisim 2.5 kg berada di satu halt dan gauge dibaca dalam division. Pilih gauge dan halt, kemudian ubah bacaan."],
    state: { key: "A", h: 2, div: 11 },
    controls: [
      { k: "key", type: "seg", label: ["Gauge", "Gauge"], opts: [["A", "A"], ["B", "B"], ["E", "E"]] },
      { k: "h", type: "range", label: ["Halt, counted from A (0) to F (16)", "Halt, dikira dari A (0) hingga F (16)"], min: 0, max: 16, step: 1 },
      { k: "div", type: "range", label: ["Reading", "Bacaan"], min: -40, max: 90, step: 1, unit: "div" }
    ],
    calc: function (s) { var hp = HALTS[Math.max(0, Math.min(16, Math.round(s.h)))], th = IL[s.key](hp[1]), te = s.div * 0.05 / 2.5; return { name: hp[0], x: hp[1], th: th, te: te, d: te - th, pct: Math.abs(th) < 1e-9 ? null : 100 * (te - th) / th }; },
    out: function (s, r) {
      return [
        { sym: "η<sub>test</sub>", v: sg(r.te, 2), sub: [s.div + " × 0.05 / 2.5", s.div + " × 0.05 / 2.5"] },
        { sym: ["η<sub>theory</sub> · halt " + r.name, "η<sub>theory</sub> · halt " + r.name], v: sg(r.th, 3), sub: ["x = " + r.x + " mm · " + sg(r.th / 0.02, 1) + " divisions", "x = " + r.x + " mm · " + sg(r.th / 0.02, 1) + " division"] },
        { sym: ["Difference", "Perbezaan"], v: pm(r.d, 3), tone: Math.abs(r.d) <= 0.0301 ? "good" : "bad", sub: ["report this one", "laporkan yang ini"] },
        { sym: ["As a percentage", "Sebagai peratusan"], v: r.pct === null ? ["undefined", "tidak tertakrif"] : pm(r.pct, 1) + " %", tone: r.pct === null || Math.abs(r.th) < 0.25 ? "bad" : "", sub: r.pct === null ? ["the theory is zero here", "teori adalah sifar di sini"] : Math.abs(r.th) < 0.25 ? ["small ordinate: misleading", "ordinate kecil: mengelirukan"] : ["of η<sub>theory</sub>", "daripada η<sub>theory</sub>"] }
      ];
    },
    height: function (W) { return 170; },
    draw: function (g, s, r, W, H) {
      var x0 = 16, x1 = W - 16, X = function (x) { return x0 + (x1 - x0) * x / xF; }, yb = 30, y0 = 112, K = 24, Y = function (v) { return y0 - K * Math.max(-1.3, Math.min(2.3, v)); }, f = IL[s.key], i;
      bridge(g, X, yb); arrow(g, X(r.x), yb - 26, X(r.x), yb - 3); g.line(x0, y0, x1, y0, "mut");
      for (i = 0; i < 17; i++) g.line(X(HALTS[i][1]), y0 - 2, X(HALTS[i][1]), y0 + 2, "mut");
      g.poly(pieces(f, 0, xF).map(function (q) { return [X(q[0]), Y(q[1])]; }), "acc");
      g.line(X(r.x), Y(r.th), X(r.x), Y(r.te), Math.abs(r.d) <= 0.0301 ? "goodl" : "badl");
      g.circle(X(r.x), Y(r.th), 4, "ring"); g.circle(X(r.x), Y(r.te), 4.5, "dotgold");
      g.text(x0, y0 - K - 4, "η" + s.key, "ac sm");
      g.text(W / 2, H - 5, g.L(["line and ring: theory · gold dot: this reading", "garis dan gelang: teori · titik emas: bacaan ini"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["One division is 0.05 kgf, so under the 2.5 kg mass one division is 0.05/2.5 = 0.02 per unit load, at every halt. The same slip of one division is 2 % of the ordinate at A, 10 % at halt 2, and has no percentage at all where the theory is zero. That is why the difference η_test − η_theory is reported at every halt, and the agreement is judged by it and by the shape of the line.",
              "Satu division ialah 0.05 kgf, jadi di bawah jisim 2.5 kg, satu division ialah 0.05/2.5 = 0.02 bagi setiap unit load, pada setiap halt. Tersasar satu division yang sama ialah 2 % daripada ordinate di A, 10 % di halt 2, dan tiada peratusan langsung di tempat teorinya sifar. Sebab itulah perbezaan η_test − η_theory dilaporkan pada setiap halt, dan persetujuan dinilai melaluinya serta melalui bentuk garis."];
    }
  });

  /* ------------------------------------------------------------------ §7: how large the uncertainty is */
  RZMini.add("s2-error", {
    title: ["How large is ±0.03?", "Berapa besarkah ±0.03?"],
    lead: ["The first two rows of the table, for η<sub>A</sub>: the mass placed a little off the halt, and the gauge read to a division. Change them, and the ordinate they are compared with.",
           "Dua baris pertama jadual, bagi η<sub>A</sub>: jisim diletakkan sedikit tersasar dari halt, dan gauge dibaca hingga satu division. Ubah kedua-duanya, dan ordinate yang dibandingkan."],
    state: { dx: 5, n: 1, on: "ABC", eta: 0.2 },
    controls: [
      { k: "dx", type: "range", label: ["Mass off the halt by", "Jisim tersasar dari halt sebanyak"], min: 0, max: 10, step: 1, unit: "mm" },
      { k: "n", type: "range", label: ["Gauge read to", "Gauge dibaca hingga"], min: 0, max: 2, step: 0.5, unit: "div", d: 1 },
      { k: "on", type: "seg", label: ["Mass stands on", "Jisim berada pada"], opts: [["ABC", "ABC"], ["CD", "CD"]] },
      { k: "eta", type: "range", label: ["Ordinate it is compared with", "Ordinate yang dibandingkan"], min: 0.1, max: 1, step: 0.1, d: 1 }
    ],
    calc: function (s) { var slope = (s.on === "ABC" ? 1 : 0.76) / L, e1 = slope * s.dx, e2 = s.n * 0.05 / 2.5, c = Math.sqrt(e1 * e1 + e2 * e2), c2 = Math.round(c * 100) / 100; return { e1: e1, e2: e2, c: c, c2: c2, pct: 100 * c2 / s.eta }; },
    out: function (s, r) {
      return [
        { sym: ["Placement: slope × Δx", "Penempatan: kecerunan × Δx"], v: "±" + fx(r.e1, 3), sub: (s.on === "ABC" ? "1" : "0.76") + "/250 × " + s.dx },
        { sym: ["Gauge: n × 0.05/2.5", "Gauge: n × 0.05/2.5"], v: "±" + fx(r.e2, 3), sub: fx(s.n, 1) + " × 0.02" },
        { sym: ["Combined in quadrature", "Digabung secara quadrature"], v: "±" + fx(r.c2, 2), sub: "√(" + fx(r.e1, 3) + "² + " + fx(r.e2, 3) + "²) = " + fx(r.c, 3) },
        { sym: ["As % of the ordinate", "Sebagai % daripada ordinate"], v: fx(r.pct, 0) + " %", tone: r.pct > 10 ? "bad" : "good", sub: "±" + fx(r.c2, 2) + " / " + fx(s.eta, 2) }
      ];
    },
    height: function (W) { return 128; },
    draw: function (g, s, r, W, H) {
      var x0 = 26, x1 = W - 26, X = function (v) { return x0 + (x1 - x0) * v / 1.1; }, y = 62, i;
      g.line(X(0), y, X(1.1), y, "ink");
      for (i = 0; i <= 10; i += 2) { g.line(X(i / 10), y - 4, X(i / 10), y + 4, "mut"); g.text(X(i / 10), y + 20, fx(i / 10, 1), "mu sm", "m"); }
      g.rect(X(Math.max(0, s.eta - r.c2)), y - 14, X(s.eta + r.c2) - X(Math.max(0, s.eta - r.c2)), 28, r.pct > 10 ? "zbad" : "zgood");
      g.line(X(s.eta), y - 20, X(s.eta), y + 20, "acc"); g.circle(X(s.eta), y, 4.5, "dotgold");
      g.text(X(s.eta), y - 26, "η = " + fx(s.eta, 1) + " ± " + fx(r.c2, 2), "ac sm", s.eta > 0.8 ? "e" : s.eta < 0.3 ? "s" : "m");
      g.text(W / 2, H - 5, g.L(["the band has the same width at every halt", "jalur ini sama lebar pada setiap halt"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The two errors do not depend on the ordinate: a mass 5 mm off moves η_A by slope × Δx (±0.020 on ABC, ±0.015 on CD), and one division is ±0.020. In quadrature they give about ±0.03 per unit load, the same at every halt. Against an ordinate of 1.0 at A that is 3 %; against 0.2 at halt 2 it is 15 %. The band above keeps its width while the ordinate moves: this is the quantitative reason for comparing by absolute difference.",
              "Dua error ini tidak bergantung pada ordinate: jisim yang tersasar 5 mm menggerakkan η_A sebanyak kecerunan × Δx (±0.020 pada ABC, ±0.015 pada CD), dan satu division ialah ±0.020. Secara quadrature, kedua-duanya memberi kira-kira ±0.03 bagi setiap unit load, sama pada setiap halt. Berbanding ordinate 1.0 di A, itu 3 %; berbanding 0.2 di halt 2, itu 15 %. Jalur di atas mengekalkan lebarnya semasa ordinate bergerak: inilah sebab kuantitatif untuk membandingkan melalui perbezaan mutlak."];
    }
  });
})();
