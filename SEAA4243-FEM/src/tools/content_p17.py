"""Content of Eigenproblems, Part 2 (Week 7): free vibration. The equations of motion of the bar and the beam with
d'Alembert's inertia force, Galerkin with the consistent mass matrices, the eigenproblem ([K] - omega^2[M]){D} = 0,
natural frequencies and mode shapes, Worked Example 5.1, the plane frame and Worked Example 5.3, convergence, and a
revision of Weeks 1-7 for the Test. Text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Sections 5.1-5.4 and 5.6.

lambda = omega^2 > 0 and the statement is ([K] - lambda[M]){D} = 0 (Table 5.1, (5.26)). The beam mass uses
m24 = -3L^2 rho A L/420 ((5.49) misprints -13L^2; the notes say so where students meet it). Beam signs as Weeks 3 and 6.
Every number is printed by code/fe_vibration.py (src/mj/eqs_vib.py checks the typed ones against it)."""
from sitelib import B, P, LI, OL, H3, DEF, NOTE, OK, STEP, KP, TRY, MORE, QC, SB, MINI, XSTEP, ANS, CHK, PLAN, PIC, INTERP, SCHEME
from content_p1 import MCQ
from content_p11 import TEXT1D
from pyrun import course_example

PART = {
    "n": 17, "slug": "1d-07-vibration", "deck": "deck_b7", "eqs": ["eqs_vib"], "figs": ["figs_vib"],
    "topic": ("Eigenproblems", "Eigenproblems"), "part": "Part 2 of 2 · Vibration",
    "title": "Eigenproblems — Part 2",
    "sub": ("Free vibration as an eigenproblem: the equations of motion of the bar and the beam with d’Alembert’s inertia force, the consistent mass matrices, "
            "natural frequencies and mode shapes from ([K] − ω²[M]){D} = 0, the text’s cantilever and frame, convergence, and a revision of Weeks 1–7 for the Test.",
            "Free vibration sebagai eigenproblem: equation of motion bagi bar dan beam dengan inertia force d’Alembert, consistent mass matrix, "
            "natural frequency dan mode shape daripada ([K] − ω²[M]){D} = 0, cantilever dan frame dalam teks, convergence, dan ulang kaji Minggu 1–7 untuk Test."),
    "pdf": "pdf/vibration-slides.pdf",
    "lab": {"id": "vibration", "file": "../labs/vibration.html", "name": "Vibration Explorer", "inclass": "we51"},
    "after_extra": [("The Test this week: Weeks 1–7 (revise with the Notes and Exercises of all seven parts)", "Test minggu ini: Minggu 1–7 (ulang kaji dengan Nota dan Latihan ketujuh-tujuh bahagian)")],
    # optional, layered Explorers around the core one (src/EXPLORER_PLAN.md): untracked, placed in the notes with MORE()
    "more_labs": [
        {"id": "vib-sdof", "level": 1, "name": "Oscillator Explorer", "min": 10, "secs": "§1–§2",
         "blurb": ("One mass on a bar: pull it, let go, time the period. Then two masses: released in a mode shape they move in step; released anyhow, the motion is the sum of the two modes.",
                   "Satu jisim pada sebatang bar: tarik, lepaskan, ukur tempohnya. Kemudian dua jisim: dilepaskan dalam satu mode shape, kedua-duanya bergerak serentak; dilepaskan sebarangan, gerakannya ialah hasil tambah dua mode.")},
        {"id": "vib-mass", "level": 2, "name": "Mass Matrix Explorer", "min": 15, "secs": "§3–§4",
         "blurb": ("Where [m] comes from: the inertia load ρA ü is a distributed load, and its equivalent nodal loads are [m]{d̈}. Then the Rayleigh quotient of a shape you drag: never below ω<sub>1</sub>².",
                   "Dari mana datangnya [m]: inertia load ρA ü ialah distributed load, dan equivalent nodal load-nya ialah [m]{d̈}. Kemudian Rayleigh quotient bagi bentuk yang anda seret: tidak pernah di bawah ω<sub>1</sub>².")},
        {"id": "vib-lumped", "level": 3, "name": "Lumped Mass Explorer", "min": 20, "secs": "§4–§5",
         "blurb": ("Consistent mass comes from above, lumped mass from below, and their average beats both. In what sense are the modes orthogonal, and how many modes of a mesh can be trusted?",
                   "Consistent mass datang dari atas, lumped mass dari bawah, dan purata kedua-duanya mengatasi kedua-duanya. Dalam erti kata apa mode itu orthogonal, dan berapa banyak mode daripada satu mesh yang boleh dipercayai?")},
    ],
    "minutes": {"n1": 12, "n2": 14, "n3": 15, "n4": 12, "n5": 18, "n6": 21},
    "target_min": 35,
    "code": "vibration",
    "textref": "§5.1–§5.4 and §5.6",
    "text": TEXT1D,
    "covers": ("Last week a column deformed with no lateral load at a critical P. This week a structure moves with no load at all: pulled aside and let go, it vibrates at its own natural frequencies, in its own mode shapes. "
               "That is the second eigenproblem of the course. D’Alembert’s inertia force turns the bar and beam equations of Weeks 1 and 3 into equations of motion; Galerkin gives, beside the familiar [k], a new <b>consistent mass matrix</b> [m]; "
               "harmonic motion turns [K]{D} + [M]{D̈} = {0} into ([K] − ω²[M]){D} = 0. The text’s cantilever (Worked Example 5.1) and frame (Worked Example 5.3) are solved and checked against exact frequencies, and the last section revises Weeks 1–7: the Test is this week. "
               "After the mid-semester break, Week 9 starts two-dimensional heat transfer.",
               "Minggu lepas sebatang tiang berubah bentuk tanpa lateral load pada P kritikal. Minggu ini sebuah struktur bergerak tanpa sebarang load: ditarik ke tepi dan dilepaskan, ia bergetar pada natural frequency-nya sendiri, dalam mode shape-nya sendiri. "
               "Itulah eigenproblem kedua dalam kursus ini. Inertia force d’Alembert menukar persamaan bar dan beam dalam Minggu 1 dan 3 kepada equation of motion; Galerkin memberi, di samping [k] yang sudah dikenali, satu <b>consistent mass matrix</b> [m] yang baharu; "
               "gerakan harmonik menukar [K]{D} + [M]{D̈} = {0} kepada ([K] − ω²[M]){D} = 0. Cantilever dalam teks (Worked Example 5.1) dan frame (Worked Example 5.3) diselesaikan dan disemak dengan frequency tepat, dan seksyen terakhir mengulang kaji Minggu 1–7: Test diadakan minggu ini. "
               "Selepas cuti pertengahan semester, Minggu 9 memulakan heat transfer dua dimensi."),
    "inclass_n": ("3 h · 5 activities", "3 jam · 5 aktiviti"),
    "inclass": [("A1 resonance: why ω matters · A2 the equation of motion from a slice", "A1 resonance: mengapa ω penting · A2 equation of motion daripada hirisan"),
                ("A3 m<sub>24</sub> by integration · A4 a two-element bar by hand (2 × 2)", "A3 m<sub>24</sub> melalui integration · A4 bar dua element secara tangan (2 × 2)"),
                ("A5 Weeks 1–7 on one page (exit ticket before the Test)", "A5 Minggu 1–7 dalam satu halaman (exit ticket sebelum Test)")],
    "recall_title": ("Recall from Weeks 4–6", "Ingat semula Minggu 4–6"),
}

OUTCOMES = [
    ("Explain free vibration as an eigenproblem, write ([K] − ω²[M]){D} = 0 from harmonic motion, and convert eigenvalues into natural frequencies in rad/s and Hz.",
     "Menerangkan free vibration sebagai eigenproblem, menulis ([K] − ω²[M]){D} = 0 daripada gerakan harmonik, dan menukar eigenvalue kepada natural frequency dalam rad/s dan Hz."),
    ("Derive the equations of motion of the bar and the beam from a slice with d’Alembert’s inertia force, and solve the bar’s exactly for its natural frequencies.",
     "Menerbitkan equation of motion bagi bar dan beam daripada hirisan dengan inertia force d’Alembert, dan menyelesaikan persamaan bar secara tepat untuk natural frequency-nya."),
    ("Derive the consistent mass matrices of the bar and the beam by Galerkin, evaluate their entries by integration, and check them (symmetry, total mass).",
     "Menerbitkan consistent mass matrix bagi bar dan beam melalui Galerkin, menilai entrinya melalui integration, dan menyemaknya (simetri, jumlah jisim)."),
    ("Assemble [K] and [M] of beams and plane frames, impose the supports, find the natural frequencies and mode shapes, and judge them against exact values and convergence.",
     "Meng-assemble [K] dan [M] bagi beam dan plane frame, mengenakan support, mencari natural frequency dan mode shape, dan menilainya berbanding nilai tepat dan convergence."),
]

CANDO = [
    ("Turn λ = ω² into ω (rad/s), f (Hz) and the period T, and say why a mode has a shape but no fixed amplitude.", "Menukar λ = ω² kepada ω (rad/s), f (Hz) dan tempoh T, dan menyatakan mengapa mode mempunyai bentuk tetapi tiada amplitud tetap."),
    ("Derive (5.10) and (5.36) from a slice with the inertia force, and ω<sub>n</sub> = (2n − 1)πc/2L for a fixed–free bar.", "Menerbitkan (5.10) dan (5.36) daripada hirisan dengan inertia force, dan ω<sub>n</sub> = (2n − 1)πc/2L bagi bar fixed–free."),
    ("Evaluate m<sub>12</sub> of the bar and m<sub>13</sub>, m<sub>24</sub> of the beam by integration, and spot the misprint in (5.49).", "Menilai m<sub>12</sub> bagi bar serta m<sub>13</sub>, m<sub>24</sub> bagi beam melalui integration, dan mengenal pasti salah cetak dalam (5.49)."),
    ("Solve a 2 × 2 vibration eigenproblem by hand, and interpret computer output for a beam or a frame (modes, exact values, mesh).", "Menyelesaikan eigenproblem vibration 2 × 2 secara tangan, dan mentafsir output komputer bagi beam atau frame (mode, nilai tepat, mesh)."),
]


