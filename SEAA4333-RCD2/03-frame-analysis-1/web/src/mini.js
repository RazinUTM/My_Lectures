/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 3 (Frame Analysis I: load arrangements, loads from slabs, the continuous beam and
   the one-free-joint sub-frame), in §2 to §6 of the notes (§1 names the frames and sub-frames: no variable to move):
     u3-arr   §2  the frame and the spans at w_max -> the support and span moments, against the other arrangements   (Eq. (3.1))
     u3-beta  §3  the bay, the span and the two panel widths -> beta, G_k, Q_k, w_max and w_min                       (Eqs (3.2), (3.3))
     u3-md    §4  the case and the number of cycles -> M_B and M_C against their converged values                     (Eqs (3.4), (3.5))
     u3-span  §5  w, L and the two end moments of a span -> V_L, V_R, x_0 and the span moment                         (Eq. (3.6))
     u3-col   §6  the joint, the column depth and the ground storey height -> dFEM, sum K and the column moments      (Eq. (3.7))
   The framework is ../../shared/mini.js. Starting values: the course notes' frame (Examples 1 and 4; case FA3 of the
   Frame Lab). md(), stat() and colSub() follow FRM.mdist, FRM.spanStat and FRM.colSub of labs/frame.html;
   web/functest_mini.cjs checks the numbers against the notes and against the Lab. Fixed and said on the page: in §2
   the two frames of the notes (spans 6, 6, 6 m and 6, 5, 8 m) with their loads; in §3 g_k = 5.00 and q_k = 4.50
   kN/m2, a 150 mm slab and a 250 x 600 beam; in §4 and §6 the notes' frame and its loads; in §6 columns 300 mm
   wide and an upper storey of 3.5 m. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, IB = 4.5, J = ["A", "B", "C", "D"];
  var FR = { n: { L: [6, 6, 6], Gk: [22.7125, 21.5625, 22.7125], Qk: [17.91, 16.875, 17.91] }, w: { L: [6, 5, 8], Gk: [22.7125, 19.0625, 25.2625], Qk: [17.91, 14.625, 20.205] } };
  var PAT = { "13": [1, 0, 1], "12": [1, 1, 0], "23": [0, 1, 1], "2": [0, 1, 0], "all": [1, 1, 1] }, PK = ["13", "12", "23", "2", "all"];
  function wmax(f, i) { return 1.35 * f.Gk[i] + 1.5 * f.Qk[i]; }
  function wmin(f, i) { return 1.35 * f.Gk[i]; }
  function loadsOf(f, p) { return f.L.map(function (l, i) { return p[i] ? wmax(f, i) : wmin(f, i); }); }
  function patName(p) { return p.map(function (b, i) { return b ? J[i] + J[i + 1] : null; }).filter(Boolean).join(" + "); }
  /* moment distribution of a continuous beam on knife-edge supports: 3/4 K end spans, the end pins released once.
     ncyc > 0: that many balancing rows; 0: to convergence. End moments clockwise positive; hist[c - 1] holds the sums after row c. */
  function md(L, w, ncyc) {
    var n = L.length, ne = 2 * n, kb = L.map(function (l, i) { return (i === 0 || i === n - 1 ? 0.75 : 1) * 10 * IB / l; }), df = [], sum = [], hist = [], j, i, e, b, co, cyc = 1, maxC = ncyc > 0 ? ncyc : 60, m;
    for (e = 0; e < ne; e++) df.push(0);
    for (j = 0; j <= n; j++) { var kl = j > 0 ? kb[j - 1] : 0, kr = j < n ? kb[j] : 0; if (j > 0) df[2 * j - 1] = kl / (kl + kr); if (j < n) df[2 * j] = kr / (kl + kr); }
    for (i = 0; i < n; i++) { sum.push(-w[i] * L[i] * L[i] / 12); sum.push(w[i] * L[i] * L[i] / 12); }
    function balance(from, first) { var o = [], u, q; for (q = 0; q < ne; q++) o.push(0); for (q = 0; q <= n; q++) { if ((q === 0 || q === n) && !first) continue; u = (q > 0 ? from[2 * q - 1] : 0) + (q < n ? from[2 * q] : 0); if (q > 0) o[2 * q - 1] = -u * df[2 * q - 1]; if (q < n) o[2 * q] = -u * df[2 * q]; } return o; }
    function carry(bal) { var o = [], q; for (q = 0; q < ne; q++) o.push(0); for (q = 0; q < n; q++) { if (q !== 0) o[2 * q] = bal[2 * q + 1] / 2; if (q + 1 !== n) o[2 * q + 1] = bal[2 * q] / 2; } return o; }
    function add(v) { for (var q = 0; q < ne; q++) sum[q] += v[q]; }
    function snap() { var o = []; for (var q = 1; q < n; q++) o.push(sum[2 * q - 1]); hist.push(o); }
    b = balance(sum.slice(), true); add(b); snap();
    while (cyc < maxC) {
      co = carry(b); m = Math.max.apply(null, co.map(Math.abs)); if (ncyc <= 0 && m < 1e-4) break;
      add(co); b = balance(co, false); add(b); cyc++; snap();
    }
    return { df: df, kb: kb, hog: hist[hist.length - 1], hist: hist, cycles: cyc };
  }
  /* statics of a span with hogging end moments M_L, M_R: Eq. (3.6); the bending moment is sagging-positive */
  function stat(w, L, ML, MR) { var VL = w * L / 2 + (ML - MR) / L, x0 = VL / w, xm = Math.min(L, Math.max(0, x0)); return { w: w, L: L, ML: ML, MR: MR, VL: VL, VR: w * L - VL, x0: x0, xm: xm, Ms: -ML + VL * xm - w * xm * xm / 2 }; }
  function Mx(t, x) { return -t.ML + t.VL * x - t.w * x * x / 2; }
  function beam(f, p) { var w = loadsOf(f, p), r = md(f.L, w, 0), h = [0].concat(r.hog, [0]); return { w: w, hog: h, sp: f.L.map(function (l, i) { return stat(w[i], l, h[i], h[i + 1]); }) }; }
  function tri(g, x, y) { g.poly([[x, y], [x - 6, y + 10], [x + 6, y + 10], [x, y]], "ink"); }
  function bmd(g, sp, xs, axis, ks, cls) { var pts = [], i, q, x, N = 16; for (i = 0; i < sp.length; i++) for (q = 0; q <= N; q++) { x = sp[i].L * q / N; pts.push([xs[i] + (xs[i + 1] - xs[i]) * q / N, axis + Mx(sp[i], x) * ks]); } g.poly(pts, cls); }

  /* ------------------------------------------------------------------ §2: load arrangements */
  var ALL = {};
  function allOf(k) { if (!ALL[k]) { ALL[k] = {}; PK.forEach(function (p) { ALL[k][p] = beam(FR[k], PAT[p]); }); } return ALL[k]; }
  var EFF = [
    { en: "the largest sagging in AB", ms: "sagging terbesar dalam AB", f: function (r) { return r.sp[0].Ms; }, s: 1 },
    { en: "the largest hogging at B", ms: "hogging terbesar di B", f: function (r) { return r.hog[1]; }, s: 1 },
    { en: "the largest sagging in BC", ms: "sagging terbesar dalam BC", f: function (r) { return r.sp[1].Ms; }, s: 1 },
    { en: "the least moment in BC", ms: "moment terkecil dalam BC", f: function (r) { return r.sp[1].Ms; }, s: -1 },
    { en: "the largest hogging at C", ms: "hogging terbesar di C", f: function (r) { return r.hog[2]; }, s: 1 },
    { en: "the largest sagging in CD", ms: "sagging terbesar dalam CD", f: function (r) { return r.sp[2].Ms; }, s: 1 }
  ];
  function best(A, e) { var v = -Infinity, k = []; PK.forEach(function (p) { var x = e.s * e.f(A[p]); if (x > v + 1e-6) { v = x; k = [p]; } else if (Math.abs(x - v) <= 1e-6) k.push(p); }); return { v: e.s * v, k: k }; }
  RZMini.add("u3-arr", {
    title: ["Which spans carry the variable load", "Span manakah yang memikul variable load"],
    lead: ["The beam of the course notes (spans 6, 6, 6 m) or of the course workbook (6, 5, 8 m). Choose the spans at w<sub>max</sub>; the others carry w<sub>min</sub>. The grey curves are the other four arrangements.",
           "Beam nota kursus (span 6, 6, 6 m) atau workbook kursus (6, 5, 8 m). Pilih span pada w<sub>max</sub>; yang lain memikul w<sub>min</sub>. Lengkung kelabu ialah empat arrangement yang lain."],
    state: { fr: "n", pat: "12" },
    controls: [
      { k: "pat", type: "seg", label: ["Spans at w<sub>max</sub>", "Span pada w<sub>max</sub>"], opts: [["13", "AB + CD"], ["12", "AB + BC"], ["23", "BC + CD"], ["2", "BC"], ["all", ["All", "Semua"]]] },
      { k: "fr", type: "seg", label: ["Spans", "Span"], opts: [["n", "6, 6, 6 m"], ["w", "6, 5, 8 m"]] }
    ],
    calc: function (s) { var A = allOf(s.fr), r = A[s.pat], gov = EFF.filter(function (e) { return best(A, e).k.indexOf(s.pat) >= 0; }); return { A: A, r: r, gov: gov, bB: best(A, EFF[1]), bC: best(A, EFF[4]) }; },
    out: function (s, r) {
      var q = r.r, hogs = q.sp[1].Ms < 0;
      function sub(b) { return b.k.indexOf(s.pat) >= 0 ? ["the largest of the five", "terbesar antara lima"] : ["largest: " + fx(b.v, 1) + " with " + patName(PAT[b.k[0]]), "terbesar: " + fx(b.v, 1) + " dengan " + patName(PAT[b.k[0]])]; }
      return [
        { sym: "M<sub>B</sub>", v: q.hog[1], d: 1, unit: "kN m", sub: sub(r.bB) },
        { sym: "M<sub>C</sub>", v: q.hog[2], d: 1, unit: "kN m", sub: sub(r.bC) },
        { sym: ["Span BC", "Span BC"], v: q.sp[1].Ms, d: 1, unit: "kN m", tone: hogs ? "bad" : "", sub: hogs ? ["hogging along the whole span", "hogging di sepanjang span"] : ["sagging", "sagging"] },
        { sym: ["Span AB · CD", "Span AB · CD"], v: fx(q.sp[0].Ms, 1) + " · " + fx(q.sp[2].Ms, 1), unit: "kN m", sub: ["sagging", "sagging"] }
      ];
    },
    height: function (W) { return 206; },
    draw: function (g, s, r, W, H) {
      var f = FR[s.fr], tot = f.L[0] + f.L[1] + f.L[2], x0 = 26, k = (W - 52) / tot, xs = [x0], i, yb = 46, axis = 142, m = 0, ks, q = r.r, p = PAT[s.pat];
      f.L.forEach(function (l) { xs.push(xs[xs.length - 1] + l * k); });
      PK.forEach(function (pk) { var a = r.A[pk]; m = Math.max(m, a.hog[1], a.hog[2], a.sp[0].Ms, a.sp[1].Ms, a.sp[2].Ms); }); ks = 44 / m;
      for (i = 0; i < 3; i++) { g.rect(xs[i], yb - q.w[i] * 0.42, xs[i + 1] - xs[i], q.w[i] * 0.42, p[i] ? "block" : "conc"); g.text((xs[i] + xs[i + 1]) / 2, yb - q.w[i] * 0.42 - 5, fx(q.w[i], 2), p[i] ? "num" : "mu sm", "m"); }
      g.line(xs[0], yb, xs[3], yb, "ink thick"); for (i = 0; i < 4; i++) { tri(g, xs[i], yb); g.text(xs[i], yb + 24, J[i], "num", "m"); }
      g.line(xs[0], axis, xs[3], axis, "mut");
      PK.forEach(function (pk) { if (pk !== s.pat) bmd(g, r.A[pk].sp, xs, axis, ks, "mut thin"); });
      bmd(g, q.sp, xs, axis, ks, "acc");
      g.text(xs[1], axis - q.hog[1] * ks - 6, fx(q.hog[1], 1), "ac", "m"); g.text(xs[2], axis - q.hog[2] * ks - 6, fx(q.hog[2], 1), "ac", "m");
      for (i = 0; i < 3; i++) g.text(xs[i] + q.sp[i].xm * k, axis + Math.max(q.sp[i].Ms, 0) * ks + 15, fx(q.sp[i].Ms, 1), "num", "m");
    },
    note: function (s, r) {
      var en = r.gov.map(function (e) { return e.en; }), ms = r.gov.map(function (e) { return e.ms; }), nm = patName(PAT[s.pat]), allB = r.A.all.hog[1];
      function join(a, and) { return a.length > 1 ? a.slice(0, -1).join(", ") + " " + and + " " + a[a.length - 1] : a[0]; }
      if (s.pat === "all") return en.length
        ? ["All spans at w<sub>max</sub> gives " + join(en, "and") + " here, and M<sub>B</sub> = " + fx(allB, 1) + " kN m against " + fx(r.bB.v, 1) + " with " + patName(PAT[r.bB.k[0]]) + ".", "Semua span pada w<sub>max</sub> memberi " + join(ms, "dan") + " di sini, dan M<sub>B</sub> = " + fx(allB, 1) + " kN m berbanding " + fx(r.bB.v, 1) + " dengan " + patName(PAT[r.bB.k[0]]) + "."]
        : ["All spans at w<sub>max</sub> is not the worst case for any section: M<sub>B</sub> = " + fx(allB, 1) + " kN m against " + fx(r.bB.v, 1) + " with " + patName(PAT[r.bB.k[0]]) + ", " + fx(100 * (1 - allB / r.bB.v), 0) + " % less. Load Set 2 keeps this case and drops the adjacent-span cases.",
           "Semua span pada w<sub>max</sub> bukan kes paling teruk bagi mana-mana section: M<sub>B</sub> = " + fx(allB, 1) + " kN m berbanding " + fx(r.bB.v, 1) + " dengan " + patName(PAT[r.bB.k[0]]) + ", " + fx(100 * (1 - allB / r.bB.v), 0) + " % kurang. Load Set 2 mengekalkan kes ini dan menggugurkan kes adjacent span."];
      return [nm + " at w<sub>max</sub> gives " + join(en, "and") + (r.r.sp[1].Ms < 0 ? ". The light span BC between two heavy spans hogs along its whole length, so it needs top bars right across." : ". A load on one span bends that span down and lifts its neighbours, which is why the governing spans alternate."),
              nm + " pada w<sub>max</sub> memberi " + join(ms, "dan") + (r.r.sp[1].Ms < 0 ? ". Span BC yang ringan di antara dua span berat mengalami hogging di sepanjang panjangnya, jadi ia memerlukan bar atas di sepanjang span." : ". Load pada satu span melenturkan span itu ke bawah dan mengangkat span di sebelahnya, sebab itulah span yang menentukan berselang-seli.")];
    }
  });

  /* ------------------------------------------------------------------ §3: loads on the beam from two-way slabs (RDF Table 3.15) */
  var RAT = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.75, 2.0], BVX = { 1: [0.33, 0.36, 0.39, 0.41, 0.43, 0.45, 0.48, 0.50], 2: [0.36, 0.39, 0.42, 0.44, 0.45, 0.47, 0.50, 0.52] }, BVY = { 1: 0.33, 2: 0.36 }, GK = 5.0, QK = 4.5, GB = 0.25 * (0.60 - 0.15) * 25;
  function betaOf(cs, L, wd) {
    var lx = Math.min(L, wd), rt = Math.max(L, wd) / lx, t = BVX[cs], i;
    if (wd > L + 1e-9) return { b: BVY[cs], lx: lx, rt: rt, side: "short" };
    if (rt >= 2) return { b: t[7], lx: lx, rt: rt, side: "long", over: rt > 2 + 1e-9 };
    for (i = 0; i < 7; i++) if (rt <= RAT[i + 1] + 1e-12) break;
    return { b: t[i] + (t[i + 1] - t[i]) * (rt - RAT[i]) / (RAT[i + 1] - RAT[i]), lx: lx, rt: rt, side: "long" };
  }
  RZMini.add("u3-beta", {
    title: ["From two panels to the load on the beam", "Daripada dua panel kepada load pada beam"],
    lead: ["Span AB of the course notes’ frame: an end bay, with panels 4 m and 5 m wide (g<sub>k</sub> = 5.00, q<sub>k</sub> = 4.50 kN/m², beam 250 × 600 under a 150 mm slab). Change the bay, the span and the panels.",
           "Span AB frame nota kursus: bay hujung, dengan panel selebar 4 m dan 5 m (g<sub>k</sub> = 5.00, q<sub>k</sub> = 4.50 kN/m², beam 250 × 600 di bawah slab 150 mm). Ubah bay, span dan panel."],
    state: { cs: 2, L: 6, a: 4, b: 5 },
    controls: [
      { k: "cs", type: "seg", label: ["Bay", "Bay"], opts: [[2, ["End bay (case 2)", "Bay hujung (kes 2)"]], [1, ["Interior (case 1)", "Dalaman (kes 1)"]]] },
      { k: "L", type: "range", label: ["Span of the beam", "Span beam"], min: 5, max: 8, step: 0.5, unit: "m", d: 1 },
      { k: "a", type: "range", label: ["Panel a, width", "Panel a, lebar"], min: 4, max: 6, step: 0.5, unit: "m", d: 1 },
      { k: "b", type: "range", label: ["Panel b, width", "Panel b, lebar"], min: 4, max: 6, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var A = betaOf(s.cs, s.L, s.a), B = betaOf(s.cs, s.L, s.b), ga = A.b * GK * A.lx, gb = B.b * GK * B.lx, qa = A.b * QK * A.lx, qb = B.b * QK * B.lx, Gk = ga + gb + GB, Qk = qa + qb;
      return { A: A, B: B, ga: ga, gb: gb, qa: qa, qb: qb, Gk: Gk, Qk: Qk, wmax: 1.35 * Gk + 1.5 * Qk, wmin: 1.35 * Gk };
    },
    out: function (s, r) {
      return [
        { sym: "G<sub>k</sub>", v: r.Gk, d: 2, unit: "kN/m", sub: fx(r.ga, 2) + " + " + fx(r.gb, 2) + " + " + fx(GB, 2) },
        { sym: "Q<sub>k</sub>", v: r.Qk, d: 2, unit: "kN/m", sub: fx(r.qa, 2) + " + " + fx(r.qb, 2) },
        { sym: "w<sub>max</sub>", v: r.wmax, d: 2, unit: "kN/m", sub: "1.35G<sub>k</sub> + 1.5Q<sub>k</sub>" },
        { sym: "w<sub>min</sub>", v: r.wmin, d: 2, unit: "kN/m", sub: "1.35G<sub>k</sub>" }
      ];
    },
    height: function (W) { return 232; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 40) / 8, (H - 24) / (s.a + s.b)), x0 = (W - s.L * k) / 2, x1 = x0 + s.L * k, ya = (H - (s.a + s.b) * k) / 2, ym = ya + s.a * k, yb = ym + s.b * k;
      function lab(P, wd, y) { g.text((x0 + x1) / 2, y - 3, fx(wd, 1) + " × " + fx(s.L, 1) + " m", "mu sm", "m"); g.text((x0 + x1) / 2, y + 13, "β = " + fx(P.b, 2) + (P.side === "short" ? " (βvy)" : ""), "ac", "m"); }
      g.rect(x0, ya, s.L * k, s.a * k, "conc"); g.rect(x0, ym, s.L * k, s.b * k, "conc");
      g.line(x0, ym, x1, ym, "acc"); g.rect(x0 - 4, ym - 4, 8, 8, "bar"); g.rect(x1 - 4, ym - 4, 8, 8, "bar");
      lab(r.A, s.a, (ya + ym) / 2); lab(r.B, s.b, (ym + yb) / 2);
      g.text(x0 + 4, ya + 13, "a", "num"); g.text(x0 + 4, yb - 6, "b", "num");
    },
    note: function (s, r) {
      function one(P, wd, nm) {
        return P.side === "short"
          ? ["Panel " + nm + " is wider than the span, so the beam is on its short side: β<sub>vy</sub> = " + fx(P.b, 2) + " for any ratio, with l<sub>x</sub> = " + fx(P.lx, 1) + " m.", "Panel " + nm + " lebih lebar daripada span, jadi beam berada pada sisi pendeknya: β<sub>vy</sub> = " + fx(P.b, 2) + " bagi sebarang nisbah, dengan l<sub>x</sub> = " + fx(P.lx, 1) + " m."]
          : ["Panel " + nm + ": l<sub>y</sub>/l<sub>x</sub> = " + fx(s.L, 1) + "/" + fx(wd, 1) + " = " + fx(P.rt, 2) + ", so β<sub>vx</sub> = " + fx(P.b, 2) + (P.over ? " (the table ends at 2.0)" : "") + " and the beam takes " + fx(P.b, 2) + " × n × " + fx(P.lx, 1) + " per metre.", "Panel " + nm + ": l<sub>y</sub>/l<sub>x</sub> = " + fx(s.L, 1) + "/" + fx(wd, 1) + " = " + fx(P.rt, 2) + ", jadi β<sub>vx</sub> = " + fx(P.b, 2) + (P.over ? " (jadual berakhir pada 2.0)" : "") + " dan beam mengambil " + fx(P.b, 2) + " × n × " + fx(P.lx, 1) + " per meter."];
      }
      var A = one(r.A, s.a, "a"), B = one(r.B, s.b, "b");
      return [A[0] + " " + B[0] + " A longer span raises the ratio and β: read the table again for every span.", A[1] + " " + B[1] + " Span yang lebih panjang menaikkan nisbah dan β: baca jadual semula bagi setiap span."];
    }
  });

  /* ------------------------------------------------------------------ §4: moment distribution, cycle by cycle */
  var CASES = { "12": 1, "23": 2, "13": 3, "2": 4 };
  RZMini.add("u3-md", {
    title: ["How many cycles are enough", "Berapa cycle yang memadai"],
    lead: ["The beam of the course notes, case 1 (AB and BC at w<sub>max</sub>). Each dot is the sum of the table after one more balancing row; the dashed lines are the converged moments.",
           "Beam nota kursus, kes 1 (AB dan BC pada w<sub>max</sub>). Setiap titik ialah jumlah jadual selepas satu lagi baris imbangan; garisan putus-putus ialah moment yang telah converge."],
    state: { pat: "12", n: 5 },
    controls: [
      { k: "n", type: "range", label: ["Balancing rows (cycles)", "Baris imbangan (cycle)"], min: 1, max: 10, step: 1 },
      { k: "pat", type: "seg", label: ["Case of Load Set 1", "Kes Load Set 1"], opts: [["12", "1: AB + BC"], ["23", "2: BC + CD"], ["13", "3: AB + CD"], ["2", "4: BC"]] }
    ],
    calc: function (s) { var w = loadsOf(FR.n, PAT[s.pat]), ten = md(FR.n.L, w, 10), ex = md(FR.n.L, w, 0), h = ten.hist[s.n - 1]; return { hist: ten.hist, B: h[0], C: h[1], eB: ex.hog[0], eC: ex.hog[1], df: ten.df, err: Math.max(Math.abs(h[0] - ex.hog[0]), Math.abs(h[1] - ex.hog[1])), need: ex.cycles }; },
    out: function (s, r) {
      return [
        { sym: ["M<sub>B</sub>, " + s.n + " cycles", "M<sub>B</sub>, " + s.n + " cycle"], v: r.B, d: 2, unit: "kN m" },
        { sym: ["M<sub>C</sub>, " + s.n + " cycles", "M<sub>C</sub>, " + s.n + " cycle"], v: r.C, d: 2, unit: "kN m" },
        { sym: ["Difference", "Beza"], v: r.err, d: 2, unit: "kN m", tone: r.err <= 1 ? "good" : "bad", sub: fx(100 * r.err / Math.min(r.eB, r.eC), 1) + " %" },
        { sym: ["Converged M<sub>B</sub> · M<sub>C</sub>", "M<sub>B</sub> · M<sub>C</sub> converge"], v: fx(r.eB, 2) + " · " + fx(r.eC, 2), unit: "kN m", sub: "F<sub>BA</sub> = " + fx(r.df[1], 2) + ", F<sub>BC</sub> = " + fx(r.df[2], 2) }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 46, y0 = 16, y1 = H - 30, lo = Infinity, hi = -Infinity, i, pb = [], pc = [];
      r.hist.forEach(function (h) { lo = Math.min(lo, h[0], h[1]); hi = Math.max(hi, h[0], h[1]); });
      function X(c) { return x0 + (x1 - x0) * (c - 1) / 9; } function Y(v) { return y1 - (y1 - y0) * (v - lo) / (hi - lo || 1); }
      g.line(x0, y1, x1, y1, "mut"); for (i = 1; i <= 10; i++) g.text(X(i), y1 + 15, String(i), i === s.n ? "ac" : "mu sm", "m");
      g.text((x0 + x1) / 2, H - 2, g.L(["cycle", "cycle"]), "mu sm", "m");
      g.line(X(s.n), y0 - 6, X(s.n), y1, "gold"); g.line(x0, Y(r.eB), x1, Y(r.eB), "mut dash"); g.line(x0, Y(r.eC), x1, Y(r.eC), "mut dash");
      r.hist.forEach(function (h, c) { pb.push([X(c + 1), Y(h[0])]); pc.push([X(c + 1), Y(h[1])]); }); g.poly(pb, "acc"); g.poly(pc, "ink");
      r.hist.forEach(function (h, c) { g.circle(X(c + 1), Y(h[0]), c + 1 === s.n ? 5 : 3, c + 1 === s.n ? "dotgold" : "ring"); g.circle(X(c + 1), Y(h[1]), c + 1 === s.n ? 5 : 3, c + 1 === s.n ? "dotgold" : "ring"); });
      g.text(x1 + 6, Y(r.eB) + 4, "M_B", "ac"); g.text(x1 + 6, Y(r.eC) + 4, "M_C", "num");
      g.text(x0 - 5, Y(hi) + 4, fx(hi, 0), "mu sm", "e"); g.text(x0 - 5, Y(lo) + 4, fx(lo, 0), "mu sm", "e");
    },
    note: function (s, r) {
      return ["Case " + CASES[s.pat] + " after " + s.n + (s.n === 1 ? " cycle" : " cycles") + ": M<sub>B</sub> = " + fx(r.B, 2) + " and M<sub>C</sub> = " + fx(r.C, 2) + " kN m, within " + fx(r.err, 2) + " kN m of the converged " + fx(r.eB, 2) + " and " + fx(r.eC, 2) + ". " + (r.err <= 1 ? "That is close enough for design; the course notes and the workbook stop at five cycles." : "Stopping here leaves a real error: the carried moments are still large, so balance again."),
              "Kes " + CASES[s.pat] + " selepas " + s.n + " cycle: M<sub>B</sub> = " + fx(r.B, 2) + " dan M<sub>C</sub> = " + fx(r.C, 2) + " kN m, dalam lingkungan " + fx(r.err, 2) + " kN m daripada nilai converge " + fx(r.eB, 2) + " dan " + fx(r.eC, 2) + ". " + (r.err <= 1 ? "Ini cukup hampir untuk design; nota kursus dan workbook berhenti pada lima cycle." : "Berhenti di sini meninggalkan ralat yang nyata: moment yang dibawa masih besar, jadi imbangkan sekali lagi.")];
    }
  });

  /* ------------------------------------------------------------------ §5: one span, its shears and its span moment */
  var C1 = (function () { var w = loadsOf(FR.n, PAT["12"]), r = md(FR.n.L, w, 5); return { w: w, B: r.hog[0], C: r.hog[1] }; })();   /* case 1 after five cycles, unrounded */
  RZMini.add("u3-span", {
    title: ["One span: shears and the span moment", "Satu span: shear dan moment span"],
    lead: ["Case 1, span AB of the course notes: 57.53 kN/m on 6 m, with a hogging moment of 217.87 kN m at B and a pin at A. Change the load, the span and the two end moments.",
           "Kes 1, span AB nota kursus: 57.53 kN/m pada 6 m, dengan hogging moment 217.87 kN m di B dan pin di A. Ubah load, span dan dua moment hujung."],
    state: { w: C1.w[0], L: 6, ML: 0, MR: C1.B },
    controls: [
      { type: "jump", label: ["Case 1", "Kes 1"], opts: [
        [["Span AB", "Span AB"], function (s) { s.w = C1.w[0]; s.L = 6; s.ML = 0; s.MR = C1.B; }],
        [["Span BC", "Span BC"], function (s) { s.w = C1.w[1]; s.L = 6; s.ML = C1.B; s.MR = C1.C; }],
        [["Span CD", "Span CD"], function (s) { s.w = C1.w[2]; s.L = 6; s.ML = C1.C; s.MR = 0; }]] },
      { k: "ML", type: "range", label: ["Hogging at the left end M<sub>L</sub>", "Hogging di hujung kiri M<sub>L</sub>"], min: 0, max: 260, step: 5, unit: "kN m", d: 2 },
      { k: "MR", type: "range", label: ["Hogging at the right end M<sub>R</sub>", "Hogging di hujung kanan M<sub>R</sub>"], min: 0, max: 260, step: 5, unit: "kN m", d: 2 },
      { k: "w", type: "range", label: ["Load w", "Load w"], min: 20, max: 70, step: 0.5, unit: "kN/m", d: 2 },
      { k: "L", type: "range", label: ["Span L", "Span L"], min: 4, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var t = stat(s.w, s.L, s.ML, s.MR); t.free = s.w * s.L * s.L / 8; t.inside = t.x0 > 1e-9 && t.x0 < s.L - 1e-9; return t; },
    out: function (s, r) {
      return [
        { sym: "V<sub>L</sub>", v: r.VL, d: 2, unit: "kN", sub: "wL/2 " + (s.ML >= s.MR ? "+ " : "− ") + fx(Math.abs(s.ML - s.MR) / s.L, 2) },
        { sym: "V<sub>R</sub> = wL − V<sub>L</sub>", v: r.VR, d: 2, unit: "kN" },
        { sym: "x<sub>0</sub> = V<sub>L</sub>/w", v: r.inside ? r.x0 : "–", d: 2, unit: r.inside ? "m" : "", sub: r.inside ? ["zero shear, from the left end", "shear sifar, dari hujung kiri"] : ["no zero shear inside the span", "tiada shear sifar di dalam span"] },
        { sym: "M<sub>span</sub>", v: r.Ms, d: 2, unit: "kN m", tone: r.Ms < 0 ? "bad" : "", sub: r.Ms < 0 ? ["hogging along the whole span", "hogging di sepanjang span"] : ["sagging; free moment wL²/8 = " + fx(r.free, 2), "sagging; free moment wL²/8 = " + fx(r.free, 2)] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var x0 = 34, k = (W - 68) / 8, x1 = x0 + s.L * k, yb = 42, axis = 124, ks = 46 / Math.max(r.Ms, s.ML, s.MR, 60), pts = [], q, N = 24, xm = x0 + r.xm * k;
      g.rect(x0, yb - s.w * 0.36, s.L * k, s.w * 0.36, "block"); g.text((x0 + x1) / 2, yb - s.w * 0.36 - 4, fx(s.w, 2), "num", "m");
      g.line(x0, yb, x1, yb, "ink thick"); tri(g, x0, yb); tri(g, x1, yb);
      g.text(x0, yb + 23, fx(r.VL, 2), "ac", "m"); g.text(x1, yb + 23, fx(r.VR, 2), "ac", "m");
      g.line(x0, axis, x1, axis, "mut");
      pts.push([x0, axis]); for (q = 0; q <= N; q++) pts.push([x0 + s.L * k * q / N, axis + Mx(r, s.L * q / N) * ks]); pts.push([x1, axis]); g.poly(pts, "mdiag");
      if (s.ML > 0) g.text(x0 + 6, axis - s.ML * ks + 13, fx(s.ML, 2), "bad sm", "s"); if (s.MR > 0) g.text(x1 - 6, axis - s.MR * ks + 13, fx(s.MR, 2), "bad sm", "e");
      if (r.inside) { g.line(xm, axis, xm, axis + r.Ms * ks, "gold"); g.text(xm + 5, axis + r.Ms * ks + (r.Ms >= 0 ? -5 : 14), fx(r.Ms, 2), "num"); g.dim(x0, H - 8, xm, H - 8, "", "mut"); g.text((x0 + xm) / 2, H - 14, "x₀ = " + fx(r.x0, 2), "mu sm", "m"); }
    },
    note: function (s, r) {
      var d = (s.ML - s.MR) / s.L, side = d > 0 ? ["left", "kiri"] : ["right", "kanan"];
      return [(Math.abs(d) < 1e-9 ? "The two end moments are equal, so each support takes wL/2 = " + fx(s.w * s.L / 2, 2) + " kN." : "The larger hogging moment draws load to its own support: the " + side[0] + " reaction gains |M<sub>L</sub> − M<sub>R</sub>|/L = " + fx(Math.abs(d), 2) + " kN and the other loses it.") + (r.inside ? " The shear is zero " + fx(r.x0, 2) + " m from the left end, where the moment is " + fx(r.Ms, 2) + " kN m" + (r.Ms < 0 ? ": still hogging, so the span needs top bars along its whole length." : ", less than the free moment " + fx(r.free, 2) + " kN m.") : " The shear does not change sign inside the span."),
              (Math.abs(d) < 1e-9 ? "Dua moment hujung adalah sama, jadi setiap support mengambil wL/2 = " + fx(s.w * s.L / 2, 2) + " kN." : "Hogging moment yang lebih besar menarik load ke support-nya sendiri: reaction " + side[1] + " bertambah |M<sub>L</sub> − M<sub>R</sub>|/L = " + fx(Math.abs(d), 2) + " kN dan yang satu lagi berkurang sebanyak itu.") + (r.inside ? " Shear adalah sifar " + fx(r.x0, 2) + " m dari hujung kiri, dan di situ moment ialah " + fx(r.Ms, 2) + " kN m" + (r.Ms < 0 ? ": masih hogging, jadi span memerlukan bar atas di sepanjang panjangnya." : ", kurang daripada free moment " + fx(r.free, 2) + " kN m.") : " Shear tidak bertukar tanda di dalam span.")];
    }
  });

  /* ------------------------------------------------------------------ §6: the one-free-joint sub-frame */
  function colSub(s) {
    var f = FR.n, K = f.L.map(function (l) { return 10 * IB / l; }), Ic = 300 * Math.pow(s.hc, 3) / 12 / 1e9, Kcu = 10 * Ic / 3.5, Kcl = 10 * Ic / s.hl,
        fmx = f.L.map(function (l, i) { return wmax(f, i) * l * l / 12; }), fmn = f.L.map(function (l, i) { return wmin(f, i) * l * l / 12; }), j = s.joint === "A" ? 0 : 1, r = { Ic: Ic, Kcu: Kcu, Kcl: Kcl, j: j };
    if (j === 0) { r.dfem = fmx[0]; r.kbl = 0; r.kbr = K[0]; r.hi = fmx[0]; r.lo = 0; r.side = "R"; }
    else { var a = fmx[0] - fmn[1], b = fmx[1] - fmn[0]; r.dfem = Math.max(a, b); r.side = a >= b ? "L" : "R"; r.hi = a >= b ? fmx[0] : fmx[1]; r.lo = a >= b ? fmn[1] : fmn[0]; r.other = Math.min(a, b); r.kbl = K[0]; r.kbr = K[1]; }
    r.s = Kcu + Kcl + 0.5 * r.kbl + 0.5 * r.kbr; r.Mcu = r.dfem * Kcu / r.s; r.Mcl = r.dfem * Kcl / r.s;
    return r;
  }
  RZMini.add("u3-col", {
    title: ["A joint shares its unbalanced moment", "Satu joint membahagi moment yang tidak seimbang"],
    lead: ["The course notes’ frame at the first floor: 300 × 400 columns, 3.5 m above and 4.0 m below, beams with K = 7.5 taken at half. Choose the joint, and change the column and the ground storey.",
           "Frame nota kursus di tingkat satu: column 300 × 400, 3.5 m di atas dan 4.0 m di bawah, beam dengan K = 7.5 diambil separuh. Pilih joint, dan ubah column serta tingkat bawah."],
    state: { joint: "A", hc: 400, hl: 4 },
    controls: [
      { k: "joint", type: "seg", label: ["Joint", "Joint"], opts: [["A", ["A (end column)", "A (column hujung)"]], ["B", ["B (interior)", "B (dalaman)"]]] },
      { k: "hc", type: "range", label: ["Column depth h<sub>c</sub> (b = 300)", "Kedalaman column h<sub>c</sub> (b = 300)"], min: 300, max: 600, step: 25, unit: "mm" },
      { k: "hl", type: "range", label: ["Ground storey height", "Tinggi tingkat bawah"], min: 3, max: 5, step: 0.25, unit: "m", d: 2 }
    ],
    calc: colSub,
    out: function (s, r) {
      return [
        { sym: "ΔFEM", v: r.dfem, d: 2, unit: "kN m", sub: r.j === 0 ? ["one beam: w<sub>max</sub>L²/12", "satu beam: w<sub>max</sub>L²/12"] : fx(r.hi, 2) + " − " + fx(r.lo, 2) },
        { sym: "ΣK", v: r.s, d: 2, sub: fx(r.Kcu, 2) + " + " + fx(r.Kcl, 2) + (r.j === 0 ? " + " + fx(r.kbr / 2, 2) : " + " + fx(r.kbl / 2, 2) + " + " + fx(r.kbr / 2, 2)) },
        { sym: "M<sub>c,u</sub>", v: r.Mcu, d: 2, unit: "kN m", sub: [fx(100 * r.Kcu / r.s, 0) + " % of ΔFEM", fx(100 * r.Kcu / r.s, 0) + " % daripada ΔFEM"] },
        { sym: "M<sub>c,l</sub>", v: r.Mcl, d: 2, unit: "kN m", sub: [fx(100 * r.Kcl / r.s, 0) + " % of ΔFEM", fx(100 * r.Kcl / r.s, 0) + " % daripada ΔFEM"] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var xc = W / 2, yc = H / 2 + 4, bl = Math.min(W / 2 - 30, 150), cu = 62, cl = cu * s.hl / 3.5 * 0.9, cw = Math.max(6, s.hc / 40), end = r.j === 0;
      cl = Math.min(cl, H - yc - 16);
      g.rect(xc - cw / 2, yc - cu, cw, cu + cl, "conc");
      g.line(xc, yc, xc + bl, yc, "ink thick"); if (!end) g.line(xc - bl, yc, xc, yc, "ink thick");
      g.line(xc - 12, yc - cu, xc + 12, yc - cu, "ink thick"); g.line(xc - 12, yc + cl, xc + 12, yc + cl, "ink thick"); g.line(xc + bl, yc - 10, xc + bl, yc + 10, "ink thick"); if (!end) g.line(xc - bl, yc - 10, xc - bl, yc + 10, "ink thick");
      g.circle(xc, yc, 5, "dotgold");
      g.text(xc + cw / 2 + 8, yc - cu / 2 - 4, "K = " + fx(r.Kcu, 2), "mu sm"); g.text(xc + cw / 2 + 8, yc - cu / 2 + 11, fx(r.Mcu, 2), "ac");
      g.text(xc + cw / 2 + 8, yc + cl / 2 + 2, "K = " + fx(r.Kcl, 2), "mu sm"); g.text(xc + cw / 2 + 8, yc + cl / 2 + 17, fx(r.Mcl, 2), "ac");
      g.text(xc + bl, yc - 16, "½K = " + fx(r.kbr / 2, 2), "mu sm", "e"); if (!end) g.text(xc - bl, yc - 16, "½K = " + fx(r.kbl / 2, 2), "mu sm");
      g.text(end ? xc + bl : (r.side === "L" ? xc - bl : xc + bl), yc + 24, "w max", "num", end || r.side === "R" ? "e" : "s"); if (!end) g.text(r.side === "L" ? xc + bl : xc - bl, yc + 24, "w min", "mu sm", r.side === "L" ? "e" : "s");
      g.text(8, 14, (end ? "A" : "B") + ": ΔFEM = " + fx(r.dfem, 2), "num");
    },
    note: function (s, r) {
      return r.j === 0
        ? ["At the end column one beam only meets the joint, so its whole fixed-end moment at w<sub>max</sub>, " + fx(r.dfem, 2) + " kN m, is out of balance. The columns take " + fx(r.Mcu, 2) + " + " + fx(r.Mcl, 2) + " = " + fx(r.Mcu + r.Mcl, 2) + " kN m, and by equilibrium the beam end hogs by the same amount. A stiffer column takes a larger share; a taller ground storey makes the lower column less stiff.",
           "Di column hujung, hanya satu beam bertemu di joint, jadi seluruh fixed-end moment-nya pada w<sub>max</sub>, " + fx(r.dfem, 2) + " kN m, tidak seimbang. Column mengambil " + fx(r.Mcu, 2) + " + " + fx(r.Mcl, 2) + " = " + fx(r.Mcu + r.Mcl, 2) + " kN m, dan melalui keseimbangan hujung beam mengalami hogging yang sama. Column yang lebih kaku mengambil bahagian yang lebih besar; tingkat bawah yang lebih tinggi menjadikan column bawah kurang kaku."]
        : ["At an interior joint only the difference is out of balance: w<sub>max</sub> on " + (r.side === "L" ? "AB" : "BC") + " and w<sub>min</sub> on " + (r.side === "L" ? "BC" : "AB") + " give " + fx(r.hi, 2) + " − " + fx(r.lo, 2) + " = " + fx(r.dfem, 2) + " kN m (the other way round gives " + fx(r.other, 2) + "). Two beams now share the joint, so ΣK is larger and the columns take " + fx(r.Mcu, 2) + " and " + fx(r.Mcl, 2) + " kN m.",
           "Di joint dalaman, hanya bezanya yang tidak seimbang: w<sub>max</sub> pada " + (r.side === "L" ? "AB" : "BC") + " dan w<sub>min</sub> pada " + (r.side === "L" ? "BC" : "AB") + " memberi " + fx(r.hi, 2) + " − " + fx(r.lo, 2) + " = " + fx(r.dfem, 2) + " kN m (sebaliknya memberi " + fx(r.other, 2) + "). Dua beam kini berkongsi joint, jadi ΣK lebih besar dan column mengambil " + fx(r.Mcu, 2) + " dan " + fx(r.Mcl, 2) + " kN m."];
    }
  });
})();
