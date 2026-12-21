/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 10 (Foundations I: pad, combined and strip footings), one per section of the notes
   from §2 on (§1 compares the types of foundation in words and has none):
     u10-size   §2  service loads, q_all, plan and thickness -> A_req, p, p_Ed                    (Eqs (10.1), (10.2))
     u10-ecc    §3  N, M, L, B -> e against L/6, the pressure diagram, the contact length         (Eqs (10.3) to (10.5))
     u10-punch  §4  the punching scan at every perimeter a <= 2d under a column base              (Eqs (10.9) to (10.11))
     u10-comb   §5  a combined footing centred under the resultant: x-bar, w, x0 and the moments  (Eqs (10.12), (10.13))
     u10-strip  §6  a strip footing per metre: pressure, bending section, moment and shear
   The framework is ../../shared/mini.js. Starting values: Worked Example 10.1 (§2, §4), Activity 10A (§3),
   app case F6 (§5), app case F5 (§6). web/functest_mini.cjs checks the numbers against the notes and the
   Foundation Lab (pCalc, sCalc).

   Kept simple on purpose, and said on the page: §4 takes v_Rd,c = v_min (bars not anchored beyond the perimeter,
   as in Worked Example 10.1) and a 300 mm square column; §5 uses the column loads as point loads (Eq. (10.13)),
   so its moments are those at the centre lines, not at the faces; §6 keeps the 230 mm wall, h = 350 mm and
   q_all = 150 kN/m2 of case F5. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function r1(v) { return Math.round(v * 10) / 10; }
  function down(g, x, y0, y1, cls) { g.line(x, y0, x, y1 - 2, cls || "ink thick"); g.poly([[x - 5, y1 - 9], [x, y1 - 1], [x + 5, y1 - 9]], cls ? cls.replace(" thick", "") : "ink"); }
  function ups(g, x0, x1, yTip, yTail, cls) { var n = Math.max(2, Math.round((x1 - x0) / 26)), i, x; for (i = 0; i <= n; i++) { x = x0 + (x1 - x0) * i / n; if (i === 0) x += 2; if (i === n) x -= 2; g.line(x, yTail, x, yTip + 1, cls); g.poly([[x - 3, yTip + 6], [x, yTip + 1], [x + 3, yTip + 6]], cls); } }

  /* ------------------------------------------------------------------ §2: sizing the base */
  RZMini.add("u10-size", {
    title: ["Sizing the base: the pressure against q<sub>all</sub>", "Menentukan saiz tapak: tekanan berbanding q<sub>all</sub>"],
    lead: ["A square pad under one column, starting on Worked Example 10.1. Change the loads, the soil and the base: the pressure block must not pass the dashed line q<sub>all</sub>.",
           "Pad segi empat sama di bawah satu column, bermula dengan Worked Example 10.1. Ubah load, tanah dan tapak: blok tekanan tidak boleh melepasi garisan putus-putus q<sub>all</sub>."],
    state: { Gk: 600, Qk: 400, q: 150, L: 3, h: 500 },
    controls: [
      { k: "Gk", type: "range", label: ["Permanent load G<sub>k</sub>", "Permanent load G<sub>k</sub>"], min: 200, max: 1500, step: 10, unit: "kN" },
      { k: "Qk", type: "range", label: ["Variable load Q<sub>k</sub>", "Variable load Q<sub>k</sub>"], min: 100, max: 1000, step: 10, unit: "kN" },
      { k: "q", type: "range", label: ["Allowable bearing pressure q<sub>all</sub>", "Allowable bearing pressure q<sub>all</sub>"], min: 75, max: 400, step: 5, unit: "kN/m²" },
      { k: "L", type: "range", label: ["Side of the base L = B", "Sisi tapak L = B"], min: 1.5, max: 5, step: 0.1, unit: "m", d: 1 },
      { k: "h", type: "range", label: ["Thickness h", "Ketebalan h"], min: 300, max: 900, step: 25, unit: "mm" }
    ],
    calc: function (s) {
      var S = s.Gk + s.Qk, A = s.L * s.L, Wt = 25 * A * s.h / 1000, Areq = 1.1 * S / s.q, p = (S + Wt) / A, NEd = 1.35 * s.Gk + 1.5 * s.Qk;
      return { S: S, A: A, Wt: Wt, Areq: Areq, side: Math.ceil(Math.sqrt(Areq) * 10 - 1e-6) / 10, p: p, ok: p <= s.q + 1e-9, NEd: NEd, pEd: NEd / A };
    },
    out: function (s, r) {
      return [
        { sym: "A<sub>req</sub>", v: r.Areq, d: 2, unit: "m²", sub: ["1.1(G<sub>k</sub> + Q<sub>k</sub>)/q<sub>all</sub>; side ≥ " + fx(r.side, 1) + " m", "1.1(G<sub>k</sub> + Q<sub>k</sub>)/q<sub>all</sub>; sisi ≥ " + fx(r.side, 1) + " m"] },
        { sym: "W = 25Ah", v: r.Wt, d: 1, unit: "kN", sub: "A = " + fx(r.A, 2) + " m²" },
        { sym: "p<sub>Ed</sub>", v: r.pEd, d: 1, unit: "kN/m²", sub: "N<sub>Ed</sub>/A = " + fx(r.NEd, 0) + "/" + fx(r.A, 2) },
        { sym: ["Service pressure p", "Service pressure p"], v: fx(r.p, 1) + " kN/m²", tone: r.ok ? "good" : "bad", sub: r.ok ? ["≤ q<sub>all</sub> = " + fx(s.q, 0) + " kN/m²: the soil is safe", "≤ q<sub>all</sub> = " + fx(s.q, 0) + " kN/m²: tanah selamat"] : ["> q<sub>all</sub> = " + fx(s.q, 0) + " kN/m²: enlarge the base", "> q<sub>all</sub> = " + fx(s.q, 0) + " kN/m²: besarkan tapak"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2, sx = Math.min((W - 56) / 5, 92), bw = s.L * sx, yt = 56, bh = 8 + 20 * s.h / 900, yb = yt + bh, top = Math.max(r.p, s.q) * 1.15, av = H - yb - 30,
          Y = function (v) { return yb + av * v / top; }, x0 = cx - bw / 2, x1 = cx + bw / 2;
      down(g, cx, 3, 22); g.text(cx + 12, 15, "Gk + Qk = " + fx(r.S, 0) + " kN", "num");
      g.rect(cx - 9, 22, 18, yt - 22, "colbox"); g.rect(x0, yt, bw, bh, "conc");
      g.text(cx + 14, yt - 7, "W = " + fx(r.Wt, 1) + " kN", "mu sm");
      g.rect(x0, yb, bw, Y(r.p) - yb, r.ok ? "zgood" : "zbad"); ups(g, x0, x1, yb, Y(r.p), r.ok ? "goodl" : "badl");
      g.line(Math.max(4, x0 - 16), Y(s.q), Math.min(W - 4, x1 + 16), Y(s.q), "gold dash thick");
      g.dim(x0, H - 22, x1, H - 22, "", "mut"); g.text(cx, H - 6, "L = " + fx(s.L, 1) + " m", "mu sm", "m");
      g.text(4, H - 6, "p = " + fx(r.p, 1), r.ok ? "good sm" : "bad sm"); g.text(W - 4, H - 6, "- - q_all = " + fx(s.q, 0), "mu sm", "e");
    },
    note: function (s, r) {
      return r.ok
        ? ["The soil check uses the service loads with the self-weight: (" + fx(r.S, 0) + " + " + fx(r.Wt, 1) + ")/" + fx(r.A, 2) + " = " + fx(r.p, 1) + " ≤ " + fx(s.q, 0) + " kN/m². The concrete is then designed for p<sub>Ed</sub> = " + fx(r.pEd, 1) + " kN/m², from the ultimate column load alone, without the self-weight.",
           "Semakan tanah menggunakan service load bersama self-weight: (" + fx(r.S, 0) + " + " + fx(r.Wt, 1) + ")/" + fx(r.A, 2) + " = " + fx(r.p, 1) + " ≤ " + fx(s.q, 0) + " kN/m². Concrete kemudian di-design untuk p<sub>Ed</sub> = " + fx(r.pEd, 1) + " kN/m², daripada ultimate load column sahaja, tanpa self-weight."]
        : ["The pressure " + fx(r.p, 1) + " kN/m² is above q<sub>all</sub> = " + fx(s.q, 0) + " kN/m². A larger plan lowers it quickly (the area grows with L²); a thicker base only adds weight. Try a side of " + fx(r.side, 1) + " m, then check again with the real self-weight.",
           "Tekanan " + fx(r.p, 1) + " kN/m² melebihi q<sub>all</sub> = " + fx(s.q, 0) + " kN/m². Pelan yang lebih besar menurunkannya dengan cepat (luas bertambah dengan L²); tapak yang lebih tebal hanya menambah berat. Cuba sisi " + fx(r.side, 1) + " m, kemudian semak semula dengan self-weight sebenar."];
    }
  });

  /* ------------------------------------------------------------------ §3: the load off-centre */
  function press(s) {
    var A = s.L * s.B, e = s.M / s.N, p0 = s.N / A, r = { A: A, e: e, L6: s.L / 6, p0: p0 };
    if (e >= s.L / 2 - 1e-9) { r.mode = "over"; return r; }
    if (e < 1e-9) { r.mode = "uniform"; r.Lc = s.L; r.pmax = p0; r.pmin = p0; }
    else if (Math.abs(e - s.L / 6) <= 0.004 * s.L) { r.mode = "tri"; r.Lc = s.L; r.pmax = 2 * p0; r.pmin = 0; }
    else if (e < s.L / 6) { r.mode = "trap"; r.Lc = s.L; r.pmax = p0 * (1 + 6 * e / s.L); r.pmin = p0 * (1 - 6 * e / s.L); }
    else { r.mode = "part"; r.Lc = 3 * (s.L / 2 - e); r.pmax = 2 * s.N / (s.B * r.Lc); r.pmin = 0; r.L3 = e > s.L / 3; }
    return r;
  }
  RZMini.add("u10-ecc", {
    title: ["The load off-centre: e against L/6", "Load di luar tengah: e berbanding L/6"],
    lead: ["The base of Activity 10A: 2.4 × 2.0 m under N = 600 kN. Raise the moment and watch the pressure tilt, become a triangle and then leave a gap. The gold band is the middle third.",
           "Tapak Aktiviti 10A: 2.4 × 2.0 m di bawah N = 600 kN. Naikkan moment dan perhatikan tekanan condong, menjadi segi tiga, kemudian meninggalkan ruang. Jalur emas ialah middle third."],
    state: { N: 600, M: 120, L: 2.4, B: 2 },
    controls: [
      { type: "jump", label: ["Go to", "Pergi ke"], opts: [
        [["e = 0", "e = 0"], function (s) { s.M = 0; }],
        [["e = L/6", "e = L/6"], function (s) { s.M = Math.round(s.N * s.L / 6); }],
        [["Case F3", "Kes F3"], function (s) { s.N = 600; s.M = 300; s.L = 2.4; s.B = 2; }]] },
      { k: "M", type: "range", label: ["Moment M (along L)", "Moment M (sepanjang L)"], min: 0, max: 600, step: 5, unit: "kN m" },
      { k: "N", type: "range", label: ["Vertical load N", "Load menegak N"], min: 200, max: 1500, step: 10, unit: "kN" },
      { k: "L", type: "range", label: ["Length L", "Panjang L"], min: 1.5, max: 4, step: 0.1, unit: "m", d: 1 },
      { k: "B", type: "range", label: ["Width B", "Lebar B"], min: 1, max: 3, step: 0.1, unit: "m", d: 1 }
    ],
    calc: press,
    out: function (s, r) {
      var o = [{ sym: "e = M/N", v: r.e, d: 3, unit: "m", sub: "L/6 = " + fx(r.L6, 3) + " m" }];
      if (r.mode === "over") { o.push({ sym: ["Verdict", "Keputusan"], v: ["Outside the base", "Di luar tapak"], tone: "bad", sub: ["e ≥ L/2: the base overturns", "e ≥ L/2: tapak terbalik"] }); return o; }
      o.push({ sym: "p<sub>max</sub>", v: r.pmax, d: 1, unit: "kN/m²", sub: r.mode === "part" ? "2N/(B·L<sub>c</sub>)" : "(N/A)(1 + 6e/L)" });
      o.push({ sym: "p<sub>min</sub>", v: r.pmin, d: 1, unit: "kN/m²", sub: r.mode === "part" ? ["no tension: zero", "tiada tension: sifar"] : "(N/A)(1 − 6e/L)" });
      o.push(r.mode === "part"
        ? { sym: ["Contact length L<sub>c</sub> = 3(L/2 − e)", "Contact length L<sub>c</sub> = 3(L/2 − e)"], v: fx(r.Lc, 2) + " m", tone: "bad", sub: r.L3 ? [fx(s.L - r.Lc, 2) + " m lifts off; e > L/3, less than half in contact (EC7 6.5.4)", fx(s.L - r.Lc, 2) + " m terangkat; e > L/3, kurang daripada separuh bersentuhan (EC7 6.5.4)"] : [fx(s.L - r.Lc, 2) + " m of the base lifts off: e > L/6", fx(s.L - r.Lc, 2) + " m daripada tapak terangkat: e > L/6"] }
        : { sym: ["Contact length", "Contact length"], v: fx(s.L, 2) + " m", tone: "good", sub: r.mode === "tri" ? ["the whole base, at the limit: e = L/6", "seluruh tapak, pada had: e = L/6"] : ["the whole base: e ≤ L/6", "seluruh tapak: e ≤ L/6"] });
      return o;
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2, sx = Math.min((W - 76) / 4, 110), bw = s.L * sx, x0 = cx - bw / 2, x1 = cx + bw / 2, yt = 50, yb = yt + 16, xe = Math.min(cx + r.e * sx, x1 + 14);
      g.line(cx, 22, cx, yt, "mut dash"); g.rect(x0, yt, bw, yb - yt, "conc"); g.line(cx - bw / 6, yt, cx + bw / 6, yt, "gold thick");
      down(g, xe, 4, yt); g.text(xe + 9, 14, "N", "num");
      if (xe - cx > 16) { g.dim(cx, 34, xe, 34, "", "acc"); }
      g.text(Math.min(cx, xe) - 6, 38, "e = " + fx(r.e, 2) + " m", "ac sm", "e");
      if (r.mode === "over") { g.text(cx, yb + 40, g.L(["The resultant is outside the base", "Paduan berada di luar tapak"]), "bad", "m"); return; }
      var top = Math.max(r.pmax, 400), av = H - yb - 30, k = av / top, xc = x1 - r.Lc * sx;
      if (r.mode === "part") {
        g.poly([[xc, yb], [x1, yb], [x1, yb + r.pmax * k], [xc, yb]], "mdiag");
        g.line(x0, yb + 5, xc, yb + 5, "badl"); if (x0 > 46) g.text(x0 - 5, yb + 9, fx(s.L - r.Lc, 2) + " m", "bad sm", "e"); else g.text(x0, yb + 20, fx(s.L - r.Lc, 2) + " m", "bad sm");
        g.dim(xc, H - 12, x1, H - 12, "Lc = " + fx(r.Lc, 2) + " m", "mut");
      } else {
        g.poly([[x0, yb], [x1, yb], [x1, yb + r.pmax * k], [x0, yb + r.pmin * k], [x0, yb]], "mdiag");
        g.text(x0 - 5, yb + r.pmin * k + 4, fx(r.pmin, 0), "num", "e");
        g.dim(x0, H - 12, x1, H - 12, "L = " + fx(s.L, 1) + " m", "mut");
      }
      g.text(x1 + 5, yb + r.pmax * k + 4, fx(r.pmax, 0), "num");
    },
    note: function (s, r) {
      if (r.mode === "over") return ["e = " + fx(r.e, 2) + " m is at or beyond L/2 = " + fx(s.L / 2, 2) + " m: the resultant falls outside the base and nothing can balance it. Lengthen the base in the direction of the moment.", "e = " + fx(r.e, 2) + " m berada pada atau melepasi L/2 = " + fx(s.L / 2, 2) + " m: paduan jatuh di luar tapak dan tiada apa yang dapat mengimbanginya. Panjangkan tapak dalam arah moment."];
      if (r.mode === "uniform") return ["A central load: the pressure is uniform, N/A = " + fx(r.p0, 1) + " kN/m².", "Load di tengah: tekanan seragam, N/A = " + fx(r.p0, 1) + " kN/m²."];
      if (r.mode === "tri") return ["e = L/6: the resultant sits on the edge of the middle third. The pressure is a triangle over the whole length, from 2N/A = " + fx(r.pmax, 1) + " kN/m² to zero.", "e = L/6: paduan berada di tepi middle third. Tekanan berbentuk segi tiga sepanjang keseluruhan tapak, daripada 2N/A = " + fx(r.pmax, 1) + " kN/m² kepada sifar."];
      if (r.mode === "trap") return ["e is inside the middle third, so the whole base presses on the soil: p = " + fx(r.p0, 1) + "(1 ± " + fx(6 * r.e / s.L, 2) + ") = " + fx(r.pmax, 1) + " and " + fx(r.pmin, 1) + " kN/m².", "e berada di dalam middle third, maka seluruh tapak menekan tanah: p = " + fx(r.p0, 1) + "(1 ± " + fx(6 * r.e / s.L, 2) + ") = " + fx(r.pmax, 1) + " dan " + fx(r.pmin, 1) + " kN/m²."];
      return ["e is beyond L/6, and soil cannot pull: " + fx(s.L - r.Lc, 2) + " m of the base lifts off. The triangle keeps its centroid under the load, L<sub>c</sub> = 3(" + fx(s.L / 2, 2) + " − " + fx(r.e, 2) + ") = " + fx(r.Lc, 2) + " m, and p<sub>max</sub> = 2 × " + fx(s.N, 0) + "/(" + fx(s.B, 1) + " × " + fx(r.Lc, 2) + ") = " + fx(r.pmax, 1) + " kN/m².",
              "e melepasi L/6, dan tanah tidak boleh menarik: " + fx(s.L - r.Lc, 2) + " m daripada tapak terangkat. Segi tiga itu mengekalkan centroid-nya di bawah load, L<sub>c</sub> = 3(" + fx(s.L / 2, 2) + " − " + fx(r.e, 2) + ") = " + fx(r.Lc, 2) + " m, dan p<sub>max</sub> = 2 × " + fx(s.N, 0) + "/(" + fx(s.B, 1) + " × " + fx(r.Lc, 2) + ") = " + fx(r.pmax, 1) + " kN/m²."];
    }
  });

  /* ------------------------------------------------------------------ §4: the punching scan */
  var PC = 300, PFCK = 25, PCN = 40, PPHI = 12;
  function punch(s) {
    var d = s.h - PCN - PPHI, p = s.N / (s.L * s.L), l = (s.L * 1000 - PC) / 2, kk = Math.min(1 + Math.sqrt(200 / d), 2), vc = 0.035 * Math.pow(kk, 1.5) * Math.sqrt(PFCK), amax = Math.min(2 * d, l),
        at = function (a) { var u = 4 * PC + 2 * Math.PI * a, A = (PC * PC + 4 * a * PC + Math.PI * a * a) / 1e6, V = s.N - p * A, vEd = V * 1e3 / (u * d), vRd = vc * 2 * d / a; return { a: a, u: u, A: A, V: V, vEd: vEd, vRd: vRd, r: vEd / vRd }; },
        pts = [], worst = null, i, q;
    for (i = 1; i <= 400; i++) { q = at(2 * d * i / 400); if (q.a > amax + 1e-9) break; pts.push(q); if (!worst || q.r > worst.r) worst = q; }
    var sel = at(Math.min(s.ad * d, amax)), v0 = s.N * 1e3 / (4 * PC * d), vmax = 0.4 * 0.6 * (1 - PFCK / 250) * PFCK / 1.5;
    return { d: d, p: p, l: l, k: kk, vc: vc, amax: amax, pts: pts, worst: worst, sel: sel, cut: s.ad * d > amax + 1e-9, at2d: 2 * d <= l + 1e-9 ? at(2 * d) : null, v0: v0, vmax: vmax, face: v0 / vmax };
  }
  function rr(g, cx, cy, half, rad, cls) {
    var x0 = r1(cx - half), x1 = r1(cx + half), y0 = r1(cy - half), y1 = r1(cy + half), a = r1(rad), A = "A" + a + "," + a + " 0 0 1 ";
    g.path("M" + r1(x0 + a) + "," + y0 + "H" + r1(x1 - a) + A + x1 + "," + r1(y0 + a) + "V" + r1(y1 - a) + A + r1(x1 - a) + "," + y1 + "H" + r1(x0 + a) + A + x0 + "," + r1(y1 - a) + "V" + r1(y0 + a) + A + r1(x0 + a) + "," + y0 + "Z", cls);
  }
  RZMini.add("u10-punch", {
    title: ["Punching under a column base: the scan inside 2d", "Punching di bawah column base: imbasan di dalam 2d"],
    lead: ["The pad of Worked Example 10.1: 300 mm square column, C25/30, d = h − 52 mm, v<sub>Rd,c</sub> = v<sub>min</sub> (the bars do not anchor beyond the perimeter). Move the perimeter a, then the depth: where is the ratio v<sub>Ed</sub>/v<sub>Rd</sub> largest?",
           "Pad Worked Example 10.1: column segi empat sama 300 mm, C25/30, d = h − 52 mm, v<sub>Rd,c</sub> = v<sub>min</sub> (bar tidak ber-anchor melepasi perimeter). Gerakkan perimeter a, kemudian kedalaman: di manakah nisbah v<sub>Ed</sub>/v<sub>Rd</sub> paling besar?"],
    state: { ad: 2, h: 500, N: 1410, L: 3 },
    controls: [
      { k: "ad", type: "range", label: ["Perimeter at a/d", "Perimeter pada a/d"], min: 0.25, max: 2, step: 0.05, d: 2 },
      { k: "h", type: "range", label: ["Thickness h", "Ketebalan h"], min: 300, max: 800, step: 10, unit: "mm" },
      { k: "N", type: "range", label: ["Column load N<sub>Ed</sub>", "Load column N<sub>Ed</sub>"], min: 500, max: 3000, step: 10, unit: "kN" },
      { k: "L", type: "range", label: ["Side of the base L = B", "Sisi tapak L = B"], min: 2, max: 4.5, step: 0.1, unit: "m", d: 1 }
    ],
    calc: punch,
    out: function (s, r) {
      var w = r.worst, ok = w.r <= 1 + 1e-9;
      return [
        { sym: "d", v: r.d, d: 0, unit: "mm", sub: "2d = " + fx(2 * r.d, 0) + " mm; v<sub>min</sub> = " + fx(r.vc, 3) },
        { sym: "v<sub>Ed</sub>/v<sub>Rd</sub>, a = " + fx(r.sel.a / r.d, 2) + "d", v: r.sel.r, d: 2, sub: fx(r.sel.vEd, 3) + " / " + fx(r.sel.vRd, 3) + " N/mm²" },
        { sym: ["Column face", "Muka column"], v: r.face, d: 2, sub: fx(r.v0, 2) + " / " + fx(r.vmax, 2) + " N/mm²" + (r.face > 1 ? " ✗" : "") },
        { sym: ["Worst perimeter", "Perimeter paling teruk"], v: fx(w.r, 2) + (ok ? " ✓" : " ✗"), tone: ok ? "good" : "bad", sub: ok ? ["at a = " + fx(w.a / r.d, 2) + "d: the depth is enough for punching", "pada a = " + fx(w.a / r.d, 2) + "d: kedalaman mencukupi untuk punching"] : ["at a = " + fx(w.a / r.d, 2) + "d: deepen the base", "pada a = " + fx(w.a / r.d, 2) + "d: dalamkan tapak"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 224; },
    draw: function (g, s, r, W, H) {
      var ps = W < 380 ? 92 : Math.min(H - 44, 170), px = 6, py = 8, k = ps / (s.L * 1000), cx = px + ps / 2, cy = py + ps / 2, w = r.worst;
      g.rect(px, py, ps, ps, "conc");
      if (2 * r.d <= r.l) rr(g, cx, cy, (PC / 2 + 2 * r.d) * k, 2 * r.d * k, "mut dash");
      rr(g, cx, cy, (PC / 2 + r.sel.a) * k, r.sel.a * k, "block"); g.rect(cx - PC * k / 2, cy - PC * k / 2, PC * k, PC * k, "colbox");
      g.text(px, py + ps + 15, "a = " + fx(r.sel.a, 0) + " mm", "ac sm"); g.text(px, py + ps + 29, "u = " + fx(r.sel.u, 0) + " mm", "mu sm");
      var l = px + ps + 38, rt = 14, t = 14, b = 34, top = Math.max(1.3, w.r * 1.15), X = function (v) { return l + (W - l - rt) * v / 2; }, Y = function (v) { return H - b - (H - t - b) * Math.min(v, top) / top; }, v;
      for (v = 0; v <= 4; v++) { g.line(X(v / 2), t, X(v / 2), H - b, "grid"); g.text(X(v / 2), H - b + 15, (v / 2).toFixed(1), "mu sm", "m"); }
      for (v = 0; v <= top; v += 0.5) { g.line(l, Y(v), W - rt, Y(v), "grid"); g.text(l - 6, Y(v) + 4, v.toFixed(1), "mu sm", "e"); }
      g.line(l, Y(1), W - rt, Y(1), "badl dash"); g.text(W - rt, Y(1) - 5, g.L(["limit 1.0", "had 1.0"]), "bad sm", "e");
      g.text(W - rt, H - 5, "a/d", "mu sm", "e"); g.text(l + 4, t + 10, "vEd/vRd", "mu sm");
      g.poly(r.pts.map(function (q) { return [X(q.a / r.d), Y(q.r)]; }), "acc");
      g.circle(X(w.a / r.d), Y(w.r), 5.5, w.r <= 1 ? "dotgood" : "dotbad");
      g.circle(X(r.sel.a / r.d), Y(r.sel.r), 6.5, "dotgold");
      g.text(Math.min(X(r.sel.a / r.d), W - rt - 30), Math.max(Y(r.sel.r) + 20, t + 26), fx(r.sel.r, 2), "num", "m");
    },
    note: function (s, r) {
      var w = r.worst, en, ms;
      en = "At a = " + fx(r.sel.a / r.d, 2) + "d the perimeter is " + fx(r.sel.u, 0) + " mm long and the soil inside it takes " + fx(r.p * r.sel.A, 0) + " of the " + fx(s.N, 0) + " kN straight back, so V<sub>Ed,red</sub> = " + fx(r.sel.V, 0) + " kN; the resistance there is v<sub>min</sub> × 2d/a = " + fx(r.sel.vRd, 3) + " N/mm².";
      ms = "Pada a = " + fx(r.sel.a / r.d, 2) + "d, perimeter sepanjang " + fx(r.sel.u, 0) + " mm dan tanah di dalamnya memikul terus " + fx(r.p * r.sel.A, 0) + " daripada " + fx(s.N, 0) + " kN, maka V<sub>Ed,red</sub> = " + fx(r.sel.V, 0) + " kN; rintangan di situ ialah v<sub>min</sub> × 2d/a = " + fx(r.sel.vRd, 3) + " N/mm².";
      if (r.cut) { en += " The perimeter asked for would cross the edge of the base, so it stops at a = " + fx(r.amax, 0) + " mm."; ms += " Perimeter yang diminta akan melintasi tepi tapak, maka ia berhenti pada a = " + fx(r.amax, 0) + " mm."; }
      en += " The worst ratio, " + fx(w.r, 2) + ", is at a = " + fx(w.a / r.d, 2) + "d" + (r.at2d ? ", not at 2d (" + fx(r.at2d.r, 2) + ")." : ".");
      ms += " Nisbah paling teruk, " + fx(w.r, 2) + ", berlaku pada a = " + fx(w.a / r.d, 2) + "d" + (r.at2d ? ", bukan pada 2d (" + fx(r.at2d.r, 2) + ")." : ".");
      return [en, ms];
    }
  });

  /* ------------------------------------------------------------------ §5: the combined footing */
  function comb(s) {
    var S = s.NA + s.NB, xbar = s.NB * s.s / S, a = s.L / 2 - xbar, b = s.L - a - s.s, w = S / s.L, x0 = s.NA / w,
        M = function (x) { return w * x * x / 2 - (x > a ? s.NA * (x - a) : 0) - (x > a + s.s ? s.NB * (x - a - s.s) : 0); },
        r = { S: S, xbar: xbar, a: a, b: b, w: w, x0: x0, M: M, ok: a >= -1e-9 && b >= -1e-9 };
    if (!r.ok) return r;
    r.MA = w * a * a / 2; r.MB = w * b * b / 2;
    r.mid = x0 >= a && x0 <= a + s.s; r.Mhog = r.mid ? M(x0) : Math.min(r.MA, r.MB);
    return r;
  }
  RZMini.add("u10-comb", {
    title: ["Combined footing: an upside-down beam", "Combined footing: beam yang diterbalikkan"],
    lead: ["App case F6 (ultimate loads): the base is centred under the resultant R, so the upward load w is uniform. The moment M (kN m) is drawn on the tension side. Change the column loads, the spacing and the length: where does the base need top bars?",
           "Kes app F6 (ultimate load): tapak dipusatkan di bawah paduan R, maka load ke atas w adalah seragam. Moment M (kN m) dilukis pada bahagian tension. Ubah load column, jarak dan panjang: di manakah tapak memerlukan bar atas?"],
    state: { NA: 1610, NB: 1950, s: 3.4, L: 6 },
    controls: [
      { k: "NA", type: "range", label: ["Column A, N<sub>A</sub>", "Column A, N<sub>A</sub>"], min: 500, max: 3000, step: 10, unit: "kN" },
      { k: "NB", type: "range", label: ["Column B, N<sub>B</sub>", "Column B, N<sub>B</sub>"], min: 500, max: 3000, step: 10, unit: "kN" },
      { k: "s", type: "range", label: ["Spacing s", "Jarak s"], min: 2, max: 5, step: 0.1, unit: "m", d: 1 },
      { k: "L", type: "range", label: ["Length of the base L", "Panjang tapak L"], min: 4, max: 9, step: 0.1, unit: "m", d: 1 }
    ],
    calc: comb,
    out: function (s, r) {
      var o = [{ sym: "x̄", v: r.xbar, d: 2, unit: "m", sub: ["N<sub>B</sub>s/(N<sub>A</sub> + N<sub>B</sub>), from A", "N<sub>B</sub>s/(N<sub>A</sub> + N<sub>B</sub>), dari A"] }];
      if (!r.ok) { o.push({ sym: ["Base", "Tapak"], v: ["Too short", "Terlalu pendek"], tone: "bad", sub: r.a < 0 ? ["centred under R, it stops short of column A", "dipusatkan di bawah R, ia tidak sampai ke column A"] : ["centred under R, it stops short of column B", "dipusatkan di bawah R, ia tidak sampai ke column B"] }); return o; }
      o.push({ sym: "w", v: r.w, d: 1, unit: "kN/m", sub: "(N<sub>A</sub> + N<sub>B</sub>)/L" });
      o.push({ sym: ["Under A · under B", "Di bawah A · di bawah B"], v: fx(r.MA, 0) + " · " + fx(r.MB, 0), unit: "kN m", sub: ["bottom bars", "bar bawah"] });
      o.push(r.mid && r.Mhog < 0
        ? { sym: ["Hogging between the columns", "Hogging di antara column"], v: fx(r.Mhog, 1) + " kN m", tone: "bad", sub: ["top bars; V = 0 at x<sub>0</sub> = N<sub>A</sub>/w = " + fx(r.x0, 2) + " m", "bar atas; V = 0 pada x<sub>0</sub> = N<sub>A</sub>/w = " + fx(r.x0, 2) + " m"] }
        : { sym: ["Between the columns", "Di antara column"], v: ["No hogging", "Tiada hogging"], tone: "good", sub: ["the cantilevers balance the span", "cantilever mengimbangi span"] });
      return o;
    },
    height: function (W) { return W < 380 ? 240 : 258; },
    draw: function (g, s, r, W, H) {
      var m = 18, X = function (x) { return m + (W - 2 * m) * x / s.L; }, yb = 42, xa = X(Math.max(r.a, 0)), xb = X(Math.min(r.a + s.s, s.L)), i, pts = [], yd = 90;
      g.rect(m, yb, W - 2 * m, 12, "conc");
      if (!r.ok) { g.text(W / 2, 110, g.L(["Lengthen the base: a column is off it", "Panjangkan tapak: satu column berada di luarnya"]), "bad", "m"); g.line(W / 2, 12, W / 2, yb, "gold dash"); g.text(W / 2 + 6, 24, "R", "mu sm"); return; }
      g.rect(xa - 7, yb - 14, 14, 14, "colbox"); g.rect(xb - 7, yb - 14, 14, 14, "colbox");
      down(g, xa, 4, yb - 14); down(g, xb, 4, yb - 14);
      if (xb - xa > 150) { g.text(xa + 9, 14, "A: " + fx(s.NA, 0), "num"); g.text(xb - 9, 14, "B: " + fx(s.NB, 0), "num", "e"); } else { g.text(xa - 9, 14, "A", "num", "e"); g.text(xb + 9, 14, "B", "num"); }
      g.line(W / 2, 12, W / 2, yb, "gold dash"); g.text(W / 2 + 6, 24, "R", "mu sm");
      ups(g, m, W - m, yb + 12, yb + 26, "mut");
      g.dim(m, yd, xa, yd, r.a > 0.55 ? fx(r.a, 2) : "", "mut"); g.dim(xa, yd, xb, yd, fx(s.s, 2) + " m", "mut"); g.dim(xb, yd, W - m, yd, r.b > 0.55 ? fx(r.b, 2) : "", "mut");
      var top = Math.max(r.MA, r.MB, 1), bot = Math.min(r.Mhog, 0), y1 = yd + 26, y2 = H - 18, sc = (y2 - y1) / (top - bot), y0 = y1 - bot * sc, Y = function (v) { return y0 + v * sc; };
      pts.push([m, y0]); for (i = 0; i <= 120; i++) pts.push([X(s.L * i / 120), Y(r.M(s.L * i / 120))]);
      [r.a, r.a + s.s].forEach(function (x) { pts.push([X(x), Y(r.M(x))]); });
      pts.sort(function (p, q) { return p[0] - q[0]; }); pts.push([W - m, y0]);
      g.poly(pts, "mdiag"); g.line(m, y0, W - m, y0, "ink thin"); g.text(3, y0 + 4, "M", "mu sm");
      g.text(xa, Y(r.MA) + 14, fx(r.MA, 0), "num", "m"); g.text(xb, Y(r.MB) + 14, fx(r.MB, 0), "num", "m");
      if (r.mid && r.Mhog < 0) { g.circle(X(r.x0), Y(r.Mhog), 4.5, "dotbad"); g.text(X(r.x0), Y(r.Mhog) - 8, fx(r.Mhog, 1), "bad", "m"); }
    },
    note: function (s, r) {
      if (!r.ok) return ["The base is centred on the resultant, " + fx(r.xbar, 2) + " m from A, so with L = " + fx(s.L, 1) + " m it would end " + fx(Math.abs(r.a < 0 ? r.a : r.b), 2) + " m before column " + (r.a < 0 ? "A" : "B") + ". Lengthen it; when a boundary stops that, the base becomes a trapezoid or a strap footing (Unit 11).",
                         "Tapak dipusatkan pada paduan, " + fx(r.xbar, 2) + " m dari A, maka dengan L = " + fx(s.L, 1) + " m ia akan berakhir " + fx(Math.abs(r.a < 0 ? r.a : r.b), 2) + " m sebelum column " + (r.a < 0 ? "A" : "B") + ". Panjangkan tapak; jika sempadan menghalangnya, tapak menjadi trapezoid atau strap footing (Unit 11)."];
      if (r.mid && r.Mhog < 0) return ["Between the columns the upward load bends the base upward: the shear is zero at x<sub>0</sub> = " + fx(s.NA, 0) + "/" + fx(r.w, 1) + " = " + fx(r.x0, 2) + " m from the left end, and there M = " + fx(r.Mhog, 1) + " kN m with the top in tension. Under the columns the bottom is in tension. The moments shown are at the centre lines; the design takes them at the column faces.",
                                       "Di antara column, load ke atas melenturkan tapak ke atas: shear sifar pada x<sub>0</sub> = " + fx(s.NA, 0) + "/" + fx(r.w, 1) + " = " + fx(r.x0, 2) + " m dari hujung kiri, dan di situ M = " + fx(r.Mhog, 1) + " kN m dengan bahagian atas tegang. Di bawah column, bahagian bawah yang tegang. Moment yang ditunjukkan adalah pada centre line; design mengambilnya di muka column."];
      return ["The cantilevers are long enough to balance the span: the moment stays positive between the columns, so the bottom is in tension along the whole base. Shorten the base or widen the spacing and the hogging returns.",
              "Cantilever cukup panjang untuk mengimbangi span: moment kekal positif di antara column, maka bahagian bawah tegang sepanjang tapak. Pendekkan tapak atau besarkan jarak, dan hogging akan kembali."];
    }
  });

  /* ------------------------------------------------------------------ §6: the strip footing */
  var ST = 0.23, SH = 0.35, SD = 0.294, SQ = 150, SK = 1 + Math.sqrt(200 / 294), SVR = 0.035 * Math.pow(SK, 1.5) * 5 * 294;
  RZMini.add("u10-strip", {
    title: ["Strip footing: one metre of wall", "Strip footing: satu meter dinding"],
    lead: ["App case F5: a 230 mm wall on a strip 350 mm thick (d = 294 mm, C25/30), q<sub>all</sub> = 150 kN/m². Change the loads, the width and the wall: watch the bending section and the cantilever l.",
           "Kes app F5: dinding 230 mm di atas strip setebal 350 mm (d = 294 mm, C25/30), q<sub>all</sub> = 150 kN/m². Ubah load, lebar dan dinding: perhatikan bending section dan cantilever l."],
    state: { Gk: 120, Qk: 60, B: 1.4, wall: "masonry" },
    controls: [
      { k: "wall", type: "seg", label: ["Wall", "Dinding"], opts: [["masonry", ["Masonry", "Masonry"]], ["concrete", ["Concrete", "Concrete"]]] },
      { k: "B", type: "range", label: ["Width B", "Lebar B"], min: 0.6, max: 2.5, step: 0.05, unit: "m", d: 2 },
      { k: "Gk", type: "range", label: ["Permanent load G<sub>k</sub>", "Permanent load G<sub>k</sub>"], min: 50, max: 300, step: 5, unit: "kN/m" },
      { k: "Qk", type: "range", label: ["Variable load Q<sub>k</sub>", "Variable load Q<sub>k</sub>"], min: 20, max: 200, step: 5, unit: "kN/m" }
    ],
    calc: function (s) {
      var S = s.Gk + s.Qk, Wt = 25 * s.B * SH, p = (S + Wt) / s.B, NEd = 1.35 * s.Gk + 1.5 * s.Qk, pEd = NEd / s.B, l = (s.B - ST) / 2 + (s.wall === "masonry" ? ST / 4 : 0) + 1e-9, lv = Math.max(l - SD, 0);
      return { S: S, Wt: Wt, p: p, ok: p <= SQ + 1e-9, NEd: NEd, pEd: pEd, l: l, M: pEd * l * l / 2, lv: lv, V: pEd * lv, VR: SVR };
    },
    out: function (s, r) {
      return [
        { sym: "p<sub>Ed</sub>", v: r.pEd, d: 1, unit: "kN/m²", sub: fx(r.NEd, 0) + "/" + fx(s.B, 2) },
        { sym: "l", v: r.l, d: 3, unit: "m", sub: s.wall === "masonry" ? "(B − t)/2 + t/4" : "(B − t)/2" },
        { sym: "M<sub>Ed</sub> = p<sub>Ed</sub>l²/2", v: r.M, d: 1, unit: "kN m/m" },
        { sym: "V<sub>Ed</sub>", v: r.V, d: 0, unit: "kN/m", sub: (r.V <= SVR ? "≤ " : "> ") + "V<sub>Rd,c</sub> = " + fx(SVR, 0) + (r.V <= SVR ? " ✓" : " ✗") },
        { sym: ["Service pressure p", "Service pressure p"], v: fx(r.p, 1) + " kN/m²", tone: r.ok ? "good" : "bad", sub: r.ok ? ["≤ q<sub>all</sub> = 150 kN/m²: the width is enough", "≤ q<sub>all</sub> = 150 kN/m²: lebar mencukupi"] : ["> q<sub>all</sub> = 150 kN/m²: widen the strip", "> q<sub>all</sub> = 150 kN/m²: lebarkan strip"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 220; },
    draw: function (g, s, r, W, H) {
      var sx = Math.min((W - 30) / 2.5, 150), cx = W / 2, bw = s.B * sx, x0 = cx - bw / 2, x1 = cx + bw / 2, tw = ST * sx, yt = 56, bh = SH * sx * 0.8, yb = yt + bh, i,
          xs = cx + tw / 2 - (s.wall === "masonry" ? tw / 4 : 0), xd = xs + SD * sx, av = H - yb - 56, ph = Math.min(av, av * r.pEd / 400);
      g.rect(cx - tw / 2, 6, tw, yt - 6, "colbox");
      if (s.wall === "masonry") for (i = 1; i < 5; i++) g.line(cx - tw / 2, 6 + (yt - 6) * i / 5, cx + tw / 2, 6 + (yt - 6) * i / 5, "mut");
      g.text(cx - tw / 2 - 8, 22, fx(r.NEd, 0) + " kN/m", "num", "e"); g.text(cx - tw / 2 - 8, 37, "t = 230", "mu sm", "e");
      g.rect(x0, yt, bw, bh, "conc");
      g.rect(x0, yb, bw, ph, "block"); ups(g, x0, x1, yb, yb + ph, "mut");
      g.line(xs, yt - 12, xs, H - 34, "acc dash"); g.text(cx + tw / 2 + 6, yt - 16, g.L(["bending section", "bending section"]), "ac sm");
      if (xd < x1 - 2) { g.line(xd, yt - 2, xd, yb + 4, "gold dash thick"); g.text(xd + 4, yt + bh / 2 + 4, "d", "mu sm"); }
      g.dim(xs, H - 34, x1, H - 34, "l = " + fx(r.l, 3) + " m", "acc"); g.dim(x0, H - 10, x1, H - 10, "B = " + fx(s.B, 2) + " m", "mut");
    },
    note: function (s, r) {
      var a = s.wall === "masonry"
        ? ["A masonry wall is less rigid than the footing, so the bending section is taken halfway between the wall face and the centre line: l = (" + fx(s.B, 2) + " − 0.23)/2 + 0.23/4 = " + fx(r.l, 3) + " m.", "Dinding masonry kurang tegar berbanding footing, maka bending section diambil di pertengahan antara muka dinding dengan centre line: l = (" + fx(s.B, 2) + " − 0.23)/2 + 0.23/4 = " + fx(r.l, 3) + " m."]
        : ["A concrete wall is rigid, so the bending section is at its face: l = (" + fx(s.B, 2) + " − 0.23)/2 = " + fx(r.l, 3) + " m.", "Dinding concrete adalah tegar, maka bending section berada di mukanya: l = (" + fx(s.B, 2) + " − 0.23)/2 = " + fx(r.l, 3) + " m."];
      return [a[0] + " M<sub>Ed</sub> = " + fx(r.pEd, 1) + " × " + fx(r.l, 3) + "²/2 = " + fx(r.M, 1) + " kN m per metre; the shear is taken at d beyond the same section, " + fx(r.pEd, 1) + " × " + fx(r.lv, 3) + " = " + fx(r.V, 0) + " kN/m. A line load has no punching perimeter.",
              a[1] + " M<sub>Ed</sub> = " + fx(r.pEd, 1) + " × " + fx(r.l, 3) + "²/2 = " + fx(r.M, 1) + " kN m per meter; shear diambil pada d melepasi section yang sama, " + fx(r.pEd, 1) + " × " + fx(r.lv, 3) + " = " + fx(r.V, 0) + " kN/m. Line load tidak mempunyai punching perimeter."];
    }
  });
})();
