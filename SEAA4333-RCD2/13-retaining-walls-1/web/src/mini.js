/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 13 (Retaining Walls I: stability), one per section of the notes:
     u13-dims   §1  the height of the stem -> the first dimensions of a cantilever wall
     u13-press  §2  phi, gamma, w, H -> K_a, the pressure diagram and the two thrusts              (Eqs (13.1) to (13.3))
     u13-table  §3  toe, heel, stem height, surcharge -> the four sums of the table of loads
     u13-stab   §4  overturning, sliding in combination 1 and in EC7 Combination 2                 (Eqs (13.4) to (13.7))
     u13-bear   §5  the resultant, the middle third and the bearing pressure                       (Eqs (13.8) to (13.10))
     u13-size   §6  a base of fixed width with the stem moved along it: the window where sliding in Combination 2 and
                    the toe pressure at the ultimate limit state both pass
   The framework is ../../shared/mini.js. Every figure starts on the course notes' wall (Worked Example 13.1: stem
   4.5 m, 400 mm at the root and 240 mm at the top, base 400 mm, toe 0.8 m, heel 2.0 m, gamma = 19 kN/m3, phi = 35 deg,
   w = 10 kN/m2, mu = 0.5, q_a = 200 kN/m2). wall() below is the Wall Lab's rwCalc (labs/retaining-wall.html), and
   web/functest_mini.cjs checks the numbers against it and against the notes. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, GC = 25, NOTES = { h3: 4.5, h: 0.4, t: 0.4, tc: 0.24, a1: 0.8, a2: 2.0, gs: 19, phi: 35, w: 10, mu: 0.5, qa: 200 };
  function KaOf(phi) { var s = Math.sin(phi * Math.PI / 180); return (1 - s) / (1 + s); }
  function mix(s) { var P = {}, k; for (k in NOTES) P[k] = NOTES[k]; for (k in s) P[k] = s[k]; return P; }
  function wall(P) {
    var o = {}, k; for (k in P) o[k] = P[k];
    var B = o.B = P.a1 + P.t + P.a2, H = o.H = P.h3 + P.h, Ka = o.Ka = KaOf(P.phi);
    o.p0 = Ka * P.w; o.pH = Ka * (P.gs * H + P.w);
    o.W1 = 0.5 * (P.t - P.tc) * P.h3 * GC; o.x1 = P.a1 + 2 * (P.t - P.tc) / 3; o.W2 = P.tc * P.h3 * GC; o.x2 = P.a1 + (P.t - P.tc) + P.tc / 2;
    o.W3 = P.h * B * GC; o.x3 = B / 2; o.W4 = P.gs * P.h3 * P.a2; o.x4 = P.a1 + P.t + P.a2 / 2; o.Wq = P.w * P.a2;
    o.Pq = o.p0 * H; o.Ps = 0.5 * (o.pH - o.p0) * H;
    o.VG = o.W1 + o.W2 + o.W3 + o.W4; o.MrG = o.W1 * o.x1 + o.W2 * o.x2 + o.W3 * o.x3 + o.W4 * o.x4; o.VQ = o.Wq; o.MrQ = o.Wq * o.x4;
    o.HG = o.Ps; o.MoG = o.Ps * H / 3; o.HQ = o.Pq; o.MoQ = o.Pq * H / 2;
    o.Mod = 1.1 * o.MoG + 1.5 * o.MoQ; o.Mrd = 0.9 * o.MrG; o.okOt = o.Mod <= o.Mrd;
    o.Hd = 1.35 * o.HG + 1.5 * o.HQ; o.Rd = P.mu * o.VG; o.okS1 = o.Hd <= o.Rd;
    o.phid = Math.atan(Math.tan(P.phi * Math.PI / 180) / 1.25) * 180 / Math.PI; o.Kad = KaOf(o.phid); o.rKa = o.Kad / Ka;
    o.Hd2 = (o.HG + 1.3 * o.HQ) * o.rKa; o.Rd2 = P.mu / 1.25 * o.VG; o.okS2 = o.Hd2 <= o.Rd2;
    o.Nk = o.VG + o.VQ; o.Mk = o.MrG + o.MrQ - o.MoG - o.MoQ; o.B6 = B / 6; o.xk = o.Mk / o.Nk; o.ek = B / 2 - o.xk;
    o.inBase = o.xk > 0.02 && o.xk < B - 0.02; o.okMid = Math.abs(o.ek) <= o.B6;
    o.qm = o.Nk / B; o.dq = 6 * o.Nk * o.ek / (B * B); o.qtoe = o.qm + o.dq; o.qheel = o.qm - o.dq; o.Lc = B;
    if (!o.okMid) {
      if (!o.inBase) { o.qtoe = o.ek > 0 ? Infinity : 0; o.qheel = o.ek > 0 ? 0 : Infinity; o.Lc = 0; }
      else if (o.ek > 0) { o.Lc = 3 * o.xk; o.qtoe = 2 * o.Nk / o.Lc; o.qheel = 0; }
      else { o.Lc = 3 * (B - o.xk); o.qheel = 2 * o.Nk / o.Lc; o.qtoe = 0; }
    }
    o.qmax = Math.max(o.qtoe, o.qheel); o.okQ = o.okMid && o.qmax <= P.qa; o.okAll = o.okOt && o.okS1 && o.okS2 && o.okMid && o.okQ;
    /* the toe pressure at the ultimate limit state: the largest of combination 1, combination 2 and EC7 Combination 2 */
    var press = function (N, M) { var e = B / 2 - M / N, a = Math.abs(e), c; if (a <= B / 6) return N / B * (1 + 6 * a / B); c = B / 2 - a; return c > 0.02 ? 2 * N / (3 * c) : Infinity; },
        VS = o.W1 + o.W2 + o.W3, MS = o.W1 * o.x1 + o.W2 * o.x2 + o.W3 * o.x3, B23 = 2 * B / 3, gS = MS / VS < B23 ? 1.35 : 1, gE = o.x4 < B23 ? 1.35 : 1, gQ = o.x4 < B23 ? 1.5 : 0;
    o.qu1 = press(gS * VS + gE * o.W4 + gQ * o.Wq, gS * MS + gE * o.W4 * o.x4 + gQ * o.Wq * o.x4 - 1.35 * o.MoG - 1.5 * o.MoQ);
    o.qu2 = press(o.VG, o.MrG - o.MoG - 1.3 * o.MoQ); o.qu3 = press(o.VG, o.MrG - (o.MoG + 1.3 * o.MoQ) * o.rKa);
    o.quls = Math.max(o.qu1, o.qu2, o.qu3); o.okUls = o.quls <= P.qa;
    return o;
  }
  function left(g, x0, x1, y, cls) { g.line(x0, y, x1 + 2, y, cls || "acc"); g.poly([[x1 + 9, y - 5], [x1 + 1, y], [x1 + 9, y + 5]], cls || "acc"); }
  function down(g, x, y0, y1, cls) { g.line(x, y0, x, y1 - 2, cls || "ink thick"); g.poly([[x - 5, y1 - 9], [x, y1 - 1], [x + 5, y1 - 9]], cls ? cls.replace(" thick", "") : "ink"); }
  /* the section of the wall: X(x from the toe A), Y(z above the underside of the base) */
  function section(g, r, X, Y, soil, cls) {
    if (soil) g.rect(X(r.a1 + r.t), Y(r.H), X(r.B) - X(r.a1 + r.t), Y(r.h) - Y(r.H), "block");
    g.poly([[X(0), Y(0)], [X(r.B), Y(0)], [X(r.B), Y(r.h)], [X(r.a1 + r.t), Y(r.h)], [X(r.a1 + r.t), Y(r.H)], [X(r.a1 + r.t - r.tc), Y(r.H)], [X(r.a1), Y(r.h)], [X(0), Y(r.h)], [X(0), Y(0)]], cls || "conc");
  }

  /* ------------------------------------------------------------------ §1: first dimensions */
  RZMini.add("u13-dims", {
    title: ["First dimensions of a cantilever wall", "Dimensi awal cantilever wall"],
    lead: ["The rules of experience: stem root 80 mm for every metre of backfill (rounded up to 50 mm), 0.6 of that at the top, base as thick as the root, toe twice that, base width 0.6H to 0.7H. Change the height of the stem.",
           "Peraturan daripada pengalaman: pangkal stem 80 mm bagi setiap meter backfill (dibundarkan ke atas kepada 50 mm), 0.6 daripadanya di atas, base setebal pangkal stem, toe dua kali ketebalan itu, lebar base 0.6H hingga 0.7H. Ubah tinggi stem."],
    state: { h3: 4.5 },
    controls: [{ k: "h3", type: "range", label: ["Height of the stem (backfill) h<sub>3</sub>", "Tinggi stem (backfill) h<sub>3</sub>"], min: 2, max: 9, step: 0.1, unit: "m", d: 1 }],
    calc: function (s) { var t = Math.ceil(80 * s.h3 / 50 - 1e-9) * 50 / 1000, H = s.h3 + t, B = Math.round(0.65 * H * 10) / 10; return { t: t, tc: 0.6 * t, h: t, a1: 2 * t, H: H, B1: 0.6 * H, B2: 0.7 * H, B: B, a2: B - 3 * t, h3: s.h3 }; },
    out: function (s, r) {
      return [
        { sym: ["Stem: root · top", "Stem: pangkal · atas"], v: fx(r.t * 1000, 0) + " · " + fx(r.tc * 1000, 0), unit: "mm", sub: "80 × " + fx(s.h3, 1) + " = " + fx(80 * s.h3, 0) + " mm" },
        { sym: ["Base · toe", "Base · toe"], v: fx(r.h * 1000, 0) + " mm · " + fx(r.a1, 2) + " m" },
        { sym: "B = 0.6H … 0.7H", v: fx(r.B1, 2) + " … " + fx(r.B2, 2), unit: "m", sub: ["H = " + fx(r.H, 2) + " m; try " + fx(r.B, 1) + " m", "H = " + fx(r.H, 2) + " m; cuba " + fx(r.B, 1) + " m"] }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 216; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 150) / 6.6, (H - 46) / 9.8), x0 = Math.max(20, (W - 6.6 * k) / 2 - 36), y0 = H - 30, X = function (x) { return x0 + x * k; }, Y = function (z) { return y0 - z * k; }, n = mix({});
      section(g, r, X, Y, true);
      if (Math.abs(s.h3 - 4.5) > 0.05) { n.B = n.a1 + n.t + n.a2; n.H = n.h3 + n.h; section(g, n, X, Y, false, "mut dash"); }
      g.dim(X(r.B) + 14, Y(r.H), X(r.B) + 14, Y(0), "H = " + fx(r.H, 2) + " m", "mut"); g.dim(X(0), y0 + 8, X(r.B), y0 + 8, "", "mut"); g.text(X(r.B / 2), y0 + 23, "B = " + fx(r.B, 1) + " m", "mu sm", "m");
      if (Math.abs(s.h3 - 4.5) > 0.05) g.text(W - 4, H - 6, g.L(["dashed: the notes’ wall", "putus-putus: wall dalam nota"]), "mu sm", "e");
    },
    note: function (s, r) {
      return s.h3 > 8
        ? ["Above about 8 m a plain cantilever stops being economical: the stem root reaches " + fx(r.t * 1000, 0) + " mm. A counterfort wall ties the stem to the base at intervals instead.", "Melebihi lebih kurang 8 m, cantilever biasa tidak lagi ekonomik: pangkal stem mencapai " + fx(r.t * 1000, 0) + " mm. Counterfort wall mengikat stem kepada base pada selang tertentu sebagai ganti."]
        : ["These are a first trial only. The three stability checks then decide the base: the heel for sliding and overturning, the toe for the bearing pressure (§6). H is measured to the underside of the base: " + fx(s.h3, 1) + " + " + fx(r.h, 2) + " = " + fx(r.H, 2) + " m.",
           "Ini hanya cubaan pertama. Tiga semakan stability kemudiannya menentukan base: heel untuk sliding dan overturning, toe untuk bearing pressure (§6). H diukur hingga ke bahagian bawah base: " + fx(s.h3, 1) + " + " + fx(r.h, 2) + " = " + fx(r.H, 2) + " m."];
    }
  });

  /* ------------------------------------------------------------------ §2: active pressure and the two thrusts */
  RZMini.add("u13-press", {
    title: ["Active pressure and the two thrusts", "Active pressure dan dua thrust"],
    lead: ["The pressure on the virtual back of the notes’ wall: a rectangle from the surcharge and a triangle from the soil. Change the soil, the surcharge and the height: which thrust grows with H, and which with H²?",
           "Tekanan pada virtual back wall dalam nota: segi empat daripada surcharge dan segi tiga daripada tanah. Ubah tanah, surcharge dan tinggi: thrust manakah yang bertambah dengan H, dan yang manakah dengan H²?"],
    state: { phi: 35, H: 4.9, w: 10, gs: 19 },
    controls: [
      { k: "phi", type: "range", label: ["Angle of shearing resistance φ", "Angle of shearing resistance φ"], min: 25, max: 40, step: 1, unit: "°" },
      { k: "H", type: "range", label: ["Height H (to the underside of the base)", "Tinggi H (hingga bahagian bawah base)"], min: 2, max: 8, step: 0.1, unit: "m", d: 1 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 30, step: 1, unit: "kN/m²" },
      { k: "gs", type: "range", label: ["Unit weight of the soil γ", "Unit weight tanah γ"], min: 16, max: 22, step: 0.5, unit: "kN/m³", d: 1 }
    ],
    calc: function (s) { var Ka = KaOf(s.phi), p0 = Ka * s.w, pH = Ka * (s.gs * s.H + s.w), Ps = 0.5 * (pH - p0) * s.H, Pq = p0 * s.H; return { Ka: Ka, p0: p0, pH: pH, Ps: Ps, Pq: Pq, MoG: Ps * s.H / 3, MoQ: Pq * s.H / 2 }; },
    out: function (s, r) {
      return [
        { sym: "K<sub>a</sub>", v: r.Ka, d: 3, sub: "(1 − sin φ)/(1 + sin φ)" },
        { sym: "P<sub>s</sub> = ½K<sub>a</sub>γH²", v: r.Ps, d: 1, unit: "kN/m", sub: ["at H/3 = " + fx(s.H / 3, 2) + " m; permanent", "pada H/3 = " + fx(s.H / 3, 2) + " m; permanent"] },
        { sym: "P<sub>q</sub> = K<sub>a</sub>wH", v: r.Pq, d: 1, unit: "kN/m", sub: ["at H/2 = " + fx(s.H / 2, 2) + " m; variable", "pada H/2 = " + fx(s.H / 2, 2) + " m; variable"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var ky = (H - 36) / 8, kx = (W - 150) / 90, xw = 44, yt = 18, yb = yt + s.H * ky, xq = xw + r.p0 * kx, xb = xw + r.pH * kx, ys = yb - s.H * ky / 3, yq = yb - s.H * ky / 2;
      g.rect(8, yt, xw - 8, yb - yt, "block"); g.line(xw, yt, xw, yb, "ink thick"); g.line(8, yt, xw, yt, "mut");
      if (s.w > 0) g.rect(xw, yt, xq - xw, yb - yt, "zgood");
      g.poly([[xq, yt], [xb, yb], [xq, yb], [xq, yt]], "mdiag");
      g.text(xb + 4, yb, fx(r.pH, 1), "num"); if (s.w > 0) g.text(xq + 3, yt - 5, fx(r.p0, 1), "num");
      left(g, xb + 60, xw + (r.pH - r.p0) * kx * 2 / 3 + (xq - xw) + 2, ys); g.text(xb + 64, ys + 4, "Ps", "ac");
      if (s.w > 0) { left(g, xb + 60, xq + 2, yq, "goodl"); g.text(xb + 64, yq + 4, "Pq", "good"); }
      g.dim(26, yt, 26, yb, "", "mut"); g.text(10, (yt + yb) / 2 + 4, "H", "mu sm");
      g.text(W - 4, H - 4, g.L(["pressure in kN/m²", "tekanan dalam kN/m²"]), "mu sm", "e");
    },
    note: function (s, r) {
      return ["At the bottom p = K<sub>a</sub>(γH + w) = " + fx(r.Ka, 3) + " × (" + fx(s.gs, 1) + " × " + fx(s.H, 1) + " + " + fx(s.w, 0) + ") = " + fx(r.pH, 1) + " kN/m². The soil thrust grows with H², the surcharge thrust with H; a weaker soil (smaller φ) raises K<sub>a</sub> and both thrusts. They are kept apart because the first is permanent and the second variable.",
              "Di bahagian bawah, p = K<sub>a</sub>(γH + w) = " + fx(r.Ka, 3) + " × (" + fx(s.gs, 1) + " × " + fx(s.H, 1) + " + " + fx(s.w, 0) + ") = " + fx(r.pH, 1) + " kN/m². Thrust tanah bertambah dengan H², thrust surcharge dengan H; tanah yang lebih lemah (φ lebih kecil) menaikkan K<sub>a</sub> dan kedua-dua thrust. Kedua-duanya diasingkan kerana yang pertama permanent dan yang kedua variable."];
    }
  });

  /* ------------------------------------------------------------------ §3: the table of loads */
  RZMini.add("u13-table", {
    title: ["The loads on a metre of wall, and their sums", "Load pada satu meter wall, dan jumlahnya"],
    lead: ["The notes’ wall as a free body, moments about the toe A. Lengthen the heel, then the toe: which sum moves, and where does most of the weight come from?",
           "Wall dalam nota sebagai free body, moment pada toe A. Panjangkan heel, kemudian toe: jumlah manakah yang berubah, dan dari manakah kebanyakan berat datang?"],
    state: { a2: 2, a1: 0.8, h3: 4.5, w: 10 },
    controls: [
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0.2, max: 1.6, step: 0.1, unit: "m", d: 1 },
      { k: "h3", type: "range", label: ["Height of the stem h<sub>3</sub>", "Tinggi stem h<sub>3</sub>"], min: 3, max: 6, step: 0.1, unit: "m", d: 1 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 30, step: 1, unit: "kN/m²" }
    ],
    calc: function (s) { return wall(mix(s)); },
    out: function (s, r) {
      return [
        { sym: "ΣV<sub>k,G</sub>", v: r.VG, d: 1, unit: "kN", sub: ["soil on the heel " + fx(r.W4, 1) + " kN: " + fx(100 * r.W4 / r.VG, 0) + " %", "tanah di atas heel " + fx(r.W4, 1) + " kN: " + fx(100 * r.W4 / r.VG, 0) + " %"] },
        { sym: "ΣM<sub>r,G</sub>", v: r.MrG, d: 1, unit: "kN m", sub: ["restoring, about A", "restoring, pada A"] },
        { sym: "H<sub>k,G</sub> + H<sub>k,Q</sub>", v: fx(r.HG, 1) + " + " + fx(r.HQ, 1), unit: "kN", sub: ["the two thrusts", "dua thrust"] },
        { sym: "M<sub>o,G</sub> + M<sub>o,Q</sub>", v: fx(r.MoG, 1) + " + " + fx(r.MoQ, 1), unit: "kN m", sub: ["overturning, about A", "overturning, pada A"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 222; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 110) / 5.5, (H - 52) / 6.4), x0 = 34, y0 = H - 30, X = function (x) { return x0 + x * k; }, Y = function (z) { return y0 - z * k; }, xv = X(r.B);
      section(g, r, X, Y, true);
      g.circle(X(0), Y(0), 4, "dotgold"); g.text(X(0) - 7, Y(0) + 4, "A", "num", "e");
      down(g, X(r.x4), Y(r.H * 0.62), Y(r.H * 0.62) + 26, "ink thick"); g.text(X(r.x4) - 8, Y(r.H * 0.62) + 14, "W4 = " + fx(r.W4, 0), "num", "e");
      if (s.w > 0) g.text(X(r.x4), Y(r.H) - 5, "w = " + fx(s.w, 0), "good sm", "m");
      left(g, xv + 46, xv + 2, Y(r.H / 3)); g.text(xv + 50, Y(r.H / 3) + 4, fx(r.HG, 1), "ac");
      if (s.w > 0) { left(g, xv + 46, xv + 2, Y(r.H / 2), "goodl"); g.text(xv + 50, Y(r.H / 2) + 4, fx(r.HQ, 1), "good"); }
      g.line(xv, Y(0), xv, Y(r.H), "mut dash");
      g.dim(X(0), y0 + 8, X(r.x4), y0 + 8, "", "acc"); g.text(X(0), y0 + 24, g.L(["arm of W4: ", "lengan W4: "]) + fx(r.x4, 2) + " m", "ac sm");
    },
    note: function (s, r) {
      return ["The soil on the heel weighs " + fx(r.W4, 1) + " kN at " + fx(r.x4, 2) + " m from A; the concrete of the whole wall only " + fx(r.VG - r.W4, 1) + " kN. A longer heel adds weight and restoring moment and leaves the thrusts alone; a longer toe adds almost no weight but moves A forward, so every arm grows. The thrusts change only with H, the soil and the surcharge.",
              "Tanah di atas heel seberat " + fx(r.W4, 1) + " kN pada " + fx(r.x4, 2) + " m dari A; concrete keseluruhan wall hanya " + fx(r.VG - r.W4, 1) + " kN. Heel yang lebih panjang menambah berat dan restoring moment tanpa mengubah thrust; toe yang lebih panjang hampir tidak menambah berat tetapi menggerakkan A ke hadapan, maka setiap lengan bertambah. Thrust hanya berubah dengan H, tanah dan surcharge."];
    }
  });

  /* ------------------------------------------------------------------ §4: overturning and sliding */
  RZMini.add("u13-stab", {
    title: ["Overturning and sliding: three checks", "Overturning dan sliding: tiga semakan"],
    lead: ["The notes’ wall. Each bar is demand over resistance; it must stay left of 1.0. Change the heel, the friction and the soil: which check gives way first?",
           "Wall dalam nota. Setiap bar ialah demand dibahagi resistance; ia mesti kekal di sebelah kiri 1.0. Ubah heel, friction dan tanah: semakan manakah yang gagal dahulu?"],
    state: { a2: 2, mu: 0.5, phi: 35, a1: 0.8 },
    controls: [
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "mu", type: "range", label: ["Friction coefficient μ", "Friction coefficient μ"], min: 0.3, max: 0.7, step: 0.01, d: 2 },
      { k: "phi", type: "range", label: ["Angle of shearing resistance φ", "Angle of shearing resistance φ"], min: 25, max: 40, step: 1, unit: "°" },
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0.2, max: 1.6, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) { var r = wall(mix(s)); r.rows = [["Overturning (EQU)", "Overturning (EQU)", r.Mod, r.Mrd, "kN m"], ["Sliding, combination 1", "Sliding, combination 1", r.Hd, r.Rd, "kN"], ["Sliding, EC7 Combination 2", "Sliding, EC7 Combination 2", r.Hd2, r.Rd2, "kN"]]; return r; },
    out: function (s, r) {
      var ok = r.okOt && r.okS1 && r.okS2, worst = r.rows.reduce(function (a, b) { return b[2] / b[3] > a[2] / a[3] ? b : a; });
      return [
        { sym: ["Overturning", "Overturning"], v: r.Mod / r.Mrd, d: 2, sub: fx(r.Mod, 1) + " / " + fx(r.Mrd, 1) + " kN m" },
        { sym: ["Sliding C1", "Sliding C1"], v: r.Hd / r.Rd, d: 2, sub: fx(r.Hd, 1) + " / " + fx(r.Rd, 1) + " kN" },
        { sym: ["Sliding C2", "Sliding C2"], v: r.Hd2 / r.Rd2, d: 2, sub: fx(r.Hd2, 1) + " / " + fx(r.Rd2, 1) + " kN" },
        { sym: ["Verdict", "Keputusan"], v: ok ? ["Stable", "Stabil"] : ["Not stable", "Tidak stabil"], tone: ok ? "good" : "bad", sub: ok ? ["all three checks pass; the closest is " + worst[0], "ketiga-tiga semakan lulus; yang paling hampir ialah " + worst[1]] : [worst[0] + " fails by " + fx(100 * (worst[2] / worst[3] - 1), 0) + " %", worst[1] + " gagal sebanyak " + fx(100 * (worst[2] / worst[3] - 1), 0) + " %"] }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var x0 = 14, x1 = W - 52, top = 1.5, X = function (v) { return x0 + (x1 - x0) * Math.min(v, top) / top; };
      r.rows.forEach(function (q, i) { var y = 22 + i * 48, u = q[2] / q[3];
        g.text(x0, y - 5, g.L([q[0], q[1]]), "mu sm"); g.rect(x0, y, x1 - x0, 18, "track"); g.rect(x0, y, X(u) - x0, 18, u <= 1 ? "zgood" : "zbad"); g.text(x1 + 6, y + 14, fx(u, 2), u <= 1 ? "good" : "bad"); });
      g.line(X(1), 8, X(1), H - 22, "badl dash"); g.text(X(1), H - 6, "1.0", "bad sm", "m"); g.text(x0, H - 6, "0", "mu sm"); g.text(X(0.5), H - 6, "0.5", "mu sm", "m");
    },
    note: function (s, r) {
      return ["Combination 2 weakens the soil: φ<sub>d</sub> = " + fx(r.phid, 2) + "° gives K<sub>a,d</sub> = " + fx(r.Kad, 3) + ", so every thrust grows by " + fx(r.rKa, 3) + " while the friction coefficient falls to " + fx(s.mu / 1.25, 3) + ". " + (r.okS1 && !r.okS2 ? "This wall passes combination 1 and slides in Combination 2: both must be satisfied. A longer heel adds the weight that friction needs." : r.okS2 ? "Sliding, not overturning, is the check that sits closest to its limit: it usually decides the base." : "The wall slides: lengthen the heel, which adds " + fx(r.gs * r.h3, 1) + " kN of soil for every metre."),
              "Combination 2 melemahkan tanah: φ<sub>d</sub> = " + fx(r.phid, 2) + "° memberi K<sub>a,d</sub> = " + fx(r.Kad, 3) + ", maka setiap thrust bertambah sebanyak " + fx(r.rKa, 3) + " manakala friction coefficient turun kepada " + fx(s.mu / 1.25, 3) + ". " + (r.okS1 && !r.okS2 ? "Wall ini lulus combination 1 tetapi menggelongsor dalam Combination 2: kedua-duanya mesti dipenuhi. Heel yang lebih panjang menambah berat yang diperlukan oleh friction." : r.okS2 ? "Sliding, bukan overturning, ialah semakan yang paling hampir dengan hadnya: lazimnya ia yang menentukan base." : "Wall ini menggelongsor: panjangkan heel, yang menambah " + fx(r.gs * r.h3, 1) + " kN tanah bagi setiap meter.")];
    }
  });

  /* ------------------------------------------------------------------ §5: the resultant and the bearing pressure */
  RZMini.add("u13-bear", {
    title: ["The resultant, the middle third and the toe pressure", "Resultant, middle third dan tekanan di toe"],
    lead: ["The base of the notes’ wall under the service loads. The gold band is the middle third. Shorten the toe or raise the surcharge and watch the resultant move towards the toe.",
           "Base wall dalam nota di bawah service load. Jalur emas ialah middle third. Pendekkan toe atau naikkan surcharge dan perhatikan resultant bergerak ke arah toe."],
    state: { a1: 0.8, a2: 2, w: 10, qa: 200 },
    controls: [
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0, max: 1.6, step: 0.1, unit: "m", d: 1 },
      { k: "a2", type: "range", label: ["Heel", "Heel"], min: 1, max: 3.5, step: 0.1, unit: "m", d: 1 },
      { k: "w", type: "range", label: ["Surcharge w", "Surcharge w"], min: 0, max: 40, step: 1, unit: "kN/m²" },
      { k: "qa", type: "range", label: ["Allowable bearing pressure q<sub>a</sub>", "Allowable bearing pressure q<sub>a</sub>"], min: 80, max: 300, step: 10, unit: "kN/m²" }
    ],
    calc: function (s) { return wall(mix(s)); },
    out: function (s, r) {
      return [
        { sym: "x̄ = ΔM<sub>k</sub>/N<sub>k</sub>", v: r.xk, d: 3, unit: "m", sub: fx(r.Mk, 1) + "/" + fx(r.Nk, 1) },
        { sym: "e = B/2 − x̄", v: r.ek, d: 3, unit: "m", sub: (r.okMid ? "≤ " : "> ") + "B/6 = " + fx(r.B6, 3) + " m" },
        { sym: ["q at the heel end", "q di hujung heel"], v: r.qheel, d: 1, unit: "kN/m²", sub: r.okMid ? "N/B − 6Ne/B²" : ["the heel end lifts", "hujung heel terangkat"] },
        { sym: ["q at the toe", "q di toe"], v: (isFinite(r.qtoe) ? fx(r.qtoe, 1) : "∞") + " kN/m²", tone: r.okQ ? "good" : "bad", sub: r.okQ ? ["≤ q<sub>a</sub> = " + fx(s.qa, 0) + " kN/m², inside the middle third", "≤ q<sub>a</sub> = " + fx(s.qa, 0) + " kN/m², di dalam middle third"] : !r.okMid ? ["outside the middle third: lengthen the toe", "di luar middle third: panjangkan toe"] : ["> q<sub>a</sub> = " + fx(s.qa, 0) + " kN/m²: lengthen the toe", "> q<sub>a</sub> = " + fx(s.qa, 0) + " kN/m²: panjangkan toe"] }
      ];
    },
    height: function (W) { return W < 380 ? 192 : 208; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 76) / 5.5, 78), x0 = 34 + (5.5 - r.B) * k / 2, X = function (x) { return x0 + x * k; }, yt = 62, yb = yt + 14, top = Math.max(isFinite(r.qmax) ? r.qmax : 0, s.qa, 120) * 1.1, av = H - yb - 34, sc = av / top, xr = Math.min(Math.max(X(r.xk), X(0) - 12), X(r.B) + 12);
      g.poly([[X(r.a1), yt], [X(r.a1 + r.t - r.tc), 10], [X(r.a1 + r.t), 10], [X(r.a1 + r.t), yt]], "conc"); g.rect(X(0), yt, r.B * k, yb - yt, "conc");
      g.line(X(r.B / 3), yt, X(2 * r.B / 3), yt, "gold thick"); g.line(X(r.B / 2), 30, X(r.B / 2), yt, "mut dash");
      down(g, xr, 22, yt, r.okMid ? "ink thick" : "badl"); g.text(xr - 8, 32, "N", "num", "e");
      if (isFinite(r.qtoe)) {
        if (r.okMid) g.poly([[X(0), yb], [X(r.B), yb], [X(r.B), yb + r.qheel * sc], [X(0), yb + r.qtoe * sc], [X(0), yb]], "mdiag");
        else if (r.ek > 0) { g.poly([[X(0), yb], [X(r.Lc), yb], [X(0), yb + Math.min(r.qtoe, top) * sc], [X(0), yb]], "mdiag"); g.line(X(r.Lc), yb + 5, X(r.B), yb + 5, "badl"); }
        g.text(X(0) - 5, yb + Math.min(r.qtoe, top) * sc + 4, fx(r.qtoe, 0), "num", "e"); if (r.okMid) g.text(X(r.B) + 5, yb + r.qheel * sc + 4, fx(r.qheel, 0), "num");
      }
      g.line(X(0) - 8, yb + s.qa * sc, X(r.B) + 8, yb + s.qa * sc, "gold dash thick"); g.text(X(r.B) + 8, yb + s.qa * sc + 14, "q_a", "mu sm", "e");
      if (r.B * k > 170) { g.text(X(0), H - 4, "toe", "mu sm"); g.text(X(r.B), H - 4, "heel", "mu sm", "e"); } g.text(X(r.B / 2), H - 4, "B = " + fx(r.B, 1) + " m", "mu sm", "m");
      if (!isFinite(r.qtoe)) g.text(W / 2, yb + 34, g.L(["The resultant is outside the base", "Resultant berada di luar base"]), "bad", "m");
    },
    note: function (s, r) {
      if (!r.okMid) return ["The resultant meets the base " + fx(r.xk, 2) + " m from the toe: e = " + fx(r.ek, 3) + " m is beyond B/6 = " + fx(r.B6, 3) + " m, so the heel end lifts and the pressure is a triangle over 3x̄ = " + fx(r.Lc, 2) + " m. The course does not accept that under service loads: lengthen the toe, which moves A forward.",
                            "Resultant bertemu base pada " + fx(r.xk, 2) + " m dari toe: e = " + fx(r.ek, 3) + " m melepasi B/6 = " + fx(r.B6, 3) + " m, maka hujung heel terangkat dan tekanan menjadi segi tiga sepanjang 3x̄ = " + fx(r.Lc, 2) + " m. Kursus ini tidak menerimanya di bawah service load: panjangkan toe, yang menggerakkan A ke hadapan."];
      return ["Every load counts here, the surcharge on the heel included: N<sub>k</sub> = " + fx(r.Nk, 1) + " kN. q = " + fx(r.qm, 1) + " ± " + fx(r.dq, 1) + " = " + fx(r.qtoe, 1) + " kN/m² at the toe and " + fx(r.qheel, 1) + " kN/m² at the heel end. The thrust pushes the resultant towards the toe, so the toe pressure is the larger.",
              "Setiap load diambil kira di sini, termasuk surcharge di atas heel: N<sub>k</sub> = " + fx(r.Nk, 1) + " kN. q = " + fx(r.qm, 1) + " ± " + fx(r.dq, 1) + " = " + fx(r.qtoe, 1) + " kN/m² di toe dan " + fx(r.qheel, 1) + " kN/m² di hujung heel. Thrust menolak resultant ke arah toe, maka tekanan di toe lebih besar."];
    }
  });

  /* ------------------------------------------------------------------ §6: sizing the base */
  function toeRatios(B, a1) { var r = wall(mix({ a1: a1, a2: B - NOTES.t - a1 })); return { r: r, slide: r.Hd2 / r.Rd2, bear: Math.max(isFinite(r.quls) ? r.quls / r.qa : 9, isFinite(r.qtoe) ? r.qtoe / r.qa : 9, Math.abs(r.ek) / r.B6) }; }
  RZMini.add("u13-size", {
    title: ["The heel holds, the toe spreads", "Heel menahan, toe menyebarkan"],
    lead: ["The notes’ wall on a base of fixed width, with the stem moved along it. A longer toe means a shorter heel. The gold line is the toe pressure at the ultimate limit state over q<sub>a</sub>. Where is the window in which it and sliding (Combination 2) both pass?",
           "Wall dalam nota di atas base dengan lebar tetap, dengan stem digerakkan di sepanjangnya. Toe yang lebih panjang bermakna heel yang lebih pendek. Garisan emas ialah tekanan di toe pada ultimate limit state dibahagi q<sub>a</sub>. Di manakah tetingkap yang membolehkan tekanan itu dan sliding (Combination 2) kedua-duanya lulus?"],
    state: { a1: 0.8, B: 3.2 },
    controls: [
      { k: "a1", type: "range", label: ["Toe", "Toe"], min: 0, max: 1.6, step: 0.02, unit: "m", d: 2 },
      { k: "B", type: "range", label: ["Width of the base B", "Lebar base B"], min: 2.6, max: 4, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var q = toeRatios(s.B, s.a1), pts = [], i, a, t, lo = null, hi = null;
      for (i = 0; i <= 80; i++) { a = 1.6 * i / 80; t = toeRatios(s.B, a); pts.push([a, t.slide, t.bear]); if (t.slide <= 1 && t.bear <= 1 && t.r.okOt && t.r.okS1) { if (lo === null) lo = a; hi = a; } }
      return { r: q.r, slide: q.slide, bear: q.bear, pts: pts, lo: lo, hi: hi, a2: s.B - NOTES.t - s.a1 };
    },
    out: function (s, r) {
      return [
        { sym: ["Heel", "Heel"], v: r.a2, d: 2, unit: "m", sub: "B − 0.40 − toe" },
        { sym: ["Sliding C2", "Sliding C2"], v: r.slide, d: 2, sub: fx(r.r.Hd2, 1) + " / " + fx(r.r.Rd2, 1) + " kN" },
        { sym: ["Toe pressure, ULS", "Tekanan di toe, ULS"], v: r.r.quls, d: 1, unit: "kN/m²", sub: [(r.r.okUls ? "≤" : ">") + " q<sub>a</sub> = 200; service " + fx(r.r.qtoe, 1), (r.r.okUls ? "≤" : ">") + " q<sub>a</sub> = 200; service " + fx(r.r.qtoe, 1)] },
        { sym: ["All checks", "Semua semakan"], v: r.r.okAll && r.r.okUls ? ["Pass", "Lulus"] : ["Fail", "Gagal"], tone: r.r.okAll && r.r.okUls ? "good" : "bad", sub: r.lo === null ? ["no toe length passes on this width: widen the base", "tiada panjang toe yang lulus pada lebar ini: lebarkan base"] : ["on this width the toe may be " + fx(r.lo, 2) + " to " + fx(r.hi, 2) + " m", "pada lebar ini, toe boleh " + fx(r.lo, 2) + " hingga " + fx(r.hi, 2) + " m"] }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 220; },
    draw: function (g, s, r, W, H) {
      var l = 34, rt = 14, t = 14, b = 34, top = 1.6, X = function (a) { return l + (W - l - rt) * a / 1.6; }, Y = function (v) { return H - b - (H - t - b) * Math.min(v, top) / top; }, v;
      if (r.lo !== null) g.rect(X(r.lo), t, Math.max(X(r.hi) - X(r.lo), 2), H - b - t, "zgood");
      for (v = 0; v <= 1.5; v += 0.5) { g.line(l, Y(v), W - rt, Y(v), "grid"); g.text(l - 6, Y(v) + 4, v.toFixed(1), "mu sm", "e"); }
      for (v = 0; v <= 1.6; v += 0.4) { g.line(X(v), t, X(v), H - b, "grid"); g.text(X(v), H - b + 15, v.toFixed(1), "mu sm", "m"); }
      g.line(l, Y(1), W - rt, Y(1), "badl dash");
      g.poly(r.pts.map(function (p) { return [X(p[0]), Y(p[1])]; }), "acc"); g.poly(r.pts.map(function (p) { return [X(p[0]), Y(p[2])]; }), "gold thick");
      g.line(l + 8, H - b - 30, l + 26, H - b - 30, "acc"); g.text(l + 30, H - b - 26, g.L(["sliding C2", "sliding C2"]), "mu sm"); g.line(l + 8, H - b - 14, l + 26, H - b - 14, "gold thick"); g.text(l + 30, H - b - 10, g.L(["toe pressure, ULS", "tekanan toe, ULS"]), "mu sm");
      g.line(X(s.a1), t, X(s.a1), H - b, "mut dash"); g.circle(X(s.a1), Y(r.slide), 5.5, r.slide <= 1 ? "dotgood" : "dotbad"); g.circle(X(s.a1), Y(r.bear), 5.5, r.bear <= 1 ? "dotgood" : "dotbad");
      g.text(W - rt, H - 5, g.L(["toe (m)", "toe (m)"]), "mu sm", "e");
    },
    note: function (s, r) {
      return ["The two jobs pull against each other: a longer toe lowers the toe pressure (the gold line falls), but it shortens the heel, which carries the soil that friction needs (the sliding line rises). " + (r.lo === null ? "On a " + fx(s.B, 1) + " m base no position of the stem satisfies both." : "On a " + fx(s.B, 1) + " m base both pass with the toe between " + fx(r.lo, 2) + " and " + fx(r.hi, 2) + " m (shaded).") + (Math.abs(s.B - 3.2) < 1e-9 && Math.abs(s.a1 - 0.8) < 1e-9 ? " The notes’ 0.8 m toe lies just outside: the wall slides in Combination 2." : ""),
              "Dua tugas ini saling bertentangan: toe yang lebih panjang menurunkan tekanan di toe (garisan emas menurun), tetapi ia memendekkan heel, yang membawa tanah yang diperlukan oleh friction (garisan sliding meningkat). " + (r.lo === null ? "Pada base " + fx(s.B, 1) + " m, tiada kedudukan stem yang memenuhi kedua-duanya." : "Pada base " + fx(s.B, 1) + " m, kedua-duanya lulus dengan toe antara " + fx(r.lo, 2) + " dan " + fx(r.hi, 2) + " m (berlorek).") + (Math.abs(s.B - 3.2) < 1e-9 && Math.abs(s.a1 - 0.8) < 1e-9 ? " Toe 0.8 m dalam nota terletak sedikit di luar: wall itu menggelongsor dalam Combination 2." : "")];
    }
  });
})();
