/* SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia

   The mini-Explorers of 2D Heat Transfer, Part 1 (Week 9), in §2 to §5 of the notes (§1 says why a field problem and
   §6 lists the pipeline: no variable to move):
     ht1-source  §2  q_h, k and the two face temperatures of a wall -> T(x), the flux at each face, the energy check   (Eqs (2.7), (2.11))
     ht1-bc      §3  a known temperature on one edge, a known flux on the other -> the slope and the temperature there  (Eqs (2.15), (2.16))
     ht1-shape   §4  a point (x, y) in the 2 m x 1 m element of Activity 4 -> N_1 ... N_4 as areas, their sum, T          (Eqs (2.21), (2.22))
     ht1-flux    §5  the point, one nodal temperature and k -> the gradient and the flux at the point                     (Eq. (2.33))
   The framework is ../../shared/mini.js (a copy of SEAA4333-RCD2/shared/mini.js). Starting values: a 1 m wall with
   k = 2 W/(m K) (§2, §3) and Activities 4 and 5 of the notes (§4, §5: a = 2 m, b = 1 m, nodal temperatures
   100, 140, 160, 120 K, the point (1.5, 0.3), k = 2). src/tools/functest_mini.cjs checks the numbers against the
   notes and against the formulas written out in the test. Fixed and said on the page: in §2 and §3 the heat flows
   in x only, through a wall 1 m thick; in §4 and §5 the element and three of its nodal temperatures. */
