/* The Biaxial design calculator of SEAA 4333 (Unit 9), for the frame in shared/calc.js. Version 1.0 (14 Dec 2026).

   cal5  A rectangular column bent about both axes, in the order of Worked Example 9.1 part B and Faded Example 9.2:
           each axis    slender or not, the first-order moments with the imperfection, and for a slender axis the
                        nominal curvature (the steps of calculators 3 and 4, shared/calc_design.js)
           K_r          one K_r for the column, iterated on the area that the design asks for
           screening    EC2 5.8.9(3): both slenderness ratios within 2, and (e_y/h)/(e_z/b) or its inverse
                        within 0.2, with e_y = M_Ed,z/N_Ed and e_z = M_Ed,y/N_Ed; then each axis on its own   Eq. (9.9)
           area         otherwise the enhanced moment of RDF §14: about the axis with the larger M/h', M'_z =
                        M_Ed,z + beta (h'/b') M_Ed,y, beta = 1 - N_Ed/(b h f_ck) >= 0.3                        Eq. (9.10)
           bars         four corner bars and bars between them on the faces; K'_r and M'_Ed for the bars
                        provided; M_Rd about each axis by strain compatibility with every layer of bars
           check        (M_Ed,z/M_Rd,z)^a + (M_Ed,y/M_Rd,y)^a <= 1, a = 1, 1.5, 2 at N_Ed/N_Rd = 0.1, 0.7, 1.0,
                        N_Rd = 0.567 f_ck A_c + f_yd A_s; the imperfection and e_0 about one axis at a time
                        (EC2 5.8.9(2)), the other axis keeping its second-order moment                         Eq. (9.11)
         Not covered: what calculators 3 and 4 leave out, and sections other than a rectangle.

   web/functest_calc.cjs compares every value with the Column Lab's function for both axes (colRun in
   labs/column.html), for its four cases and for random ones, and with the values printed in Worked Example 9.1
   and Faded Example 9.2.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var C = window.RZCalc, K = C && C.col; if (!K) return;
  var F = K.F, T = K.T, hN = K.hN, bi = C.bi, INF = Infinity, FYD = K.FYD, AX = K.AX, AXES = ["z", "y"];

  /* the bars as layers [[depth from the compression face, area]] for bending about a: the corner bars, the bars between
     them on the two faces across the plane of bending, and the bars of the two side faces at their own depths */
  function layers(x, a) {
    var H = a === "z" ? x.h : x.b, ai = x.cnom + x.plink + x.pi / 2, nf = a === "z" ? x.nbf : x.nhf, ns = a === "z" ? x.nhf : x.nbf, Ac = K.barA(x.pc), Ai = K.barA(x.pi), L = [], k, c = H / 2 - x.d2;
    function add(y, A) { for (var j = 0; j < L.length; j++) if (Math.abs(L[j][0] - y) < 1e-9) { L[j][1] += A; return; } L.push([y, A]); }
    add(x.d2, 2 * Ac); add(H - x.d2, 2 * Ac);
    if (nf) { add(ai, nf * Ai); add(H - ai, nf * Ai); }
    for (k = 1; k <= ns; k++) add(x.d2 + k * 2 * c / (ns + 1), 2 * Ai);
    return L.sort(function (p, q) { return p[0] - q[0]; });
  }

  function biaxial(S, v) {
    var x = S.x, braced = v.brace !== "unbraced", sl = {}, st = {}, slA, ok, links, fk = {}, nI, m, D, Kr = 1, rows = [], k, w, Kn, s;
    ["nbf", "nhf"].forEach(function (q) { if (x[q] !== Math.round(x[q])) S.stop("The number of bars on a face is a whole number.", "Bilangan bar pada satu muka ialah nombor bulat."); });
    nI = 2 * x.nbf + 2 * x.nhf;

    /* ---- 1 to 4: each axis */
    S.part("Slender or not, about each axis (Unit 7)", "Slender atau tidak, pada setiap paksi (Unit 7)"); K.common(S);
    AXES.forEach(function (a) { sl[a] = K.slenderSteps(S, v, a, braced); st[a] = S.last; }); slA = AXES.filter(function (a) { return sl[a]; });
    S.part("Effective depths", "Effective depth"); K.depthSteps(S, "pc", AXES);
    S.part("First-order moments with the imperfection", "First-order moment dengan imperfection"); AXES.forEach(function (a) { K.firstOrder(S, v, a, sl[a], braced); });
    if (slA.length) { S.part("Creep and nominal curvature", "Creep dan nominal curvature"); K.creepSteps(S, slA); slA.forEach(function (a) { K.curvSteps(S, a); }); }

    /* ---- 5: the design moments, and with a slender axis the K_r loop on the area the design asks for */
    var H = { z: x.h, y: x.b }, B = { z: x.b, y: x.h };
    function moments(kr) { return { z: K.med(S, v, "z", kr, sl.z, braced), y: K.med(S, v, "y", kr, sl.y, braced) }; }
    function screen(Mz, My) {
      var lr1 = x.lamy / x.lamz, lr2 = 1 / lr1, ey = Mz * 1e3 / x.NEd, ez = My * 1e3 / x.NEd, er1 = ez > 0 ? (ey / x.h) / (ez / x.b) : INF, er2 = er1 > 0 ? 1 / er1 : INF;
      var qz = Mz * 1e3 / x.dz, qy = My * 1e3 / x.dy, gov = qz >= qy ? "z" : "y", bet = Math.max(0.3, 1 - x.NEd * 1e3 / (x.b * x.h * x.fck));
      return { lr1: lr1, lr2: lr2, ey: ey, ez: ez, er1: er1, er2: er2, needed: !(lr1 <= 2 && lr2 <= 2 && (er1 <= 0.2 || er2 <= 0.2)), qz: qz, qy: qy, gov: gov, bet: bet,
        Mp: gov === "z" ? Mz + bet * (x.dz / x.dy) * My : My + bet * (x.dy / x.dz) * Mz };
    }
    function design(mm) { var sc = screen(mm.z.M, mm.y.M), Az, Ay;
      if (sc.needed) return { s: sc, As: K.steel(x.NEd, sc.Mp, H[sc.gov], B[sc.gov], x.d2, x.fck) };
      Az = K.steel(x.NEd, mm.z.M, x.h, x.b, x.d2, x.fck); Ay = K.steel(x.NEd, mm.y.M, x.b, x.h, x.d2, x.fck); return { s: sc, As: Math.max(Az, Ay), Az: Az, Ay: Ay }; }
    for (k = 0; k < 60; k++) {
      m = moments(Kr); D = design(m); if (!slA.length) break;
      w = isFinite(D.As) ? D.As * FYD / (x.Ac * x.fcd) : INF; Kn = isFinite(D.As) ? K.krOf(D.As, x) : 1; rows.push([Kr, m.z.M, m.y.M, D.s, D.As, w, Kn]);
      if (!isFinite(D.As) || Math.abs(Kn - Kr) < 1e-7) { Kr = Kn; break; } Kr = Kn;
    }
    if (slA.length) { m = moments(Kr); D = design(m); }
    s = D.s;
    S.part(slA.length ? "The K<sub>r</sub> loop and the design moments" : "Design moments", slA.length ? "Gelung K<sub>r</sub> dan design moment" : "Design moment");
    if (slA.length) {
      S.text(T("K<sub>r</sub> from 1 until it stops changing", "K<sub>r</sub> dari 1 sehingga ia tidak lagi berubah", "", { ref: "EC2 Eq. 5.36 · Eq. (9.3)", sets: [["Kr", "K_r", Kr, F(3), ""]], outVar: "Kr",
        table: S.grid(["K<sub>r</sub>", "M<sub>Ed,z</sub>", "M<sub>Ed,y</sub>", "M′ (kN m)", "A<sub>s</sub> (mm²)", "ω", bi("new K<sub>r</sub>", "K<sub>r</sub> baharu")],
          K.loopRows(rows, function (r) { return r ? [hN(r[0], 3), hN(r[1], 1), hN(r[2], 1), r[3].needed ? hN(r[3].Mp, 1) + " (" + r[3].gov + ")" : bi("each axis", "setiap paksi"), isFinite(r[4]) ? hN(r[4], 0) : "∞", isFinite(r[5]) ? hN(r[5], 3) : "∞", hN(r[6], 3)] : ["⋮", "", "", "", "", "", ""]; })),
        body: ["One K<sub>r</sub> serves both axes. Each round: the design moments (kN m), the screening and, where a biaxial check is needed, the enhanced moment M′ (parts 6 and 7), the steel area by strain compatibility, ω = A<sub>s</sub>f<sub>yd</sub>/(A<sub>c</sub>f<sub>cd</sub>), and the new K<sub>r</sub> = (1 + ω − n)/(0.6 + ω), not above 1.",
          "Satu K<sub>r</sub> digunakan untuk kedua-dua paksi. Setiap pusingan: design moment (kN m), saringan dan, jika semakan biaxial diperlukan, enhanced moment M′ (bahagian 6 dan 7), luas steel melalui strain compatibility, ω = A<sub>s</sub>f<sub>yd</sub>/(A<sub>c</sub>f<sub>cd</sub>), dan K<sub>r</sub> baharu = (1 + ω − n)/(0.6 + ω), tidak melebihi 1."] }));
      slA.forEach(function (a) { S.calc("M2" + a, "M_{2," + a + "}", x["m2" + a] * x.Kr, F(1), "kNm", T("Second-order moment", "Second-order moment", a, { ref: "Eq. (9.5)", lines: ["K_r \\times \\frac{M_{2," + a + "}}{K_r}", "@Kr@ \\times @m2" + a + "@"] })); });
    }
    AXES.forEach(function (a) { K.medStep(S, "MEd" + a, "M_{Ed," + a + "}", m[a], T("Design moment", "Design moment", a, { ref: sl[a] ? "EC2 5.8.8.2 · Eq. (9.7)" : "Eq. (8.3)" })); fk[a] = "MEd" + a; });

    /* ---- 6: the screening */
    S.part("Is a biaxial check needed?", "Adakah semakan biaxial diperlukan?");
    S.calc("lr", "\\lambda_y/\\lambda_z", s.lr1, F(2), "", T("Ratio of the slenderness ratios", "Nisbah slenderness ratio", "", { ref: "EC2 Eq. 5.38a · Eq. (9.9)", html: "λ<sub>y</sub>/λ<sub>z</sub>", lines: ["\\frac{\\lambda_y}{\\lambda_z}", "\\frac{@lamy@}{@lamz@}"] }));
    S.calc("ey", "e_y", s.ey, F(1), "mm", T("Eccentricity along y", "Eccentricity sepanjang y", "", { ref: "EC2 5.8.9(3)", lines: ["\\frac{M_{Ed,z} \\times 10^3}{N_{Ed}}", "\\frac{@MEdz@ \\times 10^{3}}{@NEd@}"] }));
    S.calc("ez", "e_z", s.ez, F(1), "mm", T("Eccentricity along z", "Eccentricity sepanjang z", "", { ref: "EC2 5.8.9(3)", lines: ["\\frac{M_{Ed,y} \\times 10^3}{N_{Ed}}", "\\frac{@MEdy@ \\times 10^{3}}{@NEd@}"] }));
    var YES = bi("yes", "ya"), NO = bi("no", "tidak"), c1 = s.lr1 <= 2 && s.lr2 <= 2, c2 = s.er1 <= 0.2 || s.er2 <= 0.2, f2 = F(2);
    S.flags.need = s.needed;
    S.text(T("The two conditions of EC2 5.8.9(3)", "Dua syarat EC2 5.8.9(3)", "", { ref: "EC2 Eq. 5.38a, 5.38b · Eq. (9.9)", sets: [["er", "(e_y/h)/(e_z/b)", s.er1, f2, ""]], kind: s.needed ? "warn" : "ok",
      table: S.grid([bi("Condition", "Syarat"), bi("Here", "Di sini"), bi("Met", "Dipenuhi")], [["λ<sub>y</sub>/λ<sub>z</sub> ≤ 2 " + bi("and", "dan") + " λ<sub>z</sub>/λ<sub>y</sub> ≤ 2", f2.html(s.lr1) + "; " + f2.html(s.lr2), c1 ? YES : NO],
        ["(e<sub>y</sub>/h)/(e<sub>z</sub>/b) ≤ 0.2 " + bi("or", "atau") + " (e<sub>z</sub>/b)/(e<sub>y</sub>/h) ≤ 0.2", f2.html(s.er1) + "; " + f2.html(s.er2), c2 ? YES : NO]]),
      body: ["With both conditions met, each axis may be designed on its own; otherwise the two moments are checked together.", "Jika kedua-dua syarat dipenuhi, setiap paksi boleh di-design secara berasingan; jika tidak, kedua-dua moment disemak bersama."],
      out: s.needed ? ["Biaxial check needed", "Semakan biaxial diperlukan"] : ["Each axis on its own", "Setiap paksi berasingan"] }));

    /* ---- 7: the area needed */
    S.part("Steel area needed", "Luas steel yang diperlukan");
    if (s.needed) {
      var g = s.gov, o = g === "z" ? "y" : "z", raw = 1 - x.NEd * 1e3 / (x.b * x.h * x.fck), dg = g === "z" ? "h'" : "b'", dd = g === "z" ? "b'" : "h'";
      S.text(T("Axis of the enhanced moment", "Paksi bagi enhanced moment", "", { ref: "RDF §14 · Eq. (9.10)", out: ["Design " + AX[g][0], "Design " + AX[g][1]],
        body: ["M<sub>Ed,z</sub>/h′ = " + hN(m.z.M, 1) + " × 10³/" + hN(x.dz, 1) + " = " + hN(s.qz, 0) + " kN and M<sub>Ed,y</sub>/b′ = " + hN(m.y.M, 1) + " × 10³/" + hN(x.dy, 1) + " = " + hN(s.qy, 0) + " kN, with h′ = d<sub>z</sub> and b′ = d<sub>y</sub>. The larger is " + AX[g][0] + ": the section is designed " + AX[g][0] + " for one enhanced moment.",
          "M<sub>Ed,z</sub>/h′ = " + hN(m.z.M, 1) + " × 10³/" + hN(x.dz, 1) + " = " + hN(s.qz, 0) + " kN dan M<sub>Ed,y</sub>/b′ = " + hN(m.y.M, 1) + " × 10³/" + hN(x.dy, 1) + " = " + hN(s.qy, 0) + " kN, dengan h′ = d<sub>z</sub> dan b′ = d<sub>y</sub>. Yang lebih besar ialah " + AX[g][1] + ": section di-design " + AX[g][1] + " untuk satu enhanced moment."] }));
      S.calc("bet", "\\beta_N", raw, F(3), "", T("Coefficient β of the enhanced moment", "Faktor β bagi enhanced moment", "", { ref: "RDF §14 · Eq. (9.10)", html: "β", lines: ["1 - \\frac{N_{Ed} \\times 10^3}{b\\,h\\,f_{ck}}", "1 - \\frac{@NEd@ \\times 10^{3}}{@b@ \\times @h@ \\times @fck@}"] }));
      if (raw < 0.3) S.limit("bet", "\\beta_N", "bet", 0.3, T("β is not less than 0.3", "β tidak kurang daripada 0.3", "", { ref: "RDF §14", html: "β" }));
      S.calc("Mp", "M'_" + g, s.Mp, F(1), "kNm", T("Enhanced moment", "Enhanced moment", g, { ref: "RDF §14 · Eq. (9.10)", lines: ["M_{Ed," + g + "} + \\beta\\,\\frac{" + dg + "}{" + dd + "}\\,M_{Ed," + o + "}", "@MEd" + g + "@ + @bet@ \\times \\frac{@d" + g + "@}{@d" + o + "@} \\times @MEd" + o + "@"] }));
      K.chartSteps(S, g === "z" ? "h" : "b", g === "z" ? "b" : "h", "Mp", "Asx");
    } else {
      if (!isFinite(D.As)) S.stop("No amount of steel up to 0.2bh carries this axial force with these moments: the section is too small.", "Tiada luas steel sehingga 0.2bh yang dapat membawa axial force ini dengan moment ini: section terlalu kecil.");
      S.text(T("Each axis on its own", "Setiap paksi berasingan", "", { ref: "Eq. (8.4) to (8.6)", sets: [["Asx", "A_{s,req}", D.As, F(0), "mm2"]], outVar: "Asx",
        body: ["By strain compatibility with d<sub>2</sub> = " + hN(x.d2, 1) + " mm and the bars in two equal layers: " + hN(D.Az, 0) + " mm² for M<sub>Ed,z</sub> and " + hN(D.Ay, 0) + " mm² for M<sub>Ed,y</sub>. The larger is needed.",
          "Melalui strain compatibility dengan d<sub>2</sub> = " + hN(x.d2, 1) + " mm dan bar dalam dua lapisan sama: " + hN(D.Az, 0) + " mm² untuk M<sub>Ed,z</sub> dan " + hN(D.Ay, 0) + " mm² untuk M<sub>Ed,y</sub>. Yang lebih besar diperlukan."] }));
    }

    /* ---- 8: the bars */
    S.part("Steel limits and bars", "Had steel dan bar");
    var ph = F(3, true), bars = x.pc === x.pi || !nI ? (4 + nI) + "H" + ph.html(x.pc) : "4H" + ph.html(x.pc) + " + " + nI + "H" + ph.html(x.pi);
    S.calc("Asp", "A_{s,prov}", 4 * K.barA(x.pc) + nI * K.barA(x.pi), F(0), "mm2", T("Bars provided: " + bars, "Bar yang disediakan: " + bars, "", { ref: "EC2 9.5.2(1), (4)",
      lines: nI ? ["4\\,\\frac{\\pi\\,\\varphi_c^2}{4} + (2n_b + 2n_h)\\,\\frac{\\pi\\,\\varphi_i^2}{4}", "4 \\times \\frac{\\pi \\times @pc@^2}{4} + (2 \\times @nbf@ + 2 \\times @nhf@) \\times \\frac{\\pi \\times @pi@^2}{4}"] : ["4\\,\\frac{\\pi\\,\\varphi_c^2}{4}", "4 \\times \\frac{\\pi \\times @pc@^2}{4}"] }));
    ok = K.limitSteps(S, "Asx");
    if (slA.length) {
      S.calc("omp", "\\omega'", x.Asp * FYD / (x.Ac * x.fcd), F(3), "", T("ω of the bars provided", "ω bagi bar yang disediakan", "", { ref: "Unit 9 §4", lines: ["\\frac{A_{s,prov}\\,f_{yd}}{A_c\\,f_{cd}}", "\\frac{@Asp@ \\times 435}{@Ac@ \\times @fcd@}"] }));
      S.calc("Krp", "K'_r", K.krOf(x.Asp, x), F(3), "", T("K<sub>r</sub> of the bars provided", "K<sub>r</sub> bagi bar yang disediakan", "", { ref: "EC2 Eq. 5.36 · Eq. (9.3)", lines: ["\\frac{1 + \\omega' - n}{0.6 + \\omega'} \\ \\le 1", "\\frac{1 + @omp@ - @n@}{0.6 + @omp@}"] }));
      slA.forEach(function (a) { var mp = K.med(S, v, a, x.Krp, true, braced);
        K.medStep(S, "MEdp" + a, "M'_{Ed," + a + "}", mp, T("Design moment for the bars provided (M′<sub>2</sub> = " + hN(mp.M2, 1) + " kN m)", "Design moment bagi bar yang disediakan (M′<sub>2</sub> = " + hN(mp.M2, 1) + " kN m)", a, { ref: "Eq. (9.7)" })); fk[a] = "MEdp" + a; });
    }

    /* ---- 9: the moment of resistance about each axis */
    S.part("Moment of resistance about each axis", "Moment of resistance pada setiap paksi");
    AXES.forEach(function (a) { K.resistSteps(S, a, layers(x, a)); });

    /* ---- 10: Eq. 5.39, or each axis on its own */
    var stepCheck;
    if (s.needed) {
      S.part("Biaxial check", "Semakan biaxial");
      S.calc("NRd", "N_{Rd}", (0.567 * x.fck * x.Ac + FYD * x.Asp) / 1e3, F(0), "kN", T("Axial resistance", "Axial resistance", "", { ref: "EC2 5.8.9(4) · Eq. (9.11)", lines: ["\\frac{0.567 f_{ck}\\,A_c + f_{yd}\\,A_{s,prov}}{10^3}", "\\frac{0.567 \\times @fck@ \\times @Ac@ + 435 \\times @Asp@}{10^{3}}"] }));
      S.calc("rN", "N_{Ed}/N_{Rd}", x.NEd / x.NRd, F(3), "", T("Axial force ratio", "Nisbah axial force", "", { ref: "EC2 5.8.9(4)", html: "N<sub>Ed</sub>/N<sub>Rd</sub>", lines: ["\\frac{N_{Ed}}{N_{Rd}}", "\\frac{@NEd@}{@NRd@}"] }));
      var r = x.rN, aexp = r <= 0.1 ? 1 : r >= 1 ? 2 : r <= 0.7 ? 1 + (r - 0.1) / 0.6 * 0.5 : 1.5 + (r - 0.7) / 0.3 * 0.5;
      S.calc("aexp", "a", aexp, F(3), "", T("Exponent a", "Eksponen a", "", { ref: "EC2 5.8.9(4) · Eq. (9.11)", lines: r <= 0.1 ? ["1.0 \\ \\ (N_{Ed}/N_{Rd} \\le 0.1)"] : r >= 1 ? ["2.0 \\ \\ (N_{Ed}/N_{Rd} \\ge 1.0)"]
        : r <= 0.7 ? ["1.0 + 0.5\\,\\frac{N_{Ed}/N_{Rd} - 0.1}{0.7 - 0.1}", "1.0 + 0.5 \\times \\frac{@rN@ - 0.1}{0.6}"] : ["1.5 + 0.5\\,\\frac{N_{Ed}/N_{Rd} - 0.7}{1.0 - 0.7}", "1.5 + 0.5 \\times \\frac{@rN@ - 0.7}{0.3}"],
        why: ["a = 1.0, 1.5 and 2.0 at N<sub>Ed</sub>/N<sub>Rd</sub> = 0.1, 0.7 and 1.0, with straight lines between.", "a = 1.0, 1.5 dan 2.0 pada N<sub>Ed</sub>/N<sub>Rd</sub> = 0.1, 0.7 dan 1.0, dengan garis lurus di antaranya."] }));
      var kr = slA.length ? x.Krp : 1, mN = { z: K.med(S, v, "z", kr, sl.z, braced, true).M, y: K.med(S, v, "y", kr, sl.y, braced, true).M };
      var cs = [{ a: "z", mz: x[fk.z], my: mN.y }, { a: "y", mz: mN.z, my: x[fk.y] }];
      S.text(T("The imperfection about one axis at a time", "Imperfection pada satu paksi pada satu masa", "", { ref: "EC2 5.8.9(2)", sets: [["MNz", "M^{o}_{Ed,z}", mN.z, F(1), "kNm"], ["MNy", "M^{o}_{Ed,y}", mN.y, F(1), "kNm"]], out: ["Two cases", "Dua kes"],
        table: S.grid([bi("Case", "Kes"), "M<sub>Ed,z</sub> (kN m)", "M<sub>Ed,y</sub> (kN m)"], cs.map(function (c) { return [bi("Imperfection " + AX[c.a][0], "Imperfection " + AX[c.a][1]), hN(c.mz, 1), hN(c.my, 1)]; })),
        body: ["The imperfection and the minimum eccentricity are taken about one axis only, the one where they do more harm. The other axis keeps its analysed moments, and its second-order moment if it is slender. Both cases are checked.",
          "Imperfection dan minimum eccentricity diambil pada satu paksi sahaja, iaitu paksi yang lebih terjejas. Paksi yang satu lagi mengekalkan moment daripada analisis, dan second-order moment-nya jika ia slender. Kedua-dua kes disemak."] }));
      cs.forEach(function (c, j) { var tz = Math.pow(c.mz / x.MRdz, aexp), ty = Math.pow(c.my / x.MRdy, aexp);
        S.calc("u" + (j + 1), "\\Sigma_" + c.a, tz + ty, F(2), "", T("Eq. 5.39, imperfection " + AX[c.a][0], "Eq. 5.39, imperfection " + AX[c.a][1], "", { ref: "EC2 Eq. 5.39 · Eq. (9.11)", html: "Σ<sub>" + c.a + "</sub>",
          lines: ["\\left(\\frac{M_{Ed,z}}{M_{Rd,z}}\\right)^{a} + \\left(\\frac{M_{Ed,y}}{M_{Rd,y}}\\right)^{a}", "\\left(\\frac{" + S.n(c.mz, 1) + "}{@MRdz@}\\right)^{@aexp@} + \\left(\\frac{" + S.n(c.my, 1) + "}{@MRdy@}\\right)^{@aexp@}", S.n(tz, 3) + " + " + S.n(ty, 3)] })); });
      var big = Math.max(x.u1, x.u2);
      ok = !S.compare("fail", ["\\max(\\Sigma_z,\\ \\Sigma_y) = " + S.n(big, 2), big], ["1", 1 + 1e-9], T("Both cases against 1", "Kedua-dua kes berbanding 1", "", { ref: "EC2 Eq. 5.39",
        above: { box: ["<b>The sum exceeds 1:</b> the section fails under the two moments together. Add steel.", "<b>Jumlah melebihi 1:</b> section gagal di bawah dua moment itu bersama. Tambah steel."], out: ["Fails", "Gagal"], kind: "bad" },
        below: { box: ["<b>Both sums are within 1:</b> the section passes under the two moments together.", "<b>Kedua-dua jumlah tidak melebihi 1:</b> section lulus di bawah dua moment itu bersama."], out: ["Passes", "Lulus"], kind: "ok" } })) && ok;
      stepCheck = S.last;
    } else {
      S.part("Each axis against its moment of resistance", "Setiap paksi berbanding moment of resistance");
      AXES.forEach(function (a) { ok = K.passStep(S, a, fk[a]) && ok; }); stepCheck = S.last;
    }

    /* ---- 11: links */
    S.part("Links", "Link");
    links = K.linkSteps(S, nI && x.pi > x.pc ? "pi" : "pc", nI && x.pi < x.pc ? "pi" : "pc"); ok = ok && links[2];
    if (nI) {
      var farOf = function (n, c) { return n > 0 ? Math.floor((n + 1) / 2) * 2 * c / (n + 1) : 0; }, far = Math.max(farOf(x.nbf, x.b / 2 - x.d2), farOf(x.nhf, x.h / 2 - x.d2));
      S.set("far", "s_{far}", far, F(0), "mm", ["step", "?"]);
      S.text(T("Bars between the corners", "Bar di antara penjuru", "", { ref: "EC2 9.5.3(6)", kind: far <= 150 ? "ok" : "warn", out: far <= 150 ? ["Within 150 mm", "Dalam 150 mm"] : ["Add a link or tie", "Tambah link atau tie"],
        body: ["The bar furthest from a corner bar is " + hN(far, 0) + " mm from it, centre to centre. " + (far <= 150 ? "That is within 150 mm, so the corners of the links restrain every bar." : "That is more than 150 mm: a bar in a compression zone that far from a restrained bar needs a link or tie of its own."),
          "Bar yang paling jauh dari bar penjuru berada " + hN(far, 0) + " mm darinya, pusat ke pusat. " + (far <= 150 ? "Ini dalam lingkungan 150 mm, jadi penjuru link menahan setiap bar." : "Ini melebihi 150 mm: bar dalam zon compression yang sejauh itu dari bar yang ditahan memerlukan link atau tie sendiri.")] }));
    }
    S.flags.ok = ok;
    var sum = [];
    AXES.forEach(function (a) { sum.push("lam" + a, "lim" + a, [["Slenderness " + AX[a][0], "Slenderness " + AX[a][1]], sl[a] ? ["Slender", "Slender"] : ["Non-slender", "Non-slender"], st[a]]); });
    if (slA.length) sum.push("Kr");
    sum.push(fk.z, fk.y, "Asx", "Asp", "MRdz", "MRdy"); if (s.needed) sum.push("u1", "u2");
    sum.push([["Section with " + bars, "Section dengan " + bars], ok ? ["Adequate", "Memadai"] : ["Not adequate", "Tidak memadai"], stepCheck], [["Links", "Link"], [links[0], links[0]], links[1]]);
    S.summary(sum);
  }

  function mom(a) { return [{ k: "M" + a + "t", tex: "M_{" + a + ",top}", unit: "kNm", min: 0, max: 5000, en: "First-order moment " + AX[a][0] + " at the top (its size, without sign)", ms: "First-order moment " + AX[a][1] + " di atas (saiznya, tanpa tanda)" },
    { k: "M" + a + "b", tex: "M_{" + a + ",bot}", unit: "kNm", min: 0, max: 5000, en: "First-order moment " + AX[a][0] + " at the bottom (its size, without sign)", ms: "First-order moment " + AX[a][1] + " di bawah (saiznya, tanpa tanda)" },
    K.CURV("c" + a, "The moments " + AX[a][0] + " bend the column in", "Moment " + AX[a][1] + " melenturkan column dalam")]; }
  C.add({ id: "cal5",
    inputs: [{ type: "head", en: "Section and materials", ms: "Section dan bahan" },
      { k: "b", tex: "b", unit: "mm", min: 150, max: 2000, en: "Section width, along the z-axis", ms: "Lebar section, sepanjang paksi z" },
      { k: "h", tex: "h", unit: "mm", min: 150, max: 2000, en: "Section depth, along the y-axis: the side in the plane of bending about z", ms: "Kedalaman section, sepanjang paksi y: sisi dalam satah bending pada paksi z" },
      { k: "fck", tex: "f_{ck}", unit: "N/mm2", min: 20, max: 50, en: "Concrete strength", ms: "Kekuatan konkrit" }, { type: "head", en: "Column", ms: "Column" }, K.BRACE,
      { k: "l0z", tex: "l_{0,z}", unit: "mm", min: 500, max: 30000, en: "Effective length in the plane of bending about z (calculator 1)", ms: "Effective length dalam satah bending pada paksi z (kalkulator 1)" },
      { k: "l0y", tex: "l_{0,y}", unit: "mm", min: 500, max: 30000, en: "Effective length in the plane of bending about y (calculator 1)", ms: "Effective length dalam satah bending pada paksi y (kalkulator 1)" },
      { type: "head", en: "Design axial force and first-order end moments", ms: "Design axial force dan first-order end moment" }, { k: "NEd", tex: "N_{Ed}", unit: "kN", min: 1, max: 50000, en: "Design axial force", ms: "Design axial force" }]
      .concat(mom("z"), mom("y"), [{ type: "head", en: "Cover and bars", ms: "Cover dan bar" }], K.COVER, [
        { k: "pc", tex: "\\varphi_c", unit: "mm", min: 12, max: 40, en: "Size of the four corner bars", ms: "Saiz empat bar penjuru" },
        { k: "nbf", tex: "n_b", min: 0, max: 8, en: "Bars between the corners on each of the two faces along z (the b faces)", ms: "Bar di antara penjuru pada setiap satu daripada dua muka sepanjang z (muka b)" },
        { k: "nhf", tex: "n_h", min: 0, max: 8, en: "Bars between the corners on each of the two faces along y (the h faces)", ms: "Bar di antara penjuru pada setiap satu daripada dua muka sepanjang y (muka h)" },
        { k: "pi", tex: "\\varphi_i", unit: "mm", min: 12, max: 40, en: "Size of the bars between the corners", ms: "Saiz bar di antara penjuru" },
        { type: "head", en: "Fixed in this course", ms: "Ditetapkan dalam kursus ini" }, K.FYKC], K.CREEP),
    presets: [
      { en: "Worked Example 9.1 (B), 8H20", ms: "Worked Example 9.1 (B), 8H20", v: { b: 300, h: 300, fck: 30, brace: "braced", l0z: 5000, l0y: 5000, NEd: 1000, Mzt: 40, Mzb: 40, cz: "single", Myt: 0, Myb: 0, cy: "single", cnom: 30, plink: 6, pc: 20, nbf: 1, nhf: 1, pi: 20 } },
      { en: "Faded Example 9.2, 4H20", ms: "Faded Example 9.2, 4H20", v: { b: 400, h: 400, fck: 30, brace: "braced", l0z: 1806, l0y: 1806, NEd: 2400, Mzt: 90, Mzb: 60, cz: "double", Myt: 0, Myb: 0, cy: "single", cnom: 30, plink: 6, pc: 20, nbf: 0, nhf: 0, pi: 20 } },
      { en: "One axis dominates", ms: "Satu paksi mendominasi", v: { b: 300, h: 500, fck: 30, brace: "braced", l0z: 3000, l0y: 3000, NEd: 1200, Mzt: 220, Mzb: 110, cz: "double", Myt: 15, Myb: 8, cy: "double", cnom: 30, plink: 6, pc: 20, nbf: 0, nhf: 0, pi: 20 } }],
    run: biaxial });
})();
