/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Plane Stress, Part 3 (Week 13), in §1 to §5 of the notes (§6 is about reporting and the
   project: no variable to move):
     ps3-stress     §1  a point of the text's cantilever on its 2 × 2 mesh -> its element, the three strains and the
                        three stresses there                                                                           (the three steps of §1)
     ps3-principal  §2  a state of stress -> σ_1, σ_2, the principal direction, von Mises, on Mohr's circle             (the formulas of §2)
     ps3-depth      §3  a section x and a mesh -> σ_xx through the depth from the elements against beam theory          (the table of §3)
     ps3-corner     §4  a mesh from 8 × 4 to 64 × 32 -> σ_xx at the centroid of the element in the fixed top corner
                        against beam theory there                                                                      (the table of §4)
     ps3-q8         §5  a uniform load on a side -> the nodal loads of one three-node side or of two two-node sides     (Eq. (3.51))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the
   text's cantilever, 4 m × 2 m, t = 0.01 m, E = 200 × 10⁶ N/m², ν = 0.33, Q_y = −5000 N/m, four-node elements.
   The meshes are assembled and solved in the browser (band storage, nodes numbered up each column); stresses are in
   kN/m² as in the notes. src/tools/functest_mini.cjs checks the numbers against the notes (315.2, −44.9, −310.9;
   494.4, −224.1, −30.0°, 636.8; 1645, 857 | 185, 519; 4134, 5372, 6400, 7467 against 4219, 5086, 5537, 5767;
   −1667, −6667, −1667 N) and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, CACHE = {};
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 8 * dx + 4 * dy, y1 - 8 * dy - 4 * dx], [x1, y1], [x1 - 8 * dx - 4 * dy, y1 - 8 * dy + 4 * dx]], cls || "acc");
  }
  function mesh(nx, ny) { var k = nx + "x" + ny; return CACHE[k] || (CACHE[k] = cant(nx, ny)); }
  function beamS(x, y) { return 10 * (4 - x) * (y - 1) / (0.01 * 8 / 12); }      /* σ_xx of beam theory, kN/m² */
  function bmat(x, y, a, b) {
    var dx = [-(b - y), b - y, y, -y], dy = [-(a - x), -x, x, a - x], B = [[], [], []], i;
    for (i = 0; i < 4; i++) { B[0][2 * i] = dx[i] / (a * b); B[0][2 * i + 1] = 0; B[1][2 * i] = 0; B[1][2 * i + 1] = dy[i] / (a * b); B[2][2 * i] = dy[i] / (a * b); B[2][2 * i + 1] = dx[i] / (a * b); }
    return B;
  }
  function emat(E, nu) { var f = E / (1 - nu * nu); return [[f, f * nu, 0], [f * nu, f, 0], [0, 0, f * (1 - nu) / 2]]; }
  function q4k(a, b, D, t) {
    var gp = [0.5 - 0.5 / Math.sqrt(3), 0.5 + 0.5 / Math.sqrt(3)], k = [], i, j, p, q, r, c;
    for (i = 0; i < 8; i++) k.push([0, 0, 0, 0, 0, 0, 0, 0]);
    gp.forEach(function (gx) { gp.forEach(function (gy) {
      var B = bmat(gx * a, gy * b, a, b), DB = [[], [], []];
      for (r = 0; r < 3; r++) for (c = 0; c < 8; c++) { DB[r][c] = 0; for (p = 0; p < 3; p++) DB[r][c] += D[r][p] * B[p][c]; }
      for (i = 0; i < 8; i++) for (j = 0; j < 8; j++) { q = 0; for (r = 0; r < 3; r++) q += B[r][i] * DB[r][j]; k[i][j] += q * t * a * b / 4; }
    }); });
    return k;
  }
  /* the text's cantilever on nx × ny Q4 elements; nodes numbered up each column so that the band is narrow; banded elimination */
  function cant(nx, ny) {
    var Lx = 4, Ly = 2, t = 0.01, Qy = -5000, D = emat(200e6, 0.33), a = Lx / nx, b = Ly / ny, col = ny + 1, nd = 2 * (nx + 1) * col, off = 2 * col, m = nd - off, hb = 2 * col + 4, ke = q4k(a, b, D, t), A = [], F = new Float64Array(m), U = new Float64Array(nd), i, j, p, q, ex, ey, f;
    for (i = 0; i < m; i++) A.push(new Float64Array(hb));
    function nid(ix, iy) { return ix * col + iy; }
    for (ex = 0; ex < nx; ex++) for (ey = 0; ey < ny; ey++) {
      var ns = [nid(ex, ey), nid(ex + 1, ey), nid(ex + 1, ey + 1), nid(ex, ey + 1)], d = [];
      ns.forEach(function (n) { d.push(2 * n - off, 2 * n + 1 - off); });
      for (p = 0; p < 8; p++) if (d[p] >= 0) for (q = 0; q < 8; q++) if (d[q] >= d[p]) A[d[p]][d[q] - d[p]] += ke[p][q];
      if (ex === nx - 1) { F[d[3]] += Qy * b / 2; F[d[5]] += Qy * b / 2; }
    }
    for (i = 0; i < m; i++) { var Ai = A[i], piv = Ai[0], lim = Math.min(hb, m - i); for (j = 1; j < lim; j++) { f = Ai[j] / piv; if (f) { var Aj = A[i + j]; for (p = j; p < lim; p++) Aj[p - j] -= f * Ai[p]; F[i + j] -= f * F[i]; } } }
    for (i = m - 1; i >= 0; i--) { f = F[i]; lim = Math.min(hb, m - i); for (j = 1; j < lim; j++) f -= A[i][j] * U[off + i + j]; U[off + i] = f / A[i][0]; }
    var r = { nx: nx, ny: ny, a: a, b: b, U: U, D: D };
    r.node = function (ix, iy) { var n = nid(ix, iy); return [U[2 * n], U[2 * n + 1]]; };
    /* strains and stresses (kN/m²) at local (xl, yl) of element (ex, ey) */
    r.at = function (ex, ey, xl, yl) {
      var B = bmat(xl, yl, a, b), ns = [nid(ex, ey), nid(ex + 1, ey), nid(ex + 1, ey + 1), nid(ex, ey + 1)], e = [0, 0, 0], s = [0, 0, 0], c, k;
      for (k = 0; k < 3; k++) for (c = 0; c < 4; c++) e[k] += B[k][2 * c] * U[2 * ns[c]] + B[k][2 * c + 1] * U[2 * ns[c] + 1];
      for (k = 0; k < 3; k++) for (c = 0; c < 3; c++) s[k] += D[k][c] * e[c] / 1000;
      return { e: e, s: s };
    };
    r.where = function (x, y) { var ex = Math.min(nx - 1, Math.max(0, Math.ceil(x / a - 1e-9) - 1)), ey = Math.min(ny - 1, Math.max(0, Math.ceil(y / b - 1e-9) - 1)); return { ex: ex, ey: ey, xl: x - ex * a, yl: y - ey * b, side: ex < nx - 1 && Math.abs(x - (ex + 1) * a) < 1e-9 }; };
    return r;
  }

  /* ------------------------------------------------------------------ §1: stress recovery at a point */
  RZMini.add("ps3-stress", {
    title: ["Stresses at a point, from the nodal displacements", "Stress pada satu titik, daripada nodal displacement"],
    lead: ["The text’s cantilever on its 2 × 2 mesh, solved here. Move the point: find its element, form [B] at its local coordinates, then {ε} = [B]{û} and {σ} = [E]{ε}.",
           "Cantilever dalam teks dengan mesh 2 × 2, diselesaikan di sini. Gerakkan titik: cari element-nya, bina [B] pada koordinat local-nya, kemudian {ε} = [B]{û} dan {σ} = [E]{ε}."],
    state: { x: 3.5, y: 1.3 },
    controls: [
      { k: "x", type: "range", label: ["x", "x"], min: 0, max: 4, step: 0.25, unit: "m", d: 2 },
      { k: "y", type: "range", label: ["y", "y"], min: 0, max: 2, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var r = mesh(2, 2), w = r.where(s.x, s.y), v = r.at(w.ex, w.ey, w.xl, w.yl);
      return { w: w, e: v.e, s: v.s, el: 2 * w.ey + w.ex + 1, other: w.side ? r.at(w.ex + 1, w.ey, 0, w.yl).s[0] : null };
    },
    out: function (s, r) {
      return [
        { sym: ["Element · local (x, y)", "Element · (x, y) local"], v: r.el + " · (" + fx(r.w.xl, 2) + ", " + fx(r.w.yl, 1) + ")", unit: "m", sub: ["2 m × 1 m elements", "element 2 m × 1 m"] },
        { sym: "ε<sub>xx</sub> · ε<sub>yy</sub> · ε<sub>xy</sub>", v: r.e.map(function (v) { return sg(1e3 * v, 3); }).join(" · "), unit: "× 10<sup>−3</sup>", sub: "[B]{û}" },
        { sym: "σ<sub>xx</sub>", v: sg(r.s[0], 1), unit: "kN/m²", sub: r.other == null ? "Ē ε<sub>xx</sub> + νĒ ε<sub>yy</sub>" : ["the element on the right gives " + sg(r.other, 1), "element di sebelah kanan memberi " + sg(r.other, 1)], tone: r.other == null ? "" : "bad" },
        { sym: "σ<sub>yy</sub> · σ<sub>xy</sub>", v: sg(r.s[1], 1) + " · " + sg(r.s[2], 1), unit: "kN/m²", sub: "νĒ ε<sub>xx</sub> + Ē ε<sub>yy</sub> · G ε<sub>xy</sub>" }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var sc = Math.min((W - 50) / 4, 62), x0 = (W - 4 * sc) / 2, y0 = 22, yb = y0 + 2 * sc, px = x0 + sc * s.x, py = yb - sc * s.y, e, n = 0, i, j;
      g.rect(x0, y0, 4 * sc, 2 * sc, "conc"); g.rect(x0 + 2 * sc * r.w.ex, yb - sc * (r.w.ey + 1), 2 * sc, sc, "mdiag");
      g.line(x0 + 2 * sc, y0, x0 + 2 * sc, yb, "mut"); g.line(x0, y0 + sc, x0 + 4 * sc, y0 + sc, "mut"); g.line(x0, y0 - 5, x0, yb + 5, "ink thick");
      for (e = 0; e < 4; e++) g.text(x0 + 2 * sc * (e % 2) + sc, yb - sc * Math.floor(e / 2) - sc / 2 + 4, "e" + (e + 1), "mu sm", "m");
      for (i = 0; i < 3; i++) arrow(g, x0 + 4 * sc + 12, y0 + sc * i * 0.9 + 6, x0 + 4 * sc + 12, y0 + sc * i * 0.9 + 26, "mut");
      g.circle(px, py, 5, "dotgold");
      g.text(W / 2, H - 6, "(" + fx(s.x, 2) + ", " + fx(s.y, 1) + ") m  ·  " + g.L(["shaded: its element", "berlorek: element-nya"]), "mu sm", "m");
    },
    note: function (s, r) {
      return [(s.x === 3.5 && Math.abs(s.y - 1.3) < 1e-9 ? "Activity 1: the point (3.5, 1.3) lies in element 4 at local (1.5, 0.3); σ = 315.2, −44.9, −310.9 kN/m², as in the notes. " : "") + (r.other != null ? "This point lies on the side shared by two elements, and they do not agree: the displacements are continuous across the side but their derivatives, the strains, are not. A stress read on an element side is the least reliable." : "The stresses change from point to point inside an element and jump from one element to the next; the centroid is where a four-node element is at its best."),
              (s.x === 3.5 && Math.abs(s.y - 1.3) < 1e-9 ? "Aktiviti 1: titik (3.5, 1.3) terletak dalam element 4 pada (1.5, 0.3) local; σ = 315.2, −44.9, −310.9 kN/m², seperti dalam nota. " : "") + (r.other != null ? "Titik ini terletak pada sisi yang dikongsi dua element, dan kedua-duanya tidak bersetuju: displacement selanjar merentasi sisi tetapi derivative-nya, iaitu strain, tidak. Stress yang dibaca pada sisi element ialah yang paling kurang boleh dipercayai." : "Stress berubah dari titik ke titik di dalam satu element dan melompat dari satu element ke element seterusnya; centroid ialah tempat four-node element paling baik.")];
    }
  });

  /* ------------------------------------------------------------------ §2: principal and von Mises stresses */
  RZMini.add("ps3-principal", {
    title: ["Principal and von Mises stresses", "Principal stress dan von Mises stress"],
    lead: ["A state of stress at a point. Change the three components and read the principal stresses, their direction and the von Mises stress; the circle is Mohr’s.",
           "Satu keadaan stress pada satu titik. Ubah tiga komponen itu dan baca principal stress, arahnya dan von Mises stress; bulatan itu ialah bulatan Mohr."],
    state: { sxx: 315.2, syy: -44.9, sxy: -310.9 },
    controls: [
      { k: "sxx", type: "range", label: ["σ<sub>xx</sub>", "σ<sub>xx</sub>"], min: -500, max: 500, step: 10, unit: "kN/m²", d: 1 },
      { k: "syy", type: "range", label: ["σ<sub>yy</sub>", "σ<sub>yy</sub>"], min: -500, max: 500, step: 10, unit: "kN/m²", d: 1 },
      { k: "sxy", type: "range", label: ["σ<sub>xy</sub>", "σ<sub>xy</sub>"], min: -500, max: 500, step: 10, unit: "kN/m²", d: 1 },
      { type: "jump", label: ["Named states", "Keadaan bernama"], opts: [[["The point of §1", "Titik dalam §1"], function (s) { s.sxx = 315.2; s.syy = -44.9; s.sxy = -310.9; }], [["Pure shear, 100", "Pure shear, 100"], function (s) { s.sxx = 0; s.syy = 0; s.sxy = 100; }], [["Tension in x, 200", "Tension arah x, 200"], function (s) { s.sxx = 200; s.syy = 0; s.sxy = 0; }]] }
    ],
    calc: function (s) {
      var c = (s.sxx + s.syy) / 2, R = Math.sqrt(Math.pow((s.sxx - s.syy) / 2, 2) + s.sxy * s.sxy), s1 = c + R, s2 = c - R;
      return { c: c, R: R, s1: s1, s2: s2, th: R < 1e-9 ? 0 : 0.5 * Math.atan2(2 * s.sxy, s.sxx - s.syy) * 180 / Math.PI, vm: Math.sqrt(s.sxx * s.sxx - s.sxx * s.syy + s.syy * s.syy + 3 * s.sxy * s.sxy) };
    },
    out: function (s, r) {
      return [
        { sym: "σ<sub>1</sub> · σ<sub>2</sub>", v: sg(r.s1, 1) + " · " + sg(r.s2, 1), unit: "kN/m²", sub: ["centre ± radius: " + sg(r.c, 1) + " ± " + fx(r.R, 1), "pusat ± jejari: " + sg(r.c, 1) + " ± " + fx(r.R, 1)] },
        { sym: "θ<sub>p</sub>", v: sg(r.th, 1), unit: "°", sub: ["direction of σ<sub>1</sub> from x", "arah σ<sub>1</sub> dari x"] },
        { sym: "σ<sub>vM</sub>", v: r.vm, d: 1, unit: "kN/m²", sub: "√(σ<sub>1</sub>² − σ<sub>1</sub>σ<sub>2</sub> + σ<sub>2</sub>²)" },
        { sym: "σ<sub>1</sub> + σ<sub>2</sub>", v: sg(r.s1 + r.s2, 1), unit: "kN/m²", tone: "good", sub: ["= σ<sub>xx</sub> + σ<sub>yy</sub>: the invariant", "= σ<sub>xx</sub> + σ<sub>yy</sub>: invariant"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2, cy = 92, m = Math.max(Math.abs(r.s1), Math.abs(r.s2), r.R, 50), sc = Math.min(64, (W / 2 - 34)) / m, X = function (v) { return cx + sc * v; }, Y = function (t) { return cy + sc * t; };
      g.line(18, cy, W - 18, cy, "mut"); g.line(cx, 16, cx, H - 30, "grid"); g.text(W - 18, cy - 6, "σ", "mu sm", "e"); g.text(cx + 6, 24, "τ", "mu sm");
      g.circle(X(r.c), cy, Math.max(1, sc * r.R), "ring");
      g.line(X(s.sxx), Y(s.sxy), X(s.syy), Y(-s.sxy), "acc"); g.circle(X(s.sxx), Y(s.sxy), 4, "dotgold"); g.circle(X(s.syy), Y(-s.sxy), 3.5, "ring");
      g.circle(X(r.s1), cy, 4.5, "dotgold"); g.circle(X(r.s2), cy, 4.5, "dotgold");
      g.text(X(r.s1) + 8, cy + 16, "σ₁", "ac"); g.text(X(r.s2) - 8, cy + 16, "σ₂", "ac", "e");
      g.text(W / 2, H - 6, g.L(["Mohr’s circle · diameter ends: the x and y faces", "Bulatan Mohr · hujung diameter: muka x dan y"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (r.R < 1e-9) return ["Equal direct stresses and no shear: the circle is a point, every direction is principal, and σ<sub>vM</sub> = |σ|.", "Direct stress yang sama dan tiada shear: bulatan menjadi satu titik, setiap arah ialah principal, dan σ<sub>vM</sub> = |σ|."];
      if (!s.sxx && !s.syy) return ["Pure shear: the circle is centred at the origin, so σ<sub>1</sub> = +" + fx(Math.abs(s.sxy), 0) + " and σ<sub>2</sub> = −" + fx(Math.abs(s.sxy), 0) + " kN/m² at 45°: a tension and an equal compression. Concrete in shear cracks across that tension. σ<sub>vM</sub> = √3 |σ<sub>xy</sub>|.",
                                     "Pure shear: bulatan berpusat pada origin, jadi σ<sub>1</sub> = +" + fx(Math.abs(s.sxy), 0) + " dan σ<sub>2</sub> = −" + fx(Math.abs(s.sxy), 0) + " kN/m² pada 45°: satu tension dan satu compression yang sama besar. Konkrit dalam shear retak merentasi tension itu. σ<sub>vM</sub> = √3 |σ<sub>xy</sub>|."];
      return ["Turning the axes moves the point round the circle; where it crosses the σ axis the shear is zero and the direct stresses are the largest and the smallest, σ<sub>1</sub> and σ<sub>2</sub>." + (s.sxx === 315.2 ? " For the point of §1: 494.4 and −224.1 kN/m² at −30.0°, and σ<sub>vM</sub> = 636.8 kN/m², as in the notes." : "") + " The sum of the two does not change with the axes: use it to check the square root.",
              "Memutar paksi menggerakkan titik mengelilingi bulatan; di tempat ia memotong paksi σ, shear ialah sifar dan direct stress ialah yang terbesar dan terkecil, σ<sub>1</sub> dan σ<sub>2</sub>." + (s.sxx === 315.2 ? " Bagi titik dalam §1: 494.4 dan −224.1 kN/m² pada −30.0°, dan σ<sub>vM</sub> = 636.8 kN/m², seperti dalam nota." : "") + " Hasil tambah kedua-duanya tidak berubah dengan paksi: gunakannya untuk menyemak punca kuasa dua."];
    }
  });

  /* ------------------------------------------------------------------ §3: σ_xx through the depth against beam theory */
  var MS = { "2x2": [2, 2], "4x2": [4, 2], "8x4": [8, 4], "16x8": [16, 8], "32x16": [32, 16], "64x32": [64, 32] };
  RZMini.add("ps3-depth", {
    title: ["σ<sub>xx</sub> through the depth: elements against beam theory", "σ<sub>xx</sub> merentasi kedalaman: element berbanding beam theory"],
    lead: ["The cantilever, solved here on the mesh you choose. Move the section x and the height y: the line is σ<sub>xx</sub> from the elements through the depth at that section, the dashed line is M(y − H/2)/I.",
           "Cantilever, diselesaikan di sini dengan mesh yang anda pilih. Gerakkan keratan x dan ketinggian y: garis ialah σ<sub>xx</sub> daripada element merentasi kedalaman pada keratan itu, garis putus-putus ialah M(y − H/2)/I."],
    state: { mesh: "2x2", x: 1, y: 1.5 },
    controls: [
      { k: "mesh", type: "seg", label: ["Mesh", "Mesh"], opts: [["2x2", "2 × 2"], ["4x2", "4 × 2"], ["8x4", "8 × 4"], ["16x8", "16 × 8"]] },
      { k: "x", type: "range", label: ["Section x", "Keratan x"], min: 0.25, max: 3.75, step: 0.25, unit: "m", d: 2 },
      { k: "y", type: "range", label: ["Height y", "Ketinggian y"], min: 0, max: 2, step: 0.1, unit: "m", d: 1 }
    ],
    calc: function (s) {
      var m = MS[s.mesh], r = mesh(m[0], m[1]), w = r.where(s.x, s.y), fe = r.at(w.ex, w.ey, w.xl, w.yl).s[0], bm = beamS(s.x, s.y), prof = [], i, y, q;
      for (i = 0; i <= 80; i++) { y = 2 * i / 80; q = r.where(s.x, Math.min(2, Math.max(0, y + (i === 80 ? 0 : 1e-6)))); prof.push([y, r.at(q.ex, q.ey, q.xl, q.yl).s[0]]); }
      return { fe: fe, bm: bm, prof: prof, top: beamS(s.x, 2), r: r };
    },
    out: function (s, r) {
      var d = Math.abs(r.bm) > 1e-6 ? 100 * (r.fe - r.bm) / r.bm : null;
      return [
        { sym: ["σ<sub>xx</sub>, elements", "σ<sub>xx</sub>, element"], v: sg(r.fe, 0), unit: "kN/m²", sub: ["at (" + fx(s.x, 2) + ", " + fx(s.y, 1) + ") m", "pada (" + fx(s.x, 2) + ", " + fx(s.y, 1) + ") m"] },
        { sym: ["σ<sub>xx</sub>, beam theory", "σ<sub>xx</sub>, beam theory"], v: sg(r.bm, 0), unit: "kN/m²", sub: "M(y − H/2)/I, M = P(L − x)" },
        { sym: ["Difference", "Perbezaan"], v: d == null ? "–" : sg(d, 0), unit: d == null ? "" : "%", tone: d != null && Math.abs(d) < 5 ? "good" : "", sub: d == null ? ["the neutral axis: beam theory gives zero", "neutral axis: beam theory memberi sifar"] : ["elements against beam theory", "element berbanding beam theory"] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2, yb = H - 34, yt = 20, m = Math.max(Math.abs(r.top), 400) * 1.25, sc = (W / 2 - 46) / m, Y = function (y) { return yb - (yb - yt) * y / 2; }, X = function (v) { return cx + sc * v; }, p = [], i, ny = r.r.ny;
      g.line(cx, yt - 4, cx, yb + 4, "ink"); g.line(X(-m), yb, X(m), yb, "mut"); g.line(X(-m), yt, X(m), yt, "mut");
      for (i = 1; i < ny; i++) g.line(X(-m), Y(2 * i / ny), X(m), Y(2 * i / ny), "grid");
      g.line(X(-r.top), yb, X(r.top), yt, "mut dash");
      r.prof.forEach(function (q) { p.push([X(Math.max(-m, Math.min(m, q[1]))), Y(q[0])]); }); g.poly(p, "acc");
      g.circle(X(Math.max(-m, Math.min(m, r.fe))), Y(s.y), 5, "dotgold"); g.circle(X(r.bm), Y(s.y), 3.5, "ring");
      g.text(X(-m) + 2, yt - 6, g.L(["compression", "compression"]), "mu sm"); g.text(X(m) - 2, yt - 6, g.L(["tension", "tension"]), "mu sm", "e");
      g.text(cx, H - 18, "σ_xx = 0", "mu sm", "m"); g.text(W / 2, H - 4, g.L(["bottom to top of the section at x = ", "dari bawah ke atas keratan pada x = "]) + fx(s.x, 2) + " m", "mu sm", "m");
    },
    note: function (s, r) {
      return ["Inside an element σ<sub>xx</sub> varies in a straight line with y and jumps at each element side; the coarser the mesh, the larger the jumps. " + (s.mesh === "2x2" ? "On the 2 × 2 mesh the centroid values are about 30% low (1645 against 2250 kN/m² at (1.0, 1.5)), and at x = 2 m two elements give 857 and 185 at the same point. " : "Refining brings the centroid values onto the dashed line away from the ends (97% of beam theory on 8 × 4, 99% on 16 × 8); at an element side the value can still be off. ") + "Near the loaded end (x above about 3 m) the two disagree for another reason: the model applies a uniform traction, not the shear that beam theory assumes, and refining does not remove that difference.",
              "Di dalam satu element, σ<sub>xx</sub> berubah secara garis lurus dengan y dan melompat pada setiap sisi element; lebih kasar mesh, lebih besar lompatannya. " + (s.mesh === "2x2" ? "Dengan mesh 2 × 2, nilai centroid kira-kira 30% lebih rendah (1645 berbanding 2250 kN/m² pada (1.0, 1.5)), dan pada x = 2 m dua element memberi 857 dan 185 pada titik yang sama. " : "Refinement membawa nilai centroid ke atas garis putus-putus di kawasan yang jauh dari hujung (97% daripada beam theory dengan 8 × 4, 99% dengan 16 × 8); pada sisi element nilainya masih boleh tersasar. ") + "Berhampiran hujung berbeban (x melebihi kira-kira 3 m), kedua-duanya tidak bersetuju atas sebab lain: model mengenakan traction seragam, bukan shear yang diandaikan oleh beam theory, dan refinement tidak menghapuskan perbezaan itu."];
    }
  });

  /* ------------------------------------------------------------------ §4: the fixed corner */
  RZMini.add("ps3-corner", {
    title: ["The fixed corner: a peak that never settles", "Bucu fixed: puncak yang tidak pernah stabil"],
    lead: ["σ<sub>xx</sub> at the centroid of the element in the top corner of the fixed edge, on four meshes solved here, against beam theory at the same point.",
           "σ<sub>xx</sub> pada centroid element di bucu atas tepi fixed, dengan empat mesh yang diselesaikan di sini, berbanding beam theory pada titik yang sama."],
    state: { mesh: "8x4" },
    controls: [{ k: "mesh", type: "seg", label: ["Mesh", "Mesh"], opts: [["8x4", "8 × 4"], ["16x8", "16 × 8"], ["32x16", "32 × 16"], ["64x32", "64 × 32"]] }],
    calc: function (s) {
      var all = ["8x4", "16x8", "32x16", "64x32"].map(function (k) { var m = MS[k], r = mesh(m[0], m[1]), xc = r.a / 2, yc = 2 - r.b / 2; return { k: k, fe: r.at(0, m[1] - 1, r.a / 2, r.b / 2).s[0], bm: beamS(xc, yc), xc: xc, yc: yc }; });
      return { all: all, cur: all.filter(function (q) { return q.k === s.mesh; })[0] };
    },
    out: function (s, r) {
      var c = r.cur;
      return [
        { sym: ["σ<sub>xx</sub>, elements", "σ<sub>xx</sub>, element"], v: c.fe, d: 0, unit: "kN/m²", sub: ["centroid at (" + fx(c.xc, 3) + ", " + fx(c.yc, 3) + ") m", "centroid pada (" + fx(c.xc, 3) + ", " + fx(c.yc, 3) + ") m"] },
        { sym: ["Beam theory there", "Beam theory di situ"], v: c.bm, d: 0, unit: "kN/m²", sub: ["tends to 6000 at the corner", "menghampiri 6000 di bucu"] },
        { sym: "FE / beam", v: c.fe / c.bm, d: 2, tone: c.fe / c.bm > 1.1 ? "bad" : "", sub: ["rises with every refinement", "meningkat dengan setiap refinement"] }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var x0 = 56, x1 = W - 30, yb = H - 36, yt = 18, i, q, x, Y = function (v) { return yb - (yb - yt) * v / 8000; }, fe = [], bm = [];
      g.line(x0, yb, x1, yb, "mut"); g.line(x0, yt, x0, yb, "mut"); g.line(x0, Y(6000), x1, Y(6000), "gold dash"); g.text(x1, Y(6000) - 5, "6000", "mu sm", "e");
      for (i = 0; i < 4; i++) { q = r.all[i]; x = x0 + (x1 - x0) * (i + 0.5) / 4; fe.push([x, Y(q.fe)]); bm.push([x, Y(q.bm)]); g.text(x, yb + 15, q.k.replace("x", " × "), q.k === s.mesh ? "ac" : "mu sm", "m"); }
      g.poly(bm, "mut dash"); g.poly(fe, "acc");
      for (i = 0; i < 4; i++) { g.circle(bm[i][0], bm[i][1], 3, "ring"); g.circle(fe[i][0], fe[i][1], r.all[i].k === s.mesh ? 5 : 3.5, r.all[i].k === s.mesh ? "dotgold" : "ring"); }
      g.text(x0 - 6, Y(4000) + 4, "4000", "mu sm", "e"); g.text(x0 - 6, Y(8000) + 8, "8000", "mu sm", "e");
      g.text(W / 2, H - 4, g.L(["line: elements · dashed: beam theory · kN/m²", "garis: element · putus-putus: beam theory · kN/m²"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["Each refinement puts the corner element closer to the corner and its stress goes up: 4134, 5372, 6400, 7467 kN/m². Beam theory rises too, but towards a limit, 6000; the element values pass it and keep climbing. The elastic solution at the corner of a fully fixed edge is infinite, so there is no value to converge to. Do not report this peak: read the stress a short distance away, or model the support as it really is.",
              "Setiap refinement meletakkan element bucu lebih dekat dengan bucu dan stress-nya meningkat: 4134, 5372, 6400, 7467 kN/m². Beam theory juga meningkat, tetapi ke arah satu had, 6000; nilai element melepasinya dan terus naik. Penyelesaian elastik di bucu tepi yang fixed sepenuhnya adalah tak terhingga, jadi tiada nilai untuk di-converge. Jangan laporkan puncak ini: baca stress pada jarak yang pendek darinya, atau modelkan support seperti keadaan sebenarnya."];
    }
  });

  /* ------------------------------------------------------------------ §5: the load on a three-node side */
  RZMini.add("ps3-q8", {
    title: ["A uniform load on a side: three nodes or two and two", "Load seragam pada satu sisi: tiga node atau dua dan dua"],
    lead: ["A side of length ℓ under a uniform load q (negative is downward), modelled as one side of an 8-node element or as the sides of two 4-node elements.",
           "Satu sisi sepanjang ℓ di bawah load seragam q (negatif bermaksud ke bawah), dimodelkan sebagai satu sisi 8-node element atau sebagai sisi dua 4-node element."],
    state: { kind: "q8", q: -5000, l: 2 },
    controls: [
      { k: "kind", type: "seg", label: ["The side belongs to", "Sisi itu milik"], opts: [["q8", ["one 8-node element", "satu 8-node element"]], ["q4", ["two 4-node elements", "dua 4-node element"]]] },
      { k: "q", type: "range", label: ["Load q", "Load q"], min: -10000, max: -500, step: 500, unit: "N/m" },
      { k: "l", type: "range", label: ["Side length ℓ", "Panjang sisi ℓ"], min: 0.5, max: 4, step: 0.5, unit: "m", d: 1 }
    ],
    calc: function (s) { var t = s.q * s.l, f = s.kind === "q8" ? [1 / 6, 2 / 3, 1 / 6] : [1 / 4, 1 / 2, 1 / 4]; return { r: f.map(function (v) { return v * t; }), tot: t, q8: s.kind === "q8" }; },
    out: function (s, r) {
      return [
        { sym: ["End · middle · end", "Hujung · tengah · hujung"], v: r.r.map(function (v) { return sg(v, 0); }).join(" · "), unit: "N", sub: r.q8 ? "qℓ/6 · 2qℓ/3 · qℓ/6" : "qℓ/4 · qℓ/2 · qℓ/4" },
        { sym: ["Sum", "Jumlah"], v: sg(r.r[0] + r.r[1] + r.r[2], 0), unit: "N", tone: "good", sub: ["= qℓ, the whole load", "= qℓ, keseluruhan load"] }
      ];
    },
    height: function (W) { return 170; },
    draw: function (g, s, r, W, H) {
      var x = W / 2 - 30, yb = 140, yt = 26, ym = (yb + yt) / 2, m = Math.max.apply(null, r.r.map(Math.abs)), ys = [yb, ym, yt], i, len;
      g.rect(x - 70, yt, 70, yb - yt, "conc"); if (!r.q8) g.line(x - 70, ym, x, ym, "mut"); g.line(x, yt, x, yb, "acc");
      g.rect(x, yt, 20, yb - yt, "mdiag");
      for (i = 0; i < 3; i++) { len = 12 + 44 * Math.abs(r.r[i]) / m; g.circle(x, ys[i], 4.5, r.q8 && i === 1 ? "dotgold" : "ring"); arrow(g, x + 34, ys[i] - len / 2, x + 34, ys[i] + len / 2, "acc"); g.text(x + 46, ys[i] + 4, sg(r.r[i], 0) + " N", "num"); }
      g.text(W / 2, H - 6, g.L(r.q8 ? ["gold: the mid-side node of the 8-node element", "emas: mid-side node bagi 8-node element"] : ["two elements share the middle node", "dua element berkongsi node tengah"]), "mu sm", "m");
    },
    note: function (s, r) {
      return r.q8
        ? ["The shape functions on a three-node side are parabolas: the mid-side one covers two thirds of the area and each corner one a sixth. So the mid-side node takes four times as much as a corner" + (s.q === -5000 && s.l === 2 ? ": −1667, −6667, −1667 N on the cantilever’s edge, (3.51)" : "") + ". Lumping the load equally by eye would be wrong, and the stresses near the edge would show it.",
           "Shape function pada sisi tiga node ialah parabola: yang di mid-side meliputi dua pertiga luas dan setiap yang di bucu satu perenam. Jadi mid-side node mengambil empat kali lebih banyak daripada node bucu" + (s.q === -5000 && s.l === 2 ? ": −1667, −6667, −1667 N pada tepi cantilever, (3.51)" : "") + ". Membahagi load sama rata secara anggaran adalah salah, dan stress berhampiran tepi akan menunjukkannya."]
        : ["Two four-node sides, each of length ℓ/2, give half of their own load to each of their nodes; the middle node collects from both" + (s.q === -5000 && s.l === 2 ? ": −2500, −5000, −2500 N, the loads of Part 2" : "") + ". Same total, different shares: the nodal loads follow the element’s shape functions, not the engineer’s intuition.",
           "Dua sisi four-node, setiap satu sepanjang ℓ/2, memberi separuh daripada load masing-masing kepada setiap node-nya; node tengah mengumpul daripada kedua-duanya" + (s.q === -5000 && s.l === 2 ? ": −2500, −5000, −2500 N, iaitu load dalam Part 2" : "") + ". Jumlah yang sama, bahagian yang berbeza: nodal load mengikut shape function element, bukan intuisi jurutera."];
    }
  });
})();
