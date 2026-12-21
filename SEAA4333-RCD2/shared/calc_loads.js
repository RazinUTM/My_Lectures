/* The Load on column calculator of SEAA 4333, for the frame in shared/calc.js. Version 1.0 (14 Dec 2026).

   cal2  The design axial force and the moments of a column at one floor of a braced frame, from the loads on
         the beams that meet it there (the lecturer's Example 2, "Axial load and moment in column"; RDF §11):
           design loads   w_max = 1.35 g_k + 1.5 q_k; w_min = 1.35 g_k
           axial force    N_Ed = force from above + w_max (L_1 + L_2)/2 of the beams in each plane
                          + 1.35 × 25 kN/m3 × b h H_l (the column below the floor)
           stiffness      K = I/L, the columns over their storey heights, the beams over their spans
           joint          ΔM = w_max L_long^2/12 - w_min L_short^2/12: the maximum load on the longer span,
                          the minimum on the shorter
           columns        M = ΔM K_c/(K_c,upper + K_c,lower + 0.5 K_b1 + 0.5 K_b2)
         One floor at a time, from the roof down: the axial force of one run is typed as the force from above
         of the next. Span 0 means no beam on that side; height 0 above means no column above (the roof).
         Not covered: point loads, beams of different sections or loads on the two sides, the wind.

   web/functest_calc.cjs compares the three floors of Example 2 with the values of the lecture slides, and
   random cases with the formulas written out again in the test.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var C = window.RZCalc; if (!C) return;
  var F = C.fix, E = C.eng;
  var AX = { z: ["about z", "pada paksi z"], y: ["about y", "pada paksi y"] }, PL = { z: ["in the plane of bending about z", "dalam satah bending pada paksi z"], y: ["in the plane of bending about y", "dalam satah bending pada paksi y"] };
  function T(en, ms, a, more) { var o = { en: en + (a ? " (" + AX[a][0] + ")" : ""), ms: ms + (a ? " (" + AX[a][1] + ")" : "") }; for (var k in more || {}) o[k] = more[k]; return o; }

  function loads(S) {
    var x = S.x, AXES = ["z", "y"], sp = {}, side = { z: "h", y: "b" }, other = { z: "b", y: "h" }, up = x.Hu > 0, terms = [], rows;
    AXES.forEach(function (a) {
      sp[a] = [["L1" + a, x["L1" + a]], ["L2" + a, x["L2" + a]]].filter(function (p) { return p[1] > 0; });
      sp[a].forEach(function (p) { if (p[1] < 1000) S.stop("A beam span is 0 (no beam on that side) or at least 1000 mm: check " + S.v[p[0]].html + ".", "Span beam ialah 0 (tiada beam pada sisi itu) atau sekurang-kurangnya 1000 mm: semak " + S.v[p[0]].html + "."); });
    });
    if (up && x.Hu < 500) S.stop("The height of the column above is 0 (no column above) or at least 500 mm.", "Ketinggian column di atas ialah 0 (tiada column di atas) atau sekurang-kurangnya 500 mm.");

    /* ---- 1 */
    S.part("Design loads on the beams", "Design load pada beam");
    AXES.forEach(function (a) {
      if (!sp[a].length) return;
      S.calc("wmax" + a, "w_{max," + a + "}", 1.35 * x["gk" + a] + 1.5 * x["qk" + a], F(2), "kN/m", T("Maximum design load", "Design load maksimum", a, { ref: "EN 1990 Table A1.2(B)", lines: ["1.35\\,g_{k," + a + "} + 1.5\\,q_{k," + a + "}", "1.35 \\times @gk" + a + "@ + 1.5 \\times @qk" + a + "@"] }));
      S.calc("wmin" + a, "w_{min," + a + "}", 1.35 * x["gk" + a], F(2), "kN/m", T("Minimum design load", "Design load minimum", a, { ref: "EN 1990 Table A1.2(B)", lines: ["1.35\\,g_{k," + a + "}", "1.35 \\times @gk" + a + "@"],
        why: a === "z" || !sp.z.length ? ["The minimum load is the permanent action alone, with the same factor 1.35 (the single-source rule).", "Load minimum ialah permanent action sahaja, dengan faktor 1.35 yang sama (single-source rule)."] : null }));
    });
    if (!sp.z.length && !sp.y.length) S.text(T("No beams at this floor", "Tiada beam di lantai ini", "", { ref: "", body: ["No beam frames into the column at this floor: only the force from above and the self-weight act.", "Tiada beam yang masuk ke column di lantai ini: hanya daya dari atas dan self-weight yang bertindak."], out: ["No beams", "Tiada beam"] }));

    /* ---- 2 */
    S.part("Axial force in the column below the floor", "Axial force dalam column di bawah lantai");
    AXES.forEach(function (a) {
      if (!sp[a].length) return;
      var two = sp[a].length === 2, L = two ? x["L1" + a] + x["L2" + a] : sp[a][0][1];
      S.calc("Nb" + a, "N_{b," + a + "}", x["wmax" + a] * L / 2 / 1e3, F(1), "kN", T("From the beams " + PL[a][0], "Daripada beam " + PL[a][1], "", { ref: "RDF §11",
        lines: two ? ["w_{max," + a + "}\\,\\frac{L_{b1," + a + "} + L_{b2," + a + "}}{2 \\times 10^{3}}", "@wmax" + a + "@ \\times \\frac{@L1" + a + "@ + @L2" + a + "@}{2 \\times 10^{3}}"]
          : ["w_{max," + a + "}\\,\\frac{" + S.v[sp[a][0][0]].tex + "}{2 \\times 10^{3}}", "@wmax" + a + "@ \\times \\frac{@" + sp[a][0][0] + "@}{2 \\times 10^{3}}"],
        why: a === "z" || !sp.z.length ? ["Each beam hands half of its load to the column at each end; the maximum load is on every span for the largest axial force.", "Setiap beam menyerahkan separuh load-nya kepada column di setiap hujung; load maksimum pada semua span untuk axial force terbesar."] : null }));
      terms.push("Nb" + a);
    });
    S.calc("Nsw", "N_{sw}", 1.35 * 25 * x.b * x.h * x.Hl / 1e9, F(1), "kN", T("Self-weight of the column below", "Self-weight column di bawah", "", { ref: "25 kN/m³", lines: ["1.35 \\times 25 \\times \\frac{b\\,h\\,H_l}{10^{9}}", "1.35 \\times 25 \\times \\frac{@b@ \\times @h@ \\times @Hl@}{10^{9}}"] }));
    terms.push("Nsw");
    S.calc("NEd", "N_{Ed}", x.Nab + terms.reduce(function (t, k) { return t + x[k]; }, 0), F(1), "kN", T("Design axial force", "Design axial force", "", { ref: "RDF §11",
      lines: ["N_{above} + " + terms.map(function (k) { return S.v[k].tex; }).join(" + "), "@Nab@ + " + terms.map(function (k) { return "@" + k + "@"; }).join(" + ")],
      why: ["Type this value as the force from above when you go down to the next floor.", "Taip nilai ini sebagai daya dari atas apabila anda turun ke lantai seterusnya."] }));

    /* ---- 3 */
    var any = sp.z.length || sp.y.length;
    if (any) S.part("Stiffnesses", "Stiffness");
    AXES.forEach(function (a) {
      if (!sp[a].length) return;
      var s = side[a], o = other[a], sum, tex = [], num = [];
      S.calc("Ic" + a, "I_{c," + a + "}", x[o] * Math.pow(x[s], 3) / 12, E(9, 4), "mm4", T("Second moment of area of the column", "Second moment of area column", a, { ref: "Statics", lines: ["\\frac{" + o + "\\," + s + "^3}{12}", "\\frac{@" + o + "@ \\times @" + s + "@^3}{12}"] }));
      if (up) S.calc("Kcu" + a, "K_{cu," + a + "}", x["Ic" + a] / x.Hu, E(5, 4), "mm3", T("Stiffness of the column above", "Stiffness column di atas", a, { ref: "K = I/L", lines: ["\\frac{I_{c," + a + "}}{H_u}", "\\frac{@Ic" + a + "@}{@Hu@}"] }));
      S.calc("Kcl" + a, "K_{cl," + a + "}", x["Ic" + a] / x.Hl, E(5, 4), "mm3", T("Stiffness of the column below", "Stiffness column di bawah", a, { ref: "K = I/L", lines: ["\\frac{I_{c," + a + "}}{H_l}", "\\frac{@Ic" + a + "@}{@Hl@}"] }));
      S.calc("Ib" + a, "I_{b," + a + "}", x["bb" + a] * Math.pow(x["hb" + a], 3) / 12, E(9, 4), "mm4", T("Second moment of area of a beam", "Second moment of area satu beam", a, { ref: "Statics", lines: ["\\frac{b_{b," + a + "}\\,h_{b," + a + "}^{\\,3}}{12}", "\\frac{@bb" + a + "@ \\times @hb" + a + "@^3}{12}"] }));
      sp[a].forEach(function (p) { var n = p[0].charAt(1), key = "Kb" + n + a; p.push(key);
        S.calc(key, "K_{b" + n + "," + a + "}", x["Ib" + a] / p[1], E(5, 4), "mm3", T("Stiffness of beam " + n, "Stiffness beam " + n, a, { ref: "K = I/L", lines: ["\\frac{I_{b," + a + "}}{" + S.v[p[0]].tex + "}", "\\frac{@Ib" + a + "@}{@" + p[0] + "@}"] })); });
      sum = (up ? x["Kcu" + a] : 0) + x["Kcl" + a]; if (up) { tex.push("K_{cu," + a + "}"); num.push("@Kcu" + a + "@"); } tex.push("K_{cl," + a + "}"); num.push("@Kcl" + a + "@");
      sp[a].forEach(function (p) { sum += 0.5 * x[p[2]]; tex.push("0.5K_{b" + p[0].charAt(1) + "," + a + "}"); num.push("0.5 \\times @" + p[2] + "@"); });
      S.calc("SK" + a, "\\textstyle\\sum K_" + a, sum, E(5, 4), "mm3", T("Stiffness of the joint", "Stiffness joint", a, { ref: "RDF §11", html: "ΣK<sub>" + a + "</sub>", lines: [tex.join(" + "), num.join(" + ")],
        why: a === "z" || !sp.z.length ? ["One free joint: the far ends of the columns and beams are taken as fixed, and each beam counts at half its stiffness.", "One free joint: hujung jauh column dan beam dianggap fixed, dan setiap beam dikira pada separuh stiffness-nya."] : null }));
    });

    /* ---- 4 and 5 */
    if (any) S.part("Out-of-balance moment at the joint", "Out-of-balance moment di joint");
    AXES.forEach(function (a) {
      if (!sp[a].length) return;
      var q = sp[a];
      if (q.length === 2) {
        var lg = q[0][1] > q[1][1] ? q[0] : q[1], sh = lg === q[0] ? q[1] : q[0];          /* equal spans: the maximum load on span 2 */
        S.calc("M2" + a, "M_{2," + a + "}", x["wmax" + a] * lg[1] * lg[1] / 12 / 1e6, F(1), "kNm", T("Fixed-end moment, maximum load on the longer span", "Fixed-end moment, load maksimum pada span yang lebih panjang", a, { ref: "wL²/12",
          lines: ["\\frac{w_{max," + a + "}\\," + S.v[lg[0]].tex + "^{\\,2}}{12 \\times 10^{6}}", "\\frac{@wmax" + a + "@ \\times @" + lg[0] + "@^2}{12 \\times 10^{6}}"] }));
        S.calc("M1" + a, "M_{1," + a + "}", x["wmin" + a] * sh[1] * sh[1] / 12 / 1e6, F(1), "kNm", T("Fixed-end moment, minimum load on the shorter span", "Fixed-end moment, load minimum pada span yang lebih pendek", a, { ref: "wL²/12",
          lines: ["\\frac{w_{min," + a + "}\\," + S.v[sh[0]].tex + "^{\\,2}}{12 \\times 10^{6}}", "\\frac{@wmin" + a + "@ \\times @" + sh[0] + "@^2}{12 \\times 10^{6}}"] }));
        S.calc("dM" + a, "\\Delta M_" + a, x["M2" + a] - x["M1" + a], F(1), "kNm", T("Out-of-balance moment", "Out-of-balance moment", a, { ref: "RDF §11", html: "ΔM<sub>" + a + "</sub>", lines: ["M_{2," + a + "} - M_{1," + a + "}", "@M2" + a + "@ - @M1" + a + "@"],
          why: ["This arrangement of the loads gives the largest moment in the columns.", "Susunan load ini memberi moment terbesar dalam column."] }));
      } else S.calc("dM" + a, "\\Delta M_" + a, x["wmax" + a] * q[0][1] * q[0][1] / 12 / 1e6, F(1), "kNm", T("Out-of-balance moment: one beam only", "Out-of-balance moment: satu beam sahaja", a, { ref: "wL²/12", html: "ΔM<sub>" + a + "</sub>",
        lines: ["\\frac{w_{max," + a + "}\\," + S.v[q[0][0]].tex + "^{\\,2}}{12 \\times 10^{6}}", "\\frac{@wmax" + a + "@ \\times @" + q[0][0] + "@^2}{12 \\times 10^{6}}"],
        why: ["An edge column: nothing on the other side balances the fixed-end moment of the beam.", "Edge column: tiada apa pada sisi yang satu lagi untuk mengimbangi fixed-end moment beam itu."] }));
    });
    S.part("Moments in the columns", "Moment dalam column");
    rows = ["NEd"];
    AXES.forEach(function (a) {
      if (!sp[a].length) { S.text(T("No beam in this plane", "Tiada beam dalam satah ini", a, { ref: "", body: ["No beam frames in in this plane at this floor, so the floor gives the column no moment " + AX[a][0] + ".", "Tiada beam yang masuk dalam satah ini di lantai ini, jadi lantai ini tidak memberi column sebarang moment " + AX[a][1] + "."],
        sets: [["Ml" + a, "M_{lower," + a + "}", 0, F(1), "kNm"]], outVar: "Ml" + a })); rows.push("Ml" + a); return; }
      if (up) { S.calc("Mu" + a, "M_{upper," + a + "}", x["dM" + a] * x["Kcu" + a] / x["SK" + a], F(1), "kNm", T("At the bottom of the column above", "Di hujung bawah column di atas", a, { ref: "RDF §11",
        lines: ["\\Delta M_" + a + "\\,\\frac{K_{cu," + a + "}}{\\textstyle\\sum K_" + a + "}", "@dM" + a + "@ \\times \\frac{@Kcu" + a + "@}{@SK" + a + "@}"] })); }
      S.calc("Ml" + a, "M_{lower," + a + "}", x["dM" + a] * x["Kcl" + a] / x["SK" + a], F(1), "kNm", T("At the top of the column below", "Di hujung atas column di bawah", a, { ref: "RDF §11",
        lines: ["\\Delta M_" + a + "\\,\\frac{K_{cl," + a + "}}{\\textstyle\\sum K_" + a + "}", "@dM" + a + "@ \\times \\frac{@Kcl" + a + "@}{@SK" + a + "@}"],
        why: a === "z" || !sp.z.length ? ["Where the column below stands on a footing designed for the moment, half of this moment carries over to its base, in double curvature.", "Jika column di bawah berdiri di atas footing yang di-design untuk moment, separuh daripada moment ini dibawa ke base-nya, dalam double curvature."] : null }));
      rows.push("Ml" + a); if (up) rows.push("Mu" + a);
    });
    S.summary(rows);
  }

  function beamInputs(a) {
    return [{ type: "head", en: "Beams at this floor, " + PL[a][0], ms: "Beam di lantai ini, " + PL[a][1] },
      { k: "bb" + a, tex: "b_{b," + a + "}", unit: "mm", min: 100, max: 1500, en: "Width of these beams", ms: "Lebar beam ini" }, { k: "hb" + a, tex: "h_{b," + a + "}", unit: "mm", min: 150, max: 2500, en: "Depth of these beams", ms: "Kedalaman beam ini" },
      { k: "L1" + a, tex: "L_{b1," + a + "}", unit: "mm", min: 0, max: 20000, en: "Span of the beam on one side (0: no beam on that side)", ms: "Span beam pada satu sisi (0: tiada beam pada sisi itu)" },
      { k: "L2" + a, tex: "L_{b2," + a + "}", unit: "mm", min: 0, max: 20000, en: "Span of the beam on the other side (0: no beam on that side)", ms: "Span beam pada sisi yang satu lagi (0: tiada beam pada sisi itu)" },
      { k: "gk" + a, tex: "g_{k," + a + "}", unit: "kN/m", min: 0, max: 500, en: "Characteristic permanent load on these beams, self-weight included", ms: "Characteristic permanent load pada beam ini, termasuk self-weight" },
      { k: "qk" + a, tex: "q_{k," + a + "}", unit: "kN/m", min: 0, max: 500, en: "Characteristic variable load on these beams", ms: "Characteristic variable load pada beam ini" }];
  }
  var BEAMS = { bbz: 250, hbz: 500, L1z: 8000, L2z: 6000, bby: 250, hby: 400, L1y: 4000, L2y: 4000, b: 275, h: 350 };
  function preset(en, ms, v) { for (var k in BEAMS) v[k] = BEAMS[k]; return { en: en, ms: ms, v: v }; }
  C.add({ id: "cal2",
    inputs: [{ type: "head", en: "Column", ms: "Column" },
      { k: "b", tex: "b", unit: "mm", min: 150, max: 2000, en: "Section width, along the z-axis", ms: "Lebar section, sepanjang paksi z" },
      { k: "h", tex: "h", unit: "mm", min: 150, max: 2000, en: "Section depth, along the y-axis: the side in the plane of bending about z", ms: "Kedalaman section, sepanjang paksi y: sisi dalam satah bending pada paksi z" },
      { k: "Hu", tex: "H_u", unit: "mm", min: 0, max: 15000, en: "Height of the column above this floor (0: no column above, the roof)", ms: "Ketinggian column di atas lantai ini (0: tiada column di atas, bumbung)" },
      { k: "Hl", tex: "H_l", unit: "mm", min: 500, max: 15000, en: "Height of the column below this floor", ms: "Ketinggian column di bawah lantai ini" },
      { k: "Nab", tex: "N_{above}", unit: "kN", min: 0, max: 50000, en: "Design axial force from the column above (0 at the roof)", ms: "Design axial force daripada column di atas (0 di bumbung)" }].concat(beamInputs("z"), beamInputs("y")),
    presets: [preset("Example 2: roof", "Example 2: bumbung", { Hu: 0, Hl: 4000, Nab: 0, gkz: 20, qkz: 6, gky: 8, qky: 3 }),
      preset("Example 2: 1st level", "Example 2: aras 1", { Hu: 4000, Hl: 5000, Nab: 326.2, gkz: 27, qkz: 12, gky: 15, qky: 7 }),
      preset("Example 2: ground", "Example 2: aras ground", { Hu: 5000, Hl: 1500, Nab: 846.6, gkz: 7.8, qkz: 0, gky: 7.8, qky: 0 })],
    run: loads });
})();
