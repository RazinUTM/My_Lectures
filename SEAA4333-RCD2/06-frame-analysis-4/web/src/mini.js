/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 6 (Frame Analysis IV: a frame under lateral load, and the wind added to the vertical
   load), in §2 to §6 of the notes (§1 sets out the two methods: no variable to move):
     u6-cent    §2  the three spans and the storey -> the centroid, the ratios, P and the column axial forces      (Eqs (6.1), (6.2))
     u6-storey  §3  the storey and the set of forces -> M_o, P, the shears and the moments of that storey          (Eqs (6.3), (6.4))
     u6-portal  §4  the method, the frame and the storey -> column and beam moments by the portal or the
                    cantilever method                                                                               (Eqs (6.5), (6.6))
     u6-comb    §5  M_v at the two ends and M_w -> the combined end moments, the span sagging and the reversal     (Eq. (6.7))
     u6-en      §6  the moments of G_k, Q_k and W_k at a beam end -> the three EN 1990 combinations and the
                    course method
   The framework is ../../shared/mini.js. Starting values: Worked Example 6.1 (frame ABCD under 1.2 W_k of Worked
   Example 5.1), the notes' Example 6, Faded Example 6.2 and level 1 of frame ABCD (Activity 6B). cantilever(),
   portal() and combine() follow WF of the Wind Lab (labs/wind.html), and the forces are those of its cases;
   web/functest_mini.cjs checks the numbers against the notes and against the Lab. Fixed and said on the page: in §2
   and §3 frame ABCD and its storey heights; in §5 the load and the span of AB or BC at level 1; in §6 every span
   loaded, psi_0 = 0.7 for the imposed load and 0.5 for the wind. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, CN = ["A", "B", "C", "D"];
  var Z7 = [25, 21.5, 18, 14.5, 11, 7.5, 4, 0], Z3 = [11, 7.5, 4, 0];
  var FORCES = {
    we: { z: Z7, F: [13.95550938354676, 27.17536557396738, 26.18593311359296, 25.000388534958685, 23.677056162540033, 22.12787448107262, 22.50361521775202, 0], spans: [6, 6, 6] },
    notes: { z: Z7, F: [11.3, 21.8, 20.8, 19.8, 18.3, 16.7, 16.7, 0], spans: [6, 6, 6] },
    fe: { z: Z3, F: [6.749207668534885, 12.504089472056693, 12.623936647440276, 0], spans: [6, 5, 8] }
  };
  function levels(k) { var d = FORCES[k]; return d.z.map(function (z, i) { return { z: z, F: d.F[i] }; }); }
  function frameX(sp) { var x = [0]; sp.forEach(function (l) { x.push(x[x.length - 1] + l); }); return x; }
  function zeros(n) { var o = []; while (n--) o.push(0); return o; }
  function sgn(v) { return v > 0 ? 1 : v < 0 ? -1 : 0; }
  /* lv: [{z, F}] from the roof down, the last entry the ground. Storey s lies between level s - 1 and level s (WF.cantilever). */
  function cantilever(x, lv) {
    var nc = x.length, nb = nc - 1, m = lv.length - 1, xbar = x.reduce(function (a, b) { return a + b; }, 0) / nc, d = x.map(function (v) { return v - xbar; }),
        dmin = Math.min.apply(null, d.map(Math.abs).filter(function (v) { return v > 1e-9; })), r = d.map(function (v) { return v / dmin; }), sumRd = d.reduce(function (a, v) { return a + v * v / dmin; }, 0),
        Lb = [], st = [], Nprev = zeros(nc), Hprev = zeros(nc), hprev = 0, s, j, i, k;
    for (j = 0; j < nb; j++) Lb.push(x[j + 1] - x[j]);
    for (s = 1; s <= m; s++) {
      var h = lv[s - 1].z - lv[s].z, zcut = lv[s].z + h / 2, Mo = 0, Ftot = 0, P, N, dN, Fb = [], acc = 0, H = zeros(nc), sH = 0;
      for (k = 0; k < s; k++) { Mo += lv[k].F * (lv[k].z - zcut); Ftot += lv[k].F; }
      P = Mo / sumRd; N = r.map(function (ri) { return Math.abs(ri) * P * sgn(ri); }); dN = N.map(function (v, q) { return v - Nprev[q]; });
      for (j = 0; j < nb; j++) { acc += dN[j]; Fb.push(-acc); }
      for (j = 0; j < nb; j++) {
        var xF = x[j] + Lb[j] / 2, rhs = 0, lhs = 0;
        for (i = 0; i <= j; i++) rhs += -dN[i] * (xF - x[i]);
        for (i = 0; i < j; i++) lhs += H[i] * h / 2;
        for (i = 0; i <= j; i++) lhs += Hprev[i] * hprev / 2;
        H[j] = (rhs - lhs) / (h / 2);
      }
      for (i = 0; i < nb; i++) sH += H[i]; H[nc - 1] = Ftot - sH;
      st.push({ s: s, h: h, zcut: zcut, Mo: Mo, Ftot: Ftot, P: P, N: N, Fb: Fb.map(Math.abs), H: H, Mcol: H.map(function (v) { return v * h / 2; }), Mbeam: Fb.map(function (v, q) { return Math.abs(v) * Lb[q] / 2; }) });
      Nprev = N; Hprev = H; hprev = h;
    }
    return { xbar: xbar, d: d, r: r, dmin: dmin, sumRd: sumRd, Lb: Lb, storeys: st };
  }
  /* WF.portal: the storey shear by k_i = (L_left + L_right) / (2 sum L); the beams from the joints, windward side first */
  function portal(x, lv) {
    var nc = x.length, nb = nc - 1, m = lv.length - 1, Lb = [], Lsum = 0, k = [], st = [], Nprev = zeros(nc), Mprev = zeros(nc), s, j, i, q;
    for (j = 0; j < nb; j++) { Lb.push(x[j + 1] - x[j]); Lsum += x[j + 1] - x[j]; }
    for (i = 0; i < nc; i++) k.push(((i > 0 ? Lb[i - 1] : 0) + (i < nb ? Lb[i] : 0)) / (2 * Lsum));
    for (s = 1; s <= m; s++) {
      var h = lv[s - 1].z - lv[s].z, zcut = lv[s].z + h / 2, Ftot = 0, Mo = 0, H, Mcol, Mbeam = [], mLeft = 0, Fb, dN = [], N;
      for (q = 0; q < s; q++) { Ftot += lv[q].F; Mo += lv[q].F * (lv[q].z - zcut); }
      H = k.map(function (ki) { return ki * Ftot; }); Mcol = H.map(function (v) { return v * h / 2; });
      for (j = 0; j < nb; j++) { mLeft = Mprev[j] + Mcol[j] - mLeft; Mbeam.push(mLeft); }
      Fb = Mbeam.map(function (Mj, q2) { return 2 * Mj / Lb[q2]; });
      for (i = 0; i < nc; i++) dN.push((i > 0 ? Fb[i - 1] : 0) - (i < nb ? Fb[i] : 0));
      N = Nprev.map(function (v, q3) { return v + dN[q3]; });
      st.push({ s: s, h: h, zcut: zcut, Mo: Mo, Ftot: Ftot, H: H, Mcol: Mcol, Mbeam: Mbeam, Fb: Fb, N: N });
      Nprev = N; Mprev = Mcol;
    }
    return { Lb: Lb, Lsum: Lsum, k: k, storeys: st };
  }
  /* one span under the vertical load (hogging hL, hR at its ends) and a wind moment mw at each end: WF.combine */
  function combine(w, L, hL, hR, mw) {
    var VL = w * L / 2 + (hL - hR) / L, best = -1e18, xv = Math.min(Math.max(VL / w, 0), L);
    [1, -1].forEach(function (sg) { var c = [0, L], xs = (VL - sg * 2 * mw / L) / w; if (xs >= 0 && xs <= L) c.push(xs); c.forEach(function (xx) { var M = -hL + VL * xx - w * xx * xx / 2 + sg * mw * (1 - 2 * xx / L); if (M > best) best = M; }); });
    return { VL: VL, sag: -hL + VL * xv - w * xv * xv / 2, cL: hL + mw, cR: hR + mw, cS: Math.max(0, best), rL: Math.max(0, mw - hL), rR: Math.max(0, mw - hR) };
  }
  function arrowV(g, x, yTail, yTip, cls) { var up = yTip < yTail ? 1 : -1; g.line(x, yTail, x, yTip + 2 * up, cls || "acc"); g.poly([[x - 5, yTip + 9 * up], [x, yTip + up], [x + 5, yTip + 9 * up]], cls || "acc"); }
  function right(g, xTail, xTip, y, cls) { g.line(xTail, y, xTip - 2, y, cls || "acc"); g.poly([[xTip - 8, y - 4], [xTip - 1, y], [xTip - 8, y + 4]], cls || "acc"); }
  function tr(v, d) { return fx(v, d).replace(/\.?0+$/, ""); }
  function storeyName(g, s, m) { var top = s === 1 ? g.L(["Roof", "Bumbung"]) : g.L(["Level ", "Aras "]) + (m - s + 1), bot = s === m ? g.L(["ground", "tanah"]) : g.L(["Level ", "Aras "]) + (m - s); return top + " – " + bot; }

  /* ------------------------------------------------------------------ §2: the centroid and the axial forces */
  var WE = cantilever(frameX([6, 6, 6]), levels("we"));
  RZMini.add("u6-cent", {
    title: ["Axial forces in proportion to the distance from the centroid", "Axial force berkadar dengan jarak dari centroid"],
    lead: ["Frame ABCD under the wind of Worked Example 6.1, cut at the mid-height of a storey. Change the three spans and the storey: the overturning moment is shared by the axial forces of the columns alone.",
           "Frame ABCD di bawah angin Worked Example 6.1, dipotong pada pertengahan tinggi satu tingkat. Ubah tiga span dan tingkat: overturning moment dikongsi oleh axial force column sahaja."],
    state: { L1: 6, L2: 6, L3: 6, s: 1 },
    controls: [
      { k: "s", type: "range", label: ["Storey, from the top", "Tingkat, dari atas"], min: 1, max: 7, step: 1 },
      { k: "L1", type: "range", label: ["Span AB", "Span AB"], min: 4, max: 8, step: 0.5, unit: "m", d: 1 },
      { k: "L2", type: "range", label: ["Span BC", "Span BC"], min: 4, max: 8, step: 0.5, unit: "m", d: 1 },
      { k: "L3", type: "range", label: ["Span CD", "Span CD"], min: 4, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var x = frameX([s.L1, s.L2, s.L3]), c = cantilever(x, levels("we")), st = c.storeys[s.s - 1]; return { x: x, c: c, st: st }; },
    out: function (s, r) {
      var c = r.c, st = r.st;
      return [
        { sym: "M<sub>o</sub>", v: st.Mo, d: 2, unit: "kN m", sub: ["storey " + s.s + ", at its mid-height", "tingkat " + s.s + ", pada pertengahan tingginya"] },
        { sym: "Σ|r||d|", v: c.sumRd, d: 2, unit: "m", sub: ["centroid at " + fx(c.xbar, 2) + " m", "centroid pada " + fx(c.xbar, 2) + " m"] },
        { sym: "P = M<sub>o</sub>/Σ|r||d|", v: st.P, d: 3, unit: "kN", sub: c.r.map(function (v) { return tr(Math.abs(v), 2); }).join(" : ") },
        { sym: "N<sub>A</sub> · N<sub>B</sub> · N<sub>C</sub> · N<sub>D</sub>", v: st.N.map(function (v) { return fx(Math.abs(v), 2); }).join(" · "), unit: "kN", sub: ["tension on the windward side of the centroid, compression on the leeward side", "tension di sisi windward centroid, compression di sisi leeward"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, k = (W - 80) / 24, y = 92, m = 0, i, xc = x0 + r.c.xbar * k;
      r.st.N.forEach(function (v) { m = Math.max(m, Math.abs(v)); });
      g.text(8, 14, g.L(["wind →", "angin →"]), "mu sm");
      g.line(x0 - 12, y, x0 + r.x[3] * k + 12, y, "mut dash"); g.line(xc, y - 46, xc, y + 46, "gold"); g.text(xc + 4, y - 38, g.L(["centroid", "centroid"]), "mu sm");
      for (i = 0; i < 4; i++) {
        var xx = x0 + r.x[i] * k, len = 10 + 26 * Math.abs(r.st.N[i]) / m, ten = r.st.N[i] < 0;
        g.line(xx, y - 12, xx, y + 12, "ink thick");
        if (ten) arrowV(g, xx, y - 14, y - 14 - len); else arrowV(g, xx, y + 14 + len, y + 14, "ink");
        g.text(xx + 7, ten ? y + 12 : y - 4, CN[i], "num"); g.text(xx, ten ? y - 20 - len : y + 30 + len, fx(Math.abs(r.st.N[i]), 2), ten ? "ac" : "num", "m");
        g.text(xx, H - 5, "d = " + tr(Math.abs(r.c.d[i]), 2), "mu sm", "m");
      }
    },
    note: function (s, r) {
      var c = r.c, st = r.st, rat = c.r.map(function (v) { return tr(Math.abs(v), 2); });
      return ["The columns stand at " + r.x.map(function (v) { return tr(v, 1); }).join(", ") + " m, so the centroid is at " + fx(c.xbar, 2) + " m and the distances, divided by the smallest (" + tr(c.dmin, 2) + " m), give the ratios " + rat.join(" : ") + ". Σ|r||d| = " + fx(c.sumRd, 2) + " m and P = " + fx(st.Mo, 2) + "/" + fx(c.sumRd, 2) + " = " + fx(st.P, 3) + " kN: column A takes " + rat[0] + "P = " + fx(Math.abs(st.N[0]), 2) + " kN in tension and D " + fx(Math.abs(st.N[3]), 2) + " kN in compression. The forces grow fast down the frame, with the overturning moment.",
              "Column berada pada " + r.x.map(function (v) { return tr(v, 1); }).join(", ") + " m, jadi centroid pada " + fx(c.xbar, 2) + " m dan jarak, dibahagi dengan yang terkecil (" + tr(c.dmin, 2) + " m), memberi nisbah " + rat.join(" : ") + ". Σ|r||d| = " + fx(c.sumRd, 2) + " m dan P = " + fx(st.Mo, 2) + "/" + fx(c.sumRd, 2) + " = " + fx(st.P, 3) + " kN: column A mengambil " + rat[0] + "P = " + fx(Math.abs(st.N[0]), 2) + " kN dalam tension dan D " + fx(Math.abs(st.N[3]), 2) + " kN dalam compression. Daya membesar dengan cepat ke bawah frame, bersama overturning moment."];
    }
  });

  /* an elevation of the frame with one storey marked and the forces above its cut */
  function elevation(g, lv, x, sIdx, W, H) {
    var m = lv.length - 1, x0 = 96, x1 = W - 22, yt = 16, yb = H - 14, kz = (yb - yt) / lv[0].z, kx = (x1 - x0) / x[x.length - 1], fm = 0, i, yTop = yb - lv[sIdx - 1].z * kz, yBot = yb - lv[sIdx].z * kz;
    lv.forEach(function (l) { fm = Math.max(fm, l.F); });
    g.rect(x0, yTop, x1 - x0, yBot - yTop, "block");
    x.forEach(function (v) { g.line(x0 + v * kx, yt, x0 + v * kx, yb, "mut"); }); g.line(x0 - 14, yb, x1 + 10, yb, "ink thick");
    for (i = 0; i < m; i++) { var y = yb - lv[i].z * kz, on = i < sIdx; g.line(x0, y, x1, y, "ink"); right(g, x0 - 8 - 34 * lv[i].F / fm, x0 - 2, y, on ? "acc" : "mut"); g.text(x0 - 48, y + 4, fx(lv[i].F, 2), on ? "num" : "mu sm", "e"); }
    g.line(x0 - 6, (yTop + yBot) / 2, x1 + 6, (yTop + yBot) / 2, "gold dash");
  }

  /* ------------------------------------------------------------------ §3: storey by storey */
  var NT = cantilever(frameX([6, 6, 6]), levels("notes"));
  RZMini.add("u6-storey", {
    title: ["The cantilever method, storey by storey", "Cantilever method, tingkat demi tingkat"],
    lead: ["Frame ABCD under 1.2W<sub>k</sub> of Worked Example 5.1 (13.96 kN at the roof to 22.50 kN at level 1). Move down the storeys: the forces above the cut (gold line) are the ones that count.",
           "Frame ABCD di bawah 1.2W<sub>k</sub> Worked Example 5.1 (13.96 kN di bumbung hingga 22.50 kN pada aras 1). Turun tingkat demi tingkat: daya di atas potongan (garisan emas) ialah daya yang dikira."],
    state: { s: 1, f: "we" },
    controls: [
      { k: "s", type: "range", label: ["Storey, from the top", "Tingkat, dari atas"], min: 1, max: 7, step: 1 },
      { k: "f", type: "seg", label: ["Forces", "Daya"], opts: [["we", ["Worked Example 6.1", "Worked Example 6.1"]], ["notes", ["Notes’ Example 6", "Contoh 6 nota"]]] }
    ],
    calc: function (s) { var c = s.f === "we" ? WE : NT; return { c: c, st: c.storeys[s.s - 1], lv: levels(s.f) }; },
    out: function (s, r) {
      var st = r.st;
      return [
        { sym: "M<sub>o</sub>", v: st.Mo, d: 2, unit: "kN m" },
        { sym: "P", v: st.P, d: 3, unit: "kN", sub: "N<sub>A</sub> = 3P = " + fx(3 * st.P, 2) },
        { sym: ["Storey shear", "Storey shear"], v: st.Ftot, d: 2, unit: "kN", sub: "H<sub>A</sub> " + fx(st.H[0], 2) + " · H<sub>B</sub> " + fx(st.H[1], 2) },
        { sym: ["M<sub>col</sub>: A · B", "M<sub>col</sub>: A · B"], v: fx(st.Mcol[0], 2) + " · " + fx(st.Mcol[1], 2), unit: "kN m", sub: ["beams above: AB " + fx(st.Mbeam[0], 2) + " · BC " + fx(st.Mbeam[1], 2) + " kN m", "beam di atas: AB " + fx(st.Mbeam[0], 2) + " · BC " + fx(st.Mbeam[1], 2) + " kN m"] }
      ];
    },
    height: function (W) { return 214; },
    draw: function (g, s, r, W, H) { elevation(g, r.lv, frameX([6, 6, 6]), s.s, W, H); g.text(W - 8, 12, storeyName(g, s.s, 7), "mu sm", "e"); },
    note: function (s, r) {
      var st = r.st;
      return ["Storey " + s.s + " (h = " + fx(st.h, 1) + " m): the " + (s.s === 1 ? "force" : s.s + " forces") + " above the cut give M<sub>o</sub> = " + fx(st.Mo, 2) + " kN m and a storey shear of " + fx(st.Ftot, 2) + " kN. P = " + fx(st.Mo, 2) + "/60 = " + fx(st.P, 3) + " kN; the interior columns take " + fx(st.H[1] / st.H[0], 2) + " times the shear of the outer ones, and the moments are M<sub>col</sub> = H h/2: " + fx(st.Mcol[0], 2) + " and " + fx(st.Mcol[1], 2) + " kN m. Check: 2 × (" + fx(st.H[0], 2) + " + " + fx(st.H[1], 2) + ") = " + fx(2 * (st.H[0] + st.H[1]), 2) + " kN, the storey shear.",
              "Tingkat " + s.s + " (h = " + fx(st.h, 1) + " m): " + (s.s === 1 ? "daya" : s.s + " daya") + " di atas potongan memberi M<sub>o</sub> = " + fx(st.Mo, 2) + " kN m dan storey shear " + fx(st.Ftot, 2) + " kN. P = " + fx(st.Mo, 2) + "/60 = " + fx(st.P, 3) + " kN; column dalaman mengambil " + fx(st.H[1] / st.H[0], 2) + " kali shear column luar, dan moment ialah M<sub>col</sub> = H h/2: " + fx(st.Mcol[0], 2) + " dan " + fx(st.Mcol[1], 2) + " kN m. Semak: 2 × (" + fx(st.H[0], 2) + " + " + fx(st.H[1], 2) + ") = " + fx(2 * (st.H[0] + st.H[1]), 2) + " kN, iaitu storey shear."];
    }
  });

  /* ------------------------------------------------------------------ §4: portal or cantilever */
  var RES = {};
  function resOf(fr, m) { var k = fr + m; if (!RES[k]) { var x = frameX(FORCES[fr].spans), lv = levels(fr); RES[k] = m === "portal" ? portal(x, lv) : cantilever(x, lv); } return RES[k]; }
  RZMini.add("u6-portal", {
    title: ["One storey by the two methods", "Satu tingkat melalui dua kaedah"],
    lead: ["The ground storey of frame ABCD (Worked Example 6.1) by the portal method. Switch to the cantilever method, to the frame of Faded Example 6.2 (spans 6, 5 and 8 m), and move up the storeys.",
           "Tingkat bawah frame ABCD (Worked Example 6.1) melalui portal method. Tukar kepada cantilever method, kepada frame Faded Example 6.2 (span 6, 5 dan 8 m), dan naik tingkat demi tingkat."],
    state: { m: "portal", fr: "we", s: 7 },
    controls: [
      { k: "m", type: "seg", label: ["Method", "Kaedah"], opts: [["portal", "Portal"], ["cant", "Cantilever"]] },
      { k: "fr", type: "seg", label: ["Frame", "Frame"], opts: [["we", ["ABCD: 6, 6, 6 m", "ABCD: 6, 6, 6 m"]], ["fe", ["FE 6.2: 6, 5, 8 m", "FE 6.2: 6, 5, 8 m"]]] },
      { k: "s", type: "range", label: ["Storey, from the top", "Tingkat, dari atas"], min: 1, max: 7, step: 1 }
    ],
    calc: function (s) { var R = resOf(s.fr, s.m), n = R.storeys.length, si = Math.min(s.s, n), st = R.storeys[si - 1], o = resOf(s.fr, s.m === "portal" ? "cant" : "portal").storeys[si - 1]; return { st: st, o: o, si: si, n: n, x: frameX(FORCES[s.fr].spans) }; },
    out: function (s, r) {
      var st = r.st, on = s.m === "portal" ? ["cantilever ", "cantilever "] : ["portal ", "portal "];
      return [
        { sym: ["M<sub>col</sub>, A", "M<sub>col</sub>, A"], v: st.Mcol[0], d: 2, unit: "kN m", sub: [on[0] + fx(r.o.Mcol[0], 2), on[1] + fx(r.o.Mcol[0], 2)] },
        { sym: ["M<sub>col</sub>, B", "M<sub>col</sub>, B"], v: st.Mcol[1], d: 2, unit: "kN m", sub: [on[0] + fx(r.o.Mcol[1], 2), on[1] + fx(r.o.Mcol[1], 2)] },
        { sym: ["N in column A", "N dalam column A"], v: Math.abs(st.N[0]), d: 2, unit: "kN", sub: ["N in B: " + fx(Math.abs(st.N[1]), 2), "N dalam B: " + fx(Math.abs(st.N[1]), 2)] },
        { sym: ["Beams above: AB · BC · CD", "Beam di atas: AB · BC · CD"], v: st.Mbeam.map(function (v) { return fx(v, 2); }).join(" · "), unit: "kN m", sub: ["beam shears " + st.Fb.map(function (v) { return fx(v, 2); }).join(" · ") + " kN", "shear beam " + st.Fb.map(function (v) { return fx(v, 2); }).join(" · ") + " kN"] }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var st = r.st, x0 = 30, k = (W - 60) / r.x[3], yb = 44, yc = 118, m = 0, i;
      st.H.forEach(function (v) { m = Math.max(m, v); });
      g.line(x0, yb, x0 + r.x[3] * k, yb, "ink thick"); g.line(x0 - 8, yc, x0 + r.x[3] * k + 8, yc, "gold dash");
      for (i = 0; i < 4; i++) { var xx = x0 + r.x[i] * k; g.line(xx, yb, xx, yc, "ink thick"); right(g, xx + 3, xx + 9 + 34 * st.H[i] / m, yc + 12); g.text(xx, yc + 34, fx(st.H[i], 2), "ac", i === 0 ? "s" : i === 3 ? "e" : "m"); g.text(xx, yb - 24, CN[i], "num", "m"); }
      for (i = 0; i < 3; i++) g.text(x0 + (r.x[i] + r.x[i + 1]) / 2 * k, yb - 8, fx(st.Mbeam[i], 2), "num", "m");
      g.text(x0, H - 4, g.L(["H (kN) at the cut", "H (kN) di potongan"]), "mu sm"); g.text(W - 8, H - 4, storeyName(g, r.si, r.n), "mu sm", "e");
    },
    note: function (s, r) {
      var st = r.st, cap = s.s > r.n ? [" (this frame has " + r.n + " storeys: its lowest is shown)", " (frame ini mempunyai " + r.n + " tingkat: tingkat paling bawah ditunjukkan)"] : ["", ""];
      return s.m === "portal"
        ? ["Portal method" + cap[0] + ": the storey shear of " + fx(st.Ftot, 2) + " kN is shared by k = (L<sub>left</sub> + L<sub>right</sub>)/(2ΣL), so an interior column takes half of each bay beside it. Every beam at the level carries the same shear, " + fx(st.Fb[0], 2) + " kN, whatever its span, so only the outer columns carry axial force from the wind (" + fx(Math.abs(st.N[0]), 2) + " kN in A).",
           "Portal method" + cap[1] + ": storey shear " + fx(st.Ftot, 2) + " kN dikongsi melalui k = (L<sub>left</sub> + L<sub>right</sub>)/(2ΣL), jadi column dalaman mengambil separuh daripada setiap bay di sebelahnya. Setiap beam pada aras itu memikul shear yang sama, " + fx(st.Fb[0], 2) + " kN, tanpa mengira span-nya, jadi hanya column luar memikul axial force daripada angin (" + fx(Math.abs(st.N[0]), 2) + " kN dalam A)."]
        : ["Cantilever method" + cap[0] + ": the axial forces follow the distance from the centroid (" + fx(Math.abs(st.N[0]), 2) + " kN in A, " + fx(Math.abs(st.N[1]), 2) + " kN in B), and the shears follow from them. The interior columns and the middle beam take more than by the portal method: " + fx(st.Mcol[1], 2) + " against " + fx(r.o.Mcol[1], 2) + " kN m in column B. Neither is exact.",
           "Cantilever method" + cap[1] + ": axial force mengikut jarak dari centroid (" + fx(Math.abs(st.N[0]), 2) + " kN dalam A, " + fx(Math.abs(st.N[1]), 2) + " kN dalam B), dan shear diperoleh daripadanya. Column dalaman dan beam tengah mengambil lebih banyak berbanding portal method: " + fx(st.Mcol[1], 2) + " berbanding " + fx(r.o.Mcol[1], 2) + " kN m dalam column B. Tiada satu pun yang tepat."];
    }
  });

  /* ------------------------------------------------------------------ §5: the wind added to the vertical load */
  var SPAN = { AB: { w: 48.74699999999999, L: 6, hL: 82.16635453042822, hR: 165.60973123079023, mw: WE.storeys[6].Mbeam[0] }, BC: { w: 46.125, L: 6, hL: 146.9133867106072, hR: 146.9133867106072, mw: WE.storeys[6].Mbeam[1] } };
  function setSpan(s, k) { var d = SPAN[k]; s.w = d.w; s.L = d.L; s.hL = d.hL; s.hR = d.hR; s.mw = d.mw; }
  RZMini.add("u6-comb", {
    title: ["The wind added to the vertical load", "Angin ditambah kepada load menegak"],
    lead: ["Span AB of level 1 of frame ABCD: 48.75 kN/m on 6 m, hogging 82.17 kN m at A and 165.61 kN m at B from the vertical load, and a wind moment of 84.44 kN m at each end. Change the three moments.",
           "Span AB aras 1 frame ABCD: 48.75 kN/m pada 6 m, hogging 82.17 kN m di A dan 165.61 kN m di B daripada load menegak, dan moment angin 84.44 kN m di setiap hujung. Ubah tiga moment itu."],
    state: (function () { var s = {}; setSpan(s, "AB"); return s; })(),
    controls: [
      { type: "jump", label: ["Level 1", "Aras 1"], opts: [[["Span AB", "Span AB"], function (s) { setSpan(s, "AB"); }], [["Span BC", "Span BC"], function (s) { setSpan(s, "BC"); }]] },
      { k: "mw", type: "range", label: ["Wind moment M<sub>w</sub>", "Moment angin M<sub>w</sub>"], min: 0, max: 160, step: 1, unit: "kN m", d: 2 },
      { k: "hL", type: "range", label: ["M<sub>v</sub> at the left end", "M<sub>v</sub> di hujung kiri"], min: 0, max: 200, step: 1, unit: "kN m", d: 2 },
      { k: "hR", type: "range", label: ["M<sub>v</sub> at the right end", "M<sub>v</sub> di hujung kanan"], min: 0, max: 200, step: 1, unit: "kN m", d: 2 }
    ],
    calc: function (s) { return combine(s.w, s.L, s.hL, s.hR, s.mw); },
    out: function (s, r) {
      var rev = Math.max(r.rL, r.rR), where = r.rL > 0 && r.rR > 0 ? ["at both ends", "di kedua-dua hujung"] : r.rL > 0 ? ["at the left end", "di hujung kiri"] : ["at the right end", "di hujung kanan"];
      return [
        { sym: ["Left end, hogging", "Hujung kiri, hogging"], v: r.cL, d: 2, unit: "kN m", sub: fx(s.hL, 2) + " + " + fx(s.mw, 2) },
        { sym: ["Right end, hogging", "Hujung kanan, hogging"], v: r.cR, d: 2, unit: "kN m", sub: fx(s.hR, 2) + " + " + fx(s.mw, 2) },
        { sym: ["Span, sagging", "Span, sagging"], v: r.cS, d: 2, unit: "kN m", sub: ["vertical load alone " + fx(r.sag, 2), "load menegak sahaja " + fx(r.sag, 2)] },
        { sym: ["Reversal", "Reversal"], v: rev, d: 2, unit: "kN m", tone: rev > 0 ? "bad" : "good", sub: rev > 0 ? ["sagging " + where[0] + ": bottom bars anchored there", "sagging " + where[1] + ": bar bawah di-anchor di situ"] : ["none: both ends stay in hogging", "tiada: kedua-dua hujung kekal hogging"] }
      ];
    },
    height: function (W) { return 206; },
    draw: function (g, s, r, W, H) {
      var x0 = 30, x1 = W - 30, axis = 90, ks = 62 / Math.max(r.cL, r.cR, r.cS, 120), N = 24, q;
      function curve(sg, cls) { var pts = []; for (q = 0; q <= N; q++) { var xx = s.L * q / N; pts.push([x0 + (x1 - x0) * q / N, axis + (-s.hL + r.VL * xx - s.w * xx * xx / 2 + sg * s.mw * (1 - 2 * xx / s.L)) * ks]); } g.poly(pts, cls); }
      g.line(x0, axis, x1, axis, "mut"); curve(0, "mut dash"); curve(1, "acc"); curve(-1, "ink");
      g.text(x0 + 4, axis - r.cL * ks - 5, fx(r.cL, 2), "num"); g.text(x1 - 4, axis - r.cR * ks - 5, fx(r.cR, 2), "ac", "e");
      g.text((x0 + x1) / 2, axis + r.cS * ks + 16, fx(r.cS, 2), "num", "m");
      if (r.rL > 0) g.text(x0 + 4, axis + r.rL * ks + 14, "+" + fx(r.rL, 2), "bad sm"); if (r.rR > 0) g.text(x1 - 4, axis + r.rR * ks + 14, "+" + fx(r.rR, 2), "bad sm", "e");
      g.line(x0, H - 22, x0 + 22, H - 22, "acc"); g.text(x0 + 26, H - 18, g.L(["wind from the left", "angin dari kiri"]), "mu sm"); g.line(x0, H - 8, x0 + 22, H - 8, "ink"); g.text(x0 + 26, H - 4, g.L(["wind from the right", "angin dari kanan"]), "mu sm");
    },
    note: function (s, r) {
      var rev = Math.max(r.rL, r.rR);
      return ["The wind moment is added at each end for the wind direction that hogs it: " + fx(s.hL, 2) + " + " + fx(s.mw, 2) + " = " + fx(r.cL, 2) + " kN m on the left and " + fx(r.cR, 2) + " kN m on the right. The largest sagging moves towards the relieved end and grows from " + fx(r.sag, 2) + " to " + fx(r.cS, 2) + " kN m. " + (rev > 0 ? "Where M<sub>w</sub> exceeds M<sub>v</sub> the end reverses: " + fx(rev, 2) + " kN m of sagging at the support, for which the bottom bars must be anchored." : "M<sub>w</sub> is smaller than M<sub>v</sub> at both ends, so neither end reverses."),
              "Moment angin ditambah di setiap hujung bagi arah angin yang menambah hogging: " + fx(s.hL, 2) + " + " + fx(s.mw, 2) + " = " + fx(r.cL, 2) + " kN m di kiri dan " + fx(r.cR, 2) + " kN m di kanan. Sagging terbesar beralih ke arah hujung yang dilegakan dan bertambah daripada " + fx(r.sag, 2) + " kepada " + fx(r.cS, 2) + " kN m. " + (rev > 0 ? "Apabila M<sub>w</sub> melebihi M<sub>v</sub>, hujung itu mengalami reversal: sagging " + fx(rev, 2) + " kN m di support, dan bar bawah mesti di-anchor untuknya." : "M<sub>w</sub> lebih kecil daripada M<sub>v</sub> di kedua-dua hujung, jadi tiada hujung yang mengalami reversal.")];
    }
  });

  /* ------------------------------------------------------------------ §6: the EN 1990 combinations at one beam end */
  RZMini.add("u6-en", {
    title: ["One beam end, four combinations", "Satu hujung beam, empat kombinasi"],
    lead: ["The characteristic moments at a beam end, with every span loaded: about 38, 30 and 70 kN m for G<sub>k</sub>, Q<sub>k</sub> and W<sub>k</sub> at end A of level 1. Change them and see which combination governs the hogging and the reversal.",
           "Moment characteristic di satu hujung beam, dengan setiap span dibebani: kira-kira 38, 30 dan 70 kN m bagi G<sub>k</sub>, Q<sub>k</sub> dan W<sub>k</sub> di hujung A aras 1. Ubah nilainya dan lihat kombinasi yang menguasai hogging dan reversal."],
    state: { G: 38, Q: 30, W: 70 },
    controls: [
      { k: "W", type: "range", label: ["Moment of W<sub>k</sub>", "Moment W<sub>k</sub>"], min: 0, max: 150, step: 1, unit: "kN m" },
      { k: "G", type: "range", label: ["Moment of G<sub>k</sub>", "Moment G<sub>k</sub>"], min: 0, max: 150, step: 1, unit: "kN m" },
      { k: "Q", type: "range", label: ["Moment of Q<sub>k</sub>", "Moment Q<sub>k</sub>"], min: 0, max: 100, step: 1, unit: "kN m" }
    ],
    calc: function (s) { var r = { c1: 1.35 * s.G + 1.5 * s.Q + 0.75 * s.W, c2: 1.35 * s.G + 1.05 * s.Q + 1.5 * s.W, c3: Math.max(0, 1.5 * s.W - s.G), bs: 1.2 * (s.G + s.Q + s.W), bsr: Math.max(0, 1.2 * (s.W - s.G - s.Q)) }; r.hog = Math.max(r.c1, r.c2); r.lead = r.c2 >= r.c1 ? 2 : 1; return r; },
    out: function (s, r) {
      return [
        { sym: ["1: imposed leading", "1: imposed leading"], v: r.c1, d: 1, unit: "kN m", sub: r.lead === 1 ? ["1.35G + 1.5Q + 0.75W: governs", "1.35G + 1.5Q + 0.75W: menguasai"] : "1.35G + 1.5Q + 0.75W" },
        { sym: ["2: wind leading", "2: wind leading"], v: r.c2, d: 1, unit: "kN m", sub: r.lead === 2 ? ["1.35G + 1.05Q + 1.5W: governs", "1.35G + 1.05Q + 1.5W: menguasai"] : "1.35G + 1.05Q + 1.5W" },
        { sym: ["3: reversal", "3: reversal"], v: r.c3, d: 1, unit: "kN m", sub: r.c3 > 0 ? ["1.5W − 1.0G: sagging", "1.5W − 1.0G: sagging"] : ["1.5W ≤ 1.0G: none", "1.5W ≤ 1.0G: tiada"] },
        { sym: ["Course method: hogging · reversal", "Course method: hogging · reversal"], v: fx(r.bs, 1) + " · " + fx(r.bsr, 1), unit: "kN m", sub: "1.2(G + Q + W) · 1.2(W − G − Q)" }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var x0 = 100, x1 = W - 52, m = Math.max(r.c1, r.c2, r.bs, r.c3, 50), rows = [[["1 imposed", "1 imposed"], r.c1, r.lead === 1 ? "baracc" : "barmut"], [["2 wind", "2 wind"], r.c2, r.lead === 2 ? "baracc" : "barmut"], [["course", "course"], r.bs, "barmut2"], [["3 reversal", "3 reversal"], r.c3, "barmut"], [["course rev.", "course rev."], r.bsr, "barmut2"]], i;
      for (i = 0; i < rows.length; i++) { var y = 12 + i * 26 + (i > 2 ? 8 : 0); g.text(x0 - 6, y + 11, g.L(rows[i][0]), "mu sm", "e"); g.rect(x0, y, x1 - x0, 14, "track"); g.rect(x0, y, Math.max((x1 - x0) * rows[i][1] / m, 1), 14, rows[i][2]); g.text(x0 + (x1 - x0) * rows[i][1] / m + 5, y + 11, fx(rows[i][1], 1), i === r.lead - 1 ? "ac" : "num"); }
    },
    note: function (s, r) {
      return ["For the hogging, combination " + r.lead + " governs: " + (r.lead === 2 ? "the wind leads at 1.5 and the imposed load comes in at 1.5 × 0.7 = 1.05" : "the imposed load leads at 1.5 and the wind comes in at 1.5 × 0.5 = 0.75") + ", " + fx(r.hog, 1) + " kN m against " + fx(r.bs, 1) + " by the course method. For the reversal the permanent load is favourable and takes 1.0 with no imposed load: " + (r.c3 > 0 ? fx(r.c3, 1) + " kN m of sagging, where the course method, which keeps 1.2(G<sub>k</sub> + Q<sub>k</sub>) on every span, finds " + (r.bsr > 0 ? "only " + fx(r.bsr, 1) + "." : "none.") : "none here, because 1.5W does not exceed 1.0G."),
              "Bagi hogging, kombinasi " + r.lead + " menguasai: " + (r.lead === 2 ? "angin leading pada 1.5 dan imposed load masuk pada 1.5 × 0.7 = 1.05" : "imposed load leading pada 1.5 dan angin masuk pada 1.5 × 0.5 = 0.75") + ", " + fx(r.hog, 1) + " kN m berbanding " + fx(r.bs, 1) + " melalui course method. Bagi reversal, permanent load adalah favourable dan mengambil 1.0 tanpa imposed load: " + (r.c3 > 0 ? "sagging " + fx(r.c3, 1) + " kN m, sedangkan course method, yang mengekalkan 1.2(G<sub>k</sub> + Q<sub>k</sub>) pada setiap span, mendapat " + (r.bsr > 0 ? "hanya " + fx(r.bsr, 1) + "." : "tiada.") : "tiada di sini, kerana 1.5W tidak melebihi 1.0G.")];
    }
  });
})();
