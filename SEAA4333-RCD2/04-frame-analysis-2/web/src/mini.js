/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 4 (Frame Analysis II: the one-level and the two-free-joint sub-frames), in §2 to §5 of
   the notes (§1 sets out the three cuts and §6 the design values: no variable to move):
     u4-df    §2  the joint, the column and the span -> sum K and the distribution factors, columns included        (Eq. (4.1))
     u4-one   §3  the case and the number of cycles -> the one-level sub-frame: beam, span and column moments       (Eqs (4.2) to (4.4))
     u4-two   §4  the beam and the case -> its two-free-joint sub-frame: factors at B, end moments and span moment  (Eq. (4.5))
     u4-cmp   §5  the frame and the column depth -> seven effects by the three methods of the course
   The framework is ../../shared/mini.js. Starting values: the course notes' frame (Examples 2 and 3; case FA3 of the
   Frame Lab). mdist(), stat(), sub1(), sub2(), cont() and compare() follow FRM and FRM4 of labs/frame.html;
   web/functest_mini.cjs checks the numbers against the notes and against the Lab. Fixed and said on the page: beams
   250 x 600 (I = 4.5e9 mm4), columns 300 mm wide, storeys of 3.5 m above and 4.0 m below, the loads of Unit 3; in
   §4 four cycles; in §5 five cycles for the continuous beam and four for the sub-frames, Load Set 1. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, IB = 4.5, J = ["A", "B", "C", "D"], LS1 = [[1, 1, 0], [0, 1, 1], [1, 0, 1], [0, 1, 0]];
  var DATA = { n: { L: [6, 6, 6], Gk: [22.7125, 21.5625, 22.7125], Qk: [17.91, 16.875, 17.91] }, w: { L: [6, 5, 8], Gk: [22.7125, 19.0625, 25.2625], Qk: [17.91, 14.625, 20.205] } };
  function frame(k, hc) { var d = DATA[k]; return { L: d.L, wmax: d.Gk.map(function (g, i) { return 1.35 * g + 1.5 * d.Qk[i]; }), wmin: d.Gk.map(function (g) { return 1.35 * g; }), Ic: 300 * Math.pow(hc || 400, 3) / 12 / 1e9, hu: 3.5, hl: 4.0 }; }
  function stiff(fr) { return { Kb: fr.L.map(function (l) { return 10 * IB / l; }), Kcu: 10 * fr.Ic / fr.hu, Kcl: 10 * fr.Ic / fr.hl }; }
  function zeros(n) { var o = []; while (n--) o.push(0); return o; }
  function fill(n, v) { var o = []; while (n--) o.push(v); return o; }
  /* Hardy Cross moment distribution, clockwise-positive end moments (FRM.mdist of the Frame Lab). jt per joint: "free"
     (balanced every row), "pin" (released in row 1, nothing carried back), "fixed" (never balanced). ncyc > 0: that many
     balancing rows; 0: to convergence. */
  function mdist(o) {
    var n = o.L.length, ne = 2 * n, kcu = o.kcu || zeros(n + 1), kcl = o.kcl || zeros(n + 1), jt = o.jt, df = zeros(ne), dfu = zeros(n + 1), dfl = zeros(n + 1), fin = [], Mcu = zeros(n + 1), Mcl = zeros(n + 1), rel = [], j, i, b, co, cyc = 1, maxC = o.ncyc > 0 ? o.ncyc : 60, sK = zeros(n + 1);
    for (j = 0; j <= n; j++) { var kl = j > 0 ? o.kb[j - 1] : 0, kr = j < n ? o.kb[j] : 0, s = kl + kr + kcu[j] + kcl[j]; sK[j] = s; rel.push(false); if (jt[j] === "fixed" || s === 0) continue; if (j > 0) df[2 * j - 1] = kl / s; if (j < n) df[2 * j] = kr / s; dfu[j] = kcu[j] / s; dfl[j] = kcl[j] / s; }
    for (i = 0; i < n; i++) { fin.push(-o.w[i] * o.L[i] * o.L[i] / 12); fin.push(o.w[i] * o.L[i] * o.L[i] / 12); }
    function balance(from, first) { var out = zeros(ne), q, u; for (q = 0; q <= n; q++) { if (jt[q] === "fixed" || (jt[q] === "pin" && !first)) continue; u = (q > 0 ? from[2 * q - 1] : 0) + (q < n ? from[2 * q] : 0); if (q > 0) out[2 * q - 1] = -u * df[2 * q - 1]; if (q < n) out[2 * q] = -u * df[2 * q]; Mcu[q] += -u * dfu[q]; Mcl[q] += -u * dfl[q]; if (jt[q] === "pin") rel[q] = true; } return out; }
    function carry(bal) { var out = zeros(ne), q; for (q = 0; q < n; q++) { if (!(jt[q] === "pin" && rel[q]) && jt[q] !== "fixed") out[2 * q] = bal[2 * q + 1] / 2; if (!(jt[q + 1] === "pin" && rel[q + 1]) && jt[q + 1] !== "fixed") out[2 * q + 1] = bal[2 * q] / 2; } return out; }
    function add(v) { for (var q = 0; q < ne; q++) fin[q] += v[q]; }
    b = balance(fin.slice(), true); add(b);
    while (cyc < maxC) { co = carry(b); if (o.ncyc <= 0 && Math.max.apply(null, co.map(Math.abs)) < 1e-4) break; add(co); b = balance(co, false); add(b); cyc++; }
    for (j = 0; j <= n; j++) if (jt[j] === "pin") { if (j > 0) fin[2 * j - 1] = 0; if (j < n) fin[2 * j] = 0; }
    return { fin: fin, Mcu: Mcu, Mcl: Mcl, df: df, dfu: dfu, dfl: dfl, sK: sK, cycles: cyc };
  }
  /* statics of a span with signed end moments (clockwise +); the bending moment is sagging-positive (FRM.spanStat) */
  function stat(w, L, ML, MR) { var VL = w * L / 2 - (ML + MR) / L, x0 = VL / w, xm = Math.min(L, Math.max(0, x0)); return { w: w, L: L, ML: ML, MR: MR, VL: VL, VR: w * L - VL, x0: x0, xm: xm, Ms: ML + VL * xm - w * xm * xm / 2 }; }
  function Mx(t, x) { return t.ML + t.VL * x - t.w * x * x / 2; }
  function loadsOf(fr, idx, pat) { return idx.map(function (i, q) { return pat[q] ? fr.wmax[i] : fr.wmin[i]; }); }
  /* the one-level sub-frame under one arrangement */
  function sub1(fr, pat, ncyc) {
    var K = stiff(fr), w = loadsOf(fr, [0, 1, 2], pat), r = mdist({ L: fr.L, w: w, kb: K.Kb, kcu: fill(4, K.Kcu), kcl: fill(4, K.Kcl), jt: fill(4, "free"), ncyc: ncyc });
    r.w = w; r.sp = fr.L.map(function (l, i) { return stat(w[i], l, r.fin[2 * i], r.fin[2 * i + 1]); }); return r;
  }
  /* the two-free-joint sub-frame of beam b: its end joints free with their columns, the neighbours at 1/2 K, far ends fixed */
  function sub2def(fr, b) {
    var K = stiff(fr), n = fr.L.length, idx = (b > 0 ? [b - 1] : []).concat([b], b < n - 1 ? [b + 1] : []), main = idx.indexOf(b), off = idx[0], kb = idx.map(function (i) { return i === b ? K.Kb[i] : 0.5 * K.Kb[i]; }), jt = [], cols = [], q, lp = [];
    for (q = 0; q <= idx.length; q++) { var free = off + q === b || off + q === b + 1; jt.push(free ? "free" : "fixed"); cols.push(free); }
    LS1.forEach(function (p) { var l = idx.map(function (i) { return p[i]; }); if (!lp.some(function (o) { return o.join() === l.join(); })) lp.push(l); });
    return { idx: idx, main: main, off: off, kb: kb, jt: jt, cols: cols, lp: lp, K: K };
  }
  function sub2run(fr, D, lpat, ncyc) {
    var w = loadsOf(fr, D.idx, lpat), Ls = D.idx.map(function (i) { return fr.L[i]; }), r = mdist({ L: Ls, w: w, kb: D.kb, kcu: D.cols.map(function (c) { return c ? D.K.Kcu : 0; }), kcl: D.cols.map(function (c) { return c ? D.K.Kcl : 0; }), jt: D.jt, ncyc: ncyc });
    r.w = w; r.st = stat(w[D.main], Ls[D.main], r.fin[2 * D.main], r.fin[2 * D.main + 1]); return r;
  }
  /* Unit 3's method: the continuous beam (3/4 K end spans, pins released once) and the one-free-joint sub-frame */
  function contBeam(fr, pat, ncyc) {
    var K = stiff(fr), n = fr.L.length, w = loadsOf(fr, [0, 1, 2], pat), r = mdist({ L: fr.L, w: w, kb: K.Kb.map(function (k, i) { return i === 0 || i === n - 1 ? 0.75 * k : k; }), jt: ["pin", "free", "free", "pin"], ncyc: ncyc });
    r.sp = fr.L.map(function (l, i) { return stat(w[i], l, r.fin[2 * i], r.fin[2 * i + 1]); }); return r;
  }
  function colSub(fr, j) {
    var K = stiff(fr), n = fr.L.length, fmx = fr.L.map(function (l, i) { return fr.wmax[i] * l * l / 12; }), fmn = fr.L.map(function (l, i) { return fr.wmin[i] * l * l / 12; }), hasL = j > 0, hasR = j < n, d, s;
    d = hasL && hasR ? Math.max(fmx[j - 1] - fmn[j], fmx[j] - fmn[j - 1]) : hasL ? fmx[j - 1] : fmx[j]; s = K.Kcu + K.Kcl + 0.5 * (hasL ? K.Kb[j - 1] : 0) + 0.5 * (hasR ? K.Kb[j] : 0);
    return { dfem: d, s: s, Mcu: d * K.Kcu / s, Mcl: d * K.Kcl / s };
  }
  function mx(a, f) { return Math.max.apply(null, a.map(f)); }
  /* seven effects by [continuous beam (5 cycles) + one-free-joint, two-free-joint (4), one-level (4)]: FRM4.compare */
  function compare(fr) {
    var C = LS1.map(function (p) { return contBeam(fr, p, 5); }), O = LS1.map(function (p) { return sub1(fr, p, 4); }), DA = sub2def(fr, 0), DB = sub2def(fr, 1),
        TA = DA.lp.map(function (p) { return sub2run(fr, DA, p, 4); }), TB = DB.lp.map(function (p) { return sub2run(fr, DB, p, 4); }), cA = colSub(fr, 0), cB = colSub(fr, 1), a = DA.main, b = DB.main;
    return [
      { id: "hA", en: "Hogging at A", ms: "Hogging di A", v: [0, mx(TA, function (c) { return -c.fin[2 * a]; }), mx(O, function (c) { return -c.fin[0]; })], endA: cA.Mcu + cA.Mcl },
      { id: "hBab", en: "Hogging at B, AB", ms: "Hogging di B, AB", v: [mx(C, function (c) { return c.fin[1]; }), mx(TA, function (c) { return c.fin[2 * a + 1]; }), mx(O, function (c) { return c.fin[1]; })] },
      { id: "hBbc", en: "Hogging at B, BC", ms: "Hogging di B, BC", v: [mx(C, function (c) { return -c.fin[2]; }), mx(TB, function (c) { return -c.fin[2 * b]; }), mx(O, function (c) { return -c.fin[2]; })] },
      { id: "sAB", en: "Sagging in AB", ms: "Sagging dalam AB", v: [mx(C, function (c) { return c.sp[0].Ms; }), mx(TA, function (c) { return c.st.Ms; }), mx(O, function (c) { return c.sp[0].Ms; })] },
      { id: "sBC", en: "Sagging in BC", ms: "Sagging dalam BC", v: [mx(C, function (c) { return c.sp[1].Ms; }), mx(TB, function (c) { return c.st.Ms; }), mx(O, function (c) { return c.sp[1].Ms; })] },
      { id: "cA", en: "Upper column at A", ms: "Column atas di A", v: [cA.Mcu, mx(TA, function (c) { return Math.abs(c.Mcu[a]); }), mx(O, function (c) { return Math.abs(c.Mcu[0]); })] },
      { id: "cB", en: "Upper column at B", ms: "Column atas di B", v: [cB.Mcu, Math.max(mx(TA, function (c) { return Math.abs(c.Mcu[a + 1]); }), mx(TB, function (c) { return Math.abs(c.Mcu[b]); })), mx(O, function (c) { return Math.abs(c.Mcu[1]); })] }
    ];
  }
  function tri(g, x, y) { g.poly([[x, y], [x - 6, y + 10], [x + 6, y + 10], [x, y]], "ink"); }
  function curve(g, t, xa, xb, axis, ks, cls) { var pts = [], q, N = 18; for (q = 0; q <= N; q++) pts.push([xa + (xb - xa) * q / N, axis + Mx(t, t.L * q / N) * ks]); g.poly(pts, cls); }
  function pct(a, b) { var p = 100 * (a / b - 1); return (p >= 0 ? "+" : "−") + fx(Math.abs(p), 0) + " %"; }

  /* ------------------------------------------------------------------ §2: distribution factors of the one-level sub-frame */
  RZMini.add("u4-df", {
    title: ["A joint and its distribution factors", "Satu joint dan distribution factor-nya"],
    lead: ["The course notes’ frame: beams with K = 10 × 4.5/L, 300 × 400 columns, 3.5 m above and 4.0 m below. Choose the joint, and change the column and the span: every member takes its share, the columns included.",
           "Frame nota kursus: beam dengan K = 10 × 4.5/L, column 300 × 400, 3.5 m di atas dan 4.0 m di bawah. Pilih joint, dan ubah column serta span: setiap member mengambil bahagiannya, termasuk column."],
    state: { joint: "A", hc: 400, L: 6 },
    controls: [
      { k: "joint", type: "seg", label: ["Joint", "Joint"], opts: [["A", ["A (end)", "A (hujung)"]], ["B", ["B (interior)", "B (dalaman)"]]] },
      { k: "hc", type: "range", label: ["Column depth h<sub>c</sub> (b = 300)", "Kedalaman column h<sub>c</sub> (b = 300)"], min: 300, max: 600, step: 25, unit: "mm" },
      { k: "L", type: "range", label: ["Span of the beams L", "Span beam L"], min: 4, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var Ic = 300 * Math.pow(s.hc, 3) / 12 / 1e9, Kb = 10 * IB / s.L, Kcu = 10 * Ic / 3.5, Kcl = 10 * Ic / 4, nb = s.joint === "A" ? 1 : 2, S = nb * Kb + Kcu + Kcl;
      return { Kb: Kb, Kcu: Kcu, Kcl: Kcl, nb: nb, S: S, Fb: Kb / S, Fu: Kcu / S, Fl: Kcl / S };
    },
    out: function (s, r) {
      return [
        { sym: "ΣK", v: r.S, d: 2, sub: (r.nb === 2 ? fx(r.Kb, 2) + " + " : "") + fx(r.Kb, 2) + " + " + fx(r.Kcu, 2) + " + " + fx(r.Kcl, 2) },
        { sym: r.nb === 1 ? "F<sub>AB</sub>" : "F<sub>BA</sub> = F<sub>BC</sub>", v: r.Fb, d: 3, sub: r.nb === 1 ? ["the beam", "beam"] : ["each beam", "setiap beam"] },
        { sym: "F<sub>c,u</sub>", v: r.Fu, d: 3, sub: ["upper column", "column atas"] },
        { sym: "F<sub>c,l</sub>", v: r.Fl, d: 3, sub: ["columns together " + fx(100 * (r.Fu + r.Fl), 0) + " %", "jumlah column " + fx(100 * (r.Fu + r.Fl), 0) + " %"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var xc = W / 2, yc = H / 2 + 2, bl = Math.min(W / 2 - 26, 150), cu = 70, cl = 76, end = r.nb === 1, cw = Math.max(6, s.hc / 40), m = 0.9;
      g.rect(xc - cw / 2, yc - cu, cw, cu + cl, "conc"); g.line(xc - 12, yc - cu, xc + 12, yc - cu, "ink thick"); g.line(xc - 12, yc + cl, xc + 12, yc + cl, "ink thick");
      g.line(xc, yc, xc + bl, yc, "ink thick"); if (!end) g.line(xc - bl, yc, xc, yc, "ink thick");
      g.rect(xc, yc - 4, bl * r.Fb * m / 0.5, 8, "baracc"); if (!end) g.rect(xc - bl * r.Fb * m / 0.5, yc - 4, bl * r.Fb * m / 0.5, 8, "baracc");
      g.rect(xc - 4, yc - cu * Math.min(r.Fu / 0.5, 1), 8, cu * Math.min(r.Fu / 0.5, 1), "baracc"); g.rect(xc - 4, yc, 8, cl * Math.min(r.Fl / 0.5, 1), "baracc");
      g.circle(xc, yc, 5, "dotgold");
      g.text(xc + bl, yc - 12, "K = " + fx(r.Kb, 2), "mu sm", "e"); g.text(xc + bl, yc + 22, fx(r.Fb, 3), "ac", "e");
      if (!end) { g.text(xc - bl, yc - 12, "K = " + fx(r.Kb, 2), "mu sm"); g.text(xc - bl, yc + 22, fx(r.Fb, 3), "ac"); }
      g.text(xc + cw / 2 + 10, yc - cu + 14, "K = " + fx(r.Kcu, 2), "mu sm"); g.text(xc + cw / 2 + 10, yc - cu + 30, fx(r.Fu, 3), "ac");
      g.text(xc + cw / 2 + 10, yc + cl - 18, "K = " + fx(r.Kcl, 2), "mu sm"); g.text(xc + cw / 2 + 10, yc + cl - 2, fx(r.Fl, 3), "ac");
      g.text(8, 14, g.L(["Joint ", "Joint "]) + s.joint, "num");
    },
    note: function (s, r) {
      return r.nb === 1
        ? ["At the end joint the beam and the two columns share ΣK = " + fx(r.S, 2) + ": F<sub>AB</sub> = " + fx(r.Kb, 2) + "/" + fx(r.S, 2) + " = " + fx(r.Fb, 3) + ", and the columns take " + fx(100 * (r.Fu + r.Fl), 0) + " % of every out-of-balance moment. That share is what gives the beam its hogging moment at A; on a knife edge it would be zero. The three factors add up to 1.",
           "Di joint hujung, beam dan dua column berkongsi ΣK = " + fx(r.S, 2) + ": F<sub>AB</sub> = " + fx(r.Kb, 2) + "/" + fx(r.S, 2) + " = " + fx(r.Fb, 3) + ", dan column mengambil " + fx(100 * (r.Fu + r.Fl), 0) + " % daripada setiap moment yang tidak seimbang. Bahagian itulah yang memberi beam hogging moment di A; pada knife edge ia sifar. Tiga faktor itu berjumlah 1."]
        : ["At an interior joint two beams and two columns share ΣK = " + fx(r.S, 2) + ": each beam takes " + fx(r.Fb, 3) + " and the columns " + fx(r.Fu, 3) + " and " + fx(r.Fl, 3) + ". The four factors add up to 1. A deeper column, or a longer (less stiff) beam, moves the share from the beams to the columns.",
           "Di joint dalaman, dua beam dan dua column berkongsi ΣK = " + fx(r.S, 2) + ": setiap beam mengambil " + fx(r.Fb, 3) + " dan column " + fx(r.Fu, 3) + " serta " + fx(r.Fl, 3) + ". Empat faktor itu berjumlah 1. Column yang lebih dalam, atau beam yang lebih panjang (kurang kaku), memindahkan bahagian daripada beam kepada column."];
    }
  });

  /* ------------------------------------------------------------------ §3: the one-level sub-frame, case by case */
  var FN = frame("n");
  RZMini.add("u4-one", {
    title: ["The one-level sub-frame: one case, cycle by cycle", "One-level sub-frame: satu kes, cycle demi cycle"],
    lead: ["The floor of the course notes with its columns, case 1 after four cycles. Choose the case and the number of cycles; the dashed curve is the converged diagram (hogging drawn up).",
           "Lantai nota kursus bersama column-nya, kes 1 selepas empat cycle. Pilih kes dan bilangan cycle; lengkung putus-putus ialah diagram yang telah converge (hogging dilukis ke atas)."],
    state: { c: 0, n: 4 },
    controls: [
      { k: "c", type: "seg", label: ["Case of Load Set 1", "Kes Load Set 1"], opts: [[0, "1: AB + BC"], [1, "2: BC + CD"], [2, "3: AB + CD"], [3, "4: BC"]] },
      { k: "n", type: "range", label: ["Balancing rows (cycles)", "Baris imbangan (cycle)"], min: 1, max: 8, step: 1 }
    ],
    calc: function (s) { var r = sub1(FN, LS1[s.c], s.n), e = sub1(FN, LS1[s.c], 0); return { r: r, e: e, err: Math.max.apply(null, r.fin.map(function (v, i) { return Math.abs(v - e.fin[i]); })) }; },
    out: function (s, q) {
      var r = q.r, e = q.e;
      return [
        { sym: ["Hogging at A", "Hogging di A"], v: -r.fin[0], d: 2, unit: "kN m", sub: ["converged " + fx(-e.fin[0], 2), "converge " + fx(-e.fin[0], 2)] },
        { sym: ["At B, beam AB", "Di B, beam AB"], v: r.fin[1], d: 2, unit: "kN m", sub: ["converged " + fx(e.fin[1], 2), "converge " + fx(e.fin[1], 2)] },
        { sym: ["At B, beam BC", "Di B, beam BC"], v: -r.fin[2], d: 2, unit: "kN m", sub: ["converged " + fx(-e.fin[2], 2), "converge " + fx(-e.fin[2], 2)] },
        { sym: ["Columns at A: upper · lower", "Column di A: atas · bawah"], v: fx(r.Mcu[0], 2) + " · " + fx(r.Mcl[0], 2), unit: "kN m", sub: ["together " + fx(r.Mcu[0] + r.Mcl[0], 2) + ": the beam’s moment at A", "jumlah " + fx(r.Mcu[0] + r.Mcl[0], 2) + ": moment beam di A"] }
      ];
    },
    height: function (W) { return 216; },
    draw: function (g, s, q, W, H) {
      var r = q.r, x0 = 30, k = (W - 60) / 18, xs = [x0, x0 + 6 * k, x0 + 12 * k, x0 + 18 * k], yb = 52, axis = 148, ks = 46 / 215, i, p = LS1[s.c];
      for (i = 0; i < 3; i++) { g.rect(xs[i], yb - r.w[i] * 0.4, xs[i + 1] - xs[i], r.w[i] * 0.4, p[i] ? "block" : "conc"); g.text((xs[i] + xs[i + 1]) / 2, yb - r.w[i] * 0.4 - 5, fx(r.w[i], 2), p[i] ? "num" : "mu sm", "m"); }
      g.line(xs[0], yb, xs[3], yb, "ink thick");
      for (i = 0; i < 4; i++) { g.line(xs[i], yb - 16, xs[i], yb + 18, "ink thick"); g.line(xs[i] - 6, yb - 16, xs[i] + 6, yb - 16, "ink"); g.line(xs[i] - 6, yb + 18, xs[i] + 6, yb + 18, "ink"); g.text(xs[i] + (i === 3 ? -8 : 8), yb + 32, J[i], "num", i === 3 ? "e" : "s"); }
      g.line(xs[0], axis, xs[3], axis, "mut");
      for (i = 0; i < 3; i++) curve(g, q.e.sp[i], xs[i], xs[i + 1], axis, ks, "mut dash");
      for (i = 0; i < 3; i++) { curve(g, r.sp[i], xs[i], xs[i + 1], axis, ks, "acc"); g.text(xs[i] + r.sp[i].xm * k, axis + Math.max(r.sp[i].Ms, 0) * ks + 15, fx(r.sp[i].Ms, 2), "num", "m"); }
      g.text(xs[0] + 2, axis + r.fin[0] * ks - 5, fx(-r.fin[0], 1), "ac"); g.text(xs[3] - 2, axis - r.fin[5] * ks - 5, fx(r.fin[5], 1), "ac", "e");
      for (i = 1; i < 3; i++) { g.text(xs[i] - 4, axis - r.fin[2 * i - 1] * ks - 5, fx(r.fin[2 * i - 1], 1), "ac", "e"); g.text(xs[i] + 4, axis + r.fin[2 * i] * ks - 5, fx(-r.fin[2 * i], 1), "ac"); }
    },
    note: function (s, q) {
      var r = q.r, uB = r.fin[1] + r.fin[2];
      return ["Case " + (s.c + 1) + " after " + s.n + (s.n === 1 ? " cycle" : " cycles") + ", within " + fx(q.err, 2) + " kN m of convergence. Every joint is balanced in every row, A and D included. At A the beam hogs " + fx(-r.fin[0], 2) + " kN m and the columns hold the same " + fx(r.Mcu[0], 2) + " + " + fx(r.Mcl[0], 2) + ". At B the two beam moments differ by " + fx(Math.abs(uB), 2) + " kN m: that difference is what the columns at B take (" + fx(Math.abs(r.Mcu[1]), 2) + " and " + fx(Math.abs(r.Mcl[1]), 2) + ").",
              "Kes " + (s.c + 1) + " selepas " + s.n + " cycle, dalam lingkungan " + fx(q.err, 2) + " kN m daripada convergence. Setiap joint diimbangi dalam setiap baris, termasuk A dan D. Di A, beam mengalami hogging " + fx(-r.fin[0], 2) + " kN m dan column memegang jumlah yang sama, " + fx(r.Mcu[0], 2) + " + " + fx(r.Mcl[0], 2) + ". Di B, dua moment beam berbeza sebanyak " + fx(Math.abs(uB), 2) + " kN m: beza itulah yang diambil oleh column di B (" + fx(Math.abs(r.Mcu[1]), 2) + " dan " + fx(Math.abs(r.Mcl[1]), 2) + ")."];
    }
  });

  /* ------------------------------------------------------------------ §4: the two-free-joint sub-frame of one beam */
  RZMini.add("u4-two", {
    title: ["The two-free-joint sub-frame of one beam", "Two-free-joint sub-frame bagi satu beam"],
    lead: ["Beam AB of the course notes’ frame, four cycles: AB at full K, its neighbour BC at ½K with C fixed, columns at A and B only. Choose the beam and the case; only the spans inside the sub-frame count.",
           "Beam AB frame nota kursus, empat cycle: AB pada K penuh, BC di sebelahnya pada ½K dengan C fixed, column di A dan B sahaja. Pilih beam dan kes; hanya span di dalam sub-frame yang dikira."],
    state: { b: 0, c: 0 },
    controls: [
      { k: "b", type: "seg", label: ["Beam", "Beam"], opts: [[0, "AB"], [1, "BC"]] },
      { k: "c", type: "seg", label: ["Case of Load Set 1", "Kes Load Set 1"], opts: [[0, "1: AB + BC"], [1, "2: BC + CD"], [2, "3: AB + CD"], [3, "4: BC"]] }
    ],
    calc: function (s) {
      var D = sub2def(FN, s.b), lp = D.idx.map(function (i) { return LS1[s.c][i]; }), r = sub2run(FN, D, lp, 4), o = sub1(FN, LS1[s.c], 4), m = D.main, jB = 1 - D.off;
      return { D: D, lp: lp, r: r, m: m, hL: -r.fin[2 * m], hR: r.fin[2 * m + 1], oL: -o.fin[2 * s.b], oR: o.fin[2 * s.b + 1], oS: o.sp[s.b].Ms, SB: r.sK[jB], FB: D.kb[m] / r.sK[jB], same: D.lp.filter(function (p) { return p.join() === lp.join(); }).length };
    },
    out: function (s, r) {
      var nm = J[s.b] + J[s.b + 1];
      return [
        { sym: s.b === 0 ? "F<sub>BA</sub>" : "F<sub>BC</sub>", v: r.FB, d: 3, sub: ["at B: ΣK = " + fx(r.SB, 2), "di B: ΣK = " + fx(r.SB, 2)] },
        { sym: ["Hogging at " + J[s.b], "Hogging di " + J[s.b]], v: r.hL, d: 2, unit: "kN m", sub: ["one-level " + fx(r.oL, 2), "one-level " + fx(r.oL, 2)] },
        { sym: ["Hogging at " + J[s.b + 1], "Hogging di " + J[s.b + 1]], v: r.hR, d: 2, unit: "kN m", sub: ["one-level " + fx(r.oR, 2), "one-level " + fx(r.oR, 2)] },
        { sym: ["Span moment of " + nm, "Moment span " + nm], v: r.r.st.Ms, d: 2, unit: "kN m", sub: ["one-level " + fx(r.oS, 2) + " in the same case", "one-level " + fx(r.oS, 2) + " dalam kes yang sama"] }
      ];
    },
    height: function (W) { return 214; },
    draw: function (g, s, q, W, H) {
      var D = q.D, r = q.r, x0 = 30, k = (W - 60) / 18, xs = [x0, x0 + 6 * k, x0 + 12 * k, x0 + 18 * k], yb = 54, axis = 150, ks = 46 / 215, i, gi, a, b, st = r.st;
      for (i = 0; i < D.idx.length; i++) {
        gi = D.idx[i]; a = xs[gi]; b = xs[gi + 1];
        g.rect(a, yb - r.w[i] * 0.4, b - a, r.w[i] * 0.4, q.lp[i] ? "block" : "conc"); g.text((a + b) / 2, yb - r.w[i] * 0.4 - 5, fx(r.w[i], 2), q.lp[i] ? "num" : "mu sm", "m");
        g.line(a, yb, b, yb, i === D.main ? "ink thick" : "ink"); g.text((a + b) / 2, yb + 15, i === D.main ? "K" : "½K", i === D.main ? "num" : "mu sm", "m");
      }
      for (i = 0; i < D.jt.length; i++) {
        a = xs[D.off + i];
        if (D.jt[i] === "free") { g.line(a, yb - 16, a, yb + 18, "ink thick"); g.line(a - 6, yb - 16, a + 6, yb - 16, "ink"); g.line(a - 6, yb + 18, a + 6, yb + 18, "ink"); }
        else { g.line(a, yb - 11, a, yb + 11, "ink thick"); g.text(a + (D.off + i === 3 ? -6 : 6), yb + 45, g.L(["fixed", "fixed"]), "mu sm", D.off + i === 3 ? "e" : "s"); }
        g.text(a + (D.off + i === 3 ? -8 : 8), yb + 32, J[D.off + i], "num", D.off + i === 3 ? "e" : "s");
      }
      a = xs[s.b]; b = xs[s.b + 1]; g.line(a, axis, b, axis, "mut"); curve(g, st, a, b, axis, ks, "acc");
      if (s.b === 0) g.text(a + 3, axis - q.hL * ks - 5, fx(q.hL, 2), "ac"); else g.text(a - 4, axis - q.hL * ks + 4, fx(q.hL, 2), "ac", "e"); g.text(b + 4, axis - q.hR * ks + 4, fx(q.hR, 2), "ac"); g.text(a + st.xm * k, axis + Math.max(st.Ms, 0) * ks + 15, fx(st.Ms, 2), "num", "m");
      g.text(xs[3], H - 6, g.L(["kept: beam ", "disimpan: beam "]) + J[s.b] + J[s.b + 1], "mu sm", "e");
    },
    note: function (s, r) {
      var nm = J[s.b] + J[s.b + 1], out = s.b === 0 ? [" CD is outside this sub-frame, so cases 2 and 4 are the same loading here.", " CD berada di luar sub-frame ini, jadi kes 2 dan 4 ialah pembebanan yang sama di sini."] : ["", ""];
      return ["In the sub-frame of beam " + nm + ", " + "ΣK at B = 7.50 + 3.75 + 4.57 + 4.00 = " + fx(r.SB, 2) + ": the neighbour counts at half. Case " + (s.c + 1) + " gives " + fx(r.hL, 2) + " kN m of hogging at " + J[s.b] + ", " + fx(r.hR, 2) + " at " + J[s.b + 1] + " and " + fx(r.r.st.Ms, 2) + " in the span; keep these, and the columns at the two ends, and nothing else." + out[0],
              "Dalam sub-frame beam " + nm + ", ΣK di B = 7.50 + 3.75 + 4.57 + 4.00 = " + fx(r.SB, 2) + ": beam di sebelah dikira separuh. Kes " + (s.c + 1) + " memberi hogging " + fx(r.hL, 2) + " kN m di " + J[s.b] + ", " + fx(r.hR, 2) + " di " + J[s.b + 1] + " dan " + fx(r.r.st.Ms, 2) + " dalam span; simpan nilai ini, serta column di dua hujung, dan tiada yang lain." + out[1]];
    }
  });

  /* ------------------------------------------------------------------ §5: the three methods on one frame */
  var SHORT = { hA: ["A, hogging", "A, hogging"], hBab: ["B, beam AB", "B, beam AB"], hBbc: ["B, beam BC", "B, beam BC"], sAB: ["AB, sagging", "AB, sagging"], sBC: ["BC, sagging", "BC, sagging"], cA: ["column at A", "column di A"], cB: ["column at B", "column di B"] };
  RZMini.add("u4-cmp", {
    title: ["Three cuts of one frame", "Tiga potongan bagi satu frame"],
    lead: ["Seven effects by the three methods (Load Set 1; five cycles for the continuous beam, four for the sub-frames). Change the frame and the depth of the columns: slender columns hold the joints less.",
           "Tujuh kesan melalui tiga kaedah (Load Set 1; lima cycle bagi continuous beam, empat bagi sub-frame). Ubah frame dan kedalaman column: column yang langsing kurang memegang joint."],
    state: { fr: "n", hc: 400 },
    controls: [
      { k: "fr", type: "seg", label: ["Spans", "Span"], opts: [["n", "6, 6, 6 m"], ["w", "6, 5, 8 m"]] },
      { k: "hc", type: "range", label: ["Column depth h<sub>c</sub> (b = 300)", "Kedalaman column h<sub>c</sub> (b = 300)"], min: 200, max: 600, step: 25, unit: "mm" }
    ],
    calc: function (s) { var c = compare(frame(s.fr, s.hc)), by = {}; c.forEach(function (e) { by[e.id] = e; }); return { list: c, by: by }; },
    out: function (s, r) {
      var b = r.by;
      return [
        { sym: ["Hogging at A, one-level", "Hogging di A, one-level"], v: b.hA.v[2], d: 2, unit: "kN m", sub: ["continuous beam 0; columns " + fx(b.hA.endA, 2), "continuous beam 0; column " + fx(b.hA.endA, 2)] },
        { sym: ["Sagging in AB, one-level", "Sagging dalam AB, one-level"], v: b.sAB.v[2], d: 2, unit: "kN m", sub: ["continuous beam " + fx(b.sAB.v[0], 2) + " (" + pct(b.sAB.v[0], b.sAB.v[2]) + ")", "continuous beam " + fx(b.sAB.v[0], 2) + " (" + pct(b.sAB.v[0], b.sAB.v[2]) + ")"] },
        { sym: ["At B, beam AB, one-level", "Di B, beam AB, one-level"], v: b.hBab.v[2], d: 2, unit: "kN m", sub: ["continuous beam " + fx(b.hBab.v[0], 2) + " (" + pct(b.hBab.v[0], b.hBab.v[2]) + ")", "continuous beam " + fx(b.hBab.v[0], 2) + " (" + pct(b.hBab.v[0], b.hBab.v[2]) + ")"] },
        { sym: ["Upper column at B, one-level", "Column atas di B, one-level"], v: b.cB.v[2], d: 2, unit: "kN m", sub: ["one-free-joint " + fx(b.cB.v[0], 2) + " (" + pct(b.cB.v[0], b.cB.v[2]) + ")", "one-free-joint " + fx(b.cB.v[0], 2) + " (" + pct(b.cB.v[0], b.cB.v[2]) + ")"] }
      ];
    },
    height: function (W) { return 232; },
    draw: function (g, s, r, W, H) {
      var x0 = 92, x1 = W - 44, m = 0, i, q, y, cls = ["barmut", "barmut2", "baracc"], gh = 27;
      r.list.forEach(function (e) { m = Math.max(m, e.v[0], e.v[1], e.v[2]); });
      g.rect(x0, 6, 10, 6, cls[0]); g.text(x0 + 14, 13, g.L(["continuous", "continuous"]), "mu sm"); g.rect(x0 + 84, 6, 10, 6, cls[1]); g.text(x0 + 98, 13, g.L(["two-joint", "two-joint"]), "mu sm"); g.rect(x0 + 160, 6, 10, 6, cls[2]); g.text(x0 + 174, 13, g.L(["one-level", "one-level"]), "ac sm");
      for (i = 0; i < r.list.length; i++) {
        y = 24 + i * gh; g.text(x0 - 6, y + 14, g.L(SHORT[r.list[i].id]), "mu sm", "e");
        for (q = 0; q < 3; q++) g.rect(x0, y + q * 7, Math.max((x1 - x0) * r.list[i].v[q] / m, 1), 6, cls[q]);
        g.text(x0 + (x1 - x0) * r.list[i].v[2] / m + 5, y + 21, fx(r.list[i].v[2], 0), "ac sm");
      }
    },
    note: function (s, r) {
      var b = r.by;
      return ["With " + fx(s.hc, 0) + " mm columns the continuous beam gives " + pct(b.sAB.v[0], b.sAB.v[2]) + " on the sagging of the end span and " + pct(b.hBab.v[0], b.hBab.v[2]) + " on the hogging of AB at B, and no moment at all at A, where the one-level sub-frame finds " + fx(b.hA.v[2], 2) + " kN m. The two-free-joint sub-frame stays close to the one-level one. Slender columns bring the frame towards the knife-edge beam; stiff columns move it away.",
              "Dengan column " + fx(s.hc, 0) + " mm, continuous beam memberi " + pct(b.sAB.v[0], b.sAB.v[2]) + " pada sagging span hujung dan " + pct(b.hBab.v[0], b.hBab.v[2]) + " pada hogging AB di B, dan tiada moment langsung di A, sedangkan one-level sub-frame mendapat " + fx(b.hA.v[2], 2) + " kN m. Two-free-joint sub-frame kekal hampir dengan one-level. Column yang langsing membawa frame menghampiri beam pada knife edge; column yang kaku menjauhkannya."];
    }
  });
})();
