/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 2D Heat Transfer, Part 2 (Week 10), in §2 to §5 of the notes (§1 is the derivation with
   Green's theorem and §6 the script and the assignment: no variable to move):
     ht2-k      §2  the sides a, b and the conductivities k_x, k_y of an element -> s_1 ... s_4, their sum, the sixteen
                    entries of [k], the nodal load of the text's heat source                                            (Eqs (2.49), (2.39))
     ht2-conn   §3  two global nodes I, J of the 2 × 2 mesh -> the elements that hold both and K_IJ                       (the connectivity table, Eq. (2.53))
     ht2-solve  §4  the text's plate with q_h, k and the temperature of its two cold edges changed -> T_2, T_3, T_5,
                    T_6 and the heat that leaves through the held nodes                                                  (Eqs (2.53) to (2.55))
     ht2-post   §5  a point of the plate -> its element, local coordinates, N_1 ... N_4, T and the flux there             (the three steps of §5)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the
   text's plate, 1 m square, a 2 × 2 mesh (a = b = 0.5 m), top and left edges held, right and bottom edges insulated;
   in §3 and §5 also k = 300 W/(m K), q_h = 600 W/m³ and 0 °C on the held edges. ht2-solve and ht2-post assemble and
   solve the nine equations in the browser. src/tools/functest_mini.cjs checks the numbers against the notes (200,
   −50, −100, −50 and 37.5; K_55 = 800, K_25 = −100; 0.482, 0.621, 0.386; 0.266 °C at (0.3, 0.2); −70.7 and +70.7 W/m²)
   and against the formulas written out in the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, CONN = [[1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 8, 7], [5, 6, 9, 8]], HELD = [1, 4, 7, 8, 9], FREE = [2, 3, 5, 6];
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function svals(a, b, kx, ky) { return [b * kx / (3 * a) + a * ky / (3 * b), -b * kx / (3 * a) + a * ky / (6 * b), -b * kx / (6 * a) - a * ky / (6 * b), b * kx / (6 * a) - a * ky / (3 * b)]; }
  function kmat(s) { return [[s[0], s[1], s[2], s[3]], [s[1], s[0], s[3], s[2]], [s[2], s[3], s[0], s[1]], [s[3], s[2], s[1], s[0]]]; }
  function grid(g, k, gx, gy, cw, ch, d, lab) {
    var n = k.length, i, j;
    for (i = 0; i <= n; i++) { g.line(gx, gy + i * ch, gx + n * cw, gy + i * ch, "mut"); g.line(gx + i * cw, gy, gx + i * cw, gy + n * ch, "mut"); }
    for (i = 0; i < n; i++) { if (lab) g.text(gx + (i + 0.5) * cw, gy - 8, lab[i], "mu sm", "m"); for (j = 0; j < n; j++) g.text(gx + (j + 0.5) * cw, gy + (i + 0.5) * ch + 4, sg(k[i][j], d), "sm", "m"); }
  }
  /* the plate of the text on its 2 × 2 mesh: assemble, move the held temperatures to the right, solve the 4 × 4 system */
  function plate(qh, k, Tb) {
    var a = 0.5, ke = kmat(svals(a, a, k, k)), K = [], F = [], T = [], i, j, e, f, t, A = [], B = [];
    for (i = 0; i < 9; i++) { K.push([0, 0, 0, 0, 0, 0, 0, 0, 0]); F.push(0); T.push(0); }
    CONN.forEach(function (c) { for (i = 0; i < 4; i++) { F[c[i] - 1] += qh * a * a / 4; for (j = 0; j < 4; j++) K[c[i] - 1][c[j] - 1] += ke[i][j]; } });
    HELD.forEach(function (n) { T[n - 1] = Tb; });
    for (i = 0; i < 4; i++) { A.push(FREE.map(function (n) { return K[FREE[i] - 1][n - 1]; })); f = F[FREE[i] - 1]; HELD.forEach(function (n) { f -= K[FREE[i] - 1][n - 1] * Tb; }); B.push(f); }
    for (i = 0; i < 4; i++) for (j = i + 1; j < 4; j++) { f = A[j][i] / A[i][i]; for (t = i; t < 4; t++) A[j][t] -= f * A[i][t]; B[j] -= f * B[i]; }
    for (i = 3; i >= 0; i--) { f = B[i]; for (t = i + 1; t < 4; t++) f -= A[i][t] * T[FREE[t] - 1]; T[FREE[i] - 1] = f / A[i][i]; }
    var out = 0; HELD.forEach(function (n) { var v = -F[n - 1]; for (j = 0; j < 9; j++) v += K[n - 1][j] * T[j]; out -= v; });   /* heat leaving through the held nodes */
    return { K: K, F: F, T: T, out: out };
  }
  function mesh(g, x0, y0, S) {
    var i; g.rect(x0, y0, S, S, "conc"); g.line(x0 + S / 2, y0, x0 + S / 2, y0 + S, "mut"); g.line(x0, y0 + S / 2, x0 + S, y0 + S / 2, "mut");
    g.line(x0, y0, x0 + S, y0, "acc"); g.line(x0, y0, x0, y0 + S, "acc");
    return function (n) { i = n - 1; return [x0 + S / 2 * (i % 3), y0 + S - S / 2 * Math.floor(i / 3)]; };
  }

  /* ------------------------------------------------------------------ §2: the element matrix */
  RZMini.add("ht2-k", {
    title: ["The element matrix in four numbers", "Matrix element dalam empat nombor"],
    lead: ["One rectangular element a × b with conductivities k<sub>x</sub> and k<sub>y</sub>. Change them and read s<sub>1</sub> … s<sub>4</sub>; the last tile is the nodal load of the text’s source, q<sub>h</sub> = 600 W/m³.",
           "Satu element segi empat tepat a × b dengan conductivity k<sub>x</sub> dan k<sub>y</sub>. Ubah nilainya dan baca s<sub>1</sub> … s<sub>4</sub>; kotak terakhir ialah nodal load bagi source dalam teks, q<sub>h</sub> = 600 W/m³."],
    state: { a: 0.5, b: 0.5, kx: 300, ky: 300 },
    controls: [
      { k: "a", type: "range", label: ["Side a (along x)", "Sisi a (arah x)"], min: 0.25, max: 2, step: 0.25, unit: "m", d: 2 },
      { k: "b", type: "range", label: ["Side b (along y)", "Sisi b (arah y)"], min: 0.25, max: 2, step: 0.25, unit: "m", d: 2 },
      { k: "kx", type: "range", label: ["Conductivity k<sub>x</sub>", "Conductivity k<sub>x</sub>"], min: 50, max: 600, step: 50, unit: "W/(m K)" },
      { k: "ky", type: "range", label: ["Conductivity k<sub>y</sub>", "Conductivity k<sub>y</sub>"], min: 50, max: 600, step: 50, unit: "W/(m K)" }
    ],
    calc: function (s) { var v = svals(s.a, s.b, s.kx, s.ky); return { s: v, k: kmat(v), sum: v[0] + v[1] + v[2] + v[3], q: 600 * s.a * s.b / 4 }; },
    out: function (s, r) {
      return [
        { sym: "s<sub>1</sub> · s<sub>2</sub>", v: sg(r.s[0], 1) + " · " + sg(r.s[1], 1), unit: "W/(m K)", sub: ["a node with itself · with its neighbour along x", "satu node dengan dirinya · dengan jirannya dalam arah x"] },
        { sym: "s<sub>3</sub> · s<sub>4</sub>", v: sg(r.s[2], 1) + " · " + sg(r.s[3], 1), unit: "W/(m K)", sub: ["with the opposite corner · with its neighbour along y", "dengan bucu bertentangan · dengan jirannya dalam arah y"] },
        { sym: "s<sub>1</sub> + s<sub>2</sub> + s<sub>3</sub> + s<sub>4</sub>", v: sg(r.sum, 1), tone: "good", sub: ["every row of [k] adds to zero", "setiap baris [k] berjumlah sifar"] },
        { sym: "q<sub>i</sub> = q<sub>h</sub>ab/4", v: r.q, d: 2, unit: "W/m", sub: ["a quarter of the source to each node", "satu perempat source bagi setiap node"] }
      ];
    },
    height: function (W) { return 188; },
    draw: function (g, s, r, W, H) {
      var cw = Math.min(60, (W - 118) / 4), ch = 32, gx = W - 4 * cw - 10, gy = 30, mx = 14, mw = gx - 34, sc = Math.min(mw, 62) / Math.max(s.a, s.b), ew = sc * s.a, eh = sc * s.b, ex = mx + (mw - ew) / 2, ey = 96 - eh / 2;
      g.rect(gx, gy, cw, ch, "block"); g.rect(gx + cw, gy + ch, cw, ch, "block"); g.rect(gx + 2 * cw, gy + 2 * ch, cw, ch, "block"); g.rect(gx + 3 * cw, gy + 3 * ch, cw, ch, "block");
      grid(g, r.k, gx, gy, cw, ch, 1, ["T₁", "T₂", "T₃", "T₄"]); g.text(gx + 2 * cw, H - 8, "[k], W/(m K)", "mu sm", "m");
      g.rect(ex, ey, ew, eh, "mdiag"); g.circle(ex, ey + eh, 3.5, "ring"); g.circle(ex + ew, ey + eh, 3.5, "ring"); g.circle(ex + ew, ey, 3.5, "ring"); g.circle(ex, ey, 3.5, "ring");
      g.text(ex - 6, ey + eh + 14, "1", "mu sm", "e"); g.text(ex + ew + 6, ey + eh + 14, "2", "mu sm"); g.text(ex + ew + 6, ey - 4, "3", "mu sm"); g.text(ex - 6, ey - 4, "4", "mu sm", "e");
      g.text(mx + mw / 2, H - 8, fx(s.a, 2) + " × " + fx(s.b, 2) + " m", "mu sm", "m");
    },
    note: function (s, r) {
      var sq = s.a === s.b && s.kx === s.ky;
      return [sq ? "A square element of an isotropic material: s<sub>1</sub> = 2k/3, s<sub>2</sub> = s<sub>4</sub> = −k/6 and s<sub>3</sub> = −k/3, whatever its size" + (s.kx === 300 ? ". With k = 300 these are the 200, −50, −100, −50 of (2.51), and the load is 37.5 as in (2.52)." : ".")
                 : "The four numbers fill the whole matrix: s<sub>1</sub> on the diagonal, s<sub>2</sub> between the two nodes of a side along x, s<sub>4</sub> along y, s<sub>3</sub> across the diagonal. " + (r.s[1] > 0 || r.s[3] > 0 ? "One coupling is positive here: the element is long and thin (or much more conductive one way), which a good mesh avoids." : "Stretching the element or the conductivity changes how the heat is shared between x and y, never the sum of a row."),
              sq ? "Element segi empat sama bagi bahan isotropic: s<sub>1</sub> = 2k/3, s<sub>2</sub> = s<sub>4</sub> = −k/6 dan s<sub>3</sub> = −k/3, walau apa pun saiznya" + (s.kx === 300 ? ". Dengan k = 300, inilah 200, −50, −100, −50 dalam (2.51), dan load-nya 37.5 seperti dalam (2.52)." : ".")
                 : "Empat nombor itu mengisi seluruh matrix: s<sub>1</sub> pada pepenjuru, s<sub>2</sub> di antara dua node bagi sisi dalam arah x, s<sub>4</sub> dalam arah y, s<sub>3</sub> merentasi pepenjuru. " + (r.s[1] > 0 || r.s[3] > 0 ? "Satu gandingan positif di sini: element itu panjang dan nipis (atau jauh lebih conductive dalam satu arah), yang dielakkan oleh mesh yang baik." : "Meregangkan element atau mengubah conductivity mengubah cara haba dikongsi antara x dan y, tetapi tidak pernah mengubah jumlah satu baris.")];
    }
  });

  /* ------------------------------------------------------------------ §3: the connectivity table at work */
  var KE = kmat(svals(0.5, 0.5, 300, 300));
  RZMini.add("ht2-conn", {
    title: ["Which elements meet in K<sub>IJ</sub>?", "Element manakah yang bertemu dalam K<sub>IJ</sub>?"],
    lead: ["The text’s 2 × 2 mesh and its connectivity table, with [k] of (2.51). Choose two global nodes I and J: every element that holds both adds one entry to K<sub>IJ</sub>.",
           "Mesh 2 × 2 dalam teks dan connectivity table-nya, dengan [k] daripada (2.51). Pilih dua node global I dan J: setiap element yang mengandungi kedua-duanya menambah satu entri kepada K<sub>IJ</sub>."],
    state: { I: 2, J: 5 },
    controls: [
      { k: "I", type: "range", label: ["Global node I", "Node global I"], min: 1, max: 9, step: 1 },
      { k: "J", type: "range", label: ["Global node J", "Node global J"], min: 1, max: 9, step: 1 }
    ],
    calc: function (s) {
      var els = [], parts = [], K = 0;
      CONN.forEach(function (c, e) { var i = c.indexOf(s.I), j = c.indexOf(s.J); if (i >= 0 && j >= 0) { els.push(e + 1); parts.push({ e: e + 1, i: i + 1, j: j + 1, v: KE[i][j] }); K += KE[i][j]; } });
      return { els: els, parts: parts, K: K };
    },
    out: function (s, r) {
      return [
        { sym: ["Elements that hold both nodes", "Element yang mengandungi kedua-dua node"], v: r.els.length ? r.els.join(" · ") : ["none", "tiada"], sub: [r.els.length + " of 4", r.els.length + " daripada 4"] },
        { sym: "K<sub>" + s.I + s.J + "</sub>", v: sg(r.K, 0), unit: "W/(m K)", tone: r.els.length ? "" : "good", sub: r.els.length ? r.parts.map(function (p) { return "k<sup>" + p.e + "</sup><sub>" + p.i + p.j + "</sub>"; }).join(" + ") + " = " + r.parts.map(function (p) { return sg(p.v, 0); }).join(" + ").replace(/\+ −/g, "− ") : ["no element joins them: a zero of the sparse [K]", "tiada element yang menyambungkannya: satu sifar dalam [K] yang sparse"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var S = 132, x0 = (W - S) / 2, y0 = 22, N = mesh(g, x0, y0, S), n, p, e, c;
      r.els.forEach(function (el) { c = CONN[el - 1]; p = N(c[3]); g.rect(p[0], p[1], S / 2, S / 2, "mdiag"); });
      for (e = 0; e < 4; e++) { p = N(CONN[e][0]); g.text(p[0] + S / 4, p[1] - S / 4 + 4, "e" + (e + 1), "mu sm", "m"); }
      for (n = 1; n <= 9; n++) { p = N(n); g.circle(p[0], p[1], n === s.I || n === s.J ? 6 : 3.5, n === s.I || n === s.J ? "dotgold" : "ring"); g.text(p[0] + ((n - 1) % 3 === 2 ? 10 : -10), p[1] + (n > 6 ? -8 : 15), String(n), n === s.I || n === s.J ? "ac" : "mu sm", (n - 1) % 3 === 2 ? "s" : "e"); }
      g.text(W / 2, H - 6, g.L(["shaded: the elements that hold both nodes", "berlorek: element yang mengandungi kedua-dua node"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!r.els.length) return ["Nodes " + s.I + " and " + s.J + " share no element, so nothing is ever added to K<sub>" + s.I + s.J + "</sub>: it stays zero. Most of a large [K] is made of such zeros, which is why the system is cheap to solve.",
                                 "Node " + s.I + " dan " + s.J + " tidak berkongsi mana-mana element, jadi tiada apa yang ditambah kepada K<sub>" + s.I + s.J + "</sub>: ia kekal sifar. Sebahagian besar [K] yang besar terdiri daripada sifar sebegini, sebab itulah sistem ini murah untuk diselesaikan."];
      return s.I === s.J
        ? ["A diagonal entry: each of the " + r.els.length + " element" + (r.els.length > 1 ? "s" : "") + " at node " + s.I + " adds its s<sub>1</sub> = 200, so K<sub>" + s.I + s.I + "</sub> = " + fx(r.K, 0) + ". The centre node belongs to four elements (800), a side node to two (400), a corner to one (200).",
           "Entri pepenjuru: setiap satu daripada " + r.els.length + " element pada node " + s.I + " menambah s<sub>1</sub> = 200, jadi K<sub>" + s.I + s.I + "</sub> = " + fx(r.K, 0) + ". Node tengah dimiliki empat element (800), node sisi dua (400), node bucu satu (200)."]
        : ["Each shared element contributes the entry of its own [k] at the local numbers the two nodes have in that element, and the local numbers differ from element to element: that is what the connectivity table records" + (r.els.length === 2 ? ". Two elements share this side, so two entries add." : "."),
           "Setiap element yang dikongsi menyumbang entri [k] miliknya pada nombor local yang dimiliki dua node itu dalam element tersebut, dan nombor local berbeza dari satu element ke element lain: itulah yang direkodkan oleh connectivity table" + (r.els.length === 2 ? ". Dua element berkongsi sisi ini, jadi dua entri dijumlahkan." : ".")];
    }
  });

  /* ------------------------------------------------------------------ §4: the plate of the text, solved */
  RZMini.add("ht2-solve", {
    title: ["The text’s plate, solved again with your numbers", "Plat dalam teks, diselesaikan semula dengan nombor anda"],
    lead: ["The 1 m plate on its 2 × 2 mesh, assembled and solved here: top and left edges held at T̄, right and bottom edges insulated. Change the source, the conductivity and T̄.",
           "Plat 1 m dengan mesh 2 × 2, di-assemble dan diselesaikan di sini: tepi atas dan kiri dikekalkan pada T̄, tepi kanan dan bawah insulated. Ubah source, conductivity dan T̄."],
    state: { qh: 600, k: 300, Tb: 0 },
    controls: [
      { k: "qh", type: "range", label: ["Heat source q<sub>h</sub>", "Heat source q<sub>h</sub>"], min: 0, max: 1200, step: 100, unit: "W/m³" },
      { k: "k", type: "range", label: ["Conductivity k", "Conductivity k"], min: 100, max: 600, step: 50, unit: "W/(m K)" },
      { k: "Tb", type: "range", label: ["Held temperature T̄", "Temperature yang ditetapkan T̄"], min: 0, max: 50, step: 5, unit: "°C" }
    ],
    calc: function (s) { return plate(s.qh, s.k, s.Tb); },
    out: function (s, r) {
      return [
        { sym: "T<sub>2</sub> = T<sub>6</sub>", v: r.T[1], d: 3, unit: "°C", sub: ["the two insulated mid-sides", "dua titik tengah sisi yang insulated"] },
        { sym: "T<sub>3</sub>", v: r.T[2], d: 3, unit: "°C", sub: ["the insulated corner: the hottest", "bucu insulated: yang paling panas"] },
        { sym: "T<sub>5</sub>", v: r.T[4], d: 3, unit: "°C", sub: ["the centre", "titik tengah"] },
        { sym: ["Heat out at the held nodes", "Haba keluar di node yang ditetapkan"], v: r.out, d: 1, unit: "W/m", tone: "good", sub: ["= q<sub>h</sub> × 1 m²: all that is generated", "= q<sub>h</sub> × 1 m²: semua yang dijana"] }
      ];
    },
    height: function (W) { return 206; },
    draw: function (g, s, r, W, H) {
      var S = 136, x0 = (W - S) / 2, y0 = 24, N = mesh(g, x0, y0, S), n, p, held;
      for (n = 1; n <= 9; n++) { p = N(n); held = HELD.indexOf(n) >= 0; g.circle(p[0], p[1], held ? 3.5 : 5, held ? "ring" : "dotgold"); g.text(p[0] + ((n - 1) % 3 === 0 ? -8 : (n - 1) % 3 === 2 ? 8 : 0), p[1] + ((n - 1) % 3 === 1 ? (n > 6 ? -9 : 17) : 4), fx(r.T[n - 1], held ? (s.Tb ? 0 : 0) : 3), held ? "mu sm" : "num", (n - 1) % 3 === 0 ? "e" : (n - 1) % 3 === 2 ? "s" : "m"); }
      g.text(W / 2, H - 6, g.L(["nodal temperatures, °C · coloured edges: held at T̄", "nodal temperature, °C · tepi berwarna: pada T̄"]), "mu sm", "m");
    },
    note: function (s, r) {
      if (!s.qh) return ["With no source nothing drives the heat: every node sits at the held temperature, T̄ = " + fx(s.Tb, 0) + " °C, and no heat leaves.", "Tanpa source, tiada apa yang menggerakkan haba: setiap node berada pada temperature yang ditetapkan, T̄ = " + fx(s.Tb, 0) + " °C, dan tiada haba yang keluar."];
      return ["Five temperatures are known, so four equations remain, for T<sub>2</sub>, T<sub>3</sub>, T<sub>5</sub> and T<sub>6</sub>. " + (s.Tb ? "With T̄ ≠ 0 the columns of the held nodes, times T̄, move to the right-hand side; because every row of [K] adds to zero, all the free temperatures simply rise by T̄ = " + fx(s.Tb, 0) + " °C." : "The rise above the edges goes with q<sub>h</sub>/k: double the source or halve the conductivity and it doubles.") + (s.qh === 600 && s.k === 300 && !s.Tb ? " These are the 0.482, 0.621 and 0.386 °C of (2.55)." : "") + " The struck rows then return the heat that leaves, which equals all that is generated.",
              "Lima temperature diketahui, jadi tinggal empat persamaan, bagi T<sub>2</sub>, T<sub>3</sub>, T<sub>5</sub> dan T<sub>6</sub>. " + (s.Tb ? "Dengan T̄ ≠ 0, lajur bagi node yang ditetapkan, didarab dengan T̄, berpindah ke sebelah kanan; kerana setiap baris [K] berjumlah sifar, semua temperature bebas hanya naik sebanyak T̄ = " + fx(s.Tb, 0) + " °C." : "Kenaikan di atas temperature tepi berkadaran dengan q<sub>h</sub>/k: gandakan source atau separuhkan conductivity dan ia menjadi dua kali ganda.") + (s.qh === 600 && s.k === 300 && !s.Tb ? " Inilah 0.482, 0.621 dan 0.386 °C dalam (2.55)." : "") + " Baris yang dibuang kemudian memulangkan haba yang keluar, yang sama dengan semua yang dijana."];
    }
  });

  /* ------------------------------------------------------------------ §5: post-processing at a point */
  var PT = plate(600, 300, 0).T;
  RZMini.add("ht2-post", {
    title: ["Temperature and flux at a point", "Temperature dan flux pada satu titik"],
    lead: ["The solved plate of the text (0.482, 0.621, 0.386 °C at the free nodes). Move the point: find its element, subtract the element’s origin, and interpolate with the four shape functions.",
           "Plat dalam teks yang telah diselesaikan (0.482, 0.621, 0.386 °C pada node bebas). Gerakkan titik: cari element-nya, tolak origin element itu, dan interpolate dengan empat shape function."],
    state: { x: 0.3, y: 0.2 },
    controls: [
      { k: "x", type: "range", label: ["x", "x"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 },
      { k: "y", type: "range", label: ["y", "y"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 }
    ],
    calc: function (s) {
      var a = 0.5, ix = s.x > 0.5 ? 1 : 0, iy = s.y > 0.5 ? 1 : 0;   /* a point on a shared side is given to the lower or left element */
      var e = 2 * iy + ix, c = CONN[e], xl = s.x - a * ix, yl = s.y - a * iy, N = [(a - xl) * (a - yl), xl * (a - yl), xl * yl, yl * (a - xl)].map(function (v) { return v / (a * a); }), Te = c.map(function (n) { return PT[n - 1]; }), T = 0, i;
      for (i = 0; i < 4; i++) T += N[i] * Te[i];
      var gx = (-(a - yl) * Te[0] + (a - yl) * Te[1] + yl * Te[2] - yl * Te[3]) / (a * a), gy = (-(a - xl) * Te[0] - xl * Te[1] + xl * Te[2] + (a - xl) * Te[3]) / (a * a);
      return { e: e + 1, c: c, xl: xl, yl: yl, N: N, T: T, qx: -300 * gx, qy: -300 * gy, ix: ix, iy: iy };
    },
    out: function (s, r) {
      return [
        { sym: ["Element · local (x, y)", "Element · (x, y) local"], v: r.e + " · (" + fx(r.xl, 2) + ", " + fx(r.yl, 2) + ")", unit: "m", sub: ["nodes " + r.c.join(", ") + " in local order", "node " + r.c.join(", ") + " mengikut susunan local"] },
        { sym: "N<sub>1</sub> · N<sub>2</sub> · N<sub>3</sub> · N<sub>4</sub>", v: r.N.map(function (v) { return fx(v, 2); }).join(" · "), sub: ["they add to 1", "berjumlah 1"] },
        { sym: "T", v: r.T, d: 3, unit: "°C", sub: "{N}{T̂<sup>e</sup>}<sup>T</sup>" },
        { sym: "q<sub>x</sub> · q<sub>y</sub>", v: sg(r.qx, 1) + " · " + sg(r.qy, 1), unit: "W/m²", sub: ["−k × the gradient in this element", "−k × gradient dalam element ini"] }
      ];
    },
    height: function (W) { return 190; },
    draw: function (g, s, r, W, H) {
      var S = 136, x0 = (W - S) / 2, y0 = 22, N = mesh(g, x0, y0, S), n, p, px = x0 + S * s.x, py = y0 + S - S * s.y, L = Math.min(40, 40 * Math.sqrt(r.qx * r.qx + r.qy * r.qy) / 320), ang = Math.atan2(-r.qy, r.qx), ex, ey;
      p = N(r.c[3]); g.rect(p[0], p[1], S / 2, S / 2, "mdiag");
      for (n = 1; n <= 9; n++) { p = N(n); g.circle(p[0], p[1], 3.5, "ring"); g.text(p[0] + ((n - 1) % 3 === 2 ? 9 : -9), p[1] + (n > 6 ? -7 : 14), String(n), r.c.indexOf(n) >= 0 ? "ac" : "mu sm", (n - 1) % 3 === 2 ? "s" : "e"); }
      if (L > 4) { ex = px + L * Math.cos(ang); ey = py + L * Math.sin(ang); g.line(px, py, ex - 2 * Math.cos(ang), ey - 2 * Math.sin(ang), "gold thick"); g.poly([[ex - 8 * Math.cos(ang) + 4 * Math.sin(ang), ey - 8 * Math.sin(ang) - 4 * Math.cos(ang)], [ex, ey], [ex - 8 * Math.cos(ang) - 4 * Math.sin(ang), ey - 8 * Math.sin(ang) + 4 * Math.cos(ang)]], "gold thick"); }
      g.circle(px, py, 5, "dotgold");
      g.text(W / 2, H - 6, g.L(["shaded: the element of the point · arrow: the flux", "berlorek: element bagi titik itu · anak panah: flux"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["Element " + r.e + " starts at its local node 1, global node " + r.c[0] + ", so the local coordinates are the global ones minus (" + fx(0.5 * r.ix, 1) + ", " + fx(0.5 * r.iy, 1) + "). The same four shape functions of Part 1 then weight the element’s own four nodal temperatures." + (s.x === 0.3 && s.y === 0.2 ? " This is Activity 6: N = 0.24, 0.36, 0.24, 0.16 and T = 0.266 °C." : "") + " The flux arrow points from hot to cold: away from the insulated corner, towards the two held edges.",
              "Element " + r.e + " bermula pada node local 1, iaitu node global " + r.c[0] + ", jadi koordinat local ialah koordinat global tolak (" + fx(0.5 * r.ix, 1) + ", " + fx(0.5 * r.iy, 1) + "). Empat shape function yang sama daripada Part 1 kemudian menjadi weight bagi empat nodal temperature milik element itu." + (s.x === 0.3 && s.y === 0.2 ? " Inilah Aktiviti 6: N = 0.24, 0.36, 0.24, 0.16 dan T = 0.266 °C." : "") + " Anak panah flux menunjuk dari panas ke sejuk: menjauhi bucu insulated, menuju dua tepi yang ditetapkan."];
    }
  });
})();
