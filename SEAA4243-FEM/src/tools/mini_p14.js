/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 1D Plane Truss (Week 4), in §2 to §6 of the notes (§1 introduces the axes and the dof numbers:
   no variable to move):
     tr-cs      §2  node 2 of a member moved by (Δx, Δy) -> L, c, s, β, and the projection u' of a 1 mm joint movement   (Eqs (4.1), (4.3))
     tr-k       §3  the angle β -> the sixteen entries of [k] in units of EA/L                                           (Eq. (4.13))
     tr-map     §4  an element from node i to node j, a local entry k_ab -> its global dofs and its place in [K]          (Eq. (4.15))
     tr-solve   §5  the truss of Worked Example 4.1 with its load and the height of node 3 changed -> U_3, U_4, U_6
                    and the reactions                                                                                    (Eqs (4.28) to (4.31))
     tr-forces  §6  the same truss -> N_1, N_2, N_3, the stresses and the equilibrium of joint 2                          (Eqs (4.32) to (4.41))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: nodes
   1 (0, 0) and 2 (4, 0) m, node 3 at (0, h); EA = 8 × 10⁶ kN, A = 0.04 m²; pin at node 1, roller at node 3 that holds
   x. tr-solve and tr-forces assemble and solve the truss in the browser with the exact coordinates, so element 2 has
   L = √41 = 6.403 m where the text rounds to 6.4 m and 128.7°: N_1 = −8.00 here against −8.01 kN in the notes, said
   on the page. src/tools/functest_mini.cjs checks the numbers against the notes and against the method of joints
   written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, EA = 8e6, AREA = 0.04, SUB = "₀₁₂₃₄₅₆₇₈₉";
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 8 * dx + 4 * dy, y1 - 8 * dy - 4 * dx], [x1, y1], [x1 - 8 * dx - 4 * dy, y1 - 8 * dy + 4 * dx]], cls || "acc");
  }

  /* ------------------------------------------------------------------ §2: direction cosines and the projection */
  RZMini.add("tr-cs", {
    title: ["Direction cosines of a member", "Direction cosine bagi satu member"],
    lead: ["A member from node 1 to node 2. Move node 2 by Δx and Δy; then let node 2 move 1 mm along x or along y and read how much of that is along the member, u′<sub>2</sub>: the gold arrow is the 1 mm, the other arrow its part along the member.",
           "Satu member dari node 1 ke node 2. Gerakkan node 2 sebanyak Δx dan Δy; kemudian biarkan node 2 bergerak 1 mm dalam arah x atau y dan baca berapa banyak daripadanya adalah di sepanjang member, u′<sub>2</sub>: anak panah emas ialah 1 mm itu, anak panah yang satu lagi ialah bahagiannya di sepanjang member."],
    state: { dx: 3, dy: 4, dir: "x" },
    controls: [
      { k: "dx", type: "range", label: ["Δx = x<sub>2</sub> − x<sub>1</sub>", "Δx = x<sub>2</sub> − x<sub>1</sub>"], min: -5, max: 5, step: 0.5, unit: "m", d: 1 },
      { k: "dy", type: "range", label: ["Δy = y<sub>2</sub> − y<sub>1</sub>", "Δy = y<sub>2</sub> − y<sub>1</sub>"], min: -5, max: 5, step: 0.5, unit: "m", d: 1 },
      { k: "dir", type: "seg", label: ["Node 2 moves 1 mm", "Node 2 bergerak 1 mm"], opts: [["x", ["along x", "dalam arah x"]], ["y", ["along y", "dalam arah y"]]] },
      { type: "jump", label: ["Named members", "Member bernama"], opts: [[["Quick check: (1, 1) to (4, 5)", "Semak cepat: (1, 1) ke (4, 5)"], function (s) { s.dx = 3; s.dy = 4; }], [["Element 2 of Worked Example 4.1", "Element 2 dalam Worked Example 4.1"], function (s) { s.dx = -4; s.dy = 5; }]] }
    ],
    calc: function (s) {
      var L = Math.sqrt(s.dx * s.dx + s.dy * s.dy), ok = L > 1e-9, c = ok ? s.dx / L : 0, sn = ok ? s.dy / L : 0, b = ok ? Math.atan2(s.dy, s.dx) * 180 / Math.PI : 0; if (b < 0) b += 360;
      return { L: L, ok: ok, c: c, s: sn, beta: b, up: s.dir === "x" ? c : sn };
    },
    out: function (s, r) {
      if (!r.ok) return [{ sym: "L", v: "0", unit: "m", tone: "bad", sub: ["the two nodes coincide", "dua node itu bertindih"] }];
      return [
        { sym: "L", v: r.L, d: 4, unit: "m", sub: "√(Δx² + Δy²)" },
        { sym: "c · s", v: sg(r.c, 4) + " · " + sg(r.s, 4), sub: "Δx/L · Δy/L" },
        { sym: "β", v: r.beta, d: 1, unit: "°", sub: ["from +x, anticlockwise", "dari +x, lawan arah jam"] },
        { sym: "u′<sub>2</sub>", v: sg(r.up, 4), unit: "mm", sub: s.dir === "x" ? ["= c × 1 mm", "= c × 1 mm"] : ["= s × 1 mm", "= s × 1 mm"] }
      ];
    },
    height: function (W) { return 226; },
    draw: function (g, s, r, W, H) {
      var cx = W / 2, cy = 108, sc = 13, x2 = cx + sc * s.dx, y2 = cy - sc * s.dy, ax = s.dir === "x" ? 34 : 0, ay = s.dir === "x" ? 0 : -34, px, py;
      g.line(cx - 5.6 * sc, cy, cx + 5.6 * sc, cy, "grid"); g.line(cx, cy - 5.6 * sc, cx, cy + 5.6 * sc, "grid"); g.text(cx + 5.6 * sc + 4, cy + 4, "x", "mu sm"); g.text(cx + 5, cy - 5.6 * sc + 8, "y", "mu sm");
      if (!r.ok) { g.circle(cx, cy, 5, "ring"); return; }
      g.line(cx, cy, x2, cy, "mut dash"); g.line(x2, cy, x2, y2, "mut dash");
      g.line(cx, cy, x2, y2, "ink thick"); g.circle(cx, cy, 4.5, "ring"); g.circle(x2, y2, 4.5, "dotgold");
      g.text(cx - 8, cy + 16, "1", "mu sm", "e"); g.text(x2 + (s.dx >= 0 ? 8 : -8), y2 + (s.dy >= 0 ? -8 : 16), "2", "mu sm", s.dx >= 0 ? "s" : "e");
      /* the 1 mm movement of node 2 (gold) and its part along the member (accent) */
      arrow(g, x2, y2, x2 + ax, y2 + ay, "gold thick"); px = 34 * r.up * r.c; py = -34 * r.up * r.s; arrow(g, x2, y2, x2 + px, y2 + py, "acc");
      g.text(10, H - 8, "Δx = " + sg(s.dx, 1) + " m,  Δy = " + sg(s.dy, 1) + " m", "num");
    },
    note: function (s, r) {
      if (!r.ok) return ["With Δx = Δy = 0 the member has no length and no direction. Move node 2.", "Dengan Δx = Δy = 0, member tiada panjang dan tiada arah. Gerakkan node 2."];
      var perp = Math.abs(r.up) < 1e-9;
      return [(perp ? "This movement is at a right angle to the member: none of it is along the member, so it does not stretch the bar at all. " : "Only the part of a joint movement that lies along the member stretches it: u′ = c u + s v, the rows of [T]. ") + "c and s come straight from the coordinates, with their signs: " + (r.c < 0 ? "here c is negative, because node 2 lies to the left of node 1" : r.s < 0 ? "here s is negative, because node 2 lies below node 1" : "always from node 1 to node 2") + ". No angle has to be measured.",
              (perp ? "Pergerakan ini bersudut tepat dengan member: tiada bahagiannya di sepanjang member, jadi ia langsung tidak memanjangkan bar. " : "Hanya bahagian pergerakan joint yang berada di sepanjang member memanjangkannya: u′ = c u + s v, iaitu baris [T]. ") + "c dan s datang terus daripada koordinat, dengan tandanya: " + (r.c < 0 ? "di sini c negatif, kerana node 2 berada di sebelah kiri node 1" : r.s < 0 ? "di sini s negatif, kerana node 2 berada di bawah node 1" : "sentiasa dari node 1 ke node 2") + ". Tiada sudut yang perlu diukur."];
    }
  });

  /* ------------------------------------------------------------------ §3: [k] in global axes */
  RZMini.add("tr-k", {
    title: ["[k] of a bar at an angle", "[k] bagi bar pada satu sudut"],
    lead: ["The sixteen entries of [k] = [T]<sup>T</sup>[k′][T], in units of EA/L. Turn the member.",
           "Enam belas entri [k] = [T]<sup>T</sup>[k′][T], dalam unit EA/L. Putarkan member."],
    state: { beta: 30 },
    controls: [
      { k: "beta", type: "range", label: ["Angle β", "Sudut β"], min: 0, max: 180, step: 1, unit: "°" },
      { type: "jump", label: ["Named angles", "Sudut bernama"], opts: [["0°", function (s) { s.beta = 0; }], ["45°", function (s) { s.beta = 45; }], ["90°", function (s) { s.beta = 90; }], [["128.7° (element 2)", "128.7° (element 2)"], function (s) { s.beta = 128.7; }]] }
    ],
    calc: function (s) {
      var b = s.beta * Math.PI / 180, c = Math.cos(b), sn = Math.sin(b), v = [c, sn, -c, -sn], k = [], i, j;
      if (s.beta === 90) { c = 0; sn = 1; v = [0, 1, 0, -1]; } if (s.beta === 0) { v = [1, 0, -1, 0]; } if (s.beta === 180) { c = -1; sn = 0; v = [-1, 0, 1, 0]; }
      for (i = 0; i < 4; i++) { k.push([]); for (j = 0; j < 4; j++) k[i].push(v[i] * v[j]); }
      return { c: c, s: sn, k: k };
    },
    out: function (s, r) {
      return [
        { sym: "c · s", v: sg(r.c, 4) + " · " + sg(r.s, 4), sub: "cos β · sin β" },
        { sym: "c² · cs · s²", v: sg(r.c * r.c, 3) + " · " + sg(r.c * r.s, 3) + " · " + sg(r.s * r.s, 3), sub: ["the only three numbers in [k]", "hanya tiga nombor dalam [k]"] },
        { sym: "c² + s²", v: r.c * r.c + r.s * r.s, d: 3, tone: "good", sub: ["k<sub>11</sub> + k<sub>22</sub>, in EA/L", "k<sub>11</sub> + k<sub>22</sub>, dalam EA/L"] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(58, (W - 124) / 4), ch = 34, gx = W - 4 * cw - 12, gy = 30, i, j, v, mx = 54, my = 110, R = 40;
      for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) { v = r.k[i][j]; if (Math.abs(v) > 5e-4) g.rect(gx + j * cw, gy + i * ch, cw, ch, "block"); }
      for (i = 0; i <= 4; i++) { g.line(gx, gy + i * ch, gx + 4 * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + 4 * ch, "mut"); }
      for (i = 0; i < 4; i++) { g.text(gx + (i + 0.5) * cw, gy - 8, "u" + SUB.charAt(i + 1), "mu sm", "m"); for (j = 0; j < 4; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(r.k[i][j], 3), "sm", "m"); }
      g.text(gx + 2 * cw, H - 8, "[k] ÷ EA/L", "mu sm", "m");
      g.line(mx - R, my, mx + R, my, "grid"); g.line(mx, my - R, mx, my + R, "grid");
      g.line(mx - 0.5 * R * r.c, my + 0.5 * R * r.s, mx + 0.9 * R * r.c, my - 0.9 * R * r.s, "ink thick"); g.circle(mx - 0.5 * R * r.c, my + 0.5 * R * r.s, 4, "ring"); g.circle(mx + 0.9 * R * r.c, my - 0.9 * R * r.s, 4, "dotgold");
      g.text(mx, my + R + 18, "β = " + fx(s.beta, s.beta === 128.7 ? 1 : 0) + "°", "num", "m");
    },
    note: function (s, r) {
      if (s.beta === 0 || s.beta === 180) return ["A horizontal member: only the x-dofs u<sub>1</sub> and u<sub>3</sub> have stiffness, and the 2 × 2 bar matrix sits in rows and columns 1 and 3. A movement along y meets no resistance from this member.",
                                                 "Member mengufuk: hanya dof-x u<sub>1</sub> dan u<sub>3</sub> mempunyai stiffness, dan bar matrix 2 × 2 berada dalam baris dan lajur 1 dan 3. Pergerakan dalam arah y tidak ditentang oleh member ini."];
      if (s.beta === 90) return ["A vertical member: only the y-dofs u<sub>2</sub> and u<sub>4</sub> have stiffness: k<sub>22</sub>, k<sub>24</sub>, k<sub>42</sub>, k<sub>44</sub>. Rows and columns 1 and 3 are zero.",
                                 "Member menegak: hanya dof-y u<sub>2</sub> dan u<sub>4</sub> mempunyai stiffness: k<sub>22</sub>, k<sub>24</sub>, k<sub>42</sub>, k<sub>44</sub>. Baris dan lajur 1 dan 3 adalah sifar."];
      if (s.beta === 128.7) return ["Element 2 of Worked Example 4.1. Times EA/L = 1.25 × 10<sup>6</sup> kN/m, row 1 is (4.89, −6.10, −4.89, 6.10) × 10<sup>5</sup>, as in (4.23). cs is negative because c is: a push along +x at node 1 pulls that node down along y.",
                                    "Element 2 dalam Worked Example 4.1. Didarab dengan EA/L = 1.25 × 10<sup>6</sup> kN/m, baris 1 ialah (4.89, −6.10, −4.89, 6.10) × 10<sup>5</sup>, seperti dalam (4.23). cs negatif kerana c negatif: tolakan dalam arah +x pada node 1 menarik node itu ke bawah dalam arah y."];
      return ["Every entry is a product of two of the four numbers c, s, −c, −s, so [k] is symmetric, rows 3 and 4 are rows 1 and 2 with the sign changed, and the matrix holds only c², cs and s². The x and y dofs are now coupled through cs: a member at an angle resists both.",
              "Setiap entri ialah hasil darab dua daripada empat nombor c, s, −c, −s, jadi [k] simetri, baris 3 dan 4 ialah baris 1 dan 2 dengan tanda bertukar, dan matrix ini hanya mengandungi c², cs dan s². Dof x dan y kini berganding melalui cs: member pada satu sudut menentang kedua-duanya."];
    }
  });

  /* ------------------------------------------------------------------ §4: where an entry goes in [K] */
  RZMini.add("tr-map", {
    title: ["Where an element entry goes in [K]", "Ke mana entri element pergi dalam [K]"],
    lead: ["A plane truss with four nodes has an 8 × 8 [K]. Choose the two nodes of an element and one of its local entries k<sub>ab</sub>.",
           "Plane truss dengan empat node mempunyai [K] 8 × 8. Pilih dua node bagi satu element dan satu entri local-nya k<sub>ab</sub>."],
    state: { i: 2, j: 4, a: 3, b: 1 },
    controls: [
      { k: "i", type: "range", label: ["Local node 1 is global node", "Node local 1 ialah node global"], min: 1, max: 4, step: 1 },
      { k: "j", type: "range", label: ["Local node 2 is global node", "Node local 2 ialah node global"], min: 1, max: 4, step: 1 },
      { k: "a", type: "range", label: ["Local row a", "Baris local a"], min: 1, max: 4, step: 1 },
      { k: "b", type: "range", label: ["Local column b", "Lajur local b"], min: 1, max: 4, step: 1 }
    ],
    calc: function (s) { var d = [2 * s.i - 1, 2 * s.i, 2 * s.j - 1, 2 * s.j]; return { d: d, ok: s.i !== s.j, I: d[s.a - 1], J: d[s.b - 1] }; },
    out: function (s, r) {
      if (!r.ok) return [{ sym: ["Element", "Element"], v: ["two different nodes needed", "perlu dua node yang berbeza"], tone: "bad", sub: ["an element joins two nodes", "satu element menyambung dua node"] }];
      return [
        { sym: ["Global dofs of the element", "Dof global bagi element"], v: r.d.join(" · "), sub: "2i − 1 · 2i · 2j − 1 · 2j" },
        { sym: "k<sub>" + s.a + s.b + "</sub> → ", v: "K<sub>" + r.I + r.J + "</sub>", sub: ["row " + r.I + ", column " + r.J + " of [K]", "baris " + r.I + ", lajur " + r.J + " dalam [K]"] },
        { sym: ["Cells this element fills", "Sel yang diisi element ini"], v: "16", sub: ["of 64: the rest are other elements’ or zero", "daripada 64: selebihnya milik element lain atau sifar"] }
      ];
    },
    height: function (W) { return 230; },
    draw: function (g, s, r, W, H) {
      var c = Math.min(22, (W - 70) / 8), gx = (W - 8 * c) / 2 + 8, gy = 26, i, j;
      if (r.ok) for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) g.rect(gx + (r.d[j] - 1) * c, gy + (r.d[i] - 1) * c, c, c, i === s.a - 1 && j === s.b - 1 ? "baracc" : "block");
      for (i = 0; i <= 8; i++) { g.line(gx, gy + i * c, gx + 8 * c, gy + i * c, "mut"); g.line(gx + i * c, gy, gx + i * c, gy + 8 * c, "mut"); }
      for (i = 0; i < 8; i++) { g.text(gx + (i + 0.5) * c, gy - 6, String(i + 1), r.ok && r.d.indexOf(i + 1) >= 0 ? "ac" : "mu sm", "m"); g.text(gx - 7, gy + (i + 0.5) * c + 4, String(i + 1), r.ok && r.d.indexOf(i + 1) >= 0 ? "ac" : "mu sm", "e"); }
      g.text(W / 2 + 8, H - 6, g.L(["[K]: rows and columns are global dofs", "[K]: baris dan lajur ialah dof global"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.ok) return ["Both ends are on node " + s.i + ": that is not an element. Choose two different nodes.", "Kedua-dua hujung berada pada node " + s.i + ": itu bukan element. Pilih dua node yang berbeza."];
      return ["The element’s four local dofs are the global dofs " + r.d.join(", ") + ", so k<sub>" + s.a + s.b + "</sub> is added to K<sub>" + r.I + r.J + "</sub>: local row " + s.a + " is global dof " + r.I + ", local column " + s.b + " is global dof " + r.J + ". The sixteen entries land in four 2 × 2 blocks; where another element shares a node its entries are added to the same cells." + (s.i > s.j ? " The element runs from the higher node to the lower one here: the map still works, its blocks only change places." : ""),
              "Empat dof local element itu ialah dof global " + r.d.join(", ") + ", jadi k<sub>" + s.a + s.b + "</sub> ditambah kepada K<sub>" + r.I + r.J + "</sub>: baris local " + s.a + " ialah dof global " + r.I + ", lajur local " + s.b + " ialah dof global " + r.J + ". Enam belas entri itu jatuh dalam empat blok 2 × 2; apabila element lain berkongsi satu node, entrinya ditambah ke dalam sel yang sama." + (s.i > s.j ? " Di sini element bermula dari node yang lebih tinggi ke node yang lebih rendah: peta ini tetap berfungsi, cuma bloknya bertukar tempat." : "")];
    }
  });

  /* ------------------------------------------------------------------ §5 and §6: the truss of Worked Example 4.1 */
  function truss(Px, Py, h) {    /* assemble the 6 × 6 [K], strike U1, U2, U5, solve the 3 × 3 system (Gauss), back to the members */
    var nodes = [[0, 0], [4, 0], [0, h]], mem = [[0, 1], [1, 2], [0, 2]], K = [], R = [0, 0, Px, Py, 0, 0], i, j, e, free = [2, 3, 5], A = [], B = [], U = [0, 0, 0, 0, 0, 0], f, t, el = [];
    for (i = 0; i < 6; i++) { K.push([0, 0, 0, 0, 0, 0]); }
    for (e = 0; e < 3; e++) {
      var n1 = mem[e][0], n2 = mem[e][1], dx = nodes[n2][0] - nodes[n1][0], dy = nodes[n2][1] - nodes[n1][1], L = Math.sqrt(dx * dx + dy * dy), c = dx / L, s = dy / L, v = [c, s, -c, -s], d = [2 * n1, 2 * n1 + 1, 2 * n2, 2 * n2 + 1];
      for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) K[d[i]][d[j]] += EA / L * v[i] * v[j];
      el.push({ L: L, c: c, s: s, d: d });
    }
    for (i = 0; i < 3; i++) { A.push(free.map(function (q) { return K[free[i]][q]; })); B.push(R[free[i]]); }
    for (i = 0; i < 3; i++) for (j = i + 1; j < 3; j++) { f = A[j][i] / A[i][i]; for (t = i; t < 3; t++) A[j][t] -= f * A[i][t]; B[j] -= f * B[i]; }
    for (i = 2; i >= 0; i--) { f = B[i]; for (t = i + 1; t < 3; t++) f -= A[i][t] * U[free[t]]; U[free[i]] = f / A[i][i]; }
    var Rc = [0, 1, 4].map(function (q) { var v = -R[q]; for (j = 0; j < 6; j++) v += K[q][j] * U[j]; return v; });
    el.forEach(function (m) { m.N = EA / m.L * (m.c * (U[m.d[2]] - U[m.d[0]]) + m.s * (U[m.d[3]] - U[m.d[1]])); });
    return { nodes: nodes, mem: mem, U: U, B: Rc, el: el, K: K };
  }
  function frame(g, r, s, W, H, forces) {
    var sc = Math.min(22, (H - 82) / s.h), ox = W / 2 - 2 * sc, oy = H - 54, X = function (n) { return ox + sc * r.nodes[n][0]; }, Y = function (n) { return oy - sc * r.nodes[n][1]; }, e, m, i,
        mx = Math.max(Math.abs(r.U[2]), Math.abs(r.U[3]), Math.abs(r.U[5]), 1e-12), k = 16 / mx;
    /* supports: pin at node 1, roller holding x at node 3 */
    g.poly([[X(0), Y(0)], [X(0) - 9, Y(0) + 13], [X(0) + 9, Y(0) + 13], [X(0), Y(0)]], "mut"); g.line(X(0) - 14, Y(0) + 13, X(0) + 14, Y(0) + 13, "mut");
    g.poly([[X(2), Y(2)], [X(2) - 13, Y(2) - 9], [X(2) - 13, Y(2) + 9], [X(2), Y(2)]], "mut"); g.line(X(2) - 17, Y(2) - 14, X(2) - 17, Y(2) + 14, "mut");
    for (e = 0; e < 3; e++) {
      m = r.mem[e];
      if (forces) g.line(X(m[0]), Y(m[0]), X(m[1]), Y(m[1]), Math.abs(r.el[e].N) < 5e-3 ? "mut dash" : r.el[e].N > 0 ? "acc" : "ink thick");
      else { g.line(X(m[0]), Y(m[0]), X(m[1]), Y(m[1]), "mut"); g.line(X(m[0]) + k * r.U[2 * m[0]], Y(m[0]) - k * r.U[2 * m[0] + 1], X(m[1]) + k * r.U[2 * m[1]], Y(m[1]) - k * r.U[2 * m[1] + 1], "acc"); }
    }
    for (i = 0; i < 3; i++) { g.circle(X(i), Y(i), 4, "ring"); if (!forces) g.circle(X(i) + k * r.U[2 * i], Y(i) - k * r.U[2 * i + 1], 3.5, "dotgold"); }
    g.text(X(0) - 12, Y(0) - 6, "1", "mu sm", "e"); g.text(X(1), Y(1) + 18, "2", "mu sm", "m"); g.text(X(2) + 8, Y(2) - 8, "3", "mu sm");
    /* the load at node 2 */
    var pm = Math.max(Math.abs(s.Px), Math.abs(s.Py), 1), ax = 30 * s.Px / pm, ay = -30 * s.Py / pm;
    if (s.Px || s.Py) arrow(g, X(1) + 14, Y(1), X(1) + 14 + ax, Y(1) + ay, "gold thick");
    return { X: X, Y: Y };
  }
  var TCTRL = [
    { k: "Py", type: "range", label: ["Load at node 2, along y", "Load pada node 2, arah y"], min: -20, max: 20, step: 1, unit: "kN" },
    { k: "Px", type: "range", label: ["Load at node 2, along x", "Load pada node 2, arah x"], min: -20, max: 20, step: 1, unit: "kN" },
    { k: "h", type: "range", label: ["Height of node 3", "Ketinggian node 3"], min: 3, max: 7, step: 0.5, unit: "m", d: 1 }
  ];
  function isWE(s) { return s.Px === 0 && s.Py === -10 && s.h === 5; }

  RZMini.add("tr-solve", {
    title: ["Worked Example 4.1, solved again with your numbers", "Worked Example 4.1, diselesaikan semula dengan nombor anda"],
    lead: ["The truss of the worked example, assembled and solved here: EA = 8 × 10<sup>6</sup> kN, pin at node 1, roller at node 3 that holds x, load at node 2. Change the load and the height of node 3. The deformed shape is drawn much enlarged.",
           "Truss dalam worked example, di-assemble dan diselesaikan di sini: EA = 8 × 10<sup>6</sup> kN, pin pada node 1, roller pada node 3 yang menahan arah x, load pada node 2. Ubah load dan ketinggian node 3. Bentuk terubah dilukis dengan pembesaran yang tinggi."],
    state: { Py: -10, Px: 0, h: 5 },
    controls: TCTRL,
    calc: function (s) { return truss(s.Px, s.Py, s.h); },
    out: function (s, r) {
      return [
        { sym: "U<sub>3</sub>", v: 1e6 * r.U[2], d: 2, unit: "× 10<sup>−6</sup> m", sub: ["node 2, along x", "node 2, arah x"] },
        { sym: "U<sub>4</sub>", v: 1e6 * r.U[3], d: 2, unit: "× 10<sup>−6</sup> m", sub: ["node 2, along y", "node 2, arah y"] },
        { sym: "U<sub>6</sub>", v: 1e6 * r.U[5], d: 2, unit: "× 10<sup>−6</sup> m", sub: ["node 3, along y", "node 3, arah y"] },
        { sym: "B<sub>1</sub> · B<sub>2</sub> · B<sub>5</sub>", v: r.B.map(function (v) { return sg(v, 2); }).join(" · "), unit: "kN", tone: "good", sub: ["from the struck rows: they balance the load", "daripada baris yang dibuang: ia mengimbangi load"] }
      ];
    },
    height: function (W) { return 224; },
    draw: function (g, s, r, W, H) { frame(g, r, s, W, H, false); g.text(10, H - 6, g.L(["thin: before · coloured: deformed (enlarged)", "nipis: sebelum · berwarna: terubah (dibesarkan)"]), "mu sm"); },
    note: function (s, r) {
      if (!s.Px && !s.Py) return ["No load: no displacement and no reaction. Give node 2 a load.", "Tiada load: tiada displacement dan tiada reaction. Berikan load kepada node 2."];
      return ["Three dofs are free, U<sub>3</sub>, U<sub>4</sub> and U<sub>6</sub>, so the reduced system is 3 × 3; rows 1, 2 and 5 then give the reactions. Check them with statics: B<sub>1</sub> + B<sub>5</sub> = " + sg(-s.Px, 0) + " and B<sub>2</sub> = " + sg(-s.Py, 0) + " kN, the load with its sign changed." + (isWE(s) ? " These are the numbers of the worked example; the notes have U<sub>3</sub> = −4.01 and reactions rounded the same way because the text takes L<sub>2</sub> = 6.4 m and β = 128.7°, where the coordinates give √41 = 6.403 m." : ""),
              "Tiga dof adalah bebas, U<sub>3</sub>, U<sub>4</sub> dan U<sub>6</sub>, jadi reduced system ialah 3 × 3; baris 1, 2 dan 5 kemudian memberi reaction. Semak dengan statik: B<sub>1</sub> + B<sub>5</sub> = " + sg(-s.Px, 0) + " dan B<sub>2</sub> = " + sg(-s.Py, 0) + " kN, iaitu load dengan tanda bertukar." + (isWE(s) ? " Inilah nombor worked example; nota mempunyai U<sub>3</sub> = −4.01 dan reaction yang dibundarkan dengan cara sama kerana teks mengambil L<sub>2</sub> = 6.4 m dan β = 128.7°, sedangkan koordinat memberi √41 = 6.403 m." : "")];
    }
  });

  RZMini.add("tr-forces", {
    title: ["Back to the members: who carries what", "Kembali kepada member: siapa membawa apa"],
    lead: ["The same truss, solved here, then taken back to the members: N = (EA/L)[c(u<sub>3</sub> − u<sub>1</sub>) + s(u<sub>4</sub> − u<sub>2</sub>)]. Coloured members are in tension, plain thick ones in compression. Change the load and the height of node 3.",
           "Truss yang sama, diselesaikan di sini, kemudian dibawa kembali kepada member: N = (EA/L)[c(u<sub>3</sub> − u<sub>1</sub>) + s(u<sub>4</sub> − u<sub>2</sub>)]. Member berwarna dalam tension, yang tebal tanpa warna dalam compression. Ubah load dan ketinggian node 3."],
    state: { Py: -10, Px: 0, h: 5 },
    controls: TCTRL,
    calc: function (s) {
      var r = truss(s.Px, s.Py, s.h), m1 = r.el[0], m2 = r.el[1];
      /* joint 2: member 1 pulls it towards node 1, member 2 towards node 3 */
      r.jx = -m1.c * m1.N + m2.c * m2.N + s.Px; r.jy = -m1.s * m1.N + m2.s * m2.N + s.Py; return r;
    },
    out: function (s, r) {
      var tc = function (N) { return Math.abs(N) < 5e-3 ? ["no force", "tiada force"] : N > 0 ? ["tension", "tension"] : ["compression", "compression"]; },
          one = function (e) { var N = r.el[e].N, t = tc(N); return { sym: "N<sub>" + (e + 1) + "</sub>", v: sg(N, 2), unit: "kN", sub: [t[0] + " · σ = " + fx(Math.abs(N) / AREA, 1) + " kN/m²", t[1] + " · σ = " + fx(Math.abs(N) / AREA, 1) + " kN/m²"] }; };
      return [one(0), one(1), one(2),
        { sym: ["Joint 2: ΣF<sub>x</sub> · ΣF<sub>y</sub>", "Joint 2: ΣF<sub>x</sub> · ΣF<sub>y</sub>"], v: sg(r.jx, 2) + " · " + sg(r.jy, 2), unit: "kN", tone: "good", sub: ["the member forces balance the load", "member force mengimbangi load"] }];
    },
    height: function (W) { return 224; },
    draw: function (g, s, r, W, H) {
      var f = frame(g, r, s, W, H, true), e, m, lab = [[0, -8, "m"], [10, 0, "s"], [-10, 0, "e"]];
      for (e = 0; e < 3; e++) { m = r.mem[e]; g.text((f.X(m[0]) + f.X(m[1])) / 2 + lab[e][0], (f.Y(m[0]) + f.Y(m[1])) / 2 + lab[e][1] + (e ? 4 : 0), sg(r.el[e].N, 2), r.el[e].N > 5e-3 ? "ac" : "num", lab[e][2]); }
      g.text(10, H - 6, g.L(["coloured: tension · plain: compression · kN", "berwarna: tension · tanpa warna: compression · kN"]), "mu sm");
    },
    note: function (s, r) {
      if (!s.Px && !s.Py) return ["No load: no member force. Give node 2 a load.", "Tiada load: tiada member force. Berikan load kepada node 2."];
      return ["Member 1 is horizontal, so at joint 2 only member 2 can carry the vertical part of the load: N<sub>2</sub> = −P<sub>y</sub>L<sub>2</sub>/h = " + sg(r.el[1].N, 2) + " kN. Member 3 is vertical and the roller at node 3 carries no vertical force, so N<sub>3</sub> = P<sub>y</sub>. The forces found from the displacements satisfy the method of joints: both sums at joint 2 are zero." + (isWE(s) ? " The notes have −8.01, +12.81 and −10 kN; −8.00 here comes from the exact L<sub>2</sub> = √41 m." : s.Px === 0 ? " A taller truss (larger h) carries the same load with smaller forces in members 1 and 2." : ""),
              "Member 1 mengufuk, jadi di joint 2 hanya member 2 yang dapat membawa bahagian menegak load: N<sub>2</sub> = −P<sub>y</sub>L<sub>2</sub>/h = " + sg(r.el[1].N, 2) + " kN. Member 3 menegak dan roller di node 3 tidak membawa force menegak, jadi N<sub>3</sub> = P<sub>y</sub>. Force yang diperoleh daripada displacement memenuhi method of joints: kedua-dua hasil tambah di joint 2 adalah sifar." + (isWE(s) ? " Nota mempunyai −8.01, +12.81 dan −10 kN; −8.00 di sini datang daripada L<sub>2</sub> = √41 m yang tepat." : s.Px === 0 ? " Truss yang lebih tinggi (h lebih besar) membawa load yang sama dengan force yang lebih kecil dalam member 1 dan 2." : "")];
    }
  });
})();
