"""Content of the 1D Bar Element, Part 1 (Week 1): what a numerical method does, the bar ODE from equilibrium,
collocation and the weighted residual method. Text: Mohd Yassin et al., Finite Element Formulations for Statics
and Dynamics of Plane Structures (with Matlab), MSNM 2018, Chapter 1 and Section 2.2.

English is the primary text; Malay carries the explanation with technical terms left in English.
Every number is printed by code/fe_bar.py.
"""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, MORE, QC, SB, MINI, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME
from content_p1 import MCQ

TEXT1D = ("Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018",
          "Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018")

PART = {
    "n": 11, "slug": "1d-01-bar-1", "deck": "deck_b1", "eqs": ["eqs_bar"], "figs": ["figs_bar"],
    "topic": ("1D Bar Element", "1D Bar Element"), "part": "Part 1 of 2",
    "title": "1D Bar Element — Part 1",
    "sub": ("What every numerical method does, shown on the simplest equation of structures: the bar ODE EA d²u/dx² = −q, derived from equilibrium, "
            "then turned into a matrix system [k]{u} = {r} by collocation and by the weighted residual method.",
            "Apa yang setiap numerical method lakukan, ditunjukkan pada persamaan paling mudah dalam struktur: bar ODE EA d²u/dx² = −q, diterbitkan daripada equilibrium, "
            "kemudian ditukar kepada matrix system [k]{u} = {r} melalui collocation dan weighted residual method."),
    "pdf": "pdf/bar-1-slides.pdf",
    "lab": {"id": "bar", "file": "../labs/bar.html", "name": "Bar Explorer", "inclass": "para"},
    # optional, layered Explorers around the core one (src/EXPLORER_PLAN.md): untracked, placed in the notes with MORE()
    "more_labs": [
        {"id": "bar-slice", "level": 1, "name": "Slice Explorer", "min": 10, "secs": "§2–§3",
         "blurb": ("Drag a slice along the bar: its free body gives dF/dx = −q, and adding the stretch of the slices gives u(x).",
                   "Seret satu hirisan di sepanjang bar: free body-nya memberi dF/dx = −q, dan hasil tambah regangan semua hirisan memberi u(x).")},
        {"id": "bar-knob", "level": 2, "name": "Residual Explorer", "min": 15, "secs": "§4–§5",
         "blurb": ("One free constant a<sub>3</sub>: move it and watch R(x). Collocation, the weighted residual, least squares and Galerkin are four ways of choosing it.",
                   "Satu pemalar bebas a<sub>3</sub>: gerakkan dan perhatikan R(x). Collocation, weighted residual, least squares dan Galerkin ialah empat cara memilihnya.")},
        {"id": "bar-weights", "level": 3, "name": "Weights Explorer", "min": 15, "secs": "§5–§6",
         "blurb": ("Five ways to force the residual to zero on the same guess. Which give the exact support force or tip displacement, and why?",
                   "Lima cara memaksa residual menjadi sifar pada guess yang sama. Yang mana memberi force pada support atau tip displacement yang tepat, dan kenapa?")},
    ],
    "minutes": {"n1": 8, "n2": 11, "n3": 7, "n4": 9, "n5": 10, "n6": 6},
    "target_min": 35,
    "code": "bar",
    "textref": "§1.1–§1.5 and §2.2",
    "text": TEXT1D,
    "covers": ("The first week of the course, and the foundation of everything after it. A bar carrying axial load is the simplest structural problem with a differential equation; "
               "we derive that equation from equilibrium and Hooke’s law, solve it exactly, and then solve it again numerically, twice: by forcing the error to zero at points (collocation) "
               "and by forcing its weighted integrals to zero (the weighted residual method). Part 2 makes the last step to the finite element method.",
               "Minggu pertama kursus ini, dan asas kepada semua yang menyusul. Bar yang membawa axial load ialah masalah struktur paling mudah yang mempunyai differential equation; "
               "kita terbitkan persamaan itu daripada equilibrium dan Hooke’s law, selesaikan secara tepat, kemudian selesaikan semula secara berangka, dua kali: dengan memaksa ralat menjadi sifar pada titik tertentu (collocation) "
               "dan dengan memaksa weighted integral-nya menjadi sifar (weighted residual method). Part 2 membuat langkah terakhir ke finite element method."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 everything or nothing · A2 the hanger’s ODE and exact solution", "A1 everything atau nothing · A2 ODE dan penyelesaian tepat bagi hanger"),
                ("A3 collocation by hand · A4 one weighted residual", "A3 collocation secara tangan · A4 satu weighted residual"),
                ("Software demo: Worked Examples 1.1 and 1.2 in fe_bar.py", "Demo perisian: Worked Example 1.1 dan 1.2 dalam fe_bar.py"),
                ("A5 exit ticket", "A5 exit ticket")],
    "recall_title": ("Recall from Mechanics of Materials", "Ingat semula Mekanik Bahan"),
}

OUTCOMES = [
    ("Derive the bar ODE EA d²u/dx² = −q from the equilibrium of a differential element and Hooke’s law, and classify its boundary conditions as natural (force) or essential (displacement).",
     "Menerbitkan bar ODE EA d²u/dx² = −q daripada equilibrium bagi differential element dan Hooke’s law, dan mengelaskan boundary condition-nya sebagai natural (force) atau essential (displacement)."),
    ("Solve the bar ODE exactly by direct integration for a cantilever bar with a distributed and an end load.",
     "Menyelesaikan bar ODE secara tepat melalui direct integration bagi cantilever bar dengan distributed load dan end load."),
    ("Convert the ODE into simultaneous algebraic equations [k]{u} = {r} by collocation, starting from a guessed polynomial.",
     "Menukar ODE kepada simultaneous algebraic equation [k]{u} = {r} melalui collocation, bermula daripada guessed polynomial."),
    ("Apply the weighted residual method, and explain why it gives the support reaction exactly when the first weight is 1.",
     "Mengaplikasikan weighted residual method, dan menerangkan mengapa ia memberi support reaction yang tepat apabila weight pertama ialah 1."),
]

CANDO = [
    ("Derive (2.8) from a sketch of the differential element, stating each assumption.", "Menerbitkan (2.8) daripada lakaran differential element, dengan menyatakan setiap andaian."),
    ("Write u(x) and F(x) of a cantilever bar with uniform q and end load P, and evaluate the tip displacement.", "Menulis u(x) dan F(x) bagi cantilever bar dengan q seragam dan end load P, dan menilai tip displacement."),
    ("Set up the collocation system of a quadratic or cubic guess and solve it.", "Menyediakan collocation system bagi guess kuadratik atau kubik dan menyelesaikannya."),
    ("Set up one weighted residual equation by integration and say what the weight 1 enforces.", "Menyediakan satu persamaan weighted residual melalui integration dan menyatakan apa yang dipaksa oleh weight 1."),
]


