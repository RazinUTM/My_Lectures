#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia
"""The calc sheets of the Unit 7 Examples view: Worked Example 7.1 (x1) and Faded Example 7.2 (x2).

What: each example as the steps of a design calc sheet (Ref | Calculations | Output), in the order and with
the step numbers of Workbook Ch. 7 (7.5: eight steps; 7.6: six steps). web/build_page.py calls sheets() and
puts each sheet where web/src/p3_slides_examples.html has <div class="cs-slot" data-cs="x1">.

Method (the course method of Unit 7, Notes §3 to §6; DECISIONS.md, 14 Nov 2026):
  clear height   l = H - h_b              storey height less the depth of the beam in that plane
  flexibility    k = K_c / (2 ΣK_b)       K = I/l; never below 0.1; fixed base 0.1            Eq. (7.4)
  braced         l_0 = 0.5 l √[(1 + k_1/(0.45 + k_1))(1 + k_2/(0.45 + k_2))]                Eq. (7.2)
  unbraced       l_0 = l max{√(1 + 10 k_1 k_2/(k_1 + k_2)); (1 + k_1/(1 + k_1))(1 + k_2/(1 + k_2))}  Eq. (7.3)
  slenderness    λ = l_0/i, i = h/√12 with h in the plane of bending                        Eq. (7.5), (7.6)
  limit          λ_lim = 20 A B C/√n, C = 1.7 - r_m, n = N_Ed/(A_c f_cd)                     Eq. (7.7) to (7.9)
  r_m            M_01/M_02 with its sign; 1 when unbraced, or when |M_02| <= N_Ed l_0/400
Symbols are those of the notes; H is the storey height and L_b the span of a beam, as in the Column Lab.

The numbers are worked out by shared/calcsheet.py from the given data below; web/functest_calcsheet.cjs
reads every boxed result from the built page and compares it with the Column Lab's own function (axisCalc,
labs/column.html) and with the values recorded for the Unit on 14 Nov 2026.
"""
from calcsheet import Eng, Fix, Sheet

Z, Y = ("about z", "pada paksi z"), ("about y", "pada paksi y")
# said where a line prints one more digit of an earlier value than the step that produced it
MORE = ("One more digit of the value from the step before is carried here, so that the last figure of the result is right. In your calculator, keep the full value.",
        "Satu digit tambahan bagi nilai daripada langkah sebelumnya dibawa di sini, supaya angka terakhir hasilnya tepat. Dalam kalkulator anda, simpan nilai penuh.")


def _t(en: str, ms: str, ax=None) -> dict:
    """A step title in both languages, with the axis in brackets."""
    return {"en": en + (f" ({ax[0]})" if ax else ""), "ms": ms + (f" ({ax[1]})" if ax else "")}


def _lim_AB(S: Sheet) -> None:
    S.given("fck", r"f_{ck}", 30, "N/mm2", en="Concrete strength, C30/37", ms="Kekuatan konkrit, C30/37", src="EC2 Table 3.1")
    S.given("A", "A", 0.7, "", Fix(1), en="Factor A of λ<sub>lim</sub> (0.7 when φ<sub>ef</sub> is not known)",
            ms="Faktor A bagi λ<sub>lim</sub> (0.7 apabila φ<sub>ef</sub> tidak diketahui)", src="EC2 5.8.3.1(1)")
    S.given("B", "B", 1.1, "", Fix(1), en="Factor B of λ<sub>lim</sub> (1.1 when ω is not known)",
            ms="Faktor B bagi λ<sub>lim</sub> (1.1 apabila ω tidak diketahui)", src="EC2 5.8.3.1(1)")


def _slenderness(S: Sheet, a: str, side: str, ax) -> None:
    """i and λ about one axis; side is the section dimension in the plane of bending."""
    S.calc(f"i{a}", rf"i_{a}", f"{side}/sqrt(12)", Fix(1), "mm", ref="Eq. (7.6)",
           **_t("Radius of gyration", "Radius of gyration", ax),
           lines=[rf"\frac{{{side}}}{{\sqrt{{12}}}}", rf"\frac{{@{side}@}}{{\sqrt{{12}}}}"],
           why=(f"Rectangle: i = h/√12, with the side in the plane of bending. About {a} that side is {side}.",
                f"Segi empat tepat: i = h/√12, dengan sisi dalam satah bending. Pada paksi {a} sisi itu ialah {side}."))
    S.calc(f"lam{a}", rf"\lambda_{a}", f"l0{a}/i{a}", Fix(1), "", ref="EC2 Eq. 5.14 · Eq. (7.5)",
           **_t("Slenderness ratio", "Slenderness ratio", ax),
           lines=[rf"\frac{{l_{{0,{a}}}}}{{i_{a}}}", rf"\frac{{@l0{a}@}}{{@i{a}@}}"])


