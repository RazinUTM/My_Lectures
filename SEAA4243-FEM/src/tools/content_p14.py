"""Content of Plane Truss and Frame, Part 1 (Week 4): the plane truss. Local and global axes, the bar at an angle,
direction cosines, the transformation matrix [T], [k] = [T]^T[k'][T], assembly by dof numbers, supports, solution,
reactions, member forces and stresses back in local axes, Worked Example 4.1, the method of joints as a statics check.
Text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab),
MSNM 2018, §4.1-§4.2 (book pp. 101-120). Every number is printed by code/fe_truss.py (see src/mj/eqs_truss.py)."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, MORE, QC, SB, MINI, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME
from content_p1 import MCQ
from content_p11 import TEXT1D
from pyrun import course_example


def wfig(A, name, cap_en, cap_ms, width, minw):
    """A.fig with an explicit minimum width on a narrow screen (wider than the default 70 %), so the dof labels stay legible."""
    return A.fig(name, cap_en, cap_ms, width, minw=minw)

PART = {
    "n": 14, "slug": "1d-04-truss", "deck": "deck_b4", "eqs": ["eqs_truss"], "figs": ["figs_truss"],
    "topic": ("Plane Truss and Frame", "Plane Truss and Frame"), "part": "Part 1 of 2 · Truss",
    "title": "Plane Truss and Frame — Part 1",
    "sub": ("The bar element at an angle: local and global axes, direction cosines, the transformation matrix [T] and [k] = [T]<sup>T</sup>[k′][T], "
            "assembly of a plane truss by dof numbers, supports, reactions, and member forces back in local axes, checked by the method of joints.",
            "Bar element pada satu sudut: paksi local dan global, direction cosine, transformation matrix [T] dan [k] = [T]<sup>T</sup>[k′][T], "
            "assembly plane truss mengikut nombor dof, support, reaction, dan member force dalam paksi local, disemak dengan method of joints."),
    "pdf": "pdf/truss-slides.pdf",
    "lab": {"id": "truss", "file": "../labs/truss.html", "name": "Truss Explorer", "inclass": "we41"},
    "after_extra": [("Assignment 2 (released this week; submit in eLearning)", "Assignment 2 (dikeluarkan minggu ini; hantar melalui eLearning)")],
    # optional, layered Explorers around the core one (src/EXPLORER_PLAN.md): untracked, placed in the notes with MORE()
    "more_labs": [
        {"id": "truss-turn", "level": 1, "name": "Projection Explorer", "min": 10, "secs": "§1–§2",
         "blurb": ("Turn one member and move its end: only the projection u′ = u c + v s stretches it. A movement across the member costs nothing.",
                   "Pusingkan satu member dan gerakkan hujungnya: hanya unjuran u′ = u c + v s yang memanjangkannya. Pergerakan yang merentasi member tidak memerlukan force.")},
        {"id": "truss-tkt", "level": 2, "name": "Transformation Explorer", "min": 15, "secs": "§3–§4",
         "blurb": ("[k] = [T]<sup>T</sup>[k′][T] one cell at a time: project, turn into an axial force, resolve back. Then two members at a joint: assembly is a sum.",
                   "[k] = [T]<sup>T</sup>[k′][T] satu cell pada satu masa: unjurkan, tukar kepada axial force, leraikan semula. Kemudian dua member pada satu joint: assembly ialah penjumlahan.")},
        {"id": "truss-stable", "level": 3, "name": "Stability Explorer", "min": 15, "secs": "§4–§6",
         "blurb": ("When can [K] not be solved, or only just? A shallow truss, a panel without its diagonal, and why counting m + r against 2j is not enough.",
                   "Bilakah [K] tidak boleh diselesaikan, atau hampir tidak boleh? Truss cetek, panel tanpa diagonal, dan kenapa mengira m + r berbanding 2j tidak mencukupi.")},
    ],
    "minutes": {"n1": 9, "n2": 11, "n3": 10, "n4": 11, "n5": 10, "n6": 14},
    "target_min": 35,
    "code": "truss",
    "textref": "§4.1–§4.2",
    "text": TEXT1D,
    "covers": ("Week 2 built the bar element along a line. A truss is the same element turned to any angle. One matrix, [T], connects the member’s own axis to the global x and y axes, "
               "so that the bars meeting at a joint can be added; after that, assembly, supports and solution follow the Week 2 steps, with two dofs per node. "
               "The text’s Worked Example 4.1 is solved in full, its member forces are checked by the method of joints, and its misprints are pointed out where you meet them. Assignment 2 is released this week.",
               "Minggu 2 membina bar element di sepanjang satu garis. Truss ialah element yang sama dipusingkan ke sebarang sudut. Satu matrix, [T], menghubungkan paksi member itu sendiri dengan paksi global x dan y, "
               "supaya bar yang bertemu di satu joint boleh dicampurkan; selepas itu, assembly, support dan penyelesaian mengikut langkah Minggu 2, dengan dua dof setiap node. "
               "Worked Example 4.1 dalam teks diselesaikan sepenuhnya, member force-nya disemak dengan method of joints, dan salah cetaknya ditunjukkan di tempat anda menemuinya. Assignment 2 dikeluarkan minggu ini."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 dofs and direction cosines · A2 [k] of one member", "A1 dof dan direction cosine · A2 [k] bagi satu member"),
                ("A3 the assembly map · A4 Worked Example 4.1 by hand", "A3 assembly map · A4 Worked Example 4.1 secara tangan"),
                ("A5 member forces and the method of joints (exit ticket)", "A5 member force dan method of joints (exit ticket)")],
    "recall_title": ("Recall from the bar element", "Ingat semula bar element"),
}

OUTCOMES = [
    ("Describe a plane truss with local and global axes, and number its global dofs as U<sub>2i−1</sub>, U<sub>2i</sub> at node i.",
     "Menghuraikan plane truss dengan paksi local dan global, dan menomborkan dof global-nya sebagai U<sub>2i−1</sub>, U<sub>2i</sub> pada node i."),
    ("Derive the transformation {u′} = [T]{u} and the element matrix [k] = [T]<sup>T</sup>[k′][T] of a bar at any angle, and evaluate them from direction cosines.",
     "Menerbitkan transformation {u′} = [T]{u} dan element matrix [k] = [T]<sup>T</sup>[k′][T] bagi bar pada sebarang sudut, dan menilainya daripada direction cosine."),
    ("Assemble a plane truss by dof numbers, impose pin and roller supports, solve for the displacements and recover the reactions.",
     "Meng-assemble plane truss mengikut nombor dof, mengenakan support pin dan roller, menyelesaikan displacement dan mendapatkan reaction."),
    ("Recover member forces and stresses in local axes, and check them by the method of joints.",
     "Mendapatkan member force dan stress dalam paksi local, dan menyemaknya dengan method of joints."),
]

CANDO = [
    ("Number the dofs of a truss and write the global dofs of any member from its end nodes.", "Menomborkan dof sesebuah truss dan menulis dof global bagi sebarang member daripada node hujungnya."),
    ("Compute c, s of a member from its coordinates and write [T] and [k] in numbers.", "Mengira c, s bagi satu member daripada koordinatnya dan menulis [T] dan [k] dalam nombor."),
    ("Assemble [K] and {R} of a three-member truss, strike the supported dofs and solve.", "Meng-assemble [K] dan {R} bagi truss tiga member, membuang dof yang disokong dan menyelesaikannya."),
    ("Find N and σ of every member from {U}, and check them at a joint by ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0.", "Mencari N dan σ bagi setiap member daripada {U}, dan menyemaknya pada satu joint dengan ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0."),
]


def notes(A):
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("Chapters 2 and 3 placed the elements in a line, so the local axis of every element was the global axis. A truss is a set of bars at different angles (text §4.1–§4.2, Fig. 4.1). "
          "Two things are new: each node now moves in two directions, and each member needs a matrix that turns its own axis into the global one.",
          "Bab 2 dan 3 meletakkan element dalam satu garis, jadi paksi local setiap element ialah paksi global. Truss ialah set bar pada sudut yang berbeza (teks §4.1–§4.2, Rajah 4.1). "
          "Dua perkara baharu: setiap node kini bergerak dalam dua arah, dan setiap member memerlukan satu matrix yang menukar paksinya sendiri kepada paksi global.")
        + A.fig("fig_typical", "A typical plane truss (text Fig. 4.1).", "Plane truss biasa (teks Rajah 4.1).", 520)
        + DEF("Plane truss", "Plane truss",
              "Straight members in one plane, joined at their ends by frictionless pins, with the loads applied at the joints only. Each member then carries an axial force and nothing else: it is the two-node bar element of Week 2.",
              "Member lurus dalam satu satah, disambung di hujungnya oleh pin tanpa geseran, dengan load dikenakan pada joint sahaja. Setiap member kemudian membawa axial force dan tiada yang lain: ia ialah two-node bar element Minggu 2.")
        + H3("Local and global axes", "Paksi local dan global")
        + SB(P("Each member has its own <b>local axis</b> x′, from its node 1 to its node 2. Along x′ the bar element holds unchanged: one dof per node, the axial displacement u′, and [k′] = (EA/L)[1 −1; −1 1]. "
               "But two members meeting at a joint point in different directions, so their local dofs are not the same quantity and cannot be added. A common, <b>global</b> pair of axes x, y is needed, and each node gets two dofs, one along x and one along y.",
               "Setiap member mempunyai <b>paksi local</b> x′ sendiri, dari node 1 ke node 2-nya. Di sepanjang x′ bar element kekal sama: satu dof setiap node, iaitu axial displacement u′, dan [k′] = (EA/L)[1 −1; −1 1]. "
               "Tetapi dua member yang bertemu di satu joint menghala ke arah yang berbeza, jadi dof local kedua-dua member itu bukan kuantiti yang sama dan tidak boleh dicampurkan. Sepasang paksi <b>global</b> x, y yang sepunya diperlukan, dan setiap node mendapat dua dof, satu dalam arah x dan satu dalam arah y."))
        + A.eq("t_overview") + A.eq("t_elemdofs")
        + SB(P("Local quantities carry a prime, as in the text. The element global dofs u<sub>1</sub> … u<sub>4</sub> belong to one element; the assembled global dofs U<sub>1</sub>, U<sub>2</sub>, … belong to the whole truss.",
               "Kuantiti local diberi tanda prime, seperti dalam teks. Dof global element u<sub>1</sub> … u<sub>4</sub> milik satu element; dof global yang di-assemble U<sub>1</sub>, U<sub>2</sub>, … milik seluruh truss."))
        + H3("Numbering the global dofs", "Penomboran dof global")
        + A.eq("t_dofs")
        + SB(P("Node 3 carries U<sub>5</sub> (x) and U<sub>6</sub> (y). A truss of n nodes has 2n dofs, so its [K] is 2n × 2n: 6 × 6 for the three-node truss of Worked Example 4.1.",
               "Node 3 membawa U<sub>5</sub> (x) dan U<sub>6</sub> (y). Truss dengan n node mempunyai 2n dof, jadi [K]-nya 2n × 2n: 6 × 6 bagi truss tiga node dalam Worked Example 4.1."))
        + NOTE("Why a truss member carries axial force only", "Mengapa member truss hanya membawa axial force",
               "A pin transmits no moment, and with no load between its ends a member is held by two forces only, one at each pin. Two forces in equilibrium must act along the line joining them: the member axis. "
               "A load between the joints, or rigid joints, would bend the member; that needs the beam, which the frame adds next week.",
               "Pin tidak memindahkan moment, dan tanpa load di antara hujungnya sesuatu member ditahan oleh dua force sahaja, satu pada setiap pin. Dua force dalam equilibrium mesti bertindak di sepanjang garis yang menyambungkannya: paksi member. "
               "Load di antara joint, atau joint tegar, akan melenturkan member; itu memerlukan beam, yang ditambah oleh frame minggu hadapan.")
        + KP([("Truss member = bar element: axial force only.", "Member truss = bar element: axial force sahaja."),
              ("Local axis x′ along each member (1 dof per node); global x, y for the truss (2 dofs per node).", "Paksi local x′ di sepanjang setiap member (1 dof setiap node); x, y global bagi truss (2 dof setiap node)."),
              ("Node i: U<sub>2i−1</sub> along x, U<sub>2i</sub> along y; n nodes give a 2n × 2n [K].", "Node i: U<sub>2i−1</sub> dalam arah x, U<sub>2i</sub> dalam arah y; n node memberi [K] 2n × 2n.")])
        + QC("q1", "Which global dofs belong to node 4 of a plane truss?", "Dof global yang manakah milik node 4 bagi sesebuah plane truss?",
             [("a", "U<sub>4</sub> and U<sub>5</sub>", "U<sub>4</sub> dan U<sub>5</sub>"), ("b", "U<sub>7</sub> and U<sub>8</sub>", "U<sub>7</sub> dan U<sub>8</sub>"), ("c", "U<sub>8</sub> and U<sub>9</sub>", "U<sub>8</sub> dan U<sub>9</sub>")],
             "b", "Node i carries U<sub>2i−1</sub> (x) and U<sub>2i</sub> (y): for i = 4, U<sub>7</sub> and U<sub>8</sub>.",
             "Node i membawa U<sub>2i−1</sub> (x) dan U<sub>2i</sub> (y): bagi i = 4, U<sub>7</sub> dan U<sub>8</sub>.")
        + QC("q1b", "A plane truss has 6 nodes. How many global dofs does it have before the supports are applied?", "Sebuah plane truss mempunyai 6 node. Berapakah bilangan dof global sebelum support dikenakan?",
             [("a", "6", "6"), ("b", "12", "12"), ("c", "18", "18")],
             "b", "Each node of a plane truss has two dofs, U<sub>2i−1</sub> along x and U<sub>2i</sub> along y: n nodes give 2n = 12 dofs, so [K] is 12 × 12. A pin-jointed member carries no moment, so a node has no rotation dof.",
             "Setiap node plane truss mempunyai dua dof, U<sub>2i−1</sub> dalam arah x dan U<sub>2i</sub> dalam arah y: n node memberi 2n = 12 dof, jadi [K] ialah 12 × 12. Member bersendi pin tidak membawa moment, jadi node tiada dof rotation.")
    )
    S.append(("n1", "Plane structures: local and global axes", "Struktur satah: paksi local dan global", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("Fig. 4.2 shows a bar at an angle β to the global x axis. β is measured anticlockwise from x to the member axis x′, which points from the element’s node 1 to its node 2. "
          "Each node has two element global dofs (u<sub>1</sub>, u<sub>2</sub> at node 1; u<sub>3</sub>, u<sub>4</sub> at node 2) and one local dof along the member (u′<sub>1</sub>, u′<sub>2</sub>).",
          "Rajah 4.2 menunjukkan bar pada sudut β terhadap paksi global x. β diukur lawan arah jam dari x ke paksi member x′, yang menghala dari node 1 element ke node 2-nya. "
          "Setiap node mempunyai dua dof global element (u<sub>1</sub>, u<sub>2</sub> pada node 1; u<sub>3</sub>, u<sub>4</sub> pada node 2) dan satu dof local di sepanjang member (u′<sub>1</sub>, u′<sub>2</sub>).")
        + wfig(A, "fig_incl", "The inclined bar: its dofs, and the projection of a node’s movement on the member (text Fig. 4.2).", "Bar condong: dof-nya, dan unjuran pergerakan node pada member (teks Rajah 4.2).", 640, 480)
        + STEP("1 · Project the global displacements on the member", "1 · Unjurkan displacement global pada member",
               P("Only the part of a node’s movement along the member stretches it. The projection of (u<sub>1</sub>, u<sub>2</sub>) on x′ is", "Hanya bahagian pergerakan node di sepanjang member yang memanjangkannya. Unjuran (u<sub>1</sub>, u<sub>2</sub>) pada x′ ialah")
               + A.eq("t_proj", "(4.1)")
               + P("The part normal to the member turns it slightly as a rigid body (for small displacements) and produces no strain, so it does not appear in u′.",
                   "Bahagian yang normal kepada member memusingkannya sedikit sebagai rigid body (bagi displacement kecil) dan tidak menghasilkan strain, jadi ia tidak muncul dalam u′."))
        + STEP("2 · Write it as a matrix", "2 · Tulis sebagai matrix",
               A.eq("t_Tfull", "(4.2)") + A.eq("t_T", "(4.3)–(4.4)")
               + P("[T] is the <b>bar transformation matrix</b>: 2 × 4, it turns the four element global dofs into the two local ones.",
                   "[T] ialah <b>bar transformation matrix</b>: 2 × 4, ia menukar empat dof global element kepada dua dof local."))
        + H3("Direction cosines from the coordinates", "Direction cosine daripada koordinat")
        + SB(P("No angle is needed in practice: c and s are the direction cosines of the member, from the coordinates of its node 1 (x<sub>1</sub>, y<sub>1</sub>) and node 2 (x<sub>2</sub>, y<sub>2</sub>). They carry their signs automatically, in any quadrant.",
               "Dalam amalan, sudut tidak diperlukan: c dan s ialah direction cosine member itu, daripada koordinat node 1 (x<sub>1</sub>, y<sub>1</sub>) dan node 2 (x<sub>2</sub>, y<sub>2</sub>)-nya. Tandanya terbawa dengan sendiri, dalam sebarang sukuan."))
        + A.eq("t_cs")
        + SB(P("For element 2 of Worked Example 4.1, from node 2 at (4, 0) to node 3 at (0, 5):", "Bagi element 2 dalam Worked Example 4.1, dari node 2 pada (4, 0) ke node 3 pada (0, 5):"))
        + A.eq("t_cs_e2")
        + NOTE("The text rounds the data of element 2", "Teks membundarkan data element 2",
               "The text, and its MATLAB code (§4.4.1), use L<sub>2</sub> = 6.4 m and β<sub>2</sub> = 128.7°; the coordinates give √41 = 6.4031 m and 128.66°. "
               "This rounding, not the element, is why some printed results differ from the exact ones in the third or fourth figure (B<sub>1</sub> = 8.01 kN against 8 kN, for example). "
               "These notes use the text’s data when they reproduce the text and say so; elsewhere they use the coordinates.",
               "Teks, dan kod MATLAB-nya (§4.4.1), menggunakan L<sub>2</sub> = 6.4 m dan β<sub>2</sub> = 128.7°; koordinat memberi √41 = 6.4031 m dan 128.66°. "
               "Pembundaran ini, bukan element, ialah sebab sesetengah keputusan yang dicetak berbeza daripada nilai tepat pada angka ketiga atau keempat (contohnya B<sub>1</sub> = 8.01 kN berbanding 8 kN). "
               "Nota ini menggunakan data teks apabila menghasilkan semula teks dan menyatakannya; di tempat lain nota ini menggunakan koordinat.")
        + OK("Either node order works, if you keep it", "Mana-mana susunan node boleh digunakan, asalkan konsisten",
             "Entering a member from node j to node i adds 180° to β, so c and s change sign and so does [T]. [k] = [T]<sup>T</sup>[k′][T] contains [T] twice and does not change, and neither does the axial force N. "
             "Choose one order per member and use it for β, for c and s, and for the element dofs.",
             "Memasukkan member dari node j ke node i menambah 180° kepada β, jadi c dan s bertukar tanda, begitu juga [T]. [k] = [T]<sup>T</sup>[k′][T] mengandungi [T] dua kali dan tidak berubah, begitu juga axial force N. "
             "Pilih satu susunan bagi setiap member dan gunakannya untuk β, untuk c dan s, dan untuk dof element.")
        + MINI("tr-cs")
        + MORE("truss-turn")
        + KP([("u′<sub>1</sub> = u<sub>1</sub>c + u<sub>2</sub>s, u′<sub>2</sub> = u<sub>3</sub>c + u<sub>4</sub>s: the projection on the member.", "u′<sub>1</sub> = u<sub>1</sub>c + u<sub>2</sub>s, u′<sub>2</sub> = u<sub>3</sub>c + u<sub>4</sub>s: unjuran pada member."),
              ("{u′} = [T]{u}, [T] = [c s 0 0; 0 0 c s].", "{u′} = [T]{u}, [T] = [c s 0 0; 0 0 c s]."),
              ("c = Δx/L, s = Δy/L from node 1 to node 2 of the element.", "c = Δx/L, s = Δy/L dari node 1 ke node 2 element.")])
        + QC("q2", "A member runs from node 1 at (1, 1) m to node 2 at (4, 5) m. What are c and s?", "Satu member bermula dari node 1 pada (1, 1) m ke node 2 pada (4, 5) m. Berapakah c dan s?",
             [("a", "c = 0.6, s = 0.8", "c = 0.6, s = 0.8"), ("b", "c = 0.8, s = 0.6", "c = 0.8, s = 0.6"), ("c", "c = 0.75, s = 1.0", "c = 0.75, s = 1.0")],
             "a", "Δx = 3, Δy = 4, L = 5 m: c = 3/5 = 0.6, s = 4/5 = 0.8. Check: c² + s² = 1.",
             "Δx = 3, Δy = 4, L = 5 m: c = 3/5 = 0.6, s = 4/5 = 0.8. Semak: c² + s² = 1.")
        + QC("q2b", "A member has c = 0.6 and s = 0.8. Its node 2 moves 2 mm along x and 1 mm along y. How far does it move along the member?", "Satu member mempunyai c = 0.6 dan s = 0.8. Node 2-nya bergerak 2 mm dalam arah x dan 1 mm dalam arah y. Berapa jauhkah ia bergerak di sepanjang member?",
             [("a", "2.0 mm", "2.0 mm"), ("b", "2.2 mm", "2.2 mm"), ("c", "3.0 mm", "3.0 mm")],
             "a", "u′<sub>2</sub> = c u<sub>3</sub> + s u<sub>4</sub> = 0.6 × 2 + 0.8 × 1 = 2.0 mm, the second row of [T]. Adding the two movements, 3.0 mm, forgets that only the part along the member counts; 2.2 mm has c and s exchanged.",
             "u′<sub>2</sub> = c u<sub>3</sub> + s u<sub>4</sub> = 0.6 × 2 + 0.8 × 1 = 2.0 mm, iaitu baris kedua [T]. Menjumlahkan dua pergerakan itu, 3.0 mm, terlupa bahawa hanya bahagian di sepanjang member yang dikira; 2.2 mm pula tertukar c dengan s.")
    )
    S.append(("n2", "The bar at an angle: direction cosines and [T]", "Bar pada satu sudut: direction cosine dan [T]", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("Forces transform in the same way. The axial force r′<sub>2</sub> at node 2 has components r′<sub>2</sub> cos β along x and r′<sub>2</sub> sin β along y (Fig. 4.3):",
          "Force ditransformasikan dengan cara yang sama. Axial force r′<sub>2</sub> pada node 2 mempunyai komponen r′<sub>2</sub> cos β dalam arah x dan r′<sub>2</sub> sin β dalam arah y (Rajah 4.3):")
        + A.eq("t_force", "(4.5)")
        + A.fig("fig_rforce", "The local force resolved into global components (text Fig. 4.3).", "Force local dileraikan kepada komponen global (teks Rajah 4.3).", 380)
        + A.eq("t_rT", "(4.6)–(4.7)")
        + SB(P("The 4 × 2 matrix is the transpose of [T]: displacements go from global to local with [T], forces go from local to global with [T]<sup>T</sup>.",
               "Matrix 4 × 2 itu ialah transpose bagi [T]: displacement bergerak dari global ke local dengan [T], force bergerak dari local ke global dengan [T]<sup>T</sup>."))
        + H3("The element matrix in global axes", "Element matrix dalam paksi global")
        + SB(P("Start from the local bar equation of Week 2, put in {u′} = [T]{u}, and multiply both sides by [T]<sup>T</sup> so that the right-hand side becomes the global force {r}:",
               "Mulakan dengan persamaan bar local Minggu 2, masukkan {u′} = [T]{u}, dan darab kedua-dua belah dengan [T]<sup>T</sup> supaya sebelah kanan menjadi force global {r}:"))
        + A.eq("t_derive", "(4.8)–(4.11)") + A.eq("t_k", "(4.12), (4.14)")
        + SB(P("Multiplied out, the 4 × 4 element global stiffness matrix of the bar is", "Apabila didarab, element global stiffness matrix 4 × 4 bagi bar ialah"))
        + A.eq("t_kexp", "(4.13)")
        + H3("Reading [k]", "Membaca [k]")
        + LI([("<b>Symmetric</b>, built of 2 × 2 blocks ± (EA/L)[c² cs; cs s²]: the node-1 block, the node-2 block and the coupling blocks with a minus sign.",
               "<b>Simetri</b>, dibina daripada blok 2 × 2 ± (EA/L)[c² cs; cs s²]: blok node 1, blok node 2 dan blok gandingan dengan tanda negatif."),
              ("<b>Singular, of rank 1</b>: only stretching along the member produces force. A translation of the whole bar, or a small movement normal to it, needs none. A single bar cannot stand alone; triangles and supports make a truss stable.",
               "<b>Singular, dengan rank 1</b>: hanya regangan di sepanjang member menghasilkan force. Translation seluruh bar, atau pergerakan kecil yang normal kepadanya, tidak memerlukan force. Satu bar tidak boleh berdiri sendiri; segi tiga dan support menjadikan truss stabil."),
              ("<b>Special angles</b> give the Week 2 matrix in the right rows and columns:", "<b>Sudut khas</b> memberi matrix Minggu 2 dalam baris dan lajur yang betul:")])
        + A.eq("t_kspec_v")
        + H3("Element 2 of Worked Example 4.1", "Element 2 dalam Worked Example 4.1")
        + A.eq("t_k2num") + A.eq("t_k2row", "(4.23)")
        + CHK(B("The row adds up to zero, 4.89 − 6.10 − 4.89 + 6.10 = 0, and k<sup>2</sup><sub>22</sub> = (EA/L)s² = 7.61 × 10<sup>5</sup> kN m<sup>−1</sup>, as in the text.", "Jumlah baris itu sifar, 4.89 − 6.10 − 4.89 + 6.10 = 0, and k<sup>2</sup><sub>22</sub> = (EA/L)s² = 7.61 × 10<sup>5</sup> kN m<sup>−1</sup>, seperti dalam teks."))
        + NOTE("Misprints in (4.22)–(4.24)", "Salah cetak dalam (4.22)–(4.24)",
               "The product for element 3 in (4.24) is written with [k′<sup>2</sup>]; it should be [k′<sup>3</sup>] (the result, 1.60 × 10<sup>6</sup>, is right). The three equations also write {k} and {T} with braces where matrices [k], [T] are meant.",
               "Hasil darab bagi element 3 dalam (4.24) ditulis dengan [k′<sup>2</sup>]; sepatutnya [k′<sup>3</sup>] (keputusannya, 1.60 × 10<sup>6</sup>, betul). Ketiga-tiga persamaan juga menulis {k} dan {T} dengan kurungan kerinting sedangkan matrix [k], [T] yang dimaksudkan.")
        + MINI("tr-k")
        + TRY("k2")
        + MORE("truss-tkt")
        + KP([("{r} = [T]<sup>T</sup>{r′}; [k] = [T]<sup>T</sup>[k′][T], 4 × 4.", "{r} = [T]<sup>T</sup>{r′}; [k] = [T]<sup>T</sup>[k′][T], 4 × 4."),
              ("[k] = (EA/L)[c², cs, −c², −cs; …]: symmetric, singular, rank 1.", "[k] = (EA/L)[c², cs, −c², −cs; …]: simetri, singular, rank 1."),
              ("β = 0° and 90° give the bar matrix in the x or the y rows only.", "β = 0° dan 90° memberi matrix bar dalam baris x atau baris y sahaja.")])
        + QC("q3", "For a vertical member (β = 90°), which entries of [k] are not zero?", "Bagi member menegak (β = 90°), entri [k] yang manakah tidak sifar?",
             [("a", "k<sub>22</sub>, k<sub>24</sub>, k<sub>42</sub>, k<sub>44</sub>", "k<sub>22</sub>, k<sub>24</sub>, k<sub>42</sub>, k<sub>44</sub>"), ("b", "k<sub>11</sub>, k<sub>13</sub>, k<sub>31</sub>, k<sub>33</sub>", "k<sub>11</sub>, k<sub>13</sub>, k<sub>31</sub>, k<sub>33</sub>"), ("c", "All sixteen", "Kesemua enam belas")],
             "a", "c = 0, s = 1: only the s² terms survive, at the y dofs u<sub>2</sub> and u<sub>4</sub>. Element 3 of Worked Example 4.1, (4.24), has exactly this pattern.",
             "c = 0, s = 1: hanya sebutan s² yang kekal, pada dof y iaitu u<sub>2</sub> dan u<sub>4</sub>. Element 3 dalam Worked Example 4.1, (4.24), mempunyai corak ini.")
        + QC("q3b", "For a member at β = 45°, what is k<sub>11</sub> in units of EA/L?", "Bagi member pada β = 45°, berapakah k<sub>11</sub> dalam unit EA/L?",
             [("a", "0.5", "0.5"), ("b", "0.707", "0.707"), ("c", "1", "1")],
             "a", "k<sub>11</sub> = (EA/L)c² and c = cos 45° = 0.707, so c² = 0.5. At 45° all sixteen entries are ±0.5 EA/L. The value 1 belongs to a horizontal member.",
             "k<sub>11</sub> = (EA/L)c² dan c = cos 45° = 0.707, jadi c² = 0.5. Pada 45°, kesemua enam belas entri ialah ±0.5 EA/L. Nilai 1 ialah bagi member mengufuk.")
    )
    S.append(("n3", "Forces, and the element matrix [k] = [T]ᵀ[k′][T]", "Force, dan element matrix [k] = [T]ᵀ[k′][T]", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("Each element’s dofs u<sub>1</sub> … u<sub>4</sub> are global dofs of the truss with other numbers. The element’s node numbers tell which (Fig. 4.4):",
          "Dof u<sub>1</sub> … u<sub>4</sub> setiap element ialah dof global truss dengan nombor lain. Nombor node element itu menentukan yang mana (Rajah 4.4):")
        + wfig(A, "fig_assem", "Two elements and the assembled truss: local and global numbering (text Fig. 4.4).", "Dua element dan truss yang di-assemble: penomboran local dan global (teks Rajah 4.4).", 680, 520)
        + A.eq("t_dofmap")
        + SB(P("Each k<sub>ab</sub> of the element goes to the row of the global dof of a and the column of the global dof of b. Element 2 runs from node 2 to node 3, so its dofs 1, 2, 3, 4 are the global 3, 4, 5, 6:",
               "Setiap k<sub>ab</sub> element pergi ke baris dof global bagi a dan lajur dof global bagi b. Element 2 bermula dari node 2 ke node 3, jadi dof 1, 2, 3, 4-nya ialah dof global 3, 4, 5, 6:"))
        + A.eq("t_map")
        + SB(P("Adding both elements of Fig. 4.4 into a 6 × 6 matrix gives the assembled [K], with the overlap at node 2; the element forces add in the same way:", "Menambah kedua-dua element dalam Rajah 4.4 ke dalam matrix 6 × 6 memberi [K] yang di-assemble, dengan pertindihan di node 2; force element ditambah dengan cara yang sama:"))
        + A.eq("t_Kasm", "(4.15)") + A.eq("t_Rasm", "(4.16)") + A.eq("t_KUR", "(4.17)–(4.18)")
        + NOTE("Misprint in the correlation list (§4.2.2)", "Salah cetak dalam senarai korelasi (§4.2.2)",
               "The last entry for element 1 reads k<sup>1</sup><sub>14</sub> → K<sub>44</sub>; it should be k<sup>1</sup><sub>44</sub> → K<sub>44</sub>.",
               "Entri terakhir bagi element 1 tertulis k<sup>1</sup><sub>14</sub> → K<sub>44</sub>; sepatutnya k<sup>1</sup><sub>44</sub> → K<sub>44</sub>.")
        + H3("Worked Example 4.1 as a map", "Worked Example 4.1 sebagai peta")
        + SB(P("The truss of Worked Example 4.1 has three elements: 1 (1 → 2), 2 (2 → 3) and 3 (1 → 3). Each fills the rows and columns of its own four dofs; where two elements share a dof pair their entries add:",
               "Truss dalam Worked Example 4.1 mempunyai tiga element: 1 (1 → 2), 2 (2 → 3) dan 3 (1 → 3). Setiap satu mengisi baris dan lajur empat dof-nya sendiri; apabila dua element berkongsi pasangan dof, entrinya ditambah:"))
        + A.fig("fig_Kmap", "[K] of Worked Example 4.1, each cell coloured by the element(s) that fill it.", "[K] bagi Worked Example 4.1, setiap sel diwarnakan mengikut element yang mengisinya.", 420)
        + SB(P("K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub> = (20 + 4.89) × 10<sup>5</sup> = 24.9 × 10<sup>5</sup> and K<sub>66</sub> = k<sup>2</sup><sub>44</sub> + k<sup>3</sup><sub>44</sub> = (7.61 + 16) × 10<sup>5</sup> = 23.6 × 10<sup>5</sup> kN m<sup>−1</sup>.",
               "K<sub>33</sub> = k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub> = (20 + 4.89) × 10<sup>5</sup> = 24.9 × 10<sup>5</sup> dan K<sub>66</sub> = k<sup>2</sup><sub>44</sub> + k<sup>3</sup><sub>44</sub> = (7.61 + 16) × 10<sup>5</sup> = 23.6 × 10<sup>5</sup> kN m<sup>−1</sup>."))
        + H3("Supports and joint loads", "Support dan joint load")
        + A.eq("t_supp")
        + SB(P("A pin fixes both dofs of its node; a roller fixes only the dof normal to its surface. In Worked Example 4.1 node 1 is pinned (U<sub>1</sub> = U<sub>2</sub> = 0) and node 3 rolls against a vertical wall, which stops x only (U<sub>5</sub> = 0; U<sub>6</sub> is free). "
               "A joint load goes straight into {R} at the dof of its direction, with the sign of the global axis: 10 kN down at node 2 is R<sub>4</sub> = −10 kN. At a restrained dof {R} holds the unknown reaction B. "
               "The supports are then imposed by striking rows and columns, exactly as in Week 2.",
               "Pin menetapkan kedua-dua dof node-nya; roller menetapkan hanya dof yang normal kepada permukaannya. Dalam Worked Example 4.1 node 1 di-pin (U<sub>1</sub> = U<sub>2</sub> = 0) dan node 3 bergolek pada dinding menegak, yang menahan arah x sahaja (U<sub>5</sub> = 0; U<sub>6</sub> bebas). "
               "Joint load dimasukkan terus ke dalam {R} pada dof arahnya, dengan tanda paksi global: 10 kN ke bawah di node 2 ialah R<sub>4</sub> = −10 kN. Pada dof yang ditahan, {R} mengandungi reaction B yang tidak diketahui. "
               "Support kemudian dikenakan dengan membuang baris dan lajur, sama seperti Minggu 2."))
        + OK("Count before you solve", "Kira sebelum menyelesaikan",
             "With m members, r restrained dofs and n nodes: m + r = 2n for a statically determinate truss (Worked Example 4.1: 3 + 3 = 6). With m + r &lt; 2n the truss is a mechanism and the reduced [K] is singular; with m + r &gt; 2n it is indeterminate, which the finite element method solves just as easily.",
             "Dengan m member, r dof yang ditahan dan n node: m + r = 2n bagi truss statically determinate (Worked Example 4.1: 3 + 3 = 6). Dengan m + r &lt; 2n truss itu ialah mechanism dan reduced [K] adalah singular; dengan m + r &gt; 2n ia indeterminate, yang dapat diselesaikan oleh finite element method dengan sama mudahnya.")
        + MINI("tr-map")
        + TRY("assem")
        + KP([("Member i → j: dofs {2i − 1, 2i, 2j − 1, 2j}; k<sub>ab</sub> → K at (dof of a, dof of b).", "Member i → j: dof {2i − 1, 2i, 2j − 1, 2j}; k<sub>ab</sub> → K pada (dof bagi a, dof bagi b)."),
              ("Pin: two dofs fixed. Roller: the dof normal to its surface fixed.", "Pin: dua dof ditetapkan. Roller: dof yang normal kepada permukaannya ditetapkan."),
              ("Joint loads straight into {R}; reactions B at the restrained dofs.", "Joint load terus ke dalam {R}; reaction B pada dof yang ditahan.")])
        + QC("q4", "An element runs from node 2 to node 4. Where does its k<sub>31</sub> go in [K]?", "Satu element bermula dari node 2 ke node 4. Ke manakah k<sub>31</sub>-nya pergi dalam [K]?",
             [("a", "K<sub>31</sub>", "K<sub>31</sub>"), ("b", "K<sub>73</sub>", "K<sub>73</sub>"), ("c", "K<sub>53</sub>", "K<sub>53</sub>")],
             "b", "Its dofs are {3, 4, 7, 8}: local 3 → global 7 (row), local 1 → global 3 (column), so K<sub>73</sub>.",
             "Dof-nya ialah {3, 4, 7, 8}: local 3 → global 7 (baris), local 1 → global 3 (lajur), jadi K<sub>73</sub>.")
        + QC("q4b", "A plane truss has 5 nodes, a pin at one node and a roller at another. How large is the reduced system?", "Sebuah plane truss mempunyai 5 node, satu pin pada satu node dan satu roller pada node lain. Berapakah saiz reduced system?",
             [("a", "5 × 5", "5 × 5"), ("b", "7 × 7", "7 × 7"), ("c", "10 × 10", "10 × 10")],
             "b", "Five nodes give 10 dofs. The pin holds two of them and the roller one, so three rows and columns are struck out: 10 − 3 = 7 unknown displacements.",
             "Lima node memberi 10 dof. Pin menahan dua daripadanya dan roller satu, jadi tiga baris dan lajur dibuang: 10 − 3 = 7 displacement yang tidak diketahui.")
    )
    S.append(("n4", "Assembly by dof numbers, supports and loads", "Assembly mengikut nombor dof, support dan load", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("Worked Example 4.1 asks for the displacements, the reactions and the member forces of the truss of Fig. 4.5. All members have A = 0.04 m² and E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>; the data of element 2 are the text’s rounded values.",
          "Worked Example 4.1 meminta displacement, reaction dan member force bagi truss dalam Rajah 4.5. Semua member mempunyai A = 0.04 m² dan E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>; data element 2 ialah nilai yang dibundarkan dalam teks.")
        + A.fig("fig_we41", "Worked Example 4.1: (a) the truss, (b) elements and global dofs (text Fig. 4.5).", "Worked Example 4.1: (a) truss, (b) element dan dof global (teks Rajah 4.5).", 620)
        + A.eq("t_we_data")
        + STEP("Local and global element matrices", "Element matrix local dan global",
               A.eq("t_we_kl", "(4.19)–(4.21)") + A.eq("t_we_k13", "(4.22), (4.24)") + A.eq("t_we_k2", "(4.23)"))
        + STEP("Assemble", "Assemble",
               P("Element 1 fills dofs 1–4, element 2 dofs 3–6 and element 3 dofs 1, 2, 5, 6 (Fig. 4.4 and the map of §4). The joint load is placed directly in {R}:", "Element 1 mengisi dof 1–4, element 2 dof 3–6 dan element 3 dof 1, 2, 5, 6 (Rajah 4.4 dan peta dalam §4). Joint load diletakkan terus dalam {R}:")
               + A.eq("t_we_K", "(4.25)") + A.eq("t_we_R", "(4.26)–(4.27)"))
        + STEP("Supports and solution", "Support dan penyelesaian",
               P("U<sub>1</sub> = U<sub>2</sub> = U<sub>5</sub> = 0: strike rows and columns 1, 2 and 5, which leaves three equations in U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>:", "U<sub>1</sub> = U<sub>2</sub> = U<sub>5</sub> = 0: buang baris dan lajur 1, 2 dan 5, yang meninggalkan tiga persamaan dalam U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>:")
               + A.eq("t_we_red", "(4.28)") + A.eq("t_we_U", "(4.29)")
               + CHK(B("Row 4 of [K]{U}: 10<sup>5</sup>[−6.10(−4.01) + 7.61(−22.6) − 7.61(−6.25)] × 10<sup>−6</sup> = −10.0 kN = R<sub>4</sub> ✓", "Baris 4 bagi [K]{U}: 10<sup>5</sup>[−6.10(−4.01) + 7.61(−22.6) − 7.61(−6.25)] × 10<sup>−6</sup> = −10.0 kN = R<sub>4</sub> ✓")))
        + STEP("Reactions", "Reaction",
               P("The struck rows, evaluated with the solved {U}, give the reactions (the loads at those dofs are zero):", "Baris yang dibuang, dinilai dengan {U} yang telah diselesaikan, memberi reaction (load pada dof tersebut sifar):")
               + A.eq("t_we_B1") + A.eq("t_we_B", "(4.30)–(4.31)")
               + CHK("ΣF<sub>x</sub>: B<sub>1</sub> + B<sub>5</sub> = 0 ✓; ΣF<sub>y</sub>: B<sub>2</sub> − 10 = 0 ✓."))
        + SB(P("The text prints B<sub>1</sub> = 8 and B<sub>5</sub> = −8; with its own data they are ±8.01 kN. Moments about node 1 of the real geometry give 5|B<sub>5</sub>| = 10 × 4, so |B<sub>5</sub>| = 8 kN exactly: the 0.01 kN comes only from rounding β<sub>2</sub>, because with β<sub>2</sub> = 128.7° node 3 is not quite at (0, 5).",
               "Teks mencetak B<sub>1</sub> = 8 dan B<sub>5</sub> = −8; dengan datanya sendiri nilainya ±8.01 kN. Moment terhadap node 1 bagi geometri sebenar memberi 5|B<sub>5</sub>| = 10 × 4, jadi |B<sub>5</sub>| = 8 kN tepat: 0.01 kN itu datang hanya daripada pembundaran β<sub>2</sub>, kerana dengan β<sub>2</sub> = 128.7° node 3 tidak betul-betul berada pada (0, 5)."))
        + MINI("tr-solve")
        + TRY("we41")
        + KP([("Worked Example 4.1: [K] 6 × 6 with K<sub>33</sub> = 24.9, K<sub>66</sub> = 23.6 (× 10<sup>5</sup>); R<sub>4</sub> = −10 kN.", "Worked Example 4.1: [K] 6 × 6 dengan K<sub>33</sub> = 24.9, K<sub>66</sub> = 23.6 (× 10<sup>5</sup>); R<sub>4</sub> = −10 kN."),
              ("U<sub>3</sub> = −4.01 × 10<sup>−6</sup>, U<sub>4</sub> = −2.26 × 10<sup>−5</sup>, U<sub>6</sub> = −6.25 × 10<sup>−6</sup> m.", "U<sub>3</sub> = −4.01 × 10<sup>−6</sup>, U<sub>4</sub> = −2.26 × 10<sup>−5</sup>, U<sub>6</sub> = −6.25 × 10<sup>−6</sup> m."),
              ("B<sub>1</sub> = 8.01, B<sub>2</sub> = 10, B<sub>5</sub> = −8.01 kN (exactly 8, 10, −8 with exact geometry).", "B<sub>1</sub> = 8.01, B<sub>2</sub> = 10, B<sub>5</sub> = −8.01 kN (tepat 8, 10, −8 dengan geometri tepat).")])
        + QC("q5", "In Worked Example 4.1, which entry of {R} carries the 10 kN load?", "Dalam Worked Example 4.1, entri {R} yang manakah membawa load 10 kN?",
             [("a", "R<sub>3</sub> = −10", "R<sub>3</sub> = −10"), ("b", "R<sub>4</sub> = −10", "R<sub>4</sub> = −10"), ("c", "R<sub>6</sub> = −10", "R<sub>6</sub> = −10")],
             "b", "The load acts at node 2 along −y; the y dof of node 2 is U<sub>2×2</sub> = U<sub>4</sub>, so R<sub>4</sub> = −10 kN.",
             "Load bertindak pada node 2 dalam arah −y; dof y bagi node 2 ialah U<sub>2×2</sub> = U<sub>4</sub>, jadi R<sub>4</sub> = −10 kN.")
        + QC("q5b", "In Worked Example 4.1, which dofs are struck out before solving?", "Dalam Worked Example 4.1, dof manakah yang dibuang sebelum penyelesaian?",
             [("a", "U<sub>1</sub>, U<sub>2</sub> and U<sub>5</sub>", "U<sub>1</sub>, U<sub>2</sub> dan U<sub>5</sub>"), ("b", "U<sub>1</sub>, U<sub>2</sub> and U<sub>6</sub>", "U<sub>1</sub>, U<sub>2</sub> dan U<sub>6</sub>"), ("c", "U<sub>3</sub>, U<sub>4</sub> and U<sub>6</sub>", "U<sub>3</sub>, U<sub>4</sub> dan U<sub>6</sub>")],
             "a", "Node 1 is pinned, so U<sub>1</sub> = U<sub>2</sub> = 0, and the roller at node 3 holds the x-direction, U<sub>5</sub> = 0. The unknowns left are U<sub>3</sub>, U<sub>4</sub> and U<sub>6</sub>: node 3 is free to move along y.",
             "Node 1 ialah pin, jadi U<sub>1</sub> = U<sub>2</sub> = 0, dan roller pada node 3 menahan arah x, U<sub>5</sub> = 0. Unknown yang tinggal ialah U<sub>3</sub>, U<sub>4</sub> dan U<sub>6</sub>: node 3 bebas bergerak dalam arah y.")
    )
    S.append(("n5", "Worked Example 4.1: assembled, solved, reactions", "Worked Example 4.1: assembly, penyelesaian, reaction", body))

    # ---- n6 --------------------------------------------------------------
    body = (
        P("{U} is not yet what the designer needs: that is the force and the stress in each member. Each member takes its four dofs from {U}, turns them into its axis with [T], and uses its local equation, (4.3) and (4.9):",
          "{U} belum lagi apa yang diperlukan oleh pereka bentuk; yang diperlukan ialah force dan stress dalam setiap member. Setiap member mengambil empat dof-nya daripada {U}, menukarnya ke paksinya dengan [T], dan menggunakan persamaan local-nya, (4.3) dan (4.9):")
        + A.eq("t_back") + A.eq("t_N")
        + STEP("Element dofs from {U}", "Dof element daripada {U}", A.eq("t_we_u", "(4.32)"))
        + STEP("Element 1 (β = 0°)", "Element 1 (β = 0°)", A.eq("t_we_e1", "(4.33)–(4.34)"))
        + STEP("Element 2 (β = 128.7°)", "Element 2 (β = 128.7°)", A.eq("t_we_e2u", "(4.35)") + A.eq("t_we_e2b", "(4.36)")
               + NOTE("Misprint in (4.35)", "Salah cetak dalam (4.35)",
                      "The text prints u′<sub>1</sub> = −1.51 × 10<sup>5</sup>; it is −1.51 × 10<sup>−5</sup> m: cU<sub>3</sub> + sU<sub>4</sub> = −0.6252(−4.01 × 10<sup>−6</sup>) + 0.7804(−2.26 × 10<sup>−5</sup>). (4.36) repeats the misprint, but its result, −12.8 kN, is obtained only with the negative exponent. Its −4.9 × 10<sup>−6</sup> is −4.88 × 10<sup>−6</sup> m rounded.",
                      "Teks mencetak u′<sub>1</sub> = −1.51 × 10<sup>5</sup>; nilainya −1.51 × 10<sup>−5</sup> m: cU<sub>3</sub> + sU<sub>4</sub> = −0.6252(−4.01 × 10<sup>−6</sup>) + 0.7804(−2.26 × 10<sup>−5</sup>). (4.36) mengulangi salah cetak itu, tetapi keputusannya, −12.8 kN, hanya diperoleh dengan eksponen negatif. −4.9 × 10<sup>−6</sup> dalam teks ialah −4.88 × 10<sup>−6</sup> m yang dibundarkan."))
        + STEP("Element 3 (β = 90°)", "Element 3 (β = 90°)", A.eq("t_we_e3", "(4.37)–(4.38)"))
        + STEP("Stresses", "Stress", A.eq("t_we_sig", "(4.39)–(4.41)")
               + NOTE("Reading the pair {b′}, and the misprint in (4.40)", "Membaca pasangan {b′}, dan salah cetak dalam (4.40)",
                      "{b′} holds the forces on the two ends of the member along +x′. {8, −8} for element 1 pushes both ends inwards: compression. {−12.8, 12.8} for element 2 pulls them outwards: tension. "
                      "So N = b′<sub>2</sub>, positive in tension. (4.40) prints σ<sup>2</sup> = 320.2 kN m<sup>−2</sup>; the text’s own data give 320.3 (320.2 is the exact-geometry value). Table 4.1, titled “local dofs”, actually lists the global dofs U<sub>1</sub> … U<sub>6</sub>.",
                      "{b′} mengandungi force pada dua hujung member dalam arah +x′. {8, −8} bagi element 1 menolak kedua-dua hujung ke dalam: compression. {−12.8, 12.8} bagi element 2 menarik kedua-duanya ke luar: tension. "
                      "Jadi N = b′<sub>2</sub>, positif dalam tension. (4.40) mencetak σ<sup>2</sup> = 320.2 kN m<sup>−2</sup>; data teks sendiri memberi 320.3 (320.2 ialah nilai geometri tepat). Jadual 4.1, bertajuk “local dofs”, sebenarnya menyenaraikan dof global U<sub>1</sub> … U<sub>6</sub>."))
        + A.fig("fig_we41_def", "Worked Example 4.1 solved: deformed shape and member forces (text Fig. 4.6).", "Worked Example 4.1 diselesaikan: bentuk terubah dan member force (teks Rajah 4.6).", 400)
        + H3("A statics check: the method of joints", "Semakan statik: method of joints")
        + SB(P("The truss is statically determinate (m + r = 2n), so equilibrium alone gives the member forces, with no E and no A. Draw each member force as tension, pulling the joint towards the far end, and write ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0 at a joint with two unknowns, joint 2:",
               "Truss ini statically determinate (m + r = 2n), jadi equilibrium sahaja memberi member force, tanpa E dan tanpa A. Lukis setiap member force sebagai tension, menarik joint ke arah hujung yang jauh, dan tulis ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0 pada joint dengan dua unknown, iaitu joint 2:"))
        + A.fig("fig_joint2", "Joint 2: free body and the closed force polygon.", "Joint 2: free body dan force polygon yang tertutup.", 600)
        + A.eq("t_joint2") + A.eq("t_joint31")
        + SB(P("With the text’s rounded β<sub>2</sub> the finite element forces differ from these by 0.14% (N<sub>1</sub>) and 0.06% (N<sub>2</sub>). With the exact coordinates the finite element answer equals the method of joints to round-off:",
               "Dengan β<sub>2</sub> yang dibundarkan dalam teks, force finite element berbeza daripada nilai ini sebanyak 0.14% (N<sub>1</sub>) dan 0.06% (N<sub>2</sub>). Dengan koordinat tepat, jawapan finite element sama dengan method of joints hingga round-off:"))
        + A.eq("t_exact")
        + OK("Why one element per member is exact", "Mengapa satu element setiap member adalah tepat",
             "With loads at the joints only, the force in each member is constant and its axial displacement is linear: exactly the two-node element’s shape. So the truss needs no mesh refinement, unlike the bar of Week 2 under a distributed load. "
             "The displacements are exact too: U<sub>4</sub> = −2.2576 × 10<sup>−5</sup> m by finite elements equals the virtual-work value.",
             "Dengan load pada joint sahaja, force dalam setiap member adalah malar dan axial displacement-nya linear: tepat bentuk two-node element. Jadi truss tidak memerlukan mesh refinement, tidak seperti bar Minggu 2 di bawah distributed load. "
             "Displacement juga tepat: U<sub>4</sub> = −2.2576 × 10<sup>−5</sup> m daripada finite element sama dengan nilai virtual work.")
        + SB(P("<b>Assignment 2</b> is released this week: a plane truss solved by hand through the steps of §4–§6. The text’s §4.5 Exercises 1–3 (Figs. 4.12–4.14) are practice of the same kind. "
               "The text’s MATLAB code (§4.4.1) and this course’s <code>fe_truss.py</code> (Explorer tab) do every step; use them to check your matrices and numbers.",
               "<b>Assignment 2</b> dikeluarkan minggu ini: plane truss yang diselesaikan secara tangan melalui langkah §4–§6. §4.5 Exercises 1–3 dalam teks (Rajah 4.12–4.14) ialah latihan jenis yang sama. "
               "Kod MATLAB dalam teks (§4.4.1) dan <code>fe_truss.py</code> kursus ini (tab Explorer) melakukan setiap langkah; gunakannya untuk menyemak matrix dan nombor anda."))
        + MINI("tr-forces")
        + TRY("joints")
        + MORE("truss-stable")
        + KP([("{u′} = [T]{u}, {b′} = [k′]{u′}; N = b′<sub>2</sub> (tension +), σ = N/A.", "{u′} = [T]{u}, {b′} = [k′]{u′}; N = b′<sub>2</sub> (tension +), σ = N/A."),
              ("Worked Example 4.1: N = −8.01 (C), +12.81 (T), −10 (C) kN; σ = 200.3, 320.3, 250 kN m<sup>−2</sup>.", "Worked Example 4.1: N = −8.01 (C), +12.81 (T), −10 (C) kN; σ = 200.3, 320.3, 250 kN m<sup>−2</sup>."),
              ("Check by the method of joints; with joint loads one element per member is exact.", "Semak dengan method of joints; dengan joint load satu element setiap member adalah tepat.")])
        + QC("q6", "Element 2 has {b′} = {−12.8, 12.8} kN. The member is", "Element 2 mempunyai {b′} = {−12.8, 12.8} kN. Member itu",
             [("a", "in tension, N = 12.8 kN", "dalam tension, N = 12.8 kN"), ("b", "in compression, N = −12.8 kN", "dalam compression, N = −12.8 kN"), ("c", "unloaded: the two forces cancel", "tidak dibebani: dua force itu saling membatalkan")],
             "a", "b′<sub>1</sub> acts at node 1 along −x′ and b′<sub>2</sub> at node 2 along +x′: both pull outwards, so the member is stretched. N = b′<sub>2</sub> = +12.8 kN. The two end forces always cancel; that is the member’s equilibrium, not zero force.",
             "b′<sub>1</sub> bertindak pada node 1 dalam arah −x′ dan b′<sub>2</sub> pada node 2 dalam arah +x′: kedua-duanya menarik ke luar, jadi member itu diregangkan. N = b′<sub>2</sub> = +12.8 kN. Dua end force sentiasa saling membatalkan; itu ialah equilibrium member, bukan force sifar.")
        + QC("q6b", "At joint 2 of Worked Example 4.1, which member carries the vertical 10 kN load?", "Di joint 2 dalam Worked Example 4.1, member manakah yang membawa load menegak 10 kN?",
             [("a", "Member 1, the horizontal one", "Member 1, yang mengufuk"), ("b", "Member 2, the inclined one", "Member 2, yang condong"), ("c", "Member 3, the vertical one", "Member 3, yang menegak")],
             "b", "Only members 1 and 2 meet at joint 2, and a horizontal member has no vertical component. So ΣF<sub>y</sub> = 0 gives (5/√41)N<sub>2</sub> = 10 and N<sub>2</sub> = +12.81 kN, tension. Member 3 does not reach joint 2.",
             "Hanya member 1 dan 2 bertemu di joint 2, dan member mengufuk tiada komponen menegak. Jadi ΣF<sub>y</sub> = 0 memberi (5/√41)N<sub>2</sub> = 10 dan N<sub>2</sub> = +12.81 kN, tension. Member 3 tidak sampai ke joint 2.")
    )
    S.append(("n6", "Back to the members: forces, stresses and a statics check", "Kembali kepada member: force, stress dan semakan statik", body))
    return S


RECALL = [
    QC("r1", "Recall · a linear bar element has EA = 8 × 10<sup>6</sup> kN and L = 4 m. Its k<sub>11</sub> is", "Ingat semula · satu linear bar element mempunyai EA = 8 × 10<sup>6</sup> kN dan L = 4 m. k<sub>11</sub>-nya ialah",
       [("a", "2 × 10<sup>6</sup> kN m<sup>−1</sup>", "2 × 10<sup>6</sup> kN m<sup>−1</sup>"), ("b", "3.2 × 10<sup>7</sup> kN m<sup>−1</sup>", "3.2 × 10<sup>7</sup> kN m<sup>−1</sup>"), ("c", "5 × 10<sup>−7</sup> kN m<sup>−1</sup>", "5 × 10<sup>−7</sup> kN m<sup>−1</sup>")],
       "a", "[k] = (EA/L)[1 −1; −1 1], so k<sub>11</sub> = 8 × 10<sup>6</sup>/4 = 2 × 10<sup>6</sup> kN m<sup>−1</sup>. It is [k′] of element 1 in Worked Example 4.1, (4.19).",
       "[k] = (EA/L)[1 −1; −1 1], jadi k<sub>11</sub> = 8 × 10<sup>6</sup>/4 = 2 × 10<sup>6</sup> kN m<sup>−1</sup>. Ia ialah [k′] bagi element 1 dalam Worked Example 4.1, (4.19)."),
    QC("r2", "Recall · after the reduced system is solved, the reaction at a supported dof comes from", "Ingat semula · selepas reduced system diselesaikan, reaction pada dof yang disokong datang daripada",
       [("a", "the struck row: B = K<sub>ij</sub>U<sub>j</sub> − R<sub>i</sub>", "baris yang dibuang: B = K<sub>ij</sub>U<sub>j</sub> − R<sub>i</sub>"), ("b", "EA du/dx in the element next to it", "EA du/dx dalam element di sebelahnya"), ("c", "the reduced system itself", "reduced system itu sendiri")],
       "a", "The struck row is the equilibrium of that dof. It was set aside because U was known there, and it gives the reaction once the free U are known. In a truss there is one struck row per restrained dof.",
       "Baris yang dibuang ialah equilibrium dof tersebut. Ia diketepikan kerana U diketahui di situ, dan ia memberi reaction sebaik sahaja U yang bebas diketahui. Dalam truss terdapat satu baris yang dibuang bagi setiap dof yang ditahan."),
]

QUICK = [
    MCQ("a1", "The bar transformation matrix [T] maps", "Bar transformation matrix [T] memetakan",
        [("a", "the four element global dofs {u} to the two local dofs {u′}", "empat dof global element {u} kepada dua dof local {u′}"), ("b", "the two local dofs to the four global dofs", "dua dof local kepada empat dof global"), ("c", "[k′] directly to [K]", "[k′] terus kepada [K]")], "a",
        "{u′} = [T]{u}, (4.3); [T] is 2 × 4. The reverse direction, for forces, uses [T]<sup>T</sup>: {r} = [T]<sup>T</sup>{r′}.",
        "{u′} = [T]{u}, (4.3); [T] ialah 2 × 4. Arah sebaliknya, bagi force, menggunakan [T]<sup>T</sup>: {r} = [T]<sup>T</sup>{r′}."),
    MCQ("a2", "A horizontal member (β = 0°) joins node 3 to node 5. In which global rows does its [k] have non-zero entries?", "Satu member mendatar (β = 0°) menyambung node 3 ke node 5. Dalam baris global yang manakah [k]-nya mempunyai entri bukan sifar?",
        [("a", "5, 6, 9 and 10", "5, 6, 9 dan 10"), ("b", "5 and 9 only", "5 dan 9 sahaja"), ("c", "3 and 5 only", "3 dan 5 sahaja")], "b",
        "With s = 0 only the c² terms remain, at the x dofs of its nodes: U<sub>2(3)−1</sub> = U<sub>5</sub> and U<sub>2(5)−1</sub> = U<sub>9</sub>.",
        "Dengan s = 0 hanya sebutan c² kekal, pada dof x bagi node-nya: U<sub>2(3)−1</sub> = U<sub>5</sub> dan U<sub>2(5)−1</sub> = U<sub>9</sub>."),
    MCQ("a3", "Why is the 4 × 4 element global [k] of a bar singular?", "Mengapakah [k] global element 4 × 4 bagi bar adalah singular?",
        [("a", "Only stretching along the member produces force; a translation or a small movement normal to it needs none", "Hanya regangan di sepanjang member menghasilkan force; translation atau pergerakan kecil yang normal kepadanya tidak memerlukan force"), ("b", "Because of rounding in c and s", "Kerana pembundaran dalam c dan s"), ("c", "Because c² + s² = 1", "Kerana c² + s² = 1")], "a",
        "[k] has rank 1: three independent movements (two translations and a small rotation) cost no energy. Supports and triangulation remove them from the assembled truss.",
        "[k] mempunyai rank 1: tiga pergerakan bebas (dua translation dan satu putaran kecil) tidak memerlukan tenaga. Support dan triangulation menyingkirkannya daripada truss yang di-assemble."),
    MCQ("a4", "A roller on a horizontal floor supports node 4. Which dof is restrained?", "Satu roller di atas lantai mendatar menyokong node 4. Dof yang manakah ditahan?",
        [("a", "U<sub>7</sub>", "U<sub>7</sub>"), ("b", "U<sub>8</sub>", "U<sub>8</sub>"), ("c", "U<sub>7</sub> and U<sub>8</sub>", "U<sub>7</sub> dan U<sub>8</sub>")], "b",
        "A roller stops the movement normal to its surface: on a floor, the vertical one, U<sub>2(4)</sub> = U<sub>8</sub>. A pin would stop both.",
        "Roller menahan pergerakan yang normal kepada permukaannya: di atas lantai, pergerakan menegak, U<sub>2(4)</sub> = U<sub>8</sub>. Pin akan menahan kedua-duanya."),
    MCQ("a5", "A truss carries loads at its joints only. With one two-node element per member, the member forces are", "Sesebuah truss membawa load pada joint-nya sahaja. Dengan satu two-node element bagi setiap member, member force-nya",
        [("a", "exact", "tepat"), ("b", "exact only at the member midpoints", "tepat hanya pada titik tengah member"), ("c", "approximate, improving with more elements per member", "anggaran, bertambah baik dengan lebih banyak element setiap member")], "a",
        "With joint loads the axial force is constant in each member and u is linear along it, which is the two-node element’s own shape: forces and displacements are exact.",
        "Dengan joint load, axial force adalah malar dalam setiap member dan u linear di sepanjangnya, iaitu bentuk two-node element itu sendiri: force dan displacement adalah tepat."),
    MCQ("a6", "Element 2 of Worked Example 4.1 is entered from node 3 to node 2 instead of from 2 to 3. Then", "Element 2 dalam Worked Example 4.1 dimasukkan dari node 3 ke node 2, bukan dari 2 ke 3. Maka",
        [("a", "β = −51.3°, c and s change sign, but [k] and N are unchanged", "β = −51.3°, c dan s bertukar tanda, tetapi [k] dan N tidak berubah"), ("b", "N changes sign: tension becomes compression", "N bertukar tanda: tension menjadi compression"), ("c", "[k] changes sign", "[k] bertukar tanda")], "a",
        "β changes by 180° (128.7° − 180° = −51.3°). [T] changes sign, but [k] = [T]<sup>T</sup>[k′][T] contains it twice. The stretch, and so N, is the same whichever end is called node 1.",
        "β berubah sebanyak 180° (128.7° − 180° = −51.3°). [T] bertukar tanda, tetapi [k] = [T]<sup>T</sup>[k′][T] mengandunginya dua kali. Regangan, dan oleh itu N, adalah sama tidak kira hujung mana yang dipanggil node 1."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="5" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student recovers the force in element 2 of Worked Example 4.1 (node 2 → node 3, β = 128.7°, EA/L = 1.25 × 10<sup>6</sup> kN m<sup>−1</sup>). One line contains the slip. Which one?",
        "Seorang pelajar mendapatkan force dalam element 2 bagi Worked Example 4.1 (node 2 → node 3, β = 128.7°, EA/L = 1.25 × 10<sup>6</sup> kN m<sup>−1</sup>). Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>c = cos 128.7° = −0.625, s = sin 128.7° = 0.780.</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>{u}<sup>2</sup> = {U<sub>3</sub>, U<sub>4</sub>, U<sub>5</sub>, U<sub>6</sub>} = {−4.01 × 10<sup>−6</sup>, −2.26 × 10<sup>−5</sup>, 0, −6.25 × 10<sup>−6</sup>} m.</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>u′<sub>1</sub> = cU<sub>3</sub> + sU<sub>4</sub> = −1.51 × 10<sup>−5</sup> m, u′<sub>2</sub> = cU<sub>5</sub> + sU<sub>6</sub> = −4.88 × 10<sup>−6</sup> m.</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>{b′} = 1.25 × 10<sup>6</sup>{u′<sub>1</sub> − u′<sub>2</sub>, u′<sub>2</sub> − u′<sub>1</sub>} = {−12.8, 12.8} kN.</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>' + B("b′<sub>1</sub> = −12.8 kN is negative, so member 2 is in compression.", "b′<sub>1</sub> = −12.8 kN adalah negatif, jadi member 2 dalam compression.") + '</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 5: the axial force is N = b′<sub>2</sub> = +12.8 kN. b′<sub>1</sub> is the force on node 1 along +x′; a negative b′<sub>1</sub> pulls node 1 away from node 2, so the member is stretched: tension. The check that catches it: the member got longer, u′<sub>2</sub> − u′<sub>1</sub> = +1.03 × 10<sup>−5</sup> m, and a longer member is in tension. The method of joints at joint 2 agrees: N<sub>2</sub> = +12.81 kN.",
        "Baris 5: axial force ialah N = b′<sub>2</sub> = +12.8 kN. b′<sub>1</sub> ialah force pada node 1 dalam arah +x′; b′<sub>1</sub> yang negatif menarik node 1 menjauhi node 2, jadi member itu diregangkan: tension. Semakan yang menangkapnya: member itu bertambah panjang, u′<sub>2</sub> − u′<sub>1</sub> = +1.03 × 10<sup>−5</sup> m, dan member yang bertambah panjang berada dalam tension. Method of joints pada joint 2 bersetuju: N<sub>2</sub> = +12.81 kN.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function m(v){ return String(v).replace(/^-/, "\u2212"); }
  function N(v){ return "<span class=\"num\">"+m(v)+"</span>"; }
  function sci(v){ var p=v.toExponential(1).split("e"); return p[0]+" × 10<sup>"+String(+p[1]).replace("-","\u2212")+"</sup>"; }
  var DXY = [[3,4],[4,3],[-3,4],[4,-3],[-4,3],[-3,-4],[6,8],[-6,8],[8,-6],[5,12],[-12,5],[2,1.5],[-1.5,2]];
  function geo(P){ var dx=P.x2-P.x1, dy=P.y2-P.y1, L=Math.sqrt(dx*dx+dy*dy); return {L:L, c:dx/L, s:dy/L}; }

  /* B1: direction cosines and [k] of one member, (4.4), (4.13) */
  EX.define("b1", {
    gen: function(r){ var d=pick(r,DXY), x1=pick(r,[0,1,2]), y1=pick(r,[0,1,3]); return {x1:x1, y1:y1, x2:x1+d[0], y2:y1+d[1], E:pick(r,[200e6,70e6]), A:pick(r,[0.001,0.002,0.004,0.01])}; },
    text: function(P){ return bi("A truss member runs from its node 1 at ("+N(P.x1)+", "+N(P.y1)+") m to its node 2 at ("+N(P.x2)+", "+N(P.y2)+") m; E = "+N(sci(P.E))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m². Find c, s and the entries k<sub>11</sub>, k<sub>12</sub> of its global stiffness matrix [k].",
                                   "Satu member truss bermula dari node 1 pada ("+N(P.x1)+", "+N(P.y1)+") m ke node 2 pada ("+N(P.x2)+", "+N(P.y2)+") m; E = "+N(sci(P.E))+" kN m<sup>−2</sup>, A = "+N(P.A)+" m². Cari c, s dan entri k<sub>11</sub>, k<sub>12</sub> bagi global stiffness matrix [k]-nya."); },
    fields: [{id:"c", label:["c","c"], unit:"", fn:function(P){ return geo(P).c; }, atol:0.002},
             {id:"s", label:["s","s"], unit:"", fn:function(P){ return geo(P).s; }, atol:0.002},
             {id:"k11", label:["k<sub>11</sub>","k<sub>11</sub>"], unit:"kN/m", fn:function(P){ var g=geo(P); return P.E*P.A/g.L*g.c*g.c; }, rtol:0.006},
             {id:"k12", label:["k<sub>12</sub>","k<sub>12</sub>"], unit:"kN/m", fn:function(P){ var g=geo(P); return P.E*P.A/g.L*g.c*g.s; }, rtol:0.006}],
    hints: [function(P){ var g=geo(P); return bi("(4.4): L = √(Δx² + Δy²) = "+fmt(g.L,4)+" m; c = Δx/L, s = Δy/L, with Δ = node 2 − node 1 (signs matter).", "(4.4): L = √(Δx² + Δy²) = "+fmt(g.L,4)+" m; c = Δx/L, s = Δy/L, dengan Δ = node 2 − node 1 (tanda penting)."); },
            function(P){ var g=geo(P); return bi("(4.13): k<sub>11</sub> = (EA/L)c², k<sub>12</sub> = (EA/L)cs, with EA/L = "+fmt(P.E*P.A/g.L,0)+" kN/m.", "(4.13): k<sub>11</sub> = (EA/L)c², k<sub>12</sub> = (EA/L)cs, dengan EA/L = "+fmt(P.E*P.A/g.L,0)+" kN/m."); }],
    solution: function(P){ var g=geo(P), k=P.E*P.A/g.L; return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">Δx = "+fmt(P.x2-P.x1,3)+", Δy = "+fmt(P.y2-P.y1,3)+", L = "+fmt(g.L,4)+" m<br>c = "+fmt(g.c,4)+", s = "+fmt(g.s,4)+"<br>EA/L = "+fmt(k,0)+" kN/m<br>k<sub>11</sub> = (EA/L)c² = "+fmt(k*g.c*g.c,0)+" kN/m<br>k<sub>12</sub> = (EA/L)cs = "+fmt(k*g.c*g.s,0)+" kN/m</p>"; }
  });

  /* B2: assembly by dof numbers, (4.15) */
  EX.define("b2", {
    gen: function(r){ var i=pick(r,[1,2,3,4,5,6]), j; do { j=pick(r,[1,2,3,4,5,6]); } while (j===i);
      return {i:i, j:j, a:pick(r,[1,2,3,4]), b:pick(r,[1,2,3,4]), beta:pick(r,[30,45,60,120,135,150]), k:pick(r,[1e5,2e5,5e5]), kh:pick(r,[1e5,3e5,4e5])}; },
    text: function(P){ return bi("Element e of a plane truss runs from node "+N(P.i)+" to node "+N(P.j)+" at β = "+N(P.beta)+"°, with EA/L = "+N(sci(P.k))+" kN/m. (i) In which row and column of [K] does its k<sub>"+P.a+P.b+"</sub> go? (ii) At node "+P.j+" it meets only one other member, a horizontal one with EA/L = "+N(sci(P.kh))+" kN/m. Find the diagonal entry of [K] at the x dof of node "+P.j+".",
                                   "Element e bagi sesebuah plane truss bermula dari node "+N(P.i)+" ke node "+N(P.j)+" pada β = "+N(P.beta)+"°, dengan EA/L = "+N(sci(P.k))+" kN/m. (i) Dalam baris dan lajur [K] yang manakah k<sub>"+P.a+P.b+"</sub>-nya diletakkan? (ii) Di node "+P.j+" ia bertemu hanya satu member lain, member mendatar dengan EA/L = "+N(sci(P.kh))+" kN/m. Cari entri pepenjuru [K] pada dof x bagi node "+P.j+"."); },
    fields: [{id:"row", label:["row","baris"], unit:"", fn:function(P){ return [2*P.i-1,2*P.i,2*P.j-1,2*P.j][P.a-1]; }, atol:0.01},
             {id:"col", label:["column","lajur"], unit:"", fn:function(P){ return [2*P.i-1,2*P.i,2*P.j-1,2*P.j][P.b-1]; }, atol:0.01},
             {id:"Kxx", label:["K at the x dof of node j","K pada dof x node j"], unit:"kN/m", fn:function(P){ var c=Math.cos(P.beta*Math.PI/180); return P.k*c*c+P.kh; }, rtol:0.006}],
    hints: [function(P){ return bi("Member i → j has global dofs {2i − 1, 2i, 2j − 1, 2j} = {"+[2*P.i-1,2*P.i,2*P.j-1,2*P.j].join(", ")+"}; local a → the a-th of these.", "Member i → j mempunyai dof global {2i − 1, 2i, 2j − 1, 2j} = {"+[2*P.i-1,2*P.i,2*P.j-1,2*P.j].join(", ")+"}; local a → yang ke-a daripadanya."); },
            function(P){ return bi("The x dof of node j is local dof 3 of element e: k<sub>33</sub> = (EA/L)c². A horizontal member adds its EA/L there (c = ±1). Add the two.", "Dof x bagi node j ialah dof local 3 element e: k<sub>33</sub> = (EA/L)c². Member mendatar menambah EA/L-nya di situ (c = ±1). Tambah kedua-duanya."); }],
    solution: function(P){ var d=[2*P.i-1,2*P.i,2*P.j-1,2*P.j], c=Math.cos(P.beta*Math.PI/180);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">dofs {"+d.join(", ")+"}<br>k<sub>"+P.a+P.b+"</sub> → K<sub>"+d[P.a-1]+","+d[P.b-1]+"</sub><br>c = cos "+P.beta+"° = "+fmt(c,4)+"<br>K<sub>"+(2*P.j-1)+","+(2*P.j-1)+"</sub> = (EA/L)c² + "+fmt(P.kh,0)+" = "+fmt(P.k*c*c,0)+" + "+fmt(P.kh,0)+" = "+fmt(P.k*c*c+P.kh,0)+" kN/m</p>"; }
  });

  /* B3: member force from the nodal displacements, (4.3), (4.9) */
  EX.define("b3", {
    gen: function(r){ var d=pick(r,DXY), U=[]; for (var q=0;q<4;q++) U.push(Math.round((r()*2.4-1.2)*10)/10);
      return {x2:d[0], y2:d[1], x1:0, y1:0, A:pick(r,[0.0005,0.001,0.002]), u:U}; },
    text: function(P){ return bi("A steel member (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = "+N(P.A)+" m²) runs from node 1 at (0, 0) to node 2 at ("+N(P.x2)+", "+N(P.y2)+") m. The solved global displacements of its ends are u<sub>1</sub> = "+N(P.u[0])+", u<sub>2</sub> = "+N(P.u[1])+", u<sub>3</sub> = "+N(P.u[2])+", u<sub>4</sub> = "+N(P.u[3])+" mm. Find u′<sub>1</sub>, u′<sub>2</sub> (mm), the axial force N (tension +) and the stress σ (MPa).",
                                   "Satu member keluli (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = "+N(P.A)+" m²) bermula dari node 1 pada (0, 0) ke node 2 pada ("+N(P.x2)+", "+N(P.y2)+") m. Displacement global hujungnya yang telah diselesaikan ialah u<sub>1</sub> = "+N(P.u[0])+", u<sub>2</sub> = "+N(P.u[1])+", u<sub>3</sub> = "+N(P.u[2])+", u<sub>4</sub> = "+N(P.u[3])+" mm. Cari u′<sub>1</sub>, u′<sub>2</sub> (mm), axial force N (tension +) dan stress σ (MPa)."); },
    fields: [{id:"u1", label:["u′<sub>1</sub>","u′<sub>1</sub>"], unit:"mm", fn:function(P){ var g=geo(P); return g.c*P.u[0]+g.s*P.u[1]; }, atol:0.006, rtol:0.006},
             {id:"u2", label:["u′<sub>2</sub>","u′<sub>2</sub>"], unit:"mm", fn:function(P){ var g=geo(P); return g.c*P.u[2]+g.s*P.u[3]; }, atol:0.006, rtol:0.006},
             {id:"N", label:["N","N"], unit:"kN", fn:function(P){ var g=geo(P); return 200e6*P.A/g.L*(g.c*(P.u[2]-P.u[0])+g.s*(P.u[3]-P.u[1]))/1000; }, atol:0.2, rtol:0.006},
             {id:"sig", label:["σ","σ"], unit:"MPa", fn:function(P){ var g=geo(P); return 200e6/g.L*(g.c*(P.u[2]-P.u[0])+g.s*(P.u[3]-P.u[1]))/1000/1000; }, atol:0.2, rtol:0.006}],
    hints: [function(P){ var g=geo(P); return bi("(4.3): {u′} = [T]{u} with c = "+fmt(g.c,4)+", s = "+fmt(g.s,4)+" (L = "+fmt(g.L,3)+" m): u′<sub>1</sub> = cu<sub>1</sub> + su<sub>2</sub>, u′<sub>2</sub> = cu<sub>3</sub> + su<sub>4</sub>.", "(4.3): {u′} = [T]{u} dengan c = "+fmt(g.c,4)+", s = "+fmt(g.s,4)+" (L = "+fmt(g.L,3)+" m): u′<sub>1</sub> = cu<sub>1</sub> + su<sub>2</sub>, u′<sub>2</sub> = cu<sub>3</sub> + su<sub>4</sub>."); },
            function(P){ var g=geo(P); return bi("N = b′<sub>2</sub> = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>), EA/L = "+fmt(200e6*P.A/g.L,0)+" kN/m; convert mm to m. σ = N/A (kN/m² ÷ 1000 = MPa).", "N = b′<sub>2</sub> = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>), EA/L = "+fmt(200e6*P.A/g.L,0)+" kN/m; tukar mm kepada m. σ = N/A (kN/m² ÷ 1000 = MPa)."); }],
    solution: function(P){ var g=geo(P), a=g.c*P.u[0]+g.s*P.u[1], b=g.c*P.u[2]+g.s*P.u[3], k=200e6*P.A/g.L, Nn=k*(b-a)/1000;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">L = "+fmt(g.L,3)+" m, c = "+fmt(g.c,4)+", s = "+fmt(g.s,4)+"<br>u′<sub>1</sub> = "+fmt(g.c,4)+"("+m(P.u[0])+") + "+fmt(g.s,4)+"("+m(P.u[1])+") = "+fmt(a,4)+" mm<br>u′<sub>2</sub> = "+fmt(g.c,4)+"("+m(P.u[2])+") + "+fmt(g.s,4)+"("+m(P.u[3])+") = "+fmt(b,4)+" mm<br>N = "+fmt(k,0)+" × ("+fmt(b-a,4)+" × 10<sup>−3</sup>) = "+fmt(Nn,3)+" kN ("+(Nn>0?bi("tension","tension"):bi("compression","compression"))+")<br>σ = N/A = "+fmt(Nn/P.A/1000,3)+" MPa</p>"; }
  });

  /* B4: two bars meeting at a loaded joint (Example 1 with new numbers) */
  function two(P){ var L2=Math.sqrt(P.a*P.a+P.h*P.h), N2=P.P*L2/P.h, N1=P.H-P.P*P.a/P.h, U5=N1*P.a/(P.E*P.A1), c=P.a/L2, s=-P.h/L2, e2=N2*L2/(P.E*P.A2), U6=(e2-c*U5)/s;
    return {L2:L2, N1:N1, N2:N2, U5:U5, U6:U6, c:c, s:s}; }
  EX.define("b4", {
    gen: function(r){ return {a:pick(r,[3,4,6]), h:pick(r,[2,3,4]), P:pick(r,[10,20,30,40]), H:pick(r,[0,0,5,-5,10]), E:200e6, A1:pick(r,[0.001,0.002,0.003]), A2:pick(r,[0.001,0.002,0.003])}; },
    text: function(P){ return bi("Two steel bars (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>) are pinned to a wall at node 1 (0, 0) and node 2 (0, "+N(P.h)+") m and meet at node 3 ("+N(P.a)+", 0) m. Element 1 (node 1 → 3) has A<sub>1</sub> = "+N(P.A1)+" m², element 2 (node 2 → 3) has A<sub>2</sub> = "+N(P.A2)+" m². Node 3 carries "+N(P.P)+" kN downward"+(P.H?" and "+N(P.H)+" kN along +x":"")+". Find U<sub>5</sub>, U<sub>6</sub> (mm) and the member forces N<sub>1</sub>, N<sub>2</sub> (tension +).",
                                   "Dua bar keluli (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>) di-pin pada dinding di node 1 (0, 0) dan node 2 (0, "+N(P.h)+") m dan bertemu di node 3 ("+N(P.a)+", 0) m. Element 1 (node 1 → 3) mempunyai A<sub>1</sub> = "+N(P.A1)+" m², element 2 (node 2 → 3) mempunyai A<sub>2</sub> = "+N(P.A2)+" m². Node 3 membawa "+N(P.P)+" kN ke bawah"+(P.H?" dan "+N(P.H)+" kN dalam arah +x":"")+". Cari U<sub>5</sub>, U<sub>6</sub> (mm) dan member force N<sub>1</sub>, N<sub>2</sub> (tension +)."); },
    fields: [{id:"U5", label:["U<sub>5</sub>","U<sub>5</sub>"], unit:"mm", fn:function(P){ return 1000*two(P).U5; }, atol:0.0005, rtol:0.006},
             {id:"U6", label:["U<sub>6</sub>","U<sub>6</sub>"], unit:"mm", fn:function(P){ return 1000*two(P).U6; }, atol:0.0005, rtol:0.006},
             {id:"N1", label:["N<sub>1</sub>","N<sub>1</sub>"], unit:"kN", fn:function(P){ return two(P).N1; }, atol:0.02, rtol:0.006},
             {id:"N2", label:["N<sub>2</sub>","N<sub>2</sub>"], unit:"kN", fn:function(P){ return two(P).N2; }, atol:0.02, rtol:0.006}],
    hints: [function(P){ var t=two(P), k1=P.E*P.A1/P.a, k2=P.E*P.A2/t.L2; return bi("Only node 3 is free: U<sub>5</sub>, U<sub>6</sub>. Element 1: β = 0°, EA/L = "+fmt(k1,0)+". Element 2: c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+", EA/L = "+fmt(k2,0)+" kN/m. The reduced [K] is the node-3 block: [k¹<sub>33</sub> + k²<sub>33</sub>, k²<sub>34</sub>; k²<sub>43</sub>, k²<sub>44</sub>], right-hand side {"+m(P.H)+", −"+P.P+"}.",
                                      "Hanya node 3 bebas: U<sub>5</sub>, U<sub>6</sub>. Element 1: β = 0°, EA/L = "+fmt(k1,0)+". Element 2: c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+", EA/L = "+fmt(k2,0)+" kN/m. Matrix reduced [K] ialah blok node 3: [k¹<sub>33</sub> + k²<sub>33</sub>, k²<sub>34</sub>; k²<sub>43</sub>, k²<sub>44</sub>], sebelah kanan {"+m(P.H)+", −"+P.P+"}."); },
            function(P){ return bi("Check with statics at joint 3 (forces drawn as tension): ΣF<sub>y</sub>: (h/L<sub>2</sub>)N<sub>2</sub> − P = 0; ΣF<sub>x</sub>: −N<sub>1</sub> − (a/L<sub>2</sub>)N<sub>2</sub> + H = 0. Then U<sub>5</sub> = N<sub>1</sub>a/(EA<sub>1</sub>).",
                                   "Semak dengan statik pada joint 3 (force dilukis sebagai tension): ΣF<sub>y</sub>: (h/L<sub>2</sub>)N<sub>2</sub> − P = 0; ΣF<sub>x</sub>: −N<sub>1</sub> − (a/L<sub>2</sub>)N<sub>2</sub> + H = 0. Kemudian U<sub>5</sub> = N<sub>1</sub>a/(EA<sub>1</sub>)."); }],
    solution: function(P){ var t=two(P), k1=P.E*P.A1/P.a, k2=P.E*P.A2/t.L2, K11=k1+k2*t.c*t.c, K12=k2*t.c*t.s, K22=k2*t.s*t.s;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">L<sub>2</sub> = "+fmt(t.L2,4)+" m, c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+"<br>[K]<sub>red</sub> = ["+fmt(K11,0)+", "+fmt(K12,0)+"; "+fmt(K12,0)+", "+fmt(K22,0)+"] kN/m, {R} = {"+m(P.H)+", −"+P.P+"} kN<br>U<sub>5</sub> = "+fmt(1000*t.U5,4)+" mm, U<sub>6</sub> = "+fmt(1000*t.U6,4)+" mm<br>N<sub>1</sub> = (EA/L)<sub>1</sub>U<sub>5</sub> = "+fmt(t.N1,3)+" kN<br>N<sub>2</sub> = (EA/L)<sub>2</sub>(cU<sub>5</sub> + sU<sub>6</sub>) = "+fmt(t.N2,3)+" kN<br>"+bi("joints: N<sub>2</sub> = PL<sub>2</sub>/h, N<sub>1</sub> = H − Pa/h ✓","joint: N<sub>2</sub> = PL<sub>2</sub>/h, N<sub>1</sub> = H − Pa/h ✓")+"</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Direction cosines and [k] of one member", "Direction cosine dan [k] bagi satu member"), 3),
    ("b2", ("Assembly by dof numbers", "Assembly mengikut nombor dof"), 3),
    ("b3", ("Member force from the nodal displacements", "Member force daripada nodal displacement"), 4),
    ("b4", ("Two bars meeting at a loaded joint", "Dua bar bertemu di joint yang dibebani"), 5),
]

LAB_TASKS = [
    ("k2", ("Tab 1: Press Element 2 of Worked Example 4.1 (β = 128.7°). Read c, s and the first row of [k²]: which entries are ±(EA/L)c², ±(EA/L)cs? Then read {u′} and {b′} under the matrices.",
            "Tab 1: Tekan Element 2 bagi Worked Example 4.1 (β = 128.7°). Baca c, s dan baris pertama [k²]: entri yang manakah ±(EA/L)c², ±(EA/L)cs? Kemudian baca {u′} dan {b′} di bawah matrix tersebut."),
           ("detected in Tab 1 when element 2 of the Worked Example 4.1 truss is shown (the Element 2 button, or β = 128.7° and L = 6.4 m as your own member)",
            "dikesan dalam Tab 1 apabila element 2 bagi truss Worked Example 4.1 dipaparkan (butang Element 2, atau β = 128.7° dan L = 6.4 m sebagai member anda sendiri)")),
    ("assem", ("Tab 2: Worked Example 4.1: press Next until the last step. Where does k<sup>2</sup><sub>31</sub> land in [K]? What is K<sub>33</sub>? Which rows are struck, and what do they give at the end?",
               "Tab 2: Worked Example 4.1: tekan Next sehingga langkah terakhir. Di manakah k<sup>2</sup><sub>31</sub> diletakkan dalam [K]? Berapakah K<sub>33</sub>? Baris yang manakah dibuang, dan apakah yang diberinya di akhir?"),
              ("detected in Tab 2 when the last step (reactions) is reached for the Worked Example 4.1 truss with the text’s E, A, load and roller",
               "dikesan dalam Tab 2 apabila langkah terakhir (reaction) dicapai bagi truss Worked Example 4.1 dengan E, A, load dan roller seperti dalam teks")),
    ("we41", ("Tab 3: Press Worked Example 4.1. Read U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>, the reactions and the member forces. Then switch the input data to exact: what changes, and why?",
              "Tab 3: Tekan Worked Example 4.1. Baca U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>, reaction dan member force. Kemudian tukar input data kepada exact: apakah yang berubah, dan mengapa?"),
             ("detected when the Worked Example 4.1 button is pressed", "dikesan apabila butang Worked Example 4.1 ditekan")),
    ("joints", ("Tab 4: Worked Example 4.1: choose joint 2. Write ΣF<sub>x</sub> = 0 and ΣF<sub>y</sub> = 0 with the member forces. Does the force polygon close? Compare the method of joints with the FE forces.",
                "Tab 4: Worked Example 4.1: pilih joint 2. Tulis ΣF<sub>x</sub> = 0 dan ΣF<sub>y</sub> = 0 dengan member force. Adakah force polygon tertutup? Bandingkan method of joints dengan force FE."),
               ("detected in Tab 4 when joint 2 is chosen for the Worked Example 4.1 geometry with the roller at node 3",
                "dikesan dalam Tab 4 apabila joint 2 dipilih bagi geometri Worked Example 4.1 dengan roller di node 3")),
]

GLOSSARY = [
    ("plane truss", "Straight members in one plane, pinned at their ends and loaded at the joints only; every member carries an axial force.", "Member lurus dalam satu satah, di-pin di hujungnya dan dibebani pada joint sahaja; setiap member membawa axial force."),
    ("two-force member", "A member held by forces at its two ends only; in equilibrium they act along its axis.", "Member yang ditahan oleh force pada dua hujungnya sahaja; dalam equilibrium force itu bertindak di sepanjang paksinya."),
    ("local axis x′", "The axis along a member, from its element node 1 to node 2; local quantities carry a prime.", "Paksi di sepanjang member, dari node 1 element ke node 2; kuantiti local diberi tanda prime."),
    ("global axes x, y", "The common axes of the whole structure, in which the joints are added together.", "Paksi sepunya bagi seluruh struktur, tempat joint-joint dicampurkan."),
    ("local dofs {u′}", "The two axial displacements u′<sub>1</sub>, u′<sub>2</sub> of a member’s ends along x′.", "Dua axial displacement u′<sub>1</sub>, u′<sub>2</sub> bagi hujung member di sepanjang x′."),
    ("element global dofs {u}", "u<sub>1</sub> … u<sub>4</sub>: the x and y displacements of an element’s node 1, then node 2.", "u<sub>1</sub> … u<sub>4</sub>: displacement x dan y bagi node 1 element, kemudian node 2."),
    ("global dofs {U}", "U<sub>2i−1</sub> (x) and U<sub>2i</sub> (y) at node i of the truss; 2n in all for n nodes.", "U<sub>2i−1</sub> (x) dan U<sub>2i</sub> (y) pada node i truss; 2n kesemuanya bagi n node."),
    ("angle β", "From the global x axis to the member axis, anticlockwise, pointing from element node 1 to node 2.", "Dari paksi global x ke paksi member, lawan arah jam, menghala dari node 1 element ke node 2."),
    ("direction cosines c, s", "c = cos β = Δx/L, s = sin β = Δy/L, from the coordinates of the member’s ends.", "c = cos β = Δx/L, s = sin β = Δy/L, daripada koordinat hujung member."),
    ("transformation matrix [T]", "[c s 0 0; 0 0 c s]: {u′} = [T]{u} for displacements, {r} = [T]<sup>T</sup>{r′} for forces, (4.3)–(4.7).", "[c s 0 0; 0 0 c s]: {u′} = [T]{u} bagi displacement, {r} = [T]<sup>T</sup>{r′} bagi force, (4.3)–(4.7)."),
    ("local stiffness [k′]", "(EA/L)[1 −1; −1 1]: the bar element of Week 2 along its own axis.", "(EA/L)[1 −1; −1 1]: bar element Minggu 2 di sepanjang paksinya sendiri."),
    ("element global stiffness [k]", "[T]<sup>T</sup>[k′][T] = (EA/L)[c², cs, −c², −cs; …], 4 × 4, symmetric, rank 1, (4.12)–(4.13).", "[T]<sup>T</sup>[k′][T] = (EA/L)[c², cs, −c², −cs; …], 4 × 4, simetri, rank 1, (4.12)–(4.13)."),
    ("assembly by dof numbers", "Adding each element’s k<sub>ab</sub> into [K] at the rows and columns of its global dofs {2i − 1, 2i, 2j − 1, 2j}.", "Menambah k<sub>ab</sub> setiap element ke dalam [K] pada baris dan lajur dof global-nya {2i − 1, 2i, 2j − 1, 2j}."),
    ("correlation (assembly map)", "The list of where each element entry lands in [K], e.g. k<sup>2</sup><sub>31</sub> → K<sub>53</sub> (§4.2.2).", "Senarai tempat setiap entri element diletakkan dalam [K], contohnya k<sup>2</sup><sub>31</sub> → K<sub>53</sub> (§4.2.2)."),
    ("pin support", "Fixes both dofs of its node.", "Menetapkan kedua-dua dof node-nya."),
    ("roller support", "Fixes only the dof normal to its rolling surface.", "Menetapkan hanya dof yang normal kepada permukaan golekannya."),
    ("reaction B", "The support force at a restrained dof, from its struck row: B = K<sub>ij</sub>U<sub>j</sub> − R<sub>i</sub>.", "Force support pada dof yang ditahan, daripada baris yang dibuang: B = K<sub>ij</sub>U<sub>j</sub> − R<sub>i</sub>."),
    ("member end forces {b′}", "[k′]{u′} − {q′}: the forces on the two ends of a member along +x′; {q′} = 0 for joint loads.", "[k′]{u′} − {q′}: force pada dua hujung member dalam arah +x′; {q′} = 0 bagi joint load."),
    ("axial force N", "N = b′<sub>2</sub> = −b′<sub>1</sub> = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>), positive in tension; σ = N/A.", "N = b′<sub>2</sub> = −b′<sub>1</sub> = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>), positif dalam tension; σ = N/A."),
    ("method of joints", "ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0 at each joint; gives the forces of a determinate truss without E or A.", "ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0 pada setiap joint; memberi force bagi truss determinate tanpa E atau A."),
    ("statically determinate", "m + r = 2n and stable: equilibrium alone fixes every force.", "m + r = 2n dan stabil: equilibrium sahaja menentukan setiap force."),
    ("mechanism", "Too few members or supports (m + r &lt; 2n, or badly placed): the reduced [K] is singular.", "Member atau support terlalu sedikit (m + r &lt; 2n, atau tersalah letak): reduced [K] adalah singular."),
]


def short_notes(A):
    return (
        "<h3>§1 " + B("Dofs", "Dof") + "</h3>" + A.eq("t_dofs", None, 0.42)
        + "<h3>§2 [T]</h3>" + A.eq("t_T", "(4.4)", 0.42) + A.eq("t_cs", None, 0.42)
        + "<h3>§3 [k]</h3>" + A.eq("t_kexp", "(4.13)", 0.32)
        + LI([("{r} = [T]<sup>T</sup>{r′}; [k] symmetric, singular, rank 1.", "{r} = [T]<sup>T</sup>{r′}; [k] simetri, singular, rank 1.")])
        + "<h3>§4 " + B("Assembly, supports", "Assembly, support") + "</h3>" + A.eq("t_dofmap", None, 0.38)
        + LI([("Pin: U<sub>2i−1</sub> = U<sub>2i</sub> = 0. Roller: the dof normal to its surface. Joint loads straight into {R}.", "Pin: U<sub>2i−1</sub> = U<sub>2i</sub> = 0. Roller: dof yang normal kepada permukaannya. Joint load terus ke dalam {R}.")])
        + "<h3>§5–§6 Worked Example 4.1</h3>"
        + P("[k′] = 2.00, 1.25, 1.60 × 10⁶ kN/m; K<sub>33</sub> = 24.9, K<sub>66</sub> = 23.6 × 10⁵; U<sub>3</sub> = −4.01 × 10⁻⁶, U<sub>4</sub> = −2.26 × 10⁻⁵, U<sub>6</sub> = −6.25 × 10⁻⁶ m; B<sub>1</sub> = 8.01, B<sub>2</sub> = 10, B<sub>5</sub> = −8.01 kN; N = −8.01, +12.81, −10 kN; σ = 200.3, 320.3, 250 kN/m².",
            "[k′] = 2.00, 1.25, 1.60 × 10⁶ kN/m; K<sub>33</sub> = 24.9, K<sub>66</sub> = 23.6 × 10⁵; U<sub>3</sub> = −4.01 × 10⁻⁶, U<sub>4</sub> = −2.26 × 10⁻⁵, U<sub>6</sub> = −6.25 × 10⁻⁶ m; B<sub>1</sub> = 8.01, B<sub>2</sub> = 10, B<sub>5</sub> = −8.01 kN; N = −8.01, +12.81, −10 kN; σ = 200.3, 320.3, 250 kN/m².")
        + A.eq("t_N", None, 0.36)
        + LI([("Misprints: (4.35) 10<sup>5</sup> → 10<sup>−5</sup>; (4.40) 320.2 → 320.3; (4.24) [k′<sup>2</sup>] → [k′<sup>3</sup>]; §4.2.2 k<sub>14</sub> → K<sub>44</sub> reads k<sub>44</sub>.", "Salah cetak: (4.35) 10<sup>5</sup> → 10<sup>−5</sup>; (4.40) 320.2 → 320.3; (4.24) [k′<sup>2</sup>] → [k′<sup>3</sup>]; §4.2.2 k<sub>14</sub> → K<sub>44</sub> sepatutnya k<sub>44</sub>.")])
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan berkotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("One member at an angle", "Satu member pada satu sudut") + '</td><td>' + B("Coordinates, E, A; wanted: c, s, [T], [k] in numbers, or N from given displacements.", "Koordinat, E, A; dikehendaki: c, s, [T], [k] dalam nombor, atau N daripada displacement yang diberi.") + '</td><td>' + B("Δ = node 2 − node 1, c = Δx/L, s = Δy/L, (4.13); {u′} = [T]{u}, N = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>). Trap: signs of c, s from the wrong node order.", "Δ = node 2 − node 1, c = Δx/L, s = Δy/L, (4.13); {u′} = [T]{u}, N = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>). Perangkap: tanda c, s daripada susunan node yang salah.") + '</td></tr>'
    + '<tr><td>' + B("Assemble and solve", "Assemble dan selesaikan") + '</td><td>' + B("A truss of two or three members, supports and joint loads; wanted: [K], U, reactions.", "Truss dua atau tiga member, support dan joint load; dikehendaki: [K], U, reaction.") + '</td><td>' + B("Dof map {2i − 1, 2i, 2j − 1, 2j}, add [k]s, {R} from the loads, strike the restrained dofs, solve, struck rows for B. Trap: a roller fixing the wrong dof.", "Dof map {2i − 1, 2i, 2j − 1, 2j}, tambah [k], {R} daripada load, buang dof yang ditahan, selesaikan, baris yang dibuang untuk B. Perangkap: roller menetapkan dof yang salah.") + '</td></tr>'
    + '<tr><td>' + B("Back to the members and check", "Kembali kepada member dan semak") + '</td><td>' + B("A solved {U}; wanted: N, σ and the state of each member, a statics check.", "{U} yang telah diselesaikan; dikehendaki: N, σ dan keadaan setiap member, semakan statik.") + '</td><td>' + B("{u}<sup>e</sup> from U, [T], {b′} = [k′]{u′}, N = b′<sub>2</sub>; ΣF = 0 at a joint. Trap: reading the sign of b′<sub>1</sub> as the state.", "{u}<sup>e</sup> daripada U, [T], {b′} = [k′]{u′}, N = b′<sub>2</sub>; ΣF = 0 pada satu joint. Perangkap: membaca tanda b′<sub>1</sub> sebagai keadaan member.") + '</td></tr></table></div>'
    + P("Units follow the text: kN and m, so E is in kN m<sup>−2</sup>, stiffnesses in kN m<sup>−1</sup>, displacements in m and stresses in kN m<sup>−2</sup>.", "Unit mengikut teks: kN dan m, jadi E dalam kN m<sup>−2</sup>, stiffness dalam kN m<sup>−1</sup>, displacement dalam m dan stress dalam kN m<sup>−2</sup>.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: two bars, one free joint ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · Two bars meeting at a loaded joint", "Contoh 1 · Dua bar bertemu di joint yang dibebani") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> direction cosines, [k] of an inclined member, a 2 × 2 reduced system, member forces, statics check</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.2, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>Two steel bars (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>) are pinned to a wall at node 1 (0, 0) and node 2 (0, 3) m and meet at node 3 (4, 0) m, which carries 20 kN downward. '
         'Element 1 (node 1 → 3) has A<sub>1</sub> = 0.002 m², element 2 (node 2 → 3) has A<sub>2</sub> = 0.003 m². (a) Find c, s and the global stiffness matrix of each element. (b) Assemble the equations of node 3 and solve for its displacements. '
         '(c) Find the member forces and stresses and the reactions, and check the forces by the method of joints.</div>')
    body = (head + q + A.fig("fig_x1", "The two-bar truss of Example 1.", "Truss dua bar bagi Contoh 1.", 380)
            + PIC("The load pulls node 3 down. Element 2 runs up to the wall, so it holds node 3 up and is stretched: tension. Element 1 is horizontal and cannot carry a vertical force; it only balances the horizontal pull of element 2, so it is pushed: compression. "
                  "Joint 3 alone shows how big: element 2 must carry the 20 kN through its vertical component 3/5, so N<sub>2</sub> = 20 × 5/3 = 33.3 kN.",
                  "Load menarik node 3 ke bawah. Element 2 menghala ke atas ke dinding, jadi ia menahan node 3 dan diregangkan: tension. Element 1 mendatar dan tidak boleh membawa force menegak; ia hanya mengimbangi tarikan mendatar element 2, jadi ia ditolak: compression. "
                  "Joint 3 sahaja menunjukkan magnitudnya: element 2 mesti membawa 20 kN melalui komponen menegak 3/5, jadi N<sub>2</sub> = 20 × 5/3 = 33.3 kN.")
            + PLAN("c, s, EA/L → [k]<sup>1</sup>, [k]<sup>2</sup> → dof map → keep the node-3 rows (U<sub>1</sub> … U<sub>4</sub> = 0) → solve 2 × 2 → N = (EA/L)(cU<sub>5</sub> + sU<sub>6</sub>) → σ, B → joint 3.")
            + XSTEP(1, "(a) Geometry and element matrices", "(a) Geometri dan element matrix", 5,
                    A.eq("x1_geo") + P("Element 1 (β = 0°) gives 10<sup>5</sup> at k<sub>11</sub>, k<sub>33</sub> and −10<sup>5</sup> at k<sub>13</sub>, k<sub>31</sub>, zero elsewhere. Element 2, from (4.13) with c² = 0.64, cs = −0.48, s² = 0.36:",
                                       "Element 1 (β = 0°) memberi 10<sup>5</sup> pada k<sub>11</sub>, k<sub>33</sub> dan −10<sup>5</sup> pada k<sub>13</sub>, k<sub>31</sub>, sifar di tempat lain. Element 2, daripada (4.13) dengan c² = 0.64, cs = −0.48, s² = 0.36:")
                    + A.eq("x1_k2"))
            + XSTEP(2, "(b) Assembly of the free dofs", "(b) Assembly dof bebas", 4,
                    A.eq("x1_dofs") + P("Nodes 1 and 2 are pinned, so only U<sub>5</sub>, U<sub>6</sub> remain. Both elements put their local dofs 3, 4 there:", "Node 1 dan 2 di-pin, jadi hanya U<sub>5</sub>, U<sub>6</sub> yang tinggal. Kedua-dua element meletakkan dof local 3, 4-nya di situ:")
                    + A.eq("x1_K"))
            + XSTEP(3, "(b) Solution", "(b) Penyelesaian", 4, A.eq("x1_U")
                    + CHK(B("Row 6: 10<sup>5</sup>[−0.576(−2.667) + 0.432(−8.185)] × 10<sup>−4</sup> = 15.36 − 35.36 = −20 kN ✓", "Baris 6: 10<sup>5</sup>[−0.576(−2.667) + 0.432(−8.185)] × 10<sup>−4</sup> = 15.36 − 35.36 = −20 kN ✓")))
            + XSTEP(4, "(c) Member forces, stresses, reactions", "(c) Member force, stress, reaction", 4, A.eq("x1_N") + A.eq("x1_sig") + A.eq("x1_B")
                    + CHK("ΣF<sub>x</sub>: 26.67 − 26.67 = 0 ✓; ΣF<sub>y</sub>: 0 + 20 − 20 = 0 ✓"))
            + XSTEP(5, "(c) Check by the method of joints", "(c) Semakan dengan method of joints", 3, A.eq("x1_joint")
                    + ANS("U<sub>5</sub> = −0.267 mm, U<sub>6</sub> = −0.819 mm; N<sub>1</sub> = −26.67 kN (C), N<sub>2</sub> = +33.33 kN (T); σ<sup>1</sup> = −13.3 MPa, σ<sup>2</sup> = 11.1 MPa; B<sub>1</sub> = 26.67, B<sub>2</sub> = 0, B<sub>3</sub> = −26.67, B<sub>4</sub> = 20 kN."))
            + INTERP("The truss is determinate, so the forces follow from joint 3 alone and do not depend on A<sub>1</sub>, A<sub>2</sub>; the displacements do. Node 3 moves three times as far down as sideways, because the short horizontal element is stiff along x while the vertical movement must come from element 2 stretching at a slope. "
                     "Element 1 is a 4 m strut in compression: its buckling capacity (Week 6), not its stress of 13 MPa, would govern its size.",
                     "Truss ini determinate, jadi force diperoleh daripada joint 3 sahaja dan tidak bergantung pada A<sub>1</sub>, A<sub>2</sub>; displacement pula bergantung. Node 3 bergerak ke bawah tiga kali lebih jauh berbanding ke sisi, kerana element mendatar yang pendek kaku dalam arah x manakala pergerakan menegak mesti datang daripada regangan element 2 yang condong. "
                     "Element 1 ialah strut 4 m dalam compression: kapasiti buckling-nya (Minggu 6), bukan stress 13 MPa, yang akan menentukan saiznya.")
            + SCHEME([("c, s, EA/L of both members", "c, s, EA/L bagi kedua-dua member", 2), ("[k]<sup>1</sup>, [k]<sup>2</sup> in numbers", "[k]<sup>1</sup>, [k]<sup>2</sup> dalam nombor", 3), ("Dof map and the 2 × 2 reduced system", "Dof map dan reduced system 2 × 2", 4),
                      ("U<sub>5</sub>, U<sub>6</sub> with a check", "U<sub>5</sub>, U<sub>6</sub> dengan semakan", 4), ("N, σ and the reactions", "N, σ dan reaction", 4), ("Method of joints check", "Semakan method of joints", 3)], 20))
    X.append(("y1", "Two bars meeting at a loaded joint", "Dua bar bertemu di joint yang dibebani", body))

    # ---- Example 2: triangular truss ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · A triangular truss on a pin and a roller", "Contoh 2 · Truss segi tiga di atas pin dan roller") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> three members, full 6 × 6 assembly, roller, reactions, member forces, statics check</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.2, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The truss of the figure has a span of 6 m and a height of 4 m. Node 1 (0, 0) is pinned, node 2 (6, 0) is on a roller on a horizontal surface, and the apex, node 3 (3, 4), carries 16 kN downward. '
         'Elements: 1 (node 1 → 2), 2 (node 2 → 3), 3 (node 1 → 3); E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m² for all. (a) Form the element global stiffness matrices and assemble [K]. (b) Impose the supports and solve. (c) Find the reactions, the member forces and stresses, and check by the method of joints.</div>')
    body = (head + q + A.fig("fig_x2", "The triangular truss of Example 2, and its solution.", "Truss segi tiga bagi Contoh 2, dan penyelesaiannya.", 620)
            + PIC("The apex load pushes the two rafters into compression; they spread the feet apart, and the tie (element 1) holds them together in tension. The roller lets node 2 move outwards, so U<sub>3</sub> &gt; 0. By symmetry each support takes 8 kN, and with no horizontal load the pin takes no horizontal force.",
                  "Load di puncak menolak dua rafter ke dalam compression; kedua-duanya menolak kaki truss ke luar, dan tie (element 1) mengikat kedua-dua kaki itu dalam tension. Roller membenarkan node 2 bergerak ke luar, jadi U<sub>3</sub> &gt; 0. Dengan simetri setiap support mengambil 8 kN, dan tanpa load mendatar pin tidak mengambil force mendatar.")
            + PLAN("c, s, EA/L → [k]<sup>1,2,3</sup> → dof maps {1,2,3,4}, {3,4,5,6}, {1,2,5,6} → [K] 6 × 6 → strike U<sub>1</sub>, U<sub>2</sub>, U<sub>4</sub> → solve 3 × 3 → B → N, σ → joints.")
            + XSTEP(1, "(a) Geometry", "(a) Geometri", 3, A.eq("x2_geo"))
            + XSTEP(2, "(a) Element matrices", "(a) Element matrix", 3, P("[k]<sup>1</sup> = 1.333 × 10<sup>6</sup> at k<sub>11</sub>, k<sub>33</sub> (−1.333 × 10<sup>6</sup> at k<sub>13</sub>, k<sub>31</sub>). The rafters, from (4.13) with c² = 0.36, s² = 0.64, cs = ∓0.48:",
                                                                                    "[k]<sup>1</sup> = 1.333 × 10<sup>6</sup> pada k<sub>11</sub>, k<sub>33</sub> (−1.333 × 10<sup>6</sup> pada k<sub>13</sub>, k<sub>31</sub>). Rafter, daripada (4.13) dengan c² = 0.36, s² = 0.64, cs = ∓0.48:") + A.eq("x2_k23"))
            + XSTEP(3, "(a) Assembly", "(a) Assembly", 4, P("Each element is added into the rows and columns of its dofs. K<sub>11</sub> = k<sup>1</sup><sub>11</sub> + k<sup>3</sup><sub>11</sub> = 13.33 + 5.76 = 19.09 (× 10<sup>5</sup>) and K<sub>66</sub> = k<sup>2</sup><sub>44</sub> + k<sup>3</sup><sub>44</sub> = 10.24 + 10.24 = 20.48:",
                                                                     "Setiap element ditambah ke dalam baris dan lajur dof-nya. K<sub>11</sub> = k<sup>1</sup><sub>11</sub> + k<sup>3</sup><sub>11</sub> = 13.33 + 5.76 = 19.09 (× 10<sup>5</sup>) dan K<sub>66</sub> = k<sup>2</sup><sub>44</sub> + k<sup>3</sup><sub>44</sub> = 10.24 + 10.24 = 20.48:") + A.eq("x2_K"))
            + XSTEP(4, "(b) Supports and solution", "(b) Support dan penyelesaian", 4, P("Pin at node 1: U<sub>1</sub> = U<sub>2</sub> = 0; roller at node 2 on a horizontal surface: U<sub>4</sub> = 0. R<sub>6</sub> = −16 kN.", "Pin di node 1: U<sub>1</sub> = U<sub>2</sub> = 0; roller di node 2 pada permukaan mendatar: U<sub>4</sub> = 0. R<sub>6</sub> = −16 kN.")
                    + A.eq("x2_red") + A.eq("x2_U")
                    + CHK(B("Row 3: 10<sup>5</sup>[19.09(4.5) − 5.76(2.25) + 7.68(−9.5)] × 10<sup>−6</sup> = (85.92 − 12.96 − 72.96) × 10<sup>−1</sup> = 0 ✓", "Baris 3: 10<sup>5</sup>[19.09(4.5) − 5.76(2.25) + 7.68(−9.5)] × 10<sup>−6</sup> = (85.92 − 12.96 − 72.96) × 10<sup>−1</sup> = 0 ✓")))
            + XSTEP(5, "(c) Reactions", "(c) Reaction", 2, A.eq("x2_B") + CHK("ΣF<sub>y</sub>: 8 + 8 − 16 = 0 ✓"))
            + XSTEP(6, "(c) Member forces and stresses", "(c) Member force dan stress", 2, P("Element 2 as an example of (4.3) and (4.9):", "Element 2 sebagai contoh (4.3) dan (4.9):") + A.eq("x2_e2") + A.eq("x2_N"))
            + XSTEP(7, "(c) Method of joints", "(c) Method of joints", 2, A.eq("x2_joints")
                    + ANS("U<sub>3</sub> = 4.50 × 10<sup>−6</sup>, U<sub>5</sub> = 2.25 × 10<sup>−6</sup>, U<sub>6</sub> = −9.50 × 10<sup>−6</sup> m; B<sub>1</sub> = 0, B<sub>2</sub> = B<sub>4</sub> = 8 kN; N<sub>1</sub> = +6 kN (T), N<sub>2</sub> = N<sub>3</sub> = −10 kN (C); σ = 150, −250, −250 kN m<sup>−2</sup>."))
            + INTERP("The apex moves sideways by U<sub>5</sub> = 2.25 × 10<sup>−6</sup> m although the truss and its load are symmetric: the pin holds node 1 while the roller lets node 2 slide 4.5 × 10<sup>−6</sup> m, so the line of symmetry itself moves by half of that. "
                     "The apex deflection, 9.50 × 10<sup>−6</sup> m, equals the virtual-work value: with joint loads the two-node elements are exact. A flatter truss (a smaller height) would raise the rafter force as 1/sin α and the deflection much faster.",
                     "Puncak bergerak ke sisi sebanyak U<sub>5</sub> = 2.25 × 10<sup>−6</sup> m walaupun truss dan load-nya simetri: pin menahan node 1 manakala roller membenarkan node 2 menggelongsor 4.5 × 10<sup>−6</sup> m, jadi garis simetri itu sendiri bergerak sebanyak separuh daripadanya. "
                     "Deflection puncak, 9.50 × 10<sup>−6</sup> m, sama dengan nilai virtual work: dengan joint load, two-node element adalah tepat. Truss yang lebih landai (ketinggian lebih kecil) akan meningkatkan force rafter mengikut 1/sin α dan deflection jauh lebih cepat.")
            + SCHEME([("Geometry and three [k] matrices", "Geometri dan tiga matrix [k]", 6), ("[K] by dof maps", "[K] melalui dof map", 4), ("Supports, reduced system, solution with a check", "Support, reduced system, penyelesaian dengan semakan", 4),
                      ("Reactions with equilibrium", "Reaction dengan equilibrium", 2), ("N and σ of every member", "N dan σ bagi setiap member", 2), ("Method of joints check", "Semakan method of joints", 2)], 20))
    X.append(("y2", "A triangular truss on a pin and a roller", "Truss segi tiga di atas pin dan roller", body))

    # ---- Example 3: Worked Example 4.1 ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · The text’s Worked Example 4.1, solved and checked", "Contoh 3 · Worked Example 4.1 dalam teks, diselesaikan dan disemak") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> three members at 0°, 128.7° and 90°, assembly, roller against a wall, reactions, member forces, misprints</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.2.3</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The truss of the figure (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m² for all members) is pinned at node 1, rests on a roller against a vertical wall at node 3 and carries 10 kN downward at node 2. '
         'Use the text’s data L = 4, 6.4, 5 m and β = 0°, 128.7°, 90°. (a) Form [k′] and [k] of each element and assemble [K] and {R}. (b) Impose the supports and solve. (c) Find the reactions and the force and stress in each member, and check the forces at joint 2.</div>')
    body = (head + q + A.fig("fig_we41", "The truss of Example 3 (text Fig. 4.5).", "Truss bagi Contoh 3 (teks Rajah 4.5).", 600)
            + PIC("The 10 kN hangs at the tip of the horizontal member. The inclined member 2 lifts node 2 and is in tension; member 1 is pushed towards the pin; the wall roller can push only along x, so member 3 carries the vertical pull of member 2 at node 3 down to the pin and is in compression. "
                  "Moments about node 1 give the wall reaction: 10 × 4 / 5 = 8 kN.",
                  "Load 10 kN tergantung di hujung member mendatar. Member condong 2 mengangkat node 2 dan berada dalam tension; member 1 ditolak ke arah pin; roller dinding hanya boleh menolak dalam arah x, jadi member 3 membawa tarikan menegak member 2 di node 3 turun ke pin dan berada dalam compression. "
                  "Moment terhadap node 1 memberi reaction dinding: 10 × 4 / 5 = 8 kN.")
            + PLAN("[k′] → [T] → [k] (4.22)–(4.24) → [K], {R} → strike 1, 2, 5 → U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub> → struck rows → {u′} = [T]{u}, {b′} = [k′]{u′} → σ → joint 2.")
            + XSTEP(1, "(a) Element matrices", "(a) Element matrix", 5, A.eq("t_we_kl") + A.eq("t_k2num") + A.eq("t_we_k13") + A.eq("t_we_k2"))
            + XSTEP(2, "(a) Assembly", "(a) Assembly", 4, A.eq("t_we_K") + A.eq("t_we_R"))
            + XSTEP(3, "(b) Supports and solution", "(b) Support dan penyelesaian", 3, A.eq("t_we_red") + A.eq("t_we_U"))
            + XSTEP(4, "(c) Reactions", "(c) Reaction", 2, A.eq("t_we_B") + CHK("ΣF<sub>x</sub> = 8.01 − 8.01 = 0, ΣF<sub>y</sub> = 10 − 10 = 0 ✓"))
            + XSTEP(5, "(c) Member forces and stresses", "(c) Member force dan stress", 4, A.eq("t_we_e1") + A.eq("t_we_e2u") + A.eq("t_we_e2b") + A.eq("t_we_e3") + A.eq("t_we_sig")
                    + P("The text prints u′<sub>1</sub> of element 2 as −1.51 × 10<sup>5</sup> (read 10<sup>−5</sup>) and σ<sup>2</sup> = 320.2 (its data give 320.3).", "Teks mencetak u′<sub>1</sub> element 2 sebagai −1.51 × 10<sup>5</sup> (baca 10<sup>−5</sup>) dan σ<sup>2</sup> = 320.2 (datanya memberi 320.3)."))
            + XSTEP(6, "(c) Check at joint 2", "(c) Semakan pada joint 2", 2, A.eq("t_joint2")
                    + ANS("U<sub>3</sub> = −4.01 × 10<sup>−6</sup>, U<sub>4</sub> = −2.26 × 10<sup>−5</sup>, U<sub>6</sub> = −6.25 × 10<sup>−6</sup> m; B<sub>1</sub> = 8.01, B<sub>2</sub> = 10, B<sub>5</sub> = −8.01 kN; N = −8.01 (C), +12.81 (T), −10 (C) kN; σ = 200.3, 320.3, 250 kN m<sup>−2</sup>."))
            + INTERP("All of the text’s printed values are recovered to the printed digits, apart from the misprints noted. The small differences from the method of joints (8.01 against 8 kN) come only from the rounded β<sub>2</sub> = 128.7°; with the exact coordinates the finite element forces are exactly −8, 2√41 = 12.806 and −10 kN, and U<sub>4</sub> = −2.2576 × 10<sup>−5</sup> m equals the virtual-work deflection. "
                     "In design, give the program coordinates, not rounded angles, and read member states from N = b′<sub>2</sub>.",
                     "Semua nilai yang dicetak dalam teks diperoleh semula hingga digit yang dicetak, kecuali salah cetak yang dinyatakan. Perbezaan kecil daripada method of joints (8.01 berbanding 8 kN) datang hanya daripada β<sub>2</sub> = 128.7° yang dibundarkan; dengan koordinat tepat force finite element ialah tepat −8, 2√41 = 12.806 dan −10 kN, dan U<sub>4</sub> = −2.2576 × 10<sup>−5</sup> m sama dengan deflection virtual work. "
                     "Dalam reka bentuk, masukkan koordinat ke dalam program, bukan sudut yang dibundarkan, dan baca keadaan member daripada N = b′<sub>2</sub>.")
            + SCHEME([("[k′], c, s and the three [k]", "[k′], c, s dan tiga [k]", 5), ("[K] and {R}", "[K] dan {R}", 4), ("Condensation and solution", "Condensation dan penyelesaian", 3),
                      ("Reactions with equilibrium", "Reaction dengan equilibrium", 2), ("{u′}, {b′}, N, σ of every member", "{u′}, {b′}, N, σ bagi setiap member", 4), ("Joint 2 check", "Semakan joint 2", 2)], 20))
    X.append(("y3", "Worked Example 4.1, solved and checked", "Worked Example 4.1, diselesaikan dan disemak", body))
    return X


PYRUN = [
    ("Worked Example 4.1", "Worked Example 4.1",
     '''# Worked Example 4.1 (text Sec. 4.2.3): first with the text's rounded data, then from the coordinates.
from fe_truss import solve_truss, print_matrix, report, method_of_joints

nodes = [(0, 0), (4, 0), (0, 5)]          # node i is nodes[i-1], in m
members = [(1, 2), (2, 3), (1, 3)]        # element e runs from node i to node j
fixed, loads = [1, 2, 5], {4: -10.0}      # U1 = U2 = U5 = 0; 10 kN down at node 2

tx = solve_truss(nodes, members, E=200e6, A=0.04, fixed=fixed, loads=loads,
                 L=[4, 6.4, 5], beta=[0, 128.7, 90])          # the text's data
print_matrix(tx["K"], 1e5, "[K]  (4.25)")
print("U (4.29) =", tx["U"])
print("B (4.31) =", {d: round(v, 3) for d, v in tx["B"].items()})
report(tx)

ex = solve_truss(nodes, members, E=200e6, A=0.04, fixed=fixed, loads=loads)   # exact L, beta
print("\\nexact coordinates: N =", [round(n, 4) for n in ex["N"]], " U4 =", ex["U"][3])
print("method of joints:  N =", [round(float(n), 4) for n in method_of_joints(nodes, members, fixed, loads)["N"]])
'''),
    ("A truss of your own", "Truss anda sendiri",
     '''# A truss of your own: edit the nodes, members, supports and loads, then Run.
from fe_truss import solve_truss, method_of_joints, state

nodes = [(0, 0), (6, 0), (3, 4)]          # m
members = [(1, 2), (2, 3), (1, 3)]        # node i -> node j (beta is measured from node i)
fixed = [1, 2, 4]                         # pin at node 1 (U1, U2), roller at node 2 (U4)
loads = {6: -16.0}                        # kN: 16 kN down at node 3 (dof 6)
E, A = 200e6, 0.04                        # kN/m2 and m2: one value, or a list with one per member

res = solve_truss(nodes, members, E, A, fixed, loads)
for i in range(len(nodes)):
    print(f"node {i + 1}: U{2 * i + 1} = {res['U'][2 * i]: .4e} m,  U{2 * i + 2} = {res['U'][2 * i + 1]: .4e} m")
for d, B in res["B"].items():
    print(f"reaction B{d} = {B:8.3f} kN")
for e, N in enumerate(res["N"]):
    print(f"member {e + 1}: c = {res['c'][e]:+.4f}, s = {res['s'][e]:+.4f}, N = {N:+8.3f} kN ({state(N)}), sigma = {res['sigma'][e]:9.2f} kN/m2")
try:
    print("method of joints:", [round(float(n), 3) for n in method_of_joints(nodes, members, fixed, loads)["N"]])
except ValueError as err:
    print("method of joints not possible:", err)
'''),
    ("Course example", "Contoh kursus", course_example("fe_truss.py")),
]
