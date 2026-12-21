/* The column calculators of SEAA 4333 (Units 7 to 9), for the frame in shared/calc.js. Version 1.0 (14 Dec 2026).

   cal1  Slenderness of a rectangular column about both axes: clear height, relative flexibility, effective
       length, slenderness ratio, slenderness limit and the verdict. The course method of Unit 7 (Notes §3 to
       §6; DECISIONS.md, 14 Nov 2026), in the order and with the symbols of Worked Example 7.1:
         clear height   l = H - h_b              storey height less the depth of the beam in that plane
         flexibility    k = K_c / (2 ΣK_b)       K = I/l; never below 0.1; fixed base 0.1; pinned base ∞   Eq. (7.4)
         braced         l_0 = 0.5 l √[(1 + k_1/(0.45 + k_1))(1 + k_2/(0.45 + k_2))]                        Eq. (7.2)
         unbraced       l_0 = l max{√(1 + 10 k_1 k_2/(k_1 + k_2)); (1 + k_1/(1 + k_1))(1 + k_2/(1 + k_2))}   Eq. (7.3)
         slenderness    λ = l_0/i, i = h/√12 with h in the plane of bending                                Eq. (7.5), (7.6)
         limit          λ_lim = 20 A B C/√n, C = 1.7 - r_m, n = N_Ed/(A_c f_cd)                             Eq. (7.7) to (7.9)
         r_m            M_01/M_02 with its sign; 1 when unbraced, or when |M_02| <= N_Ed l_0/400
       Not covered: a bottom end framed differently from the top, columns above and below in the joint
       stiffness, sections other than a rectangle, A and B other than 0.7 and 1.1.

   The numbers are worked out here, in the browser, at full precision. web/functest_calc.cjs compares every
   result, for the two starting cases and for several hundred random ones, with the Column Lab's own function
   (axisCalc, labs/column.html) and with the calc sheets of Examples 1 and 2 on the same page.

   SPDX-License-Identifier: MIT
   Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia */
(function () {
  "use strict";
  var C = window.RZCalc; if (!C) return;
  var F = C.fix, E = C.eng, INF = Infinity;
  var AX = { z: ["about z", "pada paksi z"], y: ["about y", "pada paksi y"] };
  function T(en, ms, a, more) { var o = { en: en + (a ? " (" + AX[a][0] + ")" : ""), ms: ms + (a ? " (" + AX[a][1] + ")" : "") }; for (var k in more || {}) o[k] = more[k]; return o; }

  /* ========================================================================================== cal1 Slenderness */
  var BEAMS = { z: ["in the plane of bending about z", "dalam satah bending pada paksi z"], y: ["in the plane of bending about y", "dalam satah bending pada paksi y"] };
  function beamInputs(a) {
    return [{ type: "head", en: "Beams at the top of the column, " + BEAMS[a][0], ms: "Beam di hujung atas column, " + BEAMS[a][1] },
      { k: "bb" + a, tex: "b_{b," + a + "}", unit: "mm", min: 100, max: 1500, en: "Width of these beams", ms: "Lebar beam ini" },
      { k: "hb" + a, tex: "h_{b," + a + "}", unit: "mm", min: 150, max: 2500, en: "Depth of these beams", ms: "Kedalaman beam ini" },
      { k: "L1" + a, tex: "L_{b1," + a + "}", unit: "mm", min: 0, max: 20000, en: "Span of the beam on one side (0: no beam on that side)", ms: "Span beam pada satu sisi (0: tiada beam pada sisi itu)" },
      { k: "L2" + a, tex: "L_{b2," + a + "}", unit: "mm", min: 0, max: 20000, en: "Span of the beam on the other side (0: no beam on that side)", ms: "Span beam pada sisi yang satu lagi (0: tiada beam pada sisi itu)" }];
  }
  function momentInputs(a) {
    return [{ k: "M" + a + "t", tex: "M_{" + a + ",top}", unit: "kNm", min: 0, max: 5000, en: "First-order moment " + AX[a][0] + " at the top (its size, without sign)", ms: "First-order moment " + AX[a][1] + " di atas (saiznya, tanpa tanda)" },
      { k: "M" + a + "b", tex: "M_{" + a + ",bot}", unit: "kNm", min: 0, max: 5000, en: "First-order moment " + AX[a][0] + " at the bottom (its size, without sign)", ms: "First-order moment " + AX[a][1] + " di bawah (saiznya, tanpa tanda)" },
      { type: "seg", k: "c" + a, en: "The moments " + AX[a][0] + " bend the column in", ms: "Moment " + AX[a][1] + " melenturkan column dalam",
        opts: [["single", "Single curvature: tension on the same face", "Single curvature: tension pada muka yang sama"], ["double", "Double curvature: tension on opposite faces", "Double curvature: tension pada muka bertentangan"]] }];
  }
  var SLENDER_BOX = function (a, big) {
    return big ? ["<b>λ &gt; λ<sub>lim</sub>: slender " + AX[a][0] + ".</b> The second-order moment M<sub>2</sub> must be added to the design moment (Unit 9).",
      "<b>λ &gt; λ<sub>lim</sub>: slender " + AX[a][1] + ".</b> Second-order moment M<sub>2</sub> mesti ditambah kepada design moment (Unit 9)."]
      : ["<b>λ ≤ λ<sub>lim</sub>: non-slender " + AX[a][0] + ".</b> Design for the first-order moments with the minimum eccentricity (Unit 8).",
        "<b>λ ≤ λ<sub>lim</sub>: non-slender " + AX[a][1] + ".</b> Design untuk first-order moment dengan minimum eccentricity (Unit 8)."]; };

  function slenderness(S, v) {
    var x = S.x, side = { z: "h", y: "b" }, other = { z: "b", y: "h" }, braced = v.brace !== "unbraced", info = {};
    ["z", "y"].forEach(function (a) {
      var L = [["L1" + a, x["L1" + a]], ["L2" + a, x["L2" + a]]].filter(function (p) { return p[1] > 0; });
      L.forEach(function (p) { if (p[1] < 1000) S.stop("A beam span is 0 (no beam on that side) or at least 1000 mm: check " + S.v[p[0]].html + ".", "Span beam ialah 0 (tiada beam pada sisi itu) atau sekurang-kurangnya 1000 mm: semak " + S.v[p[0]].html + "."); });
      info[a] = { spans: L };
    });

    /* ---- 1 */
    S.part("Clear heights and section", "Clear height dan section");
    ["z", "y"].forEach(function (a) {
      if (info[a].spans.length) S.calc("l" + a, "l_" + a, x.H - x["hb" + a], F(0), "mm", T("Clear height", "Clear height", a, { ref: "EC2 5.8.3.2(3)", lines: ["H - h_{b," + a + "}", "@H@ - @hb" + a + "@"],
        why: a === "z" ? ["The clear height is taken in each plane: the storey height less the depth of the beam that frames in in that plane.", "Clear height diambil dalam setiap satah: ketinggian tingkat tolak kedalaman beam yang masuk dalam satah itu."] : null }));
      else S.text(T("Clear height", "Clear height", a, { ref: "EC2 5.8.3.2(3)", body: ["No beam frames in at the top in this plane, so there is no beam depth to take off: the clear height is the storey height.",
        "Tiada beam yang masuk di hujung atas dalam satah ini, jadi tiada kedalaman beam untuk ditolak: clear height ialah ketinggian tingkat."], sets: [["l" + a, "l_" + a, x.H, F(0), "mm"]], outVar: "l" + a }));
      if (!(x["l" + a] > 0)) S.stop("The beam " + AX[a][0] + " is as deep as the storey is high, so no clear height is left. Check H and the beam depth.", "Beam " + AX[a][1] + " sedalam ketinggian tingkat, jadi tiada clear height yang tinggal. Semak H dan kedalaman beam.");
    });
    S.calc("Ac", "A_c", x.b * x.h, F(0), "mm2", T("Area of the concrete section", "Luas section konkrit", null, { ref: "Statics", lines: ["b\\,h", "@b@ \\times @h@"] }));

    /* ---- 2 */
    S.part("Second moments of area and stiffnesses", "Second moment of area dan stiffness");
    ["z", "y"].forEach(function (a) {
      var s = side[a], o = other[a], sp = info[a].spans;
      S.calc("I" + a, "I_" + a, x[o] * Math.pow(x[s], 3) / 12, E(9, 4), "mm4", T("Second moment of area of the column", "Second moment of area column", a, { ref: "Statics",
        lines: ["\\frac{" + o + "\\," + s + "^3}{12}", "\\frac{@" + o + "@ \\times @" + s + "@^3}{12}"],
        why: ["Bending " + AX[a][0] + ": " + s + " = " + S.v[s].f.html(x[s]) + " mm is the side in the plane of bending, so it is the one cubed.",
          "Bending " + AX[a][1] + ": " + s + " = " + S.v[s].f.html(x[s]) + " mm ialah sisi dalam satah bending, jadi sisi itulah yang dinaikkan kepada kuasa tiga."] }));
      S.calc("Kc" + a, "K_{c," + a + "}", x["I" + a] / x["l" + a], E(5, 4), "mm3", T("Stiffness of the column", "Stiffness column", a, { ref: "K = I/l", lines: ["\\frac{I_" + a + "}{l_" + a + "}", "\\frac{@I" + a + "@}{@l" + a + "@}"] }));
      if (!sp.length) return;
      S.calc("Ib" + a, "I_{b," + a + "}", x["bb" + a] * Math.pow(x["hb" + a], 3) / 12, E(9, 4), "mm4", T("Second moment of area of a beam", "Second moment of area satu beam", a, { ref: "Statics",
        lines: ["\\frac{b_{b," + a + "}\\,h_{b," + a + "}^{\\,3}}{12}", "\\frac{@bb" + a + "@ \\times @hb" + a + "@^3}{12}"] }));
      sp.forEach(function (p, j) {
        var n = sp.length === 1 ? "" : String(j + 1), key = "Kb" + n + a;
        p.push(key);
        S.calc(key, "K_{b" + n + "," + a + "}", x["Ib" + a] / p[1], E(5, 4), "mm3", T(sp.length === 1 ? "Stiffness of the beam" : "Stiffness of beam " + n, sp.length === 1 ? "Stiffness beam" : "Stiffness beam " + n, a,
          { ref: "K = I/l", lines: ["\\frac{I_{b," + a + "}}{" + S.v[p[0]].tex + "}", "\\frac{@Ib" + a + "@}{@" + p[0] + "@}"] }));
      });
    });

    /* ---- 3 */
    S.part("Relative flexibilities", "Relative flexibility");
    ["z", "y"].forEach(function (a) {
      var sp = info[a].spans, k2 = "k2" + a, tex = "k_{2," + a + "}";
      if (!sp.length) { S.text(T("Relative flexibility at the top end", "Relative flexibility di hujung atas", a, { ref: "EC2 5.8.3.2(3)",
        body: ["No beam frames in at the top in this plane, so nothing restrains the rotation of that end: k<sub>2</sub> → ∞, as for a pinned end.",
          "Tiada beam yang masuk di hujung atas dalam satah ini, jadi tiada apa yang menahan putaran hujung itu: k<sub>2</sub> → ∞, seperti hujung pinned."], sets: [[k2, tex, INF, F(3), ""]], outVar: k2 })); return; }
      var sum = sp.reduce(function (t, p) { return t + x[p[2]]; }, 0), den = sp.length === 1 ? "@" + sp[0][2] + "@" : "(@" + sp[0][2] + "@ + @" + sp[1][2] + "@)";
      S.calc(k2, tex, x["Kc" + a] / (2 * sum), F(3), "", T("Relative flexibility at the top end", "Relative flexibility di hujung atas", a, { ref: "Eq. (7.4) · RDF §14",
        lines: ["\\frac{K_{c," + a + "}}{2\\,\\textstyle\\sum K_{b," + a + "}}", "\\frac{@Kc" + a + "@}{2 \\times " + den + "}"],
        why: sp.length === 1 ? ["One beam frames in at this end, so the sum holds one stiffness. Each beam counts as 2K: a reduced stiffness that allows for cracking.",
          "Satu beam masuk di hujung ini, jadi hanya ada satu stiffness dalam jumlah itu. Setiap beam dikira sebagai 2K: stiffness yang dikurangkan untuk mengambil kira cracking."]
          : ["Two beams frame in at this end, one on each side: two stiffnesses in the sum. Each beam counts as 2K: a reduced stiffness that allows for cracking.",
            "Dua beam masuk di hujung ini, satu pada setiap sisi: dua stiffness dalam jumlah itu. Setiap beam dikira sebagai 2K: stiffness yang dikurangkan untuk mengambil kira cracking."] }));
      S.limit(k2, tex, k2, 0.1, T("k is not less than 0.1", "k tidak kurang daripada 0.1", a, { ref: "EC2 5.8.3.2(3)",
        why: a === "z" ? ["A fully rigid restraint is rare in practice, so EC2 recommends k ≥ 0.1.", "Restraint tegar sepenuhnya jarang berlaku, jadi EC2 mengesyorkan k ≥ 0.1."] : null }));
    });
    var base = v.base === "fixed" ? { val: function () { return 0.1; }, out: ["k<sub>1</sub> = 0.1", "k<sub>1</sub> = 0.1"],
      body: ["The column is fixed into a footing designed for the moment. A fully rigid end would be k = 0; EC2 recommends not less than 0.1, so the fixed base takes k<sub>1</sub> = 0.1 about both axes.",
        "Column ini fixed ke dalam footing yang di-design untuk moment. Hujung yang tegar sepenuhnya bermaksud k = 0; EC2 mengesyorkan tidak kurang daripada 0.1, jadi fixed base mengambil k<sub>1</sub> = 0.1 pada kedua-dua paksi."] }
      : v.base === "pinned" ? { val: function () { return INF; }, out: ["k<sub>1</sub> → ∞", "k<sub>1</sub> → ∞"],
        body: ["The base is pinned: it gives no restraint against rotation, so k<sub>1</sub> → ∞ about both axes.", "Base ini pinned: ia tidak memberi restraint terhadap putaran, jadi k<sub>1</sub> → ∞ pada kedua-dua paksi."] }
        : { val: function (a) { return x["k2" + a]; }, out: ["k<sub>1</sub> = k<sub>2</sub>", "k<sub>1</sub> = k<sub>2</sub>"],
          body: ["The bottom end is framed in the same way as the top, so about each axis k<sub>1</sub> = k<sub>2</sub>.", "Hujung bawah mempunyai susunan beam yang sama seperti hujung atas, jadi pada setiap paksi k<sub>1</sub> = k<sub>2</sub>."] };
    S.text(T("Relative flexibility at the bottom end", "Relative flexibility di hujung bawah", null, { ref: "EC2 5.8.3.2(3)", body: base.body, out: base.out,
      sets: ["z", "y"].map(function (a) { return ["k1" + a, "k_{1," + a + "}", base.val(a), v.base === "fixed" ? F(1) : S.v["k2" + a].f, ""]; }) }));

    /* ---- 4 */
    S.part(braced ? "Effective lengths, braced" : "Effective lengths, unbraced", braced ? "Effective length, braced" : "Effective length, unbraced");
    ["z", "y"].forEach(function (a) {
      var k1 = x["k1" + a], k2 = x["k2" + a], l = x["l" + a], la = "@l" + a + "@", s1 = "k_{1," + a + "}", s2 = "k_{2," + a + "}", n1 = "@k1" + a + "@", n2 = "@k2" + a + "@";
      var pin = k1 === INF || k2 === INF, PIN = ["A pinned end has k → ∞: its bracket tends to 2.", "Hujung pinned mempunyai k → ∞: kurungannya menghampiri 2."];
      if (braced) {
        var f = function (k) { return k === INF ? 2 : 1 + k / (0.45 + k); }, bs = function (s) { return "\\left(1+\\frac{" + s + "}{0.45+" + s + "}\\right)"; },
          bn = function (k, n) { return k === INF ? "(2)" : "\\left(1+\\frac{" + n + "}{0.45+" + n + "}\\right)"; }, root = Math.sqrt(f(k1) * f(k2));
        S.calc("l0" + a, "l_{0," + a + "}", 0.5 * l * root, F(0), "mm", T("Effective length, braced", "Effective length, braced", a, { ref: "EC2 Eq. 5.15 · Eq. (7.2)",
          lines: ["0.5\\,l_" + a + "\\sqrt{" + bs(s1) + bs(s2) + "}", "0.5 \\times " + la + " \\times \\sqrt{" + bn(k1, n1) + bn(k2, n2) + "}", "0.5 \\times " + la + " \\times " + S.n(root, 4)],
          why: pin ? PIN : k1 === 0.1 && k2 === 0.1 ? ["With k at its floor of 0.1 at both ends, l<sub>0</sub> = 0.59l: the shortest effective length that EC2 allows for a braced column.",
            "Dengan k pada nilai minimum 0.1 di kedua-dua hujung, l<sub>0</sub> = 0.59l: effective length paling pendek yang EC2 benarkan bagi column braced."] : null }));
        return;
      }
      if (k1 === INF && k2 === INF) S.stop("Unbraced, and no restraint against rotation at either end " + AX[a][0] + ": the column is a mechanism, it has no effective length. Give it a beam at the top in this plane, or a base that is not pinned.",
        "Unbraced, dan tiada restraint terhadap putaran di mana-mana hujung " + AX[a][1] + ": column ini ialah mechanism, ia tiada effective length. Beri ia beam di hujung atas dalam satah ini, atau base yang bukan pinned.");
      var A = "\\begin{array}{l}", Z = "\\end{array}", MAX = function (p, q, gap) { return "\\max\\left\\{" + A + p + "\\\\[" + gap + "pt] " + q + Z + "\\right\\}"; }, ta, tb, lines;
      if (pin) {                                          /* one end pinned: the limits of the two terms as that k grows without bound */
        var k = k1 === INF ? k2 : k1, s = k1 === INF ? s2 : s1, n = k1 === INF ? n2 : n1;
        ta = Math.sqrt(1 + 10 * k); tb = 2 * (1 + k / (1 + k));
        lines = ["l_" + a + " \\cdot " + MAX("\\sqrt{1+10\\," + s + "}", "2\\left(1+\\dfrac{" + s + "}{1+" + s + "}\\right)", 9),
          la + " \\times " + MAX("\\sqrt{1+10 \\times " + n + "}", "2 \\times \\left(1+\\dfrac{" + n + "}{1+" + n + "}\\right)", 9)];
      } else {
        ta = Math.sqrt(1 + 10 * k1 * k2 / (k1 + k2)); tb = (1 + k1 / (1 + k1)) * (1 + k2 / (1 + k2));
        lines = ["l_" + a + " \\cdot " + MAX("\\sqrt{1+10\\,\\dfrac{" + s1 + "\\," + s2 + "}{" + s1 + "+" + s2 + "}}", "\\left(1+\\dfrac{" + s1 + "}{1+" + s1 + "}\\right)\\left(1+\\dfrac{" + s2 + "}{1+" + s2 + "}\\right)", 9),
          la + " \\times " + MAX("\\sqrt{1+10 \\times \\dfrac{" + n1 + " \\times " + n2 + "}{" + n1 + "+" + n2 + "}}", "\\left(1+\\dfrac{" + n1 + "}{1+" + n1 + "}\\right)\\left(1+\\dfrac{" + n2 + "}{1+" + n2 + "}\\right)", 9)];
      }
      lines.push(la + " \\times " + MAX(S.n(ta, 4), S.n(tb, 4), 3), la + " \\times " + S.n(Math.max(ta, tb), 4));
      S.calc("l0" + a, "l_{0," + a + "}", l * Math.max(ta, tb), F(0), "mm", T("Effective length, unbraced", "Effective length, unbraced", a, { ref: "EC2 Eq. 5.16 · Eq. (7.3)", lines: lines,
        why: pin ? ["One end is pinned (k → ∞): k<sub>1</sub>k<sub>2</sub>/(k<sub>1</sub> + k<sub>2</sub>) tends to the k of the other end, and the bracket of the pinned end tends to 2. Take the larger of the two terms.",
          "Satu hujung pinned (k → ∞): k<sub>1</sub>k<sub>2</sub>/(k<sub>1</sub> + k<sub>2</sub>) menghampiri k hujung yang satu lagi, dan kurungan hujung pinned menghampiri 2. Ambil yang lebih besar antara dua sebutan itu."]
          : ta > tb ? ["Take the larger of the two terms. Here the square-root term governs.", "Ambil yang lebih besar antara dua sebutan itu. Di sini sebutan punca kuasa dua yang menentukan."]
            : ["Take the larger of the two terms. Here the product term governs.", "Ambil yang lebih besar antara dua sebutan itu. Di sini sebutan hasil darab yang menentukan."] }));
    });

    /* ---- 5 */
    S.part("Slenderness ratios", "Slenderness ratio");
    ["z", "y"].forEach(function (a) {
      var s = side[a];
      S.calc("i" + a, "i_" + a, x[s] / Math.sqrt(12), F(1), "mm", T("Radius of gyration", "Radius of gyration", a, { ref: "Eq. (7.6)", lines: ["\\frac{" + s + "}{\\sqrt{12}}", "\\frac{@" + s + "@}{\\sqrt{12}}"],
        why: ["Rectangle: i = h/√12, with the side in the plane of bending. About " + a + " that side is " + s + ".", "Segi empat tepat: i = h/√12, dengan sisi dalam satah bending. Pada paksi " + a + " sisi itu ialah " + s + "."] }));
      S.calc("lam" + a, "\\lambda_" + a, x["l0" + a] / x["i" + a], F(1), "", T("Slenderness ratio", "Slenderness ratio", a, { ref: "EC2 Eq. 5.14 · Eq. (7.5)", lines: ["\\frac{l_{0," + a + "}}{i_" + a + "}", "\\frac{@l0" + a + "@}{@i" + a + "@}"] }));
    });

    /* ---- 6 */
    S.part("Relative axial force", "Relative axial force");
    S.calc("fcd", "f_{cd}", 0.85 * x.fck / 1.5, F(2), "N/mm2", T("Design strength of the concrete", "Design strength konkrit", null, { ref: "EC2 3.1.6(1)", lines: ["\\frac{0.85\\,f_{ck}}{1.5}", "\\frac{0.85 \\times @fck@}{1.5}"],
      why: ["α<sub>cc</sub> = 0.85 and γ<sub>c</sub> = 1.5.", "α<sub>cc</sub> = 0.85 dan γ<sub>c</sub> = 1.5."] }));
    S.calc("n", "n", x.NEd * 1e3 / (x.Ac * x.fcd), F(3), "", T("Relative axial force", "Relative axial force", null, { ref: "EC2 5.8.3.1(1) · Eq. (7.9)",
      lines: ["\\frac{N_{Ed} \\times 10^3}{A_c\\,f_{cd}}", "\\frac{@NEd@ \\times 10^{3}}{@Ac@ \\times @fcd@}"],
      why: ["n says how hard the column is pushed: the nearer to 1, the lower the limit.", "n menunjukkan betapa kuat column itu ditekan: semakin hampir kepada 1, semakin rendah hadnya."] }));

    /* ---- 7 and 8 */
    var LIM = function (name, tex, Cn, Ct, title) {
      S.calc(name, tex, 20 * x.A * x.B * x[Cn] / Math.sqrt(x.n), F(1), "", { en: title[0], ms: title[1], ref: "EC2 Eq. 5.13N · Eq. (7.7)",
        lines: ["\\frac{20\\,A\\,B\\," + Ct + "}{\\sqrt{n}}", "\\frac{20 \\times @A@ \\times @B@ \\times @" + Cn + "@}{\\sqrt{@n@}}", "\\frac{" + S.n(20 * x.A * x.B * x[Cn], 2) + "}{" + S.n(Math.sqrt(x.n), 4) + "}"], why: title[2] }); };
    var step = {}, VERDICT = function (a, lim, limTex) {
      S.compare("slender" + a, ["\\lambda_" + a + " = @lam" + a + "@", x["lam" + a]], [limTex + " = @" + lim + "@", x[lim]], T("Slenderness classification", "Klasifikasi slenderness", a, { ref: "EC2 5.8.3.1(1)",
        above: { box: SLENDER_BOX(a, true), out: ["Slender", "Slender"] }, below: { box: SLENDER_BOX(a, false), out: ["Non-slender", "Non-slender"], kind: "ok" } }));
      step[a] = S.last; };
    if (!braced) {
      S.part("Slenderness limit and verdict", "Slenderness limit dan keputusan");
      S.text(T("Moment ratio of an unbraced column", "Moment ratio bagi column unbraced", null, { ref: "EC2 5.8.3.1(1)",
        body: ["The column is unbraced, so EC2 takes r<sub>m</sub> = 1 whatever the end moments: the curvature of the sway analysis does not raise the limit.",
          "Column ini unbraced, jadi EC2 mengambil r<sub>m</sub> = 1 walau apa pun end moment-nya: curvature daripada analisis sway tidak menaikkan had."], sets: [["rm", "r_m", 1, F(0), ""]], outVar: "rm" }));
      S.calc("C", "C", 1.7 - x.rm, F(1), "", T("Factor C, about both axes", "Faktor C, pada kedua-dua paksi", null, { ref: "EC2 5.8.3.1(1) · Eq. (7.8)", lines: ["1.7 - r_m", "1.7 - @rm@"] }));
      LIM("lim", "\\lambda_{lim}", "C", "C", ["Slenderness limit, about both axes", "Slenderness limit, pada kedua-dua paksi",
        ["One limit serves both axes: A, B, C and n are the same about z and about y.", "Satu had digunakan untuk kedua-dua paksi: A, B, C dan n sama pada paksi z dan paksi y."]]);
      S.x.limz = S.x.limy = x.lim; S.v.limz = S.v.limy = S.v.lim; S.x.rmz = S.x.rmy = 1; S.x.Cz = S.x.Cy = x.C;
      VERDICT("z", "lim", "\\lambda_{lim}"); VERDICT("y", "lim", "\\lambda_{lim}");
    } else {
      S.part("Moment ratio and C", "Moment ratio dan C");
      ["z", "y"].forEach(function (a) {
        var top = x["M" + a + "t"], bot = x["M" + a + "b"], big = top >= bot ? "M" + a + "t" : "M" + a + "b", small = top >= bot ? "M" + a + "b" : "M" + a + "t", dbl = v["c" + a] === "double", mf = F(3, true);
        S.calc("ei" + a, "e_{i," + a + "}", x["l0" + a] / 400, F(2), "mm", T("Imperfection eccentricity", "Imperfection eccentricity", a, { ref: "EC2 5.2(9)", lines: ["\\frac{l_{0," + a + "}}{400}", "\\frac{@l0" + a + "@}{400}"],
          why: a === "z" ? ["No column is perfectly straight: EC2 gives every column this eccentricity of its axial force.", "Tiada column yang lurus sempurna: EC2 memberi setiap column eccentricity ini bagi axial force-nya."] : null }));
        S.calc("Mi" + a, "N_{Ed}\\,e_{i," + a + "}", x.NEd * x["ei" + a] / 1e3, F(2), "kNm", T("Imperfection moment", "Imperfection moment", a, { ref: "EC2 5.2(9)", html: "N<sub>Ed</sub>e<sub>i," + a + "</sub>",
          lines: ["\\frac{N_{Ed} \\times e_{i," + a + "}}{10^3}", "\\frac{@NEd@ \\times @ei" + a + "@}{10^{3}}"],
          why: a === "z" ? ["kN × mm ÷ 10³ = kN m. This is N<sub>Ed</sub>l<sub>0</sub>/400, the moment that the end moments are compared with.", "kN × mm ÷ 10³ = kN m. Inilah N<sub>Ed</sub>l<sub>0</sub>/400, moment yang dibandingkan dengan end moment."] : null }));
        var gov = S.compare("gov" + a, ["|M_{02," + a + "}| = \\max(@M" + a + "t@,\\ @M" + a + "b@) = " + mf.tex(Math.max(top, bot)) + "\\ \\text{kN m}", Math.max(top, bot)],
          ["N_{Ed}\\,e_{i," + a + "} = @Mi" + a + "@\\ \\text{kN m}", x["Mi" + a]], T("Larger end moment against the imperfection moment", "End moment yang lebih besar berbanding imperfection moment", a, { ref: "EC2 5.8.3.1(1)",
            above: { box: ["<b>The end moments govern.</b> |M<sub>02</sub>| is larger than the imperfection moment, so r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, with its sign.",
              "<b>End moment menentukan.</b> |M<sub>02</sub>| lebih besar daripada imperfection moment, jadi r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, dengan tandanya."], out: ["End moments govern", "End moment menentukan"] },
            below: { box: ["<b>The imperfection governs.</b> |M<sub>02</sub>| does not exceed the imperfection moment, so the first-order moment comes mainly from imperfections: r<sub>m</sub> = 1.",
              "<b>Imperfection menentukan.</b> |M<sub>02</sub>| tidak melebihi imperfection moment, jadi first-order moment datang terutamanya daripada imperfection: r<sub>m</sub> = 1."],
              sets: [["rm" + a, "r_{m," + a + "}", 1, F(0), ""]], outVar: "rm" + a } }));
        if (gov) S.calc("rm" + a, "r_{m," + a + "}", (dbl ? -1 : 1) * x[small] / x[big], F(3), "", T("Moment ratio", "Moment ratio", a, { ref: "EC2 5.8.3.1(1) · Eq. (7.9)",
          lines: ["\\frac{M_{01," + a + "}}{M_{02," + a + "}}", "\\frac{" + (dbl ? "-" : "") + "@" + small + "@}{@" + big + "@}"],
          why: dbl ? ["M<sub>02</sub> is the larger end moment, " + mf.html(x[big]) + " kN m, and M<sub>01</sub> the smaller, " + mf.html(x[small]) + " kN m. They give tension on opposite faces (double curvature), so M<sub>01</sub> takes the opposite sign and r<sub>m</sub> is negative.",
            "M<sub>02</sub> ialah end moment yang lebih besar, " + mf.html(x[big]) + " kN m, dan M<sub>01</sub> yang lebih kecil, " + mf.html(x[small]) + " kN m. Kedua-duanya memberi tension pada muka bertentangan (double curvature), jadi M<sub>01</sub> mengambil tanda berlawanan dan r<sub>m</sub> negatif."]
            : ["M<sub>02</sub> is the larger end moment, " + mf.html(x[big]) + " kN m, and M<sub>01</sub> the smaller, " + mf.html(x[small]) + " kN m. They give tension on the same face (single curvature), so M<sub>01</sub> has the sign of M<sub>02</sub> and r<sub>m</sub> is positive.",
              "M<sub>02</sub> ialah end moment yang lebih besar, " + mf.html(x[big]) + " kN m, dan M<sub>01</sub> yang lebih kecil, " + mf.html(x[small]) + " kN m. Kedua-duanya memberi tension pada muka yang sama (single curvature), jadi M<sub>01</sub> mempunyai tanda yang sama dengan M<sub>02</sub> dan r<sub>m</sub> positif."] }));
        S.calc("C" + a, "C_" + a, 1.7 - x["rm" + a], F(3), "", T("Factor C", "Faktor C", a, { ref: "EC2 5.8.3.1(1) · Eq. (7.8)", lines: ["1.7 - r_{m," + a + "}", x["rm" + a] < 0 ? "1.7 - (@rm" + a + "@)" : "1.7 - @rm" + a + "@"],
          why: x["rm" + a] === 1 ? ["C = 0.7 is the lowest value: the column is treated as bowed to one side by its imperfection.", "C = 0.7 ialah nilai paling rendah: column dianggap melengkung ke satu sisi akibat imperfection-nya."] : null }));
      });
      S.part("Slenderness limits and verdict", "Slenderness limit dan keputusan");
      ["z", "y"].forEach(function (a) {
        LIM("lim" + a, "\\lambda_{lim," + a + "}", "C" + a, "C_" + a, ["Slenderness limit (" + AX[a][0] + ")", "Slenderness limit (" + AX[a][1] + ")", null]);
        VERDICT(a, "lim" + a, "\\lambda_{lim," + a + "}");
      });
    }
    var rows = [];
    ["z", "y"].forEach(function (a) {
      rows.push("l0" + a, "lam" + a); if (braced) rows.push("lim" + a); else if (a === "z") rows.push("lim");
      rows.push([["Verdict " + AX[a][0], "Keputusan " + AX[a][1]], S.flags["slender" + a] ? ["Slender", "Slender"] : ["Non-slender", "Non-slender"], step[a]]);
    });
    S.summary(rows);
  }

  var FIXED = [{ type: "const", k: "A", tex: "A", val: 0.7, dec: 1, src: "EC2 5.8.3.1(1)", en: "Factor A of λ<sub>lim</sub> (0.7 when φ<sub>ef</sub> is not known)", ms: "Faktor A bagi λ<sub>lim</sub> (0.7 apabila φ<sub>ef</sub> tidak diketahui)" },
    { type: "const", k: "B", tex: "B", val: 1.1, dec: 1, src: "EC2 5.8.3.1(1)", en: "Factor B of λ<sub>lim</sub> (1.1 when ω is not known)", ms: "Faktor B bagi λ<sub>lim</sub> (1.1 apabila ω tidak diketahui)" }];
  C.add({ id: "cal1",
    inputs: [{ type: "head", en: "Frame and column", ms: "Frame dan column" },
      { type: "seg", k: "brace", en: "Braced or unbraced", ms: "Braced atau unbraced", opts: [["braced", "Braced: walls or cores resist the sway", "Braced: wall atau core menahan sway"], ["unbraced", "Unbraced: the frame itself resists the sway", "Unbraced: frame itu sendiri menahan sway"]] },
      { k: "b", tex: "b", unit: "mm", min: 150, max: 2000, en: "Section width, along the z-axis", ms: "Lebar section, sepanjang paksi z" },
      { k: "h", tex: "h", unit: "mm", min: 150, max: 2000, en: "Section depth, along the y-axis: the side in the plane of bending about z", ms: "Kedalaman section, sepanjang paksi y: sisi dalam satah bending pada paksi z" },
      { k: "H", tex: "H", unit: "mm", min: 1500, max: 15000, en: "Storey height, floor to floor (or footing to floor)", ms: "Ketinggian tingkat, lantai ke lantai (atau footing ke lantai)" },
      { k: "fck", tex: "f_{ck}", unit: "N/mm2", min: 20, max: 50, en: "Concrete strength", ms: "Kekuatan konkrit" }]
      .concat(beamInputs("z"), beamInputs("y"), [{ type: "head", en: "Bottom end of the column", ms: "Hujung bawah column" },
        { type: "seg", k: "base", en: "The bottom end is", ms: "Hujung bawah ialah", opts: [["same", "Framed like the top", "Susunan beam seperti hujung atas"], ["fixed", "Fixed base", "Fixed base"], ["pinned", "Pinned base", "Pinned base"]] },
        { type: "head", en: "Design axial force and first-order end moments", ms: "Design axial force dan first-order end moment" },
        { k: "NEd", tex: "N_{Ed}", unit: "kN", min: 1, max: 50000, en: "Design axial force", ms: "Design axial force" }], momentInputs("z"), momentInputs("y"),
      [{ type: "head", en: "Fixed in this course", ms: "Ditetapkan dalam kursus ini" }], FIXED),
    presets: [
      { en: "Example 1 (WE 7.1)", ms: "Contoh 1 (WE 7.1)", v: { brace: "braced", b: 250, h: 300, H: 6000, fck: 30, bbz: 250, hbz: 600, L1z: 6000, L2z: 0, bby: 250, hby: 600, L1y: 4500, L2y: 4500, base: "same",
        NEd: 1200, Mzt: 60, Mzb: 35, cz: "double", Myt: 1, Myb: 0, cy: "single" } },
      { en: "Example 2 (FE 7.2)", ms: "Contoh 2 (FE 7.2)", v: { brace: "unbraced", b: 300, h: 400, H: 3500, fck: 30, bbz: 250, hbz: 500, L1z: 6000, L2z: 6000, bby: 250, hby: 450, L1y: 5000, L2y: 5000, base: "fixed",
        NEd: 1600, Mzt: 85, Mzb: 70, cz: "double", Myt: 30, Myb: 25, cy: "double" } }],
    run: slenderness });
})();
