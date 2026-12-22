"""Content of Eigenproblems, Part 1 (Week 6): buckling. "Ungoverned by the loads", the beam ODE with a constant axial load,
Galerkin with the stress (geometric) stiffness matrix [kG], the eigenproblem ([K] - P[KG]){D} = 0, critical loads and buckling
modes, Worked Example 5.2, Euler and the effective length, convergence. Text: Mohd Yassin et al., Finite Element Formulations
for Statics and Dynamics of Plane Structures (with Matlab), MSNM 2018, Sections 5.1-5.2 and 5.5.

P is positive in compression and the eigenproblem is written with a MINUS sign (the text prints a plus sign, a slip that the
notes point out where students meet it). Beam signs as Week 3: w and q up +, M sagging + = EI d^2w/dx^2, V = dM/dx.
Every number is printed by code/fe_buckling.py (src/mj/eqs_buck.py checks the typed ones against it)."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, QC, SB, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME, MORE, MINI
from content_p1 import MCQ
from content_p11 import TEXT1D
from pyrun import course_example

PART = {
    "n": 16, "slug": "1d-06-buckling", "deck": "deck_b6", "eqs": ["eqs_buck"], "figs": ["figs_buck"],
    "topic": ("Eigenproblems", "Eigenproblems"), "part": "Part 1 of 2 · Buckling",
    "title": "Eigenproblems — Part 1",
    "sub": ("Buckling as an eigenproblem: a structure that deforms with no load, the beam equation with a constant axial load, Galerkin with the stress (geometric) stiffness matrix [k<sub>G</sub>], "
            "the critical loads and buckling modes of ([K] − P[K<sub>G</sub>]){D} = 0, the text’s worked example, and Euler’s effective length.",
            "Buckling sebagai eigenproblem: struktur yang berubah bentuk tanpa load, persamaan beam dengan axial load malar, Galerkin dengan stress (geometric) stiffness matrix [k<sub>G</sub>], "
            "critical load dan buckling mode bagi ([K] − P[K<sub>G</sub>]){D} = 0, contoh yang diselesaikan dalam teks, dan effective length Euler."),
    "pdf": "pdf/buckling-slides.pdf",
    "lab": {"id": "buckling", "file": "../labs/buckling.html", "name": "Buckling Explorer", "inclass": "we52"},
    "after_extra": [("Assignment 3 (released this week; submit in eLearning)", "Assignment 3 (dikeluarkan minggu ini; hantar melalui eLearning)")],
    "more_labs": [
        {"id": "buck-pdelta", "level": 1, "name": "P–Δ Explorer", "min": 10, "secs": "§1–§2",
         "blurb": ("A rigid bar on a rotational spring: the load P acts on the sway it causes. Add the increments one by one, see the series 1/(1 − P/P<sub>cr</sub>), then set H = 0 and push the bar yourself.",
                   "Satu bar rigid di atas rotational spring: load P bertindak pada sway yang dihasilkannya. Tambah increment satu demi satu, lihat series 1/(1 − P/P<sub>cr</sub>), kemudian set H = 0 dan tolak sendiri bar itu.")},
        {"id": "buck-kg", "level": 2, "name": "Stress Stiffness Explorer", "min": 15, "secs": "§3–§4",
         "blurb": ("Where [k<sub>G</sub>] comes from: the shortening ½∫(dw/dx)² dx that P works through, each entry as ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx, and the Rayleigh quotient of a trial shape.",
                   "Dari mana [k<sub>G</sub>] datang: shortening ½∫(dw/dx)² dx yang dilalui kerja P, setiap entri sebagai ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx, dan Rayleigh quotient bagi satu trial shape.")},
        {"id": "buck-imperf", "level": 3, "name": "Imperfection Explorer", "min": 15, "secs": "§6",
         "blurb": ("Beyond the eigenvalue: a column with an initial bow and the Southwell plot, first yield against Euler and the squash load, and a stepped column that has no formula.",
                   "Selepas eigenvalue: tiang dengan bengkok awal dan Southwell plot, first yield berbanding Euler dan squash load, dan tiang berperingkat yang tiada formula.")},
    ],
    "minutes": {"n1": 13, "n2": 14, "n3": 17, "n4": 11, "n5": 15, "n6": 13},
    "target_min": 35,
    "code": "buckling",
    "textref": "§5.1–§5.2 and §5.5",
    "text": TEXT1D,
    "covers": ("Until now every structure has been loaded, and the load has decided how far it moves. This week the load vector is zero and the structure deforms all the same: a column under a large enough compression can bend sideways "
               "with no lateral load at all. Such problems are eigenproblems. The beam of Week 3 gains a constant axial load P; Galerkin turns its ODE into ([k] − P[k<sub>G</sub>]){d} = 0, where [k<sub>G</sub>] is the stress (geometric) stiffness matrix; "
               "the critical loads are the values of P that make the determinant zero, and the buckling modes are the matching vectors. The text’s Worked Example 5.2 is solved and checked against Euler for four end conditions. "
               "Assignment 3 is released this week. Next week, vibration is the other eigenproblem.",
               "Sehingga kini setiap struktur dikenakan load, dan load itulah yang menentukan sejauh mana ia bergerak. Minggu ini load vector ialah sifar namun struktur tetap berubah bentuk: tiang di bawah compression yang cukup besar boleh melentur ke tepi "
               "tanpa sebarang lateral load. Masalah seperti ini ialah eigenproblem. Beam dalam Minggu 3 kini membawa axial load malar P; Galerkin menukar ODE-nya kepada ([k] − P[k<sub>G</sub>]){d} = 0, dengan [k<sub>G</sub>] ialah stress (geometric) stiffness matrix; "
               "critical load ialah nilai P yang menjadikan determinant sifar, dan buckling mode ialah vector yang sepadan. Worked Example 5.2 dalam teks diselesaikan dan disemak dengan Euler bagi empat keadaan hujung. "
               "Assignment 3 dikeluarkan minggu ini. Minggu hadapan, vibration ialah eigenproblem yang satu lagi."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 a column with no lateral load · A2 the ODE from a deflected slice", "A1 tiang tanpa lateral load · A2 ODE daripada hirisan yang terpesong"),
                ("A3 k<sub>G13</sub> by integration · A4 one element by hand (2 × 2)", "A3 k<sub>G13</sub> melalui integration · A4 satu element secara tangan (2 × 2)"),
                ("A5 effective lengths (exit ticket)", "A5 effective length (exit ticket)")],
    "recall_title": ("Recall from the beam (Week 3) and Mechanics of Materials", "Ingat semula beam (Minggu 3) dan Mekanik Bahan"),
}

OUTCOMES = [
    ("Explain what “ungoverned by the loads” means, write the eigenproblem statement ([A] − λ[B]){d} = 0, and say why its non-trivial solution needs a zero determinant.",
     "Menerangkan maksud “ungoverned by the loads”, menulis pernyataan eigenproblem ([A] − λ[B]){d} = 0, dan menyatakan mengapa penyelesaian non-trivial-nya memerlukan determinant sifar."),
    ("Derive the beam ODE with a constant axial load, EI d⁴w/dx⁴ + P d²w/dx² = q, from the equilibrium of a deflected slice, and solve its homogeneous form for a pinned column (Euler).",
     "Menerbitkan beam ODE dengan axial load malar, EI d⁴w/dx⁴ + P d²w/dx² = q, daripada equilibrium hirisan yang terpesong, dan menyelesaikan bentuk homogennya bagi tiang pinned (Euler)."),
    ("Apply Galerkin to obtain ([k] − P[k<sub>G</sub>]){d} = 0, evaluate entries of the stress (geometric) stiffness matrix [k<sub>G</sub>], and explain the sign of the P term.",
     "Mengaplikasikan Galerkin untuk mendapat ([k] − P[k<sub>G</sub>]){d} = 0, menilai entri stress (geometric) stiffness matrix [k<sub>G</sub>], dan menerangkan tanda bagi term P."),
    ("Assemble [K] and [K<sub>G</sub>], impose the supports, find the critical loads and buckling modes, and compare them with Euler’s P<sub>cr</sub> = π²EI/(KL)² and the effective length.",
     "Meng-assemble [K] dan [K<sub>G</sub>], mengenakan support, mencari critical load dan buckling mode, dan membandingkannya dengan P<sub>cr</sub> = π²EI/(KL)² Euler serta effective length."),
]

CANDO = [
    ("Explain, with a sketch of a column, why buckling is an eigenproblem and why a non-trivial {d} needs |[K] − P[K<sub>G</sub>]| = 0.", "Menerangkan, dengan lakaran tiang, mengapa buckling ialah eigenproblem dan mengapa {d} non-trivial memerlukan |[K] − P[K<sub>G</sub>]| = 0."),
    ("Derive (5.70) from a deflected slice and show that a pinned column has P<sub>n</sub> = n²π²EI/L².", "Menerbitkan (5.70) daripada hirisan yang terpesong dan menunjukkan bahawa tiang pinned mempunyai P<sub>n</sub> = n²π²EI/L²."),
    ("Derive (5.75) by Galerkin with the right sign, and evaluate one entry of [k<sub>G</sub>] by integration.", "Menerbitkan (5.75) melalui Galerkin dengan tanda yang betul, dan menilai satu entri [k<sub>G</sub>] melalui integration."),
    ("Solve a 2 × 2 buckling eigenproblem by hand (loads and modes) and compare with Euler and the effective length factor K.", "Menyelesaikan eigenproblem buckling 2 × 2 secara tangan (load dan mode) dan membandingkannya dengan Euler serta effective length factor K."),
]


def notes(A):
    """A = Assets for eqs_buck / figs_buck. Returns [(id, title_en, title_ms, html)]."""
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("In every problem so far the structure carried loads in the directions of its degrees of freedom: point loads along the translations, couples along the rotations, distributed loads turned into consistent nodal loads. "
          "The load vector {R} decided the displacements {D}: double the load, and the displacements double. This week we meet deformation that is <b>ungoverned by the loads</b>.",
          "Dalam setiap masalah setakat ini struktur membawa load dalam arah degree of freedom-nya: point load dalam arah translation, couple dalam arah rotation, distributed load yang ditukar kepada consistent nodal load. "
          "Load vector {R} menentukan displacement {D}: gandakan load, dan displacement turut berganda. Minggu ini kita bertemu deformation yang <b>ungoverned by the loads</b>.")
        + A.fig("fig_ungoverned", "Governed and ungoverned: (a) a loaded beam has one deflected shape; (b) a column at its critical load can stay straight or bend by any amount.", "Ditentukan dan tidak ditentukan oleh load: (a) beam yang dikenakan load mempunyai satu bentuk terpesong; (b) tiang pada critical load-nya boleh kekal lurus atau melentur sebanyak mana pun.", 620)
        + SB(P("A straight column under a compressive P carries no lateral load, so the obvious answer is w = 0: it shortens a little and stays straight. "
               "Yet at certain values of P a bent shape is also in equilibrium, and its size is not fixed by anything. The load vector is zero; the structure deforms because of what it is, not because of what pushes it sideways:",
               "Tiang lurus di bawah P compression tidak membawa lateral load, jadi jawapan yang jelas ialah w = 0: ia memendek sedikit dan kekal lurus. "
               "Namun pada nilai P tertentu, bentuk yang melentur juga berada dalam equilibrium, dan saiznya tidak ditetapkan oleh apa-apa. Load vector ialah sifar; struktur berubah bentuk kerana sifatnya sendiri, bukan kerana sesuatu menolaknya ke tepi:"))
        + A.eq("k_static")
        + DEF("Eigenproblem", "Eigenproblem",
              "“Eigen” is German for “own”, “inherent” or “characteristic”. The buckling loads and the natural frequencies are properties of the structure, set by E, A, I, the lengths and the supports, not by any applied load. "
              "Mathematically we solve only the homogeneous part of the differential equation: {r} = {0}. Every such problem can be written in one standard form, with square matrices [A] and [B] of known coefficients and an unknown constant λ:",
              "“Eigen” dalam bahasa Jerman bermaksud “sendiri”, “sedia ada” atau “ciri”. Buckling load dan natural frequency ialah sifat struktur itu, yang ditentukan oleh E, A, I, panjang dan support, bukan oleh sebarang load yang dikenakan. "
              "Secara matematik kita hanya menyelesaikan bahagian homogen differential equation: {r} = {0}. Setiap masalah sebegini boleh ditulis dalam satu bentuk piawai, dengan matrix segi empat sama [A] dan [B] yang pekalinya diketahui dan pemalar λ yang tidak diketahui:")
        + A.eq("k_eig", "(5.1)")
        + SB(P("Free vibration (next week) and buckling (this week) are the two eigenproblems of this course; Table 5.1 of the text groups them:", "Free vibration (minggu hadapan) dan buckling (minggu ini) ialah dua eigenproblem dalam kursus ini; Jadual 5.1 dalam teks mengumpulkannya:"))
        + A.eq("k_table", "Table 5.1")
        + NOTE("A sign to watch in the text", "Tanda yang perlu diawasi dalam teks",
               "The text writes the general statement (5.1) and the buckling column of Table 5.1 as ([A] + λ[B]){d} = 0 and ([K] + P[K<sub>G</sub>]){d} = 0. With P taken positive in compression, the derivation in §3 gives a minus sign, "
               "as the vibration column of the same table already has. The text’s numbers are right, because its MATLAB command eig([K],[K<sub>G</sub>]) solves [K]{d} = P[K<sub>G</sub>]{d}, the minus form. These notes use the minus sign throughout.",
               "Teks menulis pernyataan umum (5.1) dan lajur buckling dalam Jadual 5.1 sebagai ([A] + λ[B]){d} = 0 dan ([K] + P[K<sub>G</sub>]){d} = 0. Dengan P diambil positif dalam compression, penerbitan dalam §3 memberi tanda negatif, "
               "seperti yang sudah ada pada lajur vibration dalam jadual yang sama. Nombor dalam teks betul, kerana arahan MATLAB eig([K],[K<sub>G</sub>]) menyelesaikan [K]{d} = P[K<sub>G</sub>]{d}, iaitu bentuk negatif. Nota ini menggunakan tanda negatif sepanjangnya.")
        + H3("Trivial and non-trivial solutions", "Penyelesaian trivial dan non-trivial")
        + SB(P("A homogeneous system always has the solution {d} = {0}: no deformation, of no interest. A second, non-trivial solution exists only if the coefficient matrix is singular, that is, if its determinant is zero:",
               "Sistem homogen sentiasa mempunyai penyelesaian {d} = {0}: tiada deformation, tidak menarik. Penyelesaian kedua yang non-trivial hanya wujud jika matrix pekali itu singular, iaitu jika determinant-nya sifar:"))
        + A.eq("k_trivial", "(5.2)")
        + SB(P("Expanding the determinant of an n × n problem gives a polynomial of degree n in λ, the characteristic polynomial; its n roots are the eigenvalues, here the buckling loads:", "Mengembangkan determinant bagi masalah n × n memberi polynomial berdarjah n dalam λ, iaitu characteristic polynomial; n puncanya ialah eigenvalue, di sini buckling load:"))
        + A.eq("k_poly", "(5.3), (5.4)")
        + SB(P("Putting one root back into (5.1) gives its eigenvector, the buckling mode. But one equation is always missing: n equations and n + 1 unknowns. "
               "The amplitude of a buckling mode is genuinely undetermined, so we fix it ourselves; the text’s option (ii), used in this course, is to set one dof to 1:",
               "Memasukkan satu punca kembali ke dalam (5.1) memberi eigenvector-nya, iaitu buckling mode. Tetapi satu persamaan sentiasa kurang: n persamaan dan n + 1 unknown. "
               "Amplitud buckling mode memang tidak ditentukan, jadi kita menetapkannya sendiri; pilihan (ii) dalam teks, yang digunakan dalam kursus ini, ialah menetapkan satu dof kepada 1:"))
        + A.eq("k_short")
        + KP([("Ungoverned by the loads: {R} = {0}; only the homogeneous ODE is discretised.", "Ungoverned by the loads: {R} = {0}; hanya ODE homogen di-discretise."),
              ("Eigenproblem ([A] − λ[B]){d} = 0; buckling: [A] = [K], [B] = [K<sub>G</sub>], λ = P, {d} = buckling mode.", "Eigenproblem ([A] − λ[B]){d} = 0; buckling: [A] = [K], [B] = [K<sub>G</sub>], λ = P, {d} = buckling mode."),
              ("Non-trivial {d} only when |[A] − λ[B]| = 0: n roots of the characteristic polynomial; the mode amplitude is free, so set one dof to 1.", "{d} non-trivial hanya apabila |[A] − λ[B]| = 0: n punca characteristic polynomial; amplitud mode bebas, jadi tetapkan satu dof kepada 1.")])
        + QC("q1", "A column is at its critical load. You double the amplitude of its buckling mode {d}. What happens to the equilibrium equations ([K] − P[K<sub>G</sub>]){d} = 0?", "Sebatang tiang berada pada critical load-nya. Anda menggandakan amplitud buckling mode {d}. Apa yang berlaku kepada persamaan equilibrium ([K] − P[K<sub>G</sub>]){d} = 0?",
             [("a", "They are still satisfied: any multiple of a mode is a mode", "Persamaan itu masih dipenuhi: sebarang gandaan mode ialah mode"), ("b", "They fail: the load must double too", "Persamaan itu gagal: load juga mesti berganda"), ("c", "They give a new, higher critical load", "Persamaan itu memberi critical load baharu yang lebih tinggi")],
             "a", "The system is homogeneous: if {d} satisfies it, so does 2{d} or any c{d}. That is why the amplitude is undetermined and one dof is set to 1. Only the shape and the load P belong to the structure.",
             "Sistem itu homogen: jika {d} memenuhinya, 2{d} atau sebarang c{d} juga memenuhinya. Sebab itulah amplitud tidak ditentukan dan satu dof ditetapkan kepada 1. Hanya bentuk dan load P yang merupakan sifat struktur.")
        + QC("q1b", "In the buckling eigenproblem ([K] − P[K<sub>G</sub>]){d} = {0}, what is the eigenvalue?", "Dalam eigenproblem buckling ([K] − P[K<sub>G</sub>]){d} = {0}, apakah eigenvalue-nya?",
             [("a", "The load P", "Load P"), ("b", "The vector {d}", "Vektor {d}"), ("c", "The matrix [K<sub>G</sub>]", "Matrix [K<sub>G</sub>]")],
             "a", "P takes the place of λ in ([A] − λ[B]){d} = {0}: the loads at which a non-trivial {d} exists. {d} is the eigenvector, the buckling mode, and [K<sub>G</sub>] is the matrix [B]. In vibration the same roles are played by ω², the mode shape and [M].",
             "P mengambil tempat λ dalam ([A] − λ[B]){d} = {0}: load yang membolehkan {d} non-trivial wujud. {d} ialah eigenvector, iaitu buckling mode, dan [K<sub>G</sub>] ialah matrix [B]. Dalam vibration, peranan yang sama dimainkan oleh ω², mode shape dan [M].")
    )
    S.append(("n1", "“Ungoverned by the loads”: what an eigenproblem is", "“Ungoverned by the loads”: apa itu eigenproblem", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("Buckling needs the beam of Week 3 with one addition: a constant axial compression P. Two things change in the slice. The axial load is the same on both faces, so unlike the bar of Week 1 it is not expanded by a Taylor series; "
          "and the slice is drawn deflected, because a compressive force acting on a bent member produces a moment. Over dx the right face rises by dw, so about the point n on that face the left-hand P has a lever arm dw and a moment P dw.",
          "Buckling memerlukan beam dalam Minggu 3 dengan satu tambahan: axial compression malar P. Dua perkara berubah pada hirisan. Axial load adalah sama pada kedua-dua muka, jadi tidak seperti bar dalam Minggu 1 ia tidak dikembangkan dengan Taylor series; "
          "dan hirisan dilukis dalam keadaan terpesong, kerana compression force yang bertindak pada member yang melentur menghasilkan moment. Sepanjang dx muka kanan naik sebanyak dw, jadi tentang titik n pada muka itu, P di sebelah kiri mempunyai lever arm dw dan moment P dw.")
        + A.fig("fig_slice", "The deflected slice with a constant axial compression P on both faces (text Fig. 5.5), in the signs of Week 3.", "Hirisan terpesong dengan axial compression malar P pada kedua-dua muka (teks Rajah 5.5), dalam tanda Minggu 3.", 560)
        + H3("Equilibrium of the deflected slice", "Equilibrium bagi hirisan yang terpesong")
        + SB(P("The vertical forces are those of Week 3, since P is horizontal. The moment equation gains the term P dw:", "Force menegak sama seperti Minggu 3, kerana P mendatar. Persamaan moment mendapat term tambahan P dw:"))
        + A.eq("k_equil_v", "(5.64), (5.66)") + A.eq("k_equil_m", "(5.65), (5.67)")
        + SB(P("The term q dx²/2 is of second order and is dropped, as in Week 3. Differentiating (5.67) once and using (5.66):", "Term q dx²/2 berperingkat kedua dan diabaikan, seperti dalam Minggu 3. Membezakan (5.67) sekali dan menggunakan (5.66):"))
        + A.eq("k_M2", "(5.68)")
        + SB(P("The moment–curvature relation of Week 3 writes M in terms of w, and the equation becomes the ODE of a beam with a constant axial load:", "Hubungan moment–curvature dalam Minggu 3 menulis M dalam sebutan w, dan persamaan itu menjadi ODE bagi beam dengan axial load malar:"))
        + A.eq("k_curv", "(5.69)") + A.eq("k_ode", "(5.70)")
        + NOTE("Signs in this course and in the text", "Tanda dalam kursus ini dan dalam teks",
               "These notes keep the signs of Week 3 (w and q up, M sagging positive, V = dM/dx) and take P positive in compression. The text draws w and q downward, so three of its equations carry a different sign; the signs cancel and (5.70) is the same.",
               "Nota ini mengekalkan tanda Minggu 3 (w dan q ke atas, M sagging positif, V = dM/dx) dan mengambil P positif dalam compression. Teks melukis w dan q ke bawah, jadi tiga persamaannya membawa tanda yang berbeza; tanda-tanda itu saling membatalkan dan (5.70) adalah sama.")
        + A.eq("k_text_signs")
        + H3("The buckling statement", "Pernyataan buckling")
        + SB(P("(5.70) is still a bending problem: with q ≠ 0 the deflection is governed by q, amplified by P (§4 shows how much). The buckling statement is its homogeneous part, with P now the unknown:", "(5.70) masih masalah bending: dengan q ≠ 0, deflection ditentukan oleh q, dan diperbesar oleh P (§4 menunjukkan sebanyak mana). Pernyataan buckling ialah bahagian homogennya, dengan P kini sebagai unknown:"))
        + A.eq("k_ode0", "(5.71)")
        + SB(P("Being an eigenproblem, (5.71) asks for no force (natural) conditions; the essential conditions of the supports, w and θ held where they are held, are all the finite element formulation needs.", "Sebagai eigenproblem, (5.71) tidak memerlukan force (natural) condition; essential condition daripada support, iaitu w dan θ ditahan di tempat ia ditahan, sudah cukup untuk formulasi finite element."))
        + H3("Euler, from the ODE", "Euler, daripada ODE")
        + SB(P("Before discretising, solve (5.71) exactly for a column pinned at both ends, the yardstick of this week. With k² = P/EI it has constant coefficients:", "Sebelum discretisation, selesaikan (5.71) secara tepat bagi tiang pinned pada kedua-dua hujung, kayu ukur minggu ini. Dengan k² = P/EI, ia mempunyai pekali malar:"))
        + A.eq("k_gen")
        + SB(P("A pinned end holds w and has no moment, so w = 0 and d²w/dx² = 0 there. Four conditions, four constants:", "Hujung pinned menahan w dan tiada moment, jadi w = 0 dan d²w/dx² = 0 di situ. Empat condition, empat pemalar:"))
        + A.eq("k_pp") + A.eq("k_euler_n")
        + OK("The eigenproblem in miniature", "Eigenproblem dalam bentuk kecil",
             "Either a<sub>1</sub> = 0, the trivial straight column, or sin kL = 0, which happens only at the loads P<sub>n</sub>. At those loads the amplitude a<sub>1</sub> is free. "
             "The lowest, P<sub>1</sub> = π²EI/L², is Euler’s critical load; the higher ones need the column to be held at the inflection points of the lower modes. The finite element method will produce the same picture as a matrix.",
             "Sama ada a<sub>1</sub> = 0, iaitu tiang lurus yang trivial, atau sin kL = 0, yang hanya berlaku pada load P<sub>n</sub>. Pada load itu amplitud a<sub>1</sub> bebas. "
             "Yang terendah, P<sub>1</sub> = π²EI/L², ialah critical load Euler; yang lebih tinggi memerlukan tiang ditahan pada inflection point mode yang lebih rendah. Finite element method akan menghasilkan gambaran yang sama dalam bentuk matrix.")
        + MINI("bk-euler")
        + MORE("buck-pdelta")
        + KP([("Moments about n on the deflected slice add P dw: dM/dx + P dw/dx = V, (5.67).", "Moment tentang n pada hirisan terpesong menambah P dw: dM/dx + P dw/dx = V, (5.67)."),
              ("EI d⁴w/dx⁴ + P d²w/dx² = q, (5.70); buckling: EI d⁴w/dx⁴ + P d²w/dx² = 0, (5.71), with P unknown and only essential conditions.", "EI d⁴w/dx⁴ + P d²w/dx² = q, (5.70); buckling: EI d⁴w/dx⁴ + P d²w/dx² = 0, (5.71), dengan P tidak diketahui dan hanya essential condition."),
              ("Pinned column: sin kL = 0 → P<sub>n</sub> = n²π²EI/L², mode sin(nπx/L) of any amplitude.", "Tiang pinned: sin kL = 0 → P<sub>n</sub> = n²π²EI/L², mode sin(nπx/L) dengan sebarang amplitud.")])
        + QC("q2", "In the slice of Fig. 5.5, why is the axial load on the right face P, and not P + dP as for the bar in Week 1?", "Dalam hirisan Rajah 5.5, mengapa axial load pada muka kanan ialah P, dan bukan P + dP seperti bar dalam Minggu 1?",
             [("a", "Because P is a constant axial load: no axial load acts along the member to change it", "Kerana P ialah axial load malar: tiada axial load bertindak di sepanjang member untuk mengubahnya"), ("b", "Because dP is of second order", "Kerana dP berperingkat kedua"), ("c", "Because the slice is in tension", "Kerana hirisan itu dalam tension")],
             "a", "The column carries only end loads along its axis, so the axial force is the same P at every section. In the bar of Week 1 a distributed axial load q changed the force along the member; here q acts across it.",
             "Tiang hanya membawa load hujung di sepanjang paksinya, jadi axial force ialah P yang sama pada setiap keratan. Dalam bar Minggu 1, distributed axial load q mengubah force di sepanjang member; di sini q bertindak melintanginya.")
        + QC("q2b", "A pinned column has P<sub>1</sub> = 16 449 kN. What is its second critical load P<sub>2</sub>?", "Sebatang tiang pinned mempunyai P<sub>1</sub> = 16 449 kN. Berapakah critical load kedua, P<sub>2</sub>?",
             [("a", "32 899 kN", "32 899 kN"), ("b", "65 797 kN", "65 797 kN"), ("c", "148 044 kN", "148 044 kN")],
             "b", "P<sub>n</sub> = n²π²EI/L², so P<sub>2</sub> = 4P<sub>1</sub> = 65 797 kN: the second mode has two half-waves, each a pinned column of half the length. Twice P<sub>1</sub> forgets the square; 148 044 kN is P<sub>3</sub> = 9P<sub>1</sub>.",
             "P<sub>n</sub> = n²π²EI/L², jadi P<sub>2</sub> = 4P<sub>1</sub> = 65 797 kN: mode kedua mempunyai dua separuh gelombang, setiap satu ialah tiang pinned dengan separuh panjang. Dua kali P<sub>1</sub> terlupa kuasa dua; 148 044 kN ialah P<sub>3</sub> = 9P<sub>1</sub>.")
    )
    S.append(("n2", "The beam equation with a constant axial load", "Persamaan beam dengan axial load malar", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("The discretisation follows Week 3 step by step. The guess is the Hermite interpolation of one beam element, with the dofs d<sub>1</sub> = w<sub>1</sub>, d<sub>2</sub> = θ<sub>1</sub>, d<sub>3</sub> = w<sub>2</sub>, d<sub>4</sub> = θ<sub>2</sub>:",
          "Discretisation mengikut Minggu 3 langkah demi langkah. Guess-nya ialah Hermite interpolation bagi satu beam element, dengan dof d<sub>1</sub> = w<sub>1</sub>, d<sub>2</sub> = θ<sub>1</sub>, d<sub>3</sub> = w<sub>2</sub>, d<sub>4</sub> = θ<sub>2</sub>:")
        + A.eq("k_interp", "(5.72)") + A.eq("k_N", "(3.19)")
        + STEP("1 · Residual", "1 · Residual", P("Substituted into (5.71), the guess leaves a residual:", "Apabila digantikan ke dalam (5.71), guess meninggalkan residual:") + A.eq("k_resid", "(5.73)"))
        + STEP("2 · Weight with the shape functions", "2 · Weight dengan shape function", A.eq("k_weight", "(5.74)"))
        + STEP("3 · Integrate by parts: twice, then once", "3 · Integration by parts: dua kali, kemudian sekali",
               P("The fourth-derivative term is integrated by parts twice, exactly as in Week 3:", "Term derivative keempat di-integrate by parts dua kali, tepat seperti Minggu 3:")
               + A.eq("k_ibp4")
               + P("The new term, P times the second derivative, is integrated by parts once. Watch the sign it produces:", "Term baharu, iaitu P didarab derivative kedua, di-integrate by parts sekali. Perhatikan tanda yang dihasilkannya:")
               + A.eq("k_ibpP"))
        + SB(P("Collecting the integrals on the left and the boundary terms on the right:", "Mengumpulkan integral di sebelah kiri dan boundary term di sebelah kanan:"))
        + A.eq("k_weak", "(5.75)")
        + SB(P("The boundary terms hold the end transverse force EI d³w/dx³ + P dw/dx and the end moment EI d²w/dx². In an eigenproblem no force or couple is applied: at a free end they vanish, and at a support they are reactions on held dofs, which are struck out. "
               "As the text puts it, the integrations by parts here serve to lower the continuity required of N<sub>i</sub>, not to bring in force conditions. What remains is the element eigenproblem:",
               "Boundary term mengandungi transverse force hujung EI d³w/dx³ + P dw/dx dan moment hujung EI d²w/dx². Dalam eigenproblem tiada force atau couple dikenakan: pada hujung bebas ia hilang, dan pada support ia ialah reaction pada dof yang ditahan, yang dibuang. "
               "Seperti kata teks, integration by parts di sini bertujuan mengurangkan continuity yang diperlukan oleh N<sub>i</sub>, bukan untuk membawa masuk force condition. Yang tinggal ialah eigenproblem element:"))
        + A.eq("k_eig_el", "(5.76)")
        + NOTE("A misprint in the text: the sign of P", "Salah cetak dalam teks: tanda P",
               "The text’s (5.75), (5.76), (5.83), (5.84), (5.87), (5.88) and Exercise 5.1 have “+P”. Integration by parts gives −P, as shown above, so the statement for a compressive P is ([k] − P[k<sub>G</sub>]){d} = 0. "
               "With the plus sign every buckling load would come out negative, a tension. The printed loads are positive because the MATLAB call eig([K],[K<sub>G</sub>]) in §5.7.2 solves [K]{d} = P[K<sub>G</sub>]{d}, which is the minus form. Exercise 5.1 also prints its ODE as ∂⁴w/∂x⁴ + P ∂²w/∂x² = 0, without the EI that its own next line defines: read EI ∂⁴w/∂x⁴ + P ∂²w/∂x² = 0, (5.71), or the two terms do not even have the same units.",
               "(5.75), (5.76), (5.83), (5.84), (5.87), (5.88) dan Exercise 5.1 dalam teks mempunyai “+P”. Integration by parts memberi −P, seperti yang ditunjukkan di atas, jadi pernyataan bagi P compression ialah ([k] − P[k<sub>G</sub>]){d} = 0. "
               "Dengan tanda positif, setiap buckling load akan menjadi negatif, iaitu tension. Load yang dicetak positif kerana arahan MATLAB eig([K],[K<sub>G</sub>]) dalam §5.7.2 menyelesaikan [K]{d} = P[K<sub>G</sub>]{d}, iaitu bentuk negatif. Exercise 5.1 juga mencetak ODE-nya sebagai ∂⁴w/∂x⁴ + P ∂²w/∂x² = 0, tanpa EI yang ditakrifkan dalam baris berikutnya: baca EI ∂⁴w/∂x⁴ + P ∂²w/∂x² = 0, (5.71), jika tidak kedua-dua term itu tidak mempunyai unit yang sama.")
        + H3("The two element matrices", "Dua matrix element")
        + SB(P("The first integral is the beam stiffness matrix of Week 3; the second, which does not contain EI, is the <b>stress stiffness matrix</b>, also called the geometric stiffness matrix:", "Integral pertama ialah stiffness matrix beam dalam Minggu 3; yang kedua, yang tidak mengandungi EI, ialah <b>stress stiffness matrix</b>, juga dipanggil geometric stiffness matrix:"))
        + A.eq("k_kdef", "(5.77), (3.43)") + A.eq("k_kGdef", "(5.78)")
        + SB(P("Each entry is an integral of a product of two slopes. The text works out k<sub>G13</sub>:", "Setiap entri ialah integral hasil darab dua slope. Teks mengira k<sub>G13</sub>:"))
        + A.eq("k_kG13", "(5.79)–(5.81)")
        + SB(P("The other entries follow in the same way, giving the complete stress stiffness matrix of the beam element:", "Entri lain diperoleh dengan cara yang sama, memberi stress stiffness matrix yang lengkap bagi beam element:"))
        + A.eq("k_kG", "(5.82)")
        + OK("Checks you can make on [k<sub>G</sub>]", "Semakan yang boleh dibuat pada [k<sub>G</sub>]",
             "It is symmetric. A rigid translation gives zero, [k<sub>G</sub>]{1, 0, 1, 0} = {0}: columns 1 and 3 cancel in every row (36 − 36 in rows 1 and 3, 3L − 3L in rows 2 and 4), because a column that moves sideways without bending does not rotate its axial load. "
             "And its units: the entries of [k<sub>G</sub>] are in 1/length (36/(30L)), dimensionless (3L/(30L)) or in length (4L²/(30L)), while the matching entries of [k] carry EI over two more powers of length, so P[k<sub>G</sub>] has the units of [k], entry by entry, as it must to be subtracted from it:",
             "Ia simetri. Translation rigid memberi sifar, [k<sub>G</sub>]{1, 0, 1, 0} = {0}: lajur 1 dan 3 saling membatalkan dalam setiap baris (36 − 36 dalam baris 1 dan 3, 3L − 3L dalam baris 2 dan 4), kerana tiang yang bergerak ke tepi tanpa melentur tidak memutarkan axial load-nya. "
             "Dan unitnya: entri [k<sub>G</sub>] adalah dalam 1/panjang (36/(30L)), tanpa dimensi (3L/(30L)) atau dalam panjang (4L²/(30L)), manakala entri [k] yang sepadan membawa EI dibahagi dengan panjang yang kuasanya dua lebih tinggi, jadi P[k<sub>G</sub>] mempunyai unit yang sama dengan [k], entri demi entri, seperti yang perlu untuk ditolak daripadanya:")
        + A.eq("k_units")
        + SB(P("For the elements of Worked Example 5.2 (L<sub>e</sub> = 2 m, EI = 26 666.7 kN m²) the two matrices are, with three figures as the text prints them:", "Bagi element dalam Worked Example 5.2 (L<sub>e</sub> = 2 m, EI = 26 666.7 kN m²) kedua-dua matrix ialah, dengan tiga angka seperti dicetak dalam teks:"))
        + A.eq("k_we_k", "(5.55)") + A.eq("k_we_kG", "(5.85)")
        + SB(P("Read [k] − P[k<sub>G</sub>] as the stiffness of the element under P: compression subtracts stiffness. As P grows, the bending stiffness of the structure is used up, until at the critical load none is left against the buckling mode.",
               "Baca [k] − P[k<sub>G</sub>] sebagai stiffness element di bawah P: compression mengurangkan stiffness. Apabila P bertambah, bending stiffness struktur semakin habis, sehingga pada critical load tiada lagi yang tinggal untuk menahan buckling mode."))
        + MINI("bk-kg")
        + MORE("buck-kg")
        + KP([("Galerkin on (5.71): IBP twice on EI d⁴w/dx⁴, once on P d²w/dx²; the second gives −P∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx.", "Galerkin pada (5.71): IBP dua kali pada EI d⁴w/dx⁴, sekali pada P d²w/dx²; yang kedua memberi −P∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx."),
              ("([k] − P[k<sub>G</sub>]){d} = 0; [k] as Week 3; [k<sub>G</sub>] = ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx = (1/30L)[36 3L −36 3L; …], (5.82).", "([k] − P[k<sub>G</sub>]){d} = 0; [k] seperti Minggu 3; [k<sub>G</sub>] = ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx = (1/30L)[36 3L −36 3L; …], (5.82)."),
              ("The text’s “+P” is a misprint; eig([K],[K<sub>G</sub>]) solves the minus form, so its positive P are compressive.", "“+P” dalam teks ialah salah cetak; eig([K],[K<sub>G</sub>]) menyelesaikan bentuk negatif, jadi P positifnya ialah compression.")])
        + QC("q3", "Which entry of the stress stiffness matrix (5.82) is right for an element of length L = 3 m?", "Entri stress stiffness matrix (5.82) yang manakah betul bagi element dengan panjang L = 3 m?",
             [("a", "k<sub>G22</sub> = 4L/30 = 0.4 m", "k<sub>G22</sub> = 4L/30 = 0.4 m"), ("b", "k<sub>G22</sub> = 4EI/L", "k<sub>G22</sub> = 4EI/L"), ("c", "k<sub>G24</sub> = +L/30 = 0.1 m", "k<sub>G24</sub> = +L/30 = 0.1 m")],
             "a", "k<sub>G22</sub> = 4L²/(30L) = 4L/30 = 0.4 m. [k<sub>G</sub>] has no EI, and k<sub>G24</sub> = −L²/(30L) = −0.1 m: the negative sign is easily lost (Exercise 5.2 of the text prints it wrongly).",
             "k<sub>G22</sub> = 4L²/(30L) = 4L/30 = 0.4 m. [k<sub>G</sub>] tidak mengandungi EI, dan k<sub>G24</sub> = −L²/(30L) = −0.1 m: tanda negatif itu mudah hilang (Exercise 5.2 dalam teks mencetaknya dengan salah).")
        + QC("q3b", "k<sub>G11</sub> = 36/(30L). With L in metres, what is its unit, so that P[k<sub>G</sub>] can be subtracted from [k]?", "k<sub>G11</sub> = 36/(30L). Dengan L dalam meter, apakah unitnya, supaya P[k<sub>G</sub>] boleh ditolak daripada [k]?",
             [("a", "m<sup>−1</sup>", "m<sup>−1</sup>"), ("b", "kN m<sup>−1</sup>", "kN m<sup>−1</sup>"), ("c", "kN", "kN")],
             "a", "[k<sub>G</sub>] contains only the length: 36/(30L) is in m<sup>−1</sup>. The force comes from P, in kN, so P k<sub>G11</sub> is in kN m<sup>−1</sup>, the unit of k<sub>11</sub> = 12EI/L³.",
             "[k<sub>G</sub>] hanya mengandungi panjang: 36/(30L) adalah dalam m<sup>−1</sup>. Force datang daripada P, dalam kN, jadi P k<sub>G11</sub> adalah dalam kN m<sup>−1</sup>, iaitu unit bagi k<sub>11</sub> = 12EI/L³.")
    )
    S.append(("n3", "Galerkin: the stiffness [k] and the stress stiffness [k<sub>G</sub>]", "Galerkin: stiffness [k] dan stress stiffness [k<sub>G</sub>]", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("The element matrices are assembled exactly as in Weeks 2 and 3, node n carrying D<sub>2n−1</sub> = w<sub>n</sub> and D<sub>2n</sub> = θ<sub>n</sub>, and the supports are imposed by striking the rows and columns of the held dofs. "
          "The assembled eigenproblem, with capital letters, is",
          "Matrix element di-assemble tepat seperti Minggu 2 dan 3, dengan node n membawa D<sub>2n−1</sub> = w<sub>n</sub> dan D<sub>2n</sub> = θ<sub>n</sub>, dan support dikenakan dengan membuang baris dan lajur bagi dof yang ditahan. "
          "Eigenproblem yang di-assemble, dengan huruf besar, ialah")
        + A.eq("k_eigK", "(5.83), (5.84)")
        + SB(P("Its roots, in increasing order, are the buckling loads P<sub>1</sub> &lt; P<sub>2</sub> &lt; …; the lowest is the <b>critical load</b> P<sub>cr</sub>, the one that matters in design. Each P<sub>i</sub> put back into (5.76) gives its buckling mode {D}<sub>i</sub>, with one dof set to 1.",
               "Punca-puncanya, dalam tertib menaik, ialah buckling load P<sub>1</sub> &lt; P<sub>2</sub> &lt; …; yang terendah ialah <b>critical load</b> P<sub>cr</sub>, iaitu yang penting dalam reka bentuk. Setiap P<sub>i</sub> yang dimasukkan semula ke dalam (5.76) memberi buckling mode {D}<sub>i</sub>, dengan satu dof ditetapkan kepada 1."))
        + H3("One element by hand", "Satu element secara tangan")
        + SB(P("Take a pinned–pinned column of length L as a single element. The pins hold w<sub>1</sub> and w<sub>2</sub>; striking rows and columns 1 and 3 of (5.77) and (5.82) leaves the two end rotations:",
               "Ambil tiang pinned–pinned dengan panjang L sebagai satu element. Pin menahan w<sub>1</sub> dan w<sub>2</sub>; membuang baris dan lajur 1 dan 3 daripada (5.77) dan (5.82) meninggalkan dua rotation hujung:"))
        + A.eq("k_one") + A.eq("k_one_det") + A.eq("k_one_P")
        + A.fig("fig_onel", "The two modes of one pinned–pinned element against the exact ones.", "Dua mode bagi satu element pinned–pinned berbanding mode tepat.", 640)
        + SB(P("Two dofs give two loads and two modes. The first mode, end rotations opposite, is a single bow, close to the exact half sine wave; its load is 21.6% too high. The second, rotations equal, is an S shape for the full sine wave, 52.0% too high. "
               "One element is too stiff, as an assumed shape always is: §6 shows the error vanishing quickly as elements are added.",
               "Dua dof memberi dua load dan dua mode. Mode pertama, dengan rotation hujung bertentangan, ialah satu lengkungan, hampir dengan separuh gelombang sine yang tepat; load-nya 21.6% terlalu tinggi. Yang kedua, dengan rotation sama, ialah bentuk S bagi gelombang sine penuh, 52.0% terlalu tinggi. "
               "Satu element terlalu kaku, seperti setiap bentuk andaian: §6 menunjukkan ralat itu hilang dengan cepat apabila element ditambah."))
        + H3("Why a non-trivial solution with no load: a small lateral load shows it", "Mengapa ada penyelesaian non-trivial tanpa load: lateral load kecil menunjukkannya")
        + SB(P("Put back a small lateral load q, so that (5.70) is solved instead of (5.71): ([K] − P[K<sub>G</sub>]){D} = {R}. With P = 0 the column deflects w<sub>0</sub>; as P rises the same q produces more and more deflection, "
               "because the stiffness [K] − P[K<sub>G</sub>] is being used up:",
               "Masukkan semula lateral load q yang kecil, supaya (5.70) diselesaikan dan bukan (5.71): ([K] − P[K<sub>G</sub>]){D} = {R}. Dengan P = 0 tiang terpesong w<sub>0</sub>; apabila P meningkat, q yang sama menghasilkan deflection yang semakin besar, "
               "kerana stiffness [K] − P[K<sub>G</sub>] semakin habis:"))
        + A.eq("k_amp") + A.eq("k_amp_n")
        + A.fig("fig_amp", "The pinned column of Worked Example 5.2 under a small uniform lateral load: deflection amplified by P (left); the determinant falls to zero at P<sub>1</sub> (right).", "Tiang pinned dalam Worked Example 5.2 di bawah lateral load seragam yang kecil: deflection diperbesar oleh P (kiri); determinant jatuh kepada sifar pada P<sub>1</sub> (kanan).", 680)
        + SB(P("The deflection doubles at half the critical load and grows twenty-fold at 0.95 P<sub>cr</sub>, whatever the size of q. At P<sub>cr</sub> the determinant is zero, the matrix cannot be inverted, and the deflection per unit q is unbounded: "
               "an infinitesimal q gives a finite w. That finite shape with {R} = {0} is the buckling mode. Real columns are never perfectly straight, so they follow the left curve and fail before P<sub>cr</sub>; the eigenvalue is the load they approach.",
               "Deflection berganda pada separuh critical load dan menjadi dua puluh kali ganda pada 0.95 P<sub>cr</sub>, tanpa mengira saiz q. Pada P<sub>cr</sub> determinant ialah sifar, matrix tidak boleh disongsangkan, dan deflection per unit q menjadi tidak terbatas: "
               "q yang sangat kecil memberi w yang terhingga. Bentuk terhingga dengan {R} = {0} itulah buckling mode. Tiang sebenar tidak pernah lurus sempurna, jadi ia mengikut lengkung di sebelah kiri dan gagal sebelum P<sub>cr</sub>; eigenvalue ialah load yang dihampirinya."))
        + MINI("bk-amp")
        + TRY("amplify")
        + KP([("|[K] − P[K<sub>G</sub>]| = 0 after striking the held dofs; P<sub>1</sub> = P<sub>cr</sub>; modes with one dof = 1.", "|[K] − P[K<sub>G</sub>]| = 0 selepas membuang dof yang ditahan; P<sub>1</sub> = P<sub>cr</sub>; mode dengan satu dof = 1."),
              ("One pinned–pinned element: P = 12EI/L² and 60EI/L² against π² and 4π² EI/L² (+21.6%, +52.0%).", "Satu element pinned–pinned: P = 12EI/L² dan 60EI/L² berbanding π² dan 4π² EI/L² (+21.6%, +52.0%)."),
              ("With a lateral load, w/w<sub>0</sub> ≈ 1/(1 − P/P<sub>cr</sub>): at P<sub>cr</sub> the matrix is singular and {D} ≠ 0 with {R} = 0.", "Dengan lateral load, w/w<sub>0</sub> ≈ 1/(1 − P/P<sub>cr</sub>): pada P<sub>cr</sub> matrix singular dan {D} ≠ 0 dengan {R} = 0.")])
        + QC("q4", "A pinned column with a small lateral load is loaded to P = 0.8 P<sub>cr</sub>. Roughly how much larger is its deflection than with P = 0?", "Tiang pinned dengan lateral load yang kecil dibebankan hingga P = 0.8 P<sub>cr</sub>. Lebih kurang berapa kali lebih besar deflection-nya berbanding dengan P = 0?",
             [("a", "1.25 times", "1.25 kali"), ("b", "5 times", "5 kali"), ("c", "the same: P is axial", "sama: P ialah axial")],
             "b", "w/w<sub>0</sub> ≈ 1/(1 − 0.8) = 5 (the exact value for a uniform q is 5.015). The axial load does not push sideways, but it removes bending stiffness, so the same lateral load bends the column more.",
             "w/w<sub>0</sub> ≈ 1/(1 − 0.8) = 5 (nilai tepat bagi q seragam ialah 5.015). Axial load tidak menolak ke tepi, tetapi ia mengurangkan bending stiffness, jadi lateral load yang sama melenturkan tiang dengan lebih banyak.")
        + QC("q4b", "One element for a pinned column gives P<sub>1</sub> = 12EI/L². How does it compare with the exact π²EI/L²?", "Satu element bagi tiang pinned memberi P<sub>1</sub> = 12EI/L². Bagaimanakah ia berbanding dengan π²EI/L² yang tepat?",
             [("a", "21.6% too high", "21.6% terlalu tinggi"), ("b", "21.6% too low", "21.6% terlalu rendah"), ("c", "It is exact", "Ia tepat")],
             "a", "12/π² = 1.216: the one-element load is 21.6% above Euler’s. A cubic cannot follow the sine exactly, and a constrained shape is always stiffer than the real one, so the finite element buckling load comes from above.",
             "12/π² = 1.216: load daripada satu element ialah 21.6% di atas load Euler. Cubic tidak dapat mengikut sinus dengan tepat, dan bentuk yang dikekang sentiasa lebih kaku daripada bentuk sebenar, jadi buckling load finite element datang dari atas.")
    )
    S.append(("n4", "The eigenproblem: critical loads and buckling modes", "Eigenproblem: critical load dan buckling mode", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("Worked Example 5.2 of the text puts the whole procedure together on a column 4 m long, pinned at both ends, with the material and section of Worked Example 5.1: a 0.2 m square steel section.",
          "Worked Example 5.2 dalam teks menggabungkan keseluruhan prosedur pada tiang sepanjang 4 m, pinned pada kedua-dua hujung, dengan bahan dan keratan Worked Example 5.1: keratan keluli segi empat sama 0.2 m.")
        + A.fig("fig_we52", "Worked Example 5.2: the column and its two elements, node 1 at the top (text Fig. 5.6).", "Worked Example 5.2: tiang dan dua element-nya, node 1 di atas (teks Rajah 5.6).", 420)
        + A.eq("k_we_data")
        + NOTE("Which I? A slip in the MATLAB listing", "I yang mana? Kesilapan dalam senarai MATLAB",
               "A 0.2 m square has I = 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴, and this value reproduces every printed load. The MATLAB listing of §5.7.2 types I = 1.333e-4, which gives P<sub>3</sub> = 2.1448 × 10<sup>5</sup> = 2.14 × 10<sup>5</sup> kN, not the printed 2.15 × 10<sup>5</sup>. "
               "The same listing labels the stress stiffness matrices kg1 and kg2 “Consistent Mass Matrix”, a comment copied from the vibration code.",
               "Keratan segi empat sama 0.2 m mempunyai I = 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴, dan nilai ini menghasilkan semula setiap load yang dicetak. Senarai MATLAB dalam §5.7.2 menaip I = 1.333e-4, yang memberi P<sub>3</sub> = 2.1448 × 10<sup>5</sup> = 2.14 × 10<sup>5</sup> kN, bukan 2.15 × 10<sup>5</sup> yang dicetak. "
               "Senarai yang sama melabel stress stiffness matrix kg1 dan kg2 sebagai “Consistent Mass Matrix”, komen yang disalin daripada kod vibration.")
        + H3("Element and global matrices", "Matrix element dan global")
        + SB(P("Both elements are 2 m long, so they share [k] and [k<sub>G</sub>], (5.55) and (5.85) in §3. Assembly, K(1:4,1:4) += k<sup>1</sup> and K(3:6,3:6) += k<sup>2</sup> as in the MATLAB code, gives (5.57) and (5.86):",
               "Kedua-dua element sepanjang 2 m, jadi kedua-duanya berkongsi [k] dan [k<sub>G</sub>], (5.55) dan (5.85) dalam §3. Assembly, K(1:4,1:4) += k<sup>1</sup> dan K(3:6,3:6) += k<sup>2</sup> seperti dalam kod MATLAB, memberi (5.57) dan (5.86):"))
        + A.eq("k_we_K", "(5.57)") + A.eq("k_we_KG", "(5.86)")
        + SB(P("Node 2 collects from both elements: K<sub>33</sub> = 4.00 + 4.00, K<sub>44</sub> = 5.33 + 5.33 (× 10⁴), K<sub>G33</sub> = 0.600 + 0.600 and K<sub>G44</sub> = 0.267 + 0.267, while K<sub>G34</sub> = −0.100 + 0.100 = 0.",
               "Node 2 mengumpul daripada kedua-dua element: K<sub>33</sub> = 4.00 + 4.00, K<sub>44</sub> = 5.33 + 5.33 (× 10⁴), K<sub>G33</sub> = 0.600 + 0.600 dan K<sub>G44</sub> = 0.267 + 0.267, manakala K<sub>G34</sub> = −0.100 + 0.100 = 0."))
        + H3("Supports, the reduced eigenproblem and its roots", "Support, reduced eigenproblem dan punca-puncanya")
        + SB(P("The pins hold the deflections at nodes 1 and 3, D<sub>1</sub> = D<sub>5</sub> = 0; the free dofs are D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub> (the MATLAB fv = [2 3 4 6]). Striking rows and columns 1 and 5 leaves (5.88), written here with the correct sign:",
               "Pin menahan deflection pada node 1 dan 3, D<sub>1</sub> = D<sub>5</sub> = 0; dof bebas ialah D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub> (fv = [2 3 4 6] dalam MATLAB). Membuang baris dan lajur 1 dan 5 meninggalkan (5.88), ditulis di sini dengan tanda yang betul:"))
        + A.eq("k_we_red", "(5.88)")
        + SB(P("Its determinant is a quartic in P, (5.3), whose four roots are the buckling loads (5.89):", "Determinant-nya ialah kuartik dalam P, (5.3), dan empat puncanya ialah buckling load (5.89):"))
        + A.eq("k_we_poly", "(5.3)") + A.eq("k_we_P", "(5.89)")
        + SB(P("Each load put back into (5.88), with D<sub>2</sub> = 1, gives its mode:", "Setiap load dimasukkan semula ke dalam (5.88), dengan D<sub>2</sub> = 1, memberi mode-nya:"))
        + A.eq("k_we_modes")
        + OK("Two loads you can check by hand", "Dua load yang boleh disemak secara tangan",
             "Modes 2 and 4 have D<sub>3</sub> = w<sub>2</sub> = 0: the column bends antisymmetrically and node 2 does not move. Each half then buckles as one pinned–pinned element of 2 m, and §4 gave its loads, 12EI/L<sub>e</sub>² and 60EI/L<sub>e</sub>²:",
             "Mode 2 dan 4 mempunyai D<sub>3</sub> = w<sub>2</sub> = 0: tiang melentur secara antisimetri dan node 2 tidak bergerak. Setiap separuh kemudian buckle sebagai satu element pinned–pinned sepanjang 2 m, dan §4 telah memberi load-nya, 12EI/L<sub>e</sub>² dan 60EI/L<sub>e</sub>²:")
        + A.eq("k_we_anti")
        + H3("Validation against the exact solution", "Pengesahan dengan penyelesaian tepat")
        + A.eq("k_we_euler")
        + SB(P("Two elements already give the critical load within 0.75%. Table 5.3 of the text repeats the analysis with 4 and 8 elements:", "Dua element sudah memberi critical load dalam lingkungan 0.75%. Jadual 5.3 dalam teks mengulang analisis dengan 4 dan 8 element:"))
        + A.eq("k_t53", "Table 5.3")
        + NOTE("Two slips in Table 5.3", "Dua kesilapan dalam Jadual 5.3",
               "The heading says “P (N)”: with E in kN m<sup>−2</sup> and lengths in m, the loads are in kN. And mode 1 by 8 elements (16 449.9 kN) and exact (16 449.3 kN) are both 1.64 × 10<sup>4</sup> to three figures; the printed 1.65 × 10<sup>4</sup> is 1.645 × 10<sup>4</sup> rounded a second time. Every other entry rounds correctly.",
               "Tajuknya menyebut “P (N)”: dengan E dalam kN m<sup>−2</sup> dan panjang dalam m, load adalah dalam kN. Dan mode 1 dengan 8 element (16 449.9 kN) dan nilai tepat (16 449.3 kN) kedua-duanya ialah 1.64 × 10<sup>4</sup> kepada tiga angka; 1.65 × 10<sup>4</sup> yang dicetak ialah 1.645 × 10<sup>4</sup> yang dibundarkan kali kedua. Setiap entri lain dibundarkan dengan betul.")
        + A.fig("fig_modes", "The first four buckling modes, two and eight elements, against the exact sine waves (text Fig. 5.7).", "Empat buckling mode pertama, dua dan lapan element, berbanding gelombang sine yang tepat (teks Rajah 5.7).", 640)
        + SB(P("The modes are the half-waves of sin(nπx/L): one, two, three and four. Two elements can only place a cubic in each half, so modes 3 and 4 are rough and their loads 45% and 52% too high; eight elements put all four on the exact shapes.",
               "Mode-mode itu ialah separuh gelombang sin(nπx/L): satu, dua, tiga dan empat. Dua element hanya boleh meletakkan satu cubic dalam setiap separuh, jadi mode 3 dan 4 kasar dan load-nya 45% dan 52% terlalu tinggi; lapan element meletakkan keempat-empatnya pada bentuk yang tepat."))
        + MINI("bk-mesh")
        + TRY("we52")
        + KP([("Worked Example 5.2: EI = 26 666.7 kN m², L = 4 m, two elements; free dofs D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>.", "Worked Example 5.2: EI = 26 666.7 kN m², L = 4 m, dua element; dof bebas D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>."),
              ("P = 16 573.1, 80 000, 214 538, 400 000 kN; P<sub>1</sub> is 0.75% above π²EI/L² = 16 449.3 kN.", "P = 16 573.1, 80 000, 214 538, 400 000 kN; P<sub>1</sub> ialah 0.75% di atas π²EI/L² = 16 449.3 kN."),
              ("Antisymmetric modes (w<sub>2</sub> = 0): P<sub>2</sub> = 12EI/L<sub>e</sub>², P<sub>4</sub> = 60EI/L<sub>e</sub>², exactly.", "Mode antisimetri (w<sub>2</sub> = 0): P<sub>2</sub> = 12EI/L<sub>e</sub>², P<sub>4</sub> = 60EI/L<sub>e</sub>², dengan tepat.")])
        + QC("q5", "In Worked Example 5.2, why are D<sub>1</sub> and D<sub>5</sub> struck out, and not D<sub>2</sub> and D<sub>6</sub>?", "Dalam Worked Example 5.2, mengapa D<sub>1</sub> dan D<sub>5</sub> dibuang, dan bukan D<sub>2</sub> dan D<sub>6</sub>?",
             [("a", "A pin holds the deflection but lets the column rotate", "Pin menahan deflection tetapi membenarkan tiang berputar"), ("b", "D<sub>2</sub> and D<sub>6</sub> are always zero in buckling", "D<sub>2</sub> dan D<sub>6</sub> sentiasa sifar dalam buckling"), ("c", "The axial load acts along D<sub>1</sub> and D<sub>5</sub>", "Axial load bertindak sepanjang D<sub>1</sub> dan D<sub>5</sub>")],
             "a", "D<sub>1</sub> and D<sub>5</sub> are the lateral deflections at the pins, held at zero; D<sub>2</sub> and D<sub>6</sub> are the end rotations, which a pin leaves free. In every mode the end rotations are non-zero.",
             "D<sub>1</sub> dan D<sub>5</sub> ialah deflection sisi pada pin, yang ditahan pada sifar; D<sub>2</sub> dan D<sub>6</sub> ialah rotation hujung, yang dibiarkan bebas oleh pin. Dalam setiap mode, rotation hujung bukan sifar.")
        + QC("q5b", "In Table 5.3, mode 1 is 16 573, 16 458 and 16 450 kN with 2, 4 and 8 elements; the exact load is 16 449 kN. The finite element loads approach it", "Dalam Table 5.3, mode 1 ialah 16 573, 16 458 dan 16 450 kN dengan 2, 4 dan 8 element; load tepat ialah 16 449 kN. Load finite element menghampirinya",
             [("a", "from above", "dari atas"), ("b", "from below", "dari bawah"), ("c", "from either side, in turn", "dari kedua-dua belah, bersilih ganti")],
             "a", "Every value is larger than 16 449 kN and each refinement brings it down. A design based on a coarse mesh therefore overestimates the buckling load: refine until P<sub>1</sub> stops changing.",
             "Setiap nilai lebih besar daripada 16 449 kN dan setiap penghalusan mesh menurunkannya. Jadi reka bentuk berdasarkan mesh kasar menganggar buckling load secara berlebihan: haluskan mesh sehingga P<sub>1</sub> tidak lagi berubah.")
    )
    S.append(("n5", "Worked Example 5.2: a pinned column of two elements", "Worked Example 5.2: tiang pinned dengan dua element", body))

    # ---- n6 --------------------------------------------------------------
    cases = (
        '<div class="tbl"><table class="howex"><tr><th>' + B("Ends (node 1, last node)", "Hujung (node 1, node akhir)") + '</th><th>' + B("Characteristic equation", "Characteristic equation") + '</th><th class="r">z<sub>1</sub> = k<sub>1</sub>L</th><th class="r">K = π/z<sub>1</sub></th>'
        '<th class="r">P<sub>1</sub> ' + B("exact", "tepat") + ' (kN)</th><th class="r">P<sub>1</sub> FE, 8 ' + B("el.", "el.") + ' (kN)</th></tr>'
        '<tr><td>pinned–pinned</td><td>sin z = 0</td><td class="r num">3.1416</td><td class="r num">1</td><td class="r num">16 449.3</td><td class="r num">16 449.9</td></tr>'
        '<tr><td>fixed–free</td><td>cos z = 0</td><td class="r num">1.5708</td><td class="r num">2</td><td class="r num">4112.34</td><td class="r num">4112.34</td></tr>'
        '<tr><td>fixed–pinned</td><td>tan z = z</td><td class="r num">4.4934</td><td class="r num">0.6992</td><td class="r num">33 651.2</td><td class="r num">33 655.8</td></tr>'
        '<tr><td>fixed–fixed</td><td>2(1 − cos z) − z sin z = 0</td><td class="r num">6.2832</td><td class="r num">0.5</td><td class="r num">65 797.4</td><td class="r num">65 831.1</td></tr></table></div>')
    body = (
        P("Euler’s formula of Mechanics of Materials covers other end conditions through the <b>effective length</b> L<sub>eff</sub> = KL, the length of the pinned column with the same critical load (L<sub>e</sub> stays the element length):",
          "Formula Euler dalam Mekanik Bahan meliputi keadaan hujung lain melalui <b>effective length</b> L<sub>eff</sub> = KL, iaitu panjang tiang pinned yang mempunyai critical load yang sama (L<sub>e</sub> kekal sebagai panjang element):")
        + A.eq("k_euler")
        + SB(P("Solving (5.71) with the conditions of each pair of ends (fixed: w = dw/dx = 0; pinned: w = d²w/dx² = 0; free: d²w/dx² = 0 and EI d³w/dx³ + P dw/dx = 0) gives a characteristic equation in z = kL = L√(P/EI); its first root sets K. "
               "With the EI and L of Worked Example 5.2 and eight elements:",
               "Menyelesaikan (5.71) dengan condition bagi setiap pasangan hujung (fixed: w = dw/dx = 0; pinned: w = d²w/dx² = 0; bebas: d²w/dx² = 0 dan EI d³w/dx³ + P dw/dx = 0) memberi characteristic equation dalam z = kL = L√(P/EI); punca pertamanya menentukan K. "
               "Dengan EI dan L daripada Worked Example 5.2 serta lapan element:"))
        + cases
        + A.fig("fig_cases", "First buckling modes of the four classical columns, node 1 at the bottom: eight elements (lines) and exact (dots).", "Buckling mode pertama bagi empat tiang klasik, node 1 di bawah: lapan element (garisan) dan tepat (titik).", 560)
        + OK("Reading the effective length off the mode", "Membaca effective length daripada mode",
             "L<sub>eff</sub> is the distance between the inflection points of the mode, where M = EI d²w/dx² = 0. The fixed–free column is half of a pinned column of length 2L (K = 2); the fixed–fixed mode has inflection points at L/4 and 3L/4 (K = 0.5). "
             "Since P is proportional to 1/K², the fixed–fixed column carries 16 times the load of the fixed–free one. For fixed–pinned, tan z = z has no neat root, z<sub>1</sub> = 4.4934, so K = 0.6992; design tables round it to 0.7 (33 570.1 kN, 0.24% lower).",
             "L<sub>eff</sub> ialah jarak antara inflection point mode, iaitu titik dengan M = EI d²w/dx² = 0. Tiang fixed–free ialah separuh daripada tiang pinned sepanjang 2L (K = 2); mode fixed–fixed mempunyai inflection point pada L/4 dan 3L/4 (K = 0.5). "
             "Oleh kerana P berkadar dengan 1/K², tiang fixed–fixed membawa 16 kali load tiang fixed–free. Bagi fixed–pinned, tan z = z tiada punca yang kemas, z<sub>1</sub> = 4.4934, jadi K = 0.6992; jadual reka bentuk membundarkannya kepada 0.7 (33 570.1 kN, 0.24% lebih rendah).")
        + H3("Convergence: from above, with h⁴", "Convergence: dari atas, dengan h⁴")
        + SB(P("Halving the element length divides the error of the first buckling load by about 16, the signature of an error proportional to h⁴; pinned–pinned:", "Membahagi dua panjang element membahagi ralat buckling load pertama dengan lebih kurang 16, tanda ralat yang berkadar dengan h⁴; pinned–pinned:"))
        + A.eq("k_conv") + A.eq("k_h4")
        + A.fig("fig_conv", "Convergence of the buckling loads: every line tends to slope 4 on log-log axes (left); higher modes need more elements (right).", "Convergence buckling load: setiap garis menghampiri slope 4 pada paksi log-log (kiri); mode yang lebih tinggi memerlukan lebih banyak element (kanan).", 680)
        + SB(P("Every finite element load lies above the exact one. The Hermite cubics restrict the shapes the column may take, which makes the model stiffer than the real column, so the loads converge from above: the finite element P<sub>1</sub> is an upper bound. "
               "Higher modes have more half-waves to fit, so they need more elements: the fourth pinned–pinned load is 52.0%, 21.6% and 0.75% high with 2, 4 and 8 elements. A rule of thumb from these numbers: two elements per half-wave give a load within about 1%.",
               "Setiap load finite element berada di atas nilai tepat. Hermite cubic menghadkan bentuk yang boleh diambil oleh tiang, yang menjadikan model lebih kaku daripada tiang sebenar, jadi load converge dari atas: P<sub>1</sub> finite element ialah upper bound. "
               "Mode yang lebih tinggi mempunyai lebih banyak separuh gelombang untuk dimuatkan, jadi ia memerlukan lebih banyak element: load pinned–pinned keempat ialah 52.0%, 21.6% dan 0.75% terlalu tinggi dengan 2, 4 dan 8 element. Panduan kasar daripada nombor ini: dua element bagi setiap separuh gelombang memberi load dalam lingkungan lebih kurang 1%."))
        + NOTE("What linear buckling does not tell you", "Apa yang tidak diberitahu oleh linear buckling",
               "The eigenvalue is the elastic critical load of a perfectly straight column. A stocky column yields first: the column of Worked Example 5.2 would need σ = P<sub>cr</sub>/A = 16 449/0.04 = 411 MPa to buckle, above the yield stress of ordinary structural steel, so it would squash before it buckled. "
               "Real columns also have initial crookedness, so they follow the amplification of §4. Design codes combine both effects; P<sub>cr</sub> from this analysis is one input to them.",
               "Eigenvalue ialah elastic critical load bagi tiang yang lurus sempurna. Tiang yang stocky akan yield dahulu: tiang dalam Worked Example 5.2 memerlukan σ = P<sub>cr</sub>/A = 16 449/0.04 = 411 MPa untuk buckle, melebihi yield stress keluli struktur biasa, jadi ia akan remuk sebelum buckle. "
               "Tiang sebenar juga mempunyai kebengkokan awal, jadi ia mengikut amplification dalam §4. Kod reka bentuk menggabungkan kedua-dua kesan; P<sub>cr</sub> daripada analisis ini ialah satu input kepadanya.")
        + H3("Next week, and the assignment", "Minggu hadapan, dan assignment")
        + SB(P("Free vibration is the same eigenproblem with the mass matrix in place of the stress stiffness matrix, and ω² in place of P. Assignment 3, released this week, uses the code and the Explorer of this part.",
               "Free vibration ialah eigenproblem yang sama dengan mass matrix menggantikan stress stiffness matrix, dan ω² menggantikan P. Assignment 3, yang dikeluarkan minggu ini, menggunakan kod dan Explorer bahagian ini."))
        + A.eq("k_next")
        + SB(P("The code <code>fe_buckling.py</code> (Explorer tab) assembles any number of elements for the four columns and prints Worked Example 5.2, Table 5.3 and the mesh study; the Buckling Explorer shows the same numbers live.",
               "Kod <code>fe_buckling.py</code> (tab Explorer) meng-assemble sebarang bilangan element bagi empat tiang itu dan mencetak Worked Example 5.2, Jadual 5.3 dan kajian mesh; Buckling Explorer menunjukkan nombor yang sama secara langsung."))
        + MINI("bk-K")
        + TRY("euler conv")
        + MORE("buck-imperf")
        + KP([("P<sub>cr</sub> = π²EI/(KL)²; K = 1, 2, 0.699, 0.5 for pinned–pinned, fixed–free, fixed–pinned, fixed–fixed.", "P<sub>cr</sub> = π²EI/(KL)²; K = 1, 2, 0.699, 0.5 bagi pinned–pinned, fixed–free, fixed–pinned, fixed–fixed."),
              ("Hermite FE loads converge from above with error ∝ h⁴ (÷16 per halving); higher modes need more elements.", "Load FE Hermite converge dari atas dengan ralat ∝ h⁴ (÷16 setiap kali dibahagi dua); mode lebih tinggi memerlukan lebih banyak element."),
              ("P<sub>cr</sub> is the elastic load of a perfect column; yielding and imperfections lower the real strength.", "P<sub>cr</sub> ialah load elastik bagi tiang sempurna; yielding dan ketidaksempurnaan merendahkan kekuatan sebenar.")])
        + QC("q6", "A 6 m column is fixed at its base and free at its top. Its effective length is", "Sebatang tiang 6 m adalah fixed pada tapaknya dan bebas di atasnya. Effective length-nya ialah",
             [("a", "3 m", "3 m"), ("b", "6 m", "6 m"), ("c", "12 m", "12 m")],
             "c", "K = 2: the fixed–free column buckles as half of a pinned column of twice its length, so L<sub>eff</sub> = 12 m and P<sub>cr</sub> = π²EI/144, a quarter of the pinned value.",
             "K = 2: tiang fixed–free buckle sebagai separuh daripada tiang pinned yang dua kali panjangnya, jadi L<sub>eff</sub> = 12 m dan P<sub>cr</sub> = π²EI/144, satu perempat daripada nilai pinned.")
        + QC("q6b", "A column is changed from pinned–pinned to fixed–fixed, with the same L and EI. Its critical load becomes", "Satu tiang ditukar daripada pinned–pinned kepada fixed–fixed, dengan L dan EI yang sama. Critical load-nya menjadi",
             [("a", "2 times as large", "2 kali lebih besar"), ("b", "4 times as large", "4 kali lebih besar"), ("c", "a quarter as large", "satu perempat sahaja")],
             "b", "K falls from 1 to 0.5 and P<sub>cr</sub> = π²EI/(KL)² goes with 1/K² = 4. A quarter is the fixed–free column, K = 2.",
             "K turun daripada 1 kepada 0.5 dan P<sub>cr</sub> = π²EI/(KL)² berubah mengikut 1/K² = 4. Satu perempat ialah bagi tiang fixed–free, K = 2.")
    )
    S.append(("n6", "Euler, the effective length and convergence", "Euler, effective length dan convergence", body))
    return S


RECALL = [
    QC("r1", "Recall · in the 4 × 4 stiffness matrix of a beam element (Week 3), the rotation–rotation entry k<sub>22</sub> is", "Ingat semula · dalam stiffness matrix 4 × 4 bagi beam element (Minggu 3), entri rotation–rotation k<sub>22</sub> ialah",
       [("a", "4EI/L", "4EI/L"), ("b", "12EI/L³", "12EI/L³"), ("c", "2EI/L", "2EI/L")],
       "a", "k<sub>22</sub> = 4EI/L is the couple at node 1 for a unit rotation there with the other dofs held; 2EI/L is k<sub>24</sub>, the couple carried over to node 2. This week the same [k] meets a second matrix, [k<sub>G</sub>].",
       "k<sub>22</sub> = 4EI/L ialah couple pada node 1 bagi rotation unit di situ dengan dof lain ditahan; 2EI/L ialah k<sub>24</sub>, couple yang dibawa ke node 2. Minggu ini [k] yang sama bertemu matrix kedua, [k<sub>G</sub>]."),
    QC("r2", "Recall · Euler’s critical load of a slender column pinned at both ends is", "Ingat semula · critical load Euler bagi tiang langsing yang pinned pada kedua-dua hujung ialah",
       [("a", "π²EI/L²", "π²EI/L²"), ("b", "π²EI/(4L²)", "π²EI/(4L²)"), ("c", "EA/L", "EA/L")],
       "a", "P<sub>cr</sub> = π²EI/L² for pinned ends. π²EI/(4L²) belongs to a column fixed at one end and free at the other. This week the finite element method finds these loads as eigenvalues.",
       "P<sub>cr</sub> = π²EI/L² bagi hujung pinned. π²EI/(4L²) ialah bagi tiang yang fixed pada satu hujung dan bebas pada hujung yang lain. Minggu ini finite element method mencari load ini sebagai eigenvalue."),
]

QUICK = [
    MCQ("a1", "Why does the text call buckling “ungoverned by the loads”?", "Mengapa teks menyebut buckling sebagai “ungoverned by the loads”?",
        [("a", "The load vector is zero: the buckling loads and modes are properties of the structure", "Load vector ialah sifar: buckling load dan mode ialah sifat struktur"), ("b", "Columns carry no axial load", "Tiang tidak membawa axial load"), ("c", "The loads are too small to matter", "Load terlalu kecil untuk diambil kira")], "a",
        "{R} = {0}: only the homogeneous equation is discretised. P is not a given load but the unknown eigenvalue, fixed by E, I, L and the supports.",
        "{R} = {0}: hanya persamaan homogen di-discretise. P bukan load yang diberi tetapi eigenvalue yang tidak diketahui, ditentukan oleh E, I, L dan support."),
    MCQ("a2", "Which statement about the stress stiffness matrix [k<sub>G</sub>] of (5.82) is true?", "Pernyataan manakah tentang stress stiffness matrix [k<sub>G</sub>] dalam (5.82) yang betul?",
        [("a", "It contains EI, like [k]", "Ia mengandungi EI, seperti [k]"), ("b", "It depends only on the element length, and P[k<sub>G</sub>] is subtracted from [k]", "Ia hanya bergantung pada panjang element, dan P[k<sub>G</sub>] ditolak daripada [k]"), ("c", "It is the mass matrix of the beam", "Ia ialah mass matrix bagi beam")], "b",
        "[k<sub>G</sub>] = ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx depends only on L; P carries the force units. Compression reduces the stiffness: [k] − P[k<sub>G</sub>].",
        "[k<sub>G</sub>] = ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx hanya bergantung pada L; P membawa unit force. Compression mengurangkan stiffness: [k] − P[k<sub>G</sub>]."),
    MCQ("a3", "In Worked Example 5.2, P<sub>2</sub> = 12EI/L<sub>e</sub>² exactly. Why?", "Dalam Worked Example 5.2, P<sub>2</sub> = 12EI/L<sub>e</sub>² dengan tepat. Mengapa?",
        [("a", "Mode 2 is antisymmetric with w<sub>2</sub> = 0, so each half is one pinned–pinned element", "Mode 2 antisimetri dengan w<sub>2</sub> = 0, jadi setiap separuh ialah satu element pinned–pinned"), ("b", "It is a coincidence of the numbers", "Ia kebetulan nombor"), ("c", "Mode 2 is exact for any mesh", "Mode 2 tepat bagi sebarang mesh")], "a",
        "With node 2 still, each 2 m half is a one-element pinned–pinned column, whose lowest load is 12EI/L<sub>e</sub>² (§4); likewise P<sub>4</sub> = 60EI/L<sub>e</sub>². The exact P<sub>2</sub> is 65 797 kN, so 80 000 kN is 21.6% high.",
        "Dengan node 2 pegun, setiap separuh 2 m ialah tiang pinned–pinned satu element, yang load terendahnya 12EI/L<sub>e</sub>² (§4); begitu juga P<sub>4</sub> = 60EI/L<sub>e</sub>². P<sub>2</sub> tepat ialah 65 797 kN, jadi 80 000 kN adalah 21.6% terlalu tinggi."),
    MCQ("a4", "Which column has the largest critical load, for the same EI and L?", "Tiang manakah yang mempunyai critical load terbesar, bagi EI dan L yang sama?",
        [("a", "fixed–free", "fixed–free"), ("b", "pinned–pinned", "pinned–pinned"), ("c", "fixed–fixed", "fixed–fixed")], "c",
        "P<sub>cr</sub> = π²EI/(KL)² with K = 0.5 for fixed–fixed: four times the pinned–pinned load and sixteen times the fixed–free (K = 2).",
        "P<sub>cr</sub> = π²EI/(KL)² dengan K = 0.5 bagi fixed–fixed: empat kali load pinned–pinned dan enam belas kali fixed–free (K = 2)."),
    MCQ("a5", "A student’s finite element P<sub>1</sub> for a pinned column is 1% below π²EI/L². What should they suspect?", "P<sub>1</sub> finite element seorang pelajar bagi tiang pinned adalah 1% di bawah π²EI/L². Apa yang patut disyaki?",
        [("a", "Nothing: FE loads scatter around the exact value", "Tiada apa: load FE bertaburan di sekitar nilai tepat"), ("b", "An error: Hermite FE buckling loads are never below the exact ones", "Kesilapan: buckling load FE Hermite tidak pernah di bawah nilai tepat"), ("c", "Too many elements", "Terlalu banyak element")], "b",
        "The assumed cubics make the model stiffer, so the loads converge from above. A load below the exact one points to a slip: a wrong entry of [k<sub>G</sub>], a wrong length or a wrong support.",
        "Cubic andaian menjadikan model lebih kaku, jadi load converge dari atas. Load di bawah nilai tepat menunjukkan kesilapan: entri [k<sub>G</sub>] yang salah, panjang yang salah atau support yang salah."),
    MCQ("a6", "At P = P<sub>1</sub>, what happens to the matrix [K] − P[K<sub>G</sub>] of the supported column?", "Pada P = P<sub>1</sub>, apa yang berlaku kepada matrix [K] − P[K<sub>G</sub>] bagi tiang yang disokong?",
        [("a", "It becomes singular: its determinant is zero", "Ia menjadi singular: determinant-nya sifar"), ("b", "It becomes the identity", "Ia menjadi matrix identiti"), ("c", "Nothing special", "Tiada apa yang istimewa")], "a",
        "A zero determinant is the condition for a non-trivial {D} with {R} = {0}: the buckling mode. Just below P<sub>1</sub> the matrix is nearly singular, which is why lateral deflections grow like 1/(1 − P/P<sub>cr</sub>).",
        "Determinant sifar ialah syarat bagi {D} non-trivial dengan {R} = {0}: buckling mode. Sedikit di bawah P<sub>1</sub>, matrix hampir singular, sebab itulah deflection sisi bertambah seperti 1/(1 − P/P<sub>cr</sub>)."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="3" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student derives the buckling statement of a beam element and applies it to Worked Example 5.2. One line contains the slip. Which one?",
        "Seorang pelajar menerbitkan pernyataan buckling bagi beam element dan menggunakannya pada Worked Example 5.2. Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>' + B("Weight the residual of (5.71): ∫ N<sub>i</sub>(EI d⁴w/dx⁴ + P d²w/dx²) dx = 0 with w = N<sub>j</sub>d<sub>j</sub>.", "Darabkan residual (5.71) dengan weight function: ∫ N<sub>i</sub>(EI d⁴w/dx⁴ + P d²w/dx²) dx = 0 dengan w = N<sub>j</sub>d<sub>j</sub>.") + '</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("Integrate the first term by parts twice: (∫ (d²N<sub>i</sub>/dx²) EI (d²N<sub>j</sub>/dx²) dx) d<sub>j</sub> + boundary terms.", "Integrate by parts term pertama dua kali: (∫ (d²N<sub>i</sub>/dx²) EI (d²N<sub>j</sub>/dx²) dx) d<sub>j</sub> + boundary term.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("Integrate the second term by parts once: ∫ N<sub>i</sub> P (d²N<sub>j</sub>/dx²) dx = [N<sub>i</sub> P dN<sub>j</sub>/dx] + P ∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx.", "Integrate by parts term kedua sekali: ∫ N<sub>i</sub> P (d²N<sub>j</sub>/dx²) dx = [N<sub>i</sub> P dN<sub>j</sub>/dx] + P ∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>' + B("No end forces act, so the boundary terms drop out: ([k] + P[k<sub>G</sub>]){d} = 0.", "Tiada end force bertindak, jadi boundary term hilang: ([k] + P[k<sub>G</sub>]){d} = 0.") + '</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>' + B("For Worked Example 5.2, |[K] + P[K<sub>G</sub>]| = 0 gives P<sub>1</sub> = −16 573 kN: the column buckles in tension.", "Bagi Worked Example 5.2, |[K] + P[K<sub>G</sub>]| = 0 memberi P<sub>1</sub> = −16 573 kN: column itu buckle dalam tension.") + '</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 3: integration by parts gives ∫ N<sub>i</sub> P (d²N<sub>j</sub>/dx²) dx = [N<sub>i</sub> P dN<sub>j</sub>/dx] − P ∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx, with a minus sign. Lines 4 and 5 follow correctly from the slip, and line 5 is the check that catches it: a straight column cannot buckle under tension. "
        "With the minus sign, ([K] − P[K<sub>G</sub>]){D} = 0 gives P<sub>1</sub> = +16 573 kN, compression. The text prints the same plus sign in (5.75)–(5.76); its numbers are right only because eig([K],[K<sub>G</sub>]) solves the minus form.",
        "Baris 3: integration by parts memberi ∫ N<sub>i</sub> P (d²N<sub>j</sub>/dx²) dx = [N<sub>i</sub> P dN<sub>j</sub>/dx] − P ∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx, dengan tanda negatif. Baris 4 dan 5 menyusul dengan betul daripada kesilapan itu, dan baris 5 ialah semakan yang menangkapnya: tiang lurus tidak boleh buckle di bawah tension. "
        "Dengan tanda negatif, ([K] − P[K<sub>G</sub>]){D} = 0 memberi P<sub>1</sub> = +16 573 kN, iaitu compression. Teks mencetak tanda positif yang sama dalam (5.75)–(5.76); nombornya betul hanya kerana eig([K],[K<sub>G</sub>]) menyelesaikan bentuk negatif.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function sci(v){ var t = v.toExponential(1).split("e"); return t[0]+" × 10<sup>"+(+t[1]).toString().replace("-","−")+"</sup>"; }
  var PI2 = Math.PI*Math.PI;
  function G(v, d){ if (Math.abs(v) < 1e6) return (+v.toPrecision(d)).toString().replace("-","−"); var t = v.toExponential(d - 1).split("e"); return t[0].replace("-","−")+" × 10<sup>"+(+t[1])+"</sup>"; }
  var CASES = [{en:"pinned at both ends", ms:"pinned pada kedua-dua hujung", K:1}, {en:"fixed at the base and free at the top", ms:"fixed pada tapak dan bebas di atas", K:2},
               {en:"fixed at the base and pinned at the top", ms:"fixed pada tapak dan pinned di atas", K:0.6992}, {en:"fixed at both ends", ms:"fixed pada kedua-dua hujung", K:0.5}];
  // the 2 x 2 generalised eigenproblem det([K] - P[KG]) = 0, roots ascending
  function eig2(k11, k12, k22, g11, g12, g22){
    var a = g11*g22 - g12*g12, b = -(k11*g22 + k22*g11 - 2*k12*g12), c = k11*k22 - k12*k12;
    var s = Math.sqrt(b*b - 4*a*c); return [(-b - s)/(2*a), (-b + s)/(2*a), a, b, c];
  }
  function ff1(P){ var EI=P.E*P.I, L=P.L; return eig2(12*EI/(L*L*L), -6*EI/(L*L), 4*EI/L, 36/(30*L), -3/30, 4*L/30); }
  EX.define("b1", {
    // steel H sections about the weaker axis (I, A coupled, r = 37 to 77 mm); slenderness L_eff/r kept in 50..250
    gen: function(r){ var S = [[4.0e-6,0.0029],[7.1e-6,0.0047],[1.6e-5,0.0059],[2.1e-5,0.0076],[3.9e-5,0.0093],[7.3e-5,0.0123]], P, s, lam;
      do { s = pick(r,S); P = {E:200e6, I:s[0], A:s[1], L:pick(r,[3,4,5,6,8]), c:Math.floor(r()*4)}; lam = CASES[P.c].K*P.L/Math.sqrt(P.I/P.A); } while (lam < 50 || lam > 250);
      return P; },
    text: function(P){ var c = CASES[P.c];
      return bi("A column "+N(P.L)+" m long is "+c.en+". E = "+N(sci(P.E))+" kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴ (weaker axis), A = "+N(P.A)+" m². Find the effective length, Euler’s critical load and the critical stress. With f<sub>y</sub> = 275 MPa, does elastic buckling govern?",
                "Sebatang tiang sepanjang "+N(P.L)+" m adalah "+c.ms+". E = "+N(sci(P.E))+" kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴ (paksi lemah), A = "+N(P.A)+" m². Cari effective length, critical load Euler dan critical stress. Dengan f<sub>y</sub> = 275 MPa, adakah elastic buckling yang menentukan?"); },
    fields: [{id:"Le", label:["L<sub>eff</sub> = KL","L<sub>eff</sub> = KL"], unit:"m", fn:function(P){ return CASES[P.c].K*P.L; }, rtol:0.006},
             {id:"Pcr", label:["P<sub>cr</sub>","P<sub>cr</sub>"], unit:"kN", fn:function(P){ var Le=CASES[P.c].K*P.L; return PI2*P.E*P.I/(Le*Le); }, rtol:0.006},
             {id:"scr", label:["σ<sub>cr</sub>","σ<sub>cr</sub>"], unit:"MPa", fn:function(P){ var Le=CASES[P.c].K*P.L; return PI2*P.E*P.I/(Le*Le)/P.A/1000; }, rtol:0.006}],
    hints: [function(P){ return bi("K = 1 (pinned–pinned), 2 (fixed–free), 0.699 (fixed–pinned, from tan z = z; 0.7 in design tables), 0.5 (fixed–fixed).", "K = 1 (pinned–pinned), 2 (fixed–free), 0.699 (fixed–pinned, daripada tan z = z; 0.7 dalam jadual reka bentuk), 0.5 (fixed–fixed)."); },
            function(P){ return bi("P<sub>cr</sub> = π²EI/(KL)² with EI = "+fmt(P.E*P.I,1)+" kN m²; σ<sub>cr</sub> = P<sub>cr</sub>/A in kN m<sup>−2</sup>, then divide by 1000 for MPa. Compare σ<sub>cr</sub> with f<sub>y</sub>.", "P<sub>cr</sub> = π²EI/(KL)² dengan EI = "+fmt(P.E*P.I,1)+" kN m²; σ<sub>cr</sub> = P<sub>cr</sub>/A dalam kN m<sup>−2</sup>, kemudian bahagi dengan 1000 untuk MPa. Bandingkan σ<sub>cr</sub> dengan f<sub>y</sub>."); }],
    solution: function(P){ var K=CASES[P.c].K, Le=K*P.L, EI=P.E*P.I, Pc=PI2*EI/(Le*Le);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">K = "+K+", L<sub>eff</sub> = "+K+" × "+P.L+" = "+fmt(Le,3)+" m<br>EI = "+fmt(EI,1)+" kN m²<br>P<sub>cr</sub> = π² × "+fmt(EI,1)+" / "+fmt(Le,3)+"² = "+fmt(Pc,1)+" kN<br>σ<sub>cr</sub> = "+fmt(Pc,1)+" / "+P.A+" = "+fmt(Pc/P.A,0)+" kN m<sup>−2</sup> = "+fmt(Pc/P.A/1000,1)+" MPa<br>L<sub>eff</sub>/r = "+fmt(Le,3)+" / √("+sci(P.I)+" / "+P.A+") = "+fmt(Le/Math.sqrt(P.I/P.A),0)+"</p><p>"
        + (Pc/P.A/1000 < 275 ? bi("σ<sub>cr</sub> &lt; f<sub>y</sub>: the column is slender and buckles elastically, so P<sub>cr</sub> governs (before imperfections).", "σ<sub>cr</sub> &lt; f<sub>y</sub>: tiang ini slender dan buckle secara elastik, jadi P<sub>cr</sub> yang menentukan (sebelum imperfection).")
                             : bi("σ<sub>cr</sub> &gt; f<sub>y</sub>: the column would yield before it buckled elastically; P<sub>cr</sub> is only an upper bound, and the design code reduces it.", "σ<sub>cr</sub> &gt; f<sub>y</sub>: tiang ini akan yield sebelum buckle secara elastik; P<sub>cr</sub> hanya had atas, dan kod reka bentuk mengurangkannya."))+"</p>"; }
  });
  EX.define("b2", {
    gen: function(r){ return {E:200e6, I:pick(r,[2.0e-5,4.0e-5,6.0e-5,8.0e-5,1.0e-4]), L:pick(r,[3,4,5,6])}; },
    text: function(P){ return bi("A column "+N(P.L)+" m long is fixed at its base (node 1) and free at its top (node 2), with EI = "+N(fmt(P.E*P.I,0))+" kN m². Model it with ONE beam element. Strike the held dofs, solve the 2 × 2 eigenproblem ([K] − P[K<sub>G</sub>]){d} = 0 for both loads, and give Euler’s exact critical load.",
                                   "Sebatang tiang sepanjang "+N(P.L)+" m adalah fixed pada tapaknya (node 1) dan bebas di atasnya (node 2), dengan EI = "+N(fmt(P.E*P.I,0))+" kN m². Modelkannya dengan SATU beam element. Buang dof yang ditahan, selesaikan eigenproblem 2 × 2 ([K] − P[K<sub>G</sub>]){d} = 0 bagi kedua-dua load, dan beri critical load tepat Euler."); },
    fields: [{id:"P1", label:["P<sub>1</sub> (FE)","P<sub>1</sub> (FE)"], unit:"kN", fn:function(P){ return ff1(P)[0]; }, rtol:0.006},
             {id:"P2", label:["P<sub>2</sub> (FE)","P<sub>2</sub> (FE)"], unit:"kN", fn:function(P){ return ff1(P)[1]; }, rtol:0.006},
             {id:"Pe", label:["P<sub>cr</sub> exact","P<sub>cr</sub> tepat"], unit:"kN", fn:function(P){ return PI2*P.E*P.I/(4*P.L*P.L); }, rtol:0.006}],
    hints: [function(P){ return bi("Node 1 fixed: strike d<sub>1</sub>, d<sub>2</sub>. Keep rows and columns 3, 4: [K] = EI/L³[12, −6L; −6L, 4L²], [K<sub>G</sub>] = (1/30L)[36, −3L; −3L, 4L²].", "Node 1 fixed: buang d<sub>1</sub>, d<sub>2</sub>. Kekalkan baris dan lajur 3, 4: [K] = EI/L³[12, −6L; −6L, 4L²], [K<sub>G</sub>] = (1/30L)[36, −3L; −3L, 4L²]."); },
            function(P){ var e=ff1(P); return bi("Expand (K<sub>11</sub> − PG<sub>11</sub>)(K<sub>22</sub> − PG<sub>22</sub>) − (K<sub>12</sub> − PG<sub>12</sub>)² = 0: aP² + bP + c = 0 with a = "+G(e[2],4)+", b = "+G(e[3],5)+", c = "+G(e[4],5)+". Exact: K = 2.",
                                                 "Kembangkan (K<sub>11</sub> − PG<sub>11</sub>)(K<sub>22</sub> − PG<sub>22</sub>) − (K<sub>12</sub> − PG<sub>12</sub>)² = 0: aP² + bP + c = 0 dengan a = "+G(e[2],4)+", b = "+G(e[3],5)+", c = "+G(e[4],5)+". Tepat: K = 2."); }],
    solution: function(P){ var EI=P.E*P.I, L=P.L, e=ff1(P), Pe=PI2*EI/(4*L*L);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">[K] = ["+fmt(12*EI/(L*L*L),1)+", "+fmt(-6*EI/(L*L),1)+"; "+fmt(-6*EI/(L*L),1)+", "+fmt(4*EI/L,1)+"]<br>[K<sub>G</sub>] = ["+fmt(36/(30*L),4)+", −0.1000; −0.1000, "+fmt(4*L/30,4)+"]<br>"
        +G(e[2],4)+" P² "+(e[3]<0?"− ":"+ ")+G(Math.abs(e[3]),6)+" P + "+G(e[4],6)+" = 0<br>P<sub>1</sub> = "+fmt(e[0],1)+" kN, P<sub>2</sub> = "+fmt(e[1],1)+" kN<br>P<sub>cr</sub> = π²EI/(2L)² = "+fmt(Pe,1)+" kN; "+bi("one element is ","satu element ialah ")+fmt(100*(e[0]/Pe-1),2)+"% "+bi("high","terlalu tinggi")+"</p>"; }
  });
  EX.define("b3", {
    gen: function(r){ return {E:200e6, I:pick(r,[2.0e-5,5.0e-5,8.0e-5,1.2e-4]), L:pick(r,[4,5,6,8,10])}; },
    text: function(P){ return bi("A column "+N(P.L)+" m long, EI = "+N(fmt(P.E*P.I,0))+" kN m², is fixed at both ends and modelled with TWO equal beam elements, as in Exercise 5.2. Only w<sub>2</sub> and θ<sub>2</sub> at mid-height are free. Find the two buckling loads and the exact critical load.",
                                   "Sebatang tiang sepanjang "+N(P.L)+" m, EI = "+N(fmt(P.E*P.I,0))+" kN m², adalah fixed pada kedua-dua hujung dan dimodelkan dengan DUA beam element yang sama, seperti dalam Exercise 5.2. Hanya w<sub>2</sub> dan θ<sub>2</sub> di tengah ketinggian yang bebas. Cari dua buckling load dan critical load tepat."); },
    fields: [{id:"P1", label:["P<sub>1</sub> (FE)","P<sub>1</sub> (FE)"], unit:"kN", fn:function(P){ var Le=P.L/2; return 10*P.E*P.I/(Le*Le); }, rtol:0.006},
             {id:"P2", label:["P<sub>2</sub> (FE)","P<sub>2</sub> (FE)"], unit:"kN", fn:function(P){ var Le=P.L/2; return 30*P.E*P.I/(Le*Le); }, rtol:0.006},
             {id:"Pe", label:["P<sub>cr</sub> exact","P<sub>cr</sub> tepat"], unit:"kN", fn:function(P){ return 4*PI2*P.E*P.I/(P.L*P.L); }, rtol:0.006}],
    hints: [function(P){ return bi("Node 2 collects from both elements: K<sub>33</sub> = 24EI/L<sub>e</sub>³, K<sub>44</sub> = 8EI/L<sub>e</sub>, K<sub>34</sub> = 0; K<sub>G33</sub> = 72/(30L<sub>e</sub>), K<sub>G44</sub> = 8L<sub>e</sub>/30, K<sub>G34</sub> = 0, with L<sub>e</sub> = L/2.", "Node 2 mengumpul daripada kedua-dua element: K<sub>33</sub> = 24EI/L<sub>e</sub>³, K<sub>44</sub> = 8EI/L<sub>e</sub>, K<sub>34</sub> = 0; K<sub>G33</sub> = 72/(30L<sub>e</sub>), K<sub>G44</sub> = 8L<sub>e</sub>/30, K<sub>G34</sub> = 0, dengan L<sub>e</sub> = L/2."); },
            function(P){ return bi("Both matrices are diagonal, so each load is a ratio: P = K<sub>33</sub>/K<sub>G33</sub> = 10EI/L<sub>e</sub>² and K<sub>44</sub>/K<sub>G44</sub> = 30EI/L<sub>e</sub>². Exact: effective length factor K = 0.5, P<sub>cr</sub> = 4π²EI/L².", "Kedua-dua matrix pepenjuru, jadi setiap load ialah nisbah: P = K<sub>33</sub>/K<sub>G33</sub> = 10EI/L<sub>e</sub>² dan K<sub>44</sub>/K<sub>G44</sub> = 30EI/L<sub>e</sub>². Tepat: effective length factor K = 0.5, P<sub>cr</sub> = 4π²EI/L²."); }],
    solution: function(P){ var EI=P.E*P.I, Le=P.L/2, p1=10*EI/(Le*Le), p2=30*EI/(Le*Le), pe=4*PI2*EI/(P.L*P.L);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">L<sub>e</sub> = "+fmt(Le,2)+" m<br>K<sub>33</sub> = "+fmt(24*EI/(Le*Le*Le),1)+", K<sub>G33</sub> = "+fmt(72/(30*Le),4)+" → P<sub>1</sub> = "+fmt(p1,1)+" kN<br>K<sub>44</sub> = "+fmt(8*EI/Le,1)+", K<sub>G44</sub> = "+fmt(8*Le/30,4)+" → P<sub>2</sub> = "+fmt(p2,1)+" kN<br>P<sub>cr</sub> = 4π²EI/L² = "+fmt(pe,1)+" kN; FE "+fmt(100*(p1/pe-1),2)+"% "+bi("high","terlalu tinggi")+"</p>"; }
  });
  EX.define("b4", {
    gen: function(r){ var L1 = pick(r,[1.5,2,2.5,3]), L2; do { L2 = pick(r,[1.5,2,2.5,3,4]); } while (L2 === L1); return {EI:pick(r,[10000,16000,20000,26666.7]), L1:L1, L2:L2}; },
    text: function(P){ return bi("Two beam elements of lengths L<sub>1</sub> = "+N(P.L1)+" m and L<sub>2</sub> = "+N(P.L2)+" m (EI = "+N(P.EI)+" kN m²) meet at node 2, whose dofs are D<sub>3</sub> = w<sub>2</sub> and D<sub>4</sub> = θ<sub>2</sub>. Give the assembled entries K<sub>44</sub>, K<sub>34</sub>, K<sub>G33</sub> and K<sub>G44</sub>.",
                                   "Dua beam element dengan panjang L<sub>1</sub> = "+N(P.L1)+" m dan L<sub>2</sub> = "+N(P.L2)+" m (EI = "+N(P.EI)+" kN m²) bertemu di node 2, yang dof-nya D<sub>3</sub> = w<sub>2</sub> dan D<sub>4</sub> = θ<sub>2</sub>. Beri entri ter-assemble K<sub>44</sub>, K<sub>34</sub>, K<sub>G33</sub> dan K<sub>G44</sub>."); },
    fields: [{id:"K44", label:["K<sub>44</sub>","K<sub>44</sub>"], unit:"kN m", fn:function(P){ return 4*P.EI/P.L1 + 4*P.EI/P.L2; }, rtol:0.006},
             {id:"K34", label:["K<sub>34</sub>","K<sub>34</sub>"], unit:"kN", fn:function(P){ return -6*P.EI/(P.L1*P.L1) + 6*P.EI/(P.L2*P.L2); }, rtol:0.006, atol:0.5},
             {id:"G33", label:["K<sub>G33</sub>","K<sub>G33</sub>"], unit:"m⁻¹", fn:function(P){ return 36/(30*P.L1) + 36/(30*P.L2); }, rtol:0.006},
             {id:"G44", label:["K<sub>G44</sub>","K<sub>G44</sub>"], unit:"m", fn:function(P){ return 4*P.L1/30 + 4*P.L2/30; }, rtol:0.006}],
    hints: [function(P){ return bi("Node 2 is the second node of element 1 (its local dofs 3, 4) and the first node of element 2 (local dofs 1, 2): K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub>, K<sub>34</sub> = k<sup>1</sup><sub>34</sub> + k<sup>2</sup><sub>12</sub>, K<sub>44</sub> = k<sup>1</sup><sub>44</sub> + k<sup>2</sup><sub>22</sub>.", "Node 2 ialah node kedua element 1 (dof tempatan 3, 4) dan node pertama element 2 (dof tempatan 1, 2): K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub>, K<sub>34</sub> = k<sup>1</sup><sub>34</sub> + k<sup>2</sup><sub>12</sub>, K<sub>44</sub> = k<sup>1</sup><sub>44</sub> + k<sup>2</sup><sub>22</sub>."); },
            function(P){ return bi("k<sub>34</sub> = −6EI/L², k<sub>12</sub> = +6EI/L², k<sub>22</sub> = k<sub>44</sub> = 4EI/L; k<sub>G11</sub> = k<sub>G33</sub> = 36/(30L), k<sub>G22</sub> = k<sub>G44</sub> = 4L/30. Unequal lengths: K<sub>34</sub> no longer cancels.", "k<sub>34</sub> = −6EI/L², k<sub>12</sub> = +6EI/L², k<sub>22</sub> = k<sub>44</sub> = 4EI/L; k<sub>G11</sub> = k<sub>G33</sub> = 36/(30L), k<sub>G22</sub> = k<sub>G44</sub> = 4L/30. Panjang tidak sama: K<sub>34</sub> tidak lagi terbatal."); }],
    solution: function(P){ var a=4*P.EI/P.L1, b=4*P.EI/P.L2, c=-6*P.EI/(P.L1*P.L1), d=6*P.EI/(P.L2*P.L2);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">K<sub>44</sub> = "+fmt(a,1)+" + "+fmt(b,1)+" = "+fmt(a+b,1)+" kN m<br>K<sub>34</sub> = "+fmt(c,1)+" + "+fmt(d,1)+" = "+fmt(c+d,1)+" kN<br>K<sub>G33</sub> = "+fmt(36/(30*P.L1),4)+" + "+fmt(36/(30*P.L2),4)+" = "+fmt(36/(30*P.L1)+36/(30*P.L2),4)+" m⁻¹<br>K<sub>G44</sub> = "+fmt(4*P.L1/30,4)+" + "+fmt(4*P.L2/30,4)+" = "+fmt(4*P.L1/30+4*P.L2/30,4)+" m</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Euler’s critical load and the effective length", "Critical load Euler dan effective length"), 3),
    ("b2", ("A fixed–free column of one element, by hand", "Tiang fixed–free satu element, secara tangan"), 4),
    ("b3", ("A fixed–fixed column of two elements", "Tiang fixed–fixed dua element"), 4),
    ("b4", ("Assembling [K] and [K<sub>G</sub>] at a node", "Meng-assemble [K] dan [K<sub>G</sub>] pada satu node"), 4),
]

LAB_TASKS = [
    ("we52", ("Tab 1: Press Worked Example 5.2 (pinned–pinned, two elements of 2 m). Read the reduced [K] and [K<sub>G</sub>], the four buckling loads and the vector {d} of mode 1.",
              "Tab 1: Tekan Worked Example 5.2 (pinned–pinned, dua element 2 m). Baca [K] dan [K<sub>G</sub>] reduced, empat buckling load dan vector {d} bagi mode 1."),
             ("detected when the Worked Example 5.2 button is pressed", "dikesan apabila butang Worked Example 5.2 ditekan")),
    ("euler", ("Tab 1: Take 8 elements and go through the four supports. Compare P<sub>1</sub> with Euler’s π²EI/(KL)²: which effective length factor K does each case give?",
               "Tab 1: Ambil 8 element dan lalui keempat-empat support. Bandingkan P<sub>1</sub> dengan π²EI/(KL)² Euler: effective length factor K yang manakah diberi oleh setiap kes?"),
              ("detected when all four support cases have been shown with 8 elements and the worked example’s E, I and L", "dikesan apabila keempat-empat kes support telah ditunjukkan dengan 8 element dan E, I serta L dalam Worked Example 5.2")),
    ("amplify", ("Tab 2: Put a small lateral load q on the column and raise P from 0 towards P<sub>cr</sub>. When has the deflection doubled? Push P to 0.95 P<sub>cr</sub> or more: what happens to w and to det([K] − P[K<sub>G</sub>])?",
                 "Tab 2: Letakkan lateral load q yang kecil pada tiang dan naikkan P dari 0 ke arah P<sub>cr</sub>. Bilakah deflection menjadi dua kali ganda? Tolak P hingga 0.95 P<sub>cr</sub> atau lebih: apa yang berlaku kepada w dan det([K] − P[K<sub>G</sub>])?"),
                ("detected when P/P<sub>cr</sub> is set to at least 0.95 and below 1", "dikesan apabila P/P<sub>cr</sub> ditetapkan sekurang-kurangnya 0.95 dan di bawah 1")),
    ("conv", ("Tab 3: Read the slope of the error of P<sub>1</sub> for the four columns. Is the FE load ever below the exact one? Then choose mode 4: how many elements does the pinned–pinned column need to be within 1%?",
              "Tab 3: Baca slope ralat P<sub>1</sub> bagi empat tiang itu. Adakah load FE pernah di bawah nilai tepat? Kemudian pilih mode 4: berapa element yang diperlukan oleh tiang pinned–pinned untuk berada dalam lingkungan 1%?"),
             ("detected when mode 4 is chosen", "dikesan apabila mode 4 dipilih")),
]

GLOSSARY = [
    ("eigenproblem", "A homogeneous problem ([A] − λ[B]){d} = 0 whose non-trivial solutions exist only for special values λ; buckling and free vibration are the two of this course.", "Masalah homogen ([A] − λ[B]){d} = 0 yang penyelesaian non-trivial-nya hanya wujud bagi nilai λ yang khusus; buckling dan free vibration ialah dua daripadanya dalam kursus ini."),
    ("eigenvalue · eigenvector", "The special value λ (here the buckling load P) and the matching vector {d} (here the buckling mode).", "Nilai khusus λ (di sini buckling load P) dan vector {d} yang sepadan (di sini buckling mode)."),
    ("“ungoverned by the loads”", "The text’s phrase for deformation that exists with {R} = {0}: its size is not set by any load.", "Frasa teks bagi deformation yang wujud dengan {R} = {0}: saiznya tidak ditetapkan oleh sebarang load."),
    ("trivial solution", "{d} = {0}: no deformation; always a solution of a homogeneous system.", "{d} = {0}: tiada deformation; sentiasa penyelesaian bagi sistem homogen."),
    ("non-trivial solution", "{d} ≠ {0}; exists only when |[A] − λ[B]| = 0.", "{d} ≠ {0}; hanya wujud apabila |[A] − λ[B]| = 0."),
    ("characteristic polynomial", "The polynomial in λ from expanding |[A] − λ[B]|, (5.3)–(5.4); its n roots are the eigenvalues.", "Polynomial dalam λ daripada pengembangan |[A] − λ[B]|, (5.3)–(5.4); n puncanya ialah eigenvalue."),
    ("buckling", "Sudden sideways deformation of a member under compression, away from the plane in which the load acts.", "Deformation ke tepi yang mendadak bagi member di bawah compression, menjauhi satah tempat load bertindak."),
    ("buckling (critical) load P<sub>cr</sub>", "The lowest compressive load at which a bent equilibrium shape exists; the smallest root of |[K] − P[K<sub>G</sub>]| = 0.", "Compressive load terendah yang padanya bentuk equilibrium melentur wujud; punca terkecil |[K] − P[K<sub>G</sub>]| = 0."),
    ("buckling mode", "The shape {D} that goes with a buckling load, defined up to a factor; one dof is set to 1.", "Bentuk {D} yang sepadan dengan buckling load, ditakrifkan sehingga satu faktor; satu dof ditetapkan kepada 1."),
    ("beam-column", "A member carrying bending and axial load together; its ODE is EI d⁴w/dx⁴ + P d²w/dx² = q, (5.70).", "Member yang membawa bending dan axial load bersama; ODE-nya ialah EI d⁴w/dx⁴ + P d²w/dx² = q, (5.70)."),
    ("stress (geometric) stiffness matrix [k<sub>G</sub>]", "∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx = (1/30L)[36 3L −36 3L; …], (5.82); it carries no EI, and P[k<sub>G</sub>] is subtracted from [k].", "∫ (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx = (1/30L)[36 3L −36 3L; …], (5.82); ia tidak mengandungi EI, dan P[k<sub>G</sub>] ditolak daripada [k]."),
    ("([K] − P[K<sub>G</sub>]){D} = 0", "The buckling eigenproblem of the assembled, supported structure; the text prints a plus sign, a slip.", "Eigenproblem buckling bagi struktur yang di-assemble dan disokong; teks mencetak tanda positif, satu kesilapan."),
    ("Euler load", "π²EI/L² for a pinned column; in general π²EI/(KL)².", "π²EI/L² bagi tiang pinned; secara umum π²EI/(KL)²."),
    ("effective length L<sub>eff</sub> = KL", "The length of the pinned column with the same critical load; the distance between inflection points of the mode.", "Panjang tiang pinned yang mempunyai critical load yang sama; jarak antara inflection point mode."),
    ("effective length factor K", "1 pinned–pinned, 2 fixed–free, 0.699 fixed–pinned (0.7 in design), 0.5 fixed–fixed.", "1 pinned–pinned, 2 fixed–free, 0.699 fixed–pinned (0.7 dalam reka bentuk), 0.5 fixed–fixed."),
    ("inflection point", "A point of zero curvature, M = EI d²w/dx² = 0; a buckled shape can be cut there and pinned without change.", "Titik dengan curvature sifar, M = EI d²w/dx² = 0; bentuk yang buckle boleh dipotong di situ dan di-pin tanpa perubahan."),
    ("antisymmetric mode", "A mode odd about mid-height, so the mid-height deflection is zero (modes 2 and 4 of Worked Example 5.2).", "Mode yang ganjil tentang tengah ketinggian, jadi deflection di tengah ketinggian sifar (mode 2 dan 4 dalam Worked Example 5.2)."),
    ("upper bound", "The finite element buckling loads are never below the exact ones: an assumed shape makes the model stiffer.", "Buckling load finite element tidak pernah di bawah nilai tepat: bentuk andaian menjadikan model lebih kaku."),
    ("amplification factor 1/(1 − P/P<sub>cr</sub>)", "How much an axial compression magnifies the lateral deflection of a column carrying a small lateral load.", "Berapa banyak axial compression membesarkan deflection sisi tiang yang membawa lateral load kecil."),
    ("slenderness", "L<sub>eff</sub>/r with r = √(I/A); slender columns buckle elastically, stocky ones yield first.", "L<sub>eff</sub>/r dengan r = √(I/A); tiang langsing buckle secara elastik, tiang stocky yield dahulu."),
    ("eig([K],[K<sub>G</sub>])", "MATLAB call that solves [K]{d} = P[K<sub>G</sub>]{d}; the course code uses numpy for the same.", "Arahan MATLAB yang menyelesaikan [K]{d} = P[K<sub>G</sub>]{d}; kod kursus menggunakan numpy untuk perkara yang sama."),
]


def short_notes(A):
    return (
        "<h3>§1 " + B("Eigenproblem", "Eigenproblem") + "</h3>" + A.eq("k_eig", "(5.1)", 0.4) + A.eq("k_trivial", "(5.2)", 0.34)
        + LI([("Buckling: [A] = [K], [B] = [K<sub>G</sub>], λ = P. One dof of each mode set to 1. The text’s “+” is a slip.", "Buckling: [A] = [K], [B] = [K<sub>G</sub>], λ = P. Satu dof bagi setiap mode ditetapkan kepada 1. “+” dalam teks ialah kesilapan.")])
        + "<h3>§2 " + B("ODE", "ODE") + "</h3>" + A.eq("k_equil_m", "(5.67)", 0.36) + A.eq("k_ode", "(5.70)", 0.5) + A.eq("k_ode0", "(5.71)", 0.5)
        + LI([("Pinned column: sin kL = 0, k² = P/EI → P<sub>n</sub> = n²π²EI/L².", "Tiang pinned: sin kL = 0, k² = P/EI → P<sub>n</sub> = n²π²EI/L².")])
        + "<h3>§3 [k], [k<sub>G</sub>]</h3>" + A.eq("k_ibpP", None, 0.36) + A.eq("k_eig_el", "(5.76)", 0.5) + A.eq("k_kG", "(5.82)", 0.42)
        + "<h3>§4 " + B("Eigenvalues", "Eigenvalue") + "</h3>" + A.eq("k_eigK", "(5.84)", 0.42)
        + LI([("One pinned–pinned element: 12EI/L², 60EI/L² (+21.6%, +52.0%). Lateral load: w/w<sub>0</sub> ≈ 1/(1 − P/P<sub>cr</sub>).", "Satu element pinned–pinned: 12EI/L², 60EI/L² (+21.6%, +52.0%). Lateral load: w/w<sub>0</sub> ≈ 1/(1 − P/P<sub>cr</sub>).")])
        + "<h3>§5 Worked Example 5.2</h3>"
        + P("EI = 26 666.7 kN m², L = 4 m, 2 elements, D<sub>1</sub> = D<sub>5</sub> = 0 → P = 16 573.1, 80 000, 214 538, 400 000 kN; P<sub>cr</sub> = π²EI/L² = 16 449.3 kN (+0.75%). Mode 1 {D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>} = {1, 1.2757, 0, −1}.",
            "EI = 26 666.7 kN m², L = 4 m, 2 element, D<sub>1</sub> = D<sub>5</sub> = 0 → P = 16 573.1, 80 000, 214 538, 400 000 kN; P<sub>cr</sub> = π²EI/L² = 16 449.3 kN (+0.75%). Mode 1 {D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>} = {1, 1.2757, 0, −1}.")
        + "<h3>§6 Euler</h3>" + A.eq("k_euler", None, 0.45)
        + LI([("K = 1, 2, 0.699, 0.5. FE loads from above, error ∝ h⁴ (÷16 per halving).", "K = 1, 2, 0.699, 0.5. Load FE dari atas, ralat ∝ h⁴ (÷16 setiap kali dibahagi dua).")])
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan berkotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("Derive the statement", "Terbitkan pernyataan") + '</td><td>' + B("The buckling ODE (Exercise 5.1, printed without its EI); wanted: ([k] − P[k<sub>G</sub>]){d} = 0 and why the determinant is set to zero.", "ODE buckling (Exercise 5.1, yang dicetak tanpa EI); dikehendaki: ([k] − P[k<sub>G</sub>]){d} = 0 dan mengapa determinant ditetapkan sifar.") + '</td><td>' + B("Residual, weight N<sub>i</sub>, IBP twice and once, name [k] and [k<sub>G</sub>], trivial against non-trivial. Trap: +P after the single integration by parts.", "Residual, weight N<sub>i</sub>, IBP dua kali dan sekali, namakan [k] dan [k<sub>G</sub>], trivial berbanding non-trivial. Perangkap: +P selepas integration by parts sekali.") + '</td></tr>'
    + '<tr><td>' + B("A small eigenproblem by hand", "Eigenproblem kecil secara tangan") + '</td><td>' + B("One or two elements, given or derived [k] and [k<sub>G</sub>] (Exercise 5.2); wanted: the buckling loads and modes.", "Satu atau dua element, [k] dan [k<sub>G</sub>] diberi atau diterbitkan (Exercise 5.2); dikehendaki: buckling load dan mode.") + '</td><td>' + B("Strike the held dofs, write the 2 × 2 determinant, solve the quadratic, back-substitute with one dof = 1. Trap: the factor 1/(30L) forgotten, or a free dof struck.", "Buang dof yang ditahan, tulis determinant 2 × 2, selesaikan kuadratik, gantikan semula dengan satu dof = 1. Perangkap: faktor 1/(30L) terlupa, atau dof bebas dibuang.") + '</td></tr>'
    + '<tr><td>' + B("Assemble, interpret, compare", "Assemble, tafsir, bandingkan") + '</td><td>' + B("A column of two or more elements (Worked Example 5.2) with computer output; wanted: [K<sub>G</sub>], the reduced problem, P<sub>cr</sub> against Euler, the modes.", "Tiang dua atau lebih element (Worked Example 5.2) dengan output komputer; dikehendaki: [K<sub>G</sub>], reduced problem, P<sub>cr</sub> berbanding Euler, mode.") + '</td><td>' + B("Assemble by D<sub>2n−1</sub>, D<sub>2n</sub>; check the output (antisymmetric modes, the upper bound); K and L<sub>eff</sub>. Trap: an FE load below Euler accepted without question.", "Assemble mengikut D<sub>2n−1</sub>, D<sub>2n</sub>; semak output (mode antisimetri, upper bound); K dan L<sub>eff</sub>. Perangkap: load FE di bawah Euler diterima tanpa soal.") + '</td></tr></table></div>'
    + P("Units follow the text: kN and m, so EI is in kN m², P in kN and [k<sub>G</sub>] entries in m<sup>−1</sup>, m or dimensionless. P is positive in compression.", "Unit mengikut teks: kN dan m, jadi EI dalam kN m², P dalam kN dan entri [k<sub>G</sub>] dalam m<sup>−1</sup>, m atau tanpa dimensi. P positif dalam compression.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: Worked Example 5.2 in exam form ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · Worked Example 5.2: a pinned column of two elements", "Contoh 1 · Worked Example 5.2: tiang pinned dua element") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> assemble [K<sub>G</sub>], reduce, interpret the eigenvalues, compare with Euler</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §5.5.4, Worked Example 5.2</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel column 4 m long with a 0.2 m square section (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>) is pinned at both ends and modelled with two beam elements of 2 m (Fig. 5.6), node 1 at the top. '
         '(a) Write the element stress stiffness matrix and assemble the global [K<sub>G</sub>]. (b) Impose the supports and write the reduced eigenproblem. (c) A computer gives P = 16 573.1, 80 000, 214 538 and 400 000 kN; '
         'verify P<sub>2</sub> by hand and explain why it is exact for this mesh. (d) Compare P<sub>1</sub> with Euler and comment on the column.</div>')
    body = (head + q + A.fig("fig_we52", "The column of Example 1 (text Fig. 5.6).", "Tiang bagi Contoh 1 (teks Rajah 5.6).", 380)
            + PIC("Pinned ends hold the deflections at nodes 1 and 3 but let the column rotate, so four dofs remain: the two end rotations, and the deflection and rotation at mid-height. Four dofs give four buckling loads. The lowest should be close to Euler’s π²EI/L² and a little above it, since an assumed shape is stiffer than the real one.",
                  "Hujung pinned menahan deflection pada node 1 dan 3 tetapi membenarkan tiang berputar, jadi empat dof tinggal: dua rotation hujung, serta deflection dan rotation di tengah ketinggian. Empat dof memberi empat buckling load. Yang terendah sepatutnya hampir dengan π²EI/L² Euler dan sedikit di atasnya, kerana bentuk andaian lebih kaku daripada bentuk sebenar.")
            + PLAN("I = 0.2⁴/12 → [k], [k<sub>G</sub>] with L<sub>e</sub> = 2 → assemble (dofs 1–4, 3–6) → strike D<sub>1</sub>, D<sub>5</sub> → (5.88) → check P<sub>2</sub> with mode {1, 0, −1, 1} → Euler.")
            + XSTEP(1, "(a) Data and element matrices", "(a) Data dan matrix element", 4, A.eq("k_we_data") + A.eq("k_kG", "(5.82)") + A.eq("k_we_kG", "(5.85)")
                    + P("[k] is the beam matrix of Week 3, (5.55) = 10⁴ × [4 4 −4 4; 4 5.33 −4 2.67; …].", "[k] ialah matrix beam Minggu 3, (5.55) = 10⁴ × [4 4 −4 4; 4 5.33 −4 2.67; …]."))
            + XSTEP(2, "(a) Assembly", "(a) Assembly", 4, P("Element 1 occupies D<sub>1</sub>–D<sub>4</sub>, element 2 D<sub>3</sub>–D<sub>6</sub>; the 2 × 2 block of node 2 receives both:", "Element 1 menduduki D<sub>1</sub>–D<sub>4</sub>, element 2 D<sub>3</sub>–D<sub>6</sub>; blok 2 × 2 node 2 menerima kedua-duanya:") + A.eq("k_we_KG", "(5.86)")
                    + CHK(B("[K<sub>G</sub>] times the rigid translation {1, 0, 1, 0, 1, 0} is zero, row by row: row 3 gives −0.600 + 1.200 − 0.600 = 0.", "[K<sub>G</sub>] didarab dengan rigid translation {1, 0, 1, 0, 1, 0} adalah sifar, baris demi baris: baris 3 memberi −0.600 + 1.200 − 0.600 = 0.")))
            + XSTEP(3, "(b) Supports and the reduced eigenproblem", "(b) Support dan reduced eigenproblem", 4, P("D<sub>1</sub> = D<sub>5</sub> = 0: strike rows and columns 1 and 5 of [K] and [K<sub>G</sub>]:", "D<sub>1</sub> = D<sub>5</sub> = 0: buang baris dan lajur 1 dan 5 daripada [K] dan [K<sub>G</sub>]:") + A.eq("k_we_red", "(5.88)")
                    + P("The sign is minus: the text’s (5.87)–(5.88) print a plus, a slip that would make every load a tension.", "Tandanya negatif: (5.87)–(5.88) dalam teks mencetak positif, satu kesilapan yang akan menjadikan setiap load sebagai tension."))
            + XSTEP(4, "(c) P<sub>2</sub> by hand", "(c) P<sub>2</sub> secara tangan", 4, P("Mode 2 is antisymmetric: θ<sub>1</sub> = θ<sub>3</sub>, θ<sub>2</sub> = −θ<sub>1</sub> and w<sub>2</sub> = 0, i.e. {D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>} = {1, 0, −1, 1}. Row 1 of (5.88) then gives", "Mode 2 antisimetri: θ<sub>1</sub> = θ<sub>3</sub>, θ<sub>2</sub> = −θ<sub>1</sub> dan w<sub>2</sub> = 0, iaitu {D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>} = {1, 0, −1, 1}. Baris 1 dalam (5.88) kemudian memberi")
                    + A.eq("x1_row1") + A.eq("k_we_anti")
                    + CHK(B("rows 2 to 4 are satisfied by the same P and mode; the computer’s P<sub>2</sub> = 80 000.0 kN agrees.", "baris 2 hingga 4 dipenuhi oleh P dan mode yang sama; P<sub>2</sub> = 80 000.0 kN daripada komputer bersetuju.")))
            + XSTEP(5, "(d) Euler and the column", "(d) Euler dan tiang", 4, A.eq("k_we_euler") + A.eq("x1_check")
                    + ANS("P<sub>cr</sub> = 16 573.1 kN by two elements, 0.75% above Euler’s 16 449.3 kN; mode 1 {D<sub>2</sub>, D<sub>3</sub>, D<sub>4</sub>, D<sub>6</sub>} = {1, 1.2757, 0, −1}, a single symmetric bow."))
            + INTERP("Two elements already approach the critical load closely from above, as they must. P<sub>2</sub> = 12EI/L<sub>e</sub>² is exact for this mesh, so it can be found without a computer, but it is not the exact second load: against 65 797 kN it is 21.6% high, and P<sub>3</sub>, P<sub>4</sub> are worse (Table 5.3). "
                     "The column itself is stocky: L/r = 4/√(I/A) = 69 and P<sub>cr</sub>/A = 411 MPa, above the yield stress of ordinary structural steel. It would squash, not buckle; the elastic critical load is an upper limit that design codes then reduce.",
                     "Dua element sudah menghampiri critical load dengan rapat dari atas, seperti yang sepatutnya. P<sub>2</sub> = 12EI/L<sub>e</sub>² tepat bagi mesh ini, jadi ia boleh dicari tanpa komputer, tetapi ia bukan load kedua yang tepat: berbanding 65 797 kN ia 21.6% terlalu tinggi, dan P<sub>3</sub>, P<sub>4</sub> lebih teruk (Jadual 5.3). "
                     "Tiang ini sendiri stocky: L/r = 4/√(I/A) = 69 dan P<sub>cr</sub>/A = 411 MPa, melebihi yield stress keluli struktur biasa. Ia akan remuk, bukan buckle; elastic critical load ialah had atas yang kemudian dikurangkan oleh kod reka bentuk.")
            + SCHEME([("I, [k<sub>G</sub>] of one element with numbers", "I, [k<sub>G</sub>] satu element dengan nombor", 4), ("[K<sub>G</sub>] assembled with the node-2 sums", "[K<sub>G</sub>] di-assemble dengan jumlah node 2", 4), ("Held dofs, reduced (5.88) with the right sign", "Dof yang ditahan, (5.88) reduced dengan tanda yang betul", 4),
                      ("P<sub>2</sub> from the antisymmetric mode", "P<sub>2</sub> daripada mode antisimetri", 4), ("Euler, error and comment", "Euler, ralat dan ulasan", 4)], 20))
    X.append(("y1", "Worked Example 5.2 in exam form", "Worked Example 5.2 dalam bentuk peperiksaan", body))

    # ---- Example 2: fixed-free column, one element by hand ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · A fixed–free column: a 2 × 2 eigenproblem by hand", "Contoh 2 · Tiang fixed–free: eigenproblem 2 × 2 secara tangan") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> one element, determinant, quadratic, mode, Euler, convergence</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §5.5, in the style of Exercise 5.2, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel column 5 m long carries a roof load at its free top and is fixed at its base (node 1). E = 200 × 10<sup>6</sup> kN m<sup>−2</sup> and I = 8.0 × 10<sup>−5</sup> m⁴ about the weaker axis. '
         'Using ONE beam element, (a) state the held and free dofs and write the reduced [K] and [K<sub>G</sub>]; (b) find both buckling loads; (c) find the first buckling mode; (d) compare with the exact solution and comment, given that 2 and 4 elements give P<sub>1</sub> = 1579.9 and 1579.2 kN.</div>')
    body = (head + q
            + PIC("A column fixed at the base and free at the top is a flagpole: it buckles as a quarter of a sine wave, half of a pinned column of length 2L, so K = 2 and P<sub>cr</sub> = π²EI/(4L²). Only two dofs survive the fixed base, so the problem is a 2 × 2 determinant, a quadratic in P that can be solved by hand.",
                  "Tiang yang fixed pada tapak dan bebas di atas ialah tiang bendera: ia buckle sebagai suku gelombang sine, separuh daripada tiang pinned sepanjang 2L, jadi K = 2 dan P<sub>cr</sub> = π²EI/(4L²). Hanya dua dof yang tinggal selepas tapak fixed, jadi masalahnya ialah determinant 2 × 2, iaitu kuadratik dalam P yang boleh diselesaikan secara tangan.")
            + PLAN("Strike d<sub>1</sub>, d<sub>2</sub> → 2 × 2 [K], [K<sub>G</sub>] → |[K] − P[K<sub>G</sub>]| = 0 → quadratic → P<sub>1</sub>, P<sub>2</sub> → mode with w<sub>2</sub> = 1 → Euler, K = 2 → mesh study.")
            + XSTEP(1, "(a) Dofs and reduced matrices", "(a) Dof dan reduced matrix", 5, A.eq("x2_data") + A.eq("x2_held") + A.eq("x2_red")
                    + P("Rows and columns 3 and 4 of (5.77) and (5.82): EI/L³ = 128, so 12EI/L³ = 1536 kN m<sup>−1</sup>, 6EI/L² = 3840 kN and 4EI/L = 12 800 kN m; 36/(30L) = 0.240 m<sup>−1</sup>, 3L/(30L) = 0.100 and 4L/30 = 0.667 m.",
                        "Baris dan lajur 3 dan 4 daripada (5.77) dan (5.82): EI/L³ = 128, jadi 12EI/L³ = 1536 kN m<sup>−1</sup>, 6EI/L² = 3840 kN dan 4EI/L = 12 800 kN m; 36/(30L) = 0.240 m<sup>−1</sup>, 3L/(30L) = 0.100 dan 4L/30 = 0.667 m."))
            + XSTEP(2, "(b) The determinant and its roots", "(b) Determinant dan punca-puncanya", 5, A.eq("x2_det") + A.eq("x2_P")
                    + CHK(B("product of the roots = 1591.0 × 20 595.7 = 3.2768 × 10<sup>7</sup> and their sum = 22 186.7, the coefficients of the quadratic.", "hasil darab root = 1591.0 × 20 595.7 = 3.2768 × 10<sup>7</sup> dan hasil tambahnya = 22 186.7, iaitu coefficient persamaan kuadratik itu.")))
            + XSTEP(3, "(c) The first mode", "(c) Mode pertama", 4, A.eq("x2_mode")
                    + P("The top moves 1 and rotates 0.3136 rad per metre of sway, the shape of a bow bending one way along the whole height; step 4 compares it with the exact flagpole shape w = 1 − cos(πx/2L).", "Bahagian atas bergerak 1 dan berputar 0.3136 rad per meter sway, iaitu bentuk lengkungan yang melentur ke satu arah sepanjang ketinggian; langkah 4 membandingkannya dengan bentuk tepat tiang bendera w = 1 − cos(πx/2L)."))
            + XSTEP(4, "(d) Exact solution and convergence", "(d) Penyelesaian tepat dan convergence", 6, A.eq("x2_exact") + A.eq("x2_mesh")
                    + ANS("One element: P<sub>1</sub> = 1591.0 kN (0.75% above π²EI/(2L)² = 1579.1 kN), P<sub>2</sub> = 20 595.7 kN; mode {w<sub>2</sub>, θ<sub>2</sub>} = {1, 0.3136 m<sup>−1</sup>}."))
            + INTERP("A single cubic is an excellent guess for the quarter sine wave of a flagpole, which is why one element is within 0.75% and its top rotation within 0.2% of exact. The second load is a different matter: 20 596 kN against 14 212 kN, 45% high, because the second mode has an inflection point inside the column that one cubic cannot place. "
                     "The mesh study shows both converging from above. In design, the fixed–free column is the weakest of the four: with K = 2 it carries a quarter of the load of the same column pinned at both ends.",
                     "Satu cubic ialah guess yang sangat baik bagi suku gelombang sine tiang bendera, sebab itulah satu element berada dalam lingkungan 0.75% dan rotation atasnya dalam lingkungan 0.2% daripada nilai tepat. Load kedua berbeza: 20 596 kN berbanding 14 212 kN, 45% terlalu tinggi, kerana mode kedua mempunyai inflection point di dalam tiang yang tidak dapat diletakkan oleh satu cubic. "
                     "Kajian mesh menunjukkan kedua-duanya converge dari atas. Dalam reka bentuk, tiang fixed–free ialah yang paling lemah antara keempat-empatnya: dengan K = 2 ia membawa satu perempat load tiang yang sama jika pinned pada kedua-dua hujung.")
            + SCHEME([("Held and free dofs; reduced [K] and [K<sub>G</sub>] with numbers", "Dof yang ditahan dan bebas; [K] dan [K<sub>G</sub>] reduced dengan nombor", 5), ("Determinant expanded, quadratic solved, check", "Determinant dikembangkan, kuadratik diselesaikan, semakan", 5),
                      ("Mode with one dof set to 1", "Mode dengan satu dof ditetapkan kepada 1", 4), ("Euler with K = 2, errors, the mesh comment", "Euler dengan K = 2, ralat, ulasan mesh", 6)], 20))
    X.append(("y2", "A fixed–free column by hand", "Tiang fixed–free secara tangan", body))

    # ---- Example 3: fixed-fixed column of two elements (Exercise 5.2) ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · A fixed–fixed column of two elements, and the misprints of Exercise 5.2", "Contoh 3 · Tiang fixed–fixed dua element, dan salah cetak Exercise 5.2") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> check given matrices, assemble, diagonal eigenproblem, symmetry and effective length</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text Exercise 5.2 (Fig. 5.10), with numbers</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A column 6 m long, fixed at both ends, has EI = 10 000 kN m² (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = 5.0 × 10<sup>−5</sup> m⁴) and is modelled with two equal elements, as in Exercise 5.2. '
         '(a) Exercise 5.2 prints [k] and [k<sub>G</sub>] for L = 1, EI = 1; find what is wrong with them. (b) Write the element matrices for L<sub>e</sub> = 3 m, assemble the entries of node 2 and reduce. (c) Find the buckling loads and modes. '
         '(d) Compare with the exact loads, and explain why the second load is so poor.</div>')
    body = (head + q
            + PIC("Both ends fixed leave only the middle node free: a deflection w<sub>2</sub> and a rotation θ<sub>2</sub>. By symmetry, w<sub>2</sub> belongs to the symmetric mode and θ<sub>2</sub> to the antisymmetric one, so the two cannot couple: the reduced matrices must come out diagonal. The exact critical load has K = 0.5, four times the pinned value.",
                  "Kedua-dua hujung fixed hanya meninggalkan node tengah yang bebas: deflection w<sub>2</sub> dan rotation θ<sub>2</sub>. Dengan simetri, w<sub>2</sub> tergolong dalam mode simetri dan θ<sub>2</sub> dalam mode antisimetri, jadi kedua-duanya tidak boleh berganding: reduced matrix mesti pepenjuru. Critical load tepat mempunyai K = 0.5, empat kali nilai pinned.")
            + PLAN("Check symmetry and the factor of the given matrices → [k], [k<sub>G</sub>] for L<sub>e</sub> = 3 → node-2 sums → diagonal 2 × 2 → P = K<sub>ii</sub>/K<sub>Gii</sub> → exact, K = 0.5 → symmetry argument for P<sub>2</sub>.")
            + XSTEP(1, "(a) The printed matrices", "(a) Matrix yang dicetak", 4, P("A stiffness matrix is symmetric, so k<sub>24</sub> must equal k<sub>42</sub> = 2 = 2EI/L; and (5.82) has k<sub>G24</sub> = k<sub>G42</sub> = −L²/(30L). The printed [k<sub>G</sub>] is (5.82) multiplied by 30L:",
                                                                          "Stiffness matrix adalah simetri, jadi k<sub>24</sub> mesti sama dengan k<sub>42</sub> = 2 = 2EI/L; dan (5.82) mempunyai k<sub>G24</sub> = k<sub>G42</sub> = −L²/(30L). [k<sub>G</sub>] yang dicetak ialah (5.82) didarab dengan 30L:") + A.eq("x3_slips")
                    + P("Loads computed with the printed [k<sub>G</sub>] must therefore be multiplied by 30L: the 1/3 and 1 they give become 10 and 30 EI/L<sub>e</sub>².", "Load yang dikira dengan [k<sub>G</sub>] yang dicetak mesti didarab dengan 30L: 1/3 dan 1 yang diberinya menjadi 10 dan 30 EI/L<sub>e</sub>²."))
            + XSTEP(2, "(b) Element matrices", "(b) Matrix element", 4, A.eq("x3_data") + A.eq("x3_k") + A.eq("x3_kG"))
            + XSTEP(3, "(b) Node 2 and the reduced problem", "(b) Node 2 dan reduced problem", 4, P("D<sub>1</sub> = D<sub>2</sub> = D<sub>5</sub> = D<sub>6</sub> = 0 leave D<sub>3</sub> = w<sub>2</sub> and D<sub>4</sub> = θ<sub>2</sub>, which collect from both elements:", "D<sub>1</sub> = D<sub>2</sub> = D<sub>5</sub> = D<sub>6</sub> = 0 meninggalkan D<sub>3</sub> = w<sub>2</sub> dan D<sub>4</sub> = θ<sub>2</sub>, yang mengumpul daripada kedua-dua element:") + A.eq("x3_red")
                    + CHK(B("the off-diagonal terms cancel, as the symmetry argument predicted.", "term off-diagonal saling membatalkan, seperti yang diramalkan oleh hujah symmetry.")))
            + XSTEP(4, "(c) Loads and modes", "(c) Load dan mode", 4, A.eq("x3_P"))
            + XSTEP(5, "(d) Exact loads and the second mode", "(d) Load tepat dan mode kedua", 4, A.eq("x3_exact") + A.eq("x3_mesh")
                    + ANS("P<sub>1</sub> = 10EI/L<sub>e</sub>² = 11 111.1 kN (symmetric, w<sub>2</sub> only), 1.32% above 4π²EI/L² = 10 966.2 kN; P<sub>2</sub> = 30EI/L<sub>e</sub>² = 33 333.3 kN (antisymmetric, θ<sub>2</sub> only), 48.6% above 22 434.1 kN."))
            + INTERP("In the antisymmetric mode the mid-height point does not move, so each half is a column fixed at one end and pinned at the other, modelled here by a single element with one free dof. One element of a fixed–pinned column gives 30EI/L<sub>e</sub>², 48.6% above the exact 20.19EI/L<sub>e</sub>², and that is exactly the error of P<sub>2</sub>. "
                     "With four elements each half has two, and P<sub>2</sub> drops to 2.6% high. The lesson for an exam answer: a poor higher load is not a mistake, it is a mode with too few elements per half-wave.",
                     "Dalam mode antisimetri, titik di tengah ketinggian tidak bergerak, jadi setiap separuh ialah tiang yang fixed pada satu hujung dan pinned pada hujung yang lain, dimodelkan di sini dengan satu element yang mempunyai satu dof bebas. Satu element bagi tiang fixed–pinned memberi 30EI/L<sub>e</sub>², 48.6% di atas 20.19EI/L<sub>e</sub>² yang tepat, dan itulah tepat ralat P<sub>2</sub>. "
                     "Dengan empat element, setiap separuh mempunyai dua element, dan P<sub>2</sub> turun kepada 2.6% terlalu tinggi. Pengajaran untuk jawapan peperiksaan: load yang kurang tepat bagi mode yang lebih tinggi bukan kesilapan; ia ialah mode dengan terlalu sedikit element bagi setiap separuh gelombang.")
            + SCHEME([("The three misprints and the missing factor", "Tiga salah cetak dan faktor yang hilang", 4), ("[k] and [k<sub>G</sub>] for L<sub>e</sub> = 3 m", "[k] dan [k<sub>G</sub>] bagi L<sub>e</sub> = 3 m", 4), ("Node-2 sums and the diagonal reduced problem", "Jumlah node 2 dan reduced problem yang pepenjuru", 4),
                      ("Both loads and modes", "Kedua-dua load dan mode", 4), ("Exact loads, errors, the half-column argument", "Load tepat, ralat, hujah separuh tiang", 4)], 20))
    X.append(("y3", "A fixed–fixed column of two elements", "Tiang fixed–fixed dua element", body))
    return X


PYRUN = [
    ("Worked Example 5.2", "Worked Example 5.2",
     '''# Worked Example 5.2: pinned-pinned column, L = 4 m, ne equal elements.
# Change ne (try 1, 2, 4, 8) or the ends, then Run. Units kN, m; P positive in compression.
from fe_buckling import buckling, exact_loads, char_poly, print_matrix, vec

E, I, L = 200e6, 0.2**4 / 12, 4.0
ends = ("pinned", "pinned")          # each "pinned", "fixed" or "free"; node 1 first
ne = 2
res = buckling(ne, E * I, L, ends)
print("free dofs D" + ", D".join(str(i + 1) for i in res["free"]))
print_matrix(res["Kr"], 1e4, "[K] reduced", "{:8.2f}")
print_matrix(res["KGr"], 1.0, "[KG] reduced", "{:8.3f}")
print("P  =", vec(res["P"], "{:.1f}"), "kN")
print("exact =", vec(exact_loads(ends, E * I, L, len(res["P"])), "{:.1f}"), "kN")
print("Phi =", vec(char_poly(res["Kr"], res["KGr"])[1:], "{:.4e}"))
for j in range(min(4, len(res["P"]))):
    print(f"mode {j + 1}:", vec(res["d"][:, j], "{:8.4f}"))
'''),
    ("Four columns and Euler", "Empat tiang dan Euler",
     '''# The four classical columns: FE P1 against Euler's pi^2 EI / (K L)^2, and the error as the mesh is halved.
from fe_buckling import CASES, buckling, exact_loads, effective_length_factor, euler

EI, L = 200e6 * 0.2**4 / 12, 4.0
for name, ends in CASES.items():
    K = effective_length_factor(ends)
    Pe = exact_loads(ends, EI, L, 1)[0]
    print(f"{name:14s} K = {K:.4f}  Euler = {euler(EI, L, K):10.1f} kN")
    prev = None
    for ne in (1, 2, 4, 8, 16):
        try:
            p1 = buckling(ne, EI, L, ends)["P"][0]
        except ValueError:
            continue                      # fixed-fixed has no free dof with one element
        err = p1 / Pe - 1
        ratio = f"  ratio {prev / err:5.1f}" if prev else ""
        print(f"   {ne:2d} elements: P1 = {p1:10.2f} kN, error {err:9.2e}{ratio}")
        prev = err
'''),
    ("Course example", "Contoh kursus", course_example("fe_buckling.py")),
]
