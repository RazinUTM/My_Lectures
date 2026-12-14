/* The column design calculators of SEAA 4333 (Units 8 and 9), for the frame in shared/calc.js. Version 1.0 (14 Dec 2026).

   cal3  Short column design: bending about one axis of a non-slender rectangular column (Unit 8, in the order of
         Worked Example 8.1): slenderness, cover to d2, the design moment, the design chart, the steel limits and
         the bars, the direct check by strain compatibility, the links.
   cal4  Slender column design: the same column when it is slender (Unit 9, Worked Example 9.1 part A): the
         nominal curvature method with the K_r loop.
   The steps the two share, and the section itself, are also used by the biaxial calculator (calc_biaxial.js).

   The course method (Unit 8 Notes §1 to §6, Unit 9 Notes §2 to §4; DECISIONS.md):
     imperfection   e_i = l_0/400; M_02 = |M|max + N_Ed e_i; M_01 = |M|min + N_Ed e_i                    Eq. (8.1), (8.2)
     minimum        e_0 = max(h/30, 20 mm); non-slender M_Ed = max(M_02, N_Ed e_0)                        Eq. (8.3)
     section        block 0.567 f_ck over s = min(0.8x, h); 0.0035 at the compression face for x <= h, the
                    pivot 0.002 at 3h/7 for x > h; steel E_s = 200 kN/mm2, f_yd = 0.87 f_yk; bars in two
                    layers; concrete displaced by the bars ignored; moments about h/2                     Eq. (8.4) to (8.6)
     chart          nu = N/(b h f_ck), mu = M/(b h^2 f_ck), omega = A_s f_yk/(b h f_ck); d2/h to two decimals,
                    that chart or the next larger (0.10, 0.15, 0.20)                                      Eq. (8.9)
     limits         A_s,min = max(0.10 N_Ed/f_yd, 0.002 A_c); A_s,max = 0.04 A_c                          Eq. (8.10)
     links          size >= max(6, bar/4); s_cl,max = min(20 bar, lesser side, 400), 0.6 of it near beams
                    and at laps; multiples of 25 mm                                                       Eq. (8.12)
     slender        M_0e = 0.6|M|max +/- 0.4|M|min + N_Ed e_i >= 0.4 M_02; 1/r_0 = e_yd/(0.45 d);
                    K_r = (1 + w - n)/(0.6 + w) <= 1, w = A_s f_yd/(A_c f_cd); K_phi = 1 + beta phi_ef >= 1,
                    beta = 0.35 + f_ck/200 - lambda/150; M_2 = N_Ed K_r K_phi (1/r_0) l_0^2/10; braced
                    M_Ed = max(M_02, M_0e + M_2, M_01 + 0.5 M_2, N_Ed e_0), unbraced max(M_02 + M_2, N_Ed e_0) Eq. (9.2) to (9.7)
     creep          phi(inf, t_0) from EC2 Annex B (RH 80 %, t_0 = 30 days, cement class R); phi_ef =
                    0.67 phi; 0 where EC2 5.8.4(4) allows
   Not covered: the cover itself (bond, durability, fire: c_nom is typed), bars of two sizes or in more than two
   layers (see the biaxial calculator), f_yk other than 500, concrete above C50/60.

   The numbers are worked out here at full precision, by code written for this file. web/functest_calc.cjs
   compares them with the Column Lab's own functions (designCalc, sixCalc, asReq8, mrd8, phiAnnexB9 in
   labs/column.html) and with the values printed in Worked Examples 8.1, 8.2 and 9.1.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var C = window.RZCalc; if (!C) return;
  var F = C.fix, E = C.eng, bi = C.bi, INF = Infinity, ES = 200000, FYK = 500, FYD = 0.87 * FYK, EYD = FYD / ES;
  var AX = { z: ["about z", "pada paksi z"], y: ["about y", "pada paksi y"] };
  function T(en, ms, a, more) { var o = { en: en + (a ? " (" + AX[a][0] + ")" : ""), ms: ms + (a ? " (" + AX[a][1] + ")" : "") }; for (var k in more || {}) o[k] = more[k]; return o; }
  function hN(v, d) { return F(d).html(v); }
  function barA(d) { return Math.PI * d * d / 4; }

  /* ======================================================================================= the section under N and M
     bars: [[depth from the compression face in mm, area in mm2], ...]; N in kN, M in kN m about mid-depth */
  function sect(xn, H, B, bars, fck) {
    var s = Math.min(0.8 * xn, H), Fc = 0.567 * fck * B * s, N = Fc, M = Fc * (H - s) / 2, L = [];
    bars.forEach(function (q) {
      var e = xn <= H ? 0.0035 * (xn - q[0]) / xn : 0.002 * (xn - q[0]) / (xn - 3 * H / 7), sg = Math.max(-FYD, Math.min(FYD, ES * e)), f = sg * q[1];
      N += f; M += f * (H / 2 - q[0]); L.push({ y: q[0], A: q[1], e: e, sg: sg, F: f / 1e3, arm: H / 2 - q[0], tag: q[2] });
    });
    return { x: xn, s: s, Fc: Fc / 1e3, arm: (H - s) / 2, N: N / 1e3, M: M / 1e6, L: L };
  }
  function resist(N, H, B, bars, fck) {                   /* the section at the neutral axis that carries N; null when N is out of its range */
    var lo = 1e-9 * H, hi = 1e5 * H, k, m;
    if (N < sect(lo, H, B, bars, fck).N || N > sect(hi, H, B, bars, fck).N) return null;
    for (k = 0; k < 200; k++) { m = (lo + hi) / 2; if (sect(m, H, B, bars, fck).N < N) lo = m; else hi = m; }
    return sect((lo + hi) / 2, H, B, bars, fck);
  }
  function two(H, d2, As) { return [[d2, As / 2], [H - d2, As / 2]]; }
  function steel(N, M, H, B, d2, fck) {                   /* the area, in two equal layers, that carries N with M; Infinity beyond 0.2 b h */
    function cap(A) { var r = resist(N, H, B, two(H, d2, A), fck); return r ? r.M : -1e18; }
    if (cap(0) >= M) return 0;
    var lo = 0, hi = 0.2 * B * H, k, m; if (cap(hi) < M) return INF;
    for (k = 0; k < 80; k++) { m = (lo + hi) / 2; if (cap(m) < M) lo = m; else hi = m; }
    return hi;
  }
  function creep(h0, fck) {                               /* EC2 Annex B, RH 80 %, t0 = 30 days, cement class R */
    var fcm = fck + 8, RH = 80, t0 = 30, a1 = Math.pow(35 / fcm, 0.7), a2 = Math.pow(35 / fcm, 0.2), base = (1 - RH / 100) / (0.1 * Math.cbrt(h0));
    var pRH = fcm <= 35 ? 1 + base : (1 + base * a1) * a2, bf = 16.8 / Math.sqrt(fcm), t0a = Math.max(0.5, t0 * (9 / (2 + Math.pow(t0, 1.2)) + 1)), bt = 1 / (0.1 + Math.pow(t0a, 0.2));
    return { fcm: fcm, pRH: pRH, bf: bf, t0a: t0a, bt: bt, phi: pRH * bf * bt };
  }
  function krOf(As, x) { var w = As * FYD / (x.Ac * x.fcd); return Math.min(1, (1 + w - x.n) / (0.6 + w)); }

  /* ======================================================================================= steps shared by the calculators
     a is the axis in the names of the values: "" where the calculator has one axis, "z" or "y" where it has two */
  function nm(a) { return { sub: a ? "," + a : "", us: a ? "_" + a : "", Hk: a === "y" ? "b" : "h", Bk: a === "y" ? "h" : "b", kt: "M" + a + "t", kb: "M" + a + "b" }; }
  function ends(S, v, a) { var q = nm(a), x = S.x, big = x[q.kt] >= x[q.kb] ? q.kt : q.kb; return { big: big, small: big === q.kt ? q.kb : q.kt, Mx: Math.max(x[q.kt], x[q.kb]), Mn: Math.min(x[q.kt], x[q.kb]), dbl: v["c" + a] === "double" }; }

  function common(S) {
    var x = S.x;
    S.calc("Ac", "A_c", x.b * x.h, F(0), "mm2", T("Area of the concrete section", "Luas section konkrit", "", { ref: "Statics", lines: ["b\\,h", "@b@ \\times @h@"] }));
    S.calc("fcd", "f_{cd}", 0.85 * x.fck / 1.5, F(2), "N/mm2", T("Design strength of the concrete", "Design strength konkrit", "", { ref: "EC2 3.1.6(1)", lines: ["\\frac{0.85\\,f_{ck}}{1.5}", "\\frac{0.85 \\times @fck@}{1.5}"] }));
    S.calc("n", "n", x.NEd * 1e3 / (x.Ac * x.fcd), F(3), "", T("Relative axial force", "Relative axial force", "", { ref: "Eq. (7.9)", lines: ["\\frac{N_{Ed} \\times 10^3}{A_c\\,f_{cd}}", "\\frac{@NEd@ \\times 10^{3}}{@Ac@ \\times @fcd@}"] }));
  }

  /* slender or not about one axis (Unit 7, with l_0 given); returns true when slender */
  function slenderSteps(S, v, a, braced) {
    var x = S.x, q = nm(a), l0 = "l0" + a, e = ends(S, v, a), mf = F(3, true);
    S.calc("lam" + a, "\\lambda" + q.us, x[l0] / (x[q.Hk] / Math.sqrt(12)), F(1), "", T("Slenderness ratio", "Slenderness ratio", a, { ref: "Eq. (7.5), (7.6)",
      lines: ["\\frac{l_{0" + q.sub + "}}{" + q.Hk + "/\\sqrt{12}}", "\\frac{@" + l0 + "@}{@" + q.Hk + "@/\\sqrt{12}}"],
      why: a !== "y" ? ["i = h/√12 for a rectangle, with the side in the plane of bending.", "i = h/√12 bagi segi empat tepat, dengan sisi dalam satah bending."] : null }));
    S.calc("ei" + a, "e_{i" + q.sub + "}", x[l0] / 400, F(2), "mm", T("Imperfection eccentricity", "Imperfection eccentricity", a, { ref: "EC2 5.2(9) · Eq. (8.1)", lines: ["\\frac{l_{0" + q.sub + "}}{400}", "\\frac{@" + l0 + "@}{400}"] }));
    S.calc("Mi" + a, "N_{Ed}\\,e_{i" + q.sub + "}", x.NEd * x["ei" + a] / 1e3, F(1), "kNm", T("Imperfection moment", "Imperfection moment", a, { ref: "EC2 5.2(9)", html: "N<sub>Ed</sub>e<sub>i" + q.sub + "</sub>",
      lines: ["\\frac{N_{Ed} \\times e_{i" + q.sub + "}}{10^3}", "\\frac{@NEd@ \\times @ei" + a + "@}{10^{3}}"] }));
    var RM = [["rm" + a, "r_{m" + q.sub + "}", 1, F(0), ""]];
    if (!braced) S.text(T("Moment ratio of an unbraced column", "Moment ratio bagi column unbraced", a, { ref: "EC2 5.8.3.1(1)", sets: RM, outVar: "rm" + a,
      body: ["The column is unbraced, so EC2 takes r<sub>m</sub> = 1 whatever the end moments.", "Column ini unbraced, jadi EC2 mengambil r<sub>m</sub> = 1 walau apa pun end moment-nya."] }));
    else if (S.compare("gov" + a, ["|M_{02" + q.sub + "}| = \\max(@" + q.kt + "@,\\ @" + q.kb + "@) = " + mf.tex(e.Mx) + "\\ \\text{kN m}", e.Mx], ["N_{Ed}\\,e_{i" + q.sub + "} = @Mi" + a + "@\\ \\text{kN m}", x["Mi" + a]],
      T("Larger end moment against the imperfection moment", "End moment yang lebih besar berbanding imperfection moment", a, { ref: "EC2 5.8.3.1(1)",
        above: { box: ["<b>The end moments govern.</b> r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, with its sign.", "<b>End moment menentukan.</b> r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, dengan tandanya."], out: ["End moments govern", "End moment menentukan"] },
        below: { box: ["<b>The imperfection governs.</b> The first-order moment comes mainly from imperfections: r<sub>m</sub> = 1.", "<b>Imperfection menentukan.</b> First-order moment datang terutamanya daripada imperfection: r<sub>m</sub> = 1."], sets: RM, outVar: "rm" + a } })))
      S.calc("rm" + a, "r_{m" + q.sub + "}", (e.dbl ? -1 : 1) * e.Mn / e.Mx, F(3), "", T("Moment ratio", "Moment ratio", a, { ref: "Eq. (7.9)", lines: ["\\frac{M_{01" + q.sub + "}}{M_{02" + q.sub + "}}", "\\frac{" + (e.dbl ? "-" : "") + "@" + e.small + "@}{@" + e.big + "@}"],
        why: e.dbl ? ["Double curvature: tension on opposite faces, so M<sub>01</sub> takes the opposite sign and r<sub>m</sub> is negative.", "Double curvature: tension pada muka bertentangan, jadi M<sub>01</sub> mengambil tanda berlawanan dan r<sub>m</sub> negatif."]
          : ["Single curvature: tension on the same face, so r<sub>m</sub> is positive.", "Single curvature: tension pada muka yang sama, jadi r<sub>m</sub> positif."] }));
    S.calc("C" + a, "C" + q.us, 1.7 - x["rm" + a], F(3), "", T("Factor C", "Faktor C", a, { ref: "Eq. (7.8)", lines: ["1.7 - r_{m" + q.sub + "}", x["rm" + a] < 0 ? "1.7 - (@rm" + a + "@)" : "1.7 - @rm" + a + "@"] }));
    S.calc("lim" + a, "\\lambda_{lim" + q.sub + "}", 20 * 0.7 * 1.1 * x["C" + a] / Math.sqrt(x.n), F(1), "", T("Slenderness limit", "Slenderness limit", a, { ref: "EC2 Eq. 5.13N · Eq. (7.7)",
      lines: ["\\frac{20\\,A\\,B\\,C" + q.us + "}{\\sqrt{n}}", "\\frac{20 \\times 0.7 \\times 1.1 \\times @C" + a + "@}{\\sqrt{@n@}}"] }));
    var ax = a ? " " + AX[a][0] : "", axm = a ? " " + AX[a][1] : "";
    return S.compare("slender" + a, ["\\lambda" + q.us + " = @lam" + a + "@", x["lam" + a]], ["\\lambda_{lim" + q.sub + "} = @lim" + a + "@", x["lim" + a]], T("Slenderness classification", "Klasifikasi slenderness", a, { ref: "EC2 5.8.3.1(1)",
      above: { box: ["<b>λ &gt; λ<sub>lim</sub>: slender" + ax + ".</b> The second-order moment M<sub>2</sub> is added to the design moment.", "<b>λ &gt; λ<sub>lim</sub>: slender" + axm + ".</b> Second-order moment M<sub>2</sub> ditambah kepada design moment."], out: ["Slender", "Slender"], kind: "warn" },
      below: { box: ["<b>λ ≤ λ<sub>lim</sub>: non-slender" + ax + ".</b> Design for the first-order moment with the minimum eccentricity.", "<b>λ ≤ λ<sub>lim</sub>: non-slender" + axm + ".</b> Design untuk first-order moment dengan minimum eccentricity."], out: ["Non-slender", "Non-slender"], kind: "ok" } }));
  }

  function depthSteps(S, bar, axes) {                     /* d2 to the centre of the corner bar, and d in each plane */
    var x = S.x;
    S.calc("d2", "d_2", x.cnom + x.plink + x[bar] / 2, F(1, true), "mm", T("Face to the centre of the bars", "Muka ke pusat bar", "", { ref: "Unit 8 §5", lines: ["c_{nom} + \\varphi_{link} + \\frac{" + S.v[bar].tex + "}{2}", "@cnom@ + @plink@ + \\frac{@" + bar + "@}{2}"],
      why: ["c<sub>nom</sub> is typed: work out the cover for bond, durability and fire first (Unit 8 §5).", "c<sub>nom</sub> ditaip: tentukan cover untuk bond, durability dan fire dahulu (Unit 8 §5)."] }));
    axes.forEach(function (a) { var q = nm(a);
      S.calc("d" + a, "d" + q.us, x[q.Hk] - x.d2, F(1, true), "mm", T("Effective depth", "Effective depth", a, { ref: "Geometry", lines: [q.Hk + " - d_2", "@" + q.Hk + "@ - @d2@"] }));
      if (!(x.d2 < x[q.Hk] / 2)) S.stop("The bars of the two faces would cross at the centre of the section: check the cover and the sizes.", "Bar pada dua muka akan bersilang di pusat section: semak cover dan saiz."); });
  }

  /* M_02, and for a slender column M_01 and M_0e; e_0 and its moment */
  function firstOrder(S, v, a, slender, braced) {
    var x = S.x, q = nm(a), e = ends(S, v, a), Mi = "Mi" + a;
    S.calc("M02" + a, "M_{02" + q.sub + "}", e.Mx + x[Mi], F(1), "kNm", T("Larger end moment, with the imperfection", "End moment yang lebih besar, dengan imperfection", a, { ref: "Eq. (8.2)", lines: ["|M|_{max} + N_{Ed}\\,e_{i" + q.sub + "}", "@" + e.big + "@ + @" + Mi + "@"] }));
    if (slender) {
      S.calc("M01" + a, "M_{01" + q.sub + "}", e.Mn + x[Mi], F(1), "kNm", T("Smaller end moment, with the imperfection", "End moment yang lebih kecil, dengan imperfection", a, { ref: "Eq. (9.6)", lines: ["|M|_{min} + N_{Ed}\\,e_{i" + q.sub + "}", "@" + e.small + "@ + @" + Mi + "@"] }));
      if (braced) {
        S.calc("M0e" + a, "M_{0e" + q.sub + "}", 0.6 * e.Mx + (e.dbl ? -0.4 : 0.4) * e.Mn + x[Mi], F(1), "kNm", T("Equivalent first-order moment", "Equivalent first-order moment", a, { ref: "EC2 Eq. 5.32 · Eq. (9.6)",
          lines: ["0.6\\,|M|_{max} " + (e.dbl ? "-" : "+") + " 0.4\\,|M|_{min} + N_{Ed}\\,e_{i" + q.sub + "}", "0.6 \\times @" + e.big + "@ " + (e.dbl ? "-" : "+") + " 0.4 \\times @" + e.small + "@ + @" + Mi + "@"],
          why: e.dbl ? ["Double curvature: the smaller end moment is subtracted.", "Double curvature: end moment yang lebih kecil ditolak."] : ["Single curvature: the smaller end moment is added.", "Single curvature: end moment yang lebih kecil ditambah."] }));
        S.limit("M0e" + a, "M_{0e" + q.sub + "}", "M0e" + a, 0.4 * x["M02" + a], T("M<sub>0e</sub> is not less than 0.4M<sub>02</sub>", "M<sub>0e</sub> tidak kurang daripada 0.4M<sub>02</sub>", a, { ref: "EC2 Eq. 5.32" }));
      }
    }
    S.calc("e0" + a, "e_{0" + q.sub + "}", Math.max(x[q.Hk] / 30, 20), F(1, true), "mm", T("Minimum eccentricity", "Minimum eccentricity", a, { ref: "EC2 6.1(4) · Eq. (8.3)", lines: ["\\max\\left(\\frac{" + q.Hk + "}{30},\\ 20\\right)", "\\max\\left(" + S.n(x[q.Hk] / 30, 1) + ",\\ 20\\right)"] }));
    S.calc("Mmin" + a, "N_{Ed}\\,e_{0" + q.sub + "}", x.NEd * x["e0" + a] / 1e3, F(1), "kNm", T("Moment at the minimum eccentricity", "Moment pada minimum eccentricity", a, { ref: "EC2 6.1(4)", html: "N<sub>Ed</sub>e<sub>0" + q.sub + "</sub>",
      lines: ["\\frac{N_{Ed} \\times e_{0" + q.sub + "}}{10^3}", "\\frac{@NEd@ \\times @e0" + a + "@}{10^{3}}"] }));
  }

  /* the design moment about one axis for a given K_r: the candidates and the largest. ni: without the imperfection and without e_0 */
  function med(S, v, a, Kr, slender, braced, ni) {
    var x = S.x, e = ends(S, v, a), Mi = ni ? 0 : x["Mi" + a], M02 = e.Mx + Mi, M01 = e.Mn + Mi, M01s = (e.dbl ? -e.Mn : e.Mn) + Mi, q = nm(a), list = [], M2 = slender ? x["m2" + a] * Kr : 0, M0e;
    if (!slender) list.push(["M_{02" + q.sub + "}", M02]);
    else if (braced) { M0e = Math.max(0.6 * M02 + 0.4 * M01s, 0.4 * M02); list.push(["M_{02" + q.sub + "}", M02], ["M_{0e" + q.sub + "} + M_{2" + q.sub + "}", M0e + M2, M0e, 1], ["M_{01" + q.sub + "} + 0.5M_{2" + q.sub + "}", M01 + 0.5 * M2, M01, 0.5]); }
    else list.push(["M_{02" + q.sub + "} + M_{2" + q.sub + "}", M02 + M2, M02, 1]);
    if (!ni) list.push(["N_{Ed}\\,e_{0" + q.sub + "}", x["Mmin" + a]]);
    var g = 0; list.forEach(function (c, k) { if (c[1] > list[g][1] + 1e-9) g = k; });
    return { M: list[g][1], gov: list[g][0], list: list, M2: M2 };
  }
  function medStep(S, key, tex, r, o) {                   /* the step that sets a design moment out of its candidates */
    var n = function (c) { return c.length > 2 ? S.n(c[2], 1) + " + " + (c[3] === 1 ? "" : c[3] + " \\times ") + S.n(r.M2, 1) : S.n(c[1], 1); };
    if (r.list.length === 1) { o.lines = [r.list[0][0], S.n(r.M, 1)]; }
    else o.lines = ["\\max\\left\\{" + r.list.map(function (c) { return c[0]; }).join(",\\ ") + "\\right\\}", "\\max\\left\\{" + r.list.map(n).join(",\\ ") + "\\right\\}"];
    o.why = r.list.length > 1 ? ["Governing: " + C.sym(r.gov) + ".", "Yang menentukan: " + C.sym(r.gov) + "."] : null;
    S.calc(key, tex, r.M, F(1), "kNm", o);
  }

  /* creep: phi(inf, t0), EC2 5.8.4(4), phi_ef; sl lists the slender axes */
  function creepSteps(S, sl) {
    var x = S.x, h0 = 2 * x.Ac / (2 * (x.b + x.h)), c = creep(h0, x.fck);
    S.calc("h0", "h_0", h0, F(0), "mm", T("Notional size", "Notional size", "", { ref: "EC2 Annex B", lines: ["\\frac{2A_c}{u}", "\\frac{2 \\times @Ac@}{2 \\times (@b@ + @h@)}"] }));
    S.calc("phi0", "\\varphi(\\infty,t_0)", c.phi, F(2), "", T("Creep coefficient", "Creep coefficient", "", { ref: "EC2 Annex B", html: "φ(∞,t<sub>0</sub>)", lines: ["\\varphi_{RH}\\;\\beta(f_{cm})\\;\\beta(t_0)", S.n(c.pRH, 3) + " \\times " + S.n(c.bf, 3) + " \\times " + S.n(c.bt, 3)],
      why: ["Annex B with RH = 80%, f<sub>cm</sub> = f<sub>ck</sub> + 8 = " + hN(c.fcm, 0) + " N/mm² and t<sub>0</sub> = 30 days, adjusted to " + hN(c.t0a, 1) + " days for cement class R. A reading from EC2 Figure 3.1 should be close to this value.",
        "Annex B dengan RH = 80%, f<sub>cm</sub> = f<sub>ck</sub> + 8 = " + hN(c.fcm, 0) + " N/mm² dan t<sub>0</sub> = 30 hari, dilaraskan kepada " + hN(c.t0a, 1) + " hari bagi simen kelas R. Bacaan daripada EC2 Figure 3.1 sepatutnya hampir dengan nilai ini."] }));
    var rows = [["φ(∞,t<sub>0</sub>) ≤ 2", hN(c.phi, 2), c.phi <= 2]];
    sl.forEach(function (a) { var q = nm(a), ecc = x["M02" + a] * 1e3 / x.NEd;
      rows.push(["λ" + (a ? "<sub>" + a + "</sub>" : "") + " ≤ 75", hN(x["lam" + a], 1), x["lam" + a] <= 75], ["M<sub>02" + q.sub + "</sub>/N<sub>Ed</sub> ≥ " + q.Hk, hN(ecc, 1) + " mm; " + q.Hk + " = " + hN(x[q.Hk], 0) + " mm", ecc >= x[q.Hk]]); });
    var zero = rows.every(function (r) { return r[2]; }), YES = bi("yes", "ya"), NO = bi("no", "tidak");
    S.text(T("May creep be ignored?", "Bolehkah creep diabaikan?", "", { ref: "EC2 5.8.4(4)", table: S.grid([bi("Condition", "Syarat"), bi("Here", "Di sini"), bi("Met", "Dipenuhi")], rows.map(function (r) { return [r[0], r[1], r[2] ? YES : NO]; })),
      body: ["Creep may be ignored, φ<sub>ef</sub> = 0, only if all of these hold:", "Creep boleh diabaikan, φ<sub>ef</sub> = 0, hanya jika semua syarat ini dipenuhi:"],
      sets: zero ? [["phief", "\\varphi_{ef}", 0, F(0), ""]] : null, outVar: zero ? "phief" : null, out: zero ? null : ["Creep is included", "Creep diambil kira"] }));
    if (!zero) S.calc("phief", "\\varphi_{ef}", c.phi * x.psi, F(3), "", T("Effective creep ratio", "Effective creep ratio", "", { ref: "EC2 Eq. 5.19", lines: ["\\varphi(\\infty,t_0)\\,\\frac{M_{0Eqp}}{M_{0Ed}}", "@phi0@ \\times @psi@"] }));
  }
  function curvSteps(S, a) {                              /* beta, K_phi, 1/r_0 and M_2 for K_r = 1, about a slender axis */
    var x = S.x, q = nm(a), raw;
    S.calc("beta" + a, "\\beta" + q.us, 0.35 + x.fck / 200 - x["lam" + a] / 150, F(3), "", T("Factor β", "Faktor β", a, { ref: "EC2 5.8.8.3(4) · Eq. (9.4)", lines: ["0.35 + \\frac{f_{ck}}{200} - \\frac{\\lambda" + q.us + "}{150}", "0.35 + \\frac{@fck@}{200} - \\frac{@lam" + a + "@}{150}"] }));
    raw = 1 + x["beta" + a] * x.phief;
    S.calc("Kphi" + a, "K_{\\varphi" + q.sub + "}", Math.max(1, raw), F(3), "", T("Creep factor", "Faktor creep", a, { ref: "EC2 Eq. 5.37 · Eq. (9.4)", lines: ["1 + \\beta" + q.us + "\\,\\varphi_{ef} \\ \\ge 1", "1 + " + (x["beta" + a] < 0 ? "(@beta" + a + "@)" : "@beta" + a + "@") + " \\times @phief@"].concat(raw < 1 ? [S.n(raw, 3) + " \\ \\rightarrow\\ 1"] : []),
      why: raw < 1 ? ["β is negative for so slender a column: K<sub>φ</sub> is not taken below 1.", "β negatif bagi column selangsing ini: K<sub>φ</sub> tidak diambil kurang daripada 1."] : null }));
    S.calc("r0" + a, "1/r_{0" + q.sub + "}", EYD / (0.45 * x["d" + a]), E(-5, 4), "1/mm", T("Curvature 1/r<sub>0</sub>", "Curvature 1/r<sub>0</sub>", a, { ref: "EC2 5.8.8.3(1) · Eq. (9.2)", html: "1/r<sub>0" + q.sub + "</sub>",
      lines: ["\\frac{\\varepsilon_{yd}}{0.45\\,d" + q.us + "}", "\\frac{0.002175}{0.45 \\times @d" + a + "@}"], why: a !== "y" ? ["ε<sub>yd</sub> = f<sub>yd</sub>/E<sub>s</sub> = 435/200 000.", "ε<sub>yd</sub> = f<sub>yd</sub>/E<sub>s</sub> = 435/200 000."] : null }));
    S.calc("m2" + a, "M_{2" + q.sub + "}/K_r", x.NEd * x["Kphi" + a] * x["r0" + a] * Math.pow(x["l0" + a], 2) / 10 / 1e3, F(1), "kNm", T("Second-order moment for K<sub>r</sub> = 1", "Second-order moment bagi K<sub>r</sub> = 1", a, { ref: "EC2 Eq. 5.33, 5.34 · Eq. (9.5)",
      html: "M<sub>2" + q.sub + "</sub>/K<sub>r</sub>", lines: ["\\frac{N_{Ed}\\,K_{\\varphi" + q.sub + "}\\,(1/r_{0" + q.sub + "})\\,l_{0" + q.sub + "}^{\\,2}}{10 \\times 10^{3}}", "\\frac{@NEd@ \\times @Kphi" + a + "@ \\times @r0" + a + "@ \\times @l0" + a + "@^2}{10 \\times 10^{3}}"],
      why: ["e<sub>2</sub> = (1/r) l<sub>0</sub>²/10 with 1/r = K<sub>r</sub> K<sub>φ</sub> (1/r<sub>0</sub>), and M<sub>2</sub> = N<sub>Ed</sub> e<sub>2</sub>.", "e<sub>2</sub> = (1/r) l<sub>0</sub>²/10 dengan 1/r = K<sub>r</sub> K<sub>φ</sub> (1/r<sub>0</sub>), dan M<sub>2</sub> = N<sub>Ed</sub> e<sub>2</sub>."] }));
  }
  function loopRows(rows, cells) {                        /* at most seven rounds are set out; the last is always there */
    var out = rows.length <= 7 ? rows.map(cells) : rows.slice(0, 5).map(cells).concat([cells(null)], [cells(rows[rows.length - 1])]);
    out[out.length - 1].cls = "on"; return out;
  }

  /* the design chart: nu, mu, omega and A_s for bending in the plane of side Hk, moment S.x[Mk]; then A_s for the actual d2 */
  function chartSteps(S, Hk, Bk, Mk, key) {
    var x = S.x, H = x[Hk], B = x[Bk], r2 = Math.round(x.d2 / H * 100) / 100, chart = r2 <= 0.10 ? 0.10 : r2 <= 0.15 ? 0.15 : r2 <= 0.20 ? 0.20 : null, Mt = S.v[Mk].tex, Asx = steel(x.NEd, x[Mk], H, B, x.d2, x.fck);
    S.calc("nu", "\\nu", x.NEd * 1e3 / (B * H * x.fck), F(3), "", T("Chart coordinate ν", "Koordinat chart ν", "", { ref: "Eq. (8.9)", lines: ["\\frac{N_{Ed} \\times 10^3}{" + Bk + "\\," + Hk + "\\,f_{ck}}", "\\frac{@NEd@ \\times 10^{3}}{@" + Bk + "@ \\times @" + Hk + "@ \\times @fck@}"] }));
    S.calc("mu", "\\mu", x[Mk] * 1e6 / (B * H * H * x.fck), F(4), "", T("Chart coordinate μ", "Koordinat chart μ", "", { ref: "Eq. (8.9)", lines: ["\\frac{" + Mt + " \\times 10^6}{" + Bk + "\\," + Hk + "^2 f_{ck}}", "\\frac{@" + Mk + "@ \\times 10^{6}}{@" + Bk + "@ \\times @" + Hk + "@^2 \\times @fck@}"] }));
    if (!isFinite(Asx)) S.stop("No amount of steel up to 0.2bh carries this axial force with this moment: the section is too small.", "Tiada luas steel sehingga 0.2bh yang dapat membawa axial force ini dengan moment ini: section terlalu kecil.");
    if (chart) {
      var Ac = steel(x.NEd, x[Mk], H, B, chart * H, x.fck), om = Ac * FYK / (B * H * x.fck);
      S.text(T("Design chart", "Design chart", "", { ref: "Unit 8 §4", sets: [["omc", "\\omega", om, F(3), ""]], outVar: "omc",
        body: ["d<sub>2</sub>/" + Hk + " = " + hN(x.d2, 1) + "/" + hN(H, 0) + " = " + hN(x.d2 / H, 3) + ": use the chart for d<sub>2</sub>/" + Hk + " = " + hN(chart, 2) + (r2 < chart ? ", the next larger" : "") + ". At (ν, μ) it gives ω = " + hN(om, 3) + ".",
          "d<sub>2</sub>/" + Hk + " = " + hN(x.d2, 1) + "/" + hN(H, 0) + " = " + hN(x.d2 / H, 3) + ": guna chart bagi d<sub>2</sub>/" + Hk + " = " + hN(chart, 2) + (r2 < chart ? ", yang lebih besar berikutnya" : "") + ". Pada (ν, μ) chart memberi ω = " + hN(om, 3) + "."],
        why: ["This ω is worked out by strain compatibility with d<sub>2</sub> = " + hN(chart, 2) + Hk + ", which is how the chart was drawn; a reading from the printed chart is good to about ±0.02.",
          "ω ini dikira melalui strain compatibility dengan d<sub>2</sub> = " + hN(chart, 2) + Hk + ", iaitu cara chart itu dilukis; bacaan daripada chart bercetak tepat dalam lingkungan ±0.02."] }));
      S.calc(key + "c", "A_{s,chart}", om * B * H * x.fck / FYK, F(0), "mm2", T("Steel area from the chart", "Luas steel daripada chart", "", { ref: "Eq. (8.9)", lines: ["\\frac{\\omega\\," + Bk + "\\," + Hk + "\\,f_{ck}}{f_{yk}}", "\\frac{@omc@ \\times @" + Bk + "@ \\times @" + Hk + "@ \\times @fck@}{@fyk@}"] }));
    }
    S.text(T("Steel area by strain compatibility", "Luas steel melalui strain compatibility", "", { ref: "Eq. (8.4) to (8.6)", sets: [[key, "A_{s,req}", Asx, F(0), "mm2"]], outVar: key,
      body: [(chart ? "" : "d<sub>2</sub>/" + Hk + " = " + hN(x.d2 / H, 3) + " is beyond the charts (0.10, 0.15, 0.20). ") + "With the actual d<sub>2</sub> = " + hN(x.d2, 1) + " mm, the area in two equal layers whose M<sub>Rd</sub> at N<sub>Ed</sub> equals the design moment is " + hN(Asx, 0) + " mm², found by repeated trials." + (Asx === 0 ? " The concrete alone carries the moment: the minimum steel governs." : ""),
        (chart ? "" : "d<sub>2</sub>/" + Hk + " = " + hN(x.d2 / H, 3) + " di luar julat chart (0.10, 0.15, 0.20). ") + "Dengan d<sub>2</sub> sebenar = " + hN(x.d2, 1) + " mm, luas dalam dua lapisan sama yang M<sub>Rd</sub>-nya pada N<sub>Ed</sub> menyamai design moment ialah " + hN(Asx, 0) + " mm², dicari dengan mencuba berulang kali." + (Asx === 0 ? " Konkrit sahaja sudah membawa moment itu: minimum steel yang menentukan." : "")],
      why: chart && r2 < chart ? ["The chart for a larger d<sub>2</sub>/" + Hk + " is on the safe side, so it asks for a little more.", "Chart bagi d<sub>2</sub>/" + Hk + " yang lebih besar berada di pihak selamat, jadi ia meminta sedikit lebih."] : null }));
    return Asx;
  }

  /* A_s,min, A_s,max, and the bars against the area needed; the area provided is S.x.Asp, set by the caller */
  function limitSteps(S, req) {
    var x = S.x, need;
    S.calc("Asmin", "A_{s,min}", Math.max(0.10 * x.NEd * 1e3 / FYD, 0.002 * x.Ac), F(0), "mm2", T("Minimum steel", "Minimum steel", "", { ref: "EC2 9.5.2(2) · Eq. (8.10)", lines: ["\\max\\left(\\frac{0.10\\,N_{Ed}}{f_{yd}},\\ 0.002A_c\\right)", "\\max\\left(\\frac{0.10 \\times @NEd@ \\times 10^{3}}{435},\\ 0.002 \\times @Ac@\\right)",
      "\\max\\left(" + S.n(0.10 * x.NEd * 1e3 / FYD, 0) + ",\\ " + S.n(0.002 * x.Ac, 0) + "\\right)"] }));
    S.calc("Asmax", "A_{s,max}", 0.04 * x.Ac, F(0), "mm2", T("Maximum steel", "Maximum steel", "", { ref: "EC2 9.5.2(3) · Eq. (8.10)", lines: ["0.04A_c", "0.04 \\times @Ac@"] }));
    need = Math.max(x[req], x.Asmin);
    var ok = !S.compare("short", ["\\max(A_{s,req},\\ A_{s,min}) = " + S.n(need, 0) + "\\ \\text{mm}^2", need], ["A_{s,prov} = @Asp@\\ \\text{mm}^2", x.Asp], T("Bars against the area needed", "Bar berbanding luas yang diperlukan", "", { ref: "EC2 9.5.2",
      above: { box: ["<b>Not enough steel.</b> Add bars or use a larger size.", "<b>Steel tidak mencukupi.</b> Tambah bar atau guna saiz yang lebih besar."], out: ["Not enough", "Tidak cukup"], kind: "bad" },
      below: { box: ["<b>Enough steel</b> for the area needed and for the minimum.", "<b>Steel mencukupi</b> untuk luas yang diperlukan dan untuk minimum."], out: ["Enough", "Cukup"], kind: "ok" } }));
    if (x.Asp > x.Asmax) { ok = false; S.text(T("Bars against the maximum", "Bar berbanding maksimum", "", { ref: "EC2 9.5.2(3)", kind: "bad", out: ["Too much steel", "Steel berlebihan"],
      box: ["<b>A<sub>s,prov</sub> = " + hN(x.Asp, 0) + " mm² exceeds A<sub>s,max</sub> = " + hN(x.Asmax, 0) + " mm².</b> Use a larger section.", "<b>A<sub>s,prov</sub> = " + hN(x.Asp, 0) + " mm² melebihi A<sub>s,max</sub> = " + hN(x.Asmax, 0) + " mm².</b> Guna section yang lebih besar."] })); }
    return ok;
  }

  /* the moment of resistance at N_Ed of a section with the bars in layers [[depth, area, words]]; sets xna+a and MRd+a */
  function resistSteps(S, a, layers) {
    var x = S.x, q = nm(a), H = x[q.Hk], B = x[q.Bk], r = resist(x.NEd, H, B, layers, x.fck);
    if (!r) S.stop("N<sub>Ed</sub> is beyond what this section can carry with these bars, even with no moment: enlarge the section or add steel.", "N<sub>Ed</sub> melebihi apa yang section ini boleh bawa dengan bar ini, walaupun tanpa moment: besarkan section atau tambah steel.");
    var over = r.x > H, rows = [[bi("Concrete block, s = " + hN(r.s, 1) + " mm", "Blok konkrit, s = " + hN(r.s, 1) + " mm"), "", "", hN(r.Fc, 1), hN(r.arm, 1), hN(r.Fc * r.arm / 1e3, 1)]];
    r.L.forEach(function (l) { rows.push([l.tag ? bi(l.tag[0], l.tag[1]) + ", " + hN(l.A, 0) + " mm²" : bi("Bars at " + hN(l.y, 1) + " mm, " + hN(l.A, 0) + " mm²", "Bar pada " + hN(l.y, 1) + " mm, " + hN(l.A, 0) + " mm²"),
      F(5).html(l.e), hN(l.sg, 0) + (Math.abs(l.sg) >= FYD - 1e-9 ? " " + bi("(yield)", "(yield)") : ""), hN(l.F, 1), hN(l.arm, 1), hN(l.F * l.arm / 1e3, 1)]); });
    var tot = [bi("N and M<sub>Rd</sub>", "N dan M<sub>Rd</sub>"), "", "", hN(r.N, 1), "", hN(r.M, 1)]; tot.cls = "tot"; rows.push(tot);
    S.text(T("Neutral axis that carries N<sub>Ed</sub>", "Neutral axis yang membawa N<sub>Ed</sub>", a, { ref: "Eq. (8.4), (8.5)", sets: [["xna" + a, "x" + q.us, r.x, F(1), "mm"]], outVar: "xna" + a,
      body: ["Try values of x until the forces add up to N<sub>Ed</sub> = " + hN(x.NEd, 1) + " kN: x = " + hN(r.x, 1) + " mm. " + (over ? "x &gt; " + q.Hk + ": the whole section is in compression, and the strains turn about 0.002 at 3" + q.Hk + "/7 = " + hN(3 * H / 7, 1) + " mm."
        : "x ≤ " + q.Hk + ": the strain is 0.0035 at the compression face.") + " Block depth s = min(0.8x, " + q.Hk + ") = " + hN(r.s, 1) + " mm.",
        "Cuba nilai x sehingga jumlah daya menyamai N<sub>Ed</sub> = " + hN(x.NEd, 1) + " kN: x = " + hN(r.x, 1) + " mm. " + (over ? "x &gt; " + q.Hk + ": seluruh section dalam compression, dan strain berputar pada 0.002 di 3" + q.Hk + "/7 = " + hN(3 * H / 7, 1) + " mm."
          : "x ≤ " + q.Hk + ": strain ialah 0.0035 di muka compression.") + " Kedalaman blok s = min(0.8x, " + q.Hk + ") = " + hN(r.s, 1) + " mm."] }));
    S.text(T("Forces and moments about mid-depth", "Daya dan moment pada mid-depth", a, { ref: "Eq. (8.5), (8.6)", sets: [["MRd" + a, "M_{Rd" + q.sub + "}", r.M, F(1), "kNm"]], outVar: "MRd" + a,
      table: S.grid([bi("Part", "Bahagian"), "ε", "σ (N/mm²)", "F (kN)", "Lever arm (mm)", "F × lever arm (kN m)"], rows),
      body: ["F<sub>c</sub> = 0.567f<sub>ck</sub> " + q.Bk + " s; a bar force is σA with σ = E<sub>s</sub>ε, not beyond ±435 N/mm²; compression positive; lever arms from " + q.Hk + "/2 = " + hN(H / 2, 1) + " mm.",
        "F<sub>c</sub> = 0.567f<sub>ck</sub> " + q.Bk + " s; daya bar ialah σA dengan σ = E<sub>s</sub>ε, tidak melebihi ±435 N/mm²; compression positif; lever arm dari " + q.Hk + "/2 = " + hN(H / 2, 1) + " mm."] }));
    return r;
  }
  function passStep(S, a, Mk) {                           /* M_Rd against the design moment; true when it passes */
    var q = nm(a);
    return !S.compare("fail" + a, [S.v[Mk].tex + " = @" + Mk + "@\\ \\text{kN m}", S.x[Mk]], ["M_{Rd" + q.sub + "} = @MRd" + a + "@\\ \\text{kN m}", S.x["MRd" + a]], T("Design moment against the moment of resistance", "Design moment berbanding moment of resistance", a, { ref: "Eq. (8.6)",
      above: { box: ["<b>M<sub>Rd</sub> is less than the design moment:</b> the section fails with these bars.", "<b>M<sub>Rd</sub> kurang daripada design moment:</b> section gagal dengan bar ini."], out: ["Fails", "Gagal"], kind: "bad" },
      below: { box: ["<b>M<sub>Rd</sub> is not less than the design moment:</b> the section passes.", "<b>M<sub>Rd</sub> tidak kurang daripada design moment:</b> section lulus."], out: ["Passes", "Lulus"], kind: "ok" } }));
  }

  /* links: the size against max(6, largest bar/4), the spacing from the smallest bar; returns the words of the links */
  function linkSteps(S, pmax, pmin) {
    var x = S.x, need = Math.max(6, x[pmax] / 4), side = Math.min(x.b, x.h), smax = Math.min(20 * x[pmin], side, 400), s1 = Math.floor(smax / 25 + 1e-9) * 25, s2 = Math.floor(0.6 * smax / 25 + 1e-9) * 25, zone = Math.max(x.b, x.h), lk = F(3, true).html(x.plink);
    S.compare("thin", ["\\max\\left(6,\\ \\frac{" + S.v[pmax].tex + "}{4}\\right) = " + F(2, true).tex(need) + "\\ \\text{mm}", need], ["\\varphi_{link} = @plink@\\ \\text{mm}", x.plink], T("Size of the links", "Saiz link", "", { ref: "EC2 9.5.3(1) · Eq. (8.12)",
      above: { box: ["<b>The link is too small</b> for these bars.", "<b>Link terlalu kecil</b> bagi bar ini."], out: ["Too small", "Terlalu kecil"], kind: "bad" }, below: { box: ["The link size is enough.", "Saiz link mencukupi."], out: ["H" + lk, "H" + lk], kind: "ok" } }));
    S.calc("scl", "s_{cl,max}", smax, F(0), "mm", T("Largest spacing of the links", "Jarak maksimum link", "", { ref: "EC2 9.5.3(3) · Eq. (8.12)", lines: ["\\min\\left(20\\," + S.v[pmin].tex + ",\\ \\text{lesser side},\\ 400\\right)", "\\min\\left(20 \\times @" + pmin + "@,\\ " + S.n(side, 0) + ",\\ 400\\right)"] }));
    var words = "H" + lk + "-" + s1 + "; H" + lk + "-" + s2;
    S.text(T("Links to provide", "Link yang disediakan", "", { ref: "EC2 9.5.3(4)", out: [words, words], kind: "ok",
      body: ["Rounded down to a multiple of 25 mm: H" + lk + "-" + s1 + ". Within " + hN(zone, 0) + " mm (the larger side) above and below a beam or slab, and at laps of bars larger than 14 mm, 0.6 × " + hN(smax, 0) + " = " + hN(0.6 * smax, 0) + " mm: H" + lk + "-" + s2 + ".",
        "Dibundarkan ke bawah kepada gandaan 25 mm: H" + lk + "-" + s1 + ". Dalam jarak " + hN(zone, 0) + " mm (sisi yang lebih besar) di atas dan di bawah beam atau slab, dan pada lap bagi bar yang lebih besar daripada 14 mm, 0.6 × " + hN(smax, 0) + " = " + hN(0.6 * smax, 0) + " mm: H" + lk + "-" + s2 + "."] }));
    return [words, S.last, x.plink >= need];
  }

  /* ============================================================================== cal3 and cal4: one axis of bending */
  function oneAxis(slenderCalc) { return function (S, v) {
    var x = S.x, braced = v.brace !== "unbraced", a = "", r, links, ok, sl, Asx, Mk = "MEd", stepSl, stepPass;
    if (x.nb !== Math.round(x.nb) || x.nb % 2) S.stop("The number of bars is an even whole number: half of them at each of the two faces.", "Bilangan bar ialah nombor genap: separuh pada setiap satu daripada dua muka.");
    S.part("Slender or not (Unit 7)", "Slender atau tidak (Unit 7)"); common(S); sl = slenderSteps(S, v, a, braced); stepSl = S.last;
    if (sl && !slenderCalc) S.stop("This column is slender about the axis of bending, so the second-order moment M<sub>2</sub> must be added: use calculator 4, Slender column design.",
      "Column ini slender pada paksi bending, jadi second-order moment M<sub>2</sub> mesti ditambah: guna kalkulator 4, Reka bentuk slender column.");
    S.part("Effective depth", "Effective depth"); depthSteps(S, "phi", [a]);
    S.part(sl ? "First-order moments with the imperfection" : "Design moment", sl ? "First-order moment dengan imperfection" : "Design moment"); firstOrder(S, v, a, sl, braced);
    if (sl) {
      S.part("Creep and nominal curvature", "Creep dan nominal curvature"); creepSteps(S, [a]); curvSteps(S, a);
      S.part("The K<sub>r</sub> loop and the design moment", "Gelung K<sub>r</sub> dan design moment");
      var Kr = 1, rows = [], k, m, As, w, Kn;
      for (k = 0; k < 40; k++) {
        m = med(S, v, a, Kr, true, braced); As = steel(x.NEd, m.M, x.h, x.b, x.d2, x.fck); w = isFinite(As) ? As * FYD / (x.Ac * x.fcd) : INF; Kn = isFinite(As) ? krOf(As, x) : 1;
        rows.push([Kr, m.M2, m.M, As, w, Kn]); if (!isFinite(As) || Math.abs(Kn - Kr) < 1e-7) { Kr = Kn; break; } Kr = Kn;
      }
      S.text(T("K<sub>r</sub> from 1 until it stops changing", "K<sub>r</sub> dari 1 sehingga ia tidak lagi berubah", "", { ref: "EC2 Eq. 5.36 · Eq. (9.3)", sets: [["Kr", "K_r", Kr, F(3), ""]], outVar: "Kr",
        table: S.grid(["K<sub>r</sub>", "M<sub>2</sub> (kN m)", "M<sub>Ed</sub> (kN m)", "A<sub>s</sub> (mm²)", "ω", bi("new K<sub>r</sub>", "K<sub>r</sub> baharu")],
          loopRows(rows, function (r) { return r ? [hN(r[0], 3), hN(r[1], 1), hN(r[2], 1), isFinite(r[3]) ? hN(r[3], 0) : "∞", isFinite(r[4]) ? hN(r[4], 3) : "∞", hN(r[5], 3)] : ["⋮", "", "", "", "", ""]; })),
        body: ["Each round: M<sub>2</sub> = K<sub>r</sub> × " + hN(x.m2, 1) + " kN m, the design moment, the steel area by strain compatibility, ω = A<sub>s</sub>f<sub>yd</sub>/(A<sub>c</sub>f<sub>cd</sub>), and the new K<sub>r</sub> = (1 + ω − n)/(0.6 + ω), not above 1.",
          "Setiap pusingan: M<sub>2</sub> = K<sub>r</sub> × " + hN(x.m2, 1) + " kN m, design moment, luas steel melalui strain compatibility, ω = A<sub>s</sub>f<sub>yd</sub>/(A<sub>c</sub>f<sub>cd</sub>), dan K<sub>r</sub> baharu = (1 + ω − n)/(0.6 + ω), tidak melebihi 1."],
        why: ["n<sub>u</sub> = 1 + ω and n<sub>bal</sub> = 0.4, so K<sub>r</sub> = (n<sub>u</sub> − n)/(n<sub>u</sub> − n<sub>bal</sub>).", "n<sub>u</sub> = 1 + ω dan n<sub>bal</sub> = 0.4, jadi K<sub>r</sub> = (n<sub>u</sub> − n)/(n<sub>u</sub> − n<sub>bal</sub>)."] }));
      S.calc("M2", "M_2", x.m2 * x.Kr, F(1), "kNm", T("Second-order moment", "Second-order moment", "", { ref: "Eq. (9.5)", lines: ["K_r \\times \\frac{M_2}{K_r}", "@Kr@ \\times @m2@"] }));
      medStep(S, "MEd", "M_{Ed}", med(S, v, a, x.Kr, true, braced), T("Design moment", "Design moment", "", { ref: braced ? "EC2 5.8.8.2 · Eq. (9.7)" : "EC2 5.8.8.2" }));
    } else {
      if (slenderCalc) S.text(T("No second-order moment", "Tiada second-order moment", "", { ref: "EC2 5.8.3.1(1)", out: ["M<sub>2</sub> = 0", "M<sub>2</sub> = 0"], kind: "ok",
        body: ["The column is non-slender about this axis, so nothing is added: the design goes on as in calculator 3.", "Column ini non-slender pada paksi ini, jadi tiada apa yang ditambah: reka bentuk diteruskan seperti dalam kalkulator 3."] }));
      S.calc("MEd", "M_{Ed}", Math.max(x.M02, x.Mmin), F(1), "kNm", T("Design moment", "Design moment", "", { ref: "Eq. (8.3)", lines: ["\\max\\left(M_{02},\\ N_{Ed}\\,e_0\\right)", "\\max\\left(@M02@,\\ @Mmin@\\right)"] }));
    }
    S.part("Design chart and steel area", "Design chart dan luas steel"); Asx = chartSteps(S, "h", "b", "MEd", "Asx");
    S.part("Steel limits and bars", "Had steel dan bar");
    S.calc("Asp", "A_{s,prov}", x.nb * barA(x.phi), F(0), "mm2", T("Bars provided: " + hN(x.nb, 0) + "H" + F(3, true).html(x.phi), "Bar yang disediakan: " + hN(x.nb, 0) + "H" + F(3, true).html(x.phi), "", { ref: "EC2 9.5.2(1), (4)", lines: ["n\\,\\frac{\\pi\\,\\varphi^2}{4}", "@nb@ \\times \\frac{\\pi \\times @phi@^2}{4}"],
      why: ["At least four bars, one in each corner, of 12 mm or more; here half of them at each of the two faces across the plane of bending.", "Sekurang-kurangnya empat bar, satu di setiap penjuru, bersaiz 12 mm atau lebih; di sini separuh daripadanya pada setiap satu daripada dua muka yang merentangi satah bending."] }));
    ok = limitSteps(S, "Asx");
    if (sl) {
      S.calc("omp", "\\omega'", x.Asp * FYD / (x.Ac * x.fcd), F(3), "", T("ω of the bars provided", "ω bagi bar yang disediakan", "", { ref: "Unit 9 §4", lines: ["\\frac{A_{s,prov}\\,f_{yd}}{A_c\\,f_{cd}}", "\\frac{@Asp@ \\times 435}{@Ac@ \\times @fcd@}"] }));
      S.calc("Krp", "K'_r", krOf(x.Asp, x), F(3), "", T("K<sub>r</sub> of the bars provided", "K<sub>r</sub> bagi bar yang disediakan", "", { ref: "EC2 Eq. 5.36 · Eq. (9.3)", lines: ["\\frac{1 + \\omega' - n}{0.6 + \\omega'} \\ \\le 1", "\\frac{1 + @omp@ - @n@}{0.6 + @omp@}"],
        why: ["More steel than needed raises K<sub>r</sub>, and with it M<sub>2</sub>: the check is made with the moment that belongs to the bars provided.", "Steel yang lebih daripada keperluan menaikkan K<sub>r</sub>, dan bersamanya M<sub>2</sub>: semakan dibuat dengan moment yang sepadan dengan bar yang disediakan."] }));
      var mp = med(S, v, a, x.Krp, true, braced); S.set("M2p", "M'_2", mp.M2, F(1), "kNm", ["step", S.last]);
      r = mp; r.M2 = mp.M2; medStep(S, "MEdp", "M'_{Ed}", mp, T("Design moment for the bars provided (M′<sub>2</sub> = " + hN(mp.M2, 1) + " kN m)", "Design moment bagi bar yang disediakan (M′<sub>2</sub> = " + hN(mp.M2, 1) + " kN m)", "", { ref: "Eq. (9.7)" })); Mk = "MEdp";
    }
    S.part("Direct check by strain compatibility", "Semakan terus melalui strain compatibility");
    resistSteps(S, a, [[x.d2, x.Asp / 2, ["Bars at the compression face", "Bar di muka compression"]], [x.h - x.d2, x.Asp / 2, ["Bars at the other face", "Bar di muka yang satu lagi"]]]);
    ok = passStep(S, a, Mk) && ok; stepPass = S.last;
    S.part("Links", "Link"); links = linkSteps(S, "phi", "phi"); ok = ok && links[2];
    var bars = hN(x.nb, 0) + "H" + F(3, true).html(x.phi);
    S.flags.ok = ok;
    S.summary(["lam", "lim", [["Slenderness", "Slenderness"], sl ? ["Slender", "Slender"] : ["Non-slender", "Non-slender"], stepSl]].concat(sl ? ["Kr", "M2"] : [], [Mk, "Asx", "Asp", "MRd",
      [["Section with " + bars, "Section dengan " + bars], ok ? ["Adequate", "Memadai"] : ["Not adequate", "Tidak memadai"], stepPass], [["Links", "Link"], [links[0], links[0]], links[1]]]));
  }; }

  var SEC = [{ type: "head", en: "Section and materials", ms: "Section dan bahan" },
    { k: "b", tex: "b", unit: "mm", min: 150, max: 2000, en: "Section width: the side along the axis of bending", ms: "Lebar section: sisi sepanjang paksi bending" },
    { k: "h", tex: "h", unit: "mm", min: 150, max: 2000, en: "Section depth: the side in the plane of bending", ms: "Kedalaman section: sisi dalam satah bending" },
    { k: "fck", tex: "f_{ck}", unit: "N/mm2", min: 20, max: 50, en: "Concrete strength", ms: "Kekuatan konkrit" }];
  var BRACE = { type: "seg", k: "brace", en: "Braced or unbraced", ms: "Braced atau unbraced", opts: [["braced", "Braced", "Braced"], ["unbraced", "Unbraced", "Unbraced"]] };
  function CURV(k, en, ms) { return { type: "seg", k: k, en: en, ms: ms, opts: [["single", "Single curvature: tension on the same face", "Single curvature: tension pada muka yang sama"], ["double", "Double curvature: tension on opposite faces", "Double curvature: tension pada muka bertentangan"]] }; }
  var COVER = [{ k: "cnom", tex: "c_{nom}", unit: "mm", min: 15, max: 100, en: "Nominal cover to the links", ms: "Nominal cover ke link" }, { k: "plink", tex: "\\varphi_{link}", unit: "mm", min: 6, max: 16, en: "Size of the links", ms: "Saiz link" }];
  var FYKC = { type: "const", k: "fyk", tex: "f_{yk}", val: 500, unit: "N/mm2", src: "B500", en: "Steel strength; f<sub>yd</sub> = 0.87f<sub>yk</sub> = 435 N/mm², E<sub>s</sub> = 200 kN/mm²", ms: "Kekuatan steel; f<sub>yd</sub> = 0.87f<sub>yk</sub> = 435 N/mm², E<sub>s</sub> = 200 kN/mm²" };
  var CREEP = [{ type: "const", k: "psi", tex: "M_{0Eqp}/M_{0Ed}", html: "M<sub>0Eqp</sub>/M<sub>0Ed</sub>", val: 0.67, dec: 2, src: "Unit 9 §3", en: "Quasi-permanent share of the first-order moment", ms: "Bahagian quasi-permanent bagi first-order moment" },
    { type: "const", k: "RH", tex: "RH", val: 80, unit: "%", src: "EC2 Annex B", en: "Relative humidity; loading at t<sub>0</sub> = 30 days, cement class R", ms: "Kelembapan relatif; pembebanan pada t<sub>0</sub> = 30 hari, simen kelas R" }];
  function inputsOne(slender) {
    return SEC.concat([{ type: "head", en: "Column", ms: "Column" }, BRACE, { k: "l0", tex: "l_0", unit: "mm", min: 500, max: 30000, en: "Effective length in the plane of bending (calculator 1)", ms: "Effective length dalam satah bending (kalkulator 1)" },
      { type: "head", en: "Design axial force and first-order end moments", ms: "Design axial force dan first-order end moment" }, { k: "NEd", tex: "N_{Ed}", unit: "kN", min: 1, max: 50000, en: "Design axial force", ms: "Design axial force" },
      { k: "Mt", tex: "M_{top}", unit: "kNm", min: 0, max: 5000, en: "First-order moment at the top (its size, without sign)", ms: "First-order moment di atas (saiznya, tanpa tanda)" },
      { k: "Mb", tex: "M_{bot}", unit: "kNm", min: 0, max: 5000, en: "First-order moment at the bottom (its size, without sign)", ms: "First-order moment di bawah (saiznya, tanpa tanda)" },
      CURV("c", "The end moments bend the column in", "End moment melenturkan column dalam"), { type: "head", en: "Cover and bars", ms: "Cover dan bar" }], COVER,
      [{ k: "nb", tex: "n", min: 4, max: 24, en: "Number of bars, half at each of the two faces (4, 6, 8, …)", ms: "Bilangan bar, separuh pada setiap satu daripada dua muka (4, 6, 8, …)" },
        { k: "phi", tex: "\\varphi", unit: "mm", min: 12, max: 40, en: "Size of the bars", ms: "Saiz bar" }, { type: "head", en: "Fixed in this course", ms: "Ditetapkan dalam kursus ini" }, FYKC], slender ? CREEP : []);
  }
  C.add({ id: "cal3", inputs: inputsOne(false), run: oneAxis(false), presets: [
    { en: "Worked Example 8.1", ms: "Worked Example 8.1", v: { b: 400, h: 400, fck: 30, brace: "braced", l0: 1806, NEd: 2400, Mt: 90, Mb: 60, c: "double", cnom: 30, plink: 6, nb: 4, phi: 16 } },
    { en: "Faded Example 8.2", ms: "Faded Example 8.2", v: { b: 300, h: 300, fck: 30, brace: "braced", l0: 2600, NEd: 350, Mt: 90, Mb: 45, c: "double", cnom: 30, plink: 6, nb: 4, phi: 20 } }] });
  C.add({ id: "cal4", inputs: inputsOne(true), run: oneAxis(true), presets: [
    { en: "Worked Example 9.1 (A)", ms: "Worked Example 9.1 (A)", v: { b: 300, h: 300, fck: 30, brace: "braced", l0: 5000, NEd: 1000, Mt: 40, Mb: 40, c: "single", cnom: 30, plink: 6, nb: 4, phi: 20 } },
    { en: "Double curvature", ms: "Double curvature", v: { b: 300, h: 250, fck: 25, brace: "braced", l0: 4130, NEd: 1200, Mt: 35, Mb: 25, c: "double", cnom: 30, plink: 6, nb: 6, phi: 20 } },
    { en: "Unbraced", ms: "Unbraced", v: { b: 300, h: 250, fck: 25, brace: "unbraced", l0: 4130, NEd: 1200, Mt: 35, Mb: 25, c: "double", cnom: 30, plink: 8, nb: 6, phi: 25 } }] });

  /* what the biaxial calculator shares with these two */
  C.col = { F: F, E: E, T: T, hN: hN, barA: barA, FYD: FYD, FYK: FYK, AX: AX, nm: nm, ends: ends, sect: sect, resist: resist, steel: steel, krOf: krOf, common: common, slenderSteps: slenderSteps, depthSteps: depthSteps, firstOrder: firstOrder,
    med: med, medStep: medStep, creepSteps: creepSteps, curvSteps: curvSteps, loopRows: loopRows, chartSteps: chartSteps, limitSteps: limitSteps, resistSteps: resistSteps, passStep: passStep, linkSteps: linkSteps,
    SEC: SEC, BRACE: BRACE, CURV: CURV, COVER: COVER, FYKC: FYKC, CREEP: CREEP };
})();