(function () {
  "use strict";
  if (!window.RZMini) return;
  var fx = RZMini.fx;
  function sg(v, d) { return (v < 0 ? "−" : "") + fx(Math.abs(v), d); }
  function arrowH(g, xTail, xTip, y, cls) { var s = xTip > xTail ? 1 : -1; g.line(xTail, y, xTip - 2 * s, y, cls || "acc"); g.poly([[xTip - 8 * s, y - 4], [xTip - s, y], [xTip - 8 * s, y + 4]], cls || "acc"); }

  /* ------------------------------------------------------------------ §2: a wall with heat generation */
  var LW = 1;
  RZMini.add("ht1-source", {
    title: ["The PDE in one direction: a wall that generates heat", "PDE dalam satu arah: dinding yang menjana haba"],
    lead: ["A wall 1 m thick whose faces are held at two temperatures; heat flows in x only, so (2.11) becomes k d²T/dx² = −q<sub>h</sub>. Change the source, the conductivity and the two face temperatures.",
           "Dinding setebal 1 m dengan dua mukanya dikekalkan pada dua temperature; haba mengalir dalam arah x sahaja, jadi (2.11) menjadi k d²T/dx² = −q<sub>h</sub>. Ubah source, conductivity dan dua temperature muka."],
    state: { qh: 160, k: 2, TL: 100, TR: 100 },
    controls: [
      { k: "qh", type: "range", label: ["Heat generation q<sub>h</sub>", "Heat generation q<sub>h</sub>"], min: 0, max: 400, step: 20, unit: "W/m³" },
      { k: "k", type: "range", label: ["Conductivity k", "Conductivity k"], min: 1, max: 10, step: 0.5, unit: "W/(m K)", d: 1 },
      { k: "TL", type: "range", label: ["Left face T", "T muka kiri"], min: 80, max: 160, step: 5, unit: "K" },
      { k: "TR", type: "range", label: ["Right face T", "T muka kanan"], min: 80, max: 160, step: 5, unit: "K" }
    ],
    calc: function (s) {
      var dT = s.TR - s.TL, T = function (x) { return s.TL + dT * x / LW + s.qh * x * (LW - x) / (2 * s.k); }, q = function (x) { return -s.k * dT / LW - s.qh * (LW - 2 * x) / 2; },
          xm = s.qh > 0 ? Math.min(LW, Math.max(0, LW / 2 + s.k * dT / (s.qh * LW))) : (dT > 0 ? LW : 0);
      return { T: T, q: q, xm: xm, Tm: T(xm), q0: q(0), qL: q(LW), gen: s.qh * LW, inside: xm > 1e-9 && xm < LW - 1e-9 };
    },
    out: function (s, r) {
      return [
        { sym: "T<sub>max</sub>", v: r.Tm, d: 1, unit: "K", sub: r.inside ? ["at x = " + fx(r.xm, 2) + " m, where the slope is zero", "pada x = " + fx(r.xm, 2) + " m, di mana kecerunan sifar"] : ["at the hotter face", "pada muka yang lebih panas"] },
        { sym: ["q<sub>x</sub>, left face", "q<sub>x</sub>, muka kiri"], v: sg(r.q0, 0), unit: "W/m²", sub: r.q0 < 0 ? ["heat leaves to the left", "haba keluar ke kiri"] : r.q0 > 0 ? ["heat enters from the left", "haba masuk dari kiri"] : ["no flow", "tiada aliran"] },
        { sym: ["q<sub>x</sub>, right face", "q<sub>x</sub>, muka kanan"], v: sg(r.qL, 0), unit: "W/m²", sub: r.qL > 0 ? ["heat leaves to the right", "haba keluar ke kanan"] : r.qL < 0 ? ["heat enters from the right", "haba masuk dari kanan"] : ["no flow", "tiada aliran"] },
        { sym: ["Out − in = generated", "Keluar − masuk = dijana"], v: sg(r.qL, 0) + " − (" + sg(r.q0, 0) + ") = " + fx(r.gen, 0), unit: "W/m²", sub: ["q<sub>x</sub>(L) − q<sub>x</sub>(0) = q<sub>h</sub>L: the energy balance (2.6)", "q<sub>x</sub>(L) − q<sub>x</sub>(0) = q<sub>h</sub>L: energy balance (2.6)"] }
      ];
    },
    height: function (W) { return 196; },
    draw: function (g, s, r, W, H) {
      var x0 = 56, x1 = W - 56, y0 = H - 40, y1 = 22, lo = 70, hi = Math.max(170, r.Tm + 10), pts = [], i, N = 40, qm = Math.max(Math.abs(r.q0), Math.abs(r.qL), 1);
      function X(x) { return x0 + (x1 - x0) * x / LW; } function Y(T) { return y0 - (y0 - y1) * (T - lo) / (hi - lo); }
      g.rect(x0, y1 - 6, x1 - x0, y0 - y1 + 6, "conc"); g.line(x0, y0, x1, y0, "mut");
      for (i = 0; i <= N; i++) pts.push([X(LW * i / N), Y(r.T(LW * i / N))]); g.poly(pts, "acc");
      g.circle(X(0), Y(s.TL), 4, "ring"); g.circle(X(LW), Y(s.TR), 4, "ring"); g.text(x0 - 7, Y(s.TL) + 4, fx(s.TL, 0), "num", "e"); g.text(x1 + 7, Y(s.TR) + 4, fx(s.TR, 0), "num");
      if (r.inside) { g.circle(X(r.xm), Y(r.Tm), 5, "dotgold"); g.text(X(r.xm), Y(r.Tm) - 9, fx(r.Tm, 1) + " K", "ac", "m"); }
      var l0 = 12 + 26 * Math.abs(r.q0) / qm, l1 = 12 + 26 * Math.abs(r.qL) / qm;
      if (r.q0 < -0.5) arrowH(g, x0 - 4, x0 - 4 - l0, y0 + 14, "ink"); else if (r.q0 > 0.5) arrowH(g, x0 - 4 - l0, x0 - 4, y0 + 14, "ink");
      if (r.qL > 0.5) arrowH(g, x1 + 4, x1 + 4 + l1, y0 + 14, "ink"); else if (r.qL < -0.5) arrowH(g, x1 + 4 + l1, x1 + 4, y0 + 14, "ink");
      g.text((x0 + x1) / 2, y0 + 20, "x: 0 → 1 m", "mu sm", "m"); g.text(x0 + 6, y1 + 8, "T (K)", "mu sm");
      g.text(x0, H - 4, sg(r.q0, 0), "num", "m"); g.text(x1, H - 4, sg(r.qL, 0), "num", "m");
    },
    note: function (s, r) {
      return s.qh === 0
        ? ["With no source the equation is Laplace’s: T is a straight line from " + fx(s.TL, 0) + " to " + fx(s.TR, 0) + " K, and the same flux, q<sub>x</sub> = −k dT/dx = " + sg(r.q0, 0) + " W/m², crosses every section. " + (s.TL === s.TR ? "Equal faces: no gradient, so no heat flows." : "Heat flows from the hot face to the cold one, down the gradient."),
           "Tanpa source, persamaannya ialah Laplace: T ialah garis lurus dari " + fx(s.TL, 0) + " ke " + fx(s.TR, 0) + " K, dan flux yang sama, q<sub>x</sub> = −k dT/dx = " + sg(r.q0, 0) + " W/m², melintasi setiap keratan. " + (s.TL === s.TR ? "Muka yang sama: tiada gradient, jadi tiada haba mengalir." : "Haba mengalir dari muka panas ke muka sejuk, menuruni gradient.")]
        : ["With a source the equation is Poisson’s and T bulges into a parabola: the curvature is d²T/dx² = −q<sub>h</sub>/k = −" + fx(s.qh / s.k, 0) + " K/m². The slope at each face gives the flux there by Fourier’s law, and what leaves minus what enters is what the wall generates, q<sub>h</sub>L = " + fx(r.gen, 0) + " W per m² of wall. A larger k flattens the curve; it does not change that total.",
           "Dengan source, persamaannya ialah Poisson dan T melengkung menjadi parabola: kelengkungannya ialah d²T/dx² = −q<sub>h</sub>/k = −" + fx(s.qh / s.k, 0) + " K/m². Kecerunan pada setiap muka memberi flux di situ melalui Fourier’s law, dan apa yang keluar tolak apa yang masuk ialah apa yang dijana oleh dinding, q<sub>h</sub>L = " + fx(r.gen, 0) + " W bagi setiap m² dinding. k yang lebih besar meratakan lengkung; ia tidak mengubah jumlah itu."];
    }
  });

  /* ------------------------------------------------------------------ §3: an essential edge and a natural edge */
  RZMini.add("ht1-bc", {
    title: ["One edge knows T, the other knows the flux", "Satu tepi tahu T, satu lagi tahu flux"],
    lead: ["The same 1 m wall, no source. The left edge is Dirichlet: its temperature T̄ is given. The right edge is Neumann, with n = (1, 0): its flux q<sub>b</sub> is given, positive inward. Change the three values.",
           "Dinding 1 m yang sama, tanpa source. Tepi kiri ialah Dirichlet: temperature-nya T̄ diberi. Tepi kanan ialah Neumann, dengan n = (1, 0): flux-nya q<sub>b</sub> diberi, positif ke dalam. Ubah tiga nilai itu."],
    state: { Tb: 100, qb: 40, k: 2 },
    controls: [
      { k: "qb", type: "range", label: ["Flux on the right edge q<sub>b</sub>", "Flux pada tepi kanan q<sub>b</sub>"], min: -80, max: 80, step: 10, unit: "W/m²" },
      { k: "Tb", type: "range", label: ["Temperature on the left edge T̄", "Temperature pada tepi kiri T̄"], min: 80, max: 160, step: 5, unit: "K" },
      { k: "k", type: "range", label: ["Conductivity k", "Conductivity k"], min: 1, max: 10, step: 0.5, unit: "W/(m K)", d: 1 }
    ],
    calc: function (s) { var slope = s.qb / s.k; return { slope: slope, TR: s.Tb + slope * LW, qx: -s.qb }; },
    out: function (s, r) {
      var ins = s.qb === 0;
      return [
        { sym: ["∂T/∂x on the right edge", "∂T/∂x pada tepi kanan"], v: sg(r.slope, 1), unit: "K/m", sub: "k ∂T/∂x = q<sub>b</sub>" },
        { sym: ["T on the right edge", "T pada tepi kanan"], v: r.TR, d: 1, unit: "K", sub: ["a result, not a given", "satu hasil, bukan nilai yang diberi"] },
        { sym: "q<sub>x</sub>", v: sg(r.qx, 0), unit: "W/m²", sub: ["flux vector: −q<sub>b</sub> on this edge", "flux vector: −q<sub>b</sub> pada tepi ini"] },
        { sym: ["Right edge in FEM", "Tepi kanan dalam FEM"], v: ins ? ["do nothing", "tiada tindakan"] : ["a load in {b}", "load dalam {b}"], tone: ins ? "good" : "", sub: ins ? ["insulated: q<sub>b</sub> = 0, the boundary integral is zero", "insulated: q<sub>b</sub> = 0, boundary integral sifar"] : ["natural: it comes out of the integration by parts", "natural: ia terhasil daripada integration by parts"] }
      ];
    },
    height: function (W) { return 180; },
    draw: function (g, s, r, W, H) {
      var x0 = 62, x1 = W - 70, y0 = H - 30, y1 = 20, lo = 30, hi = 210;
      function Y(T) { return y0 - (y0 - y1) * (T - lo) / (hi - lo); }
      g.rect(x0, y1, x1 - x0, y0 - y1, "conc"); g.line(x0, y1, x0, y0, "ink thick"); g.line(x1, y1, x1, y0, "gold thick");
      g.line(x0, Y(s.Tb), x1, Y(r.TR), "acc"); g.circle(x0, Y(s.Tb), 5, "dotgold"); g.circle(x1, Y(r.TR), 4, "ring");
      g.text(x0 - 9, Y(s.Tb) + 4, "T̄ = " + fx(s.Tb, 0), "num", "e"); g.text(x1 + 8, Y(r.TR) - 6, fx(r.TR, 1) + " K", "ac");
      if (s.qb !== 0) { if (s.qb > 0) arrowH(g, x1 + 12 + 30 * Math.abs(s.qb) / 80 + 12, x1 + 10, Y(r.TR) + 14, "ink"); else arrowH(g, x1 + 10, x1 + 24 + 30 * Math.abs(s.qb) / 80, Y(r.TR) + 14, "ink"); }
      g.text(x1 + 10, Y(r.TR) + 32, "q_b = " + sg(s.qb, 0), "mu sm");
      g.text(x0, H - 8, g.L(["Dirichlet · essential", "Dirichlet · essential"]), "mu sm", "m"); g.text(x1, H - 8, g.L(["Neumann · natural", "Neumann · natural"]), "mu sm", "m");
    },
    note: function (s, r) {
      return s.qb === 0
        ? ["q<sub>b</sub> = 0: the right edge is insulated, the slope there is zero and, with no source, the wall sits at T̄ = " + fx(s.Tb, 0) + " K throughout. The essential condition fixed the level; the natural one fixed the slope, and here it asks for nothing.",
           "q<sub>b</sub> = 0: tepi kanan insulated, kecerunan di situ sifar dan, tanpa source, seluruh dinding berada pada T̄ = " + fx(s.Tb, 0) + " K. Essential condition menetapkan paras; natural condition menetapkan kecerunan, dan di sini ia tidak meminta apa-apa."]
        : ["The essential condition fixes the value on the left edge; the natural one fixes the slope on the right edge: ∂T/∂x = q<sub>b</sub>/k = " + sg(r.slope, 1) + " K/m, so the temperature there comes out as " + fx(r.TR, 1) + " K. " + (s.qb > 0 ? "Heat enters through the right edge (q<sub>b</sub> positive inward), so T rises towards it" : "Heat leaves through the right edge (q<sub>b</sub> negative), so T falls towards it") + ", and the flux-vector component there is q<sub>x</sub> = −q<sub>b</sub> = " + sg(r.qx, 0) + " W/m², as in Activity 3.",
           "Essential condition menetapkan nilai pada tepi kiri; natural condition menetapkan kecerunan pada tepi kanan: ∂T/∂x = q<sub>b</sub>/k = " + sg(r.slope, 1) + " K/m, jadi temperature di situ terhasil sebagai " + fx(r.TR, 1) + " K. " + (s.qb > 0 ? "Haba masuk melalui tepi kanan (q<sub>b</sub> positif ke dalam), jadi T meningkat ke arahnya" : "Haba keluar melalui tepi kanan (q<sub>b</sub> negatif), jadi T menurun ke arahnya") + ", dan komponen flux vector di situ ialah q<sub>x</sub> = −q<sub>b</sub> = " + sg(r.qx, 0) + " W/m², seperti dalam Aktiviti 3."];
    }
  });

  /* ------------------------------------------------------------------ §4 and §5: the element of Activities 4 and 5 */
  var EA = 2, EB = 1, TN = [100, 140, 160, 120];
  function shapeN(x, y) { return [(EA - x) * (EB - y) / (EA * EB), x * (EB - y) / (EA * EB), x * y / (EA * EB), y * (EA - x) / (EA * EB)]; }
  function element(g, W, H, T, shade) {
    var k = Math.min((W - 110) / EA, (H - 62) / EB), x0 = (W - EA * k) / 2, y0 = H - 30, o = { k: k, x0: x0, y0: y0, X: function (x) { return x0 + x * k; }, Y: function (y) { return y0 - y * k; } };
    g.rect(x0, y0 - EB * k, EA * k, EB * k, "conc");
    if (shade && shade[1] - shade[0] > 0.01 && shade[3] - shade[2] > 0.01) g.rect(o.X(shade[0]), o.Y(shade[3]), (shade[1] - shade[0]) * k, (shade[3] - shade[2]) * k, "block");
    [[0, 0, "1", "e", 14], [EA, 0, "2", "s", 14], [EA, EB, "3", "s", -6], [0, EB, "4", "e", -6]].forEach(function (n, i) {
      g.circle(o.X(n[0]), o.Y(n[1]), 4, "ring"); g.text(o.X(n[0]) + (n[3] === "e" ? -8 : 8), o.Y(n[1]) + n[4], n[2] + ": " + fx(T[i], 0) + " K", "mu sm", n[3]);
    });
    return o;
  }
  RZMini.add("ht1-shape", {
    title: ["A shape function is an area", "Shape function ialah satu luas"],
    lead: ["The element of Activity 4: a = 2 m, b = 1 m, nodal temperatures 100, 140, 160 and 120 K. Move the point, and choose a node: its N<sub>i</sub> is the area of the rectangle opposite it, divided by ab.",
           "Element dalam Aktiviti 4: a = 2 m, b = 1 m, nodal temperature 100, 140, 160 dan 120 K. Gerakkan titik, dan pilih satu node: N<sub>i</sub>-nya ialah luas segi empat yang bertentangan dengannya, dibahagi dengan ab."],
    state: { x: 1.5, y: 0.3, n: 2 },
    controls: [
      { k: "x", type: "range", label: ["x of the point", "x bagi titik"], min: 0, max: 2, step: 0.05, unit: "m", d: 2 },
      { k: "y", type: "range", label: ["y of the point", "y bagi titik"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 },
      { k: "n", type: "seg", label: ["Shade the area of node", "Lorekkan luas bagi node"], opts: [[1, "1"], [2, "2"], [3, "3"], [4, "4"]] }
    ],
    calc: function (s) { var N = shapeN(s.x, s.y), T = 0, i; for (i = 0; i < 4; i++) T += N[i] * TN[i]; return { N: N, T: T, sum: N[0] + N[1] + N[2] + N[3] }; },
    out: function (s, r) {
      var dx = s.n === 1 || s.n === 4 ? EA - s.x : s.x, dy = s.n === 1 || s.n === 2 ? EB - s.y : s.y;
      return [
        { sym: "N<sub>" + s.n + "</sub>", v: r.N[s.n - 1], d: 3, sub: fx(dx, 2) + " × " + fx(dy, 2) + " / (2 × 1)" },
        { sym: "ΣN<sub>i</sub>", v: r.sum, d: 3, sub: ["always 1", "sentiasa 1"] },
        { sym: "T", v: r.T, d: 1, unit: "K", sub: "{N}{T̂}ᵀ" },
        { sym: "N<sub>1</sub> · N<sub>2</sub> · N<sub>3</sub> · N<sub>4</sub>", v: r.N.map(function (v) { return fx(v, 3); }).join(" · "), sub: ["the four weights of the nodal temperatures", "empat weight bagi nodal temperature"] }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 236; },
    draw: function (g, s, r, W, H) {
      /* the rectangle opposite node n, in metres: [x from, x to, y from, y to] */
      var sh = [s.n === 1 || s.n === 4 ? s.x : 0, s.n === 1 || s.n === 4 ? EA : s.x, s.n === 1 || s.n === 2 ? s.y : 0, s.n === 1 || s.n === 2 ? EB : s.y],
          e = element(g, W, H, TN, sh), px = e.X(s.x), py = e.Y(s.y), w = (sh[1] - sh[0]) * e.k, h = (sh[3] - sh[2]) * e.k;
      g.line(px, e.y0, px, e.y0 - EB * e.k, "mut dash"); g.line(e.x0, py, e.x0 + EA * e.k, py, "mut dash");
      g.circle(px, py, 5, "dotgold");
      if (w > 74 && h > 18) g.text(e.X((sh[0] + sh[1]) / 2), e.Y((sh[2] + sh[3]) / 2) + 4, "N" + s.n + " = " + fx(r.N[s.n - 1], 3), "num", "m");
      g.text(W / 2, H - 4, "(" + fx(s.x, 2) + ", " + fx(s.y, 2) + ") m", "mu sm", "m");
    },
    note: function (s, r) {
      var mx = 0, i; for (i = 1; i < 4; i++) if (r.N[i] > r.N[mx]) mx = i;
      var on = [], at = -1; for (i = 0; i < 4; i++) { if (Math.abs(r.N[i]) < 1e-9) on.push(i + 1); if (Math.abs(r.N[i] - 1) < 1e-9) at = i + 1; }
      return at > 0
        ? ["The point is on node " + at + ": N<sub>" + at + "</sub> = 1 and the other three are 0, so T is exactly that node’s temperature, " + fx(r.T, 1) + " K. This is the Kronecker delta property.", "Titik berada pada node " + at + ": N<sub>" + at + "</sub> = 1 dan tiga yang lain ialah 0, jadi T tepat sama dengan temperature node itu, " + fx(r.T, 1) + " K. Inilah sifat Kronecker delta."]
        : on.length
          ? ["The point is on an edge: N<sub>" + on.join("</sub> and N<sub>") + "</sub> are zero, so only the two nodes of that edge count and T varies linearly along it. The neighbouring element shares those two nodes and gets the same T: the field is continuous. T = " + fx(r.T, 1) + " K.", "Titik berada pada satu tepi: N<sub>" + on.join("</sub> dan N<sub>") + "</sub> ialah sifar, jadi hanya dua node tepi itu yang dikira dan T berubah secara linear di sepanjangnya. Element di sebelah berkongsi dua node itu dan mendapat T yang sama: field itu continuous. T = " + fx(r.T, 1) + " K."]
          : ["The two lines through the point cut the element into four rectangles; the one opposite node i, divided by ab = 2 m², is N<sub>i</sub>. The four areas fill the element, so the weights add up to 1. Node " + (mx + 1) + " is nearest and carries the largest weight, " + fx(r.N[mx], 3) + "; T = " + r.N.map(function (v, q) { return fx(v, 3) + "(" + TN[q] + ")"; }).join(" + ") + " = " + fx(r.T, 1) + " K.",
             "Dua garis melalui titik itu membahagi element kepada empat segi empat; segi empat yang bertentangan dengan node i, dibahagi dengan ab = 2 m², ialah N<sub>i</sub>. Empat luas itu memenuhi element, jadi weight berjumlah 1. Node " + (mx + 1) + " paling hampir dan membawa weight terbesar, " + fx(r.N[mx], 3) + "; T = " + r.N.map(function (v, q) { return fx(v, 3) + "(" + TN[q] + ")"; }).join(" + ") + " = " + fx(r.T, 1) + " K."];
    }
  });

  /* ------------------------------------------------------------------ §5: gradient and flux at the point */
  RZMini.add("ht1-flux", {
    title: ["Gradient and flux at a point", "Gradient dan flux pada satu titik"],
    lead: ["Activity 5: the same element, the point (1.5, 0.3) and k<sub>x</sub> = k<sub>y</sub> = 2 W/(m K). Move the point, and change the temperature of node 3 and the conductivity.",
           "Aktiviti 5: element yang sama, titik (1.5, 0.3) dan k<sub>x</sub> = k<sub>y</sub> = 2 W/(m K). Gerakkan titik, dan ubah temperature node 3 serta conductivity."],
    state: { x: 1.5, y: 0.3, T3: 160, k: 2 },
    controls: [
      { k: "x", type: "range", label: ["x of the point", "x bagi titik"], min: 0, max: 2, step: 0.05, unit: "m", d: 2 },
      { k: "y", type: "range", label: ["y of the point", "y bagi titik"], min: 0, max: 1, step: 0.05, unit: "m", d: 2 },
      { k: "T3", type: "range", label: ["Temperature of node 3", "Temperature node 3"], min: 100, max: 240, step: 10, unit: "K" },
      { k: "k", type: "range", label: ["Conductivity k", "Conductivity k"], min: 1, max: 10, step: 0.5, unit: "W/(m K)", d: 1 }
    ],
    calc: function (s) {
      var T = [TN[0], TN[1], s.T3, TN[3]], ab = EA * EB, dNx = [-(EB - s.y) / ab, (EB - s.y) / ab, s.y / ab, -s.y / ab], dNy = [-(EA - s.x) / ab, -s.x / ab, s.x / ab, (EA - s.x) / ab], gx = 0, gy = 0, i;
      for (i = 0; i < 4; i++) { gx += dNx[i] * T[i]; gy += dNy[i] * T[i]; }
      return { T: T, dNx: dNx, dNy: dNy, gx: gx, gy: gy, qx: -s.k * gx, qy: -s.k * gy, plane: T[0] - T[1] + T[2] - T[3] === 0 };
    },
    out: function (s, r) {
      return [
        { sym: "∂T/∂x", v: sg(r.gx, 1), unit: "K/m", sub: ["changes with y only", "berubah dengan y sahaja"] },
        { sym: "∂T/∂y", v: sg(r.gy, 1), unit: "K/m", sub: ["changes with x only", "berubah dengan x sahaja"] },
        { sym: "q<sub>x</sub>", v: sg(r.qx, 1), unit: "W/m²", sub: "−k ∂T/∂x" },
        { sym: "q<sub>y</sub>", v: sg(r.qy, 1), unit: "W/m²", sub: "−k ∂T/∂y" }
      ];
    },
    height: function (W) { return W < 380 ? 200 : 236; },
    draw: function (g, s, r, W, H) {
      var e = element(g, W, H, r.T), px = e.X(s.x), py = e.Y(s.y), m = Math.sqrt(r.qx * r.qx + r.qy * r.qy), L = 46, ux, uy;
      g.line(px, e.y0, px, e.y0 - EB * e.k, "mut dash"); g.line(e.x0, py, e.x0 + EA * e.k, py, "mut dash");
      if (m > 1e-9) {
        ux = r.qx / m; uy = -r.qy / m;
        g.line(px, py, px + ux * L, py + uy * L, "acc"); g.poly([[px + ux * L - 9 * ux + 5 * uy, py + uy * L - 9 * uy - 5 * ux], [px + ux * L, py + uy * L], [px + ux * L - 9 * ux - 5 * uy, py + uy * L - 9 * uy + 5 * ux]], "acc");
        g.line(px, py, px - ux * L * 0.7, py - uy * L * 0.7, "gold dash");
      }
      g.circle(px, py, 5, "dotgold"); g.text(W / 2, H - 4, g.L(["arrow: flux {q}; dashed: gradient", "anak panah: flux {q}; putus-putus: gradient"]), "mu sm", "m");
    },
    note: function (s, r) {
      return [(r.plane ? "With these four nodal temperatures T is a plane, 100 + 20x + 20y, so the gradient is the same at every point: " : "With node 3 at " + fx(s.T3, 0) + " K the xy term is switched on: ∂T/∂x now changes as the point moves in y (not in x), and ∂T/∂y as it moves in x. Here ") + "∂T/∂x = " + sg(r.gx, 1) + " and ∂T/∂y = " + sg(r.gy, 1) + " K/m. The flux is −k times the gradient, q = (" + sg(r.qx, 1) + ", " + sg(r.qy, 1) + ") W/m²: it points down the gradient, away from the hottest node. A larger k gives more flux for the same gradient.",
              (r.plane ? "Dengan empat nodal temperature ini, T ialah satu satah, 100 + 20x + 20y, jadi gradient adalah sama pada setiap titik: " : "Dengan node 3 pada " + fx(s.T3, 0) + " K, term xy dihidupkan: ∂T/∂x kini berubah apabila titik bergerak dalam y (bukan dalam x), dan ∂T/∂y apabila ia bergerak dalam x. Di sini ") + "∂T/∂x = " + sg(r.gx, 1) + " dan ∂T/∂y = " + sg(r.gy, 1) + " K/m. Flux ialah −k kali gradient, q = (" + sg(r.qx, 1) + ", " + sg(r.qy, 1) + ") W/m²: ia menghala menuruni gradient, menjauhi node yang paling panas. k yang lebih besar memberi lebih flux bagi gradient yang sama."];
    }
  });
})();
