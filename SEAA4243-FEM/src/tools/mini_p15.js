/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Plane Frame (Week 5), in §2 to §6 of the notes (§1 introduces the beam-column element and
   the dof numbers: no variable to move):
     fr-load    §2  a uniform load across and along a member -> the six entries of {q'}                                (Eq. (4.44))
     fr-T       §3  the angle β of element 1 of Worked Example 4.2 -> the node-1 block of its global [k]               (Eqs (4.45) to (4.47))
     fr-solve   §4  the frame of Worked Example 4.2 with H, q and the column height changed -> D_3 ... D_6, the five
                    reactions and the three sums of statics                                                            (Eqs (4.63) to (4.66))
     fr-nvm     §5  the same frame -> the moment at the knee, the largest sagging moment and its place, the moment at
                    the clamp, with the moment diagram on the tension side                                             (Eqs (4.69) to (4.72))
     fr-portal  §6  the fixed-base portal of the notes with I_b/I_c, h and H changed -> ρ, the base and top moments
                    and the sway by slope-deflection                                                                   (the formulas of §6)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Signs of the notes: q across a
   member positive along +y′ (a downward load on a level member is negative), N tension +, V = dM/dx, M sagging +.
   Fixed and said on the page: E = 200 × 10⁶ kN/m², A = 0.04 m², I = 1.333 × 10⁻⁴ m⁴; in §4 and §5 the pin at node 1,
   the clamp at node 3 and the 4 m beam. fr-solve and fr-nvm assemble and solve the frame in the browser.
   src/tools/functest_mini.cjs checks the numbers against the notes (D = 7.62 × 10⁻⁵, 5.25 × 10⁻⁶, −5.26 × 10⁻⁶,
   −1.55 × 10⁻⁴; B = 0.49, 8.42, −10.49, 11.58, −8.79; M = −2.47, 4.62 at 1.684 m, −8.79; portal 13.28, 11.72,
   2.320 × 10⁻³) and against statics and the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, E = 200e6, AR = 0.04, IZ = 1.333e-4, EA = E * AR, EI = E * IZ;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 8 * dx + 4 * dy, y1 - 8 * dy - 4 * dx], [x1, y1], [x1 - 8 * dx - 4 * dy, y1 - 8 * dy + 4 * dx]], cls || "acc");
  }
  function kloc(L) {
    var a = EA / L, b = 12 * EI / (L * L * L), c = 6 * EI / (L * L), d = 4 * EI / L, e = 2 * EI / L;
    return [[a, 0, 0, -a, 0, 0], [0, b, c, 0, -b, c], [0, c, d, 0, -c, e], [-a, 0, 0, a, 0, 0], [0, -b, -c, 0, b, -c], [0, c, e, 0, -c, d]];
  }
  function Tm(c, s) { return [[c, s, 0, 0, 0, 0], [-s, c, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [0, 0, 0, c, s, 0], [0, 0, 0, -s, c, 0], [0, 0, 0, 0, 0, 1]]; }
  function kglob(L, c, s) {
    var k = kloc(L), T = Tm(c, s), kt = [], K = [], i, j, m;
    for (i = 0; i < 6; i++) { kt.push([]); for (j = 0; j < 6; j++) { kt[i][j] = 0; for (m = 0; m < 6; m++) kt[i][j] += k[i][m] * T[m][j]; } }
    for (i = 0; i < 6; i++) { K.push([]); for (j = 0; j < 6; j++) { K[i][j] = 0; for (m = 0; m < 6; m++) K[i][j] += T[m][i] * kt[m][j]; } }
    return K;
  }

  /* ------------------------------------------------------------------ §2: member loads */
  RZMini.add("fr-load", {
    title: ["Member loads of a beam-column", "Load pada member bagi beam-column"],
    lead: ["One member in its local axes. Give it a uniform load across (q, negative is along −y′, downward on a level member) and along (q<sub>x</sub>): the bar takes the part along, the beam takes the part across.",
           "Satu member dalam paksi local-nya. Berikan load seragam merentas (q, negatif bermaksud arah −y′, iaitu ke bawah bagi member mendatar) dan di sepanjang member (q<sub>x</sub>): bar mengambil bahagian di sepanjang, beam mengambil bahagian merentas."],
    state: { q: -8, qx: 0, L: 6 },
    controls: [
      { k: "q", type: "range", label: ["Load across, q", "Load merentas, q"], min: -10, max: 0, step: 0.5, unit: "kN/m", d: 1 },
      { k: "qx", type: "range", label: ["Load along, q<sub>x</sub>", "Load di sepanjang, q<sub>x</sub>"], min: 0, max: 6, step: 0.5, unit: "kN/m", d: 1 },
      { k: "L", type: "range", label: ["Member length L", "Panjang member L"], min: 2, max: 8, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var L = s.L; return { q: [s.qx * L / 2, s.q * L / 2, s.q * L * L / 12, s.qx * L / 2, s.q * L / 2, -s.q * L * L / 12] }; },
    out: function (s, r) {
      return [
        { sym: "q′<sub>1</sub> · q′<sub>4</sub>", v: sg(r.q[0], 2) + " · " + sg(r.q[3], 2), unit: "kN", sub: ["along: q<sub>x</sub>L/2 each, from the bar", "di sepanjang: q<sub>x</sub>L/2 setiap satu, daripada bar"] },
        { sym: "q′<sub>2</sub> · q′<sub>5</sub>", v: sg(r.q[1], 2) + " · " + sg(r.q[4], 2), unit: "kN", sub: ["across: qL/2 each, from the beam", "merentas: qL/2 setiap satu, daripada beam"] },
        { sym: "q′<sub>3</sub> · q′<sub>6</sub>", v: sg(r.q[2], 2) + " · " + sg(r.q[5], 2), unit: "kN m", sub: ["couples: qL²/12 and −qL²/12", "couple: qL²/12 dan −qL²/12"] }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var x0 = 60, x1 = W - 60, yb = 62, i, x, hq = 8 + 22 * Math.abs(s.q) / 10;
      if (s.q) { g.rect(x0, yb - 8 - hq, x1 - x0, hq, "mdiag"); for (i = 0; i <= 5; i++) { x = x0 + (x1 - x0) * i / 5; arrow(g, x, yb - 8 - hq, x, yb - 9, "mut"); } }
      if (s.qx) for (i = 0; i < 4; i++) { x = x0 + (x1 - x0) * (i + 0.3) / 4; arrow(g, x, yb + 12, x + 22, yb + 12, "gold thick"); }
      g.line(x0, yb, x1, yb, "ink thick"); g.circle(x0, yb, 4.5, "ring"); g.circle(x1, yb, 4.5, "ring");
      g.text(x0, H - 44, sg(r.q[0], 2), "num", "m"); g.text(x0, H - 27, sg(r.q[1], 2), "ac", "m"); g.text(x0, H - 10, sg(r.q[2], 2), "num", "m");
      g.text(x1, H - 44, sg(r.q[3], 2), "num", "m"); g.text(x1, H - 27, sg(r.q[4], 2), "ac", "m"); g.text(x1, H - 10, sg(r.q[5], 2), "num", "m");
      g.text((x0 + x1) / 2, H - 44, g.L(["along x′, kN", "arah x′, kN"]), "mu sm", "m"); g.text((x0 + x1) / 2, H - 27, g.L(["along y′, kN", "arah y′, kN"]), "mu sm", "m"); g.text((x0 + x1) / 2, H - 10, g.L(["couple, kN m", "couple, kN m"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["{q′} is the bar’s load vector, (2.42b), in entries 1 and 4 and the beam’s, (3.45), in entries 2, 3, 5 and 6: nothing new, only the two placed side by side. " + (s.q === -8 && s.L === 6 && !s.qx ? "This is the quick check below: 8 kN/m downward on 6 m gives q′<sub>2</sub> = −24 kN and q′<sub>3</sub> = −24 kN m." : "The six numbers are still in local axes: for an inclined member they go through [T]<sup>T</sup> before assembly."),
              "{q′} ialah load vector bagi bar, (2.42b), dalam entri 1 dan 4 dan bagi beam, (3.45), dalam entri 2, 3, 5 dan 6: tiada yang baharu, hanya kedua-duanya diletak bersebelahan. " + (s.q === -8 && s.L === 6 && !s.qx ? "Inilah semak cepat di bawah: 8 kN/m ke bawah pada 6 m memberi q′<sub>2</sub> = −24 kN dan q′<sub>3</sub> = −24 kN m." : "Enam nombor itu masih dalam paksi local: bagi member condong ia melalui [T]<sup>T</sup> sebelum assembly.")];
    }
  });

  /* ------------------------------------------------------------------ §3: the transformation */
  RZMini.add("fr-T", {
    title: ["Turning a beam-column: the node-1 block of [k]", "Memutar beam-column: blok node 1 bagi [k]"],
    lead: ["Element 1 of Worked Example 4.2 (L = 5 m: EA/L = 1600, 12EI/L³ = 2.56, 6EI/L² = 6.40, 4EI/L = 21.33, all × 10³). Turn it and watch the 3 × 3 block of node 1 in [k] = [T]<sup>T</sup>[k′][T].",
           "Element 1 dalam Worked Example 4.2 (L = 5 m: EA/L = 1600, 12EI/L³ = 2.56, 6EI/L² = 6.40, 4EI/L = 21.33, semuanya × 10³). Putarkannya dan perhatikan blok 3 × 3 bagi node 1 dalam [k] = [T]<sup>T</sup>[k′][T]."],
    state: { beta: 90 },
    controls: [
      { k: "beta", type: "range", label: ["Angle β", "Sudut β"], min: 0, max: 180, step: 5, unit: "°" },
      { type: "jump", label: ["Named angles", "Sudut bernama"], opts: [[["0° (a beam)", "0° (beam)"], function (s) { s.beta = 0; }], ["45°", function (s) { s.beta = 45; }], [["90° (the column)", "90° (tiang)"], function (s) { s.beta = 90; }]] }
    ],
    calc: function (s) {
      var b = s.beta * Math.PI / 180, c = s.beta === 90 ? 0 : Math.cos(b), sn = s.beta === 0 || s.beta === 180 ? 0 : Math.sin(b), K = kglob(5, c, sn);
      return { c: c, s: sn, K: K.slice(0, 3).map(function (row) { return row.slice(0, 3).map(function (v) { return v / 1e3; }); }) };
    },
    out: function (s, r) {
      return [
        { sym: "k<sub>11</sub>", v: r.K[0][0], d: 2, unit: "× 10<sup>3</sup> kN/m", sub: "c² EA/L + s² 12EI/L³" },
        { sym: "k<sub>22</sub>", v: r.K[1][1], d: 2, unit: "× 10<sup>3</sup> kN/m", sub: "s² EA/L + c² 12EI/L³" },
        { sym: "k<sub>13</sub> · k<sub>23</sub>", v: sg(r.K[0][2], 2) + " · " + sg(r.K[1][2], 2), unit: "× 10<sup>3</sup> kN", sub: "−s 6EI/L² · c 6EI/L²" },
        { sym: "k<sub>33</sub>", v: r.K[2][2], d: 2, unit: "× 10<sup>3</sup> kN m", tone: "good", sub: ["4EI/L at every angle", "4EI/L pada setiap sudut"] }
      ];
    },
    height: function (W) { return 170; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(70, (W - 118) / 3), ch = 36, gx = W - 3 * cw - 12, gy = 32, i, j, mx = 50, my = 96, R = 38, lab = ["d₁", "d₂", "d₃"];
      for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) if (Math.abs(r.K[i][j]) > 5e-3) g.rect(gx + j * cw, gy + i * ch, cw, ch, "block");
      for (i = 0; i <= 3; i++) { g.line(gx, gy + i * ch, gx + 3 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 3 * ch, "mut"); }
      for (i = 0; i < 3; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, lab[i], "mu sm", "m"); for (j = 0; j < 3; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(r.K[i][j], 2), "sm", "m"); }
      g.text(gx + 1.5 * cw, H - 8, "× 10³", "mu sm", "m");
      g.line(mx - R, my, mx + R, my, "grid"); g.line(mx, my - R, mx, my + R, "grid");
      g.line(mx - 0.4 * R * r.c, my + 0.4 * R * r.s, mx + 0.9 * R * r.c, my - 0.9 * R * r.s, "ink thick"); g.circle(mx - 0.4 * R * r.c, my + 0.4 * R * r.s, 4, "dotgold"); g.circle(mx + 0.9 * R * r.c, my - 0.9 * R * r.s, 4, "ring");
      g.text(mx, H - 8, "β = " + fx(s.beta, 0) + "°", "num", "m");
    },
    note: function (s, r) {
      if (s.beta === 90) return ["The column of the worked example. EA/L and 12EI/L³ have changed places: the global x-direction is now across the member, so k<sub>11</sub> = 2.56 is its small bending stiffness and k<sub>22</sub> = 1600 its large axial stiffness, with k<sub>13</sub> = −6.40, as in (4.56).",
                                 "Tiang dalam worked example. EA/L dan 12EI/L³ telah bertukar tempat: arah x global kini merentasi member, jadi k<sub>11</sub> = 2.56 ialah bending stiffness-nya yang kecil dan k<sub>22</sub> = 1600 ialah axial stiffness-nya yang besar, dengan k<sub>13</sub> = −6.40, seperti dalam (4.56)."];
      if (s.beta === 0 || s.beta === 180) return ["A level member: [T] is the identity (or its mirror) and [k] is [k′] itself. The axial dof d<sub>1</sub> is not coupled to the other two: k<sub>12</sub> = k<sub>13</sub> = 0.",
                                                 "Member mendatar: [T] ialah identity (atau cerminannya) dan [k] ialah [k′] itu sendiri. Dof axial d<sub>1</sub> tidak berganding dengan dua yang lain: k<sub>12</sub> = k<sub>13</sub> = 0."];
      return ["At an angle every entry of the block is filled: x and y are coupled through k<sub>12</sub> = cs(EA/L − 12EI/L³), which is large because a member is far stiffer along its axis than across it. Only the rotation keeps its own stiffness, 4EI/L, because θ is the same in both sets of axes.",
              "Pada satu sudut, setiap entri blok itu terisi: x dan y berganding melalui k<sub>12</sub> = cs(EA/L − 12EI/L³), yang besar kerana member jauh lebih kaku di sepanjang paksinya berbanding merentasinya. Hanya rotation mengekalkan stiffness-nya sendiri, 4EI/L, kerana θ adalah sama dalam kedua-dua set paksi."];
    }
  });

  /* ------------------------------------------------------------------ §4 and §5: the frame of Worked Example 4.2 */
  function frame(H, q, h) {    /* column 1 -> 2 (β = 90°), beam 2 -> 3 (β = 0, 4 m, load q across); pin at node 1, clamp at node 3 */
    var Lb = 4, els = [{ L: h, c: 0, s: 1, d: [0, 1, 2, 3, 4, 5], q: 0 }, { L: Lb, c: 1, s: 0, d: [3, 4, 5, 6, 7, 8], q: q }], K = [], R = [0, 0, 0, H, 0, 0, 0, 0, 0], D = [0, 0, 0, 0, 0, 0, 0, 0, 0], i, j, m, f, t,
        free = [2, 3, 4, 5], A = [], B = [];
    for (i = 0; i < 9; i++) { K.push([0, 0, 0, 0, 0, 0, 0, 0, 0]); }
    els.forEach(function (e) {
      e.T = Tm(e.c, e.s); e.kl = kloc(e.L); e.k = kglob(e.L, e.c, e.s); e.ql = [0, e.q * e.L / 2, e.q * e.L * e.L / 12, 0, e.q * e.L / 2, -e.q * e.L * e.L / 12];
      for (i = 0; i < 6; i++) { for (m = 0; m < 6; m++) R[e.d[i]] += e.T[m][i] * e.ql[m]; for (j = 0; j < 6; j++) K[e.d[i]][e.d[j]] += e.k[i][j]; }
    });
    for (i = 0; i < 4; i++) { A.push(free.map(function (c) { return K[free[i]][c]; })); B.push(R[free[i]]); }
    for (i = 0; i < 4; i++) for (j = i + 1; j < 4; j++) { f = A[j][i] / A[i][i]; for (t = i; t < 4; t++) A[j][t] -= f * A[i][t]; B[j] -= f * B[i]; }
    for (i = 3; i >= 0; i--) { f = B[i]; for (t = i + 1; t < 4; t++) f -= A[i][t] * D[free[t]]; D[free[i]] = f / A[i][i]; }
    var Rc = {}; [0, 1, 6, 7, 8].forEach(function (r) { var v = -R[r]; for (j = 0; j < 9; j++) v += K[r][j] * D[j]; Rc[r + 1] = v; });
    els.forEach(function (e) {
      var dl = [0, 0, 0, 0, 0, 0]; for (i = 0; i < 6; i++) for (j = 0; j < 6; j++) dl[i] += e.T[i][j] * D[e.d[j]];
      e.b = [0, 0, 0, 0, 0, 0]; for (i = 0; i < 6; i++) { for (j = 0; j < 6; j++) e.b[i] += e.kl[i][j] * dl[j]; e.b[i] -= e.ql[i]; }
      e.M = function (x) { return -e.b[2] + e.b[1] * x + e.q * x * x / 2; };
    });
    var bm = els[1], xm = q < 0 && bm.b[1] > 0 && bm.b[1] / -q < Lb ? bm.b[1] / -q : null;
    return { D: D, B: Rc, els: els, h: h, Lb: Lb, knee: els[0].b[5], clamp: bm.M(Lb), xm: xm, Mmax: xm == null ? null : bm.M(xm), sFx: Rc[1] + Rc[7] + H, sFy: Rc[2] + Rc[8] + q * Lb,
             sM3: Rc[9] + h * Rc[1] - Lb * Rc[2] - q * Lb * Lb / 2 };   /* moments about node 3, anticlockwise positive */
  }
  var FCTRL = [
    { k: "H", type: "range", label: ["Load at the knee, along x", "Load di knee, arah x"], min: 0, max: 20, step: 1, unit: "kN" },
    { k: "q", type: "range", label: ["Load on the beam, q", "Load pada beam, q"], min: -10, max: 0, step: 0.5, unit: "kN/m", d: 1 },
    { k: "h", type: "range", label: ["Column height", "Ketinggian tiang"], min: 3, max: 6, step: 0.5, unit: "m", d: 1 }
  ];
  function isWE(s) { return s.H === 10 && s.q === -5 && s.h === 5; }
  function sketch(g, r, s, W, H, bmd) {
    var sc = Math.min(24, (H - 92) / r.h), ox = W / 2 - 2 * sc - 6, oy = H - 44, xk = ox, yk = oy - sc * r.h, xc = ox + 4 * sc, i, x, p, ms, mm, col = r.els[0], bm = r.els[1];
    g.poly([[ox, oy], [ox - 9, oy + 13], [ox + 9, oy + 13], [ox, oy]], "mut"); g.line(ox - 14, oy + 13, ox + 14, oy + 13, "mut");
    g.line(xc + 2, yk - 16, xc + 2, yk + 16, "ink thick"); for (i = -2; i <= 2; i++) g.line(xc + 2, yk + 7 * i, xc + 9, yk + 7 * i - 5, "mut");
    if (bmd) {
      mm = Math.max(Math.abs(r.knee), Math.abs(r.clamp), Math.abs(r.Mmax || 0), 1e-9); ms = 26 / mm;
      p = [[xk, oy]]; for (i = 0; i <= 10; i++) { x = r.h * i / 10; p.push([xk + ms * col.M(x), oy - sc * x]); } p.push([xk, yk]); g.poly(p, "mdiag");
      p = [[xk, yk]]; for (i = 0; i <= 24; i++) { x = 4 * i / 24; p.push([xk + sc * x, yk + ms * bm.M(x)]); } p.push([xc, yk]); g.poly(p, "mdiag");
    }
    g.line(ox, oy, xk, yk, "ink thick"); g.line(xk, yk, xc, yk, "ink thick"); g.circle(ox, oy, 4, "ring"); g.rect(xk - 4, yk - 4, 8, 8, "bar");
    g.text(ox - 10, oy - 4, "1", "mu sm", "e"); g.text(xk - 8, yk - 8, "2", "mu sm", "e"); g.text(xc + 14, yk - 8, "3", "mu sm");
    if (!bmd) {
      if (s.H) arrow(g, xk - 34, yk, xk - 6, yk, "gold thick");
      if (s.q) { for (i = 0; i <= 4; i++) arrow(g, xk + sc * i, yk - 22, xk + sc * i, yk - 5, "mut"); g.line(xk, yk - 22, xc, yk - 22, "mut"); }
    }
    return { xk: xk, yk: yk, xc: xc, oy: oy, ox: ox, sc: sc, ms: ms };
  }

  RZMini.add("fr-solve", {
    title: ["Worked Example 4.2, solved again with your numbers", "Worked Example 4.2, diselesaikan semula dengan nombor anda"],
    lead: ["The frame of the worked example, assembled and solved here: a column pinned at node 1, a 4 m beam clamped at node 3, a load H at the knee and q on the beam. Change the loads and the column height.",
           "Frame dalam worked example, di-assemble dan diselesaikan di sini: tiang dengan pin pada node 1, beam 4 m yang di-clamp pada node 3, load H di knee dan q pada beam. Ubah load dan ketinggian tiang."],
    state: { H: 10, q: -5, h: 5 },
    controls: FCTRL,
    calc: function (s) { return frame(s.H, s.q, s.h); },
    out: function (s, r) {
      return [
        { sym: "D<sub>3</sub> · D<sub>6</sub>", v: sg(1e6 * r.D[2], 1) + " · " + sg(1e6 * r.D[5], 1), unit: "× 10<sup>−6</sup> rad", sub: ["rotations at the pin and at the knee", "rotation di pin dan di knee"] },
        { sym: "D<sub>4</sub> · D<sub>5</sub>", v: sg(1e6 * r.D[3], 2) + " · " + sg(1e6 * r.D[4], 2), unit: "× 10<sup>−6</sup> m", sub: ["the knee, along x and y", "knee, arah x dan y"] },
        { sym: "B<sub>1</sub> · B<sub>2</sub>", v: sg(r.B[1], 2) + " · " + sg(r.B[2], 2), unit: "kN", sub: ["at the pin", "di pin"] },
        { sym: "B<sub>7</sub> · B<sub>8</sub> · B<sub>9</sub>", v: sg(r.B[7], 2) + " · " + sg(r.B[8], 2) + " · " + sg(r.B[9], 2), unit: "kN, kN, kN m", sub: ["at the clamp", "di clamp"] },
        { sym: "ΣF<sub>x</sub> · ΣF<sub>y</sub> · ΣM<sub>3</sub>", v: sg(r.sFx, 2) + " · " + sg(r.sFy, 2) + " · " + sg(r.sM3, 2), tone: "good", sub: ["reactions and loads together: statics holds", "reaction dan load bersama: statik dipenuhi"] }
      ];
    },
    height: function (W) { return 226; },
    draw: function (g, s, r, W, H) {
      var f = sketch(g, r, s, W, H, false);
      g.text(f.ox - 20, f.oy - 4, "B₁ = " + sg(r.B[1], 2), "sm", "e"); g.text(f.ox - 20, f.oy + 13, "B₂ = " + sg(r.B[2], 2), "sm", "e");
      g.text(f.xc + 16, f.yk + 24, "B₇ = " + sg(r.B[7], 2), "sm"); g.text(f.xc + 16, f.yk + 41, "B₈ = " + sg(r.B[8], 2), "sm"); g.text(f.xc + 16, f.yk + 58, "B₉ = " + sg(r.B[9], 2), "sm");
      g.text(W / 2, H - 6, g.L(["reactions in kN and kN m", "reaction dalam kN dan kN m"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["Nine dofs, five held: the pin keeps D<sub>1</sub> = D<sub>2</sub> = 0 but leaves the rotation D<sub>3</sub> free, the clamp holds D<sub>7</sub>, D<sub>8</sub> and D<sub>9</sub>. The 4 × 4 system gives D<sub>3</sub> … D<sub>6</sub>, and the five struck rows give the reactions, which balance the loads in all three equations of statics." + (isWE(s) ? " These are the numbers of the notes: 0.49, 8.42, −10.49, 11.58 kN and −8.79 kN m." : ""),
              "Sembilan dof, lima ditahan: pin mengekalkan D<sub>1</sub> = D<sub>2</sub> = 0 tetapi membiarkan rotation D<sub>3</sub> bebas, clamp menahan D<sub>7</sub>, D<sub>8</sub> dan D<sub>9</sub>. Sistem 4 × 4 memberi D<sub>3</sub> … D<sub>6</sub>, dan lima baris yang dibuang memberi reaction, yang mengimbangi load dalam ketiga-tiga persamaan statik." + (isWE(s) ? " Inilah nombor dalam nota: 0.49, 8.42, −10.49, 11.58 kN dan −8.79 kN m." : "")];
    }
  });

  RZMini.add("fr-nvm", {
    title: ["The moment diagram, from the end forces", "Rajah moment, daripada end force"],
    lead: ["The same frame, solved here; then {b′} = [k′][T]{d} − {q′} for each member and M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + ½qx² along it. The diagram is drawn on the tension side. Change the loads and the column height.",
           "Frame yang sama, diselesaikan di sini; kemudian {b′} = [k′][T]{d} − {q′} bagi setiap member dan M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + ½qx² di sepanjangnya. Rajah dilukis pada sisi tension. Ubah load dan ketinggian tiang."],
    state: { H: 10, q: -5, h: 5 },
    controls: FCTRL,
    calc: function (s) { return frame(s.H, s.q, s.h); },
    out: function (s, r) {
      return [
        { sym: ["M at the knee", "M di knee"], v: sg(r.knee, 2), unit: "kN m", sub: ["b′<sub>6</sub> of the column = −b′<sub>3</sub> of the beam", "b′<sub>6</sub> tiang = −b′<sub>3</sub> beam"] },
        { sym: ["Largest sagging M", "M sagging terbesar"], v: r.Mmax == null ? "–" : sg(r.Mmax, 2), unit: r.Mmax == null ? "" : "kN m", sub: r.Mmax == null ? ["V does not change sign in the beam", "V tidak bertukar tanda dalam beam"] : ["at x = b′<sub>2</sub>/|q| = " + fx(r.xm, 3) + " m, where V = 0", "pada x = b′<sub>2</sub>/|q| = " + fx(r.xm, 3) + " m, di mana V = 0"] },
        { sym: ["M at the clamp", "M di clamp"], v: sg(r.clamp, 2), unit: "kN m", sub: "= B<sub>9</sub>" },
        { sym: ["Column: N · V", "Tiang: N · V"], v: sg(-r.els[0].b[0], 2) + " · " + sg(r.els[0].b[1], 2), unit: "kN", sub: ["N = −b′<sub>1</sub> (tension +), V = b′<sub>2</sub>", "N = −b′<sub>1</sub> (tension +), V = b′<sub>2</sub>"] }
      ];
    },
    height: function (W) { return 226; },
    draw: function (g, s, r, W, H) {
      var f = sketch(g, r, s, W, H, true);
      g.text(f.xk - 8, f.yk + 16, sg(r.knee, 2), "ac", "e"); g.text(f.xc + 14, f.yk + 18, sg(r.clamp, 2), "ac");
      if (r.Mmax != null) { g.circle(f.xk + f.sc * r.xm, f.yk + f.ms * r.Mmax, 3.5, "dotgold"); g.text(f.xk + f.sc * r.xm, f.yk + f.ms * r.Mmax + 16, sg(r.Mmax, 2), "num", "m"); }
      g.text(W / 2, H - 6, g.L(["M in kN m, drawn on the tension side", "M dalam kN m, dilukis pada sisi tension"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The column carries no load between its ends and is pinned at the base, so its moment grows in a straight line from 0 to the knee. At the rigid joint the two members share that moment: b′<sub>6</sub> of the column and b′<sub>3</sub> of the beam add to zero, because no couple is applied there. Along the beam M is a parabola from statics, exact with one element." + (isWE(s) ? " The notes: −2.47 at the knee, 4.62 at 1.684 m, −8.79 kN m at the clamp." : ""),
              "Tiang tidak membawa load di antara hujungnya dan mempunyai pin di tapak, jadi moment-nya bertambah secara garis lurus dari 0 ke knee. Di rigid joint, dua member berkongsi moment itu: b′<sub>6</sub> tiang dan b′<sub>3</sub> beam berjumlah sifar, kerana tiada couple dikenakan di situ. Di sepanjang beam, M ialah parabola daripada statik, tepat dengan satu element." + (isWE(s) ? " Nota: −2.47 di knee, 4.62 pada 1.684 m, −8.79 kN m di clamp." : "")];
    }
  });

  /* ------------------------------------------------------------------ §6: the fixed-base portal by slope-deflection */
  RZMini.add("fr-portal", {
    title: ["A fixed-base portal: how the beam shares the moment", "Portal bertapak fixed: bagaimana beam berkongsi moment"],
    lead: ["The portal of the notes: 4 m wide, columns with EI<sub>c</sub> = 26 660 kN m², a sideways load H at the top. The slope-deflection formulas of this section give the moments and the sway. Change the stiffness of the beam, the height and the load.",
           "Portal dalam nota: lebar 4 m, tiang dengan EI<sub>c</sub> = 26 660 kN m², load sisi H di puncak. Formula slope-deflection dalam bahagian ini memberi moment dan sway. Ubah stiffness beam, ketinggian dan load."],
    state: { rb: 2, h: 5, H: 10 },
    controls: [
      { k: "rb", type: "range", label: ["Beam stiffness I<sub>b</sub>/I<sub>c</sub>", "Stiffness beam I<sub>b</sub>/I<sub>c</sub>"], min: 0.1, max: 10, step: 0.1, d: 1 },
      { k: "h", type: "range", label: ["Height h", "Ketinggian h"], min: 3, max: 6, step: 0.5, unit: "m", d: 1 },
      { k: "H", type: "range", label: ["Sideways load H", "Load sisi H"], min: 5, max: 20, step: 1, unit: "kN" }
    ],
    calc: function (s) {
      var rho = s.rb * s.h / 4, m = s.H * s.h / 2;
      return { rho: rho, base: m * (1 + 3 * rho) / (1 + 6 * rho), top: m * 3 * rho / (1 + 6 * rho), sway: 1e3 * s.H * s.h * s.h * s.h * (2 + 3 * rho) / (12 * EI * (1 + 6 * rho)), m: m };
    },
    out: function (s, r) {
      return [
        { sym: "ρ", v: r.rho, d: 3, sub: "(I<sub>b</sub>/L<sub>b</sub>) ÷ (I<sub>c</sub>/h)" },
        { sym: ["|M| at each base", "|M| di setiap tapak"], v: r.base, d: 2, unit: "kN m", sub: "(Hh/2)(1 + 3ρ)/(1 + 6ρ)" },
        { sym: ["|M| at each column top", "|M| di puncak setiap tiang"], v: r.top, d: 2, unit: "kN m", sub: "(Hh/2) 3ρ/(1 + 6ρ)" },
        { sym: ["Sway Δ", "Sway Δ"], v: r.sway, d: 3, unit: "× 10<sup>−3</sup> m", sub: ["base + top = Hh/2 = " + fx(r.m, 1) + " kN m", "tapak + puncak = Hh/2 = " + fx(r.m, 1) + " kN m"] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var sc = Math.min(22, (H - 74) / s.h), xl = W / 2 - 2 * sc, xr = W / 2 + 2 * sc, yb = H - 34, yt = yb - sc * s.h, ms = 30 / (s.H * s.h / 2), i, x, y0 = yb - sc * s.h * r.base / (r.base + r.top);
      [xl, xr].forEach(function (x) {
        g.poly([[x, yb], [x - ms * r.base, yb], [x, y0], [x + ms * r.top, yt], [x, yt]], "mdiag"); g.line(x - 12, yb + 2, x + 12, yb + 2, "ink thick"); for (i = -1; i <= 1; i++) g.line(x + 8 * i, yb + 2, x + 8 * i - 5, yb + 9, "mut");
        g.line(x, yb, x, yt, "ink thick"); g.circle(x, y0, 3, "dotgold");
      });
      g.poly([[xl, yt], [xl, yt + ms * r.top], [xr, yt - ms * r.top], [xr, yt]], "mdiag"); g.line(xl, yt, xr, yt, "ink thick");
      arrow(g, xl - 44, yt, xl - 8, yt, "gold thick"); g.text(xl - 26, yt - 8, "H", "mu sm", "m");
      g.text(xl - ms * r.base - 5, yb - 4, fx(r.base, 2), "ac", "e"); g.text(xr + ms * r.top + 6, yt + 14, fx(r.top, 2), "num");
      g.text(W / 2, H - 6, g.L(["|M| in kN m · dots: where the column moment is zero", "|M| dalam kN m · titik: tempat moment tiang sifar"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["Each column carries half of H, so its base and top moments always add to Hh/2: the beam only decides how that sum is shared. A stiff beam (large ρ) holds the column tops against rotation and the two moments approach Hh/4 each, with the point of zero moment at mid-height; a flexible beam lets the tops turn and leaves almost all of it at the bases, like two cantilevers." + (s.rb === 2 && s.h === 5 && s.H === 10 ? " With ρ = 2.5 these are the 13.28 and 11.72 kN m and the 2.320 × 10<sup>−3</sup> m of the notes." : ""),
              "Setiap tiang membawa separuh daripada H, jadi moment tapak dan puncaknya sentiasa berjumlah Hh/2: beam hanya menentukan bagaimana jumlah itu dikongsi. Beam yang kaku (ρ besar) menahan puncak tiang daripada berputar dan dua moment itu menghampiri Hh/4 setiap satu, dengan titik moment sifar di tengah ketinggian; beam yang fleksibel membiarkan puncak berputar dan meninggalkan hampir kesemuanya di tapak, seperti dua cantilever." + (s.rb === 2 && s.h === 5 && s.H === 10 ? " Dengan ρ = 2.5, inilah 13.28 dan 11.72 kN m serta 2.320 × 10<sup>−3</sup> m dalam nota." : "")];
    }
  });
})();
