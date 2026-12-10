/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 11 (Foundations II: strap and trapezoidal footings, pile groups), one per section:
     u11-edge   §1  a pad built flush with the boundary: e, the contact length and p_max against q_all
     u11-strap  §2  the strap as a lever, service loads: e, R_A, R_B and the sizes B_A, S_B     (Eqs (11.1) to (11.3))
     u11-sfbm   §3  the strap beam at the ultimate limit state: shear force and bending moment  (Eqs (11.4), (11.5))
     u11-trap   §4  the trapezoid whose centroid sits on the resultant: b1 and b2               (Eq. (11.7))
     u11-npile  §5  number of piles, the group, the spacing and the cap                         (Eqs (11.8), (11.9))
     u11-pmom   §6  pile loads under a moment                                                   (Eq. (11.10))
   The framework is ../../shared/mini.js. Starting values: Worked Example 11.1 (§1 to §3), app case F8 (§4), Faded
   Example 11.2 with its assumed cap weight (§5), the figure of §6 (six piles, N = 3000 kN, M = 360 kN m).
   web/functest_mini.cjs checks the numbers against the notes and the Foundation Lab (pCalc, tCalc, gCalc).

   Kept simple on purpose, and said on the page: §2 and §3 keep the 300 mm columns and the 300 x 900 strap of the
   example; §3 keeps column B (2437.5 kN) and footing B (2.95 m); §5 gives the bounding size of the cap for the
   three- and five-pile groups, whose real caps are shaped. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function down(g, x, y0, y1, cls) { g.line(x, y0, x, y1 - 2, cls || "ink thick"); g.poly([[x - 5, y1 - 9], [x, y1 - 1], [x + 5, y1 - 9]], cls ? cls.replace(" thick", "") : "ink"); }
  function up(g, x, yTail, yTip, cls) { g.line(x, yTail, x, yTip + 2, cls || "acc"); g.poly([[x - 5, yTip + 9], [x, yTip + 1], [x + 5, yTip + 9]], cls || "acc"); }
  function uniV(x, a, b) { return Math.max(0, Math.min(x, b) - a); }
  function uniM(x, a, b) { if (x <= a) return 0; if (x <= b) return (x - a) * (x - a) / 2; return (b - a) * (x - (a + b) / 2); }

  /* ------------------------------------------------------------------ §1: the pad flush with the boundary */
  var EQ = 200, EC = 0.15;
  RZMini.add("u11-edge", {
    title: ["A pad flush with the boundary", "Pad yang rapat dengan sempadan"],
    lead: ["Column A of Worked Example 11.1 on its own pad, 0.15 m from the boundary; q<sub>all</sub> = 200 kN/m². Lengthen the pad, then widen it: does the pressure come down to q<sub>all</sub>?",
           "Column A Worked Example 11.1 di atas pad-nya sendiri, 0.15 m dari sempadan; q<sub>all</sub> = 200 kN/m². Panjangkan pad, kemudian lebarkannya: adakah tekanan turun kepada q<sub>all</sub>?"],
    state: { L: 2, B: 3.5, N: 1075 },
    controls: [
      { k: "L", type: "range", label: ["Length of the pad L (away from the boundary)", "Panjang pad L (menjauhi sempadan)"], min: 1, max: 4, step: 0.1, unit: "m", d: 1 },
      { k: "B", type: "range", label: ["Width B (along the boundary)", "Lebar B (sepanjang sempadan)"], min: 1.5, max: 6, step: 0.1, unit: "m", d: 1 },
      { k: "N", type: "range", label: ["Column load N (service)", "Load column N (service)"], min: 300, max: 2000, step: 25, unit: "kN" }
    ],
    calc: function (s) { var e = s.L / 2 - EC, Lc = 3 * (s.L / 2 - e), pmax = 2 * s.N / (s.B * Lc); return { e: e, Lc: Lc, pmax: pmax, ratio: pmax / EQ, Bneed: 2 * s.N / (EQ * Lc) }; },
    out: function (s, r) {
      return [
        { sym: "e = L/2 − 0.15", v: r.e, d: 2, unit: "m", sub: "L/6 = " + fx(s.L / 6, 2) + ", L/3 = " + fx(s.L / 3, 2) + " m" },
        { sym: "L<sub>c</sub> = 3(L/2 − e)", v: r.Lc, d: 2, unit: "m", sub: [fx(s.L - r.Lc, 2) + " m lifts off", fx(s.L - r.Lc, 2) + " m terangkat"] },
        { sym: "p<sub>max</sub> = 2N/(B·L<sub>c</sub>)", v: fx(r.pmax, 0) + " kN/m²", tone: r.ratio <= 1 ? "good" : "bad", sub: r.ratio <= 1 ? ["≤ q<sub>all</sub> = 200 kN/m²", "≤ q<sub>all</sub> = 200 kN/m²"] : [fx(r.ratio, 1) + " times q<sub>all</sub> = 200 kN/m²", fx(r.ratio, 1) + " kali q<sub>all</sub> = 200 kN/m²"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 210; },
    draw: function (g, s, r, W, H) {
      var x0 = 30, sx = Math.min((W - 60) / 4, 110), x1 = x0 + s.L * sx, xc = x0 + EC * sx, xm = (x0 + x1) / 2, yt = 52, yb = 66, cw = Math.max(0.3 * sx, 8), hm = H - yb - 36, xl = x0 + r.Lc * sx, yq = yb + hm * Math.min(EQ / r.pmax, 1);
      g.line(x0, 20, x0, H - 20, "badl dash"); g.text(2, H - 5, g.L(["boundary", "sempadan"]), "bad sm");
      g.rect(x0, yt, s.L * sx, yb - yt, "conc"); g.rect(x0, 28, cw, yt - 28, "colbox"); down(g, xc, 4, 28); g.text(xc + 10, 14, "N = " + fx(s.N, 0) + " kN", "num");
      g.line(xm, 36, xm, yt, "mut dash"); if (xm - xc > 18) g.dim(xc, 42, xm, 42, "", "acc"); g.text(xm + 6, 46, "e = " + fx(r.e, 2) + " m", "ac sm");
      g.poly([[x0, yb], [xl, yb], [x0, yb + hm], [x0, yb]], "mdiag"); g.line(xl, yb + 5, x1, yb + 5, "badl");
      g.text(x0 + 10, yb + hm + 2, "p_max = " + fx(r.pmax, 0), "num");
      g.line(x0, yq, x1, yq, "gold dash thick"); g.text(x1, yq + 14, "q_all = 200", "mu sm", "e");
      g.dim(x0, H - 22, xl, H - 22, "", "mut"); g.text(xl + 8, H - 18, "Lc = " + fx(r.Lc, 2) + " m", "mu sm");
    },
    note: function (s, r) {
      return r.ratio <= 1
        ? ["Only an extreme width brings the pressure down: " + fx(s.B, 1) + " m of pad along the boundary for one column, bearing on a strip 0.45 m wide. The pad still tilts. A strap or a combined footing is the answer, not a wider pad.",
           "Hanya lebar yang melampau dapat menurunkan tekanan: pad selebar " + fx(s.B, 1) + " m sepanjang sempadan untuk satu column, menekan pada jalur selebar 0.45 m. Pad itu masih condong. Penyelesaiannya ialah strap atau combined footing, bukan pad yang lebih lebar."]
        : ["The contact length does not depend on L: the triangle keeps its centroid under the column, so L<sub>c</sub> = 3 × 0.15 = 0.45 m whatever the length. A longer pad only lifts off more. With this load the width would have to be " + fx(r.Bneed, 1) + " m to reach q<sub>all</sub>.",
           "Contact length tidak bergantung pada L: segi tiga mengekalkan centroid-nya di bawah column, maka L<sub>c</sub> = 3 × 0.15 = 0.45 m walau berapa pun panjangnya. Pad yang lebih panjang hanya terangkat lebih banyak. Dengan load ini, lebar perlu mencapai " + fx(r.Bneed, 1) + " m untuk sampai kepada q<sub>all</sub>."];
    }
  });

  /* ------------------------------------------------------------------ §2: the strap as a lever (service) */
  var CA = 0.3, CB = 0.3, BS = 0.3, HS = 0.9, SQ = 200;
  function strap(s) {
    var Ls = s.L - CA / 2 - CB / 2, e = s.LA / 2 - CA / 2, lev = s.L - e, WR = 25 * BS * HS * Ls, xR = Ls / 2 + CB / 2, Mm = (s.NA * s.L + WR * xR) / lev,
        RA = 0.1 * s.NA + Mm, RB = 1.1 * (s.NA + s.NB) + WR - RA;
    return { e: e, lev: lev, WR: WR, RA: RA, RB: RB, BA: RA / (SQ * s.LA), SB: Math.sqrt(Math.max(RB, 0) / SQ), gain: RA / (1.1 * s.NA) };
  }
  RZMini.add("u11-strap", {
    title: ["The strap as a lever: R<sub>A</sub> and R<sub>B</sub>", "Strap sebagai tuil: R<sub>A</sub> dan R<sub>B</sub>"],
    lead: ["Worked Example 11.1, service loads, footing weights taken as 10 % of the column loads, q<sub>all</sub> = 200 kN/m². Change the length of footing A and the spacing: which way does each reaction move?",
           "Worked Example 11.1, service load, berat footing diambil 10 % daripada load column, q<sub>all</sub> = 200 kN/m². Ubah panjang footing A dan jarak column: ke arah manakah setiap reaction berubah?"],
    state: { LA: 2, L: 6, NA: 1075, NB: 1725 },
    controls: [
      { k: "LA", type: "range", label: ["Length of footing A, L<sub>A</sub>", "Panjang footing A, L<sub>A</sub>"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "L", type: "range", label: ["Column spacing L", "Jarak column L"], min: 5, max: 9, step: 0.1, unit: "m", d: 1 },
      { k: "NA", type: "range", label: ["Column A, N<sub>A</sub>", "Column A, N<sub>A</sub>"], min: 400, max: 2000, step: 25, unit: "kN" },
      { k: "NB", type: "range", label: ["Column B, N<sub>B</sub>", "Column B, N<sub>B</sub>"], min: 100, max: 2500, step: 25, unit: "kN" }
    ],
    calc: strap,
    out: function (s, r) {
      var up0 = r.RB > 0;
      return [
        { sym: "e = L<sub>A</sub>/2 − c<sub>A</sub>/2", v: r.e, d: 2, unit: "m", sub: "L − e = " + fx(r.lev, 2) + " m" },
        { sym: "R<sub>A</sub>", v: r.RA, d: 1, unit: "kN", sub: [fx(100 * (r.gain - 1), 0) + " % above N<sub>A</sub> + W<sub>A</sub>", fx(100 * (r.gain - 1), 0) + " % melebihi N<sub>A</sub> + W<sub>A</sub>"] },
        { sym: "B<sub>A</sub> · S<sub>B</sub>", v: fx(r.BA, 2) + " · " + fx(r.SB, 2), unit: "m", sub: "R<sub>A</sub>/(q<sub>all</sub>L<sub>A</sub>) · √(R<sub>B</sub>/q<sub>all</sub>)" },
        { sym: "R<sub>B</sub>", v: fx(r.RB, 1) + " kN", tone: up0 ? "good" : "bad", sub: up0 ? ["positive: column B holds the strap down", "positif: column B menahan strap ke bawah"] : ["not positive: the strap would lift column B", "tidak positif: strap akan mengangkat column B"] }
      ];
    },
    height: function (W) { return W < 380 ? 168 : 178; },
    draw: function (g, s, r, W, H) {
      var sx = (W - 28) / 11.8, X = function (x) { return 14 + sx * x; }, xa = X(CA / 2), xb = X(CA / 2 + s.L), xf = X(s.LA / 2), cw = Math.max(CA * sx, 7), sb = Math.max(r.SB, 0.6), bl = Math.max(xb - sb * sx / 2, X(s.LA) + 2), br = Math.min(xb + sb * sx / 2, W - 3);
      g.line(X(0), 4, X(0), 112, "badl dash");
      g.rect(X(0), 60, s.LA * sx, 16, "conc"); g.rect(bl, 60, br - bl, 16, "conc"); g.rect(X(0), 50, xb + cw / 2 - X(0), 10, "colbox");
      g.rect(xa - cw / 2, 38, cw, 12, "colbox"); g.rect(xb - cw / 2, 38, cw, 12, "colbox");
      down(g, xa, 6, 38); down(g, xb, 6, 38); g.text(xa + 9, 16, fx(s.NA, 0), "num"); g.text(xb - 9, 16, fx(s.NB, 0), "num", "e");
      g.line(xf, 26, xf, 78, "gold dash"); if (xf - xa > 12) g.dim(xa, 30, xf, 30, "", "acc"); g.text(xf + 6, 34, "e = " + fx(r.e, 2) + " m", "ac sm");
      up(g, xf, 106, 78); up(g, xb, 106, 78, r.RB > 0 ? "acc" : "badl");
      g.text(Math.max(xf, 46), 121, "R_A = " + fx(r.RA, 0), "ac", "m"); g.text(Math.min(xb, W - 50), 121, "R_B = " + fx(r.RB, 0), r.RB > 0 ? "ac" : "bad", "m");
      g.dim(xa, H - 10, xb, H - 10, "L = " + fx(s.L, 1) + " m", "mut");
    },
    note: function (s, r) {
      return r.RB > 0
        ? ["Moments about column B: the reaction under footing A acts e = " + fx(r.e, 2) + " m inside column A, so it must be larger than the load above it: R<sub>A</sub> = " + fx(r.RA, 1) + " kN, " + fx(100 * (r.gain - 1), 0) + " % more than N<sub>A</sub> + W<sub>A</sub>. Column B gives up the difference. A longer footing A raises e and R<sub>A</sub>; a longer spacing lowers R<sub>A</sub>.",
           "Moment pada column B: reaction di bawah footing A bertindak e = " + fx(r.e, 2) + " m ke dalam dari column A, maka ia mesti lebih besar daripada load di atasnya: R<sub>A</sub> = " + fx(r.RA, 1) + " kN, " + fx(100 * (r.gain - 1), 0) + " % lebih daripada N<sub>A</sub> + W<sub>A</sub>. Column B melepaskan perbezaan itu. Footing A yang lebih panjang menaikkan e dan R<sub>A</sub>; jarak column yang lebih besar menurunkan R<sub>A</sub>."]
        : ["Column B is too light for this lever: R<sub>B</sub> is not positive, so the strap would lift column B off its footing. Shorten footing A, move column B further away, or use another foundation.",
           "Column B terlalu ringan untuk tuil ini: R<sub>B</sub> tidak positif, maka strap akan mengangkat column B daripada footing-nya. Pendekkan footing A, jauhkan column B, atau gunakan foundation lain."];
    }
  });

  /* ------------------------------------------------------------------ §3: the strap beam at the ultimate limit state */
  var NBU = 2437.5, SBF = 2.95;
  function sfbm(s) {
    var R = {}, Ls = s.L - CA / 2 - CB / 2; R.e = s.LA / 2 - CA / 2; R.lev = s.L - R.e;
    R.WRu = 1.35 * 25 * BS * HS * Ls; R.xR = Ls / 2 + CB / 2; R.RAu = (s.NA * s.L + R.WRu * R.xR) / R.lev; R.RBu = s.NA + NBU + R.WRu - R.RAu;
    R.wA = R.RAu / s.LA; R.wB = R.RBu / SBF; R.wr = R.WRu / Ls; R.xa = CA / 2; R.fa = CA; R.xb = CA / 2 + s.L; R.fb = R.xb - CB / 2; R.b0 = R.xb - SBF / 2; R.b1 = R.xb + SBF / 2;
    R.V = function (x) { return R.wA * uniV(x, 0, s.LA) + R.wB * uniV(x, R.b0, R.b1) - R.wr * uniV(x, R.fa, R.fb) - (x > R.xa ? s.NA : 0) - (x > R.xb ? NBU : 0); };
    R.M = function (x) { return R.wA * uniM(x, 0, s.LA) + R.wB * uniM(x, R.b0, R.b1) - R.wr * uniM(x, R.fa, R.fb) - s.NA * Math.max(0, x - R.xa) - NBU * Math.max(0, x - R.xb); };
    R.x0 = (s.NA - R.wr * R.fa) / (R.wA - R.wr); R.Mmax = R.M(R.x0); R.Vface = R.V(R.fa); R.Vmid = R.V(s.LA);
    return R;
  }
  RZMini.add("u11-sfbm", {
    title: ["The strap beam: shear force and bending moment", "Strap beam: shear force dan bending moment"],
    lead: ["Worked Example 11.1 at the ultimate limit state (column B 2437.5 kN and footing B 2.95 m kept). The moment is drawn on the tension side. Change column A, the length of footing A and the spacing.",
           "Worked Example 11.1 pada ultimate limit state (column B 2437.5 kN dan footing B 2.95 m dikekalkan). Moment dilukis pada bahagian tension. Ubah column A, panjang footing A dan jarak column."],
    state: { view: "M", NA: 1492.5, LA: 2, L: 6 },
    controls: [
      { k: "view", type: "seg", label: ["Diagram", "Rajah"], opts: [["M", ["Bending moment", "Bending moment"]], ["V", ["Shear force", "Shear force"]]] },
      { k: "NA", type: "range", label: ["Column A, N<sub>A,Ed</sub>", "Column A, N<sub>A,Ed</sub>"], min: 800, max: 2500, step: 2.5, unit: "kN", d: 1 },
      { k: "LA", type: "range", label: ["Length of footing A, L<sub>A</sub>", "Panjang footing A, L<sub>A</sub>"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "L", type: "range", label: ["Column spacing L", "Jarak column L"], min: 5, max: 9, step: 0.1, unit: "m", d: 1 }
    ],
    calc: sfbm,
    out: function (s, r) {
      return [
        { sym: "w<sub>A</sub> = R<sub>A,Ed</sub>/L<sub>A</sub>", v: r.wA, d: 1, unit: "kN/m", sub: fx(r.RAu, 1) + "/" + fx(s.LA, 1) },
        { sym: ["V at the face of A", "V di muka A"], v: r.Vface, d: 0, unit: "kN", sub: ["between the footings: " + fx(r.Vmid, 0) + " kN", "di antara footing: " + fx(r.Vmid, 0) + " kN"] },
        { sym: "x<sub>0</sub>", v: r.x0, d: 2, unit: "m", sub: ["V = 0, from the boundary", "V = 0, dari sempadan"] },
        { sym: "M<sub>max</sub>", v: fx(r.Mmax, 1) + " kN m", tone: "bad", sub: ["hogging: the main bars go at the top", "hogging: bar utama di bahagian atas"] }
      ];
    },
    height: function (W) { return W < 380 ? 208 : 226; },
    draw: function (g, s, r, W, H) {
      var sx = (W - 32) / 10.7, X = function (x) { return 16 + sx * x; }, cw = Math.max(CA * sx, 7), xa = X(r.xa), xb = X(r.xb), i, x, xs = [], pts = [], F = s.view === "M" ? r.M : r.V, sign = s.view === "M" ? 1 : -1, lo = 0, hi = 0, v;
      g.line(X(0), 2, X(0), 44, "badl dash");
      g.rect(X(0), 30, s.LA * sx, 10, "conc"); g.rect(X(r.b0), 30, SBF * sx, 10, "conc"); g.rect(X(0), 22, xb + cw / 2 - X(0), 8, "colbox");
      down(g, xa, 2, 22); down(g, xb, 2, 22); g.text(xa + 9, 12, fx(s.NA, 1), "num"); g.text(xb - 9, 12, fx(NBU, 1), "num", "e");
      for (i = 0; i <= 260; i++) xs.push(r.b1 * i / 260);
      [r.xa - 1e-6, r.xa + 1e-6, r.fa, s.LA, r.b0, r.fb, r.xb - 1e-6, r.xb + 1e-6, r.x0].forEach(function (q) { xs.push(q); });
      xs.sort(function (a, b) { return a - b; });
      xs.forEach(function (q) { v = sign * F(q); if (v < lo) lo = v; if (v > hi) hi = v; });
      var y1 = 64, y2 = H - 24, sc = (y2 - y1) / Math.max(hi - lo, 1), y0 = y1 - lo * sc, Y = function (q) { return y0 + sign * F(q) * sc; };
      pts.push([X(0), y0]); xs.forEach(function (q) { pts.push([X(q), Y(q)]); }); pts.push([X(r.b1), y0]);
      g.poly(pts, "mdiag"); g.line(X(0), y0, X(r.b1), y0, "ink thin"); g.text(2, y0 + 4, s.view, "mu sm");
      g.line(X(r.x0), y1 - 8, X(r.x0), y2 + 2, "gold dash"); g.text(X(r.x0) + 5, H - 8, "x0 = " + fx(r.x0, 2) + " m", "mu sm");
      if (s.view === "M") { g.circle(X(r.x0), Y(r.x0), 4.5, "dotbad"); g.text(X(r.x0) + 8, Y(r.x0) - 5, fx(r.Mmax, 1), "bad"); }
      else { g.text(X(r.fa) + 6, Y(r.fa) - 2, fx(r.Vface, 0), "num"); x = (s.LA + r.b0) / 2; g.text(X(x), Y(x) - 7, fx(r.Vmid, 0), "num", "m"); }
    },
    note: function (s, r) {
      return s.view === "M"
        ? ["Footing A pushes up with w<sub>A</sub> = " + fx(r.wA, 1) + " kN/m against column A. The moment is largest where the shear is zero, x<sub>0</sub> = " + fx(r.x0, 2) + " m from the boundary: M<sub>max</sub> = " + fx(r.Mmax, 1) + " kN m, top in tension, and it stays hogging up to footing B. Under column B the sign changes: that part is footing B bending as a pad.",
           "Footing A menolak ke atas dengan w<sub>A</sub> = " + fx(r.wA, 1) + " kN/m melawan column A. Moment paling besar di tempat shear sifar, x<sub>0</sub> = " + fx(r.x0, 2) + " m dari sempadan: M<sub>max</sub> = " + fx(r.Mmax, 1) + " kN m, bahagian atas tegang, dan ia kekal hogging hingga ke footing B. Di bawah column B tandanya berubah: bahagian itu ialah footing B yang melentur sebagai pad."]
        : ["The shear is largest at the face of column A, " + fx(r.Vface, 0) + " kN, falls to zero at x<sub>0</sub> and stays near " + fx(r.Vmid, 0) + " kN between the footings. So the links are closest over footing A, near column A, and lighter along the rest of the strap.",
           "Shear paling besar di muka column A, " + fx(r.Vface, 0) + " kN, turun kepada sifar pada x<sub>0</sub> dan kekal sekitar " + fx(r.Vmid, 0) + " kN di antara footing. Maka link paling rapat di atas footing A, berhampiran column A, dan lebih ringan di sepanjang bahagian strap yang lain."];
    }
  });

  /* ------------------------------------------------------------------ §4: the trapezoid */
  var TS = 6, TH = 1.25;
  RZMini.add("u11-trap", {
    title: ["The trapezoid: centroid on the resultant", "Trapezoid: centroid pada paduan"],
    lead: ["App case F8: the two columns of Worked Example 11.1 (service loads, 6.0 m apart, column A 0.15 m from the boundary) on one base. Change the loads, the length and the area: the gold dot is the resultant, and the centroid must sit on it.",
           "Kes app F8: dua column Worked Example 11.1 (service load, sejauh 6.0 m, column A 0.15 m dari sempadan) di atas satu tapak. Ubah load, panjang dan luas: titik emas ialah paduan, dan centroid mesti berada padanya."],
    state: { NA: 1075, NB: 1725, L: 7.2, A: 18 },
    controls: [
      { k: "NA", type: "range", label: ["Column A, N<sub>A</sub>", "Column A, N<sub>A</sub>"], min: 400, max: 2500, step: 25, unit: "kN" },
      { k: "NB", type: "range", label: ["Column B, N<sub>B</sub>", "Column B, N<sub>B</sub>"], min: 400, max: 2500, step: 25, unit: "kN" },
      { k: "L", type: "range", label: ["Length of the base L", "Panjang tapak L"], min: 6.4, max: 12, step: 0.1, unit: "m", d: 1 },
      { k: "A", type: "range", label: ["Area A", "Luas A"], min: 10, max: 30, step: 0.5, unit: "m²", d: 1 }
    ],
    calc: function (s) {
      var S = s.NA + s.NB, xr = EC + s.NB * TS / S, sum = 2 * s.A / s.L, t = 3 * xr / s.L, b2 = sum * (t - 1), b1 = sum * (2 - t), p = (S + 25 * s.A * TH) / s.A;
      return { S: S, xr: xr, sum: sum, t: t, b1: b1, b2: b2, ok: b1 > 0.3 && b2 > 0.3, rect: Math.abs(b1 - b2) < 0.05, p: p };
    },
    out: function (s, r) {
      var o = [{ sym: "x̄", v: r.xr, d: 2, unit: "m", sub: ["from the boundary; L/2 = " + fx(s.L / 2, 2) + " m", "dari sempadan; L/2 = " + fx(s.L / 2, 2) + " m"] }];
      if (!r.ok) { o.push({ sym: ["Trapezoid", "Trapezoid"], v: ["Not possible", "Tidak boleh"], tone: "bad", sub: ["the resultant must lie well inside L/3 to 2L/3", "paduan mesti berada jauh di dalam L/3 hingga 2L/3"] }); return o; }
      o.push({ sym: "b<sub>1</sub>", v: r.b1, d: 2, unit: "m", sub: ["at the boundary", "di sempadan"] });
      o.push({ sym: "b<sub>2</sub>", v: r.b2, d: 2, unit: "m", sub: ["at the far end", "di hujung jauh"] });
      o.push({ sym: ["Service pressure", "Service pressure"], v: fx(r.p, 1) + " kN/m²", tone: r.p <= 200 + 1e-9 ? "good" : "bad", sub: r.p <= 200 + 1e-9 ? ["≤ q<sub>all</sub> = 200 kN/m², uniform", "≤ q<sub>all</sub> = 200 kN/m², seragam"] : ["> q<sub>all</sub> = 200 kN/m²: more area", "> q<sub>all</sub> = 200 kN/m²: tambah luas"] });
      return o;
    },
    height: function (W) { return W < 380 ? 190 : 206; },
    draw: function (g, s, r, W, H) {
      var x0 = 18, sx = (W - 36) / 12, X = function (x) { return x0 + sx * x; }, cy = (H - 22) / 2 + 4, cw = Math.max(0.3 * sx, 7);
      g.line(x0, 4, x0, H - 24, "badl dash");
      if (!r.ok) { g.line(X(0), cy, X(s.L), cy, "mut dash"); g.line(X(s.L / 3), cy - 30, X(s.L / 3), cy + 30, "mut"); g.line(X(2 * s.L / 3), cy - 30, X(2 * s.L / 3), cy + 30, "mut"); g.text(X(s.L / 3), cy + 44, "L/3", "mu sm", "m"); g.text(X(2 * s.L / 3), cy + 44, "2L/3", "mu sm", "m");
        g.circle(X(r.xr), cy, 6, "dotgold"); g.text(Math.min(Math.max(X(s.L / 2), 120), W - 120), cy - 40, r.t < 1.5 ? g.L(["Shorten the base, or use a strap", "Pendekkan tapak, atau gunakan strap"]) : g.L(["Lengthen the base, or use a strap", "Panjangkan tapak, atau gunakan strap"]), "bad", "m"); return; }
      var sy = (H - 64) / Math.max(r.b1, r.b2, 4), h1 = r.b1 * sy / 2, h2 = r.b2 * sy / 2;
      g.poly([[X(0), cy - h1], [X(s.L), cy - h2], [X(s.L), cy + h2], [X(0), cy + h1], [X(0), cy - h1]], "conc");
      g.line(X(s.L / 2), cy - Math.max(h1, h2) - 6, X(s.L / 2), cy + Math.max(h1, h2) + 6, "mut dash"); g.text(X(s.L / 2) - 4, 14, "L/2", "mu sm", "e");
      g.rect(X(EC) - cw / 2, cy - cw / 2, cw, cw, "colbox"); g.rect(X(EC + TS) - cw / 2, cy - cw / 2, cw, cw, "colbox"); g.text(X(EC) + cw / 2 + 4, cy - 8, "A", "num"); g.text(X(EC + TS), cy - cw / 2 - 5, "B", "num", "m");
      g.circle(X(r.xr), cy, 6, "dotgold"); g.text(X(r.xr) + 9, cy + 16, "x̄ = " + fx(r.xr, 2) + " m", "ac sm");
      g.text(x0 + 3, H - 6, "b₁ = " + fx(r.b1, 2) + " m", "mu sm"); g.text(X(s.L), H - 6, "b₂ = " + fx(r.b2, 2) + " m", "mu sm", "e");
    },
    note: function (s, r) {
      if (!r.ok) return ["The resultant lies " + fx(r.xr, 2) + " m from the boundary; the middle third of a " + fx(s.L, 1) + " m base runs from " + fx(s.L / 3, 2) + " to " + fx(2 * s.L / 3, 2) + " m. A trapezoid cannot put its centroid at or beyond those limits: one width would shrink to nothing or turn negative.",
                         "Paduan terletak " + fx(r.xr, 2) + " m dari sempadan; middle third bagi tapak " + fx(s.L, 1) + " m adalah dari " + fx(s.L / 3, 2) + " hingga " + fx(2 * s.L / 3, 2) + " m. Trapezoid tidak dapat meletakkan centroid-nya pada atau melepasi had itu: satu lebar akan mengecil hingga tiada atau menjadi negatif."];
      if (r.rect) return ["The resultant is at mid-length, so b<sub>1</sub> = b<sub>2</sub>: a rectangle does the job (Unit 10).", "Paduan berada di tengah panjang, maka b<sub>1</sub> = b<sub>2</sub>: tapak segi empat tepat sudah memadai (Unit 10)."];
      return ["b<sub>1</sub> + b<sub>2</sub> = 2A/L = " + fx(r.sum, 2) + " m and b<sub>1</sub> + 2b<sub>2</sub> = 3x̄(b<sub>1</sub> + b<sub>2</sub>)/L = " + fx(r.t * r.sum, 2) + " m, so b<sub>2</sub> = " + fx(r.b2, 2) + " m and b<sub>1</sub> = " + fx(r.b1, 2) + " m. The resultant lies " + (r.xr > s.L / 2 ? "past" : "before") + " mid-length, so the wide end is at " + (r.xr > s.L / 2 ? "the far end, under the heavier column B" : "the boundary") + ".",
              "b<sub>1</sub> + b<sub>2</sub> = 2A/L = " + fx(r.sum, 2) + " m dan b<sub>1</sub> + 2b<sub>2</sub> = 3x̄(b<sub>1</sub> + b<sub>2</sub>)/L = " + fx(r.t * r.sum, 2) + " m, maka b<sub>2</sub> = " + fx(r.b2, 2) + " m dan b<sub>1</sub> = " + fx(r.b1, 2) + " m. Paduan terletak " + (r.xr > s.L / 2 ? "melepasi" : "sebelum") + " tengah panjang, maka hujung yang lebar berada di " + (r.xr > s.L / 2 ? "hujung jauh, di bawah column B yang lebih berat" : "sempadan") + "."];
    }
  });

  /* ------------------------------------------------------------------ §5: how many piles, and the cap */
  var R2 = Math.SQRT2 / 2, R3 = Math.sqrt(3);
  function grid(nx, ny) { var p = [], i, j; for (j = 0; j < ny; j++) for (i = 0; i < nx; i++) p.push([i - (nx - 1) / 2, j - (ny - 1) / 2]); return p; }
  function group(n) {
    if (n <= 1) return { name: "1", pts: [[0, 0]] };
    if (n === 2) return { name: "2 × 1", pts: grid(2, 1) };
    if (n === 3) return { name: ["triangle", "segi tiga"], pts: [[-0.5, R3 / 6], [0.5, R3 / 6], [0, -R3 / 3]] };
    if (n === 4) return { name: "2 × 2", pts: grid(2, 2) };
    if (n === 5) return { name: ["four and one at the centre", "empat dan satu di tengah"], pts: [[-R2, -R2], [R2, -R2], [-R2, R2], [R2, R2], [0, 0]] };
    if (n === 6) return { name: "3 × 2", pts: grid(3, 2) };
    if (n <= 8) return { name: "4 × 2", pts: grid(4, 2) };
    if (n === 9) return { name: "3 × 3", pts: grid(3, 3) };
    if (n <= 12) return { name: "4 × 3", pts: grid(4, 3) };
    return null;
  }
  RZMini.add("u11-npile", {
    title: ["How many piles, and how large a cap?", "Berapa pile, dan sebesar mana pile cap?"],
    lead: ["Faded Example 11.2: N = 3000 kN (service), an assumed cap weight of 200 kN, square piles with F<sub>p</sub> = 600 kN, spacing s = 3φ<sub>p</sub>. Change the load and the pile: watch the group and the cap grow.",
           "Faded Example 11.2: N = 3000 kN (service), berat pile cap dianggap 200 kN, pile segi empat sama dengan F<sub>p</sub> = 600 kN, jarak s = 3φ<sub>p</sub>. Ubah load dan pile: perhatikan kumpulan pile dan pile cap membesar."],
    state: { N: 3000, Wc: 200, Fp: 600, ph: 300 },
    controls: [
      { k: "N", type: "range", label: ["Column load N (service)", "Load column N (service)"], min: 500, max: 8000, step: 50, unit: "kN" },
      { k: "Fp", type: "range", label: ["Working load of a pile F<sub>p</sub>", "Working load satu pile F<sub>p</sub>"], min: 300, max: 1800, step: 50, unit: "kN" },
      { k: "ph", type: "seg", label: ["Pile size φ<sub>p</sub>", "Saiz pile φ<sub>p</sub>"], opts: [[300, "300 mm"], [400, "400 mm"], [500, "500 mm"]] },
      { k: "Wc", type: "range", label: ["Assumed cap weight W", "Anggaran berat pile cap W"], min: 0, max: 400, step: 10, unit: "kN" }
    ],
    calc: function (s) {
      var nreq = (s.N + s.Wc) / s.Fp, n = Math.max(1, Math.ceil(nreq - 1e-9)), G = group(n), r = { nreq: nreq, n: n, G: G, s: 3 * s.ph };
      if (!G) return r;
      var xs = G.pts.map(function (p) { return p[0]; }), ys = G.pts.map(function (p) { return p[1]; });
      r.used = G.pts.length; r.Lc = (Math.max.apply(null, xs) - Math.min.apply(null, xs)) * r.s + s.ph + 300; r.Bc = (Math.max.apply(null, ys) - Math.min.apply(null, ys)) * r.s + s.ph + 300;
      r.Lc = Math.ceil(r.Lc / 50 - 1e-9) * 50; r.Bc = Math.ceil(r.Bc / 50 - 1e-9) * 50; r.cap = r.used * s.Fp;
      return r;
    },
    out: function (s, r) {
      var o = [{ sym: "n = (N + W)/F<sub>p</sub>", v: r.nreq, d: 2, sub: fx(s.N + s.Wc, 0) + "/" + fx(s.Fp, 0) }];
      if (!r.G) { o.push({ sym: ["Group", "Kumpulan"], v: ["More than 12 piles", "Melebihi 12 pile"], tone: "bad", sub: ["use larger piles: a higher F<sub>p</sub>", "gunakan pile yang lebih besar: F<sub>p</sub> lebih tinggi"] }); return o; }
      o.push({ sym: "s = 3φ<sub>p</sub>", v: r.s, d: 0, unit: "mm" });
      o.push({ sym: ["Cap L × B", "Pile cap L × B"], v: fx(r.Lc, 0) + " × " + fx(r.Bc, 0), unit: "mm", sub: ["150 mm beyond the outer piles", "150 mm melepasi pile paling luar"] });
      o.push({ sym: ["Piles", "Pile"], v: String(r.used), tone: "good", sub: [nameOf(r.G.name, 0) + "; the group carries " + fx(r.cap, 0) + " ≥ " + fx(s.N + s.Wc, 0) + " kN", nameOf(r.G.name, 1) + "; kumpulan ini memikul " + fx(r.cap, 0) + " ≥ " + fx(s.N + s.Wc, 0) + " kN"] });
      return o;
    },
    height: function (W) { return W < 380 ? 190 : 210; },
    draw: function (g, s, r, W, H) {
      if (!r.G) { g.text(W / 2, H / 2, g.L(["n = " + fx(r.nreq, 1) + ": too many piles for one cap", "n = " + fx(r.nreq, 1) + ": terlalu banyak pile untuk satu pile cap"]), "bad", "m"); return; }
      var k = Math.min((W - 30) / r.Lc, (H - 66) / r.Bc, 0.075), cx = W / 2, cy = (H - 22) / 2 + 10, w = r.Lc * k, h = r.Bc * k, pp = s.ph * k, P = r.G.pts.map(function (p) { return [cx + p[0] * r.s * k, cy + p[1] * r.s * k]; }), a, b;
      g.rect(cx - w / 2, cy - h / 2, w, h, "conc");
      P.forEach(function (p) { g.rect(p[0] - pp / 2, p[1] - pp / 2, pp, pp, "ring"); });
      g.rect(cx - 200 * k, cy - 200 * k, 400 * k, 400 * k, "bar");
      if (P.length > 1) { a = P[0]; b = P[1]; g.dim(a[0], a[1] - pp / 2 - 7, b[0], b[1] - pp / 2 - 7, b[0] - a[0] > 54 ? "s = " + r.s : "", "acc"); }
      g.text(cx, H - 6, fx(r.Lc, 0) + " × " + fx(r.Bc, 0) + " mm", "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.G) return ["n = " + fx(r.nreq, 2) + " would need more than twelve piles under one column. Choose a pile with a higher working load, for example a 500 mm spun pile at 1800 kN, and the group becomes small again.",
                        "n = " + fx(r.nreq, 2) + " memerlukan lebih daripada dua belas pile di bawah satu column. Pilih pile dengan working load yang lebih tinggi, contohnya spun pile 500 mm dengan 1800 kN, dan kumpulan pile menjadi kecil semula."];
      return ["n = " + fx(r.nreq, 2) + " is rounded up to " + r.n + (r.used > r.n ? ", and then to a symmetrical group of " + r.used : "") + ". The capacity is a working load, so the service load goes into the sum, with the weight of the cap. The piles stand 3φ<sub>p</sub> = " + r.s + " mm apart and the cap runs 150 mm past the outer piles" + (r.used === 3 || r.used === 5 ? " (the size shown is the bounding rectangle; the real cap of this group is shaped)." : "."),
              "n = " + fx(r.nreq, 2) + " dibundarkan ke atas kepada " + r.n + (r.used > r.n ? ", kemudian kepada kumpulan simetri " + r.used + " pile" : "") + ". Kapasiti ialah working load, maka service load yang dimasukkan dalam kiraan, bersama berat pile cap. Pile dijarakkan 3φ<sub>p</sub> = " + r.s + " mm dan pile cap melepasi pile paling luar sebanyak 150 mm" + (r.used === 3 || r.used === 5 ? " (saiz yang ditunjukkan ialah segi empat pembatas; pile cap sebenar bagi kumpulan ini mempunyai bentuk tersendiri)." : ".")];
    }
  });
  function nameOf(nm, i) { return typeof nm === "string" ? nm : nm[i]; }

  /* ------------------------------------------------------------------ §6: pile loads under a moment */
  var LAY = { "2x2": [2, 2], "3x2": [3, 2], "2x3": [2, 3], "3x3": [3, 3] }, PFP = 600;
  RZMini.add("u11-pmom", {
    title: ["Pile loads under a moment", "Load pile di bawah moment"],
    lead: ["The figure of this section: six piles, N + W = 3000 kN and M = 360 kN m (service), F<sub>p</sub> = 600 kN. The first number of the group counts the piles along the moment. Change the moment, the spacing and the group.",
           "Rajah seksyen ini: enam pile, N + W = 3000 kN dan M = 360 kN m (service), F<sub>p</sub> = 600 kN. Nombor pertama kumpulan ialah bilangan pile sepanjang arah moment. Ubah moment, jarak dan kumpulan pile."],
    state: { lay: "3x2", M: 360, s: 1.2, N: 3000 },
    controls: [
      { k: "lay", type: "seg", label: ["Group (along M × across)", "Kumpulan (sepanjang M × merentas)"], opts: [["2x2", "2 × 2"], ["3x2", "3 × 2"], ["2x3", "2 × 3"], ["3x3", "3 × 3"]] },
      { k: "M", type: "range", label: ["Moment M", "Moment M"], min: 0, max: 1500, step: 10, unit: "kN m" },
      { k: "s", type: "range", label: ["Pile spacing s", "Jarak pile s"], min: 0.9, max: 2, step: 0.05, unit: "m", d: 2 },
      { k: "N", type: "range", label: ["Vertical load N + W", "Load menegak N + W"], min: 1000, max: 6000, step: 50, unit: "kN" }
    ],
    calc: function (s) {
      var nx = LAY[s.lay][0], ny = LAY[s.lay][1], n = nx * ny, xs = [], i, S2 = 0, P;
      for (i = 0; i < nx; i++) { xs.push((i - (nx - 1) / 2) * s.s); S2 += ny * xs[i] * xs[i]; }
      P = xs.map(function (x) { return s.N / n + s.M * x / S2; });
      return { nx: nx, ny: ny, n: n, xs: xs, S2: S2, P: P, avg: s.N / n, dP: s.M * xs[nx - 1] / S2, Pmax: P[nx - 1], Pmin: P[0] };
    },
    out: function (s, r) {
      var okF = r.Pmax <= PFP + 1e-9, okT = r.Pmin >= 0;
      return [
        { sym: "Σx²", v: r.S2, d: 3, unit: "m²", sub: (r.nx === 3 ? 2 * r.ny : r.n) + " × " + fx(r.xs[r.nx - 1], 3) + "²" },
        { sym: "(N + W)/n", v: r.avg, d: 1, unit: "kN", sub: "n = " + r.n },
        { sym: "M·x/Σx²", v: r.dP, d: 1, unit: "kN", sub: ["outer piles: P<sub>min</sub> = " + fx(r.Pmin, 1) + " kN", "pile luar: P<sub>min</sub> = " + fx(r.Pmin, 1) + " kN"] },
        { sym: "P<sub>max</sub>", v: fx(r.Pmax, 1) + " kN", tone: okF && okT ? "good" : "bad", sub: !okF ? ["> F<sub>p</sub> = 600 kN: more piles or a wider spacing", "> F<sub>p</sub> = 600 kN: tambah pile atau besarkan jarak"] : !okT ? ["≤ F<sub>p</sub>, but P<sub>min</sub> is negative: a pile in tension", "≤ F<sub>p</sub>, tetapi P<sub>min</sub> negatif: pile dalam tension"] : ["≤ F<sub>p</sub> = 600 kN, and no pile in tension", "≤ F<sub>p</sub> = 600 kN, dan tiada pile dalam tension"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 222; },
    draw: function (g, s, r, W, H) {
      var pw = 66, aw = W - pw - 22, cx = 10 + aw / 2, sx = Math.min((aw - 56) / 4, 80), X = function (x) { return cx + x * sx; }, half = (r.nx - 1) / 2 * s.s * sx + 20, yb = 96, top = Math.max(r.Pmax, PFP) * 1.08, av = H - yb - 22, i, y;
      down(g, cx, 4, 34); g.text(cx - 9, 15, fx(s.N, 0) + " kN", "num", "e"); g.text(cx + 10, 15, "M = " + fx(s.M, 0), "num"); g.path("M" + (cx + 12) + ",30 a11,11 0 0 0 14,-8", "acc");
      g.rect(cx - half, 34, 2 * half, 16, "conc");
      r.xs.forEach(function (x, j) {
        var P = r.P[j], bad = P > PFP + 1e-9 || P < 0, hh = av * Math.max(P, 0) / top;
        g.rect(X(x) - 5, 50, 10, 32, "ring"); g.rect(X(x) - 13, yb, 26, Math.max(hh, 1), bad ? "zbad" : "zgood"); g.text(X(x), yb + 14, fx(P, 0), bad ? "bad" : "num", "m");
      });
      y = yb + av * PFP / top; g.line(10, y, 10 + aw, y, "gold dash thick"); g.text(10 + aw + 5, y + 4, "F_p = 600", "mu sm");
      g.line(10, yb, 10 + aw, yb, "ink thin");
      var px = W - pw - 4, py = 10, n1 = r.nx, n2 = r.ny, gx = (pw - 20) / 2, gy = (pw - 20) / 2;
      g.rect(px, py, pw, pw, "conc");
      for (i = 0; i < n1; i++) for (y = 0; y < n2; y++) g.circle(px + pw / 2 + (i - (n1 - 1) / 2) * gx, py + pw / 2 + (y - (n2 - 1) / 2) * gy, 4, "ring");
      g.text(px + pw / 2, py + pw + 14, g.L(["plan: M →", "pelan: M →"]), "mu sm", "m");
    },
    note: function (s, r) {
      var en = "The cap turns about the centroid of the group, so the pile loads vary in a straight line: " + fx(r.avg, 1) + " ± " + fx(s.M, 0) + " × " + fx(r.xs[r.nx - 1], 2) + "/" + fx(r.S2, 3) + " = " + fx(r.Pmax, 1) + " and " + fx(r.Pmin, 1) + " kN.",
          ms = "Pile cap berpusing pada centroid kumpulan, maka load pile berubah secara garis lurus: " + fx(r.avg, 1) + " ± " + fx(s.M, 0) + " × " + fx(r.xs[r.nx - 1], 2) + "/" + fx(r.S2, 3) + " = " + fx(r.Pmax, 1) + " dan " + fx(r.Pmin, 1) + " kN.";
      if (r.nx === 3) { en += " The piles on the axis (x = 0) add nothing to Σx² and carry (N + W)/n only."; ms += " Pile pada paksi (x = 0) tidak menyumbang kepada Σx² dan hanya memikul (N + W)/n."; }
      if (s.lay === "2x3") { en += " Turned this way the six piles have a lever arm of only s/2: compare 3 × 2."; ms += " Dipusingkan begini, enam pile itu hanya mempunyai lever arm s/2: bandingkan dengan 3 × 2."; }
      return [en, ms];
    }
  });
})();