def _verdict(S: Sheet, a: str, ax) -> None:
    S.compare(f"slender{a}", (rf"\lambda_{a} = @lam{a}@", f"lam{a}"), (rf"\lambda_{{lim,{a}}} = @lim{a}@", f"lim{a}"),
              ref="EC2 5.8.3.1(1)", **_t("Slenderness classification", "Klasifikasi slenderness", ax),
              above={"box": (f"<b>λ &gt; λ<sub>lim</sub>: slender {ax[0]}.</b> The second-order moment M<sub>2</sub> must be added to the design moment (Unit 9).",
                             f"<b>λ &gt; λ<sub>lim</sub>: slender {ax[1]}.</b> Second-order moment M<sub>2</sub> mesti ditambah kepada design moment (Unit 9)."),
                     "out": ("Slender", "Slender")},
              below={"box": (f"<b>λ ≤ λ<sub>lim</sub>: non-slender {ax[0]}.</b> Design for the first-order moments with the minimum eccentricity (Unit 8).",
                             f"<b>λ ≤ λ<sub>lim</sub>: non-slender {ax[1]}.</b> Design untuk first-order moment dengan minimum eccentricity (Unit 8)."),
                     "out": ("Non-slender", "Non-slender"), "kind": "ok"})


def _summary(S: Sheet) -> None:
    rows = []
    for a, ax in (("z", Z), ("y", Y)):
        word = ("Slender", "Slender") if S.flags[f"slender{a}"] else ("Non-slender", "Non-slender")
        rows += [f"l0{a}", f"lam{a}", f"lim{a}",
                 ((f"Verdict {ax[0]}", f"Keputusan {ax[1]}"), word, S.verdict_step[a])]
    S.summary(rows)