def notes(A):
    """A = Assets for eqs_vib / figs_vib. Returns [(id, title_en, title_ms, html)]."""
    S = []

    # ---- n1 --------------------------------------------------------------
    body = (
        P("Pull a cantilever aside and let it go: it swings back and forth at a rate of its own, whatever the size of the pull. A guitar string, a footbridge under walkers, a floor carrying a pump all do the same. "
          "No load governs this motion; only the stiffness and the mass of the structure do. That makes free vibration the second eigenproblem of the course, beside the buckling of Week 6.",
          "Tarik sebatang cantilever ke tepi dan lepaskannya: ia berayun ke depan dan ke belakang pada kadarnya sendiri, tanpa mengira saiz tarikan itu. Tali gitar, jejantas yang dilalui pejalan kaki, dan lantai yang membawa pam semuanya berkelakuan sama. "
          "Tiada load yang menentukan gerakan ini; hanya stiffness dan jisim struktur yang menentukannya. Inilah yang menjadikan free vibration eigenproblem kedua dalam kursus ini, di samping buckling dalam Minggu 6.")
        + A.fig("fig_harmonic", "Free vibration in one mode: (a) the cantilever of Worked Example 5.1 keeps one shape, only its size changes; (b) the tip moves as a sine wave of period T = 2π/ω.", "Free vibration dalam satu mode: (a) cantilever dalam Worked Example 5.1 mengekalkan satu bentuk, hanya saiznya berubah; (b) hujung bergerak sebagai gelombang sine dengan tempoh T = 2π/ω.", 640)
        + DEF("Natural frequency and mode shape", "Natural frequency dan mode shape",
              "A structure left to move freely, with no load and no damping, vibrates in a combination of special patterns. In each pattern, a <b>mode shape</b>, every point moves in step, as d̂ sin ωt, at one <b>natural frequency</b> ω. "
              "A structure with n dofs has n of them. They matter because of <b>resonance</b>: a load that varies near a natural frequency, even a small one, drives large deformation.",
              "Struktur yang dibiarkan bergerak bebas, tanpa load dan tanpa damping, bergetar dalam gabungan beberapa corak khas. Dalam setiap corak, iaitu <b>mode shape</b>, setiap titik bergerak serentak, sebagai d̂ sin ωt, pada satu <b>natural frequency</b> ω. "
              "Struktur dengan n dof mempunyai n daripadanya. Ia penting kerana <b>resonance</b>: load yang berubah pada kadar hampir dengan natural frequency, walaupun kecil, menghasilkan deformation yang besar.")
        + H3("One spring and one mass", "Satu spring dan satu jisim")
        + SB(P("The whole idea fits a single dof: a mass m on a spring k. With no load, Newton’s law (or d’Alembert’s inertia force −m ü in the equilibrium) gives m ü + k u = 0. Try a harmonic motion:",
               "Keseluruhan idea ini muat dalam satu dof: jisim m pada spring k. Tanpa load, hukum Newton (atau inertia force −m ü d’Alembert dalam equilibrium) memberi m ü + k u = 0. Cuba gerakan harmonik:"))
        + A.eq("v_sdof")
        + SB(P("The amplitude û cancels: any size of swing is allowed, but only at ω = √(k/m). A stiffer spring vibrates faster, a heavier mass slower. With many dofs, k becomes [K], m becomes the mass matrix [M], and the static equation of Weeks 1–5 gains an inertia term and loses its load:",
               "Amplitud û terbatal: sebarang saiz ayunan dibenarkan, tetapi hanya pada ω = √(k/m). Spring yang lebih kaku bergetar lebih cepat, jisim yang lebih berat lebih perlahan. Dengan banyak dof, k menjadi [K], m menjadi mass matrix [M], dan persamaan statik Minggu 1–5 mendapat term inertia dan kehilangan load-nya:"))
        + A.eq("v_static")
        + H3("The eigenproblem, as in Table 5.1", "Eigenproblem, seperti dalam Jadual 5.1")
        + SB(P("The text groups the two eigenproblems in Table 5.1. For vibration, the eigenvalue is the square of a natural frequency and the eigenvector is the vector of mode-shape amplitudes {d̂}:",
               "Teks mengumpulkan dua eigenproblem itu dalam Jadual 5.1. Bagi vibration, eigenvalue ialah kuasa dua natural frequency dan eigenvector ialah vector amplitud mode shape {d̂}:"))
        + A.eq("v_table", "Table 5.1, adapted")
        + NOTE("Signs in Table 5.1", "Tanda dalam Jadual 5.1",
               "The text’s Table 5.1 lists [B] = [M] and [B] = [K<sub>G</sub>] under the general statement (5.1), ([A] + λ[B]){d} = 0, yet prints the vibration statement as ([K] − λ[M]){d} = 0 and the buckling one as ([K] + P[K<sub>G</sub>]){d} = 0. The table above is adapted: both columns are in the minus form, so [B] is −[M] and −[K<sub>G</sub>], and the eigenvalue of vibration is written ω². "
               "With λ = ω² positive, the minus form is the one that the derivation in §4 gives and the one that MATLAB’s eig([K],[M]) solves. Week 6 showed that the text’s + P in the buckling column is a misprint for the same reason.",
               "Jadual 5.1 dalam teks menyenaraikan [B] = [M] dan [B] = [K<sub>G</sub>] di bawah pernyataan umum (5.1), ([A] + λ[B]){d} = 0, tetapi mencetak pernyataan vibration sebagai ([K] − λ[M]){d} = 0 dan pernyataan buckling sebagai ([K] + P[K<sub>G</sub>]){d} = 0. Jadual di atas telah diadaptasi: kedua-dua lajur dalam bentuk negatif, jadi [B] ialah −[M] dan −[K<sub>G</sub>], dan eigenvalue bagi vibration ditulis ω². "
               "Dengan λ = ω² positif, bentuk negatif itulah yang diberi oleh penerbitan dalam §4 dan yang diselesaikan oleh eig([K],[M]) dalam MATLAB. Minggu 6 telah menunjukkan bahawa + P dalam lajur buckling teks ialah salah cetak atas sebab yang sama.")
        + SB(P("Three ways to quote the same frequency, and the units that make λ come out in s<sup>−2</sup>:", "Tiga cara untuk menyatakan frequency yang sama, dan unit yang menjadikan λ keluar dalam s<sup>−2</sup>:"))
        + A.eq("v_units") + A.eq("v_kmunits")
        + MINI("vb-sdof")
        + KP([("Free vibration: no load, but inertia; [K]{D} + [M]{D̈} = {0}, governed by stiffness and mass only.", "Free vibration: tiada load, tetapi ada inertia; [K]{D} + [M]{D̈} = {0}, ditentukan oleh stiffness dan jisim sahaja."),
              ("Eigenproblem ([K] − λ[M]){d̂} = 0 with λ = ω²; eigenvector = mode shape (Table 5.1).", "Eigenproblem ([K] − λ[M]){d̂} = 0 dengan λ = ω²; eigenvector = mode shape (Jadual 5.1)."),
              ("ω = √λ in rad/s, f = ω/2π in Hz, T = 1/f in s; resonance when a load varies near a natural frequency.", "ω = √λ dalam rad/s, f = ω/2π dalam Hz, T = 1/f dalam s; resonance apabila load berubah pada kadar hampir dengan natural frequency.")])
        + QC("q1", "A computer gives λ<sub>1</sub> = 400 s<sup>−2</sup> for a structure. Its fundamental natural frequency is", "Komputer memberi λ<sub>1</sub> = 400 s<sup>−2</sup> bagi sebuah struktur. Natural frequency asasnya ialah",
             [("a", "ω = 400 rad/s, f = 63.7 Hz", "ω = 400 rad/s, f = 63.7 Hz"), ("b", "ω = 20 rad/s, f = 3.18 Hz", "ω = 20 rad/s, f = 3.18 Hz"), ("c", "f = 400/2π = 63.7 Hz", "f = 400/2π = 63.7 Hz")],
             "b", "λ = ω², so ω = √400 = 20 rad/s and f = 20/2π = 3.18 Hz; the period is 0.314 s. Reading λ as ω is the commonest slip, and the units show it: λ is in s<sup>−2</sup>.",
             "λ = ω², jadi ω = √400 = 20 rad/s dan f = 20/2π = 3.18 Hz; tempohnya 0.314 s. Membaca λ sebagai ω ialah kesilapan paling biasa, dan unit menunjukkannya: λ dalam s<sup>−2</sup>.")
        + QC("q1b", "The mass on a spring is made four times as large; the spring is not changed. The natural frequency", "Jisim pada satu spring dijadikan empat kali lebih besar; spring tidak diubah. Natural frequency-nya",
             [("a", "is halved", "menjadi separuh"), ("b", "falls to a quarter", "turun kepada satu perempat"), ("c", "is doubled", "menjadi dua kali ganda")],
             "a", "ω = √(k/m), so four times the mass divides ω by √4 = 2. A quarter would be right for ω², the eigenvalue λ, not for ω. More mass always means a slower vibration.",
             "ω = √(k/m), jadi empat kali jisim membahagi ω dengan √4 = 2. Satu perempat betul bagi ω², iaitu eigenvalue λ, bukan bagi ω. Lebih banyak jisim sentiasa bermaksud getaran yang lebih perlahan.")
    )
    S.append(("n1", "Free vibration: the second eigenproblem", "Free vibration: eigenproblem kedua", body))

    # ---- n2 --------------------------------------------------------------
    body = (
        P("The equations of motion come from the slices of Weeks 1 and 3 with one change, stated in the text: the load now varies with time and sets the member moving, and by <b>d’Alembert’s principle</b> the motion is resisted by an inertia force, "
          "ρA times the acceleration per unit length, acting against the positive direction of the acceleration. ρA is the mass per unit length. Treat the inertia force as one more load on the slice, and equilibrium does the rest.",
          "Equation of motion diperoleh daripada hirisan dalam Minggu 1 dan 3 dengan satu perubahan, seperti yang dinyatakan dalam teks: load kini berubah dengan masa dan menggerakkan member, dan mengikut <b>prinsip d’Alembert</b> gerakan itu ditentang oleh inertia force, "
          "iaitu ρA didarab pecutan per unit panjang, yang bertindak bertentangan dengan arah positif pecutan. ρA ialah jisim per unit panjang. Anggap inertia force sebagai satu lagi load pada hirisan, dan equilibrium melakukan selebihnya.")
        + A.fig("fig_slices", "The slices with the inertia force: (a) the bar (text Fig. 5.1c); (b) the beam (text Fig. 5.2b), in the signs of Week 3.", "Hirisan dengan inertia force: (a) bar (teks Rajah 5.1c); (b) beam (teks Rajah 5.2b), dalam tanda Minggu 3.", 660)
        + H3("The bar", "Bar")
        + SB(P("Axial equilibrium of the slice, with F = EA ∂u/∂x as in Week 1:", "Equilibrium axial bagi hirisan, dengan F = EA ∂u/∂x seperti Minggu 1:"))
        + A.eq("v_bar_eq", "(5.5)–(5.7)") + A.eq("v_bar_pde", "(5.10)")
        + SB(P("This is a partial differential equation in x and t. Free vibration solves only its homogeneous part, q = 0; as for buckling, no force (natural) condition is needed, only the essential conditions of the supports:", "Ini ialah partial differential equation dalam x dan t. Free vibration hanya menyelesaikan bahagian homogennya, q = 0; seperti buckling, tiada force (natural) condition diperlukan, hanya essential condition daripada support:"))
        + A.eq("v_bar_free", "(5.11)–(5.12)")
        + H3("The beam", "Beam")
        + SB(P("The vertical forces gain the inertia ρA ẅ dx; the moments about the right face are those of Week 3, since the extra terms are of order dx²:", "Force menegak mendapat inertia ρA ẅ dx; moment terhadap muka kanan sama seperti Minggu 3, kerana term tambahan berperingkat dx²:"))
        + A.eq("v_beam_v", "(5.30), (5.32)") + A.eq("v_beam_m", "(5.31), (5.33)") + A.eq("v_beam_pde", "(5.35)–(5.36)")
        + A.eq("v_beam_free", "(5.37)–(5.38)")
        + NOTE("Two slips and a sign convention in the text’s derivation", "Dua kesilapan dan satu konvensyen tanda dalam penerbitan teks",
               "The text draws w and q downward (EI ∂²w/∂x² = −M), so its (5.30)–(5.35) differ in sign from the ones above; that is a convention, not a slip: the signs cancel and (5.36) is the same. But (5.31) lacks the moment −V dx of the shear force: as printed it gives ∂M/∂x = 0, not (5.33). "
               "And (5.6) writes the inertia force without its dx; divide by dx only after putting it back. Neither slip changes a number.",
               "Teks melukis w dan q ke bawah (EI ∂²w/∂x² = −M), jadi (5.30)–(5.35) dalam teks berbeza tanda daripada persamaan di atas; itu konvensyen, bukan kesilapan: tanda-tanda itu saling membatalkan dan (5.36) adalah sama. Tetapi (5.31) kehilangan moment −V dx daripada shear force: seperti yang dicetak ia memberi ∂M/∂x = 0, bukan (5.33). "
               "Dan (5.6) menulis inertia force tanpa dx; bahagikan dengan dx hanya selepas memasukkannya semula. Kedua-dua kesilapan itu tidak mengubah sebarang nombor.")
        + A.eq("v_text_signs")
        + H3("The yardsticks: exact frequencies", "Kayu ukur: frequency tepat")
        + SB(P("Before discretising, solve the bar exactly, fixed at x = 0 and free at x = L. Separate the variables, u = U(x) sin ωt:", "Sebelum discretisation, selesaikan bar secara tepat, fixed pada x = 0 dan bebas pada x = L. Pisahkan pemboleh ubah, u = U(x) sin ωt:"))
        + A.eq("v_bar_sep")
        + SB(P("The fixed end gives U(0) = 0; at the free end no force acts, EA dU/dx|<sub>x=L</sub> = 0. The second condition can be met with a ≠ 0 only at special values of ω, the eigenproblem in miniature again:", "Hujung fixed memberi U(0) = 0; pada hujung bebas tiada force bertindak, EA dU/dx|<sub>x=L</sub> = 0. Condition kedua boleh dipenuhi dengan a ≠ 0 hanya pada nilai ω yang khusus, sekali lagi eigenproblem dalam bentuk kecil:"))
        + A.eq("v_bar_exact")
        + SB(P("c is the speed of an axial wave along the bar. With the material of Worked Example 5.1 and L = 4 m:", "c ialah kelajuan gelombang axial di sepanjang bar. Dengan bahan dalam Worked Example 5.1 dan L = 4 m:"))
        + A.eq("v_bar_exact_n")
        + SB(P("The beam has a fourth-order equation and a transcendental characteristic equation for each pair of supports; its roots β<sub>n</sub>L give the classical frequencies used in §5 to check the finite element results:", "Beam mempunyai persamaan peringkat keempat dan characteristic equation transcendental bagi setiap pasangan support; punca β<sub>n</sub>L memberi frequency klasik yang digunakan dalam §5 untuk menyemak keputusan finite element:"))
        + A.eq("v_beam_exact")
        + MINI("vb-bar")
        + MORE("vib-sdof")
        + KP([("D’Alembert: the inertia force ρA ü (or ρA ẅ) per length acts against the acceleration; add it to the slice as a load.", "D’Alembert: inertia force ρA ü (atau ρA ẅ) per panjang bertindak bertentangan dengan pecutan; tambahkannya pada hirisan sebagai load."),
              ("Bar: EA ∂²u/∂x² − ρA ∂²u/∂t² = −q (5.10); beam: EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q (5.36); free vibration takes q = 0 and the essential conditions only.", "Bar: EA ∂²u/∂x² − ρA ∂²u/∂t² = −q (5.10); beam: EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q (5.36); free vibration mengambil q = 0 dan essential condition sahaja."),
              ("Exact: fixed–free bar ω<sub>n</sub> = (2n − 1)πc/2L, c = √(E/ρ); beam ω<sub>n</sub> = (β<sub>n</sub>L)²√(EI/ρAL⁴).", "Tepat: bar fixed–free ω<sub>n</sub> = (2n − 1)πc/2L, c = √(E/ρ); beam ω<sub>n</sub> = (β<sub>n</sub>L)²√(EI/ρAL⁴).")])
        + QC("q2", "In the slice of the vibrating bar, which way does the inertia force ρA ü dx act?", "Dalam hirisan bar yang bergetar, ke arah manakah inertia force ρA ü dx bertindak?",
             [("a", "Along the acceleration, like the load q", "Searah dengan pecutan, seperti load q"), ("b", "It does not act on a slice, only at the nodes", "Ia tidak bertindak pada hirisan, hanya pada node"), ("c", "Against the positive direction of the acceleration ü", "Bertentangan dengan arah positif pecutan ü")],
             "c", "D’Alembert’s principle writes Newton’s law as equilibrium: q dx + dF − ρA ü dx = 0. The term −ρA ü dx is a force opposing the acceleration, which is why it carries the opposite sign to q in (5.10).",
             "Prinsip d’Alembert menulis hukum Newton sebagai equilibrium: q dx + dF − ρA ü dx = 0. Term −ρA ü dx ialah force yang menentang pecutan, sebab itulah ia membawa tanda yang bertentangan dengan q dalam (5.10).")
        + QC("q2b", "The fixed–free bar of the notes has ω<sub>1</sub> = 637.04 rad s<sup>−1</sup>. What is ω<sub>2</sub>?", "Bar fixed–free dalam nota mempunyai ω<sub>1</sub> = 637.04 rad s<sup>−1</sup>. Berapakah ω<sub>2</sub>?",
             [("a", "1274.08 rad s<sup>−1</sup>", "1274.08 rad s<sup>−1</sup>"), ("b", "1911.13 rad s<sup>−1</sup>", "1911.13 rad s<sup>−1</sup>"), ("c", "2548.16 rad s<sup>−1</sup>", "2548.16 rad s<sup>−1</sup>")],
             "b", "ω<sub>n</sub> = (2n − 1)πc/2L, so ω<sub>2</sub> = 3ω<sub>1</sub> = 1911.13 rad s<sup>−1</sup>: three quarter waves fit in the bar. Twice and four times ω<sub>1</sub> belong to other end conditions and to the buckling loads.",
             "ω<sub>n</sub> = (2n − 1)πc/2L, jadi ω<sub>2</sub> = 3ω<sub>1</sub> = 1911.13 rad s<sup>−1</sup>: tiga suku gelombang muat dalam bar. Dua kali dan empat kali ω<sub>1</sub> ialah bagi keadaan hujung lain dan bagi buckling load.")
    )
    S.append(("n2", "The equations of motion of the bar and the beam", "Equation of motion bagi bar dan beam", body))

    # ---- n3 --------------------------------------------------------------
    body = (
        P("Galerkin follows Weeks 2 and 3 step by step. The only new feature is the time derivative, and the text’s argument for it is short: the shape functions depend on x only, so whatever varies in time must be carried by the nodal dofs.",
          "Galerkin mengikut Minggu 2 dan 3 langkah demi langkah. Satu-satunya ciri baharu ialah derivative masa, dan hujah teks untuknya ringkas: shape function bergantung pada x sahaja, jadi apa sahaja yang berubah dengan masa mesti dibawa oleh nodal dof.")
        + STEP("1 · Guess and weight (bar)", "1 · Guess dan weight (bar)", A.eq("v_bar_interp", "(5.13)") + A.eq("v_bar_weight", "(5.14)–(5.15)"))
        + STEP("2 · Integrate by parts, and take N<sub>j</sub> out of the time derivative", "2 · Integration by parts, dan keluarkan N<sub>j</sub> daripada derivative masa",
               P("The space derivative is integrated by parts once, as in Week 2; the time derivative is not, because it is not an x derivative:", "Derivative ruang di-integrate by parts sekali, seperti Minggu 2; derivative masa tidak, kerana ia bukan derivative x:")
               + A.eq("v_bar_ibp")
               + P("The boundary term holds the end forces. In free vibration no force is applied: at a free end it vanishes, and at a support it is a reaction on a held dof, struck out later. As the text says, the integration by parts here only relaxes the continuity needed of N<sub>j</sub>.",
                   "Boundary term mengandungi force hujung. Dalam free vibration tiada force dikenakan: pada hujung bebas ia hilang, dan pada support ia ialah reaction pada dof yang ditahan, yang dibuang kemudian. Seperti kata teks, integration by parts di sini hanya melonggarkan continuity yang diperlukan oleh N<sub>j</sub>."))
        + STEP("3 · Two matrices", "3 · Dua matrix", P("Changing the sign of the whole equation:", "Menukar tanda seluruh persamaan:") + A.eq("v_bar_kmu", "(5.16)–(5.19)"))
        + SB(P("The first matrix is the bar stiffness of Week 2. The second is the <b>consistent mass matrix</b>; the text calls it “equivalent”, because it comes from the shape functions in the same way as the equivalent nodal loads of Week 2. The text works out m<sub>12</sub>:",
               "Matrix pertama ialah stiffness bar dalam Minggu 2. Yang kedua ialah <b>consistent mass matrix</b>; teks memanggilnya “equivalent”, kerana ia diperoleh daripada shape function dengan cara yang sama seperti equivalent nodal load dalam Minggu 2. Teks mengira m<sub>12</sub>:"))
        + A.eq("v_m12", "(5.20)–(5.22)") + A.eq("v_mbar", "(5.18), (5.23)")
        + H3("The beam", "Beam")
        + SB(P("With the Hermite functions of Week 3, w = N<sub>j</sub>d<sub>j</sub> (5.39), the fourth derivative is integrated by parts twice and the time derivative not at all:", "Dengan fungsi Hermite dalam Minggu 3, w = N<sub>j</sub>d<sub>j</sub> (5.39), derivative keempat di-integrate by parts dua kali dan derivative masa tidak langsung:"))
        + A.eq("v_beam_gal", "(5.42)–(5.45)")
        + SB(P("The text shows m<sub>13</sub>; with ξ = x/L every entry is a polynomial integral over 0 to 1:", "Teks menunjukkan m<sub>13</sub>; dengan ξ = x/L setiap entri ialah integral polynomial dari 0 hingga 1:"))
        + A.eq("v_m13", "(5.46)–(5.48)")
        + A.fig("fig_m24", "Two entries as areas: N<sub>1</sub>N<sub>3</sub> is positive, so m<sub>13</sub> > 0; N<sub>2</sub>N<sub>4</sub> is negative along the whole element, so m<sub>24</sub> < 0.", "Dua entri sebagai luas: N<sub>1</sub>N<sub>3</sub> positif, jadi m<sub>13</sub> > 0; N<sub>2</sub>N<sub>4</sub> negatif di sepanjang element, jadi m<sub>24</sub> < 0.", 640)
        + SB(P("Entry m<sub>24</sub> deserves its own line, because the text prints it wrongly. N<sub>2</sub> and N<sub>4</sub> factor neatly:", "Entri m<sub>24</sub> perlu diberi baris tersendiri, kerana teks mencetaknya dengan salah. N<sub>2</sub> dan N<sub>4</sub> boleh difaktorkan dengan kemas:"))
        + A.eq("v_m24")
        + A.eq("v_mbeam", "(5.49)")
        + NOTE("A misprint in the text: m<sub>24</sub> of (5.49)", "Salah cetak dalam teks: m<sub>24</sub> dalam (5.49)",
               "(5.49) prints −13L² in row 2, column 4, and −3L² in row 4, column 2. A mass matrix must be symmetric, since m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx = m<sub>ji</sub>, and the integral above gives −3L². The frame matrix (5.90), both MATLAB listings and every number of Worked Example 5.1 use −3L²; so do these notes.",
               "(5.49) mencetak −13L² pada baris 2, lajur 4, dan −3L² pada baris 4, lajur 2. Mass matrix mesti simetri, kerana m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx = m<sub>ji</sub>, dan integral di atas memberi −3L². Matrix frame (5.90), kedua-dua senarai MATLAB dan setiap nombor dalam Worked Example 5.1 menggunakan −3L²; begitu juga nota ini.")
        + OK("Checks you can make on any [m]", "Semakan yang boleh dibuat pada sebarang [m]",
             "It is symmetric, and its diagonal is positive. And it carries the right mass: move the element rigidly by one unit, and the kinetic-energy product {d}<sup>T</sup>[m]{d} must equal the element’s mass ρAL. For the beam, the w rows and columns add up to 420/420:",
             "Ia simetri, dan pepenjurunya positif. Dan ia membawa jisim yang betul: gerakkan element secara rigid sebanyak satu unit, dan hasil darab tenaga kinetik {d}<sup>T</sup>[m]{d} mesti sama dengan jisim element ρAL. Bagi beam, baris dan lajur w dijumlahkan menjadi 420/420:")
        + A.eq("v_msum")
        + SB(P("The text mentions, and sets aside, the simpler <b>lumped mass matrix</b>, which puts half the mass at each node. The course code computes it only for comparison (§5):", "Teks menyebut, lalu mengetepikan, <b>lumped mass matrix</b> yang lebih mudah, yang meletakkan separuh jisim pada setiap node. Kod kursus mengiranya hanya untuk perbandingan (§5):"))
        + A.eq("v_lumped")
        + SB(P("For the 2 m elements of Worked Example 5.1 the beam [m] is, with three decimals as the text prints it:", "Bagi element 2 m dalam Worked Example 5.1, [m] beam ialah, dengan tiga tempat perpuluhan seperti dicetak dalam teks:"))
        + A.eq("v_we_mm", "(5.56)")
        + MINI("vb-mass")
        + TRY("m24")
        + MORE("vib-mass")
        + KP([("[k]{d} + [m]{d̈} = {0}; m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx with the same N<sub>i</sub> as [k] (consistent, the text’s “equivalent”).", "[k]{d} + [m]{d̈} = {0}; m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx dengan N<sub>i</sub> yang sama seperti [k] (consistent, “equivalent” dalam teks)."),
              ("Bar: (ρAL/6)[2 1; 1 2] (5.23). Beam: (ρAL/420)[156 22L 54 −13L; …] (5.49), with m<sub>24</sub> = −3L²ρAL/420, not −13L².", "Bar: (ρAL/6)[2 1; 1 2] (5.23). Beam: (ρAL/420)[156 22L 54 −13L; …] (5.49), dengan m<sub>24</sub> = −3L²ρAL/420, bukan −13L²."),
              ("Checks: symmetric; a rigid translation gives {d}<sup>T</sup>[m]{d} = ρAL.", "Semakan: simetri; translation rigid memberi {d}<sup>T</sup>[m]{d} = ρAL.")])
        + QC("q3", "A bar element has a total mass ρAL = 6 t. What are m<sub>11</sub> and m<sub>12</sub> of its consistent mass matrix?", "Sebuah bar element mempunyai jumlah jisim ρAL = 6 t. Berapakah m<sub>11</sub> dan m<sub>12</sub> bagi consistent mass matrix-nya?",
             [("a", "2 t and 1 t", "2 t dan 1 t"), ("b", "3 t and 0", "3 t dan 0"), ("c", "6 t and 6 t", "6 t dan 6 t")],
             "a", "(ρAL/6)[2 1; 1 2] = [2 1; 1 2] t, and the four entries add up to 6 t, the mass of the element. 3 t and 0 is the lumped mass matrix, which the text does not use.",
             "(ρAL/6)[2 1; 1 2] = [2 1; 1 2] t, dan empat entri itu dijumlahkan menjadi 6 t, iaitu jisim element. 3 t dan 0 ialah lumped mass matrix, yang tidak digunakan dalam teks.")
        + QC("q3b", "The four entries of the consistent mass matrix of a bar element add up to", "Empat entri consistent mass matrix bagi bar element berjumlah",
             [("a", "zero", "sifar"), ("b", "ρAL/2", "ρAL/2"), ("c", "ρAL", "ρAL")],
             "c", "(ρAL/6)(2 + 1 + 1 + 2) = ρAL: a rigid movement of the element carries its whole mass. It is the rows of [k] that add to zero, because a rigid movement needs no force.",
             "(ρAL/6)(2 + 1 + 1 + 2) = ρAL: pergerakan rigid bagi element membawa keseluruhan jisimnya. Baris [k] pula yang berjumlah sifar, kerana pergerakan rigid tidak memerlukan force.")
    )
    S.append(("n3", "Galerkin: the consistent mass matrices", "Galerkin: consistent mass matrix", body))

    # ---- n4 --------------------------------------------------------------
    body = (
        P("[k]{d} + [m]{d̈} = {0} still has time in it. The text removes it by separation of variables: in free vibration every dof moves harmonically, with an amplitude d̂<sub>j</sub> and one frequency ω common to all:",
          "[k]{d} + [m]{d̈} = {0} masih mengandungi masa. Teks menghapuskannya melalui pemisahan pemboleh ubah: dalam free vibration setiap dof bergerak secara harmonik, dengan amplitud d̂<sub>j</sub> dan satu frequency ω yang sama bagi semua:")
        + A.eq("v_harm", "(5.24), (5.50)")
        + SB(P("Substituting and dividing by sin ωt, which is not zero at most instants, gives the element eigenproblem:", "Menggantikan dan membahagi dengan sin ωt, yang bukan sifar pada kebanyakan ketika, memberi eigenproblem element:"))
        + A.eq("v_eig", "(5.25)–(5.26), (5.51)–(5.52)")
        + SB(P("Assembled and with the held dofs struck out, as in Weeks 2–5, a non-trivial {D} needs a zero determinant. Its expansion is the characteristic polynomial of Week 6, now in λ = ω²:", "Selepas di-assemble dan dof yang ditahan dibuang, seperti Minggu 2–5, {D} non-trivial memerlukan determinant sifar. Pengembangannya ialah characteristic polynomial dalam Minggu 6, kini dalam λ = ω²:"))
        + A.eq("v_det", "(5.27)–(5.28), (5.53)–(5.54)")
        + SB(P("Each λ<sub>i</sub> gives ω<sub>i</sub> = √λ<sub>i</sub>, the i-th natural frequency; the lowest, ω<sub>1</sub>, is the <b>fundamental frequency</b>. Each λ<sub>i</sub> put back into the equations gives its mode shape {D}<sub>i</sub>, with one equation missing, as in Week 6, so its size is ours to choose:",
               "Setiap λ<sub>i</sub> memberi ω<sub>i</sub> = √λ<sub>i</sub>, iaitu natural frequency ke-i; yang terendah, ω<sub>1</sub>, ialah <b>fundamental frequency</b>. Setiap λ<sub>i</sub> yang dimasukkan semula ke dalam persamaan memberi mode shape {D}<sub>i</sub>, dengan satu persamaan kurang, seperti Minggu 6, jadi saiznya terpulang kepada kita:"))
        + A.eq("v_norm")
        + OK("Two scalings, one shape", "Dua penskalaan, satu bentuk",
             "MATLAB’s eig([K],[M]), and the course code, return mass-normalised modes; the text’s option (ii) sets one dof to 1. They differ only by a factor. The modes are also orthogonal through [M] and [K]; dynamic analysis under time-varying loads, the subject of the text’s next chapter, builds on this.",
             "eig([K],[M]) dalam MATLAB, dan kod kursus, memulangkan mode yang mass-normalised; pilihan (ii) dalam teks menetapkan satu dof kepada 1. Kedua-duanya berbeza hanya dengan satu faktor. Mode juga orthogonal melalui [M] dan [K]; analisis dinamik di bawah load yang berubah dengan masa, iaitu topik bab seterusnya dalam teks, dibina atas sifat ini.")
        + H3("One bar element by hand", "Satu bar element secara tangan")
        + SB(P("The fixed–free bar of §2 as a single element: u<sub>1</sub> is held, so row and column 1 go, and a 1 × 1 eigenproblem is left:", "Bar fixed–free dalam §2 sebagai satu element: u<sub>1</sub> ditahan, jadi baris dan lajur 1 dibuang, dan eigenproblem 1 × 1 yang tinggal:"))
        + A.eq("v_bar1")
        + H3("Two bar elements by hand", "Dua bar element secara tangan")
        + SB(P("Two elements of L<sub>e</sub> = L/2: node 2 collects from both, node 3 from one. A dimensionless μ keeps the arithmetic clean:", "Dua element dengan L<sub>e</sub> = L/2: node 2 mengumpul daripada kedua-duanya, node 3 daripada satu. μ tanpa dimensi memastikan aritmetik kemas:"))
        + A.eq("v_bar2") + A.eq("v_bar2_om") + A.eq("v_bar2_modes")
        + A.fig("fig_bar_modes", "The fixed–free bar by 1, 2 and 8 linear elements against the exact quarter and three-quarter sine waves (ω in rad/s).", "Bar fixed–free dengan 1, 2 dan 8 linear element berbanding gelombang sine suku dan tiga suku yang tepat (ω dalam rad/s).", 640)
        + SB(P("Every frequency is above the exact one, and the higher mode is worse: 2.59% and 19.5% with two elements. An assumed displacement shape is stiffer than the real one; with the consistent mass this places the finite element frequencies above the exact ones, as the buckling loads of Week 6 were. "
               "A single beam element shows the same, with a far better first mode, since a cubic follows a cantilever’s bending well:",
               "Setiap frequency berada di atas nilai tepat, dan mode yang lebih tinggi lebih teruk: 2.59% dan 19.5% dengan dua element. Bentuk displacement andaian lebih kaku daripada bentuk sebenar; dengan consistent mass, hal ini meletakkan frequency finite element di atas nilai tepat, seperti buckling load dalam Minggu 6. "
               "Satu beam element menunjukkan perkara yang sama, dengan mode pertama yang jauh lebih baik, kerana cubic mengikut lenturan cantilever dengan baik:"))
        + A.eq("v_beam1")
        + MINI("vb-barfe")
        + KP([("{d} = {d̂} sin ωt turns [k]{d} + [m]{d̈} = 0 into ([k] − λ[m]){d̂} = 0, λ = ω² (5.26), (5.52).", "{d} = {d̂} sin ωt menukar [k]{d} + [m]{d̈} = 0 kepada ([k] − λ[m]){d̂} = 0, λ = ω² (5.26), (5.52)."),
              ("|[K] − λ[M]| = 0 after striking held dofs; modes mass-normalised (eig) or with one dof = 1.", "|[K] − λ[M]| = 0 selepas membuang dof yang ditahan; mode mass-normalised (eig) atau dengan satu dof = 1."),
              ("Fixed–free bar: 1 element √3 c/L (+10.3%); 2 elements 7μ² − 10μ + 1 = 0 (+2.59%, +19.5%): from above.", "Bar fixed–free: 1 element √3 c/L (+10.3%); 2 element 7μ² − 10μ + 1 = 0 (+2.59%, +19.5%): dari atas.")])
        + QC("q4", "eig([K],[M]) returns mode 1 of a cantilever as {0.1949, 0.1669, 0.5741, 0.1976}; a classmate writes {0.3395, 0.2908, 1, 0.3441}. Who is right?", "eig([K],[M]) memulangkan mode 1 bagi cantilever sebagai {0.1949, 0.1669, 0.5741, 0.1976}; rakan sekelas menulis {0.3395, 0.2908, 1, 0.3441}. Siapa yang betul?",
             [("a", "Only eig: its vector is the true amplitude", "Hanya eig: vector-nya ialah amplitud sebenar"), ("b", "Both: the second is the first divided by 0.5741, so the tip is 1", "Kedua-duanya: yang kedua ialah yang pertama dibahagi 0.5741, jadi hujung = 1"), ("c", "Neither: a mode must have unit length", "Kedua-duanya salah: mode mesti mempunyai panjang unit")],
             "b", "A mode has a shape but no fixed size: the equations are homogeneous, one is always missing. eig scales so that {D}<sup>T</sup>[M]{D} = 1; the text’s option (ii) sets one dof, here the tip, to 1. The amplitude of a real vibration depends on how it was started.",
             "Mode mempunyai bentuk tetapi tiada saiz tetap: persamaannya homogen, satu sentiasa kurang. eig menskalakan supaya {D}<sup>T</sup>[M]{D} = 1; pilihan (ii) dalam teks menetapkan satu dof, di sini hujung, kepada 1. Amplitud getaran sebenar bergantung pada cara ia dimulakan.")
        + QC("q4b", "One bar element with consistent mass gives ω = 1.732 c/L for the fixed–free bar; the exact value is 1.571 c/L. The finite element frequency is", "Satu bar element dengan consistent mass memberi ω = 1.732 c/L bagi bar fixed–free; nilai tepat ialah 1.571 c/L. Frequency finite element itu",
             [("a", "10.3% too high", "10.3% terlalu tinggi"), ("b", "10.3% too low", "10.3% terlalu rendah"), ("c", "exact to three figures", "tepat hingga tiga angka")],
             "a", "1.732/1.571 = 1.103: 702.44 against 637.04 rad s<sup>−1</sup>. With consistent mass the element is stiffer than the bar and the frequency comes from above, as the buckling load did.",
             "1.732/1.571 = 1.103: 702.44 berbanding 637.04 rad s<sup>−1</sup>. Dengan consistent mass, element lebih kaku daripada bar sebenar dan frequency datang dari atas, sama seperti buckling load.")
    )
    S.append(("n4", "The eigenproblem: natural frequencies and mode shapes", "Eigenproblem: natural frequency dan mode shape", body))

    # ---- n5 --------------------------------------------------------------
    body = (
        P("Worked Example 5.1 of the text puts the procedure together on the cantilever of Worked Example 3.1: 4 m long, a 0.2 m square steel section, two elements.",
          "Worked Example 5.1 dalam teks menggabungkan keseluruhan prosedur pada cantilever dalam Worked Example 3.1: panjang 4 m, keratan keluli segi empat sama 0.2 m, dua element.")
        + A.fig("fig_we51", "Worked Example 5.1: the cantilever, its two elements and the dofs D<sub>1</sub> … D<sub>6</sub> (text Fig. 5.3).", "Worked Example 5.1: cantilever, dua element-nya dan dof D<sub>1</sub> … D<sub>6</sub> (teks Rajah 5.3).", 520)
        + A.eq("v_we_data")
        + NOTE("Which I, and which unit for ρ?", "I yang mana, dan unit apa bagi ρ?",
               "Fig. 5.3 gives I = 1.33 × 10<sup>−4</sup> and the listing 1.333e-4; the printed FEM columns of Table 5.2 need the exact 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴ (with 1.333e-4 the 2nd mode would read 130.06, 129.12, 128.98). "
               "And ρ = 76 is labelled kg m<sup>−3</sup>, but with E in kN m<sup>−2</sup> a consistent density is in t m<sup>−3</sup>; 76 is roughly the unit weight of steel in kN m<sup>−3</sup>. The text’s numbers use 76, and so do these notes; with steel’s 7.85 t m<sup>−3</sup> every ω would be √(76/7.85) = 3.11 times higher.",
               "Rajah 5.3 memberi I = 1.33 × 10<sup>−4</sup> dan senarai kod 1.333e-4; lajur FEM yang dicetak dalam Jadual 5.2 memerlukan nilai tepat 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴ (dengan 1.333e-4 mode ke-2 akan menjadi 130.06, 129.12, 128.98). "
               "Dan ρ = 76 dilabel kg m<sup>−3</sup>, tetapi dengan E dalam kN m<sup>−2</sup> ketumpatan yang konsisten adalah dalam t m<sup>−3</sup>; 76 lebih kurang unit weight keluli dalam kN m<sup>−3</sup>. Nombor dalam teks menggunakan 76, dan begitu juga nota ini; dengan 7.85 t m<sup>−3</sup> bagi keluli setiap ω akan menjadi √(76/7.85) = 3.11 kali lebih tinggi.")
        + H3("Element and global matrices", "Matrix element dan global")
        + SB(P("Both elements are 2 m long, so they share [k] (5.55), the matrix of Week 3, and [m] (5.56) of §3. Assembly by D<sub>2n−1</sub> = w<sub>n</sub>, D<sub>2n</sub> = θ<sub>n</sub> gives (5.57) and (5.58); the text introduces (5.57) as “the assembled global mass matrix”, but it is [K]:",
               "Kedua-dua element sepanjang 2 m, jadi kedua-duanya berkongsi [k] (5.55), iaitu matrix Minggu 3, dan [m] (5.56) dalam §3. Assembly mengikut D<sub>2n−1</sub> = w<sub>n</sub>, D<sub>2n</sub> = θ<sub>n</sub> memberi (5.57) dan (5.58); teks memperkenalkan (5.57) sebagai “the assembled global mass matrix”, tetapi ia ialah [K]:"))
        + A.eq("v_we_k", "(5.55)") + A.eq("v_we_K", "(5.57)") + A.eq("v_we_M", "(5.58)")
        + SB(P("Node 2 collects from both elements: M<sub>33</sub> = 2.258 + 2.258 = 4.517 and M<sub>44</sub> = 0.232 + 0.232 = 0.463, while M<sub>34</sub> = −0.637 + 0.637 = 0. The w entries of [M] add up to 12.16 t = ρAL, the mass of the cantilever.",
               "Node 2 mengumpul daripada kedua-dua element: M<sub>33</sub> = 2.258 + 2.258 = 4.517 dan M<sub>44</sub> = 0.232 + 0.232 = 0.463, manakala M<sub>34</sub> = −0.637 + 0.637 = 0. Entri w dalam [M] dijumlahkan menjadi 12.16 t = ρAL, iaitu jisim cantilever."))
        + H3("The clamp, the reduced eigenproblem and its roots", "Clamp, reduced eigenproblem dan punca-puncanya")
        + SB(P("The clamp holds D<sub>1</sub> = D<sub>2</sub> = 0; the listing keeps K(3:end,3:end) and M(3:end,3:end), the four dofs of nodes 2 and 3:", "Clamp menahan D<sub>1</sub> = D<sub>2</sub> = 0; senarai kod mengekalkan K(3:end,3:end) dan M(3:end,3:end), iaitu empat dof bagi node 2 dan 3:"))
        + A.eq("v_we_redK", "(5.60)") + A.eq("v_we_redM")
        + SB(P("The determinant is a quartic in λ; eig([K],[M]) returns its roots, (5.61), and their square roots, (5.62):", "Determinant-nya ialah kuartik dalam λ; eig([K],[M]) memulangkan punca-puncanya, (5.61), dan punca kuasa duanya, (5.62):"))
        + A.eq("v_we_poly", "(5.3)") + A.eq("v_we_lam", "(5.61)–(5.62)")
        + SB(P("The modes, with the tip deflection D<sub>5</sub> set to 1, and mode 1 as eig returns it:", "Mode-mode itu, dengan tip deflection D<sub>5</sub> ditetapkan kepada 1, dan mode 1 seperti yang dipulangkan oleh eig:"))
        + A.eq("v_we_modes") + A.eq("v_we_mn")
        + H3("Validation against the exact solution", "Pengesahan dengan penyelesaian tepat")
        + A.eq("v_we_exact") + A.eq("v_we_err")
        + A.fig("fig_modes51", "The four modes of Worked Example 5.1, mass-normalised: two elements (left) and eight (right) against the exact modes (text Fig. 5.4).", "Empat mode dalam Worked Example 5.1, mass-normalised: dua element (kiri) dan lapan (kanan) berbanding mode tepat (teks Rajah 5.4).", 660)
        + SB(P("Two elements give ω<sub>1</sub> within 0.05% and ω<sub>2</sub> within 0.9%; modes 3 and 4 are 22% and 80% high, because four dofs cannot follow the two and three crossings of the axis that those modes make. Table 5.2 of the text refines the mesh:",
               "Dua element memberi ω<sub>1</sub> dalam lingkungan 0.05% dan ω<sub>2</sub> dalam lingkungan 0.9%; mode 3 dan 4 adalah 22% dan 80% terlalu tinggi, kerana empat dof tidak dapat mengikut dua dan tiga lintasan paksi yang dibuat oleh mode itu. Jadual 5.2 dalam teks memperhalusi mesh:"))
        + A.eq("v_t52", "Table 5.2")
        + NOTE("A misprint in Table 5.2", "Salah cetak dalam Jadual 5.2",
               "The exact 2nd mode is 128.98 rad/s (β<sub>2</sub>L = 4.694091 and I = 0.2⁴/12), not the printed 128.96, which comes from I = 1.333e-4 with β<sub>2</sub>L cut to 4.694. The difference is small but matters when errors are compared: the 8-element 128.99 is 0.008% above 128.98, not 0.02% above 128.96.",
               "Mode ke-2 yang tepat ialah 128.98 rad/s (β<sub>2</sub>L = 4.694091 dan I = 0.2⁴/12), bukan 128.96 yang dicetak, yang datang daripada I = 1.333e-4 dengan β<sub>2</sub>L dipotong kepada 4.694. Perbezaannya kecil tetapi penting apabila ralat dibandingkan: nilai 8 element 128.99 adalah 0.008% di atas 128.98, bukan 0.02% di atas 128.96.")
        + SB(P("Fig. 5.4 of the text draws mass-normalised modes. For a cantilever every such mode ends at the same height, which shows that Fig. 5.4 was drawn with a finer mesh than two elements:", "Rajah 5.4 dalam teks melukis mode yang mass-normalised. Bagi cantilever setiap mode sedemikian berakhir pada ketinggian yang sama, yang menunjukkan bahawa Rajah 5.4 dilukis dengan mesh yang lebih halus daripada dua element:"))
        + A.eq("v_tip")
        + H3("Convergence: from above, with h⁴ for the beam and h² for the bar", "Convergence: dari atas, dengan h⁴ bagi beam dan h² bagi bar")
        + A.eq("v_conv") + A.eq("v_h")
        + A.fig("fig_conv", "Convergence: the beam’s errors fall with slope 4 and the bar’s with slope 2 on log-log axes (left); the second cantilever frequency approaches 128.98 rad/s from above (right).", "Convergence: ralat beam jatuh dengan slope 4 dan ralat bar dengan slope 2 pada paksi log-log (kiri); frequency kedua cantilever menghampiri 128.98 rad/s dari atas (kanan).", 660)
        + SB(P("Halving the element length divides the beam’s frequency error by about 16 and the bar’s by 4: cubic Hermite elements against linear ones, as for the buckling loads of Week 6. With the consistent mass both approach from above. The lumped mass, not used in the text, approaches from below for the bar (620.79 rad/s with two elements against 637.04), so it can make a coarse model look better than it is.",
               "Membahagi dua panjang element membahagi ralat frequency beam dengan lebih kurang 16 dan ralat bar dengan 4: Hermite element kubik berbanding element linear, seperti buckling load dalam Minggu 6. Dengan consistent mass kedua-duanya menghampiri dari atas. Lumped mass, yang tidak digunakan dalam teks, menghampiri dari bawah bagi bar (620.79 rad/s dengan dua element berbanding 637.04), jadi ia boleh menjadikan model kasar kelihatan lebih baik daripada sebenarnya."))
        + MINI("vb-beam")
        + TRY("we51 conv")
        + MORE("vib-lumped")
        + KP([("Worked Example 5.1: EI = 26 666.7 kN m², ρA = 3.04, two elements; free dofs D<sub>3</sub> … D<sub>6</sub>.", "Worked Example 5.1: EI = 26 666.7 kN m², ρA = 3.04, dua element; dof bebas D<sub>3</sub> … D<sub>6</sub>."),
              ("ω = 20.59, 130.08, 439.94, 1276.91 rad/s (f = 3.277, 20.70, 70.02, 203.23 Hz); exact 20.58, 128.98, 361.15, 707.72.", "ω = 20.59, 130.08, 439.94, 1276.91 rad/s (f = 3.277, 20.70, 70.02, 203.23 Hz); tepat 20.58, 128.98, 361.15, 707.72."),
              ("Error ÷16 per halving (beam), ÷4 (bar); consistent mass from above; Table 5.2’s exact 128.96 should be 128.98.", "Ralat ÷16 setiap kali dibahagi dua (beam), ÷4 (bar); consistent mass dari atas; nilai tepat 128.96 dalam Jadual 5.2 sepatutnya 128.98.")])
        + QC("q5", "With two elements, ω<sub>4</sub> of the cantilever is 80% too high. What fixes it?", "Dengan dua element, ω<sub>4</sub> bagi cantilever adalah 80% terlalu tinggi. Apa yang membetulkannya?",
             [("a", "A lumped mass matrix", "Lumped mass matrix"), ("b", "Nothing: higher modes cannot be computed", "Tiada apa: mode yang lebih tinggi tidak boleh dikira"), ("c", "More elements: eight bring it within 0.3%", "Lebih banyak element: lapan membawanya ke dalam lingkungan 0.3%")],
             "c", "Mode 4 crosses the axis three times; four dofs cannot follow it. With eight elements ω<sub>4</sub> = 709.30 rad/s against the exact 707.72 (+0.22%). A lumped mass would lower the frequencies, but for the wrong reason.",
             "Mode 4 melintasi paksi tiga kali; empat dof tidak dapat mengikutinya. Dengan lapan element ω<sub>4</sub> = 709.30 rad/s berbanding 707.72 yang tepat (+0.22%). Lumped mass akan merendahkan frequency, tetapi atas sebab yang salah.")
        + QC("q5b", "In Table 5.2, two elements give 20.59 and 130.08 rad s<sup>−1</sup>; the exact values are 20.58 and 128.98. Which mode needs more elements for the same accuracy?", "Dalam Table 5.2, dua element memberi 20.59 dan 130.08 rad s<sup>−1</sup>; nilai tepat ialah 20.58 dan 128.98. Mode manakah yang memerlukan lebih banyak element untuk ketepatan yang sama?",
             [("a", "The first", "Yang pertama"), ("b", "The second", "Yang kedua"), ("c", "Both need the same", "Kedua-duanya memerlukan bilangan yang sama")],
             "b", "Mode 1 is 0.048% high and mode 2 is 0.85% high: a higher mode has more waves, and each wave needs elements to follow it. With two elements, modes 3 and 4 are 21.8% and 80.4% high.",
             "Mode 1 lebih tinggi 0.048% dan mode 2 lebih tinggi 0.85%: mode yang lebih tinggi mempunyai lebih banyak gelombang, dan setiap gelombang memerlukan element untuk mengikutinya. Dengan dua element, mode 3 dan 4 lebih tinggi 21.8% dan 80.4%.")
    )
    S.append(("n5", "Worked Example 5.1: a cantilever of two elements", "Worked Example 5.1: cantilever dua element", body))

    # ---- n6 --------------------------------------------------------------
    review = (
        '<div class="tbl"><table class="howex"><tr><th>' + B("Week", "Minggu") + '</th><th>' + B("Element and equation", "Element dan persamaan") + '</th><th>' + B("Element matrices", "Matrix element") + '</th><th>' + B("System and results", "Sistem dan keputusan") + '</th></tr>'
        '<tr><td>1–2</td><td>' + B("Bar: EA <span style=\"white-space:nowrap\">d²u/dx²</span> = −q (2.8); collocation, WRM, Galerkin", "Bar: EA <span style=\"white-space:nowrap\">d²u/dx²</span> = −q (2.8); collocation, WRM, Galerkin") + '</td><td>[k] = (EA/L)[1 −1; −1 1], {r} ' + B("consistent loads", "consistent load") + '</td><td>[K]{U} = {R}; ' + B("reaction from the struck row; stress EΔu/L", "reaction daripada baris yang dibuang; stress EΔu/L") + '</td></tr>'
        '<tr><td>3</td><td>' + B("Beam: EI <span style=\"white-space:nowrap\">d⁴w/dx⁴</span> = q; Hermite, 4 dofs", "Beam: EI <span style=\"white-space:nowrap\">d⁴w/dx⁴</span> = q; Hermite, 4 dof") + '</td><td>[k] (3.43), ' + B("consistent loads of q", "consistent load bagi q") + '</td><td>[K]{D} = {R}; M = EI <span style="white-space:nowrap">d²w/dx²</span>, V = <span style="white-space:nowrap">dM/dx</span></td></tr>'
        '<tr><td>4</td><td>' + B("Truss: the bar at an angle β", "Truss: bar pada sudut β") + '</td><td>[k] = [T]<sup>T</sup>[k′][T], 4 × 4</td><td>' + B("member force N = b′<sub>2</sub> from the local {u′}", "member force N = b′<sub>2</sub> daripada {u′} local") + '</td></tr>'
        '<tr><td>5</td><td>' + B("Frame: beam-column, 6 dofs", "Frame: beam-column, 6 dof") + '</td><td>[k′] (4.43), [T] (4.51)</td><td>N, V, M ' + B("of each element", "bagi setiap element") + '</td></tr>'
        '<tr><td>6</td><td>' + B("Buckling: EI <span style=\"white-space:nowrap\">d⁴w/dx⁴</span> + P <span style=\"white-space:nowrap\">d²w/dx²</span> = 0", "Buckling: EI <span style=\"white-space:nowrap\">d⁴w/dx⁴</span> + P <span style=\"white-space:nowrap\">d²w/dx²</span> = 0") + '</td><td>[k], [k<sub>G</sub>] (5.82)</td><td>([K] − P[K<sub>G</sub>]){D} = 0; P<sub>cr</sub> = π²EI/(KL)²</td></tr>'
        '<tr><td>7</td><td>' + B("Vibration: EI <span style=\"white-space:nowrap\">∂⁴w/∂x⁴</span> + ρA <span style=\"white-space:nowrap\">∂²w/∂t²</span> = 0, EA <span style=\"white-space:nowrap\">∂²u/∂x²</span> − ρA <span style=\"white-space:nowrap\">∂²u/∂t²</span> = 0", "Vibration: EI <span style=\"white-space:nowrap\">∂⁴w/∂x⁴</span> + ρA <span style=\"white-space:nowrap\">∂²w/∂t²</span> = 0, EA <span style=\"white-space:nowrap\">∂²u/∂x²</span> − ρA <span style=\"white-space:nowrap\">∂²u/∂t²</span> = 0") + '</td><td>[k], [m] (5.23), (5.49), (5.90)</td><td>([K] − ω²[M]){D} = 0; ω = √λ, f = ω/2π</td></tr></table></div>')
    body = (
        P("A plane frame needs no new mechanics. As the beam-column stiffness of Week 5 superposed the bar and the beam, so does its mass matrix: the bar’s (5.23), scaled to the denominator 420, in the axial dofs 1 and 4, and the beam’s (5.49) in the transverse dofs 2, 3, 5 and 6:",
          "Plane frame tidak memerlukan mekanik baharu. Sebagaimana stiffness beam-column dalam Minggu 5 menggabungkan bar dan beam, begitu juga mass matrix-nya: (5.23) bagi bar, diskalakan kepada penyebut 420, dalam dof axial 1 dan 4, dan (5.49) bagi beam dalam dof transverse 2, 3, 5 dan 6:")
        + A.eq("v_mframe", "(5.90)") + A.eq("v_mframe_why")
        + SB(P("The local matrices are turned to the global axes with the 6 × 6 [T] of Week 5 (4.51), assembled by global dof numbers, and the supported eigenproblem is solved as before:", "Matrix local diputarkan kepada paksi global dengan [T] 6 × 6 daripada Minggu 5 (4.51), di-assemble mengikut nombor dof global, dan eigenproblem yang disokong diselesaikan seperti sebelum ini:"))
        + A.eq("v_transform", "(5.91)–(5.94), (4.51)")
        + OK("Why [m′] can be turned at all", "Mengapa [m′] boleh diputarkan sama sekali",
             "The axial entries (140, 70) and the transverse ones (156, 54) both add up to 420/420: the element carries the same mass whichever way it moves. A rigid move along global x therefore gives ρAL at any angle β, and the transformed [m] stays a proper mass matrix. A lumped or inconsistent [m′] with unequal sums would not.",
             "Entri axial (140, 70) dan entri transverse (156, 54) kedua-duanya dijumlahkan menjadi 420/420: element membawa jisim yang sama ke mana-mana arah ia bergerak. Gerakan rigid sepanjang paksi x global oleh itu memberi ρAL pada sebarang sudut β, dan [m] yang diputarkan kekal sebagai mass matrix yang sah. [m′] yang lumped atau tidak konsisten, dengan jumlah yang tidak sama, tidak akan kekal begitu.")
        + A.eq("v_mrigid")
        + H3("Worked Example 5.3", "Worked Example 5.3")
        + SB(P("The text’s frame is a column and a beam, each of two elements, on a pin and a roller. Its data come from the MATLAB listing of §5.7.3:", "Frame dalam teks ialah satu tiang dan satu beam, masing-masing dua element, di atas pin dan roller. Datanya diambil daripada senarai MATLAB dalam §5.7.3:"))
        + A.fig("fig_we53", "Worked Example 5.3: column 3 m (elements 1, 2), beam 2 m (elements 3, 4), pin at node 1, roller at node 5 (text Fig. 5.8b, with the dimensions of its matrices).", "Worked Example 5.3: tiang 3 m (element 1, 2), beam 2 m (element 3, 4), pin pada node 1, roller pada node 5 (teks Rajah 5.8b, dengan dimensi matrix-nya).", 400)
        + A.eq("v_f_data")
        + NOTE("Units and dimensions in Worked Example 5.3", "Unit dan dimensi dalam Worked Example 5.3",
               "Fig. 5.8 labels the frame 5 m high and 4 m wide, but every matrix of the example belongs to a 3 m column and a 2 m beam, the lengths of the listing. The example works in N, kg and m (E = 200 × 10<sup>9</sup> N m<sup>−2</sup>, ρ = 7860 kg m<sup>−3</sup>), so ω still comes out in rad/s.",
               "Rajah 5.8 melabel frame itu setinggi 5 m dan selebar 4 m, tetapi setiap matrix dalam contoh itu ialah bagi tiang 3 m dan beam 2 m, iaitu panjang dalam senarai kod. Contoh itu menggunakan N, kg dan m (E = 200 × 10<sup>9</sup> N m<sup>−2</sup>, ρ = 7860 kg m<sup>−3</sup>), jadi ω tetap keluar dalam rad/s.")
        + SB(P("The column elements, β = 90°: the local [m′] (5.96) and, after [T], the global [m] (5.100). Turning a vertical member swaps the axial and transverse blocks, and the rotation couples with global x:", "Element tiang, β = 90°: [m′] local (5.96) dan, selepas [T], [m] global (5.100). Memutarkan member menegak menukar tempat blok axial dan transverse, dan rotation berganding dengan x global:"))
        + A.eq("v_f_m1", "(5.96)") + A.eq("v_f_mg", "(5.100)")
        + SB(P("The beam elements, β = 0, need no transformation. Their stiffness (5.97) has a misprint, shown corrected here with the listing’s I:", "Element beam, β = 0, tidak memerlukan transformation. Stiffness-nya (5.97) mempunyai salah cetak, ditunjukkan di sini selepas dibetulkan dengan I daripada senarai kod:"))
        + A.eq("v_f_k3", "(5.97)")
        + NOTE("Two slips around (5.97) and Table 5.4", "Dua kesilapan sekitar (5.97) dan Jadual 5.4",
               "Entry (4,4) of (5.97) is printed 200; it is EA/L = 2000 × 10<sup>6</sup>, as (5.101) prints it. And the text uses two values of I: (5.95), (5.103) and (5.104)–(5.106) the listing’s 8.33 × 10<sup>−6</sup>, while (5.97), (5.101) and the FEM row of Table 5.4 use 0.1⁴/12 = 8.3333 × 10<sup>−6</sup> m⁴. "
               "The difference shows only in the fourth significant figure of modes 3–5 (71.76 against 71.78 Hz, 139.69 against 139.72, 260.85 against 260.90).",
               "Entri (4,4) dalam (5.97) dicetak 200; nilainya EA/L = 2000 × 10<sup>6</sup>, seperti yang dicetak dalam (5.101). Dan teks menggunakan dua nilai I: (5.95), (5.103) dan (5.104)–(5.106) menggunakan 8.33 × 10<sup>−6</sup> daripada senarai kod, manakala (5.97), (5.101) dan baris FEM dalam Jadual 5.4 menggunakan 0.1⁴/12 = 8.3333 × 10<sup>−6</sup> m⁴. "
               "Perbezaannya hanya kelihatan pada angka bererti keempat mode 3–5 (71.76 berbanding 71.78 Hz, 139.69 berbanding 139.72, 260.85 berbanding 260.90).")
        + SB(P("Assembled into 15 × 15 matrices (5.103), with D<sub>1</sub> = D<sub>2</sub> = D<sub>14</sub> = 0 struck out (the listing’s fv = [3:13 15]), the twelve free dofs give (5.104)–(5.106):", "Selepas di-assemble menjadi matrix 15 × 15 (5.103), dengan D<sub>1</sub> = D<sub>2</sub> = D<sub>14</sub> = 0 dibuang (fv = [3:13 15] dalam senarai kod), dua belas dof bebas memberi (5.104)–(5.106):"))
        + A.eq("v_f_res", "(5.104)–(5.106)")
        + A.fig("fig_frame_modes", "The first four frame modes: four elements (solid) and 32 elements (dashed) (text Fig. 5.9).", "Empat mode pertama frame: empat element (garis penuh) dan 32 element (garis putus) (teks Rajah 5.9).", 560)
        + SB(P("Mode 1, at 3.31 Hz, is a sideways sway: the pin and the roller do not stop the frame from leaning, and only the column’s bending resists it. Mode 2 bends the column, mode 3 mainly the beam. Table 5.4 compares five frequencies with Cook et al.; the code adds the finer meshes, with the I of the table:",
               "Mode 1, pada 3.31 Hz, ialah ayunan ke tepi: pin dan roller tidak menghalang frame daripada condong, dan hanya lenturan tiang yang menentangnya. Mode 2 melenturkan tiang, mode 3 kebanyakannya beam. Jadual 5.4 membandingkan lima frequency dengan Cook et al.; kod menambah mesh yang lebih halus, dengan I yang digunakan dalam jadual itu:"))
        + A.eq("v_t54", "Table 5.4")
        + SB(P("The table is headed “50 beam elements”, but its FEM row is the four-element model with I = 0.1⁴/12. Modes 1 and 2 are already converged; modes 4 and 5 drop by about 12% when each member is cut into eight, to within about 1% of Cook’s values. "
               "The 14% gap in mode 4 of the table is the coarse mesh, not a different formulation.",
               "Jadual itu bertajuk “50 beam elements”, tetapi baris FEM-nya ialah model empat element dengan I = 0.1⁴/12. Mode 1 dan 2 sudah converge; mode 4 dan 5 jatuh sebanyak lebih kurang 12% apabila setiap member dipotong kepada lapan, hingga dalam lingkungan lebih kurang 1% daripada nilai Cook. "
               "Jurang 14% pada mode 4 dalam jadual ialah kesan mesh yang kasar, bukan formulasi yang berbeza."))
        + TRY("cook")
        + H3("Weeks 1–7 on one page, for the Test", "Minggu 1–7 dalam satu halaman, untuk Test")
        + SB(P("The Test is this week. Every topic of the first half followed the same pipeline: a differential equation from a slice, Galerkin with shape functions, element matrices, transformation where members are inclined, assembly, the supports, and a solve, either [K]{D} = {R} or an eigenproblem:",
               "Test diadakan minggu ini. Setiap topik dalam separuh pertama mengikut pipeline yang sama: differential equation daripada hirisan, Galerkin dengan shape function, matrix element, transformation apabila member condong, assembly, support, dan penyelesaian, sama ada [K]{D} = {R} atau eigenproblem:"))
        + review
        + SB(P("Use the Explorers and the code of each week to check a hand calculation, and the find-the-slip questions to practise the checks: units, symmetry, equilibrium, and an eigenvalue above the exact one. After the break, Week 9 takes the same pipeline into two dimensions with heat transfer in a plate.",
               "Gunakan Explorer dan kod setiap minggu untuk menyemak pengiraan tangan, dan soalan cari kesilapan untuk berlatih semakan: unit, simetri, equilibrium, dan eigenvalue di atas nilai tepat. Selepas cuti, Minggu 9 membawa pipeline yang sama ke dua dimensi dengan heat transfer dalam plat."))
        + KP([("Frame: [m′] (5.90) = bar mass in dofs 1, 4 + beam mass in dofs 2, 3, 5, 6; [m] = [T]<sup>T</sup>[m′][T], as [k].", "Frame: [m′] (5.90) = jisim bar dalam dof 1, 4 + jisim beam dalam dof 2, 3, 5, 6; [m] = [T]<sup>T</sup>[m′][T], seperti [k]."),
              ("Worked Example 5.3: f = 3.31, 35.25, 71.76, 139.69, 260.85 Hz with 4 elements; 32 elements: 3.31, 35.07, 70.96, 123.52, 228.39 Hz.", "Worked Example 5.3: f = 3.31, 35.25, 71.76, 139.69, 260.85 Hz dengan 4 element; 32 element: 3.31, 35.07, 70.96, 123.52, 228.39 Hz."),
              ("Slips: (5.97) k′<sub>44</sub> = 2000, not 200 (× 10⁶); two I values; Table 5.4’s FEM row is 4 elements, not 50.", "Kesilapan: (5.97) k′<sub>44</sub> = 2000, bukan 200 (× 10⁶); dua nilai I; baris FEM dalam Jadual 5.4 ialah 4 element, bukan 50.")])
        + QC("q6", "In Worked Example 5.3, which dof does the roller at node 5 hold?", "Dalam Worked Example 5.3, dof manakah yang ditahan oleh roller pada node 5?",
             [("a", "D<sub>13</sub>, the horizontal translation", "D<sub>13</sub>, translation mendatar"), ("b", "D<sub>14</sub>, the vertical (y) translation of node 5", "D<sub>14</sub>, translation menegak (y) bagi node 5"), ("c", "D<sub>15</sub>, the rotation", "D<sub>15</sub>, rotation")],
             "b", "Node n carries D<sub>3n−2</sub> = x, D<sub>3n−1</sub> = y and D<sub>3n</sub> = θ, so node 5 has D<sub>13</sub>, D<sub>14</sub>, D<sub>15</sub>. The roller holds y only: that is why the frame can sway in mode 1.",
             "Node n membawa D<sub>3n−2</sub> = x, D<sub>3n−1</sub> = y dan D<sub>3n</sub> = θ, jadi node 5 mempunyai D<sub>13</sub>, D<sub>14</sub>, D<sub>15</sub>. Roller hanya menahan y: sebab itulah frame boleh berayun ke tepi dalam mode 1.")
        + QC("q6b", "In the local mass matrix [m′] of a frame element, (5.90), where does the bar’s mass matrix go?", "Dalam local mass matrix [m′] bagi frame element, (5.90), ke manakah mass matrix bagi bar pergi?",
             [("a", "Dofs 1 and 4, the axial ones", "Dof 1 dan 4, iaitu dof axial"), ("b", "Dofs 2 and 5, the transverse ones", "Dof 2 dan 5, iaitu dof melintang"), ("c", "Dofs 3 and 6, the rotations", "Dof 3 dan 6, iaitu rotation")],
             "a", "As for the stiffness in Week 5: the bar fills rows and columns 1 and 4 (as 140 and 70 over 420), the beam fills rows and columns 2, 3, 5 and 6, and the bar–beam entries are zero in local axes.",
             "Sama seperti stiffness dalam Minggu 5: bar mengisi baris dan lajur 1 dan 4 (sebagai 140 dan 70 per 420), beam mengisi baris dan lajur 2, 3, 5 dan 6, dan entri bar–beam ialah sifar dalam paksi local.")
    )
    S.append(("n6", "The plane frame, Worked Example 5.3, and Weeks 1–7", "Plane frame, Worked Example 5.3, dan Minggu 1–7", body))
    return S


