/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 2 (Staircases II: open-well stairs, flights at right angles, flights built into walls),
   in §2 to §6 of the notes (§1 sorts the stair types: no variable to move):
     u2-count    §2  the height of a flight, its risers and going, and whether the top step is the landing -> R, n_G, L_f   (Eq. (2.1))
     u2-span     §3  L_a, L_b1, L_b2 and the landing strip -> L, F, M and the two reactions                               (Eqs (2.2) to (2.4))
     u2-land     §4  the landing's thickness, its bars and their layer -> w_L, M_L, A_s and the deflection check          (Eqs (2.5) to (2.7))
     u2-quarter  §5  a quarter landing shared by two flights: half or all of its load in this span -> F, M, A_s, L/d      (Eq. (2.8))
     u2-walls    §6  walls along 0, 1 or 2 sides -> b_ld, b_eff, kappa_w, M and the bars                                   (Eq. (2.9))
   The framework is ../../shared/mini.js. Starting values: the plan of §2, the course notes' Example 3 (§3, §4) and
   Example 4 (§5), Worked Example 1.1 of Unit 1 built into walls (§6). openWell(), flex(), defl() and shear() follow
   design2() of the Staircase Lab (labs/staircase.html); web/functest_mini.cjs checks the numbers against the notes
   and against design2(). Fixed and said on the page: concrete 25 kN/m3, C25/30, cover 25 mm, H10 bars (H8 or H10 in
   §6); in §3 and §4 the beam end is continuous (FL/10); in §4 everything of Example 3 but the landing's thickness,
   bars and layer; in §5 the flight of Example 4 and its H10-175; in §6 the flight of Worked Example 1.1. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, FCK = 25, FYK = 500, CN = 25, S5 = Math.sqrt(FCK), RHO0 = S5 * 1e-3,
      RMIN = Math.max(0.26 * 0.3 * Math.pow(FCK, 2 / 3) / FYK, 0.0013), KBAL = 0.454 * (1 - 0.44) / 1.25 - 0.182 * Math.pow((1 - 0.44) / 1.25, 2);
  function up(g, x, yTail, yTip, cls) { g.line(x, yTail, x, yTip + 2, cls || "acc"); g.poly([[x - 5, yTip + 9], [x, yTip + 1], [x + 5, yTip + 9]], cls || "acc"); }
  function barA(p, s) { return Math.PI * p * p / 4 * 1000 / s; }
  function tOf(R, G, h) { return h * Math.sqrt(R * R + G * G) / G + R / 2; }
  function nd(t, fin, qk) { return 1.35 * (fin + 25 * t / 1000) + 1.5 * qk; }
  function flex(M, d, b) {
    var K = M * 1e6 / (b * d * d * FCK), zd = K <= 0.2835 ? Math.min(0.5 + Math.sqrt(Math.max(0.25 - K / 1.134, 0)), 0.95) : NaN;
    return { K: K, zd: zd, z: zd * d, As: M * 1e6 / (0.87 * FYK * zd * d), Asmin: RMIN * b * d, ok: K <= KBAL };
  }
  function defl(As, prov, b, d, L, K) {
    var rho = As / (b * d), r = RHO0 / rho, basic = rho <= RHO0 ? K * (11 + 1.5 * S5 * r + 3.2 * S5 * Math.pow(r - 1, 1.5)) : K * (11 + 1.5 * S5 * r), F2 = Math.min(prov / As, 1.5);
    return { rho: rho, basic: basic, F2: F2, all: Math.min(basic * Math.min(7 / L, 1) * F2, 40 * K), act: L * 1000 / d, b16: rho <= RHO0 ? "a" : "b" };
  }
  function shear(Asl, d, b) { var k = Math.min(1 + Math.sqrt(200 / d), 2), rho = Math.min(Asl / (b * d), 0.02); return Math.max(0.12 * k * Math.pow(100 * rho * FCK, 1 / 3), 0.035 * Math.pow(k, 1.5) * S5) * b * d / 1e3; }
  /* a flight from a beam (B, continuous) to a landing that spans across (A): Eqs (2.2) to (2.4) */
  function openWell(P) {
    var b1 = Math.min(P.Lb1, 1800), b2 = Math.min(P.Lb2, 1800), L = (P.La + (b1 + b2) / 2) / 1000, lf = (P.La + b1 / 2) / 1000, lL = b2 / 2000,
        Ff = P.nf * lf, FL = P.strip === false ? 0 : P.nL * lL, F = Ff + FL, M = F * L / 10, VA = (FL * (lf + lL / 2) + Ff * lf / 2 - M) / L;
    return { L: L, lf: lf, lL: lL, Ff: Ff, FL: FL, F: F, M: M, VA: VA, VB: F - VA, capped: P.Lb2 > 1800, strip: P.nL * lL };
  }

  /* ------------------------------------------------------------------ §2: counting risers and goings */
  RZMini.add("u2-count", {
    title: ["Risers, goings and the top step", "Riser, going dan anak tangga teratas"],
    lead: ["A flight of the plan above: 1.70 m in 10 risers, 9 @ 260 on the slope. Change the height, the count and the going, and say whether the top step is the landing or is drawn in the flight.",
           "Satu flight dalam pelan di atas: 1.70 m dalam 10 riser, 9 @ 260 pada cerun. Ubah ketinggian, bilangan dan going, dan nyatakan sama ada anak tangga teratas ialah landing atau dilukis dalam flight."],
    state: { Hf: 1700, nR: 10, G: 260, top: "land" },
    controls: [
      { k: "top", type: "seg", label: ["The top step", "Anak tangga teratas"], opts: [["land", ["is the landing", "ialah landing"]], ["flight", ["is drawn in the flight", "dilukis dalam flight"]]] },
      { k: "Hf", type: "range", label: ["Height of the flight H<sub>f</sub>", "Ketinggian flight H<sub>f</sub>"], min: 1200, max: 3000, step: 10, unit: "mm" },
      { k: "nR", type: "range", label: ["Risers n<sub>R</sub>", "Riser n<sub>R</sub>"], min: 6, max: 18, step: 1 },
      { k: "G", type: "range", label: ["Going G", "Going G"], min: 240, max: 300, step: 5, unit: "mm" }
    ],
    calc: function (s) {
      var R = s.Hf / s.nR, nG = s.top === "land" ? s.nR - 1 : s.nR, c = 2 * R + s.G;
      return { R: R, nG: nG, Lf: nG * s.G, c: c, okR: R <= 180 + 1e-9, okG: s.G >= 255, okN: s.nR <= 16, okC: c >= 550 - 1e-9 && c <= 700 + 1e-9 };
    },
    out: function (s, r) {
      var legal = r.okR && r.okG && r.okN;
      return [
        { sym: "R = H<sub>f</sub>/n<sub>R</sub>", v: r.R, d: 1, unit: "mm", sub: (r.okR ? "≤" : ">") + " 180" },
        { sym: "n<sub>G</sub>", v: r.nG, d: 0, sub: s.top === "land" ? ["n<sub>R</sub> − 1: the landing is the last step", "n<sub>R</sub> − 1: landing ialah anak tangga terakhir"] : ["n<sub>R</sub>: the top going is in the flight", "n<sub>R</sub>: going teratas berada dalam flight"] },
        { sym: "L<sub>f</sub> = n<sub>G</sub>G", v: r.Lf, d: 0, unit: "mm", sub: r.nG + " @ " + fx(s.G, 0) },
        { sym: "2R + G", v: r.c, d: 0, unit: "mm", tone: legal ? "good" : "bad", sub: legal ? (r.okC ? ["legal and comfortable", "sah dan selesa"] : ["legal, but outside 550 to 700", "sah, tetapi di luar 550 hingga 700"]) : [!r.okR ? "not legal: rise over 180 mm" : !r.okG ? "not legal: going under 255 mm" : "not legal: more than 16 risers", !r.okR ? "tidak sah: rise melebihi 180 mm" : !r.okG ? "tidak sah: going kurang daripada 255 mm" : "tidak sah: lebih daripada 16 riser"] }
      ];
    },
    height: function (W) { return W < 380 ? 208 : 224; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 96) / (r.Lf + 700), (H - 60) / s.Hf), x0 = 48, y0 = H - 34, i, pts = [[x0, y0]], x = x0, y = y0, legal = r.okR && r.okG && r.okN, xe;
      for (i = 0; i < s.nR; i++) { y -= r.R * k; pts.push([x, y]); if (i < r.nG) { x += s.G * k; pts.push([x, y]); } }
      xe = Math.min(x + 700 * k, W - 8);
      g.line(8, y0, x0, y0, "ink thick"); g.poly(pts, legal ? "ink thick" : "badl"); g.line(x, y, xe, y, "ink thick");
      if (s.top === "flight") g.line(x - s.G * k, y, x, y, "gold thick");
      g.text(xe, y - 7, g.L(["landing", "landing"]), "mu sm", "e");
      g.dim(x0, y0 + 14, x0 + r.Lf * k, y0 + 14, "", "acc"); g.text(x0 + r.Lf * k / 2, y0 + 30, r.nG + " @ " + fx(s.G, 0) + " = " + fx(r.Lf, 0), "ac sm", "m");
      g.dim(x0 - 12, y0, x0 - 12, y0 - s.Hf * k, "", "mut"); g.text(8, y0 - s.Hf * k - 8, s.nR + " × " + fx(r.R, 1) + " = " + fx(s.Hf, 0), "mu sm");
    },
    note: function (s, r) {
      return s.top === "land"
        ? ["The flight climbs " + fx(s.Hf, 0) + " mm in " + s.nR + " equal risers: R = " + fx(r.R, 1) + " mm. Its last step is the landing itself, so the slope has n<sub>R</sub> − 1 = " + r.nG + " goings: " + r.nG + " @ " + fx(s.G, 0) + " = " + fx(r.Lf, 0) + " mm on plan. Take the goings from the dimension string and the risers from the heights.",
           "Flight mendaki " + fx(s.Hf, 0) + " mm dalam " + s.nR + " riser yang sama: R = " + fx(r.R, 1) + " mm. Anak tangga terakhirnya ialah landing itu sendiri, jadi cerun mempunyai n<sub>R</sub> − 1 = " + r.nG + " going: " + r.nG + " @ " + fx(s.G, 0) + " = " + fx(r.Lf, 0) + " mm pada pelan. Ambil going daripada rentetan dimensi dan riser daripada ketinggian."]
        : ["The top going (gold) is drawn as part of the flight, as in the course notes’ Examples 3 and 4, so the slope has as many goings as risers: " + r.nG + " @ " + fx(s.G, 0) + " = " + fx(r.Lf, 0) + " mm on plan, one going longer than when the landing is the last step. R = " + fx(r.R, 1) + " mm is the same either way.",
           "Going teratas (emas) dilukis sebagai sebahagian daripada flight, seperti dalam Contoh 3 dan 4 nota kursus, jadi cerun mempunyai bilangan going yang sama dengan riser: " + r.nG + " @ " + fx(s.G, 0) + " = " + fx(r.Lf, 0) + " mm pada pelan, satu going lebih panjang berbanding apabila landing ialah anak tangga terakhir. R = " + fx(r.R, 1) + " mm adalah sama bagi kedua-duanya."];
    }
  });

  /* ------------------------------------------------------------------ §3: the effective span and its load (Example 3) */
  var E3 = { R: 170, G: 260, h: 150, fin: 1.2, qk: 3, La: 2600, Lb1: 200, Lb2: 1500, LL: 3.4 }, NF3 = nd(tOf(E3.R, E3.G, E3.h), E3.fin, E3.qk), NL3 = nd(150, E3.fin, E3.qk);
  RZMini.add("u2-span", {
    title: ["Where the span ends, and what lies on it", "Di mana span berakhir, dan apa yang berada padanya"],
    lead: ["The course notes’ Example 3: 15.04 kN/m on the flight and 11.18 kN/m on the landing, per metre width; the beam end B is continuous. Change the lengths, and leave the landing strip out to see what the notes’ numbers miss.",
           "Contoh 3 nota kursus: 15.04 kN/m pada flight dan 11.18 kN/m pada landing, per meter lebar; hujung beam B continuous. Ubah panjang, dan tinggalkan jalur landing untuk melihat apa yang tertinggal dalam nombor nota."],
    state: { La: 2600, Lb1: 200, Lb2: 1500, strip: "yes" },
    controls: [
      { k: "strip", type: "seg", label: ["Landing strip inside the span", "Jalur landing di dalam span"], opts: [["yes", ["Counted", "Dikira"]], ["no", ["Left out", "Ditinggalkan"]]] },
      { k: "La", type: "range", label: ["Clear length L<sub>a</sub>", "Panjang bersih L<sub>a</sub>"], min: 1800, max: 3600, step: 50, unit: "mm" },
      { k: "Lb2", type: "range", label: ["Landing L<sub>b2</sub>", "Landing L<sub>b2</sub>"], min: 900, max: 2500, step: 50, unit: "mm" },
      { k: "Lb1", type: "range", label: ["Beam L<sub>b1</sub>", "Beam L<sub>b1</sub>"], min: 150, max: 400, step: 25, unit: "mm" }
    ],
    calc: function (s) { return openWell({ La: s.La, Lb1: s.Lb1, Lb2: s.Lb2, nf: NF3, nL: NL3, strip: s.strip === "yes" }); },
    out: function (s, r) {
      return [
        { sym: "L", v: r.L, d: 3, unit: "m", sub: r.capped ? ["the landing counts as 1.8 m", "landing dikira sebagai 1.8 m"] : ["to the centre of the landing", "hingga ke tengah landing"] },
        { sym: "F", v: r.F, d: 2, unit: "kN", sub: s.strip === "yes" ? ["flight " + fx(r.Ff, 2) + " + landing " + fx(r.FL, 2), "flight " + fx(r.Ff, 2) + " + landing " + fx(r.FL, 2)] : ["flight only: " + fx(r.strip, 2) + " missing", "flight sahaja: " + fx(r.strip, 2) + " tertinggal"], tone: s.strip === "yes" ? "" : "bad" },
        { sym: "M = FL/10", v: r.M, d: 2, unit: "kN m", sub: ["span, and hogging at B", "span, dan hogging di B"] },
        { sym: "V<sub>A</sub> · V<sub>B</sub>", v: fx(r.VA, 2) + " · " + fx(r.VB, 2), unit: "kN", sub: ["V<sub>A</sub> goes to the landing", "V<sub>A</sub> pergi ke landing"] }
      ];
    },
    height: function (W) { return 178; },
    draw: function (g, s, r, W, H) {
      var x0 = 30, k = (W - 60) / Math.max(4.4, (s.La + Math.min(s.Lb1, 1800) / 2 + s.Lb2) / 1000), yb = 82, kq = 2.6, xf = x0 + r.lf * k, xA = x0 + r.L * k, xl0 = x0 + (s.La + Math.min(s.Lb1, 1800) / 2) / 1000 * k, xl1 = xl0 + s.Lb2 / 1000 * k, on = s.strip === "yes";
      g.rect(x0, yb - NF3 * kq, r.lf * k, NF3 * kq, "block"); g.text(x0 + r.lf * k / 2, yb - NF3 * kq - 5, fx(NF3, 2), "num", "m");
      g.rect(xf, yb - NL3 * kq, r.lL * k, NL3 * kq, on ? "block" : "mut dash"); g.text(xf + r.lL * k / 2, yb - NL3 * kq - 5, on ? fx(NL3, 2) : "0", on ? "num" : "bad sm", "m");
      g.rect(xl0, yb + 4, xl1 - xl0, 12, "conc"); g.text(Math.min(xl1, W - 4), yb + 28, g.L(["landing " + fx(s.Lb2, 0), "landing " + fx(s.Lb2, 0)]), "mu sm", "e");
      g.rect(x0 - s.Lb1 / 2000 * k, yb + 4, s.Lb1 / 1000 * k, 22, "colbox");
      g.line(x0, yb, xA, yb, "ink thick"); g.poly([[xA, yb], [xA - 6, yb + 4], [xA + 6, yb + 4], [xA, yb]], "ink");
      up(g, x0, yb + 66, yb + 30); up(g, xA, yb + 66, yb + 38);
      g.text(x0 + 9, yb + 62, fx(r.VB, 2), "ac"); g.text(xA - 9, yb + 62, fx(r.VA, 2), "ac", "e");
      g.text(x0 - 8, yb - 6, "B", "num", "e"); g.text(xA + 9, yb - 6, "A", "num");
      g.text(x0 - 12, 14, "M_B = " + fx(r.M, 2), "bad sm");
      g.dim(x0, H - 10, xf, H - 10, "", "mut"); g.dim(xf, H - 10, xA, H - 10, "", "mut"); g.text(x0 + r.lf * k / 2, H - 16, fx(r.lf, 3), "mu sm", "m"); g.text(xf + r.lL * k / 2, H - 16, fx(r.lL, 3), "mu sm", "m");
    },
    note: function (s, r) {
      var cap = r.capped ? [" (a landing deeper than 1.8 m counts as 1.8 m)", " (landing yang lebih dalam daripada 1.8 m dikira sebagai 1.8 m)"] : ["", ""];
      return s.strip === "yes"
        ? ["The span ends at the centre of the landing, " + fx(r.lL * 1000, 0) + " mm in" + cap[0] + ", so that strip is part of the span and carries the landing’s load: F = " + fx(NF3, 2) + " × " + fx(r.lf, 3) + " + " + fx(NL3, 2) + " × " + fx(r.lL, 3) + " = " + fx(r.F, 2) + " kN. V<sub>A</sub> = " + fx(r.VA, 2) + " kN/m is what the flight puts on the landing (§4).",
           "Span berakhir di tengah landing, " + fx(r.lL * 1000, 0) + " mm ke dalam" + cap[1] + ", jadi jalur itu sebahagian daripada span dan memikul load landing: F = " + fx(NF3, 2) + " × " + fx(r.lf, 3) + " + " + fx(NL3, 2) + " × " + fx(r.lL, 3) + " = " + fx(r.F, 2) + " kN. V<sub>A</sub> = " + fx(r.VA, 2) + " kN/m ialah apa yang diletakkan oleh flight pada landing (§4)."]
        : ["With the landing strip left out, as in the course notes’ Example 3, F = " + fx(r.F, 2) + " kN and M = " + fx(r.M, 2) + " kN m: " + fx(r.strip, 2) + " kN, " + fx(100 * r.strip / (r.F + r.strip), 0) + " % of the load, is missing. V<sub>A</sub> falls to " + fx(r.VA, 2) + " kN/m, so the landing in §4 is under-loaded too.",
           "Dengan jalur landing ditinggalkan, seperti dalam Contoh 3 nota kursus, F = " + fx(r.F, 2) + " kN dan M = " + fx(r.M, 2) + " kN m: " + fx(r.strip, 2) + " kN, " + fx(100 * r.strip / (r.F + r.strip), 0) + " % daripada load, tertinggal. V<sub>A</sub> jatuh kepada " + fx(r.VA, 2) + " kN/m, jadi landing dalam §4 juga kurang load."];
    }
  });

  /* ------------------------------------------------------------------ §4: the landing as a slab between walls (Example 3) */
  var BL = 1500;
  function landing(s) {
    var nL = nd(s.hL, E3.fin, E3.qk), ow = openWell({ La: E3.La, Lb1: E3.Lb1, Lb2: E3.Lb2, nf: NF3, nL: nL }), r = { nL: nL, VA: ow.VA, own: nL * BL / 1000 };
    r.wL = r.own + ow.VA; r.ML = r.wL * E3.LL * E3.LL / 8; r.VL = r.wL * E3.LL / 2; r.dL = s.hL - CN - (s.layer === "inner" ? 10 : 0) - 5;
    r.f = flex(r.ML, r.dL, BL); r.prov = s.n * Math.PI * 25; r.sL = (BL - 2 * CN - 10) / (s.n - 1); r.smax = Math.min(2 * s.hL, 250);
    r.df = defl(r.f.As, r.prov, BL, r.dL, E3.LL, 1.0); r.VRd = shear(r.prov, r.dL, BL);
    r.okK = r.f.ok; r.okAs = r.okK && Math.max(r.f.As, r.f.Asmin) <= r.prov && r.prov <= 0.04 * BL * s.hL; r.okS = r.sL <= r.smax + 1e-9; r.okV = r.VL <= r.VRd; r.okD = r.okK && r.df.act <= r.df.all;
    return r;
  }
  RZMini.add("u2-land", {
    title: ["The landing: load, steel and deflection", "Landing: load, steel dan deflection"],
    lead: ["The landing of Example 3: 1.5 m deep, spanning 3.4 m between walls, with H10 bars. Change its thickness, the number of bars and their layer: bending is easy to satisfy, deflection is not.",
           "Landing dalam Contoh 3: sedalam 1.5 m, merentang 3.4 m di antara dinding, dengan bar H10. Ubah ketebalan, bilangan bar dan lapisannya: bending mudah dipenuhi, deflection tidak."],
    state: { hL: 150, n: 17, layer: "inner" },
    controls: [
      { k: "hL", type: "range", label: ["Landing thickness h<sub>L</sub>", "Ketebalan landing h<sub>L</sub>"], min: 150, max: 250, step: 10, unit: "mm" },
      { k: "n", type: "range", label: ["H10 bars in the 1.5 m", "Bar H10 dalam 1.5 m"], min: 7, max: 24, step: 1 },
      { k: "layer", type: "seg", label: ["Landing bars", "Bar landing"], opts: [["inner", ["Inner layer", "Lapisan dalam"]], ["outer", ["Outer layer", "Lapisan luar"]]] }
    ],
    calc: landing,
    out: function (s, r) {
      var o = [
        { sym: "w<sub>L</sub> = n<sub>L</sub>b<sub>L</sub> + V<sub>A</sub>", v: r.wL, d: 2, unit: "kN/m", sub: fx(r.own, 2) + " + " + fx(r.VA, 2) },
        { sym: "M<sub>L</sub> = w<sub>L</sub>L<sub>L</sub>²/8", v: r.ML, d: 2, unit: "kN m", sub: "d<sub>L</sub> = " + fx(r.dL, 0) + " mm" }
      ];
      if (!r.okK) { o.push({ sym: "K", v: fx(r.f.K, 3), tone: "bad", sub: ["> 0.167: the landing is too thin", "> 0.167: landing terlalu nipis"] }); return o; }
      o.push({ sym: "A<sub>s</sub>", v: r.f.As, d: 0, unit: "mm²", tone: r.okAs && r.okS ? "good" : "bad", sub: [s.n + "H10 = " + fx(r.prov, 0) + " at " + fx(r.sL, 0) + " mm" + (r.okS ? "" : " > " + r.smax), s.n + "H10 = " + fx(r.prov, 0) + " pada " + fx(r.sL, 0) + " mm" + (r.okS ? "" : " > " + r.smax)] });
      o.push({ sym: ["L<sub>L</sub>/d<sub>L</sub> : limit", "L<sub>L</sub>/d<sub>L</sub> : had"], v: fx(r.df.act, 1) + (r.okD ? " ≤ " : " > ") + fx(r.df.all, 1), tone: r.okD ? "good" : "bad", sub: ["Eq. 7.16" + r.df.b16 + ": " + fx(r.df.basic, 2) + " × " + fx(r.df.F2, 3), "Eq. 7.16" + r.df.b16 + ": " + fx(r.df.basic, 2) + " × " + fx(r.df.F2, 3)] });
      return o;
    },
    height: function (W) { return 186; },
    draw: function (g, s, r, W, H) {
      var x0 = 34, x1 = W - 34, yb = 78, kq = 1.25, h1 = r.own * kq, h2 = r.VA * kq, bw = x1 - x0, m = Math.max(r.df.act, r.df.all || 0, 36), ya = 128, bx = 92, bl = W - bx - 44;
      g.rect(x0, yb - h1, bw, h1, "block"); g.rect(x0, yb - h1 - h2, bw, h2, "mdiag");
      g.text((x0 + x1) / 2, yb - h1 / 2 + 4, g.L(["own load ", "load sendiri "]) + fx(r.own, 2), "num", "m"); g.text((x0 + x1) / 2, yb - h1 - h2 / 2 + 4, g.L(["flights V_A ", "flight V_A "]) + fx(r.VA, 2), "num", "m");
      g.line(x0, yb, x1, yb, "ink thick"); g.poly([[x0, yb], [x0 - 7, yb + 11], [x0 + 7, yb + 11], [x0, yb]], "ink"); g.poly([[x1, yb], [x1 - 7, yb + 11], [x1 + 7, yb + 11], [x1, yb]], "ink");
      g.text((x0 + x1) / 2, yb + 15, "L_L = 3.4 m", "mu sm", "m");
      if (!r.okK) return;
      g.text(8, ya + 10, g.L(["actual", "sebenar"]), "mu sm"); g.rect(bx, ya, bl, 12, "track"); g.rect(bx, ya, bl * r.df.act / m, 12, r.okD ? "barmut" : "zbad"); g.text(bx + bl * r.df.act / m + 5, ya + 10, fx(r.df.act, 1), r.okD ? "num" : "bad");
      g.text(8, ya + 32, g.L(["limit", "had"]), "mu sm"); g.rect(bx, ya + 22, bl, 12, "track"); g.rect(bx, ya + 22, bl * r.df.all / m, 12, "baracc"); g.text(bx + bl * r.df.all / m + 5, ya + 32, fx(r.df.all, 1), "ac");
    },
    note: function (s, r) {
      if (!r.okK) return ["K = " + fx(r.f.K, 3) + " is above 0.167: the landing is too thin for its moment.", "K = " + fx(r.f.K, 3) + " melebihi 0.167: landing terlalu nipis untuk moment-nya."];
      var cap = r.df.F2 >= 1.5 - 1e-9, lay = s.layer === "inner" ? ["", ""] : [" The outer layer gains 10 mm of depth, and the drawing must then show the landing bars under the flight bars.", " Lapisan luar menambah 10 mm kedalaman, dan lukisan mesti menunjukkan bar landing di bawah bar flight."],
          bend = r.okAs ? (r.okS ? ["Bending and shear pass", "Bending dan shear lulus"] : ["The steel is enough but the bars are " + fx(r.sL, 0) + " mm apart, over the limit of " + r.smax + " mm", "Steel mencukupi tetapi jarak bar " + fx(r.sL, 0) + " mm, melebihi had " + r.smax + " mm"]) : ["Bending fails: " + s.n + "H10 give " + fx(r.prov, 0) + " mm², less than " + fx(Math.max(r.f.As, r.f.Asmin), 0), "Bending gagal: " + s.n + "H10 memberi " + fx(r.prov, 0) + " mm², kurang daripada " + fx(Math.max(r.f.As, r.f.Asmin), 0)];
      return r.okD
        ? [bend[0] + ", and deflection passes: " + fx(r.df.act, 1) + " ≤ " + fx(r.df.all, 1) + ". A thicker landing is heavier (w<sub>L</sub> = " + fx(r.wL, 2) + " kN/m, and the flight’s span carries the heavier strip too), but d<sub>L</sub> grows faster than the load." + lay[0],
           bend[1] + ", dan deflection lulus: " + fx(r.df.act, 1) + " ≤ " + fx(r.df.all, 1) + ". Landing yang lebih tebal lebih berat (w<sub>L</sub> = " + fx(r.wL, 2) + " kN/m, dan span flight turut memikul jalur yang lebih berat), tetapi d<sub>L</sub> bertambah lebih cepat daripada load." + lay[1]]
        : [bend[0] + ", but deflection fails: " + fx(r.df.act, 1) + " > " + fx(r.df.all, 1) + ". " + (cap ? "More bars no longer help: A<sub>s,prov</sub>/A<sub>s,req</sub> counts up to 1.5 only. Thicken the landing." : "More bars raise the limit only until A<sub>s,prov</sub>/A<sub>s,req</sub> reaches 1.5, a limit of " + fx(Math.min(r.df.basic * 1.5, 40), 1) + ": " + (Math.min(r.df.basic * 1.5, 40) < r.df.act ? "still short, so thicken the landing." : "enough here, but a thicker landing is the lasting cure.")) + lay[0],
           bend[1] + ", tetapi deflection gagal: " + fx(r.df.act, 1) + " > " + fx(r.df.all, 1) + ". " + (cap ? "Bar tambahan tidak lagi membantu: A<sub>s,prov</sub>/A<sub>s,req</sub> dikira sehingga 1.5 sahaja. Tebalkan landing." : "Bar tambahan menaikkan had hanya sehingga A<sub>s,prov</sub>/A<sub>s,req</sub> mencapai 1.5, iaitu had " + fx(Math.min(r.df.basic * 1.5, 40), 1) + ": " + (Math.min(r.df.basic * 1.5, 40) < r.df.act ? "masih tidak cukup, jadi tebalkan landing." : "cukup di sini, tetapi landing yang lebih tebal ialah penyelesaian yang kekal.")) + lay[1]];
    }
  });

  /* ------------------------------------------------------------------ §5: a landing shared by two flights at right angles (Example 4) */
  var E4 = { R: 170, G: 255, nG: 10, fin: 1.0, qk: 3, tA: 200, tB: 200, p: 10, sp: 175 };
  function quarter(s) {
    var nf = nd(tOf(E4.R, E4.G, s.h), E4.fin, E4.qk), nL = nd(s.h, E4.fin, E4.qk), sh = s.share === "half" ? 0.5 : 1, lf = (E4.nG * E4.G + E4.tA / 2) / 1000, lL = (s.land + E4.tB / 2) / 1000, L = lf + lL,
        Ff = nf * lf, FL = sh * nL * lL, F = Ff + FL, M = F * L / 10, VA = (Ff * (lL + lf / 2) + FL * lL / 2 + M) / L, d = s.h - CN - E4.p / 2, f = flex(M, d, 1000), prov = barA(E4.p, E4.sp), df = defl(f.As, prov, 1000, d, L, 1.3);
    return { nf: nf, nL: nL, sh: sh, lf: lf, lL: lL, L: L, Ff: Ff, FL: FL, F: F, M: M, VA: VA, VB: F - VA, d: d, f: f, prov: prov, df: df, okAs: f.ok && Math.max(f.As, f.Asmin) <= prov, okD: f.ok && df.act <= df.all };
  }
  RZMini.add("u2-quarter", {
    title: ["A landing in two spans: half its load in each", "Landing dalam dua span: separuh load-nya dalam setiap satu"],
    lead: ["The course notes’ Example 4: a flight from a beam (A, continuous) through the quarter landing to a wall (B), with H10-175. Put half or all of the landing’s load in this span, and change the landing and the thickness.",
           "Contoh 4 nota kursus: flight dari beam (A, continuous) melalui quarter landing ke dinding (B), dengan H10-175. Letakkan separuh atau semua load landing dalam span ini, dan ubah landing serta ketebalan."],
    state: { share: "half", land: 1500, h: 150 },
    controls: [
      { k: "share", type: "seg", label: ["Landing load in this span", "Load landing dalam span ini"], opts: [["half", ["Half (shared)", "Separuh (dikongsi)"]], ["full", ["All of it", "Semuanya"]]] },
      { k: "land", type: "range", label: ["Landing, to the wall face", "Landing, hingga muka dinding"], min: 1000, max: 2000, step: 50, unit: "mm" },
      { k: "h", type: "range", label: ["Waist and landing h", "Waist dan landing h"], min: 125, max: 200, step: 5, unit: "mm" }
    ],
    calc: quarter,
    out: function (s, r) {
      var o = [
        { sym: "F", v: r.F, d: 2, unit: "kN", sub: ["flight " + fx(r.Ff, 2) + " + landing " + fx(r.FL, 2), "flight " + fx(r.Ff, 2) + " + landing " + fx(r.FL, 2)] },
        { sym: "M = FL/10", v: r.M, d: 2, unit: "kN m", sub: "L = " + fx(r.L, 2) + " m" }
      ];
      if (!r.f.ok) { o.push({ sym: "K", v: fx(r.f.K, 3), tone: "bad", sub: "> 0.167" }); return o; }
      o.push({ sym: "A<sub>s</sub>", v: r.f.As, d: 0, unit: "mm²/m", tone: r.okAs ? "good" : "bad", sub: ["H10-175 gives " + fx(r.prov, 0), "H10-175 memberi " + fx(r.prov, 0)] });
      o.push({ sym: ["L/d : limit", "L/d : had"], v: fx(r.df.act, 1) + (r.okD ? " ≤ " : " > ") + fx(r.df.all, 1), tone: r.okD ? "good" : "bad", sub: ["K = 1.3, d = " + fx(r.d, 0) + " mm", "K = 1.3, d = " + fx(r.d, 0) + " mm"] });
      return o;
    },
    height: function (W) { return 172; },
    draw: function (g, s, r, W, H) {
      var x0 = 30, k = (W - 60) / 4.85, yb = 86, kq = 2.6, xf = x0 + r.lf * k, xB = x0 + r.L * k, hf = r.nf * kq, hL = r.nL * kq, half = s.share === "half";
      g.rect(x0, yb - hf, r.lf * k, hf, "block"); g.text(x0 + r.lf * k / 2, yb - hf - 5, fx(r.nf, 2), "num", "m");
      if (half) g.rect(xf, yb - hL, r.lL * k, hL, "mut dash");
      g.rect(xf, yb - hL * r.sh, r.lL * k, hL * r.sh, "block"); g.text(xf + r.lL * k / 2, yb - hL - 5, half ? "½ × " + fx(r.nL, 2) : fx(r.nL, 2), half ? "ac sm" : "num", "m");
      g.line(x0, yb, xB, yb, "ink thick"); g.rect(x0 - 8, yb - 12, 8, 30, "colbox"); g.poly([[xB, yb], [xB - 7, yb + 12], [xB + 7, yb + 12], [xB, yb]], "ink");
      up(g, x0, yb + 46, yb + 18); up(g, xB, yb + 46, yb + 14);
      g.text(x0 + 9, yb + 42, fx(r.VA, 2), "ac"); g.text(xB - 9, yb + 42, fx(r.VB, 2), "ac", "e");
      g.text(x0 - 4, 14, "M_A = " + fx(r.M, 2), "bad sm"); g.text(x0 - 12, yb + 4, "A", "num", "e"); g.text(xB + 10, yb + 4, "B", "num");
      g.dim(x0, H - 10, xf, H - 10, "", "mut"); g.dim(xf, H - 10, xB, H - 10, "", "mut"); g.text(x0 + r.lf * k / 2, H - 16, fx(r.lf, 2), "mu sm", "m"); g.text(xf + r.lL * k / 2, H - 16, fx(r.lL, 2), "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.f.ok) return ["K = " + fx(r.f.K, 3) + " is above 0.167: the waist is too thin.", "K = " + fx(r.f.K, 3) + " melebihi 0.167: waist terlalu nipis."];
      var v = r.okAs && r.okD ? ["H10-175 passes bending and deflection", "H10-175 lulus bending dan deflection"] : !r.okAs && !r.okD ? ["H10-175 fails bending and deflection", "H10-175 gagal bending dan deflection"] : !r.okAs ? ["H10-175 fails bending", "H10-175 gagal bending"] : ["H10-175 fails deflection", "H10-175 gagal deflection"];
      return s.share === "half"
        ? ["The landing lies in two spans at right angles, so this span takes half of its load: " + fx(r.nL, 2) + "/2 = " + fx(r.nL / 2, 2) + " kN/m² over " + fx(r.lL, 2) + " m. F = " + fx(r.F, 2) + " kN, M = " + fx(r.M, 2) + " kN m and A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m: " + v[0] + ". The other flight must carry the other half.",
           "Landing berada dalam dua span yang bersudut tepat, jadi span ini mengambil separuh load-nya: " + fx(r.nL, 2) + "/2 = " + fx(r.nL / 2, 2) + " kN/m² sepanjang " + fx(r.lL, 2) + " m. F = " + fx(r.F, 2) + " kN, M = " + fx(r.M, 2) + " kN m dan A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m: " + v[1] + ". Flight yang satu lagi mesti memikul separuh yang lain."]
        : ["With all of the landing’s load in this span, F = " + fx(r.F, 2) + " kN, M = " + fx(r.M, 2) + " kN m and A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m: " + v[0] + ". That is right for a landing carried by this flight alone; for a landing shared with a second flight it counts the same load twice.",
           "Dengan semua load landing dalam span ini, F = " + fx(r.F, 2) + " kN, M = " + fx(r.M, 2) + " kN m dan A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m: " + v[1] + ". Ini betul bagi landing yang dipikul oleh flight ini sahaja; bagi landing yang dikongsi dengan flight kedua, load yang sama dikira dua kali."];
    }
  });

  /* ------------------------------------------------------------------ §6: a flight built into walls (Worked Example 1.1 of Unit 1) */
  var NF1 = nd(tOf(175, 260, 125), 1.2, 4), L1 = 2.85, H1 = 125, SP = [250, 225, 200, 175, 150, 125, 100];
  function walls(s) {
    var r = { bld: s.bF - 150 * s.nw, bef: s.bF + 75 * s.nw, d: H1 - CN - s.bar / 2, M0: NF1 * L1 * L1 / 10 }, i;
    r.kw = r.bld / r.bef; r.nfw = r.kw * NF1; r.F = r.nfw * L1; r.M = r.F * L1 / 10; r.f = flex(r.M, r.d, 1000); r.need = Math.max(r.f.As, r.f.Asmin);
    for (i = 0; i < SP.length; i++) if (barA(s.bar, SP[i]) >= r.need) { r.sp = SP[i]; r.prov = barA(s.bar, SP[i]); break; }
    return r;
  }
  RZMini.add("u2-walls", {
    title: ["Built into walls: the loaded width and the effective breadth", "Dibina ke dalam dinding: loaded width dan effective breadth"],
    lead: ["The flight of Worked Example 1.1 (Unit 1: 15.66 kN/m², L = 2.85 m, both ends continuous, h = 125 mm), looking along the span. Build it into walls on one or both sides and change its width.",
           "Flight dalam Worked Example 1.1 (Unit 1: 15.66 kN/m², L = 2.85 m, kedua-dua hujung continuous, h = 125 mm), dilihat di sepanjang span. Bina ke dalam dinding pada satu atau kedua-dua sisi dan ubah lebarnya."],
    state: { nw: 2, bF: 1200, bar: 8 },
    controls: [
      { k: "nw", type: "seg", label: ["Walls along the sides", "Dinding di sepanjang sisi"], opts: [[0, ["None", "Tiada"]], [1, ["One", "Satu"]], [2, ["Both", "Kedua-dua"]]] },
      { k: "bF", type: "range", label: ["Width of the flight b<sub>F</sub>", "Lebar flight b<sub>F</sub>"], min: 900, max: 1800, step: 50, unit: "mm" },
      { k: "bar", type: "seg", label: ["Main bars", "Bar utama"], opts: [[8, "H8"], [10, "H10"]] }
    ],
    calc: walls,
    out: function (s, r) {
      return [
        { sym: "b<sub>ld</sub> · b<sub>eff</sub>", v: fx(r.bld, 0) + " · " + fx(r.bef, 0), unit: "mm", sub: s.nw ? ["b<sub>F</sub> − 150n<sub>w</sub> · b<sub>F</sub> + 75n<sub>w</sub>", "b<sub>F</sub> − 150n<sub>w</sub> · b<sub>F</sub> + 75n<sub>w</sub>"] : ["no wall: the whole width", "tiada dinding: seluruh lebar"] },
        { sym: "κ<sub>w</sub> = b<sub>ld</sub>/b<sub>eff</sub>", v: r.kw, d: 3, sub: "n′<sub>f</sub> = " + fx(r.nfw, 2) + " kN/m²" },
        { sym: "M = FL/10", v: r.M, d: 2, unit: "kN m", sub: s.nw ? [fx(100 * r.kw, 0) + " % of " + fx(r.M0, 2) + " clear of walls", fx(100 * r.kw, 0) + " % daripada " + fx(r.M0, 2) + " tanpa dinding"] : ["per metre width", "per meter lebar"] },
        { sym: ["Main bars", "Bar utama"], v: r.sp ? "H" + s.bar + "-" + r.sp : "–", tone: r.sp ? "good" : "bad", sub: "A<sub>s</sub> = " + fx(r.f.As, 0) + (r.sp ? "; " + fx(r.prov, 0) + " mm²/m" : " mm²/m") }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var k = (W - 96) / 1800, xc = W / 2, xl = xc - s.bF * k / 2, xr = xc + s.bF * k / 2, yt = 84, th = 20, wl = s.nw >= 1, wr = s.nw >= 2, ch = 110 * k, a = xl + (wl ? 150 * k : 0), b = xr - (wr ? 150 * k : 0), el = xl - (wl ? 75 * k : 0), er = xr + (wr ? 75 * k : 0), i, n = 7;
      if (wl) g.rect(xl - 34, yt - 46, 34, 104, "colbox"); if (wr) g.rect(xr, yt - 46, 34, 104, "colbox");
      g.rect(xl - (wl ? ch : 0), yt, s.bF * k + (wl ? ch : 0) + (wr ? ch : 0), th, "conc");
      if (wl) g.rect(xl, yt - 30, 150 * k, 30, "zbad"); if (wr) g.rect(b, yt - 30, 150 * k, 30, "zbad");
      g.rect(a, yt - 30, b - a, 30, "block"); for (i = 0; i <= n; i++) g.line(a + (b - a) * i / n, yt - 30, a + (b - a) * i / n, yt - 2, "mut");
      g.dim(a, yt - 42, b, yt - 42, "b_ld = " + fx(r.bld, 0), "acc"); if (s.nw) g.text(8, 14, g.L(["150 mm strip: no design load", "jalur 150 mm: tiada design load"]), "bad sm");
      g.dim(el, yt + th + 16, er, yt + th + 16, "", "mut"); g.text(xc, yt + th + 34, "b_eff = " + fx(r.bef, 0), "mu sm", "m");
      g.dim(xl, yt + th + 50, xr, yt + th + 50, "", "mut"); g.text(xc, H - 2, "b_F = " + fx(s.bF, 0), "mu sm", "m");
    },
    note: function (s, r) {
      var bars = r.sp ? ["H" + s.bar + "-" + r.sp + " (" + fx(r.prov, 0) + " mm²/m) covers A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m with d = " + fx(r.d, 0) + " mm", "H" + s.bar + "-" + r.sp + " (" + fx(r.prov, 0) + " mm²/m) memenuhi A<sub>s</sub> = " + fx(r.f.As, 0) + " mm²/m dengan d = " + fx(r.d, 0) + " mm"] : ["no spacing of H" + s.bar + " from 100 mm gives " + fx(r.need, 0) + " mm²/m", "tiada jarak H" + s.bar + " dari 100 mm yang memberi " + fx(r.need, 0) + " mm²/m"];
      return s.nw === 0
        ? ["Clear of walls the whole width is loaded and resists: κ<sub>w</sub> = 1, M = " + fx(r.M, 2) + " kN m/m, and " + bars[0] + ". Unit 1 chose H10-225 for this flight.", "Tanpa dinding, seluruh lebar menerima load dan menahannya: κ<sub>w</sub> = 1, M = " + fx(r.M, 2) + " kN m/m, dan " + bars[1] + ". Unit 1 memilih H10-225 bagi flight ini."]
        : ["A 150 mm strip next to " + (s.nw === 2 ? "each wall" : "the wall") + " carries no design load, and the section gains 75 mm there: " + fx(r.bld, 0) + " mm of load is resisted by " + fx(r.bef, 0) + " mm, so each metre of b<sub>eff</sub> carries κ<sub>w</sub> = " + fx(r.kw, 3) + " of the load. M = " + fx(r.M, 2) + " kN m per metre of b<sub>eff</sub>; " + bars[0] + ". A narrow flight gains the most.",
           "Jalur 150 mm di sebelah " + (s.nw === 2 ? "setiap dinding" : "dinding") + " tidak memikul design load, dan section bertambah 75 mm di situ: load selebar " + fx(r.bld, 0) + " mm ditahan oleh " + fx(r.bef, 0) + " mm, jadi setiap meter b<sub>eff</sub> memikul κ<sub>w</sub> = " + fx(r.kw, 3) + " daripada load. M = " + fx(r.M, 2) + " kN m per meter b<sub>eff</sub>; " + bars[1] + ". Flight yang sempit mendapat manfaat paling besar."];
    }
  });
})();