# =================================================================================== Worked Example 7.1 (x1)
def we71() -> Sheet:
    S = Sheet("x1")
    S.info("Braced or unbraced", "Braced atau unbraced", "Braced: walls or cores resist the sway", "Braced: wall atau core menahan sway")
    S.given("b", "b", 250, "mm", en="Section width, along the z-axis", ms="Lebar section, sepanjang paksi z")
    S.given("h", "h", 300, "mm", en="Section depth, along the y-axis: the side in the plane of bending about z",
            ms="Kedalaman section, sepanjang paksi y: sisi dalam satah bending pada paksi z")
    S.given("H", "H", 6000, "mm", en="Storey height, floor to floor (6.0 m)", ms="Ketinggian tingkat, lantai ke lantai (6.0 m)")
    S.info("Beams in the plane of bending about z, at each floor", "Beam dalam satah bending pada paksi z, di setiap lantai",
           "One main beam, on one side", "Satu main beam, dari satu sisi")
    S.given("bbz", r"b_{b,z}", 250, "mm", en="Width of the main beam", ms="Lebar main beam")
    S.given("hbz", r"h_{b,z}", 600, "mm", en="Depth of the main beam", ms="Kedalaman main beam")
    S.given("Lbz", r"L_{b,z}", 6000, "mm", en="Span of the main beam (6.0 m)", ms="Span main beam (6.0 m)")
    S.info("Beams in the plane of bending about y, at each floor", "Beam dalam satah bending pada paksi y, di setiap lantai",
           "Two secondary beams, one on each side", "Dua secondary beam, satu pada setiap sisi")
    S.given("bby", r"b_{b,y}", 250, "mm", en="Width of each secondary beam", ms="Lebar setiap secondary beam")
    S.given("hby", r"h_{b,y}", 600, "mm", en="Depth of each secondary beam", ms="Kedalaman setiap secondary beam")
    S.given("Lby", r"L_{b,y}", 4500, "mm", en="Span of each secondary beam (4.5 m)", ms="Span setiap secondary beam (4.5 m)")
    S.info("Bottom end of the column", "Hujung bawah column", "Framed in the same way as the top, so k<sub>1</sub> = k<sub>2</sub>",
           "Susunan beam yang sama seperti di atas, jadi k<sub>1</sub> = k<sub>2</sub>")
    S.given("NEd", r"N_{Ed}", 1200, "kN", en="Design axial force", ms="Design axial force")
    S.given("Mztop", r"M_{z,top}", 60, "kNm", en="First-order moment about z at the top", ms="First-order moment pada paksi z di atas")
    S.given("Mzbot", r"M_{z,bot}", 35, "kNm", en="First-order moment about z at the bottom", ms="First-order moment pada paksi z di bawah")
    S.info("The moments about z bend the column in", "Moment pada paksi z melenturkan column dalam",
           "Double curvature: tension on opposite faces", "Double curvature: tension pada muka bertentangan")
    S.given("Mytop", r"M_{y,top}", 1, "kNm", en="First-order moment about y at the top", ms="First-order moment pada paksi y di atas")
    S.given("Mybot", r"M_{y,bot}", 0, "kNm", en="First-order moment about y at the bottom", ms="First-order moment pada paksi y di bawah")
    _lim_AB(S)

    # ---- 1
    S.part("Clear heights and section", "Clear height dan section")
    S.calc("lz", "l_z", "H - hbz", Fix(0), "mm", ref="EC2 5.8.3.2(3)", **_t("Clear height", "Clear height", Z),
           lines=[r"H - h_{b,z}", r"@H@ - @hbz@"],
           why=("The clear height is taken in each plane: the storey height less the depth of the beam that frames in in that plane.",
                "Clear height diambil dalam setiap satah: ketinggian tingkat tolak kedalaman beam yang masuk dalam satah itu."))
    S.calc("ly", "l_y", "H - hby", Fix(0), "mm", ref="EC2 5.8.3.2(3)", **_t("Clear height", "Clear height", Y),
           lines=[r"H - h_{b,y}", r"@H@ - @hby@"])
    S.calc("Ac", "A_c", "b*h", Fix(0), "mm2", ref="Statics", **_t("Area of the concrete section", "Luas section konkrit"),
           lines=[r"b\,h", r"@b@ \times @h@"])

    # ---- 2
    S.part("Second moments of area and stiffnesses", "Second moment of area dan stiffness")
    S.calc("Iz", "I_z", "b*h**3/12", Eng(9, 4), "mm4", ref="Statics", **_t("Second moment of area of the column", "Second moment of area column", Z),
           lines=[r"\frac{b\,h^3}{12}", r"\frac{@b@ \times @h@^3}{12}"],
           why=("Bending about z: h = 300 mm is the side in the plane of bending, so it is the one cubed.",
                "Bending pada paksi z: h = 300 mm ialah sisi dalam satah bending, jadi sisi itulah yang dinaikkan kepada kuasa tiga."))
    S.calc("Kcz", "K_{c,z}", "Iz/lz", Eng(5, 3), "mm3", ref="K = I/l", **_t("Stiffness of the column", "Stiffness column", Z),
           lines=[r"\frac{I_z}{l_z}", r"\frac{@Iz@}{@lz@}"])
    S.calc("Iy", "I_y", "h*b**3/12", Eng(9, 4), "mm4", ref="Statics", **_t("Second moment of area of the column", "Second moment of area column", Y),
           lines=[r"\frac{h\,b^3}{12}", r"\frac{@h@ \times @b@^3}{12}"])
    S.calc("Kcy", "K_{c,y}", "Iy/ly", Eng(5, 4), "mm3", ref="K = I/l", **_t("Stiffness of the column", "Stiffness column", Y),
           lines=[r"\frac{I_y}{l_y}", r"\frac{@Iy@}{@ly@}"], show={"Iy": Eng(9, 6)}, why=MORE)
    S.calc("Ibz", "I_{b,z}", "bbz*hbz**3/12", Eng(9, 2), "mm4", ref="Statics", **_t("Second moment of area of the main beam", "Second moment of area main beam"),
           lines=[r"\frac{b_{b,z}\,h_{b,z}^{\,3}}{12}", r"\frac{@bbz@ \times @hbz@^3}{12}"])
    S.calc("Kbz", "K_{b,z}", "Ibz/Lbz", Eng(5, 2), "mm3", ref="K = I/l", **_t("Stiffness of the main beam", "Stiffness main beam"),
           lines=[r"\frac{I_{b,z}}{L_{b,z}}", r"\frac{@Ibz@}{@Lbz@}"])
    S.calc("Iby", "I_{b,y}", "bby*hby**3/12", Eng(9, 2), "mm4", ref="Statics", **_t("Second moment of area of a secondary beam", "Second moment of area satu secondary beam"),
           lines=[r"\frac{b_{b,y}\,h_{b,y}^{\,3}}{12}", r"\frac{@bby@ \times @hby@^3}{12}"])
    S.calc("Kby", "K_{b,y}", "Iby/Lby", Eng(5, 1), "mm3", ref="K = I/l", **_t("Stiffness of each secondary beam", "Stiffness setiap secondary beam"),
           lines=[r"\frac{I_{b,y}}{L_{b,y}}", r"\frac{@Iby@}{@Lby@}"])

    # ---- 3
    S.part("Relative flexibilities", "Relative flexibility")
    S.calc("kz", "k_z", "Kcz/(2*Kbz)", Fix(3), "", ref="Eq. (7.4) · RDF §14", **_t("Relative flexibility at each end", "Relative flexibility di setiap hujung", Z),
           lines=[r"\frac{K_{c,z}}{2\,\textstyle\sum K_{b,z}}", r"\frac{@Kcz@}{2 \times @Kbz@}"],
           why=("One main beam frames in at each end, so the sum holds one stiffness. Each beam counts as 2K: a reduced stiffness that allows for cracking.",
                "Satu main beam masuk di setiap hujung, jadi hanya ada satu stiffness dalam jumlah itu. Setiap beam dikira sebagai 2K: stiffness yang dikurangkan untuk mengambil kira cracking."))
    S.limit("kez", "k_{1,z} = k_{2,z}", "kz", 0.1, ref="EC2 5.8.3.2(3)", **_t("k is not less than 0.1", "k tidak kurang daripada 0.1", Z),
            why=("A fully rigid restraint is rare in practice, so EC2 recommends k ≥ 0.1. Both ends are framed alike: k<sub>1</sub> = k<sub>2</sub>.",
                 "Restraint tegar sepenuhnya jarang berlaku, jadi EC2 mengesyorkan k ≥ 0.1. Kedua-dua hujung mempunyai susunan beam yang sama: k<sub>1</sub> = k<sub>2</sub>."))
    S.calc("ky", "k_y", "Kcy/(2*(Kby+Kby))", Fix(3), "", ref="Eq. (7.4) · RDF §14", **_t("Relative flexibility at each end", "Relative flexibility di setiap hujung", Y),
           lines=[r"\frac{K_{c,y}}{2\,\textstyle\sum K_{b,y}}", r"\frac{@Kcy@}{2 \times (@Kby@ + @Kby@)}"],
           why=("Two secondary beams frame in at each end, one on each side: two stiffnesses in the sum.",
                "Dua secondary beam masuk di setiap hujung, satu pada setiap sisi: dua stiffness dalam jumlah itu."))
    S.limit("key", "k_{1,y} = k_{2,y}", "ky", 0.1, ref="EC2 5.8.3.2(3)", **_t("k is not less than 0.1", "k tidak kurang daripada 0.1", Y))

    # ---- 4
    S.part("Effective lengths", "Effective length")
    for a, ax in (("z", Z), ("y", Y)):
        S.calc(f"l0{a}", rf"l_{{0,{a}}}", f"0.5*l{a}*sqrt((1+ke{a}/(0.45+ke{a}))*(1+ke{a}/(0.45+ke{a})))", Fix(0), "mm",
               ref="EC2 Eq. 5.15 · Eq. (7.2)", **_t("Effective length, braced", "Effective length, braced", ax),
               lines=[rf"0.5\,l_{a}\sqrt{{\left(1+\frac{{k_{{1,{a}}}}}{{0.45+k_{{1,{a}}}}}\right)\left(1+\frac{{k_{{2,{a}}}}}{{0.45+k_{{2,{a}}}}}\right)}}",
                      rf"0.5 \times @l{a}@ \times \sqrt{{\left(1+\frac{{@ke{a}@}}{{0.45+@ke{a}@}}\right)\left(1+\frac{{@ke{a}@}}{{0.45+@ke{a}@}}\right)}}",
                      rf"0.5 \times @l{a}@ \times @=sqrt((1+ke{a}/(0.45+ke{a}))*(1+ke{a}/(0.45+ke{a})))|f3@"],
               why=(("With k at its floor of 0.1 at both ends, l<sub>0</sub> = 0.59l: the shortest effective length that EC2 allows for a braced column.",
                     "Dengan k pada nilai minimum 0.1 di kedua-dua hujung, l<sub>0</sub> = 0.59l: effective length paling pendek yang EC2 benarkan bagi column braced.") if a == "z" else None))

    # ---- 5
    S.part("Slenderness ratios", "Slenderness ratio")
    _slenderness(S, "z", "h", Z)
    _slenderness(S, "y", "b", Y)

    # ---- 6
    S.part("Relative axial force", "Relative axial force")
    _n(S)

    # ---- 7
    S.part("Moment ratio and C", "Moment ratio dan C")
    S.calc("ei", "e_i", "l0z/400", Fix(2), "mm", ref="EC2 5.2(9)", **_t("Imperfection eccentricity", "Imperfection eccentricity"),
           lines=[r"\frac{l_0}{400}", r"\frac{@l0z@}{400}"],
           why=("No column is perfectly straight. l<sub>0</sub> is 3191 mm about both axes, so one value serves both.",
                "Tiada column yang lurus sempurna. l<sub>0</sub> ialah 3191 mm pada kedua-dua paksi, jadi satu nilai digunakan untuk kedua-duanya."))
    S.calc("Mimp", r"N_{Ed}\,e_i", "NEd*ei/1e3", Fix(1), "kNm", ref="EC2 5.2(9)", **_t("Imperfection moment", "Imperfection moment"),
           lines=[r"\frac{N_{Ed} \times e_i}{10^3}", r"\frac{@NEd@ \times @ei@}{10^{3}}"], html_sym="N<sub>Ed</sub>e<sub>i</sub>",
           why=("kN × mm ÷ 10³ = kN m. This is N<sub>Ed</sub>l<sub>0</sub>/400, the moment that the end moments are compared with.",
                "kN × mm ÷ 10³ = kN m. Inilah N<sub>Ed</sub>l<sub>0</sub>/400, moment yang dibandingkan dengan end moment."))
    gov_box = ("<b>The end moments govern.</b> |M<sub>02</sub>| is larger than the imperfection moment, so r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, with its sign.",
               "<b>End moment menentukan.</b> |M<sub>02</sub>| lebih besar daripada imperfection moment, jadi r<sub>m</sub> = M<sub>01</sub>/M<sub>02</sub>, dengan tandanya.")
    imp_box = ("<b>The imperfection governs.</b> |M<sub>02</sub>| does not exceed the imperfection moment, so the first-order moment comes mainly from imperfections: r<sub>m</sub> = 1.",
               "<b>Imperfection menentukan.</b> |M<sub>02</sub>| tidak melebihi imperfection moment, jadi first-order moment datang terutamanya daripada imperfection: r<sub>m</sub> = 1.")
    S.compare("govz", (r"|M_{02,z}| = \max(@Mztop@,\ @Mzbot@) = @=max(Mztop,Mzbot)|f0@\ \text{kN m}", "max(Mztop,Mzbot)"),
              (r"N_{Ed}\,e_i = @Mimp@\ \text{kN m}", "Mimp"), ref="EC2 5.8.3.1(1)",
              **_t("Larger end moment against the imperfection moment", "End moment yang lebih besar berbanding imperfection moment", Z),
              above={"box": gov_box, "out": ("End moments govern", "End moment menentukan")},
              below={"box": imp_box, "sets": [("rmz", "r_{m,z}", 1, Fix(0), "")], "out_var": "rmz"})
    assert S.flags["govz"] and S.val("Mztop") > S.val("Mzbot")
    S.calc("rmz", "r_{m,z}", "-Mzbot/Mztop", Fix(3), "", ref="EC2 5.8.3.1(1) · Eq. (7.9)", **_t("Moment ratio", "Moment ratio", Z),
           lines=[r"\frac{M_{01,z}}{M_{02,z}}", r"\frac{-@Mzbot@}{@Mztop@}"],
           why=("M<sub>02</sub> is the larger end moment, 60 kN m, and M<sub>01</sub> the smaller, 35 kN m. They give tension on opposite faces (double curvature), so M<sub>01</sub> takes the opposite sign and r<sub>m</sub> is negative.",
                "M<sub>02</sub> ialah end moment yang lebih besar, 60 kN m, dan M<sub>01</sub> yang lebih kecil, 35 kN m. Kedua-duanya memberi tension pada muka bertentangan (double curvature), jadi M<sub>01</sub> mengambil tanda berlawanan dan r<sub>m</sub> negatif."))
    S.calc("Cz", "C_z", "1.7 - rmz", Fix(3), "", ref="EC2 5.8.3.1(1) · Eq. (7.8)", **_t("Factor C", "Faktor C", Z),
           lines=[r"1.7 - r_{m,z}", r"1.7 - (@rmz@)"])
    S.compare("govy", (r"|M_{02,y}| = \max(@Mytop@,\ @Mybot@) = @=max(Mytop,Mybot)|f0@\ \text{kN m}", "max(Mytop,Mybot)"),
              (r"N_{Ed}\,e_i = @Mimp@\ \text{kN m}", "Mimp"), ref="EC2 5.8.3.1(1)",
              **_t("Larger end moment against the imperfection moment", "End moment yang lebih besar berbanding imperfection moment", Y),
              above={"box": gov_box, "out": ("End moments govern", "End moment menentukan")},
              below={"box": imp_box, "sets": [("rmy", "r_{m,y}", 1, Fix(0), "")], "out_var": "rmy"})
    assert not S.flags["govy"]
    S.calc("Cy", "C_y", "1.7 - rmy", Fix(1), "", ref="EC2 5.8.3.1(1) · Eq. (7.8)", **_t("Factor C", "Faktor C", Y),
           lines=[r"1.7 - r_{m,y}", r"1.7 - @rmy@"],
           why=("C = 0.7 is the lowest value: the column is treated as bowed to one side by its imperfection.",
                "C = 0.7 ialah nilai paling rendah: column dianggap melengkung ke satu sisi akibat imperfection-nya."))

    # ---- 8
    S.part("Slenderness limits and verdict", "Slenderness limit dan keputusan")
    S.verdict_step = {}
    for a, ax in (("z", Z), ("y", Y)):
        _lam_lim(S, a, f"C{a}", f"C_{a}", ax)
        _verdict(S, a, ax)
        S.verdict_step[a] = S.last_no
    _summary(S)
    return S