RECALL = [
    QC("r1", "Recall · in Week 6, ([K] − P[K<sub>G</sub>]){D} = {0} has a non-trivial solution only when", "Ingat semula · dalam Minggu 6, ([K] − P[K<sub>G</sub>]){D} = {0} mempunyai penyelesaian non-trivial hanya apabila",
       [("a", "{D} = {0}", "{D} = {0}"), ("b", "|[K] − P[K<sub>G</sub>]| = 0", "|[K] − P[K<sub>G</sub>]| = 0"), ("c", "[K] is diagonal", "[K] pepenjuru")],
       "b", "A homogeneous system has {D} = {0} always; a second, non-trivial solution exists only if the matrix is singular. This week the same argument gives the natural frequencies from |[K] − ω²[M]| = 0.",
       "Sistem homogen sentiasa mempunyai {D} = {0}; penyelesaian kedua yang non-trivial hanya wujud jika matrix itu singular. Minggu ini hujah yang sama memberi natural frequency daripada |[K] − ω²[M]| = 0."),
    QC("r2", "Recall · the local stiffness [k′] of an inclined member (Weeks 4–5) is turned to the global axes by", "Ingat semula · stiffness local [k′] bagi member condong (Minggu 4–5) diputarkan kepada paksi global melalui",
       [("a", "[k] = [T][k′]", "[k] = [T][k′]"), ("b", "[k] = [k′], since stiffness does not depend on the axes", "[k] = [k′], kerana stiffness tidak bergantung pada paksi"), ("c", "[k] = [T]<sup>T</sup>[k′][T]", "[k] = [T]<sup>T</sup>[k′][T]")],
       "c", "Put {d′} = [T]{d} into [k′]{d′} = {r′} and premultiply by [T]<sup>T</sup>, using {r} = [T]<sup>T</sup>{r′}: [T]<sup>T</sup>[k′][T]{d} = {r}, so [k] = [T]<sup>T</sup>[k′][T] (4.46)–(4.47). This week the mass matrix of a frame member is turned the same way, [m] = [T]<sup>T</sup>[m′][T] (5.93).",
       "Masukkan {d′} = [T]{d} ke dalam [k′]{d′} = {r′} dan darab dari kiri dengan [T]<sup>T</sup>, menggunakan {r} = [T]<sup>T</sup>{r′}: [T]<sup>T</sup>[k′][T]{d} = {r}, jadi [k] = [T]<sup>T</sup>[k′][T] (4.46)–(4.47). Minggu ini mass matrix bagi member frame diputarkan dengan cara yang sama, [m] = [T]<sup>T</sup>[m′][T] (5.93)."),
]

