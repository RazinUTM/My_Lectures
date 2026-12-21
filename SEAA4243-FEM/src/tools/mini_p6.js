/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of the ANSYS demonstration (Week 14), in §1 to §5 and §7 of the notes (§6 is verification,
   validation and the marking of the project: no variable to move):
     an-load    §1  a line load q on an edge of length ℓ of a plate of thickness t -> the Pressure and the Force that
                    Mechanical asks for, and the check Pressure × (ℓ t) = Force                                        (the worked conversion of §1)
     an-plate   §2  the n × n linear mesh of the text's heat plate -> the corner temperature to predict, its
                    difference from the converged 0.5897 °C, the node count and the heat that leaves                    (the prediction table of §2)
     an-study   §3  an element order and a tolerance -> the mesh to report from the convergence table, its tip
                    deflection, its dofs                                                                               (the table and the rule of §3)
     an-wrong   §4  Poisson's ratio and the thickness entered -> plane strain ÷ plane stress against 1 − ν², the
                    factor of the thickness, the reaction that does not change                                         (wrong models (a) and (d) of §4)
                    The tip deflections are a table of the course solver (code/fe_plane_stress.py, eight-node Q8, 32 × 16,
                    plane stress and plane strain, ν = 0, 0.01 … 0.45, the steps of the slider), so the figure shows the
                    notes' own 0.1915 m, 0.1722 m and 0.899 (since 12 Dec 2026; before, a four-node solve gave 0.898)
     an-gate    §5  d/W of the plate with a hole and the peak a coarse run shows -> Peterson's K_t, the hand
                    estimate of the peak, run ÷ estimate against the factor-of-2 gate                                  (step 8 and the worked result of §5)
     an-func    §7  the depth of water, the thickness and a level y -> the Function to type, the pressure there,
                    the reaction ½ γ H² t to check                                                                     (the example of §7)
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Fixed and said on the page: the
   text's plate (1 m square, k = 300, q_h = 600, top and left edges at 0 °C) and the text's cantilever (4 m × 2 m,
   t = 0.01 m, E = 200 × 10⁶ N/m², Q_y = −5000 N/m). an-plate assembles and solves the plate in the browser; an-study
   solves the four-node meshes here (band storage) and takes the eight-node deflections from the table of the notes;
   an-wrong reads the eight-node table Q8W below. src/tools/functest_mini.cjs checks the numbers against
   the notes (−500 kPa, −10 000 N; 0.6214, 0.5968, 0.5898, +5.4%, +0.02%; 5.57%, 1.12%, 0.35%, 8 × 4 at 1%; 0.1306 …
   0.1886; 0.1915, 0.1722, 0.899, 0.891, a factor of 100; 2.35, 33.4 MPa, −0.4%; 49.05 kPa, 122.6 kN) and against formulas written out in
   the test. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx, HEAT = {}, CANT = {};
  function sg(v, d) { var t = fx(Math.abs(v), d); return (v < 0 && +t !== 0 ? "−" : "") + t; }
  function pm(v, d) { var t = fx(Math.abs(v), d); return (+t === 0 ? "" : v < 0 ? "−" : "+") + t; }
  /* thousands kept together by a no-break space */
  function th(v, d) { var t = fx(Math.abs(v), d || 0), p = t.split("."); return (v < 0 && +t !== 0 ? "−" : "") + p[0].replace(/\B(?=(\d{3})+$)/g, " ") + (p[1] ? "." + p[1] : ""); }
  function arrow(g, x0, y0, x1, y1, cls) {
    var dx = x1 - x0, dy = y1 - y0, L = Math.sqrt(dx * dx + dy * dy); if (L < 3) return; dx /= L; dy /= L;
    g.line(x0, y0, x1 - 2 * dx, y1 - 2 * dy, cls || "acc"); g.poly([[x1 - 7 * dx + 3.5 * dy, y1 - 7 * dy - 3.5 * dx], [x1, y1], [x1 - 7 * dx - 3.5 * dy, y1 - 7 * dy + 3.5 * dx]], cls || "acc");
  }

  /* ---- the text's heat plate on n × n four-node elements: assemble, strike the held nodes, solve ---- */
  function heat(n) {
    if (HEAT[n]) return HEAT[n];
    var a = 1 / n, kx = 300, s1 = 2 * kx / 3, s2 = -kx / 6, s3 = -kx / 3, ke = [[s1, s2, s3, s2], [s2, s1, s2, s3], [s3, s2, s1, s2], [s2, s3, s2, s1]],
      col = n + 1, nn = col * col, free = [], K = [], Fg = new Float64Array(nn), T = new Float64Array(nn), A = [], F, i, j, p, q, ex, ey, f, m, out = 0;
    for (i = 0; i < nn; i++) { K.push(new Float64Array(nn)); if (i % col !== 0 && Math.floor(i / col) !== n) free.push(i); }      /* left edge and top edge held at 0 °C */
    for (ey = 0; ey < n; ey++) for (ex = 0; ex < n; ex++) { var n1 = ey * col + ex, c = [n1, n1 + 1, n1 + col + 1, n1 + col]; for (p = 0; p < 4; p++) { Fg[c[p]] += 600 * a * a / 4; for (q = 0; q < 4; q++) K[c[p]][c[q]] += ke[p][q]; } }
    m = free.length; F = new Float64Array(m);
    for (i = 0; i < m; i++) { var row = new Float64Array(m); for (j = 0; j < m; j++) row[j] = K[free[i]][free[j]]; A.push(row); F[i] = Fg[free[i]]; }
    for (i = 0; i < m; i++) { var Ai = A[i], piv = Ai[i]; for (j = i + 1; j < m; j++) { f = A[j][i] / piv; if (f) { var Aj = A[j]; for (p = i; p < m; p++) Aj[p] -= f * Ai[p]; F[j] -= f * F[i]; } } }
    for (i = m - 1; i >= 0; i--) { f = F[i]; for (p = i + 1; p < m; p++) f -= A[i][p] * T[free[p]]; T[free[i]] = f / A[i][i]; }
    for (i = 0; i < nn; i++) if (i % col === 0 || Math.floor(i / col) === n) { f = -Fg[i]; for (j = 0; j < nn; j++) f += K[i][j] * T[j]; out -= f; }      /* the struck rows: heat removed at the held nodes */
    return (HEAT[n] = { n: n, corner: T[n], mid: T[n / 2], out: out, nodes: nn });
  }

  /* ---- the text's cantilever on nx × ny four-node elements (as in mini_p5.js), with ν, plane strain and t open ---- */
  function bmat(x, y, a, b) {
    var dx = [-(b - y), b - y, y, -y], dy = [-(a - x), -x, x, a - x], B = [[], [], []], i;
    for (i = 0; i < 4; i++) { B[0][2 * i] = dx[i] / (a * b); B[0][2 * i + 1] = 0; B[1][2 * i] = 0; B[1][2 * i + 1] = dy[i] / (a * b); B[2][2 * i] = dy[i] / (a * b); B[2][2 * i + 1] = dx[i] / (a * b); }
    return B;
  }
  function emat(E, nu, strain) {
    var f;
    if (strain) { f = E / ((1 + nu) * (1 - 2 * nu)); return [[f * (1 - nu), f * nu, 0], [f * nu, f * (1 - nu), 0], [0, 0, f * (1 - 2 * nu) / 2]]; }
    f = E / (1 - nu * nu); return [[f, f * nu, 0], [f * nu, f, 0], [0, 0, f * (1 - nu) / 2]];
  }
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
  /* returns the tip deflection (top right node, m, downward negative) */
  function cant(nx, ny, nu, strain) {
    var key = nx + "x" + ny + "|" + Math.round(nu * 100) + "|" + (strain ? 1 : 0); if (CANT[key] !== undefined) return CANT[key];
    var Lx = 4, Ly = 2, t = 0.01, Qy = -5000, D = emat(200e6, nu, strain), a = Lx / nx, b = Ly / ny, col = ny + 1, nd = 2 * (nx + 1) * col, off = 2 * col, m = nd - off, hb = 2 * col + 4, ke = q4k(a, b, D, t), A = [], F = new Float64Array(m), U = new Float64Array(nd), i, j, p, q, ex, ey, f, lim;
    for (i = 0; i < m; i++) A.push(new Float64Array(hb));
    function nid(ix, iy) { return ix * col + iy; }
    for (ex = 0; ex < nx; ex++) for (ey = 0; ey < ny; ey++) {
      var ns = [nid(ex, ey), nid(ex + 1, ey), nid(ex + 1, ey + 1), nid(ex, ey + 1)], d = [];
      ns.forEach(function (n) { d.push(2 * n - off, 2 * n + 1 - off); });
      for (p = 0; p < 8; p++) if (d[p] >= 0) for (q = 0; q < 8; q++) if (d[q] >= d[p]) A[d[p]][d[q] - d[p]] += ke[p][q];
      if (ex === nx - 1) { F[d[3]] += Qy * b / 2; F[d[5]] += Qy * b / 2; }
    }
    for (i = 0; i < m; i++) { var Ai = A[i], piv = Ai[0]; lim = Math.min(hb, m - i); for (j = 1; j < lim; j++) { f = Ai[j] / piv; if (f) { var Aj = A[i + j]; for (p = j; p < lim; p++) Aj[p - j] -= f * Ai[p]; F[i + j] -= f * F[i]; } } }
    for (i = m - 1; i >= 0; i--) { f = F[i]; lim = Math.min(hb, m - i); for (j = 1; j < lim; j++) f -= A[i][j] * U[off + i + j]; U[off + i] = f / A[i][0]; }
    return (CANT[key] = U[2 * nid(nx, ny) + 1]);
  }

  /* ------------------------------------------------------------------ §1: from a line load to Pressure and Force */
  RZMini.add("an-load", {
    title: ["From the text’s line load to the dialog", "Dari line load dalam teks ke kotak dialog"],
    lead: ["The text gives a load per metre of edge, q. Mechanical asks for a Pressure or for a total Force. Change q, the length ℓ of the loaded edge and the thickness t, and read both.",
           "Teks memberi load bagi setiap meter tepi, q. Mechanical meminta Pressure atau jumlah Force. Ubah q, panjang ℓ tepi yang dibebankan dan ketebalan t, kemudian baca kedua-duanya."],
    state: { q: -5, l: 2, t: 0.01 },
    controls: [
      { k: "q", type: "range", label: ["Line load on the edge, q", "Line load pada tepi, q"], min: -20, max: 20, step: 0.5, unit: "kN/m", d: 1 },
      { k: "l", type: "range", label: ["Length of the loaded edge, ℓ", "Panjang tepi yang dibebankan, ℓ"], min: 0.5, max: 6, step: 0.5, unit: "m", d: 1 },
      { k: "t", type: "range", label: ["Thickness t", "Ketebalan t"], min: 0.005, max: 0.05, step: 0.005, unit: "m", d: 3 }
    ],
    calc: function (s) { var p = s.q / s.t, F = s.q * s.l * 1000, A = s.l * s.t; return { p: p, F: F, A: A, chk: p * 1000 * A, slip: s.q * 1000 * A }; },
    out: function (s, r) {
      return [
        { sym: "Pressure = q / t", v: th(r.p, Math.abs(r.p - Math.round(r.p)) < 1e-6 ? 0 : 1), unit: "kPa", sub: ["Define By: Components, Y", "Define By: Components, Y"] },
        { sym: "Force = q × ℓ", v: th(r.F), unit: "N", sub: ["the total on the edge", "jumlah pada tepi"] },
        { sym: ["Check: Pressure × (ℓ t)", "Semak: Pressure × (ℓ t)"], v: th(r.chk), unit: "N", tone: "good", sub: ["edge area ℓ t = " + fx(r.A, 4) + " m²", "luas tepi ℓ t = " + fx(r.A, 4) + " m²"] }
      ];
    },
    height: function (W) { return 176; },
    draw: function (g, s, r, W, H) {
      var x0 = 26, x1 = W - 124, h = 40 + 14 * s.l, top = 84 - h / 2, i, n = 5, ax = x1 + 16, y, dir = s.q < 0 ? 1 : -1;
      g.rect(x0, top, x1 - x0, h, "conc"); g.line(x1, top, x1, top + h, "acc");
      g.text((x0 + x1) / 2, 88, g.L(["plate", "plat"]), "mu sm", "m"); g.text((x0 + x1) / 2, top + h + 15, "t = " + fx(s.t, 3) + " m", "mu sm", "m");
      if (s.q !== 0) { for (i = 0; i < n; i++) { y = top + h * (i + 0.5) / n; arrow(g, ax, y - 7 * dir, ax, y + 7 * dir); } g.text(ax, top - 7, "q = " + sg(s.q, 1) + " kN/m", "ac sm", "m"); }
      g.dim(x1 + 38, top, x1 + 38, top + h, "ℓ = " + fx(s.l, 1) + " m");
    },
    note: function (s, r) {
      return ["q already contains the thickness: it is a force per metre of edge. As a total it is Force = q × ℓ; spread over the edge area ℓ × t it is Pressure = q / t; the two are the same load, so Pressure × (ℓ t) returns the Force. For the cantilever, ℓ is the depth H = 2 m of the right edge. If q is typed into the Pressure field as it stands, " + sg(s.q, 1) + " kPa, the edge carries only " + th(r.slip) + " N: " + fx(1 / s.t, 0) + " times too little.",
              "q sudah mengandungi ketebalan: ia ialah daya bagi setiap meter tepi. Sebagai jumlah, ia ialah Force = q × ℓ; diagihkan pada luas tepi ℓ × t, ia ialah Pressure = q / t; kedua-duanya load yang sama, jadi Pressure × (ℓ t) memberi semula Force. Bagi cantilever, ℓ ialah kedalaman H = 2 m tepi kanan. Jika q ditaip terus ke dalam ruang Pressure, " + sg(s.q, 1) + " kPa, tepi itu hanya membawa " + th(r.slip) + " N: " + fx(1 / s.t, 0) + " kali terlalu kecil."];
    }
  });

  /* ------------------------------------------------------------------ §2: the number to predict for the plate */
  var PM = ["2x2", "4x4", "8x8", "16x16"];
  RZMini.add("an-plate", {
    title: ["Predict the probe before Solve", "Ramal bacaan probe sebelum Solve"],
    lead: ["The heat plate of the text on an n × n linear mesh, solved here. Choose the mesh and read what the probe at the bottom-right corner must show.",
           "Plat haba dalam teks dengan mesh linear n × n, diselesaikan di sini. Pilih mesh dan baca nilai yang mesti ditunjukkan oleh probe di bucu kanan bawah."],
    state: { mesh: "2x2" },
    controls: [{ k: "mesh", type: "seg", label: ["Linear mesh", "Mesh linear"], opts: [["2x2", "2 × 2"], ["4x4", "4 × 4"], ["8x8", "8 × 8"], ["16x16", "16 × 16"]] }],
    calc: function (s) { var all = PM.map(function (k) { return heat(parseInt(k, 10)); }), cur = all[PM.indexOf(s.mesh)]; return { all: all, cur: cur, err: 100 * (cur.corner - 0.5897) / 0.5897 }; },
    out: function (s, r) {
      var c = r.cur;
      return [
        { sym: ["T at the corner", "T di bucu"], v: c.corner, d: 4, unit: "°C", sub: ["the probe must show this", "probe mesti menunjukkan nilai ini"] },
        { sym: ["From the converged 0.5897", "Daripada 0.5897 yang converge"], v: pm(r.err, Math.abs(r.err) >= 1 ? 1 : 2), unit: "%", sub: ["T at the mid-edges: " + fx(c.mid, 4) + " °C", "T di tengah tepi: " + fx(c.mid, 4) + " °C"] },
        { sym: ["Nodes · Element Size", "Node · Element Size"], v: c.nodes + " · " + (1 / c.n) + " m", sub: ["Mesh → Statistics", "Mesh → Statistics"] },
        { sym: ["Heat out, cold edges", "Haba keluar, tepi sejuk"], v: c.out, d: 1, unit: "W", tone: "good", sub: ["= Q A t = 600 W for t = 1 m", "= Q A t = 600 W bagi t = 1 m"] }
      ];
    },
    height: function (W) { return 184; },
    draw: function (g, s, r, W, H) {
      var x0 = 14, y0 = 24, S = 122, n = r.cur.n, i, cx0 = x0 + S + 48, cx1 = W - 14, yb = y0 + S, Y = function (v) { return yb - S * (v - 0.58) / 0.05; }, pts = [], x;
      g.rect(x0, y0, S, S, "conc");
      for (i = 1; i < n; i++) { g.line(x0 + S * i / n, y0, x0 + S * i / n, y0 + S, "mut"); g.line(x0, y0 + S * i / n, x0 + S, y0 + S * i / n, "mut"); }
      g.line(x0, y0, x0 + S, y0, "acc"); g.line(x0, y0, x0, y0 + S, "acc"); g.text(x0 + S / 2, y0 - 7, "0 °C", "ac sm", "m");
      g.circle(x0 + S, y0 + S, 5, "dotgold"); g.text(x0 + S + 4, y0 + S + 16, fx(r.cur.corner, 4), "sm", "e");
      g.line(cx0, yb, cx1, yb, "mut"); g.line(cx0, y0, cx0, yb, "mut"); g.line(cx0, Y(0.5897), cx1, Y(0.5897), "gold dash");
      g.text(cx0 - 5, Y(0.62) + 4, "0.62", "mu sm", "e"); g.text(cx0 - 5, Y(0.60) + 4, "0.60", "mu sm", "e");
      for (i = 0; i < 4; i++) { x = cx0 + (cx1 - cx0) * (i + 0.5) / 4; pts.push([x, Y(r.all[i].corner)]); g.text(x, yb + 15, String(r.all[i].n), PM[i] === s.mesh ? "ac" : "mu sm", "m"); }
      g.poly(pts, "acc");
      for (i = 0; i < 4; i++) g.circle(pts[i][0], pts[i][1], PM[i] === s.mesh ? 5 : 3.5, PM[i] === s.mesh ? "dotgold" : "ring");
      g.text(W / 2, H - 5, g.L(["right: corner T (°C) against n · dashed: 0.5897", "kanan: T bucu (°C) lawan n · putus-putus: 0.5897"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The prediction belongs to the mesh: 0.6214 °C is right for 9 nodes and wrong for 25, where the probe must show 0.5968. Read the node count in Mesh → Statistics before you compare. The corner value falls towards 0.5897 as the mesh is refined, while the heat that leaves through the two cold edges is 600 W per metre of thickness on every mesh: that balance checks the source and the boundary conditions, and says nothing about accuracy.",
              "Ramalan ini terikat pada mesh: 0.6214 °C betul bagi 9 node dan salah bagi 25 node, yang probe-nya mesti menunjukkan 0.5968. Baca bilangan node dalam Mesh → Statistics sebelum anda membandingkan. Nilai di bucu menurun ke arah 0.5897 apabila mesh di-refine, manakala haba yang keluar melalui dua tepi sejuk ialah 600 W bagi setiap meter ketebalan pada setiap mesh: imbangan itu menyemak source dan boundary condition, dan tidak memberitahu apa-apa tentang ketepatan."];
    }
  });

  /* ------------------------------------------------------------------ §3: which mesh to report */
  var QUAD = [["2 × 1", 13, 0.17796], ["4 × 2", 37, 0.18846], ["8 × 4", 121, 0.19059], ["16 × 8", 433, 0.19125]];      /* the table of the notes (course Q8 solver) */
  function study(order) {
    var rows = order === "quad" ? QUAD.map(function (q) { return { m: q[0], nodes: q[1], v: q[2] }; })
      : [[2, 1], [4, 2], [8, 4], [16, 8], [32, 16], [64, 32]].map(function (m) { return { m: m[0] + " × " + m[1], nodes: (m[0] + 1) * (m[1] + 1), v: -cant(m[0], m[1], 0.33, false) }; });
    rows.forEach(function (q, i) { q.dofs = 2 * q.nodes; q.chg = i ? 100 * (q.v - rows[i - 1].v) / q.v : null; });
    return rows;
  }
  function pick(rows, tol) { for (var i = 0; i < rows.length - 1; i++) if (rows[i + 1].chg < tol) return i; return -1; }
  RZMini.add("an-study", {
    title: ["Which mesh do you report?", "Mesh mana yang anda laporkan?"],
    lead: ["The mesh study of the cantilever as a convergence curve. Choose the element order and your tolerance; the figure applies the rule of this section.",
           "Kajian mesh cantilever sebagai lengkung convergence. Pilih element order dan toleransi anda; rajah ini menggunakan peraturan bahagian ini."],
    state: { order: "quad", tol: 1 },
    controls: [
      { k: "order", type: "seg", label: ["Element Order", "Element Order"], opts: [["quad", "Quadratic"], ["lin", "Linear"]] },
      { k: "tol", type: "range", label: ["Tolerance on the change", "Toleransi bagi perubahan"], min: 0.25, max: 6, step: 0.25, unit: "%", d: 2 }
    ],
    calc: function (s) {
      var rows = study(s.order), oth = study(s.order === "quad" ? "lin" : "quad"), i = pick(rows, s.tol), j = pick(oth, s.tol);
      return { rows: rows, oth: oth, i: i, j: j, cur: i < 0 ? null : rows[i], last: rows[rows.length - 1] };
    },
    out: function (s, r) {
      var c = r.cur, l = r.last;
      return [
        { sym: ["Mesh to report", "Mesh untuk dilaporkan"], v: c ? c.m : ["finer than " + l.m, "lebih halus daripada " + l.m], tone: c ? "good" : "bad",
          sub: c ? ["the next refinement moved v by " + fx(r.rows[r.i + 1].chg, 2) + "%", "refine seterusnya menggerakkan v sebanyak " + fx(r.rows[r.i + 1].chg, 2) + "%"] : ["the last change is still " + fx(l.chg, 2) + "%", "perubahan terakhir masih " + fx(l.chg, 2) + "%"] },
        { sym: ["|v<sub>tip</sub>| there", "|v<sub>tip</sub>| di situ"], v: (c || l).v, d: 4, unit: "m", sub: ["Timoshenko 0.1919: " + pm(100 * ((c || l).v - 0.1919) / 0.1919, 1) + "%", "Timoshenko 0.1919: " + pm(100 * ((c || l).v - 0.1919) / 0.1919, 1) + "%"] },
        { sym: "Dofs", v: (c || l).dofs, d: 0, sub: [(c || l).nodes + " nodes × 2", (c || l).nodes + " node × 2"] }
      ];
    },
    height: function (W) { return 200; },
    draw: function (g, s, r, W, H) {
      var x0 = 40, x1 = W - 16, yt = 30, yb = 152, X = function (d) { return x0 + 8 + (x1 - x0 - 20) * (Math.log(d) / Math.LN10 - 1.05) / 2.62; }, Y = function (v) { return yb - (yb - yt) * (v - 0.12) / 0.08; }, P = function (q) { return [X(q.dofs), Y(q.v)]; }, i, p;
      g.line(x0, yb, x1, yb, "mut"); g.line(x0, yt, x0, yb, "mut"); g.line(x0, Y(0.1919), x1, Y(0.1919), "gold dash");
      [0.14, 0.16, 0.18].forEach(function (v) { g.text(x0 - 5, Y(v) + 4, fx(v, 2), "mu sm", "e"); });
      g.poly(r.oth.map(P), "mut dash"); g.poly(r.rows.map(P), "acc");
      for (i = 0; i < r.rows.length; i++) {
        p = P(r.rows[i]);
        g.text(p[0], 16, i ? fx(r.rows[i].chg, 2) + "%" : "—", i && r.rows[i].chg < s.tol ? "ac sm" : "mu sm", "m");
        g.text(p[0], yb + 15, r.rows[i].m.replace(/ /g, ""), i === r.i ? "ac" : "mu sm", "m");
        g.circle(p[0], p[1], i === r.i ? 5 : 3.5, i === r.i ? "dotgold" : "ring");
      }
      g.text(W / 2, H - 5, g.L(["|v| (m) against dofs (log) · gold: 0.1919 · grey: other order", "|v| (m) lawan dof (log) · emas: 0.1919 · kelabu: order lain"]), "mu sm", "m");
    },
    note: function (s, r) {
      var me = s.order === "quad" ? ["quadratic", "quadratic"] : ["linear", "linear"], ot = s.order === "quad" ? ["linear", "linear"] : ["quadratic", "quadratic"], c = r.cur, o = r.j < 0 ? null : r.oth[r.j], tol = fx(s.tol, 2) + "%",
        en = "The number above a mesh is how far that refinement moved the tip deflection, (v_fine − v_coarse)/v_fine. With a tolerance of " + tol + ", ",
        ms = "Nombor di atas sesuatu mesh ialah sejauh mana refine itu menggerakkan tip deflection, (v_fine − v_coarse)/v_fine. Dengan toleransi " + tol + ", ";
      if (c) { en += "report the " + me[0] + " " + c.m + " mesh: refining it once more changed the result by only " + fx(r.rows[r.i + 1].chg, 2) + "%. "; ms += "laporkan mesh " + me[1] + " " + c.m + ": refine sekali lagi hanya mengubah keputusan sebanyak " + fx(r.rows[r.i + 1].chg, 2) + "%. "; }
      else { en += "none of these " + me[0] + " meshes passes: the last refinement still moved the result by " + fx(r.last.chg, 2) + "%, so refine again. "; ms += "tiada mesh " + me[1] + " ini yang lulus: refine terakhir masih menggerakkan keputusan sebanyak " + fx(r.last.chg, 2) + "%, jadi refine lagi. "; }
      if (o && c) { en += "The " + ot[0] + " element passes the same tolerance at " + o.m + ", with " + o.dofs + " dofs against " + c.dofs + " here. "; ms += "Element " + ot[1] + " lulus toleransi yang sama pada " + o.m + ", dengan " + o.dofs + " dof berbanding " + c.dofs + " di sini. "; }
      else if (o) { en += "The " + ot[0] + " element passes it at " + o.m + " (" + o.dofs + " dofs). "; ms += "Element " + ot[1] + " lulus pada " + o.m + " (" + o.dofs + " dof). "; }
      else { en += "The " + ot[0] + " meshes shown do not pass it either. "; ms += "Mesh " + ot[1] + " yang ditunjukkan juga tidak lulus. "; }
      en += "The quadratic deflections are the table of the notes; the linear ones are solved here with the four-node element of the text. R_y = +10 000 N on every mesh.";
      ms += "Deflection quadratic ialah jadual dalam nota; yang linear diselesaikan di sini dengan four-node element dalam teks. R_y = +10 000 N pada setiap mesh.";
      return [en, ms];
    }
  });

  /* ------------------------------------------------------------------ §4: two wrong models that keep the reaction */
  /* |tip deflection| (m) of the text's cantilever, course solver code/fe_plane_stress.py, nen = 8, Nx = 32, Ny = 16,
     edge load; row k is ν = k/100. Generated 12 Dec 2026 by solve_cantilever(Nx=32, Ny=16, nu=k/100, nen=8[, plane="strain"]). */
  var Q8W = { stress: [0.18581,0.18603,0.18625,0.18646,0.18667,0.18688,0.18708,0.18728,0.18748,0.18767,0.18786,0.18805,0.18824,0.18842,0.18860,0.18878,0.18895,0.18912,0.18929,0.18946,0.18962,0.18978,0.18994,0.19010,0.19025,0.19040,0.19055,0.19069,0.19084,0.19098,0.19111,0.19125,0.19138,0.19151,0.19164,0.19177,0.19189,0.19201,0.19213,0.19224,0.19236,0.19247,0.19258,0.19268,0.19279,0.19289],
              strain: [0.18581,0.18602,0.18618,0.18631,0.18641,0.18646,0.18648,0.18647,0.18641,0.18632,0.18619,0.18603,0.18582,0.18558,0.18530,0.18498,0.18462,0.18422,0.18378,0.18330,0.18278,0.18223,0.18163,0.18099,0.18031,0.17958,0.17882,0.17801,0.17716,0.17626,0.17533,0.17434,0.17332,0.17224,0.17112,0.16996,0.16874,0.16748,0.16617,0.16481,0.16339,0.16193,0.16041,0.15883,0.15719,0.15549] };
  var SEEN = {};
  RZMini.add("an-wrong", {
    title: ["Two mistakes the reaction cannot see", "Dua kesilapan yang tidak dikesan oleh reaction"],
    lead: ["The cantilever on the course’s quadratic 32 × 16 mesh, as plane stress and as plane strain. Change Poisson’s ratio and the thickness that was entered.",
           "Cantilever dengan mesh quadratic 32 × 16 kursus, sebagai plane stress dan sebagai plane strain. Ubah Poisson’s ratio dan ketebalan yang dimasukkan."],
    state: { nu: 0.33, t: "0.01" },
    controls: [
      { k: "nu", type: "range", label: ["Poisson’s ratio ν", "Poisson’s ratio ν"], min: 0, max: 0.45, step: 0.01, d: 2 },
      { k: "t", type: "seg", label: ["Thickness entered", "Thickness yang dimasukkan"], opts: [["0.01", "0.01 m"], ["0.1", "0.1 m"], ["1", "1 m"]] }
    ],
    calc: function (s) {
      var k = Math.max(0, Math.min(45, Math.round(s.nu * 100))), ps = Q8W.stress[k], pe = Q8W.strain[k], f = 0.01 / parseFloat(s.t);
      SEEN[Math.round(s.nu * 100)] = pe / ps;
      return { ps: ps, pe: pe, ratio: pe / ps, f: f };
    },
    out: function (s, r) {
      var k = Math.round(1 / r.f);
      return [
        { sym: ["Plane strain ÷ plane stress", "Plane strain ÷ plane stress"], v: r.ratio, d: 3, tone: r.ratio < 0.98 ? "bad" : "", sub: ["tip " + fx(r.ps, 4) + " → " + fx(r.pe, 4) + " m (" + pm(100 * (r.ratio - 1), 1) + "%)", "tip " + fx(r.ps, 4) + " → " + fx(r.pe, 4) + " m (" + pm(100 * (r.ratio - 1), 1) + "%)"] },
        { sym: "1 − ν²", v: 1 - s.nu * s.nu, d: 3, sub: ["the estimate of the notes", "anggaran dalam nota"] },
        { sym: ["Thickness: tip ÷ correct tip", "Thickness: tip ÷ tip betul"], v: k === 1 ? "1" : "1/" + k, tone: k === 1 ? "" : "bad", sub: ["plane stress tip " + fx(r.ps * r.f, k === 1 ? 4 : k === 10 ? 5 : 6) + " m", "tip plane stress " + fx(r.ps * r.f, k === 1 ? 4 : k === 10 ? 5 : 6) + " m"] },
        { sym: ["R<sub>y</sub> in every case", "R<sub>y</sub> dalam setiap kes"], v: "+10 000", unit: "N", tone: "good", sub: ["equal to the load", "sama dengan load"] }
      ];
    },
    height: function (W) { return 178; },
    draw: function (g, s, r, W, H) {
      var x0 = 44, x1 = W - 18, yt = 16, yb = 138, X = function (n) { return x0 + (x1 - x0) * n / 0.45; }, Y = function (v) { return yb - (yb - yt) * (v - 0.75) / 0.25; }, i, pts = [], k;
      g.line(x0, yb, x1, yb, "mut"); g.line(x0, yt, x0, yb, "mut");
      [1, 0.9, 0.8].forEach(function (v) { g.text(x0 - 5, Y(v) + 4, fx(v, 1), "mu sm", "e"); if (v < 1) g.line(x0, Y(v), x1, Y(v), "grid"); });
      [0, 0.1, 0.2, 0.3, 0.4].forEach(function (n) { g.text(X(n), yb + 15, fx(n, 1), "mu sm", "m"); });
      for (i = 0; i <= 45; i++) pts.push([X(i / 100), Y(1 - i * i / 1e4)]);
      g.poly(pts, "mut dash");
      for (k in SEEN) if (+k !== Math.round(s.nu * 100)) g.circle(X(k / 100), Y(SEEN[k]), 2.5, "ring");
      g.line(X(s.nu), yb, X(s.nu), Y(r.ratio), "thin"); g.circle(X(s.nu), Y(r.ratio), 5, "dotgold");
      g.text(W / 2, H - 5, g.L(["ratio against ν · points: course solver · dashed: 1 − ν²", "nisbah lawan ν · titik: solver kursus · putus: 1 − ν²"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["In plane strain the plate cannot change its thickness, so [E] is stiffer and the tip deflection falls to about 1 − ν² of the plane stress value: " + fx(r.ratio, 3) + " against " + fx(1 - s.nu * s.nu, 3) + " here. At ν = 0.33 this is the 0.899 of the table above (0.1915 → 0.1722 m); with ν = 0 the two models are one. The numbers come from the course solver, code/fe_plane_stress.py, with the same mesh. The thickness is a pure scale, v ∝ 1/t: a clean power of ten in the deflection. Neither mistake changes the reaction, so a right reaction with a wrong deflection points to the idealisation, not to the load.",
              "Dalam plane strain, plat tidak boleh mengubah ketebalannya, jadi [E] lebih kaku dan tip deflection turun kepada kira-kira 1 − ν² daripada nilai plane stress: " + fx(r.ratio, 3) + " berbanding " + fx(1 - s.nu * s.nu, 3) + " di sini. Pada ν = 0.33, inilah 0.899 dalam jadual di atas (0.1915 → 0.1722 m); dengan ν = 0 kedua-dua model adalah sama. Nombor ini datang daripada solver kursus, code/fe_plane_stress.py, dengan mesh yang sama. Ketebalan ialah skala semata-mata, v ∝ 1/t: kuasa sepuluh yang tepat dalam deflection. Kedua-dua kesilapan tidak mengubah reaction, jadi reaction yang betul dengan deflection yang salah menunjuk kepada idealisation, bukan kepada load."];
    }
  });

  /* ------------------------------------------------------------------ §5: the hand estimate and the factor-of-2 gate */
  RZMini.add("an-gate", {
    title: ["The hand estimate and the gate", "Anggaran tangan dan gate"],
    lead: ["A plate with a central hole in tension, far-field stress 10 MPa, as in Part 3. Set d/W and the peak stress your coarse run shows; the figure applies step 8.",
           "Plat dengan lubang di tengah dalam tension, far-field stress 10 MPa, seperti dalam Part 3. Tetapkan d/W dan peak stress yang ditunjukkan oleh run kasar anda; rajah ini menggunakan langkah 8."],
    state: { r: 0.3, fe: 33.4 },
    controls: [
      { k: "r", type: "range", label: ["Hole diameter ÷ plate width, d/W", "Diameter lubang ÷ lebar plat, d/W"], min: 0.1, max: 0.6, step: 0.05, d: 2 },
      { k: "fe", type: "range", label: ["Peak stress of your run", "Peak stress run anda"], min: 10, max: 120, step: 0.2, unit: "MPa", d: 1 }
    ],
    calc: function (s) {
      var x = s.r, kt = 3 - 3.14 * x + 3.667 * x * x - 1.527 * x * x * x, net = 10 / (1 - x), est = kt * net, q = s.fe / est;
      return { kt: kt, net: net, est: est, q: q, pass: q >= 0.5 && q <= 2 };
    },
    out: function (s, r) {
      return [
        { sym: ["Net-section stress", "Stress keratan bersih"], v: r.net, d: 2, unit: "MPa", sub: "σ<sub>0</sub> / (1 − d/W)" },
        { sym: "K<sub>t</sub> (Peterson)", v: r.kt, d: 2, sub: ["on the net section", "pada keratan bersih"] },
        { sym: ["Hand estimate of the peak", "Anggaran tangan bagi puncak"], v: r.est, d: 1, unit: "MPa", sub: ["K<sub>t</sub> × net-section stress", "K<sub>t</sub> × stress keratan bersih"] },
        { sym: ["Run ÷ estimate", "Run ÷ anggaran"], v: r.q, d: 2, tone: r.pass ? "good" : "bad", sub: r.pass ? ["inside the gate (" + pm(100 * (r.q - 1), 1) + "%): refine", "di dalam gate (" + pm(100 * (r.q - 1), 1) + "%): refine"] : ["outside the gate: fix the model", "di luar gate: baiki model"] }
      ];
    },
    height: function (W) { return 158; },
    draw: function (g, s, r, W, H) {
      var x0 = 46, x1 = W - 46, top = 18, hp = 60, cx = (x0 + x1) / 2, cy = top + hp / 2, rad = s.r * hp / 2, i, y, bx0 = 30, bx1 = W - 30, by = 108, X = function (q) { return bx0 + (bx1 - bx0) * (Math.log(Math.min(4, Math.max(0.25, q))) / Math.LN2 + 2) / 4; };
      g.rect(x0, top, x1 - x0, hp, "conc"); g.circle(cx, cy, rad, "ring"); g.circle(cx, cy - rad, 3, "dotgold"); g.circle(cx, cy + rad, 3, "dotgold");
      for (i = 0; i < 3; i++) { y = top + hp * (i + 0.5) / 3; arrow(g, x0 - 4, y, x0 - 26, y); arrow(g, x1 + 4, y, x1 + 26, y); }
      g.text(x0 + 8, top + 14, "σ₀ = 10 MPa", "mu sm"); g.text(cx + rad + 6, cy - rad + 2, g.L(["peak", "puncak"]), "sm");
      g.rect(bx0, by, bx1 - bx0, 12, "zbad"); g.rect(X(0.5), by, X(2) - X(0.5), 12, "zgood"); g.line(X(1), by - 3, X(1), by + 15, "mut");
      g.text(X(0.5), by + 27, "÷ 2", "mu sm", "m"); g.text(X(1), by + 27, g.L(["estimate", "anggaran"]), "mu sm", "m"); g.text(X(2), by + 27, "× 2", "mu sm", "m");
      g.poly([[X(r.q) - 6, by - 9], [X(r.q) + 6, by - 9], [X(r.q), by], [X(r.q) - 6, by - 9]], r.pass ? "goodl" : "badl");
      g.text(W / 2, H - 5, g.L(["run ÷ estimate on a log scale: the factor-of-2 gate", "run ÷ anggaran pada skala log: gate faktor 2"]), "mu sm", "m");
    },
    note: function (s, r) {
      var d = pm(100 * (r.q - 1), 1) + "%";
      return r.pass
        ? ["The run is " + fx(r.q, 2) + " of the hand estimate (" + d + "): inside the factor-of-2 gate of step 8, so the model may now be refined at the hole. Report the refined peak with its signed difference from the estimate and the last change of the mesh study, as in the sentence of the notes: 33.4 MPa against 33.5 MPa is K_t = 2.34 against Peterson’s 2.35.",
           "Run ini ialah " + fx(r.q, 2) + " daripada anggaran tangan (" + d + "): di dalam gate faktor 2 bagi langkah 8, jadi model kini boleh di-refine di lubang. Laporkan puncak yang telah di-refine bersama perbezaan bertandanya daripada anggaran dan perubahan terakhir kajian mesh, seperti ayat dalam nota: 33.4 MPa berbanding 33.5 MPa ialah K_t = 2.34 berbanding 2.35 daripada Peterson."]
        : ["The run is " + fx(r.q, 2) + " of the hand estimate: outside the factor-of-2 gate of step 8. Do not refine: look first for an input or idealisation error (units, thickness, supports, the size of the hole, a force on a vertex), or for an error in the estimate itself. Refinement would converge, very precisely, to the answer of the wrong model.",
           "Run ini ialah " + fx(r.q, 2) + " daripada anggaran tangan: di luar gate faktor 2 bagi langkah 8. Jangan refine: cari dahulu ralat input atau idealisation (unit, ketebalan, support, saiz lubang, daya pada satu bucu), atau ralat dalam anggaran itu sendiri. Refine akan converge, dengan sangat tepat, kepada jawapan model yang salah."];
    }
  });

  /* ------------------------------------------------------------------ §7: a pressure that varies, as a Function */
  RZMini.add("an-func", {
    title: ["Water pressure as a Function", "Tekanan air sebagai Function"],
    lead: ["Water of depth H against a wall whose base is at y = 0, in m and N. Change H, the thickness of the model and the level y, and read what to type and what to check.",
           "Air sedalam H menolak dinding yang tapaknya pada y = 0, dalam m dan N. Ubah H, ketebalan model dan aras y, kemudian baca apa yang perlu ditaip dan apa yang perlu disemak."],
    state: { H: 5, t: 1, y: 0 },
    controls: [
      { k: "H", type: "range", label: ["Depth of water H", "Kedalaman air H"], min: 1, max: 10, step: 0.5, unit: "m", d: 1 },
      { k: "t", type: "range", label: ["Thickness of the model t", "Ketebalan model t"], min: 0.1, max: 1, step: 0.1, unit: "m", d: 1 },
      { k: "y", type: "range", label: ["Level y on the wall", "Aras y pada dinding"], min: 0, max: 10, step: 0.25, unit: "m", d: 2 }
    ],
    calc: function (s) { return { p: 9.81 * (s.H - s.y), base: 9.81 * s.H, R: 0.5 * 9.81 * s.H * s.H * s.t, dry: s.y > s.H }; },
    out: function (s, r) {
      return [
        { sym: ["Magnitude → Function", "Magnitude → Function"], v: "=9810*(" + s.H + "-y)", unit: "Pa", sub: ["γ<sub>w</sub> (H − y), one variable", "γ<sub>w</sub> (H − y), satu pemboleh ubah"] },
        { sym: ["Pressure at y = " + fx(s.y, 2) + " m", "Pressure pada y = " + fx(s.y, 2) + " m"], v: sg(r.p, 2), unit: "kPa", tone: r.dry ? "bad" : "", sub: r.dry ? ["negative: above the water", "negatif: di atas paras air"] : ["at the base: " + fx(r.base, 2) + " kPa", "di tapak: " + fx(r.base, 2) + " kPa"] },
        { sym: ["Reaction to check", "Reaction untuk disemak"], v: r.R, d: 1, unit: "kN", tone: "good", sub: "½ γ<sub>w</sub> H² t" }
      ];
    },
    height: function (W) { return 172; },
    draw: function (g, s, r, W, H) {
      var xf = W - 92, base = 148, sc = 13, ys = base - sc * s.H, yp = base - sc * s.y, k = 1.3, w = k * r.base, i, y, d;
      g.rect(xf, base - sc * 10, 26, sc * 10, "conc"); g.line(10, base, W - 10, base, "ink");
      g.poly([[xf, ys], [xf, base], [xf - w, base], [xf, ys]], "block"); g.line(14, ys, xf, ys, "acc dash");
      for (i = 1; i <= 3; i++) { d = s.H * i / 3.3; y = ys + sc * d; if (k * 9.81 * d > 12) arrow(g, xf - k * 9.81 * d + 1, y, xf - 1, y); }
      g.dim(12, ys, 12, base, "H = " + fx(s.H, 1) + " m");
      g.text(xf - Math.max(w, 60) / 2, base + 15, fx(r.base, 2) + " kPa", "mu sm", "m");
      g.circle(xf, yp, 4.5, "dotgold"); g.text(xf + 32, Math.min(yp + 4, base - 5), "y = " + fx(s.y, 2), "sm");
      g.text(xf + 13, base - sc * 10 - 5, g.L(["wall", "dinding"]), "mu sm", "m");
    },
    note: function (s, r) {
      return ["The expression starts with “=” and uses one coordinate only. With the base of the wall at y = 0, the depth below the surface is H − y, so the pressure is γ_w (H − y) in Pa; after Solve the horizontal reaction must equal ½ γ_w H² t = " + fx(r.R, 1) + " kN. " + (r.dry ? "At this level the expression is negative: above the water it would pull on the wall. Apply the Pressure only to the wetted part of the edge." : "Above y = H the expression turns negative, a pull on the wall: apply the Pressure only to the wetted part of the edge."),
              "Ungkapan bermula dengan “=” dan menggunakan satu koordinat sahaja. Dengan tapak dinding pada y = 0, kedalaman di bawah permukaan ialah H − y, jadi tekanannya γ_w (H − y) dalam Pa; selepas Solve, reaction mendatar mesti sama dengan ½ γ_w H² t = " + fx(r.R, 1) + " kN. " + (r.dry ? "Pada aras ini ungkapan itu negatif: di atas paras air ia akan menarik dinding. Kenakan Pressure hanya pada bahagian tepi yang basah." : "Di atas y = H ungkapan itu menjadi negatif, iaitu tarikan pada dinding: kenakan Pressure hanya pada bahagian tepi yang basah.")];
    }
  });
})();