def _n(S: Sheet) -> None:
    S.calc("fcd", "f_{cd}", "0.85*fck/1.5", Fix(1), "N/mm2", ref="EC2 3.1.6(1)", **_t("Design strength of the concrete", "Design strength konkrit"),
           lines=[r"\frac{0.85\,f_{ck}}{1.5}", r"\frac{0.85 \times @fck@}{1.5}"],
           why=("α<sub>cc</sub> = 0.85 and γ<sub>c</sub> = 1.5.", "α<sub>cc</sub> = 0.85 dan γ<sub>c</sub> = 1.5."))
    S.calc("n", "n", "NEd*1e3/(Ac*fcd)", Fix(3), "", ref="EC2 5.8.3.1(1) · Eq. (7.9)", **_t("Relative axial force", "Relative axial force"),
           lines=[r"\frac{N_{Ed} \times 10^3}{A_c\,f_{cd}}", r"\frac{@NEd@ \times 10^{3}}{@Ac@ \times @fcd@}"],
           why=("n says how hard the column is pushed: the nearer to 1, the lower the limit.",
                "n menunjukkan betapa kuat column itu ditekan: semakin hampir kepada 1, semakin rendah hadnya."))


def _lam_lim(S: Sheet, a: str, C: str, Ctex: str, ax) -> None:
    S.calc(f"lim{a}", rf"\lambda_{{lim,{a}}}", f"20*A*B*{C}/sqrt(n)", Fix(1), "", ref="EC2 Eq. 5.13N · Eq. (7.7)",
           **_t("Slenderness limit", "Slenderness limit", ax),
           lines=[rf"\frac{{20\,A\,B\,{Ctex}}}{{\sqrt{{n}}}}", rf"\frac{{20 \times @A@ \times @B@ \times @{C}@}}{{\sqrt{{@n@}}}}",
                  rf"\frac{{@=20*A*B*{C}|f2@}}{{@=sqrt(n)|f4@}}"])


