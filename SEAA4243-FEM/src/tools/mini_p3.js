/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of Plane Stress, Part 1 (Week 11), in §3 to §6 of the notes (§1 says why plane stress and §2
   derives the equilibrium equations: no variable to move):
     ps1-E       §3  E, ν and plane stress or plane strain -> the entries of [E]                                         (Eqs (3.11), (3.12))
     ps1-strain  §4  a linear displacement field u = a x + b y, v = c x + d y -> the three strains and the rotation        (Eq. (3.13))
     ps1-trac    §5  a stress state and an edge of a rectangle -> the traction (b_x, b_y) on that edge                     (Eqs (3.18a), (3.19a))
     ps1-N       §6  a point of element 4 of the text's solved cantilever -> N_1 ... N_4, u and v there                    (Eqs (3.24), (3.25))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: in §6
   the element is 2 m × 1 m with the nodal displacements that Activity 5 takes from the text's solution (3.49).
   src/tools/functest_mini.cjs checks the numbers against the notes (224.44, 74.07, 75.19 × 10⁶; ε_xy = 0.002 for
   u = 0.002y; u = 0.0118 m and v = −0.1087 m at (1.5, 0.3)) and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 8 * dx + 4 * dy, y1 - 8 * dy - 4 * dx], [x1, y1], [x1 - 8 * dx - 4 * dy, y1 - 8 * dy + 4 * dx]], cls || "acc");
  }

  /* ------------------------------------------------------------------ §3: the material matrix */
  RZMini.add("ps1-E", {
    title: ["The material matrix [E]", "Material matrix [E]"],
    lead: ["Hooke’s law in two dimensions needs two numbers, E and ν. Change them, and switch between plane stress and plane strain.",
           "Hooke’s law dalam dua dimensi memerlukan dua nombor, E dan ν. Ubah nilainya, dan tukar antara plane stress dan plane strain."],
    state: { E: 200, nu: 0.33, kind: "stress" },
    controls: [
      { k: "kind", type: "seg", label: ["Idealisation", "Idealisation"], opts: [["stress", "plane stress"], ["strain", "plane strain"]] },
      { k: "E", type: "range", label: ["Young’s modulus E", "Young’s modulus E"], min: 20, max: 220, step: 10, unit: "× 10⁶ N/m²" },
      { k: "nu", type: "range", label: ["Poisson’s ratio ν", "Poisson’s ratio ν"], min: 0, max: 0.45, step: 0.01, d: 2 }
    ],
    calc: function (s) {
      var ps = s.kind === "stress", f = ps ? s.E / (1 - s.nu * s.nu) : s.E / ((1 + s.nu) * (1 - 2 * s.nu)), d = ps ? f : f * (1 - s.nu), o = f * s.nu, g = ps ? f * (1 - s.nu) / 2 : f * (1 - 2 * s.nu) / 2;
      return { ps: ps, d: d, o: o, g: g, m: [[d, o, 0], [o, d, 0], [0, 0, g]] };
    },
    out: function (s, r) {
      return [
        { sym: "E<sub>11</sub> = E<sub>22</sub>", v: r.d, d: 2, unit: "× 10<sup>6</sup> N/m²", sub: r.ps ? "E/(1 − ν²)" : "E(1 − ν)/((1 + ν)(1 − 2ν))" },
        { sym: "E<sub>12</sub> = E<sub>21</sub>", v: r.o, d: 2, unit: "× 10<sup>6</sup> N/m²", sub: r.ps ? "νE/(1 − ν²)" : "νE/((1 + ν)(1 − 2ν))" },
        { sym: "E<sub>33</sub>", v: r.g, d: 2, unit: "× 10<sup>6</sup> N/m²", tone: "good", sub: ["= G = E/2(1 + ν), in both", "= G = E/2(1 + ν), dalam kedua-duanya"] }
      ];
    },
    height: function (W) { return 162; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(84, (W - 40) / 3), ch = 36, gx = (W - 3 * cw) / 2, gy = 30, i, j, lab = ["εxx", "εyy", "εxy"];
      for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) if (Math.abs(r.m[i][j]) > 1e-9) g.rect(gx + j * cw, gy + i * ch, cw, ch, i === 2 ? "mdiag" : "block");
      for (i = 0; i <= 3; i++) { g.line(gx, gy + i * ch, gx + 3 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 3 * ch, "mut"); }
      for (i = 0; i < 3; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, lab[i], "mu sm", "m"); for (j = 0; j < 3; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, fx(r.m[i][j], 2), "sm", "m"); }
      g.text(W / 2, H - 6, "[E] × 10⁶ N/m²", "mu sm", "m");
    },
    note: function (s, r) {
      if (s.nu === 0) return ["With ν = 0 the two directions do not act on each other: [E] is diagonal, E, E and G = E/2, and plane stress and plane strain are the same.", "Dengan ν = 0, dua arah itu tidak saling mempengaruhi: [E] adalah pepenjuru, E, E dan G = E/2, dan plane stress serta plane strain adalah sama."];
      return r.ps
        ? ["A strain along x also raises σ<sub>yy</sub>, through E<sub>12</sub>: that is Poisson’s effect in the plane. The shear entry is the shear modulus G and has no ν-coupling to the other two rows." + (s.E === 200 && s.nu === 0.33 ? " These are the cantilever’s 224.44, 74.07 and 75.19 × 10<sup>6</sup> N/m² of Activity 3." : ""),
           "Strain dalam arah x juga menaikkan σ<sub>yy</sub>, melalui E<sub>12</sub>: itulah kesan Poisson dalam satah. Entri shear ialah shear modulus G dan tidak berganding melalui ν dengan dua baris yang lain." + (s.E === 200 && s.nu === 0.33 ? " Inilah 224.44, 74.07 dan 75.19 × 10<sup>6</sup> N/m² bagi cantilever dalam Aktiviti 3." : "")]
        : ["Plane strain holds the thickness direction (ε<sub>zz</sub> = 0), so the material is stiffer in the plane: E<sub>11</sub> and E<sub>12</sub> are larger than in plane stress, and they grow without limit as ν approaches 0.5. Only the shear entry G is the same. Nothing else of the method changes: the same elements, with another [E].",
           "Plane strain menahan arah ketebalan (ε<sub>zz</sub> = 0), jadi bahan lebih kaku dalam satah: E<sub>11</sub> dan E<sub>12</sub> lebih besar berbanding plane stress, dan ia bertambah tanpa had apabila ν menghampiri 0.5. Hanya entri shear G yang sama. Tiada apa lagi dalam kaedah ini yang berubah: element yang sama, dengan [E] yang lain."];
    }
  });

  /* ------------------------------------------------------------------ §4: strains of a linear displacement field */
  RZMini.add("ps1-strain", {
    title: ["From a displacement field to its strains", "Daripada displacement field kepada strain-nya"],
    lead: ["A unit square with u = (a x + b y) × 10<sup>−3</sup> and v = (c x + d y) × 10<sup>−3</sup>. Change the four numbers; the deformed square is drawn much enlarged.",
           "Segi empat sama unit dengan u = (a x + b y) × 10<sup>−3</sup> dan v = (c x + d y) × 10<sup>−3</sup>. Ubah empat nombor itu; segi empat yang terubah dilukis dengan pembesaran yang tinggi."],
    state: { a: 0, b: 2, c: 0, d: 0 },
    controls: [
      { k: "a", type: "range", label: ["a = ∂u/∂x", "a = ∂u/∂x"], min: -4, max: 4, step: 0.5, unit: "× 10⁻³", d: 1 },
      { k: "b", type: "range", label: ["b = ∂u/∂y", "b = ∂u/∂y"], min: -4, max: 4, step: 0.5, unit: "× 10⁻³", d: 1 },
      { k: "c", type: "range", label: ["c = ∂v/∂x", "c = ∂v/∂x"], min: -4, max: 4, step: 0.5, unit: "× 10⁻³", d: 1 },
      { k: "d", type: "range", label: ["d = ∂v/∂y", "d = ∂v/∂y"], min: -4, max: 4, step: 0.5, unit: "× 10⁻³", d: 1 },
      { type: "jump", label: ["Named fields", "Field bernama"], opts: [[["u = 0.002y", "u = 0.002y"], function (s) { s.a = 0; s.b = 2; s.c = 0; s.d = 0; }], [["Rigid rotation", "Rigid rotation"], function (s) { s.a = 0; s.b = -2; s.c = 2; s.d = 0; }], [["Pure shear", "Pure shear"], function (s) { s.a = 0; s.b = 1; s.c = 1; s.d = 0; }], [["Stretch in x", "Regangan arah x"], function (s) { s.a = 3; s.b = 0; s.c = 0; s.d = 0; }]] }
    ],
    calc: function (s) { return { exx: s.a, eyy: s.d, exy: s.b + s.c, rot: (s.c - s.b) / 2 }; },
    out: function (s, r) {
      return [
        { sym: "ε<sub>xx</sub>", v: sg(r.exx, 1), unit: "× 10<sup>−3</sup>", sub: "∂u/∂x" },
        { sym: "ε<sub>yy</sub>", v: sg(r.eyy, 1), unit: "× 10<sup>−3</sup>", sub: "∂v/∂y" },
        { sym: "ε<sub>xy</sub>", v: sg(r.exy, 1), unit: "× 10<sup>−3</sup>", sub: "∂u/∂y + ∂v/∂x" },
        { sym: ["Rigid rotation", "Rigid rotation"], v: sg(r.rot, 2), unit: "× 10<sup>−3</sup> rad", sub: ["½(∂v/∂x − ∂u/∂y): no strain", "½(∂v/∂x − ∂u/∂y): tiada strain"] }
      ];
    },
    height: function (W) { return 170; },
    draw: function (g, s, r, W, H) {
      var S = 84, x0 = (W - S) / 2, y0 = 40, f = 0.055, P = function (X, Y) { return [x0 + S * (X + f * (s.a * X + s.b * Y)), y0 + S - S * (Y + f * (s.c * X + s.d * Y))]; }, p = [P(0, 0), P(1, 0), P(1, 1), P(0, 1), P(0, 0)];
      g.rect(x0, y0, S, S, "conc"); g.poly(p, "mdiag"); g.poly(p, "acc"); g.circle(x0, y0 + S, 3.5, "ring");
      g.text(x0 + S + 44, y0 + S + 4, "x", "mu sm"); g.line(x0, y0 + S, x0 + S + 38, y0 + S, "grid"); g.line(x0, y0 + S, x0, y0 - 26, "grid"); g.text(x0 - 4, y0 - 28, "y", "mu sm", "e");
      g.text(W / 2, H - 6, g.L(["grey: before · coloured: after (enlarged)", "kelabu: sebelum · berwarna: selepas (dibesarkan)"]), "mu sm", "m");
    },
    note: function (s, r) {
      var none = !r.exx && !r.eyy && !r.exy;
      if (none && r.rot) return ["The square turns as a rigid body: ∂u/∂y = −θ and ∂v/∂x = +θ cancel in ε<sub>xy</sub>, and all three strains are zero. A motion without strain needs no stress, which is why the supports, not the material, must stop it.",
                                 "Segi empat itu berputar sebagai rigid body: ∂u/∂y = −θ dan ∂v/∂x = +θ saling membatalkan dalam ε<sub>xy</sub>, dan ketiga-tiga strain adalah sifar. Pergerakan tanpa strain tidak memerlukan stress, sebab itulah support, bukan bahan, yang mesti menghalangnya."];
      if (none) return ["No displacement gradient: no strain. Move a slider.", "Tiada displacement gradient: tiada strain. Gerakkan satu slider."];
      return ["ε<sub>xx</sub> and ε<sub>yy</sub> change the lengths of the sides; ε<sub>xy</sub> = ∂u/∂y + ∂v/∂x changes the right angle between them." + (s.b === 2 && !s.a && !s.c && !s.d ? " This is the quick check below: u = 0.002y gives ε<sub>xy</sub> = 0.002 and no direct strain; it also turns the square a little as a rigid body." : r.rot ? " Part of this motion is a rigid rotation, which strains nothing: only the sum b + c matters for the shear." : ""),
              "ε<sub>xx</sub> dan ε<sub>yy</sub> mengubah panjang sisi; ε<sub>xy</sub> = ∂u/∂y + ∂v/∂x mengubah sudut tegak di antaranya." + (s.b === 2 && !s.a && !s.c && !s.d ? " Inilah semak cepat di bawah: u = 0.002y memberi ε<sub>xy</sub> = 0.002 dan tiada direct strain; ia juga memutarkan segi empat itu sedikit sebagai rigid body." : r.rot ? " Sebahagian daripada pergerakan ini ialah rigid rotation, yang tidak menghasilkan strain: hanya jumlah b + c yang penting bagi shear." : "")];
    }
  });

  /* ------------------------------------------------------------------ §5: the traction on an edge */
  var EDGE = { right: { n: [1, 0], en: "right, n = (1, 0)", ms: "kanan, n = (1, 0)" }, left: { n: [-1, 0], en: "left, n = (−1, 0)", ms: "kiri, n = (−1, 0)" }, top: { n: [0, 1], en: "top, n = (0, 1)", ms: "atas, n = (0, 1)" }, bottom: { n: [0, -1], en: "bottom, n = (0, −1)", ms: "bawah, n = (0, −1)" } };
  RZMini.add("ps1-trac", {
    title: ["The traction that an edge must carry", "Traction yang mesti ditanggung oleh satu tepi"],
    lead: ["A rectangle in a uniform state of stress. Choose an edge: its outward normal n picks, from the three stress components, the force per unit area on that edge.",
           "Satu segi empat tepat dalam keadaan stress yang seragam. Pilih satu tepi: outward normal n memilih, daripada tiga komponen stress, force per unit luas pada tepi itu."],
    state: { edge: "right", sxx: 0, syy: 0, sxy: -50 },
    controls: [
      { k: "edge", type: "seg", label: ["Edge", "Tepi"], opts: [["right", ["right", "kanan"]], ["top", ["top", "atas"]], ["left", ["left", "kiri"]], ["bottom", ["bottom", "bawah"]]] },
      { k: "sxx", type: "range", label: ["σ<sub>xx</sub>", "σ<sub>xx</sub>"], min: -100, max: 100, step: 10, unit: "kN/m²" },
      { k: "syy", type: "range", label: ["σ<sub>yy</sub>", "σ<sub>yy</sub>"], min: -100, max: 100, step: 10, unit: "kN/m²" },
      { k: "sxy", type: "range", label: ["σ<sub>xy</sub>", "σ<sub>xy</sub>"], min: -100, max: 100, step: 10, unit: "kN/m²" }
    ],
    calc: function (s) { var n = EDGE[s.edge].n; return { n: n, bx: s.sxx * n[0] + s.sxy * n[1], by: s.sxy * n[0] + s.syy * n[1] }; },
    out: function (s, r) {
      var v = r.n[0] !== 0;
      return [
        { sym: ["Outward normal n", "Outward normal n"], v: "(" + sg(r.n[0], 0) + ", " + sg(r.n[1], 0) + ")", sub: [EDGE[s.edge].en.split(",")[0] + " edge", "tepi " + EDGE[s.edge].ms.split(",")[0]] },
        { sym: "b<sub>x</sub>", v: sg(r.bx, 0), unit: "kN/m²", sub: v ? (r.n[0] > 0 ? "= σ<sub>xx</sub>" : "= −σ<sub>xx</sub>") : (r.n[1] > 0 ? "= σ<sub>yx</sub>" : "= −σ<sub>yx</sub>") },
        { sym: "b<sub>y</sub>", v: sg(r.by, 0), unit: "kN/m²", sub: v ? (r.n[0] > 0 ? "= σ<sub>xy</sub>" : "= −σ<sub>xy</sub>") : (r.n[1] > 0 ? "= σ<sub>yy</sub>" : "= −σ<sub>yy</sub>") }
      ];
    },
    height: function (W) { return 168; },
    draw: function (g, s, r, W, H) {
      var w = 110, h = 70, x0 = (W - w) / 2, y0 = 42, cx = x0 + w / 2, cy = y0 + h / 2, n = r.n, ex = cx + n[0] * w / 2, ey = cy - n[1] * h / 2, sc = 0.36, i, px, py;
      g.rect(x0, y0, w, h, "conc");
      if (n[0]) g.line(ex, y0, ex, y0 + h, "acc"); else g.line(x0, ey, x0 + w, ey, "acc");
      arrow(g, ex, ey, ex + 26 * n[0], ey - 26 * n[1], "mut"); g.text(ex + 34 * n[0] + (n[1] ? 6 : 0), ey - 34 * n[1] + 4, "n", "mu sm", n[0] < 0 ? "e" : "s");
      for (i = -1; i <= 1; i++) { px = ex + (n[1] ? i * w * 0.32 : 0); py = ey + (n[0] ? i * h * 0.32 : 0); arrow(g, px, py, px + sc * r.bx, py - sc * r.by, "gold thick"); }
      g.text(W / 2, H - 6, g.L(["gold arrows: the traction (b_x, b_y) on the edge", "anak panah emas: traction (b_x, b_y) pada tepi itu"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.bx && !r.by) return ["This edge carries nothing: the stress components that the normal picks are zero here. A free edge needs no action in the finite element model.", "Tepi ini tidak menanggung apa-apa: komponen stress yang dipilih oleh normal adalah sifar di sini. Tepi bebas tidak memerlukan sebarang tindakan dalam model finite element."];
      return [(r.n[0] ? "On a vertical edge the normal is along x, so the traction is (±σ<sub>xx</sub>, ±σ<sub>xy</sub>): σ<sub>yy</sub> does not act on it." : "On a horizontal edge the normal is along y, so the traction is (±σ<sub>yx</sub>, ±σ<sub>yy</sub>): σ<sub>xx</sub> does not act on it.") + (s.edge === "right" && !s.sxx && s.sxy < 0 ? " This is the loaded edge of the cantilever: b<sub>x</sub> = σ<sub>xx</sub> = 0 and b<sub>y</sub> = σ<sub>xy</sub>, downward." : " Opposite edges carry opposite tractions, which is what keeps a uniformly stressed piece in equilibrium.") + " A known traction becomes nodal loads; it is the natural condition.",
              (r.n[0] ? "Pada tepi menegak, normal adalah dalam arah x, jadi traction ialah (±σ<sub>xx</sub>, ±σ<sub>xy</sub>): σ<sub>yy</sub> tidak bertindak padanya." : "Pada tepi mengufuk, normal adalah dalam arah y, jadi traction ialah (±σ<sub>yx</sub>, ±σ<sub>yy</sub>): σ<sub>xx</sub> tidak bertindak padanya.") + (s.edge === "right" && !s.sxx && s.sxy < 0 ? " Inilah tepi cantilever yang dibebani: b<sub>x</sub> = σ<sub>xx</sub> = 0 dan b<sub>y</sub> = σ<sub>xy</sub>, ke bawah." : " Tepi bertentangan menanggung traction yang bertentangan, dan itulah yang mengekalkan kepingan dengan stress seragam dalam equilibrium.") + " Traction yang diketahui menjadi nodal load; ia ialah natural condition."];
    }
  });

  /* ------------------------------------------------------------------ §6: u and v at a point of element 4 */
  var UE = [0, 0, 0.042, 0.031], VE = [-0.043, -0.130, -0.131, -0.046];
  RZMini.add("ps1-N", {
    title: ["Two unknowns, the same four shape functions", "Dua unknown, empat shape function yang sama"],
    lead: ["Element 4 of the text’s solved cantilever, 2 m × 1 m, with the nodal displacements of Activity 5 (local nodes 1 to 4 are global nodes 5, 6, 9, 8). Move the point in local coordinates.",
           "Element 4 bagi cantilever dalam teks yang telah diselesaikan, 2 m × 1 m, dengan nodal displacement dalam Aktiviti 5 (node local 1 hingga 4 ialah node global 5, 6, 9, 8). Gerakkan titik dalam koordinat local."],
    state: { x: 1.5, y: 0.3 },
    controls: [
      { k: "x", type: "range", label: ["x<sub>loc</sub>", "x<sub>loc</sub>"], min: 0, max: 2, step: 0.1, unit: "m", d: 1 },
      { k: "y", type: "range", label: ["y<sub>loc</sub>", "y<sub>loc</sub>"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 }
    ],
    calc: function (s) { var N = [(2 - s.x) * (1 - s.y) / 2, s.x * (1 - s.y) / 2, s.x * s.y / 2, s.y * (2 - s.x) / 2], u = 0, v = 0, i; for (i = 0; i < 4; i++) { u += N[i] * UE[i]; v += N[i] * VE[i]; } return { N: N, u: u, v: v }; },
    out: function (s, r) {
      return [
        { sym: "N<sub>1</sub> · N<sub>2</sub> · N<sub>3</sub> · N<sub>4</sub>", v: r.N.map(function (v) { return fx(v, 3); }).join(" · "), sub: ["the weights of the four nodes", "weight bagi empat node"] },
        { sym: "u", v: sg(r.u, 4), unit: "m", sub: "ΣN<sub>i</sub>u<sub>i</sub>" },
        { sym: "v", v: sg(r.v, 4), unit: "m", sub: "ΣN<sub>i</sub>v<sub>i</sub>" }
      ];
    },
    height: function (W) { return 192; },
    draw: function (g, s, r, W, H) {
      var sc = Math.min(100, (W - 90) / 2), x0 = (W - 2 * sc) / 2, y0 = 34, f = 2.5 * sc, X = [0, 2, 2, 0], Y = [0, 0, 1, 1], i, p = [], q,
          Pt = function (x, y, u, v) { return [x0 + sc * x + f * u, y0 + sc - sc * y - f * v]; }, lab = ["5", "6", "9", "8"];
      g.rect(x0, y0, 2 * sc, sc, "conc");
      for (i = 0; i < 4; i++) p.push(Pt(X[i], Y[i], UE[i], VE[i])); p.push(p[0]); g.poly(p, "acc");
      for (i = 0; i < 4; i++) { g.circle(x0 + sc * X[i], y0 + sc - sc * Y[i], 3, "ring"); g.circle(p[i][0], p[i][1], 3.5, "ring"); g.text(x0 + sc * X[i] + (X[i] ? 8 : -8), y0 + sc - sc * Y[i] + (Y[i] ? -6 : -6), lab[i], "mu sm", X[i] ? "s" : "e"); }
      q = Pt(s.x, s.y, r.u, r.v); arrow(g, x0 + sc * s.x, y0 + sc - sc * s.y, q[0], q[1], "gold thick"); g.circle(x0 + sc * s.x, y0 + sc - sc * s.y, 4, "dotgold");
      g.text(W / 2, H - 6, g.L(["line: deformed (enlarged) · arrow: (u, v) of the point", "garis: terubah (dibesarkan) · anak panah: (u, v) titik"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["u and v are interpolated separately, each with the same N<sub>1</sub> … N<sub>4</sub> of Heat Transfer Part 1: that is all the 2 × 8 matrix [N] says." + (s.x === 1.5 && Math.abs(s.y - 0.3) < 1e-9 ? " This is Activity 5: u = 0.0118 m and v = −0.1087 m at (3.5, 1.3) m of the plate." : s.x === 1 && s.y === 0.5 ? " At the centroid every weight is 1/4, so u and v are the averages of the four nodal values." : "") + " The element sags far more than it stretches: bending, as expected of a cantilever.",
              "u dan v di-interpolate secara berasingan, masing-masing dengan N<sub>1</sub> … N<sub>4</sub> yang sama daripada Heat Transfer Part 1: itu sahaja yang dinyatakan oleh matrix [N] 2 × 8." + (s.x === 1.5 && Math.abs(s.y - 0.3) < 1e-9 ? " Inilah Aktiviti 5: u = 0.0118 m dan v = −0.1087 m pada (3.5, 1.3) m bagi plat." : s.x === 1 && s.y === 0.5 ? " Pada centroid setiap weight ialah 1/4, jadi u dan v ialah purata empat nilai nodal." : "") + " Element ini melendut jauh lebih banyak daripada memanjang: bending, seperti yang dijangka bagi cantilever."];
    }
  });
})();