def notes(A):
    """A = Assets for eqs_bar / figs_bar. Returns [(id, title_en, title_ms, html)]."""
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("This course is about one method, the finite element method (FEM), used for two kinds of structures: one-dimensional members (bars, beams, trusses, frames) in the first half, "
          "and two-dimensional continua (heat conduction in a plate, plane stress) in the second. We begin with the simplest member of all, a bar that carries only axial load, "
          "because every idea of the method can be seen on it with numbers small enough to follow by hand.",
          "Kursus ini tentang satu kaedah, finite element method (FEM), yang digunakan untuk dua jenis struktur: member satu dimensi (bar, beam, truss, frame) pada separuh pertama, "
          "dan continuum dua dimensi (heat conduction dalam plat, plane stress) pada separuh kedua. Kita mulakan dengan member paling mudah, iaitu bar yang membawa axial load sahaja, "
          "kerana setiap idea kaedah ini boleh dilihat padanya dengan nombor yang cukup kecil untuk diikuti secara tangan.")
        + DEF("FEM is “everything”, and FEM is “nothing”", "FEM itu “everything”, dan FEM itu “nothing”",
              "Everything: it gives an engineer the displacements, forces and stresses of structures far too complex for a closed-form solution. "
              "Nothing: what it gives is only an approximate solution of a differential equation (an ODE or a PDE). FEM adds no new mechanics; it is one more numerical method for differential equations. "
              "The first view motivates the study; the second guides it: every topic starts from the differential equation.",
              "Everything: ia memberi jurutera displacement, force dan stress bagi struktur yang terlalu kompleks untuk closed-form solution. "
              "Nothing: apa yang diberinya hanyalah approximate solution bagi satu differential equation (ODE atau PDE). FEM tidak menambah mekanik baharu; ia satu lagi numerical method untuk differential equation. "
              "Pandangan pertama memberi motivasi; pandangan kedua memandu cara belajar: setiap topik bermula daripada differential equation.")
        + H3("The one idea all numerical methods share", "Satu idea yang dikongsi semua numerical method")
        + SB(P("The finite element method (FEM), the finite difference method (FDM), the boundary element method (BEM) and the meshless (meshfree) methods differ in how they do it, "
               "but they all do the same thing: they convert the continuous differential equation into an “equivalent” set of simultaneous algebraic equations in matrix form,",
               "Finite element method (FEM), finite difference method (FDM), boundary element method (BEM) dan meshless (meshfree) method berbeza dari segi cara, "
               "tetapi semuanya melakukan perkara yang sama: menukar differential equation yang selanjar kepada satu set simultaneous algebraic equation yang “setara” dalam bentuk matrix,"))
        + A.eq("b_kur", "(1.14)")
        + SB(P("which a computer solves. The rest of this part shows that conversion twice on the bar; Part 2 shows the finite element version of it.",
               "yang diselesaikan oleh komputer. Baki bahagian ini menunjukkan penukaran itu dua kali pada bar; Part 2 menunjukkan versi finite element-nya."))
        + H3("Where civil engineers meet the axial bar", "Di mana jurutera awam bertemu axial bar")
        + LI([("<b>Truss members.</b> Every member of a pin-jointed truss is a bar; Week 4 assembles bars at angles into a plane truss.",
               "<b>Member truss.</b> Setiap member truss bersendi pin ialah bar; Minggu 4 meng-assemble bar pada pelbagai sudut menjadi plane truss."),
              ("<b>Piles.</b> A pile under a head load, resisted by skin friction along its length, is a bar with a distributed axial load q(x).",
               "<b>Cerucuk.</b> Cerucuk di bawah head load, yang ditahan oleh skin friction di sepanjangnya, ialah bar dengan distributed axial load q(x)."),
              ("<b>Hangers, ties and ground anchors.</b> Members in tension whose own weight or bond stress acts along them.",
               "<b>Hanger, tie dan ground anchor.</b> Member dalam tegangan yang berat sendiri atau bond stress-nya bertindak di sepanjangnya."),
              ("<b>Columns under axial load</b>, before buckling (Week 6) is considered.",
               "<b>Tiang di bawah axial load</b>, sebelum buckling (Minggu 6) diambil kira.")])
        + KP([("FEM gives approximate solutions of differential equations; it adds no new mechanics.", "FEM memberi approximate solution bagi differential equation; ia tidak menambah mekanik baharu."),
              ("FEM, FDM, BEM and meshfree methods all convert the equation into [k]{u} = {r}.", "FEM, FDM, BEM dan meshfree method semuanya menukar persamaan kepada [k]{u} = {r}."),
              ("Every topic starts from the differential equation of the problem.", "Setiap topik bermula daripada differential equation masalah itu.")])
        + QC("q1", "Why is FEM called “nothing” in the text?", "Mengapa FEM dipanggil “nothing” dalam teks?",
             [("a", "Its answers are only approximate solutions of an ODE or PDE", "Jawapannya hanyalah approximate solution bagi ODE atau PDE"), ("b", "It cannot model real structures", "Ia tidak boleh memodelkan struktur sebenar"), ("c", "It needs no boundary conditions", "Ia tidak memerlukan boundary condition")],
             "a", "FEM is a numerical method for differential equations: whatever it gives, displacement, force or stress, is an approximate solution of the governing ODE or PDE. That is why each topic begins with the equation.",
             "FEM ialah numerical method untuk differential equation: apa sahaja yang diberinya, displacement, force atau stress, ialah approximate solution bagi governing ODE atau PDE. Sebab itu setiap topik bermula dengan persamaan.")
        + QC("q1b", "What do FEM, FDM, BEM and the meshfree methods all make out of the differential equation?", "Apakah yang dihasilkan oleh FEM, FDM, BEM dan meshfree method daripada differential equation?",
             [("a", "A closed-form solution", "Satu closed-form solution"), ("b", "Simultaneous algebraic equations, [k]{u} = {r}", "Simultaneous algebraic equation, [k]{u} = {r}"), ("c", "A new law of mechanics", "Satu hukum mekanik yang baharu")],
             "b", "They differ in how, but each one converts the continuous equation into an equivalent set of algebraic equations in matrix form, (1.14), which a computer solves.",
             "Caranya berbeza, tetapi setiap satu menukar persamaan yang selanjar kepada satu set algebraic equation yang setara dalam bentuk matrix, (1.14), yang diselesaikan oleh komputer.")
    )
    S.append(("n1", "What the finite element method is, and what all numerical methods share", "Apa itu finite element method, dan apa yang dikongsi semua numerical method", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("Take a straight bar of length L, Young’s modulus E and area A, fixed at x = 0. It carries a distributed axial load q(x), force per unit length along +x, and an end load P at x = L. "
          "The unknown is the axial displacement u(x) of every cross-section.",
          "Ambil satu bar lurus dengan panjang L, Young’s modulus E dan luas A, yang tetap pada x = 0. Ia membawa distributed axial load q(x), iaitu force per unit panjang dalam arah +x, dan end load P pada x = L. "
          "Unknown-nya ialah axial displacement u(x) bagi setiap keratan.")
        + A.fig("fig_bar", "The bar problem: fixed at x = 0, distributed load q(x) along it, end load P (text Fig. 1.1).", "Masalah bar: tetap pada x = 0, distributed load q(x) di sepanjangnya, end load P (teks Rajah 1.1).", 520)
        + H3("Equilibrium of a differential element", "Equilibrium bagi differential element")
        + SB(P("Cut a slice of length dx. The axial force on its left face is F. On the right face it has changed by an amount we do not know; if the change is continuous, a Taylor series represents it, "
               "and for a small dx the higher-order terms are negligible:",
               "Potong satu hirisan sepanjang dx. Axial force pada muka kirinya ialah F. Pada muka kanan ia telah berubah dengan jumlah yang kita tidak tahu; jika perubahan itu selanjar, Taylor series mewakilinya, "
               "dan bagi dx yang kecil term peringkat tinggi boleh diabaikan:"))
        + A.eq("b_taylor")
        + A.fig("fig_diffel", "The differential element: F on the left face, F + dF on the right, q dx along it (text Fig. 2.1c).", "Differential element: F pada muka kiri, F + dF pada muka kanan, q dx di sepanjangnya (teks Rajah 2.1c).", 460)
        + SB(P("The bar moves only along x, so only the x-equilibrium is needed:", "Bar hanya bergerak dalam arah x, jadi hanya equilibrium arah x diperlukan:"))
        + A.eq("b_equil", "(2.1)–(2.2)")
        + NOTE("The argument you will reuse", "Hujah yang akan anda guna semula",
               "Unknown change → Taylor series → keep the first-order term → equilibrium of the slice. The same four steps give the beam equation in Week 3, the equation of motion in Week 7, "
               "and the heat and plane-stress PDEs after the break.",
               "Perubahan yang tidak diketahui → Taylor series → kekalkan term peringkat pertama → equilibrium hirisan. Empat langkah yang sama memberi beam equation pada Minggu 3, equation of motion pada Minggu 7, "
               "dan PDE heat serta plane stress selepas cuti.")
        + H3("Hooke’s law closes the equation", "Hooke’s law melengkapkan persamaan")
        + SB(P("Equilibrium gives one equation with F unknown. The material and the kinematics relate F to u:", "Equilibrium memberi satu persamaan dengan F sebagai unknown. Bahan dan kinematik mengaitkan F dengan u:"))
        + A.eq("b_hooke", "(2.3)–(2.5)") + A.eq("b_F", "(2.6)–(2.7)")
        + SB(P("Substituting into dF/dx = −q gives the ordinary differential equation of the bar, the domain equation of this part and the next:", "Menggantikan ke dalam dF/dx = −q memberi ordinary differential equation bagi bar, iaitu domain equation bahagian ini dan seterusnya:"))
        + A.eq("b_ode", "(2.8)")
        + H3("Boundary conditions: two kinds", "Boundary condition: dua jenis")
        + SB(P("A second-order ODE needs two boundary conditions for a unique solution, one at each end here. At an end either the force is known or the displacement is known:",
               "ODE peringkat kedua memerlukan dua boundary condition untuk penyelesaian unik, satu pada setiap hujung di sini. Pada satu hujung sama ada force diketahui atau displacement diketahui:"))
        + A.eq("b_bc_types")
        + SB(P("For the cantilever bar the end x = L has a known force and the end x = 0 a known displacement:", "Bagi cantilever bar, hujung x = L mempunyai force yang diketahui dan hujung x = 0 displacement yang diketahui:"))
        + A.eq("b_bcs", "(1.2)–(1.3)")
        + OK("Why the names", "Mengapa nama itu",
             "In Part 2 the force conditions appear by themselves, “naturally”, in the boundary terms of integration by parts; the displacement conditions must be imposed, they are “essential” to a unique solution. "
             "With force conditions at both ends the bar could slide as a rigid body: at least one condition must be essential.",
             "Dalam Part 2, force condition muncul dengan sendiri, secara “natural”, dalam boundary term integration by parts; displacement condition pula mesti dikenakan, ia “essential” untuk penyelesaian unik. "
             "Dengan force condition pada kedua-dua hujung, bar boleh tergelincir sebagai rigid body: sekurang-kurangnya satu condition mesti essential.")
        + MORE("bar-slice")
        + KP([("dF/dx = −q (equilibrium) and F = EA du/dx (Hooke) give EA d²u/dx² = −q, (2.8).", "dF/dx = −q (equilibrium) dan F = EA du/dx (Hooke) memberi EA d²u/dx² = −q, (2.8)."),
              ("Natural (force) condition: EA du/dx given; essential (displacement) condition: u given.", "Natural (force) condition: EA du/dx diberi; essential (displacement) condition: u diberi."),
              ("Two conditions for a second-order ODE, at least one essential.", "Dua condition untuk ODE peringkat kedua, sekurang-kurangnya satu essential.")])
        + QC("q2", "A bar has a known force at both ends and no displacement condition. What is wrong?", "Sebuah bar mempunyai force yang diketahui pada kedua-dua hujung dan tiada displacement condition. Apa yang salah?",
             [("a", "Nothing: two conditions are enough", "Tiada apa: dua condition sudah cukup"), ("b", "The bar can move as a rigid body, so u is not unique", "Bar boleh bergerak sebagai rigid body, jadi u tidak unik"), ("c", "The ODE becomes first order", "ODE menjadi peringkat pertama")],
             "b", "Adding any constant to u leaves EA d²u/dx² and EA du/dx unchanged, so every force condition is still satisfied: the solution is unique only up to a rigid-body shift. At least one essential condition is needed.",
             "Menambah sebarang pemalar kepada u tidak mengubah EA d²u/dx² dan EA du/dx, jadi setiap force condition masih dipenuhi: penyelesaian itu tidak unik, kerana dua penyelesaian boleh berbeza dengan satu anjakan rigid body. Sekurang-kurangnya satu essential condition diperlukan.")
        + QC("q2b", "At the free end x = L of the cantilever bar, loaded by P, which condition holds, and of which kind is it?", "Pada hujung bebas x = L bagi cantilever bar, yang dibebani P, condition manakah yang dipenuhi, dan apakah jenisnya?",
             [("a", "u = 0, an essential condition", "u = 0, satu essential condition"), ("b", "EA du/dx = P, a natural condition", "EA du/dx = P, satu natural condition"), ("c", "EA du/dx = P, an essential condition", "EA du/dx = P, satu essential condition")],
             "b", "At the free end the force is known, F = EA du/dx = P: a force condition, and force conditions are the natural ones. The essential condition, u = 0, is at the support x = 0.",
             "Pada hujung bebas, force diketahui, F = EA du/dx = P: satu force condition, dan force condition ialah natural condition. Essential condition, u = 0, berada di support x = 0.")
    )
    S.append(("n2", "The bar equation from equilibrium, and its boundary conditions", "Persamaan bar daripada equilibrium, dan boundary condition-nya", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("Before solving the bar numerically, solve it exactly. For constant EA and uniform q the ODE integrates twice, and the two boundary conditions fix the two constants:",
          "Sebelum menyelesaikan bar secara berangka, selesaikan secara tepat. Bagi EA yang malar dan q yang seragam, ODE boleh di-integrate dua kali, dan dua boundary condition menentukan dua pemalar:")
        + A.eq("b_integrate")
        + A.eq("b_exact", "(1.4)") + A.eq("b_force_exact")
        + NOTE("A misprint in the text", "Salah cetak dalam teks",
               "The text’s (1.4), and (1.18) after it, print “P + ql”; read it as P + qL, as the MATLAB code of §1.5 has it: ue = ((P+q*L)/(E*A))*x. The axial force P + q(L − x) is the end load plus the load still to the right of x, which is what equilibrium of the part to the right demands.",
               "(1.4) dalam teks, dan juga (1.18), mencetak “P + ql”; baca sebagai P + qL, seperti dalam kod MATLAB §1.5: ue = ((P+q*L)/(E*A))*x. Axial force P + q(L − x) ialah end load ditambah load yang masih di sebelah kanan x, iaitu apa yang dituntut oleh equilibrium bahagian di sebelah kanan.")
        + H3("The worked example of this part and the next", "Worked example bahagian ini dan seterusnya")
        + SB(P("The same cantilever bar runs through Worked Examples 1.1, 1.2 and 2.1, so the methods can be compared on one problem:", "Cantilever bar yang sama digunakan dalam Worked Example 1.1, 1.2 dan 2.1, supaya kaedah-kaedah dapat dibandingkan pada satu masalah:"))
        + A.fig("fig_bar_we", "Worked Examples 1.1, 1.2 and 2.1 (text Figs. 1.2 and 2.7).", "Worked Example 1.1, 1.2 dan 2.1 (teks Rajah 1.2 dan 2.7).", 540)
        + A.eq("b_we_data") + A.eq("b_we_exact")
        + OK("Checks you can always make", "Semakan yang sentiasa boleh dibuat",
             "Units: (kN + kN m<sup>−1</sup> × m)/kN × m = m. Equilibrium: F(0) = 20 kN = P + qL, the whole load. Sense: the tip moves 9.4 μm, small for a 5 m steel bar of 40 000 mm² under 20 kN, as it should be.",
             "Unit: (kN + kN m<sup>−1</sup> × m)/kN × m = m. Equilibrium: F(0) = 20 kN = P + qL, iaitu keseluruhan load. Logik: hujung bergerak 9.4 μm, kecil bagi bar keluli 5 m dengan luas 40 000 mm² di bawah 20 kN, seperti sepatutnya.")
        + MINI("b1-exact")
        + SB(P("Why bother with a numerical method when (1.4) exists? Because (1.4) exists only for simple data. Make EA vary, add supports or join members at angles, and the closed form is gone; "
               "a method that works on the simple bar, and can be checked against (1.4), will then still work.",
               "Mengapa perlu numerical method jika (1.4) sudah ada? Kerana (1.4) wujud hanya untuk data yang mudah. Jadikan EA berubah, tambah support atau sambungkan member pada sudut, dan closed form itu hilang; "
               "kaedah yang berfungsi pada bar mudah, dan boleh disemak dengan (1.4), akan tetap berfungsi."))
        + KP([("u = (P + qL)x/EA − qx²/2EA; F = P + q(L − x).", "u = (P + qL)x/EA − qx²/2EA; F = P + q(L − x)."),
              ("Worked example: u(L) = 9.375 × 10<sup>−6</sup> m, F(0) = 20 kN.", "Worked example: u(L) = 9.375 × 10<sup>−6</sup> m, F(0) = 20 kN."),
              ("The exact solution is the yardstick for every numerical method in this topic.", "Penyelesaian tepat ialah kayu ukur bagi setiap numerical method dalam topik ini.")])
        + QC("q3", "For the worked example, what is the axial force at mid-length, x = 2.5 m?", "Bagi worked example ini, berapakah axial force di tengah panjang, x = 2.5 m?",
             [("a", "10 kN", "10 kN"), ("b", "15 kN", "15 kN"), ("c", "20 kN", "20 kN")],
             "b", "F = P + q(L − x) = 10 + 2(2.5) = 15 kN: the end load plus the 5 kN of distributed load to the right of the section.",
             "F = P + q(L − x) = 10 + 2(2.5) = 15 kN: end load ditambah 5 kN distributed load di sebelah kanan keratan itu.")
        + QC("q3b", "In the worked example the end load is doubled to P = 20 kN and q stays 2 kN m<sup>−1</sup>. What is the tip displacement?", "Dalam worked example ini end load digandakan kepada P = 20 kN dan q kekal 2 kN m<sup>−1</sup>. Berapakah tip displacement?",
             [("a", "12.5 × 10<sup>−6</sup> m", "12.5 × 10<sup>−6</sup> m"), ("b", "15.625 × 10<sup>−6</sup> m", "15.625 × 10<sup>−6</sup> m"), ("c", "18.75 × 10<sup>−6</sup> m", "18.75 × 10<sup>−6</sup> m")],
             "b", "u(L) = PL/EA + qL²/2EA = 12.5 + 3.125 = 15.625 × 10<sup>−6</sup> m. Only the part caused by P doubles; 18.75 would need both loads doubled, and 12.5 leaves q out. Set P = 20 in the figure above to see it.",
             "u(L) = PL/EA + qL²/2EA = 12.5 + 3.125 = 15.625 × 10<sup>−6</sup> m. Hanya bahagian yang disebabkan oleh P menjadi dua kali ganda; 18.75 memerlukan kedua-dua load digandakan, dan 12.5 tidak mengambil kira q. Tetapkan P = 20 dalam rajah di atas untuk melihatnya.")
    )
    S.append(("n3", "The exact solution, the yardstick", "Penyelesaian tepat, kayu ukur", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("Now pretend (1.4) is unknown. The basic numerical technique has three steps: guess a solution with unknown constants, satisfy the boundary conditions, and force the domain equation to hold at enough points.",
          "Sekarang anggap (1.4) tidak diketahui. Teknik berangka asas mempunyai tiga langkah: teka satu penyelesaian dengan pemalar yang tidak diketahui, penuhi boundary condition, dan paksa domain equation dipenuhi pada titik yang cukup.")
        + STEP("1 · Guess", "1 · Teka", A.eq("b_guess", "(1.5)") + P("Five unknown constants a<sub>1</sub> … a<sub>5</sub>, so five equations are needed.", "Lima pemalar yang tidak diketahui a<sub>1</sub> … a<sub>5</sub>, jadi lima persamaan diperlukan."))
        + STEP("2 · Satisfy the boundary conditions", "2 · Penuhi boundary condition", A.eq("b_bc1", "(1.6)–(1.7)") + A.eq("b_bc2", "(1.8)") + P("Two equations.", "Dua persamaan."))
        + STEP("3 · The residual, forced to zero at points", "3 · Residual, dipaksa sifar pada titik",
               P("Substituted into the domain equation, the guess leaves an error, the <b>residual</b> R(x). It is not zero, because the guess is not (yet) the solution:", "Apabila digantikan ke dalam domain equation, guess meninggalkan ralat, iaitu <b>residual</b> R(x). Ia bukan sifar, kerana guess itu belum lagi penyelesaian:")
               + A.eq("b_resid", "(1.9)")
               + P("The domain equation must hold everywhere in the bar, so it may be evaluated wherever we like. Forcing R to zero at three points, the text’s choice of L/3, L/2 and 2L/3, gives the three missing equations, and they are algebraic:",
                   "Domain equation mesti dipenuhi di mana-mana dalam bar, jadi ia boleh dinilai di mana sahaja kita mahu. Memaksa R menjadi sifar pada tiga titik, iaitu pilihan teks L/3, L/2 dan 2L/3, memberi tiga persamaan yang tinggal, dan semuanya algebraic:")
               + A.eq("b_colloc", "(1.11)"))
        + SB(P("This is <b>collocation</b>. Grouped and written as a matrix, the five equations are the “equivalent” algebraic form of the ODE and its boundary conditions:", "Inilah <b>collocation</b>. Dikumpulkan dan ditulis sebagai matrix, lima persamaan ini ialah bentuk algebraic yang “setara” bagi ODE dan boundary condition-nya:"))
        + A.eq("b_kmat", "(1.13)")
        + H3("Worked Example 1.1", "Worked Example 1.1")
        + SB(P("With the numbers of §3:", "Dengan nombor §3:")) + A.eq("b_we11_k", "(1.16)") + A.eq("b_we11_a", "(1.17)")
        + A.fig("fig_ue_we11", "Collocation against the exact solution (text Fig. 1.3).", "Collocation berbanding penyelesaian tepat (teks Rajah 1.3).", 440)
        + NOTE("Exact here, and why that is a special case", "Tepat di sini, dan mengapa ia kes khas",
               "The numerical solution equals (1.4) because the exact solution is a quadratic and a quartic guess contains every quadratic: the residual can be made zero everywhere, not only at three points. "
               "In general the guess cannot contain the exact solution, and the answer improves only as the order of the guess (later, the number of elements) is raised.",
               "Penyelesaian berangka sama dengan (1.4) kerana penyelesaian tepat ialah kuadratik dan guess kuartik mengandungi setiap kuadratik: residual boleh dijadikan sifar di mana-mana, bukan hanya pada tiga titik. "
               "Secara umum guess tidak dapat mengandungi penyelesaian tepat, dan jawapan bertambah baik hanya apabila peringkat guess (kemudian, bilangan element) dinaikkan.")
        + MINI("b1-colloc")
        + TRY("we11")
        + KP([("Guess → satisfy the boundary conditions → force the residual to zero → [k]{u} = {r}.", "Guess → penuhi boundary condition → paksa residual menjadi sifar → [k]{u} = {r}."),
              ("Collocation: R(x<sub>k</sub>) = 0 at as many points as unknowns remain.", "Collocation: R(x<sub>k</sub>) = 0 pada bilangan titik yang sama dengan unknown yang tinggal."),
              ("Worked Example 1.1: a<sub>2</sub> = 2.5 × 10<sup>−6</sup>, a<sub>3</sub> = −1.25 × 10<sup>−7</sup>, a<sub>4</sub> = a<sub>5</sub> = 0, exact.", "Worked Example 1.1: a<sub>2</sub> = 2.5 × 10<sup>−6</sup>, a<sub>3</sub> = −1.25 × 10<sup>−7</sup>, a<sub>4</sub> = a<sub>5</sub> = 0, tepat.")])
        + QC("q4", "A cubic guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x² + a<sub>4</sub>x³ is used for the cantilever bar. At how many points must the residual be forced to zero?", "Guess kubik u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x² + a<sub>4</sub>x³ digunakan untuk cantilever bar. Pada berapa titik residual mesti dipaksa menjadi sifar?",
             [("a", "two", "dua"), ("b", "three", "tiga"), ("c", "four", "empat")],
             "a", "Four unknowns; the two boundary conditions give two equations, so two collocation points supply the rest.",
             "Empat unknown; dua boundary condition memberi dua persamaan, jadi dua titik collocation membekalkan bakinya.")
        + QC("q4b", "In Worked Example 1.1 the solution has a<sub>4</sub> = a<sub>5</sub> = 0. Why?", "Dalam Worked Example 1.1 penyelesaiannya mempunyai a<sub>4</sub> = a<sub>5</sub> = 0. Mengapa?",
             [("a", "The exact solution is a quadratic, so the cubic and quartic terms have nothing to add", "Penyelesaian tepat ialah kuadratik, jadi term kubik dan kuartik tidak menyumbang apa-apa"), ("b", "The collocation points were too close together", "Titik collocation terlalu rapat"), ("c", "The boundary conditions remove them", "Boundary condition menghapuskannya")],
             "a", "For uniform q the exact u is a quadratic, and a quartic guess contains every quadratic: the residual can be made zero everywhere, which needs a<sub>4</sub> = a<sub>5</sub> = 0. With a load the guess cannot hold, the answer would depend on the points chosen, as the figure above shows.",
             "Bagi q seragam, u tepat ialah kuadratik, dan guess kuartik mengandungi setiap kuadratik: residual boleh dijadikan sifar di mana-mana, yang memerlukan a<sub>4</sub> = a<sub>5</sub> = 0. Dengan load yang tidak dapat dimuatkan oleh guess, jawapan akan bergantung pada titik yang dipilih, seperti yang ditunjukkan oleh rajah di atas.")
    )
    S.append(("n4", "Collocation: guess, satisfy, force the residual to zero", "Collocation: teka, penuhi, paksa residual menjadi sifar", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("The weighted residual method (WRM) changes only step 3. Instead of making the residual zero at points, it makes integrals of the residual zero. "
          "If the residual should not exist, the area under it should not either:",
          "Weighted residual method (WRM) hanya mengubah langkah 3. Daripada menjadikan residual sifar pada titik, ia menjadikan integral residual sifar. "
          "Jika residual tidak sepatutnya wujud, luas di bawahnya pun tidak sepatutnya wujud:")
        + A.eq("b_area")
        + SB(P("One integral gives one equation. To get three, make three independent residuals first, by multiplying R with three independent <b>weight functions</b>, 1, x and x², and set each integral to zero:",
               "Satu integral memberi satu persamaan. Untuk mendapat tiga, bina tiga residual yang tidak bersandar dahulu, dengan mendarab R dengan tiga <b>weight function</b> yang tidak bersandar, 1, x dan x², dan samakan setiap integral dengan sifar:"))
        + A.eq("b_wrm_w", "(1.23)")
        + A.fig("fig_wrm_weights", "Three weighted residuals of one residual function (text Fig. 1.5).", "Tiga weighted residual bagi satu residual function (teks Rajah 1.5).", 440)
        + SB(P("Integrating term by term gives three algebraic equations, (1.24); with the two boundary equations, the system is", "Integration term demi term memberi tiga algebraic equation, (1.24); bersama dua persamaan boundary condition, sistemnya ialah"))
        + A.eq("b_wrm_res", "(1.24)") + A.eq("b_wrm_mat", "(1.26)")
        + SB(P("Worked Example 1.2 puts in the numbers and returns the same a<sub>i</sub> as Worked Example 1.1, again the exact solution, for the same reason:", "Worked Example 1.2 memasukkan nombor dan memulangkan a<sub>i</sub> yang sama seperti Worked Example 1.1, sekali lagi penyelesaian tepat, atas sebab yang sama:"))
        + A.eq("b_we12_k", "(1.27)")
        + H3("What the weight 1 buys: the reaction, exactly", "Apa yang diberi oleh weight 1: reaction, dengan tepat")
        + SB(P("Integrate the first weighted residual directly. The integral of EA d²u/dx² is EA du/dx at the ends, and EA du/dx|<sub>x=L</sub> = P is already satisfied, so", "Integrate weighted residual yang pertama secara terus. Integral bagi EA d²u/dx² ialah EA du/dx pada hujung-hujungnya, dan EA du/dx|<sub>x=L</sub> = P sudah dipenuhi, jadi"))
        + A.eq("b_react")
        + SB(P("The weight 1 is overall equilibrium of the bar: whatever the guess, the force at the support equals the end load plus the whole distributed load. "
               "The weight x does the same for the moment of the loads about x = 0, and makes the tip displacement exact. Collocation promises neither.",
               "Weight 1 ialah equilibrium keseluruhan bar: apa jua guess-nya, force pada support sama dengan end load ditambah keseluruhan distributed load. "
               "Weight x melakukan perkara yang sama bagi moment load terhadap x = 0, dan menjadikan tip displacement tepat. Collocation tidak menjanjikan satu pun daripadanya."))
        + H3("When the guess cannot hold the answer", "Apabila guess tidak dapat memuatkan jawapan")
        + SB(P("Give the bar a parabolic load and only a quadratic guess, so that neither method can be exact:", "Berikan bar satu parabolic load dan hanya guess kuadratik, supaya kedua-dua kaedah tidak mungkin tepat:"))
        + A.eq("b_para_load") + A.eq("b_para_a3") + A.eq("b_para_tip")
        + A.fig("fig_resid", "The residual of each method: zero at one point, or zero in area.", "Residual bagi setiap kaedah: sifar pada satu titik, atau sifar dari segi luas.", 560)
        + A.fig("fig_para_u", "Displacement and axial force: the weighted residual has the exact force at the support.", "Displacement dan axial force: weighted residual mempunyai force tepat pada support.", 560)
        + SB(P("Both are approximate: the tip is 10.0% low by collocation and 6.7% low by the weighted residual. But the weighted residual spreads the error over the whole bar and keeps the bar in equilibrium; "
               "that is why the finite element method is built on it.",
               "Kedua-duanya approximate: tip displacement 10.0% lebih rendah melalui collocation dan 6.7% lebih rendah melalui weighted residual. Tetapi weighted residual menyebarkan ralat ke seluruh bar dan mengekalkan bar dalam equilibrium; "
               "sebab itulah finite element method dibina di atasnya."))
        + MINI("b1-weight")
        + TRY("para resid")
        + MORE("bar-knob")
        + KP([("WRM: ∫ w<sub>i</sub> R dx = 0 for independent weights w<sub>i</sub>; one equation per weight.", "WRM: ∫ w<sub>i</sub> R dx = 0 bagi weight w<sub>i</sub> yang tidak bersandar; satu persamaan setiap weight."),
              ("Weight 1 = overall equilibrium: the support force is exact for any guess.", "Weight 1 = equilibrium keseluruhan: force pada support tepat bagi sebarang guess."),
              ("Parabolic load, quadratic guess: tip −10.0% (collocation), −6.7% (WRM); reaction 12.50 against 13.33 kN.", "Parabolic load, guess kuadratik: hujung −10.0% (collocation), −6.7% (WRM); reaction 12.50 berbanding 13.33 kN.")])
        + QC("q5", "In the weighted residual method, which weight makes the support reaction exact?", "Dalam weighted residual method, weight manakah yang menjadikan support reaction tepat?",
             [("a", "w = 1", "w = 1"), ("b", "w = x", "w = x"), ("c", "w = x²", "w = x²")],
             "a", "∫ 1 · R dx = EA du/dx|<sub>x=L</sub> − EA du/dx|<sub>x=0</sub> + ∫ q dx = 0 with EA du/dx|<sub>x=L</sub> = P gives EA du/dx|<sub>x=0</sub> = P + ∫ q dx: equilibrium of the whole bar.",
             "∫ 1 · R dx = EA du/dx|<sub>x=L</sub> − EA du/dx|<sub>x=0</sub> + ∫ q dx = 0 dengan EA du/dx|<sub>x=L</sub> = P memberi EA du/dx|<sub>x=0</sub> = P + ∫ q dx: equilibrium seluruh bar.")
        + QC("q5b", "Parabolic load, quadratic guess, and the single weight w = 1. Which result is exact?", "Parabolic load, guess kuadratik, dan satu weight sahaja, w = 1. Keputusan manakah yang tepat?",
             [("a", "The force at the support", "Force di support"), ("b", "The tip displacement", "Tip displacement"), ("c", "Neither of them", "Tiada satu pun")],
             "a", "Weight 1 is the equilibrium of the whole bar, so the force at the support is 13.33 kN, exact. The tip displacement is 6.7% low; it is the weight x that would make the tip exact.",
             "Weight 1 ialah equilibrium seluruh bar, jadi force di support ialah 13.33 kN, tepat. Tip displacement 6.7% lebih rendah; weight x yang akan menjadikan tip displacement tepat.")
    )
    S.append(("n5", "The weighted residual method", "Weighted residual method", body))

    # ---- n6 --------------------------------------------------------------
    body = (
        P("Every numerical method in this course follows one pipeline. Learn to see it, and each new topic is the same pipeline with a different equation:",
          "Setiap numerical method dalam kursus ini mengikut satu pipeline. Belajar melihatnya, dan setiap topik baharu ialah pipeline yang sama dengan persamaan yang berbeza:")
        + A.eq("b_pipeline")
        + H3("Three things still missing", "Tiga perkara yang masih kurang")
        + LI([("<b>One polynomial for the whole bar.</b> For a bar with a step in its area, two supports or a point load in its span, one smooth polynomial fits badly. FEM uses simple pieces, the elements, joined at nodes.",
               "<b>Satu polynomial untuk seluruh bar.</b> Bagi bar dengan perubahan luas, dua support atau point load di dalam rentangnya, satu polynomial licin tidak sesuai. FEM menggunakan kepingan mudah, iaitu element, yang disambungkan pada node."),
              ("<b>Constants with no meaning.</b> a<sub>3</sub> = −1.25 × 10<sup>−7</sup> means nothing to an engineer. FEM writes the guess with shape functions, so that the unknowns are the nodal displacements u<sub>i</sub>.",
               "<b>Pemalar tanpa makna.</b> a<sub>3</sub> = −1.25 × 10<sup>−7</sup> tidak bermakna kepada jurutera. FEM menulis guess dengan shape function, supaya unknown-nya ialah nodal displacement u<sub>i</sub>."),
              ("<b>Boundary conditions satisfied by hand.</b> Rows 1 and 2 of (1.26) were written separately. In FEM the force conditions appear by themselves after integration by parts, and the displacement conditions are imposed at the end.",
               "<b>Boundary condition dipenuhi secara manual.</b> Baris 1 dan 2 dalam (1.26) ditulis secara berasingan. Dalam FEM force condition muncul dengan sendiri selepas integration by parts, dan displacement condition dikenakan di akhir.")])
        + SB(P("The Galerkin method of Part 2 fixes all three. Its guess and its weights are the same functions, the shape functions:", "Galerkin method dalam Part 2 membetulkan ketiga-tiganya. Guess dan weight-nya ialah fungsi yang sama, iaitu shape function:"))
        + A.eq("b_gal_guess") + A.eq("b_gal_weight")
        + SB(P("and for one linear element it ends with the stiffness matrix you met in structural analysis:", "dan bagi satu linear element ia berakhir dengan stiffness matrix yang anda temui dalam analisis struktur:"))
        + A.eq("b_k_preview")
        + H3("The software side", "Bahagian perisian")
        + SB(P("The text closes each chapter with MATLAB code (§1.5). This course provides the same steps in Python, <code>fe_bar.py</code> (Explorer tab), and the Bar Explorer, which runs collocation, the weighted residual and the elements live. "
               "Use them to check a hand calculation, and to see what happens when the guess cannot contain the answer: the sine load below is such a case.",
               "Teks menutup setiap bab dengan kod MATLAB (§1.5). Kursus ini menyediakan langkah yang sama dalam Python, <code>fe_bar.py</code> (tab Explorer), dan Bar Explorer, yang menjalankan collocation, weighted residual dan element secara langsung. "
               "Gunakannya untuk menyemak pengiraan tangan, dan untuk melihat apa yang berlaku apabila guess tidak dapat memuatkan jawapan: sine load di bawah ialah satu kes sebegitu."))
        + TRY("sine")
        + MORE("bar-weights")
        + KP([("ODE + BCs → guess → R ≠ 0 → force R to zero → [k]{u} = {r} → solve.", "ODE + BC → guess → R ≠ 0 → paksa R menjadi sifar → [k]{u} = {r} → selesaikan."),
              ("FEM = weighted residual with piecewise shape functions as both guess and weight (Galerkin).", "FEM = weighted residual dengan piecewise shape function sebagai guess dan weight sekali gus (Galerkin)."),
              ("Next: shape functions, integration by parts, [k] = (EA/L)[1 −1; −1 1], assembly.", "Seterusnya: shape function, integration by parts, [k] = (EA/L)[1 −1; −1 1], assembly.")])
        + QC("q6", "In the Galerkin method of Part 2, what are the weight functions?", "Dalam Galerkin method dalam Part 2, apakah weight function-nya?",
             [("a", "1, x and x², as in Worked Example 1.2", "1, x dan x², seperti dalam Worked Example 1.2"), ("b", "The shape functions themselves", "Shape function itu sendiri"), ("c", "The residual R(x)", "Residual R(x)")],
             "b", "Galerkin uses the same functions twice: the guess is u = ΣN<sub>i</sub>u<sub>i</sub> and the weights are w<sub>i</sub> = N<sub>i</sub>. One weight for each unknown nodal displacement gives a square system.",
             "Galerkin menggunakan fungsi yang sama dua kali: guess-nya ialah u = ΣN<sub>i</sub>u<sub>i</sub> dan weight-nya ialah w<sub>i</sub> = N<sub>i</sub>. Satu weight bagi setiap nodal displacement yang tidak diketahui memberi sistem segi empat sama.")
        + QC("q6b", "Which of the three gaps do shape functions close?", "Antara tiga kekurangan itu, yang manakah ditutup oleh shape function?",
             [("a", "The unknowns become nodal displacements, numbers an engineer can read", "Unknown menjadi nodal displacement, iaitu nombor yang boleh dibaca oleh jurutera"), ("b", "The differential equation is no longer needed", "Differential equation tidak lagi diperlukan"), ("c", "The bar no longer needs a support", "Bar tidak lagi memerlukan support")],
             "a", "With u = ΣN<sub>i</sub>u<sub>i</sub> each unknown is the displacement of a node, not a constant such as a<sub>3</sub>. The equation is still the starting point, and at least one essential condition is still needed.",
             "Dengan u = ΣN<sub>i</sub>u<sub>i</sub>, setiap unknown ialah displacement satu node, bukan pemalar seperti a<sub>3</sub>. Persamaan itu masih titik permulaan, dan sekurang-kurangnya satu essential condition masih diperlukan.")
    )
    S.append(("n6", "From weighted residuals to finite elements", "Daripada weighted residual kepada finite element", body))
    return S


RECALL = [
    QC("r1", "Recall · a steel rod of length L, area A and modulus E carries an axial force F. Its elongation is", "Ingat semula · rod keluli dengan panjang L, luas A dan modulus E membawa axial force F. Pemanjangannya ialah",
       [("a", "FL/(EA)", "FL/(EA)"), ("b", "FA/(EL)", "FA/(EL)"), ("c", "EA/(FL)", "EA/(FL)")],
       "a", "δ = FL/(EA): stress F/A divided by E gives the strain, times L the elongation. The axial stiffness of the rod is therefore EA/L, the number that appears in [k] in Part 2.",
       "δ = FL/(EA): stress F/A dibahagi E memberi strain, didarab L memberi pemanjangan. Axial stiffness rod itu ialah EA/L, nombor yang muncul dalam [k] dalam Part 2."),
    QC("r2", "Recall · strain in a bar whose cross-sections move by u(x) is", "Ingat semula · strain dalam bar yang keratannya bergerak sebanyak u(x) ialah",
       [("a", "u/L", "u/L"), ("b", "du/dx", "du/dx"), ("c", "d²u/dx²", "d²u/dx²")],
       "b", "ε = du/dx: the change of length of a short piece dx divided by dx. u/L is the average strain only when ε is constant.",
       "ε = du/dx: perubahan panjang sekeping pendek dx dibahagi dx. u/L ialah purata strain hanya apabila ε malar."),
]

QUICK = [
    MCQ("a1", "All numerical methods for differential equations (FEM, FDM, BEM, meshfree) share one idea. Which?", "Semua numerical method untuk differential equation (FEM, FDM, BEM, meshfree) berkongsi satu idea. Yang mana?",
        [("a", "They convert the equation into simultaneous algebraic equations [k]{u} = {r}", "Menukar persamaan kepada simultaneous algebraic equation [k]{u} = {r}"), ("b", "They divide the domain into elements", "Membahagi domain kepada element"), ("c", "They use integration by parts", "Menggunakan integration by parts")], "a",
        "The conversion to a matrix system is common to all; elements belong to FEM, and integration by parts to Galerkin-type methods.",
        "Penukaran kepada matrix system adalah sama bagi semua; element khusus untuk FEM, dan integration by parts untuk kaedah jenis Galerkin."),
    MCQ("a2", "Which boundary condition of the cantilever bar is a natural (force) condition?", "Boundary condition manakah bagi cantilever bar ialah natural (force) condition?",
        [("a", "u = 0 at x = 0", "u = 0 pada x = 0"), ("b", "EA du/dx = P at x = L", "EA du/dx = P pada x = L"), ("c", "both", "kedua-duanya")], "b",
        "EA du/dx is the axial force: a condition on it is a force (natural) condition. u = 0 prescribes the displacement: essential.",
        "EA du/dx ialah axial force: condition ke atasnya ialah force (natural) condition. u = 0 menetapkan displacement: essential."),
    MCQ("a3", "In the derivation of (2.8), why can the right-face force be written F + dF?", "Dalam penerbitan (2.8), mengapa force pada muka kanan boleh ditulis F + dF?",
        [("a", "Taylor series with the higher-order terms neglected for small dx", "Taylor series dengan term peringkat tinggi diabaikan bagi dx yang kecil"), ("b", "The force is constant along the bar", "Force adalah malar di sepanjang bar"), ("c", "Hooke’s law", "Hooke’s law")], "a",
        "The change of F across dx is unknown but continuous, so a Taylor series represents it; for small dx only the first-order term matters.",
        "Perubahan F merentasi dx tidak diketahui tetapi selanjar, jadi Taylor series mewakilinya; bagi dx yang kecil hanya term peringkat pertama penting."),
    MCQ("a4", "Collocation with a quartic guess reproduced the exact solution in Worked Example 1.1 because", "Collocation dengan guess kuartik menghasilkan semula penyelesaian tepat dalam Worked Example 1.1 kerana",
        [("a", "three collocation points are always enough", "tiga titik collocation sentiasa cukup"), ("b", "the exact solution is a quadratic, which the quartic contains", "penyelesaian tepat ialah kuadratik, yang terkandung dalam kuartik"), ("c", "the load is a point load", "load ialah point load")], "b",
        "When the guess contains the exact solution, the residual can vanish everywhere and every method finds it. Otherwise the answer is approximate.",
        "Apabila guess mengandungi penyelesaian tepat, residual boleh menjadi sifar di seluruh bar dan setiap kaedah menemuinya. Jika tidak, jawapannya approximate."),
    MCQ("a5", "With a parabolic load and a quadratic guess, the weighted residual gives the support force 13.33 kN and collocation 12.50 kN. The exact value is", "Dengan parabolic load dan guess kuadratik, weighted residual memberi force pada support 13.33 kN dan collocation 12.50 kN. Nilai tepatnya ialah",
        [("a", "12.50 kN", "12.50 kN"), ("b", "13.33 kN", "13.33 kN"), ("c", "between the two", "di antara kedua-duanya")], "b",
        "P + q<sub>0</sub>L/3 = 10 + 2(5)/3 = 13.33 kN. The weight 1 enforces overall equilibrium, so the weighted residual has it exactly, whatever the guess.",
        "P + q<sub>0</sub>L/3 = 10 + 2(5)/3 = 13.33 kN. Weight 1 memaksa equilibrium keseluruhan, jadi weighted residual mendapatnya dengan tepat, apa jua guess-nya."),
    MCQ("a6", "Which is NOT one of the things the Galerkin finite element method improves over the basic WRM?", "Yang manakah BUKAN salah satu perkara yang diperbaiki oleh Galerkin finite element method berbanding WRM asas?",
        [("a", "Unknowns become nodal displacements", "Unknown menjadi nodal displacement"), ("b", "The bar is split into elements", "Bar dibahagi kepada element"), ("c", "The answer becomes exact for any load", "Jawapan menjadi tepat bagi sebarang load")], "c",
        "Galerkin FEM is still approximate between the nodes; it improves the form of the guess (pieces, nodal dofs) and the treatment of boundary conditions.",
        "Galerkin FEM masih approximate di antara node; ia memperbaiki bentuk guess (kepingan, nodal dof) dan cara boundary condition dikendalikan."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="3" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student solves EA d²u/dx² = −q for a cantilever bar fixed at x = 0 with an end load P at x = L. One line contains the slip. Which one?",
        "Seorang pelajar menyelesaikan EA d²u/dx² = −q bagi cantilever bar yang tetap pada x = 0 dengan end load P pada x = L. Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>' + B("Integrate once: EA du/dx = −qx + C<sub>1</sub>.", "Integrate sekali: EA du/dx = −qx + C<sub>1</sub>.") + '</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("Integrate again: EA u = −qx²/2 + C<sub>1</sub>x + C<sub>2</sub>.", "Integrate sekali lagi: EA u = −qx²/2 + C<sub>1</sub>x + C<sub>2</sub>.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("At the free end the bar is unloaded, so EA du/dx = 0 at x = L, giving C<sub>1</sub> = qL.", "Di hujung bebas, bar tidak dibebani, jadi EA du/dx = 0 pada x = L, memberi C<sub>1</sub> = qL.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>' + B("u(0) = 0 gives C<sub>2</sub> = 0.", "u(0) = 0 memberi C<sub>2</sub> = 0.") + '</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>u(L) = qL²/(2EA).</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 3: the end x = L carries P, so the natural condition is EA du/dx = P there, giving C<sub>1</sub> = P + qL and u(L) = (PL + qL²/2)/EA. Lines 4 and 5 follow correctly from the wrong constant, which is why a units-and-equilibrium check at the end (F(0) should be P + qL) catches the slip.",
        "Baris 3: hujung x = L membawa P, jadi natural condition di situ ialah EA du/dx = P, memberi C<sub>1</sub> = P + qL dan u(L) = (PL + qL²/2)/EA. Baris 4 dan 5 menyusul dengan betul daripada pemalar yang salah, sebab itulah semakan unit dan equilibrium di akhir (F(0) sepatutnya P + qL) menangkap kesilapan itu.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function sci(v,d){ var t=v.toExponential(d).split("e"); return t[0]+" × 10<sup>"+String(+t[1]).replace("-","−")+"</sup>"; }
  EX.define("b1", {
    gen: function(r){ return {E:pick(r,[200e6,70e6,30e6]), A:pick(r,[0.002,0.005,0.01,0.04]), L:pick(r,[2,3,4,5,6]), P:pick(r,[5,10,20,50]), q:pick(r,[1,2,3,5])}; },
    text: function(P){ return bi("Cantilever bar fixed at x = 0: E = "+N(sci(P.E,1))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m², L = "+N(P.L)+" m, end load P = "+N(P.P)+" kN at x = L, uniform q = "+N(P.q)+" kN m<sup>−1</sup>. Find the axial force and stress at the support and the tip displacement (in units of 10<sup>−6</sup> m).",
                                   "Cantilever bar tetap pada x = 0: E = "+N(sci(P.E,1))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m², L = "+N(P.L)+" m, end load P = "+N(P.P)+" kN pada x = L, q seragam = "+N(P.q)+" kN m<sup>−1</sup>. Cari axial force dan stress pada support serta tip displacement (dalam unit 10<sup>−6</sup> m)."); },
    fields: [{id:"F0", label:["F(0)","F(0)"], unit:"kN", fn:function(P){ return P.P+P.q*P.L; }, atol:0.01, rtol:0.002},
             {id:"s0", label:["σ(0)","σ(0)"], unit:"kN/m²", fn:function(P){ return (P.P+P.q*P.L)/P.A; }, rtol:0.005},
             {id:"uL", label:["u(L)","u(L)"], unit:"× 10⁻⁶ m", fn:function(P){ return 1e6*(P.P*P.L+P.q*P.L*P.L/2)/(P.E*P.A); }, rtol:0.005}],
    hints: [function(P){ return bi("(1.4): u = [(P + qL)x − qx²/2]/EA, and F = EA du/dx = P + q(L − x).", "(1.4): u = [(P + qL)x − qx²/2]/EA, dan F = EA du/dx = P + q(L − x)."); },
            function(P){ return bi("EA = "+fmt(P.E*P.A,0)+" kN. F(0) = P + qL; σ = F/A; u(L) = (PL + qL²/2)/EA.", "EA = "+fmt(P.E*P.A,0)+" kN. F(0) = P + qL; σ = F/A; u(L) = (PL + qL²/2)/EA."); }],
    solution: function(P){ var EA=P.E*P.A, F0=P.P+P.q*P.L, uL=(P.P*P.L+P.q*P.L*P.L/2)/EA;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">EA = "+fmt(EA,0)+" kN<br>F(0) = "+P.P+" + "+P.q+" × "+P.L+" = "+fmt(F0,2)+" kN<br>σ(0) = "+fmt(F0,2)+" / "+P.A+" = "+fmt(F0/P.A,1)+" kN/m²<br>u(L) = ("+P.P+" × "+P.L+" + "+P.q+" × "+P.L+"² / 2) / "+fmt(EA,0)+" = "+fmt(uL*1e6,4)+" × 10⁻⁶ m</p>"; }
  });
  EX.define("b2", {
    gen: function(r){ return {L:pick(r,[2,3,4,5,6]), P:pick(r,[4,5,10,20]), q0:pick(r,[2,3,6,8,12])}; },
    text: function(P){ return bi("Cantilever bar, L = "+N(P.L)+" m, end load P = "+N(P.P)+" kN, triangular load q = "+N(P.q0)+"x/L kN m<sup>−1</sup>. Quadratic guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x², with u(0) = 0, EA du/dx|<sub>x=L</sub> = P and collocation at x = L/2. Give EA·a<sub>2</sub>, EA·a<sub>3</sub> and EA·u(L) (EA cancels out).",
                                   "Cantilever bar, L = "+N(P.L)+" m, end load P = "+N(P.P)+" kN, triangular load q = "+N(P.q0)+"x/L kN m<sup>−1</sup>. Guess kuadratik u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x², dengan u(0) = 0, EA du/dx|<sub>x=L</sub> = P dan collocation pada x = L/2. Beri EA·a<sub>2</sub>, EA·a<sub>3</sub> dan EA·u(L) (EA terbatal)."); },
    fields: [{id:"a2", label:["EA·a<sub>2</sub>","EA·a<sub>2</sub>"], unit:"kN", fn:function(P){ return P.P+P.q0*P.L/2; }, atol:0.01, rtol:0.002},
             {id:"a3", label:["EA·a<sub>3</sub>","EA·a<sub>3</sub>"], unit:"kN/m", fn:function(P){ return -P.q0/4; }, atol:0.005, rtol:0.002},
             {id:"uL", label:["EA·u(L)","EA·u(L)"], unit:"kN m", fn:function(P){ return P.P*P.L+P.q0*P.L*P.L/4; }, atol:0.01, rtol:0.002}],
    hints: [function(P){ return bi("R(x) = EA d²u/dx² + q = 2EA a<sub>3</sub> + q<sub>0</sub>x/L. Set R(L/2) = 0.", "R(x) = EA d²u/dx² + q = 2EA a<sub>3</sub> + q<sub>0</sub>x/L. Tetapkan R(L/2) = 0."); },
            function(P){ return bi("2EA a<sub>3</sub> + q<sub>0</sub>/2 = 0 → EA a<sub>3</sub> = −q<sub>0</sub>/4. Then EA(a<sub>2</sub> + 2a<sub>3</sub>L) = P.", "2EA a<sub>3</sub> + q<sub>0</sub>/2 = 0 → EA a<sub>3</sub> = −q<sub>0</sub>/4. Kemudian EA(a<sub>2</sub> + 2a<sub>3</sub>L) = P."); }],
    solution: function(P){ var a3=-P.q0/4, a2=P.P-2*a3*P.L;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">EA a<sub>3</sub> = −"+P.q0+"/4 = "+fmt(a3,3)+" kN/m<br>EA a<sub>2</sub> = P − 2(EA a<sub>3</sub>)L = "+P.P+" + "+fmt(-2*a3*P.L,3)+" = "+fmt(a2,3)+" kN<br>EA u(L) = EA(a<sub>2</sub>L + a<sub>3</sub>L²) = "+fmt(a2*P.L+a3*P.L*P.L,3)+" kN m<br>"+bi("Exact: EA u(L) = PL + q<sub>0</sub>L²/3 = ","Tepat: EA u(L) = PL + q<sub>0</sub>L²/3 = ")+fmt(P.P*P.L+P.q0*P.L*P.L/3,3)+"</p>"; }
  });
  EX.define("b3", {
    gen: function(r){ return {L:pick(r,[2,3,4,5,6]), P:pick(r,[4,5,10,20]), q0:pick(r,[2,3,6,9,12]), load:pick(r,["parabolic","triangular"])}; },
    text: function(P){ var d = P.load==="parabolic" ? "q<sub>0</sub>(x/L)²" : "q<sub>0</sub>x/L";
      return bi("Cantilever bar, L = "+N(P.L)+" m, P = "+N(P.P)+" kN, "+P.load+" load q = "+d+" with q<sub>0</sub> = "+N(P.q0)+" kN m<sup>−1</sup>. Quadratic guess, u(0) = 0, EA du/dx|<sub>x=L</sub> = P, and one weighted residual with the weight 1. Give EA·a<sub>3</sub>, the support force EA·a<sub>2</sub> and EA·u(L).",
                "Cantilever bar, L = "+N(P.L)+" m, P = "+N(P.P)+" kN, load "+P.load+" q = "+d+" dengan q<sub>0</sub> = "+N(P.q0)+" kN m<sup>−1</sup>. Guess kuadratik, u(0) = 0, EA du/dx|<sub>x=L</sub> = P, dan satu weighted residual dengan weight 1. Beri EA·a<sub>3</sub>, force pada support EA·a<sub>2</sub> dan EA·u(L)."); },
    fields: [{id:"a3", label:["EA·a<sub>3</sub>","EA·a<sub>3</sub>"], unit:"kN/m", fn:function(P){ var Q=P.q0*P.L*(P.load==="parabolic"?1/3:1/2); return -Q/(2*P.L); }, atol:0.005, rtol:0.002},
             {id:"a2", label:["EA·a<sub>2</sub>","EA·a<sub>2</sub>"], unit:"kN", fn:function(P){ var Q=P.q0*P.L*(P.load==="parabolic"?1/3:1/2); return P.P+Q; }, atol:0.01, rtol:0.002},
             {id:"uL", label:["EA·u(L)","EA·u(L)"], unit:"kN m", fn:function(P){ var Q=P.q0*P.L*(P.load==="parabolic"?1/3:1/2); return P.P*P.L+Q*P.L/2; }, atol:0.01, rtol:0.002}],
    hints: [function(P){ return bi("∫<sub>0</sub><sup>L</sup> (2EA a<sub>3</sub> + q) dx = 0 → 2EA a<sub>3</sub>L + Q = 0, where Q = ∫q dx is the total load ("+(P.load==="parabolic"?"q<sub>0</sub>L/3":"q<sub>0</sub>L/2")+").",
                                      "∫<sub>0</sub><sup>L</sup> (2EA a<sub>3</sub> + q) dx = 0 → 2EA a<sub>3</sub>L + Q = 0, dengan Q = ∫q dx ialah jumlah load ("+(P.load==="parabolic"?"q<sub>0</sub>L/3":"q<sub>0</sub>L/2")+")."); },
            function(P){ return bi("EA a<sub>2</sub> = P − 2(EA a<sub>3</sub>)L = P + Q: the support force is exact. EA u(L) = EA a<sub>2</sub>L + EA a<sub>3</sub>L².", "EA a<sub>2</sub> = P − 2(EA a<sub>3</sub>)L = P + Q: force pada support tepat. EA u(L) = EA a<sub>2</sub>L + EA a<sub>3</sub>L²."); }],
    solution: function(P){ var Q=P.q0*P.L*(P.load==="parabolic"?1/3:1/2), a3=-Q/(2*P.L), a2=P.P+Q;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">Q = "+fmt(Q,3)+" kN<br>EA a<sub>3</sub> = −Q/(2L) = "+fmt(a3,4)+" kN/m<br>EA a<sub>2</sub> = P + Q = "+fmt(a2,3)+" kN<br>EA u(L) = "+fmt(a2,3)+" × "+P.L+" + ("+fmt(a3,4)+") × "+P.L+"² = "+fmt(a2*P.L+a3*P.L*P.L,3)+" kN m</p>"; }
  });
  EX.define("b4", {
    gen: function(r){ return {EA:pick(r,[1e6,2e6,4e6,8e6]), L:pick(r,[2,3,4,5]), q:pick(r,[1,2,3,4])}; },
    text: function(P){ return bi("Quartic guess (1.5), uniform q = "+N(P.q)+" kN m<sup>−1</sup>, EA = "+N(sci(P.EA,0))+" kN, L = "+N(P.L)+" m. For the weighted residual with the weight x, ∫<sub>0</sub><sup>L</sup> x R dx = 0, give the coefficients of a<sub>3</sub>, a<sub>4</sub>, a<sub>5</sub> and the right-hand side, as in row 4 of (1.26).",
                                   "Guess kuartik (1.5), q seragam = "+N(P.q)+" kN m<sup>−1</sup>, EA = "+N(sci(P.EA,0))+" kN, L = "+N(P.L)+" m. Bagi weighted residual dengan weight x, ∫<sub>0</sub><sup>L</sup> x R dx = 0, beri pekali a<sub>3</sub>, a<sub>4</sub>, a<sub>5</sub> dan sebelah kanan, seperti baris 4 dalam (1.26)."); },
    fields: [{id:"k3", label:["k<sub>43</sub>","k<sub>43</sub>"], fn:function(P){ return P.EA*P.L*P.L; }, rtol:0.003},
             {id:"k4", label:["k<sub>44</sub>","k<sub>44</sub>"], fn:function(P){ return 2*P.EA*Math.pow(P.L,3); }, rtol:0.003},
             {id:"k5", label:["k<sub>45</sub>","k<sub>45</sub>"], fn:function(P){ return 3*P.EA*Math.pow(P.L,4); }, rtol:0.003},
             {id:"r4", label:["r<sub>4</sub>","r<sub>4</sub>"], unit:"kN m", fn:function(P){ return -P.q*P.L*P.L/2; }, atol:0.01, rtol:0.003}],
    hints: [function(P){ return bi("x R = EA(2a<sub>3</sub>x + 6a<sub>4</sub>x² + 12a<sub>5</sub>x³) + qx. Integrate each term from 0 to L.", "x R = EA(2a<sub>3</sub>x + 6a<sub>4</sub>x² + 12a<sub>5</sub>x³) + qx. Integrate setiap term dari 0 hingga L."); },
            function(P){ return bi("∫2x dx = L², ∫6x² dx = 2L³, ∫12x³ dx = 3L⁴, ∫qx dx = qL²/2, which moves to the right with a minus sign.", "∫2x dx = L², ∫6x² dx = 2L³, ∫12x³ dx = 3L⁴, ∫qx dx = qL²/2, yang berpindah ke kanan dengan tanda negatif."); }],
    solution: function(P){ return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">k<sub>43</sub> = EA L² = "+sci(P.EA*P.L*P.L,3)+"<br>k<sub>44</sub> = 2EA L³ = "+sci(2*P.EA*Math.pow(P.L,3),3)+"<br>k<sub>45</sub> = 3EA L⁴ = "+sci(3*P.EA*Math.pow(P.L,4),3)+"<br>r<sub>4</sub> = −qL²/2 = "+fmt(-P.q*P.L*P.L/2,2)+" kN m</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Exact solution of a cantilever bar", "Penyelesaian tepat bagi cantilever bar"), 3),
    ("b2", ("Collocation with a quadratic guess", "Collocation dengan guess kuadratik"), 4),
    ("b3", ("One weighted residual: the support force", "Satu weighted residual: force pada support"), 4),
    ("b4", ("A row of the weighted residual matrix", "Satu baris matrix weighted residual"), 4),
]

LAB_TASKS = [
    ("we11", ("Tab 1: Press Worked Example 1.1 (collocation, quartic guess). Read a<sub>1</sub> … a<sub>5</sub> and the tip displacement.", "Tab 1: Tekan Worked Example 1.1 (collocation, guess kuartik). Baca a<sub>1</sub> … a<sub>5</sub> dan tip displacement."),
             ("detected when the Worked Example 1.1 button is pressed", "dikesan apabila butang Worked Example 1.1 ditekan")),
    ("para", ("Tab 1: Parabolic load, quadratic guess: compare collocation with the weighted residual. Which gives the exact force at the support?", "Tab 1: Parabolic load, guess kuadratik: bandingkan collocation dengan weighted residual. Yang mana memberi force tepat pada support?"),
             ("detected when both methods have been shown for that case", "dikesan apabila kedua-dua kaedah telah ditunjukkan untuk kes itu")),
    ("resid", ("Tab 1: Same case, weighted residual: plot R(x). Where is it zero, and what about its area?", "Tab 1: Kes yang sama, weighted residual: plot R(x). Di mana ia sifar, dan bagaimana dengan luasnya?"),
              ("detected when R(x) is shown for that case", "dikesan apabila R(x) ditunjukkan untuk kes itu")),
    ("sine", ("Tab 1: Sine load, collocation: raise the degree until the tip error is below 0.1%. Which degree?", "Tab 1: Sine load, collocation: naikkan darjah sehingga ralat hujung di bawah 0.1%. Darjah berapa?"),
             ("detected when the tip error falls below 0.1%", "dikesan apabila ralat hujung jatuh di bawah 0.1%")),
]

GLOSSARY = [
    ("finite element method (FEM)", "A numerical method that approximates the solution of an ODE or PDE by splitting the domain into elements joined at nodes and interpolating the unknowns with shape functions.", "Numerical method yang memberi approximate solution bagi ODE atau PDE dengan membahagi domain kepada element yang disambung pada node dan meng-interpolate unknown dengan shape function."),
    ("numerical method", "Any method that turns a differential equation into simultaneous algebraic equations [k]{u} = {r} for a computer to solve.", "Sebarang kaedah yang menukar differential equation kepada simultaneous algebraic equation [k]{u} = {r} untuk diselesaikan oleh komputer."),
    ("ODE · PDE", "Ordinary differential equation (one independent variable, here x) · partial differential equation (several, such as x and y).", "Ordinary differential equation (satu independent variable, di sini x) · partial differential equation (beberapa, seperti x dan y)."),
    ("bar", "A straight member that carries only axial load; its unknown is the axial displacement u(x).", "Member lurus yang membawa axial load sahaja; unknown-nya ialah axial displacement u(x)."),
    ("axial force F", "F = EA du/dx, tension positive; F = P + q(L − x) in the cantilever bar.", "F = EA du/dx, tegangan positif; F = P + q(L − x) dalam cantilever bar."),
    ("distributed axial load q(x)", "Force per unit length acting along the bar (kN m<sup>−1</sup>), such as self-weight of a hanger or skin friction on a pile.", "Force per unit panjang yang bertindak di sepanjang bar (kN m<sup>−1</sup>), seperti berat sendiri hanger atau skin friction pada cerucuk."),
    ("differential element", "A slice of length dx whose equilibrium, with a first-order Taylor series for the change of force, gives the ODE.", "Hirisan sepanjang dx yang equilibrium-nya, dengan Taylor series peringkat pertama untuk perubahan force, memberi ODE."),
    ("domain equation · strong form", "The ODE that holds at every point inside the bar, EA d²u/dx² = −q.", "ODE yang dipenuhi pada setiap titik di dalam bar, EA d²u/dx² = −q."),
    ("natural (force) boundary condition", "A known end force, EA du/dx = F; in Galerkin FEM it appears by itself after integration by parts.", "Force hujung yang diketahui, EA du/dx = F; dalam Galerkin FEM ia muncul dengan sendiri selepas integration by parts."),
    ("essential (displacement) boundary condition", "A known end displacement, u = ū; it must be imposed, and at least one is needed for a unique solution.", "Displacement hujung yang diketahui, u = ū; ia mesti dikenakan, dan sekurang-kurangnya satu diperlukan untuk penyelesaian unik."),
    ("well-posed problem", "An ODE with enough boundary conditions of the right kind for exactly one solution: two for the bar, at least one essential.", "ODE dengan boundary condition yang cukup dan daripada jenis yang betul untuk tepat satu penyelesaian: dua untuk bar, sekurang-kurangnya satu essential."),
    ("guessed (trial) solution", "An assumed form with unknown constants, such as u = a<sub>1</sub> + a<sub>2</sub>x + … + a<sub>5</sub>x⁴.", "Bentuk andaian dengan pemalar yang tidak diketahui, seperti u = a<sub>1</sub> + a<sub>2</sub>x + … + a<sub>5</sub>x⁴."),
    ("residual R(x)", "What is left when the guess is put into the domain equation, R = EA d²u/dx² + q; zero everywhere only for the exact solution.", "Apa yang tinggal apabila guess dimasukkan ke dalam domain equation, R = EA d²u/dx² + q; sifar di mana-mana hanya bagi penyelesaian tepat."),
    ("collocation", "Forcing the residual to zero at chosen points, one equation per point.", "Memaksa residual menjadi sifar pada titik yang dipilih, satu persamaan setiap titik."),
    ("weighted residual method (WRM)", "Forcing ∫ w<sub>i</sub> R dx to zero for independent weight functions w<sub>i</sub>, one equation per weight.", "Memaksa ∫ w<sub>i</sub> R dx menjadi sifar bagi weight function w<sub>i</sub> yang tidak bersandar, satu persamaan setiap weight."),
    ("weight function", "The function that multiplies the residual before integration: 1, x, x² in the basic WRM; the shape functions in Galerkin.", "Fungsi yang mendarab residual sebelum integration: 1, x, x² dalam WRM asas; shape function dalam Galerkin."),
    ("indicial notation k<sub>ij</sub>u<sub>j</sub> = r<sub>i</sub>", "The matrix equation written with indices; a repeated index j means a sum over j.", "Persamaan matrix yang ditulis dengan indeks; indeks berulang j bermaksud hasil tambah bagi semua nilai j."),
    ("closed-form (exact) solution", "A solution as a formula, such as (1.4); the yardstick for checking a numerical method.", "Penyelesaian dalam bentuk formula, seperti (1.4); kayu ukur untuk menyemak numerical method."),
    ("convergence", "The numerical answer approaching the exact one as the order of the guess, or the number of elements, is raised.", "Jawapan berangka menghampiri jawapan tepat apabila peringkat guess, atau bilangan element, dinaikkan."),
    ("Galerkin method", "The weighted residual method with the shape functions as weights; the basis of FEM (Part 2).", "Weighted residual method dengan shape function sebagai weight; asas FEM (Part 2)."),
]


def short_notes(A):
    return (
        "<h3>§2 " + B("The bar ODE", "Bar ODE") + "</h3>" + A.eq("b_equil", "(2.1)–(2.2)", 0.45) + A.eq("b_F", None, 0.45) + A.eq("b_ode", "(2.8)", 0.5)
        + LI([("Natural: EA du/dx given. Essential: u given. At least one essential.", "Natural: EA du/dx diberi. Essential: u diberi. Sekurang-kurangnya satu essential.")])
        + "<h3>§3 " + B("Exact solution", "Penyelesaian tepat") + "</h3>" + A.eq("b_exact", "(1.4)", 0.5) + A.eq("b_force_exact", None, 0.5)
        + P("Worked example: EA = 8 × 10⁶ kN, L = 5 m, P = 10 kN, q = 2 kN/m → u(L) = 9.375 × 10<sup>−6</sup> m, F(0) = 20 kN.", "Worked example: EA = 8 × 10⁶ kN, L = 5 m, P = 10 kN, q = 2 kN/m → u(L) = 9.375 × 10<sup>−6</sup> m, F(0) = 20 kN.")
        + "<h3>§4 Collocation</h3>" + A.eq("b_resid", "(1.9)", 0.45) + A.eq("b_colloc", "(1.11)", 0.45)
        + "<h3>§5 " + B("Weighted residual", "Weighted residual") + "</h3>" + A.eq("b_wrm_w", "(1.23)", 0.45) + A.eq("b_react", None, 0.4)
        + LI([("Parabolic load, quadratic guess: u(L) −10.0% (collocation), −6.7% (WRM); support force 12.50 vs 13.33 kN (exact).", "Parabolic load, guess kuadratik: u(L) −10.0% (collocation), −6.7% (WRM); force pada support 12.50 berbanding 13.33 kN (tepat).")])
        + "<h3>§6 " + B("Pipeline", "Pipeline") + "</h3>" + A.eq("b_pipeline", None, 0.42)
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan berkotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("Derive and solve", "Terbit dan selesaikan") + '</td><td>' + B("A bar, its supports and loads; wanted: the ODE, the boundary conditions, u(x), F(x).", "Bar, support dan load-nya; dikehendaki: ODE, boundary condition, u(x), F(x).") + '</td><td>' + B("Sketch the slice, equilibrium, Hooke, integrate twice. Trap: EA du/dx = 0 at an end that carries a load.", "Lakar hirisan, equilibrium, Hooke, integrate dua kali. Perangkap: EA du/dx = 0 pada hujung yang membawa load.") + '</td></tr>'
    + '<tr><td>' + B("Collocation", "Collocation") + '</td><td>' + B("A guess and the collocation points; wanted: [k]{a} = {r} and the a<sub>i</sub>.", "Guess dan titik collocation; dikehendaki: [k]{a} = {r} dan a<sub>i</sub>.") + '</td><td>' + B("Two boundary rows first, then R(x<sub>k</sub>) = 0. Trap: q moved to the right without its minus sign.", "Dua baris boundary condition dahulu, kemudian R(x<sub>k</sub>) = 0. Perangkap: q dipindahkan ke kanan tanpa tanda negatifnya.") + '</td></tr>'
    + '<tr><td>' + B("Weighted residual", "Weighted residual") + '</td><td>' + B("A guess and the weights; wanted: the integrated equations and the solution.", "Guess dan weight; dikehendaki: persamaan ter-integrate dan penyelesaian.") + '</td><td>' + B("Multiply, integrate term by term, check the support force against the total load. Trap: integrating R without the weight.", "Darab, integrate term demi term, semak force pada support dengan jumlah load. Perangkap: meng-integrate R tanpa weight.") + '</td></tr></table></div>'
    + P("Units follow the text: kN and m, so EA is in kN and u in m.", "Unit mengikut teks: kN dan m, jadi EA dalam kN dan u dalam m.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: hanger, ODE and exact solution ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · A steel hanger: the ODE, its boundary conditions and the exact solution", "Contoh 1 · Hanger keluli: ODE, boundary condition dan penyelesaian tepat") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> derive (2.8), classify the conditions, solve by integration</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §2.2 and (1.4), new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel hanger 4 m long, of area 5 × 10<sup>−4</sup> m², hangs from a ceiling and carries 50 kN at its lower end. Steel has E = 200 × 10<sup>6</sup> kN m<sup>−2</sup> and unit weight 77 kN m<sup>−3</sup>. With x measured down from the ceiling, '
         '(a) derive the differential equation of the hanger from the equilibrium of a slice dx, (b) state its boundary conditions and their kind, (c) solve for u(x) and find the elongation and the largest stress.</div>')
    body = (head + q + A.fig("fig_hanger", "The hanger of Example 1.", "Hanger bagi Contoh 1.", 170)
            + PIC("The hanger is the cantilever bar of the text turned vertical: fixed at x = 0, its self-weight is a uniform axial load q = γA along +x, and the 50 kN is the end load P. The top section carries everything below it, so the largest force and stress are at the ceiling; the self-weight is small, 0.154 kN against 50 kN, so expect almost the elongation of a weightless rod, PL/EA = 2.0 mm.",
                  "Hanger ini ialah cantilever bar dalam teks yang dipusingkan menegak: tetap pada x = 0, berat sendirinya ialah axial load seragam q = γA dalam arah +x, dan 50 kN ialah end load P. Keratan atas membawa semua yang di bawahnya, jadi force dan stress terbesar berada di siling; berat sendiri kecil, 0.154 kN berbanding 50 kN, jadi jangkakan pemanjangan hampir sama dengan rod tanpa berat, PL/EA = 2.0 mm.")
            + PLAN("Slice dx → ΣF<sub>x</sub> = 0 → Hooke → (2.8) → conditions → integrate twice → u(L), σ<sub>max</sub> → checks.")
            + XSTEP(1, "(a) Equilibrium of a slice", "(a) Equilibrium hirisan", 4, P("Forces on the slice: F upward on the top face (acting towards −x), F + dF on the bottom face (towards +x), weight q dx (towards +x):", "Force pada hirisan: F ke atas pada muka atas (arah −x), F + dF pada muka bawah (arah +x), berat q dx (arah +x):") + A.eq("b_equil"))
            + XSTEP(2, "(a) Hooke’s law", "(a) Hooke’s law", 4, A.eq("b_hooke") + A.eq("b_F") + P("so the ODE is", "jadi ODE-nya ialah") + A.eq("b_ode") + A.eq("x1_hang_q"))
            + XSTEP(3, "(b) Boundary conditions", "(b) Boundary condition", 3, P("At the ceiling the displacement is known, u(0) = 0: essential. At the lower end the force is known, EA du/dx = P = 50 kN: natural. One of each, so the problem is well posed.", "Di siling displacement diketahui, u(0) = 0: essential. Di hujung bawah force diketahui, EA du/dx = P = 50 kN: natural. Satu daripada setiap jenis, jadi masalah ini well posed."))
            + XSTEP(4, "(c) Integration", "(c) Integration", 5, A.eq("b_integrate") + A.eq("x1_hang_u") + A.eq("x1_hang_tip"))
            + XSTEP(5, "(c) Largest force and stress", "(c) Force dan stress terbesar", 4, A.eq("x1_hang_F")
                    + CHK(B("F(0) = 50.154 kN = 50 kN + weight of the hanger, γAL = 77(5 × 10<sup>−4</sup>)(4) = 0.154 kN.", "F(0) = 50.154 kN = 50 kN + berat hanger, γAL = 77(5 × 10<sup>−4</sup>)(4) = 0.154 kN."))
                    + ANS("u = (50.154x − 0.01925x²)/10<sup>5</sup> m; elongation 2.003 mm; σ<sub>max</sub> = 100.3 MPa at the ceiling."))
            + INTERP("The self-weight adds only 0.15% to the elongation, 0.0031 mm: for a short steel hanger it could be left out. It matters for long members: a 400 m steel cable would stretch 31 mm under its own weight alone, and its top stress would be 30.8 MPa before any load. The displacement grows almost linearly with x because the force is almost constant; the small curvature, −qx²/2EA, is the self-weight.",
                     "Berat sendiri hanya menambah 0.15% kepada pemanjangan, 0.0031 mm: bagi hanger keluli yang pendek ia boleh diabaikan. Ia penting bagi member yang panjang: kabel keluli 400 m akan memanjang 31 mm di bawah berat sendirinya sahaja, dan stress atasnya 30.8 MPa sebelum sebarang load. Displacement bertambah hampir linear dengan x kerana force hampir malar; kelengkungan kecil, −qx²/2EA, ialah berat sendiri.")
            + SCHEME([("Slice with F, F + dF, q dx and ΣF<sub>x</sub> = 0", "Hirisan dengan F, F + dF, q dx dan ΣF<sub>x</sub> = 0", 4), ("Hooke, strain–displacement, (2.8)", "Hooke, strain–displacement, (2.8)", 4), ("Both conditions with their kind", "Kedua-dua condition dengan jenisnya", 3),
                      ("Two integrations, two constants, u(L)", "Dua integration, dua pemalar, u(L)", 5), ("F(0), σ<sub>max</sub> and the equilibrium check", "F(0), σ<sub>max</sub> dan semakan equilibrium", 4)], 20))
    X.append(("y1", "A steel hanger: ODE and exact solution", "Hanger keluli: ODE dan penyelesaian tepat", body))

    # ---- Example 2: collocation with a cubic guess ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · Collocation with a cubic guess under a triangular load", "Contoh 2 · Collocation dengan guess kubik di bawah triangular load") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> set up [k]{a} = {r} by collocation, solve, compare</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §1.2, in the style of Exercise 1.2</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A bar 2 m long with EA = 1000 kN is fixed at x = 0 and carries an end load of 4 kN at x = 2 m and a triangular axial load q = 6x/L kN m<sup>−1</sup>. '
         'Using the guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x² + a<sub>4</sub>x³ and collocation at x = L/3 and 2L/3, (a) write the four equations in matrix form, (b) solve them, (c) compare with the exact solution and explain the result.</div>')
    body = (head + q
            + PIC("The load grows from 0 at the support to 6 kN m<sup>−1</sup> at the tip, a total of 6 kN, so the support carries 4 + 6 = 10 kN. The axial force falls from 10 kN to 4 kN along the bar, faster near the tip where the load is larger; u(x) is a cubic, which the guess contains.",
                  "Load meningkat dari 0 di support kepada 6 kN m<sup>−1</sup> di hujung, jumlahnya 6 kN, jadi support membawa 4 + 6 = 10 kN. Axial force jatuh dari 10 kN kepada 4 kN di sepanjang bar, lebih cepat berhampiran hujung, tempat load lebih besar; u(x) ialah kubik, yang terkandung dalam guess.")
            + PLAN("u(0) = 0 → EA du/dx|<sub>x=L</sub> = P → R(x) → R(L/3) = R(2L/3) = 0 → 4 × 4 → solve → exact solution.")
            + XSTEP(1, "(a) The guess and its residual", "(a) Guess dan residual-nya", 4, A.eq("x2c_data") + P("R(x) = EA(2a<sub>3</sub> + 6a<sub>4</sub>x) + 6x/2 = 1000(2a<sub>3</sub> + 6a<sub>4</sub>x) + 3x.", "R(x) = EA(2a<sub>3</sub> + 6a<sub>4</sub>x) + 6x/2 = 1000(2a<sub>3</sub> + 6a<sub>4</sub>x) + 3x."))
            + XSTEP(2, "(a) Four equations", "(a) Empat persamaan", 6, A.eq("x2c_eqs") + P("In matrix form [k]{a} = {r}: rows (1, 0, 0, 0 | 0), (0, 1000, 4000, 12 000 | 4), (0, 0, 2000, 4000 | −2), (0, 0, 2000, 8000 | −4).", "Dalam bentuk matrix [k]{a} = {r}: baris (1, 0, 0, 0 | 0), (0, 1000, 4000, 12 000 | 4), (0, 0, 2000, 4000 | −2), (0, 0, 2000, 8000 | −4)."))
            + XSTEP(3, "(b) Solution", "(b) Penyelesaian", 4, P("Subtracting the third equation from the fourth: 4000a<sub>4</sub> = −2.", "Menolak persamaan ketiga daripada keempat: 4000a<sub>4</sub> = −2.") + A.eq("x2c_sol") + A.eq("x2c_u")
                    + CHK("Support force EA du/dx|<sub>x=0</sub> = 1000(0.010) = 10 kN = 4 + 6 ✓"))
            + XSTEP(4, "(c) Exact solution", "(c) Penyelesaian tepat", 6, A.eq("x2c_exact")
                    + P("Collocation is exact because the cubic guess contains the exact cubic: the residual is then linear in x, and a straight line that is zero at two points is zero everywhere.", "Collocation tepat kerana guess kubik mengandungi penyelesaian tepat yang kubik: residual menjadi linear dalam x, dan garis lurus yang sifar pada dua titik adalah sifar di mana-mana.")
                    + ANS("a<sub>1</sub> = 0, a<sub>2</sub> = 0.010, a<sub>3</sub> = 0, a<sub>4</sub> = −5 × 10<sup>−4</sup>; u(L) = 0.016 m, identical to the exact solution."))
            + INTERP("Collocation is exact here, and the reason is not luck: the exact solution is a cubic, the guess is a cubic, so the residual is linear in x, and a straight line that is zero at two points is zero everywhere. With a quadratic guess the residual would be 2EAa<sub>3</sub> + 3x, which cannot vanish everywhere, and the answer would depend on where the single point is put. That is the general lesson of §4: collocation is exact only when the guess can hold the exact solution.",
                     "Collocation tepat di sini, dan sebabnya bukan nasib: penyelesaian tepat ialah kubik, guess ialah kubik, jadi residual linear dalam x, dan garis lurus yang sifar pada dua titik adalah sifar di mana-mana. Dengan guess kuadratik, residual menjadi 2EAa<sub>3</sub> + 3x, yang tidak boleh menjadi sifar di seluruh bar, dan jawapannya bergantung pada kedudukan titik tunggal itu. Itulah pengajaran umum §4: collocation tepat hanya apabila guess dapat memuatkan penyelesaian tepat.")
            + SCHEME([("Residual R(x) of the cubic guess", "Residual R(x) bagi guess kubik", 4), ("Two boundary rows and two collocation rows in matrix form", "Dua baris boundary condition dan dua baris collocation dalam bentuk matrix", 6), ("Solution and the support-force check", "Penyelesaian dan semakan force pada support", 4), ("Exact solution and the reason they agree", "Penyelesaian tepat dan sebab kedua-duanya sama", 6)], 20))
    X.append(("y2", "Collocation with a cubic guess", "Collocation dengan guess kubik", body))

    # ---- Example 3: collocation vs weighted residual, parabolic load ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · Collocation against the weighted residual when the guess is too simple", "Contoh 3 · Collocation berbanding weighted residual apabila guess terlalu mudah") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> both methods with one guess, errors, the reaction property</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §1.2–§1.3, the bar of Worked Example 1.1 with a parabolic load</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The bar of Worked Example 1.1 (EA = 8 × 10<sup>6</sup> kN, L = 5 m, P = 10 kN) now carries q = 2(x/L)² kN m<sup>−1</sup>. With the guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x², '
         '(a) solve by collocation at x = L/2, (b) solve by the weighted residual with the weight 1, (c) compare the tip displacement and the support force with the exact solution, and explain which method keeps the bar in equilibrium.</div>')
    body = (head + q
            + PIC("The load is concentrated near the tip: its resultant is q<sub>0</sub>L/3 = 3.33 kN, acting at 3L/4 from the support. The exact u is a quartic, so a quadratic guess cannot represent it; both answers will be approximate. A method that respects overall equilibrium must still give the support force 13.33 kN.",
                  "Load tertumpu dekat hujung: paduannya q<sub>0</sub>L/3 = 3.33 kN, bertindak pada 3L/4 dari support. u tepat ialah kuartik, jadi guess kuadratik tidak dapat mewakilinya; kedua-dua jawapan akan approximate. Kaedah yang mematuhi equilibrium keseluruhan mesti tetap memberi force pada support 13.33 kN.")
            + PLAN("Shared rows: a<sub>1</sub> = 0, EA(a<sub>2</sub> + 2a<sub>3</sub>L) = P → (a) R(L/2) = 0 → (b) ∫R dx = 0 → exact solution → compare.")
            + XSTEP(1, "The shared equations", "Persamaan yang dikongsi", 3, A.eq("b_para_load") + P("u(0) = 0 gives a<sub>1</sub> = 0; EA du/dx|<sub>x=L</sub> = P gives a<sub>2</sub> = P/EA − 2a<sub>3</sub>L.", "u(0) = 0 memberi a<sub>1</sub> = 0; EA du/dx|<sub>x=L</sub> = P memberi a<sub>2</sub> = P/EA − 2a<sub>3</sub>L."))
            + XSTEP(2, "(a) Collocation at L/2", "(a) Collocation pada L/2", 4, P("R(L/2) = 2EAa<sub>3</sub> + q<sub>0</sub>/4 = 0:", "R(L/2) = 2EAa<sub>3</sub> + q<sub>0</sub>/4 = 0:") + A.eq("x3_colloc"))
            + XSTEP(3, "(b) Weighted residual, weight 1", "(b) Weighted residual, weight 1", 4, P("∫<sub>0</sub><sup>L</sup> R dx = 2EAa<sub>3</sub>L + q<sub>0</sub>L/3 = 0:", "∫<sub>0</sub><sup>L</sup> R dx = 2EAa<sub>3</sub>L + q<sub>0</sub>L/3 = 0:") + A.eq("x3_wrm"))
            + XSTEP(4, "(c) Comparison", "(c) Perbandingan", 5, A.eq("x3_exact") + A.eq("x3_tips") + A.eq("x3_react")
                    + ANS("Tip: 7.031 × 10<sup>−6</sup> m (−10.0%) by collocation, 7.292 × 10<sup>−6</sup> m (−6.7%) by the weighted residual. Support force: 12.50 kN against the exact 13.33 kN, which the weighted residual reproduces."))
            + XSTEP(5, "(c) Why", "(c) Mengapa", 4, A.eq("b_react") + P("The weight 1 turns the residual equation into overall equilibrium, so the support force is exact for any guess; collocation at one point has no such property.", "Weight 1 menukar persamaan residual kepada equilibrium keseluruhan, jadi force pada support tepat bagi sebarang guess; collocation pada satu titik tiada sifat sebegitu."))
            + A.fig("fig_para_u", "Example 3: displacement and axial force by the two methods.", "Contoh 3: displacement dan axial force melalui dua kaedah.", 560)
            + INTERP("Both methods replace the curved force diagram by a straight line, the best a quadratic u can do, but they place it differently. Collocation pins the line to the exact slope at mid-length only; the weighted residual makes the residual’s area vanish, so the line starts at the exact support force. Adding the weight x (a cubic guess) would also make the tip displacement exact, since ∫x R dx = 0 is the moment balance about the support. This is the property the finite element method inherits from the weighted residual.",
                     "Kedua-dua kaedah menggantikan rajah force yang melengkung dengan garis lurus, yang terbaik boleh dibuat oleh u kuadratik, tetapi meletakkannya secara berbeza. Collocation hanya menyematkan garis itu pada slope tepat di tengah panjang; weighted residual menjadikan luas residual sifar, jadi garis itu bermula pada force support yang tepat. Menambah weight x (guess kubik) juga akan menjadikan tip displacement tepat, kerana ∫x R dx = 0 ialah keseimbangan moment terhadap support. Inilah sifat yang diwarisi finite element method daripada weighted residual.")
            + SCHEME([("Shared boundary equations", "Persamaan boundary condition yang dikongsi", 3), ("Collocation a<sub>3</sub>, a<sub>2</sub>", "Collocation a<sub>3</sub>, a<sub>2</sub>", 4), ("Weighted residual a<sub>3</sub>, a<sub>2</sub>", "Weighted residual a<sub>3</sub>, a<sub>2</sub>", 4),
                      ("Exact solution, tip errors and support forces", "Penyelesaian tepat, ralat hujung dan force pada support", 5), ("The weight-1 equilibrium argument", "Hujah equilibrium weight 1", 4)], 20))
    X.append(("y3", "Collocation against the weighted residual", "Collocation berbanding weighted residual", body))
    return X