QUICK = [
    MCQ("a1", "Why does the text call the mass matrix ρA∫N<sub>i</sub>N<sub>j</sub> dx “equivalent” (consistent)?", "Mengapa teks memanggil mass matrix ρA∫N<sub>i</sub>N<sub>j</sub> dx “equivalent” (consistent)?",
        [("a", "It puts half the mass at each node", "Ia meletakkan separuh jisim pada setiap node"), ("b", "It is equal to the stiffness matrix", "Ia sama dengan stiffness matrix"), ("c", "It is built from the same shape functions as [k] and the equivalent nodal loads", "Ia dibina daripada shape function yang sama seperti [k] dan equivalent nodal load")], "c",
        "The same N<sub>i</sub> that give [k] and the consistent loads give [m]: that is what makes it consistent. Half the mass at each node is the lumped mass matrix, which the text does not use.",
        "N<sub>i</sub> yang sama yang memberi [k] dan consistent load memberi [m]: itulah yang menjadikannya consistent. Separuh jisim pada setiap node ialah lumped mass matrix, yang tidak digunakan dalam teks."),
    MCQ("a2", "(5.49) prints m<sub>24</sub> = −13L²·ρAL/420 and m<sub>42</sub> = −3L²·ρAL/420. Which is right, and why?", "(5.49) mencetak m<sub>24</sub> = −13L²·ρAL/420 dan m<sub>42</sub> = −3L²·ρAL/420. Yang manakah betul, dan mengapa?",
        [("a", "−13L²: row 2 is printed first", "−13L²: baris 2 dicetak dahulu"), ("b", "−3L²: [m] is symmetric and ρA∫N<sub>2</sub>N<sub>4</sub> dx = −ρAL³/140", "−3L²: [m] simetri dan ρA∫N<sub>2</sub>N<sub>4</sub> dx = −ρAL³/140"), ("c", "Both: a mass matrix need not be symmetric", "Kedua-duanya: mass matrix tidak semestinya simetri")], "b",
        "m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx = m<sub>ji</sub>, and the integral gives −L³/140 = −3L²·L/420. The frame matrix (5.90) and both listings use −3L².",
        "m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx = m<sub>ji</sub>, dan integral itu memberi −L³/140 = −3L²·L/420. Matrix frame (5.90) dan kedua-dua senarai kod menggunakan −3L²."),
    MCQ("a3", "The w entries (rows and columns 1 and 3) of a beam element’s [m] add up to", "Entri w (baris dan lajur 1 dan 3) dalam [m] bagi beam element dijumlahkan menjadi",
        [("a", "ρAL, the mass of the element", "ρAL, iaitu jisim element"), ("b", "ρAL/2", "ρAL/2"), ("c", "zero", "sifar")], "a",
        "(156 + 54 + 54 + 156)/420 = 1: a rigid translation by one unit carries the whole mass, {d}<sup>T</sup>[m]{d} = ρAL. The same check works for the bar, (2 + 1 + 1 + 2)/6 = 1.",
        "(156 + 54 + 54 + 156)/420 = 1: translation rigid sebanyak satu unit membawa seluruh jisim, {d}<sup>T</sup>[m]{d} = ρAL. Semakan yang sama berfungsi bagi bar, (2 + 1 + 1 + 2)/6 = 1."),
    MCQ("a4", "A student’s finite element ω<sub>1</sub> of a cantilever, with consistent mass, is 2% below the exact value. What should they suspect?", "ω<sub>1</sub> finite element seorang pelajar bagi cantilever, dengan consistent mass, adalah 2% di bawah nilai tepat. Apa yang patut disyaki?",
        [("a", "Nothing: FE frequencies scatter around the exact one", "Tiada apa: frequency FE bertaburan di sekitar nilai tepat"), ("b", "Too many elements", "Terlalu banyak element"), ("c", "A slip: with the consistent mass the FE frequencies are never below the exact ones", "Kesilapan: dengan consistent mass, frequency FE tidak pernah di bawah nilai tepat")], "c",
        "An assumed shape makes the model stiffer, so the consistent-mass frequencies converge from above. A value below points to a wrong entry (the −13L² of (5.49) is one candidate), a wrong length or a wrong support.",
        "Bentuk andaian menjadikan model lebih kaku, jadi frequency consistent mass converge dari atas. Nilai di bawah menunjukkan entri yang salah (−13L² dalam (5.49) ialah satu kemungkinan), panjang yang salah atau support yang salah."),
    MCQ("a5", "Doubling the number of Hermite beam elements reduces the error of ω<sub>1</sub> by about", "Menggandakan bilangan Hermite beam element mengurangkan ralat ω<sub>1</sub> lebih kurang",
        [("a", "4 times", "4 kali"), ("b", "16 times", "16 kali"), ("c", "2 times", "2 kali")], "b",
        "The beam error is proportional to h⁴: 4.83 × 10<sup>−4</sup>, 3.27 × 10<sup>−5</sup>, 2.08 × 10<sup>−6</sup> for 2, 4, 8 elements, ratios 14.8 and 15.7 tending to 16. Linear bar elements give 4 (h²).",
        "Ralat beam berkadar dengan h⁴: 4.83 × 10<sup>−4</sup>, 3.27 × 10<sup>−5</sup>, 2.08 × 10<sup>−6</sup> bagi 2, 4, 8 element, nisbah 14.8 dan 15.7 menghampiri 16. Linear bar element memberi 4 (h²)."),
    MCQ("a6", "How is the mass matrix of a frame member at an angle β obtained?", "Bagaimanakah mass matrix bagi member frame pada sudut β diperoleh?",
        [("a", "Superpose the bar mass (dofs 1, 4) and the beam mass (dofs 2, 3, 5, 6) into [m′], then [m] = [T]<sup>T</sup>[m′][T]", "Gabungkan jisim bar (dof 1, 4) dan jisim beam (dof 2, 3, 5, 6) menjadi [m′], kemudian [m] = [T]<sup>T</sup>[m′][T]"), ("b", "Use the beam mass (5.49) alone, untransformed", "Gunakan jisim beam (5.49) sahaja, tanpa transformation"), ("c", "Multiply [k′] by ρ/E", "Darab [k′] dengan ρ/E")], "a",
        "(5.90) superposes the two, exactly as [k′] (4.43) superposed the bar and beam stiffness, and (5.93) turns it with the [T] of (4.51).",
        "(5.90) menggabungkan kedua-duanya, sama seperti [k′] (4.43) menggabungkan stiffness bar dan beam, dan (5.93) memutarkannya dengan [T] daripada (4.51)."),
]

