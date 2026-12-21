/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 1 (Staircases I: stairs spanning along their length), in §2 to §5 of the notes
   (§1 names the parts and §6 is detailing: no variable to move):
     u1-geo    §2  storey height, risers and going -> R, 2R + G, flights and the by-law verdict
     u1-load   §3  h, R, G, q_k -> y, t, g_k and n_d of the flight, against a landing of the same thickness   (Eqs (1.1) to (1.4))
     u1-beam   §4  flight, landing and end conditions -> L, F, M, V_A, V_B and the deflection factor K        (Eqs (1.5) to (1.7))
     u1-waist  §5  M and h -> d, K, z, A_s, A_s,min and the bars, with the spacing limit                       (Eqs (1.8), (1.9))
   The framework is ../../shared/mini.js. Starting values: the storey of Concept check 1 (§2), Worked Example 1.1
   (§3), Faded Example 1.2 (§4, §5). web/functest_mini.cjs checks the numbers against the notes and the Staircase
   Lab (waistOf, loadsOf, analyse in labs/staircase.html). Fixed and said on the page: finishes 1.2 kN/m2, concrete
   25 kN/m3; in §4 the loads and supports of Faded Example 1.2; in §5 C25/30, cover 25 mm, a 1 m strip. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function up(g, x, yTail, yTip, cls) { g.line(x, yTail, x, yTip + 2, cls || "acc"); g.poly([[x - 5, yTip + 9], [x, yTip + 1], [x + 5, yTip + 9]], cls || "acc"); }
  function barA(p, s) { return Math.PI * p * p / 4 * 1000 / s; }

  /* ------------------------------------------------------------------ §2: geometry and the by-laws */
  RZMini.add("u1-geo", {
    title: ["Risers, going and the by-laws", "Riser, going dan by-law"],
    lead: ["The storey of Concept check 1: 3.5 m. Change the number of risers and the going: the rise must stay at or under 180 mm, the going at or over 255 mm, and 2R + G near 600 mm.",
           "Tingkat dalam Concept check 1: 3.5 m. Ubah bilangan riser dan going: rise mesti kekal pada atau di bawah 180 mm, going pada atau melebihi 255 mm, dan 2R + G hampir 600 mm."],
    state: { n: 20, G: 260, H: 3500 },
    controls: [
      { k: "n", type: "range", label: ["Number of risers n", "Bilangan riser n"], min: 10, max: 30, step: 1 },
      { k: "G", type: "range", label: ["Going G", "Going G"], min: 220, max: 320, step: 5, unit: "mm" },
      { k: "H", type: "range", label: ["Storey height H", "Tinggi tingkat H"], min: 2400, max: 4500, step: 50, unit: "mm" }
    ],
    calc: function (s) {
      var R = s.H / s.n, fl = s.n > 16 ? 2 : 1, nF = Math.ceil(s.n / fl), c = 2 * R + s.G;
      return { R: R, fl: fl, nF: nF, c: c, okR: R <= 180 + 1e-9, okG: s.G >= 255, okN: nF <= 16, okC: c >= 550 - 1e-9 && c <= 700 + 1e-9, nmin: Math.ceil(s.H / 180 - 1e-9), plan: (s.n - fl) * s.G };
    },
    out: function (s, r) {
      var legal = r.okR && r.okG && r.okN;
      return [
        { sym: "R = H/n", v: r.R, d: 1, unit: "mm", sub: (r.okR ? "≤" : ">") + " 180; n ≥ H/180 = " + r.nmin },
        { sym: "2R + G", v: r.c, d: 0, unit: "mm", sub: r.okC ? ["comfortable: 550 to 700", "selesa: 550 hingga 700"] : ["outside 550 to 700", "di luar 550 hingga 700"] },
        { sym: ["Flights", "Flight"], v: r.fl + " × " + r.nF, sub: [r.okN ? "risers each, ≤ 16" : "risers each: more than 16", r.okN ? "riser setiap satu, ≤ 16" : "riser setiap satu: melebihi 16"] },
        { sym: "UBBL", v: legal ? ["Legal", "Sah"] : ["Not legal", "Tidak sah"], tone: legal ? "good" : "bad", sub: legal ? (r.okC ? ["and comfortable; goings take " + fx(r.plan / 1000, 2) + " m on plan", "dan selesa; going mengambil " + fx(r.plan / 1000, 2) + " m pada pelan"] : ["but not comfortable: the two tests are separate", "tetapi tidak selesa: dua ujian ini berasingan"]) : [(!r.okR ? "rise over 180 mm" : !r.okG ? "going under 255 mm" : "more than 16 risers in a flight") + (r.okC ? ", although it is comfortable" : ""), (!r.okR ? "rise melebihi 180 mm" : !r.okG ? "going kurang daripada 255 mm" : "lebih daripada 16 riser dalam satu flight") + (r.okC ? ", walaupun ia selesa" : "")] }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 216; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 60) / 5200, (H - 44) / 3000), x0 = 22, y0 = H - 24, i, pts = [[x0, y0]], x = x0, y = y0, legal = r.okR && r.okG && r.okN, n = Math.min(r.nF, 16);
      for (i = 0; i < n; i++) { y -= r.R * k; pts.push([x, y]); if (i < n - 1) { x += s.G * k; pts.push([x, y]); } }
      pts.push([Math.min(x + 44, W - 6), y]); g.line(6, y0, x0, y0, "ink thick"); g.poly(pts, legal ? "ink thick" : "badl");
      g.dim(x0 - 10, y0, x0 - 10, y0 - r.R * k, "", "acc"); g.dim(x0, y0 + 10, x0 + s.G * k, y0 + 10, "", "acc"); g.text(x0 + s.G * k + 6, y0 + 14, "G = " + fx(s.G, 0) + ", R = " + fx(r.R, 0), "ac sm");
      g.text(W - 6, 16, g.L(["flight 1 of " + r.fl + ": " + r.nF + " risers", "flight 1 daripada " + r.fl + ": " + r.nF + " riser"]), r.okN ? "mu sm" : "bad sm", "e");
    },
    note: function (s, r) {
      return ["At least " + r.nmin + " risers are needed for " + fx(s.H, 0) + " mm (H/180, rounded up). With n = " + s.n + " the rise is " + fx(r.R, 1) + " mm" + (s.n > 16 ? ", and more than 16 risers means two flights with a landing between them" : "") + ". Each extra riser lowers the rise but adds one going to the length on plan. Comfort (2R + G = " + fx(r.c, 0) + " mm) is a separate test from the by-laws.",
              "Sekurang-kurangnya " + r.nmin + " riser diperlukan bagi " + fx(s.H, 0) + " mm (H/180, dibundarkan ke atas). Dengan n = " + s.n + ", rise ialah " + fx(r.R, 1) + " mm" + (s.n > 16 ? ", dan lebih daripada 16 riser bermakna dua flight dengan landing di antaranya" : "") + ". Setiap riser tambahan merendahkan rise tetapi menambah satu going kepada panjang pada pelan. Keselesaan (2R + G = " + fx(r.c, 0) + " mm) ialah ujian yang berasingan daripada by-law."];
    }
  });

  /* ------------------------------------------------------------------ §3: average thickness and load on plan */
  var FIN = 1.2;
  function loads(s) { var hyp = Math.sqrt(s.R * s.R + s.G * s.G), y = s.h * hyp / s.G, t = y + s.R / 2, gkf = 25 * t / 1000 + FIN, gkL = 25 * s.h / 1000 + FIN; return { y: y, t: t, gkf: gkf, ndf: 1.35 * gkf + 1.5 * s.qk, gkL: gkL, ndL: 1.35 * gkL + 1.5 * s.qk }; }
  RZMini.add("u1-load", {
    title: ["From the waist to a load on plan", "Daripada waist kepada load on plan"],
    lead: ["Worked Example 1.1 (finishes 1.2 kN/m²). The dashed line is the average thickness t = y + R/2, measured vertically. Change the waist, the rise and the going, and compare the flight with a landing of the same thickness.",
           "Worked Example 1.1 (finishes 1.2 kN/m²). Garisan putus-putus ialah average thickness t = y + R/2, diukur secara menegak. Ubah waist, rise dan going, dan bandingkan flight dengan landing yang sama tebal."],
    state: { h: 125, R: 175, G: 260, qk: 4 },
    controls: [
      { k: "h", type: "range", label: ["Waist h", "Waist h"], min: 100, max: 250, step: 5, unit: "mm" },
      { k: "R", type: "range", label: ["Rise R", "Rise R"], min: 150, max: 190, step: 5, unit: "mm" },
      { k: "G", type: "range", label: ["Going G", "Going G"], min: 240, max: 320, step: 5, unit: "mm" },
      { k: "qk", type: "range", label: ["Imposed load q<sub>k</sub>", "Imposed load q<sub>k</sub>"], min: 2, max: 5, step: 0.5, unit: "kN/m²", d: 1 }
    ],
    calc: loads,
    out: function (s, r) {
      return [
        { sym: "y = h√(R² + G²)/G", v: r.y, d: 1, unit: "mm", sub: "h/cos θ" },
        { sym: "t = y + R/2", v: r.t, d: 1, unit: "mm" },
        { sym: "g<sub>k</sub> = 25t + 1.2", v: r.gkf, d: 2, unit: "kN/m²", sub: ["landing: " + fx(r.gkL, 2), "landing: " + fx(r.gkL, 2)] },
        { sym: ["n<sub>d</sub>: flight · landing", "n<sub>d</sub>: flight · landing"], v: fx(r.ndf, 2) + " · " + fx(r.ndL, 2), unit: "kN/m²", sub: ["ratio " + fx(r.ndf / r.ndL, 2), "nisbah " + fx(r.ndf / r.ndL, 2)] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 120) / 960, (H - 30) / 920), x0 = 40, yb = H - 16 - r.y * k, i, pts = [[x0, yb]], G = s.G * k, R = s.R * k, y = r.y * k, c = s.G / Math.sqrt(s.R * s.R + s.G * s.G), sn = s.R / Math.sqrt(s.R * s.R + s.G * s.G), ax = x0 + 1.5 * G, ay = yb - 1.5 * R, xm = x0 + 2.5 * G;
      for (i = 1; i <= 3; i++) { pts.push([x0 + (i - 1) * G, yb - i * R]); pts.push([x0 + i * G, yb - i * R]); }
      pts.push([x0 + 3 * G, yb - 3 * R + y]); pts.push([x0, yb + y]); pts.push([x0, yb]); g.poly(pts, "conc");
      g.line(x0, yb, x0 + 3 * G, yb - 3 * R, "mut dash"); g.line(x0, yb - R / 2, x0 + 3 * G, yb - 3.5 * R, "gold dash thick");
      g.line(ax, ay, ax + s.h * k * sn, ay + s.h * k * c, "ink"); g.text(ax + s.h * k * sn + 5, ay + s.h * k * c + 12, "h = " + fx(s.h, 0), "mu sm");
      g.dim(xm, yb - 2.5 * R, xm, yb - 2.5 * R + y, "", "acc"); g.text(xm + 7, yb - 2.5 * R + y / 2 + 4, "y = " + fx(r.y, 1), "ac sm");
      g.text(x0 + 3 * G + 6, yb - 3.5 * R + 4, "t = " + fx(r.t, 1), "num");
    },
    note: function (s, r) {
      return ["The waist is measured square to the soffit, so its vertical thickness is larger: y = " + fx(s.h, 0) + "/cos θ = " + fx(r.y, 1) + " mm. Each step adds a triangle of average height R/2, so t = " + fx(r.t, 1) + " mm and the flight weighs 25 × " + fx(r.t / 1000, 4) + " = " + fx(25 * r.t / 1000, 2) + " kN/m² on plan. A steeper flight (larger R, smaller G) weighs more on plan. The flight carries " + fx(r.ndf / r.ndL, 2) + " times the landing: a ratio of 1.0 or less means a slip.",
              "Waist diukur berserenjang dengan soffit, maka ketebalan menegaknya lebih besar: y = " + fx(s.h, 0) + "/cos θ = " + fx(r.y, 1) + " mm. Setiap anak tangga menambah segi tiga dengan tinggi purata R/2, maka t = " + fx(r.t, 1) + " mm dan flight seberat 25 × " + fx(r.t / 1000, 4) + " = " + fx(25 * r.t / 1000, 2) + " kN/m² pada pelan. Flight yang lebih curam (R lebih besar, G lebih kecil) lebih berat pada pelan. Flight memikul " + fx(r.ndf / r.ndL, 2) + " kali landing: nisbah 1.0 atau kurang bermakna ada kesilapan."];
    }
  });

  /* ------------------------------------------------------------------ §4: the beam on plan */
  var FE = loads({ h: 175, R: 175, G: 260, qk: 4 }), BA = 250, BB = 200;
  RZMini.add("u1-beam", {
    title: ["The stair as a beam on plan", "Tangga sebagai beam on plan"],
    lead: ["Faded Example 1.2: 17.69 kN/m on the flight and 13.53 kN/m on the landing, per metre width, between a 250 mm beam at A and a 200 mm wall at B. Change the end conditions and the lengths.",
           "Faded Example 1.2: 17.69 kN/m pada flight dan 13.53 kN/m pada landing, bagi setiap meter lebar, di antara beam 250 mm di A dan dinding 200 mm di B. Ubah keadaan hujung dan panjang."],
    state: { ends: "A", flight: 2600, landing: 1500 },
    controls: [
      { k: "ends", type: "seg", label: ["Continuous ends", "Hujung continuous"], opts: [["none", ["None", "Tiada"]], ["A", ["A only", "A sahaja"]], ["both", ["Both", "Kedua-dua"]]] },
      { k: "flight", type: "range", label: ["Flight, on plan", "Flight, pada pelan"], min: 1500, max: 4000, step: 50, unit: "mm" },
      { k: "landing", type: "range", label: ["Landing", "Landing"], min: 0, max: 2500, step: 50, unit: "mm" }
    ],
    calc: function (s) {
      var segs = s.landing > 0 ? [[FE.ndf, (s.flight + BA / 2) / 1000], [FE.ndL, (s.landing + BB / 2) / 1000]] : [[FE.ndf, (s.flight + BA / 2 + BB / 2) / 1000]], L = 0, F = 0, mB = 0, x = 0, nc = s.ends === "none" ? 0 : s.ends === "A" ? 1 : 2, coef, M, MA, MB, VA;
      segs.forEach(function (q) { L += q[1]; }); segs.forEach(function (q) { var Fi = q[0] * q[1]; F += Fi; mB += Fi * (L - x - q[1] / 2); x += q[1]; });
      coef = nc >= 1 ? 10 : 8; M = F * L / coef; MA = nc >= 1 ? M : 0; MB = nc === 2 ? M : 0; VA = mB / L + (MA - MB) / L;
      return { segs: segs, L: L, F: F, coef: coef, M: M, MA: MA, MB: MB, VA: VA, VB: F - VA, K: [1, 1.3, 1.5][nc], nc: nc };
    },
    out: function (s, r) {
      return [
        { sym: "L", v: r.L, d: 3, unit: "m", sub: ["centre to centre, on plan", "pusat ke pusat, pada pelan"] },
        { sym: "F = Σn<sub>d</sub>l", v: r.F, d: 2, unit: "kN" },
        { sym: "M = FL/" + r.coef, v: r.M, d: 2, unit: "kN m", sub: r.nc ? ["span and continuous support", "span dan continuous support"] : ["both ends simple", "kedua-dua hujung simple"] },
        { sym: "V<sub>A</sub> · V<sub>B</sub>", v: fx(r.VA, 1) + " · " + fx(r.VB, 1), unit: "kN", sub: ["deflection factor K = " + fx(r.K, 1), "faktor deflection K = " + fx(r.K, 1)] }
      ];
    },
    height: function (W) { return 164; },
    draw: function (g, s, r, W, H) {
      var x0 = 30, x1 = W - 30, k = (x1 - x0) / 6.7, xB = x0 + r.L * k, yb = 86, x = x0, kq = 2.2;
      r.segs.forEach(function (q, i) { var w = q[1] * k; g.rect(x, yb - q[0] * kq, w, q[0] * kq, "block"); g.text(x + w / 2, yb - q[0] * kq - 5, fx(q[0], 2), "num", "m"); g.dim(x, H - 12, x + w, H - 12, fx(q[1], 3), "mut"); x += w; });
      g.line(x0, yb, xB, yb, "ink thick");
      if (r.MA) { g.rect(x0 - 8, yb - 12, 8, 30, "colbox"); g.text(x0 + 4, 16, "M_A = " + fx(r.MA, 2), "bad sm"); } else g.poly([[x0, yb], [x0 - 7, yb + 12], [x0 + 7, yb + 12], [x0, yb]], "ink");
      if (r.MB) { g.rect(xB, yb - 12, 8, 30, "colbox"); g.text(xB - 4, 16, "M_B = " + fx(r.MB, 2), "bad sm", "e"); } else g.poly([[xB, yb], [xB - 7, yb + 12], [xB + 7, yb + 12], [xB, yb]], "ink");
      up(g, x0, yb + 44, yb + 16); up(g, xB, yb + 44, yb + 16);
      g.text(x0 + 9, yb + 40, fx(r.VA, 1), "ac"); g.text(xB - 9, yb + 40, fx(r.VB, 1), "ac", "e");
      g.text(x0 - 6, yb + 4, "A", "num", "e"); g.text(xB + 12, yb + 4, "B", "num");
    },
    note: function (s, r) {
      return r.nc === 1
        ? ["One continuous end: M = FL/10 = " + fx(r.F, 2) + " × " + fx(r.L, 3) + "/10 = " + fx(r.M, 2) + " kN m, in the span and as the hogging moment at A. That moment adds M<sub>A</sub>/L = " + fx(r.MA / r.L, 1) + " kN to A’s reaction and takes it from B’s, so shear is checked at A. End span: K = 1.3.",
           "Satu hujung continuous: M = FL/10 = " + fx(r.F, 2) + " × " + fx(r.L, 3) + "/10 = " + fx(r.M, 2) + " kN m, dalam span dan sebagai hogging moment di A. Moment itu menambah M<sub>A</sub>/L = " + fx(r.MA / r.L, 1) + " kN kepada reaction A dan menolaknya daripada reaction B, maka shear disemak di A. End span: K = 1.3."]
        : r.nc === 2
          ? ["Both ends continuous: the same FL/10 = " + fx(r.M, 2) + " kN m in the span and over each support. The two hogging moments are equal, so they cancel in the reactions, which are those of the loads alone. K = 1.5.", "Kedua-dua hujung continuous: FL/10 = " + fx(r.M, 2) + " kN m yang sama dalam span dan di atas setiap support. Dua hogging moment itu sama, maka ia saling membatalkan dalam reaction, yang hanya bergantung pada load. K = 1.5."]
          : ["Both ends simply supported: M = FL/8 = " + fx(r.M, 2) + " kN m, a quarter more than FL/10, and no hogging moment. The reactions are those of the loads alone. K = 1.0, so deflection is harder to satisfy.", "Kedua-dua hujung simply supported: M = FL/8 = " + fx(r.M, 2) + " kN m, satu perempat lebih daripada FL/10, dan tiada hogging moment. Reaction hanya bergantung pada load. K = 1.0, maka deflection lebih sukar dipenuhi."];
    }
  });

  /* ------------------------------------------------------------------ §5: the waist as a slab */
  var FCK = 25, FCTM = 0.3 * Math.pow(FCK, 2 / 3), CN = 25;
  RZMini.add("u1-waist", {
    title: ["The waist in flexure: K, z, A<sub>s</sub> and the bars", "Waist dalam flexure: K, z, A<sub>s</sub> dan bar"],
    lead: ["Faded Example 1.2: a 1 m strip, C25/30, cover 25 mm. Change the moment and the waist: watch K, the lever arm and the steel, and the bars that satisfy both the area and the spacing limit min(2h, 250).",
           "Faded Example 1.2: jalur 1 m, C25/30, cover 25 mm. Ubah moment dan waist: perhatikan K, lever arm dan steel, serta bar yang memenuhi luas dan had jarak min(2h, 250)."],
    state: { M: 30.2, h: 175 },
    controls: [
      { k: "M", type: "range", label: ["Design moment M", "Design moment M"], min: 10, max: 90, step: 0.1, unit: "kN m/m", d: 1 },
      { k: "h", type: "range", label: ["Waist h", "Waist h"], min: 100, max: 250, step: 5, unit: "mm" }
    ],
    calc: function (s) {
      var r = { dia: 10 }, sp = [300, 250, 200, 175, 150, 125, 100], dias = [10, 12, 16], i, j;
      r.d = s.h - CN - r.dia / 2; r.K = s.M * 1e6 / (1000 * r.d * r.d * FCK); r.okK = r.K <= 0.167; r.smax = Math.min(2 * s.h, 250);
      if (!r.okK) return r;
      r.zd = Math.min(0.5 + Math.sqrt(0.25 - r.K / 1.134), 0.95); r.z = r.zd * r.d; r.As = s.M * 1e6 / (0.87 * 500 * r.z); r.Asmin = Math.max(0.26 * FCTM / 500, 0.0013) * 1000 * r.d; r.need = Math.max(r.As, r.Asmin);
      for (i = 0; i < dias.length && !r.bar; i++) for (j = 0; j < sp.length; j++) if (sp[j] <= r.smax && barA(dias[i], sp[j]) >= r.need) { r.bar = { p: dias[i], s: sp[j], A: barA(dias[i], sp[j]) }; break; }
      return r;
    },
    out: function (s, r) {
      if (!r.okK) return [{ sym: "d", v: r.d, d: 0, unit: "mm" }, { sym: "K", v: fx(r.K, 3), tone: "bad", sub: ["> 0.167: the waist is too thin for this moment", "> 0.167: waist terlalu nipis untuk moment ini"] }];
      return [
        { sym: "d", v: r.d, d: 0, unit: "mm", sub: "h − 25 − 5 (H10)" },
        { sym: "K", v: r.K, d: 3, sub: r.zd >= 0.95 ? ["z = 0.95d (the cap)", "z = 0.95d (had atas)"] : "z = " + fx(r.zd, 3) + "d" },
        { sym: "A<sub>s</sub>", v: r.As, d: 0, unit: "mm²/m", sub: "A<sub>s,min</sub> = " + fx(r.Asmin, 0) },
        { sym: ["Main bars, bottom", "Bar utama, bawah"], v: r.bar ? "H" + r.bar.p + "-" + r.bar.s : "–", tone: r.bar ? "good" : "bad", sub: r.bar ? [fx(r.bar.A, 0) + " mm²/m; spacing ≤ " + r.smax + " mm", fx(r.bar.A, 0) + " mm²/m; jarak ≤ " + r.smax + " mm"] : ["no usual arrangement gives this area: thicken the waist", "tiada susunan biasa yang memberi luas ini: tebalkan waist"] }
      ];
    },
    height: function (W) { return 132; },
    draw: function (g, s, r, W, H) {
      var k = (W - 40) / 1000, x0 = 20, yt = 30, hh = s.h * k, i, n, rad;
      g.rect(x0, yt, 1000 * k, hh, "conc"); g.text(x0, 18, "1000 mm", "mu sm");
      g.dim(x0 + 1000 * k + 10, yt, x0 + 1000 * k + 10, yt + hh, "", "mut"); g.text(W - 4, 18, "h = " + fx(s.h, 0), "mu sm", "e");
      if (r.bar) { rad = Math.max(r.bar.p * k / 2, 2.6); n = Math.floor(1000 / r.bar.s); for (i = 0; i <= n; i++) if (i * r.bar.s <= 1000) g.circle(x0 + Math.min(Math.max(i * r.bar.s, 12), 988) * k, yt + r.d * k, rad, "bar");
        g.dim(x0 + r.bar.s * k, yt + hh + 12, x0 + 2 * r.bar.s * k, yt + hh + 12, "", "acc"); g.text(x0 + 2 * r.bar.s * k + 8, yt + hh + 16, "H" + r.bar.p + "-" + r.bar.s, "ac"); }
      g.line(x0, yt + r.d * k, x0 - 8, yt + r.d * k, "mut"); g.text(x0 - 2, yt + hh + 16, "d = " + fx(r.d, 0), "mu sm");
    },
    note: function (s, r) {
      if (!r.okK) return ["K = " + fx(r.K, 3) + " is above K<sub>bal</sub> = 0.167: a slab is not given compression steel, so the waist must be thicker.", "K = " + fx(r.K, 3) + " melebihi K<sub>bal</sub> = 0.167: slab tidak diberi compression steel, maka waist mesti lebih tebal."];
      return ["K = " + fx(s.M, 1) + " × 10⁶/(1000 × " + fx(r.d, 0) + "² × 25) = " + fx(r.K, 3) + ", so z = " + fx(r.zd, 3) + "d = " + fx(r.z, 1) + " mm" + (r.zd >= 0.95 ? " (0.95d is a cap, used only when the formula gives more)" : " (under the cap 0.95d, so the formula value is used)") + " and A<sub>s</sub> = " + fx(r.As, 0) + " mm²/m. Where the moment is largest the bars may be no further apart than min(2h, 250) = " + r.smax + " mm.",
              "K = " + fx(s.M, 1) + " × 10⁶/(1000 × " + fx(r.d, 0) + "² × 25) = " + fx(r.K, 3) + ", maka z = " + fx(r.zd, 3) + "d = " + fx(r.z, 1) + " mm" + (r.zd >= 0.95 ? " (0.95d ialah had atas, hanya digunakan apabila formula memberi nilai lebih besar)" : " (di bawah had 0.95d, maka nilai formula digunakan)") + " dan A<sub>s</sub> = " + fx(r.As, 0) + " mm²/m. Di tempat moment paling besar, jarak bar tidak boleh melebihi min(2h, 250) = " + r.smax + " mm."];
    }
  });
})();
