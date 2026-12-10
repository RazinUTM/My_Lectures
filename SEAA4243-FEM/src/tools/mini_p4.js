/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Plane Stress, Part 2 (Week 12), in §2 to §6 of the notes (§1 is the derivation: no variable to
   move):
     ps2-B      §2  a point of the 2 m × 1 m element -> the 3 × 8 matrix [B] there, its row sums, the strains of
                    element 4 of the text's solution                                                                    (the [B] of §2)
     ps2-k      §3  a, b and ν -> the twelve values s_1 ... s_12 and the 8 × 8 [k]                                        (Eq. (3.42))
     ps2-load   §4  a load on an element side that varies in a straight line -> the two nodal loads and their sum         (Eq. (3.45) and r_i = ℓ(2p_i + p_j)/6)
     ps2-solve  §5  the text's cantilever on its 2 × 2 mesh with Q_y, E and ν changed -> the free-end displacements
                    and the two reaction checks                                                                          (Eqs (3.47) to (3.49))
     ps2-mesh   §6  the same cantilever on 2 × 2, 4 × 2, 8 × 4 or 16 × 8 elements -> the tip deflection against
                    Timoshenko beam theory                                                                               (the refinement table of §6)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the
   text's cantilever, 4 m × 2 m, t = 0.01 m, fixed on the left, Q_y on the right edge; in §2 and §3 E t = 2 × 10⁶ N/m
   and, in §2, the nodal displacements of element 4 from the solution table of §5. ps2-solve and ps2-mesh build [k]
   by 2 × 2 Gauss integration of [B]ᵀ[E][B], assemble and solve in the browser; ps2-k uses the closed forms of
   (3.42), so the two can be compared. src/tools/functest_mini.cjs checks the numbers against the notes ([B] at
   (1.5, 0.3); 0.875, 0.373, −0.123 … −1.434 × 10⁶; −2500 N; the solution table; 10 000 N and 40 000 N m;
   −0.1306, −0.1643, −0.1824, −0.1886 m against 0.1919 m) and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 8 * dx + 4 * dy, y1 - 8 * dy - 4 * dx], [x1, y1], [x1 - 8 * dx - 4 * dy, y1 - 8 * dy + 4 * dx]], cls || "acc");
  }
  /* ---- the Q4 rectangle by Gauss integration, and the cantilever on an nx × ny mesh (nodes left to right, bottom to top) ---- */
  function q4k(a, b, E, nu, t) {
    var f = E / (1 - nu * nu), D = [[f, f * nu, 0], [f * nu, f, 0], [0, 0, f * (1 - nu) / 2]], gp = [0.5 - 0.5 / Math.sqrt(3), 0.5 + 0.5 / Math.sqrt(3)], k = [], i, j, p, q, r, c;
    for (i = 0; i < 8; i++) { k.push([0, 0, 0, 0, 0, 0, 0, 0]); }
    gp.forEach(function (gx) { gp.forEach(function (gy) {
      var B = bmat(gx * a, gy * b, a, b), DB = [[], [], []];
      for (r = 0; r < 3; r++) for (c = 0; c < 8; c++) { DB[r][c] = 0; for (p = 0; p < 3; p++) DB[r][c] += D[r][p] * B[p][c]; }
      for (i = 0; i < 8; i++) for (j = 0; j < 8; j++) { q = 0; for (r = 0; r < 3; r++) q += B[r][i] * DB[r][j]; k[i][j] += q * t * a * b / 4; }
    }); });
    return k;
  }
  function bmat(x, y, a, b) {
    var dx = [-(b - y), b - y, y, -y], dy = [-(a - x), -x, x, a - x], B = [[], [], []], i;
    for (i = 0; i < 4; i++) { B[0][2 * i] = dx[i] / (a * b); B[0][2 * i + 1] = 0; B[1][2 * i] = 0; B[1][2 * i + 1] = dy[i] / (a * b); B[2][2 * i] = dy[i] / (a * b); B[2][2 * i + 1] = dx[i] / (a * b); }
    return B;
  }
  function cant(nx, ny, Qy, E, nu) {
    var Lx = 4, Ly = 2, t = 0.01, a = Lx / nx, b = Ly / ny, nn = (nx + 1) * (ny + 1), nd = 2 * nn, ke = q4k(a, b, E, nu, t), K = [], F = [], U = [], i, j, e, ex, ey, p, q, f;
    for (i = 0; i < nd; i++) { K.push(new Float64Array(nd)); F.push(0); U.push(0); }
    for (ey = 0; ey < ny; ey++) for (ex = 0; ex < nx; ex++) {
      var n1 = ey * (nx + 1) + ex, ns = [n1, n1 + 1, n1 + nx + 2, n1 + nx + 1], d = [];
      ns.forEach(function (n) { d.push(2 * n, 2 * n + 1); });
      for (p = 0; p < 8; p++) for (q = 0; q < 8; q++) K[d[p]][d[q]] += ke[p][q];
      if (ex === nx - 1) { F[2 * ns[1] + 1] += Qy * b / 2; F[2 * ns[2] + 1] += Qy * b / 2; }
    }
    var free = []; for (i = 0; i < nn; i++) if (i % (nx + 1) !== 0) free.push(2 * i, 2 * i + 1);
    var m = free.length, A = [], Bv = [];
    for (i = 0; i < m; i++) { var row = new Float64Array(m); for (j = 0; j < m; j++) row[j] = K[free[i]][free[j]]; A.push(row); Bv.push(F[free[i]]); }
    for (i = 0; i < m; i++) { var Ai = A[i], piv = Ai[i]; for (j = i + 1; j < m; j++) { f = A[j][i] / piv; if (f) { var Aj = A[j]; for (p = i; p < m; p++) Aj[p] -= f * Ai[p]; Bv[j] -= f * Bv[i]; } } }
    for (i = m - 1; i >= 0; i--) { f = Bv[i]; for (p = i + 1; p < m; p++) f -= A[i][p] * U[free[p]]; U[free[i]] = f / A[i][i]; }
    var Ry = 0, M = 0; for (i = 0; i < nn; i += nx + 1) { var rx = -F[2 * i], ry = -F[2 * i + 1]; for (j = 0; j < nd; j++) { rx += K[2 * i][j] * U[j]; ry += K[2 * i + 1][j] * U[j]; } Ry += ry; M -= (Math.floor(i / (nx + 1)) * b) * rx; }
    return { U: U, nx: nx, ny: ny, a: a, b: b, Ry: Ry, M: M, node: function (ix, iy) { var n = iy * (nx + 1) + ix; return [U[2 * n], U[2 * n + 1]]; } };
  }

  function matgrid(g, m, gx, gy, cw, ch, d, shade) {
    var nr = m.length, nc = m[0].length, i, j;
    if (shade) for (i = 0; i < nr; i++) for (j = 0; j < nc; j++) if (shade(i, j, m[i][j])) g.rect(gx + j * cw, gy + i * ch, cw, ch, "block");
    for (i = 0; i <= nr; i++) g.line(gx, gy + i * ch, gx + nc * cw, gy + i * ch, "mut"); for (j = 0; j <= nc; j++) g.line(gx + j * cw, gy, gx + j * cw, gy + nr * ch, "mut");
    for (i = 0; i < nr; i++) for (j = 0; j < nc; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(m[i][j], d), "sm", "m");
  }
  var DOF = ["u₁", "v₁", "u₂", "v₂", "u₃", "v₃", "u₄", "v₄"];

  /* ------------------------------------------------------------------ §2: [B] at a point */
  var U4 = [0, -0.043013, 0, -0.130421, 0.041967, -0.130578, 0.030966, -0.045520];   /* element 4: nodes 5, 6, 9, 8 of the solution table */
  RZMini.add("ps2-B", {
    title: ["[B] at a point: from eight dofs to three strains", "[B] pada satu titik: daripada lapan dof kepada tiga strain"],
    lead: ["The 2 m × 1 m element of the cantilever. Move the point: [B] changes with it, and multiplied by the eight nodal displacements of element 4 (from the solution table of §5) it gives the strains there.",
           "Element 2 m × 1 m bagi cantilever. Gerakkan titik: [B] berubah bersamanya, dan apabila didarab dengan lapan nodal displacement element 4 (daripada jadual penyelesaian §5) ia memberi strain di situ."],
    state: { x: 1.5, y: 0.3 },
    controls: [
      { k: "x", type: "range", label: ["x<sub>loc</sub>", "x<sub>loc</sub>"], min: 0, max: 2, step: 0.1, unit: "m", d: 1 },
      { k: "y", type: "range", label: ["y<sub>loc</sub>", "y<sub>loc</sub>"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 }
    ],
    calc: function (s) {
      var B = bmat(s.x, s.y, 2, 1), e = [0, 0, 0], sum = [0, 0, 0], r, c;
      for (r = 0; r < 3; r++) for (c = 0; c < 8; c++) { e[r] += B[r][c] * U4[c]; sum[r] += B[r][c]; }
      return { B: B, e: e, sum: sum };
    },
    out: function (s, r) {
      return [
        { sym: "ε<sub>xx</sub>", v: sg(1e3 * r.e[0], 3), unit: "× 10<sup>−3</sup>", sub: ["row 1 of [B] × {û}", "baris 1 [B] × {û}"] },
        { sym: "ε<sub>yy</sub>", v: sg(1e3 * r.e[1], 3), unit: "× 10<sup>−3</sup>", sub: ["row 2 of [B] × {û}", "baris 2 [B] × {û}"] },
        { sym: "ε<sub>xy</sub>", v: sg(1e3 * r.e[2], 3), unit: "× 10<sup>−3</sup>", sub: ["row 3 of [B] × {û}", "baris 3 [B] × {û}"] },
        { sym: ["Row sums of [B]", "Jumlah baris [B]"], v: r.sum.map(function (v) { return sg(v, 2); }).join(" · "), tone: "good", sub: ["a rigid shift gives no strain", "anjakan rigid tidak memberi strain"] }
      ];
    },
    height: function (W) { return 150; },
    draw: function (g, s, r, W, H) {
      var cw = (W - 16) / 8, ch = 30, gx = 8, gy = 30, i;
      matgrid(g, r.B, gx, gy, cw, ch, 2, function (i, j, v) { return Math.abs(v) > 1e-9; });
      for (i = 0; i < 8; i++) g.text(gx + (i + 0.5) * cw, gy - 8, DOF[i], "mu sm", "m");
      g.text(W / 2, H - 8, "[B] (m⁻¹)  ·  x = " + fx(s.x, 1) + " m, y = " + fx(s.y, 2) + " m", "mu sm", "m");
    },
    note: function (s, r) {
      return ["Row 1 holds ∂N<sub>i</sub>/∂x in the u columns, row 2 holds ∂N<sub>i</sub>/∂y in the v columns, and row 3 holds both, crossed: that is the strain–displacement relation written for eight dofs. Each row adds to zero, so moving all four nodes together strains nothing." + (s.x === 1.5 && Math.abs(s.y - 0.3) < 1e-9 ? " At (1.5, 0.3) these are the numbers of the notes: −0.35, 0.35, 0.15, −0.15 in row 1." : " Row 1 changes with y only and row 2 with x only: the strains are not constant in a bilinear element."),
              "Baris 1 memuatkan ∂N<sub>i</sub>/∂x dalam lajur u, baris 2 memuatkan ∂N<sub>i</sub>/∂y dalam lajur v, dan baris 3 memuatkan kedua-duanya secara bersilang: itulah hubungan strain–displacement yang ditulis bagi lapan dof. Setiap baris berjumlah sifar, jadi menggerakkan keempat-empat node bersama tidak menghasilkan strain." + (s.x === 1.5 && Math.abs(s.y - 0.3) < 1e-9 ? " Pada (1.5, 0.3), inilah nombor dalam nota: −0.35, 0.35, 0.15, −0.15 dalam baris 1." : " Baris 1 berubah dengan y sahaja dan baris 2 dengan x sahaja: strain tidak malar dalam element bilinear.")];
    }
  });

  /* ------------------------------------------------------------------ §3: the twelve values and the 8 × 8 matrix */
  var PAT = [[1, 2, 3, 4, 5, 6, 7, 8], [2, 9, 8, 10, 6, 11, 4, 12], [3, 8, 1, 6, 7, 4, 5, 2], [4, 10, 6, 9, 8, 12, 2, 11], [5, 6, 7, 8, 1, 2, 3, 4], [6, 11, 4, 12, 2, 9, 8, 10], [7, 4, 5, 2, 3, 8, 1, 6], [8, 12, 2, 11, 4, 10, 6, 9]];
  function twelve(a, b, nu, Et) {
    var f = Et / (1 - nu * nu), m = 1 - nu, ab = a * b;
    return [0, f * (m * a * a + 2 * b * b) / (6 * ab), f * (m + 2 * nu) / 8, f * (m * a * a - 4 * b * b) / (12 * ab), -f * (m - 2 * nu) / 8, -f * (m * a * a + 2 * b * b) / (12 * ab), -f * (m + 2 * nu) / 8,
            -f * (m * a * a - b * b) / (6 * ab), f * (m - 2 * nu) / 8, f * (2 * a * a + m * b * b) / (6 * ab), -f * (m * b * b - a * a) / (6 * ab), -f * (2 * a * a + m * b * b) / (12 * ab), f * (m * b * b - 4 * a * a) / (12 * ab)];
  }
  RZMini.add("ps2-k", {
    title: ["Twelve values, one 8 × 8 matrix", "Dua belas nilai, satu matrix 8 × 8"],
    lead: ["A rectangular element a × b with E t = 2 × 10<sup>6</sup> N/m, the cantilever’s. Change the sides and ν: the closed forms (3.42) give s<sub>1</sub> … s<sub>12</sub>, and the pattern fills [k].",
           "Element segi empat tepat a × b dengan E t = 2 × 10<sup>6</sup> N/m, seperti cantilever. Ubah sisi dan ν: closed form (3.42) memberi s<sub>1</sub> … s<sub>12</sub>, dan pola itu mengisi [k]."],
    state: { a: 2, b: 1, nu: 0.33 },
    controls: [
      { k: "a", type: "range", label: ["Side a (along x)", "Sisi a (arah x)"], min: 0.5, max: 3, step: 0.25, unit: "m", d: 2 },
      { k: "b", type: "range", label: ["Side b (along y)", "Sisi b (arah y)"], min: 0.5, max: 2, step: 0.25, unit: "m", d: 2 },
      { k: "nu", type: "range", label: ["Poisson’s ratio ν", "Poisson’s ratio ν"], min: 0, max: 0.45, step: 0.01, d: 2 },
      { type: "jump", label: ["Named cases", "Kes bernama"], opts: [[["The cantilever element", "Element cantilever"], function (s) { s.a = 2; s.b = 1; s.nu = 0.33; }], ["ν = 1/3", function (s) { s.nu = 1 / 3; }], [["A square, 1 m", "Segi empat sama, 1 m"], function (s) { s.a = 1; s.b = 1; }]] }
    ],
    calc: function (s) {
      var v = twelve(s.a, s.b, s.nu, 2), k = PAT.map(function (row) { return row.map(function (i) { return v[i]; }); });
      return { s: v, k: k, row: k[0].reduce(function (p, q) { return p + q; }, 0) };
    },
    out: function (s, r) {
      return [
        { sym: "s<sub>1</sub> · s<sub>9</sub>", v: sg(r.s[1], 3) + " · " + sg(r.s[9], 3), unit: "× 10<sup>6</sup> N/m", sub: ["the diagonal: u dofs and v dofs", "pepenjuru: dof u dan dof v"] },
        { sym: "s<sub>2</sub> · s<sub>3</sub>", v: sg(r.s[2], 3) + " · " + sg(r.s[3], 3), unit: "× 10<sup>6</sup> N/m", sub: ["u–v at one node · u–u along x", "u–v pada satu node · u–u dalam arah x"] },
        { sym: "s<sub>4</sub> · s<sub>8</sub>", v: sg(r.s[4], 3) + " · " + sg(r.s[8], 3), unit: "× 10<sup>6</sup> N/m", tone: Math.abs(r.s[4]) < 5e-4 ? "good" : "", sub: "∓ E t (1 − 3ν)/8(1 − ν²)" },
        { sym: ["Sum of row 1", "Jumlah baris 1"], v: sg(r.row, 3), tone: "good", sub: ["a rigid shift along x needs no force", "anjakan rigid dalam arah x tidak memerlukan force"] }
      ];
    },
    height: function (W) { return 214; },
    draw: function (g, s, r, W, H) {
      var cw = (W - 16) / 8, ch = 20, gx = 8, gy = 26, i;
      matgrid(g, r.k, gx, gy, cw, ch, 2, function (i, j) { return i === j; });
      for (i = 0; i < 8; i++) g.text(gx + (i + 0.5) * cw, gy - 7, DOF[i], "mu sm", "m");
      g.text(W / 2, H - 8, "[k] × 10⁶ N/m  ·  " + fx(s.a, 2) + " × " + fx(s.b, 2) + " m, ν = " + fx(s.nu, 2), "mu sm", "m");
    },
    note: function (s, r) {
      if (Math.abs(s.nu - 1 / 3) < 1e-9) return ["With ν = 1/3 the bracket (1 − ν) − 2ν is zero, so s<sub>4</sub> = s<sub>8</sub> = 0 for any rectangle: sixteen entries of [k] vanish. It is a property of the material constant, not of the shape.",
                                                 "Dengan ν = 1/3, kurungan (1 − ν) − 2ν ialah sifar, jadi s<sub>4</sub> = s<sub>8</sub> = 0 bagi sebarang segi empat tepat: enam belas entri [k] lenyap. Ia ialah sifat pemalar bahan, bukan sifat bentuk."];
      return ["Twelve numbers fill all sixty-four entries, because the four nodes of a rectangle are alike. s<sub>2</sub>, s<sub>4</sub>, s<sub>6</sub> and s<sub>8</sub> do not contain a or b: the u–v coupling does not depend on the shape." + (s.a === 2 && s.b === 1 && s.nu === 0.33 ? " These are the cantilever’s values of (3.44): 0.875, 0.373, −0.123, −0.003 … and 1.622 on the v diagonal." : s.a === s.b ? " For a square s<sub>1</sub> = s<sub>9</sub>: x and y are equally stiff." : " The longer side is the softer direction: compare s<sub>1</sub> with s<sub>9</sub>."),
              "Dua belas nombor mengisi kesemua enam puluh empat entri, kerana empat node bagi segi empat tepat adalah serupa. s<sub>2</sub>, s<sub>4</sub>, s<sub>6</sub> dan s<sub>8</sub> tidak mengandungi a atau b: gandingan u–v tidak bergantung pada bentuk." + (s.a === 2 && s.b === 1 && s.nu === 0.33 ? " Inilah nilai cantilever dalam (3.44): 0.875, 0.373, −0.123, −0.003 … dan 1.622 pada pepenjuru v." : s.a === s.b ? " Bagi segi empat sama, s<sub>1</sub> = s<sub>9</sub>: x dan y sama kaku." : " Sisi yang lebih panjang ialah arah yang lebih lembut: bandingkan s<sub>1</sub> dengan s<sub>9</sub>.")];
    }
  });

  /* ------------------------------------------------------------------ §4: a load on a side */
  RZMini.add("ps2-load", {
    title: ["A load on a side, shared by its two nodes", "Load pada satu sisi, dikongsi oleh dua node-nya"],
    lead: ["The right side of an element, of length ℓ, from node 2 (bottom) to node 3 (top), carries a load along y that varies in a straight line from p<sub>2</sub> to p<sub>3</sub> (negative is downward).",
           "Sisi kanan satu element, sepanjang ℓ, dari node 2 (bawah) ke node 3 (atas), menanggung load dalam arah y yang berubah secara garis lurus dari p<sub>2</sub> ke p<sub>3</sub> (negatif bermaksud ke bawah)."],
    state: { p2: -5000, p3: -5000, l: 1 },
    controls: [
      { k: "p2", type: "range", label: ["Load at node 2, p<sub>2</sub>", "Load pada node 2, p<sub>2</sub>"], min: -10000, max: 0, step: 500, unit: "N/m" },
      { k: "p3", type: "range", label: ["Load at node 3, p<sub>3</sub>", "Load pada node 3, p<sub>3</sub>"], min: -10000, max: 0, step: 500, unit: "N/m" },
      { k: "l", type: "range", label: ["Side length ℓ", "Panjang sisi ℓ"], min: 0.25, max: 2, step: 0.25, unit: "m", d: 2 }
    ],
    calc: function (s) { return { r2: s.l * (2 * s.p2 + s.p3) / 6, r3: s.l * (s.p2 + 2 * s.p3) / 6, tot: s.l * (s.p2 + s.p3) / 2 }; },
    out: function (s, r) {
      return [
        { sym: ["Node 2", "Node 2"], v: sg(r.r2, 1), unit: "N", sub: "ℓ(2p<sub>2</sub> + p<sub>3</sub>)/6" },
        { sym: ["Node 3", "Node 3"], v: sg(r.r3, 1), unit: "N", sub: "ℓ(p<sub>2</sub> + 2p<sub>3</sub>)/6" },
        { sym: ["Sum", "Jumlah"], v: sg(r.r2 + r.r3, 1), unit: "N", tone: "good", sub: ["= the total load, ℓ(p<sub>2</sub> + p<sub>3</sub>)/2", "= jumlah load, ℓ(p<sub>2</sub> + p<sub>3</sub>)/2"] }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var x0 = W / 2 - 70, x1 = W / 2 + 10, yb = 140, yt = 30, sc = 58 / 10000, w2 = -s.p2 * sc, w3 = -s.p3 * sc, m = Math.max(Math.abs(r.r2), Math.abs(r.r3), 1e-9), i, y, w;
      g.rect(x0, yt, x1 - x0, yb - yt, "conc"); g.line(x1, yt, x1, yb, "acc");
      g.poly([[x1, yb], [x1 + w2, yb], [x1 + w3, yt], [x1, yt]], "mdiag");
      for (i = 0; i <= 3; i++) { y = yb - (yb - yt) * (i + 0.5) / 4; w = w2 + (w3 - w2) * (i + 0.5) / 4; if (w > 8) arrow(g, x1 + w * 0.5, y - 9, x1 + w * 0.5, y + 9, "mut"); }
      g.circle(x1, yb, 4.5, "ring"); g.circle(x1, yt, 4.5, "ring"); g.text(x1 - 8, yb + 4, "2", "mu sm", "e"); g.text(x1 - 8, yt + 4, "3", "mu sm", "e");
      g.text(x1 + Math.max(w2, w3) + 12, yb + 4, sg(r.r2, 1) + " N", "ac"); g.text(x1 + Math.max(w2, w3) + 12, yt + 4, sg(r.r3, 1) + " N", "ac");
      g.text(W / 2, H - 6, g.L(["shaded: the load on the side · numbers: the nodal loads", "berlorek: load pada sisi · nombor: nodal load"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!s.p2 && !s.p3) return ["No load on this side: nothing goes to its nodes. A free side needs no action.", "Tiada load pada sisi ini: tiada apa yang pergi ke node-nya. Sisi bebas tidak memerlukan sebarang tindakan."];
      return s.p2 === s.p3
        ? ["A uniform load is shared equally: each node takes half of pℓ." + (s.p2 === -5000 && s.l === 1 ? " With Q<sub>y</sub> = −5000 N/m and b = 1 m this is the −2500 N of (3.45); the middle node of the cantilever’s edge collects −5000 N from its two elements." : ""),
           "Load seragam dikongsi sama rata: setiap node mengambil separuh daripada pℓ." + (s.p2 === -5000 && s.l === 1 ? " Dengan Q<sub>y</sub> = −5000 N/m dan b = 1 m, inilah −2500 N dalam (3.45); node tengah pada tepi cantilever mengumpul −5000 N daripada dua element-nya." : "")]
        : ["The node at the heavier end takes more: its own intensity counts twice in ℓ(2p<sub>i</sub> + p<sub>j</sub>)/6. The two nodal loads still add up to the whole load on the side, and they have its moment too, because the weights are the shape functions on that side.",
           "Node pada hujung yang lebih berat mengambil lebih banyak: keamatannya sendiri dikira dua kali dalam ℓ(2p<sub>i</sub> + p<sub>j</sub>)/6. Dua nodal load itu tetap berjumlah sama dengan keseluruhan load pada sisi, dan mempunyai moment yang sama juga, kerana weight-nya ialah shape function pada sisi itu."];
    }
  });

  /* ------------------------------------------------------------------ §5 and §6: the cantilever, solved */
  function deformed(g, r, W, H, y0, hh, labels) {
    var sc = Math.min((W - 60) / 4.6, hh / 2.6), x0 = (W - 4 * sc) / 2 - 4, yb = y0 + 2 * sc, f = r.f, i, j, p, n,
        P = function (ix, iy) { var d = r.node(ix, iy); return [x0 + sc * (ix * r.a + f * d[0]), yb - sc * (iy * r.b + f * d[1])]; };
    g.rect(x0, y0, 4 * sc, 2 * sc, "conc"); g.line(x0, y0 - 6, x0, yb + 6, "ink thick");
    for (j = 0; j <= r.ny; j++) { p = []; for (i = 0; i <= r.nx; i++) p.push(P(i, j)); g.poly(p, j === 0 || j === r.ny ? "acc" : "goodl thin"); }
    for (i = 1; i <= r.nx; i++) { p = []; for (j = 0; j <= r.ny; j++) p.push(P(i, j)); g.poly(p, i === r.nx ? "acc" : "goodl thin"); }
    if (labels) for (j = 0; j <= 2; j++) for (i = 0; i <= 2; i++) { n = 3 * j + i + 1; p = P(i, j); g.circle(p[0], p[1], 3.5, "ring"); g.text(p[0] + (i === 2 ? 8 : -7), p[1] + (j === 0 ? 15 : -6), String(n), "mu sm", i === 2 ? "s" : "e"); }
    return { x0: x0, yb: yb, sc: sc };
  }
  RZMini.add("ps2-solve", {
    title: ["The text’s cantilever, solved again with your numbers", "Cantilever dalam teks, diselesaikan semula dengan nombor anda"],
    lead: ["The 4 m × 2 m plate, t = 0.01 m, on its 2 × 2 mesh, assembled and solved here: 18 dofs, 6 held on the left edge, 12 unknown. Change the edge load, E and ν.",
           "Plat 4 m × 2 m, t = 0.01 m, dengan mesh 2 × 2, di-assemble dan diselesaikan di sini: 18 dof, 6 ditahan pada tepi kiri, 12 unknown. Ubah edge load, E dan ν."],
    state: { Q: -5000, E: 200, nu: 0.33 },
    controls: [
      { k: "Q", type: "range", label: ["Edge load Q<sub>y</sub>", "Edge load Q<sub>y</sub>"], min: -10000, max: 0, step: 500, unit: "N/m" },
      { k: "E", type: "range", label: ["Young’s modulus E", "Young’s modulus E"], min: 50, max: 250, step: 10, unit: "× 10⁶ N/m²" },
      { k: "nu", type: "range", label: ["Poisson’s ratio ν", "Poisson’s ratio ν"], min: 0, max: 0.45, step: 0.01, d: 2 }
    ],
    calc: function (s) { var r = cant(2, 2, s.Q, s.E * 1e6, s.nu); r.f = Math.min(40, 0.313 / Math.max(1e-9, Math.abs(r.node(2, 0)[1]))); return r; },   /* drawn so that the tip always moves by the same amount on the screen */
    out: function (s, r) {
      return [
        { sym: ["v at nodes 3 · 6 · 9", "v pada node 3 · 6 · 9"], v: [r.node(2, 0)[1], r.node(2, 1)[1], r.node(2, 2)[1]].map(function (v) { return sg(v, 4); }).join(" · "), unit: "m", sub: ["the free end: almost the same across the depth", "hujung bebas: hampir sama merentasi kedalaman"] },
        { sym: ["u at nodes 3 · 6 · 9", "u pada node 3 · 6 · 9"], v: [r.node(2, 0)[0], r.node(2, 1)[0], r.node(2, 2)[0]].map(function (v) { return sg(v, 4); }).join(" · "), unit: "m", sub: ["bottom shortens, top lengthens, mid-height stays", "bawah memendek, atas memanjang, tengah kekal"] },
        { sym: "ΣR<sub>y</sub>", v: sg(r.Ry, 0), unit: "N", tone: "good", sub: ["= −Q<sub>y</sub> × 2 m: the load", "= −Q<sub>y</sub> × 2 m: load itu"] },
        { sym: ["ΣM about the fixed edge", "ΣM terhadap tepi fixed"], v: sg(r.M, 0), unit: "N m", tone: "good", sub: ["= the load × 4 m", "= load × 4 m"] }
      ];
    },
    height: function (W) { return 200; },
    draw: function (g, s, r, W, H) { deformed(g, r, W, H, 22, 150, true); g.text(W / 2, H - 6, g.L(["grey: before · lines: deformed, enlarged to fit", "kelabu: sebelum · garis: terubah, dibesarkan supaya muat"]), "mu sm", "m"); },
    note: function (s, r) {
      if (!s.Q) return ["No load: no displacement and no reaction. Give the edge a load.", "Tiada load: tiada displacement dan tiada reaction. Berikan load kepada tepi itu."];
      return ["The displacements go with Q<sub>y</sub>/E: double the load or halve E and they double. The two reaction checks hold whatever the material and the mesh, because they are equilibrium." + (s.Q === -5000 && s.E === 200 && s.nu === 0.33 ? " These are the numbers of the solution table: −0.1306, −0.1304, −0.1306 m and ∓0.0420 m." : "") + " u = 0 at mid-height is the neutral axis of a beam, found here without assuming a beam.",
              "Displacement berkadaran dengan Q<sub>y</sub>/E: gandakan load atau separuhkan E dan ia menjadi dua kali ganda. Dua semakan reaction dipenuhi walau apa pun bahan dan mesh, kerana ia ialah equilibrium." + (s.Q === -5000 && s.E === 200 && s.nu === 0.33 ? " Inilah nombor dalam jadual penyelesaian: −0.1306, −0.1304, −0.1306 m dan ∓0.0420 m." : "") + " u = 0 di tengah ketinggian ialah neutral axis bagi beam, yang ditemui di sini tanpa mengandaikan beam."];
    }
  });

  var MESH = { "2x2": [2, 2], "4x2": [4, 2], "8x4": [8, 4], "16x8": [16, 8] }, BEAM = 1e4 * 64 / (3 * 200e6 * (0.01 * 8 / 12)) + 1e4 * 4 / (5 / 6 * (200e6 / (2 * 1.33)) * 0.02), CACHE = {};
  RZMini.add("ps2-mesh", {
    title: ["Refine until the answer stops moving", "Refine sehingga jawapan berhenti berubah"],
    lead: ["The same cantilever with the text’s data (Q<sub>y</sub> = −5000 N/m, E = 200 × 10<sup>6</sup> N/m², ν = 0.33), solved here on four meshes. Timoshenko beam theory gives 0.1919 m.",
           "Cantilever yang sama dengan data teks (Q<sub>y</sub> = −5000 N/m, E = 200 × 10<sup>6</sup> N/m², ν = 0.33), diselesaikan di sini dengan empat mesh. Timoshenko beam theory memberi 0.1919 m."],
    state: { mesh: "2x2" },
    controls: [{ k: "mesh", type: "seg", label: ["Mesh (elements along x × along y)", "Mesh (element arah x × arah y)"], opts: [["2x2", "2 × 2"], ["4x2", "4 × 2"], ["8x4", "8 × 4"], ["16x8", "16 × 8"]] }],
    calc: function (s) {
      var m = MESH[s.mesh], r = CACHE[s.mesh] || (CACHE[s.mesh] = cant(m[0], m[1], -5000, 200e6, 0.33)); r.f = 2.4;
      r.tip = r.node(r.nx, 0)[1]; r.err = 100 * (Math.abs(r.tip) - BEAM) / BEAM; r.dofs = 2 * (r.nx + 1) * (r.ny + 1); return r;
    },
    out: function (s, r) {
      return [
        { sym: ["Tip v", "v di hujung"], v: sg(r.tip, 4), unit: "m", sub: [r.dofs + " dofs", r.dofs + " dof"] },
        { sym: ["Beam theory", "Beam theory"], v: sg(-BEAM, 4), unit: "m", sub: "PL³/3EI + PL/κGA" },
        { sym: ["Difference", "Perbezaan"], v: sg(r.err, Math.abs(r.err) < 10 ? 1 : 0), unit: "%", tone: Math.abs(r.err) < 2 ? "good" : "", sub: ["the mesh is too stiff", "mesh terlalu kaku"] }
      ];
    },
    height: function (W) { return 214; },
    draw: function (g, s, r, W, H) {
      var d = deformed(g, r, W, H, 22, 150, false), xt = d.x0 + 4 * d.sc, yt = d.yb + d.sc * 2.4 * BEAM;
      g.line(xt - 16, yt, xt + 16, yt, "gold thick"); g.text(xt, yt + 15, "0.1919 m", "mu sm", "m");
      g.text(W / 2, H - 6, g.L(["lines: deformed mesh · gold: the tip by beam theory", "garis: mesh terubah · emas: hujung ikut beam theory"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["A bilinear element keeps its edges straight, so it cannot curve; in bending it picks up a shear strain it should not have and resists with it. That is shear locking, and it makes the coarse mesh " + fx(Math.abs(r.err), Math.abs(r.err) < 10 ? 1 : 0) + "% too stiff here. More elements along the length let the straight pieces follow the curve: −32%, −14%, −5.0%, −1.7% for the four meshes of the table. The answer of one mesh alone proves nothing.",
              "Element bilinear mengekalkan tepinya lurus, jadi ia tidak dapat melengkung; dalam bending ia mendapat shear strain yang tidak sepatutnya ada dan menentang dengannya. Itulah shear locking, dan ia menjadikan mesh kasar " + fx(Math.abs(r.err), Math.abs(r.err) < 10 ? 1 : 0) + "% terlalu kaku di sini. Lebih banyak element di sepanjang rentang membolehkan kepingan lurus mengikut lengkung: −32%, −14%, −5.0%, −1.7% bagi empat mesh dalam jadual. Jawapan daripada satu mesh sahaja tidak membuktikan apa-apa."];
    }
  });
})();