# ==================================================================================== Faded Example 7.2 (x2)
def fe72() -> Sheet:
    S = Sheet("x2")
    S.info("Braced or unbraced", "Braced atau unbraced", "No walls or cores: decided in step 1.1", "Tiada wall atau core: diputuskan dalam langkah 1.1")
    S.given("b", "b", 300, "mm", en="Section width, along the z-axis", ms="Lebar section, sepanjang paksi z")
    S.given("h", "h", 400, "mm", en="Section depth, along the y-axis: the side in the plane of bending about z",
            ms="Kedalaman section, sepanjang paksi y: sisi dalam satah bending pada paksi z")
    S.given("H", "H", 3500, "mm", en="Height of the first floor above the top of the footing (3.5 m)",
            ms="Ketinggian lantai pertama di atas permukaan footing (3.5 m)")
    S.info("Beams in the plane of bending about z, at the first floor", "Beam dalam satah bending pada paksi z, di lantai pertama",
           "Two beams, one on each side", "Dua beam, satu pada setiap sisi")
    S.given("bbz", r"b_{b,z}", 250, "mm", en="Width of each of these beams", ms="Lebar setiap beam ini")
    S.given("hbz", r"h_{b,z}", 500, "mm", en="Depth of each of these beams", ms="Kedalaman setiap beam ini")
    S.given("Lbz", r"L_{b,z}", 6000, "mm", en="Span of each of these beams (6.0 m)", ms="Span setiap beam ini (6.0 m)")
    S.info("Beams in the plane of bending about y, at the first floor", "Beam dalam satah bending pada paksi y, di lantai pertama",
           "Two beams, one on each side", "Dua beam, satu pada setiap sisi")
    S.given("bby", r"b_{b,y}", 250, "mm", en="Width of each of these beams", ms="Lebar setiap beam ini")
    S.given("hby", r"h_{b,y}", 450, "mm", en="Depth of each of these beams", ms="Kedalaman setiap beam ini")
    S.given("Lby", r"L_{b,y}", 5000, "mm", en="Span of each of these beams (5.0 m)", ms="Span setiap beam ini (5.0 m)")
    S.info("Bottom end of the column", "Hujung bawah column", "Fixed into a pad footing designed for the moment",
           "Fixed ke dalam pad footing yang di-design untuk moment")
    S.given("NEd", r"N_{Ed}", 1600, "kN", en="Design axial force", ms="Design axial force")
    S.given("M02z", r"M_{02,z}", 85, "kNm", en="Larger first-order end moment about z", ms="First-order end moment yang lebih besar, pada paksi z")
    S.given("M01z", r"M_{01,z}", 70, "kNm", en="Smaller first-order end moment about z", ms="First-order end moment yang lebih kecil, pada paksi z")
    S.given("M02y", r"M_{02,y}", 30, "kNm", en="Larger first-order end moment about y", ms="First-order end moment yang lebih besar, pada paksi y")
    S.given("M01y", r"M_{01,y}", 25, "kNm", en="Smaller first-order end moment about y", ms="First-order end moment yang lebih kecil, pada paksi y")
    S.info("The moments from the sway analysis bend the column in", "Moment daripada analisis sway melenturkan column dalam",
           "Double curvature, about both axes", "Double curvature, pada kedua-dua paksi")
    _lim_AB(S)

    # ---- 1
    S.part("Braced or unbraced, and clear heights", "Braced atau unbraced, dan clear height")
    S.text(ref="EC2 5.8.1", **_t("Braced or unbraced", "Braced atau unbraced"),
           body=("The frame has no walls or cores, so the frame itself resists the wind, by bending of its beams and columns. The top of the column can move sideways relative to its base.",
                 "Frame ini tiada wall atau core, jadi frame itu sendiri menahan angin, melalui bending pada beam dan column-nya. Bahagian atas column boleh bergerak ke sisi relatif kepada base-nya."),
           out=("Unbraced", "Unbraced"))
    S.calc("lz", "l_z", "H - hbz", Fix(0), "mm", ref="EC2 5.8.3.2(3)", **_t("Clear height", "Clear height", Z),
           lines=[r"H - h_{b,z}", r"@H@ - @hbz@"],
           why=("Each plane has its own clear height: here the beams of the two planes differ in depth.",
                "Setiap satah mempunyai clear height-nya sendiri: di sini kedalaman beam bagi dua satah itu berbeza."))
    S.calc("ly", "l_y", "H - hby", Fix(0), "mm", ref="EC2 5.8.3.2(3)", **_t("Clear height", "Clear height", Y),
           lines=[r"H - h_{b,y}", r"@H@ - @hby@"])

    # ---- 2
    S.part("Stiffnesses", "Stiffness")
    S.calc("Iz", "I_z", "b*h**3/12", Eng(9, 3), "mm4", ref="Statics", **_t("Second moment of area of the column", "Second moment of area column", Z),
           lines=[r"\frac{b\,h^3}{12}", r"\frac{@b@ \times @h@^3}{12}"])
    S.calc("Kcz", "K_{c,z}", "Iz/lz", Eng(5, 3), "mm3", ref="K = I/l", **_t("Stiffness of the column", "Stiffness column", Z),
           lines=[r"\frac{I_z}{l_z}", r"\frac{@Iz@}{@lz@}"])
    S.calc("Iy", "I_y", "h*b**3/12", Eng(9, 3), "mm4", ref="Statics", **_t("Second moment of area of the column", "Second moment of area column", Y),
           lines=[r"\frac{h\,b^3}{12}", r"\frac{@h@ \times @b@^3}{12}"])
    S.calc("Kcy", "K_{c,y}", "Iy/ly", Eng(5, 3), "mm3", ref="K = I/l", **_t("Stiffness of the column", "Stiffness column", Y),
           lines=[r"\frac{I_y}{l_y}", r"\frac{@Iy@}{@ly@}"])
    for a, ax in (("z", Z), ("y", Y)):
        S.calc(f"Ib{a}", rf"I_{{b,{a}}}", f"bb{a}*hb{a}**3/12", Eng(9, 3), "mm4", ref="Statics",
               **_t("Second moment of area of a beam", "Second moment of area satu beam", ax),
               lines=[rf"\frac{{b_{{b,{a}}}\,h_{{b,{a}}}^{{\,3}}}}{{12}}", rf"\frac{{@bb{a}@ \times @hb{a}@^3}}{{12}}"])
        S.calc(f"Kb{a}", rf"K_{{b,{a}}}", f"Ib{a}/Lb{a}", Eng(5, 3), "mm3", ref="K = I/l",
               **_t("Stiffness of each beam", "Stiffness setiap beam", ax),
               lines=[rf"\frac{{I_{{b,{a}}}}}{{L_{{b,{a}}}}}", rf"\frac{{@Ib{a}@}}{{@Lb{a}@}}"],
               show=({f"Ib{a}": Eng(9, 4)} if a == "y" else None), why=(MORE if a == "y" else None))
        S.calc(f"SKb{a}", rf"\textstyle\sum K_{{b,{a}}}", f"2*Kb{a}", Eng(5, 3), "mm3", ref="K = I/l",
               **_t("Stiffness of the two beams at the top end", "Stiffness dua beam di hujung atas", ax),
               lines=[rf"2\,K_{{b,{a}}}", rf"2 \times @Kb{a}@"], html_sym=f"ΣK<sub>b,{a}</sub>",
               show=({f"Kb{a}": Eng(5, 4)} if a == "z" else None), why=(MORE if a == "z" else None))

    # ---- 3
    S.part("Relative flexibilities", "Relative flexibility")
    for a, ax in (("z", Z), ("y", Y)):
        S.calc(f"k2{a}", rf"k_{{2,{a}}}", f"Kc{a}/(2*SKb{a})", Fix(4), "", ref="Eq. (7.4) · RDF §14",
               **_t("Relative flexibility at the top end", "Relative flexibility di hujung atas", ax),
               lines=[rf"\frac{{K_{{c,{a}}}}}{{2\,\textstyle\sum K_{{b,{a}}}}}", rf"\frac{{@Kc{a}@}}{{2 \times @SKb{a}@}}"])
        S.limit(f"k2{a}", rf"k_{{2,{a}}}", f"k2{a}", 0.1, ref="EC2 5.8.3.2(3)", **_t("k is not less than 0.1", "k tidak kurang daripada 0.1", ax))
    S.text(ref="EC2 5.8.3.2(3)", **_t("Relative flexibility at the bottom end", "Relative flexibility di hujung bawah"),
           body=("The column is fixed into a footing designed for the moment. A fully rigid end would be k = 0; EC2 recommends not less than 0.1, so the fixed base takes k<sub>1</sub> = 0.1 about both axes.",
                 "Column ini fixed ke dalam footing yang di-design untuk moment. Hujung yang tegar sepenuhnya bermaksud k = 0; EC2 mengesyorkan tidak kurang daripada 0.1, jadi fixed base mengambil k<sub>1</sub> = 0.1 pada kedua-dua paksi."),
           sets=[("k1", "k_1", 0.1, Fix(1), "")], out_var="k1")

    # ---- 4
    S.part("Effective lengths, unbraced", "Effective length, unbraced")
    for a, ax in (("z", Z), ("y", Y)):
        k2 = f"k2{a}"
        root, prod = f"sqrt(1+10*k1*{k2}/(k1+{k2}))", f"(1+k1/(1+k1))*(1+{k2}/(1+{k2}))"
        S.calc(f"l0{a}", rf"l_{{0,{a}}}", f"l{a}*max({root}, {prod})", Fix(0), "mm", ref="EC2 Eq. 5.16 · Eq. (7.3)",
               **_t("Effective length, unbraced", "Effective length, unbraced", ax),
               lines=[rf"l_{a} \cdot \max\left\{{\begin{{array}}{{l}}\sqrt{{1+10\,\dfrac{{k_1\,k_{{2,{a}}}}}{{k_1+k_{{2,{a}}}}}}}\\[9pt] \left(1+\dfrac{{k_1}}{{1+k_1}}\right)\left(1+\dfrac{{k_{{2,{a}}}}}{{1+k_{{2,{a}}}}}\right)\end{{array}}\right\}}",
                      rf"@l{a}@ \times \max\left\{{\begin{{array}}{{l}}\sqrt{{1+10 \times \dfrac{{@k1@ \times @{k2}@}}{{@k1@+@{k2}@}}}}\\[9pt] \left(1+\dfrac{{@k1@}}{{1+@k1@}}\right)\left(1+\dfrac{{@{k2}@}}{{1+@{k2}@}}\right)\end{{array}}\right\}}",
                      rf"@l{a}@ \times \max\left\{{\begin{{array}}{{l}}\sqrt{{@=1+10*k1*{k2}/(k1+{k2})|f4@}}\\[3pt] @=1+k1/(1+k1)|f4@ \times @=1+{k2}/(1+{k2})|f4@\end{{array}}\right\}}",
                      rf"@l{a}@ \times \max\left\{{\begin{{array}}{{l}}@={root}|f4@\\[3pt] @={prod}|f4@\end{{array}}\right\}}",
                      rf"@l{a}@ \times @=max({root}, {prod})|f4@"],
               why=(("Take the larger of the two terms. About z the product term governs.",
                     "Ambil yang lebih besar antara dua sebutan itu. Pada paksi z sebutan hasil darab yang menentukan.") if a == "z" else
                    ("About y the square-root term governs: work out both terms every time.",
                     "Pada paksi y sebutan punca kuasa dua yang menentukan: kira kedua-dua sebutan setiap kali.")))

    # ---- 5
    S.part("Slenderness ratios", "Slenderness ratio")
    _slenderness(S, "z", "h", Z)
    _slenderness(S, "y", "b", Y)

    # ---- 6
    S.part("Slenderness limit and verdict", "Slenderness limit dan keputusan")
    S.calc("Ac", "A_c", "b*h", Fix(0), "mm2", ref="Statics", **_t("Area of the concrete section", "Luas section konkrit"),
           lines=[r"b\,h", r"@b@ \times @h@"])
    _n(S)
    S.text(ref="EC2 5.8.3.1(1)", **_t("Moment ratio of an unbraced column", "Moment ratio bagi column unbraced"),
           body=("The column is unbraced, so EC2 takes r<sub>m</sub> = 1 whatever the end moments: the double curvature of the sway analysis does not raise the limit.",
                 "Column ini unbraced, jadi EC2 mengambil r<sub>m</sub> = 1 walau apa pun end moment-nya: double curvature daripada analisis sway tidak menaikkan had."),
           sets=[("rm", "r_m", 1, Fix(0), "")], out_var="rm")
    S.calc("C", "C", "1.7 - rm", Fix(1), "", ref="EC2 5.8.3.1(1) · Eq. (7.8)", **_t("Factor C, about both axes", "Faktor C, pada kedua-dua paksi"),
           lines=[r"1.7 - r_m", r"1.7 - @rm@"])
    S.calc("lim", r"\lambda_{lim}", "20*A*B*C/sqrt(n)", Fix(1), "", ref="EC2 Eq. 5.13N · Eq. (7.7)",
           **_t("Slenderness limit, about both axes", "Slenderness limit, pada kedua-dua paksi"),
           lines=[r"\frac{20\,A\,B\,C}{\sqrt{n}}", r"\frac{20 \times @A@ \times @B@ \times @C@}{\sqrt{@n@}}", r"\frac{@=20*A*B*C|f2@}{@=sqrt(n)|f4@}"],
           why=("One limit serves both axes: A, B, C and n are the same about z and about y.",
                "Satu had digunakan untuk kedua-dua paksi: A, B, C dan n sama pada paksi z dan paksi y."))
    S.v["limz"] = S.v["limy"] = S.v["lim"]
    S.verdict_step = {}
    for a, ax in (("z", Z), ("y", Y)):
        S.compare(f"slender{a}", (rf"\lambda_{a} = @lam{a}@", f"lam{a}"), (r"\lambda_{lim} = @lim@", "lim"),
                  ref="EC2 5.8.3.1(1)", **_t("Slenderness classification", "Klasifikasi slenderness", ax),
                  above={"box": (f"<b>λ &gt; λ<sub>lim</sub>: slender {ax[0]}.</b> The second-order moment M<sub>2</sub> must be added to the design moment (Unit 9).",
                                 f"<b>λ &gt; λ<sub>lim</sub>: slender {ax[1]}.</b> Second-order moment M<sub>2</sub> mesti ditambah kepada design moment (Unit 9)."),
                         "out": ("Slender", "Slender")},
                  below={"box": (f"<b>λ ≤ λ<sub>lim</sub>: non-slender {ax[0]}.</b> Design for the first-order moments with the minimum eccentricity (Unit 8).",
                                 f"<b>λ ≤ λ<sub>lim</sub>: non-slender {ax[1]}.</b> Design untuk first-order moment dengan minimum eccentricity (Unit 8)."),
                         "out": ("Non-slender", "Non-slender"), "kind": "ok"})
        S.verdict_step[a] = S.last_no
    rows = []
    for a, ax in (("z", Z), ("y", Y)):
        word = ("Slender", "Slender") if S.flags[f"slender{a}"] else ("Non-slender", "Non-slender")
        rows += [f"l0{a}", f"lam{a}"] + (["lim"] if a == "z" else []) + [((f"Verdict {ax[0]}", f"Keputusan {ax[1]}"), word, S.verdict_step[a])]
    S.summary(rows)
    return S


def sheets() -> list[Sheet]:
    return [we71(), fe72()]
