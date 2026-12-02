"""Deck: Plane Truss and Frame, Part 1 (Week 4): the plane truss. Built locally; run python3 build_b4.py (after eqs_truss.py
and figs_truss.py). Follows the notes of content_p14.py: the same equations (eqs_truss/) and figures (figs_truss/); every
number on a slide comes from code/fe_truss.py through those files, and the activity answers in the speaker notes were
checked with fe_truss (direction_cosines, k_global, assembly_map, solve_truss)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b4"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_truss" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — Plane Truss and Frame (Part 1)", "SEAA 4243 · Plane Truss and Frame — Part 1", HERE / "eqs_truss", HERE / "figs_truss", eq_rep)
LABS["truss"] = (PAGES + "truss.html", "Truss Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — §4.1–§4.2"
TIGHT = "20px 36px"   # panel padding for slides with several equation rows

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 4 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">Plane Truss and Frame<br>Part 1 of 2 · Truss</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">The bar element at an angle: direction cosines, the transformation matrix, assembly by dof numbers, and member forces back in local axes</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Week 4, the first week of CLO2. The bar element of Week 2 is turned to any angle and assembled into a plane truss. "
            "Three hours, five short activities and the QR Explorer, a break at about 1h25. Assignment 2 is released today; it is a truss solved by hand along exactly today's steps.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last week in one slide, the course map, today’s outcomes and the plan")

compare = table(["", "Bar (Week 2)", "Beam (Week 3)", "Truss member (today)"],
                [["Axis", "along x", "along x", "any angle β to x"],
                 ["Dofs per node", "one: u", "two: w, θ", "two: U<sub>x</sub>, U<sub>y</sub> (global)"],
                 ["Element matrix", "(EA/L)[1 −1; −1 1], 2 × 2", "(EI/L³)[12 6L …], 4 × 4", "[T]<sup>T</sup>[k′][T], 4 × 4"],
                 ["Loads", "q(x) and nodal P", "q(x), nodal P and M", "at the joints only"]], [22, 24, 24, 30], size=24)
D.content("recap", "Recap · Weeks 2 and 3", "The bar and the beam lay along one line; today the bar turns",
          compare
          + row(callout("Same pipeline as Weeks 2 and 3: element matrices, assemble, strike the supports, solve, recover the member forces.", "why", 26),
                callout("New today: one matrix [T] between the member’s own axis and the global x, y axes.", "ok", 26), gap=24, align="stretch")
          + D.eqpanel("d_pipeline", maxw=1600, bg=WHITE, pad=TIGHT),
          notes="Two minutes. Ask: what was the bar's [k]? ((EA/L)[1 -1; -1 1].) How many dofs per node did the beam have? (Two.) "
                "Today the truss member is the Week 2 bar, unchanged along its own axis; only its orientation is new. "
                "The pipeline at the bottom is today's plan: blocks 2 and 3 get to [k]; block 3 assembles; block 4 solves Worked Example 4.1; block 5 goes back to the members.")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", True), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 4 opens CLO2: the elements of Weeks 2 and 3 placed in the plane",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("The bar and the beam from their ODEs. Done.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24) + D.p("Today: the bar rotated into a truss member.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · <b>Assignment 2 (released today)</b> · Assignment 3 (Week 6) · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute. CLO1 is complete: students can formulate a 1D element from its ODE. From today no new ODE: we reuse the bar and the beam and change their orientation. "
                "Next week the frame element is the bar plus the beam, rotated by the same idea with a 6 x 6 [T]. Assignment 2 is released today.")

outs = ["Describe a plane truss with local and global axes, and number its global dofs as U<sub>2i−1</sub>, U<sub>2i</sub> at node i.",
        "Derive {u′} = [T]{u} and [k] = [T]<sup>T</sup>[k′][T] for a bar at any angle, and evaluate them from direction cosines.",
        "Assemble a plane truss by dof numbers, impose pin and roller supports, solve, and recover the reactions.",
        "Recover member forces and stresses in local axes, and check them by the method of joints."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, §4.1–§4.2 (pp. 101–120), and follow the steps of Worked Example 4.1. Assignment 2 asks for exactly these steps on another truss.", "why"),
          notes="Read the outcomes. Outcome 1 is block 1; outcome 2 is block 2; outcome 3 is blocks 3 and 4; outcome 4 is block 5.")

blocks = [("0:00", "Axes and dofs", 15, "", False), ("0:15", "Direction cosines, [T]", 20, "A1 · 5 min", False), ("0:35", "Forces and [k]", 30, "A2 · 6 min", False),
          ("1:05", "Assembly, supports", 20, "A3 · 6 min", False), ("1:25", "Break", 10, "", True), ("1:35", "Worked Example 4.1", 40, "A4 · 10 min", False),
          ("2:15", "Member forces, joints", 45, "QR + A5 exit", False)]
D.content("session", "Session map · 180 minutes", "Five blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 5–10 minutes.", "Hints on the slide; we go through the answers together.", "Activities 3–5 are the steps of Assignment 2."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator that solves 3 × 3 systems.", "The text open at Fig. 4.5 (p. 110).", "A phone for the QR Explorer in block 5."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture. The worked example takes the longest block because every later topic (frame, buckling, vibration) reuses its assembly and support steps.")

# ---- block 1 -------------------------------------------------------------------------------
D.divider("d1", "1", "Plane structures: local and global axes", "Each member keeps its own axis; the joints need a common one, with two dofs per node.",
          "Block 1 · 0:00 – 0:15", section="Block 1: the plane truss, local and global axes, numbering the global dofs",
          notes="Fifteen minutes, no activity. The aim is the picture: one local dof per node along a member, two global dofs per node for the structure.")
D.content("axes", "Block 1 · two sets of axes", "One axis per member, one pair of axes for the structure",
          two_col(figbox(D.fig("fig_typical", width=680))
                  + D.card(D.h3("Plane truss") + D.p("Straight members in one plane, pinned at their ends, loaded at the joints only: each member carries an axial force and nothing else — the bar element of Week 2.", 28)),
                  D.eqpanel("t_overview", colw=880, pad=TIGHT) + D.eqpanel("t_elemdofs", colw=880, maxh=170, pad=TIGHT)
                  + D.eqpanel("t_dofs", colw=880, bg=WHITE, pad=TIGHT)
                  + D.p("Local quantities carry a prime. u<sub>1</sub> … u<sub>4</sub> belong to one element; U<sub>1</sub>, U<sub>2</sub>, … to the whole truss.", 26, MUTED), lw=736),
          notes="Two members meeting at a joint point in different directions, so their local dofs u' are not the same quantity and cannot be added. "
                "A common pair of axes x, y fixes this. Node i carries U(2i-1) along x and U(2i) along y; n nodes give 2n dofs. Ask: a truss with 6 nodes has how many dofs? (12.) Node 4's dofs? (7 and 8.)")

# ---- block 2 -------------------------------------------------------------------------------
D.divider("d2", "2", "The bar at an angle: [T] and [k]", "Project the node movements onto the member, push the forces back out, and the bar’s [k′] becomes a 4 × 4 [k] in global axes.",
          "Block 2 · 0:15 – 1:05", section="Block 2: the projection, [T], direction cosines; forces; [k] = [T]^T[k'][T] and how to read it",
          notes="Fifty minutes, two activities. This is the new theory of the week; the rest of the session is Week 2's assembly with two dofs per node.")
D.content("proj", "Block 2 · the projection", "Only the movement along the member stretches it",
          row(figbox(D.fig("fig_incl", width=920)),
              col(callout("A node moving at right angles to the member does not change its length: that movement costs no axial force.", "why", 26),
                  D.p("β is measured anticlockwise from global x to the member axis x′, pointing from element node 1 to node 2.", 26, MUTED), gap=20, extra="flex:1"),
              gap=32, align="center")
          + row(D.eqpanel("t_proj", "(4.1)", maxw=700, pad=TIGHT), D.eqpanel("t_Tfull", "(4.2)", maxh=150, pad=TIGHT), gap=24, extra="justify-content:center"),
          notes="Draw it on the board: node 1 moves u1 along x and u2 along y; the part along the member is u1 cos(beta) + u2 sin(beta). Same at node 2. "
                "Writing both in matrix form gives (4.2). Point out the zeros: node 1's local dof does not depend on node 2's movement.")
D.content("cs", "Block 2 · [T] and the direction cosines", "c and s come straight from the coordinates — no angle needed",
          D.panel(D.eq("t_T", maxw=760), "(4.3)–(4.4)", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(D.eqpanel("t_cs", maxw=700, pad=TIGHT), D.eqpanel("t_cs_e2", maxw=700, pad=TIGHT, bg=WHITE), gap=24, extra="justify-content:center")
          + row(D.card(D.h3("Special angles") + D.p("β = 0°: c = 1, s = 0. β = 90°: c = 0, s = 1. Horizontal and vertical members need no trigonometry.", 27), extra="flex:1"),
                D.card(D.h3("Element 2 of Worked Example 4.1") + D.p("From node 2 (4, 0) to node 3 (0, 5): c &lt; 0, s &gt; 0, so β = 128.7° lies in the second quadrant.", 27), extra="flex:1"),
                D.card(D.h3("Signs") + D.p("Take Δx = x<sub>2</sub> − x<sub>1</sub> with the element’s own node order; the signs of c and s then place β correctly.", 27), extra="flex:1"), align="stretch"),
          notes="Compute c and s from the coordinates, not from a rounded angle: the text rounds L2 to 6.4 m and beta2 to 128.7 degrees, which is why its B1 is 8.01 instead of 8. "
                "The right panel is element 2 with the exact geometry: L = sqrt(41) = 6.4031 m, c = -0.6247, s = 0.7809.")
D.activity("act1", 1, 5, "pairs · dofs and direction cosines", "Number the dofs and find c, s",
           D.card(D.h3("A truss with 6 nodes; member 4 runs from node 2 (6, 0) to node 4 (3, 4), in m") + D.ul(["How many global dofs has the truss? Which are the dofs of node 5?",
                                                                                                 "Write the four global dofs of member 4.",
                                                                                                 "Find L, c, s and β of member 4.",
                                                                                                 "Number the member the other way, 4 → 2. What happens to c, s, β — and to [k]?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Node i carries U<sub>2i−1</sub>, U<sub>2i</sub>. c = (x<sub>2</sub> − x<sub>1</sub>)/L, s = (y<sub>2</sub> − y<sub>1</sub>)/L, with the element’s own node 1 first. For the last part, look at which products of c and s appear in [k].", 28), extra="flex:1"),
           "Five minutes.",
           notes="Answer: 12 dofs; node 5 has U9, U10. Member 2 -> 4: dofs {3, 4, 7, 8}. L = 5 m, c = -0.6, s = 0.8, beta = 126.9 deg. "
                 "Reversed (4 -> 2): c = 0.6, s = -0.8, beta = -53.1 deg (306.9 deg); [k] holds only c^2, cs, s^2, which do not change, so [k] is the same (its rows and columns are only listed in the other node order).")

D.content("force", "Block 2 · forces go the other way", "The axial force at each end is resolved into x and y",
          row(col(D.eqpanel("t_force", "(4.5)", maxw=566, pad=TIGHT),
                  callout("Displacements go into the member with [T]; forces come out of it with [T]<sup>T</sup>.", "why", 26), gap=24, extra="width:760px"),
              figbox(D.fig("fig_rforce", width=560)), gap=36, align="center", extra="justify-content:center")
          + D.eqpanel("t_rT", "(4.6)–(4.7)", maxw=1000, pad=TIGHT),
          notes="r'2 acts along the member; its x component is r'2 cos(beta), its y component r'2 sin(beta). "
                "Writing the four components as a matrix product shows that the force matrix is the transpose of [T]. Students should remember the pair (4.3) and (4.7).")
D.content("derive", "Block 2 · the element matrix in global axes", "Three lines from the bar of Week 2",
          D.eqpanel("t_derive", "(4.8)–(4.11)", maxw=820, pad=TIGHT)
          + row(D.eqpanel("t_kexp", "(4.13)", maxh=400, pad=TIGHT),
                col(D.panel(D.eq("t_k"), "(4.12)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                    callout("[k′] is the Week 2 bar along the member. [T] carries it into x and y: 4 × 4, symmetric.", "ok", 26), gap=24, extra="width:640px"),
                gap=32, align="center"),
          notes="Line 1 is the bar of Week 2 along x'. Line 2 substitutes {u'} = [T]{u}. Line 3 premultiplies by [T]^T and uses {r} = [T]^T{r'}. "
                "Do the multiplication on the board for one entry: k11 = (EA/L) c c. The pattern c^2, cs, s^2 with signs is worth memorising.")
D.content("read", "Block 2 · reading [k]", "Three properties that catch errors before assembly",
          D.eqpanel("t_kspec", maxw=1300, pad=TIGHT)
          + row(D.card(D.h3("Symmetric") + D.p("k<sub>ij</sub> = k<sub>ji</sub>: check every element matrix you write.", 27), extra="flex:1"),
                D.card(D.h3("Rows pair up") + D.p("k<sub>11</sub> + k<sub>13</sub> = 0, k<sub>12</sub> + k<sub>14</sub> = 0: shifting the whole member along x or y needs no force.", 27), extra="flex:1"),
                D.card(D.h3("Rank 1") + D.p("Only the stretch c(u<sub>3</sub> − u<sub>1</sub>) + s(u<sub>4</sub> − u<sub>2</sub>) costs force. Sideways motion is free, so a truss needs triangles.", 27), extra="flex:1"), align="stretch")
          + callout("β = 0° gives the Week 2 bar padded with zero y rows; β = 90° puts the same numbers in the y dofs.", "why", 26),
          notes="At beta = 0 the matrix is the bar of Week 2 in the x dofs with zero rows for y: a horizontal bar has no stiffness against vertical movement of its ends. "
                "That is why a mechanism (a square with no diagonal) has a singular [K] even after supports.")
D.activity("act2", 2, 6, "pairs · [k] of one member", "Evaluate [k] for a steel member",
           D.card(D.h3("From node 1 (0, 0) to node 2 (3, 4), in m; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.001 m²") + D.ul(["Find c, s and EA/L.",
                                                                                                                                  "Write the first row of [k] and k<sub>22</sub>.",
                                                                                                                                  "Check two properties of your matrix.",
                                                                                                                                  "Node 1 is held; node 2 moves 1 mm along +x only. What is the axial force? Tension or compression?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Use (4.13). For the last part: u′<sub>2</sub> − u′<sub>1</sub> = c(u<sub>3</sub> − u<sub>1</sub>) + s(u<sub>4</sub> − u<sub>2</sub>), and N = (EA/L)(u′<sub>2</sub> − u′<sub>1</sub>).", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer: L = 5 m, c = 0.6, s = 0.8, EA/L = 200e6 x 0.001 / 5 = 4.0e4 kN/m. Row 1: (EA/L)(c^2, cs, -c^2, -cs) = (1.44, 1.92, -1.44, -1.92) x 1e4 kN/m; k22 = (EA/L)s^2 = 2.56e4 kN/m. "
                 "Checks: symmetric; k11 + k13 = 0 and k12 + k14 = 0. Axial force: N = 4e4 x 0.6 x 0.001 = 24 kN, tension (the member gets longer).")

# ---- block 3 -------------------------------------------------------------------------------
D.divider("d3", "3", "Assembly by dof numbers, supports and loads", "Each element adds its 16 entries into the rows and columns of its own four global dofs.",
          "Block 3 · 1:05 – 1:25", section="Block 3: the dof map, assembly of [K] and {R}, the Worked Example 4.1 map, pin and roller supports",
          notes="Twenty minutes, one activity. Same as Week 2's assembly, with two dofs per node instead of one.")
D.content("assem", "Block 3 · the dof map", "Element node i → j takes the global dofs 2i − 1, 2i, 2j − 1, 2j",
          figbox(D.fig("fig_assem", width=1280))
          + row(D.eqpanel("t_dofmap", maxw=800, pad=TIGHT), D.eqpanel("t_map", maxw=640, pad=TIGHT, bg=WHITE), gap=24, extra="justify-content:center")
          + callout("Misprint in the text’s correlation list for element 1 (§4.2.2): its last row k<sub>14</sub> → K<sub>44</sub> should read k<sub>44</sub> → K<sub>44</sub>.", "warn", 26),
          notes="Element 2 runs from node 2 to node 3, so its local 1, 2, 3, 4 become global 3, 4, 5, 6, and k^2_31 goes to K53. "
                "The text's correlation list for element 1 has a misprint in its last row: k14 -> K44 should read k44 -> K44.")
D.content("Kasm", "Block 3 · the assembled system", "Where two elements share a node, their entries add",
          row(D.eqpanel("t_Kasm", "(4.15)", maxw=880, pad=TIGHT), D.eqpanel("t_Rasm", "(4.16)", maxh=350, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(D.panel(D.eq("t_KUR"), "(4.17)–(4.18)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                callout("Node 2 is shared, so dofs 3 and 4 get entries from both elements: k<sup>1</sup><sub>33</sub> + k<sup>2</sup><sub>11</sub> and so on. Nodes not joined by a member give zeros.", "why", 26), gap=24),
          notes="Two elements in a chain, as in Fig. 4.4. The 2 x 2 block at dofs 3 and 4 is the only overlap. "
                "In a larger truss, [K] is banded: entries appear only where two nodes are joined by a member, which is why node numbering affects the bandwidth.")
D.content("supp", "Block 3 · Worked Example 4.1 as a map, and the supports", "Colour every cell by the element that fills it",
          two_col(D.eqpanel("t_supp", colw=980, pad=TIGHT)
                  + D.card(D.h3("Pin at node 1, roller at node 3") + D.p("U<sub>1</sub> = U<sub>2</sub> = 0 and U<sub>5</sub> = 0 (the wall stops x). Struck rows 1, 2, 5 later give B<sub>1</sub>, B<sub>2</sub>, B<sub>5</sub>.", 28))
                  + D.card(D.h3("Count before you solve: m + r = 2n") + D.p("3 members + 3 reactions = 2 × 3 nodes: statically determinate, and the method of joints can check the answer. Fewer: a mechanism, [K] singular.", 28)),
                  figbox(D.fig("fig_Kmap", height=560)), lw=980),
          notes="Each node of this triangle is shared by two members, but only K33 (1+2) and K66 (2+3) collect two non-zero terms: K11 and K22 get theirs from one element only (element 1 is horizontal, element 3 vertical, so the other adds an exact 0), and K44, K55 come from element 2 alone. "
                "K33 = 24.9e5 = k^1_33 + k^2_11 = 20 + 4.89. Ask: what does K14 = 0 mean? (Node 1 x and node 2 y: element 1 is horizontal, so no coupling.)")
D.activity("act3", 3, 6, "pairs · the assembly map", "Where do the entries go?",
           D.card(D.h3("A triangle: node 1 (0, 0), node 2 (6, 0), node 3 (3, 4); elements 1: 1 → 2, 2: 2 → 3, 3: 1 → 3") + D.ul(["Write the four global dofs of each element.",
                                                                                                                                  "Where do k<sup>2</sup><sub>13</sub>, k<sup>3</sup><sub>24</sub> and k<sup>3</sup><sub>33</sub> land in [K]?",
                                                                                                                                  "Which element entries add up to K<sub>55</sub>?",
                                                                                                                                  "Pin at node 1, roller (vertical reaction) at node 2: which dofs are struck? Is m + r = 2n?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Element i → j: {u<sub>1</sub>, u<sub>2</sub>, u<sub>3</sub>, u<sub>4</sub>} → {2i − 1, 2i, 2j − 1, 2j}. Local row a, column b goes to global row map(a), column map(b).", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer: el. 1 {1, 2, 3, 4}; el. 2 {3, 4, 5, 6}; el. 3 {1, 2, 5, 6}. k^2_13 -> K35; k^3_24 -> K26; k^3_33 -> K55. "
                 "K55 = k^2_33 + k^3_33 (= 5.76 + 5.76 = 11.52 x 1e5 kN/m with EA = 8e6 kN). Struck dofs 1, 2, 4; free 3, 5, 6. m + r = 3 + 3 = 6 = 2n: determinate. "
                 "This is Example 2 on the page, solved in full there.")

D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push",
      notes="Ten minutes. During the break, put Fig. 4.5 of the text on the visualiser for the next block.")

# ---- block 4 -------------------------------------------------------------------------------
D.divider("d4", "4", "Worked Example 4.1", "Three members, a pin and a roller: element matrices, assembly, supports, solution and reactions.",
          "Block 4 · 1:35 – 2:15", section="Block 4: Worked Example 4.1 — element matrices, assembly, supports, solution and reactions",
          notes="Forty minutes, one activity of ten minutes. Students follow on paper; Activity 4 has them solve the reduced system themselves.")
D.content("we-a", "Block 4 · the data", "A right-angled truss, 10 kN at node 2",
          two_col(figbox(D.fig("fig_we41", width=760)),
                  D.eqpanel("t_we_data", colw=808, pad=TIGHT) + D.eqpanel("t_we_kl", "(4.19)–(4.21)", colw=808, maxh=210, pad=TIGHT)
                  + callout("The text uses L<sub>2</sub> = 6.4 m and β<sub>2</sub> = 128.7°; the exact geometry gives √41 = 6.4031 m and 128.66°. We follow the text’s numbers.", "warn", 25), lw=808),
          notes="Element order follows the text's MATLAB code: element 1 is 1 -> 2, element 2 is 2 -> 3, element 3 is 1 -> 3, so beta = 0, 128.7 and 90 degrees. "
                "EA = 8e6 kN for all three; only L changes the local stiffness.")
D.content("we-b", "Block 4 · element matrices in global axes", "Two members need no trigonometry; element 2 fills all 16 entries",
          row(D.eqpanel("t_we_k13", "(4.22), (4.24)", maxh=440, pad=TIGHT),
              col(D.eqpanel("t_k2num", maxw=660, pad=TIGHT, bg=WHITE), D.eqpanel("t_we_k2", "(4.23)", maxw=600, pad=TIGHT),
                  callout("(4.24) is printed with [k′<sup>2</sup>]; it should read [k′<sup>3</sup>]. The number 1.60 × 10<sup>6</sup> is right.", "warn", 24), gap=20),
              gap=28, align="center", extra="justify-content:center"),
          notes="Element 1 (beta = 0) puts EA/L only in the x dofs; element 3 (beta = 90) only in the y dofs. "
                "Element 2: c^2 (EA/L) = 0.391 x 1.25e6 = 4.89e5; cs (EA/L) = -6.10e5; s^2 (EA/L) = 7.61e5. Check symmetry and the row pairs before assembling.")
D.activity("act4", 4, 10, "pairs · Worked Example 4.1 by hand", "Strike the supports, solve, find the reactions",
           col(D.eqpanel("t_we_K", "(4.25)", maxw=900, pad=TIGHT, bg=WHITE),
               D.card(D.h3("Supports and load") + D.p("Pin at node 1: U<sub>1</sub> = U<sub>2</sub> = 0. Roller at node 3: U<sub>5</sub> = 0. Load: 10 kN downward at node 2.", 28)), gap=20, extra="width:1100px"),
           D.card(D.h3("Hint") + D.ul(["Write {R}: which entry carries −10?", "Strike rows and columns 1, 2, 5: a 3 × 3 system in U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>.", "Calculator EQN mode; mind the 10<sup>5</sup>.", "B<sub>i</sub> = row i of [K] times {U}."], 26, gap=10), extra="flex:1"),
           "Ten minutes.",
           notes="Answer on the next slide: R4 = -10, other loads zero. U3 = -4.01e-6 m, U4 = -2.26e-5 m, U6 = -6.25e-6 m. "
                 "B1 = K13 U3 = (-20e5)(-4.01e-6) = 8.01 kN; B2 = K26 U6 = (-16e5)(-6.25e-6) = 10 kN; B5 = -8.01 kN. Check: sum Fx = 8.01 - 8.01 = 0, sum Fy = 10 - 10 = 0.")
D.content("we-c", "Activity 4 · answer", "Three unknown displacements, then three reactions from the struck rows",
          row(D.eqpanel("t_we_R", maxh=240, pad=TIGHT, bg=WHITE), D.eqpanel("t_we_red", "(4.28)", maxw=760, pad=TIGHT), gap=24, extra="justify-content:center")
          + D.panel(D.eq("t_we_U", maxw=1260), "(4.29)", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(D.eqpanel("t_we_B", "(4.30)–(4.31)", maxh=150, pad=TIGHT),
                callout("ΣF<sub>x</sub> = 8.01 − 8.01 = 0, ΣF<sub>y</sub> = 10 − 10 = 0. B<sub>1</sub> = 8.01, not 8, only because β<sub>2</sub> was rounded.", "ok", 26), gap=24),
          notes="U4 is the largest: node 2 moves mainly down. U3 < 0: node 2 moves left, so member 1 shortens (compression). "
                "With exact coordinates U3 = -4.000e-6 and B1 = 8 exactly; the Explorer's Tab 3 switches between the two data sets.")

# ---- block 5 -------------------------------------------------------------------------------
D.divider("d5", "5", "Back to the members", "From {U} to each member’s axis: forces, stresses, and a statics check by the method of joints.",
          "Block 5 · 2:15 – 3:00", section="Block 5: back-substitution to local axes, member forces and stresses, the method of joints; QR Explorer; exit ticket and summary",
          notes="Forty-five minutes: back-substitution, the statics check, the QR Explorer and the exit ticket.")
D.content("back", "Block 5 · back-substitution", "Gather, transform, multiply: one line per member",
          row(D.eqpanel("t_back", maxw=658, pad=TIGHT, bg=WHITE), D.panel(D.eq("t_N", maxw=820), None, bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=24, extra="justify-content:center")
          + D.eqpanel("t_we_u", "(4.32)", maxh=170, pad=TIGHT)
          + D.p("N = b′<sub>2</sub>, positive in tension. The text prints the pair {b′} = {b′<sub>1</sub>, b′<sub>2</sub>} and a state word; the two say the same thing.", 27, MUTED),
          notes="{q'} = 0 because the loads are at the joints. The single formula for N is the one to use in Assignment 2 and in the Test: "
                "N = (EA/L)[c(u3 - u1) + s(u4 - u2)]. A positive N lengthens the member.")
D.content("we-e", "Block 5 · elements 1 and 3", "Horizontal and vertical members: one displacement each",
          two_col(D.eqpanel("t_we_e1", "(4.33)–(4.34)", colw=1060, maxh=210, pad=TIGHT) + D.eqpanel("t_we_e3", "(4.37)–(4.38)", colw=1060, maxh=210, pad=TIGHT)
                  + D.p("{b′}<sup>1</sup> = {8.01, −8.01} pushes both ends inwards: N<sub>1</sub> = −8.01 kN (C). {b′}<sup>3</sup> = {10, −10}: N<sub>3</sub> = −10 kN (C).", 27),
                  figbox(D.fig("fig_we41_def", width=440)), lw=1060),
          notes="Element 1 is horizontal, so u'2 = U3: node 2 moving left shortens it. Element 3 is vertical, so u'2 = U6: node 3 moving down shortens it. "
                "The deformed shape (magnified 40000 times) shows both: compression in 1 and 3, tension in the diagonal.")
D.content("we-f", "Block 5 · element 2 and the stresses", "The diagonal is in tension",
          D.eqpanel("t_we_e2u", "(4.35)", maxh=190, pad=TIGHT) + D.eqpanel("t_we_e2b", "(4.36)", maxh=96, pad=TIGHT)
          + row(D.eqpanel("t_we_sig", "(4.39)–(4.41)", maxh=190, pad=TIGHT),
                callout("Misprints: (4.35) prints −1.51 × 10<sup>5</sup>; it is −1.51 × 10<sup>−5</sup> m. (4.40) prints 320.2; the text’s own data give 320.3.", "warn", 25), gap=24),
          notes="{b'}2 = {-12.81, 12.81}: both ends pulled outwards, tension, N2 = +12.81 kN. Stresses are N/A with A = 0.04 m^2. "
                "320.2 is the exact-geometry value; Table 4.1, titled 'local dofs', actually lists the global dofs U1 to U6.")
D.content("joints", "Block 5 · a statics check: the method of joints", "The truss is determinate, so equilibrium alone must agree",
          D.eqpanel("t_joint2", maxh=190, pad=TIGHT)
          + row(figbox(D.fig("fig_joint2", width=640)),
                col(D.eqpanel("t_joint31", maxw=840, pad=TIGHT, bg=WHITE), D.eqpanel("t_exact", maxh=180, pad=TIGHT),
                    D.p("Exact geometry: FE = method of joints to round-off.", 26, MUTED), gap=20, extra="flex:1"),
                gap=28, align="center"),
          notes="Draw each member force as tension, pulling the joint towards the far end. Joint 2 has two unknowns: sum Fy gives N2 = 12.81, sum Fx gives N1 = -8.00. "
                "The FE values with the rounded beta differ by 0.14% (N1) and 0.06% (N2). Use this check on every determinate truss in Assignment 2.")
qr_lab(D, "qr", 10, "Truss Explorer: Worked Example 4.1 three ways",
       ["Tab 3: press Worked Example 4.1. Read U<sub>3</sub>, U<sub>4</sub>, U<sub>6</sub>, the reactions and the member forces. Switch the data to exact: what changes, and why?",
        "Tab 2: Worked Example 4.1, press Next to the last step. Where does k<sup>2</sup><sub>31</sub> land? What is K<sub>33</sub>? What do the struck rows give?",
        "Tab 4: choose joint 2. Write ΣF<sub>x</sub> = 0 and ΣF<sub>y</sub> = 0. Does the force polygon close? Compare with the FE forces."],
       [LABS["truss"]], "Pairs, one phone. The Explorer records the tasks on your Explorer tab too.",
       notes="Walk around. Expected: Tab 3 text data U3 = -4.01e-6, U4 = -2.26e-5, U6 = -6.25e-6 m, B = 8.01, 10, -8.01 kN, N = -8.01, 12.81, -10 kN; exact data: U3 = -4.000e-6, B1 = 8, N1 = -8.00. "
             "Tab 2: k^2_31 -> K53, K33 = 24.9e5 kN/m, struck rows 1, 2, 5 give the reactions. Tab 4: the polygon closes; N2 = 12.81, N1 = -8.00 kN. Tab 1 (element 2's [k]) is for home.")
D.activity("exit", 5, 6, "individual · exit ticket", "Member forces of a two-bar bracket",
           D.card(D.h3("Nodes 1 (0, 0) and 2 (0, 3) pinned to a wall; node 3 (4, 0); 20 kN down at node 3") + D.ul(["Element 1: 1 → 3, EA/L = 1.0 × 10<sup>5</sup>. Element 2: 2 → 3, EA/L = 1.2 × 10<sup>5</sup> kN m<sup>−1</sup>.",
                                                                                                          "Given U<sub>5</sub> = −2.667 × 10<sup>−4</sup> m, U<sub>6</sub> = −8.185 × 10<sup>−4</sup> m.",
                                                                                                          "Find c, s, N<sub>1</sub>, N<sub>2</sub>: tension or compression?",
                                                                                                          "Check at joint 3 by ΣF<sub>x</sub> = ΣF<sub>y</sub> = 0."], 29, gap=12), extra="width:1000px"),
           figbox(D.fig("fig_x1", width=500)),
           "Six minutes. Name and matric number on the sheet: for feedback, not marks.",
           notes="Answer: el. 1 c = 1, s = 0; el. 2 c = 0.8, s = -0.6. N1 = 1e5 x (-2.667e-4) = -26.67 kN (C); "
                 "N2 = 1.2e5 [0.8(-2.667e-4) - 0.6(-8.185e-4)] = 33.33 kN (T). Joint 3: 0.6 N2 - 20 = 0 gives 33.33; -N1 - 0.8 N2 = 0 gives -26.67. Example 1 on the page.")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: the plane frame",
          two_col(D.card(D.h3("Today in five lines") + D.ul(["Node i carries U<sub>2i−1</sub> (x), U<sub>2i</sub> (y); c = Δx/L, s = Δy/L.",
                                                              "{u′} = [T]{u}, {r} = [T]<sup>T</sup>{r′}, [T] = [c s 0 0; 0 0 c s], (4.3)–(4.7).",
                                                              "[k] = [T]<sup>T</sup>[k′][T] = (EA/L)[c², cs, −c², −cs; …], (4.12)–(4.13).",
                                                              "Assemble by dofs 2i − 1, 2i; strike the supported dofs; struck rows give B.",
                                                              "N = (EA/L)[c(u<sub>3</sub> − u<sub>1</sub>) + s(u<sub>4</sub> − u<sub>2</sub>)], σ = N/A; check by joints."], 27, gap=10)),
                  col(D.card(D.h3("Before Week 5") + D.ul(["<b>Assignment 2</b> (released today): a truss by hand.", "Exercises on this part’s page (new numbers each attempt).",
                                                         "Truss Explorer: all four tasks, Tab 1 at home.", "Read text §4.3: the frame element = bar + beam, rotated."], 27, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)), lw=940),
          notes="Close on time. Next week the frame element puts the bar (axial) and the beam (bending) together: three dofs per node, a 6 x 6 [T] with the same c and s. "
                "Remind students that Assignment 2 follows today's Worked Example step by step.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