ERRSPOT = (
    '<div class="q" data-q="c1" data-ans="4" id="c1"><p><span class="qmeta">C1 · 2 ' + B("marks", "markah") + '</span><br>'
    + B("A student finds the fundamental frequency of a steel bar 4 m long (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, ρ = 7.85 t m<sup>−3</sup>), fixed at x = 0 and free at x = L, with one linear element. One line contains the slip. Which one?",
        "Seorang pelajar mencari fundamental frequency bagi bar keluli sepanjang 4 m (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, ρ = 7.85 t m<sup>−3</sup>), fixed pada x = 0 dan bebas pada x = L, dengan satu linear element. Satu baris mengandungi kesilapan. Yang mana?") + '</p>'
    + '<div class="conf"><span>' + B("Before you answer:", "Sebelum menjawab:") + '</span><button type="button" data-c="sure">' + B("Sure", "Yakin") + '</button><button type="button" data-c="unsure">' + B("Not sure", "Tidak pasti") + '</button></div>'
    + '<div class="errline">'
    + '<button type="button" data-k="1"><span class="ln">1</span><span>' + B("[k] = (EA/L)[1 −1; −1 1] and [m] = (ρAL/6)[2 1; 1 2].", "[k] = (EA/L)[1 −1; −1 1] dan [m] = (ρAL/6)[2 1; 1 2].") + '</span></button>'
    + '<button type="button" data-k="2"><span class="ln">2</span><span>' + B("The fixed end holds u<sub>1</sub>: strike row and column 1, leaving (EA/L − λ·2ρAL/6)û<sub>2</sub> = 0.", "Hujung fixed menahan u<sub>1</sub>: buang baris dan lajur 1, tinggal (EA/L − λ·2ρAL/6)û<sub>2</sub> = 0.") + '</span></button>'
    + '<button type="button" data-k="3"><span class="ln">3</span><span>' + B("A non-trivial û<sub>2</sub> needs λ = 3E/(ρL²) = 3(200 × 10<sup>6</sup>)/(7.85 × 4²) = 4.777 × 10<sup>6</sup>.", "û<sub>2</sub> yang non-trivial memerlukan λ = 3E/(ρL²) = 3(200 × 10<sup>6</sup>)/(7.85 × 4²) = 4.777 × 10<sup>6</sup>.") + '</span></button>'
    + '<button type="button" data-k="4"><span class="ln">4</span><span>' + B("The natural frequency is f = λ/2π = 7.603 × 10<sup>5</sup> Hz.", "Natural frequency ialah f = λ/2π = 7.603 × 10<sup>5</sup> Hz.") + '</span></button>'
    + '<button type="button" data-k="5"><span class="ln">5</span><span>' + B("One element is a coarse model, so this f is only an estimate of the exact value.", "Satu element ialah model kasar, jadi f ini hanya anggaran bagi nilai tepat.") + '</span></button>'
    + '</div><p class="fb" hidden><span class="meta"></span> '
    + B("Line 4: λ is ω², in s<sup>−2</sup>, so ω = √λ = 2185.65 rad/s and f = ω/2π = 347.86 Hz. A units check catches the slip: λ/2π has units of s<sup>−2</sup>, not Hz. "
        "The exact value is πc/2L with c = √(E/ρ) = 5047.5 m s<sup>−1</sup>: 1982.17 rad/s, 315.47 Hz, so one element is 10.3% high, from above, as §4 showed for any data.",
        "Baris 4: λ ialah ω², dalam s<sup>−2</sup>, jadi ω = √λ = 2185.65 rad/s dan f = ω/2π = 347.86 Hz. Semakan unit menangkap kesilapan itu: λ/2π mempunyai unit s<sup>−2</sup>, bukan Hz. "
        "Nilai tepat ialah πc/2L dengan c = √(E/ρ) = 5047.5 m s<sup>−1</sup>: 1982.17 rad/s, 315.47 Hz, jadi satu element adalah 10.3% terlalu tinggi, dari atas, seperti yang ditunjukkan dalam §4 bagi sebarang data.")
    + '</p></div>'
)

