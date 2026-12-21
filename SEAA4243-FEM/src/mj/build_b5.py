"""Deck: Plane Truss and Frame, Part 2 (Week 5): the plane frame. Built locally; run python3 build_b5.py (after eqs_frame.py
and figs_frame.py). Follows the notes of content_p15.py: the same equations (eqs_frame/) and figures (figs_frame/); every
number on a slide comes from code/fe_frame.py through those files, and the activity answers in the speaker notes were
checked with fe_frame (k_local, q_uniform, k_global, T_matrix, solve_frame, end_actions, moment_extremes,
portal_pinned_exact)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b5"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_frame" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — Plane Truss and Frame (Part 2)", "SEAA 4243 · Plane Truss and Frame — Part 2", HERE / "eqs_frame", HERE / "figs_frame", eq_rep)
LABS["frame"] = (PAGES + "frame.html", "Frame Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — §4.3"
TIGHT = "20px 36px"   # panel padding for slides with several equation rows


def blanks(title, headers, size=26):
    """An empty answer grid for an activity slide: one header row and one blank row to fill in on paper."""
    w = [round(100 / len(headers))] * len(headers)
    return D.card(D.h3(title, 24, MUTED) + table(headers, [["&#160;"] * len(headers)], w, size), pad=20, gap=10, extra="width:100%")

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 5 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">Plane Truss and Frame<br>Part 2 of 2 · Frame</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">The beam-column element: bar and beam in one 6 × 6 matrix, the 6 × 6 transformation, a plane frame solved, and N, V, M back in the members</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Week 5, the second week of CLO2. The beam of Week 3 and the transformation of Week 4 are put together: a frame member bends like a beam and stretches like a bar. "
            "Three hours, five short activities and the QR Explorer, a break at about 1h25. Nothing new is derived from an ODE today; everything is assembled from pieces students already have.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last two weeks in one slide, the course map, today’s outcomes and the plan")

compare = table(["", "Beam (Week 3)", "Truss member (Week 4)", "Frame member (today)"],
                [["Carries", "V and M", "N only", "N, V and M"],
                 ["Dofs per node", "two: w, θ", "two: U<sub>x</sub>, U<sub>y</sub>", "three: D<sub>x</sub>, D<sub>y</sub>, θ"],
                 ["Element matrix", "(EI/L³)[12 6L …], 4 × 4", "[T]<sup>T</sup>[k′][T], 4 × 4", "[T]<sup>T</sup>[k′][T], 6 × 6"],
                 ["Loads", "q(x) along it, nodal P and M", "at the joints only", "along the members and at the joints"]], [20, 25, 27, 28], size=24)
D.content("recap", "Recap · Weeks 3 and 4", "The beam bent; the truss member turned. Today a member does both",
          compare
          + row(callout("Same pipeline as Week 4: element matrices, [T], assemble, strike the supports, solve, back to the members.", "why", 26),
                callout("New today: three dofs per node, a 6 × 6 [T], loads along the members, and N, V, M in every member.", "ok", 26), gap=24, align="stretch")
          + D.eqpanel("d_pipeline", maxw=1500, bg=WHITE, pad=TIGHT),
          notes="Two minutes. Ask: what was the beam's [k]? ((EI/L^3)[12 6L -12 6L; ...], 4 x 4.) What was the truss [T]? ([c s 0 0; 0 0 c s].) "
                "Today's element is the bar of Week 2 and the beam of Week 3 side by side, turned by a [T] that is the truss rotation with a 1 added for the rotation dof. "
                "The pipeline at the bottom is today's plan: block 1 [k'] and {q'}; block 2 [T]; block 3 assembly, supports and Worked Example 4.2; block 4 back to N, V, M and two classical checks.")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", True), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 5: the bar and the beam become one element, turned to any angle",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("The bar and the beam from their ODEs; today both are reused unchanged.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24) + D.p("Today: the plane frame, the element every later week builds on.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · Assignment 2 (Week 4, due soon) · <b>Assignment 3 (released next week)</b> · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute. Week 4 turned the bar; today the beam joins it. Week 6 (buckling) adds a geometric stiffness to this same element, and Week 7 (vibration) a mass matrix. "
                "So the frame element of today is the element of the rest of CLO2. Remind students about Assignment 2 and that Assignment 3 comes next week.")

outs = ["Form the 6 × 6 [k′] of the beam-column element from the bar and beam elements, and the equivalent nodal loads {q′} of a member load.",
        "Write the 6 × 6 [T] and evaluate [k] = [T]<sup>T</sup>[k′][T] and {r} = [T]<sup>T</sup>{r′} for a member at any angle.",
        "Assemble a plane frame by dof numbers (3i − 2, 3i − 1, 3i), impose pin, roller and fixed supports, solve, and find the reactions.",
        "Recover {b′} and N, V, M in each member, draw the moment diagram, and check a frame against a classical solution."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, §4.3 (pp. 121–150), and follow the steps of Worked Example 4.2. Next week the axial force enters the bending stiffness: buckling.", "why"),
          notes="Read the outcomes. Outcome 1 is block 1; outcome 2 is block 2; outcome 3 is block 3 (Worked Example 4.2 up to the reactions); outcome 4 is block 4.")

blocks = [("0:00", "Frame, [k′], loads", 35, "A1 · 6 min", False), ("0:35", "6 × 6 [T] and [k]", 30, "A2 · 6 min", False), ("1:05", "Assembly, supports", 20, "", False),
          ("1:25", "Break", 10, "", True), ("1:35", "Example 4.2: solve", 30, "A3 · 10 min", False), ("2:05", "N, V, M, diagrams", 35, "A4 · 8 min", False),
          ("2:40", "Checks, Explorer", 20, "QR + A5 exit", False)]
D.content("session", "Session map · 180 minutes", "Four blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 6–10 minutes.", "Hints on the slide; we go through the answers together.", "Activities 3 and 4 are the steps of Worked Example 4.2."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator that solves 4 × 4 systems.", "The text open at Fig. 4.10 (p. 126).", "A phone for the QR Explorer in block 4."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture. Worked Example 4.2 runs through blocks 1 to 4: its element matrices in block 1, its column turned in block 2, its assembly, solution and reactions in block 3, and its N, V, M in block 4.")

# ---- block 1 -------------------------------------------------------------------------------
D.divider("d1", "1", "Bar plus beam: the beam-column element", "Three dofs per node and a 6 × 6 [k′] in which the bar and the beam sit side by side; loads along the member go into {q′}.",
          "Block 1 · 0:00 – 0:35", section="Block 1: the plane frame, the beam-column element, [k'] in local axes, member loads and the data of Worked Example 4.2",
          notes="Thirty-five minutes, one activity. Nothing new is derived: the bar of Week 2 and the beam of Week 3 are placed in one 6 x 6 matrix.")
D.content("frame", "Block 1 · plane frames", "Rigid joints, loads along the members: N, V and M in every member",
          row(figbox(D.fig("fig_typical_s", width=500)), figbox(D.fig("fig_bc_s", width=580)),
              col(D.card(D.h3("Plane frame") + D.p("Straight members in one plane, joined by rigid joints that keep the angle between them. Loads at the joints and along the members.", 27)),
                  D.p("Text Fig. 4.7 (left) and Fig. 4.8 (right).", 24, MUTED), gap=16, extra="flex:1"),
              gap=28, align="center")
          + row(callout("Small displacements of a straight member: stretching does not bend it, bending does not stretch it. The bar and beam dofs stay independent in local axes.", "why", 26),
                callout("They meet only through [T] and at the joints. When N changes the bending stiffness, they interact: buckling, Week 6.", "ok", 26), gap=24, align="stretch"),
          notes="A truss member is pinned at both ends and loaded only there, so it carries N alone. A frame joint is rigid: it passes moments from one member to the next, and loads act along the members. "
                "So each member bends, shears and stretches at once. The beam-column element is the bar element (one axial dof per node) plus the beam element (transverse displacement and rotation per node): three dofs per node.")
D.content("dofs", "Block 1 · the dofs", "Local u, v, θ at each node; globally D<sub>3i−2</sub>, D<sub>3i−1</sub>, D<sub>3i</sub>",
          row(D.eqpanel("f_parts", maxw=700, pad=TIGHT), D.eqpanel("f_dofvec", "(4.42)", maxw=640, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(D.eqpanel("f_gdofs", maxw=700, bg=WHITE, pad=TIGHT), D.eqpanel("f_edofs", maxw=700, bg=WHITE, pad=TIGHT), gap=24, extra="justify-content:center")
          + D.p("The rotation θ turns about the axis normal to the plane: it is the same quantity in local and global axes.", 26, MUTED),
          notes="The text numbers the local dofs node by node: u, v, theta at node 1, then at node 2. So the bar dofs are 1 and 4, the beam dofs 2, 3, 5, 6. "
                "Globally node i carries D(3i-2) along x, D(3i-1) along y and D(3i), the rotation. Ask: a frame with 4 nodes, how big is [K]? (12 x 12.) Node 3's dofs? (7, 8, 9.)")
D.content("kloc", "Block 1 · the local stiffness matrix", "Bar in rows 1 and 4, beam in rows 2, 3, 5, 6, zeros elsewhere",
          row(D.panel(D.eq("f_kloc", maxh=570), "(4.43)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
              col(D.eqpanel("f_kmap", maxw=560, bg=WHITE, pad=TIGHT),
                  D.card(D.h3("Read a column as a test") + D.p("Column 3: hold every dof at zero except d′<sub>3</sub> = 1. The ends need 4EI/L and 2EI/L and the shears ±6EI/L² — the beam of Week 3. No axial force.", 26)),
                  D.card(D.h3("Symmetric, rank 3") + D.p("Three rigid-body motions cost no force: slide along x′, slide along y′, rotate. Supports must remove them.", 26)), gap=20, extra="flex:1"),
              gap=28, align="center"),
          notes="Write (4.43) on the board by filling the bar's 2 x 2 into rows and columns 1 and 4, then the beam's 4 x 4 into 2, 3, 5, 6. Every bar-beam entry is zero. "
                "Column 3 is the beam's column 2 of Week 3 with a zero for the axial rows. [k'] is singular with rank 3: a free member has three rigid-body motions.")
D.content("loads", "Block 1 · member loads", "{r′} = {q′} + {b′}: equivalent nodal loads plus the forces the joints apply",
          D.eqpanel("f_rloc", "(4.44)", maxw=760, pad=TIGHT)
          + D.panel(D.eq("f_quni", maxw=1000), "(2.42b), (3.45)", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(D.eqpanel("f_qpt", maxh=310, pad=TIGHT),
                col(D.eqpanel("f_gload", maxw=800, bg=WHITE, pad=TIGHT),
                    callout("q is positive along +y′. On a member with β = 0 a downward load is negative: the text’s MATLAB code writes q = −5. A load at a joint is not a member load; it goes straight into {R}.", "warn", 25), gap=20, extra="flex:1"),
                gap=28, align="center"),
          notes="Rows 1 and 4 take the bar's loads (2.42b), rows 2, 3, 5, 6 the beam's (3.45). For a point load the beam part is the fixed-end-force pattern students know from structural analysis. "
                "A load given in global directions (self-weight on a rafter) is first resolved: q = -s wx + c wy across, qx = c wx + s wy along. Example 3 on the page does this on a member at 36.87 degrees.")
D.activity("act1", 1, 6, "pairs · [k′] and {q′} of one member", "Write [k′] and {q′} for a beam member",
           col(D.card(D.h3("β = 0, L = 6 m, E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.01 m², I = 2 × 10<sup>−4</sup> m⁴")
                  + D.p("Load: 12 kN m<sup>−1</sup> downward along the whole member.", 29, DARK, 600)
                  + D.ul(["Find EA/L, 12EI/L³, 6EI/L², 4EI/L and 2EI/L.",
                          "Write column 3 of [k′] in numbers. What does it describe?",
                          "Write {q′} for the load.",
                          "[k′] is singular. Name the three motions that need no force."], 30, gap=12)),
               blanks("Your answers (× 10³)", ["EA/L", "12EI/L³", "6EI/L²", "4EI/L", "2EI/L"]), gap=24, extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Bar terms in rows and columns 1, 4; beam terms in 2, 3, 5, 6, (4.43). Column j = the end forces that hold d′<sub>j</sub> = 1 with all other dofs at zero. Downward on a β = 0 member: q = −12.", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer: EA/L = 333.3e3 kN/m, 12EI/L^3 = 2.222e3 kN/m, 6EI/L^2 = 6.667e3 kN, 4EI/L = 26.67e3 kN m, 2EI/L = 13.33e3 kN m (EI = 40 000 kN m^2). "
                 "Column 3 = {0, 6.667, 26.67, 0, -6.667, 13.33} x 1e3: the end forces for a unit rotation of end 1 with everything else held; no axial force. "
                 "{q'} = {0, qL/2, qL^2/12, 0, qL/2, -qL^2/12} = {0, -36, -36, 0, -36, 36} (kN, kN m). Rigid-body motions: slide along x', slide along y', rotate about a node (rank 3). "
                 "This member is the beam of Example 2 on the page.")
D.content("we-data", "Block 1 · Worked Example 4.2", "An L-frame: a pinned column and a clamped beam",
          row(figbox(D.fig("fig_we_s", width=640)),
              col(D.eqpanel("f_we_coef", maxw=880, pad=TIGHT), D.eqpanel("f_we_q", maxw=820, bg=WHITE, pad=TIGHT), gap=20, extra="flex:1"),
              gap=28, align="center")
          + row(D.eqpanel("f_we_r", maxh=220, pad=TIGHT),
                col(callout("The caption of Fig. 4.10 gives I = 1 × 10<sup>−4</sup> m⁴. Every printed matrix and the MATLAB code use I = 1.333 × 10<sup>−4</sup> m⁴ (12EI/L³ = 2.56 × 10³ for L = 5). Use 1.333 × 10<sup>−4</sup>.", "warn", 24),
                    D.p("b′ at the pin and the clamp are unknown support forces; at the knee they cancel on assembly.", 24, MUTED), gap=14, extra="flex:1"),
                gap=24, align="center"),
          notes="E = 200e6 kN/m^2, A = 0.04 m^2, I = 1.333e-4 m^4 for both members. Element 1 is the column, node 1 -> 2, L = 5 m, beta = 90; element 2 the beam, node 2 -> 3, L = 4 m, beta = 0, as in the text's MATLAB code. "
                "The coefficient table is all students need to write [k']1 (4.52) and [k']2 (4.54). Only element 2 carries a member load: q = -5 gives -10 kN and -6.67 kN m at node 2's end, and -10 kN, +6.67 kN m at the clamp. "
                "With the caption's I = 1e-4, 12EI/L^3 would be 1.92e3, which matches none of the printed matrices.")

# ---- block 2 -------------------------------------------------------------------------------
D.divider("d2", "2", "The 6 × 6 transformation", "The truss rotation on the two translations of each node, and 1 on the rotation: [k] = [T]<sup>T</sup>[k′][T] and {r} = [T]<sup>T</sup>{r′}.",
          "Block 2 · 0:35 – 1:05", section="Block 2: the projection, [T] (4.51), the derivation, the entries of [k], beta = 90 degrees, loads and reactions through [T]^T",
          notes="Thirty minutes, one activity. Exactly the truss derivation of Week 4 with one extra row and column per node.")
D.content("proj", "Block 2 · the projection", "Translations project as in the truss; the rotation does not change",
          row(figbox(D.fig("fig_incl", width=880)),
              col(callout("β is measured anticlockwise from global x to the member axis x′, pointing from element node 1 to node 2.", "why", 26),
                  callout("The rotation turns about the axis normal to the plane, the same in both sets of axes: d′<sub>3</sub> = d<sub>3</sub>, d′<sub>6</sub> = d<sub>6</sub>.", "ok", 26), gap=20, extra="flex:1"),
              gap=28, align="center")
          + D.eqpanel("f_proj", "(4.48)", maxw=1000, pad=TIGHT),
          notes="Draw it on the board: node 1 moves d1 along x and d2 along y. Along the member: d1 cos(beta) + d2 sin(beta). Across it: -d1 sin(beta) + d2 cos(beta). "
                "The first line is the truss projection of Week 4; the second line is new (the truss had no transverse dof); the third says the rotation is unchanged.")
D.content("T", "Block 2 · [T] and the element matrix in global axes", "Three lines, word for word the truss derivation",
          row(D.panel(D.eq("f_T", maxh=280), "(4.51)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
              col(D.card(D.h3("[T] is orthogonal") + D.p("Each 3 × 3 block is a rotation, so [T]<sup>T</sup>[T] = [I] and [T]<sup>−1</sup> = [T]<sup>T</sup>. Forces transform like displacements.", 26)),
                  D.p("c = cos β = Δx/L, s = sin β = Δy/L, from the coordinates.", 26, MUTED), gap=18, extra="flex:1"),
              gap=28, align="center")
          + D.eqpanel("f_trans", "(4.45)–(4.47)", maxw=1057, pad=TIGHT)
          + D.eqpanel("f_derive", maxh=160, bg=WHITE, pad=TIGHT),
          notes="Line 1 is the element equation in local axes. Line 2 puts {d'} = [T]{d}. Line 3 premultiplies by [T]^T and uses {r} = [T]^T{r'}. "
                "The same [T]^T turns the member loads {q'} into global {r}, and the end forces {b'} at a support into reactions.")
D.content("kblock", "Block 2 · what [k] looks like", "Translation rows mix bar and beam terms; rotation rows do not",
          row(D.eqpanel("f_kblock", maxh=290, pad=TIGHT),
              col(D.card(D.h3("β = 0") + D.p("c = 1, s = 0: [k] = [k′]. The beam of Worked Example 4.2 needs no transformation.", 26)),
                  D.card(D.h3("Rotation rows") + D.p("k<sub>33</sub> = 4EI/L at every angle: a rotation is a rotation.", 26)), gap=20, extra="flex:1"),
              gap=28, align="center")
          + row(D.eqpanel("f_T90", maxh=240, pad=TIGHT),
                callout("A column (β = 90°): EA/L moves from the x row to the y row, and 12EI/L³ from y to x. Sideways, a column resists by bending.", "why", 26), gap=24, align="center"),
          notes="Multiply (4.47) out for the node-1 block. k11 = (EA/L)c^2 + (12EI/L^3)s^2: along x the member resists partly by stretching, partly by bending. "
                "k12 = (EA/L - 12EI/L^3)cs is zero only at 0 and 90 degrees. The other blocks follow with the signs of [k'].")
D.activity("act2", 2, 6, "pairs · [T] and [k]", "Turn the column, then a rafter",
           col(D.card(D.h3("(a) The column of Worked Example 4.2: β = 90°, L = 5 m; EA/L = 1600, 12EI/L³ = 2.56, 6EI/L² = 6.40, 4EI/L = 21.3 (× 10³)")
                  + D.ul(["Write the node-1 block of [T]; then d′<sub>1</sub>, d′<sub>2</sub>, d′<sub>3</sub> in terms of d<sub>1</sub>, d<sub>2</sub>, d<sub>3</sub>.",
                          "Find k<sub>11</sub>, k<sub>22</sub>, k<sub>13</sub> and k<sub>33</sub> of [k]<sup>1</sup>."], 29, gap=10)
                  + D.h3("(b) A rafter from (0, 0) to (4, 3) m; EA/L = 4 × 10<sup>5</sup> kN m<sup>−1</sup>, EI = 20 000 kN m²")
                  + D.ul(["Find L, c and s, then k<sub>11</sub>, k<sub>12</sub> and k<sub>13</sub>."], 29, gap=10)),
               blanks("Your answers", ["(a) k<sub>11</sub>", "k<sub>22</sub>", "k<sub>13</sub>", "k<sub>33</sub>", "(b) k<sub>11</sub>", "k<sub>12</sub>", "k<sub>13</sub>"], 24), gap=20, extra="width:1080px"),
           D.card(D.h3("Hint") + D.p("Each 3 × 3 block of [T] is [c s 0; −s c 0; 0 0 1]. Use the block of [k] on the previous slide: k<sub>11</sub> = (EA/L)c² + (12EI/L³)s², k<sub>12</sub> = (EA/L − 12EI/L³)cs, k<sub>13</sub> = −(6EI/L²)s.", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer (a): block [0 1 0; -1 0 0; 0 0 1]; d'1 = d2, d'2 = -d1, d'3 = d3. k11 = 12EI/L^3 = 2.56e3, k22 = EA/L = 1600e3, k13 = -6EI/L^2 = -6.40e3, k33 = 4EI/L = 21.3e3 (kN/m, kN, kN m). "
                 "(b): L = 5 m, c = 0.8, s = 0.6; 12EI/L^3 = 1920 kN/m, 6EI/L^2 = 4800 kN. k11 = 4e5(0.64) + 1920(0.36) = 256 691 kN/m; k12 = (4e5 - 1920)(0.48) = 191 078 kN/m; k13 = -4800(0.6) = -2880 kN. "
                 "Checked with fe_frame.k_global. The rafter is the member of Example 3 on the page.")
D.content("rT", "Activity 2 · answer, and the loads through [T]<sup>T</sup>", "The column in global axes, and the end forces at the pin become reactions",
          row(D.eqpanel("f_we_kg1", "(4.56)", maxh=270, pad=TIGHT),
              callout("2.56 = 12EI/L³ at k<sub>11</sub>, 1600 = EA/L at k<sub>22</sub>, −6.40 = −6EI/L² at k<sub>13</sub>. Element 2 has β = 0, so [k]<sup>2</sup> = [k′]<sup>2</sup>, (4.58).", "ok", 25), gap=24, align="center")
          + row(D.eqpanel("f_r57", "(4.57)", maxh=260, pad=TIGHT),
                callout("Misprint in (4.57): the text’s middle vector {b′<sub>2</sub>, −b′<sub>1</sub>, 0, …} is [T]{r′}. With [T]<sup>T</sup>: B<sub>1</sub> = −b′<sup>1</sup><sub>2</sub> = 0.49 kN, B<sub>2</sub> = b′<sup>1</sup><sub>1</sub> = 8.42 kN, as (4.66) and (4.70) print later.", "warn", 24), gap=24, align="center"),
          notes="Compare (4.56) with [k']1 (4.52): the 1600 and the 2.56 have swapped places, and the coupling -6.40 now sits between the x translation and the rotation. "
                "The end forces of the column at the pin, written in global axes with [T]^T, are the reactions there. The text multiplies by [T] instead of [T]^T in (4.57); its later numbers are right.")

# ---- block 3 -------------------------------------------------------------------------------
D.divider("d3", "3", "Assembly, supports and Worked Example 4.2", "Each element adds its 36 entries into the rows and columns of its six global dofs; supports strike rows; the struck rows give the reactions.",
          "Block 3 · 1:05 – 2:05", section="Block 3: the dof map, assembled [K] and {R}, pin and fixed supports, solving Worked Example 4.2 and the reactions",
          notes="Sixty minutes with the break: twenty before it on assembly and supports, thirty after it on solving Worked Example 4.2 (Activity 3, ten minutes).")
D.content("assem", "Block 3 · assembly by dof numbers", "Node 2 is shared: only rows and columns 4, 5, 6 get two parts",
          two_col(D.eqpanel("f_we_map", colw=1000, pad=TIGHT)
                  + D.panel(D.eq("f_K44", maxh=220), None, bg=AMBER_PALE, border=AMBER, pad=TIGHT)
                  + callout("K<sub>44</sub> = 2.56 + 2000: the column’s sideways bending adds to the beam’s axial stiffness. The beam, braced by the clamp, holds the knee against sway.", "why", 25),
                  figbox(D.fig("fig_Kmap_s", width=580)), lw=1000),
          notes="Element 1 runs 1 -> 2: its local 1 to 6 become global 1 to 6. Element 2 runs 2 -> 3: local 1 to 6 become global 4 to 9. "
                "The map colours each cell by the element that fills it; the 3 x 3 block at dofs 4, 5, 6 is the overlap. The struck rows and columns (1, 2, 7, 8, 9) are the supports, next slide.")
D.content("supp", "Block 3 · the load vector and the supports", "Loads into {R}, and the supports that strike rows",
          D.eqpanel("f_supp", maxh=120, bg=WHITE, pad=TIGHT)
          + row(D.eqpanel("f_we_R", "(4.61)", maxh=400, pad=TIGHT),
                col(D.card(D.h3("A pin is a free rotation, not a zero one") + D.p("Node 1: D<sub>1</sub> = D<sub>2</sub> = 0, D<sub>3</sub> unknown. Its row then says ΣM = 0 at the pin. Fixing D<sub>3</sub> too would turn the pin into a clamp.", 26)),
                    D.card(D.h3("Node 3 is clamped") + D.p("D<sub>7</sub> = D<sub>8</sub> = D<sub>9</sub> = 0. Strike rows and columns 1, 2, 7, 8, 9: four unknowns D<sub>3</sub> … D<sub>6</sub>.", 26)), gap=20, extra="flex:1"),
                gap=28, align="center"),
          notes="The 10 kN is a joint load at D4. The beam load enters as [T]^T{q'}2 = {q'}2 (beta = 0) at dofs 4 to 9: -10 and -6.67 at node 2, -10 and +6.67 at node 3. "
                "B1, B2, B7, B8, B9 are the unknown reactions. A roller on a level surface would fix only D(3i-1).")
D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push",
      notes="Ten minutes. During the break, put the reduced system (4.63) on the board for Activity 3.")
D.activity("act3", 3, 10, "pairs · Worked Example 4.2 by hand", "Solve the reduced system, then find the reactions",
           col(D.eqpanel("f_we_red", "(4.63)", maxw=900, pad=TIGHT, bg=WHITE),
               D.card(D.h3("Then the struck rows") + D.p("Row 2 of [K]: K<sub>25</sub> = −1600 × 10³. Row 9: K<sub>95</sub> = 10.0, K<sub>96</sub> = 13.3 (× 10³), and R<sub>9</sub> = 6.67 + B<sub>9</sub>. Find B<sub>2</sub> and B<sub>9</sub>.", 28)),
               gap=20, extra="width:1100px"),
           col(D.card(D.h3("Hint") + D.ul(["Calculator EQN mode, four unknowns; mind the 10³.", "Row 3 (D<sub>5</sub>) is almost on its own: a check.", "B<sub>i</sub> = row i of [K] times {D}, minus the known load in row i.", "Units: D<sub>3</sub>, D<sub>6</sub> in rad; D<sub>4</sub>, D<sub>5</sub> in m."], 26, gap=10)),
               blanks("Your answers", ["D<sub>3</sub>", "D<sub>4</sub>", "D<sub>5</sub>", "D<sub>6</sub>", "B<sub>2</sub>", "B<sub>9</sub>"], 24), gap=20, extra="flex:1"),
           "Ten minutes.",
           notes="Answer on the next slide: D3 = 7.62e-5 rad, D4 = 5.25e-6 m, D5 = -5.26e-6 m, D6 = -1.55e-4 rad. "
                 "B2 = K25 D5 = (-1600e3)(-5.262e-6) = 8.42 kN. B9 = K95 D5 + K96 D6 - 6.67 = (10e3)(-5.262e-6) + (13.33e3)(-1.554e-4) - 6.67 = -0.05 - 2.07 - 6.67 = -8.79 kN m. "
                 "Check D5: 1605e3 D5 + 10e3 D6 = -10 gives D5 = (-10 + 1.55)/1605e3 = -5.26e-6.")
D.content("we-c", "Activity 3 · answer", "Four unknowns, then five reactions from the struck rows",
          D.panel(D.eq("f_we_D", maxw=1000), "(4.64)", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(D.eqpanel("f_we_B", "(4.66)", maxw=820, pad=TIGHT),
                callout("Misprint in (4.65): its left side should hold the reactions alone and the subtracted vector all the known loads, the 10 kN at D<sub>4</sub> included. Rows 1, 2, 7, 8, 9 are right, so (4.66) is correct.", "warn", 24), gap=24, align="center")
          + row(D.eqpanel("f_we_eq", maxh=150, pad=TIGHT), D.eqpanel("f_we_B1", maxw=780, bg=WHITE, pad=TIGHT), gap=24, align="center", extra="justify-content:center"),
          notes="D4 is tiny (5 micrometres): the beam, braced by the clamp, carries the sideways load to the clamp as an axial force. D3 > 0: the pinned foot rotates anticlockwise. "
                "Always check the three equilibrium equations of the whole frame: here they close to round-off. B9 = -8.79 kN m is the clamp moment, clockwise.")

# ---- block 4 -------------------------------------------------------------------------------
D.divider("d4", "4", "Back to the members, and two checks", "From {D} to each member’s {b′}, then N, V, M with the structural signs, the moment diagram, and a propped cantilever and a portal frame by hand.",
          "Block 4 · 2:05 – 3:00", section="Block 4: {b'} in local axes, N, V, M, the moment diagram of Worked Example 4.2, statics against EI d^2v/dx^2, classical checks; QR Explorer; exit ticket and summary",
          notes="Fifty-five minutes: back-substitution, N V M, Activity 4, the diagrams, the classical checks, the QR Explorer and the exit ticket.")
D.content("back", "Block 4 · back-substitution", "Pick, rotate, multiply: the element equation gives the end forces",
          D.eqpanel("f_back", maxh=140, bg=WHITE, pad=TIGHT)
          + row(D.eqpanel("f_we_d1", "(4.69)", maxh=250, pad=TIGHT), D.eqpanel("f_we_b1", "(4.70)", maxh=250, pad=TIGHT), gap=24, extra="justify-content:center")
          + callout("The text says the local forces follow from Eq. (4.45); they follow from Eq. (4.8), [k′]{d′} = {r′} with {r′} = {q′} + {b′}: {b′} = [k′]{d′} − {q′}. Table 4.4 is titled “local dofs” but lists the global D<sub>1</sub> … D<sub>9</sub>.", "warn", 24),
          notes="For the column, [T] with beta = 90 gives d'1 = D2, d'2 = -D1, d'3 = D3 at node 1 and d'4 = D5, d'5 = -D4, d'6 = D6 at node 2. "
                "b'3 = 0: the moment at the pin is zero, as it must be, because D3 was left free. b'1 = -b'4 = 8.42: constant axial force in an unloaded member.")
D.content("signs", "Block 4 · from {b′} to N, V, M", "From {b′} to the designer’s signs: tension +, V = dM/dx, sagging +",
          figbox(D.fig("fig_signs", width=980))
          + row(D.panel(D.eq("f_endact", maxw=740), None, bg=AMBER_PALE, border=AMBER, pad=TIGHT), D.eqpanel("f_along", maxw=640, pad=TIGHT), gap=24, extra="justify-content:center")
          + callout("Sagging = tension on the −y′ face: the underside of a β = 0 member, the right-hand face of a column going up. The text stops at {b′}; this step is the course’s.", "why", 25),
          notes="At end 1 the joint pushes the member along +x' with b'1, so the member is in compression: N1 = -b'1. At end 2 a positive b'4 pulls it: N2 = b'4. "
                "Between the ends, statics of the piece from node 1 to x gives N(x), V(x), M(x) exactly for a uniform load. The largest sagging moment is where V(x) = 0.")
D.activity("act4", 4, 8, "pairs · end forces of the beam", "Element 2 of Worked Example 4.2: {b′}, then N, V, M",
           col(D.card(D.h3("D<sub>4</sub> = 5.247 × 10<sup>−6</sup> m, D<sub>5</sub> = −5.262 × 10<sup>−6</sup> m, D<sub>6</sub> = −1.554 × 10<sup>−4</sup> rad; node 3 clamped; q = −5 kN m<sup>−1</sup>, L = 4 m")
                  + D.ul(["Write {d′}<sup>2</sup> (β = 0) and {q′}<sup>2</sup>.",
                          "From rows 1, 2, 3 of {b′} = [k′]{d′} − {q′}, find b′<sub>1</sub>, b′<sub>2</sub>, b′<sub>3</sub> (EA/L = 2000, 12EI/L³ = 5.00, 6EI/L² = 10.0, 4EI/L = 26.7, × 10³).",
                          "N, V and M at the knee (end 1).",
                          "Where is V = 0 along the beam, and what is M there?"], 29, gap=12)),
               blanks("Your answers", ["b′<sub>1</sub> (kN)", "b′<sub>2</sub> (kN)", "b′<sub>3</sub> (kN m)", "x at V = 0 (m)", "M<sub>max</sub> (kN m)"], 24), gap=20, extra="width:1080px"),
           D.card(D.h3("Hint") + D.p("N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>. V(x) = b′<sub>2</sub> + qx, M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2.", 28), extra="flex:1"),
           "Eight minutes.",
           notes="Answer: {d'}2 = {D4, D5, D6, 0, 0, 0}; {q'}2 = {0, -10, -6.67, 0, -10, 6.67}. b'1 = 2000e3 (5.247e-6) = 10.49 kN; "
                 "b'2 = 5.00e3(-5.262e-6) + 10.0e3(-1.554e-4) + 10 = 8.42 kN; b'3 = 10.0e3(-5.262e-6) + 26.7e3(-1.554e-4) + 6.67 = 2.47 kN m. "
                 "Knee: N = -10.49 kN (compression), V = 8.42 kN, M = -2.47 kN m (hogging). V = 0 at x = 8.42/5 = 1.684 m; M = -2.47 + 8.42(1.684) - 2.5(1.684)^2 = 4.62 kN m (sagging).")
D.content("we-nvm", "Activity 4 · answer, and the diagrams", "Both members in compression; the clamp moment governs",
          row(figbox(D.fig("fig_we_NVM_s", width=760)),
              D.eqpanel("f_we_b2", "(4.72)", maxh=260, pad=TIGHT), gap=24, align="center", extra="justify-content:center")
          + row(D.panel(D.eq("f_we_beam", maxw=840), None, bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                callout("Rigid knee: b′<sup>1</sup><sub>6</sub> + b′<sup>2</sup><sub>3</sub> = −2.47 + 2.47 = 0, so both members carry M = −2.47 kN m there. Column: N = −8.42 kN, M from 0 at the pin.", "ok", 24), gap=24, align="center"),
          notes="The moment diagram is drawn on the tension side. The column carries the 8.42 kN the beam hands to it; the beam is pushed by the 10 kN plus the 0.49 kN from the pin. "
                "The knee moment is small because the pinned column is flexible in bending compared with the clamped beam. M(4) = -8.79 kN m equals the reaction B9.")
D.content("statics", "Block 4 · why M comes from statics, not from EI <span style=\"text-transform:none\">d²v/dx²</span>", "Nodal values are exact; the element’s curvature is a straight line",
          figbox(D.fig("fig_beamM", width=1120))
          + row(D.eqpanel("f_mesh", maxw=900, pad=TIGHT),
                callout("Tables 4.4–4.6, “Software” column: the reactions 0.50, −10.50, 11.58, −8.78 match a run with the caption’s I = 1 × 10<sup>−4</sup>. Table 4.6’s −4.43 should read −8.43.", "warn", 24), gap=24, align="center"),
          notes="EI d^2v/dx^2 from the Hermite cubic is linear in each element, so one element cannot follow the parabola of M under a uniform load. "
                "M from {b'} by statics is exact on any mesh, because Euler-Bernoulli elements with consistent loads give exact nodal values. More elements improve EI d^2v/dx^2 between the nodes (error falls as h^2); the nodal values do not change.")
D.content("checks", "Block 4 · two classical checks", "A propped cantilever and a portal frame, by hand and by FE",
          row(figbox(D.fig("fig_checks", width=740)),
              col(D.eqpanel("f_prop", maxw=760, pad=TIGHT),
                  D.p("One element, D<sub>4</sub> and D<sub>6</sub> free (D<sub>4</sub> carries no load): every number to six decimals.", 25, MUTED), gap=14, extra="flex:1"),
              gap=28, align="center")
          + row(D.eqpanel("f_portal_fe", maxw=960, pad=TIGHT),
                callout("Slope-deflection neglects axial shortening. A × 10⁴ does the same in FE: six digits. With the real A the sway grows by 0.24 %.", "why", 24), gap=24, align="center"),
          notes="Propped cantilever: the beam of Worked Example 4.2 alone, 4 m, clamped and on a roller, 5 kN/m. R_A = 5qL/8 = 12.5, M_A = -qL^2/8 = -10, M_max = 9qL^2/128 = 5.625 at 2.5 m. "
                "Portal: 5 m high, 4 m wide, Ib = 2Ic, H = 10 kN at the top of the left column, fixed bases. rho = 2.5; |M_base| = (Hh/2)(1 + 3 rho)/(1 + 6 rho) = 13.28, |M_top| = 11.72 kN m, sway 2.320e-3 m. "
                "With pinned bases the knee moment is Hh/2 = 25 kN m and the sway 9.377e-3 m. A frame program is trusted only after it reproduces checks like these.")
qr_lab(D, "qr", 8, "Frame Explorer: Worked Example 4.2 and a portal",
       ["Tab 2: press Worked Example 4.2. Which rows and columns of [K] are struck? Read K<sub>44</sub>, D<sub>3</sub> … D<sub>6</sub> and the reactions.",
        "Tab 3: member 2 (the beam). Move the probe to the largest sagging moment. Where is it, what is V there, and what is M at the knee?",
        "Tab 4: the fixed-base portal. Compare the base and top moments and the sway with slope-deflection, first with A × 10⁴, then with the real A."],
       [LABS["frame"]], "Pairs, one phone. The Explorer records the tasks on your Explorer tab too.",
       notes="Walk around. Expected: Tab 2 struck rows 1, 2, 7, 8, 9; K44 = 2003e3; D3 = 7.62e-5, D4 = 5.25e-6, D5 = -5.26e-6, D6 = -1.55e-4; B = 0.49, 8.42, -10.49, 11.58 kN, -8.79 kN m. "
             "Tab 3: x = 1.684 m from the knee, V = 0, M = 4.62 kN m; M at the knee -2.47 kN m. Tab 4: A x 1e4 gives 13.28, 11.72 kN m and 2.320e-3 m as slope-deflection; the real A gives 13.30 and 13.28 at the bases and a 0.24 % larger sway. "
             "Tab 1 (the column turned to 90 degrees) is for home.")
D.activity("exit", 5, 6, "individual · exit ticket", "A moment diagram and a portal check",
           col(D.card(D.h3("(a) A beam member, β = 0, L = 5 m, q = −10 kN m<sup>−1</sup>; from a frame solution b′<sub>2</sub> = 22.09 kN, b′<sub>3</sub> = 11.27 kN m")
                  + D.ul(["M at node 1. Where is V = 0, and what is the largest sagging moment?", "M at node 2. Sketch the diagram on the tension side."], 29, gap=10)
                  + D.h3("(b) A portal on two pins, h = 4 m, span 6 m, H = 12 kN sideways at the top of the left column")
                  + D.ul(["Base shears and the two knee moments (rigid members)."], 29, gap=10)),
               blanks("Your answers", ["M at node 1", "x at V = 0", "M<sub>max</sub>", "M at node 2", "base shears", "knee M"], 24), gap=20, extra="width:1080px"),
           D.card(D.h3("Hint") + D.p("M(x) = −b′<sub>3</sub> + b′<sub>2</sub>x + qx²/2. Portal on pins: by antisymmetry each base takes H/2; a knee moment is the base shear times h.", 28), extra="flex:1"),
           "Six minutes. Name and matric number on the sheet: for feedback, not marks.",
           notes="Answer (a): M1 = -11.27 kN m; V(x) = 22.09 - 10x = 0 at x = 2.209 m; Mmax = -11.27 + 22.09(2.209) - 5(2.209)^2 = 13.13 kN m; M(5) = -11.27 + 110.45 - 125 = -25.82 kN m (the exact solution gives -25.83). "
                 "(b): base shears 6 kN each (towards the load's opposite side), knee moments Hh/2 = 6 x 4 = 24 kN m, vertical reactions -/+ Hh/span = -/+8 kN. Both checked with fe_frame (an L-frame solved with solve_frame; portal_pinned_exact and a portal with A x 1e4).")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: buckling",
          two_col(D.card(D.h3("Today in five lines") + D.ul(["[k′] (4.43): bar in rows 1, 4, beam in rows 2, 3, 5, 6; {r′} = {q′} + {b′}.",
                                                              "[T] (4.51): [c s 0; −s c 0; 0 0 1] on each node; [k] = [T]<sup>T</sup>[k′][T], {r} = [T]<sup>T</sup>{r′}.",
                                                              "Assemble by dofs 3i − 2, 3i − 1, 3i; a pin leaves the rotation free; struck rows give B.",
                                                              "{b′} = [k′][T]{d} − {q′}; N<sub>1</sub> = −b′<sub>1</sub>, V<sub>1</sub> = b′<sub>2</sub>, M<sub>1</sub> = −b′<sub>3</sub>; M<sub>max</sub> where V = 0.",
                                                              "Check against hand results: propped cantilever, portal frames."], 27, gap=10)),
                  col(D.card(D.h3("Before Week 6") + D.ul(["Finish <b>Assignment 2</b> (the truss).", "Exercises on this part’s page (new numbers each attempt).",
                                                         "Frame Explorer: all four tasks, Tab 1 at home.", "Read text §5.1–§5.2 and §5.5, buckling of a beam. <b>Assignment 3</b> is released next week."], 27, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)), lw=940),
          notes="Close on time. Next week the axial force N found today enters the bending stiffness of the same element: a geometric stiffness matrix, and the buckling load from an eigenproblem. "
                "Students who can find N in every member of a frame are ready for it.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
