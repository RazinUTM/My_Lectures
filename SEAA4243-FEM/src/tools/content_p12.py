"""Content of the 1D Bar Element, Part 2 (Week 2): the Galerkin bar element. Shape functions, integration by parts,
the element matrix and load vector, assembly, the support condition, Worked Example 2.1. Text: Mohd Yassin et al.,
Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab), MSNM 2018, §2.3-§2.11.
Every number is printed by code/fe_bar.py."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, MORE, QC, MINI, SB, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME
from content_p1 import MCQ
from content_p11 import TEXT1D, EXAMPLES_INTRO as _INTRO11

PART = {
    "n": 12, "slug": "1d-02-bar-2", "deck": "deck_b2", "eqs": ["eqs_bar"], "figs": ["figs_bar"],
    "topic": ("1D Bar Element", "1D Bar Element"), "part": "Part 2 of 2",
    "title": "1D Bar Element — Part 2",
    "sub": ("The Galerkin bar element: linear and quadratic shape functions, integration by parts and the natural boundary terms, "
            "the element matrix [k] and load vector {r}, assembly, the support condition, and the text’s worked example solved and checked.",
            "Galerkin bar element: shape function linear dan kuadratik, integration by parts dan natural boundary term, "
            "element matrix [k] dan load vector {r}, assembly, support condition, dan Worked Example 2.1 dalam teks diselesaikan dan disemak."),
    "pdf": "pdf/bar-2-slides.pdf",
    "lab": {"id": "bar", "file": "../labs/bar.html", "name": "Bar Explorer", "inclass": "we21"},
    "after_extra": [("Assignment 1 (released this week; submit in eLearning)", "Assignment 1 (dikeluarkan minggu ini; hantar melalui eLearning)")],
    # optional, layered Explorers around the core one (src/EXPLORER_PLAN.md): untracked, placed in the notes with MORE()
    "more_labs": [
        {"id": "bar-nodes", "level": 1, "name": "Node Balance Explorer", "min": 10, "secs": "§2, §5",
         "blurb": ("Drag the nodal displacements until every node is in equilibrium: that is the finite element solution, before any matrix.",
                   "Seret nodal displacement sehingga setiap node berada dalam equilibrium: itulah finite element solution, sebelum sebarang matrix.")},
        {"id": "bar-weak", "level": 2, "name": "Weak Form Explorer", "min": 15, "secs": "§3–§4",
         "blurb": ("Integration by parts with numbers: the boundary term, and every cell of [k] and {q} as an area under a curve.",
                   "Integration by parts dengan nombor: boundary term, dan setiap sel [k] serta {q} sebagai luas di bawah lengkung.")},
        {"id": "bar-exact", "level": 3, "name": "Why-Exact Explorer", "min": 20, "secs": "§6",
         "blurb": ("Why are the nodes exact? Where is the element force best? What if EA varies inside an element?",
                   "Kenapa nilai pada node tepat? Di mana element force paling baik? Bagaimana jika EA berubah di dalam element?")},
    ],
    "minutes": {"n1": 7, "n2": 8, "n3": 10, "n4": 9, "n5": 7, "n6": 11},
    "target_min": 35,
    "code": "bar",
    "textref": "§2.3–§2.11",
    "text": TEXT1D,
    "covers": ("Part 1 ended with the weighted residual method and three things it lacked. The Galerkin method supplies them: the guess is written with shape functions so that the unknowns are nodal displacements, "
               "integration by parts brings in the force conditions by itself, and the support condition is imposed at the end. The result is the bar element, [k] = (EA/L)[1 −1; −1 1], assembled and solved for the text’s Worked Example 2.1. Assignment 1 is released this week.",
               "Part 1 berakhir dengan weighted residual method dan tiga perkara yang kurang padanya. Galerkin method membekalkannya: guess ditulis dengan shape function supaya unknown-nya ialah nodal displacement, "
               "integration by parts membawa masuk force condition dengan sendiri, dan support condition dikenakan di akhir. Hasilnya ialah bar element, [k] = (EA/L)[1 −1; −1 1], di-assemble dan diselesaikan untuk Worked Example 2.1 dalam teks. Assignment 1 dikeluarkan minggu ini."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 shape functions at a point · A2 the boundary terms", "A1 shape function pada satu titik · A2 boundary term"),
                ("A3 [k] and {q} of one element · A4 Worked Example 2.1 by hand", "A3 [k] dan {q} bagi satu element · A4 Worked Example 2.1 secara tangan"),
                ("A5 a stepped bar (exit ticket)", "A5 stepped bar (exit ticket)")],
    "recall_title": ("Recall from Part 1", "Ingat semula Part 1"),
}

OUTCOMES = [
    ("Derive the linear and quadratic shape functions of the bar element from a polynomial and its nodal values, and check the Kronecker delta and partition of unity.",
     "Menerbitkan shape function linear dan kuadratik bagi bar element daripada polynomial dan nilai nodal-nya, dan menyemak Kronecker delta serta partition of unity."),
    ("Apply the Galerkin method and integration by parts to the bar ODE to obtain k<sub>ij</sub>u<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>, and identify the boundary terms as the natural conditions.",
     "Mengaplikasikan Galerkin method dan integration by parts pada bar ODE untuk mendapat k<sub>ij</sub>u<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>, dan mengenal pasti boundary term sebagai natural condition."),
    ("Evaluate the element matrix [k] and the equivalent nodal loads {q} of linear and quadratic bar elements.",
     "Menilai element matrix [k] dan equivalent nodal load {q} bagi linear dan quadratic bar element."),
    ("Assemble elements, impose the support condition by row–column condensation, solve, and recover the reaction, the element end forces and the stresses.",
     "Meng-assemble element, mengenakan support condition melalui row–column condensation, menyelesaikan, dan mendapatkan reaction, element end force dan stress."),
]

CANDO = [
    ("Derive N<sub>1</sub>, N<sub>2</sub> of the linear element and evaluate them at a point.", "Menerbitkan N<sub>1</sub>, N<sub>2</sub> bagi linear element dan menilainya pada satu titik."),
    ("Write (2.27) from (2.26) by integration by parts and say what each boundary term is.", "Menulis (2.27) daripada (2.26) melalui integration by parts dan menyatakan maksud setiap boundary term."),
    ("Evaluate one entry of [k] by integration and the loads {q} for a uniform or triangular load.", "Menilai satu entri [k] melalui integration dan load {q} bagi load seragam atau segi tiga."),
    ("Solve a two-element bar by hand: assemble, condense, solve, reaction, end forces, stresses.", "Menyelesaikan bar dua element secara tangan: assemble, condense, selesaikan, reaction, end force, stress."),
]


def notes(A):
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("Part 1 turned the bar ODE into algebraic equations with a guessed polynomial and the weighted residual method. The Galerkin weighted residual method, the form used in finite elements, keeps the idea and changes three things.",
          "Part 1 menukar bar ODE kepada algebraic equation dengan guessed polynomial dan weighted residual method. Galerkin weighted residual method, bentuk yang digunakan dalam finite element, mengekalkan idea itu dan mengubah tiga perkara.")
        + STEP("1 · Shape functions and degrees of freedom", "1 · Shape function dan degree of freedom",
               A.eq("g_compare") + P("The unknowns u<sub>1</sub>, u<sub>2</sub> are the displacements at the nodes, the <b>degrees of freedom</b> (dofs): numbers an engineer can read and check.",
                                     "Unknown u<sub>1</sub>, u<sub>2</sub> ialah displacement pada node, iaitu <b>degree of freedom</b> (dof): nombor yang boleh dibaca dan disemak oleh jurutera."))
        + STEP("2 · Integration by parts", "2 · Integration by parts",
               LI([("It lowers the derivative from d²u/dx² to du/dx, which relaxes the continuity the guess needs: a linear guess has zero second derivative but a useful first derivative.",
                    "Ia merendahkan derivative daripada d²u/dx² kepada du/dx, yang melonggarkan continuity yang diperlukan oleh guess: guess linear mempunyai second derivative sifar tetapi first derivative yang berguna."),
                   ("It produces boundary terms that are exactly the force conditions: they appear by themselves, so they are called <b>natural</b>.",
                    "Ia menghasilkan boundary term yang tepat sama dengan force condition: ia muncul dengan sendiri, jadi dipanggil <b>natural</b>.")]))
        + STEP("3 · The displacement conditions at the end", "3 · Displacement condition di akhir",
               P("Because the unknowns are nodal displacements, a known displacement is simply a known dof: it is imposed after the equations are assembled and before they are solved. It is <b>essential</b> for a unique solution.",
                 "Oleh kerana unknown ialah nodal displacement, displacement yang diketahui hanyalah dof yang diketahui: ia dikenakan selepas persamaan di-assemble dan sebelum diselesaikan. Ia <b>essential</b> untuk penyelesaian unik."))
        + DEF("Strong form and weak form", "Strong form dan weak form",
              "The ODE EA d²u/dx² = −q, which needs d²u/dx², is the strong form. After integration by parts the statement needs only du/dx: it has been “weakened”, hence the weak form.",
              "ODE EA d²u/dx² = −q, yang memerlukan d²u/dx², ialah strong form. Selepas integration by parts pernyataan itu hanya memerlukan du/dx: ia telah “dilemahkan”, maka dipanggil weak form.")
        + A.eq("d_strong_weak")
        + NOTE("Bubnov–Galerkin and Petrov–Galerkin", "Bubnov–Galerkin dan Petrov–Galerkin",
               "When the weights are the shape functions themselves, the method is Bubnov–Galerkin, the one used in this course (and giving a symmetric [k]). With any other weights it is Petrov–Galerkin.",
               "Apabila weight ialah shape function itu sendiri, kaedah itu ialah Bubnov–Galerkin, yang digunakan dalam kursus ini (dan memberi [k] yang simetri). Dengan weight lain ia ialah Petrov–Galerkin.")
        + KP([("Guess = Σ N<sub>i</sub>u<sub>i</sub>: unknowns are nodal displacements (dofs).", "Guess = Σ N<sub>i</sub>u<sub>i</sub>: unknown ialah nodal displacement (dof)."),
              ("Integration by parts: weak form (du/dx only) and natural force terms.", "Integration by parts: weak form (du/dx sahaja) dan natural force term."),
              ("Essential (displacement) conditions are imposed after assembly.", "Essential (displacement) condition dikenakan selepas assembly.")])
        + QC("q1", "Why can a linear guess u = N<sub>1</sub>u<sub>1</sub> + N<sub>2</sub>u<sub>2</sub> be used only after integration by parts?", "Mengapa guess linear u = N<sub>1</sub>u<sub>1</sub> + N<sub>2</sub>u<sub>2</sub> hanya boleh digunakan selepas integration by parts?",
             [("a", "Its second derivative is zero, but its first derivative is not", "Second derivative-nya sifar, tetapi first derivative-nya tidak"), ("b", "It does not satisfy the boundary conditions", "Ia tidak memenuhi boundary condition"), ("c", "It has too many unknowns", "Ia mempunyai terlalu banyak unknown")],
             "a", "In the strong form a linear u gives d²u/dx² = 0 and the residual carries no information about u<sub>1</sub>, u<sub>2</sub>. After integration by parts only du/dx appears, which a linear guess has.",
             "Dalam strong form, u linear memberi d²u/dx² = 0 dan residual tidak membawa maklumat tentang u<sub>1</sub>, u<sub>2</sub>. Selepas integration by parts hanya du/dx muncul, dan guess linear memilikinya.")
        + QC("q1b", "Why are the force conditions called natural?", "Mengapa force condition dipanggil natural?",
             [("a", "They are imposed on the assembled equations before solving", "Ia dikenakan pada persamaan yang telah di-assemble sebelum penyelesaian"), ("b", "They appear by themselves in the boundary terms of the integration by parts", "Ia muncul dengan sendiri dalam boundary term integration by parts"), ("c", "They hold only for linear elements", "Ia hanya benar bagi linear element")],
             "b", "Integration by parts leaves the term [N<sub>i</sub> EA du/dx] at the two ends, and EA du/dx is the force there: a known force enters the equations without any extra step. It is the displacement conditions that are imposed after assembly.",
             "Integration by parts meninggalkan term [N<sub>i</sub> EA du/dx] pada dua hujung, dan EA du/dx ialah force di situ: force yang diketahui masuk ke dalam persamaan tanpa sebarang langkah tambahan. Displacement condition pula yang dikenakan selepas assembly.")
    )
    S.append(("n1", "What Galerkin changes in the weighted residual method", "Apa yang Galerkin ubah dalam weighted residual method", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("A bar element has two nodes (linear) or three (quadratic, with a mid-node). Start from a polynomial with as many constants as nodes:",
          "Bar element mempunyai dua node (linear) atau tiga (kuadratik, dengan mid-node). Mulakan dengan polynomial yang mempunyai pemalar sebanyak bilangan node:")
        + A.eq("g_poly", "(2.10)")
        + H3("The linear element", "Linear element")
        + SB(P("Evaluate the polynomial at the two nodes and equate each value to its dof:", "Nilai polynomial pada dua node dan samakan setiap nilai dengan dof-nya:"))
        + A.eq("g_lin_nodes", "(2.13)") + A.eq("g_lin_coef", "(2.14)")
        + SB(P("Substitute back and collect the terms in u<sub>1</sub> and u<sub>2</sub>:", "Gantikan semula dan kumpulkan term dalam u<sub>1</sub> dan u<sub>2</sub>:"))
        + A.eq("g_lin_u", "(2.15)") + A.eq("g_lin_N", "(2.16)")
        + A.fig("fig_shape_lin", "Linear shape functions, x measured from node 1 (text Fig. 2.3).", "Shape function linear, x diukur dari node 1 (teks Rajah 2.3).", 480)
        + H3("The quadratic element", "Quadratic element")
        + SB(P("Three nodes at x = 0, L/2 and L give three equations for a<sub>1</sub>, a<sub>2</sub>, a<sub>3</sub>:", "Tiga node pada x = 0, L/2 dan L memberi tiga persamaan untuk a<sub>1</sub>, a<sub>2</sub>, a<sub>3</sub>:"))
        + A.eq("g_quad_nodes", "(2.17)") + A.eq("g_quad_coef", "(2.18)") + A.eq("g_quad_N", "(2.20)")
        + A.fig("fig_shape_quad", "Quadratic shape functions (text Fig. 2.4).", "Shape function kuadratik (teks Rajah 2.4).", 600)
        + H3("Two properties to check every time", "Dua sifat yang perlu disemak setiap kali")
        + A.eq("g_kron")
        + SB(P("Each N<sub>i</sub> is 1 at its own node and 0 at the others (the Kronecker delta), so u at node i is exactly u<sub>i</sub>; and the N<sub>i</sub> add up to 1 everywhere (partition of unity), so a rigid-body shift u<sub>i</sub> = c gives u(x) = c with no strain. "
               "The compact form u = N<sub>i</sub>u<sub>i</sub>, with a sum over the repeated index, covers both elements.",
               "Setiap N<sub>i</sub> bernilai 1 pada node sendiri dan 0 pada node lain (Kronecker delta), jadi u pada node i tepat sama dengan u<sub>i</sub>; dan N<sub>i</sub> berjumlah 1 di mana-mana (partition of unity), jadi anjakan rigid body u<sub>i</sub> = c memberi u(x) = c tanpa strain. "
               "Bentuk ringkas u = N<sub>i</sub>u<sub>i</sub>, dengan hasil tambah bagi indeks berulang, meliputi kedua-dua element."))
        + A.eq("g_ui", "(2.12)")
        + MINI("b2-shape")
        + MORE("bar-nodes")
        + KP([("Linear: N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L.", "Linear: N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L."),
              ("Quadratic: N<sub>2</sub> = 4x(L − x)/L², peaking at the mid-node; the end functions dip below zero.", "Kuadratik: N<sub>2</sub> = 4x(L − x)/L², maksimum pada mid-node; fungsi hujung turun di bawah sifar."),
              ("Checks: N<sub>i</sub>(x<sub>j</sub>) = δ<sub>ij</sub> and ΣN<sub>i</sub> = 1.", "Semakan: N<sub>i</sub>(x<sub>j</sub>) = δ<sub>ij</sub> dan ΣN<sub>i</sub> = 1.")])
        + QC("q2", "In a quadratic element of length L, what is N<sub>2</sub> (the mid-node function) at x = L/4?", "Dalam quadratic element sepanjang L, berapakah N<sub>2</sub> (fungsi mid-node) pada x = L/4?",
             [("a", "0.50", "0.50"), ("b", "0.75", "0.75"), ("c", "1.00", "1.00")],
             "b", "N<sub>2</sub> = 4(L/4)(3L/4)/L² = 3/4. Check: N<sub>1</sub> = (L/2)(3L/4)/L² = 0.375, N<sub>3</sub> = −(L/4)(L/2)/L² = −0.125, and 0.375 + 0.75 − 0.125 = 1.",
             "N<sub>2</sub> = 4(L/4)(3L/4)/L² = 3/4. Semak: N<sub>1</sub> = (L/2)(3L/4)/L² = 0.375, N<sub>3</sub> = −(L/4)(L/2)/L² = −0.125, dan 0.375 + 0.75 − 0.125 = 1.")
        + QC("q2b", "A linear element has u<sub>1</sub> = 2 mm and u<sub>2</sub> = 6 mm. What is u at x = L/4?", "Satu linear element mempunyai u<sub>1</sub> = 2 mm dan u<sub>2</sub> = 6 mm. Berapakah u pada x = L/4?",
             [("a", "3 mm", "3 mm"), ("b", "4 mm", "4 mm"), ("c", "5 mm", "5 mm")],
             "a", "N<sub>1</sub> = 3/4 and N<sub>2</sub> = 1/4 at x = L/4, so u = 0.75 × 2 + 0.25 × 6 = 3 mm: a quarter of the way from u<sub>1</sub> to u<sub>2</sub>. The nearer node carries the larger weight.",
             "N<sub>1</sub> = 3/4 dan N<sub>2</sub> = 1/4 pada x = L/4, jadi u = 0.75 × 2 + 0.25 × 6 = 3 mm: satu perempat perjalanan dari u<sub>1</sub> ke u<sub>2</sub>. Node yang lebih dekat membawa weight yang lebih besar.")
    )
    S.append(("n2", "Degrees of freedom and shape functions", "Degree of freedom dan shape function", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("Put the guess u = N<sub>j</sub>u<sub>j</sub> into the ODE. It is not the solution, so a residual remains; Galerkin weights it with each shape function in turn, one equation per dof:",
          "Masukkan guess u = N<sub>j</sub>u<sub>j</sub> ke dalam ODE. Ia bukan penyelesaian, jadi residual kekal; Galerkin mendarabnya dengan setiap shape function secara bergilir sebagai weight, satu persamaan setiap dof:")
        + A.eq("g_resid", "(2.25)") + A.eq("g_weight", "(2.26)")
        + H3("Integration by parts", "Integration by parts")
        + SB(P("The first integral is a product of N<sub>i</sub> and a derivative, so integration by parts moves one derivative onto the weight:", "Integral pertama ialah hasil darab N<sub>i</sub> dan satu derivative, jadi integration by parts memindahkan satu derivative kepada weight:"))
        + A.eq("g_ibp_rule")
        + SB(P("The dofs u<sub>j</sub> are constants and leave the integral. Rearranged, (2.26) becomes", "Dof u<sub>j</sub> ialah pemalar dan keluar dari integral. Disusun semula, (2.26) menjadi"))
        + A.eq("g_ibp", "(2.27)")
        + H3("The boundary terms are the end forces", "Boundary term ialah end force")
        + SB(P("EA du/dx is the axial force F (tension positive). The boundary term picks F at the two ends, each multiplied by the value of N<sub>i</sub> there, and the Kronecker delta decides which equation receives which force:",
               "EA du/dx ialah axial force F (tegangan positif). Boundary term mengambil F pada dua hujung, setiap satu didarab dengan nilai N<sub>i</sub> di situ, dan Kronecker delta menentukan persamaan mana menerima force mana:"))
        + A.eq("g_bterm", "(2.29)–(2.31)")
        + SB(P("So b<sub>i</sub> is simply the force applied to the element at node i, positive along +x: at a free end loaded by P, b = P; at a support, b is the reaction (unknown until the end); at a node joining two elements, the internal forces of the two elements cancel. "
               "For the quadratic element the mid-node function is zero at both ends, so b<sub>2</sub> = 0, the text’s (2.32). The discretised equation is the <b>weak form</b>:",
               "Jadi b<sub>i</sub> hanyalah force yang dikenakan pada element di node i, positif dalam arah +x: pada hujung bebas yang dibebani P, b = P; pada support, b ialah reaction (tidak diketahui sehingga akhir); pada node yang menyambung dua element, internal force kedua-dua element saling membatalkan. "
               "Bagi quadratic element, fungsi mid-node sifar pada kedua-dua hujung, jadi b<sub>2</sub> = 0, iaitu (2.32) dalam teks. Persamaan yang telah di-discretise ialah <b>weak form</b>:"))
        + A.eq("g_weak", "(2.33)")
        + NOTE("Sign convention in this course", "Sign convention dalam kursus ini",
               "The text writes the boundary terms with reactions F<sub>0</sub>, F<sub>L</sub> whose signs are defined against the internal force (2.9). These notes use one rule instead: b<sub>i</sub> is the external force on node i, positive along +x. "
               "It gives the text’s numbers in Worked Example 2.1 (b = P = 10 kN at the tip, B<sub>1</sub> = −20 kN at the support).",
               "Teks menulis boundary term dengan reaction F<sub>0</sub>, F<sub>L</sub> yang tandanya ditakrifkan berlawanan dengan internal force (2.9). Nota ini sebaliknya menggunakan satu peraturan: b<sub>i</sub> ialah external force pada node i, positif dalam arah +x. "
               "Ia memberi nombor yang sama dengan teks dalam Worked Example 2.1 (b = P = 10 kN di hujung, B<sub>1</sub> = −20 kN di support).")
        + KP([("Weight with N<sub>i</sub>, integrate, integrate by parts: (2.27).", "Darab dengan N<sub>i</sub> sebagai weight, integrate, lakukan integration by parts: (2.27)."),
              ("[N<sub>i</sub> F]<sub>0</sub><sup>L</sup>: b<sub>1</sub> = −F(0), b<sub>2</sub> = F(L) for a linear element; the mid-node of a quadratic element gets none.", "[N<sub>i</sub> F]<sub>0</sub><sup>L</sup>: b<sub>1</sub> = −F(0), b<sub>2</sub> = F(L) bagi linear element; mid-node quadratic element tidak menerima apa-apa."),
              ("Weak form (2.33): ∫ (dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx) dx u<sub>j</sub> = ∫ qN<sub>i</sub> dx + b<sub>i</sub>.", "Weak form (2.33): ∫ (dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx) dx u<sub>j</sub> = ∫ qN<sub>i</sub> dx + b<sub>i</sub>.")])
        + QC("q3", "A linear element ends at a free tip loaded by P = 10 kN at its node 2. What are b<sub>1</sub> and b<sub>2</sub> if node 1 is shared with another element?", "Satu linear element berakhir pada hujung bebas yang dibebani P = 10 kN di node 2-nya. Berapakah b<sub>1</sub> dan b<sub>2</sub> jika node 1 dikongsi dengan element lain?",
             [("a", "b<sub>1</sub> = −F at node 1 (internal, cancels on assembly), b<sub>2</sub> = 10 kN", "b<sub>1</sub> = −F pada node 1 (dalaman, terbatal semasa assembly), b<sub>2</sub> = 10 kN"), ("b", "b<sub>1</sub> = 0, b<sub>2</sub> = 0", "b<sub>1</sub> = 0, b<sub>2</sub> = 0"), ("c", "b<sub>1</sub> = 10, b<sub>2</sub> = −10 kN", "b<sub>1</sub> = 10, b<sub>2</sub> = −10 kN")],
             "a", "At the tip the boundary term is the applied force, 10 kN. At the shared node the element’s b<sub>1</sub> is the pull of its neighbour, equal and opposite to the neighbour’s b<sub>2</sub>, so they cancel when assembled and the global load there is zero (the text writes them as 0 from the start).",
             "Di hujung, boundary term ialah force yang dikenakan, 10 kN. Di node yang dikongsi, b<sub>1</sub> element itu ialah tarikan jirannya, sama besar dan bertentangan dengan b<sub>2</sub> jiran, jadi kedua-duanya terbatal semasa assembly dan load global di situ sifar (teks menulisnya sebagai 0 dari awal).")
        + QC("q3b", "In a quadratic element, which node never receives a boundary term b<sub>i</sub>?", "Dalam quadratic element, node manakah yang tidak pernah menerima boundary term b<sub>i</sub>?",
             [("a", "Node 1, at x = 0", "Node 1, pada x = 0"), ("b", "The mid-node, node 2", "Mid-node, iaitu node 2"), ("c", "Node 3, at x = L", "Node 3, pada x = L")],
             "b", "The boundary term is [N<sub>i</sub> F] at the two ends, and the mid-node function N<sub>2</sub> is zero at both ends, so b<sub>2</sub> = 0, the text’s (2.32). A force can enter the element only through its end nodes.",
             "Boundary term ialah [N<sub>i</sub> F] pada dua hujung, dan fungsi mid-node N<sub>2</sub> sifar pada kedua-dua hujung, jadi b<sub>2</sub> = 0, iaitu (2.32) dalam teks. Force hanya boleh masuk ke dalam element melalui node hujungnya.")
    )
    S.append(("n3", "Discretisation by Galerkin: integration by parts and the boundary terms", "Discretisation melalui Galerkin: integration by parts dan boundary term", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("The weak form, written for one element, is the local equilibrium equation of the element:", "Weak form, ditulis untuk satu element, ialah persamaan equilibrium tempatan bagi element itu:")
        + A.eq("g_kij", "(2.34)–(2.37)")
        + H3("The linear element", "Linear element")
        + SB(P("dN<sub>1</sub>/dx = −1/L and dN<sub>2</sub>/dx = 1/L are constants, so every entry is a single product times L:", "dN<sub>1</sub>/dx = −1/L dan dN<sub>2</sub>/dx = 1/L ialah pemalar, jadi setiap entri ialah satu hasil darab kali L:"))
        + A.eq("g_k12", "(2.40a)") + A.eq("g_klin", "(2.41a)")
        + OK("You have met this matrix before", "Anda pernah bertemu matrix ini",
             "EA/L is the axial stiffness of a member from structural analysis: the force that stretches it by a unit length. The rows add to zero because moving both nodes together (a rigid-body shift) needs no force.",
             "EA/L ialah axial stiffness sesuatu member dalam analisis struktur: force yang memanjangkannya sebanyak satu unit panjang. Baris berjumlah sifar kerana menggerakkan kedua-dua node bersama (anjakan rigid body) tidak memerlukan force.")
        + H3("The quadratic element", "Quadratic element")
        + SB(P("Now the derivatives are linear in x and the products quadratic. One entry by hand:", "Sekarang derivative linear dalam x dan hasil darabnya kuadratik. Satu entri secara tangan:"))
        + A.eq("g_dNq") + A.eq("g_k12q", "(2.40b)") + A.eq("g_kquad", "(2.41b)")
        + H3("Equivalent nodal loads", "Equivalent nodal load")
        + SB(P("q<sub>i</sub> = ∫ qN<sub>i</sub> dx is the share of the distributed load that node i takes. These nodal loads do the same work as the distributed load in any displacement u = N<sub>i</sub>u<sub>i</sub>, so they give the same element equations and the same nodal displacements, but not the same deformation between the nodes. For a uniform q:",
               "q<sub>i</sub> = ∫ qN<sub>i</sub> dx ialah bahagian distributed load yang diambil oleh node i. Nodal load ini melakukan work yang sama dengan distributed load bagi sebarang displacement u = N<sub>i</sub>u<sub>i</sub>, jadi ia memberi persamaan element dan nodal displacement yang sama, tetapi bukan deformation yang sama di antara node. Bagi q seragam:"))
        + '<div class="eqrow">' + A.eq("g_qlin", "(2.42b)") + A.eq("g_qquad", "(2.43b)") + '</div>'
        + A.fig("fig_eqload", "Equivalent nodal loads of a uniform load (text Fig. 2.5).", "Equivalent nodal load bagi load seragam (teks Rajah 2.5).", 480)
        + SB(P("A non-uniform load is not shared equally. A triangular load rising towards node 2 gives node 2 twice the share of node 1:", "Load tidak seragam tidak dikongsi sama rata. Load segi tiga yang meningkat ke arah node 2 memberi node 2 dua kali bahagian node 1:"))
        + A.eq("g_qtri")
        + OK("Check every load vector", "Semak setiap load vector",
             "The q<sub>i</sub> must add up to the total load on the element, because ΣN<sub>i</sub> = 1: qL/2 + qL/2 = qL; qL/6 + 2qL/3 + qL/6 = qL; q<sub>0</sub>L/6 + q<sub>0</sub>L/3 = q<sub>0</sub>L/2.",
             "Jumlah q<sub>i</sub> mesti sama dengan jumlah load pada element, kerana ΣN<sub>i</sub> = 1: qL/2 + qL/2 = qL; qL/6 + 2qL/3 + qL/6 = qL; q<sub>0</sub>L/6 + q<sub>0</sub>L/3 = q<sub>0</sub>L/2.")
        + MINI("b2-load")
        + MORE("bar-weak")
        + KP([("Linear: [k] = (EA/L)[1 −1; −1 1]; {q} = {qL/2, qL/2}.", "Linear: [k] = (EA/L)[1 −1; −1 1]; {q} = {qL/2, qL/2}."),
              ("Quadratic: [k] = (EA/3L)[7 −8 1; −8 16 −8; 1 −8 7]; {q} = {qL/6, 2qL/3, qL/6}.", "Kuadratik: [k] = (EA/3L)[7 −8 1; −8 16 −8; 1 −8 7]; {q} = {qL/6, 2qL/3, qL/6}."),
              ("Rows of [k] add to zero; the q<sub>i</sub> add to the total load.", "Baris [k] berjumlah sifar; jumlah q<sub>i</sub> sama dengan jumlah load.")])
        + QC("q4", "A quadratic element carries a uniform load q over its length L. How much goes to the mid-node?", "Satu quadratic element membawa load seragam q di sepanjang L. Berapakah bahagian load yang diterima oleh mid-node?",
             [("a", "qL/3", "qL/3"), ("b", "qL/2", "qL/2"), ("c", "2qL/3", "2qL/3")],
             "c", "q<sub>2</sub> = ∫ q 4x(L − x)/L² dx = 2qL/3; the ends take qL/6 each. The mid-node function covers the largest area, so it takes the largest share.",
             "q<sub>2</sub> = ∫ q 4x(L − x)/L² dx = 2qL/3; hujung mengambil qL/6 setiap satu. Fungsi mid-node meliputi luas terbesar, jadi ia mengambil bahagian terbesar.")
        + QC("q4b", "A linear element of length L = 2 m carries a triangular load that rises from 0 at node 1 to q<sub>0</sub> = 6 kN m<sup>−1</sup> at node 2. What is q<sub>2</sub>?", "Satu linear element sepanjang L = 2 m membawa load segi tiga yang meningkat daripada 0 pada node 1 kepada q<sub>0</sub> = 6 kN m<sup>−1</sup> pada node 2. Berapakah q<sub>2</sub>?",
             [("a", "2 kN", "2 kN"), ("b", "3 kN", "3 kN"), ("c", "4 kN", "4 kN")],
             "c", "q<sub>2</sub> = q<sub>0</sub>L/3 = 6 × 2/3 = 4 kN and q<sub>1</sub> = q<sub>0</sub>L/6 = 2 kN. Check: 2 + 4 = 6 kN = q<sub>0</sub>L/2, the total load. An equal split, 3 kN each, is right only for a uniform load.",
             "q<sub>2</sub> = q<sub>0</sub>L/3 = 6 × 2/3 = 4 kN dan q<sub>1</sub> = q<sub>0</sub>L/6 = 2 kN. Semakan: 2 + 4 = 6 kN = q<sub>0</sub>L/2, iaitu jumlah load. Pembahagian sama rata, 3 kN setiap satu, hanya betul bagi load seragam.")
    )
    S.append(("n4", "The element matrix and the load vector", "Element matrix dan load vector", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("A real bar is many elements joined at nodes. Number the nodes globally along the bar; each element knows its own local nodes 1, 2 (and 3), and a superscript tells which element a quantity belongs to.",
          "Bar sebenar terdiri daripada banyak element yang disambung pada node. Nomborkan node secara global di sepanjang bar; setiap element mengetahui node tempatannya 1, 2 (dan 3), dan superscript menunjukkan element mana yang memiliki sesuatu kuantiti.")
        + A.fig("fig_assembly", "Local and global numbering of two linear elements (text Fig. 2.6a).", "Penomboran tempatan dan global bagi dua linear element (teks Rajah 2.6a).", 480)
        + H3("Assembly", "Assembly")
        + SB(P("At the shared node the two elements have the same displacement, U<sub>2</sub> = u<sup>1</sup><sub>2</sub> = u<sup>2</sup><sub>1</sub>, so their equations for that node add. Each element matrix is added into the rows and columns of its global dofs:",
               "Pada node yang dikongsi, kedua-dua element mempunyai displacement yang sama, U<sub>2</sub> = u<sup>1</sup><sub>2</sub> = u<sup>2</sup><sub>1</sub>, jadi persamaan kedua-dua element bagi node itu dijumlahkan. Setiap element matrix ditambah ke dalam baris dan lajur dof global-nya:"))
        + A.eq("g_assem", "(2.44b)") + A.eq("g_KUR", "(2.44d)")
        + SB(P("[K] is the global stiffness matrix, {U} the global dofs and {R} the global load vector. For a quadratic mesh the same rule overlaps 3 × 3 blocks at the shared node, (2.45).",
               "[K] ialah global stiffness matrix, {U} dof global dan {R} global load vector. Bagi mesh kuadratik, peraturan yang sama menyebabkan blok 3 × 3 bertindih pada node yang dikongsi, (2.45)."))
        + H3("The support: row–column condensation", "Support: row–column condensation")
        + SB(P("[K] as assembled is singular: the bar could still move as a rigid body. A known displacement removes that freedom. Its column times the known value moves to the right-hand side, and its row and column are struck out:",
               "[K] yang di-assemble adalah singular: bar masih boleh bergerak sebagai rigid body. Displacement yang diketahui menghapuskan kebebasan itu. Hasil darab lajurnya dengan nilai yang diketahui dipindahkan ke sebelah kanan, dan baris serta lajurnya dibuang:"))
        + A.eq("g_rowcol", "(2.50)–(2.51)")
        + SB(P("n known dofs condense an N × N system to (N − n) × (N − n). For the cantilever bar, U<sub>1</sub> = 0, so nothing moves to the right and row and column 1 simply go. After the solution, the struck row gives the reaction:",
               "n dof yang diketahui memadatkan sistem N × N kepada (N − n) × (N − n). Bagi cantilever bar, U<sub>1</sub> = 0, jadi tiada apa berpindah ke kanan dan baris serta lajur 1 hanya dibuang. Selepas penyelesaian, baris yang dibuang memberi reaction:"))
        + A.eq("g_react")
        + MINI("b2-assem")
        + TRY("we21 assem")
        + KP([("Assembly: K<sub>IJ</sub> += k<sub>ij</sub>, R<sub>I</sub> += r<sub>i</sub>, with I, J the global numbers of local i, j.", "Assembly: K<sub>IJ</sub> += k<sub>ij</sub>, R<sub>I</sub> += r<sub>i</sub>, dengan I, J nombor global bagi i, j tempatan."),
              ("A known U: move its column × value to the right, strike its row and column.", "U yang diketahui: pindahkan lajurnya × nilai ke kanan, buang baris dan lajurnya."),
              ("The struck row, evaluated after the solution, gives the reaction.", "Baris yang dibuang, dinilai selepas penyelesaian, memberi reaction.")])
        + QC("q5", "Two identical linear elements, each with EA/L = k, are joined. What is K<sub>22</sub> of the assembled matrix?", "Dua linear element yang serupa, setiap satu dengan EA/L = k, disambung. Berapakah K<sub>22</sub> dalam matrix yang di-assemble?",
             [("a", "k", "k"), ("b", "2k", "2k"), ("c", "−k", "−k")],
             "b", "Node 2 is local node 2 of element 1 and local node 1 of element 2: K<sub>22</sub> = k<sup>1</sup><sub>22</sub> + k<sup>2</sup><sub>11</sub> = k + k = 2k.",
             "Node 2 ialah node tempatan 2 bagi element 1 dan node tempatan 1 bagi element 2: K<sub>22</sub> = k<sup>1</sup><sub>22</sub> + k<sup>2</sup><sub>11</sub> = k + k = 2k.")
        + QC("q5b", "A cantilever bar is meshed with four linear elements and U<sub>1</sub> = 0. How large is the system left to solve after condensation?", "Satu cantilever bar di-mesh dengan empat linear element dan U<sub>1</sub> = 0. Berapakah saiz sistem yang tinggal untuk diselesaikan selepas condensation?",
             [("a", "3 × 3", "3 × 3"), ("b", "4 × 4", "4 × 4"), ("c", "5 × 5", "5 × 5")],
             "b", "Four linear elements have five nodes, so [K] is 5 × 5. One known dof strikes one row and one column: (N − n) × (N − n) = 4 × 4.",
             "Empat linear element mempunyai lima node, jadi [K] ialah 5 × 5. Satu dof yang diketahui membuang satu baris dan satu lajur: (N − n) × (N − n) = 4 × 4.")
    )
    S.append(("n5", "Assembly and the support condition", "Assembly dan support condition", body))

    # ---- n6 --------------------------------------------------------------
    body = (
        P("Worked Example 2.1 solves the bar of Part 1 (EA = 8 × 10<sup>6</sup> kN, L = 5 m, P = 10 kN, q = 2 kN m<sup>−1</sup>) with two linear elements, L<sub>e</sub> = 2.5 m, and then with two quadratic elements.",
          "Worked Example 2.1 menyelesaikan bar Part 1 (EA = 8 × 10<sup>6</sup> kN, L = 5 m, P = 10 kN, q = 2 kN m<sup>−1</sup>) dengan dua linear element, L<sub>e</sub> = 2.5 m, kemudian dengan dua quadratic element.")
        + STEP("Element matrices and loads", "Element matrix dan load", A.eq("g_we_k", "(2.55)") + A.eq("g_we_r", "(2.56)–(2.57)"))
        + STEP("Assemble, condense, solve", "Assemble, condense, selesaikan", A.eq("g_we_K", "(2.58)–(2.60)") + A.eq("g_we_red") + A.eq("g_we_U", "(2.62)"))
        + STEP("Reaction, end forces, stresses", "Reaction, end force, stress", A.eq("g_we_B", "(2.64)") + A.eq("g_endforce") + A.eq("g_we_b", "(2.67)–(2.68)") + A.eq("g_we_sig"))
        + A.fig("fig_we21", "Two linear elements against the exact solution.", "Dua linear element berbanding penyelesaian tepat.", 600)
        + H3("What the example shows", "Apa yang ditunjukkan oleh contoh ini")
        + LI([("<b>The nodal displacements are exact</b>, 5.47 and 9.38 × 10<sup>−6</sup> m are the values of (1.4) at x = 2.5 and 5 m. For a bar with constant EA, linear Galerkin elements give exact nodal values for any load; between the nodes u is a straight line and is not exact.",
               "<b>Nodal displacement adalah tepat</b>, 5.47 dan 9.38 × 10<sup>−6</sup> m ialah nilai (1.4) pada x = 2.5 dan 5 m. Bagi bar dengan EA malar, linear Galerkin element memberi nilai nodal yang tepat bagi sebarang load; di antara node u ialah garis lurus dan tidak tepat."),
              ("<b>EA du/dx is constant in each element</b>, 17.5 and 12.5 kN, the exact force at each element’s midpoint, but wrong at its ends: 12.5% low at the support.",
               "<b>EA du/dx malar dalam setiap element</b>, 17.5 dan 12.5 kN, iaitu force tepat pada titik tengah setiap element, tetapi salah di hujungnya: 12.5% lebih rendah di support."),
              ("<b>The end forces {b} = [k]{u} − {q} are exact</b>: 20, 15 and 10 kN. The reaction and the member-end forces should be recovered from the element equation, not from EA du/dx.",
               "<b>End force {b} = [k]{u} − {q} adalah tepat</b>: 20, 15 dan 10 kN. Reaction dan member-end force patut diperoleh daripada persamaan element, bukan daripada EA du/dx."),
              ("<b>Two quadratic elements are exact everywhere</b>, because the exact u is a quadratic:", "<b>Dua quadratic element tepat di mana-mana</b>, kerana u tepat ialah kuadratik:")])
        + A.eq("g_we_q", "(2.71)–(2.72)") + A.eq("g_we_qU")
        + MINI("b2-mesh")
        + H3("Refining the mesh", "Memperhalusi mesh")
        + SB(P("With a load the elements cannot represent exactly, here q = 2 sin(πx/L), refining the mesh brings EA du/dx towards the exact force, while the end force from {b} is exact on every mesh:",
               "Dengan load yang tidak dapat diwakili dengan tepat oleh element, di sini q = 2 sin(πx/L), memperhalusi mesh membawa EA du/dx menghampiri force tepat, manakala end force daripada {b} tepat pada setiap mesh:"))
        + A.fig("fig_conv", "Force at the support against the number of linear elements, sine load.", "Force di support berbanding bilangan linear element, sine load.", 440)
        + SB(P("Assignment 1, released this week, is a hand calculation of this kind. The text’s MATLAB code (§2.10) and this course’s <code>fe_bar.py</code> (Explorer tab) do the same steps; use them to check every matrix and number of your own solution. For more practice, solve the text’s exercises in §2.11 (Figs. 2.9–2.12) and check each one with <code>fe_bar.py</code>.",
               "Assignment 1, yang dikeluarkan minggu ini, ialah pengiraan tangan jenis ini. Kod MATLAB dalam teks (§2.10) dan <code>fe_bar.py</code> kursus ini (tab Explorer) melakukan langkah yang sama; gunakannya untuk menyemak setiap matrix dan nombor penyelesaian anda sendiri. Untuk latihan tambahan, selesaikan latihan teks dalam §2.11 (Rajah 2.9–2.12) dan semak setiap satu dengan <code>fe_bar.py</code>."))
        + TRY("nodal quad2 refine conv")
        + H3("Next week", "Minggu hadapan")
        + SB(P("Next week (Week 3): the Euler–Bernoulli beam element. Before class, read text §3.1–§3.3 (the beam ODE and the Hermite shape functions) and Notes §1 of the beam page.",
               "Minggu hadapan (Minggu 3): Euler–Bernoulli beam element. Sebelum kelas, baca teks §3.1–§3.3 (beam ODE dan Hermite shape function) dan Nota §1 halaman beam."))
        + MORE("bar-exact")
        + KP([("Worked Example 2.1: U<sub>2</sub> = 5.47, U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m, B<sub>1</sub> = −20 kN.", "Worked Example 2.1: U<sub>2</sub> = 5.47, U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m, B<sub>1</sub> = −20 kN."),
              ("Linear elements: nodal u exact, EA du/dx exact only at element midpoints, {b} exact.", "Linear element: u nodal tepat, EA du/dx tepat hanya pada titik tengah element, {b} tepat."),
              ("Quadratic elements: exact everywhere for a uniform load.", "Quadratic element: tepat di mana-mana bagi load seragam.")])
        + QC("q6", "In Worked Example 2.1 with two linear elements, what is EA du/dx in element 1?", "Dalam Worked Example 2.1 dengan dua linear element, berapakah EA du/dx dalam element 1?",
             [("a", "20 kN", "20 kN"), ("b", "17.5 kN", "17.5 kN"), ("c", "15 kN", "15 kN")],
             "b", "EA(U<sub>2</sub> − U<sub>1</sub>)/L<sub>e</sub> = 8 × 10<sup>6</sup>(5.47 × 10<sup>−6</sup>)/2.5 = 17.5 kN, the exact force at x = 1.25 m. The support force, 20 kN, comes from b<sub>1</sub>.",
             "EA(U<sub>2</sub> − U<sub>1</sub>)/L<sub>e</sub> = 8 × 10<sup>6</sup>(5.47 × 10<sup>−6</sup>)/2.5 = 17.5 kN, iaitu force tepat pada x = 1.25 m. Force di support, 20 kN, datang daripada b<sub>1</sub>.")
        + QC("q6b", "In Worked Example 2.1 with two linear elements, which result is not exact?", "Dalam Worked Example 2.1 dengan dua linear element, keputusan manakah yang tidak tepat?",
             [("a", "The nodal displacements U<sub>2</sub> and U<sub>3</sub>", "Nodal displacement U<sub>2</sub> dan U<sub>3</sub>"), ("b", "The end forces from {b} = [k]{u} − {q}", "End force daripada {b} = [k]{u} − {q}"), ("c", "EA du/dx at the support", "EA du/dx di support")],
             "c", "EA du/dx is constant in a linear element: 17.5 kN in element 1, the exact force at its midpoint, against 20 kN at the support. The nodal displacements and the end forces from the element equation are exact. In the figure above, more elements bring 17.5 towards 20.",
             "EA du/dx malar dalam linear element: 17.5 kN dalam element 1, iaitu force tepat pada titik tengahnya, berbanding 20 kN di support. Nodal displacement dan end force daripada persamaan element adalah tepat. Dalam rajah di atas, lebih banyak element membawa 17.5 menghampiri 20.")
    )
    S.append(("n6", "Worked Example 2.1, and what it shows", "Worked Example 2.1, dan apa yang ditunjukkannya", body))
    return S


RECALL = [
    QC("r1", "Recall · in the weighted residual method, the weight that makes the support force exact is", "Ingat semula · dalam weighted residual method, weight yang menjadikan force di support tepat ialah",
       [("a", "1", "1"), ("b", "x", "x"), ("c", "x²", "x²")],
       "a", "∫ 1 · R dx = 0 is the force balance of the whole bar, so EA du/dx|<sub>x=0</sub> = P + ∫q dx for any guess.",
       "∫ 1 · R dx = 0 ialah keseimbangan force seluruh bar, jadi EA du/dx|<sub>x=0</sub> = P + ∫q dx bagi sebarang guess."),
    QC("r2", "Recall · the essential boundary condition of the cantilever bar is", "Ingat semula · essential boundary condition bagi cantilever bar ialah",
       [("a", "EA du/dx = P at x = L", "EA du/dx = P pada x = L"), ("b", "u = 0 at x = 0", "u = 0 pada x = 0"), ("c", "q = 0", "q = 0")],
       "b", "A prescribed displacement is essential. In the finite element method it becomes a known dof imposed after assembly; the force condition at x = L becomes a load in {R}.",
       "Displacement yang ditetapkan ialah essential. Dalam finite element method ia menjadi dof yang diketahui dan dikenakan selepas assembly; force condition pada x = L menjadi load dalam {R}."),
]

QUICK = [
    MCQ("a1", "Integration by parts is applied in the Galerkin method mainly in order to", "Integration by parts digunakan dalam Galerkin method terutamanya untuk",
        [("a", "lower the derivative order and bring in the force boundary terms", "merendahkan peringkat derivative dan membawa masuk force boundary term"), ("b", "make [k] diagonal", "menjadikan [k] diagonal"), ("c", "remove the distributed load", "membuang distributed load")], "a",
        "It turns d²u/dx² into du/dx (so linear elements are admissible) and produces [N<sub>i</sub>EA du/dx]<sub>0</sub><sup>L</sup>, the natural conditions.",
        "Ia menukar d²u/dx² kepada du/dx (jadi linear element boleh digunakan) dan menghasilkan [N<sub>i</sub>EA du/dx]<sub>0</sub><sup>L</sup>, iaitu natural condition."),
    MCQ("a2", "For a linear element of length L, N<sub>2</sub> at x = L/4 equals", "Bagi linear element sepanjang L, N<sub>2</sub> pada x = L/4 bersamaan",
        [("a", "0.25", "0.25"), ("b", "0.75", "0.75"), ("c", "0.50", "0.50")], "a",
        "N<sub>2</sub> = x/L = 0.25; N<sub>1</sub> = 0.75, and the two add to 1.", "N<sub>2</sub> = x/L = 0.25; N<sub>1</sub> = 0.75, dan kedua-duanya berjumlah 1."),
    MCQ("a3", "A linear element has E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.002 m², L = 2 m. Its k<sub>11</sub> is", "Satu linear element mempunyai E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.002 m², L = 2 m. k<sub>11</sub>-nya ialah",
        [("a", "2 × 10<sup>5</sup> kN m<sup>−1</sup>", "2 × 10<sup>5</sup> kN m<sup>−1</sup>"), ("b", "4 × 10<sup>5</sup> kN m<sup>−1</sup>", "4 × 10<sup>5</sup> kN m<sup>−1</sup>"), ("c", "8 × 10<sup>5</sup> kN m<sup>−1</sup>", "8 × 10<sup>5</sup> kN m<sup>−1</sup>")], "a",
        "EA/L = (200 × 10<sup>6</sup>)(0.002)/2 = 2 × 10<sup>5</sup> kN m<sup>−1</sup>.", "EA/L = (200 × 10<sup>6</sup>)(0.002)/2 = 2 × 10<sup>5</sup> kN m<sup>−1</sup>."),
    MCQ("a4", "Why is the assembled [K] of a bar singular before the support is imposed?", "Mengapa [K] bar yang di-assemble singular sebelum support dikenakan?",
        [("a", "Rounding errors", "Ralat pembundaran"), ("b", "A rigid-body shift needs no force, so [K]{1, 1, …} = 0", "Anjakan rigid body tidak memerlukan force, jadi [K]{1, 1, …} = 0"), ("c", "The loads are not balanced", "Load tidak seimbang")], "b",
        "Every row of [K] adds to zero: equal displacements at all nodes produce no strain and no force. One essential condition removes this freedom.",
        "Setiap baris [K] berjumlah sifar: displacement yang sama pada semua node tidak menghasilkan strain atau force. Satu essential condition menghapuskan kebebasan ini."),
    MCQ("a5", "In a linear element under a uniform load, EA du/dx equals the exact axial force", "Dalam linear element di bawah load seragam, EA du/dx sama dengan axial force tepat",
        [("a", "at both nodes", "pada kedua-dua node"), ("b", "at the element’s midpoint", "pada titik tengah element"), ("c", "nowhere", "tiada di mana-mana")], "b",
        "The nodal displacements are exact, so (u<sub>2</sub> − u<sub>1</sub>)/L<sub>e</sub> is the average strain, and for a linearly varying force the average is the midpoint value.",
        "Nodal displacement adalah tepat, jadi (u<sub>2</sub> − u<sub>1</sub>)/L<sub>e</sub> ialah purata strain, dan bagi force yang berubah secara linear, puratanya ialah nilai titik tengah."),
    MCQ("a6", "Which recovers the exact support reaction from a linear mesh, on any mesh?", "Yang manakah memberi support reaction yang tepat daripada mesh linear, pada sebarang mesh?",
        [("a", "EA du/dx in the first element", "EA du/dx dalam element pertama"), ("b", "The struck row, B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>", "Baris yang dibuang, B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>"), ("c", "The average of the nodal displacements", "Purata nodal displacement")], "b",
        "The struck row is the equilibrium of node 1, including the load share q<sub>1</sub>; it equals b<sub>1</sub> of element 1 (−20 kN in Worked Example 2.1) and is exact. EA du/dx is only the element average.",
        "Baris yang dibuang ialah equilibrium node 1, termasuk bahagian load q<sub>1</sub>; ia sama dengan b<sub>1</sub> element 1 (−20 kN dalam Worked Example 2.1) dan tepat. EA du/dx hanyalah purata element."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="2" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student solves Worked Example 2.1 with two linear elements (EA = 8 × 10<sup>6</sup> kN, L<sub>e</sub> = 2.5 m, q = 2 kN m<sup>−1</sup>, P = 10 kN). One line contains the slip. Which one?",
        "Seorang pelajar menyelesaikan Worked Example 2.1 dengan dua linear element (EA = 8 × 10<sup>6</sup> kN, L<sub>e</sub> = 2.5 m, q = 2 kN m<sup>−1</sup>, P = 10 kN). Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>' + B("Each element: k = EA/L<sub>e</sub> = 3.2 × 10<sup>6</sup> kN m<sup>−1</sup>.", "Setiap element: k = EA/L<sub>e</sub> = 3.2 × 10<sup>6</sup> kN m<sup>−1</sup>.") + '</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("Equivalent nodal loads of each element: q<sub>1</sub> = q<sub>2</sub> = qL<sub>e</sub> = 5 kN.", "Equivalent nodal load bagi setiap element: q<sub>1</sub> = q<sub>2</sub> = qL<sub>e</sub> = 5 kN.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("Assembled {R} = {5 + B<sub>1</sub>, 10, 5 + 10}.", "{R} selepas assembly = {5 + B<sub>1</sub>, 10, 5 + 10}.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>' + B("Strike row and column 1: 10<sup>6</sup>[6.4 −3.2; −3.2 3.2]{U<sub>2</sub>, U<sub>3</sub>} = {10, 15}.", "Buang baris dan lajur 1: 10<sup>6</sup>[6.4 −3.2; −3.2 3.2]{U<sub>2</sub>, U<sub>3</sub>} = {10, 15}.") + '</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>U<sub>3</sub> = 1.25 × 10<sup>−5</sup> m.</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 2: a uniform load on a linear element is shared equally, q<sub>1</sub> = q<sub>2</sub> = qL<sub>e</sub>/2 = 2.5 kN. The check that catches it: the equivalent loads must add up to the total load, qL = 10 kN, not 20 kN. With 2.5 kN the solution is U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m; the slip made it 33% too large.",
        "Baris 2: load seragam pada linear element dikongsi sama rata, q<sub>1</sub> = q<sub>2</sub> = qL<sub>e</sub>/2 = 2.5 kN. Semakan yang menangkapnya: jumlah equivalent load mesti sama dengan jumlah load, qL = 10 kN, bukan 20 kN. Dengan 2.5 kN penyelesaiannya U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m; kesilapan itu menjadikannya 33% terlalu besar.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function sci(v){ var t=v.toExponential(1).split("e"); return t[0]+" × 10<sup>"+(+t[1]).toString().replace("-","−")+"</sup>"; }
  EX.define("b1", {
    gen: function(r){ return {E:pick(r,[200e6,70e6,30e6]), A:pick(r,[0.001,0.002,0.005,0.01]), L:pick(r,[1,1.5,2,2.5,3]), q0:pick(r,[3,6,9,12,18])}; },
    text: function(P){ return bi("A linear bar element: E = "+N(sci(P.E))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m², L = "+N(P.L)+" m, with a triangular load q = "+N(P.q0)+"x/L kN m<sup>−1</sup> rising from node 1 to node 2. Find k<sub>11</sub> and the equivalent nodal loads q<sub>1</sub>, q<sub>2</sub>.",
                                   "Satu linear bar element: E = "+N(sci(P.E))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m², L = "+N(P.L)+" m, dengan load segi tiga q = "+N(P.q0)+"x/L kN m<sup>−1</sup> yang meningkat dari node 1 ke node 2. Cari k<sub>11</sub> dan equivalent nodal load q<sub>1</sub>, q<sub>2</sub>."); },
    fields: [{id:"k11", label:["k<sub>11</sub>","k<sub>11</sub>"], unit:"kN/m", fn:function(P){ return P.E*P.A/P.L; }, rtol:0.003},
             {id:"q1", label:["q<sub>1</sub>","q<sub>1</sub>"], unit:"kN", fn:function(P){ return P.q0*P.L/6; }, atol:0.005, rtol:0.003},
             {id:"q2", label:["q<sub>2</sub>","q<sub>2</sub>"], unit:"kN", fn:function(P){ return P.q0*P.L/3; }, atol:0.005, rtol:0.003}],
    hints: [function(P){ return bi("(2.41a): k<sub>11</sub> = EA/L. (2.34): q<sub>i</sub> = ∫<sub>0</sub><sup>L</sup> q N<sub>i</sub> dx with N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L.", "(2.41a): k<sub>11</sub> = EA/L. (2.34): q<sub>i</sub> = ∫<sub>0</sub><sup>L</sup> q N<sub>i</sub> dx dengan N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L."); },
            function(P){ return bi("∫ q<sub>0</sub>(x/L)(L − x)/L dx = q<sub>0</sub>L/6; ∫ q<sub>0</sub>x²/L² dx = q<sub>0</sub>L/3. Check: they add to q<sub>0</sub>L/2 = "+fmt(P.q0*P.L/2,3)+" kN.", "∫ q<sub>0</sub>(x/L)(L − x)/L dx = q<sub>0</sub>L/6; ∫ q<sub>0</sub>x²/L² dx = q<sub>0</sub>L/3. Semak: jumlahnya q<sub>0</sub>L/2 = "+fmt(P.q0*P.L/2,3)+" kN."); }],
    solution: function(P){ return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">k<sub>11</sub> = EA/L = "+fmt(P.E*P.A/P.L,0)+" kN/m<br>q<sub>1</sub> = q<sub>0</sub>L/6 = "+fmt(P.q0*P.L/6,3)+" kN<br>q<sub>2</sub> = q<sub>0</sub>L/3 = "+fmt(P.q0*P.L/3,3)+" kN</p>"; }
  });
  EX.define("b2", {
    gen: function(r){ return {EA:pick(r,[3e5,6e5,1.2e6,2.4e6]), L:pick(r,[1,2,3,4]), q:pick(r,[1.5,3,6,12])}; },
    text: function(P){ return bi("A quadratic bar element: EA = "+N(sci(P.EA))+" kN, L = "+N(P.L)+" m, uniform load q = "+N(P.q)+" kN m<sup>−1</sup>. Find k<sub>11</sub>, k<sub>12</sub>, k<sub>22</sub> and the load at the mid-node, q<sub>2</sub>.",
                                   "Satu quadratic bar element: EA = "+N(sci(P.EA))+" kN, L = "+N(P.L)+" m, load seragam q = "+N(P.q)+" kN m<sup>−1</sup>. Cari k<sub>11</sub>, k<sub>12</sub>, k<sub>22</sub> dan load pada mid-node, q<sub>2</sub>."); },
    fields: [{id:"k11", label:["k<sub>11</sub>","k<sub>11</sub>"], unit:"kN/m", fn:function(P){ return 7*P.EA/(3*P.L); }, rtol:0.003},
             {id:"k12", label:["k<sub>12</sub>","k<sub>12</sub>"], unit:"kN/m", fn:function(P){ return -8*P.EA/(3*P.L); }, rtol:0.003},
             {id:"k22", label:["k<sub>22</sub>","k<sub>22</sub>"], unit:"kN/m", fn:function(P){ return 16*P.EA/(3*P.L); }, rtol:0.003},
             {id:"q2", label:["q<sub>2</sub>","q<sub>2</sub>"], unit:"kN", fn:function(P){ return 2*P.q*P.L/3; }, atol:0.005, rtol:0.003}],
    hints: [function(P){ return bi("(2.41b): [k] = (EA/3L)[7 −8 1; −8 16 −8; 1 −8 7]. EA/3L = "+fmt(P.EA/(3*P.L),1)+" kN/m.", "(2.41b): [k] = (EA/3L)[7 −8 1; −8 16 −8; 1 −8 7]. EA/3L = "+fmt(P.EA/(3*P.L),1)+" kN/m."); },
            function(P){ return bi("(2.43b): the mid-node takes 2qL/3; the ends take qL/6 each.", "(2.43b): mid-node mengambil 2qL/3; hujung mengambil qL/6 setiap satu."); }],
    solution: function(P){ var c=P.EA/(3*P.L); return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">EA/3L = "+fmt(c,2)+"<br>k<sub>11</sub> = 7(EA/3L) = "+fmt(7*c,1)+"<br>k<sub>12</sub> = −8(EA/3L) = "+fmt(-8*c,1)+"<br>k<sub>22</sub> = 16(EA/3L) = "+fmt(16*c,1)+" kN/m<br>q<sub>2</sub> = 2qL/3 = "+fmt(2*P.q*P.L/3,3)+" kN</p>"; }
  });
  EX.define("b3", {
    gen: function(r){ return {E:pick(r,[200,70]), A1:pick(r,[0.002,0.003,0.004]), A2:pick(r,[0.001,0.0015,0.002]), L1:pick(r,[1,1.5,2]), L2:pick(r,[0.5,1,1.5]), P2:pick(r,[20,40,60]), P3:pick(r,[10,20,30])}; },
    text: function(P){ return bi("A stepped bar fixed at node 1: element 1 (nodes 1–2) has A<sub>1</sub> = "+N(P.A1)+" m², L<sub>1</sub> = "+N(P.L1)+" m; element 2 (nodes 2–3) has A<sub>2</sub> = "+N(P.A2)+" m², L<sub>2</sub> = "+N(P.L2)+" m; E = "+N(P.E)+" GPa. Loads along +x: "+N(P.P2)+" kN at node 2 and "+N(P.P3)+" kN at node 3. Find U<sub>2</sub>, U<sub>3</sub> (mm), the reaction B<sub>1</sub> and the stress in element 1 (MPa).",
                                   "Stepped bar yang tetap di node 1: element 1 (node 1–2) mempunyai A<sub>1</sub> = "+N(P.A1)+" m², L<sub>1</sub> = "+N(P.L1)+" m; element 2 (node 2–3) mempunyai A<sub>2</sub> = "+N(P.A2)+" m², L<sub>2</sub> = "+N(P.L2)+" m; E = "+N(P.E)+" GPa. Load dalam arah +x: "+N(P.P2)+" kN di node 2 dan "+N(P.P3)+" kN di node 3. Cari U<sub>2</sub>, U<sub>3</sub> (mm), reaction B<sub>1</sub> dan stress dalam element 1 (MPa)."); },
    fields: [{id:"U2", label:["U<sub>2</sub>","U<sub>2</sub>"], unit:"mm", fn:function(P){ return 1000*(P.P2+P.P3)/(P.E*1e6*P.A1/P.L1); }, rtol:0.004},
             {id:"U3", label:["U<sub>3</sub>","U<sub>3</sub>"], unit:"mm", fn:function(P){ return 1000*((P.P2+P.P3)/(P.E*1e6*P.A1/P.L1)+P.P3/(P.E*1e6*P.A2/P.L2)); }, rtol:0.004},
             {id:"B1", label:["B<sub>1</sub>","B<sub>1</sub>"], unit:"kN", fn:function(P){ return -(P.P2+P.P3); }, atol:0.05},
             {id:"s1", label:["σ<sup>1</sup>","σ<sup>1</sup>"], unit:"MPa", fn:function(P){ return (P.P2+P.P3)/P.A1/1000; }, rtol:0.004}],
    hints: [function(P){ var k1=P.E*1e6*P.A1/P.L1, k2=P.E*1e6*P.A2/P.L2; return bi("k<sup>1</sup> = EA<sub>1</sub>/L<sub>1</sub> = "+fmt(k1,0)+", k<sup>2</sup> = EA<sub>2</sub>/L<sub>2</sub> = "+fmt(k2,0)+" kN/m (E in kN/m² = GPa × 10<sup>6</sup>). Assemble [K] = [k¹, −k¹, 0; −k¹, k¹ + k², −k²; 0, −k², k²].",
                                      "k<sup>1</sup> = EA<sub>1</sub>/L<sub>1</sub> = "+fmt(k1,0)+", k<sup>2</sup> = EA<sub>2</sub>/L<sub>2</sub> = "+fmt(k2,0)+" kN/m (E dalam kN/m² = GPa × 10<sup>6</sup>). Assemble [K] = [k¹, −k¹, 0; −k¹, k¹ + k², −k²; 0, −k², k²]."); },
            function(P){ return bi("Strike row and column 1 and solve the 2 × 2. Short cut: element 1 carries "+(P.P2+P.P3)+" kN, element 2 carries "+P.P3+" kN, so U<sub>2</sub> = "+(P.P2+P.P3)+"/k¹ and U<sub>3</sub> − U<sub>2</sub> = "+P.P3+"/k².",
                                      "Buang baris dan lajur 1 dan selesaikan 2 × 2. Jalan pintas: element 1 membawa "+(P.P2+P.P3)+" kN, element 2 membawa "+P.P3+" kN, jadi U<sub>2</sub> = "+(P.P2+P.P3)+"/k¹ dan U<sub>3</sub> − U<sub>2</sub> = "+P.P3+"/k²."); }],
    solution: function(P){ var k1=P.E*1e6*P.A1/P.L1, k2=P.E*1e6*P.A2/P.L2, U2=(P.P2+P.P3)/k1, U3=U2+P.P3/k2;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">k¹ = "+fmt(k1,0)+", k² = "+fmt(k2,0)+" kN/m<br>U<sub>2</sub> = "+(P.P2+P.P3)+"/"+fmt(k1,0)+" = "+fmt(U2*1000,4)+" mm<br>U<sub>3</sub> = U<sub>2</sub> + "+P.P3+"/"+fmt(k2,0)+" = "+fmt(U3*1000,4)+" mm<br>B<sub>1</sub> = K<sub>12</sub>U<sub>2</sub> = −k¹U<sub>2</sub> = "+fmt(-(P.P2+P.P3),2)+" kN<br>σ<sup>1</sup> = E(U<sub>2</sub> − U<sub>1</sub>)/L<sub>1</sub> = "+fmt((P.P2+P.P3)/P.A1/1000,2)+" MPa</p>"; }
  });
  EX.define("b4", {
    gen: function(r){ return {EA:pick(r,[1e4,2e4,5e4]), L:pick(r,[2,4,6]), P:pick(r,[5,10,20]), q:pick(r,[1,2,4])}; },
    text: function(P){ return bi("Cantilever bar (fixed at x = 0, P at x = L), EA = "+N(sci(P.EA))+" kN, L = "+N(P.L)+" m, P = "+N(P.P)+" kN, uniform q = "+N(P.q)+" kN m<sup>−1</sup>, two equal linear elements. Find U<sub>2</sub>, U<sub>3</sub> (mm), the reaction B<sub>1</sub> and EA du/dx in element 1.",
                                   "Cantilever bar (tetap pada x = 0, P pada x = L), EA = "+N(sci(P.EA))+" kN, L = "+N(P.L)+" m, P = "+N(P.P)+" kN, q seragam = "+N(P.q)+" kN m<sup>−1</sup>, dua linear element yang sama. Cari U<sub>2</sub>, U<sub>3</sub> (mm), reaction B<sub>1</sub> dan EA du/dx dalam element 1."); },
    fields: [{id:"U2", label:["U<sub>2</sub>","U<sub>2</sub>"], unit:"mm", fn:function(P){ var x=P.L/2; return 1000*((P.P+P.q*P.L)*x-P.q*x*x/2)/P.EA; }, rtol:0.004},
             {id:"U3", label:["U<sub>3</sub>","U<sub>3</sub>"], unit:"mm", fn:function(P){ return 1000*(P.P*P.L+P.q*P.L*P.L/2)/P.EA; }, rtol:0.004},
             {id:"B1", label:["B<sub>1</sub>","B<sub>1</sub>"], unit:"kN", fn:function(P){ return -(P.P+P.q*P.L); }, atol:0.02},
             {id:"F1", label:["EA du/dx, el. 1","EA du/dx, el. 1"], unit:"kN", fn:function(P){ return P.P+0.75*P.q*P.L; }, atol:0.02, rtol:0.003}],
    hints: [function(P){ var k=2*P.EA/P.L; return bi("k = EA/L<sub>e</sub> = "+fmt(k,1)+" kN/m with L<sub>e</sub> = L/2; each element sends qL<sub>e</sub>/2 = "+fmt(P.q*P.L/4,3)+" kN to each of its nodes. {R} = {qL<sub>e</sub>/2 + B<sub>1</sub>, qL<sub>e</sub>, qL<sub>e</sub>/2 + P}.",
                                      "k = EA/L<sub>e</sub> = "+fmt(k,1)+" kN/m dengan L<sub>e</sub> = L/2; setiap element menghantar qL<sub>e</sub>/2 = "+fmt(P.q*P.L/4,3)+" kN ke setiap node-nya. {R} = {qL<sub>e</sub>/2 + B<sub>1</sub>, qL<sub>e</sub>, qL<sub>e</sub>/2 + P}."); },
            function(P){ return bi("Reduced: k[2 −1; −1 1]{U<sub>2</sub>, U<sub>3</sub>} = {qL<sub>e</sub>, qL<sub>e</sub>/2 + P}. Adding the rows: kU<sub>2</sub> = P + 3qL<sub>e</sub>/2. B<sub>1</sub> = −kU<sub>2</sub> − qL<sub>e</sub>/2.",
                                      "Selepas condensation: k[2 −1; −1 1]{U<sub>2</sub>, U<sub>3</sub>} = {qL<sub>e</sub>, qL<sub>e</sub>/2 + P}. Menambah baris: kU<sub>2</sub> = P + 3qL<sub>e</sub>/2. B<sub>1</sub> = −kU<sub>2</sub> − qL<sub>e</sub>/2."); }],
    solution: function(P){ var Le=P.L/2, k=P.EA/Le, U2=(P.P+1.5*P.q*Le)/k, U3=U2+(P.P+P.q*Le/2)/k;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">k = "+fmt(k,1)+" kN/m, qL<sub>e</sub>/2 = "+fmt(P.q*Le/2,3)+" kN<br>kU<sub>2</sub> = P + 3qL<sub>e</sub>/2 = "+fmt(P.P+1.5*P.q*Le,3)+" → U<sub>2</sub> = "+fmt(U2*1000,4)+" mm<br>k(U<sub>3</sub> − U<sub>2</sub>) = P + qL<sub>e</sub>/2 → U<sub>3</sub> = "+fmt(U3*1000,4)+" mm<br>B<sub>1</sub> = −kU<sub>2</sub> − qL<sub>e</sub>/2 = "+fmt(-(P.P+P.q*P.L),3)+" kN<br>EA du/dx = kU<sub>2</sub> = "+fmt(k*U2,3)+" kN ("+bi("exact at x = L/4","tepat pada x = L/4")+")</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Stiffness and loads of a linear element", "Stiffness dan load bagi linear element"), 3),
    ("b2", ("The quadratic element", "Quadratic element"), 4),
    ("b3", ("A stepped bar", "Stepped bar"), 4),
    ("b4", ("Two linear elements: the cantilever bar", "Dua linear element: cantilever bar"), 4),
]

LAB_TASKS = [
    ("we21", ("Tab 2: Press Worked Example 2.1 (two linear elements). Read U<sub>2</sub>, U<sub>3</sub> and the reaction.", "Tab 2: Tekan Worked Example 2.1 (dua linear element). Baca U<sub>2</sub>, U<sub>3</sub> dan reaction."),
             ("detected when the Worked Example 2.1 button is pressed", "dikesan apabila butang Worked Example 2.1 ditekan")),
    ("nodal", ("Tab 2: Linear elements, sine or parabolic load: compare the nodal displacements with the exact ones, then look between the nodes.", "Tab 2: Linear element, sine atau parabolic load: bandingkan nodal displacement dengan yang tepat, kemudian lihat di antara node."),
              ("detected when u(x) is shown for that case", "dikesan apabila u(x) ditunjukkan untuk kes itu")),
    ("quad2", ("Tab 2: Two quadratic elements, uniform load: look at u and at F.", "Tab 2: Dua quadratic element, load seragam: lihat u dan F."),
              ("detected with two quadratic elements and the uniform load", "dikesan dengan dua quadratic element dan load seragam")),
    ("refine", ("Tab 2: Linear elements, sine load, plot F(x): refine until the force in element 1 is within 1% of the exact support force.", "Tab 2: Linear element, sine load, plot F(x): perhalusi sehingga force dalam element 1 berada dalam lingkungan 1% daripada force support yang tepat."),
               ("detected when EA du/dx in element 1 is within 1% of the exact support force", "dikesan apabila EA du/dx dalam element 1 berada dalam lingkungan 1% daripada force support yang tepat")),
    ("conv", ("Tab 3: Choose the sine load, with linear and quadratic elements both shown. Which errors are exact on every mesh, and which slope does each of the others show?", "Tab 3: Pilih sine load, dengan linear element dan quadratic element kedua-duanya dipaparkan. Ralat yang mana tepat pada setiap mesh, dan apakah slope bagi setiap ralat yang lain?"),
             ("detected when Tab 3 shows the sine load with both element types", "dikesan apabila Tab 3 memaparkan sine load dengan kedua-dua jenis element")),
    ("assem", ("Tab 4: Three linear elements, the text’s bar and uniform load: press Next until the solve step. Which cells does element 2 touch, what is K<sub>22</sub>, and what does the struck row give?", "Tab 4: Tiga linear element, bar teks dan load seragam: tekan Next sehingga langkah solve. Sel yang mana disentuh oleh element 2, berapakah K<sub>22</sub>, dan apakah yang diberi oleh baris yang dibuang?"),
              ("detected when the solve step is reached with Next for three elements, the uniform load and the text’s numbers", "dikesan apabila langkah solve dicapai dengan Next bagi tiga element, load seragam dan nombor teks")),
]

GLOSSARY = [
    ("Galerkin (Bubnov–Galerkin) method", "The weighted residual method with the shape functions as weights; gives a symmetric [k].", "Weighted residual method dengan shape function sebagai weight; memberi [k] yang simetri."),
    ("Petrov–Galerkin method", "A weighted residual method whose weights differ from the shape functions.", "Weighted residual method yang weight-nya berbeza daripada shape function."),
    ("degree of freedom (dof)", "A nodal value of the unknown field: here the axial displacement u<sub>i</sub> of node i.", "Nilai nodal bagi field yang tidak diketahui: di sini axial displacement u<sub>i</sub> bagi node i."),
    ("shape function N<sub>i</sub>", "The function that interpolates the dofs, u = N<sub>i</sub>u<sub>i</sub>; 1 at node i, 0 at the others.", "Fungsi yang meng-interpolate dof, u = N<sub>i</sub>u<sub>i</sub>; 1 di node i, 0 di node lain."),
    ("linear bar element", "Two nodes; N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L; constant strain.", "Dua node; N<sub>1</sub> = (L − x)/L, N<sub>2</sub> = x/L; strain malar."),
    ("quadratic bar element", "Three nodes (ends and middle); quadratic N<sub>i</sub>; strain varies linearly.", "Tiga node (hujung dan tengah); N<sub>i</sub> kuadratik; strain berubah secara linear."),
    ("Kronecker delta", "N<sub>i</sub>(x<sub>j</sub>) = δ<sub>ij</sub>: 1 if i = j, 0 otherwise; makes the dofs the nodal values.", "N<sub>i</sub>(x<sub>j</sub>) = δ<sub>ij</sub>: 1 jika i = j, 0 jika tidak; menjadikan dof sebagai nilai nodal."),
    ("partition of unity", "ΣN<sub>i</sub> = 1 everywhere; a rigid-body shift gives no strain.", "ΣN<sub>i</sub> = 1 di mana-mana; anjakan rigid body tidak memberi strain."),
    ("integration by parts", "∫N<sub>i</sub> d/dx(EA du/dx) dx = [N<sub>i</sub>EA du/dx] − ∫(dN<sub>i</sub>/dx) EA (du/dx) dx; lowers the derivative and produces the boundary terms.", "∫N<sub>i</sub> d/dx(EA du/dx) dx = [N<sub>i</sub>EA du/dx] − ∫(dN<sub>i</sub>/dx) EA (du/dx) dx; merendahkan derivative dan menghasilkan boundary term."),
    ("strong form · weak form", "The ODE with d²u/dx² · the integrated statement with du/dx only, from which the element equations come.", "ODE dengan d²u/dx² · pernyataan ter-integrate dengan du/dx sahaja, asal persamaan element."),
    ("boundary term b<sub>i</sub>", "The external force on node i of the element, positive along +x: an applied load, a reaction, or an internal force that cancels on assembly.", "External force pada node i element, positif dalam arah +x: load yang dikenakan, reaction, atau internal force yang terbatal semasa assembly."),
    ("element stiffness matrix [k]", "k<sub>ij</sub> = ∫(dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx) dx; (EA/L)[1 −1; −1 1] for the linear element.", "k<sub>ij</sub> = ∫(dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx) dx; (EA/L)[1 −1; −1 1] bagi linear element."),
    ("equivalent nodal loads {q}", "q<sub>i</sub> = ∫qN<sub>i</sub> dx: the distributed load shared to the nodes; they add up to the total load.", "q<sub>i</sub> = ∫qN<sub>i</sub> dx: distributed load yang dikongsi ke node; jumlahnya sama dengan jumlah load."),
    ("local and global numbering", "Each element numbers its own nodes 1, 2 (3); the mesh numbers all nodes along the bar.", "Setiap element menomborkan node sendiri 1, 2 (3); mesh menomborkan semua node di sepanjang bar."),
    ("assembly", "Adding each element’s [k] and {r} into the rows and columns of its global dofs: K<sub>IJ</sub> += k<sub>ij</sub>.", "Menambah [k] dan {r} setiap element ke dalam baris dan lajur dof global-nya: K<sub>IJ</sub> += k<sub>ij</sub>."),
    ("global stiffness matrix [K]", "The assembled matrix; singular until at least one displacement is prescribed.", "Matrix yang di-assemble; singular sehingga sekurang-kurangnya satu displacement ditetapkan."),
    ("row–column condensation", "Imposing a known dof: move its column × value to the right-hand side, strike its row and column.", "Mengenakan dof yang diketahui: pindahkan lajurnya × nilai ke sebelah kanan, buang baris dan lajurnya."),
    ("reaction B<sub>1</sub>", "The force from the support on node 1, from the struck row: B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>, with R<sub>1</sub> the known load at node 1 (without B<sub>1</sub>).", "Force daripada support pada node 1, daripada baris yang dibuang: B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>, dengan R<sub>1</sub> load yang diketahui di node 1 (tanpa B<sub>1</sub>)."),
    ("element end forces {b}", "{b} = [k]{u} − {q} of one element; exact end forces for a bar with constant EA.", "{b} = [k]{u} − {q} bagi satu element; end force yang tepat bagi bar dengan EA malar."),
    ("element stress", "σ = E du/dx; constant in a linear element and equal to the exact stress at its midpoint under a uniform load.", "σ = E du/dx; malar dalam linear element dan sama dengan stress tepat pada titik tengahnya di bawah load seragam."),
    ("nodal exactness", "Linear Galerkin bar elements with constant EA give exact nodal displacements for any load.", "Linear Galerkin bar element dengan EA malar memberi nodal displacement yang tepat bagi sebarang load."),
]


def short_notes(A):
    return (
        "<h3>§2 " + B("Shape functions", "Shape function") + "</h3>" + A.eq("g_lin_N", "(2.16)", 0.5) + A.eq("g_quad_N", "(2.20)", 0.42) + A.eq("g_kron", None, 0.42)
        + "<h3>§3 " + B("Weak form", "Weak form") + "</h3>" + A.eq("g_weak", "(2.33)", 0.42)
        + LI([("b<sub>i</sub> = external force on node i along +x (load, reaction; internal forces cancel).", "b<sub>i</sub> = external force pada node i dalam arah +x (load, reaction; internal force terbatal).")])
        + "<h3>§4 [k], {q}</h3>" + A.eq("g_klin", "(2.41a)", 0.45) + A.eq("g_kquad", "(2.41b)", 0.45)
        + LI([("Uniform q: linear {qL/2, qL/2}; quadratic {qL/6, 2qL/3, qL/6}. Triangular q<sub>0</sub>x/L on a linear element: {q<sub>0</sub>L/6, q<sub>0</sub>L/3}.", "q seragam: linear {qL/2, qL/2}; kuadratik {qL/6, 2qL/3, qL/6}. Segi tiga q<sub>0</sub>x/L pada linear element: {q<sub>0</sub>L/6, q<sub>0</sub>L/3}.")])
        + "<h3>§5 " + B("Assembly, support", "Assembly, support") + "</h3>" + A.eq("g_assem", "(2.44b)", 0.42)
        + LI([("Reaction from the struck row: B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>, with R<sub>1</sub> the known load at node 1 (without B<sub>1</sub>).", "Reaction daripada baris yang dibuang: B<sub>1</sub> = K<sub>1j</sub>U<sub>j</sub> − R<sub>1</sub>, dengan R<sub>1</sub> load yang diketahui di node 1 (tanpa B<sub>1</sub>).")])
        + "<h3>§6 Worked Example 2.1</h3>"
        + P("k = 3.2 × 10⁶ kN/m, q<sub>i</sub> = 2.5 kN; U<sub>2</sub> = 5.47, U<sub>3</sub> = 9.38 × 10⁻⁶ m; B<sub>1</sub> = −20 kN; {b}<sup>1</sup> = {−20, 15}, {b}<sup>2</sup> = {−15, 10} kN; EA du/dx = 17.5, 12.5 kN (midpoint values).",
            "k = 3.2 × 10⁶ kN/m, q<sub>i</sub> = 2.5 kN; U<sub>2</sub> = 5.47, U<sub>3</sub> = 9.38 × 10⁻⁶ m; B<sub>1</sub> = −20 kN; {b}<sup>1</sup> = {−20, 15}, {b}<sup>2</sup> = {−15, 10} kN; EA du/dx = 17.5, 12.5 kN (nilai titik tengah).")
    )


EXAMPLES_INTRO = _INTRO11.replace(
    '<tr><td>' + B("Collocation", "Collocation") + '</td>',
    '<tr><td>' + B("Shape functions and [k]", "Shape function dan [k]") + '</td><td>' + B("Node positions and the polynomial; wanted: N<sub>i</sub>, an entry of [k], the nodal loads.", "Kedudukan node dan polynomial; dikehendaki: N<sub>i</sub>, satu entri [k], nodal load.") + '</td><td>' + B("Nodal conditions, collect the u<sub>i</sub>, check δ<sub>ij</sub> and ΣN<sub>i</sub> = 1; integrate (dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx). Trap: loads that do not add up to the total.", "Nodal condition, kumpulkan u<sub>i</sub>, semak δ<sub>ij</sub> dan ΣN<sub>i</sub> = 1; integrate (dN<sub>i</sub>/dx) EA (dN<sub>j</sub>/dx). Perangkap: load yang jumlahnya tidak sama dengan jumlah keseluruhan.") + '</td></tr>'
    + '<tr><td>' + B("Assemble and solve", "Assemble dan selesaikan") + '</td><td>' + B("A bar of two or three elements, supports and loads; wanted: U, reactions, end forces, stresses.", "Bar dua atau tiga element, support dan load; dikehendaki: U, reaction, end force, stress.") + '</td><td>' + B("Connectivity, [K], {R}, strike the supported dofs, solve, struck rows for reactions, {b} = [k]{u} − {q}. Trap: forgetting the q<sub>i</sub> in the reaction.", "Connectivity, [K], {R}, buang dof yang disokong, selesaikan, baris yang dibuang untuk reaction, {b} = [k]{u} − {q}. Perangkap: terlupa q<sub>i</sub> dalam reaction.") + '</td></tr>'
    + '<tr><td>' + B("Collocation", "Collocation") + '</td>', 1)


def examples(A):
    X = []
    # ---- Example 1: shape functions, [k], triangular load ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · Shape functions, stiffness matrix and nodal loads of a linear element", "Contoh 1 · Shape function, stiffness matrix dan nodal load bagi linear element") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> derive N<sub>i</sub>, [k] by integration, {q} for a triangular load</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §2.4–§2.6, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>An aluminium bar element of length 2 m has A = 0.002 m² and E = 70 × 10<sup>6</sup> kN m<sup>−2</sup>. It carries a triangular axial load rising from 0 at node 1 to 12 kN m<sup>−1</sup> at node 2. '
         '(a) From u = a<sub>1</sub> + a<sub>2</sub>x, derive N<sub>1</sub> and N<sub>2</sub> and check them. (b) Derive [k] by integration and evaluate it. (c) Find the equivalent nodal loads and check them.</div>')
    body = (head + q
            + PIC("The element is a spring of stiffness EA/L between its nodes. The load totals ½(12)(2) = 12 kN with its centroid at 2L/3 from node 1, so node 2 should take more than node 1: by the lever rule, two-thirds against one-third.",
                  "Element ini ialah spring dengan stiffness EA/L di antara node-nya. Load berjumlah ½(12)(2) = 12 kN dengan centroid pada 2L/3 dari node 1, jadi node 2 sepatutnya mengambil lebih daripada node 1: mengikut lever rule, dua pertiga berbanding satu pertiga.")
            + PLAN("Nodal conditions → a<sub>1</sub>, a<sub>2</sub> → N<sub>i</sub> → checks → dN<sub>i</sub>/dx → k<sub>ij</sub> → numbers → q<sub>i</sub> by integration → total check.")
            + XSTEP(1, "(a) Shape functions", "(a) Shape function", 5, A.eq("g_lin_nodes") + A.eq("g_lin_coef") + A.eq("g_lin_u") + A.eq("g_lin_N")
                    + CHK("N<sub>1</sub>(0) = 1, N<sub>1</sub>(L) = 0, N<sub>2</sub>(0) = 0, N<sub>2</sub>(L) = 1; N<sub>1</sub> + N<sub>2</sub> = 1."))
            + XSTEP(2, "(b) Stiffness by integration", "(b) Stiffness melalui integration", 5, P("dN<sub>1</sub>/dx = −1/L, dN<sub>2</sub>/dx = 1/L:", "dN<sub>1</sub>/dx = −1/L, dN<sub>2</sub>/dx = 1/L:") + A.eq("y1_k") + A.eq("g_klin"))
            + XSTEP(3, "(c) Equivalent nodal loads", "(c) Equivalent nodal load", 6, A.eq("y1_tri") + A.eq("y1_num")
                    + CHK(B("q<sub>1</sub> + q<sub>2</sub> = 12 kN = total load; the ratio 1 : 2 matches the lever rule.", "q<sub>1</sub> + q<sub>2</sub> = 12 kN = jumlah load; nisbah 1 : 2 sepadan dengan lever rule.")))
            + XSTEP(4, "Result", "Keputusan", 4, ANS("N<sub>1</sub> = (2 − x)/2, N<sub>2</sub> = x/2; [k] = 7.0 × 10<sup>4</sup>[1 −1; −1 1] kN m<sup>−1</sup>; {q} = {4, 8} kN."))
            + INTERP("The consistent loads reproduce both the resultant of the load (12 kN) and its moment about node 1 (12 × 4/3 = 16 kN m = 8 × 2), which is why they equal the lever-rule shares for a linear element. Lumping 6 kN at each node would keep the resultant but move it to the middle: the nodal displacements would then be wrong. For a quadratic element the shares are no longer a simple lever rule; they come only from ∫qN<sub>i</sub> dx.",
                     "Consistent load menghasilkan semula resultant bagi load itu (12 kN) dan moment-nya terhadap node 1 (12 × 4/3 = 16 kN m = 8 × 2), sebab itulah ia sama dengan bahagian lever rule bagi linear element. Jika 6 kN di-lump pada setiap node, resultant kekal tetapi berpindah ke tengah: nodal displacement kemudian akan salah. Bagi quadratic element, bahagiannya bukan lagi lever rule yang mudah; ia datang hanya daripada ∫qN<sub>i</sub> dx.")
            + SCHEME([("Nodal conditions and a<sub>1</sub>, a<sub>2</sub>", "Nodal condition dan a<sub>1</sub>, a<sub>2</sub>", 3), ("N<sub>i</sub> with both checks", "N<sub>i</sub> dengan kedua-dua semakan", 2), ("k<sub>ij</sub> by integration and the numbers", "k<sub>ij</sub> melalui integration dan nombornya", 5),
                      ("q<sub>1</sub>, q<sub>2</sub> by integration", "q<sub>1</sub>, q<sub>2</sub> melalui integration", 6), ("Total and lever-rule checks", "Semakan jumlah dan lever rule", 4)], 20))
    X.append(("y1", "Shape functions, [k] and loads of a linear element", "Shape function, [k] dan load bagi linear element", body))

    # ---- Example 2: stepped bar ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · A stepped bar with two loads", "Contoh 2 · Stepped bar dengan dua load") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> two elements of different area, assemble, condense, solve, reaction, stresses</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §2.7–§2.8, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The steel bar of the figure (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>) is fixed at its left end. Segment 1 is 2 m long with A<sub>1</sub> = 0.002 m², segment 2 is 1 m long with A<sub>2</sub> = 0.001 m². '
         'Loads of 60 kN at the step and 20 kN at the free end act along the bar. Using one linear element per segment, find the nodal displacements, the reaction and the stress in each segment.</div>')
    body = (head + q + A.fig("fig_stepped", "The stepped bar of Example 2.", "Stepped bar bagi Contoh 2.", 480)
            + PIC("Segment 2 carries only the 20 kN at the tip; segment 1 carries both loads, 80 kN, and the wall supplies 80 kN in the opposite direction. The two segments happen to have the same stiffness EA/L, so the step moves four times as much as the tip moves relative to it.",
                  "Segmen 2 hanya membawa 20 kN di hujung; segmen 1 membawa kedua-dua load, 80 kN, dan dinding membekalkan 80 kN dalam arah bertentangan. Kedua-dua segmen kebetulan mempunyai stiffness EA/L yang sama, jadi node pada perubahan keratan bergerak empat kali ganda pergerakan hujung relatif kepada node itu.")
            + PLAN("k<sup>1</sup>, k<sup>2</sup> → [K] and {R} → strike row and column 1 → solve 2 × 2 → B<sub>1</sub> from row 1 → stresses.")
            + XSTEP(1, "Element matrices", "Element matrix", 3, A.eq("y2_k"))
            + XSTEP(2, "Assembly", "Assembly", 5, P("Element 1 joins nodes 1–2, element 2 nodes 2–3; K<sub>22</sub> = k<sup>1</sup> + k<sup>2</sup>. There is no distributed load, so {R} holds only the nodal forces:", "Element 1 menyambung node 1–2, element 2 node 2–3; K<sub>22</sub> = k<sup>1</sup> + k<sup>2</sup>. Tiada distributed load, jadi {R} hanya mengandungi nodal force:") + A.eq("y2_K"))
            + XSTEP(3, "Support and solution", "Support dan penyelesaian", 5, P("U<sub>1</sub> = 0: strike row and column 1.", "U<sub>1</sub> = 0: buang baris dan lajur 1.") + A.eq("y2_red") + CHK(B("Row 2: 10<sup>5</sup>(−2 × 4 + 2 × 5) × 10<sup>−4</sup> = 20 kN ✓", "Baris 2: 10<sup>5</sup>(−2 × 4 + 2 × 5) × 10<sup>−4</sup> = 20 kN ✓")))
            + XSTEP(4, "Reaction", "Reaction", 3, A.eq("y2_B") + CHK("B<sub>1</sub> + 60 + 20 = 0 ✓"))
            + XSTEP(5, "Stresses", "Stress", 4, A.eq("y2_sig")
                    + ANS("U<sub>2</sub> = 0.40 mm, U<sub>3</sub> = 0.50 mm; B<sub>1</sub> = −80 kN; σ<sup>1</sup> = 40 MPa, σ<sup>2</sup> = 20 MPa (tension)."))
            + INTERP("With no distributed load the force is constant in each segment, so one linear element per segment is exact: the answers are those of hand statics, F = 80 and 20 kN. Halving A<sub>2</sub> doubles σ<sup>2</sup> and the stretch of segment 2 but leaves U<sub>2</sub> and the reaction unchanged, since segment 1 still carries 80 kN. Put a node at every change of section and at every point load: the element matrix assumes constant EA and loads only at nodes or spread along the element.",
                     "Tanpa distributed load, force adalah malar dalam setiap segmen, jadi satu linear element setiap segmen adalah tepat: jawapannya sama dengan pengiraan statik secara tangan, F = 80 dan 20 kN. Membahagi dua A<sub>2</sub> menggandakan σ<sup>2</sup> dan pemanjangan segmen 2 tetapi tidak mengubah U<sub>2</sub> dan reaction, kerana segmen 1 masih membawa 80 kN. Letakkan node pada setiap perubahan keratan dan setiap point load: element matrix mengandaikan EA malar dan load hanya pada node atau tersebar di sepanjang element.")
            + SCHEME([("k<sup>1</sup>, k<sup>2</sup>", "k<sup>1</sup>, k<sup>2</sup>", 3), ("[K] with K<sub>22</sub> = k<sup>1</sup> + k<sup>2</sup>, {R}", "[K] dengan K<sub>22</sub> = k<sup>1</sup> + k<sup>2</sup>, {R}", 5), ("Condensation and U<sub>2</sub>, U<sub>3</sub>", "Condensation dan U<sub>2</sub>, U<sub>3</sub>", 5),
                      ("B<sub>1</sub> and the equilibrium check", "B<sub>1</sub> dan semakan equilibrium", 3), ("σ<sup>1</sup>, σ<sup>2</sup>", "σ<sup>1</sup>, σ<sup>2</sup>", 4)], 20))
    X.append(("y2", "A stepped bar with two loads", "Stepped bar dengan dua load", body))

    # ---- Example 3: Worked Example 2.1 ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · The text’s Worked Example 2.1: two linear elements, checked", "Contoh 3 · Worked Example 2.1 dalam teks: dua linear element, disemak") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> distributed and end load, assembly, reaction, end forces, stresses, accuracy</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §2.9.1</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The cantilever bar of the figure (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², L = 5 m, q = 2 kN m<sup>−1</sup>, P = 10 kN) is modelled with two equal linear elements. '
         '(a) Form [k] and {r} of each element. (b) Assemble, impose the support and solve. (c) Find the reaction, the end forces and the stress in each element, and compare with the exact solution.</div>')
    body = (head + q + A.fig("fig_bar_we", "The bar of Example 3 (text Fig. 2.7).", "Bar bagi Contoh 3 (teks Rajah 2.7).", 520)
            + PIC("Total load 10 + 2(5) = 20 kN, all carried by the support. The force falls linearly from 20 kN at the wall to 10 kN at the tip; the exact tip displacement is 9.375 × 10<sup>−6</sup> m (Part 1). Expect the two elements to show a constant force each, between those values.",
                  "Jumlah load 10 + 2(5) = 20 kN, semuanya dibawa oleh support. Force jatuh secara linear dari 20 kN di dinding kepada 10 kN di hujung; tip displacement tepat ialah 9.375 × 10<sup>−6</sup> m (Part 1). Jangkakan dua element menunjukkan force malar masing-masing, di antara nilai tersebut.")
            + PLAN("[k], {q} → {r} with b’s → [K], {R} → strike U<sub>1</sub> → U<sub>2</sub>, U<sub>3</sub> → B<sub>1</sub> → {b} = [k]{u} − {q} → σ → compare.")
            + XSTEP(1, "(a) Element matrices and loads", "(a) Element matrix dan load", 4, A.eq("g_we_k") + A.eq("g_we_r"))
            + XSTEP(2, "(b) Assembly", "(b) Assembly", 4, A.eq("g_we_K"))
            + XSTEP(3, "(b) Support and solution", "(b) Support dan penyelesaian", 4, A.eq("g_we_red") + A.eq("g_we_U") + CHK(B("Row 3: 10<sup>6</sup>(−3.2 × 5.47 + 3.2 × 9.38) × 10<sup>−6</sup> = 12.5 kN ✓", "Baris 3: 10<sup>6</sup>(−3.2 × 5.47 + 3.2 × 9.38) × 10<sup>−6</sup> = 12.5 kN ✓")))
            + XSTEP(4, "(c) Reaction, end forces, stresses", "(c) Reaction, end force, stress", 5, A.eq("g_we_B") + A.eq("g_we_b") + A.eq("g_we_sig")
                    + ANS("U<sub>2</sub> = 5.47 × 10<sup>−6</sup> m, U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m; B<sub>1</sub> = −20 kN; end forces 20, 15, 10 kN; σ = 437.5 and 312.5 kN m<sup>−2</sup>."))
            + XSTEP(5, "(c) Comparison", "(c) Perbandingan", 3, A.fig("fig_we21", "Example 3 against the exact solution.", "Contoh 3 berbanding penyelesaian tepat.", 560)
                    + P("Nodal displacements and end forces equal the exact values; the element stresses equal the exact stress at x = 1.25 and 3.75 m.", "Nodal displacement dan end force sama dengan nilai tepat; stress element sama dengan stress tepat pada x = 1.25 dan 3.75 m."))
            + INTERP("The text quotes the stresses at the element ends as b/A, −500, 375, −375 and 250 kN m<sup>−2</sup>, signed as forces on the nodes; as tension they are 500 and 375 in element 1 and 375 and 250 in element 2, the exact values at those points. E du/dx gives the average over each element instead. Report the design stress from the end forces (or refine the mesh): the wall, where the stress is largest, is exactly where E du/dx of a coarse mesh is most in error.",
                     "Teks memetik stress di hujung element sebagai b/A, −500, 375, −375 dan 250 kN m<sup>−2</sup>, bertanda sebagai force pada node; sebagai tegangan ia ialah 500 dan 375 dalam element 1 serta 375 dan 250 dalam element 2, iaitu nilai tepat pada titik tersebut. E du/dx pula memberi purata setiap element. Laporkan design stress daripada end force (atau perhalusi mesh): dinding, tempat stress paling besar, ialah tempat E du/dx bagi mesh kasar paling tersasar.")
            + SCHEME([("[k] and {r} with the boundary terms", "[k] dan {r} dengan boundary term", 4), ("[K] and {R}", "[K] dan {R}", 4), ("Condensation and solution with a check", "Condensation dan penyelesaian dengan semakan", 4),
                      ("B<sub>1</sub>, {b} of both elements, σ", "B<sub>1</sub>, {b} kedua-dua element, σ", 5), ("Comparison with the exact solution", "Perbandingan dengan penyelesaian tepat", 3)], 20))
    X.append(("y3", "Worked Example 2.1, checked", "Worked Example 2.1, disemak", body))
    return X
