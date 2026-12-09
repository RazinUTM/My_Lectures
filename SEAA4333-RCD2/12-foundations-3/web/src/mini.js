/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Unit 12 (Foundations III: the pile cap), one per section of the notes:
     u12-plan   §1  piles and pile size -> the plan of the cap and the first depth (Mosley Table 10.5, 2phi + 100)
     u12-truss  §2  the truss analogy: N, s, d -> T and A_s for two, three and four piles          (Eqs (12.1) to (12.4))
     u12-beam   §3  beam theory for six piles: pile loads and the two face moments                 (Eq. (12.5))
     u12-beta   §4  the shear section at phi/5: a_v, beta with its floor, beta V_Ed against V_Rd,c (Eqs (12.6) to (12.9))
     u12-face   §5  the column face: v_Ed,0 against 0.4 or 0.5 nu f_cd                             (Eq. (12.10))
     u12-anch   §6  the bent-up tie: the length available beyond the pile against l_bd
   The framework is ../../shared/mini.js. Starting values are the app cases of the notes: F10, F11, F12 (the course
   notes' four-pile cap, Worked Example 12.1) and F13 (Faded Example 12.2). web/functest_mini.cjs checks the numbers
   against the notes and the Foundation Lab (cCalc in labs/foundation.html).

   Fixed here as in the Lab: C30/37, cover 75 mm, s = 3 phi in §1, 500 mm piles and H25 bars in §4 and §5. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, CV = 75, FCK = 30, NU = 0.6 * (1 - FCK / 250), FCTM = 0.3 * Math.pow(FCK, 2 / 3), FBD = 2.25 * 0.7 * FCTM / 1.5, R3 = Math.sqrt(3);
  var T105 = { 300: 700, 350: 800, 400: 900, 450: 1000, 500: 1100, 550: 1200, 600: 1400 };
  function down(g, x, y0, y1, cls) { g.line(x, y0, x, y1 - 2, cls || "ink thick"); g.poly([[x - 5, y1 - 9], [x, y1 - 1], [x + 5, y1 - 9]], cls ? cls.replace(" thick", "") : "ink"); }
  function up(g, x, yTail, yTip, cls) { g.line(x, yTail, x, yTip + 2, cls || "acc"); g.poly([[x - 5, yTip + 9], [x, yTip + 1], [x + 5, yTip + 9]], cls || "acc"); }
  function vmin(d) { var k = Math.min(1 + Math.sqrt(200 / d), 2); return 0.035 * Math.pow(k, 1.5) * Math.sqrt(FCK); }
  function lbd(phi) { return phi / 4 * 435 / FBD; }
  function pilesOf(n) {
    if (n === 2) return [[-0.5, 0], [0.5, 0]];
    if (n === 3) return [[-0.5, R3 / 6], [0.5, R3 / 6], [0, -R3 / 3]];
    if (n === 4) return [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]];
    return [[-1, -0.5], [0, -0.5], [1, -0.5], [-1, 0.5], [0, 0.5], [1, 0.5]];
  }

  /* ------------------------------------------------------------------ §1: plan and first depth */
  RZMini.add("u12-plan", {
    title: ["The plan of the cap and its first depth", "Pelan pile cap dan kedalaman pertamanya"],
    lead: ["Piles at s = 3φ, the edge of the cap 150 mm beyond the pile faces. Change the number of piles and their size: the plan follows, and the table gives a depth to start from.",
           "Pile pada s = 3φ, tepi pile cap 150 mm melepasi muka pile. Ubah bilangan pile dan saiznya: pelan akan mengikut, dan jadual memberi kedalaman permulaan."],
    state: { n: 4, ph: 500 },
    controls: [
      { k: "n", type: "seg", label: ["Piles", "Pile"], opts: [[2, "2"], [3, "3"], [4, "4"], [6, "6"]] },
      { k: "ph", type: "range", label: ["Pile size φ", "Saiz pile φ"], min: 300, max: 600, step: 50, unit: "mm" }
    ],
    calc: function (s) {
      var sp = 3 * s.ph, P = pilesOf(s.n), xs = P.map(function (p) { return p[0]; }), ys = P.map(function (p) { return p[1]; }),
          L = (Math.max.apply(null, xs) - Math.min.apply(null, xs)) * sp + s.ph + 300, B = (Math.max.apply(null, ys) - Math.min.apply(null, ys)) * sp + s.ph + 300;
      return { s: sp, P: P, L: Math.round(L), B: Math.round(B), hg: T105[s.ph], h2: 2 * s.ph + 100 };
    },
    out: function (s, r) {
      return [
        { sym: "s = 3φ", v: r.s, d: 0, unit: "mm" },
        { sym: ["Plan L × B", "Pelan L × B"], v: fx(r.L, 0) + " × " + fx(r.B, 0), unit: "mm", sub: s.n === 3 ? ["bounding size; the real cap is shaped", "saiz pembatas; pile cap sebenar berbentuk"] : s.n === 2 ? "((k + 1)φ + 300) × (φ + 300)" : s.n === 4 ? "(k + 1)φ + 300" : "((2k + 1)φ + 300) × ((k + 1)φ + 300)" },
        { sym: ["First depth h", "Kedalaman pertama h"], v: r.hg, d: 0, unit: "mm", sub: ["Mosley Table 10.5; 2φ + 100 = " + r.h2 + " mm", "Mosley Table 10.5; 2φ + 100 = " + r.h2 + " mm"] }
      ];
    },
    height: function (W) { return W < 380 ? 186 : 204; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 40) / 4500, (H - 62) / 2700), cx = W / 2, cy = (H - 22) / 2 + 8, w = r.L * k, h = r.B * k, pp = s.ph * k, yc = s.n === 3 ? (R3 / 6 - R3 / 3) / 2 * r.s * k : 0,
          P = r.P.map(function (p) { return [cx + p[0] * r.s * k, cy + p[1] * r.s * k - yc]; });
      g.rect(cx - w / 2, cy - h / 2, w, h, "conc");
      P.forEach(function (p) { g.circle(p[0], p[1], pp / 2, "ring"); });
      g.rect(cx - 200 * k, cy - yc - 200 * k, 400 * k, 400 * k, "bar");
      g.dim(P[0][0], cy - h / 2 - 8, P[1][0], cy - h / 2 - 8, "s = " + r.s, "acc");
      g.text(cx, H - 6, fx(r.L, 0) + " × " + fx(r.B, 0) + " mm", "mu sm", "m");
    },
    note: function (s, r) {
      return ["The table is a starting point, not a check: shear decides the depth in the end (§4). The course notes’ cap of four 500 mm piles starts at 1100 mm and needs 1650 mm." + (r.hg !== r.h2 ? " At this size the two guides differ: " + r.hg + " mm against " + r.h2 + " mm." : ""),
              "Jadual ini ialah titik permulaan, bukan semakan: akhirnya shear yang menentukan kedalaman (§4). Pile cap empat pile 500 mm dalam nota kursus bermula pada 1100 mm dan memerlukan 1650 mm." + (r.hg !== r.h2 ? " Pada saiz ini kedua-dua panduan berbeza: " + r.hg + " mm berbanding " + r.h2 + " mm." : "")];
    }
  });

  /* ------------------------------------------------------------------ §2: the truss analogy */
  RZMini.add("u12-truss", {
    title: ["The truss analogy: the tie force T", "Truss analogy: daya tie T"],
    lead: ["Struts run from the column to the pile heads; the tie holds the pile heads together. Starts on app case F10 (two piles). Change the depth and the spacing, and watch the triangle and the tie force.",
           "Strut merentang dari column ke kepala pile; tie memegang kepala pile supaya tidak merenggang. Bermula dengan kes app F10 (dua pile). Ubah kedalaman dan jarak pile, dan perhatikan segi tiga serta daya tie."],
    state: { n: 2, N: 1545, s: 1350, d: 915 },
    controls: [
      { type: "jump", label: ["App case", "Kes app"], opts: [
        [["F10 · two", "F10 · dua"], function (s) { s.n = 2; s.N = 1545; s.s = 1350; s.d = 915; }],
        [["F11 · three", "F11 · tiga"], function (s) { s.n = 3; s.N = 2250; s.s = 1350; s.d = 875; }],
        [["F12 · four", "F12 · empat"], function (s) { s.n = 4; s.N = 8475; s.s = 1500; s.d = 987.5; }]] },
      { k: "n", type: "seg", label: ["Piles", "Pile"], opts: [[2, "2"], [3, "3"], [4, "4"]] },
      { k: "d", type: "range", label: ["Effective depth d", "Effective depth d"], min: 400, max: 1800, step: 2.5, unit: "mm", d: 1 },
      { k: "s", type: "range", label: ["Pile spacing s", "Jarak pile s"], min: 900, max: 2400, step: 50, unit: "mm" },
      { k: "N", type: "range", label: ["Column load N<sub>Ed</sub>", "Load column N<sub>Ed</sub>"], min: 500, max: 9000, step: 5, unit: "kN" }
    ],
    calc: function (s) { var m = s.n === 2 ? 4 : s.n === 3 ? 9 : 8, T = s.N * s.s / (m * s.d), mult = s.n === 4 ? 2 : 1; return { m: m, T: T, mult: mult, As: mult * T * 1e3 / 435, th: Math.atan(s.d / (s.s / 2)) * 180 / Math.PI }; },
    out: function (s, r) {
      return [
        { sym: "T = N<sub>Ed</sub>s/" + r.m + "d", v: r.T, d: 1, unit: "kN", sub: s.n === 2 ? ["the one tie", "tie yang satu itu"] : s.n === 3 ? ["each side of the triangle", "setiap sisi segi tiga"] : ["each truss; two trusses each way", "setiap truss; dua truss setiap arah"] },
        { sym: "A<sub>s</sub> = " + (r.mult === 2 ? "2T" : "T") + "/0.87f<sub>yk</sub>", v: r.As, d: 0, unit: "mm²", sub: s.n === 3 ? ["each band", "setiap jalur"] : s.n === 4 ? ["each direction", "setiap arah"] : ["along the cap", "sepanjang pile cap"] },
        { sym: ["Slope of the strut", "Kecerunan strut"], v: r.th, d: 0, unit: "°", sub: "tan θ = d/(s/2)" }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 220; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 130) / 2400, (H - 78) / 1800), cx = (W - 70) / 2, yt = 34, yb = yt + s.d * k, xl = cx - s.s * k / 2, xr = cx + s.s * k / 2, px = W - 62, py = 10, ps = 52, q, i;
      down(g, cx, 4, yt - 2); g.text(cx + 10, 14, "N = " + fx(s.N, 0), "num");
      g.line(cx, yt, xl, yb, "ink thick"); g.line(cx, yt, xr, yb, "ink thick"); g.line(xl, yb, xr, yb, "acc");
      g.circle(cx, yt, 3.5, "dotgold"); g.circle(xl, yb, 3.5, "dotgold"); g.circle(xr, yb, 3.5, "dotgold");
      up(g, xl, yb + 26, yb + 2, "mut"); up(g, xr, yb + 26, yb + 2, "mut");
      g.text(xr + 9, yb + 17, "T = " + fx(r.T, 1) + " kN", "ac");
      g.dim(xr + 16, yt, xr + 16, yb, "d", "mut"); g.dim(xl, H - 8, xr, H - 8, "s = " + fx(s.s, 0), "mut");
      g.text(xl - 6, (yt + yb) / 2, "C", "mu sm", "e");
      g.rect(px, py, ps, ps, "conc"); q = pilesOf(s.n).map(function (p) { return [px + ps / 2 + p[0] * 26, py + ps / 2 + p[1] * 26 + (s.n === 3 ? 3 : 0)]; });
      if (s.n === 2) g.line(q[0][0], q[0][1], q[1][0], q[1][1], "acc");
      else if (s.n === 3) g.poly([q[0], q[1], q[2], q[0]], "acc");
      else g.poly([q[0], q[1], q[3], q[2], q[0]], "acc");
      for (i = 0; i < q.length; i++) g.circle(q[i][0], q[i][1], 4, "ring");
      g.text(px + ps / 2, py + ps + 14, g.L(["plan: ties", "pelan: tie"]), "mu sm", "m");
    },
    note: function (s, r) {
      var a = ["A shallower cap or a wider spacing flattens the struts, and a flat strut needs a large horizontal force to hold it: T grows with s/d.", "Pile cap yang lebih cetek atau jarak pile yang lebih besar melandaikan strut, dan strut yang landai memerlukan daya mendatar yang besar untuk menahannya: T bertambah dengan s/d."];
      if (s.n === 4) return [a[0] + " With four piles each direction has two trusses, so the bars across the cap carry 2T = " + fx(2 * r.T, 1) + " kN: stopping at T halves the steel.", a[1] + " Dengan empat pile, setiap arah mempunyai dua truss, maka bar yang merentasi pile cap memikul 2T = " + fx(2 * r.T, 1) + " kN: berhenti pada T mengurangkan steel kepada separuh."];
      if (s.n === 3) return [a[0] + " With three piles T acts along each side of the triangle, and the bars are gathered in three bands. A<sub>s,min</sub> often governs (case F11).", a[1] + " Dengan tiga pile, T bertindak sepanjang setiap sisi segi tiga, dan bar dikumpulkan dalam tiga jalur. A<sub>s,min</sub> sering menentukan (kes F11)."];
      return [a[0] + " At a pile node the triangle of forces gives T/(N/2) = (s/2)/d.", a[1] + " Di nod pile, segi tiga daya memberi T/(N/2) = (s/2)/d."];
    }
  });

  /* ------------------------------------------------------------------ §3: beam theory */
  RZMini.add("u12-beam", {
    title: ["Beam theory: the two face moments", "Beam theory: dua moment di muka column"],
    lead: ["The six-pile cap of Faded Example 12.2 (app case F13). Each face moment sums the piles beyond that face. Change the moment, the spacing and the column: which piles design the bars each way?",
           "Pile cap enam pile Faded Example 12.2 (kes app F13). Setiap moment di muka menjumlahkan pile yang melepasi muka itu. Ubah moment, jarak pile dan column: pile manakah yang menentukan bar bagi setiap arah?"],
    state: { M: 75, s: 0.9, c: 0.4, N: 4200 },
    controls: [
      { k: "M", type: "range", label: ["Moment M<sub>Ed</sub> (about y)", "Moment M<sub>Ed</sub> (pada paksi y)"], min: 0, max: 600, step: 5, unit: "kN m" },
      { k: "s", type: "range", label: ["Pile spacing s", "Jarak pile s"], min: 0.9, max: 1.8, step: 0.05, unit: "m", d: 2 },
      { k: "c", type: "range", label: ["Column size c", "Saiz column c"], min: 0.3, max: 0.8, step: 0.05, unit: "m", d: 2 },
      { k: "N", type: "range", label: ["Column load N<sub>Ed</sub>", "Load column N<sub>Ed</sub>"], min: 2000, max: 8000, step: 50, unit: "kN" }
    ],
    calc: function (s) { var Fm = s.N / 6, dF = s.M * s.s / (4 * s.s * s.s), Fu = Fm + dF; return { Fm: Fm, dF: dF, Fu: Fu, Fl: Fm - dF, ax: s.s - s.c / 2, ay: s.s / 2 - s.c / 2, Mx: 2 * Fu * (s.s - s.c / 2), My: 3 * Fm * (s.s / 2 - s.c / 2) }; },
    out: function (s, r) {
      return [
        { sym: "F<sub>max</sub>", v: r.Fu, d: 1, unit: "kN", sub: "N/6 + Mx/Σx² = " + fx(r.Fm, 1) + " + " + fx(r.dF, 1) },
        { sym: "M<sub>xx</sub> = 2F<sub>max</sub>(x − c/2)", v: r.Mx, d: 1, unit: "kN m", sub: ["bars along the length; arm " + fx(r.ax, 2) + " m", "bar sepanjang panjang; lengan " + fx(r.ax, 2) + " m"] },
        { sym: "M<sub>yy</sub> = 3F<sub>mean</sub>(s/2 − c/2)", v: r.My, d: 1, unit: "kN m", sub: ["bars across; arm " + fx(r.ay, 2) + " m", "bar merentas; lengan " + fx(r.ay, 2) + " m"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 214; },
    draw: function (g, s, r, W, H) {
      var k = Math.min((W - 30) / 4.6, (H - 30) / 2.9), cx = W / 2, cy = H / 2 - 4, w = (2 * s.s + 0.6) * k, h = (s.s + 0.6) * k, pp = 0.3 * k, X = function (x) { return cx + x * k; }, Y = function (y) { return cy + y * k; }, F = [r.Fl, r.Fm, r.Fu], i, j;
      g.rect(cx - w / 2, cy - h / 2, w, h, "conc");
      g.rect(X(s.c / 2), cy - h / 2, w / 2 - s.c / 2 * k, h, "zbad"); g.rect(cx - w / 2, Y(s.c / 2), w, h / 2 - s.c / 2 * k, "block");
      for (i = 0; i < 3; i++) for (j = 0; j < 2; j++) { g.rect(X((i - 1) * s.s) - pp / 2, Y((j - 0.5) * s.s) - pp / 2, pp, pp, "ring"); if (j === 0) g.text(X((i - 1) * s.s), cy - h / 2 - 6, fx(F[i], 0), "num", "m"); }
      g.rect(X(-s.c / 2), Y(-s.c / 2), s.c * k, s.c * k, "bar");
      g.line(X(s.c / 2), cy - h / 2 - 6, X(s.c / 2), cy + h / 2 + 6, "badl dash"); g.line(cx - w / 2 - 6, Y(s.c / 2), cx + w / 2 + 6, Y(s.c / 2), "acc dash");
      g.text(cx + w / 2, H - 4, g.L(["red: M_xx", "merah: M_xx"]), "bad sm", "e"); g.text(cx - w / 2, H - 4, g.L(["tinted: M_yy", "berlorek: M_yy"]), "ac sm");
    },
    note: function (s, r) {
      return ["Along the length, the two end piles beyond the right face: 2 × " + fx(r.Fu, 1) + " × " + fx(r.ax, 2) + " = " + fx(r.Mx, 1) + " kN m. Across, one row of three piles beyond the lower face; their loads add to three times the mean whatever the moment: 3 × " + fx(r.Fm, 1) + " × " + fx(r.ay, 2) + " = " + fx(r.My, 1) + " kN m. The middle piles lie inside the faces along the length and add nothing to M<sub>xx</sub>.",
              "Sepanjang panjang, dua pile hujung yang melepasi muka kanan: 2 × " + fx(r.Fu, 1) + " × " + fx(r.ax, 2) + " = " + fx(r.Mx, 1) + " kN m. Merentas, satu baris tiga pile yang melepasi muka bawah; jumlah load-nya ialah tiga kali nilai purata walau berapa pun moment: 3 × " + fx(r.Fm, 1) + " × " + fx(r.ay, 2) + " = " + fx(r.My, 1) + " kN m. Pile tengah berada di dalam muka column sepanjang panjang dan tidak menyumbang kepada M<sub>xx</sub>."];
    }
  });

  /* ------------------------------------------------------------------ §4: the shear section and beta */
  var BPH = 500, BBAR = 25;
  function beta(s) {
    var d = s.h - CV - 1.5 * BBAR, B = s.s + BPH + 300, bw = s.s > 3 * BPH + 1e-9 ? Math.min(B, 6 * BPH) : B, av = s.s / 2 - s.c / 2 - 0.3 * BPH, VEs = s.N / 2, fl = av < 0.5 * d,
        b0 = Math.min(Math.max(av, 0.5 * d) / (2 * d), 1), lanc = ((BPH + 300) / 2 - CV) + (d - CV), anch = lbd(BBAR) <= lanc, VE = (anch ? b0 : 1) * VEs, VRc = vmin(d) * bw * d / 1000, VRx = 0.5 * bw * d * NU * FCK / 1.5 / 1000;
    return { d: d, B: B, bw: bw, av: av, VEs: VEs, floor: fl, beta: b0, anch: anch, VE: VE, VRc: VRc, VRx: VRx, ok: VE <= VRc + 1e-9 && VEs <= VRx, geom: av > 10 };
  }
  RZMini.add("u12-beta", {
    title: ["Shear at φ/5: β and its floor", "Shear pada φ/5: β dan lantainya"],
    lead: ["The course notes’ four-pile cap (app case F12): 500 mm piles, H25 bars, C30/37, d = h − 112.5 mm. Deepen the cap and watch β: when does it stop falling, and what then makes the check pass?",
           "Pile cap empat pile dalam nota kursus (kes app F12): pile 500 mm, bar H25, C30/37, d = h − 112.5 mm. Dalamkan pile cap dan perhatikan β: bilakah ia berhenti menurun, dan apakah yang kemudian membolehkan semakan lulus?"],
    state: { h: 1100, s: 1500, c: 500, N: 8475 },
    controls: [
      { k: "h", type: "range", label: ["Depth of the cap h", "Kedalaman pile cap h"], min: 700, max: 2200, step: 50, unit: "mm" },
      { k: "s", type: "range", label: ["Pile spacing s", "Jarak pile s"], min: 1500, max: 2500, step: 50, unit: "mm" },
      { k: "c", type: "range", label: ["Column size c", "Saiz column c"], min: 400, max: 800, step: 50, unit: "mm" },
      { k: "N", type: "range", label: ["Column load N<sub>Ed</sub>", "Load column N<sub>Ed</sub>"], min: 3000, max: 12000, step: 25, unit: "kN" }
    ],
    calc: beta,
    out: function (s, r) {
      return [
        { sym: "a<sub>v</sub>", v: r.av, d: 0, unit: "mm", sub: "0.5d = " + fx(0.5 * r.d, 0) + " mm" },
        { sym: "β", v: r.anch ? r.beta : 1, d: 3, sub: !r.anch ? ["bars not anchored: no reduction", "bar tidak ber-anchor: tiada pengurangan"] : r.floor ? ["at the floor: a<sub>v</sub> < 0.5d", "pada lantai: a<sub>v</sub> < 0.5d"] : "a<sub>v</sub>/2d" },
        { sym: "V<sub>Rd,c</sub>", v: r.VRc, d: 1, unit: "kN", sub: "v<sub>min</sub>bd, b = " + fx(r.bw, 0) + ", d = " + fx(r.d, 1) },
        { sym: "βV<sub>Ed</sub>", v: fx(r.VE, 1) + " kN", tone: r.ok ? "good" : "bad", sub: r.ok ? ["≤ V<sub>Rd,c</sub>: the depth is enough", "≤ V<sub>Rd,c</sub>: kedalaman mencukupi"] : r.VEs > r.VRx ? ["V<sub>Ed</sub> exceeds 0.5bdνf<sub>cd</sub>: deepen the cap", "V<sub>Ed</sub> melebihi 0.5bdνf<sub>cd</sub>: dalamkan pile cap"] : ["> V<sub>Rd,c</sub>: deepen the cap", "> V<sub>Rd,c</sub>: dalamkan pile cap"] }
      ];
    },
    height: function (W) { return W < 380 ? 204 : 224; },
    draw: function (g, s, r, W, H) {
      /* the right half of the cap, from the centre line of the column */
      var k = Math.min((W - 60) / 1650, (H - 92) / Math.max(s.h, 1300)), xc = 26, yt = 30, yb = yt + s.h * k, xe = xc + r.B / 2 * k, xp = xc + s.s / 2 * k, xf = xc + s.c / 2 * k, xs = xf + r.av * k, pw = BPH * k, x5 = xf + 0.5 * r.d * k;
      g.rect(xc, yt, xe - xc, s.h * k, "conc"); g.rect(xc, 8, s.c / 2 * k, yt - 8, "colbox"); g.line(xc, 2, xc, yb + 30, "mut dash");
      g.rect(xp - pw / 2, yb, pw, 26, "ring");
      g.line(xf, yt, xp - pw / 2 + 0.2 * pw, yb, "mut dash");
      if (x5 < xe - 2) { g.line(x5, yt + 3, x5, yb - 3, "gold dash thick"); g.text(x5 + 4, yt + 14, "0.5d", "mu sm"); }
      g.line(xs, yt - 6, xs, yb + 8, "acc dash");
      g.dim(xf, H - 24, xs, H - 24, "", "acc"); g.text(xs + 7, H - 20, "a_v = " + fx(r.av, 0) + " mm", "ac sm");
      g.text(xe + 6, (yt + yb) / 2, "h = " + fx(s.h, 0), "mu sm"); g.text(xe + 6, (yt + yb) / 2 + 16, "d = " + fx(r.d, 1), "mu sm");
      g.text(xc + 4, H - 4, g.L(["section φ/5 inside the pile face", "section φ/5 ke dalam dari muka pile"]), "mu sm");
    },
    note: function (s, r) {
      if (!r.anch) return ["The cap is so shallow that the bent-up bars cannot anchor beyond the pile centre lines, so β may not be used at all: the whole V<sub>Ed</sub> = " + fx(r.VEs, 1) + " kN stands against V<sub>Rd,c</sub>.", "Pile cap terlalu cetek sehingga bar yang dibengkokkan ke atas tidak dapat ber-anchor melepasi garis tengah pile, maka β tidak boleh digunakan langsung: keseluruhan V<sub>Ed</sub> = " + fx(r.VEs, 1) + " kN dibandingkan dengan V<sub>Rd,c</sub>."];
      return r.floor
        ? ["a<sub>v</sub> = " + fx(r.av, 0) + " mm is less than 0.5d = " + fx(0.5 * r.d, 0) + " mm, so EC2 takes a<sub>v</sub> = 0.5d and β = 0.25: the shear is divided by four at most, 0.25 × " + fx(r.VEs, 1) + " = " + fx(r.VE, 1) + " kN. Inside the floor a deeper cap no longer lowers βV<sub>Ed</sub>; it raises V<sub>Rd,c</sub> through d.",
           "a<sub>v</sub> = " + fx(r.av, 0) + " mm kurang daripada 0.5d = " + fx(0.5 * r.d, 0) + " mm, maka EC2 mengambil a<sub>v</sub> = 0.5d dan β = 0.25: shear dibahagi empat paling banyak, 0.25 × " + fx(r.VEs, 1) + " = " + fx(r.VE, 1) + " kN. Di dalam lantai, pile cap yang lebih dalam tidak lagi menurunkan βV<sub>Ed</sub>; ia menaikkan V<sub>Rd,c</sub> melalui d."]
        : ["a<sub>v</sub> = " + fx(r.av, 0) + " mm is more than 0.5d, so β = a<sub>v</sub>/2d = " + fx(r.beta, 3) + " and βV<sub>Ed</sub> = " + fx(r.VE, 1) + " kN. Here a deeper cap helps twice: β falls and V<sub>Rd,c</sub> rises.",
           "a<sub>v</sub> = " + fx(r.av, 0) + " mm melebihi 0.5d, maka β = a<sub>v</sub>/2d = " + fx(r.beta, 3) + " dan βV<sub>Ed</sub> = " + fx(r.VE, 1) + " kN. Di sini pile cap yang lebih dalam membantu dua kali: β menurun dan V<sub>Rd,c</sub> meningkat."];
    }
  });

  /* ------------------------------------------------------------------ §5: the column face */
  RZMini.add("u12-face", {
    title: ["The column face: v<sub>Ed,0</sub> against v<sub>Rd,max</sub>", "Muka column: v<sub>Ed,0</sub> berbanding v<sub>Rd,max</sub>"],
    lead: ["The course notes’ four-pile cap (C30/37, d = h − 100 mm). The 2014 amendment of EC2 lowered the limit from 0.5νf<sub>cd</sub> to 0.4νf<sub>cd</sub>: switch between them, then change the column and the depth.",
           "Pile cap empat pile dalam nota kursus (C30/37, d = h − 100 mm). Pindaan 2014 EC2 menurunkan had daripada 0.5νf<sub>cd</sub> kepada 0.4νf<sub>cd</sub>: tukar antara kedua-duanya, kemudian ubah column dan kedalaman."],
    state: { lim: 0.4, N: 8475, c: 500, h: 1100, M: 0 },
    controls: [
      { k: "lim", type: "seg", label: ["Limit v<sub>Rd,max</sub>", "Had v<sub>Rd,max</sub>"], opts: [[0.4, ["0.4νf<sub>cd</sub> (2014)", "0.4νf<sub>cd</sub> (2014)"]], [0.5, ["0.5νf<sub>cd</sub> (2004)", "0.5νf<sub>cd</sub> (2004)"]]] },
      { k: "c", type: "range", label: ["Column size c", "Saiz column c"], min: 300, max: 800, step: 50, unit: "mm" },
      { k: "h", type: "range", label: ["Depth of the cap h", "Kedalaman pile cap h"], min: 700, max: 2200, step: 50, unit: "mm" },
      { k: "N", type: "range", label: ["Column load N<sub>Ed</sub>", "Load column N<sub>Ed</sub>"], min: 2000, max: 12000, step: 25, unit: "kN" },
      { k: "M", type: "range", label: ["Moment M<sub>Ed</sub>", "Moment M<sub>Ed</sub>"], min: 0, max: 600, step: 5, unit: "kN m" }
    ],
    calc: function (s) { var d = s.h - CV - 25, bt = 1 + 0.6 * (s.M * 1e3 / s.N) * (4 * s.c / (1.5 * s.c * s.c)), v = bt * s.N * 1e3 / (4 * s.c * d), v4 = 0.4 * NU * FCK / 1.5, v5 = 0.5 * NU * FCK / 1.5, lim = s.lim === 0.4 ? v4 : v5; return { d: d, bt: bt, v: v, v4: v4, v5: v5, lim: lim, ok: v <= lim + 1e-9 }; },
    out: function (s, r) {
      return [
        { sym: "u<sub>0</sub> = 4c", v: 4 * s.c, d: 0, unit: "mm", sub: "d = " + fx(r.d, 0) + " mm" },
        { sym: "β", v: r.bt, d: 3, sub: s.M > 0 ? "1 + 0.6(M/N)(u<sub>0</sub>/W<sub>0</sub>)" : ["axial load only", "axial load sahaja"] },
        { sym: "v<sub>Ed,0</sub> = βN<sub>Ed</sub>/u<sub>0</sub>d", v: fx(r.v, 2) + " N/mm²", tone: r.ok ? "good" : "bad", sub: r.ok ? ["≤ " + fx(r.lim, 2) + " N/mm²", "≤ " + fx(r.lim, 2) + " N/mm²"] : ["> " + fx(r.lim, 2) + " N/mm²: a larger column or a deeper cap", "> " + fx(r.lim, 2) + " N/mm²: column lebih besar atau pile cap lebih dalam"] }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var x0 = 16, x1 = W - 16, top = 7, X = function (v) { return x0 + (x1 - x0) * Math.min(v, top) / top; }, y = 58, i;
      g.text(x0, 20, g.L(["stress round the column face (N/mm²)", "stress di sekeliling muka column (N/mm²)"]), "mu sm");
      g.rect(x0, y, x1 - x0, 26, "track"); g.rect(x0, y, X(r.v) - x0, 26, r.ok ? "zgood" : "zbad");
      for (i = 0; i <= 7; i++) { g.line(X(i), y + 26, X(i), y + 31, "mut"); g.text(X(i), y + 44, String(i), "mu sm", "m"); }
      g.line(X(r.v4), y - 14, X(r.v4), y + 30, s.lim === 0.4 ? "badl" : "mut dash"); g.text(X(r.v4) - 4, y - 18, "0.4νfcd = " + fx(r.v4, 2), s.lim === 0.4 ? "bad sm" : "mu sm", "e");
      g.line(X(r.v5), y - 14, X(r.v5), y + 30, s.lim === 0.5 ? "badl" : "mut dash"); g.text(X(r.v5) + 4, y - 18, "0.5νfcd = " + fx(r.v5, 2), s.lim === 0.5 ? "bad sm" : "mu sm");
      g.text(Math.min(Math.max(X(r.v), x0 + 60), x1), y + 68, "v_Ed,0 = " + fx(r.v, 2), r.ok ? "good" : "bad", "e");
    },
    note: function (s, r) {
      return ["v<sub>Ed,0</sub> = " + fx(r.bt, 3) + " × " + fx(s.N, 0) + " × 10³/(" + fx(4 * s.c, 0) + " × " + fx(r.d, 0) + ") = " + fx(r.v, 2) + " N/mm². " + (r.v > r.v4 && r.v <= r.v5 ? "This value passes the 2004 limit and fails the 2014 one: the choice of limit decides. The course and the app use 0.4νf<sub>cd</sub>." : "With piles at 3φ there is no punching perimeter at 2d; this crushing check at the face, and the same check round each pile, are what remain.") + " The depth and the column size help; more bars do not.",
              "v<sub>Ed,0</sub> = " + fx(r.bt, 3) + " × " + fx(s.N, 0) + " × 10³/(" + fx(4 * s.c, 0) + " × " + fx(r.d, 0) + ") = " + fx(r.v, 2) + " N/mm². " + (r.v > r.v4 && r.v <= r.v5 ? "Nilai ini lulus had 2004 dan gagal had 2014: pilihan had yang menentukan. Kursus dan app menggunakan 0.4νf<sub>cd</sub>." : "Dengan pile pada 3φ, tiada punching perimeter pada 2d; yang tinggal ialah semakan crushing di muka ini, dan semakan yang sama di sekeliling setiap pile.") + " Kedalaman dan saiz column membantu; menambah bar tidak membantu."];
    }
  });

  /* ------------------------------------------------------------------ §6: anchorage of the bent-up tie */
  RZMini.add("u12-anch", {
    title: ["Bent-up ties: is the anchorage long enough?", "Tie yang dibengkokkan ke atas: adakah anchorage cukup panjang?"],
    lead: ["The course notes’ cap: bars in C30/37, cover 75 mm, pile centre line 150 mm + φ<sub>p</sub>/2 from the edge. The thick line is the length available beyond the pile; the gold dot marks l<sub>bd</sub> along it.",
           "Pile cap dalam nota kursus: bar dalam C30/37, cover 75 mm, garis tengah pile 150 mm + φ<sub>p</sub>/2 dari tepi. Garisan tebal ialah panjang tersedia melepasi pile; titik emas menandakan l<sub>bd</sub> di sepanjangnya."],
    state: { bar: 25, h: 1100, ph: 500 },
    controls: [
      { k: "bar", type: "seg", label: ["Bar", "Bar"], opts: [[16, "H16"], [20, "H20"], [25, "H25"], [32, "H32"]] },
      { k: "h", type: "range", label: ["Depth of the cap h", "Kedalaman pile cap h"], min: 500, max: 1700, step: 50, unit: "mm" },
      { k: "ph", type: "range", label: ["Pile size φ<sub>p</sub>", "Saiz pile φ<sub>p</sub>"], min: 300, max: 600, step: 50, unit: "mm" }
    ],
    calc: function (s) { var d = s.h - CV - 1.5 * s.bar, edge = 150 + s.ph / 2, lb = lbd(s.bar), a1 = edge - CV, a2 = d - CV; return { d: d, edge: edge, lbd: lb, a1: a1, a2: a2, av: a1 + a2, ok: lb <= a1 + a2 }; },
    out: function (s, r) {
      return [
        { sym: "l<sub>bd</sub> = (φ/4)(0.87f<sub>yk</sub>/f<sub>bd</sub>)", v: r.lbd, d: 0, unit: "mm", sub: "f<sub>bd</sub> = " + fx(FBD, 2) + " N/mm²" },
        { sym: ["Available", "Tersedia"], v: fx(r.av, 1) + " mm", tone: r.ok ? "good" : "bad", sub: r.ok ? ["(" + fx(r.edge, 0) + " − 75) + (" + fx(r.d, 1) + " − 75) ≥ l<sub>bd</sub>: β is valid", "(" + fx(r.edge, 0) + " − 75) + (" + fx(r.d, 1) + " − 75) ≥ l<sub>bd</sub>: β sah"] : ["(" + fx(r.edge, 0) + " − 75) + (" + fx(r.d, 1) + " − 75) < l<sub>bd</sub>: no β in the shear check", "(" + fx(r.edge, 0) + " − 75) + (" + fx(r.d, 1) + " − 75) < l<sub>bd</sub>: tiada β dalam semakan shear"] }
      ];
    },
    height: function (W) { return W < 380 ? 196 : 212; },
    draw: function (g, s, r, W, H) {
      /* the end of the cap: 1000 mm of it, the last pile, the bar bent up at the end */
      var k = Math.min((W - 110) / 1000, (H - 62) / Math.max(s.h, 1200)), xl = 20, xe = xl + 1000 * k, yt = 14, yb = yt + s.h * k, xp = xe - r.edge * k, pw = s.ph * k, yBar = yb - CV * k, xBar = xe - CV * k, yTop = yBar - r.a2 * k, t, px, py;
      g.rect(xl, yt, xe - xl, s.h * k, "conc"); g.line(xl, yt, xl, yb, "mut dash");
      g.rect(xp - pw / 2, yb, pw, 26, "ring"); g.line(xp, yb + 30, xp, yt - 6, "mut dash");
      g.poly([[xl, yBar], [xp, yBar]], "ink thick"); g.poly([[xp, yBar], [xBar, yBar], [xBar, yTop]], "acc");
      t = Math.min(r.lbd, r.av); if (t <= r.a1) { px = xp + t * k; py = yBar; } else { px = xBar; py = yBar - (t - r.a1) * k; }
      g.circle(px, py, 5.5, r.ok ? "dotgold" : "dotbad");
      g.text(xe + 7, (yBar + yTop) / 2 + 4, fx(r.a2, 0) + " mm", "ac sm"); g.text((xp + xBar) / 2, yBar - 7, fx(r.a1, 0), "ac sm", "m");
      g.text(xe + 7, yt + 12, "h = " + fx(s.h, 0), "mu sm");
      g.text(6, H - 4, g.L(["l_bd = " + fx(r.lbd, 0) + " mm, from the pile centre line", "l_bd = " + fx(r.lbd, 0) + " mm, dari garis tengah pile"]), r.ok ? "mu sm" : "bad sm");
    },
    note: function (s, r) {
      return r.ok
        ? ["The bar runs " + fx(r.a1, 0) + " mm to the bend and " + fx(r.a2, 0) + " mm up: " + fx(r.av, 1) + " mm beyond the pile centre line, more than l<sub>bd</sub> = " + fx(r.lbd, 0) + " mm. The tie is anchored where the strut meets it, which is also what makes the β reduction valid. Counting the bars in ρ<sub>l</sub> needs more: l<sub>bd</sub> + d = " + fx(r.lbd + r.d, 0) + " mm beyond the shear section.",
           "Bar merentang " + fx(r.a1, 0) + " mm hingga ke bengkokan dan " + fx(r.a2, 0) + " mm ke atas: " + fx(r.av, 1) + " mm melepasi garis tengah pile, melebihi l<sub>bd</sub> = " + fx(r.lbd, 0) + " mm. Tie ber-anchor di tempat strut bertemu dengannya, dan inilah juga yang menjadikan pengurangan β sah. Mengira bar dalam ρ<sub>l</sub> memerlukan lebih lagi: l<sub>bd</sub> + d = " + fx(r.lbd + r.d, 0) + " mm melepasi shear section."]
        : ["Only " + fx(r.av, 1) + " mm is available beyond the pile centre line, less than l<sub>bd</sub> = " + fx(r.lbd, 0) + " mm. The tie is not fully anchored, so β may not be used. A deeper cap lengthens the bent-up leg; a smaller bar shortens l<sub>bd</sub>.",
           "Hanya " + fx(r.av, 1) + " mm tersedia melepasi garis tengah pile, kurang daripada l<sub>bd</sub> = " + fx(r.lbd, 0) + " mm. Tie tidak ber-anchor sepenuhnya, maka β tidak boleh digunakan. Pile cap yang lebih dalam memanjangkan kaki yang dibengkokkan ke atas; bar yang lebih kecil memendekkan l<sub>bd</sub>."];
    }
  });
})();