EX_JS = r"""
(function(){
  var bi = window.COURSE_API.bi, fmt = window.COURSE_API.fmt;
  function pick(r, arr){ return arr[Math.floor(r()*arr.length)]; }
  function sg(v, n){ return Number(v).toPrecision(n || 4).replace("-", "−"); }
  function N(v){ return "<span class=\"num\">"+v+"</span>"; }
  function sci(v){ var t = v.toExponential(1).split("e"); return t[0]+" × 10<sup>"+(+t[1]).toString().replace("-","−")+"</sup>"; }
  var TWO_PI = 2*Math.PI, BFF = 4.730040745;          // fixed-fixed beta_1 L
  var MAT = [{en:"steel", ms:"keluli", E:200e6, rho:7.85}, {en:"aluminium", ms:"aluminium", E:70e6, rho:2.7}, {en:"concrete", ms:"konkrit", E:30e6, rho:2.4}];
  var MU1 = (5 - Math.sqrt(18))/7, MU2 = (5 + Math.sqrt(18))/7;
  EX.define("b1", {
    gen: function(r){ return {rho:pick(r,[7.85,2.4,2.7]), A:pick(r,[0.01,0.02,0.04,0.09]), L:pick(r,[1.5,2,2.5,3,4])}; },
    text: function(P){ return bi("A beam element has ρ = "+N(P.rho)+" t m<sup>−3</sup>, A = "+N(P.A)+" m² and L = "+N(P.L)+" m. Give the consistent mass entries m<sub>11</sub>, m<sub>13</sub> and m<sub>24</sub> of (5.49).",
                                   "Sebuah beam element mempunyai ρ = "+N(P.rho)+" t m<sup>−3</sup>, A = "+N(P.A)+" m² dan L = "+N(P.L)+" m. Beri entri consistent mass m<sub>11</sub>, m<sub>13</sub> dan m<sub>24</sub> dalam (5.49)."); },
    fields: [{id:"m11", label:["m<sub>11</sub>","m<sub>11</sub>"], unit:"t", fn:function(P){ return 156*P.rho*P.A*P.L/420; }, rtol:0.006},
             {id:"m13", label:["m<sub>13</sub>","m<sub>13</sub>"], unit:"t", fn:function(P){ return 54*P.rho*P.A*P.L/420; }, rtol:0.006},
             {id:"m24", label:["m<sub>24</sub>","m<sub>24</sub>"], unit:"t m²", fn:function(P){ return -3*P.L*P.L*P.rho*P.A*P.L/420; }, rtol:0.006}],
    hints: [function(P){ return bi("[m] = (ρAL/420)[156 22L 54 −13L; 22L 4L² 13L −3L²; …]. Work out ρAL/420 first.", "[m] = (ρAL/420)[156 22L 54 −13L; 22L 4L² 13L −3L²; …]. Kira ρAL/420 dahulu."); },
            function(P){ return bi("ρAL/420 = "+sg(P.rho*P.A*P.L/420,4)+" t. m<sub>24</sub> is −3L² times it, not −13L²: (5.49) misprints row 2, column 4; [m] is symmetric.", "ρAL/420 = "+sg(P.rho*P.A*P.L/420,4)+" t. m<sub>24</sub> ialah −3L² kali nilai itu, bukan −13L²: (5.49) tersalah cetak pada baris 2, lajur 4; [m] simetri."); }],
    solution: function(P){ var c = P.rho*P.A*P.L/420;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">ρAL = "+P.rho+" × "+P.A+" × "+P.L+" = "+sg(P.rho*P.A*P.L,5)+" t, ρAL/420 = "+sg(c,5)+" t<br>m<sub>11</sub> = 156 × "+sg(c,5)+" = "+sg(156*c,4)+" t<br>m<sub>13</sub> = 54 × "+sg(c,5)+" = "+sg(54*c,4)+" t<br>m<sub>24</sub> = −3 × "+P.L+"² × "+sg(c,5)+" = "+sg(-3*P.L*P.L*c,4)+" t m²</p>"; }
  });
  EX.define("b2", {
    gen: function(r){ return {m:Math.floor(r()*3), L:pick(r,[3,4,5,6,8,10,12])}; },
    text: function(P){ var M = MAT[P.m];
      return bi("A "+M.en+" bar "+N(P.L)+" m long (E = "+N(sci(M.E))+" kN m<sup>−2</sup>, ρ = "+N(M.rho)+" t m<sup>−3</sup>) is fixed at x = 0 and free at x = L. With TWO equal linear elements and the consistent mass, find ω<sub>1</sub> and ω<sub>2</sub>, and the exact ω<sub>1</sub>.",
                "Sebatang bar "+M.ms+" sepanjang "+N(P.L)+" m (E = "+N(sci(M.E))+" kN m<sup>−2</sup>, ρ = "+N(M.rho)+" t m<sup>−3</sup>) adalah fixed pada x = 0 dan bebas pada x = L. Dengan DUA linear element yang sama dan consistent mass, cari ω<sub>1</sub> dan ω<sub>2</sub>, serta ω<sub>1</sub> tepat."); },
    fields: [{id:"w1", label:["ω<sub>1</sub> (FE)","ω<sub>1</sub> (FE)"], unit:"rad/s", fn:function(P){ var M=MAT[P.m], c=Math.sqrt(M.E/M.rho); return Math.sqrt(6*MU1)*c/(P.L/2); }, rtol:0.006},
             {id:"w2", label:["ω<sub>2</sub> (FE)","ω<sub>2</sub> (FE)"], unit:"rad/s", fn:function(P){ var M=MAT[P.m], c=Math.sqrt(M.E/M.rho); return Math.sqrt(6*MU2)*c/(P.L/2); }, rtol:0.006},
             {id:"we", label:["ω<sub>1</sub> exact","ω<sub>1</sub> tepat"], unit:"rad/s", fn:function(P){ var M=MAT[P.m], c=Math.sqrt(M.E/M.rho); return Math.PI*c/(2*P.L); }, rtol:0.006}],
    hints: [function(P){ return bi("u<sub>1</sub> = 0. With L<sub>e</sub> = L/2: [K] = (EA/L<sub>e</sub>)[2 −1; −1 1], [M] = (ρAL<sub>e</sub>/6)[4 1; 1 2]. Put μ = λρL<sub>e</sub>²/(6E); A cancels.", "u<sub>1</sub> = 0. Dengan L<sub>e</sub> = L/2: [K] = (EA/L<sub>e</sub>)[2 −1; −1 1], [M] = (ρAL<sub>e</sub>/6)[4 1; 1 2]. Letakkan μ = λρL<sub>e</sub>²/(6E); A terbatal."); },
            function(P){ var M=MAT[P.m]; return bi("(2 − 4μ)(1 − 2μ) − (1 + μ)² = 7μ² − 10μ + 1 = 0 → μ = 0.10819, 1.32038; ω = √(6μ)·c/L<sub>e</sub> with c = √(E/ρ) = "+fmt(Math.sqrt(M.E/M.rho),2)+" m/s. Exact: πc/2L.", "(2 − 4μ)(1 − 2μ) − (1 + μ)² = 7μ² − 10μ + 1 = 0 → μ = 0.10819, 1.32038; ω = √(6μ)·c/L<sub>e</sub> dengan c = √(E/ρ) = "+fmt(Math.sqrt(M.E/M.rho),2)+" m/s. Tepat: πc/2L."); }],
    solution: function(P){ var M=MAT[P.m], c=Math.sqrt(M.E/M.rho), Le=P.L/2, w1=Math.sqrt(6*MU1)*c/Le, w2=Math.sqrt(6*MU2)*c/Le, we=Math.PI*c/(2*P.L);
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">c = √("+sci(M.E)+" / "+M.rho+") = "+fmt(c,2)+" m/s, L<sub>e</sub> = "+fmt(Le,2)+" m<br>7μ² − 10μ + 1 = 0: μ<sub>1</sub> = 0.10819, μ<sub>2</sub> = 1.32038<br>ω<sub>1</sub> = √(6 × 0.10819) × "+fmt(c,2)+" / "+fmt(Le,2)+" = "+fmt(w1,2)+" rad/s ("+fmt(w1/TWO_PI,2)+" Hz)<br>ω<sub>2</sub> = √(6 × 1.32038) × "+fmt(c,2)+" / "+fmt(Le,2)+" = "+fmt(w2,2)+" rad/s<br>"+bi("exact","tepat")+" ω<sub>1</sub> = π × "+fmt(c,2)+" / (2 × "+P.L+") = "+fmt(we,2)+" rad/s; FE "+fmt(100*(w1/we-1),2)+"% "+bi("high","terlalu tinggi")+"</p>"; }
  });
  EX.define("b3", {
    gen: function(r){ return {I:pick(r,[1.0e-4,2.0e-4,3.0e-4,5.0e-4]), rA:pick(r,[0.3,0.5,0.6,0.8,1.0]), L:pick(r,[5,6,8,10]), rpm:pick(r,[600,750,900,1000,1200,1500])}; },
    text: function(P){ return bi("A steel floor beam "+N(P.L)+" m long is fixed at both ends: E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴, mass per length ρA = "+N(P.rA)+" t m<sup>−1</sup>. With TWO equal elements (only w<sub>2</sub> and θ<sub>2</sub> free), find f<sub>1</sub> and f<sub>2</sub> in Hz, and the exact f<sub>1</sub>. A machine on it runs at "+N(P.rpm)+" rpm: how close is that to f<sub>1</sub>?",
                                   "Sebatang floor beam keluli sepanjang "+N(P.L)+" m adalah fixed pada kedua-dua hujung: E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = "+N(sci(P.I))+" m⁴, jisim per panjang ρA = "+N(P.rA)+" t m<sup>−1</sup>. Dengan DUA element yang sama (hanya w<sub>2</sub> dan θ<sub>2</sub> bebas), cari f<sub>1</sub> dan f<sub>2</sub> dalam Hz, serta f<sub>1</sub> tepat. Sebuah mesin di atasnya berputar pada "+N(P.rpm)+" rpm: sejauh mana ia hampir dengan f<sub>1</sub>?"); },
    fields: [{id:"f1", label:["f<sub>1</sub> (FE)","f<sub>1</sub> (FE)"], unit:"Hz", fn:function(P){ var Le=P.L/2; return Math.sqrt(420*24/312*200e6*P.I/(P.rA*Math.pow(Le,4)))/TWO_PI; }, rtol:0.006},
             {id:"f2", label:["f<sub>2</sub> (FE)","f<sub>2</sub> (FE)"], unit:"Hz", fn:function(P){ var Le=P.L/2; return Math.sqrt(420*200e6*P.I/(P.rA*Math.pow(Le,4)))/TWO_PI; }, rtol:0.006},
             {id:"fe", label:["f<sub>1</sub> exact","f<sub>1</sub> tepat"], unit:"Hz", fn:function(P){ return BFF*BFF*Math.sqrt(200e6*P.I/(P.rA*Math.pow(P.L,4)))/TWO_PI; }, rtol:0.006}],
    hints: [function(P){ return bi("Node 2 collects from both elements: K<sub>33</sub> = 24EI/L<sub>e</sub>³, K<sub>44</sub> = 8EI/L<sub>e</sub>, M<sub>33</sub> = 312ρAL<sub>e</sub>/420, M<sub>44</sub> = 8L<sub>e</sub>²ρAL<sub>e</sub>/420; the off-diagonal terms cancel.", "Node 2 mengumpul daripada kedua-dua element: K<sub>33</sub> = 24EI/L<sub>e</sub>³, K<sub>44</sub> = 8EI/L<sub>e</sub>, M<sub>33</sub> = 312ρAL<sub>e</sub>/420, M<sub>44</sub> = 8L<sub>e</sub>²ρAL<sub>e</sub>/420; term luar pepenjuru terbatal."); },
            function(P){ return bi("Diagonal, so λ = K<sub>33</sub>/M<sub>33</sub> and K<sub>44</sub>/M<sub>44</sub>; ω = √λ, f = ω/2π. Exact: f<sub>1</sub> = 4.7300²√(EI/ρAL⁴)/2π. The machine runs at rpm/60 Hz.", "Pepenjuru, jadi λ = K<sub>33</sub>/M<sub>33</sub> dan K<sub>44</sub>/M<sub>44</sub>; ω = √λ, f = ω/2π. Tepat: f<sub>1</sub> = 4.7300²√(EI/ρAL⁴)/2π. Mesin berputar pada rpm/60 Hz."); }],
    solution: function(P){ var EI=200e6*P.I, Le=P.L/2, K33=24*EI/Math.pow(Le,3), K44=8*EI/Le, M33=312*P.rA*Le/420, M44=8*Le*Le*P.rA*Le/420, f1=Math.sqrt(K33/M33)/TWO_PI, f2=Math.sqrt(K44/M44)/TWO_PI, fe=BFF*BFF*Math.sqrt(EI/(P.rA*Math.pow(P.L,4)))/TWO_PI, fm=P.rpm/60;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">EI = "+fmt(EI,0)+" kN m², L<sub>e</sub> = "+fmt(Le,2)+" m<br>K<sub>33</sub> = "+fmt(K33,1)+", M<sub>33</sub> = "+fmt(M33,4)+" → f<sub>1</sub> = √("+fmt(K33/M33,1)+")/2π = "+fmt(f1,3)+" Hz<br>K<sub>44</sub> = "+fmt(K44,1)+", M<sub>44</sub> = "+fmt(M44,4)+" → f<sub>2</sub> = √("+fmt(K44/M44,1)+")/2π = "+fmt(f2,3)+" Hz<br>"+bi("exact","tepat")+" f<sub>1</sub> = "+fmt(fe,3)+" Hz (FE "+fmt(100*(f1/fe-1),2)+"% "+bi("high","terlalu tinggi")+")<br>"+bi("machine","mesin")+" "+P.rpm+"/60 = "+fmt(fm,2)+" Hz = "+fmt(fm/fe,2)+" × f<sub>1</sub> "+bi("exact","tepat")+"</p>"; }
  });
  EX.define("b4", {
    gen: function(r){ return {h:pick(r,[3,3.5,4,5]), s:pick(r,[4,5,6,8]), rA:pick(r,[0.05,0.0785,0.1,0.12])}; },
    text: function(P){ return bi("At joint B of a plane frame, a column runs up from its base A to B ("+N(P.h)+" m, β = 90°) and a beam runs from B to C ("+N(P.s)+" m, β = 0°). Both have ρA = "+N(P.rA)+" t m<sup>−1</sup>, one element each. Give the assembled consistent mass entries at B: M<sub>xx</sub>, M<sub>yy</sub>, M<sub>xθ</sub> and M<sub>θθ</sub>.",
                                   "Pada joint B sebuah plane frame, tiang naik dari tapak A ke B ("+N(P.h)+" m, β = 90°) dan beam merentang dari B ke C ("+N(P.s)+" m, β = 0°). Kedua-duanya mempunyai ρA = "+N(P.rA)+" t m<sup>−1</sup>, satu element setiap satu. Beri entri consistent mass yang di-assemble pada B: M<sub>xx</sub>, M<sub>yy</sub>, M<sub>xθ</sub> dan M<sub>θθ</sub>."); },
    fields: [{id:"mxx", label:["M<sub>xx</sub>","M<sub>xx</sub>"], unit:"t", fn:function(P){ return P.rA*(156*P.h + 140*P.s)/420; }, rtol:0.006},
             {id:"myy", label:["M<sub>yy</sub>","M<sub>yy</sub>"], unit:"t", fn:function(P){ return P.rA*(140*P.h + 156*P.s)/420; }, rtol:0.006},
             {id:"mxt", label:["M<sub>xθ</sub>","M<sub>xθ</sub>"], unit:"t m", fn:function(P){ return 22*P.h*P.h*P.rA/420; }, rtol:0.006},
             {id:"mtt", label:["M<sub>θθ</sub>","M<sub>θθ</sub>"], unit:"t m²", fn:function(P){ return 4*P.rA*(Math.pow(P.h,3) + Math.pow(P.s,3))/420; }, rtol:0.006}],
    hints: [function(P){ return bi("[m′] (5.90) at the second node of the column (local 4, 5, 6) and the first node of the beam (local 1, 2, 3). For the column, β = 90° turns local axial into global y and local transverse into global x.", "[m′] (5.90) pada node kedua tiang (local 4, 5, 6) dan node pertama beam (local 1, 2, 3). Bagi tiang, β = 90° menukar arah axial local kepada y global dan arah transverse local kepada x global."); },
            function(P){ return bi("Column at B: m<sub>xx</sub> = 156, m<sub>yy</sub> = 140, m<sub>xθ</sub> = +22h, m<sub>θθ</sub> = 4h² (× ρAh/420). Beam at B: m<sub>xx</sub> = 140, m<sub>yy</sub> = 156, m<sub>yθ</sub> = 22s, m<sub>θθ</sub> = 4s² (× ρAs/420). Add.", "Tiang pada B: m<sub>xx</sub> = 156, m<sub>yy</sub> = 140, m<sub>xθ</sub> = +22h, m<sub>θθ</sub> = 4h² (× ρAh/420). Beam pada B: m<sub>xx</sub> = 140, m<sub>yy</sub> = 156, m<sub>yθ</sub> = 22s, m<sub>θθ</sub> = 4s² (× ρAs/420). Jumlahkan."); }],
    solution: function(P){ var a=P.rA*P.h/420, b=P.rA*P.s/420;
      return "<h5>"+bi("Solution with these numbers","Penyelesaian dengan nombor ini")+"</h5><p class=\"num\">ρAh/420 = "+fmt(a,6)+", ρAs/420 = "+fmt(b,6)+" t<br>M<sub>xx</sub> = 156 × "+fmt(a,6)+" + 140 × "+fmt(b,6)+" = "+fmt(156*a+140*b,5)+" t<br>M<sub>yy</sub> = 140 × "+fmt(a,6)+" + 156 × "+fmt(b,6)+" = "+fmt(140*a+156*b,5)+" t<br>M<sub>xθ</sub> = 22 × "+P.h+" × "+fmt(a,6)+" = "+fmt(22*P.h*a,5)+" t m "+bi("(the beam adds nothing to xθ)","(beam tidak menambah apa-apa kepada xθ)")+"<br>M<sub>θθ</sub> = 4 × "+P.h+"² × "+fmt(a,6)+" + 4 × "+P.s+"² × "+fmt(b,6)+" = "+fmt(4*P.h*P.h*a+4*P.s*P.s*b,5)+" t m²</p>"; }
  });
  EX.ready();
})();
"""

CALC = [
    ("b1", ("Entries of the beam mass matrix", "Entri mass matrix beam"), 3),
    ("b2", ("A fixed–free bar of two elements, by hand", "Bar fixed–free dua element, secara tangan"), 4),
    ("b3", ("A fixed–fixed floor beam and a machine", "Floor beam fixed–fixed dan sebuah mesin"), 4),
    ("b4", ("Assembling [M] at a frame joint", "Meng-assemble [M] pada joint frame"), 4),
]

LAB_TASKS = [
    ("m24", ("Tab 1: Press m<sub>24</sub>, or click the entry in row 2, column 4 of the beam’s [m]. What is ρA∫N<sub>2</sub>N<sub>4</sub> dx for L = 2 m and ρA = 3.04? Then choose ‘as printed (5.49)’: what goes wrong?",
             "Tab 1: Tekan m<sub>24</sub>, atau klik entri pada baris 2, lajur 4 dalam [m] beam. Berapakah ρA∫N<sub>2</sub>N<sub>4</sub> dx bagi L = 2 m dan ρA = 3.04? Kemudian pilih ‘as printed (5.49)’: apa yang tidak kena?"),
            ("detected when the entry m<sub>24</sub> (or m<sub>42</sub>) of the beam [m] is selected", "dikesan apabila entri m<sub>24</sub> (atau m<sub>42</sub>) dalam [m] beam dipilih")),
    ("we51", ("Tab 2: Press Worked Example 5.1 (cantilever, two elements). Read λ<sub>1</sub> … λ<sub>4</sub> and ω<sub>1</sub> … ω<sub>4</sub> (5.61)–(5.62). How close are ω<sub>1</sub> and ω<sub>2</sub> to the exact values, and why are modes 3 and 4 so far off?",
              "Tab 2: Tekan Worked Example 5.1 (cantilever, dua element). Baca λ<sub>1</sub> … λ<sub>4</sub> dan ω<sub>1</sub> … ω<sub>4</sub> (5.61)–(5.62). Sejauh mana ω<sub>1</sub> dan ω<sub>2</sub> hampir dengan nilai tepat, dan mengapa mode 3 dan 4 begitu jauh?"),
             ("detected when the Worked Example 5.1 button is pressed", "dikesan apabila butang Worked Example 5.1 ditekan")),
    ("conv", ("Tab 3: With the cantilever of Worked Example 5.1, compare the table with Table 5.2. By what factor does the error of ω<sub>1</sub> fall each time the number of elements is doubled? Then switch the model to the bar, fixed–free with the same data: what is the factor there?",
              "Tab 3: Dengan cantilever dalam Worked Example 5.1, bandingkan jadual dengan Jadual 5.2. Dengan faktor berapakah ralat ω<sub>1</sub> jatuh setiap kali bilangan element digandakan? Kemudian tukar model kepada bar, fixed–free dengan data yang sama: berapakah faktornya di situ?"),
             ("detected when the tab has shown the cantilever of Worked Example 5.1 and the fixed–free bar with the same data and the consistent mass", "dikesan apabila tab itu telah menunjukkan cantilever dalam Worked Example 5.1 dan bar fixed–free dengan data yang sama dan consistent mass")),
    ("cook", ("Tab 4: Press Worked Example 5.3 and read f<sub>1</sub> … f<sub>5</sub> (5.106). Then cut each member into 8 elements (32 in all). Which frequencies change, and how do they compare with Cook et al. in Table 5.4?",
              "Tab 4: Tekan Worked Example 5.3 dan baca f<sub>1</sub> … f<sub>5</sub> (5.106). Kemudian potong setiap member kepada 8 element (32 kesemuanya). Frequency manakah yang berubah, dan bagaimana perbandingannya dengan Cook et al. dalam Jadual 5.4?"),
             ("detected when the frame of Worked Example 5.3 has been shown with 1 and with 8 elements per member", "dikesan apabila frame dalam Worked Example 5.3 telah ditunjukkan dengan 1 dan dengan 8 element bagi setiap member")),
]

