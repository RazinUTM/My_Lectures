"""Content of the 1D Beam Element (Week 3): the Euler-Bernoulli beam ODE, Hermite shape functions, Galerkin with two
integrations by parts, the 4 x 4 [k] and consistent loads, assembly, supports, Worked Example 3.1 and the recovery of
M and V from the end forces. Text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of Plane
Structures (with Matlab), MSNM 2018, Chapter 3.

Signs as code/fe_beam.py: w, q, P and forces up +; rotations and couples anticlockwise +; M sagging +; V = dM/dx.
Every number is printed by code/fe_beam.py (src/mj/eqs_beam.py checks the typed ones against it)."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, QC, SB, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME, MORE, MINI
from content_p1 import MCQ
from content_p11 import TEXT1D
from pyrun import course_example

PART = {
    "n": 13, "slug": "1d-03-beam", "deck": "deck_b3", "eqs": ["eqs_beam"], "figs": ["figs_beam"],
    "topic": ("1D Beam Element", "1D Beam Element"), "part": "Week 3",
    "title": "1D Beam Element — Week 3",
    "sub": ("The Euler–Bernoulli beam element: the beam ODE from equilibrium, Hermite shape functions with a deflection and a rotation at each node, Galerkin with two integrations by parts, "
            "the 4 × 4 [k] and the consistent loads, assembly and supports, and the text’s worked example solved, with M and V recovered from the end forces.",
            "Euler–Bernoulli beam element: beam ODE daripada equilibrium, Hermite shape function dengan satu deflection dan satu rotation pada setiap node, Galerkin dengan dua kali integration by parts, "
            "[k] 4 × 4 dan consistent load, assembly dan support, serta worked example dalam teks diselesaikan, dengan M dan V diperoleh daripada end force."),
    "pdf": "pdf/beam-slides.pdf",
    "lab": {"id": "beam", "file": "../labs/beam.html", "name": "Beam Explorer", "inclass": "we"},
    "more_labs": [
        {"id": "beam-bend", "level": 1, "name": "Bending Explorer", "min": 10, "secs": "§1–§2",
         "blurb": ("Drag the two ends of one beam element, each with a deflection and a rotation, and see which shapes bend it: the end forces, M and V follow at once.",
                   "Seret kedua-dua hujung satu beam element, setiap satu dengan deflection dan rotation, dan lihat bentuk mana yang melenturkannya: end force, M dan V terus mengikut.")},
        {"id": "beam-hermite", "level": 2, "name": "Hermite Explorer", "min": 15, "secs": "§2–§4",
         "blurb": ("Build a Hermite shape function from its four conditions, then watch each entry of [k] and of the consistent load appear as an integral of two curves.",
                   "Bina satu Hermite shape function daripada empat syaratnya, kemudian lihat setiap entri [k] dan consistent load muncul sebagai integral bagi dua lengkung.")},
        {"id": "beam-deep", "level": 3, "name": "Deep Beam Explorer", "min": 20, "secs": "§6",
         "blurb": ("Where between the nodes is EI d²w/dx² best? When does shear deformation begin to matter, and why does the simplest shear-flexible element lock?",
                   "Di antara node, di manakah EI d²w/dx² paling baik? Bilakah shear deformation mula penting, dan kenapa shear-flexible element yang paling mudah mengalami locking?")},
    ],
    "minutes": {"n1": 20, "n2": 13, "n3": 15, "n4": 12, "n5": 14, "n6": 12},
    "target_min": 35,
    "code": "beam",
    "textref": "§3.1–§3.10",
    "text": TEXT1D,
    "covers": ("The bar of Weeks 1–2 carried load along its axis; the beam carries it across, by bending. The pipeline is the same: an ODE from equilibrium, a guess written with shape functions, Galerkin and integration by parts, "
               "the element equation, assembly and supports. What changes is the order. The beam ODE is of fourth order, each node carries a deflection and a rotation, the shape functions are Hermite cubics, "
               "and integration by parts is applied twice, bringing out the end shears and the end moments. The text’s Worked Example 3.1, a cantilever, is solved with two elements and checked against the exact solution. "
               "The beam element is the heart of the frame (Week 5) and of buckling (Week 6).",
               "Bar dalam Minggu 1–2 membawa load di sepanjang paksinya; beam membawanya secara melintang, melalui bending. Pipeline-nya sama: ODE daripada equilibrium, guess yang ditulis dengan shape function, Galerkin dan integration by parts, "
               "persamaan element, assembly dan support. Yang berubah ialah peringkatnya. Beam ODE berperingkat empat, setiap node membawa satu deflection dan satu rotation, shape function-nya ialah Hermite cubic, "
               "dan integration by parts digunakan dua kali, menghasilkan end shear dan end moment. Worked Example 3.1 dalam teks, sebuah cantilever, diselesaikan dengan dua element dan disemak dengan penyelesaian tepat. "
               "Beam element ialah teras bagi frame (Minggu 5) dan buckling (Minggu 6)."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 the four conditions of a beam · A2 Hermite shape functions at a point", "A1 empat condition bagi beam · A2 Hermite shape function pada satu titik"),
                ("A3 [k] and {q} of one element · A4 Worked Example 3.1 by hand", "A3 [k] dan {q} bagi satu element · A4 Worked Example 3.1 secara tangan"),
                ("A5 a simply supported beam, one element (exit ticket)", "A5 simply supported beam, satu element (exit ticket)"),
                ("Software application: Worked Example 3.1 in fe_beam.py, 2 → 8 elements", "Aplikasi perisian: Worked Example 3.1 dalam fe_beam.py, 2 → 8 element")],
    "recall_title": ("Recall from the bar (Weeks 1–2)", "Ingat semula bar (Minggu 1–2)"),
}

OUTCOMES = [
    ("Derive the beam ODE EI d⁴w/dx⁴ = q from the equilibrium of a slice and the moment–curvature relation, and classify the four boundary conditions of a beam as essential (w, θ) or natural (V, M).",
     "Menerbitkan beam ODE EI d⁴w/dx⁴ = q daripada equilibrium hirisan dan hubungan moment–curvature, dan mengelaskan empat boundary condition bagi beam sebagai essential (w, θ) atau natural (V, M)."),
    ("Derive the Hermite shape functions of the two-node beam element from a cubic and its nodal deflections and slopes, and explain why a beam needs C¹ continuity.",
     "Menerbitkan Hermite shape function bagi beam element dua node daripada cubic serta deflection dan slope nodal-nya, dan menerangkan mengapa beam memerlukan continuity C¹."),
    ("Apply Galerkin with two integrations by parts to obtain k<sub>ij</sub>d<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>, and evaluate [k] and the consistent loads of uniform and point loads.",
     "Mengaplikasikan Galerkin dengan dua kali integration by parts untuk mendapat k<sub>ij</sub>d<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>, dan menilai [k] serta consistent load bagi load seragam dan point load."),
    ("Assemble beam elements, impose the supports, solve, and recover the reactions, the end forces, M and V; explain why M = EI d²w/dx² of the field is poor at the element ends while {b} is exact.",
     "Meng-assemble beam element, mengenakan support, menyelesaikan, dan mendapatkan reaction, end force, M dan V; menerangkan mengapa M = EI d²w/dx² daripada field kurang tepat di hujung element manakala {b} tepat."),
]

CANDO = [
    ("Derive (3.10) from a sketch of the slice and state the four conditions of a cantilever, a propped cantilever and a simply supported beam.", "Menerbitkan (3.10) daripada lakaran hirisan dan menyatakan empat condition bagi cantilever, propped cantilever dan simply supported beam."),
    ("Derive N<sub>1</sub> … N<sub>4</sub> from (3.13) and evaluate them, or the consistent loads of a point load, at a point.", "Menerbitkan N<sub>1</sub> … N<sub>4</sub> daripada (3.13) dan menilainya, atau consistent load bagi point load, pada satu titik."),
    ("Explain each boundary term of (3.28) and write b<sub>1</sub> … b<sub>4</sub> as end forces and couples.", "Menerangkan setiap boundary term dalam (3.28) dan menulis b<sub>1</sub> … b<sub>4</sub> sebagai end force dan couple."),
    ("Solve a beam of one or two elements by hand: [k], {q}, assembly, supports, D, reactions, {b}, M at a node.", "Menyelesaikan beam satu atau dua element secara tangan: [k], {q}, assembly, support, D, reaction, {b}, M pada satu node."),
]


def notes(A):
    """A = Assets for eqs_beam / figs_beam. Returns [(id, title_en, title_ms, html)]."""
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("A beam resists load across its length by bending and shearing. Take a straight beam along x with flexural stiffness EI (Young’s modulus E times the second moment of area I), carrying a transverse distributed load q(x), a force per unit length. "
          "The unknown is the deflection w(x) of its axis.",
          "Beam menahan load yang merentasi panjangnya melalui bending dan shear. Ambil sebatang beam lurus di sepanjang x dengan flexural stiffness EI (Young’s modulus E didarab second moment of area I), yang membawa distributed load melintang q(x), iaitu force per unit panjang. "
          "Unknown-nya ialah deflection w(x) bagi paksinya.")
        + DEF("The Euler–Bernoulli beam", "Euler–Bernoulli beam",
              "Plane sections stay plane and normal to the deformed axis. Then the slope dw/dx is also the rotation θ of the section, and shear deformation is neglected. There is no axial force either: "
              "a beam that also carries axial force is a beam-column (Week 5), and a beam whose shear deformation matters is a Timoshenko beam, outside this course.",
              "Keratan satah kekal satah dan normal kepada paksi yang terubah bentuk. Maka slope dw/dx juga ialah rotation θ bagi keratan itu, dan shear deformation diabaikan. Tiada axial force juga: "
              "beam yang turut membawa axial force ialah beam-column (Minggu 5), dan beam yang shear deformation-nya penting ialah Timoshenko beam, di luar kursus ini.")
        + H3("Equilibrium of a slice", "Equilibrium bagi hirisan")
        + SB(P("The argument is the bar’s (Week 1): the shear V and the moment M change across a slice dx by amounts we do not know; a Taylor series represents the change, and for a small dx only the first-order terms dV and dM remain. "
               "Two equilibrium equations are needed now, vertical forces and moments:",
               "Hujahnya sama seperti bar (Minggu 1): shear V dan moment M berubah merentasi hirisan dx dengan jumlah yang tidak diketahui; Taylor series mewakili perubahan itu, dan bagi dx yang kecil hanya term peringkat pertama dV dan dM yang tinggal. "
               "Dua persamaan equilibrium diperlukan sekarang, iaitu force menegak dan moment:"))
        + A.fig("fig_slice", "The slice dx with the signs of this course: V up on the left face, M sagging, q up (text Fig. 3.1c).", "Hirisan dx dengan tanda kursus ini: V ke atas pada muka kiri, M sagging, q ke atas (teks Rajah 3.1c).", 460)
        + A.eq("e_equil", "(3.4), (3.6)") + A.eq("e_mom", "(3.5), (3.7)")
        + SB(P("These are the text’s (3.4)–(3.7) written with q up; the text draws q down, so its (3.4) and (3.6) carry −q (see the note below). The term q dx²/2 is of second order and is dropped. Differentiating (3.7) once and using (3.6) gives the beam equation in terms of the moment:", "Ini ialah (3.4)–(3.7) dalam teks yang ditulis dengan q ke atas; teks melukis q ke bawah, jadi (3.4) dan (3.6) dalam teks membawa −q (lihat nota di bawah). Term q dx²/2 berperingkat kedua dan diabaikan. Membezakan (3.7) sekali dan menggunakan (3.6) memberi persamaan beam dalam sebutan moment:"))
        + A.eq("e_M2", "(3.8)")
        + H3("Moment–curvature closes the equation", "Moment–curvature melengkapkan persamaan")
        + SB(P("The finite element method of this course is displacement-based, so the equation must be written in w. Bending theory relates the moment to the curvature d²w/dx²:", "Finite element method dalam kursus ini berasaskan displacement, jadi persamaan mesti ditulis dalam w. Teori bending mengaitkan moment dengan curvature d²w/dx²:"))
        + A.eq("e_curv", "(3.9)")
        + SB(P("Differentiating twice and substituting into (3.8) gives the ordinary differential equation of the Euler–Bernoulli beam:", "Membezakan dua kali dan menggantikan ke dalam (3.8) memberi ordinary differential equation bagi Euler–Bernoulli beam:"))
        + A.eq("e_ode", "(3.10)")
        + NOTE("Signs in this course and in the text", "Tanda dalam kursus ini dan dalam teks",
               "This course takes w, q and point loads positive up, rotations and couples positive anticlockwise, M sagging positive and V = dM/dx, as the code <code>fe_beam.py</code> and the Beam Explorer do. "
               "The text draws w and q downward (Fig. 3.1), so its (3.6) and (3.9) carry one minus sign each; the two signs cancel, and the beam ODE (3.10) is the same. The worked example of the text uses the up convention: q = −2 kN m<sup>−1</sup>, P = −5 kN.",
               "Kursus ini mengambil w, q dan point load positif ke atas, rotation dan couple positif lawan arah jam, M sagging positif dan V = dM/dx, seperti kod <code>fe_beam.py</code> dan Beam Explorer. "
               "Teks melukis w dan q ke bawah (Rajah 3.1), jadi (3.6) dan (3.9) dalam teks masing-masing membawa satu tanda negatif; kedua-dua tanda itu saling membatalkan, dan beam ODE (3.10) adalah sama. Worked example dalam teks menggunakan konvensyen ke atas: q = −2 kN m<sup>−1</sup>, P = −5 kN.")
        + A.eq("e_text_signs")
        + H3("Four boundary quantities, four conditions", "Empat boundary quantity, empat condition")
        + SB(P("Each derivative of w has a physical meaning, and the last one is the load:", "Setiap derivative bagi w mempunyai makna fizikal, dan yang terakhir ialah load:"))
        + A.eq("e_chain")
        + SB(P("A fourth-order ODE needs four boundary conditions, two at each end. The text writes the force (natural) conditions with the end shears V<sub>0</sub>, V<sub>L</sub> and end moments M<sub>0</sub>, M<sub>L</sub>, and the displacement (essential) conditions with the end deflections and rotations:",
               "ODE peringkat keempat memerlukan empat boundary condition, dua pada setiap hujung. Teks menulis force (natural) condition dengan end shear V<sub>0</sub>, V<sub>L</sub> dan end moment M<sub>0</sub>, M<sub>L</sub>, dan displacement (essential) condition dengan deflection dan rotation hujung:"))
        + A.eq("e_natural", "(3.11a–d)") + A.eq("e_essential", "(3.12a–d)")
        + A.fig("fig_supports", "What each kind of end knows (text Fig. 3.6).", "Apa yang diketahui oleh setiap jenis hujung (teks Rajah 3.6).", 600)
        + OK("Pair each essential quantity with its natural partner", "Pasangkan setiap kuantiti essential dengan pasangan natural-nya",
             "w pairs with V, and θ with M. At an end one of each pair is known, never both: a fixed end knows w and θ (the reactions V and M are unknown), a pin or roller knows w and M = 0, a free end knows V and M (the applied load, or zero). "
             "Each pair gives one condition, so every end gives two.",
             "w berpasangan dengan V, dan θ dengan M. Pada satu hujung, satu daripada setiap pasangan diketahui, bukan kedua-duanya sekali: hujung fixed mengetahui w dan θ (reaction V dan M tidak diketahui), pin atau roller mengetahui w dan M = 0, hujung bebas mengetahui V dan M (load yang dikenakan, atau sifar). "
             "Setiap pasangan memberi satu condition, jadi setiap hujung memberi dua.")
        + H3("The exact solution of the worked example", "Penyelesaian tepat bagi worked example")
        + SB(P("Worked Example 3.1 (text §3.8) runs through this week: a cantilever with a uniform load and a point load at its free end.", "Worked Example 3.1 (teks §3.8) digunakan sepanjang minggu ini: sebuah cantilever dengan load seragam dan point load di hujung bebasnya."))
        + A.fig("fig_we", "Worked Example 3.1 with the two-element mesh used in §5 (text Fig. 3.7).", "Worked Example 3.1 dengan mesh dua element yang digunakan dalam §5 (teks Rajah 3.7).", 520)
        + A.eq("e_we_data")
        + NOTE("A misprint in the text", "Salah cetak dalam teks",
               "Fig. 3.7 and the MATLAB code give E = 200 × 10<sup>6</sup> kN m<sup>−1</sup>; a modulus is a stress, so read kN m<sup>−2</sup>.",
               "Rajah 3.7 dan kod MATLAB memberi E = 200 × 10<sup>6</sup> kN m<sup>−1</sup>; modulus ialah stress, jadi baca kN m<sup>−2</sup>.")
        + SB(P("Its four conditions (3.51) are two natural ones at the free end and two essential ones at the wall. Integrating (3.10) four times with q constant, each condition fixes one constant:", "Empat condition-nya (3.51) ialah dua natural di hujung bebas dan dua essential di dinding. Meng-integrate (3.10) empat kali dengan q malar, setiap condition menentukan satu pemalar:"))
        + A.eq("e_cant_bcs", "(3.51)") + A.eq("e_integrate") + A.eq("e_cant_exact", "(3.52)") + A.eq("e_we_MV") + A.eq("e_we_wex")
        + A.fig("fig_exact", "The exact solution (3.52): deflection, bending moment and shear of the cantilever.", "Penyelesaian tepat (3.52): deflection, bending moment dan shear bagi cantilever.", 700)
        + OK("Checks you can always make", "Semakan yang sentiasa boleh dibuat",
             "Statics: the wall carries the whole load, B<sub>1</sub> = 5 + 2(4) = 13 kN, and its moment, B<sub>2</sub> = 5(4) + 2(4)²/2 = 36 kN m. Ends: M(4) = 0 and V(4) = 5 kN, the tip load. Sense: the tip moves 6.4 mm down, 1/625 of the span.",
             "Statik: dinding membawa keseluruhan load, B<sub>1</sub> = 5 + 2(4) = 13 kN, dan moment-nya, B<sub>2</sub> = 5(4) + 2(4)²/2 = 36 kN m. Hujung: M(4) = 0 dan V(4) = 5 kN, iaitu tip load. Logik: hujung bergerak 6.4 mm ke bawah, 1/625 daripada rentang.")
        + MINI("bm-exact")
        + KP([("dV/dx = q, dM/dx = V, M = EI d²w/dx² → EI d⁴w/dx⁴ = q, (3.10).", "dV/dx = q, dM/dx = V, M = EI d²w/dx² → EI d⁴w/dx⁴ = q, (3.10)."),
              ("Four conditions, two per end: w or V, and θ or M. w, θ essential; V, M natural.", "Empat condition, dua setiap hujung: w atau V, dan θ atau M. w, θ essential; V, M natural."),
              ("Worked example: w(4) = −6.402 × 10<sup>−3</sup> m, M = −36 + 13x − x², V = 13 − 2x; B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m.", "Worked example: w(4) = −6.402 × 10<sup>−3</sup> m, M = −36 + 13x − x², V = 13 − 2x; B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m.")])
        + QC("q1", "A propped cantilever is fixed at x = 0 and rests on a roller at x = L. Which four conditions apply?", "Sebuah propped cantilever adalah fixed pada x = 0 dan terletak di atas roller pada x = L. Empat condition manakah yang terpakai?",
             [("a", "w(0) = 0, θ(0) = 0, w(L) = 0, M(L) = 0", "w(0) = 0, θ(0) = 0, w(L) = 0, M(L) = 0"), ("b", "w(0) = 0, θ(0) = 0, w(L) = 0, θ(L) = 0", "w(0) = 0, θ(0) = 0, w(L) = 0, θ(L) = 0"), ("c", "w(0) = 0, M(0) = 0, w(L) = 0, M(L) = 0", "w(0) = 0, M(0) = 0, w(L) = 0, M(L) = 0")],
             "a", "The fixed end holds both w and θ; the roller holds w but lets the beam rotate freely, so the moment there is zero. Three essential conditions and one natural one: four in all.",
             "Hujung fixed menahan w dan θ; roller menahan w tetapi membenarkan beam berputar dengan bebas, jadi moment di situ sifar. Tiga essential condition dan satu natural: empat kesemuanya.")
        + QC("q1b", "In the worked example (q = −2 kN m<sup>−1</sup>, P = −5 kN, L = 4 m), what is the bending moment at x = 2 m?", "Dalam worked example (q = −2 kN m<sup>−1</sup>, P = −5 kN, L = 4 m), berapakah bending moment pada x = 2 m?",
             [("a", "−10 kN m", "−10 kN m"), ("b", "−14 kN m", "−14 kN m"), ("c", "−18 kN m", "−18 kN m")],
             "b", "M(2) = −36 + 13(2) − 2² = −14 kN m: the tip load gives −5 × 2 = −10 and the 4 kN of distributed load to the right of the section, acting 1 m away, gives −4. Half of the wall moment, −18, would be right only if M were a straight line.",
             "M(2) = −36 + 13(2) − 2² = −14 kN m: tip load memberi −5 × 2 = −10 dan 4 kN distributed load di sebelah kanan keratan, yang bertindak pada jarak 1 m, memberi −4. Separuh daripada moment di dinding, −18, hanya betul jika M ialah garis lurus.")
    )
    S.append(("n1", "The beam equation from equilibrium, and its boundary conditions", "Persamaan beam daripada equilibrium, dan boundary condition-nya", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("The beam element has two nodes, and each node carries two degrees of freedom: a deflection and a rotation. The text writes all four as d<sub>i</sub>, with the arrows of Fig. 3.2 as the positive directions, so that one symbol serves both kinds:",
          "Beam element mempunyai dua node, dan setiap node membawa dua degree of freedom: satu deflection dan satu rotation. Teks menulis keempat-empatnya sebagai d<sub>i</sub>, dengan anak panah dalam Rajah 3.2 sebagai arah positif, supaya satu simbol mewakili kedua-dua jenis:")
        + A.fig("fig_dofs", "The four dofs of a beam element; the arrows are the positive directions (text Fig. 3.2).", "Empat dof bagi beam element; anak panah ialah arah positif (teks Rajah 3.2).", 420)
        + SB(P("Four dofs need a guess with four constants, a cubic, and the aim is to rewrite it with shape functions so that the unknowns are the dofs:", "Empat dof memerlukan guess dengan empat pemalar, iaitu cubic, dan matlamatnya ialah menulis semula guess itu dengan shape function supaya unknown-nya ialah dof:"))
        + A.eq("e_poly", "(3.13)") + A.eq("e_wN", "(3.14)–(3.15)")
        + H3("From the cubic to the shape functions", "Daripada cubic kepada shape function")
        + STEP("1 · Evaluate w and dw/dx at both nodes", "1 · Nilai w dan dw/dx pada kedua-dua node", A.eq("e_nodal", "(3.16)") + P("The slope conditions are what is new: the bar needed only the nodal values.", "Condition slope itulah yang baharu: bar hanya memerlukan nilai nodal."))
        + STEP("2 · Solve for a<sub>1</sub> … a<sub>4</sub>", "2 · Selesaikan a<sub>1</sub> … a<sub>4</sub>", A.eq("e_coef", "(3.17)"))
        + STEP("3 · Substitute into (3.13) and collect the d<sub>i</sub>", "3 · Gantikan ke dalam (3.13) dan kumpulkan d<sub>i</sub>", A.eq("e_N", "(3.18)–(3.19)"))
        + A.fig("fig_hermite", "The Hermite shape functions; N<sub>2</sub> and N<sub>4</sub> are drawn for L = 1 (text Fig. 3.3).", "Hermite shape function; N<sub>2</sub> dan N<sub>4</sub> dilukis bagi L = 1 (teks Rajah 3.3).", 680)
        + SB(P("These are the <b>Hermite shape functions</b>. N<sub>1</sub> and N<sub>3</sub> move one node up by a unit deflection with zero slope at both ends; N<sub>2</sub> and N<sub>4</sub> turn one end through a unit rotation and keep both deflections zero. "
               "N<sub>2</sub> and N<sub>4</sub> carry the unit of length, so that N<sub>i</sub>d<sub>i</sub> is a length whatever the dof. Their values and slopes at the nodes:",
               "Inilah <b>Hermite shape function</b>. N<sub>1</sub> dan N<sub>3</sub> menaikkan satu node sebanyak satu unit deflection dengan slope sifar pada kedua-dua hujung; N<sub>2</sub> dan N<sub>4</sub> memutarkan satu hujung sebanyak satu unit rotation dan mengekalkan kedua-dua deflection sifar. "
               "N<sub>2</sub> dan N<sub>4</sub> membawa unit panjang, supaya N<sub>i</sub>d<sub>i</sub> ialah panjang tidak kira jenis dof. Nilai dan slope-nya pada node:"))
        + A.eq("e_Nnodes", "(3.29)–(3.30)")
        + SB(P("The table is the beam’s Kronecker delta: each dof is picked out by one function, at one node, in value or in slope. In §3 it decides which boundary term reaches which equation.",
               "Jadual ini ialah Kronecker delta bagi beam: setiap dof dipilih oleh satu fungsi, pada satu node, dari segi nilai atau slope. Dalam §3 jadual ini menentukan boundary term mana yang sampai ke persamaan mana."))
        + H3("Why the rotation must be a dof", "Mengapa rotation mesti menjadi dof")
        + SB(P("Two elements meeting at node 2 share both its dofs, D<sub>3</sub> and D<sub>4</sub>. So not only the deflection but also the slope is continuous across the node: the field is C¹.",
               "Dua element yang bertemu di node 2 berkongsi kedua-dua dof-nya, D<sub>3</sub> dan D<sub>4</sub>. Jadi bukan sahaja deflection tetapi juga slope adalah selanjar merentasi node: field ini C¹."))
        + A.eq("e_C1")
        + SB(P("Why not use linear elements, as for the bar? The weak form of §3 contains d²w/dx², the curvature. A linear w has zero curvature inside every element and a kink at every node, so the bending energy that builds [k] would see only the kinks: a linear element cannot work for a beam.",
               "Mengapa tidak menggunakan linear element, seperti bar? Weak form dalam §3 mengandungi d²w/dx², iaitu curvature. w linear mempunyai curvature sifar di dalam setiap element dan bengkokan tajam di setiap node, jadi bending energy yang membina [k] hanya melihat bengkokan tajam itu: linear element tidak boleh digunakan untuk beam."))
        + A.eq("e_linfail")
        + A.fig("fig_interp", "Two elements on the worked example: Hermite against linear interpolation of the same nodal values.", "Dua element pada worked example: interpolation Hermite berbanding linear bagi nilai nodal yang sama.", 680)
        + SB(P("On the worked example with two elements the Hermite field lies on the exact curve: between the nodes it misses only the quartic part of the exact w, by 3.13 × 10<sup>−6</sup> m against a tip deflection of 6.40 × 10<sup>−3</sup> m. "
               "Straight lines through the same nodal values are off by 4.56 × 10<sup>−4</sup> m, and their slope jumps at node 2 from −1.050 × 10<sup>−3</sup> to −2.151 × 10<sup>−3</sup>, where both Hermite elements share θ<sub>2</sub> = −1.825 × 10<sup>−3</sup>.",
               "Pada worked example dengan dua element, field Hermite terletak pada lengkung tepat: di antara node ia hanya tidak dapat mewakili bahagian kuartik w tepat, dan tersasar sebanyak 3.13 × 10<sup>−6</sup> m berbanding tip deflection 6.40 × 10<sup>−3</sup> m. "
               "Garis lurus melalui nilai nodal yang sama tersasar 4.56 × 10<sup>−4</sup> m, dan slope-nya melompat di node 2 daripada −1.050 × 10<sup>−3</sup> kepada −2.151 × 10<sup>−3</sup>, sedangkan kedua-dua element Hermite berkongsi θ<sub>2</sub> = −1.825 × 10<sup>−3</sup>."))
        + A.eq("e_interp_err")
        + MINI("bm-hermite")
        + TRY("c1")
        + MORE("beam-bend")
        + KP([("Two dofs per node: d<sub>1</sub> = w<sub>1</sub>, d<sub>2</sub> = θ<sub>1</sub>, d<sub>3</sub> = w<sub>2</sub>, d<sub>4</sub> = θ<sub>2</sub>.", "Dua dof setiap node: d<sub>1</sub> = w<sub>1</sub>, d<sub>2</sub> = θ<sub>1</sub>, d<sub>3</sub> = w<sub>2</sub>, d<sub>4</sub> = θ<sub>2</sub>."),
              ("Hermite cubics (3.19): each dof picked by one function at one node, in value or slope (3.29)–(3.30).", "Hermite cubic (3.19): setiap dof dipilih oleh satu fungsi pada satu node, dari segi nilai atau slope (3.29)–(3.30)."),
              ("Shared w and θ at the nodes: C¹ continuity, which the curvature in the weak form needs; a linear element has none.", "w dan θ dikongsi pada node: continuity C¹, yang diperlukan oleh curvature dalam weak form; linear element tidak memilikinya.")])
        + QC("q2", "What is N<sub>2</sub> of a beam element of length L at mid-length, x = L/2?", "Berapakah N<sub>2</sub> bagi beam element sepanjang L di tengah panjang, x = L/2?",
             [("a", "L/8", "L/8"), ("b", "L/4", "L/4"), ("c", "1/2", "1/2")],
             "a", "N<sub>2</sub> = L/2 − 2(L/2)²/L + (L/2)³/L² = L/2 − L/2 + L/8 = L/8. At mid-length N<sub>1</sub> = N<sub>3</sub> = 1/2 and N<sub>4</sub> = −L/8.",
             "N<sub>2</sub> = L/2 − 2(L/2)²/L + (L/2)³/L² = L/2 − L/2 + L/8 = L/8. Di tengah panjang N<sub>1</sub> = N<sub>3</sub> = 1/2 dan N<sub>4</sub> = −L/8.")
        + QC("q2b", "Why does a beam element need the rotation as a dof at each node?", "Mengapa beam element memerlukan rotation sebagai dof pada setiap node?",
             [("a", "So that the slope, and not only the deflection, is continuous across a node", "Supaya slope, dan bukan sahaja deflection, selanjar merentasi node"), ("b", "So that the stiffness matrix is symmetric", "Supaya stiffness matrix simetri"), ("c", "So that the load can be uniform", "Supaya load boleh seragam")],
             "a", "The weak form contains the curvature d²w/dx². With w and θ shared at a node the field is C¹: no kink, so the bending energy is counted inside the elements. A field with a kink at every node cannot be used.",
             "Weak form mengandungi curvature d²w/dx². Dengan w dan θ dikongsi pada node, field ini C¹: tiada bengkokan tajam, jadi bending energy dikira di dalam element. Field dengan bengkokan tajam di setiap node tidak boleh digunakan.")
    )
    S.append(("n2", "Degrees of freedom and the Hermite shape functions", "Degree of freedom dan Hermite shape function", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("The steps are the bar’s (Week 2), with integration by parts done twice where the bar needed it once. Put the guess w = N<sub>j</sub>d<sub>j</sub> into the ODE. It is not the solution, so a residual remains:",
          "Langkahnya sama seperti bar (Minggu 2), dengan integration by parts dilakukan dua kali sedangkan bar hanya memerlukannya sekali. Masukkan guess w = N<sub>j</sub>d<sub>j</sub> ke dalam ODE. Ia bukan penyelesaian, jadi residual kekal:")
        + A.eq("e_resid", "(3.20)–(3.21)")
        + SB(P("Weight it with each shape function in turn (Bubnov–Galerkin) and integrate over the element: four equations, one per dof:", "Darabkan residual itu dengan setiap shape function secara bergilir (Bubnov–Galerkin) dan integrate di sepanjang element: empat persamaan, satu bagi setiap dof:"))
        + A.eq("e_weight", "(3.22)–(3.24)")
        + SB(P("Integration by parts is used for the bar’s two reasons: to lower the derivatives on w, which relaxes the continuity the guess needs, and to bring the natural boundary conditions out as boundary terms.",
               "Integration by parts digunakan atas dua sebab yang sama seperti bar: untuk merendahkan derivative ke atas w, yang melonggarkan continuity yang diperlukan oleh guess, dan untuk mengeluarkan natural boundary condition sebagai boundary term."))
        + H3("First integration by parts: the end shears", "Integration by parts pertama: end shear")
        + SB(P("Moving one derivative from d⁴w/dx⁴ onto N<sub>i</sub>, with the dofs d<sub>j</sub> taken out of the integral as constants:", "Memindahkan satu derivative daripada d⁴w/dx⁴ kepada N<sub>i</sub>, dengan dof d<sub>j</sub> dikeluarkan daripada integral sebagai pemalar:"))
        + A.eq("e_ibp1", "(3.25)")
        + SB(P("The boundary term holds EI d³w/dx³ at the two ends, which (3.11a, b) give as EI d³w/dx³|<sub>x=0</sub> = V<sub>0</sub> and EI d³w/dx³|<sub>x=L</sub> = −V<sub>L</sub>:", "Boundary term mengandungi EI d³w/dx³ pada kedua-dua hujung, yang diberi oleh (3.11a, b) sebagai EI d³w/dx³|<sub>x=0</sub> = V<sub>0</sub> dan EI d³w/dx³|<sub>x=L</sub> = −V<sub>L</sub>:"))
        + A.eq("e_ibp1b", "(3.26)")
        + H3("Second integration by parts: the end moments", "Integration by parts kedua: end moment")
        + SB(P("The derivatives are still unbalanced, first order on N<sub>i</sub> and third order on N<sub>j</sub>. A second integration by parts balances them at second order each, the least a cubic can carry, and brings out EI d²w/dx² at the ends, the end moments of (3.11c, d): EI d²w/dx²|<sub>x=0</sub> = M<sub>0</sub> and EI d²w/dx²|<sub>x=L</sub> = −M<sub>L</sub>.",
               "Derivative masih tidak seimbang, peringkat pertama pada N<sub>i</sub> dan peringkat ketiga pada N<sub>j</sub>. Integration by parts kedua menyeimbangkannya pada peringkat kedua masing-masing, paling rendah yang boleh dibawa oleh cubic, dan mengeluarkan EI d²w/dx² pada hujung, iaitu end moment dalam (3.11c, d): EI d²w/dx²|<sub>x=0</sub> = M<sub>0</sub> dan EI d²w/dx²|<sub>x=L</sub> = −M<sub>L</sub>."))
        + A.eq("e_ibp2", "(3.27), corrected") + A.eq("e_weak", "(3.28), corrected")
        + NOTE("Two sign slips in the text, corrected here", "Dua kesilapan tanda dalam teks, dibetulkan di sini",
               "With (3.11) the boundary terms must read +N<sub>i</sub>|<sub>L</sub>V<sub>L</sub> + N<sub>i</sub>|<sub>0</sub>V<sub>0</sub> − dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> − dN<sub>i</sub>/dx|<sub>x=0</sub>M<sub>0</sub>. (3.26) is right. "
               "(3.27) drops the inner minus sign and prints −(N<sub>i</sub>|<sub>L</sub>V<sub>L</sub> − N<sub>i</sub>|<sub>0</sub>V<sub>0</sub>), so its V<sub>L</sub> term has the wrong sign. (3.28) keeps that slip and also prints +dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> where −dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> is right; its −dN<sub>i</sub>/dx|<sub>x=0</sub>M<sub>0</sub> is right. "
               "(3.31) has both moment terms right, and for i = 4 the V<sub>L</sub> slip does no harm because N<sub>4</sub>|<sub>L</sub> = 0, so (3.32), (3.33) and the worked example are right. Check: in Worked Example 3.1, b<sub>3</sub> of element 2 is −5 kN, which is V<sub>L</sub> of (3.51a). "
               "Also, after (3.30) the text says “the right side of Eq. (3.30)”: it means (3.28).",
               "Dengan (3.11), boundary term mesti dibaca +N<sub>i</sub>|<sub>L</sub>V<sub>L</sub> + N<sub>i</sub>|<sub>0</sub>V<sub>0</sub> − dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> − dN<sub>i</sub>/dx|<sub>x=0</sub>M<sub>0</sub>. (3.26) betul. "
               "(3.27) tertinggal tanda negatif di dalam kurungan dan mencetak −(N<sub>i</sub>|<sub>L</sub>V<sub>L</sub> − N<sub>i</sub>|<sub>0</sub>V<sub>0</sub>), jadi term V<sub>L</sub>-nya bertanda salah. (3.28) mengekalkan kesilapan itu dan juga mencetak +dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> sedangkan −dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub> yang betul; term −dN<sub>i</sub>/dx|<sub>x=0</sub>M<sub>0</sub>-nya betul. "
               "(3.31) mempunyai kedua-dua term moment yang betul, dan bagi i = 4 kesilapan V<sub>L</sub> tidak memberi kesan kerana N<sub>4</sub>|<sub>L</sub> = 0, jadi (3.32), (3.33) dan worked example adalah betul. Semak: dalam Worked Example 3.1, b<sub>3</sub> bagi element 2 ialah −5 kN, iaitu V<sub>L</sub> dalam (3.51a). "
               "Selain itu, selepas (3.30) teks menyebut “the right side of Eq. (3.30)”: maksudnya (3.28).")
        + H3("The nodal values pick the boundary terms", "Nilai nodal memilih boundary term")
        + SB(P("Now let the table (3.29)–(3.30) decide what survives. For i = 4 only dN<sub>4</sub>/dx at x = L is not zero:", "Sekarang biarkan jadual (3.29)–(3.30) menentukan apa yang kekal. Bagi i = 4 hanya dN<sub>4</sub>/dx pada x = L yang bukan sifar:"))
        + A.eq("e_i4", "(3.31)–(3.33)")
        + SB(P("The same for i = 1, 2, 3 leaves exactly one end quantity in each equation, b<sub>i</sub>, and the discretised weak form of the beam:", "Perkara yang sama bagi i = 1, 2, 3 meninggalkan tepat satu kuantiti hujung dalam setiap persamaan, b<sub>i</sub>, dan weak form bagi beam yang telah di-discretise:"))
        + A.eq("e_bvec") + A.eq("e_weak34", "(3.34)")
        + OK("What b<sub>i</sub> means", "Maksud b<sub>i</sub>",
             "b<sub>1</sub> and b<sub>3</sub> are the forces applied to the element at its ends (up +), b<sub>2</sub> and b<sub>4</sub> the couples (anticlockwise +): the directions of the dofs. At a free end they are the applied loads, at a support the reactions, and at a node shared by two elements the b’s of the two elements cancel on assembly (the text writes them as 0 from the start). "
             "With the internal M (sagging +) and V of this course, b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L).",
             "b<sub>1</sub> dan b<sub>3</sub> ialah force yang dikenakan pada element di hujungnya (ke atas +), b<sub>2</sub> dan b<sub>4</sub> ialah couple (lawan arah jam +): arah dof. Pada hujung bebas ia ialah load yang dikenakan, pada support ia ialah reaction, dan pada node yang dikongsi dua element, b bagi kedua-dua element saling membatalkan semasa assembly (teks menulisnya sebagai 0 dari awal). "
             "Dengan M (sagging +) dan V dalaman kursus ini, b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L).")
        + KP([("Galerkin: weight the residual with N<sub>i</sub>, integrate, integrate by parts twice.", "Galerkin: darab residual dengan N<sub>i</sub>, integrate, integration by parts dua kali."),
              ("First IBP brings out the end shears, the second the end moments; both derivatives become second order.", "IBP pertama mengeluarkan end shear, yang kedua end moment; kedua-dua derivative menjadi peringkat kedua."),
              ("Weak form (3.34): ∫ (d²N<sub>i</sub>/dx²) EI (d²N<sub>j</sub>/dx²) dx d<sub>j</sub> = ∫ qN<sub>i</sub> dx + b<sub>i</sub>; b<sub>1</sub> = V<sub>0</sub>, b<sub>2</sub> = −M<sub>0</sub>, b<sub>3</sub> = V<sub>L</sub>, b<sub>4</sub> = −M<sub>L</sub> (signs of (3.27)–(3.28) corrected).", "Weak form (3.34): ∫ (d²N<sub>i</sub>/dx²) EI (d²N<sub>j</sub>/dx²) dx d<sub>j</sub> = ∫ qN<sub>i</sub> dx + b<sub>i</sub>; b<sub>1</sub> = V<sub>0</sub>, b<sub>2</sub> = −M<sub>0</sub>, b<sub>3</sub> = V<sub>L</sub>, b<sub>4</sub> = −M<sub>L</sub> (tanda (3.27)–(3.28) dibetulkan).")])
        + QC("q3", "In (3.34), which end quantity reaches the equation i = 2?", "Dalam (3.34), kuantiti hujung manakah yang sampai ke persamaan i = 2?",
             [("a", "−M<sub>0</sub>, the couple at x = 0", "−M<sub>0</sub>, couple pada x = 0"), ("b", "V<sub>0</sub>, the shear at x = 0", "V<sub>0</sub>, shear pada x = 0"), ("c", "−M<sub>L</sub>, the couple at x = L", "−M<sub>L</sub>, couple pada x = L")],
             "a", "N<sub>2</sub> is zero at both nodes and its slope is 1 at x = 0 and 0 at x = L, so of the four boundary terms only −dN<sub>2</sub>/dx|<sub>x=0</sub>M<sub>0</sub> = −M<sub>0</sub> survives: b<sub>2</sub> = −M<sub>0</sub>.",
             "N<sub>2</sub> sifar pada kedua-dua node dan slope-nya 1 pada x = 0 dan 0 pada x = L, jadi daripada empat boundary term hanya −dN<sub>2</sub>/dx|<sub>x=0</sub>M<sub>0</sub> = −M<sub>0</sub> yang kekal: b<sub>2</sub> = −M<sub>0</sub>.")
        + QC("q3b", "How many integrations by parts does the beam need, and what do their boundary terms give?", "Berapa kali integration by parts diperlukan oleh beam, dan apakah yang diberi oleh boundary term-nya?",
             [("a", "One: the end shears", "Satu: end shear"), ("b", "Two: the end shears and the end moments", "Dua: end shear dan end moment"), ("c", "Two: the end deflections and the end rotations", "Dua: deflection dan rotation di hujung")],
             "b", "The fourth derivative is lowered twice. The first integration by parts leaves the shear at the ends and the second leaves the moment: the four natural quantities b<sub>1</sub> … b<sub>4</sub>. Deflection and rotation are the essential quantities, imposed after assembly.",
             "Fourth derivative diturunkan dua kali. Integration by parts pertama meninggalkan shear pada hujung dan yang kedua meninggalkan moment: empat natural quantity b<sub>1</sub> … b<sub>4</sub>. Deflection dan rotation ialah essential quantity, yang dikenakan selepas assembly.")
    )
    S.append(("n3", "Galerkin with two integrations by parts", "Galerkin dengan dua kali integration by parts", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("Written for one element, the weak form (3.34) is the local equilibrium equation of the element, [k]{d} = {r} (3.39), with", "Ditulis bagi satu element, weak form (3.34) ialah persamaan equilibrium tempatan bagi element itu, [k]{d} = {r} (3.39), dengan")
        + A.eq("e_kq")
        + H3("The stiffness matrix", "Stiffness matrix")
        + SB(P("Each k<sub>ij</sub> integrates a product of two second derivatives, and those are linear in x:", "Setiap k<sub>ij</sub> meng-integrate hasil darab dua second derivative, dan kedua-duanya linear dalam x:"))
        + A.eq("e_d2N")
        + SB(P("Two entries by hand, as the text does:", "Dua entri secara tangan, seperti dalam teks:")) + A.eq("e_k12", "(3.41)") + A.eq("e_k34", "(3.42)")
        + NOTE("A misprint in (3.41) and (3.42)", "Salah cetak dalam (3.41) dan (3.42)",
               "The text prints d²N<sub>2</sub>/dx² as 6x/L² + 4/L and d²N<sub>4</sub>/dx² as 6x/L² + 2/L; both constants are negative, as above. The results 6EI/L² and −6EI/L² are still right, because ∫ (d²N<sub>1</sub>/dx²) dx = ∫ (d²N<sub>3</sub>/dx²) dx = 0 makes the constant part vanish. "
               "The text also calls (3.36) the equation of “one particular bar element”: read beam element.",
               "Teks mencetak d²N<sub>2</sub>/dx² sebagai 6x/L² + 4/L dan d²N<sub>4</sub>/dx² sebagai 6x/L² + 2/L; kedua-dua pemalar itu negatif, seperti di atas. Keputusan 6EI/L² dan −6EI/L² tetap betul, kerana ∫ (d²N<sub>1</sub>/dx²) dx = ∫ (d²N<sub>3</sub>/dx²) dx = 0 menghapuskan bahagian pemalar. "
               "Teks juga memanggil (3.36) persamaan bagi “one particular bar element”: baca beam element.")
        + SB(P("All sixteen entries, integrated the same way:", "Kesemua enam belas entri, di-integrate dengan cara yang sama:"))
        + A.eq("e_k", "(3.43)")
        + OK("Checks on [k]", "Semakan ke atas [k]",
             "[k] is symmetric, as Bubnov–Galerkin always gives. And a rigid-body motion needs no force: lifting the whole element (d = 1, 0, 1, 0) or turning it about node 1 (d = 0, 1, L, 1) must give zero nodal forces. "
             "You have met the entries in structural analysis: 4EI/L and 2EI/L are the near-end and far-end moments of the slope-deflection method for a unit rotation (hence the carry-over factor 1/2), 12EI/L³ and 6EI/L² the sway terms.",
             "[k] adalah simetri, seperti yang sentiasa diberi oleh Bubnov–Galerkin. Dan rigid-body motion tidak memerlukan force: menaikkan seluruh element (d = 1, 0, 1, 0) atau memutarkannya terhadap node 1 (d = 0, 1, L, 1) mesti memberi nodal force sifar. "
             "Anda pernah bertemu entri ini dalam analisis struktur: 4EI/L dan 2EI/L ialah moment hujung dekat dan hujung jauh dalam slope-deflection method bagi satu unit rotation (maka carry-over factor ialah 1/2), 12EI/L³ dan 6EI/L² ialah term sway.")
        + A.eq("e_rigid")
        + H3("Equivalent nodal loads", "Equivalent nodal load")
        + SB(P("q<sub>i</sub> = ∫ qN<sub>i</sub> dx are the nodal forces and couples that bend the element as the distributed load does (Fig. 3.4). For a uniform q:", "q<sub>i</sub> = ∫ qN<sub>i</sub> dx ialah nodal force dan couple yang melenturkan element seperti distributed load (Rajah 3.4). Bagi q seragam:"))
        + A.eq("e_quni", "(3.45)")
        + A.fig("fig_eqload", "Equivalent nodal loads of a uniform load and of a point load at mid-length, drawn for downward loads (text Fig. 3.4).", "Equivalent nodal load bagi load seragam dan point load di tengah panjang, dilukis bagi load ke bawah (teks Rajah 3.4).", 560)
        + SB(P("The couples qL²/12 have the size of the fixed-end moments of structural analysis, but the opposite sign: a clamp holding a uniformly loaded member applies couples that keep its ends from turning, while {q} is the load that the span passes to the nodes, equal and opposite to what the clamps would supply. The two couples have opposite signs at the two ends. "
               "A point load P at x = a inside the element acts at one point, so the integral simply picks the shape functions there:",
               "Couple qL²/12 mempunyai magnitud fixed-end moment dalam analisis struktur, tetapi tandanya bertentangan: clamp yang memegang member dengan load seragam mengenakan couple yang menghalang hujungnya daripada berputar, manakala {q} ialah load yang dipindahkan oleh rentang kepada node, sama besar dan bertentangan arah dengan couple clamp itu. Kedua-dua couple bertentangan tanda pada kedua-dua hujung. "
               "Point load P pada x = a di dalam element bertindak pada satu titik, jadi integral itu hanya mengambil nilai shape function di situ:"))
        + A.eq("e_qpoint")
        + OK("Check every load vector", "Semak setiap load vector",
             "Because the shape functions reproduce any straight line exactly, the nodal forces add up to the total load and, with the couples, reproduce its moment about node 1:",
             "Oleh kerana shape function menghasilkan semula sebarang garis lurus dengan tepat, jumlah nodal force sama dengan jumlah load dan, bersama couple, menghasilkan semula moment-nya terhadap node 1:")
        + A.eq("e_qcheck")
        + MINI("bm-load")
        + MORE("beam-hermite")
        + KP([("[k] = (EI/L³)[12 6L −12 6L; 6L 4L² −6L 2L²; −12 −6L 12 −6L; 6L 2L² −6L 4L²], (3.43).", "[k] = (EI/L³)[12 6L −12 6L; 6L 4L² −6L 2L²; −12 −6L 12 −6L; 6L 2L² −6L 4L²], (3.43)."),
              ("Uniform q: {qL/2, qL²/12, qL/2, −qL²/12}; point load: q<sub>i</sub> = P N<sub>i</sub>(a), {P/2, PL/8, P/2, −PL/8} at mid-length.", "q seragam: {qL/2, qL²/12, qL/2, −qL²/12}; point load: q<sub>i</sub> = P N<sub>i</sub>(a), {P/2, PL/8, P/2, −PL/8} di tengah panjang."),
              ("Checks: symmetry, rigid-body motions, total load and its moment.", "Semakan: simetri, rigid-body motion, jumlah load dan moment-nya.")])
        + QC("q4", "An element 3 m long carries a uniform load q = −10 kN m<sup>−1</sup> (down). What is q<sub>4</sub>?", "Satu element sepanjang 3 m membawa load seragam q = −10 kN m<sup>−1</sup> (ke bawah). Berapakah q<sub>4</sub>?",
             [("a", "+7.5 kN m", "+7.5 kN m"), ("b", "−7.5 kN m", "−7.5 kN m"), ("c", "+15 kN m", "+15 kN m")],
             "a", "q<sub>4</sub> = −qL²/12 = −(−10)(9)/12 = +7.5 kN m, anticlockwise at node 2, while q<sub>2</sub> = −7.5 kN m is clockwise at node 1. A clamp under the same downward load would apply the opposite couples (anticlockwise at the left end): {q} is the fixed-end moments with the sign reversed.",
             "q<sub>4</sub> = −qL²/12 = −(−10)(9)/12 = +7.5 kN m, lawan arah jam di node 2, manakala q<sub>2</sub> = −7.5 kN m ikut arah jam di node 1. Clamp di bawah load ke bawah yang sama akan mengenakan couple yang bertentangan (lawan arah jam di hujung kiri): {q} ialah fixed-end moment dengan tanda diterbalikkan.")
        + QC("q4b", "A point load P = −8 kN (down) acts at mid-length of an element 2 m long. What is q<sub>2</sub>?", "Satu point load P = −8 kN (ke bawah) bertindak di tengah panjang satu element sepanjang 2 m. Berapakah q<sub>2</sub>?",
             [("a", "−4 kN", "−4 kN"), ("b", "−2 kN m", "−2 kN m"), ("c", "+2 kN m", "+2 kN m")],
             "b", "q<sub>2</sub> = P N<sub>2</sub>(L/2) = PL/8 = −8 × 2/8 = −2 kN m. The whole vector is {−4 kN, −2 kN m, −4 kN, +2 kN m}: −4 kN is q<sub>1</sub>, a force, and +2 kN m is q<sub>4</sub>. Set this load in the figure above to see it.",
             "q<sub>2</sub> = P N<sub>2</sub>(L/2) = PL/8 = −8 × 2/8 = −2 kN m. Vektor penuhnya ialah {−4 kN, −2 kN m, −4 kN, +2 kN m}: −4 kN ialah q<sub>1</sub>, iaitu force, dan +2 kN m ialah q<sub>4</sub>. Tetapkan load ini dalam rajah di atas untuk melihatnya.")
    )
    S.append(("n4", "The element stiffness matrix and the load vector", "Element stiffness matrix dan load vector", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("A beam of several elements is assembled as the bar was, now with two dofs per node. Number the nodes from 1, left to right; node n carries D<sub>2n−1</sub> = w<sub>n</sub> and D<sub>2n</sub> = θ<sub>n</sub>, and a superscript names the element:",
          "Beam dengan beberapa element di-assemble seperti bar, kini dengan dua dof setiap node. Nomborkan node bermula daripada 1, dari kiri ke kanan; node n membawa D<sub>2n−1</sub> = w<sub>n</sub> dan D<sub>2n</sub> = θ<sub>n</sub>, dan superscript menamakan element:")
        + A.fig("fig_assembly", "Local and global numbering of two beam elements (text Fig. 3.5).", "Penomboran tempatan dan global bagi dua beam element (teks Rajah 3.5).", 520)
        + A.eq("e_KDR", "(3.49)")
        + SB(P("Element 1 owns D<sub>1</sub> … D<sub>4</sub> and element 2 owns D<sub>3</sub> … D<sub>6</sub>, so the 2 × 2 block of the shared node receives both:", "Element 1 memiliki D<sub>1</sub> … D<sub>4</sub> dan element 2 memiliki D<sub>3</sub> … D<sub>6</sub>, jadi blok 2 × 2 bagi node yang dikongsi menerima kedua-duanya:"))
        + A.eq("e_assem", "(3.48)")
        + NOTE("A misprint in (3.48)", "Salah cetak dalam (3.48)",
               "Row 2, column 4 is printed k<sup>2</sup><sub>24</sub>; it is k<sup>1</sup><sub>24</sub>, since rows and columns 1–2 belong to element 1 only (row 4, column 2 has k<sup>1</sup><sub>42</sub>, as symmetry requires). The right-hand side is right. "
               "The text also speaks of “two bar elements” at the start of §3.6: read beam elements.",
               "Baris 2, lajur 4 dicetak k<sup>2</sup><sub>24</sub>; sepatutnya k<sup>1</sup><sub>24</sub>, kerana baris dan lajur 1–2 milik element 1 sahaja (baris 4, lajur 2 mempunyai k<sup>1</sup><sub>42</sub>, seperti yang dikehendaki oleh simetri). Sebelah kanan adalah betul. "
               "Teks juga menyebut “two bar elements” di awal §3.6: baca beam element.")
        + H3("Supports", "Support")
        + SB(P("A support prescribes dofs (Fig. 3.6, (3.50)): a fixed end D<sub>2n−1</sub> = D<sub>2n</sub> = 0, a pin or roller D<sub>2n−1</sub> = 0 only. As for the bar, a known dof is imposed by striking its row and column (its column times the value moves to the right first if the value is not zero). "
               "After the solution the struck rows give the reactions B, a force at a held deflection and a couple at a held rotation.",
               "Support menetapkan dof (Rajah 3.6, (3.50)): hujung fixed D<sub>2n−1</sub> = D<sub>2n</sub> = 0, pin atau roller D<sub>2n−1</sub> = 0 sahaja. Seperti bar, dof yang diketahui dikenakan dengan membuang baris dan lajurnya (hasil darab lajurnya dengan nilai itu dipindahkan ke kanan dahulu jika nilainya bukan sifar). "
               "Selepas penyelesaian, baris yang dibuang memberi reaction B, iaitu force pada deflection yang ditahan dan couple pada rotation yang ditahan."))
        + H3("Worked Example 3.1 with two elements", "Worked Example 3.1 dengan dua element")
        + STEP("Element matrices and loads", "Element matrix dan load",
               A.eq("e_we_k", "(3.53)") + P("12EI/L<sub>e</sub>³ = 6EI/L<sub>e</sub>² = 39 990 and 4EI/L<sub>e</sub> = 53 320, which the text rounds to 4.00 and 5.33 × 10<sup>4</sup>.", "12EI/L<sub>e</sub>³ = 6EI/L<sub>e</sub>² = 39 990 dan 4EI/L<sub>e</sub> = 53 320, yang dibundarkan oleh teks kepada 4.00 dan 5.33 × 10<sup>4</sup>.")
               + A.eq("e_we_r", "(3.54)–(3.55)") + P("The tip load P = −5 kN acts at node 3, which is local node 2 of element 2: it joins r<sup>2</sup><sub>3</sub>. The b’s at node 2 cancel and are written 0.", "Tip load P = −5 kN bertindak di node 3, iaitu node tempatan 2 bagi element 2: ia masuk ke r<sup>2</sup><sub>3</sub>. b di node 2 saling membatalkan dan ditulis 0."))
        + STEP("Assemble", "Assemble", A.eq("e_we_K", "(3.56)–(3.58)") + P("At node 2, K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub> = 8.00 × 10<sup>4</sup>, K<sub>44</sub> = 10.66 × 10<sup>4</sup> (the text rounds to 10.7) and K<sub>34</sub> = −4.00 + 4.00 = 0.", "Di node 2, K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub> = 8.00 × 10<sup>4</sup>, K<sub>44</sub> = 10.66 × 10<sup>4</sup> (teks membundarkannya kepada 10.7) dan K<sub>34</sub> = −4.00 + 4.00 = 0."))
        + STEP("Strike D<sub>1</sub> = D<sub>2</sub> = 0 and solve", "Buang D<sub>1</sub> = D<sub>2</sub> = 0 dan selesaikan", A.eq("e_we_red", "(3.59)") + A.eq("e_we_D", "(3.60)"))
        + STEP("Reactions from the struck rows", "Reaction daripada baris yang dibuang", A.eq("e_we_B", "(3.61)–(3.62)"))
        + OK("The nodal values are exact", "Nilai nodal adalah tepat",
             "D<sub>3</sub> … D<sub>6</sub> equal the exact (3.52) at x = 2 and 4 m, and B<sub>1</sub>, B<sub>2</sub> equal the statics of §1. That is no accident: for a beam of constant EI, Hermite elements with consistent loads give exact nodal deflections and rotations, whatever the load. "
             "The text shows the FE values only at the nodes (Fig. 3.8) and calls the result poor; the FE field itself is the cubic of §2, within 3.13 μm of the exact curve.",
             "D<sub>3</sub> … D<sub>6</sub> sama dengan (3.52) tepat pada x = 2 dan 4 m, dan B<sub>1</sub>, B<sub>2</sub> sama dengan statik dalam §1. Ini bukan kebetulan: bagi beam dengan EI malar, element Hermite dengan consistent load memberi deflection dan rotation nodal yang tepat, apa jua load-nya. "
             "Teks hanya menunjukkan nilai FE pada node (Rajah 3.8) dan menyatakan keputusan itu kurang baik; field FE itu sendiri ialah cubic dalam §2, dalam lingkungan 3.13 μm daripada lengkung tepat.")
        + A.fig("fig_we_w", "Worked Example 3.1: deflection with 2 and 4 elements against the exact (3.52), and the error of the FE field (text Figs. 3.8 and 3.9).", "Worked Example 3.1: deflection dengan 2 dan 4 element berbanding (3.52) tepat, dan ralat field FE (teks Rajah 3.8 dan 3.9).", 680)
        + NOTE("The text’s MATLAB code (§3.9)", "Kod MATLAB dalam teks (§3.9)",
               "<code>R(3:6) = R(3:6) + r1</code> should add r2 (no harm here, since r1 = r2), and “% Bar length” means the beam length. This course’s <code>fe_beam.py</code> (Explorer tab) does the same steps for any number of elements, supports and loads; use it to check every matrix of a hand solution.",
               "<code>R(3:6) = R(3:6) + r1</code> sepatutnya menambah r2 (tiada kesan di sini, kerana r1 = r2), dan “% Bar length” bermaksud panjang beam. <code>fe_beam.py</code> kursus ini (tab Explorer) melakukan langkah yang sama bagi sebarang bilangan element, support dan load; gunakannya untuk menyemak setiap matrix dalam penyelesaian tangan.")
        + MINI("bm-assem")
        + TRY("we assem")
        + KP([("Node n: D<sub>2n−1</sub> = w<sub>n</sub>, D<sub>2n</sub> = θ<sub>n</sub>; element e adds its 4 × 4 [k] into rows and columns 2e−1 … 2e+2.", "Node n: D<sub>2n−1</sub> = w<sub>n</sub>, D<sub>2n</sub> = θ<sub>n</sub>; element e menambah [k] 4 × 4-nya ke dalam baris dan lajur 2e−1 … 2e+2."),
              ("Supports: strike the held dofs; reactions from the struck rows, B = K D − R.", "Support: buang dof yang ditahan; reaction daripada baris yang dibuang, B = K D − R."),
              ("Worked Example 3.1: D<sub>5</sub> = −6.402 × 10<sup>−3</sup> m, D<sub>6</sub> = −2.301 × 10<sup>−3</sup> rad, exact; B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m.", "Worked Example 3.1: D<sub>5</sub> = −6.402 × 10<sup>−3</sup> m, D<sub>6</sub> = −2.301 × 10<sup>−3</sup> rad, tepat; B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m.")])
        + QC("q5", "In the assembled [K] of Worked Example 3.1, why is K<sub>34</sub> = 0?", "Dalam [K] yang di-assemble bagi Worked Example 3.1, mengapa K<sub>34</sub> = 0?",
             [("a", "k<sup>1</sup><sub>34</sub> = −6EI/L<sub>e</sub>² and k<sup>2</sup><sub>12</sub> = +6EI/L<sub>e</sub>² cancel", "k<sup>1</sup><sub>34</sub> = −6EI/L<sub>e</sub>² dan k<sup>2</sup><sub>12</sub> = +6EI/L<sub>e</sub>² saling membatalkan"), ("b", "Node 1 is fixed", "Node 1 adalah fixed"), ("c", "The load is uniform", "Load adalah seragam")],
             "a", "Node 2 is the right end of element 1 and the left end of element 2: K<sub>34</sub> = k<sup>1</sup><sub>34</sub> + k<sup>2</sup><sub>12</sub>. With equal lengths the two sway terms are equal and opposite. With unequal elements K<sub>34</sub> would not vanish.",
             "Node 2 ialah hujung kanan element 1 dan hujung kiri element 2: K<sub>34</sub> = k<sup>1</sup><sub>34</sub> + k<sup>2</sup><sub>12</sub>. Dengan panjang yang sama, kedua-dua term sway sama besar dan bertentangan. Dengan element yang tidak sama panjang, K<sub>34</sub> tidak akan menjadi sifar.")
        + QC("q5b", "The cantilever of the worked example is meshed with two beam elements. How large is the system left to solve after D<sub>1</sub> = D<sub>2</sub> = 0?", "Cantilever dalam worked example di-mesh dengan dua beam element. Berapakah saiz sistem yang tinggal untuk diselesaikan selepas D<sub>1</sub> = D<sub>2</sub> = 0?",
             [("a", "2 × 2", "2 × 2"), ("b", "4 × 4", "4 × 4"), ("c", "6 × 6", "6 × 6")],
             "b", "Three nodes with two dofs each give a 6 × 6 [K]. The fixed end removes two rows and two columns, which leaves 4 × 4 for D<sub>3</sub> … D<sub>6</sub>, (3.59).",
             "Tiga node dengan dua dof setiap satu memberi [K] 6 × 6. Hujung fixed membuang dua baris dan dua lajur, yang meninggalkan 4 × 4 bagi D<sub>3</sub> … D<sub>6</sub>, (3.59).")
    )
    S.append(("n5", "Assembly, supports and Worked Example 3.1", "Assembly, support dan Worked Example 3.1", body))

    # ---- n6 --------------------------------------------------------------
    body = (
        P("With {D} known, each element reads its own dofs {d}<sup>e</sup> from it ((3.63)–(3.64)) and its end forces follow from its own equation, (3.39) turned round:",
          "Apabila {D} diketahui, setiap element membaca dof-nya sendiri {d}<sup>e</sup> daripadanya ((3.63)–(3.64)) dan end force-nya diperoleh daripada persamaannya sendiri, (3.39) yang disusun semula:")
        + A.eq("e_endf") + A.eq("e_we_b")
        + SB(P("Read them with the meaning of b<sub>i</sub> from §3: forces and couples on the element’s ends. In sagging M and V = dM/dx they are the bending moment and the shear at x = 0, 2 and 4 m:", "Bacanya dengan maksud b<sub>i</sub> daripada §3: force dan couple pada hujung element. Dalam M sagging dan V = dM/dx, ia ialah bending moment dan shear pada x = 0, 2 dan 4 m:"))
        + A.eq("e_we_bMV")
        + A.fig("fig_we_MV", "Worked Example 3.1, two elements: EI d²w/dx² and EI d³w/dx³ of the FE field against the end forces {b} and the exact diagrams.", "Worked Example 3.1, dua element: EI d²w/dx² dan EI d³w/dx³ daripada field FE berbanding end force {b} dan rajah tepat.", 680)
        + H3("Why not M = EI d²w/dx² of the field?", "Mengapa tidak M = EI d²w/dx² daripada field?")
        + SB(P("The FE field also gives a moment and a shear, from the second and third derivatives of the cubic:", "Field FE juga memberi moment dan shear, daripada second dan third derivative bagi cubic:"))
        + A.eq("e_feMV") + A.eq("e_we_feMV")
        + SB(P("The exact w of a uniform load is a quartic and the element’s w is a cubic, so the field’s moment is a straight line where the exact moment is a parabola: right on average, wrong at the element ends, where design needs it. The error at the wall is exactly the fixed-end moment of the element’s load:",
               "w tepat bagi load seragam ialah kuartik dan w element ialah cubic, jadi moment field ialah garis lurus sedangkan moment tepat ialah parabola: betul secara purata, salah di hujung element, iaitu tempat nilai moment diperlukan untuk reka bentuk. Ralat di dinding tepat sama dengan fixed-end moment bagi load element itu:"))
        + A.eq("e_Merr")
        + SB(P("The end forces are exact because they come from the equilibrium of each element with its consistent loads, not from differentiating w. Between the nodes, the statics of the element from its node 1 gives the exact M and V everywhere:",
               "End force adalah tepat kerana ia datang daripada equilibrium setiap element dengan consistent load-nya, bukan daripada membezakan w. Di antara node, statik element dari node 1-nya memberi M dan V yang tepat di mana-mana:"))
        + A.eq("e_recover")
        + H3("Refining the mesh", "Memperhalusi mesh")
        + SB(P("EI d²w<sub>h</sub>/dx² converges as the square of the element size, EI d³w<sub>h</sub>/dx³ only as the size, while −b<sub>2</sub> needs no refinement at all:", "EI d²w<sub>h</sub>/dx² menumpu mengikut kuasa dua saiz element, EI d³w<sub>h</sub>/dx³ hanya mengikut saiz, manakala −b<sub>2</sub> tidak memerlukan mesh yang lebih halus:"))
        + A.eq("e_mesh")
        + A.fig("fig_conv", "Error at the wall against the number of elements: slopes 2 and 1 on a log–log plot.", "Ralat di dinding berbanding bilangan element: slope 2 dan 1 pada plot log–log.", 460)
        + MINI("bm-recover")
        + OK("Report M and V from the end forces", "Laporkan M dan V daripada end force",
             "Take reactions, member-end moments and shears from {b} = [k]{d} − {q} (3.65), and moments inside an element from statics with {b}; use EI d²w/dx² only to see the shape, or on a fine mesh. Week 2 found the same for the bar: EA du/dx was the element average, {b} was exact. "
             "Frame programs (Week 5) report member-end forces exactly this way.",
             "Ambil reaction, moment dan shear di hujung member daripada {b} = [k]{d} − {q} (3.65), dan moment di dalam element daripada statik dengan {b}; gunakan EI d²w/dx² hanya untuk melihat bentuk, atau pada mesh yang halus. Minggu 2 mendapati perkara yang sama bagi bar: EA du/dx ialah purata element, {b} tepat. "
             "Program frame (Minggu 5) melaporkan member-end force dengan cara inilah.")
        + TRY("recover")
        + MORE("beam-deep")
        + H3("Next week", "Minggu hadapan")
        + SB(P("Next week (Week 4): the bar element turned to any angle, the plane truss. Before class, read text §4.1–§4.2 (pp. 101–120). Assignment 2 is released in Week 4.",
               "Minggu hadapan (Minggu 4): bar element dipusingkan ke sebarang sudut, iaitu plane truss. Sebelum kelas, baca teks §4.1–§4.2 (ms. 101–120). Assignment 2 dikeluarkan pada Minggu 4."))
        + KP([("{b}<sup>e</sup> = [k]<sup>e</sup>{d}<sup>e</sup> − {q}<sup>e</sup>: b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L), exact.", "{b}<sup>e</sup> = [k]<sup>e</sup>{d}<sup>e</sup> − {q}<sup>e</sup>: b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L), tepat."),
              ("EI d²w/dx² is linear and EI d³w/dx³ constant in an element: −35.33 and 11 at the wall against −36 kN m and 13 kN.", "EI d²w/dx² linear dan EI d³w/dx³ malar dalam element: −35.33 dan 11 di dinding berbanding −36 kN m dan 13 kN."),
              ("The error of EI d²w/dx² at an element end is the fixed-end moment qL<sub>e</sub>²/12 in size; it falls as L<sub>e</sub>².", "Ralat EI d²w/dx² di hujung element ialah sebesar fixed-end moment qL<sub>e</sub>²/12; ia berkurang mengikut L<sub>e</sub>².")])
        + QC("q6", "With two elements, EI d²w/dx² of element 1 at the wall of the worked example is −35.33 kN m. Which moment do you report there?", "Dengan dua element, EI d²w/dx² bagi element 1 di dinding dalam worked example ialah −35.33 kN m. Moment manakah yang anda laporkan di situ?",
             [("a", "−36 kN m, from −b<sup>1</sup><sub>2</sub>", "−36 kN m, daripada −b<sup>1</sup><sub>2</sub>"), ("b", "−35.33 kN m", "−35.33 kN m"), ("c", "Their average, −35.67 kN m", "Puratanya, −35.67 kN m")],
             "a", "The end force b<sup>1</sup><sub>2</sub> = 36 kN m comes from the equilibrium of element 1 and is exact on any mesh; EI d²w/dx² is 0.67 kN m = |q|L<sub>e</sub>²/12 off.",
             "End force b<sup>1</sup><sub>2</sub> = 36 kN m datang daripada equilibrium element 1 dan tepat pada sebarang mesh; EI d²w/dx² tersasar 0.67 kN m = |q|L<sub>e</sub>²/12.")
        + QC("q6b", "The worked example is solved again with four elements instead of two. What happens to the error of EI d²w/dx² at the wall?", "Worked example diselesaikan semula dengan empat element, bukan dua. Apakah yang berlaku kepada ralat EI d²w/dx² di dinding?",
             [("a", "It is halved, to 0.33 kN m", "Ia menjadi separuh, 0.33 kN m"), ("b", "It falls to a quarter, 0.17 kN m", "Ia turun kepada satu perempat, 0.17 kN m"), ("c", "It stays 0.67 kN m", "Ia kekal 0.67 kN m")],
             "b", "The error is |q|L<sub>e</sub>²/12: with L<sub>e</sub> = 1 m it is 2 × 1/12 = 0.17 kN m, so EI d²w/dx² = −35.83 kN m. It falls as the square of the element size. It is the shear from EI d³w/dx³ that is only halved.",
             "Ralatnya ialah |q|L<sub>e</sub>²/12: dengan L<sub>e</sub> = 1 m ia 2 × 1/12 = 0.17 kN m, jadi EI d²w/dx² = −35.83 kN m. Ia berkurang mengikut kuasa dua saiz element. Shear daripada EI d³w/dx³ yang hanya menjadi separuh.")
    )
    S.append(("n6", "End forces and the recovery of M and V", "End force dan recovery bagi M dan V", body))
    return S


RECALL = [
    QC("r1", "Recall · in the Galerkin bar element, what did the boundary term of the integration by parts give?", "Ingat semula · dalam Galerkin bar element, apakah yang diberi oleh boundary term daripada integration by parts?",
       [("a", "The end forces, the natural conditions", "End force, iaitu natural condition"), ("b", "The support displacements", "Displacement di support"), ("c", "The stiffness matrix", "Stiffness matrix")],
       "a", "[N<sub>i</sub> EA du/dx]<sub>0</sub><sup>L</sup> picks the axial force at each end: b<sub>i</sub> is the force on node i. The beam needs two integrations by parts and gets two kinds: end shears and end moments.",
       "[N<sub>i</sub> EA du/dx]<sub>0</sub><sup>L</sup> mengambil axial force pada setiap hujung: b<sub>i</sub> ialah force pada node i. Beam memerlukan dua kali integration by parts dan mendapat dua jenis: end shear dan end moment."),
    QC("r2", "Recall · in Worked Example 2.1 (bar), EA du/dx in element 1 was 17.5 kN and the support force 20 kN. Which gives the exact force at the end of an element?", "Ingat semula · dalam Worked Example 2.1 (bar), EA du/dx dalam element 1 ialah 17.5 kN dan force di support 20 kN. Yang manakah memberi force tepat di hujung element?",
       [("a", "{b} = [k]{u} − {q}", "{b} = [k]{u} − {q}"), ("b", "EA du/dx", "EA du/dx"), ("c", "The average of the two", "Purata kedua-duanya")],
       "a", "The end forces come from the element equation, which keeps the element in equilibrium with its loads; EA du/dx is only the element average. The beam behaves the same way: M and V from {b} are exact, EI d²w/dx² and EI d³w/dx³ are not.",
       "End force datang daripada persamaan element, yang mengekalkan element dalam equilibrium dengan load-nya; EA du/dx hanyalah purata element. Beam berkelakuan sama: M dan V daripada {b} tepat, EI d²w/dx² dan EI d³w/dx³ tidak."),
]

QUICK = [
    MCQ("a1", "How many boundary conditions does the beam ODE (3.10) need, and of which kinds?", "Berapa banyak boundary condition yang diperlukan oleh beam ODE (3.10), dan daripada jenis apa?",
        [("a", "Four: at each end one of w or V, and one of θ or M", "Empat: pada setiap hujung satu daripada w atau V, dan satu daripada θ atau M"), ("b", "Two: the deflection at each end", "Dua: deflection pada setiap hujung"), ("c", "Four essential ones", "Empat yang essential")], "a",
        "A fourth-order ODE needs four. At each end one quantity of each pair (w, V) and (θ, M) is known: a cantilever has w = θ = 0 at the wall and V, M given at the tip, two essential and two natural.",
        "ODE peringkat keempat memerlukan empat. Pada setiap hujung satu kuantiti daripada setiap pasangan (w, V) dan (θ, M) diketahui: cantilever mempunyai w = θ = 0 di dinding dan V, M diberi di hujung, dua essential dan dua natural."),
    MCQ("a2", "Why does the beam element carry the rotation as a dof at each node?", "Mengapa beam element membawa rotation sebagai dof pada setiap node?",
        [("a", "The weak form contains d²w/dx², so w and dw/dx must be continuous between elements (C¹)", "Weak form mengandungi d²w/dx², jadi w dan dw/dx mesti selanjar di antara element (C¹)"), ("b", "To make [k] symmetric", "Untuk menjadikan [k] simetri"), ("c", "Because the load is distributed", "Kerana load adalah teragih")], "a",
        "With w and θ shared at the nodes, the slope cannot jump, and the curvature in ∫ EI (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²) dx is finite everywhere. A linear w would have zero curvature inside and kinks at the nodes.",
        "Dengan w dan θ dikongsi pada node, slope tidak boleh melompat, dan curvature dalam ∫ EI (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²) dx terhingga di mana-mana. w linear akan mempunyai curvature sifar di dalam dan bengkokan tajam pada node."),
    MCQ("a3", "Entry k<sub>22</sub> of the beam element stiffness matrix is", "Entri k<sub>22</sub> bagi beam element stiffness matrix ialah",
        [("a", "4EI/L", "4EI/L"), ("b", "2EI/L", "2EI/L"), ("c", "12EI/L³", "12EI/L³")], "a",
        "k<sub>22</sub> = ∫ EI (d²N<sub>2</sub>/dx²)² dx = 4EI/L: the couple at node 1 that turns it through a unit rotation with the other dofs held, the rotational stiffness of slope-deflection. 2EI/L is k<sub>24</sub>, the far-end moment (carry-over factor 1/2).",
        "k<sub>22</sub> = ∫ EI (d²N<sub>2</sub>/dx²)² dx = 4EI/L: couple di node 1 yang memutarkannya sebanyak satu unit rotation dengan dof lain ditahan, iaitu rotational stiffness dalam slope-deflection. 2EI/L ialah k<sub>24</sub>, iaitu moment hujung jauh (carry-over factor 1/2)."),
    MCQ("a4", "A point load P acts at mid-length of an element of length L. The consistent couple q<sub>2</sub> at node 1 is", "Point load P bertindak di tengah panjang element sepanjang L. Consistent couple q<sub>2</sub> di node 1 ialah",
        [("a", "PL/8", "PL/8"), ("b", "PL/12", "PL/12"), ("c", "P/2", "P/2")], "a",
        "q<sub>2</sub> = P N<sub>2</sub>(L/2) = P(L/8): the size of the fixed-end moment of a central point load (with the opposite sign, as for a uniform load). PL/12 belongs to a uniform load, q L × L/12.",
        "q<sub>2</sub> = P N<sub>2</sub>(L/2) = P(L/8): magnitud fixed-end moment bagi point load di tengah (dengan tanda bertentangan, seperti load seragam). PL/12 milik load seragam, q L × L/12."),
    MCQ("a5", "How do the two-element nodal deflections of Worked Example 3.1 compare with the exact solution (3.52)?", "Bagaimanakah deflection nodal dua element dalam Worked Example 3.1 berbanding dengan penyelesaian tepat (3.52)?",
        [("a", "Equal at the nodes", "Sama pada node"), ("b", "About 5% low", "Lebih kurang 5% lebih rendah"), ("c", "Exact only at the tip", "Tepat hanya di hujung")], "a",
        "For constant EI, Hermite elements with consistent loads give exact nodal deflections and rotations: −2.101 and −6.402 × 10<sup>−3</sup> m at x = 2 and 4 m, as (3.52). Between the nodes the cubic misses the quartic by at most 3.13 μm.",
        "Bagi EI malar, element Hermite dengan consistent load memberi deflection dan rotation nodal yang tepat: −2.101 dan −6.402 × 10<sup>−3</sup> m pada x = 2 dan 4 m, seperti (3.52). Di antara node, cubic tersasar daripada kuartik paling banyak 3.13 μm."),
    MCQ("a6", "With two elements, EI d²w/dx² at the wall of the worked example is −35.33 kN m against the exact −36 kN m. Which statement is right?", "Dengan dua element, EI d²w/dx² di dinding dalam worked example ialah −35.33 kN m berbanding −36 kN m yang tepat. Pernyataan manakah yang betul?",
        [("a", "The error, |q|L<sub>e</sub>²/12, falls as the square of the element size; −b<sup>1</sup><sub>2</sub> = −36 kN m on every mesh", "Ralat, |q|L<sub>e</sub>²/12, berkurang mengikut kuasa dua saiz element; −b<sup>1</sup><sub>2</sub> = −36 kN m pada setiap mesh"),
         ("b", "EI d²w/dx² is exact and −b<sup>1</sup><sub>2</sub> approximate", "EI d²w/dx² tepat dan −b<sup>1</sup><sub>2</sub> approximate"), ("c", "Both become exact with three elements", "Kedua-duanya menjadi tepat dengan tiga element")], "a",
        "Three elements give −35.70, four −35.83, eight −35.96 kN m: the error qL<sub>e</sub>²/12 quarters each time the elements are halved, but never vanishes. The end force is exact from the start.",
        "Tiga element memberi −35.70, empat −35.83, lapan −35.96 kN m: ralat qL<sub>e</sub>²/12 menjadi suku setiap kali element dibahagi dua, tetapi tidak pernah hilang. End force tepat sejak awal."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="2" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student models a cantilever (fixed at x = 0, L = 4 m, EI = 26 660 kN m², uniform q = −2 kN m<sup>−1</sup>, no tip load) with one beam element. One line contains the slip. Which one?",
        "Seorang pelajar memodelkan cantilever (fixed pada x = 0, L = 4 m, EI = 26 660 kN m², q seragam = −2 kN m<sup>−1</sup>, tiada tip load) dengan satu beam element. Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>12EI/L³ = 4998.75 kN m<sup>−1</sup>, 6EI/L² = 9997.5 kN, 4EI/L = 26 660 kN m.</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("Consistent loads: {q} = {qL/2, qL²/12, qL/2, qL²/12} = {−4, −2.667, −4, −2.667}.", "Consistent load: {q} = {qL/2, qL²/12, qL/2, qL²/12} = {−4, −2.667, −4, −2.667}.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("w<sub>1</sub> = θ<sub>1</sub> = 0: strike rows and columns 1 and 2.", "w<sub>1</sub> = θ<sub>1</sub> = 0: buang baris dan lajur 1 dan 2.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>[4998.75 −9997.5; −9997.5 26 660]{w<sub>2</sub>, θ<sub>2</sub>} = {q<sub>3</sub>, q<sub>4</sub>}.</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>w<sub>2</sub> = −4.00 × 10<sup>−3</sup> m, θ<sub>2</sub> = −1.60 × 10<sup>−3</sup> rad.</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 2: q<sub>4</sub> = −qL²/12 = +2.667 kN m. The couples of a uniform load have opposite signs at the two ends (Fig. 3.4), as the fixed-end moments of a clamped member do (with the sign reversed). With +2.667 the solution is w<sub>2</sub> = −2.40 × 10<sup>−3</sup> m and θ<sub>2</sub> = −0.80 × 10<sup>−3</sup> rad, "
        "equal to qL⁴/(8EI) and qL³/(6EI). The check that catches the slip: one Hermite element gives exact nodal values for a uniform load, so w<sub>2</sub> must equal qL⁴/(8EI); the slip made it 67% too large.",
        "Baris 2: q<sub>4</sub> = −qL²/12 = +2.667 kN m. Couple bagi load seragam bertentangan tanda pada kedua-dua hujung (Rajah 3.4), sama seperti fixed-end moment bagi member yang diapit (dengan tanda diterbalikkan). Dengan +2.667 penyelesaiannya ialah w<sub>2</sub> = −2.40 × 10<sup>−3</sup> m dan θ<sub>2</sub> = −0.80 × 10<sup>−3</sup> rad, "
        "sama dengan qL⁴/(8EI) dan qL³/(6EI). Semakan yang menangkapnya: satu element Hermite memberi nilai nodal tepat bagi load seragam, jadi w<sub>2</sub> mesti sama dengan qL⁴/(8EI); kesilapan itu menjadikannya 67% terlalu besar.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function H(){ return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5>"; }
  // b1: consistent loads of a point load inside an element, q_i = P N_i(a)
  function Na(P){ var s=P.a/P.L; return [1-3*s*s+2*s*s*s, P.a*(1-s)*(1-s), s*s*(3-2*s), -P.a*s*(1-s)]; }
  EX.define("b1", {
    gen: function(r){ var L=pick(r,[3,4,6,8]); return {L:L, a:L*pick(r,[0.25,0.5,0.75]), P:pick(r,[-10,-20,-30,-40])}; },
    text: function(P){ return bi("A beam element of length L = "+N(P.L)+" m carries a point load P = "+N(P.P)+" kN (down) at x = a = "+N(P.a)+" m from node 1. Find its consistent nodal loads q<sub>1</sub>, q<sub>2</sub>, q<sub>3</sub>, q<sub>4</sub> (forces up +, couples anticlockwise +).",
                                   "Satu beam element sepanjang L = "+N(P.L)+" m membawa point load P = "+N(P.P)+" kN (ke bawah) pada x = a = "+N(P.a)+" m dari node 1. Cari consistent nodal load q<sub>1</sub>, q<sub>2</sub>, q<sub>3</sub>, q<sub>4</sub> (force ke atas +, couple lawan arah jam +)."); },
    fields: [{id:"q1", label:["q<sub>1</sub>","q<sub>1</sub>"], unit:"kN", fn:function(P){ return P.P*Na(P)[0]; }, atol:0.01, rtol:0.006},
             {id:"q2", label:["q<sub>2</sub>","q<sub>2</sub>"], unit:"kN m", fn:function(P){ return P.P*Na(P)[1]; }, atol:0.01, rtol:0.006},
             {id:"q3", label:["q<sub>3</sub>","q<sub>3</sub>"], unit:"kN", fn:function(P){ return P.P*Na(P)[2]; }, atol:0.01, rtol:0.006},
             {id:"q4", label:["q<sub>4</sub>","q<sub>4</sub>"], unit:"kN m", fn:function(P){ return P.P*Na(P)[3]; }, atol:0.01, rtol:0.006}],
    hints: [function(P){ return bi("q<sub>i</sub> = ∫ q N<sub>i</sub> dx picks the shape functions at the load: q<sub>i</sub> = P N<sub>i</sub>(a), with N<sub>i</sub> of (3.19).", "q<sub>i</sub> = ∫ q N<sub>i</sub> dx mengambil nilai shape function di tempat load: q<sub>i</sub> = P N<sub>i</sub>(a), dengan N<sub>i</sub> daripada (3.19)."); },
            function(P){ var s=P.a/P.L; return bi("With s = a/L = "+fmt(s,3)+": N<sub>1</sub> = 1 − 3s² + 2s³, N<sub>2</sub> = a(1 − s)², N<sub>3</sub> = s²(3 − 2s), N<sub>4</sub> = −a s(1 − s). Check: q<sub>1</sub> + q<sub>3</sub> = P.",
                                                  "Dengan s = a/L = "+fmt(s,3)+": N<sub>1</sub> = 1 − 3s² + 2s³, N<sub>2</sub> = a(1 − s)², N<sub>3</sub> = s²(3 − 2s), N<sub>4</sub> = −a s(1 − s). Semak: q<sub>1</sub> + q<sub>3</sub> = P."); }],
    solution: function(P){ var n=Na(P);
      return H()+"<p class=\"num\">N(a) = {"+fmt(n[0],4)+", "+fmt(n[1],4)+" m, "+fmt(n[2],4)+", "+fmt(n[3],4)+" m}<br>q<sub>1</sub> = "+fmt(P.P*n[0],3)+" kN, q<sub>2</sub> = "+fmt(P.P*n[1],3)+" kN m<br>q<sub>3</sub> = "+fmt(P.P*n[2],3)+" kN, q<sub>4</sub> = "+fmt(P.P*n[3],3)+" kN m<br>"
        +bi("Check: q<sub>1</sub> + q<sub>3</sub> = ","Semak: q<sub>1</sub> + q<sub>3</sub> = ")+fmt(P.P*(n[0]+n[2]),3)+" = P; q<sub>2</sub> + q<sub>4</sub> + Lq<sub>3</sub> = "+fmt(P.P*(n[1]+n[3]+P.L*n[2]),3)+" = P × a</p>"; }
  });
  // b2: entries of [k] and the consistent couple of a uniform load
  EX.define("b2", {
    gen: function(r){ return {E:pick(r,[200,70,30]), I:pick(r,[50,100,200,400]), L:pick(r,[2,3,4,5,6]), q:pick(r,[-5,-8,-10,-15])}; },
    text: function(P){ return bi("A beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, uniform load q = "+N(P.q)+" kN m<sup>−1</sup> (down). Find k<sub>11</sub>, k<sub>12</sub>, k<sub>22</sub> of [k] (3.43) and the consistent couple q<sub>2</sub>.",
                                   "Satu beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, load seragam q = "+N(P.q)+" kN m<sup>−1</sup> (ke bawah). Cari k<sub>11</sub>, k<sub>12</sub>, k<sub>22</sub> dalam [k] (3.43) dan consistent couple q<sub>2</sub>."); },
    fields: [{id:"k11", label:["k<sub>11</sub>","k<sub>11</sub>"], unit:"kN/m", fn:function(P){ var EI=P.E*P.I; return 12*EI/Math.pow(P.L,3); }, rtol:0.006},
             {id:"k12", label:["k<sub>12</sub>","k<sub>12</sub>"], unit:"kN", fn:function(P){ var EI=P.E*P.I; return 6*EI/(P.L*P.L); }, rtol:0.006},
             {id:"k22", label:["k<sub>22</sub>","k<sub>22</sub>"], unit:"kN m", fn:function(P){ var EI=P.E*P.I; return 4*EI/P.L; }, rtol:0.006},
             {id:"q2", label:["q<sub>2</sub>","q<sub>2</sub>"], unit:"kN m", fn:function(P){ return P.q*P.L*P.L/12; }, atol:0.01, rtol:0.006}],
    hints: [function(P){ return bi("EI in kN m²: E in kN m<sup>−2</sup> is GPa × 10<sup>6</sup> and I is × 10<sup>−6</sup> m⁴, so EI = "+P.E+" × "+P.I+" = "+fmt(P.E*P.I,0)+" kN m².", "EI dalam kN m²: E dalam kN m<sup>−2</sup> ialah GPa × 10<sup>6</sup> dan I ialah × 10<sup>−6</sup> m⁴, jadi EI = "+P.E+" × "+P.I+" = "+fmt(P.E*P.I,0)+" kN m²."); },
            function(P){ return bi("(3.43): k<sub>11</sub> = 12EI/L³, k<sub>12</sub> = 6EI/L², k<sub>22</sub> = 4EI/L. (3.45): q<sub>2</sub> = qL²/12.", "(3.43): k<sub>11</sub> = 12EI/L³, k<sub>12</sub> = 6EI/L², k<sub>22</sub> = 4EI/L. (3.45): q<sub>2</sub> = qL²/12."); }],
    solution: function(P){ var EI=P.E*P.I, L=P.L;
      return H()+"<p class=\"num\">EI = "+fmt(EI,0)+" kN m²<br>k<sub>11</sub> = 12("+fmt(EI,0)+")/"+L+"³ = "+fmt(12*EI/(L*L*L),1)+" kN/m<br>k<sub>12</sub> = 6("+fmt(EI,0)+")/"+L+"² = "+fmt(6*EI/(L*L),1)+" kN<br>k<sub>22</sub> = 4("+fmt(EI,0)+")/"+L+" = "+fmt(4*EI/L,1)+" kN m<br>q<sub>2</sub> = ("+P.q+")("+L+")²/12 = "+fmt(P.q*L*L/12,3)+" kN m</p>"; }
  });
  // b3: cantilever, one element, uniform load and tip load
  function cant(P){ var EI=P.E*P.I, L=P.L; return {EI:EI, w:P.q*Math.pow(L,4)/(8*EI)+P.P*Math.pow(L,3)/(3*EI), t:P.q*Math.pow(L,3)/(6*EI)+P.P*L*L/(2*EI), B1:-(P.q*L+P.P), B2:-(P.q*L*L/2+P.P*L)}; }
  EX.define("b3", {
    gen: function(r){ return {E:pick(r,[200,70]), I:pick(r,[50,100,200]), L:pick(r,[2,3,4,5]), q:pick(r,[-2,-4,-6,-8]), P:pick(r,[-5,-10,-15,-20])}; },
    text: function(P){ return bi("A cantilever, fixed at x = 0, is modelled with one beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, uniform q = "+N(P.q)+" kN m<sup>−1</sup> and a tip load P = "+N(P.P)+" kN (both down). Find w<sub>2</sub> (mm), θ<sub>2</sub> (× 10<sup>−3</sup> rad) and the reactions B<sub>1</sub>, B<sub>2</sub>.",
                                   "Sebuah cantilever, fixed pada x = 0, dimodelkan dengan satu beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, q seragam = "+N(P.q)+" kN m<sup>−1</sup> dan tip load P = "+N(P.P)+" kN (kedua-duanya ke bawah). Cari w<sub>2</sub> (mm), θ<sub>2</sub> (× 10<sup>−3</sup> rad) dan reaction B<sub>1</sub>, B<sub>2</sub>."); },
    fields: [{id:"w2", label:["w<sub>2</sub>","w<sub>2</sub>"], unit:"mm", fn:function(P){ return 1000*cant(P).w; }, rtol:0.006},
             {id:"t2", label:["θ<sub>2</sub>","θ<sub>2</sub>"], unit:"× 10⁻³ rad", fn:function(P){ return 1000*cant(P).t; }, rtol:0.006},
             {id:"B1", label:["B<sub>1</sub>","B<sub>1</sub>"], unit:"kN", fn:function(P){ return cant(P).B1; }, atol:0.01, rtol:0.006},
             {id:"B2", label:["B<sub>2</sub>","B<sub>2</sub>"], unit:"kN m", fn:function(P){ return cant(P).B2; }, atol:0.01, rtol:0.006}],
    hints: [function(P){ var c=cant(P), L=P.L; return bi("Strike rows and columns 1, 2: (EI/L³)[12 −6L; −6L 4L²]{w<sub>2</sub>, θ<sub>2</sub>} = {qL/2 + P, −qL²/12}. EI = "+fmt(c.EI,0)+" kN m²; the right side is {"+fmt(P.q*L/2+P.P,3)+", "+fmt(-P.q*L*L/12,3)+"}.",
                                                 "Buang baris dan lajur 1, 2: (EI/L³)[12 −6L; −6L 4L²]{w<sub>2</sub>, θ<sub>2</sub>} = {qL/2 + P, −qL²/12}. EI = "+fmt(c.EI,0)+" kN m²; sebelah kanan ialah {"+fmt(P.q*L/2+P.P,3)+", "+fmt(-P.q*L*L/12,3)+"}."); },
            function(P){ return bi("The 2 × 2 solves to the exact tip values w<sub>2</sub> = qL⁴/8EI + PL³/3EI, θ<sub>2</sub> = qL³/6EI + PL²/2EI. Reactions from rows 1, 2: B<sub>1</sub> = k<sub>13</sub>w<sub>2</sub> + k<sub>14</sub>θ<sub>2</sub> − qL/2, B<sub>2</sub> = k<sub>23</sub>w<sub>2</sub> + k<sub>24</sub>θ<sub>2</sub> − qL²/12; check them by statics.",
                                   "Sistem 2 × 2 memberi nilai hujung yang tepat w<sub>2</sub> = qL⁴/8EI + PL³/3EI, θ<sub>2</sub> = qL³/6EI + PL²/2EI. Reaction daripada baris 1, 2: B<sub>1</sub> = k<sub>13</sub>w<sub>2</sub> + k<sub>14</sub>θ<sub>2</sub> − qL/2, B<sub>2</sub> = k<sub>23</sub>w<sub>2</sub> + k<sub>24</sub>θ<sub>2</sub> − qL²/12; semak dengan statik."); }],
    solution: function(P){ var c=cant(P), L=P.L, EI=c.EI;
      return H()+"<p class=\"num\">EI = "+fmt(EI,0)+" kN m²; 12EI/L³ = "+fmt(12*EI/(L*L*L),2)+", 6EI/L² = "+fmt(6*EI/(L*L),2)+", 4EI/L = "+fmt(4*EI/L,2)+"<br>w<sub>2</sub> = "+fmt(c.w*1000,4)+" mm, θ<sub>2</sub> = "+fmt(c.t*1000,4)+" × 10⁻³ rad<br>B<sub>1</sub> = −(qL + P) = "+fmt(c.B1,3)+" kN<br>B<sub>2</sub> = −(qL²/2 + PL) = "+fmt(c.B2,3)+" kN m ("+bi("anticlockwise, the wall holds the beam up","lawan arah jam, dinding menahan beam ke atas")+")</p>"; }
  });
  // b4: propped cantilever, one element: only theta2 is free
  function prop(P){ var EI=P.E*P.I, L=P.L, t=-P.q*Math.pow(L,3)/(48*EI); return {EI:EI, t:t, B3:-3*P.q*L/8, B2:-P.q*L*L/8, Mh:-2*EI/L*t}; }
  EX.define("b4", {
    gen: function(r){ return {E:pick(r,[200,70]), I:pick(r,[100,200,300]), L:pick(r,[4,5,6,8]), q:pick(r,[-6,-10,-12,-20])}; },
    text: function(P){ return bi("A propped cantilever (fixed at node 1, roller at node 2) with one beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, uniform q = "+N(P.q)+" kN m<sup>−1</sup> (down). Find θ<sub>2</sub> (× 10<sup>−3</sup> rad), the roller reaction B<sub>3</sub>, the wall couple B<sub>2</sub> and the moment EI d²w<sub>h</sub>/dx² of the field at the wall.",
                                   "Sebuah propped cantilever (fixed di node 1, roller di node 2) dengan satu beam element: E = "+N(P.E)+" GPa, I = "+N(P.I)+" × 10<sup>−6</sup> m⁴, L = "+N(P.L)+" m, q seragam = "+N(P.q)+" kN m<sup>−1</sup> (ke bawah). Cari θ<sub>2</sub> (× 10<sup>−3</sup> rad), reaction roller B<sub>3</sub>, couple dinding B<sub>2</sub> dan moment EI d²w<sub>h</sub>/dx² daripada field di dinding."); },
    fields: [{id:"t2", label:["θ<sub>2</sub>","θ<sub>2</sub>"], unit:"× 10⁻³ rad", fn:function(P){ return 1000*prop(P).t; }, rtol:0.006},
             {id:"B3", label:["B<sub>3</sub>","B<sub>3</sub>"], unit:"kN", fn:function(P){ return prop(P).B3; }, atol:0.01, rtol:0.006},
             {id:"B2", label:["B<sub>2</sub>","B<sub>2</sub>"], unit:"kN m", fn:function(P){ return prop(P).B2; }, atol:0.01, rtol:0.006},
             {id:"Mh", label:["EI d²w<sub>h</sub>/dx²|<sub>x=0</sub>","EI d²w<sub>h</sub>/dx²|<sub>x=0</sub>"], unit:"kN m", fn:function(P){ return prop(P).Mh; }, atol:0.01, rtol:0.006}],
    hints: [function(P){ return bi("Only d<sub>4</sub> = θ<sub>2</sub> is free: (4EI/L) θ<sub>2</sub> = q<sub>4</sub> = −qL²/12. EI = "+fmt(P.E*P.I,0)+" kN m².", "Hanya d<sub>4</sub> = θ<sub>2</sub> yang bebas: (4EI/L) θ<sub>2</sub> = q<sub>4</sub> = −qL²/12. EI = "+fmt(P.E*P.I,0)+" kN m²."); },
            function(P){ return bi("Struck rows: B<sub>3</sub> = k<sub>34</sub>θ<sub>2</sub> − qL/2 with k<sub>34</sub> = −6EI/L²; B<sub>2</sub> = k<sub>24</sub>θ<sub>2</sub> − qL²/12 with k<sub>24</sub> = 2EI/L. Field: EI d²w<sub>h</sub>/dx²|<sub>x=0</sub> = EI d²N<sub>4</sub>/dx²|<sub>x=0</sub> θ<sub>2</sub> = −(2EI/L) θ<sub>2</sub>.",
                                   "Baris yang dibuang: B<sub>3</sub> = k<sub>34</sub>θ<sub>2</sub> − qL/2 dengan k<sub>34</sub> = −6EI/L²; B<sub>2</sub> = k<sub>24</sub>θ<sub>2</sub> − qL²/12 dengan k<sub>24</sub> = 2EI/L. Field: EI d²w<sub>h</sub>/dx²|<sub>x=0</sub> = EI d²N<sub>4</sub>/dx²|<sub>x=0</sub> θ<sub>2</sub> = −(2EI/L) θ<sub>2</sub>."); }],
    solution: function(P){ var c=prop(P), L=P.L;
      return H()+"<p class=\"num\">EI = "+fmt(c.EI,0)+" kN m²<br>θ<sub>2</sub> = −qL³/(48EI) = "+fmt(c.t*1000,4)+" × 10⁻³ rad<br>B<sub>3</sub> = −3qL/8 = "+fmt(c.B3,3)+" kN<br>B<sub>2</sub> = −qL²/8 = "+fmt(c.B2,3)+" kN m, "+bi("so M(0) = −B<sub>2</sub> = ","jadi M(0) = −B<sub>2</sub> = ")+fmt(-c.B2,3)+" kN m ("+bi("exact","tepat")+")<br>EI d²w<sub>h</sub>/dx²|<sub>x=0</sub> = qL²/24 = "+fmt(c.Mh,3)+" kN m: "+bi("one third of the exact wall moment","satu pertiga daripada moment dinding yang tepat")+"</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Consistent loads of a point load", "Consistent load bagi point load"), 3),
    ("b2", ("Entries of the beam [k]", "Entri [k] beam"), 4),
    ("b3", ("A cantilever with one element", "Cantilever dengan satu element"), 4),
    ("b4", ("A propped cantilever: reactions and recovery", "Propped cantilever: reaction dan recovery"), 4),
]

LAB_TASKS = [
    ("c1", ("Tab 1: Take 2 elements and switch between Linear (w only) and Hermite (w and θ). What happens to the slope at node 2, and how large is the error in w between the nodes?",
            "Tab 1: Ambil 2 element dan tukar antara Linear (w sahaja) dan Hermite (w dan θ). Apakah yang berlaku kepada slope di node 2, dan berapa besar ralat w di antara node?"),
           ("detected when the worked example’s cantilever has been interpolated both as Linear and as Hermite with 2 elements", "dikesan apabila cantilever worked example telah di-interpolate sebagai Linear dan sebagai Hermite dengan 2 element")),
    ("we", ("Tab 2: Press Worked Example 3.1 (cantilever, two elements). Read D<sub>3</sub> … D<sub>6</sub>, the reactions B<sub>1</sub>, B<sub>2</sub> and the end forces {b} of both elements.",
            "Tab 2: Tekan Worked Example 3.1 (cantilever, dua element). Baca D<sub>3</sub> … D<sub>6</sub>, reaction B<sub>1</sub>, B<sub>2</sub> dan end force {b} bagi kedua-dua element."),
           ("detected when the Worked Example 3.1 button is pressed", "dikesan apabila butang Worked Example 3.1 ditekan")),
    ("recover", ("Tab 2: Stay on the worked example and plot M(x). Compare EI d²w/dx² at the wall with the exact −36 kN m and with the end moment from {b}. Then refine: how many elements until EI d²w/dx² at the wall is within 1%?",
                 "Tab 2: Kekal pada worked example dan plot M(x). Bandingkan EI d²w/dx² di dinding dengan −36 kN m yang tepat dan dengan end moment daripada {b}. Kemudian perhalusi: berapa element sehingga EI d²w/dx² di dinding berada dalam lingkungan 1%?"),
                ("detected when M(x) is plotted for the worked example and EI d²w/dx² at the wall is within 1% of the exact moment", "dikesan apabila M(x) diplot bagi worked example dan EI d²w/dx² di dinding berada dalam lingkungan 1% daripada moment tepat")),
    ("assem", ("Tab 3: Two elements, the worked example: press Next until the solve step. Which cells does element 2 add to? What are K<sub>33</sub>, K<sub>34</sub>, K<sub>44</sub>, and what do the struck rows 1 and 2 give?",
               "Tab 3: Dua element, worked example: tekan Next sehingga langkah solve. Sel yang mana ditambah oleh element 2? Berapakah K<sub>33</sub>, K<sub>34</sub>, K<sub>44</sub>, dan apakah yang diberi oleh baris 1 dan 2 yang dibuang?"),
              ("detected when the solve step is reached with Next for two elements and the worked-example data", "dikesan apabila langkah solve dicapai dengan Next bagi dua element dan data worked example")),
]

GLOSSARY = [
    ("Euler–Bernoulli beam", "A beam whose plane sections stay plane and normal to the axis: slope = rotation, no shear deformation, no axial force.", "Beam yang keratan satahnya kekal satah dan normal kepada paksi: slope = rotation, tiada shear deformation, tiada axial force."),
    ("deflection w(x)", "The transverse displacement of the beam axis; up positive in this course.", "Displacement melintang paksi beam; positif ke atas dalam kursus ini."),
    ("rotation θ", "θ = dw/dx, the slope of the axis and the rotation of the section; anticlockwise positive.", "θ = dw/dx, slope paksi dan rotation keratan; positif lawan arah jam."),
    ("bending moment M", "M = EI d²w/dx², sagging positive; dM/dx = V.", "M = EI d²w/dx², sagging positif; dM/dx = V."),
    ("shear force V", "V = dM/dx = EI d³w/dx³; dV/dx = q.", "V = dM/dx = EI d³w/dx³; dV/dx = q."),
    ("flexural stiffness EI", "Young’s modulus times the second moment of area of the section (kN m²).", "Young’s modulus didarab second moment of area keratan (kN m²)."),
    ("beam ODE", "EI d⁴w/dx⁴ = q, (3.10): fourth order, so four boundary conditions.", "EI d⁴w/dx⁴ = q, (3.10): peringkat keempat, jadi empat boundary condition."),
    ("essential boundary condition", "A prescribed w or θ at an end: a support; imposed by striking rows and columns.", "w atau θ yang ditetapkan pada satu hujung: support; dikenakan dengan membuang baris dan lajur."),
    ("natural boundary condition", "A prescribed V or M at an end; it enters through the boundary terms b<sub>i</sub>.", "V atau M yang ditetapkan pada satu hujung; ia masuk melalui boundary term b<sub>i</sub>."),
    ("Hermite shape functions", "The cubics N<sub>1</sub> … N<sub>4</sub> (3.19) interpolating the nodal deflections and slopes of a beam element.", "Cubic N<sub>1</sub> … N<sub>4</sub> (3.19) yang meng-interpolate deflection dan slope nodal bagi beam element."),
    ("C¹ continuity", "Deflection and slope both continuous between elements, as a beam needs because its weak form contains d²w/dx².", "Deflection dan slope kedua-duanya selanjar di antara element, seperti yang diperlukan oleh beam kerana weak form-nya mengandungi d²w/dx²."),
    ("integration by parts (twice)", "Moves derivatives from d⁴w/dx⁴ to N<sub>i</sub> until both carry second derivatives; brings out the end shears, then the end moments.", "Memindahkan derivative daripada d⁴w/dx⁴ kepada N<sub>i</sub> sehingga kedua-duanya membawa second derivative; mengeluarkan end shear, kemudian end moment."),
    ("boundary terms b<sub>i</sub>", "The end forces (b<sub>1</sub>, b<sub>3</sub>) and couples (b<sub>2</sub>, b<sub>4</sub>) on an element: loads, reactions, or internal forces that cancel on assembly.", "End force (b<sub>1</sub>, b<sub>3</sub>) dan couple (b<sub>2</sub>, b<sub>4</sub>) pada element: load, reaction, atau internal force yang terbatal semasa assembly."),
    ("beam stiffness matrix [k]", "k<sub>ij</sub> = ∫ EI (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²) dx, (EI/L³)[12 6L −12 6L; …], (3.43).", "k<sub>ij</sub> = ∫ EI (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²) dx, (EI/L³)[12 6L −12 6L; …], (3.43)."),
    ("consistent (equivalent) nodal loads", "q<sub>i</sub> = ∫ qN<sub>i</sub> dx: forces and couples at the nodes that bend the element as the load does; uniform q gives qL/2 and ±qL²/12.", "q<sub>i</sub> = ∫ qN<sub>i</sub> dx: force dan couple pada node yang melenturkan element seperti load; q seragam memberi qL/2 dan ±qL²/12."),
    ("fixed-end moment", "The couple a clamped member needs at each end under its load: qL²/12 for a uniform load, PL/8 for a central point load.", "Couple yang diperlukan oleh member yang diapit pada setiap hujung di bawah load-nya: qL²/12 bagi load seragam, PL/8 bagi point load di tengah."),
    ("global dof numbering", "Node n carries D<sub>2n−1</sub> = w<sub>n</sub> and D<sub>2n</sub> = θ<sub>n</sub>.", "Node n membawa D<sub>2n−1</sub> = w<sub>n</sub> dan D<sub>2n</sub> = θ<sub>n</sub>."),
    ("reactions B", "Force at a held deflection, couple at a held rotation, from the struck rows: B = K D − R.", "Force pada deflection yang ditahan, couple pada rotation yang ditahan, daripada baris yang dibuang: B = K D − R."),
    ("element end forces {b}", "{b} = [k]{d} − {q} (3.65): b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L); exact.", "{b} = [k]{d} − {q} (3.65): b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L); tepat."),
    ("recovery of M and V", "Moment and shear inside an element by statics from its {b}; exact, unlike EI d²w/dx² and EI d³w/dx³ of the field.", "Moment dan shear di dalam element melalui statik daripada {b}-nya; tepat, tidak seperti EI d²w/dx² dan EI d³w/dx³ daripada field."),
    ("nodal exactness", "For constant EI, Hermite elements with consistent loads give exact nodal deflections and rotations for any load.", "Bagi EI malar, element Hermite dengan consistent load memberi deflection dan rotation nodal yang tepat bagi sebarang load."),
]


def short_notes(A):
    return (
        "<h3>§1 " + B("Beam ODE", "Beam ODE") + "</h3>" + A.eq("e_equil", "(3.4), (3.6)", 0.4) + A.eq("e_mom", "(3.5), (3.7)", 0.4) + A.eq("e_curv", "(3.9)", 0.5) + A.eq("e_ode", "(3.10)", 0.5)
        + LI([("w, θ essential; V, M natural; two per end. Fixed: w = θ = 0. Pin/roller: w = 0, M = 0. Free: V, M given.", "w, θ essential; V, M natural; dua setiap hujung. Fixed: w = θ = 0. Pin/roller: w = 0, M = 0. Bebas: V, M diberi.")])
        + "<h3>§2 Hermite</h3>" + A.eq("e_N", "(3.19)", 0.36)
        + "<h3>§3 Weak form</h3>" + A.eq("e_weak34", "(3.34)", 0.4) + A.eq("e_bvec", None, 0.34)
        + "<h3>§4 [k], {q}</h3>" + A.eq("e_k", "(3.43)", 0.42) + A.eq("e_quni", "(3.45)", 0.4)
        + LI([("Point load: q<sub>i</sub> = P N<sub>i</sub>(a); at mid-length {P/2, PL/8, P/2, −PL/8}.", "Point load: q<sub>i</sub> = P N<sub>i</sub>(a); di tengah panjang {P/2, PL/8, P/2, −PL/8}.")])
        + "<h3>§5–§6 Worked Example 3.1</h3>"
        + P("D = {0, 0, −2.101, −1.825, −6.402, −2.301} × 10⁻³ (exact at the nodes); B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m; {b}<sup>1</sup> = {13, 36, −9, −14}, {b}<sup>2</sup> = {9, 14, −5, 0}; M = −36, −14, 0 kN m at x = 0, 2, 4. EI d²w/dx²|<sub>x=0</sub> = −35.33 (2 elements), off by qL<sub>e</sub>²/12.",
            "D = {0, 0, −2.101, −1.825, −6.402, −2.301} × 10⁻³ (tepat pada node); B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m; {b}<sup>1</sup> = {13, 36, −9, −14}, {b}<sup>2</sup> = {9, 14, −5, 0}; M = −36, −14, 0 kN m pada x = 0, 2, 4. EI d²w/dx²|<sub>x=0</sub> = −35.33 (2 element), tersasar qL<sub>e</sub>²/12.")
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan berkotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("Derive and solve exactly", "Terbit dan selesaikan secara tepat") + '</td><td>' + B("A beam, its supports and loads; wanted: the ODE, the four conditions, w(x), M(x), V(x).", "Beam, support dan load-nya; dikehendaki: ODE, empat condition, w(x), M(x), V(x).") + '</td><td>' + B("Slice, ΣF<sub>y</sub>, ΣM, M = EI d²w/dx², integrate four times. Trap: a deflection condition at a free end, where V and M are known instead.", "Hirisan, ΣF<sub>y</sub>, ΣM, M = EI d²w/dx², integrate empat kali. Perangkap: condition deflection pada hujung bebas, sedangkan V dan M yang diketahui di situ.") + '</td></tr>'
    + '<tr><td>' + B("Shape functions and loads", "Shape function dan load") + '</td><td>' + B("The cubic and the dofs; wanted: N<sub>i</sub>, an entry of [k], {q} for a uniform or point load.", "Cubic dan dof; dikehendaki: N<sub>i</sub>, satu entri [k], {q} bagi load seragam atau point load.") + '</td><td>' + B("Four nodal conditions, collect the d<sub>i</sub>, check (3.29)–(3.30); q<sub>i</sub> = ∫ qN<sub>i</sub> dx and the total-load check. Trap: the two couples of a uniform load given the same sign.", "Empat nodal condition, kumpulkan d<sub>i</sub>, semak (3.29)–(3.30); q<sub>i</sub> = ∫ qN<sub>i</sub> dx dan semakan jumlah load. Perangkap: dua couple bagi load seragam diberi tanda yang sama.") + '</td></tr>'
    + '<tr><td>' + B("Assemble and solve", "Assemble dan selesaikan") + '</td><td>' + B("A beam of one to three elements; wanted: D, reactions, end forces, M at a support or under a load.", "Beam satu hingga tiga element; dikehendaki: D, reaction, end force, M di support atau di bawah load.") + '</td><td>' + B("D<sub>2n−1</sub>, D<sub>2n</sub> per node; [K], {R}; strike the held dofs; struck rows for B; {b} = [k]{d} − {q}; statics inside an element. Trap: M from EI d²w/dx² at a support.", "D<sub>2n−1</sub>, D<sub>2n</sub> setiap node; [K], {R}; buang dof yang ditahan; baris yang dibuang untuk B; {b} = [k]{d} − {q}; statik di dalam element. Perangkap: M daripada EI d²w/dx² di support.") + '</td></tr></table></div>'
    + P("Units follow the text: kN and m, so EI is in kN m², w in m and θ in rad. Signs: w, loads and forces up +, rotations and couples anticlockwise +, M sagging +.", "Unit mengikut teks: kN dan m, jadi EI dalam kN m², w dalam m dan θ dalam rad. Tanda: w, load dan force ke atas +, rotation dan couple lawan arah jam +, M sagging +.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: a point load inside one element ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · A point load inside one element: consistent loads, solution and recovery", "Contoh 1 · Point load di dalam satu element: consistent load, penyelesaian dan recovery") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> N<sub>i</sub>(a), {q} = P{N(a)}, one element, reactions, w and M under the load</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §3.3–§3.7, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A simply supported beam 6 m long (EI = 26 660 kN m²) carries a point load of 20 kN downward at 2 m from the left support. It is modelled with one beam element. '
         '(a) Evaluate the shape functions at the load and the consistent load vector, and check it. (b) Assemble, impose the supports and solve for the end rotations. (c) Find the reactions. '
         '(d) Find the deflection and the bending moment under the load, from the FE field and from the end forces, and compare with the exact values.</div>')
    body = (head + q + A.fig("fig_y1", "The beam of Example 1.", "Beam bagi Contoh 1.", 440)
            + PIC("The load sits at L/3, so the left support takes two thirds of it, 13.33 kN, and the right one 6.67 kN; the moment under the load is Pab/L = 26.67 kN m. With only end rotations as unknowns, the cubic of one element cannot reproduce the kink of the deflected shape under a point load: expect exact end rotations but a poor deflection under the load, unless it is recovered by statics.",
                  "Load terletak pada L/3, jadi support kiri mengambil dua pertiga daripadanya, 13.33 kN, dan support kanan 6.67 kN; moment di bawah load ialah Pab/L = 26.67 kN m. Dengan hanya rotation hujung sebagai unknown, cubic satu element tidak dapat menghasilkan semula bengkokan bentuk terubah di bawah point load: jangkakan rotation hujung yang tepat tetapi deflection di bawah load yang kurang tepat, melainkan ia diperoleh semula melalui statik.")
            + PLAN("N<sub>i</sub>(a) → {q} = P{N(a)} with checks → [k] → strike w<sub>1</sub>, w<sub>2</sub> → θ<sub>1</sub>, θ<sub>2</sub> → struck rows for B<sub>1</sub>, B<sub>3</sub> → w<sub>h</sub>(a), EI d²w<sub>h</sub>/dx²|<sub>x=a</sub> against statics from {b}.")
            + XSTEP(1, "(a) Shape functions at the load", "(a) Shape function di tempat load", 4, A.eq("y1_data") + A.eq("e_N", "(3.19)") + A.eq("y1_N")
                    + CHK(B("N<sub>1</sub>(a) + N<sub>3</sub>(a) = 0.741 + 0.259 = 1 (a rigid lift); N<sub>2</sub>(a) + N<sub>4</sub>(a) + L N<sub>3</sub>(a) = 0.889 − 0.444 + 1.556 = 2 m = a (a rigid rotation).", "N<sub>1</sub>(a) + N<sub>3</sub>(a) = 0.741 + 0.259 = 1 (rigid lift); N<sub>2</sub>(a) + N<sub>4</sub>(a) + L N<sub>3</sub>(a) = 0.889 − 0.444 + 1.556 = 2 m = a (rigid rotation).")))
            + XSTEP(2, "(a) Consistent loads", "(a) Consistent load", 4, P("A point load picks the shape functions at its position, q<sub>i</sub> = P N<sub>i</sub>(a):", "Point load mengambil nilai shape function pada kedudukannya, q<sub>i</sub> = P N<sub>i</sub>(a):") + A.eq("y1_q"))
            + XSTEP(3, "(b) Stiffness, supports, solution", "(b) Stiffness, support, penyelesaian", 5, A.eq("y1_k") + P("Pins at both ends hold d<sub>1</sub> = w<sub>1</sub> and d<sub>3</sub> = w<sub>2</sub>: strike rows and columns 1 and 3.", "Pin pada kedua-dua hujung menahan d<sub>1</sub> = w<sub>1</sub> dan d<sub>3</sub> = w<sub>2</sub>: buang baris dan lajur 1 dan 3.") + A.eq("y1_red"))
            + XSTEP(4, "(c) Reactions", "(c) Reaction", 3, A.eq("y1_B") + CHK("B<sub>1</sub> + B<sub>3</sub> = 20 kN = |P|; B<sub>3</sub>(6) = 40 kN m = |P|a ✓"))
            + XSTEP(5, "(d) Deflection and moment under the load", "(d) Deflection dan moment di bawah load", 4, A.eq("y1_w") + A.eq("y1_exact") + A.eq("y1_M")
                    + A.fig("fig_y1_w", "Example 1: the FE field of one element against the exact deflection recovered from the end forces.", "Contoh 1: field FE satu element berbanding deflection tepat yang diperoleh semula daripada end force.", 440)
                    + ANS("θ<sub>1</sub> = −1.667 × 10<sup>−3</sup> rad, θ<sub>2</sub> = 1.334 × 10<sup>−3</sup> rad (exact); B<sub>1</sub> = 13.33 kN, B<sub>3</sub> = 6.67 kN; under the load w = −2.667 mm and M = 26.67 kN m by statics from {b}; the FE field gives −2.075 mm (22% low) and 14.81 kN m."))
            + INTERP("The nodal values are exact even with a load inside the element, because the consistent loads P N<sub>i</sub>(a) do the same work as the point load in any Hermite motion of the element. Between the nodes the element has only a cubic, which cannot bend sharply under the load; that is why w<sub>h</sub> and EI d²w<sub>h</sub>/dx² are poor there. "
                     "Two remedies: put a node under every point load (then two elements give the exact answer at the load), or keep the nodal values and recover w and M by statics from {b}, as fe_beam.recover does.",
                     "Nilai nodal adalah tepat walaupun terdapat load di dalam element, kerana consistent load P N<sub>i</sub>(a) melakukan kerja yang sama dengan point load dalam sebarang gerakan Hermite element itu. Di antara node, element hanya mempunyai cubic, yang tidak dapat membengkok dengan tajam di bawah load; sebab itulah w<sub>h</sub> dan EI d²w<sub>h</sub>/dx² kurang tepat di situ. "
                     "Dua cara untuk mengatasinya: letakkan node di bawah setiap point load (dua element kemudian memberi jawapan tepat di tempat load), atau kekalkan nilai nodal dan peroleh semula w dan M melalui statik daripada {b}, seperti yang dilakukan oleh fe_beam.recover.")
            + SCHEME([("N<sub>i</sub>(a) with both checks", "N<sub>i</sub>(a) dengan kedua-dua semakan", 4), ("{q} = P{N(a)} and the total-load check", "{q} = P{N(a)} dan semakan jumlah load", 4), ("[k], condensation and θ<sub>1</sub>, θ<sub>2</sub>", "[k], condensation dan θ<sub>1</sub>, θ<sub>2</sub>", 5),
                      ("B<sub>1</sub>, B<sub>3</sub> from the struck rows with the check", "B<sub>1</sub>, B<sub>3</sub> daripada baris yang dibuang dengan semakan", 3), ("w and M under the load, field against statics", "w dan M di bawah load, field berbanding statik", 4)], 20))
    X.append(("y1", "A point load inside one element", "Point load di dalam satu element", body))

    # ---- Example 2: fixed, roller, overhang ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · A propped beam with an overhang", "Contoh 2 · Propped beam dengan overhang") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> two elements, assembly, three supported dofs, reactions, end forces, moment diagram</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §3.6–§3.8, in the style of Exercise 3.2, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The steel beam of the figure (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = 2 × 10<sup>−4</sup> m⁴) is fixed at its left end, rests on a roller at 5 m and overhangs 2 m. The span carries 12 kN m<sup>−1</sup> and the free end 10 kN, both downward. '
         'Using two beam elements (nodes at 0, 5 and 7 m), (a) form the element matrices and loads, (b) assemble [K]{D} = {R}, (c) impose the supports and solve, (d) find the reactions and the end forces, and sketch the bending moment diagram with its largest sagging value.</div>')
    body = (head + q + A.fig("fig_y2", "The beam of Example 2.", "Beam bagi Contoh 2.", 480)
            + PIC("The overhang load lifts the span: it hogs the beam over the roller, M = −10(2) = −20 kN m, whatever the rest does. The span is fixed at one end and continuous over the roller, so it hogs at both ends and sags in between. Total load 60 + 10 = 70 kN; the roller takes more than half because the overhang load sits beyond it.",
                  "Load overhang mengangkat rentang: ia menyebabkan hogging pada beam di atas roller, M = −10(2) = −20 kN m, apa pun yang berlaku pada bahagian lain. Rentang itu fixed pada satu hujung dan selanjar di atas roller, jadi ia hogging pada kedua-dua hujung dan sagging di antaranya. Jumlah load 60 + 10 = 70 kN; roller mengambil lebih daripada separuh kerana load overhang terletak di luarnya.")
            + PLAN("[k]<sup>1</sup>, [k]<sup>2</sup>, {q}<sup>1</sup> → [K] 6 × 6, {R} with P in R<sub>5</sub> → strike D<sub>1</sub>, D<sub>2</sub>, D<sub>3</sub> → solve 3 × 3 → B from rows 1–3 → {b} → M(x) by statics.")
            + XSTEP(1, "(a) Element matrices and loads", "(a) Element matrix dan load", 4, A.eq("y2_data") + A.eq("y2_k") + A.eq("y2_q"))
            + XSTEP(2, "(b) Assembly", "(b) Assembly", 5, P("Element 1 joins D<sub>1</sub> … D<sub>4</sub>, element 2 D<sub>3</sub> … D<sub>6</sub>; the node-2 block adds both, for example K<sub>34</sub> = −9600 + 60 000 = 50 400.", "Element 1 menyambung D<sub>1</sub> … D<sub>4</sub>, element 2 D<sub>3</sub> … D<sub>6</sub>; blok node 2 menambah kedua-duanya, contohnya K<sub>34</sub> = −9600 + 60 000 = 50 400.") + A.eq("y2_K"))
            + XSTEP(3, "(c) Supports and solution", "(c) Support dan penyelesaian", 4, P("The wall holds D<sub>1</sub> = w<sub>1</sub> and D<sub>2</sub> = θ<sub>1</sub>; the roller holds D<sub>3</sub> = w<sub>2</sub>. Strike rows and columns 1–3:", "Dinding menahan D<sub>1</sub> = w<sub>1</sub> dan D<sub>2</sub> = θ<sub>1</sub>; roller menahan D<sub>3</sub> = w<sub>2</sub>. Buang baris dan lajur 1–3:") + A.eq("y2_red") + A.eq("y2_D")
                    + CHK(B("Row 6: 40 000(1.5625 × 10<sup>−4</sup>) − 60 000(−3.5417 × 10<sup>−4</sup>) + 80 000(−3.4375 × 10<sup>−4</sup>) = 6.25 + 21.25 − 27.50 = 0 = R<sub>6</sub> ✓", "Baris 6: 40 000(1.5625 × 10<sup>−4</sup>) − 60 000(−3.5417 × 10<sup>−4</sup>) + 80 000(−3.4375 × 10<sup>−4</sup>) = 6.25 + 21.25 − 27.50 = 0 = R<sub>6</sub> ✓")))
            + XSTEP(4, "(d) Reactions", "(d) Reaction", 4, A.eq("y2_B") + A.eq("y2_check"))
            + XSTEP(5, "(d) End forces and the moment diagram", "(d) End force dan rajah moment", 3, A.eq("y2_b") + A.eq("y2_M")
                    + A.fig("fig_y2_M", "Example 2: bending moment by statics from {b}, against EI d²w/dx² of the FE field.", "Contoh 2: bending moment melalui statik daripada {b}, berbanding EI d²w/dx² daripada field FE.", 460)
                    + ANS("θ<sub>2</sub> = 1.5625 × 10<sup>−4</sup> rad, w<sub>3</sub> = −0.354 mm, θ<sub>3</sub> = −3.4375 × 10<sup>−4</sup> rad; B<sub>1</sub> = 31.5 kN, B<sub>2</sub> = 27.5 kN m (anticlockwise), B<sub>3</sub> = 38.5 kN; M = −27.5 kN m at the wall, −20 kN m over the roller, 13.84 kN m sagging at 2.625 m."))
            + INTERP("θ<sub>2</sub> is positive: the span load turns the roller section anticlockwise (+7.81 × 10<sup>−4</sup> rad on its own); the overhang load turns it back clockwise (−6.25 × 10<sup>−4</sup> rad on its own), but less. One element per span gives exact nodal values and exact end forces, but its own field is poor inside the loaded span: EI d²w/dx² is the straight line from −2.5 to 5.0 kN m, nowhere near the parabola, and w<sub>h</sub> at mid-span is −0.098 mm against the exact −0.586 mm. "
                     "In the unloaded overhang the field is exact, because there the exact w is itself a cubic. Report the moment diagram from {b}; check it by statics: the overhang alone gives −20 kN m at the roller.",
                     "θ<sub>2</sub> positif: load rentang memutarkan keratan di roller lawan arah jam (+7.81 × 10<sup>−4</sup> rad jika bertindak bersendirian); load overhang memutarkannya kembali ikut arah jam (−6.25 × 10<sup>−4</sup> rad jika bertindak bersendirian), tetapi kurang. Satu element setiap rentang memberi nilai nodal dan end force yang tepat, tetapi field-nya sendiri kurang tepat di dalam rentang yang dibebani: EI d²w/dx² ialah garis lurus dari −2.5 hingga 5.0 kN m, jauh daripada parabola, dan w<sub>h</sub> di tengah rentang ialah −0.098 mm berbanding −0.586 mm yang tepat. "
                     "Dalam overhang tanpa load, field adalah tepat, kerana di situ w tepat itu sendiri ialah cubic. Laporkan rajah moment daripada {b}; semak dengan statik: overhang sahaja memberi −20 kN m di roller.")
            + SCHEME([("[k]<sup>1</sup>, [k]<sup>2</sup> and {q}<sup>1</sup>", "[k]<sup>1</sup>, [k]<sup>2</sup> dan {q}<sup>1</sup>", 4), ("[K] with the node-2 block, {R} with P at R<sub>5</sub>", "[K] dengan blok node 2, {R} dengan P pada R<sub>5</sub>", 5), ("Condensation and D<sub>4</sub>, D<sub>5</sub>, D<sub>6</sub> with a check", "Condensation dan D<sub>4</sub>, D<sub>5</sub>, D<sub>6</sub> dengan semakan", 4),
                      ("B<sub>1</sub>, B<sub>2</sub>, B<sub>3</sub> with the equilibrium checks", "B<sub>1</sub>, B<sub>2</sub>, B<sub>3</sub> dengan semakan equilibrium", 4), ("{b} and the moment diagram with M<sub>max</sub>", "{b} dan rajah moment dengan M<sub>max</sub>", 3)], 20))
    X.append(("y2", "A propped beam with an overhang", "Propped beam dengan overhang", body))

    # ---- Example 3: Worked Example 3.1 ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · The text’s Worked Example 3.1: a cantilever with two elements, checked", "Contoh 3 · Worked Example 3.1 dalam teks: cantilever dengan dua element, disemak") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> element matrices, assembly, supports, D, reactions, end forces, comparison with the exact solution</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §3.8</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The cantilever of the figure (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = 1.333 × 10<sup>−4</sup> m⁴, L = 4 m) carries 2 kN m<sup>−1</sup> along its length and 5 kN at its free end, both downward. It is modelled with two equal beam elements. '
         '(a) Form [k] and {r} of each element. (b) Assemble, impose the support and solve. (c) Find the reactions and the end forces of both elements, and state the bending moment and shear at x = 0, 2 and 4 m. (d) Compare with the exact solution (3.52) and comment on M = EI d²w/dx².</div>')
    body = (head + q + A.fig("fig_we", "The cantilever of Example 3 (text Fig. 3.7).", "Cantilever bagi Contoh 3 (teks Rajah 3.7).", 480)
            + PIC("The wall carries the whole load, 5 + 2(4) = 13 kN, and its moment, 5(4) + 8(2) = 36 kN m; the beam hogs throughout, from −36 kN m at the wall to 0 at the tip. The exact tip deflection is −6.402 mm. Expect the two elements to reproduce the nodal values exactly; the question is what they give between the nodes and for M.",
                  "Dinding membawa keseluruhan load, 5 + 2(4) = 13 kN, dan moment-nya, 5(4) + 8(2) = 36 kN m; beam mengalami hogging di sepanjangnya, dari −36 kN m di dinding hingga 0 di hujung. Tip deflection tepat ialah −6.402 mm. Jangkakan dua element menghasilkan semula nilai nodal dengan tepat; persoalannya ialah apa yang diberinya di antara node dan bagi M.")
            + PLAN("[k], {q} with the b’s → [K], {R} with P in R<sub>5</sub> → strike D<sub>1</sub>, D<sub>2</sub> → D → B<sub>1</sub>, B<sub>2</sub> from rows 1, 2 → {b} = [k]{d} − {q} → M, V → compare.")
            + XSTEP(1, "(a) Element matrices and loads", "(a) Element matrix dan load", 4, A.eq("e_we_data") + A.eq("e_we_k", "(3.53)") + A.eq("e_we_r", "(3.54)–(3.55)"))
            + XSTEP(2, "(b) Assembly", "(b) Assembly", 4, A.eq("e_we_K", "(3.56)–(3.58)"))
            + XSTEP(3, "(b) Support and solution", "(b) Support dan penyelesaian", 4, A.eq("e_we_red", "(3.59)") + A.eq("e_we_D", "(3.60)")
                    + CHK(B("Row 6 of (3.59): 10<sup>4</sup>[4.00(−2.101) + 2.67(−1.825) − 4.00(−6.402) + 5.33(−2.301)] × 10<sup>−3</sup> = 0.67 ✓", "Baris 6 bagi (3.59): 10<sup>4</sup>[4.00(−2.101) + 2.67(−1.825) − 4.00(−6.402) + 5.33(−2.301)] × 10<sup>−3</sup> = 0.67 ✓")))
            + XSTEP(4, "(c) Reactions and end forces", "(c) Reaction dan end force", 4, A.eq("e_we_B", "(3.61)–(3.62)") + A.eq("e_we_b", "(3.65)–(3.66)") + A.eq("e_we_bMV")
                    + ANS("D<sub>3</sub> … D<sub>6</sub> = −2.101 × 10<sup>−3</sup> m, −1.825 × 10<sup>−3</sup> rad, −6.402 × 10<sup>−3</sup> m, −2.301 × 10<sup>−3</sup> rad; B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m; M = −36, −14, 0 kN m and V = 13, 9, 5 kN at x = 0, 2, 4 m."))
            + XSTEP(5, "(d) Comparison with the exact solution", "(d) Perbandingan dengan penyelesaian tepat", 4, A.eq("e_we_wex") + A.eq("e_we_MV") + A.eq("e_we_feMV")
                    + A.fig("fig_we_MV", "Example 3: M and V from the FE field and from {b} against the exact diagrams.", "Contoh 3: M dan V daripada field FE dan daripada {b} berbanding rajah tepat.", 640)
                    + P("D, the reactions and the end forces equal the exact values. EI d²w/dx² of the field is −35.33 kN m at the wall, 0.67 kN m = |q|L<sub>e</sub>²/12 off; EI d³w/dx³ is 11 and 7 kN, constant in each element.", "D, reaction dan end force sama dengan nilai tepat. EI d²w/dx² daripada field ialah −35.33 kN m di dinding, tersasar 0.67 kN m = |q|L<sub>e</sub>²/12; EI d³w/dx³ ialah 11 dan 7 kN, malar dalam setiap element."))
            + INTERP("The two elements are not a poor model, although the text, which shows the FE values only at the nodes (Fig. 3.8), calls them so: the nodal values are exact and the cubic field is within 3.13 μm of the exact deflection. What is poor is the derivative: EI d²w/dx² is a straight line in each element where the exact moment is a parabola, and EI d³w/dx³ a constant where the shear varies. "
                     "The end forces {b} carry the element’s equilibrium with its consistent loads and are exact on any mesh. Report the wall moment as 36 kN m (hogging), from b<sup>1</sup><sub>2</sub>, not as 35.33 kN m.",
                     "Dua element bukanlah model yang kurang baik, walaupun teks, yang hanya menunjukkan nilai FE pada node (Rajah 3.8), menyatakan sedemikian: nilai nodal adalah tepat dan field cubic berada dalam lingkungan 3.13 μm daripada deflection tepat. Yang kurang tepat ialah derivative-nya: EI d²w/dx² ialah garis lurus dalam setiap element sedangkan moment tepat ialah parabola, dan EI d³w/dx³ malar sedangkan shear berubah. "
                     "End force {b} membawa equilibrium element dengan consistent load-nya dan tepat pada sebarang mesh. Laporkan moment dinding sebagai 36 kN m (hogging), daripada b<sup>1</sup><sub>2</sub>, bukan 35.33 kN m.")
            + SCHEME([("[k] and {r} of both elements, with P and the b’s", "[k] dan {r} kedua-dua element, dengan P dan b", 4), ("[K] and {R}", "[K] dan {R}", 4), ("Condensation and D with a check", "Condensation dan D dengan semakan", 4),
                      ("B<sub>1</sub>, B<sub>2</sub>, {b} of both elements, M and V at the nodes", "B<sub>1</sub>, B<sub>2</sub>, {b} kedua-dua element, M dan V pada node", 4), ("Comparison with (3.52) and the comment on EI d²w/dx²", "Perbandingan dengan (3.52) dan ulasan tentang EI d²w/dx²", 4)], 20))
    X.append(("y3", "Worked Example 3.1, checked", "Worked Example 3.1, disemak", body))
    return X


PYRUN = [
    ("Worked Example 3.1", "Worked Example 3.1",
     '''# Worked Example 3.1: cantilever, uniform load and a tip load, ne equal elements.
# Change ne (try 1, 2, 4) or the loads, then Run. Units kN, m; up and anticlockwise +.
import numpy as np
from fe_beam import beam_fem, cantilever_exact, print_matrix

E, I, L, q, P = 200e6, 1.333e-4, 4.0, -2.0, -5.0
ne = 2
res = beam_fem(np.linspace(0, L, ne + 1), E * I, {1: "fixed"}, udl=q, point_loads=[(L, P)])
print_matrix(res["K"], 1e4, "[K]", "{:8.2f}")
print("{R} without the reactions =", res["R"].round(3))
print("D =", res["D"])
print("exact w at the nodes, (3.52) =", cantilever_exact(res["x"], L, E * I, q, P)["w"])
print("reactions {dof: B} =", {k: round(v, 3) for k, v in res["reactions"].items()})
for e, b in enumerate(res["b"]):
    print(f"element {e + 1}: end forces b = {b.round(3)}")
'''),
    ("M from EI d²w/dx² or from {b}", "M daripada EI d²w/dx² atau {b}",
     """# The moment and shear at the wall of Worked Example 3.1 (exact -36 kNm and 13 kN):
# EI d^2w/dx^2 and EI d^3w/dx^3 of the FE field against the end forces b of element 1.
import numpy as np
from fe_beam import beam_fem, fe_field, recover

E, I, L, q, P = 200e6, 1.333e-4, 4.0, -2.0, -5.0
for ne in (1, 2, 3, 4, 8, 16):
    r = beam_fem(np.linspace(0, L, ne + 1), E * I, {1: "fixed"}, udl=q, point_loads=[(L, P)])
    f = fe_field(r, [0.0])
    print(f"{ne:2d} elements: EI d^2w/dx^2 = {f['M'][0]:8.3f}  -b2 = {-r['b'][0][1]:8.3f} kNm   "
          f"EI d^3w/dx^3 = {f['V'][0]:7.3f}  b1 = {r['b'][0][0]:7.3f} kN")
r2 = beam_fem([0, 2, 4], E * I, {1: "fixed"}, udl=q, point_loads=[(L, P)])
x = np.linspace(0, L, 9)
print("x                  =", x)
print("M from {b}         =", recover(r2, x)["M"].round(3))
print("EI d^2w/dx^2 field =", fe_field(r2, x)["M"].round(3))
"""),
    ("Course example", "Contoh kursus", course_example("fe_beam.py")),
]
