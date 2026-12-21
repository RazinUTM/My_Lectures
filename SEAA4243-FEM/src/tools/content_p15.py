"""Content of Plane Truss and Frame, Part 2 (Week 5): the plane frame. The beam-column element (bar + beam, three dofs
per node), its 6 x 6 [k'] in local axes, member loads, the 6 x 6 transformation, assembly of a plane frame, pin, roller
and fixed supports, solution, reactions, member end forces N, V, M and the moment diagram along a member, Worked
Example 4.2 in full, and classical checks (propped cantilever, portal frames).
Text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab),
MSNM 2018, §4.3 (book pp. 121-150). Every number is printed by code/fe_frame.py (see src/mj/eqs_frame.py)."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, QC, SB, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME, MORE, MINI
from content_p1 import MCQ
from content_p11 import TEXT1D
from pyrun import course_example

PART = {
    "n": 15, "slug": "1d-05-frame", "deck": "deck_b5", "eqs": ["eqs_frame"], "figs": ["figs_frame"],
    "topic": ("Plane Truss and Frame", "Plane Truss and Frame"), "part": "Part 2 of 2 · Frame",
    "title": "Plane Truss and Frame — Part 2",
    "sub": ("The beam-column element: the bar and the beam in one 6 × 6 matrix, turned to any angle by a 6 × 6 [T], "
            "assembled into a plane frame, solved, and taken back to the members as N, V and M, with Worked Example 4.2 in full and two classical checks.",
            "Beam-column element: bar dan beam dalam satu matrix 6 × 6, dipusingkan ke sebarang sudut oleh [T] 6 × 6, "
            "di-assemble menjadi plane frame, diselesaikan, dan dibawa kembali kepada member sebagai N, V dan M, dengan Worked Example 4.2 sepenuhnya dan dua semakan klasik."),
    "pdf": "pdf/frame-slides.pdf",
    "lab": {"id": "frame", "file": "../labs/frame.html", "name": "Frame Explorer", "inclass": "we42"},
    # optional, layered Explorers around the core one (src/EXPLORER_PLAN.md): untracked, placed in the notes with MORE()
    "more_labs": [
        {"id": "frame-joint", "level": 1, "name": "Rigid Joint Explorer", "min": 10, "secs": "§1–§2",
         "blurb": ("Move and turn one rigid joint by hand until the column and the beam balance the load: the joint has three dofs, and the members share a moment by their stiffness.",
                   "Gerakkan dan putar satu rigid joint dengan tangan sehingga tiang dan beam mengimbangi load: joint mempunyai tiga dof, dan member berkongsi moment mengikut stiffness masing-masing.")},
        {"id": "frame-tkt", "level": 2, "name": "Frame Transformation Explorer", "min": 15, "secs": "§2–§3",
         "blurb": ("Turn the member and click a cell of [k] = [T]<sup>T</sup>[k′][T]: see its bar part and its beam part, term by term. Then turn a load on the member into {q}.",
                   "Pusingkan member dan klik satu sel [k] = [T]<sup>T</sup>[k′][T]: lihat bahagian bar dan bahagian beam, term demi term. Kemudian tukar load pada member kepada {q}.")},
        {"id": "frame-hinge", "level": 3, "name": "Release Explorer", "min": 15, "secs": "§5–§6",
         "blurb": ("Hinges without a new element: release an end rotation by static condensation, put hinges in the portal, and find the mechanism as a zero eigenvalue of [K].",
                   "Hinge tanpa element baharu: release rotation hujung dengan static condensation, letak hinge pada portal, dan cari mechanism sebagai eigenvalue sifar bagi [K].")},
    ],
    "minutes": {"n1": 11, "n2": 15, "n3": 15, "n4": 12, "n5": 17, "n6": 12},
    "target_min": 40,
    "code": "frame",
    "textref": "§4.3",
    "text": TEXT1D,
    "covers": ("Week 3 gave the beam element and Week 4 turned the bar to any angle. A frame member does both jobs at once: it bends like a beam and stretches like a bar, and its joints are rigid. "
               "This week the two elements are put into one 6 × 6 matrix, the beam-column element, with three dofs per node; a 6 × 6 [T] turns it to any angle, and assembly, supports and solution follow the truss steps. "
               "The text’s Worked Example 4.2 is solved number by number, its end forces become N, V and M along each member, its misprints are pointed out where you meet them, "
               "and the results are checked against a propped cantilever and two portal frames solved by hand.",
               "Minggu 3 memberi beam element dan Minggu 4 memusingkan bar ke sebarang sudut. Member frame melakukan kedua-dua tugas serentak: ia melentur seperti beam dan memanjang seperti bar, dan joint-nya rigid. "
               "Minggu ini kedua-dua element dimasukkan ke dalam satu matrix 6 × 6, iaitu beam-column element, dengan tiga dof setiap node; [T] 6 × 6 memusingkannya ke sebarang sudut, dan assembly, support serta penyelesaian mengikut langkah truss. "
               "Worked Example 4.2 dalam teks diselesaikan nombor demi nombor, end force-nya ditukar kepada N, V dan M di sepanjang setiap member, salah cetaknya ditunjukkan di tempat anda menemuinya, "
               "dan keputusannya disemak dengan propped cantilever dan dua portal frame yang diselesaikan secara tangan."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 [k′] of the beam-column · A2 [T] and [k] at β = 90°", "A1 [k′] bagi beam-column · A2 [T] dan [k] pada β = 90°"),
                ("A3 Worked Example 4.2: solve the reduced system, then the reactions · A4 {b′} of the beam, then N, V, M", "A3 Worked Example 4.2: selesaikan reduced system, kemudian reaction · A4 {b′} bagi beam, kemudian N, V, M"),
                ("A5 the moment diagram and a portal check (exit ticket)", "A5 rajah moment dan semakan portal (exit ticket)")],
    "recall_title": ("Recall from the beam and the truss", "Ingat semula beam dan truss"),
}

OUTCOMES = [
    ("Form the 6 × 6 local stiffness matrix [k′] of the beam-column element from the bar and beam elements, and the equivalent nodal loads {q′} of loads on a member.",
     "Membentuk local stiffness matrix [k′] 6 × 6 bagi beam-column element daripada bar dan beam element, dan equivalent nodal load {q′} bagi load pada member."),
    ("Derive the 6 × 6 transformation {d′} = [T]{d}, and evaluate [k] = [T]<sup>T</sup>[k′][T] and {r} = [T]<sup>T</sup>{r′} for a member at any angle.",
     "Menerbitkan transformation 6 × 6 {d′} = [T]{d}, dan menilai [k] = [T]<sup>T</sup>[k′][T] serta {r} = [T]<sup>T</sup>{r′} bagi member pada sebarang sudut."),
    ("Assemble a plane frame by dof numbers, impose pin, roller and fixed supports, solve for the displacements and recover the reactions.",
     "Meng-assemble plane frame mengikut nombor dof, mengenakan support pin, roller dan fixed, menyelesaikan displacement dan mendapatkan reaction."),
    ("Recover the member end forces in local axes, turn them into N, V and M, draw the moment diagram along a member, and check a frame against a classical solution.",
     "Mendapatkan member end force dalam paksi local, menukarnya kepada N, V dan M, melukis rajah moment di sepanjang member, dan menyemak frame dengan penyelesaian klasik."),
]

CANDO = [
    ("Write [k′] of a member in numbers, and its {q′} for a uniform load across it.", "Menulis [k′] bagi satu member dalam nombor, dan {q′}-nya bagi uniform load yang merentasinya."),
    ("Write [T] for any β and compute entries of [k] such as k<sub>11</sub>, k<sub>12</sub> and k<sub>13</sub>.", "Menulis [T] bagi sebarang β dan mengira entri [k] seperti k<sub>11</sub>, k<sub>12</sub> dan k<sub>13</sub>."),
    ("Assemble the rows of the free joint of a two-member frame, solve them and find the reactions.", "Meng-assemble baris bagi joint bebas sebuah frame dua member, menyelesaikannya dan mencari reaction."),
    ("From {D}, find {d′}, {b′}, N, V and M of a member, and the place and value of its largest sagging moment.", "Daripada {D}, mencari {d′}, {b′}, N, V dan M bagi satu member, serta kedudukan dan nilai sagging moment terbesarnya."),
]


def notes(A):
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("A truss member is pinned at both ends and loaded at its ends only, so it carries an axial force and nothing else. A frame is different (text §4.3, Fig. 4.7): its joints are rigid, so they pass moments from one member to the next, "
          "and loads act anywhere along the members. Each member then bends, shears and stretches at the same time.",
          "Member truss di-pin pada kedua-dua hujung dan dibebani pada hujungnya sahaja, jadi ia membawa axial force dan tiada yang lain. Frame berbeza (teks §4.3, Rajah 4.7): joint-nya rigid, jadi ia memindahkan moment dari satu member ke member seterusnya, "
          "dan load bertindak di mana-mana di sepanjang member. Setiap member kemudian melentur, mengalami shear dan memanjang pada masa yang sama.")
        + A.fig("fig_typical", "A plane frame with rigid joints (filled squares), an inclined member, fixed, roller and pin supports, a distributed load q(x) and lateral loads P<sub>1</sub>, P<sub>2</sub> (after text Fig. 4.7).", "Plane frame dengan rigid joint (segi empat berisi), satu member condong, support fixed, roller dan pin, distributed load q(x) dan load sisi P<sub>1</sub>, P<sub>2</sub> (berdasarkan teks Rajah 4.7).", 400)
        + DEF("Plane frame", "Plane frame",
              "Straight members in one plane, joined by rigid joints that keep the angle between the members, with loads at the joints and along the members. Every member carries an axial force N, a shear force V and a bending moment M.",
              "Member lurus dalam satu satah, disambung oleh rigid joint yang mengekalkan sudut di antara member, dengan load pada joint dan di sepanjang member. Setiap member membawa axial force N, shear force V dan bending moment M.")
        + H3("Bar plus beam: the beam-column element", "Bar ditambah beam: beam-column element")
        + SB(P("Nothing new has to be derived. The bar element of Chapter 2 has one axial dof per node; the Euler–Bernoulli beam element of Chapter 3 has a transverse displacement and a rotation per node. "
               "Put side by side in one member, they give the <b>beam-column element</b> with three dofs per node (text §4.3.1, Fig. 4.8):",
               "Tiada apa yang baharu perlu diterbitkan. Bar element dalam Bab 2 mempunyai satu dof axial setiap node; Euler–Bernoulli beam element dalam Bab 3 mempunyai satu transverse displacement dan satu rotation setiap node. "
               "Apabila diletakkan bersebelahan dalam satu member, kedua-duanya memberi <b>beam-column element</b> dengan tiga dof setiap node (teks §4.3.1, Rajah 4.8):"))
        + A.fig("fig_bc", "The bar element and the beam element make the beam-column element (text Fig. 4.8).", "Bar element dan beam element membentuk beam-column element (teks Rajah 4.8).", 480)
        + A.eq("f_parts") + A.eq("f_dofvec", "(4.42)")
        + SB(P("The text numbers the local dofs node by node, u, v, θ at node 1 and then at node 2, so that the two nodes look alike; v is the transverse displacement that Week 3 called w, and v<sub>h</sub> is its finite element field. The primes mark local quantities, measured along the member (x′) and across it (y′).",
               "Teks menomborkan dof local node demi node, u, v, θ pada node 1 dan kemudian pada node 2, supaya kedua-dua node kelihatan serupa; v ialah transverse displacement yang dipanggil w dalam Minggu 3, dan v<sub>h</sub> ialah medan finite element baginya. Tanda prime menunjukkan kuantiti local, diukur di sepanjang member (x′) dan merentasinya (y′)."))
        + NOTE("Why the bar part and the beam part do not mix", "Mengapa bahagian bar dan bahagian beam tidak bercampur",
               "For a straight member with small displacements, stretching it does not bend it and bending it does not stretch it: in local axes the axial and bending dofs are independent. "
               "They meet only in global axes, through [T], and at the joints. When the axial force is large enough to change the bending stiffness, the two do interact; that is buckling, in Week 6.",
               "Bagi member lurus dengan displacement kecil, meregangkannya tidak melenturkannya dan melenturkannya tidak meregangkannya: dalam paksi local, dof axial dan dof bending tidak bersandar antara satu sama lain. "
               "Kedua-duanya hanya bertemu dalam paksi global, melalui [T], dan pada joint. Apabila axial force cukup besar untuk mengubah bending stiffness, kedua-duanya berinteraksi; itulah buckling, pada Minggu 6.")
        + H3("Three global dofs per node", "Tiga dof global setiap node")
        + SB(P("In global axes every node of the frame moves along x and y and rotates. The rotation is the same quantity in both axes, since it turns about the axis normal to the plane. Following Fig. 4.10(b):",
               "Dalam paksi global, setiap node frame bergerak dalam arah x dan y serta berputar. Rotation ialah kuantiti yang sama dalam kedua-dua paksi, kerana ia berputar terhadap paksi yang normal kepada satah. Mengikut Rajah 4.10(b):"))
        + A.eq("f_gdofs") + A.eq("f_edofs")
        + KP([("Frame member = bar + beam: the beam-column element, 3 dofs per node, 6 per element.", "Member frame = bar + beam: beam-column element, 3 dof setiap node, 6 setiap element."),
              ("Local dofs (4.42): d′<sub>1</sub>, d′<sub>4</sub> axial; d′<sub>2</sub>, d′<sub>5</sub> transverse; d′<sub>3</sub>, d′<sub>6</sub> rotations.", "Dof local (4.42): d′<sub>1</sub>, d′<sub>4</sub> axial; d′<sub>2</sub>, d′<sub>5</sub> transverse; d′<sub>3</sub>, d′<sub>6</sub> rotation."),
              ("Node i: D<sub>3i−2</sub> (x), D<sub>3i−1</sub> (y), D<sub>3i</sub> (θ); n nodes give a 3n × 3n [K].", "Node i: D<sub>3i−2</sub> (x), D<sub>3i−1</sub> (y), D<sub>3i</sub> (θ); n node memberi [K] 3n × 3n.")])
        + QC("q1", "A plane frame has 4 nodes. How large is its assembled [K], and which dofs belong to node 3?", "Sebuah plane frame mempunyai 4 node. Berapakah saiz [K] yang di-assemble, dan dof yang manakah milik node 3?",
             [("a", "12 × 12; D<sub>7</sub>, D<sub>8</sub>, D<sub>9</sub>", "12 × 12; D<sub>7</sub>, D<sub>8</sub>, D<sub>9</sub>"), ("b", "8 × 8; D<sub>5</sub>, D<sub>6</sub>", "8 × 8; D<sub>5</sub>, D<sub>6</sub>"), ("c", "12 × 12; D<sub>9</sub>, D<sub>10</sub>, D<sub>11</sub>", "12 × 12; D<sub>9</sub>, D<sub>10</sub>, D<sub>11</sub>")],
             "a", "Three dofs per node: 3 × 4 = 12. Node 3 carries D<sub>3(3)−2</sub> = D<sub>7</sub>, D<sub>8</sub> and D<sub>9</sub>. Two dofs per node (8 × 8) is the truss of Week 4.",
             "Tiga dof setiap node: 3 × 4 = 12. Node 3 membawa D<sub>3(3)−2</sub> = D<sub>7</sub>, D<sub>8</sub> dan D<sub>9</sub>. Dua dof setiap node (8 × 8) ialah truss Minggu 4.")
        + QC("q1b", "How many dofs does a beam-column element have, and where do they come from?", "Berapakah bilangan dof bagi beam-column element, dan dari mana datangnya?",
             [("a", "4: two from the bar and two from the beam", "4: dua daripada bar dan dua daripada beam"), ("b", "6: two from the bar and four from the beam", "6: dua daripada bar dan empat daripada beam"), ("c", "8: four from the bar and four from the beam", "8: empat daripada bar dan empat daripada beam")],
             "b", "The bar brings the axial displacement of each node and the beam brings the deflection and the rotation of each node: three dofs per node, six per element, (4.42).",
             "Bar membawa axial displacement bagi setiap node dan beam membawa deflection serta rotation bagi setiap node: tiga dof setiap node, enam setiap element, (4.42).")
    )
    S.append(("n1", "Frames and the beam-column element", "Frame dan beam-column element", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("With the dofs ordered as in (4.42), the bar matrix (2.41a) goes into rows and columns 1 and 4, and the beam matrix (3.43) into rows and columns 2, 3, 5 and 6. Everything else is zero:",
          "Dengan dof disusun seperti dalam (4.42), matrix bar (2.41a) dimasukkan ke dalam baris dan lajur 1 dan 4, dan matrix beam (3.43) ke dalam baris dan lajur 2, 3, 5 dan 6. Selebihnya sifar:")
        + A.eq("f_kloc", "(4.43)", 0.46) + A.eq("f_kmap")
        + SB(P("Read a column as a test: column j holds the end forces that keep d′<sub>j</sub> = 1 with every other dof held at zero. Column 3, a unit rotation of end 1, needs the moments 4EI/L at end 1 and 2EI/L at end 2, and the shears ±6EI/L², exactly as in the beam of Week 3; no axial force appears.",
               "Baca satu lajur sebagai ujian: lajur j mengandungi end force yang mengekalkan d′<sub>j</sub> = 1 dengan setiap dof lain ditahan pada sifar. Lajur 3, iaitu rotation unit pada hujung 1, memerlukan moment 4EI/L pada hujung 1 dan 2EI/L pada hujung 2, serta shear ±6EI/L², sama seperti beam Minggu 3; tiada axial force muncul."))
        + OK("Checks on [k′]", "Semakan ke atas [k′]",
             "[k′] is symmetric. It is singular, with rank 3: a member that is free in the plane can translate along x′, translate along y′ and rotate as a rigid body without any force, and [k′] times each of these three motions is zero. Supports must remove them.",
             "[k′] adalah simetri. Ia singular, dengan rank 3: member yang bebas dalam satah boleh mengalami translation dalam arah x′, translation dalam arah y′ dan berputar sebagai rigid body tanpa sebarang force, dan hasil darab [k′] dengan setiap satu daripada tiga gerakan ini ialah sifar. Support mesti menghapuskannya.")
        + H3("Member loads: {r′} = {q′} + {b′}", "Load pada member: {r′} = {q′} + {b′}")
        + SB(P("The right-hand side splits as in Chapters 2 and 3: {q′}, the equivalent nodal loads of whatever acts along the member, and {b′}, the forces the joints apply to its ends.",
               "Sebelah kanan dipecahkan seperti dalam Bab 2 dan 3: {q′}, equivalent nodal load bagi apa sahaja yang bertindak di sepanjang member, dan {b′}, force yang dikenakan oleh joint pada hujungnya."))
        + A.eq("f_rloc", "(4.44)")
        + SB(P("Rows 1 and 4 take the bar’s loads (2.42b), rows 2, 3, 5, 6 the beam’s (3.45). For a uniform load q across the member and q<sub>x</sub> along it, and for a point load P across (P<sub>x</sub> along) at a distance a from node 1:",
               "Baris 1 dan 4 mengambil load bar (2.42b), baris 2, 3, 5, 6 load beam (3.45). Bagi uniform load q yang merentasi member dan q<sub>x</sub> di sepanjangnya, serta bagi point load P yang merentasi (P<sub>x</sub> di sepanjang) pada jarak a dari node 1:"))
        + A.eq("f_quni", "(2.42b), (3.45)") + A.eq("f_qpt")
        + NOTE("Signs of a member load", "Tanda bagi load pada member",
               "q is positive along +y′, the member’s own transverse axis. On a member with β = 0, y′ points up, so a downward load is negative: the text’s MATLAB code writes q = −5. "
               "A load applied at a joint is not a member load; it goes straight into the global {R} after assembly (text, below Fig. 4.10).",
               "q positif dalam arah +y′, iaitu paksi melintang member itu sendiri. Pada member dengan β = 0, y′ menghala ke atas, jadi load ke bawah adalah negatif: kod MATLAB dalam teks menulis q = −5. "
               "Load yang dikenakan pada joint bukan load pada member; ia terus dimasukkan ke dalam {R} global selepas assembly (teks, di bawah Rajah 4.10).")
        + H3("Worked Example 4.2: the element matrices", "Worked Example 4.2: element matrix")
        + SB(P("The frame of the text’s §4.3.3 is an L: a 5 m column pinned at node 1, a 4 m beam clamped at node 3, 10 kN sideways at the knee and 5 kN m<sup>−1</sup> down on the beam; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², I = 1.333 × 10<sup>−4</sup> m⁴ for both members.",
               "Frame dalam §4.3.3 teks berbentuk L: tiang 5 m di-pin pada node 1, beam 4 m di-clamp pada node 3, 10 kN ke sisi pada knee dan 5 kN m<sup>−1</sup> ke bawah pada beam; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², I = 1.333 × 10<sup>−4</sup> m⁴ bagi kedua-dua member."))
        + A.fig("fig_we", "Worked Example 4.2 (text Fig. 4.10): the frame, and its nodes, elements and dofs.", "Worked Example 4.2 (teks Rajah 4.10): frame, serta node, element dan dof-nya.", 600)
        + NOTE("A misprint in the caption of Fig. 4.10", "Salah cetak dalam kapsyen Rajah 4.10",
               "The caption gives I = 1 × 10<sup>−4</sup> m⁴, but every printed matrix and the MATLAB code of §4.4.2 use I = 1.333 × 10<sup>−4</sup> m⁴: 12EI/L³ for the 5 m column is 2.56 × 10³, while 1 × 10<sup>−4</sup> would give 1.92 × 10³. Use 1.333 × 10<sup>−4</sup>.",
               "Kapsyen memberi I = 1 × 10<sup>−4</sup> m⁴, tetapi setiap matrix yang dicetak dan kod MATLAB dalam §4.4.2 menggunakan I = 1.333 × 10<sup>−4</sup> m⁴: 12EI/L³ bagi tiang 5 m ialah 2.56 × 10³, manakala 1 × 10<sup>−4</sup> akan memberi 1.92 × 10³. Gunakan 1.333 × 10<sup>−4</sup>.")
        + A.eq("f_we_coef") + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_k1L", None, 0.46) + A.eq("f_we_k1R", "(4.52)", 0.46) + '</div>') + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_k2L", None, 0.46) + A.eq("f_we_k2R", "(4.54)", 0.46) + '</div>')
        + SB(P("Only element 2 carries a member load. With q = −5 and L = 4:", "Hanya element 2 membawa load pada member. Dengan q = −5 dan L = 4:"))
        + A.eq("f_we_q") + A.eq("f_we_r")
        + SB(P("b′<sup>1</sup><sub>1</sub>, b′<sup>1</sup><sub>2</sub> (at the pin) and b′<sup>2</sup><sub>4</sub>, b′<sup>2</sup><sub>5</sub>, b′<sup>2</sup><sub>6</sub> (at the clamp) are unknown end forces at supports; the end forces at the knee cancel between the two members when they are assembled, as at every joint without a load.",
               "b′<sup>1</sup><sub>1</sub>, b′<sup>1</sup><sub>2</sub> (pada pin) dan b′<sup>2</sup><sub>4</sub>, b′<sup>2</sup><sub>5</sub>, b′<sup>2</sup><sub>6</sub> (pada clamp) ialah end force yang tidak diketahui pada support; end force pada knee saling membatalkan di antara dua member apabila di-assemble, seperti pada setiap joint tanpa load."))
        + MINI("fr-load")
        + MORE("frame-joint")
        + KP([("[k′] (4.43): bar terms EA/L in rows/columns 1, 4; beam terms 12EI/L³, 6EI/L², 4EI/L, 2EI/L in 2, 3, 5, 6.", "[k′] (4.43): term bar EA/L dalam baris/lajur 1, 4; term beam 12EI/L³, 6EI/L², 4EI/L, 2EI/L dalam 2, 3, 5, 6."),
              ("{r′} = {q′} + {b′}; uniform q across: {0, qL/2, qL²/12, 0, qL/2, −qL²/12}.", "{r′} = {q′} + {b′}; q seragam merentasi: {0, qL/2, qL²/12, 0, qL/2, −qL²/12}."),
              ("q is positive along +y′; joint loads go straight into {R}.", "q positif dalam arah +y′; joint load terus ke dalam {R}."),
              ("Worked Example 4.2 uses I = 1.333 × 10<sup>−4</sup> m⁴ (the caption’s 10<sup>−4</sup> is a misprint).", "Worked Example 4.2 menggunakan I = 1.333 × 10<sup>−4</sup> m⁴ (10<sup>−4</sup> dalam kapsyen ialah salah cetak).")])
        + QC("q2", "A 6 m member with β = 0 carries 8 kN m<sup>−1</sup> downward. What are q′<sub>2</sub> and q′<sub>3</sub>?", "Satu member 6 m dengan β = 0 membawa 8 kN m<sup>−1</sup> ke bawah. Berapakah q′<sub>2</sub> dan q′<sub>3</sub>?",
             [("a", "−24 kN and −24 kN m", "−24 kN dan −24 kN m"), ("b", "24 kN and 24 kN m", "24 kN dan 24 kN m"), ("c", "−24 kN and −48 kN m", "−24 kN dan −48 kN m")],
             "a", "q = −8 (downward on a β = 0 member): qL/2 = −8(6)/2 = −24 kN and qL²/12 = −8(36)/12 = −24 kN m. At node 2, q′<sub>6</sub> = −qL²/12 = +24 kN m.",
             "q = −8 (ke bawah pada member β = 0): qL/2 = −8(6)/2 = −24 kN dan qL²/12 = −8(36)/12 = −24 kN m. Pada node 2, q′<sub>6</sub> = −qL²/12 = +24 kN m.")
        + QC("q2b", "In the local matrix [k′], what is the entry k′<sub>12</sub>, which links the axial dof 1 to the transverse dof 2?", "Dalam local matrix [k′], berapakah entri k′<sub>12</sub>, yang mengaitkan dof axial 1 dengan dof melintang 2?",
             [("a", "0", "0"), ("b", "EA/L", "EA/L"), ("c", "6EI/L²", "6EI/L²")],
             "a", "In local axes the bar and the beam do not act on each other: rows and columns 1 and 4 hold the bar matrix, rows and columns 2, 3, 5 and 6 the beam matrix, and every bar–beam entry is zero. The coupling appears only after the member is turned, through [T].",
             "Dalam paksi local, bar dan beam tidak saling mempengaruhi: baris dan lajur 1 dan 4 memuatkan bar matrix, baris dan lajur 2, 3, 5 dan 6 memuatkan beam matrix, dan setiap entri bar–beam ialah sifar. Gandingan hanya muncul selepas member diputar, melalui [T].")
    )
    S.append(("n2", "The local stiffness matrix [k′] and member loads", "Local stiffness matrix [k′] dan load pada member", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("The members of a frame point in different directions, so, as in the truss, their local dofs must be turned into global ones before they can be added at a joint (text §4.3.2, Fig. 4.9). "
          "At each node the two translations project exactly as for the inclined bar, and the rotation does not change: it turns about the axis normal to the plane, which is the same in both sets of axes.",
          "Member frame menghala ke arah yang berbeza, jadi, seperti dalam truss, dof local-nya mesti ditukar kepada dof global sebelum boleh dicampurkan pada satu joint (teks §4.3.2, Rajah 4.9). "
          "Pada setiap node, dua translation diunjurkan sama seperti bar condong, dan rotation tidak berubah: ia berputar terhadap paksi yang normal kepada satah, yang sama dalam kedua-dua set paksi.")
        + A.fig("fig_incl", "An inclined beam-column: global dofs d<sub>1</sub> … d<sub>6</sub>, local dofs d′<sub>1</sub> … d′<sub>6</sub>, and the projection that gives d′<sub>1</sub> (text Fig. 4.9).", "Beam-column condong: dof global d<sub>1</sub> … d<sub>6</sub>, dof local d′<sub>1</sub> … d′<sub>6</sub>, dan unjuran yang memberi d′<sub>1</sub> (teks Rajah 4.9).", 620)
        + A.eq("f_proj", "(4.48)")
        + SB(P("In matrix form, with c = cos β and s = sin β, β measured anticlockwise from the global x axis to the member, pointing from its node 1 to its node 2:",
               "Dalam bentuk matrix, dengan c = cos β dan s = sin β, β diukur lawan arah jam dari paksi global x ke member, menghala dari node 1 ke node 2-nya:"))
        + A.eq("f_T", "(4.51)") + A.eq("f_trans", "(4.45)–(4.47)")
        + SB(P("The derivation is the truss one, word for word: forces transform like displacements, and [T]<sup>−1</sup> = [T]<sup>T</sup> because [T] only rotates.",
               "Penerbitannya sama seperti truss, perkataan demi perkataan: force ditransformasikan seperti displacement, dan [T]<sup>−1</sup> = [T]<sup>T</sup> kerana [T] hanya memutar."))
        + A.eq("f_derive")
        + OK("[T] is orthogonal", "[T] adalah orthogonal",
             "Each 3 × 3 block of [T] is a rotation, so [T]<sup>T</sup>[T] = [I]. Two uses: {d} = [T]<sup>T</sup>{d′} turns local displacements back into global ones, and [k] keeps the symmetry and the three rigid-body motions of [k′].",
             "Setiap blok 3 × 3 dalam [T] ialah rotation, jadi [T]<sup>T</sup>[T] = [I]. Dua kegunaan: {d} = [T]<sup>T</sup>{d′} menukar displacement local kembali kepada global, dan [k] mengekalkan simetri serta tiga gerakan rigid body bagi [k′].")
        + H3("What [k] looks like", "Rupa [k]")
        + SB(P("Multiplying out (4.47) mixes the bar and beam terms in the translational rows. The node-1 block of [k] is", "Mendarab (4.47) mencampurkan term bar dan beam dalam baris translation. Blok node 1 bagi [k] ialah"))
        + A.eq("f_kblock")
        + SB(P("and the other blocks follow the same pattern with the signs of [k′]. At β = 0, [k] = [k′]. At β = 90°, c = 0 and s = 1, and the axial term EA/L moves from the x row to the y row:",
               "dan blok-blok lain mengikut corak yang sama dengan tanda [k′]. Pada β = 0, [k] = [k′]. Pada β = 90°, c = 0 dan s = 1, dan term axial EA/L berpindah dari baris x ke baris y:"))
        + A.eq("f_T90") + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_kg1L", None, 0.46) + A.eq("f_we_kg1R", "(4.56)", 0.46) + '</div>')
        + SB(P("That is element 1 of Worked Example 4.2, the column: 2.56 × 10³ = 12EI/L³ at k<sub>11</sub> (sideways bending of the column), 1600 × 10³ = EA/L at k<sub>22</sub> (its axial stiffness, now vertical), and −6.40 × 10³ at k<sub>13</sub>. Element 2 has β = 0, so [k]<sup>2</sup> = [k′]<sup>2</sup>, (4.58).",
               "Itulah element 1 dalam Worked Example 4.2, iaitu tiang: 2.56 × 10³ = 12EI/L³ pada k<sub>11</sub> (bending sisi tiang), 1600 × 10³ = EA/L pada k<sub>22</sub> (axial stiffness-nya, kini menegak), dan −6.40 × 10³ pada k<sub>13</sub>. Element 2 mempunyai β = 0, jadi [k]<sup>2</sup> = [k′]<sup>2</sup>, (4.58)."))
        + H3("Loads too: {r} = [T]<sup>T</sup>{r′}", "Load juga: {r} = [T]<sup>T</sup>{r′}")
        + SB(P("The end forces of the column at the pin, written in global axes, are the support reactions there:", "End force tiang pada pin, ditulis dalam paksi global, ialah reaction support di situ:"))
        + A.eq("f_r57")
        + NOTE("A misprint in (4.57)", "Salah cetak dalam (4.57)",
               "The text’s middle vector, {b′<sup>1</sup><sub>2</sub>, −b′<sup>1</sup><sub>1</sub>, 0, …}, is [T]{r′}, not [T]<sup>T</sup>{r′}. With [T]<sup>T</sup> it is {−b′<sup>1</sup><sub>2</sub>, b′<sup>1</sup><sub>1</sub>, 0, …}, so B<sub>1</sub> = −b′<sup>1</sup><sub>2</sub> = 0.49 kN and B<sub>2</sub> = b′<sup>1</sup><sub>1</sub> = 8.42 kN, which are the values the text prints later in (4.66) and (4.70).",
               "Vektor tengah dalam teks, {b′<sup>1</sup><sub>2</sub>, −b′<sup>1</sup><sub>1</sub>, 0, …}, ialah [T]{r′}, bukan [T]<sup>T</sup>{r′}. Dengan [T]<sup>T</sup> ia menjadi {−b′<sup>1</sup><sub>2</sub>, b′<sup>1</sup><sub>1</sub>, 0, …}, jadi B<sub>1</sub> = −b′<sup>1</sup><sub>2</sub> = 0.49 kN dan B<sub>2</sub> = b′<sup>1</sup><sub>1</sub> = 8.42 kN, iaitu nilai yang dicetak oleh teks kemudian dalam (4.66) dan (4.70).")
        + H3("A load given in global directions", "Load yang diberi dalam arah global")
        + SB(P("Self-weight on a sloping rafter, or snow on a roof, acts vertically, not across the member. Resolve it into local components first, then form {q′}:",
               "Berat sendiri pada rafter condong, atau salji pada bumbung, bertindak menegak, bukan merentasi member. Leraikan ia kepada komponen local dahulu, kemudian bentuk {q′}:"))
        + A.eq("f_gload") + A.eq("f_gload_r")
        + SB(P("The global nodal forces turn out to be just half the total load at each end; only the moments, qL²/12, use the component across the member. Example 3 uses this on a member at 36.87°.",
               "Nodal force global ternyata hanya separuh daripada jumlah load pada setiap hujung; hanya moment, qL²/12, menggunakan komponen yang merentasi member. Contoh 3 menggunakannya pada member pada 36.87°."))
        + MINI("fr-T")
        + TRY("rot90")
        + MORE("frame-tkt")
        + KP([("[T] (4.51): the bar’s 2 × 2 rotation on the translations of each node, 1 on each rotation.", "[T] (4.51): rotation 2 × 2 bar pada translation setiap node, 1 pada setiap rotation."),
              ("{d′} = [T]{d}, {r} = [T]<sup>T</sup>{r′}, [k] = [T]<sup>T</sup>[k′][T]; [T]<sup>−1</sup> = [T]<sup>T</sup>.", "{d′} = [T]{d}, {r} = [T]<sup>T</sup>{r′}, [k] = [T]<sup>T</sup>[k′][T]; [T]<sup>−1</sup> = [T]<sup>T</sup>."),
              ("β = 90°: EA/L and 12EI/L³ swap rows; Worked Example 4.2: k<sub>11</sub> = 2.56, k<sub>22</sub> = 1600, k<sub>13</sub> = −6.40 (× 10³).", "β = 90°: EA/L dan 12EI/L³ bertukar baris; Worked Example 4.2: k<sub>11</sub> = 2.56, k<sub>22</sub> = 1600, k<sub>13</sub> = −6.40 (× 10³)."),
              ("(4.57) prints [T]{r′}; the correct [T]<sup>T</sup>{r′} gives B<sub>1</sub> = −b′<sub>2</sub>, B<sub>2</sub> = b′<sub>1</sub>.", "(4.57) mencetak [T]{r′}; [T]<sup>T</sup>{r′} yang betul memberi B<sub>1</sub> = −b′<sub>2</sub>, B<sub>2</sub> = b′<sub>1</sub>.")])
        + QC("q3", "A column (β = 90°) has EA/L = 1600 × 10³ kN m<sup>−1</sup> and 12EI/L³ = 2.56 × 10³ kN m<sup>−1</sup>. Which entry of its global [k] equals EA/L?", "Satu tiang (β = 90°) mempunyai EA/L = 1600 × 10³ kN m<sup>−1</sup> dan 12EI/L³ = 2.56 × 10³ kN m<sup>−1</sup>. Entri [k] global yang manakah sama dengan EA/L?",
             [("a", "k<sub>11</sub>", "k<sub>11</sub>"), ("b", "k<sub>22</sub>", "k<sub>22</sub>"), ("c", "k<sub>33</sub>", "k<sub>33</sub>")],
             "b", "k<sub>22</sub> = (EA/L)s² + (12EI/L³)c² = EA/L at s = 1: the column’s axial stiffness now acts along global y. k<sub>11</sub> = 12EI/L³ and k<sub>33</sub> = 4EI/L.",
             "k<sub>22</sub> = (EA/L)s² + (12EI/L³)c² = EA/L pada s = 1: axial stiffness tiang kini bertindak dalam arah global y. k<sub>11</sub> = 12EI/L³ dan k<sub>33</sub> = 4EI/L.")
        + QC("q3b", "When a member is turned by β, what does [T] do to the rotation dof θ of a node?", "Apabila satu member diputar sebanyak β, apakah yang dilakukan oleh [T] kepada dof rotation θ bagi satu node?",
             [("a", "Nothing: θ is the same in local and global axes", "Tiada apa: θ adalah sama dalam paksi local dan global"), ("b", "It multiplies θ by c", "Ia mendarab θ dengan c"), ("c", "It multiplies θ by s", "Ia mendarab θ dengan s")],
             "a", "The rotation is about the axis out of the plane, which the turn does not change, so the third and sixth rows of [T] are (0, 0, 1, …). That is why k<sub>33</sub> = 4EI/L at every angle; only the x and y dofs are mixed by c and s.",
             "Rotation adalah terhadap paksi yang keluar dari satah, yang tidak berubah apabila member diputar, jadi baris ketiga dan keenam [T] ialah (0, 0, 1, …). Sebab itu k<sub>33</sub> = 4EI/L pada setiap sudut; hanya dof x dan y yang dicampur oleh c dan s.")
    )
    S.append(("n3", "The 6 × 6 transformation", "Transformation 6 × 6", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("From here on the frame is a truss with three dofs per node (text: “follows the same procedure previously outlined for truss system”). Each element’s six dofs are mapped to global dof numbers and its [k] is added into [K]:",
          "Mulai sini frame ialah truss dengan tiga dof setiap node (teks: “mengikut prosedur yang sama seperti yang digariskan untuk sistem truss”). Enam dof setiap element dipetakan kepada nombor dof global dan [k]-nya ditambah ke dalam [K]:")
        + A.eq("f_we_map")
        + A.fig("fig_Kmap", "The assembled [K] of Worked Example 4.2 (× 10³), coloured by element; the supports strike rows and columns 1, 2, 7, 8, 9.", "[K] yang di-assemble bagi Worked Example 4.2 (× 10³), diwarnakan mengikut element; support membuang baris dan lajur 1, 2, 7, 8, 9.", 400)
        + A.eq("f_we_K", "(4.60)") + A.eq("f_K44")
        + SB(P("Only node 2 is shared, so only rows and columns 4, 5, 6 receive two contributions. K<sub>44</sub> adds the column’s sideways bending stiffness, 2.56, to the beam’s axial stiffness, 2000: the beam, braced by the clamp, holds the knee against sway.",
               "Hanya node 2 dikongsi, jadi hanya baris dan lajur 4, 5, 6 menerima dua sumbangan. K<sub>44</sub> menambah bending stiffness sisi tiang, 2.56, kepada axial stiffness beam, 2000: beam, yang ditahan oleh clamp, menahan knee daripada sway."))
        + H3("The load vector", "Load vector")
        + SB(P("Member loads enter as [T]<sup>T</sup>{q′} at their element’s dofs, joint loads go straight in, and the unknown reactions B sit at the restrained dofs:",
               "Load pada member masuk sebagai [T]<sup>T</sup>{q′} pada dof element-nya, joint load terus dimasukkan, dan reaction B yang tidak diketahui berada pada dof yang ditahan:"))
        + A.eq("f_we_R", "(4.61)")
        + H3("Supports", "Support")
        + A.eq("f_supp")
        + SB(P("Node 1 is pinned: D<sub>1</sub> = D<sub>2</sub> = 0, but the column may rotate there, so D<sub>3</sub> is an unknown. Node 3 is clamped: D<sub>7</sub> = D<sub>8</sub> = D<sub>9</sub> = 0. That leaves four unknowns, D<sub>3</sub> … D<sub>6</sub>. "
               "Strike rows and columns 1, 2, 7, 8, 9:",
               "Node 1 di-pin: D<sub>1</sub> = D<sub>2</sub> = 0, tetapi tiang boleh berputar di situ, jadi D<sub>3</sub> ialah unknown. Node 3 di-clamp: D<sub>7</sub> = D<sub>8</sub> = D<sub>9</sub> = 0. Tinggal empat unknown, D<sub>3</sub> … D<sub>6</sub>. "
               "Buang baris dan lajur 1, 2, 7, 8, 9:"))
        + A.eq("f_we_red", "(4.63)") + A.eq("f_we_D", "(4.64)")
        + NOTE("A pin is a free rotation, not a zero one", "Pin ialah rotation bebas, bukan rotation sifar",
               "Leaving D<sub>3</sub> free is what makes the moment at the pin zero: the row of D<sub>3</sub> says the sum of moments there is zero. Fixing D<sub>3</sub> as well would turn the pin into a clamp and change every answer.",
               "Membiarkan D<sub>3</sub> bebas itulah yang menjadikan moment pada pin sifar: baris D<sub>3</sub> menyatakan jumlah moment di situ sifar. Menetapkan D<sub>3</sub> juga akan menukar pin kepada clamp dan mengubah setiap jawapan.")
        + H3("Reactions", "Reaction")
        + SB(P("The struck rows were not used to solve, so they are still available: put {D} into them and subtract the known loads.", "Baris yang dibuang tidak digunakan untuk menyelesaikan, jadi ia masih boleh digunakan: masukkan {D} ke dalamnya dan tolak load yang diketahui."))
        + A.eq("f_we_B", "(4.65)–(4.66)") + A.eq("f_we_B1")
        + NOTE("A misprint in (4.65)", "Salah cetak dalam (4.65)",
               "Its left side should hold the reactions alone, {B<sub>1</sub>, B<sub>2</sub>, 0, 0, 0, 0, B<sub>7</sub>, B<sub>8</sub>, B<sub>9</sub>}, and the subtracted vector all the known loads, including the 10 kN at D<sub>4</sub>. Only rows 1, 2, 7, 8, 9 are used, and those are right, so (4.66) is correct.",
               "Sebelah kirinya sepatutnya mengandungi reaction sahaja, {B<sub>1</sub>, B<sub>2</sub>, 0, 0, 0, 0, B<sub>7</sub>, B<sub>8</sub>, B<sub>9</sub>}, dan vektor yang ditolak mengandungi semua load yang diketahui, termasuk 10 kN pada D<sub>4</sub>. Hanya baris 1, 2, 7, 8, 9 digunakan, dan baris itu betul, jadi (4.66) adalah betul.")
        + OK("Whole-frame equilibrium", "Equilibrium keseluruhan frame",
             "Three equations, and the reactions must pass all three:", "Tiga persamaan, dan reaction mesti memenuhi ketiga-tiganya:")
        + A.eq("f_we_eq")
        + MINI("fr-solve")
        + TRY("we42")
        + KP([("Assemble by dof numbers {3i−2, 3i−1, 3i, 3j−2, 3j−1, 3j}; shared nodes add.", "Assemble mengikut nombor dof {3i−2, 3i−1, 3i, 3j−2, 3j−1, 3j}; node yang dikongsi dicampurkan."),
              ("Pin: D<sub>3i−2</sub> = D<sub>3i−1</sub> = 0 (rotation free); fixed: all three zero; roller on a level surface: D<sub>3i−1</sub> = 0.", "Pin: D<sub>3i−2</sub> = D<sub>3i−1</sub> = 0 (rotation bebas); fixed: ketiga-tiganya sifar; roller pada permukaan rata: D<sub>3i−1</sub> = 0."),
              ("Worked Example 4.2: K<sub>44</sub> = 2003 × 10³; D<sub>3</sub> = 7.62 × 10<sup>−5</sup>, D<sub>4</sub> = 5.25 × 10<sup>−6</sup>, D<sub>5</sub> = −5.26 × 10<sup>−6</sup>, D<sub>6</sub> = −1.55 × 10<sup>−4</sup>.", "Worked Example 4.2: K<sub>44</sub> = 2003 × 10³; D<sub>3</sub> = 7.62 × 10<sup>−5</sup>, D<sub>4</sub> = 5.25 × 10<sup>−6</sup>, D<sub>5</sub> = −5.26 × 10<sup>−6</sup>, D<sub>6</sub> = −1.55 × 10<sup>−4</sup>."),
              ("Reactions B = [K]{D} − {R}: 0.49, 8.42, −10.49, 11.58 kN, −8.79 kN m; check ΣF<sub>x</sub>, ΣF<sub>y</sub>, ΣM.", "Reaction B = [K]{D} − {R}: 0.49, 8.42, −10.49, 11.58 kN, −8.79 kN m; semak ΣF<sub>x</sub>, ΣF<sub>y</sub>, ΣM.")])
        + QC("q4", "In Worked Example 4.2, why is D<sub>3</sub> kept as an unknown?", "Dalam Worked Example 4.2, mengapa D<sub>3</sub> dikekalkan sebagai unknown?",
             [("a", "A pin stops the translations but lets the member rotate", "Pin menahan translation tetapi membenarkan member berputar"), ("b", "D<sub>3</sub> is a joint load", "D<sub>3</sub> ialah joint load"), ("c", "Node 1 is clamped", "Node 1 di-clamp")],
             "a", "A pin gives D<sub>1</sub> = D<sub>2</sub> = 0 only. The rotation D<sub>3</sub> = 7.62 × 10<sup>−5</sup> rad comes out of the solution, and with it a zero moment at the pin, b′<sup>1</sup><sub>3</sub> = 0.",
             "Pin hanya memberi D<sub>1</sub> = D<sub>2</sub> = 0. Rotation D<sub>3</sub> = 7.62 × 10<sup>−5</sup> rad diperoleh daripada penyelesaian, dan bersamanya moment sifar pada pin, b′<sup>1</sup><sub>3</sub> = 0.")
        + QC("q4b", "Node 3 of a plane frame is a fixed support. Which dofs are zero?", "Node 3 bagi sebuah plane frame ialah fixed support. Dof manakah yang sifar?",
             [("a", "D<sub>7</sub> and D<sub>8</sub>", "D<sub>7</sub> dan D<sub>8</sub>"), ("b", "D<sub>7</sub>, D<sub>8</sub> and D<sub>9</sub>", "D<sub>7</sub>, D<sub>8</sub> dan D<sub>9</sub>"), ("c", "D<sub>9</sub> only", "D<sub>9</sub> sahaja")],
             "b", "Node i owns D<sub>3i−2</sub>, D<sub>3i−1</sub> and D<sub>3i</sub>, so node 3 owns 7, 8 and 9, and a fixed support holds all three. Holding only D<sub>7</sub> and D<sub>8</sub> would be a pin, which leaves the rotation free.",
             "Node i memiliki D<sub>3i−2</sub>, D<sub>3i−1</sub> dan D<sub>3i</sub>, jadi node 3 memiliki 7, 8 dan 9, dan fixed support menahan ketiga-tiganya. Menahan D<sub>7</sub> dan D<sub>8</sub> sahaja ialah pin, yang membiarkan rotation bebas.")
    )
    S.append(("n4", "Assembly, supports, solution and reactions", "Assembly, support, penyelesaian dan reaction", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("The global {D} is only half of an answer: a designer needs the forces inside each member. Pick each element’s dofs out of {D}, turn them into local axes, and the element equation gives the end forces (text, after (4.68)):",
          "{D} global hanyalah separuh daripada jawapan: pereka bentuk memerlukan force di dalam setiap member. Pilih dof setiap element daripada {D}, tukarkannya ke paksi local, dan persamaan element memberi end force (teks, selepas (4.68)):")
        + A.eq("f_back")
        + A.eq("f_we_d1", "(4.69)") + A.eq("f_we_b1", "(4.70)")
        + A.eq("f_we_d2", "(4.71)") + A.eq("f_we_b2", "(4.72)") + A.eq("f_we_b2row")
        + NOTE("Two slips in the text around (4.69)–(4.72)", "Dua kesilapan dalam teks sekitar (4.69)–(4.72)",
               "The sentences before (4.70) and (4.72) say the local forces follow from Eq. (4.45); they follow from Eq. (4.8), [k′]{d′} = {r′} with {r′} = {q′} + {b′} (2.37), rearranged as {b′} = [k′]{d′} − {q′}. And Table 4.4 is titled “local dofs” but lists the global D<sub>1</sub> … D<sub>9</sub>, with garbled labels; the local dofs of element 1 at node 2 are d′<sub>4</sub> = D<sub>5</sub> = −5.26 × 10<sup>−6</sup> and d′<sub>5</sub> = −D<sub>4</sub> = −5.25 × 10<sup>−6</sup>.",
               "Ayat sebelum (4.70) dan (4.72) menyatakan force local diperoleh daripada Eq. (4.45); sebenarnya ia diperoleh daripada Eq. (4.8), [k′]{d′} = {r′} dengan {r′} = {q′} + {b′} (2.37), yang disusun semula sebagai {b′} = [k′]{d′} − {q′}. Dan Jadual 4.4 bertajuk “local dofs” tetapi menyenaraikan D<sub>1</sub> … D<sub>9</sub> global, dengan label yang bercampur aduk; dof local element 1 pada node 2 ialah d′<sub>4</sub> = D<sub>5</sub> = −5.26 × 10<sup>−6</sup> dan d′<sub>5</sub> = −D<sub>4</sub> = −5.25 × 10<sup>−6</sup>.")
        + H3("From {b′} to N, V and M", "Daripada {b′} kepada N, V dan M")
        + SB(P("{b′} are the forces the joints apply to the member, in the positive local directions at both ends. A designer wants the internal forces with the usual signs instead: tension positive, V = dM/dx, sagging positive. The text stops at {b′}; the step below is added here and used by the course code and the Frame Explorer:",
               "{b′} ialah force yang dikenakan oleh joint pada member, dalam arah local positif pada kedua-dua hujung. Pereka bentuk pula mahukan force dalaman dengan tanda biasa: tension positif, V = dM/dx, sagging positif. Teks berhenti pada {b′}; langkah di bawah ditambah di sini dan digunakan oleh kod kursus serta Frame Explorer:"))
        + A.fig("fig_signs", "End forces {b′} in local axes, and N, V, M with the structural signs.", "End force {b′} dalam paksi local, dan N, V, M dengan tanda struktur.", 620)
        + A.eq("f_endact")
        + SB(P("Between the ends, statics of the part of the member from node 1 to x gives the actions everywhere, exactly, for a uniform load q across and q<sub>x</sub> along:",
               "Di antara hujung, statik bahagian member dari node 1 hingga x memberi tindakan di mana-mana, dengan tepat, bagi uniform load q yang merentasi dan q<sub>x</sub> di sepanjang member:"))
        + A.eq("f_along")
        + NOTE("Which face is “sagging” on a column?", "Muka manakah “sagging” pada tiang?",
               "Sagging means tension on the −y′ face. For a member with β = 0 that is the underside; for a column going up (β = 90°) it is the right-hand face. Draw the moment diagram on the tension side and the signs take care of themselves.",
               "Sagging bermaksud tension pada muka −y′. Bagi member dengan β = 0 itu ialah bahagian bawah; bagi tiang yang menghala ke atas (β = 90°) ia ialah muka sebelah kanan. Lukis rajah moment pada sisi tension dan tanda akan menjadi betul dengan sendirinya.")
        + H3("Worked Example 4.2: N, V, M", "Worked Example 4.2: N, V, M")
        + A.eq("f_we_col") + A.eq("f_we_beam")
        + A.fig("fig_we_NVM", "Worked Example 4.2: bending moment on the tension side, shear and axial force.", "Worked Example 4.2: bending moment pada sisi tension, shear dan axial force.", 720)
        + A.eq("f_joint")
        + SB(P("Both members are in compression: the column carries the 8.42 kN that the beam hands to it at the knee, and the beam is pushed by the 10 kN sideways load plus the 0.49 kN with which the pin pushes the foot of the column the same way (B<sub>1</sub> = +0.49). "
               "The knee moment is small, −2.47 kN m, because the pinned column is flexible in bending compared with the clamped beam.",
               "Kedua-dua member dalam compression: tiang membawa 8.42 kN yang diserahkan oleh beam pada knee, dan beam ditolak oleh load sisi 10 kN ditambah 0.49 kN yang dikenakan oleh pin pada kaki tiang dalam arah yang sama (B<sub>1</sub> = +0.49). "
               "Moment pada knee kecil, −2.47 kN m, kerana tiang yang di-pin kurang kaku dari segi lenturan berbanding beam yang di-clamp."))
        + A.fig("fig_we_def", "Worked Example 4.2 deformed (exact shape inside each member; compare text Fig. 4.11).", "Worked Example 4.2 selepas berubah bentuk (bentuk tepat di dalam setiap member; bandingkan teks Rajah 4.11).", 400)
        + H3("Why M comes from statics, not from EI d²v/dx²", "Mengapa M diperoleh daripada statik, bukan daripada EI d²v/dx²")
        + SB(P("The element’s own curvature, EI d²v<sub>h</sub>/dx² from the Hermite cubic, is a straight line in each element: one element per member cannot follow the parabola of M under a uniform load. "
               "Statics from {b′} is exact on any mesh, because the nodal values are exact (Euler–Bernoulli elements with consistent loads). EI d²v<sub>h</sub>/dx² converges to M only as the member is split into more elements, its error falling as h².",
               "Kelengkungan element itu sendiri, EI d²v<sub>h</sub>/dx² daripada Hermite cubic, ialah garis lurus dalam setiap element: satu element setiap member tidak dapat mengikut parabola M di bawah uniform load. "
               "Statik daripada {b′} tepat pada sebarang mesh, kerana nilai nodal adalah tepat (Euler–Bernoulli element dengan consistent load). EI d²v<sub>h</sub>/dx² hanya menumpu kepada M apabila member dibahagi kepada lebih banyak element, dengan ralatnya jatuh mengikut h²."))
        + A.fig("fig_beamM", "Along the beam of Worked Example 4.2: M(x) from {b′}, EI d²v<sub>h</sub>/dx² with 1, 2, 4 elements, and V(x).", "Di sepanjang beam Worked Example 4.2: M(x) daripada {b′}, EI d²v<sub>h</sub>/dx² dengan 1, 2, 4 element, dan V(x).", 640)
        + NOTE("Tables 4.4–4.6: the “Software” column", "Jadual 4.4–4.6: lajur “Software”",
               "The “Software” reactions (0.50, 8.43, −10.50, 11.58, −8.78) match a run with the caption’s I = 1 × 10<sup>−4</sup> m⁴, apart from B<sub>2</sub>:", "Reaction “Software” (0.50, 8.43, −10.50, 11.58, −8.78) sepadan dengan pengiraan menggunakan I = 1 × 10<sup>−4</sup> m⁴ dalam kapsyen, kecuali B<sub>2</sub>:")
        + A.eq("f_soft")
        + SB(P("In Table 4.6, the “Software” b′<sup>1</sup><sub>4</sub> = −4.43 should read −8.43: an unloaded column has a constant axial force, so b′<sub>4</sub> = −b′<sub>1</sub>. The “Software” D<sub>4</sub>, D<sub>5</sub> of Table 4.4 (±5.00 × 10<sup>−6</sup>) are not reproduced with either I.",
               "Dalam Jadual 4.6, b′<sup>1</sup><sub>4</sub> “Software” = −4.43 sepatutnya −8.43: tiang tanpa load mempunyai axial force yang malar, jadi b′<sub>4</sub> = −b′<sub>1</sub>. D<sub>4</sub>, D<sub>5</sub> “Software” dalam Jadual 4.4 (±5.00 × 10<sup>−6</sup>) tidak dapat dihasilkan semula dengan mana-mana I."))
        + MINI("fr-nvm")
        + TRY("sag")
        + KP([("{d}<sup>e</sup> from {D} → {d′} = [T]{d} → {b′} = [k′]{d′} − {q′}, from (4.8) with {r′} = {q′} + {b′}.", "{d}<sup>e</sup> daripada {D} → {d′} = [T]{d} → {b′} = [k′]{d′} − {q′}, daripada (4.8) dengan {r′} = {q′} + {b′}."),
              ("N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>; N<sub>2</sub> = b′<sub>4</sub>, V<sub>2</sub> = −b′<sub>5</sub>, M<sub>2</sub> = b′<sub>6</sub>; M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2.", "N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>; N<sub>2</sub> = b′<sub>4</sub>, V<sub>2</sub> = −b′<sub>5</sub>, M<sub>2</sub> = b′<sub>6</sub>; M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2."),
              ("Worked Example 4.2: M = 0 (pin), −2.47 (knee, both members), 4.62 at 1.684 m, −8.79 kN m (clamp).", "Worked Example 4.2: M = 0 (pin), −2.47 (knee, kedua-dua member), 4.62 pada 1.684 m, −8.79 kN m (clamp)."),
              ("Largest sagging moment where V = 0; M from statics is exact, EI d²v<sub>h</sub>/dx² is not.", "Sagging moment terbesar berlaku pada titik V = 0; M daripada statik adalah tepat, EI d²v<sub>h</sub>/dx² tidak.")])
        + QC("q5", "Member 2 of Worked Example 4.2 has b′<sub>2</sub> = 8.42 kN and q = −5 kN m<sup>−1</sup>. Where is its largest sagging moment?", "Member 2 dalam Worked Example 4.2 mempunyai b′<sub>2</sub> = 8.42 kN dan q = −5 kN m<sup>−1</sup>. Di manakah sagging moment terbesarnya?",
             [("a", "At mid-span, x = 2 m", "Di tengah rentang, x = 2 m"), ("b", "At x = 1.684 m, where V = 0", "Pada x = 1.684 m, iaitu tempat V = 0"), ("c", "At the clamp", "Pada clamp")],
             "b", "V(x) = b′<sub>2</sub> + qx = 8.42 − 5x = 0 at x = 1.684 m, and M there is 4.62 kN m. The clamp carries the largest moment in size, −8.79 kN m, but it is hogging.",
             "V(x) = b′<sub>2</sub> + qx = 8.42 − 5x = 0 pada x = 1.684 m, dan M di situ ialah 4.62 kN m. Clamp membawa moment terbesar dari segi magnitud, −8.79 kN m, tetapi ia hogging.")
        + QC("q5b", "End 1 of a member has b′<sub>3</sub> = +2.47 kN m. What is the bending moment M there, sagging positive?", "Hujung 1 bagi satu member mempunyai b′<sub>3</sub> = +2.47 kN m. Berapakah bending moment M di situ, dengan sagging positif?",
             [("a", "+2.47 kN m", "+2.47 kN m"), ("b", "−2.47 kN m", "−2.47 kN m"), ("c", "0", "0")],
             "b", "At end 1, M<sub>1</sub> = −b′<sub>3</sub> = −2.47 kN m: an anticlockwise couple on the left end of a member bends it hogging. At end 2 the sign is kept, M<sub>2</sub> = b′<sub>6</sub>. This is the knee of the beam in Worked Example 4.2.",
             "Pada hujung 1, M<sub>1</sub> = −b′<sub>3</sub> = −2.47 kN m: couple lawan arah jam pada hujung kiri member melenturkannya secara hogging. Pada hujung 2 tanda dikekalkan, M<sub>2</sub> = b′<sub>6</sub>. Inilah knee bagi beam dalam Worked Example 4.2.")
    )
    S.append(("n5", "Back to the members: N, V, M and the moment diagram", "Kembali kepada member: N, V, M dan rajah moment", body))

    # ---- n6 --------------------------------------------------------------
    body = (
        P("A frame program is trusted only after it has reproduced results known by other means. Two classical problems are enough to test every part of the element: a propped cantilever (bending, member loads, a roller) and a portal frame under a sideways load (transformation, rigid joints, sway).",
          "Program frame hanya dipercayai selepas ia menghasilkan semula keputusan yang diketahui melalui cara lain. Dua masalah klasik sudah cukup untuk menguji setiap bahagian element: propped cantilever (bending, load pada member, roller) dan portal frame di bawah load sisi (transformation, rigid joint, sway).")
        + H3("A propped cantilever", "Propped cantilever")
        + SB(P("Take the beam of Worked Example 4.2 alone: 4 m, clamped at one end, on a roller at the other, 5 kN m<sup>−1</sup> down. The textbook formulas give", "Ambil beam Worked Example 4.2 sahaja: 4 m, di-clamp pada satu hujung, di atas roller pada hujung yang lain, 5 kN m<sup>−1</sup> ke bawah. Formula buku teks memberi"))
        + A.eq("f_prop") + A.eq("f_prop_fe")
        + SB(P("One element reproduces every number to six decimals, and the exact deflected shape (end dofs plus the clamped-member part) agrees with q x²(3L² − 5Lx + 2x²)/(48EI) to round-off.",
               "Satu element menghasilkan semula setiap nombor hingga enam tempat perpuluhan, dan bentuk pesongan tepat (dof hujung ditambah bahagian member ter-clamp) sepadan dengan q x²(3L² − 5Lx + 2x²)/(48EI) hingga round-off."))
        + H3("Portal frames", "Portal frame")
        + SB(P("A portal 5 m high and 4 m wide, with a beam twice as stiff as the columns (I<sub>b</sub> = 2I<sub>c</sub>), carries H = 10 kN sideways at the top of the left column. With fixed bases, slope-deflection gives",
               "Portal setinggi 5 m dan selebar 4 m, dengan beam dua kali lebih kaku daripada tiang (I<sub>b</sub> = 2I<sub>c</sub>), membawa H = 10 kN ke sisi pada puncak tiang kiri. Dengan tapak fixed, slope-deflection memberi"))
        + A.eq("f_portal") + A.eq("f_portal_fe")
        + A.fig("fig_checks", "The two checks: the propped cantilever with one element, and the fixed-base portal (moments on the tension side).", "Dua semakan: propped cantilever dengan satu element, dan portal bertapak fixed (moment pada sisi tension).", 640)
        + SB(P("Slope-deflection, like most hand methods, neglects axial shortening. Making A ten thousand times larger does the same in the finite element model, and the two agree to six digits. "
               "With the real A = 0.04 m² the columns shorten a little and the sway grows by 0.24 %; the two base moments, 13.30 and 13.28 kN m, are no longer quite equal. With pinned bases:",
               "Slope-deflection, seperti kebanyakan kaedah tangan, mengabaikan pemendekan axial. Menjadikan A sepuluh ribu kali lebih besar melakukan perkara yang sama dalam model finite element, dan kedua-duanya sepadan hingga enam digit. "
               "Dengan A sebenar = 0.04 m², tiang memendek sedikit dan sway bertambah sebanyak 0.24 %; dua moment tapak, 13.30 dan 13.28 kN m, tidak lagi benar-benar sama. Dengan tapak pin:"))
        + A.eq("f_pinned")
        + H3("More elements per member?", "Lebih banyak element setiap member?")
        + A.eq("f_mesh")
        + SB(P("The text ends §4.3.3 by saying that denser meshes are needed for accuracy away from the nodes. For the displacement and the curvature EI d²v<sub>h</sub>/dx² between nodes that is true; for the nodal values and for M from statics it is not, as the table shows. "
               "Exercise 4 of §4.5 asks exactly this: yes, a member may be split into more elements, and the nodal answers do not change.",
               "Teks menamatkan §4.3.3 dengan menyatakan bahawa mesh yang lebih padat diperlukan untuk ketepatan jauh dari node. Bagi displacement dan kelengkungan EI d²v<sub>h</sub>/dx² di antara node, itu benar; bagi nilai nodal dan M daripada statik, ia tidak benar, seperti yang ditunjukkan oleh jadual. "
               "Latihan 4 dalam §4.5 bertanya tentang perkara ini: ya, member boleh dibahagi kepada lebih banyak element, dan jawapan nodal tidak berubah."))
        + H3("The software side", "Bahagian perisian")
        + SB(P("The text’s MATLAB code (§4.4.2) builds [T], [k′], [K] and {F} and stops at {D}; its comment gives E in kN m<sup>−1</sup>, which should be kN m<sup>−2</sup>. The course code <code>fe_frame.py</code> (Explorer tab) follows the same steps and carries on to the reactions, {b′}, N, V, M, the moment diagram and the checks above; the Frame Explorer does all of it live.",
               "Kod MATLAB dalam teks (§4.4.2) membina [T], [k′], [K] dan {F} dan berhenti pada {D}; komennya memberi E dalam kN m<sup>−1</sup>, yang sepatutnya kN m<sup>−2</sup>. Kod kursus <code>fe_frame.py</code> (tab Explorer) mengikut langkah yang sama dan meneruskan kepada reaction, {b′}, N, V, M, rajah moment dan semakan di atas; Frame Explorer melakukan semuanya secara langsung."))
        + MINI("fr-portal")
        + TRY("portal")
        + MORE("frame-hinge")
        + H3("Next week", "Minggu hadapan")
        + SB(P("Next week (Week 6): buckling, the first eigenproblem. Before class, read text §5.1–§5.2 and §5.5. Finish Assignment 2; Assignment 3 is released in Week 6.",
               "Minggu hadapan (Minggu 6): buckling, eigenproblem yang pertama. Sebelum kelas, baca teks §5.1–§5.2 dan §5.5. Siapkan Assignment 2; Assignment 3 dikeluarkan pada Minggu 6."))
        + KP([("Propped cantilever, one element: R<sub>A</sub> = 5qL/8, M<sub>A</sub> = −qL²/8, M<sub>max</sub> = 9qL²/128 at 5L/8, exact.", "Propped cantilever, satu element: R<sub>A</sub> = 5qL/8, M<sub>A</sub> = −qL²/8, M<sub>max</sub> = 9qL²/128 pada 5L/8, tepat."),
              ("Fixed-base portal (ρ = 2.5): base 13.28, top 11.72 kN m, sway 2.320 × 10<sup>−3</sup> m, as slope-deflection, with A × 10⁴.", "Portal bertapak fixed (ρ = 2.5): tapak 13.28, puncak 11.72 kN m, sway 2.320 × 10<sup>−3</sup> m, sama seperti slope-deflection, dengan A × 10⁴."),
              ("Hand methods neglect axial shortening; with the real A the sway is 0.24 % larger.", "Kaedah tangan mengabaikan pemendekan axial; dengan A sebenar sway 0.24 % lebih besar."),
              ("More elements per member leave the nodal values unchanged; only EI d²v<sub>h</sub>/dx² between nodes improves.", "Lebih banyak element setiap member tidak mengubah nilai nodal; hanya EI d²v<sub>h</sub>/dx² di antara node bertambah baik.")])
        + QC("q6", "Why does the finite element portal match slope-deflection to six digits only when A is made very large?", "Mengapa portal finite element sepadan dengan slope-deflection hingga enam digit hanya apabila A dijadikan sangat besar?",
             [("a", "Slope-deflection neglects axial shortening of the members", "Slope-deflection mengabaikan pemendekan axial member"), ("b", "The beam-column element is wrong for small A", "Beam-column element salah bagi A yang kecil"), ("c", "[T] needs a large A to be orthogonal", "[T] memerlukan A yang besar untuk menjadi orthogonal")],
             "a", "The hand method assumes rigid members along their axes. A × 10⁴ makes the finite element members nearly so; with the real A the axial strains add 0.24 % to the sway, a real effect that the hand method leaves out.",
             "Kaedah tangan menganggap member rigid di sepanjang paksinya. A × 10⁴ menjadikan member finite element hampir begitu; dengan A sebenar, strain axial menambah 0.24 % kepada sway, satu kesan sebenar yang ditinggalkan oleh kaedah tangan.")
        + QC("q6b", "In the fixed-base portal under a sideways load H, what do the base and top moments of one column add up to?", "Dalam portal bertapak fixed di bawah load sisi H, berapakah jumlah moment tapak dan moment puncak bagi satu tiang?",
             [("a", "Hh/4", "Hh/4"), ("b", "Hh/2", "Hh/2"), ("c", "Hh", "Hh")],
             "b", "Each of the two equal columns carries a shear of H/2 over the height h, so its two end moments add to (H/2)h = Hh/2: 13.28 + 11.72 = 25 kN m in the notes. The stiffness of the beam, ρ, decides only how that sum is shared between base and top.",
             "Setiap satu daripada dua tiang yang sama membawa shear H/2 sepanjang ketinggian h, jadi dua end moment-nya berjumlah (H/2)h = Hh/2: 13.28 + 11.72 = 25 kN m dalam nota. Stiffness beam, ρ, hanya menentukan bagaimana jumlah itu dikongsi antara tapak dan puncak.")
    )
    S.append(("n6", "Classical checks: a propped cantilever and portal frames", "Semakan klasik: propped cantilever dan portal frame", body))
    return S


RECALL = [
    QC("r1", "Recall · in the beam element [k] (3.43), the moment at node 1 that rotates node 1 by θ = 1 rad with the other three dofs held at zero is", "Ingat semula · dalam beam element [k] (3.43), moment pada node 1 yang memutar node 1 sebanyak θ = 1 rad dengan tiga dof lain ditahan pada sifar ialah",
       [("a", "4EI/L", "4EI/L"), ("b", "2EI/L", "2EI/L"), ("c", "6EI/L²", "6EI/L²")],
       "a", "4EI/L is the diagonal entry of the rotation row. The far end then needs 2EI/L (the carry-over) and the two ends the shears ±6EI/L². These are the beam entries of [k′] this week.",
       "4EI/L ialah entri pepenjuru baris rotation. Hujung jauh kemudian memerlukan 2EI/L (carry-over) dan kedua-dua hujung memerlukan shear ±6EI/L². Inilah entri beam dalam [k′] minggu ini."),
    QC("r2", "Recall · a truss bar runs at angle β. The axial displacement of its node 1 along the bar is", "Ingat semula · satu bar truss terletak pada sudut β. Axial displacement node 1-nya di sepanjang bar ialah",
       [("a", "u′<sub>1</sub> = u<sub>1</sub> cos β + u<sub>2</sub> sin β", "u′<sub>1</sub> = u<sub>1</sub> cos β + u<sub>2</sub> sin β"), ("b", "u′<sub>1</sub> = u<sub>1</sub> sin β + u<sub>2</sub> cos β", "u′<sub>1</sub> = u<sub>1</sub> sin β + u<sub>2</sub> cos β"), ("c", "u′<sub>1</sub> = u<sub>1</sub> cos β − u<sub>2</sub> sin β", "u′<sub>1</sub> = u<sub>1</sub> cos β − u<sub>2</sub> sin β")],
       "a", "The projection of the node’s x and y movements onto the bar axis, (4.1)–(4.3). The frame adds a second row, across the bar, and a third, the rotation.",
       "Unjuran pergerakan x dan y node ke atas paksi bar, (4.1)–(4.3). Frame menambah baris kedua, merentasi bar, dan baris ketiga, iaitu rotation."),
]

QUICK = [
    MCQ("a1", "How many dofs does a two-node beam-column element have, and what are they at each node?", "Berapakah bilangan dof bagi beam-column element dua node, dan apakah dof itu pada setiap node?",
        [("a", "6: an axial displacement, a transverse displacement and a rotation", "6: axial displacement, transverse displacement dan rotation"), ("b", "4: a transverse displacement and a rotation", "4: transverse displacement dan rotation"), ("c", "4: two translations", "4: dua translation")], "a",
        "The bar gives the axial dof and the beam the transverse dof and the rotation: three per node, (4.42). Four dofs is the beam of Week 3 or the truss bar in global axes.",
        "Bar memberi dof axial dan beam memberi dof transverse serta rotation: tiga setiap node, (4.42). Empat dof ialah beam Minggu 3 atau bar truss dalam paksi global."),
    MCQ("a2", "In the local [k′] (4.43), the entry that couples the axial dof d′<sub>1</sub> with the transverse dof d′<sub>2</sub> is", "Dalam [k′] local (4.43), entri yang menggandingkan dof axial d′<sub>1</sub> dengan dof transverse d′<sub>2</sub> ialah",
        [("a", "zero", "sifar"), ("b", "EA/L", "EA/L"), ("c", "6EI/L²", "6EI/L²")], "a",
        "In local axes a straight member’s stretching and bending are independent, so every bar–beam entry of [k′] is zero. They couple only in global axes, through [T].",
        "Dalam paksi local, regangan dan lenturan member lurus tidak bersandar, jadi setiap entri bar–beam dalam [k′] ialah sifar. Kedua-duanya hanya bergandingan dalam paksi global, melalui [T]."),
    MCQ("a3", "Under the transformation (4.48), which local dofs are equal to their global ones for any β?", "Di bawah transformation (4.48), dof local yang manakah sama dengan dof global-nya bagi sebarang β?",
        [("a", "d′<sub>3</sub> and d′<sub>6</sub>, the rotations", "d′<sub>3</sub> dan d′<sub>6</sub>, iaitu rotation"), ("b", "d′<sub>1</sub> and d′<sub>4</sub>, the axial dofs", "d′<sub>1</sub> dan d′<sub>4</sub>, iaitu dof axial"), ("c", "none of them", "tiada satu pun")], "a",
        "A rotation about the axis normal to the plane is the same in any pair of in-plane axes, so [T] has a 1 at positions (3, 3) and (6, 6).",
        "Rotation terhadap paksi yang normal kepada satah adalah sama dalam sebarang pasangan paksi dalam satah, jadi [T] mempunyai 1 pada kedudukan (3, 3) dan (6, 6)."),
    MCQ("a4", "Node 5 of a frame sits on a pin. Which global dofs are set to zero?", "Node 5 sebuah frame terletak di atas pin. Dof global yang manakah ditetapkan sifar?",
        [("a", "D<sub>13</sub> and D<sub>14</sub>", "D<sub>13</sub> dan D<sub>14</sub>"), ("b", "D<sub>13</sub>, D<sub>14</sub> and D<sub>15</sub>", "D<sub>13</sub>, D<sub>14</sub> dan D<sub>15</sub>"), ("c", "D<sub>9</sub> and D<sub>10</sub>", "D<sub>9</sub> dan D<sub>10</sub>")], "a",
        "Node 5 carries D<sub>13</sub> (x), D<sub>14</sub> (y) and D<sub>15</sub> (θ). A pin stops the two translations and leaves the rotation free; a fixed support would stop all three.",
        "Node 5 membawa D<sub>13</sub> (x), D<sub>14</sub> (y) dan D<sub>15</sub> (θ). Pin menahan dua translation dan membiarkan rotation bebas; support fixed akan menahan ketiga-tiganya."),
    MCQ("a5", "Each member of Worked Example 4.2 is split into four elements. The rotation D<sub>6</sub> at the knee", "Setiap member dalam Worked Example 4.2 dibahagi kepada empat element. Rotation D<sub>6</sub> pada knee",
        [("a", "does not change", "tidak berubah"), ("b", "becomes more accurate", "menjadi lebih tepat"), ("c", "changes sign", "bertukar tanda")], "a",
        "Euler–Bernoulli elements with consistent loads give the exact nodal values on any mesh: D<sub>6</sub> = −1.554 × 10<sup>−4</sup> rad with 1, 2, 4 or 8 elements. Only the field between nodes, such as EI d²v<sub>h</sub>/dx², improves.",
        "Euler–Bernoulli element dengan consistent load memberi nilai nodal yang tepat pada sebarang mesh: D<sub>6</sub> = −1.554 × 10<sup>−4</sup> rad dengan 1, 2, 4 atau 8 element. Hanya medan di antara node, seperti EI d²v<sub>h</sub>/dx², bertambah baik."),
    MCQ("a6", "At a rigid joint where two members meet and no couple is applied, the bending moments at the two member ends", "Pada rigid joint tempat dua member bertemu dan tiada couple dikenakan, bending moment pada kedua-dua hujung member",
        [("a", "are equal in size, with the tension face carried round the corner", "sama magnitud, dengan muka tension diteruskan melalui sudut itu"), ("b", "need not be related, because each member has its own [k′]", "tidak semestinya berkaitan, kerana setiap member mempunyai [k′] sendiri"), ("c", "are both zero", "kedua-duanya sifar")], "a",
        "Moment equilibrium of the joint makes the two end couples cancel, so the moments are equal in size and the tension stays on the same face round the corner. With sagging-positive signs they also have the same sign only when one member ends at the joint and the other starts there: at node 2 of Worked Example 4.2, b′<sup>1</sup><sub>6</sub> + b′<sup>2</sup><sub>3</sub> = 0 gives M<sub>2</sub> = M<sub>1</sub> = −2.47 kN m. "
        "If both members end at the joint (b′<sub>6</sub> + b′<sub>6</sub> = 0), the signs are opposite: at node 3 of the fixed-base portal, members (2, 3) and (4, 3), M<sub>2</sub> = −11.72 and +11.72 kN m. The moments are zero only at a pin.",
        "Equilibrium moment pada joint menyebabkan kedua-dua couple hujung saling membatalkan, jadi moment sama magnitud dan tension kekal pada muka yang sama melalui sudut itu. Dengan tanda sagging positif, tandanya juga sama hanya apabila satu member berakhir di joint itu dan member yang lain bermula di situ: pada node 2 Worked Example 4.2, b′<sup>1</sup><sub>6</sub> + b′<sup>2</sup><sub>3</sub> = 0 memberi M<sub>2</sub> = M<sub>1</sub> = −2.47 kN m. "
        "Jika kedua-dua member berakhir di joint itu (b′<sub>6</sub> + b′<sub>6</sub> = 0), tandanya berlawanan: pada node 3 portal bertapak fixed, member (2, 3) dan (4, 3), M<sub>2</sub> = −11.72 dan +11.72 kN m. Moment hanya sifar pada pin."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="3" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student finds the reactions at the pin of Worked Example 4.2 from the end forces of the column (element 1, β = 90°). One line contains the slip. Which one?",
        "Seorang pelajar mencari reaction pada pin dalam Worked Example 4.2 daripada end force tiang (element 1, β = 90°). Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>{b′}<sup>1</sup> = [k′]<sup>1</sup>{d′}<sup>1</sup> − {0} = {8.42, −0.49, 0, −8.42, 0.49, −2.47} (kN, kN m).</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("β = 90°, so c = 0 and s = 1.", "β = 90°, jadi c = 0 dan s = 1.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("Global end forces at node 1: [T]{b′}<sup>1</sup> = {c b′<sub>1</sub> + s b′<sub>2</sub>, −s b′<sub>1</sub> + c b′<sub>2</sub>, b′<sub>3</sub>} = {−0.49, −8.42, 0}.", "Global end force pada node 1: [T]{b′}<sup>1</sup> = {c b′<sub>1</sub> + s b′<sub>2</sub>, −s b′<sub>1</sub> + c b′<sub>2</sub>, b′<sub>3</sub>} = {−0.49, −8.42, 0}.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>' + B("So B<sub>1</sub> = −0.49 kN and B<sub>2</sub> = −8.42 kN.", "Jadi B<sub>1</sub> = −0.49 kN dan B<sub>2</sub> = −8.42 kN.") + '</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>' + B("The moment at the pin is b′<sub>3</sub> = 0, as a pin requires.", "Moment pada pin ialah b′<sub>3</sub> = 0, seperti yang dikehendaki oleh pin.") + '</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 3: forces go back to global axes with the transpose, {r} = [T]<sup>T</sup>{r′} (4.46), which gives {c b′<sub>1</sub> − s b′<sub>2</sub>, s b′<sub>1</sub> + c b′<sub>2</sub>, b′<sub>3</sub>} = {0.49, 8.42, 0}: B<sub>1</sub> = 0.49 kN, B<sub>2</sub> = 8.42 kN. The text makes the same slip in the middle vector of (4.57). "
        "The check that catches it: ΣF<sub>y</sub> = B<sub>2</sub> + B<sub>8</sub> − 20 should be zero, and −8.42 + 11.58 − 20 is not; the pin must push up, since it carries part of the beam’s 20 kN.",
        "Baris 3: force dibawa kembali ke paksi global dengan transpose, {r} = [T]<sup>T</sup>{r′} (4.46), yang memberi {c b′<sub>1</sub> − s b′<sub>2</sub>, s b′<sub>1</sub> + c b′<sub>2</sub>, b′<sub>3</sub>} = {0.49, 8.42, 0}: B<sub>1</sub> = 0.49 kN, B<sub>2</sub> = 8.42 kN. Teks membuat kesilapan yang sama dalam vektor tengah (4.57). "
        "Semakan yang menangkapnya: ΣF<sub>y</sub> = B<sub>2</sub> + B<sub>8</sub> − 20 sepatutnya sifar, dan −8.42 + 11.58 − 20 tidak sifar; pin mesti menolak ke atas, kerana ia membawa sebahagian daripada 20 kN beam.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function sci(v){ var p=v.toExponential(1).split("e"); return p[0]+" × 10<sup>"+String(+p[1]).replace("-","\u2212")+"</sup>"; }
  function cs(b){ var t=b*Math.PI/180; return {c:Math.cos(t), s:Math.sin(t)}; }
  function co(E, A, I, L){ return {a:E*A/L, b:12*E*I/Math.pow(L,3), d:6*E*I/(L*L), f:4*E*I/L, g:2*E*I/L}; }
  var E0 = 200e6;

  /* B1: entries of [k] = [T]^T[k'][T] for an inclined member, (4.47), (4.51) */
  EX.define("b1", {
    gen: function(r){ return {A:pick(r,[0.005,0.01,0.02]), I:pick(r,[1e-4,2e-4,4e-4]), L:pick(r,[3,4,5,6]), beta:pick(r,[30,45,60,120,135,150])}; },
    text: function(P){ return bi("A beam-column element (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = "+N(P.A)+" m², I = "+N(sci(P.I))+" m⁴, L = "+N(P.L)+" m) runs from its node 1 at β = "+N(P.beta)+"° to the global x axis. Find the entries k<sub>11</sub>, k<sub>12</sub>, k<sub>13</sub> and k<sub>23</sub> of its global stiffness matrix [k] = [T]<sup>T</sup>[k′][T].",
                                   "Satu beam-column element (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = "+N(P.A)+" m², I = "+N(sci(P.I))+" m⁴, L = "+N(P.L)+" m) bermula dari node 1-nya pada sudut β = "+N(P.beta)+"° terhadap paksi global x. Cari entri k<sub>11</sub>, k<sub>12</sub>, k<sub>13</sub> dan k<sub>23</sub> bagi global stiffness matrix [k] = [T]<sup>T</sup>[k′][T]-nya."); },
    fields: [{id:"k11", label:["k<sub>11</sub>","k<sub>11</sub>"], unit:"kN/m", fn:function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta); return k.a*t.c*t.c+k.b*t.s*t.s; }, rtol:0.006},
             {id:"k12", label:["k<sub>12</sub>","k<sub>12</sub>"], unit:"kN/m", fn:function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta); return (k.a-k.b)*t.c*t.s; }, rtol:0.006},
             {id:"k13", label:["k<sub>13</sub>","k<sub>13</sub>"], unit:"kN", fn:function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta); return -k.d*t.s; }, rtol:0.006},
             {id:"k23", label:["k<sub>23</sub>","k<sub>23</sub>"], unit:"kN", fn:function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta); return k.d*t.c; }, rtol:0.006}],
    hints: [function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta); return bi("c = cos "+P.beta+"° = "+fmt(t.c,4)+", s = sin "+P.beta+"° = "+fmt(t.s,4)+". EA/L = "+fmt(k.a,0)+", 12EI/L³ = "+fmt(k.b,1)+" kN/m, 6EI/L² = "+fmt(k.d,1)+" kN.",
                                                                         "c = cos "+P.beta+"° = "+fmt(t.c,4)+", s = sin "+P.beta+"° = "+fmt(t.s,4)+". EA/L = "+fmt(k.a,0)+", 12EI/L³ = "+fmt(k.b,1)+" kN/m, 6EI/L² = "+fmt(k.d,1)+" kN."); },
            function(P){ return bi("Node-1 block of [k]: k<sub>11</sub> = (EA/L)c² + (12EI/L³)s², k<sub>12</sub> = (EA/L − 12EI/L³)cs, k<sub>13</sub> = −(6EI/L²)s, k<sub>23</sub> = (6EI/L²)c. Keep the signs of c and s.",
                                   "Blok node 1 bagi [k]: k<sub>11</sub> = (EA/L)c² + (12EI/L³)s², k<sub>12</sub> = (EA/L − 12EI/L³)cs, k<sub>13</sub> = −(6EI/L²)s, k<sub>23</sub> = (6EI/L²)c. Kekalkan tanda c dan s."); }],
    solution: function(P){ var k=co(E0,P.A,P.I,P.L), t=cs(P.beta);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+"<br>EA/L = "+fmt(k.a,0)+", 12EI/L³ = "+fmt(k.b,2)+" kN/m, 6EI/L² = "+fmt(k.d,2)+" kN<br>k<sub>11</sub> = "+fmt(k.a,0)+"("+fmt(t.c*t.c,4)+") + "+fmt(k.b,2)+"("+fmt(t.s*t.s,4)+") = "+fmt(k.a*t.c*t.c+k.b*t.s*t.s,0)+" kN/m<br>k<sub>12</sub> = ("+fmt(k.a,0)+" − "+fmt(k.b,2)+")("+fmt(t.c*t.s,4)+") = "+fmt((k.a-k.b)*t.c*t.s,0)+" kN/m<br>k<sub>13</sub> = −"+fmt(k.d,2)+"("+fmt(t.s,4)+") = "+fmt(-k.d*t.s,2)+" kN<br>k<sub>23</sub> = "+fmt(k.d,2)+"("+fmt(t.c,4)+") = "+fmt(k.d*t.c,2)+" kN</p>"; }
  });

  /* B2: a vertical load on an inclined member: local components, {q'}, {q} = [T]^T{q'} */
  EX.define("b2", {
    gen: function(r){ return {L:pick(r,[3,4,5,6,8]), beta:pick(r,[20,30,45,60,120,135,150]), w:pick(r,[2,4,5,6,10])}; },
    text: function(P){ return bi("A member of length L = "+N(P.L)+" m at β = "+N(P.beta)+"° carries "+N(P.w)+" kN per metre of its length, acting vertically downward (w<sub>x</sub> = 0, w<sub>y</sub> = −"+P.w+"). Find the local components q (across, along +y′) and q<sub>x</sub> (along +x′), and the global nodal load at node 1: q<sub>2</sub> (along y) and q<sub>3</sub> (moment).",
                                   "Satu member dengan panjang L = "+N(P.L)+" m pada β = "+N(P.beta)+"° membawa "+N(P.w)+" kN setiap meter panjangnya, bertindak menegak ke bawah (w<sub>x</sub> = 0, w<sub>y</sub> = −"+P.w+"). Cari komponen local q (merentasi, dalam arah +y′) dan q<sub>x</sub> (dalam arah +x′), serta nodal load global pada node 1: q<sub>2</sub> (dalam arah y) dan q<sub>3</sub> (moment)."); },
    fields: [{id:"q", label:["q","q"], unit:"kN/m", fn:function(P){ return -P.w*cs(P.beta).c; }, atol:0.005, rtol:0.006},
             {id:"qx", label:["q<sub>x</sub>","q<sub>x</sub>"], unit:"kN/m", fn:function(P){ return -P.w*cs(P.beta).s; }, atol:0.005, rtol:0.006},
             {id:"r2", label:["q<sub>2</sub>","q<sub>2</sub>"], unit:"kN", fn:function(P){ return -P.w*P.L/2; }, atol:0.005, rtol:0.006},
             {id:"r3", label:["q<sub>3</sub>","q<sub>3</sub>"], unit:"kN m", fn:function(P){ return -P.w*cs(P.beta).c*P.L*P.L/12; }, atol:0.005, rtol:0.006}],
    hints: [function(P){ var t=cs(P.beta); return bi("q = −s w<sub>x</sub> + c w<sub>y</sub>, q<sub>x</sub> = c w<sub>x</sub> + s w<sub>y</sub>, with c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+".", "q = −s w<sub>x</sub> + c w<sub>y</sub>, q<sub>x</sub> = c w<sub>x</sub> + s w<sub>y</sub>, dengan c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+"."); },
            function(P){ return bi("{q′} = {q<sub>x</sub>L/2, qL/2, qL²/12, …}; then q<sub>2</sub> = s q′<sub>1</sub> + c q′<sub>2</sub> (it comes out as w<sub>y</sub>L/2) and q<sub>3</sub> = q′<sub>3</sub> = qL²/12.", "{q′} = {q<sub>x</sub>L/2, qL/2, qL²/12, …}; kemudian q<sub>2</sub> = s q′<sub>1</sub> + c q′<sub>2</sub> (hasilnya w<sub>y</sub>L/2) dan q<sub>3</sub> = q′<sub>3</sub> = qL²/12."); }],
    solution: function(P){ var t=cs(P.beta), q=-P.w*t.c, qx=-P.w*t.s;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">c = "+fmt(t.c,4)+", s = "+fmt(t.s,4)+"<br>q = c w<sub>y</sub> = "+fmt(q,4)+" kN/m, q<sub>x</sub> = s w<sub>y</sub> = "+fmt(qx,4)+" kN/m<br>q′<sub>1</sub> = q<sub>x</sub>L/2 = "+fmt(qx*P.L/2,4)+", q′<sub>2</sub> = qL/2 = "+fmt(q*P.L/2,4)+" kN, q′<sub>3</sub> = qL²/12 = "+fmt(q*P.L*P.L/12,4)+" kN m<br>q<sub>2</sub> = s q′<sub>1</sub> + c q′<sub>2</sub> = "+fmt(t.s*qx*P.L/2+t.c*q*P.L/2,4)+" kN = w<sub>y</sub>L/2<br>q<sub>3</sub> = q′<sub>3</sub> = "+fmt(q*P.L*P.L/12,4)+" kN m</p>"; }
  });

  /* B3: the free joint of an L-frame fixed at both far ends: rows 4-6 of [K] and R6 */
  EX.define("b3", {
    gen: function(r){ return {h:pick(r,[3,4,5]), Lb:pick(r,[4,5,6,8]), Ac:pick(r,[0.01,0.02]), Ab:pick(r,[0.01,0.02]), Ic:pick(r,[1e-4,2e-4]), Ib:pick(r,[2e-4,3e-4,4e-4]), w:pick(r,[5,8,10,12]), H:pick(r,[10,15,20])}; },
    text: function(P){ return bi("An L-frame: column node 1 (0, 0) → node 2 (0, "+N(P.h)+") m, A<sub>c</sub> = "+N(P.Ac)+" m², I<sub>c</sub> = "+N(sci(P.Ic))+" m⁴; beam node 2 → node 3 ("+N(P.Lb)+", "+P.h+") m, A<sub>b</sub> = "+N(P.Ab)+" m², I<sub>b</sub> = "+N(sci(P.Ib))+" m⁴; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>. Nodes 1 and 3 are fixed; node 2 carries "+N(P.H)+" kN along +x and the beam "+N(P.w)+" kN m<sup>−1</sup> downward. Find K<sub>44</sub>, K<sub>46</sub>, K<sub>66</sub> of the assembled [K] and R<sub>6</sub>.",
                                   "Sebuah L-frame: tiang node 1 (0, 0) → node 2 (0, "+N(P.h)+") m, A<sub>c</sub> = "+N(P.Ac)+" m², I<sub>c</sub> = "+N(sci(P.Ic))+" m⁴; beam node 2 → node 3 ("+N(P.Lb)+", "+P.h+") m, A<sub>b</sub> = "+N(P.Ab)+" m², I<sub>b</sub> = "+N(sci(P.Ib))+" m⁴; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>. Node 1 dan 3 adalah fixed; node 2 membawa "+N(P.H)+" kN dalam arah +x dan beam membawa "+N(P.w)+" kN m<sup>−1</sup> ke bawah. Cari K<sub>44</sub>, K<sub>46</sub>, K<sub>66</sub> bagi [K] yang di-assemble dan R<sub>6</sub>."); },
    fields: [{id:"K44", label:["K<sub>44</sub>","K<sub>44</sub>"], unit:"kN/m", fn:function(P){ return co(E0,P.Ac,P.Ic,P.h).b+co(E0,P.Ab,P.Ib,P.Lb).a; }, rtol:0.006},
             {id:"K46", label:["K<sub>46</sub>","K<sub>46</sub>"], unit:"kN", fn:function(P){ return co(E0,P.Ac,P.Ic,P.h).d; }, rtol:0.006},
             {id:"K66", label:["K<sub>66</sub>","K<sub>66</sub>"], unit:"kN m", fn:function(P){ return co(E0,P.Ac,P.Ic,P.h).f+co(E0,P.Ab,P.Ib,P.Lb).f; }, rtol:0.006},
             {id:"R6", label:["R<sub>6</sub>","R<sub>6</sub>"], unit:"kN m", fn:function(P){ return -P.w*P.Lb*P.Lb/12; }, atol:0.01, rtol:0.006}],
    hints: [function(P){ return bi("Node 2 is local node 2 of the column (β = 90°: global x is −y′, so its x row takes 12EI/L³ and its xθ entry +6EI/L²) and local node 1 of the beam (β = 0: [k] = [k′]).",
                                   "Node 2 ialah node local 2 bagi tiang (β = 90°: x global ialah −y′, jadi baris x-nya mengambil 12EI/L³ dan entri xθ-nya +6EI/L²) dan node local 1 bagi beam (β = 0: [k] = [k′])."); },
            function(P){ var c=co(E0,P.Ac,P.Ic,P.h), b=co(E0,P.Ab,P.Ib,P.Lb); return bi("K<sub>44</sub> = 12EI<sub>c</sub>/h³ + EA<sub>b</sub>/L<sub>b</sub> = "+fmt(c.b,1)+" + "+fmt(b.a,0)+"; K<sub>46</sub> = 6EI<sub>c</sub>/h²; K<sub>66</sub> = 4EI<sub>c</sub>/h + 4EI<sub>b</sub>/L<sub>b</sub>; R<sub>6</sub> = q′<sub>3</sub> of the beam = qL²/12 with q = −"+P.w+".",
                                                                                     "K<sub>44</sub> = 12EI<sub>c</sub>/h³ + EA<sub>b</sub>/L<sub>b</sub> = "+fmt(c.b,1)+" + "+fmt(b.a,0)+"; K<sub>46</sub> = 6EI<sub>c</sub>/h²; K<sub>66</sub> = 4EI<sub>c</sub>/h + 4EI<sub>b</sub>/L<sub>b</sub>; R<sub>6</sub> = q′<sub>3</sub> beam = qL²/12 dengan q = −"+P.w+"."); }],
    solution: function(P){ var c=co(E0,P.Ac,P.Ic,P.h), b=co(E0,P.Ab,P.Ib,P.Lb);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">"+bi("column","tiang")+": 12EI/h³ = "+fmt(c.b,2)+", 6EI/h² = "+fmt(c.d,2)+", 4EI/h = "+fmt(c.f,1)+"<br>"+bi("beam","beam")+": EA/L = "+fmt(b.a,0)+", 4EI/L = "+fmt(b.f,1)+"<br>K<sub>44</sub> = "+fmt(c.b,2)+" + "+fmt(b.a,0)+" = "+fmt(c.b+b.a,0)+" kN/m<br>K<sub>46</sub> = "+fmt(c.d,2)+" kN<br>K<sub>66</sub> = "+fmt(c.f,1)+" + "+fmt(b.f,1)+" = "+fmt(c.f+b.f,1)+" kN m<br>R<sub>6</sub> = −"+P.w+"("+P.Lb+")²/12 = "+fmt(-P.w*P.Lb*P.Lb/12,3)+" kN m ("+bi("and R<sub>4</sub> = ","dan R<sub>4</sub> = ")+P.H+" kN, R<sub>5</sub> = "+fmt(-P.w*P.Lb/2,2)+" kN)</p>"; }
  });

  /* B4: end forces {b'} = [k']{d'} - {q'} of a beam member and M at mid-span, from (4.8) with {r'} = {q'} + {b'}, as element 2 of Worked Example 4.2 */
  function b4(P){ var k=co(E0,0.01,P.I,P.L), v=P.v/1000, th=P.th*1e-4, w=P.w, L=P.L;
    var b2=k.b*v+k.d*th+w*L/2, b3=k.d*v+k.f*th+w*L*L/12, b6=k.d*v+k.g*th-w*L*L/12;
    return {k:k, b2:b2, b3:b3, b6:b6, Mm:-b3+b2*L/2-w*L*L/8}; }
  EX.define("b4", {
    gen: function(r){ return {L:pick(r,[4,5,6]), I:pick(r,[1e-4,2e-4]), w:pick(r,[5,10,12]), v:pick(r,[-0.05,-0.02,0.01,0.03]), th:pick(r,[-3,-1.5,1,2])}; },
    text: function(P){ return bi("A horizontal member (β = 0) of length "+N(P.L)+" m, E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴, is clamped at its node 2 and carries "+N(P.w)+" kN m<sup>−1</sup> downward. From the solved frame, its node 1 has d′<sub>2</sub> = "+N(P.v)+" mm and d′<sub>3</sub> = "+N(P.th)+" × 10<sup>−4</sup> rad. Find b′<sub>2</sub>, b′<sub>3</sub>, b′<sub>6</sub> and the bending moment M at mid-span (sagging +).",
                                   "Satu member mendatar (β = 0) dengan panjang "+N(P.L)+" m, E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴, di-clamp pada node 2-nya dan membawa "+N(P.w)+" kN m<sup>−1</sup> ke bawah. Daripada frame yang telah diselesaikan, node 1-nya mempunyai d′<sub>2</sub> = "+N(P.v)+" mm dan d′<sub>3</sub> = "+N(P.th)+" × 10<sup>−4</sup> rad. Cari b′<sub>2</sub>, b′<sub>3</sub>, b′<sub>6</sub> dan bending moment M di tengah rentang (sagging +)."); },
    fields: [{id:"b2", label:["b′<sub>2</sub>","b′<sub>2</sub>"], unit:"kN", fn:function(P){ return b4(P).b2; }, atol:0.01, rtol:0.006},
             {id:"b3", label:["b′<sub>3</sub>","b′<sub>3</sub>"], unit:"kN m", fn:function(P){ return b4(P).b3; }, atol:0.01, rtol:0.006},
             {id:"b6", label:["b′<sub>6</sub>","b′<sub>6</sub>"], unit:"kN m", fn:function(P){ return b4(P).b6; }, atol:0.01, rtol:0.006},
             {id:"Mm", label:["M(L/2)","M(L/2)"], unit:"kN m", fn:function(P){ return b4(P).Mm; }, atol:0.03, rtol:0.01}],
    hints: [function(P){ var k=co(E0,0.01,P.I,P.L); return bi("{q′} = {0, qL/2, qL²/12, 0, qL/2, −qL²/12} with q = −"+P.w+". 12EI/L³ = "+fmt(k.b,1)+", 6EI/L² = "+fmt(k.d,1)+", 4EI/L = "+fmt(k.f,1)+", 2EI/L = "+fmt(k.g,1)+". Convert mm to m.",
                                                                     "{q′} = {0, qL/2, qL²/12, 0, qL/2, −qL²/12} dengan q = −"+P.w+". 12EI/L³ = "+fmt(k.b,1)+", 6EI/L² = "+fmt(k.d,1)+", 4EI/L = "+fmt(k.f,1)+", 2EI/L = "+fmt(k.g,1)+". Tukar mm kepada m."); },
            function(P){ return bi("b′<sub>2</sub> = (12EI/L³)d′<sub>2</sub> + (6EI/L²)d′<sub>3</sub> − qL/2; b′<sub>3</sub> = (6EI/L²)d′<sub>2</sub> + (4EI/L)d′<sub>3</sub> − qL²/12; b′<sub>6</sub> = (6EI/L²)d′<sub>2</sub> + (2EI/L)d′<sub>3</sub> + qL²/12. Then M(L/2) = −b′<sub>3</sub> + b′<sub>2</sub>L/2 + q(L/2)²/2.",
                                   "b′<sub>2</sub> = (12EI/L³)d′<sub>2</sub> + (6EI/L²)d′<sub>3</sub> − qL/2; b′<sub>3</sub> = (6EI/L²)d′<sub>2</sub> + (4EI/L)d′<sub>3</sub> − qL²/12; b′<sub>6</sub> = (6EI/L²)d′<sub>2</sub> + (2EI/L)d′<sub>3</sub> + qL²/12. Kemudian M(L/2) = −b′<sub>3</sub> + b′<sub>2</sub>L/2 + q(L/2)²/2."); }],
    solution: function(P){ var s=b4(P), k=s.k;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">12EI/L³ = "+fmt(k.b,1)+", 6EI/L² = "+fmt(k.d,1)+", 4EI/L = "+fmt(k.f,1)+", 2EI/L = "+fmt(k.g,1)+"<br>qL/2 = "+fmt(-P.w*P.L/2,2)+" kN, qL²/12 = "+fmt(-P.w*P.L*P.L/12,3)+" kN m<br>b′<sub>2</sub> = "+fmt(k.b,1)+"("+fmt(P.v/1000,5)+") + "+fmt(k.d,1)+"("+fmt(P.th*1e-4,5)+") + "+fmt(P.w*P.L/2,2)+" = "+fmt(s.b2,3)+" kN<br>b′<sub>3</sub> = "+fmt(k.d,1)+"("+fmt(P.v/1000,5)+") + "+fmt(k.f,1)+"("+fmt(P.th*1e-4,5)+") + "+fmt(P.w*P.L*P.L/12,3)+" = "+fmt(s.b3,3)+" kN m<br>b′<sub>6</sub> = "+fmt(k.d,1)+"("+fmt(P.v/1000,5)+") + "+fmt(k.g,1)+"("+fmt(P.th*1e-4,5)+") − "+fmt(P.w*P.L*P.L/12,3)+" = "+fmt(s.b6,3)+" kN m<br>M(L/2) = −("+fmt(s.b3,3)+") + "+fmt(s.b2,3)+"("+fmt(P.L/2,2)+") − "+P.w+"("+fmt(P.L/2,2)+")²/2 = "+fmt(s.Mm,3)+" kN m</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Entries of [k] for an inclined member", "Entri [k] bagi member condong"), 4),
    ("b2", ("A vertical load on an inclined member", "Load menegak pada member condong"), 4),
    ("b3", ("The free joint of an L-frame", "Joint bebas sebuah L-frame"), 4),
    ("b4", ("End forces and the moment in a beam member", "End force dan moment dalam member beam"), 5),
]

LAB_TASKS = [
    ("rot90", ("Tab 1: Press Element 1, or turn the member to β = 90° with L = 5 m. Where do EA/L and 12EI/L³ sit in [k] now? Read k<sub>11</sub>, k<sub>22</sub> and k<sub>13</sub>.",
               "Tab 1: Tekan Element 1, atau pusingkan member ke β = 90° dengan L = 5 m. Di manakah EA/L dan 12EI/L³ berada dalam [k] sekarang? Baca k<sub>11</sub>, k<sub>22</sub> dan k<sub>13</sub>."),
              ("detected in Tab 1 when the member is at β = 90° with L = 5 m and the text’s E, A and I (the Element 1 button, or the β slider)",
               "dikesan dalam Tab 1 apabila member berada pada β = 90° dengan L = 5 m serta E, A dan I seperti dalam teks (butang Element 1, atau slider β)")),
    ("we42", ("Tab 2: Press Worked Example 4.2. Which rows and columns of [K] are struck out? What are K<sub>44</sub>, D<sub>3</sub> … D<sub>6</sub> and the reactions?",
              "Tab 2: Tekan Worked Example 4.2. Baris dan lajur [K] yang manakah dibuang? Berapakah K<sub>44</sub>, D<sub>3</sub> … D<sub>6</sub> dan reaction?"),
             ("detected when the Worked Example 4.2 button is pressed", "dikesan apabila butang Worked Example 4.2 ditekan")),
    ("sag", ("Tab 3: Worked Example 4.2, member 2 (the beam): move the probe to the largest sagging moment. Where is it, what is V there, and what is M at the knee?",
             "Tab 3: Worked Example 4.2, member 2 (beam): gerakkan probe ke sagging moment terbesar. Di manakah ia, berapakah V di situ, dan berapakah M pada knee?"),
            ("detected in Tab 3 when the probe on member 2 of the Worked Example 4.2 frame is within 0.02 m of the point where V = 0, with any number of elements per member",
             "dikesan dalam Tab 3 apabila probe pada member 2 bagi frame Worked Example 4.2 berada dalam lingkungan 0.02 m dari titik tempat V = 0, dengan sebarang bilangan element setiap member")),
    ("portal", ("Tab 4: Choose the fixed-base portal. Compare the base and top moments and the sway with slope-deflection, first with rigid members (A × 10⁴) and then with the real A.",
                "Tab 4: Pilih portal bertapak fixed. Bandingkan moment tapak dan puncak serta sway dengan slope-deflection, mula-mula dengan member rigid (A × 10⁴) dan kemudian dengan A sebenar."),
               ("detected in Tab 4 when the fixed-base portal with the default data has been shown with both axial settings, rigid and real A",
                "dikesan dalam Tab 4 apabila portal bertapak fixed dengan data asal telah dipaparkan dengan kedua-dua tetapan axial, rigid dan real A")),
]

GLOSSARY = [
    ("plane frame", "Straight members in one plane joined by rigid joints, loaded at the joints and along the members; each member carries N, V and M.", "Member lurus dalam satu satah yang disambung oleh rigid joint, dibebani pada joint dan di sepanjang member; setiap member membawa N, V dan M."),
    ("rigid joint", "A joint that keeps the angles between its members: all member ends at it share one rotation, and moments pass from one member to the next.", "Joint yang mengekalkan sudut di antara member-nya: semua hujung member padanya berkongsi satu rotation, dan moment berpindah dari satu member ke member seterusnya."),
    ("beam-column element", "The bar element and the Euler–Bernoulli beam element in one member: three dofs per node (u′, v′, θ), six per element.", "Bar element dan Euler–Bernoulli beam element dalam satu member: tiga dof setiap node (u′, v′, θ), enam setiap element."),
    ("local dofs {d′}", "d′<sub>1</sub>, d′<sub>4</sub> along the member, d′<sub>2</sub>, d′<sub>5</sub> across it, d′<sub>3</sub>, d′<sub>6</sub> rotations, (4.42).", "d′<sub>1</sub>, d′<sub>4</sub> di sepanjang member, d′<sub>2</sub>, d′<sub>5</sub> merentasinya, d′<sub>3</sub>, d′<sub>6</sub> rotation, (4.42)."),
    ("global dofs D", "D<sub>3i−2</sub> (x), D<sub>3i−1</sub> (y) and D<sub>3i</sub> (θ) at node i; 3n in all for n nodes.", "D<sub>3i−2</sub> (x), D<sub>3i−1</sub> (y) dan D<sub>3i</sub> (θ) pada node i; 3n kesemuanya bagi n node."),
    ("[k′] of the beam-column", "The 6 × 6 local stiffness (4.43): EA/L in rows/columns 1, 4, the beam terms in 2, 3, 5, 6, zero coupling.", "Local stiffness 6 × 6 (4.43): EA/L dalam baris/lajur 1, 4, term beam dalam 2, 3, 5, 6, tiada gandingan."),
    ("transformation matrix [T]", "The 6 × 6 matrix of (4.51): the 2 × 2 rotation [c s; −s c] on the translations of each node and 1 on each rotation; {d′} = [T]{d}.", "Matrix 6 × 6 dalam (4.51): rotation 2 × 2 [c s; −s c] pada translation setiap node dan 1 pada setiap rotation; {d′} = [T]{d}."),
    ("orthogonal matrix", "A matrix whose inverse is its transpose, [T]<sup>−1</sup> = [T]<sup>T</sup>; a pure rotation.", "Matrix yang inverse-nya ialah transpose-nya, [T]<sup>−1</sup> = [T]<sup>T</sup>; rotation semata-mata."),
    ("element global stiffness [k]", "[k] = [T]<sup>T</sup>[k′][T] (4.47): the member’s stiffness in global x, y, θ, ready to be assembled.", "[k] = [T]<sup>T</sup>[k′][T] (4.47): stiffness member dalam x, y, θ global, sedia untuk di-assemble."),
    ("equivalent nodal loads {q′}", "Nodal forces and moments equivalent to a member load: qL/2, qL²/12, qL/2, −qL²/12 for uniform q across, (3.45); q<sub>x</sub>L/2 along, (2.42b).", "Nodal force dan moment yang setara dengan load pada member: qL/2, qL²/12, qL/2, −qL²/12 bagi q seragam merentasi, (3.45); q<sub>x</sub>L/2 di sepanjang, (2.42b)."),
    ("end forces {b′}", "The forces and moments the joints apply to a member’s ends, in local directions: {b′} = [k′]{d′} − {q′}, from (4.8) with {r′} = {q′} + {b′}.", "Force dan moment yang dikenakan oleh joint pada hujung member, dalam arah local: {b′} = [k′]{d′} − {q′}, daripada (4.8) dengan {r′} = {q′} + {b′}."),
    ("joint load", "A force or couple applied at a node; it goes straight into the global {R}.", "Force atau couple yang dikenakan pada node; ia terus dimasukkan ke dalam {R} global."),
    ("load in global directions", "A load per metre of member given along x and y (self-weight, snow); resolved into q = −s w<sub>x</sub> + c w<sub>y</sub> and q<sub>x</sub> = c w<sub>x</sub> + s w<sub>y</sub>.", "Load setiap meter member yang diberi dalam arah x dan y (berat sendiri, salji); dileraikan kepada q = −s w<sub>x</sub> + c w<sub>y</sub> dan q<sub>x</sub> = c w<sub>x</sub> + s w<sub>y</sub>."),
    ("pin support (frame)", "Stops both translations of a node and leaves its rotation free: D<sub>3i−2</sub> = D<sub>3i−1</sub> = 0, zero moment there.", "Menahan kedua-dua translation node dan membiarkan rotation-nya bebas: D<sub>3i−2</sub> = D<sub>3i−1</sub> = 0, moment sifar di situ."),
    ("fixed support (clamp)", "Stops both translations and the rotation of a node: D<sub>3i−2</sub> = D<sub>3i−1</sub> = D<sub>3i</sub> = 0.", "Menahan kedua-dua translation dan rotation node: D<sub>3i−2</sub> = D<sub>3i−1</sub> = D<sub>3i</sub> = 0."),
    ("roller (frame)", "Stops the translation normal to its surface only; on a level surface D<sub>3i−1</sub> = 0.", "Menahan translation yang normal kepada permukaannya sahaja; pada permukaan rata D<sub>3i−1</sub> = 0."),
    ("reactions B", "B = [K]{D} − {R} in the struck rows; the forces and moments the supports apply, in global directions.", "B = [K]{D} − {R} dalam baris yang dibuang; force dan moment yang dikenakan oleh support, dalam arah global."),
    ("end actions N, V, M", "Internal forces with structural signs: N tension +, V = dM/dx, M sagging +; N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>.", "Force dalaman dengan tanda struktur: N tension +, V = dM/dx, M sagging +; N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>."),
    ("sagging · hogging", "Sagging: tension on the −y′ face (the underside of a level member); hogging: tension on the +y′ face.", "Sagging: tension pada muka −y′ (bahagian bawah member mendatar); hogging: tension pada muka +y′."),
    ("bending moment diagram", "M(x) along each member, drawn on its tension side; from statics, M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2.", "M(x) di sepanjang setiap member, dilukis pada sisi tension-nya; daripada statik, M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2."),
    ("portal frame · sway", "Two columns and a beam with rigid knees; under a sideways load the top moves sideways (sway).", "Dua tiang dan satu beam dengan rigid knee; di bawah load sisi, bahagian atas bergerak ke sisi (sway)."),
    ("slope-deflection", "A classical hand method for frames, in end rotations and sway, that neglects axial shortening.", "Kaedah tangan klasik untuk frame, dalam sebutan rotation hujung dan sway, yang mengabaikan pemendekan axial."),
]


def short_notes(A):
    return (
        "<h3>§1 " + B("Element", "Element") + "</h3>" + A.eq("f_gdofs", None, 0.4)
        + LI([("Beam-column = bar (d′<sub>1</sub>, d′<sub>4</sub>) + beam (d′<sub>2</sub>, d′<sub>3</sub>, d′<sub>5</sub>, d′<sub>6</sub>).", "Beam-column = bar (d′<sub>1</sub>, d′<sub>4</sub>) + beam (d′<sub>2</sub>, d′<sub>3</sub>, d′<sub>5</sub>, d′<sub>6</sub>).")])
        + "<h3>§2 [k′], {q′}</h3>" + A.eq("f_kloc", "(4.43)", 0.3) + A.eq("f_quni", None, 0.36)
        + "<h3>§3 [T]</h3>" + A.eq("f_T", "(4.51)", 0.3) + A.eq("f_trans", None, 0.3) + A.eq("f_kblock", None, 0.3)
        + "<h3>§4 " + B("Assembly, supports", "Assembly, support") + "</h3>" + A.eq("f_supp", None, 0.36)
        + P("Worked Example 4.2: K<sub>44</sub> = 2003 × 10³; D<sub>3</sub> … D<sub>6</sub> = 7.62 × 10<sup>−5</sup>, 5.25 × 10<sup>−6</sup>, −5.26 × 10<sup>−6</sup>, −1.55 × 10<sup>−4</sup>; B = 0.49, 8.42, −10.49, 11.58 kN, −8.79 kN m.",
            "Worked Example 4.2: K<sub>44</sub> = 2003 × 10³; D<sub>3</sub> … D<sub>6</sub> = 7.62 × 10<sup>−5</sup>, 5.25 × 10<sup>−6</sup>, −5.26 × 10<sup>−6</sup>, −1.55 × 10<sup>−4</sup>; B = 0.49, 8.42, −10.49, 11.58 kN, −8.79 kN m.")
        + "<h3>§5 " + B("Back to the members", "Kembali kepada member") + "</h3>" + A.eq("f_endact", None, 0.36) + A.eq("f_along", None, 0.36)
        + P("{b′}<sup>1</sup> = {8.42, −0.49, 0, −8.42, 0.49, −2.47}; {b′}<sup>2</sup> = {10.49, 8.42, 2.47, −10.49, 11.58, −8.79}; M<sub>max</sub> = 4.62 kN m at 1.684 m.",
            "{b′}<sup>1</sup> = {8.42, −0.49, 0, −8.42, 0.49, −2.47}; {b′}<sup>2</sup> = {10.49, 8.42, 2.47, −10.49, 11.58, −8.79}; M<sub>max</sub> = 4.62 kN m pada 1.684 m.")
        + LI([("Misprints: caption I = 10<sup>−4</sup> → 1.333 × 10<sup>−4</sup>; (4.57) [T]{r′} → [T]<sup>T</sup>{r′}; (4.65) left side; Table 4.6 −4.43 → −8.43; “Eq. (4.45)” before (4.70) → Eq. (4.8), with {r′} = {q′} + {b′}.",
               "Salah cetak: kapsyen I = 10<sup>−4</sup> → 1.333 × 10<sup>−4</sup>; (4.57) [T]{r′} → [T]<sup>T</sup>{r′}; (4.65) sebelah kiri; Jadual 4.6 −4.43 → −8.43; “Eq. (4.45)” sebelum (4.70) → Eq. (4.8), dengan {r′} = {q′} + {b′}.")])
        + "<h3>§6 " + B("Checks", "Semakan") + "</h3>"
        + LI([("Propped cantilever: −qL²/8, 9qL²/128 at 5L/8, exact with one element. Fixed-base portal (ρ = 2.5): 13.28, 11.72 kN m with A × 10⁴.", "Propped cantilever: −qL²/8, 9qL²/128 pada 5L/8, tepat dengan satu element. Portal bertapak fixed (ρ = 2.5): 13.28, 11.72 kN m dengan A × 10⁴.")])
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan dalam kotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("Element matrices", "Element matrix") + '</td><td>' + B("E, A, I, L, β of a member and its load; wanted: [k′], [T], [k] or some of their entries, {q′} and {q}.", "E, A, I, L, β bagi satu member dan load-nya; dikehendaki: [k′], [T], [k] atau sebahagian entrinya, {q′} dan {q}.") + '</td><td>' + B("(4.43), (4.51), (4.47); resolve a vertical load into q, q<sub>x</sub> first. Trap: a downward load entered as +q on a β = 0 member.", "(4.43), (4.51), (4.47); leraikan load menegak kepada q, q<sub>x</sub> dahulu. Perangkap: load ke bawah dimasukkan sebagai +q pada member β = 0.") + '</td></tr>'
    + '<tr><td>' + B("Assemble and solve", "Assemble dan selesaikan") + '</td><td>' + B("A frame of two or three members with one or two free joints; wanted: the reduced [K]{D} = {R}, {D}, the reactions.", "Frame dua atau tiga member dengan satu atau dua joint bebas; dikehendaki: reduced [K]{D} = {R}, {D}, reaction.") + '</td><td>' + B("Dof map {3i−2, 3i−1, 3i, …}, add only the rows of the free dofs, solve, struck rows for B, ΣF<sub>x</sub>, ΣF<sub>y</sub>, ΣM. Trap: fixing the rotation at a pin.", "Dof map {3i−2, 3i−1, 3i, …}, tambah baris dof bebas sahaja, selesaikan, baris yang dibuang untuk B, ΣF<sub>x</sub>, ΣF<sub>y</sub>, ΣM. Perangkap: menetapkan rotation pada pin.") + '</td></tr>'
    + '<tr><td>' + B("Back to the members", "Kembali kepada member") + '</td><td>' + B("A solved {D}; wanted: {d′}, {b′}, N, V, M, the moment diagram with its largest sagging value.", "{D} yang telah diselesaikan; dikehendaki: {d′}, {b′}, N, V, M, rajah moment dengan nilai sagging terbesarnya.") + '</td><td>' + B("{d′} = [T]{d}, {b′} = [k′]{d′} − {q′}, M(x) by statics, V = 0 for M<sub>max</sub>. Trap: forgetting −{q′}, or [T] in place of [T]<sup>T</sup> for the reactions.", "{d′} = [T]{d}, {b′} = [k′]{d′} − {q′}, M(x) melalui statik, V = 0 untuk M<sub>max</sub>. Perangkap: terlupa −{q′}, atau [T] menggantikan [T]<sup>T</sup> untuk reaction.") + '</td></tr></table></div>'
    + P("Units follow the text: kN and m, so E is in kN m<sup>−2</sup>, stiffnesses in kN m<sup>−1</sup> (translations) and kN m (rotations), displacements in m and rotations in rad.", "Unit mengikut teks: kN dan m, jadi E dalam kN m<sup>−2</sup>, stiffness dalam kN m<sup>−1</sup> (translation) dan kN m (rotation), displacement dalam m dan rotation dalam rad.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: Worked Example 4.2 ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · The text’s Worked Example 4.2, solved and checked", "Contoh 1 · Worked Example 4.2 dalam teks, diselesaikan dan disemak") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> two members at 90° and 0°, a member load, a pin and a clamp, reactions, end forces, moment diagram</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.3.3</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The frame of the figure has a 5 m column pinned at node 1 and a 4 m beam clamped at node 3; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², I = 1.333 × 10<sup>−4</sup> m⁴ for both members. '
         'It carries 10 kN along +x at node 2 and 5 kN m<sup>−1</sup> downward on the beam. (a) Form [k′] and {q′} of each element and [k] of the column. (b) Assemble [K] and {R}, impose the supports and solve. '
         '(c) Find the reactions and check equilibrium. (d) Find the end forces of both members and draw the bending moment diagram, with the largest sagging moment.</div>')
    body = (head + q + A.fig("fig_we", "The frame of Example 1 (text Fig. 4.10).", "Frame bagi Contoh 1 (teks Rajah 4.10).", 600)
            + PIC("The sideways 10 kN pushes the knee towards the clamp; the beam, braced by the clamp, carries it there as compression, 10.49 kN, a little more than the load because the pin also pushes the foot of the column towards the clamp. The 20 kN on the beam goes partly to the clamp and partly down the column to the pin. "
                  "The pin cannot hold a moment, so the column bends only through the knee, and the clamp, which can, takes the largest hogging moment of the frame.",
                  "10 kN ke sisi menolak knee ke arah clamp; beam, yang ditahan oleh clamp, membawanya ke situ sebagai compression, 10.49 kN, sedikit lebih daripada load kerana pin juga menolak kaki tiang ke arah clamp. 20 kN pada beam pergi sebahagiannya ke clamp dan sebahagiannya turun melalui tiang ke pin. "
                  "Pin tidak boleh menahan moment, jadi tiang hanya melentur melalui knee, dan clamp, yang boleh menahannya, mengambil hogging moment terbesar dalam frame.")
            + PLAN("[k′]<sup>1,2</sup>, {q′}<sup>2</sup> → [T]<sup>1</sup> (β = 90°) → [k]<sup>1</sup> → dof maps → [K], {R} → strike 1, 2, 7, 8, 9 → D<sub>3</sub> … D<sub>6</sub> → B → {d′}, {b′} → N, V, M.")
            + XSTEP(1, "(a) Local matrices and member loads", "(a) Matrix local dan load pada member", 4, A.eq("f_we_coef") + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_k1L", None, 0.46) + A.eq("f_we_k1R", "(4.52)", 0.46) + '</div>') + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_k2L", None, 0.46) + A.eq("f_we_k2R", "(4.54)", 0.46) + '</div>') + A.eq("f_we_q") + A.eq("f_we_r"))
            + XSTEP(2, "(a) The column in global axes", "(a) Tiang dalam paksi global", 3, A.eq("f_T90") + ('<div class="eqrow" style="column-gap:4px">' + A.eq("f_we_kg1L", None, 0.46) + A.eq("f_we_kg1R", "(4.56)", 0.46) + '</div>')
                    + P("Element 2 has β = 0, so [k]<sup>2</sup> = [k′]<sup>2</sup> and {r}<sup>2</sup> = {r′}<sup>2</sup>.", "Element 2 mempunyai β = 0, jadi [k]<sup>2</sup> = [k′]<sup>2</sup> dan {r}<sup>2</sup> = {r′}<sup>2</sup>."))
            + XSTEP(3, "(b) Assembly", "(b) Assembly", 3, A.eq("f_we_map") + P("Element 1 fills rows and columns 1–6 of the 9 × 9 [K], element 2 fills 4–9 (Notes §4); at node 2 they add:", "Element 1 mengisi baris dan lajur 1–6 bagi [K] 9 × 9, element 2 mengisi 4–9 (Nota §4); pada node 2 kedua-duanya dicampurkan:") + A.eq("f_K44") + A.eq("f_we_R", "(4.61)"))
            + XSTEP(4, "(b) Supports and solution", "(b) Support dan penyelesaian", 3, P("Pin at node 1: D<sub>1</sub> = D<sub>2</sub> = 0, D<sub>3</sub> free; clamp at node 3: D<sub>7</sub> = D<sub>8</sub> = D<sub>9</sub> = 0.", "Pin di node 1: D<sub>1</sub> = D<sub>2</sub> = 0, D<sub>3</sub> bebas; clamp di node 3: D<sub>7</sub> = D<sub>8</sub> = D<sub>9</sub> = 0.")
                    + A.eq("f_we_red", "(4.63)") + A.eq("f_we_D", "(4.64)")
                    + CHK(B("Row 4: 10³[6.40(7.615 × 10<sup>−5</sup>) + 2002.6(5.247 × 10<sup>−6</sup>) + 6.40(−1.554 × 10<sup>−4</sup>)] = 0.487 + 10.508 − 0.995 = 10.0 kN ✓", "Baris 4: 10³[6.40(7.615 × 10<sup>−5</sup>) + 2002.6(5.247 × 10<sup>−6</sup>) + 6.40(−1.554 × 10<sup>−4</sup>)] = 0.487 + 10.508 − 0.995 = 10.0 kN ✓")))
            + XSTEP(5, "(c) Reactions and equilibrium", "(c) Reaction dan equilibrium", 2, A.eq("f_we_B", "(4.66)") + A.eq("f_we_eq"))
            + XSTEP(6, "(d) End forces", "(d) End force", 3, A.eq("f_we_d1", "(4.69)") + A.eq("f_we_b1", "(4.70)") + A.eq("f_we_b2", "(4.72)")
                    + CHK(B("At the pin b′<sup>1</sup><sub>3</sub> = 0 ✓; at the knee b′<sup>1</sup><sub>6</sub> + b′<sup>2</sup><sub>3</sub> = −2.47 + 2.47 = 0 ✓; at the clamp b′<sup>2</sup><sub>6</sub> = B<sub>9</sub> ✓", "Pada pin b′<sup>1</sup><sub>3</sub> = 0 ✓; pada knee b′<sup>1</sup><sub>6</sub> + b′<sup>2</sup><sub>3</sub> = −2.47 + 2.47 = 0 ✓; pada clamp b′<sup>2</sup><sub>6</sub> = B<sub>9</sub> ✓")))
            + XSTEP(7, "(d) N, V, M and the moment diagram", "(d) N, V, M dan rajah moment", 2, A.eq("f_we_col") + A.eq("f_we_beam")
                    + A.fig("fig_we_NVM", "Example 1: M on the tension side, V and N.", "Contoh 1: M pada sisi tension, V dan N.", 700)
                    + ANS("D<sub>3</sub> = 7.62 × 10<sup>−5</sup> rad, D<sub>4</sub> = 5.25 × 10<sup>−6</sup> m, D<sub>5</sub> = −5.26 × 10<sup>−6</sup> m, D<sub>6</sub> = −1.55 × 10<sup>−4</sup> rad; B<sub>1</sub> = 0.49, B<sub>2</sub> = 8.42, B<sub>7</sub> = −10.49, B<sub>8</sub> = 11.58 kN, B<sub>9</sub> = −8.79 kN m; "
                          "column N = −8.42 kN, M from 0 to −2.47 kN m; beam N = −10.49 kN, M = −2.47 (knee), 4.62 at x = 1.684 m, −8.79 kN m (clamp)."))
            + INTERP("Every printed number of the example is reproduced, with I = 1.333 × 10<sup>−4</sup> m⁴, the value of the printed matrices and the MATLAB code; the caption’s 10<sup>−4</sup> is a misprint, and it is what the text’s “Software” column appears to have used. "
                     "The knee moves only 5 μm: the beam, held by the clamp, is 780 times stiffer axially than the column is in sway (K<sub>44</sub> = 2.56 + 2000). The pin forces the column’s moment to zero at its foot, so the column is lightly loaded in bending; making node 1 a clamp would draw moment into it and relieve the beam.",
                     "Setiap nombor yang dicetak dalam contoh ini dihasilkan semula, dengan I = 1.333 × 10<sup>−4</sup> m⁴, iaitu nilai dalam matrix yang dicetak dan kod MATLAB; 10<sup>−4</sup> dalam kapsyen ialah salah cetak, dan itulah yang nampaknya digunakan oleh lajur “Software” dalam teks. "
                     "Knee hanya bergerak 5 μm: beam, yang ditahan oleh clamp, 780 kali lebih kaku secara axial berbanding sway tiang (K<sub>44</sub> = 2.56 + 2000). Pin memaksa moment tiang menjadi sifar di kakinya, jadi tiang dibebani ringan dari segi lenturan; menjadikan node 1 sebagai clamp akan menarik moment ke dalamnya dan meringankan beam.")
            + SCHEME([("[k′] of both elements and {q′}<sup>2</sup>", "[k′] bagi kedua-dua element dan {q′}<sup>2</sup>", 4), ("[T] at β = 90° and [k]<sup>1</sup>", "[T] pada β = 90° dan [k]<sup>1</sup>", 3), ("[K] and {R} by dof maps", "[K] dan {R} melalui dof map", 3),
                      ("Supports, reduced system, solution with a check", "Support, reduced system, penyelesaian dengan semakan", 3), ("Reactions and equilibrium", "Reaction dan equilibrium", 2), ("{d′}, {b′} of both members", "{d′}, {b′} bagi kedua-dua member", 3), ("N, V, M and the moment diagram", "N, V, M dan rajah moment", 2)], 20))
    X.append(("y1", "Worked Example 4.2, solved and checked", "Worked Example 4.2, diselesaikan dan disemak", body))

    # ---- Example 2: an L-frame fixed at both ends ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · An L-frame fixed at both ends: one free joint", "Contoh 2 · L-frame yang di-clamp pada kedua-dua hujung: satu joint bebas") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> the 3 × 3 system of a free joint, end forces, reactions, moment diagram</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.3, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>The frame of the figure has a 4 m column (element 1, node 1 → node 2) and a 6 m beam (element 2, node 2 → node 3), both fixed at their far ends. E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.01 m², I = 2 × 10<sup>−4</sup> m⁴ for both. '
         'The knee carries 15 kN along +x and the beam 12 kN m<sup>−1</sup> downward. (a) Set up the reduced equations of the free joint and solve them. (b) Find the end forces of both members and the reactions, and check equilibrium. (c) Draw the bending moment diagram and give the largest sagging moment.</div>')
    body = (head + q + A.fig("fig_x2", "The L-frame of Example 2, and its bending moment diagram.", "L-frame bagi Contoh 2, dan rajah bending moment-nya.", 640)
            + PIC("Only node 2 can move, so there are three unknowns: D<sub>4</sub>, D<sub>5</sub>, D<sub>6</sub>. The gravity load on the beam tries to rotate the knee clockwise (D<sub>6</sub> &lt; 0) and the column resists it; the 15 kN sideways load is resisted mainly by the beam acting as a strut to the clamp, so the sway will be tiny. "
                  "If the knee could not rotate, both beam ends would carry the fixed-end moment qL²/12 = 36 kN m; the joint rotation moves moment from the knee to the far clamp.",
                  "Hanya node 2 boleh bergerak, jadi terdapat tiga unknown: D<sub>4</sub>, D<sub>5</sub>, D<sub>6</sub>. Load graviti pada beam cuba memutar knee mengikut arah jam (D<sub>6</sub> &lt; 0) dan tiang menahannya; load sisi 15 kN ditahan terutamanya oleh beam yang bertindak sebagai strut ke clamp, jadi sway akan sangat kecil. "
                  "Jika knee tidak boleh berputar, kedua-dua hujung beam akan membawa fixed-end moment qL²/12 = 36 kN m; rotation joint memindahkan moment dari knee ke clamp yang jauh.")
            + PLAN("coefficients → node-2 blocks of [k]<sup>1</sup> (β = 90°) and [k]<sup>2</sup> → rows 4–6 of [K], R<sub>4</sub> … R<sub>6</sub> → solve 3 × 3 → {d′}, {b′} → B, ΣF → M(x).")
            + XSTEP(1, "(a) Element coefficients", "(a) Pekali element", 3, A.eq("x2_coef"))
            + XSTEP(2, "(a) The node-2 blocks", "(a) Blok node 2", 4,
                    P("Node 2 is the end node of the column, rotated by β = 90° (its x row takes 12EI/L³, its y row EA/L, and k<sub>46</sub> = +6EI/L², from (4.47)), and the start node of the beam, with β = 0:",
                      "Node 2 ialah node hujung bagi tiang, diputar sebanyak β = 90° (baris x-nya mengambil 12EI/L³, baris y-nya EA/L, dan k<sub>46</sub> = +6EI/L², daripada (4.47)), dan node permulaan bagi beam, dengan β = 0:")
                    + A.eq("x2_blocks"))
            + XSTEP(3, "(a) Loads and the reduced system", "(a) Load dan reduced system", 3, A.eq("x2_R") + A.eq("x2_red"))
            + XSTEP(4, "(a) Solution", "(a) Penyelesaian", 3, A.eq("x2_D")
                    + CHK(B("Row 6: 10³[15(6.817 × 10<sup>−5</sup>) + 6.667(−6.440 × 10<sup>−5</sup>) + 66.67(−5.489 × 10<sup>−4</sup>)] = 1.02 − 0.43 − 36.59 = −36.0 kN m ✓", "Baris 6: 10³[15(6.817 × 10<sup>−5</sup>) + 6.667(−6.440 × 10<sup>−5</sup>) + 66.67(−5.489 × 10<sup>−4</sup>)] = 1.02 − 0.43 − 36.59 = −36.0 kN m ✓")))
            + XSTEP(5, "(b) End forces and reactions", "(b) End force dan reaction", 4, A.eq("x2_d") + A.eq("x2_b") + A.eq("x2_B") + A.eq("x2_eq"))
            + XSTEP(6, "(c) Bending moment diagram", "(c) Rajah bending moment", 3, A.eq("x2_M")
                    + ANS("D<sub>4</sub> = 6.82 × 10<sup>−5</sup> m, D<sub>5</sub> = −6.44 × 10<sup>−5</sup> m, D<sub>6</sub> = −5.49 × 10<sup>−4</sup> rad; B<sub>1</sub> = 7.72, B<sub>2</sub> = 32.20 kN, B<sub>3</sub> = −9.96 kN m, B<sub>7</sub> = −22.72, B<sub>8</sub> = 39.80 kN, B<sub>9</sub> = −43.75 kN m; "
                          "M = 9.96 (base), −20.93 (knee), 22.26 at x = 2.683 m, −43.75 kN m (clamp)."))
            + INTERP("The knee rotation cuts the hogging moment there from 36 to 20.93 kN m and raises it at the far clamp to 43.75 kN m: the clamp gains roughly half of what the knee sheds, the carry-over of the moment distribution method. "
                     "The column base pushes in +x (B<sub>1</sub> = +7.72 kN), the same way as the applied 15 kN: the column is bent mainly by the knee rotation, not by sway, so the clamp at node 3 takes 15 + 7.72 = 22.72 kN. "
                     "The sway, 0.068 mm, is small because the beam’s axial stiffness, 333 × 10³ kN m<sup>−1</sup>, is 44 times the column’s sway stiffness, 7.5 × 10³ kN m<sup>−1</sup>.",
                     "Rotation knee mengurangkan hogging moment di situ daripada 36 kepada 20.93 kN m dan menaikkannya di clamp yang jauh kepada 43.75 kN m: clamp memperoleh kira-kira separuh daripada apa yang dilepaskan oleh knee, iaitu carry-over dalam moment distribution method. "
                     "Tapak tiang menolak dalam arah +x (B<sub>1</sub> = +7.72 kN), sama arah dengan 15 kN yang dikenakan: tiang dilenturkan terutamanya oleh rotation knee, bukan oleh sway, jadi clamp di node 3 mengambil 15 + 7.72 = 22.72 kN. "
                     "Sway, 0.068 mm, adalah kecil kerana axial stiffness beam, 333 × 10³ kN m<sup>−1</sup>, ialah 44 kali sway stiffness tiang, 7.5 × 10³ kN m<sup>−1</sup>.")
            + SCHEME([("Coefficients of both members", "Pekali kedua-dua member", 3), ("Node-2 blocks, the column through [T]", "Blok node 2, tiang melalui [T]", 4), ("R<sub>4</sub> … R<sub>6</sub> and the reduced system", "R<sub>4</sub> … R<sub>6</sub> dan reduced system", 3),
                      ("Solution with a check", "Penyelesaian dengan semakan", 3), ("{b′}, reactions and equilibrium", "{b′}, reaction dan equilibrium", 4), ("Moment diagram and M<sub>max</sub>", "Rajah moment dan M<sub>max</sub>", 3)], 20))
    X.append(("y2", "An L-frame fixed at both ends", "L-frame yang di-clamp pada kedua-dua hujung", body))

    # ---- Example 3: an inclined member with a vertical load ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · An inclined member under a vertical load, checked as a propped cantilever", "Contoh 3 · Member condong di bawah load menegak, disemak sebagai propped cantilever") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> a load in global directions, [T] at 36.87°, one unknown, reactions in global axes, classical check</span><span><b>' + B("Units", "Unit") + '</b> kN, m</span><span><b>' + B("Source", "Sumber") + '</b> text §4.3, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A sloping member runs from node 1 (0, 0), where it is fixed, to node 2 (4, 3) m, where it is pinned. E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.01 m², I = 1 × 10<sup>−4</sup> m⁴. '
         'It carries 6 kN per metre of its length acting vertically downward. (a) Resolve the load into local components and form {q′} and {q} = [T]<sup>T</sup>{q′}. (b) Solve for the free dof. (c) Find {b′} and the reactions in global axes. (d) Find N(x), V(x), M(x) and the largest sagging moment, and check them against the propped cantilever.</div>')
    body = (head + q + A.fig("fig_x3", "The member of Example 3, and its bending moment diagram.", "Member bagi Contoh 3, dan rajah bending moment-nya.", 640)
            + PIC("The vertical load has a component across the member, which bends it, and a component along it, which the two supports share as axial force. The pin stops both translations of node 2, so only its rotation D<sub>6</sub> is free. "
                  "In bending, the member is a propped cantilever under the across component; along it, a bar held at both ends.",
                  "Load menegak mempunyai komponen yang merentasi member, yang melenturkannya, dan komponen di sepanjangnya, yang dikongsi oleh kedua-dua support sebagai axial force. Pin menahan kedua-dua translation node 2, jadi hanya rotation-nya D<sub>6</sub> yang bebas. "
                  "Dari segi lenturan, member ini ialah propped cantilever di bawah komponen merentasi; di sepanjangnya, bar yang ditahan pada kedua-dua hujung.")
            + PLAN("c, s → q, q<sub>x</sub> → {q′}, {q} → strike D<sub>1</sub> … D<sub>5</sub> → k<sub>66</sub>D<sub>6</sub> = R<sub>6</sub> → {d′}, {b′} → B = [T]<sup>T</sup>{b′} → N, V, M → propped cantilever.")
            + XSTEP(1, "(a) Geometry and the load in local axes", "(a) Geometri dan load dalam paksi local", 4, A.eq("x3_geo") + A.eq("f_gload") + A.eq("x3_load"))
            + XSTEP(2, "(a) {q′} and {q}", "(a) {q′} dan {q}", 3, A.eq("x3_q")
                    + CHK(B("q<sub>2</sub> + q<sub>5</sub> = −15 − 15 = −30 kN = −6 × 5, the whole load; q<sub>1</sub> = q<sub>4</sub> = 0, as for a vertical load ✓", "q<sub>2</sub> + q<sub>5</sub> = −15 − 15 = −30 kN = −6 × 5, seluruh load; q<sub>1</sub> = q<sub>4</sub> = 0, seperti bagi load menegak ✓")))
            + XSTEP(3, "(b) Supports and solution", "(b) Support dan penyelesaian", 3, P("Fixed at node 1: D<sub>1</sub> = D<sub>2</sub> = D<sub>3</sub> = 0; pin at node 2: D<sub>4</sub> = D<sub>5</sub> = 0. Rotations are not changed by [T], so k<sub>66</sub> = k′<sub>66</sub> = 4EI/L:",
                                                                                       "Fixed di node 1: D<sub>1</sub> = D<sub>2</sub> = D<sub>3</sub> = 0; pin di node 2: D<sub>4</sub> = D<sub>5</sub> = 0. Rotation tidak diubah oleh [T], jadi k<sub>66</sub> = k′<sub>66</sub> = 4EI/L:") + A.eq("x3_solve"))
            + XSTEP(4, "(c) End forces and reactions", "(c) End force dan reaction", 4, A.eq("x3_b") + A.eq("x3_B")
                    + CHK(B("ΣF<sub>x</sub> = −1.8 + 1.8 = 0; ΣF<sub>y</sub> = 17.4 + 12.6 − 30 = 0; b′<sub>6</sub> = 0 at the pin ✓", "ΣF<sub>x</sub> = −1.8 + 1.8 = 0; ΣF<sub>y</sub> = 17.4 + 12.6 − 30 = 0; b′<sub>6</sub> = 0 pada pin ✓")))
            + XSTEP(5, "(d) N, V, M and the classical check", "(d) N, V, M dan semakan klasik", 6, A.eq("x3_M") + A.eq("x3_classic")
                    + ANS("q = −4.8, q<sub>x</sub> = −3.6 kN m<sup>−1</sup>; D<sub>6</sub> = 6.25 × 10<sup>−4</sup> rad; {b′} = {9, 15, 15, 9, 9, 0}; B<sub>1</sub> = −1.8, B<sub>2</sub> = 17.4 kN, B<sub>3</sub> = 15 kN m, B<sub>4</sub> = 1.8, B<sub>5</sub> = 12.6 kN; "
                          "N from −9 to +9 kN, M = −15 kN m at the clamp and 8.44 kN m at x = 3.125 m."))
            + INTERP("The bending answers are those of a propped cantilever under 4.8 kN m<sup>−1</sup>, the load across the member, not under 6: only the across component bends it. The along component makes the lower half compressed and the upper half stretched, N from −9 to +9 kN, "
                     "because both supports hold the member along its axis; that is also why the horizontal reactions, ±1.8 kN, are not zero although the load is vertical. "
                     "A load given per metre of horizontal span (snow on a roof plan) would first be multiplied by c = 0.8 to give a load per metre of member.",
                     "Jawapan lenturan ialah jawapan propped cantilever di bawah 4.8 kN m<sup>−1</sup>, iaitu load yang merentasi member, bukan di bawah 6: hanya komponen merentasi yang melenturkannya. Komponen di sepanjang member menjadikan separuh bawah dalam compression dan separuh atas dalam tension, N dari −9 hingga +9 kN, "
                     "kerana kedua-dua support menahan member di sepanjang paksinya; itulah juga sebab reaction mendatar, ±1.8 kN, tidak sifar walaupun load menegak. "
                     "Load yang diberi setiap meter rentang mendatar (salji pada pelan bumbung) perlu didarab dahulu dengan c = 0.8 untuk memberi load setiap meter member.")
            + SCHEME([("c, s and the local components q, q<sub>x</sub>", "c, s dan komponen local q, q<sub>x</sub>", 4), ("{q′} and {q} with the check", "{q′} dan {q} dengan semakan", 3), ("Supports and D<sub>6</sub>", "Support dan D<sub>6</sub>", 3),
                      ("{b′} and the global reactions with equilibrium", "{b′} dan reaction global dengan equilibrium", 4), ("N, V, M, M<sub>max</sub> and the propped-cantilever check", "N, V, M, M<sub>max</sub> dan semakan propped cantilever", 6)], 20))
    X.append(("y3", "An inclined member under a vertical load", "Member condong di bawah load menegak", body))
    return X


PYRUN = [
    ("Worked Example 4.2", "Worked Example 4.2",
     '''# Worked Example 4.2 (text Sec. 4.3.3): K, D, reactions, end forces, and the moment in the beam.
from fe_frame import we42_model, solve_frame, print_matrix, report, moment_extremes

res = solve_frame(**we42_model())                    # I = 1.333e-4, as the printed matrices
print_matrix(res["K"], 1e3, "[K]  (4.60)", "{:9.2f}")
print("free dofs:", res["free"])
print("D (4.64):", ["%.3e" % res["D"][d - 1] for d in res["free"]])
print("B (4.66):", {d: round(v, 3) for d, v in res["B"].items()})
report(res)                                          # {d'}, {b'} and N, V, M of each element
x, M, _, _ = moment_extremes(res, 2)
print(f"largest sagging moment in the beam: {M:.3f} kN m at x = {x:.3f} m from node 2")

r1 = solve_frame(**we42_model(I=1e-4))               # the caption's I: the 'Software' columns
print("with I = 1e-4:", {d: round(v, 3) for d, v in r1["B"].items()})
'''),
    ("A frame of your own", "Frame anda sendiri",
     '''# A frame of your own: edit the nodes, members, supports and loads, then Run.
from fe_frame import solve_frame, end_actions, moment_extremes, member_actions

nodes = [(0, 0), (0, 4), (6, 4), (6, 0)]          # node i is nodes[i-1], in m
members = [(1, 2), (2, 3), (4, 3)]                # element e: node i -> node j (beta measured from i)
fixed = [1, 2, 3, 10, 11, 12]                     # fixed bases at nodes 1 and 4 (a pin: drop 3 and 12)
loads = {4: 15.0}                                 # joint loads {dof: kN or kN m}: 15 kN along x at node 2
member_loads = {2: [("uniform", -12.0)]}          # 12 kN/m down on the beam (q is positive along +y')
E, A, I = 200e6, 0.01, 2e-4                       # one value each, or a list with one per member

res = solve_frame(nodes, members, E, A, I, fixed, loads, member_loads)
for d in res["free"]:
    print(f"D{d} = {res['D'][d - 1]: .4e}")
for d, B in res["B"].items():
    print(f"reaction B{d} = {B:9.3f}")
for e in range(1, len(members) + 1):
    ea = end_actions(res, e); xmax, Mmax, xmin, Mmin = moment_extremes(res, e)
    print(f"member {e}: N = {ea['N1']:8.3f} kN, M1 = {ea['M1']:8.3f}, M2 = {ea['M2']:8.3f} kN m,"
          f" Mmax = {Mmax:7.3f} at x = {xmax:.3f} m, Mmin = {Mmin:7.3f} at x = {xmin:.3f} m")
N, V, M = member_actions(res, 2, [0, 1.5, 3, 4.5, 6])
print("beam M at x = 0, 1.5, 3, 4.5, 6 m:", [round(float(m), 3) for m in M])
'''),
    ("Course example", "Contoh kursus", course_example("fe_frame.py")),
]