GLOSSARY = [
    ("free vibration", "Motion of a structure with no load and no damping after it has been disturbed; governed by its stiffness and mass only.", "Gerakan struktur tanpa load dan tanpa damping selepas ia diganggu; ditentukan oleh stiffness dan jisimnya sahaja."),
    ("natural frequency ω, f", "A frequency at which a structure can vibrate freely: ω = √λ in rad/s, f = ω/2π in Hz.", "Frequency yang padanya struktur boleh bergetar secara bebas: ω = √λ dalam rad/s, f = ω/2π dalam Hz."),
    ("fundamental frequency", "The lowest natural frequency, ω<sub>1</sub>; the one most often checked against resonance.", "Natural frequency terendah, ω<sub>1</sub>; yang paling kerap disemak terhadap resonance."),
    ("period T", "The time of one cycle, T = 1/f = 2π/ω.", "Masa bagi satu kitaran, T = 1/f = 2π/ω."),
    ("mode shape", "The pattern {D} in which every dof moves in step at one natural frequency; defined up to a factor.", "Corak {D} yang padanya setiap dof bergerak serentak pada satu natural frequency; saiznya boleh didarab dengan sebarang faktor."),
    ("resonance", "Large deformation caused by a load, possibly small, that varies at a rate close to a natural frequency.", "Deformation besar yang disebabkan oleh load, mungkin kecil, yang berubah pada kadar hampir dengan natural frequency."),
    ("d’Alembert’s principle", "Newton’s law written as equilibrium by adding the inertia force −(mass × acceleration).", "Hukum Newton yang ditulis sebagai equilibrium dengan menambah inertia force −(jisim × pecutan)."),
    ("inertia force ρA ü, ρA ẅ", "Force per unit length that resists the acceleration of a vibrating member; ρA is the mass per length.", "Force per unit panjang yang menentang pecutan member yang bergetar; ρA ialah jisim per panjang."),
    ("equation of motion", "The PDE in x and t of a vibrating member: EA ∂²u/∂x² − ρA ∂²u/∂t² = −q (5.10), EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q (5.36).", "PDE dalam x dan t bagi member yang bergetar: EA ∂²u/∂x² − ρA ∂²u/∂t² = −q (5.10), EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q (5.36)."),
    ("consistent (equivalent) mass matrix", "m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx, with the same shape functions as [k]; bar (5.23), beam (5.49), beam-column (5.90).", "m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx, dengan shape function yang sama seperti [k]; bar (5.23), beam (5.49), beam-column (5.90)."),
    ("lumped mass matrix", "A diagonal [m] with the mass shared between the nodes; simpler, not used in the text; gives frequencies below the exact ones for the bar.", "[m] pepenjuru dengan jisim dibahagikan antara node; lebih mudah, tidak digunakan dalam teks; memberi frequency di bawah nilai tepat bagi bar."),
    ("harmonic motion", "{d} = {d̂} sin ωt: every dof moves as a sine wave with amplitude d̂<sub>j</sub> and one frequency ω (5.24), (5.50).", "{d} = {d̂} sin ωt: setiap dof bergerak sebagai gelombang sine dengan amplitud d̂<sub>j</sub> dan satu frequency ω (5.24), (5.50)."),
    ("([K] − λ[M]){D} = 0", "The free-vibration eigenproblem of the assembled, supported structure, λ = ω² (5.54).", "Eigenproblem free vibration bagi struktur yang di-assemble dan disokong, λ = ω² (5.54)."),
    ("mass normalisation", "Scaling a mode so that {D}<sup>T</sup>[M]{D} = 1, as eig([K],[M]) returns it.", "Menskalakan mode supaya {D}<sup>T</sup>[M]{D} = 1, seperti yang dipulangkan oleh eig([K],[M])."),
    ("orthogonality of modes", "{D}<sub>i</sub><sup>T</sup>[M]{D}<sub>j</sub> = 0 and {D}<sub>i</sub><sup>T</sup>[K]{D}<sub>j</sub> = 0 for i ≠ j.", "{D}<sub>i</sub><sup>T</sup>[M]{D}<sub>j</sub> = 0 dan {D}<sub>i</sub><sup>T</sup>[K]{D}<sub>j</sub> = 0 bagi i ≠ j."),
    ("axial wave speed c", "c = √(E/ρ); the fixed–free bar has ω<sub>n</sub> = (2n − 1)πc/2L.", "c = √(E/ρ); bar fixed–free mempunyai ω<sub>n</sub> = (2n − 1)πc/2L."),
    ("β<sub>n</sub>L", "Roots of a beam’s characteristic equation (cantilever: cos βL cosh βL = −1); ω<sub>n</sub> = (β<sub>n</sub>L)²√(EI/ρAL⁴).", "Punca characteristic equation beam (cantilever: cos βL cosh βL = −1); ω<sub>n</sub> = (β<sub>n</sub>L)²√(EI/ρAL⁴)."),
    ("upper bound (from above)", "With the consistent mass, the FE frequencies are never below the exact ones and converge to them from above.", "Dengan consistent mass, frequency FE tidak pernah di bawah nilai tepat dan converge kepadanya dari atas."),
    ("rate of convergence", "Error ∝ h⁴ for Hermite beam elements (÷16 per halving), ∝ h² for linear bar elements (÷4).", "Ralat ∝ h⁴ bagi Hermite beam element (÷16 setiap kali dibahagi dua), ∝ h² bagi linear bar element (÷4)."),
    ("sway mode", "A frame mode in which the beam level moves sideways, resisted only by the bending of the columns (mode 1 of Worked Example 5.3).", "Mode frame yang padanya aras beam bergerak ke tepi, ditentang hanya oleh lenturan tiang (mode 1 dalam Worked Example 5.3)."),
    ("eig([K],[M])", "MATLAB call that solves [K]{D} = λ[M]{D}; the course code uses numpy for the same.", "Arahan MATLAB yang menyelesaikan [K]{D} = λ[M]{D}; kod kursus menggunakan numpy untuk perkara yang sama."),
]


def short_notes(A):
    return (
        "<h3>§1 " + B("Free vibration", "Free vibration") + "</h3>" + A.eq("v_sdof", None, 0.4) + A.eq("v_units", None, 0.4)
        + LI([("([K] − λ[M]){D} = 0, λ = ω²; the text’s (5.1) has [B] = −[M]. Resonance: a load varying near ω.", "([K] − λ[M]){D} = 0, λ = ω²; (5.1) dalam teks mempunyai [B] = −[M]. Resonance: load yang berubah hampir dengan ω.")])
        + "<h3>§2 " + B("Equations of motion", "Equation of motion") + "</h3>" + A.eq("v_bar_pde", "(5.10)", 0.5) + A.eq("v_beam_pde", "(5.36)", 0.45)
        + LI([("Exact: fixed–free bar ω<sub>n</sub> = (2n − 1)πc/2L, c = √(E/ρ); beam (β<sub>n</sub>L)²√(EI/ρAL⁴), cantilever β<sub>n</sub>L = 1.8751, 4.6941, 7.8548.", "Tepat: bar fixed–free ω<sub>n</sub> = (2n − 1)πc/2L, c = √(E/ρ); beam (β<sub>n</sub>L)²√(EI/ρAL⁴), cantilever β<sub>n</sub>L = 1.8751, 4.6941, 7.8548.")])
        + "<h3>§3 [m]</h3>" + A.eq("v_mbar", "(5.23)", 0.45) + A.eq("v_mbeam", "(5.49)", 0.42)
        + LI([("m<sub>24</sub> = −3L²ρAL/420 ((5.49) prints −13L²). Checks: symmetric, rigid translation gives ρAL.", "m<sub>24</sub> = −3L²ρAL/420 ((5.49) mencetak −13L²). Semakan: simetri, translation rigid memberi ρAL.")])
        + "<h3>§4 " + B("Eigenproblem", "Eigenproblem") + "</h3>" + A.eq("v_eig", None, 0.42)
        + LI([("Fixed–free bar: 1 element √3 c/L (+10.3%); 2 elements 7μ² − 10μ + 1 = 0, μ = λρL<sub>e</sub>²/6E (+2.59%, +19.5%).", "Bar fixed–free: 1 element √3 c/L (+10.3%); 2 element 7μ² − 10μ + 1 = 0, μ = λρL<sub>e</sub>²/6E (+2.59%, +19.5%).")])
        + "<h3>§5 Worked Example 5.1</h3>"
        + P("EI = 26 666.7 kN m², ρA = 3.04, L = 4 m, 2 elements, D<sub>1</sub> = D<sub>2</sub> = 0 → ω = 20.59, 130.08, 439.94, 1276.91 rad/s; exact 20.58, 128.98 (not 128.96), 361.15, 707.72. Error ÷16 per halving (beam), ÷4 (bar); from above.",
            "EI = 26 666.7 kN m², ρA = 3.04, L = 4 m, 2 element, D<sub>1</sub> = D<sub>2</sub> = 0 → ω = 20.59, 130.08, 439.94, 1276.91 rad/s; tepat 20.58, 128.98 (bukan 128.96), 361.15, 707.72. Ralat ÷16 setiap kali dibahagi dua (beam), ÷4 (bar); dari atas.")
        + "<h3>§6 " + B("Frame", "Frame") + "</h3>" + A.eq("v_mframe", "(5.90)", 0.4)
        + LI([("[m] = [T]<sup>T</sup>[m′][T]. Worked Example 5.3: f = 3.31, 35.25, 71.76, 139.69, 260.85 Hz (4 el.); 32 el.: 3.31, 35.07, 70.96, 123.52, 228.39 Hz. (5.97) k′<sub>44</sub> = 2000.", "[m] = [T]<sup>T</sup>[m′][T]. Worked Example 5.3: f = 3.31, 35.25, 71.76, 139.69, 260.85 Hz (4 el.); 32 el.: 3.31, 35.07, 70.96, 123.52, 228.39 Hz. (5.97) k′<sub>44</sub> = 2000.")])
    )


EXAMPLES_INTRO = (
    '<div class="card" style="margin-bottom:18px"><h2 style="font-size:18px;margin:0 0 6px">' + B("How this topic is examined", "Bagaimana topik ini diuji") + '</h2>'
    + P("Model answers in the form the examiner expects: physical picture, plan, numbered steps with every substitution written out, checks, a boxed answer and an interpretation. "
        "The marks shown are a suggested scheme for a 20-mark question; the examiner’s own scheme may differ.",
        "Jawapan model dalam bentuk yang pemeriksa jangkakan: gambaran fizikal, pelan, langkah bernombor dengan setiap penggantian ditulis, semakan, jawapan berkotak dan tafsiran. "
        "Markah yang ditunjukkan ialah skema cadangan untuk soalan 20 markah; skema pemeriksa sendiri mungkin berbeza.", "lead")
    + '<div class="tbl"><table class="howex"><tr><th>' + B("Question type", "Jenis soalan") + '</th><th>' + B("Given and wanted", "Diberi dan dikehendaki") + '</th><th>' + B("Plan and the usual trap", "Pelan dan perangkap biasa") + '</th></tr>'
    + '<tr><td>' + B("Derive", "Terbitkan") + '</td><td>' + B("The bar or beam equation of motion, or the statement ([k] − λ[m]){d} = 0; an entry of [m] by integration.", "Equation of motion bar atau beam, atau pernyataan ([k] − λ[m]){d} = 0; satu entri [m] melalui integration.") + '</td><td>' + B("Slice with the inertia force, Galerkin, N<sub>j</sub> out of the time derivative, {d} = {d̂} sin ωt. Trap: the inertia force in the same direction as the load, or the −13L² of (5.49).", "Hirisan dengan inertia force, Galerkin, N<sub>j</sub> dikeluarkan daripada derivative masa, {d} = {d̂} sin ωt. Perangkap: inertia force searah dengan load, atau −13L² dalam (5.49).") + '</td></tr>'
    + '<tr><td>' + B("A small eigenproblem by hand", "Eigenproblem kecil secara tangan") + '</td><td>' + B("One or two elements of a bar or beam; wanted: ω, f and the modes, compared with the exact values.", "Satu atau dua element bar atau beam; dikehendaki: ω, f dan mode, dibandingkan dengan nilai tepat.") + '</td><td>' + B("Strike the held dofs, write the determinant, solve for λ, take √λ, back-substitute with one dof = 1. Trap: λ read as ω, or f = ω instead of ω/2π.", "Buang dof yang ditahan, tulis determinant, selesaikan untuk λ, ambil √λ, gantikan semula dengan satu dof = 1. Perangkap: λ dibaca sebagai ω, atau f = ω dan bukan ω/2π.") + '</td></tr>'
    + '<tr><td>' + B("Assemble and interpret", "Assemble dan tafsir") + '</td><td>' + B("A beam or frame with computer output (Worked Examples 5.1, 5.3; Exercise 5.3); wanted: [K], [M], the reduced problem, comments on the modes and the mesh.", "Beam atau frame dengan output komputer (Worked Example 5.1, 5.3; Exercise 5.3); dikehendaki: [K], [M], reduced problem, ulasan tentang mode dan mesh.") + '</td><td>' + B("Assemble by global dof numbers, [T]<sup>T</sup>[m′][T] for inclined members, check symmetry and total mass, judge the frequencies (from above, h⁴). Trap: a lumped [m] mixed with a consistent one.", "Assemble mengikut nombor dof global, [T]<sup>T</sup>[m′][T] bagi member condong, semak simetri dan jumlah jisim, nilai frequency (dari atas, h⁴). Perangkap: [m] lumped bercampur dengan yang consistent.") + '</td></tr></table></div>'
    + P("Units: with E in kN m<sup>−2</sup> and lengths in m, mass is in t (ρ in t m<sup>−3</sup>, ρA in t m<sup>−1</sup>), and λ comes out in s<sup>−2</sup>; N, kg and m work equally well. Worked Example 5.1 keeps the text’s ρ = 76.",
        "Unit: dengan E dalam kN m<sup>−2</sup> dan panjang dalam m, jisim adalah dalam t (ρ dalam t m<sup>−3</sup>, ρA dalam t m<sup>−1</sup>), dan λ keluar dalam s<sup>−2</sup>; N, kg dan m juga sama baik. Worked Example 5.1 mengekalkan ρ = 76 dalam teks.", "lead")
    + '</div>')


def examples(A):
    X = []
    # ---- Example 1: Worked Example 5.1 in exam form ----
    head = ('<div class="xhead"><h2>' + B("Example 1 · Worked Example 5.1: the natural frequencies of a cantilever", "Contoh 1 · Worked Example 5.1: natural frequency bagi cantilever") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> element matrices, assembly, reduced problem, frequencies, comparison with exact</span><span><b>' + B("Units", "Unit") + '</b> kN, m, t</span><span><b>' + B("Source", "Sumber") + '</b> text §5.4.4, Worked Example 5.1</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel cantilever 4 m long with a 0.2 m square section (E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², ρ = 76 as in the text) is modelled with two beam elements of 2 m (Fig. 5.3). '
         '(a) Evaluate the element stiffness and consistent mass matrices and assemble [K] and [M]. (b) Impose the clamp and write the reduced eigenproblem. (c) A computer gives λ = 424.01, 16 920.0, 193 551 and 1 630 489 s<sup>−2</sup>, '
         'and mode 1 with the tip = 1 as {0.3395, 0.2908, 1, 0.3441}; find ω and f, and check λ<sub>1</sub> with one row. (d) Compare with the exact frequencies and comment.</div>')
    body = (head + q + A.fig("fig_we51", "The cantilever of Example 1 (text Fig. 5.3).", "Cantilever bagi Contoh 1 (teks Rajah 5.3).", 460)
            + PIC("The clamp holds the deflection and the rotation at node 1, so four dofs remain: w and θ at mid-length and at the tip. Four dofs give four natural frequencies and four modes. The first, a single bow, should be very close to the exact (1.8751)²√(EI/ρAL⁴) and a little above it; the higher ones need more elements.",
                  "Clamp menahan deflection dan rotation pada node 1, jadi empat dof tinggal: w dan θ di tengah panjang dan di hujung. Empat dof memberi empat natural frequency dan empat mode. Yang pertama, satu lengkungan, sepatutnya sangat hampir dengan (1.8751)²√(EI/ρAL⁴) yang tepat dan sedikit di atasnya; yang lebih tinggi memerlukan lebih banyak element.")
            + PLAN("I = 0.2⁴/12, ρA = 3.04 → [k], [m] with L<sub>e</sub> = 2 → assemble (dofs 1–4, 3–6) → strike D<sub>1</sub>, D<sub>2</sub> → ω = √λ, f = ω/2π → row check → exact (β<sub>n</sub>L)² → errors.")
            + XSTEP(1, "(a) Data and element matrices", "(a) Data dan matrix element", 4, A.eq("v_we_data") + A.eq("x1_k") + A.eq("v_we_k", "(5.55)") + A.eq("x1_m") + A.eq("x1_mm", "(5.56)"))
            + XSTEP(2, "(a) Assembly", "(a) Assembly", 4, P("Element 1 occupies D<sub>1</sub>–D<sub>4</sub>, element 2 D<sub>3</sub>–D<sub>6</sub>; node 2 receives both:", "Element 1 menduduki D<sub>1</sub>–D<sub>4</sub>, element 2 D<sub>3</sub>–D<sub>6</sub>; node 2 menerima kedua-duanya:") + A.eq("v_we_K", "(5.57)") + A.eq("v_we_M", "(5.58)")
                    + CHK(B("[M] is symmetric, and its w entries (rows and columns 1, 3, 5) add up to 12.16 t = ρAL = 3.04 × 4.", "[M] adalah symmetric, dan entry w-nya (baris dan lajur 1, 3, 5) berjumlah 12.16 t = ρAL = 3.04 × 4.")))
            + XSTEP(3, "(b) The clamp and the reduced eigenproblem", "(b) Clamp dan reduced eigenproblem", 3, P("D<sub>1</sub> = D<sub>2</sub> = 0: strike rows and columns 1 and 2 of [K] and [M]:", "D<sub>1</sub> = D<sub>2</sub> = 0: buang baris dan lajur 1 dan 2 daripada [K] dan [M]:") + A.eq("v_we_redK", "(5.60)") + A.eq("v_we_redM"))
            + XSTEP(4, "(c) Frequencies, and a row check", "(c) Frequency, dan semakan satu baris", 5, A.eq("v_we_lam", "(5.61)–(5.62)") + A.eq("x1_row")
                    + CHK(B("the other rows give the same λ to the rounding of the printed matrices; and every ω is the square root of λ, not λ itself.", "baris lain memberi λ yang sama hingga pembundaran matrix yang dicetak; dan setiap ω ialah punca kuasa dua λ, bukan λ itu sendiri.")))
            + XSTEP(5, "(d) The exact frequencies and the errors", "(d) Frequency tepat dan ralatnya", 4, A.eq("v_we_exact") + A.eq("v_we_err")
                    + ANS("ω = 20.59, 130.08, 439.94, 1276.91 rad/s (f = 3.277, 20.70, 70.02, 203.23 Hz); against the exact 20.58, 128.98, 361.15, 707.72 rad/s: +0.048%, +0.85%, +21.8%, +80.4%."))
            + INTERP("Two elements are enough for the first two modes and useless for the last two, and every value lies above the exact one, as an assumed shape must give. The fundamental period is T = 1/3.277 = 0.305 s. "
                     "A designer would check the fundamental frequency against the frequencies of the loads the cantilever will carry; for that purpose two elements are adequate, while a study of the higher modes needs eight elements or more (Table 5.2: the 2nd mode is 128.99 rad/s with eight).",
                     "Dua element cukup untuk dua mode pertama dan tidak berguna untuk dua yang terakhir, dan setiap nilai berada di atas nilai tepat, seperti yang mesti diberi oleh bentuk andaian. Tempoh asasnya T = 1/3.277 = 0.305 s. "
                     "Jurutera reka bentuk akan menyemak fundamental frequency berbanding frequency load yang akan dibawa oleh cantilever; untuk tujuan itu dua element sudah memadai, manakala kajian mode yang lebih tinggi memerlukan lapan element atau lebih (Jadual 5.2: mode ke-2 ialah 128.99 rad/s dengan lapan).")
            + SCHEME([("I, ρA and [k], [m] of one element with numbers", "I, ρA dan [k], [m] satu element dengan nombor", 4), ("[K] and [M] assembled, with the node-2 sums and the mass check", "[K] dan [M] di-assemble, dengan jumlah node 2 dan semakan jisim", 4),
                      ("Held dofs and the reduced problem", "Dof yang ditahan dan reduced problem", 3), ("ω = √λ, f = ω/2π, the row check", "ω = √λ, f = ω/2π, semakan baris", 5), ("Exact values, errors and comment", "Nilai tepat, ralat dan ulasan", 4)], 20))
    X.append(("y1", "Worked Example 5.1 in exam form", "Worked Example 5.1 dalam bentuk peperiksaan", body))

    # ---- Example 2: a fixed-fixed floor beam and a machine ----
    head = ('<div class="xhead"><h2>' + B("Example 2 · A floor beam under a pump: two elements by hand and a resonance check", "Contoh 2 · Floor beam di bawah pam: dua element secara tangan dan semakan resonance") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> reduce by hand, diagonal eigenproblem, exact values, resonance, mesh</span><span><b>' + B("Units", "Unit") + '</b> kN, m, t</span><span><b>' + B("Source", "Sumber") + '</b> text §5.4, in the style of Exercise 5.2(iii), new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel floor beam 8 m long is built into stiff walls at both ends. E = 200 × 10<sup>6</sup> kN m<sup>−2</sup> and I = 3.0 × 10<sup>−4</sup> m⁴; with its share of the slab it has a mass of 0.6 t per metre. '
         'A pump at mid-span runs at 1000 rpm. Using TWO beam elements, (a) state the free dofs and form the reduced [K] and [M]; (b) find the two natural frequencies and their modes; (c) compare with the exact frequencies; (d) comment on resonance, given that 4 and 8 elements give f<sub>1</sub> = 17.62 and 17.60 Hz.</div>')
    body = (head + q + A.fig("fig_x2", "The floor beam of Example 2 and its two modes by two elements, with the exact modes as dots.", "Floor beam bagi Contoh 2 dan dua mode-nya dengan dua element, dengan mode tepat sebagai titik.", 660)
            + PIC("Both ends are fixed, so only the middle node moves: a deflection w<sub>2</sub> and a rotation θ<sub>2</sub>. By symmetry the first belongs to a symmetric mode and the second to an antisymmetric one, so the two cannot couple and both matrices must come out diagonal. The pump drives the beam at 1000/60 = 16.7 Hz; if f<sub>1</sub> is close to that, the floor will shake.",
                  "Kedua-dua hujung fixed, jadi hanya node tengah yang bergerak: deflection w<sub>2</sub> dan rotation θ<sub>2</sub>. Dengan simetri, yang pertama tergolong dalam mode simetri dan yang kedua dalam mode antisimetri, jadi kedua-duanya tidak boleh berganding dan kedua-dua matrix mesti pepenjuru. Pam menggerakkan beam pada 1000/60 = 16.7 Hz; jika f<sub>1</sub> hampir dengan nilai itu, lantai akan bergegar.")
            + PLAN("Strike D<sub>1</sub>, D<sub>2</sub>, D<sub>5</sub>, D<sub>6</sub> → node-2 sums of [k] and [m] → diagonal 2 × 2 → λ = K<sub>ii</sub>/M<sub>ii</sub> → ω, f → exact (β<sub>n</sub>L)² → f<sub>machine</sub>/f<sub>1</sub> → mesh.")
            + XSTEP(1, "(a) Data and dofs", "(a) Data dan dof", 3, A.eq("x2_data") + P("Node 1 holds D<sub>1</sub>, D<sub>2</sub>, node 3 holds D<sub>5</sub>, D<sub>6</sub>; the free dofs are D<sub>3</sub> = w<sub>2</sub> and D<sub>4</sub> = θ<sub>2</sub>, the last two of element 1 and the first two of element 2.",
                                                                                     "Node 1 menahan D<sub>1</sub>, D<sub>2</sub>, node 3 menahan D<sub>5</sub>, D<sub>6</sub>; dof bebas ialah D<sub>3</sub> = w<sub>2</sub> dan D<sub>4</sub> = θ<sub>2</sub>, iaitu dua yang terakhir bagi element 1 dan dua yang pertama bagi element 2."))
            + XSTEP(2, "(a) The reduced matrices", "(a) Reduced matrix", 5, A.eq("x2_red")
                    + CHK(B("the off-diagonal terms cancel, as the symmetry argument predicted: the −6EI/L<sub>e</sub>² and −22L<sub>e</sub> of element 1 meet the +6EI/L<sub>e</sub>² and +22L<sub>e</sub> of element 2.", "term off-diagonal saling membatalkan, seperti yang diramalkan oleh hujah symmetry: −6EI/L<sub>e</sub>² dan −22L<sub>e</sub> daripada element 1 bertemu +6EI/L<sub>e</sub>² dan +22L<sub>e</sub> daripada element 2.")))
            + XSTEP(3, "(b) Frequencies and modes", "(b) Frequency dan mode", 4, A.eq("x2_lam") + A.eq("x2_closed"))
            + XSTEP(4, "(c) The exact frequencies", "(c) Frequency tepat", 4, A.eq("x2_exact"))
            + XSTEP(5, "(d) Resonance and the mesh", "(d) Resonance dan mesh", 4, A.eq("x2_res") + A.eq("x2_mesh")
                    + ANS("f<sub>1</sub> = 17.88 Hz by two elements (exact 17.59 Hz, +1.62%), symmetric; f<sub>2</sub> = 64.47 Hz (exact 48.50 Hz, +32.9%), antisymmetric. The pump at 16.67 Hz runs at 0.95 f<sub>1</sub>: too close."))
            + INTERP("The fundamental frequency is well predicted by two elements, because one cubic per half-span follows the symmetric bow closely; the second mode needs a cubic to bend twice in each half, so it is 33% high and needs four elements. "
                     "The pump’s speed is within 5% of f<sub>1</sub>, so the beam would be driven near resonance and the floor would shake. Since f ∝ √(EI/ρA), the fix is to move f<sub>1</sub> well away: a stiffer section raises it (doubling I raises f<sub>1</sub> by √2 to 24.9 Hz), or the pump can be mounted on soft isolators so that little of its force reaches the beam.",
                     "Fundamental frequency diramal dengan baik oleh dua element, kerana satu cubic bagi setiap separuh rentang mengikut lengkungan simetri dengan rapat; mode kedua memerlukan cubic melentur dua kali dalam setiap separuh, jadi ia 33% terlalu tinggi dan memerlukan empat element. "
                     "Kelajuan pam berada dalam lingkungan 5% daripada f<sub>1</sub>, jadi beam akan digerakkan hampir dengan resonance dan lantai akan bergegar. Oleh kerana f ∝ √(EI/ρA), penyelesaiannya ialah menjauhkan f<sub>1</sub>: keratan yang lebih kaku menaikkannya (menggandakan I menaikkan f<sub>1</sub> sebanyak √2 kepada 24.9 Hz), atau pam boleh dipasang pada isolator lembut supaya sedikit sahaja force-nya sampai kepada beam.")
            + SCHEME([("Held and free dofs", "Dof yang ditahan dan bebas", 3), ("K<sub>33</sub>, K<sub>44</sub>, M<sub>33</sub>, M<sub>44</sub> with the cancelling terms", "K<sub>33</sub>, K<sub>44</sub>, M<sub>33</sub>, M<sub>44</sub> dengan term yang terbatal", 5),
                      ("λ, ω, f and the two modes", "λ, ω, f dan dua mode", 4), ("Exact values and errors", "Nilai tepat dan ralat", 4), ("Resonance ratio, mesh comment, a remedy", "Nisbah resonance, ulasan mesh, satu penyelesaian", 4)], 20))
    X.append(("y2", "A floor beam and a pump", "Floor beam dan pam", body))

    # ---- Example 3: an L-frame fixed at both ends ----
    head = ('<div class="xhead"><h2>' + B("Example 3 · An L-frame fixed at both ends: [K] and [M] at the joint, and what the frequencies say", "Contoh 3 · L-frame fixed pada kedua-dua hujung: [K] dan [M] pada joint, dan apa yang diberitahu oleh frequency") + '</h2>'
            '<div class="xmeta"><span><b>' + B("Exam type", "Jenis soalan") + '</b> transform and assemble at a joint, interpret computer output, a one-dof check, mesh</span><span><b>' + B("Units", "Unit") + '</b> kN, m, t</span><span><b>' + B("Source", "Sumber") + '</b> text §5.6, in the style of Exercise 5.3, new data</span><span><b>20 ' + B("marks", "markah") + '</b></span></div></div>')
    q = ('<div class="xq"><span class="qlabel">' + B("Question", "Soalan") + '</span>A steel column AB (4 m, base A) and a beam BC (6 m) meet rigidly at B; A and C are fixed. Both have A = 0.01 m², I = 2.0 × 10<sup>−4</sup> m⁴, E = 200 × 10<sup>6</sup> kN m<sup>−2</sup> and ρ = 7.85 t m<sup>−3</sup>. '
         'With ONE element per member, (a) write the global stiffness and mass matrices of each member at B; (b) assemble the 3 × 3 [K] and [M] of the free dofs; (c) a computer gives the frequencies and modes in the table of Step 5: describe the modes and check ω<sub>1</sub> with a one-dof estimate; '
         '(d) with 2, 4, 8 and 16 elements per member f<sub>1</sub> becomes 58.15, 57.52, 57.47 and 57.47 Hz: comment.</div>')
    body = (head + q + A.fig("fig_x3", "The L-frame of Example 3 and its first mode with one and with sixteen elements per member.", "L-frame bagi Contoh 3 dan mode pertamanya dengan satu dan dengan enam belas element bagi setiap member.", 660)
            + PIC("Both ends are fixed, so only joint B moves: two translations and a rotation. The beam, axially very stiff, stops B from moving sideways, and the column, axially stiff, stops it moving down; the rotation of B, resisted only by bending, should be the softest dof, and so the first mode. "
                  "With one element per member the members themselves cannot bend in their own modes, so expect the frequencies to be well above the converged ones.",
                  "Kedua-dua hujung fixed, jadi hanya joint B yang bergerak: dua translation dan satu rotation. Beam, yang sangat kaku secara axial, menghalang B daripada bergerak ke tepi, dan tiang, yang kaku secara axial, menghalangnya bergerak ke bawah; rotation B, yang ditentang hanya oleh lenturan, sepatutnya dof yang paling lembut, dan oleh itu mode pertama. "
                  "Dengan satu element bagi setiap member, member itu sendiri tidak dapat melentur dalam mode-nya sendiri, jadi jangkakan frequency jauh di atas nilai yang telah converge.")
            + PLAN("Column β = 90°: local axial → global y → [k], [m] at its node j = B; beam β = 0: no transformation, node i = B → add → 3 × 3 → read the modes → ω ≈ √(K<sub>66</sub>/M<sub>66</sub>) → mesh and member bounds.")
            + XSTEP(1, "(a) Data and dofs", "(a) Data dan dof", 2, A.eq("x3_data"))
            + XSTEP(2, "(a) The column at B", "(a) Tiang pada B", 5, P("With c = 0, s = 1 the node block of [T] sends the local transverse direction to −x and the axial one to y. The entries of [T]<sup>T</sup>[k′][T] and [T]<sup>T</sup>[m′][T] at the column’s top node are", "Dengan c = 0, s = 1 blok node bagi [T] menghantar arah transverse local ke −x dan arah axial ke y. Entri [T]<sup>T</sup>[k′][T] dan [T]<sup>T</sup>[m′][T] pada node atas tiang ialah")
                    + A.eq("x3_colk") + A.eq("x3_colm")
                    + P("The coupling k<sub>xθ</sub> = +6EI/L² and m<sub>xθ</sub> = +22L·ρAL/420 change sign from the local −6EI/L² and −22L: the local v′ is −x here, as in (5.99) and (5.100).", "Gandingan k<sub>xθ</sub> = +6EI/L² dan m<sub>xθ</sub> = +22L·ρAL/420 bertukar tanda daripada −6EI/L² dan −22L local: v′ local ialah −x di sini, seperti dalam (5.99) dan (5.100)."))
            + XSTEP(3, "(a) The beam at B", "(a) Beam pada B", 3, A.eq("x3_beamk") + A.eq("x3_beamm"))
            + XSTEP(4, "(b) Assembly at B", "(b) Assembly pada B", 3, A.eq("x3_KM") + A.eq("x3_M")
                    + CHK(B("M<sub>44</sub> = 0.27363 = (156 × 4 + 140 × 6) × 0.0785/420 and M<sub>55</sub> = 0.27961: the translational masses at B carry the share of both members, as [T] keeps the total mass.", "M<sub>44</sub> = 0.27363 = (156 × 4 + 140 × 6) × 0.0785/420 dan M<sub>55</sub> = 0.27961: translational mass di B membawa bahagian kedua-dua member, kerana [T] mengekalkan jumlah mass.")))
            + XSTEP(5, "(c) The computer’s modes, and a one-dof check", "(c) Mode daripada komputer, dan semakan satu dof", 4, A.eq("x3_res")
                    + P("Mode 1 is almost a pure rotation of B (θ<sub>B</sub> = 1 against translations of 0.02 and 0.09); mode 2 is mainly the sideways translation, resisted by the beam’s axial stiffness; mode 3 mainly the vertical one, resisted by the column’s. A one-dof model of θ<sub>B</sub> alone gives",
                        "Mode 1 hampir rotation tulen bagi B (θ<sub>B</sub> = 1 berbanding translation 0.02 dan 0.09); mode 2 kebanyakannya translation ke tepi, ditentang oleh axial stiffness beam; mode 3 kebanyakannya translation menegak, ditentang oleh axial stiffness tiang. Model satu dof bagi θ<sub>B</sub> sahaja memberi")
                    + A.eq("x3_ray"))
            + XSTEP(6, "(d) The mesh", "(d) Mesh", 3, A.eq("x3_mesh") + A.eq("x3_bounds")
                    + ANS("One element per member: f = 87.40, 180.48, 289.24 Hz, mode 1 a rotation of B (ω<sub>1</sub> = 549.14 rad/s, one-dof estimate 564.3). Converged: f<sub>1</sub> = 57.47 Hz, so one element per member is 52% high."))
            + INTERP("The 3 × 3 model is correctly assembled but far too coarse: with one element per member the only dofs are at B, so the members cannot vibrate in their own bending modes. Refined, mode 1 becomes the beam BC bending in a single bow between C and an elastically restrained B: "
                     "its ω<sub>1</sub> = 361.1 rad/s lies between the 6 m beam fixed–pinned (305.7) and fixed–fixed (443.6), the column holding B partly against rotation. The one-dof check confirms the computer’s ω<sub>1</sub> for the given model, and the bound property shows it is an upper bound; it cannot reveal that the model itself is too coarse. Only the mesh study does.",
                     "Model 3 × 3 di-assemble dengan betul tetapi terlalu kasar: dengan satu element bagi setiap member, satu-satunya dof berada pada B, jadi member tidak dapat bergetar dalam bending mode-nya sendiri. Selepas diperhalusi, mode 1 menjadi beam BC melentur dalam satu lengkungan antara C dan B yang ditahan secara elastik: "
                     "ω<sub>1</sub> = 361.1 rad/s berada antara beam 6 m fixed–pinned (305.7) dan fixed–fixed (443.6), dengan tiang menahan sebahagian rotation B. Semakan satu dof mengesahkan ω<sub>1</sub> komputer bagi model yang diberi, dan sifat bound menunjukkan ia ialah upper bound; ia tidak dapat mendedahkan bahawa model itu sendiri terlalu kasar. Hanya kajian mesh yang dapat mendedahkannya.")
            + SCHEME([("Dofs at B", "Dof pada B", 2), ("Column at B through [T], with the sign of the coupling", "Tiang pada B melalui [T], dengan tanda gandingan", 5), ("Beam at B", "Beam pada B", 3),
                      ("3 × 3 [K] and [M] assembled", "[K] dan [M] 3 × 3 di-assemble", 3), ("Modes described, one-dof estimate", "Mode diterangkan, anggaran satu dof", 4), ("Mesh comment and the member bounds", "Ulasan mesh dan bound member", 3)], 20))
    X.append(("y3", "An L-frame fixed at both ends", "L-frame fixed pada kedua-dua hujung", body))
    return X


PYRUN = [
    ("Worked Example 5.1", "Worked Example 5.1",
     '''# Worked Example 5.1: cantilever, L = 4 m, ne equal elements.
# Change ne (try 1, 2, 4, 8) or the ends, then Run. Units kN, m, t (rho = 76 as printed).
from fe_vibration import beam_vibration, exact_beam, print_matrix, vec

E, I, A, rho, L = 200e6, 0.2**4 / 12, 0.04, 76.0, 4.0
ends = ("fixed", "free")          # each "fixed", "pinned" or "free"; node 1 first
ne = 2
res = beam_vibration(ne, E * I, rho * A, L, ends)
print("free dofs D" + ", D".join(str(i + 1) for i in res["free"]))
print_matrix(res["Kr"], 1e4, "[K] reduced", "{:8.3f}")
print_matrix(res["Mr"], 1.0, "[M] reduced", "{:8.4f}")
print("lambda =", vec(res["lam"], "{:.2f}"), "1/s^2")
print("omega  =", vec(res["omega"], "{:.4f}"), "rad/s")
print("f      =", vec(res["f"], "{:.4f}"), "Hz")
n_el = len(res["omega"]) - res["n_rigid"]          # elastic modes (rigid-body ones come first)
print("exact  =", vec(exact_beam(ends, E * I, rho * A, L, min(4, n_el)), "{:.4f}"), "rad/s")
for j in range(min(4, len(res["omega"]))):
    print(f"mode {j + 1} (mass-normalised):", vec(res["d"][:, j], "{:8.4f}"))
'''),
    ("Frame of Worked Example 5.3", "Frame dalam Worked Example 5.3",
     '''# Worked Example 5.3: the frame of Fig. 5.8 (3 m column, 2 m beam), units N, kg, m.
# Change nsub (elements per member: 1, 2, 4, 8), then Run.
from fe_vibration import frame_vibration, we53_model, vec

nsub = 1
for I in (8.33e-6, 0.1**4 / 12):            # the listing's I, and the I of Table 5.4
    fr = frame_vibration(**we53_model(I), nsub=nsub)
    print(f"I = {I:.4e}, {4 * nsub} elements")
    print("  omega =", vec(fr["omega"][:5], "{:.2f}"), "rad/s")
    print("  f     =", vec(fr["f"][:5], "{:.2f}"), "Hz")
print("mesh study, I = 0.1^4/12:")
for ns in (1, 2, 4, 8):
    f = frame_vibration(**we53_model(0.1**4 / 12), nsub=ns)["f"][:5]
    print(f"  {4 * ns:3d} elements:", vec(f, "{:8.2f}"), "Hz")
print("Cook et al. (Table 5.4): [3.32, 35.08, 70.78, 122.7, 226] Hz")
'''),
    ("Course example", "Contoh kursus", course_example("fe_vibration.py")),
]
