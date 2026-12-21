"""Deck: 1D Bar Element, Part 2 (Week 2). Built locally; run python3 build_b2.py (after eqs_bar.py and figs_bar.py)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b2"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_bar" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — 1D Bar Element (Part 2)", "SEAA 4243 · 1D Bar Element — Part 2", HERE / "eqs_bar", HERE / "figs_bar", eq_rep)
LABS["bar"] = (PAGES + "bar.html", "Bar Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — §2.3–§2.11"

D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 2 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">1D Bar Element<br>Part 2 of 2</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">The Galerkin bar element: shape functions, integration by parts, [k] and {{r}}, assembly and the worked example</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Last week: the bar ODE, collocation and the weighted residual method. Today: the finite element method itself, on the same bar.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last week in one slide, today’s outcomes and the plan")

D.content("recap", "Recap · Bar Part 1", "Last week in one slide",
          two_col(D.eqpanel("b_ode", "(2.8)", colw=820, maxh=90) + D.eqpanel("b_pipeline", colw=820, maxh=90)
                  + D.p("Collocation forces R = 0 at points; the weighted residual forces ∫w R dx = 0 and, with w = 1, keeps the bar in equilibrium.", 28),
                  D.card(D.h3("Three things still missing") + D.ul(["One polynomial for the whole bar", "Constants a<sub>i</sub> with no meaning", "Boundary conditions satisfied by hand"], 30, gap=10))
                  + callout("Today’s Galerkin element fixes all three.", "why"), lw=820),
          notes="Two minutes. Ask a student to state the pipeline in words.")
weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", True), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 2: the finite element method itself, on the bar of Week 1",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("Today: the Galerkin bar element.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("<b>Assignment 1 (released today)</b> · Assignment 2 (Week 4) · Assignment 3 (Week 6) · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute on the map. Assignment 1 is released today.")
outs = ["Derive linear and quadratic shape functions and check the Kronecker delta and partition of unity.",
        "Apply Galerkin and integration by parts to obtain k<sub>ij</sub>u<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>, and read the boundary terms as the natural conditions.",
        "Evaluate [k] and the equivalent nodal loads of linear and quadratic bar elements.",
        "Assemble, impose the support by row–column condensation, solve, and recover reactions, end forces and stresses."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("Assignment 1 (released today) is a hand calculation along exactly these steps.", "ok"),
          notes="Read the outcomes.")
blocks = [("0:00", "Galerkin", 15, "", False), ("0:15", "Shape functions", 25, "A1 · 5 min", False), ("0:40", "Integration by parts", 30, "A2 · 6 min", False), ("1:10", "[k] and {r}", 15, "", False),
          ("1:25", "Break", 10, "", True), ("1:35", "[k] and {r} (cont.)", 15, "A3", False), ("1:50", "Assembly, support", 25, "", False), ("2:15", "Worked Example 2.1", 45, "A4 + QR + exit", False)]
D.content("session", "Session map · 180 minutes", "Six blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("Bring") + D.ul(["Calculator, pen, the text open at §2.4.", "A phone for the QR Explorer.", "Your notes from Part 1."], 28), extra="flex:1"),
                D.card(D.h3("After class") + D.ul(["Exercises on this part’s page.", "Assignment 1.", "Python or MATLAB check of your hand solution."], 28), extra="flex:1"), align="stretch"))

# ---- block 1 -------------------------------------------------------------------------------
D.divider("d1", "1", "What Galerkin changes", "Shape functions and dofs, integration by parts, and displacement conditions imposed at the end.",
          "Block 1 · 0:00 – 0:15", section="Block 1: the three changes from the basic weighted residual method; strong and weak forms")
D.content("three", "Block 1 · three changes", "The Galerkin weighted residual method",
          D.eqpanel("g_compare", maxw=1500)
          + row(D.card(D.h3("1 · Shape functions and dofs") + D.p("The unknowns u<sub>i</sub> are nodal displacements: numbers an engineer can check.", 28), extra="flex:1"),
                D.card(D.h3("2 · Integration by parts") + D.p("Lowers d²u/dx² to du/dx and produces the force (natural) boundary terms by itself.", 28), extra="flex:1"),
                D.card(D.h3("3 · Essential conditions last") + D.p("A known displacement is a known dof: imposed after assembly, before solving.", 28), extra="flex:1"), align="stretch")
          + D.eqpanel("d_strong_weak", maxw=1500, bg=WHITE),
          notes="Bubnov–Galerkin: weights = shape functions (symmetric [k]). Petrov–Galerkin: other weights.")

# ---- block 2 -------------------------------------------------------------------------------
D.divider("d2", "2", "Degrees of freedom and shape functions", "From a polynomial with as many constants as nodes to functions that are 1 at their own node and 0 at the others.",
          "Block 2 · 0:15 – 0:40", section="Block 2: linear and quadratic shape functions, their derivation and their two properties")
D.content("lin", "Block 2 · the linear element", "Evaluate at the nodes, solve for the constants, collect the dofs",
          two_col(D.eqpanel("g_lin_nodes", "(2.13)", colw=900, maxh=70) + D.eqpanel("g_lin_coef", "(2.14)", colw=900, maxh=80) + D.eqpanel("g_lin_u", "(2.15)", colw=900, maxh=90)
                  + D.panel(D.eq("g_lin_N", maxw=700), "(2.16)", bg=AMBER_PALE, border=AMBER),
                  figbox(D.fig("fig_shape_lin", width=700)), lw=900),
          notes="Do the derivation on the board; it is the exam pattern.")
D.content("quad", "Block 2 · the quadratic element", "Three nodes, three constants",
          D.eqpanel("g_quad_nodes", "(2.17)", maxw=1500, maxh=62) + D.eqpanel("g_quad_coef", "(2.18)", maxw=1300, maxh=72)
          + D.eqpanel("g_quad_N", "(2.20)", maxw=1336, maxh=86) + figbox(D.fig("fig_shape_quad_s", width=1000)),
          notes="The end functions dip below zero between the nodes; the mid-node function peaks at 1.")
D.content("props", "Block 2 · two checks", "Kronecker delta and partition of unity",
          D.eqpanel("g_kron", maxw=1300)
          + row(D.card(D.h3("Kronecker delta") + D.p("u at node i is exactly u<sub>i</sub>: the dofs really are nodal displacements.", 28), extra="flex:1"),
                D.card(D.h3("Partition of unity") + D.p("Equal u<sub>i</sub> = c give u(x) = c everywhere: a rigid-body shift, no strain, no force.", 28), extra="flex:1"), align="stretch")
          + D.eqpanel("g_ui", "(2.12)", maxw=1200, bg=WHITE),
          notes="Students should check both properties every time they derive shape functions.")
D.activity("act1", 1, 5, "pairs · shape functions at a point", "Evaluate the shape functions",
           D.card(D.h3("An element of length L = 4 m") + D.ul(["Linear: N<sub>1</sub>, N<sub>2</sub> at x = 1 m. If u<sub>1</sub> = 2 mm and u<sub>2</sub> = 6 mm, what is u(1)?",
                                                       "Quadratic: N<sub>1</sub>, N<sub>2</sub>, N<sub>3</sub> at x = 1 m. Check the sum.", "Which quadratic N<sub>i</sub> is negative at x = 1 m?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Linear: N<sub>1</sub> = (L − x)/L. Quadratic: (2.20) with L = 4, x = 1.", 28), extra="flex:1"),
           "Five minutes.",
           notes="Answer: linear 0.75, 0.25, u = 0.75(2) + 0.25(6) = 3 mm. Quadratic 0.375, 0.75, -0.125; sum 1; N3 is negative.")

# ---- block 3 -------------------------------------------------------------------------------
D.divider("d3", "3", "Integration by parts and the boundary terms", "Weight the residual with each shape function, move one derivative onto the weight, and the end forces appear by themselves.",
          "Block 3 · 0:40 – 1:10", section="Block 3: the weighted residual with N_i, integration by parts, the boundary terms, the weak form")
D.content("weight", "Block 3 · weight with each shape function", "One equation per dof",
          D.eqpanel("g_resid", "(2.25)", maxw=1100) + D.eqpanel("g_weight", "(2.26)", maxw=1300)
          + D.eqpanel("g_ibp_rule", maxw=1500, bg=WHITE),
          notes="The dofs u_j are constants and come out of the integral.")
D.content("ibp", "Block 3 · the result", "Stiffness, loads and boundary terms",
          D.eqpanel("g_ibp", "(2.27)", maxw=1400)
          + D.eqpanel("g_bterm", "(2.29)–(2.31)", maxw=1500, bg=WHITE)
          + row(D.card(D.h3("b<sub>i</sub> = external force on node i, along +x") + D.ul(["Free end with P: b = P", "Support: b = the reaction, found at the end", "Shared node: the two elements’ forces cancel", "Quadratic mid-node: N<sub>2</sub> = 0 at both ends, so b<sub>2</sub> = 0"], 28, gap=8), extra="flex:1"),
                D.panel(D.eq("g_weak", maxw=640), "(2.33)", bg=AMBER_PALE, border=AMBER), gap=24, align="center"),
          notes="The text writes these with F0 and FL defined against the internal force; we use one rule: b_i is the external force on node i, positive along +x. Same numbers as the text.")
D.activity("act2", 2, 6, "pairs · the boundary terms", "Which equation gets which force?",
           D.card(D.h3("Two linear elements, fixed at x = 0, P at x = L") + D.ul(["Write b<sup>1</sup><sub>1</sub>, b<sup>1</sup><sub>2</sub>, b<sup>2</sup><sub>1</sub>, b<sup>2</sup><sub>2</sub>. Which are unknown, which cancel, which are P?",
                                                                                    "For one quadratic element over the whole bar, what is b<sub>2</sub> (mid-node) and why?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Use N<sub>i</sub>(0) and N<sub>i</sub>(L) in [N<sub>i</sub>F]<sub>0</sub><sup>L</sup>.", 28), extra="flex:1"),
           "Six minutes.",
           notes="b11 = B1 (reaction, unknown); b12 and b21 internal, equal and opposite, cancel; b22 = P. Quadratic: N2(0) = N2(L) = 0 so b2 = 0.")

# ---- block 4 -------------------------------------------------------------------------------
D.divider("d4", "4", "The element matrix and the load vector", "Evaluate the integrals: the stiffness you know from structural analysis, and loads shared to the nodes.",
          "Block 4 · 1:10 – 1:50", section="Block 4: [k] of the linear and quadratic elements, equivalent nodal loads")
D.content("klin", "Block 4 · the linear element", "Constant derivatives: one product times L",
          D.eqpanel("g_kij", "(2.34)–(2.37)", maxw=1500)
          + row(D.eqpanel("g_k12", "(2.40a)", maxw=700), D.panel(D.eq("g_klin", maxw=520), "(2.41a)", bg=AMBER_PALE, border=AMBER), gap=30, extra="justify-content:center")
          + callout("EA/L is the axial stiffness of a member; each row adds to zero because a rigid-body shift needs no force.", "ok"),
          notes="Connect to structural analysis: same matrix as the direct stiffness method.")
D.content("kquad", "Block 4 · the quadratic element", "Linear derivatives, quadratic products",
          D.eqpanel("g_dNq", maxw=1400, maxh=80) + D.eqpanel("g_k12q", "(2.40b)", maxw=1300, maxh=90)
          + D.panel(D.eq("g_kquad", maxw=700), "(2.41b)", bg=AMBER_PALE, border=AMBER),
          notes="Do k12 on the board; the rest by the same pattern. Check the row sums: 7 − 8 + 1 = 0.")
D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push")

D.content("loads", "Block 4 · equivalent nodal loads", "The distributed load shared to the nodes",
          two_col(row(D.eqpanel("g_qlin", "(2.42b)", maxw=360, maxh=200), D.eqpanel("g_qquad", "(2.43b)", maxw=400, maxh=260), gap=20),
                  figbox(D.fig("fig_eqload", width=640))
                  + callout("Check: the q<sub>i</sub> add up to the total load on the element.", "ok", 26), lw=900)
          + D.eqpanel("g_qtri", maxw=1450, maxh=90),
          notes="Ask why the mid-node takes 2qL/3: its shape function covers the largest area.")
D.activity("act3", 3, 6, "pairs · one element", "[k] and {q} of one element",
           D.card(D.h3("Aluminium element: L = 2 m, A = 0.002 m², E = 70 × 10<sup>6</sup> kN m<sup>−2</sup>") + D.ul(["Evaluate [k].", "A triangular load rises from 0 at node 1 to 12 kN m<sup>−1</sup> at node 2. Find q<sub>1</sub>, q<sub>2</sub>.", "Check your loads two ways."], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("q<sub>i</sub> = ∫<sub>0</sub><sup>L</sup> q N<sub>i</sub> dx with q = 12x/L. Two checks: the total load, and its moment about node 1.", 28), extra="flex:1"),
           "Six minutes.", notes="Answer: [k] = 7.0e4 [1 -1; -1 1] kN/m; q1 = 4, q2 = 8 kN; total 12 kN; moment about node 1 = 16 kN m = 8 x 2. Example 1 on the page.")

# ---- block 5 -------------------------------------------------------------------------------
D.divider("d5", "5", "Assembly and the support condition", "Add the element equations at shared nodes, then strike the known displacement.",
          "Block 5 · 1:50 – 2:15", section="Block 5: local and global numbering, assembly, row–column condensation, the reaction")
D.content("assem", "Block 5 · assembly", "Shared node, shared displacement: the equations add",
          two_col(figbox(D.fig("fig_assembly", width=760)) + D.p("U<sub>2</sub> = u<sup>1</sup><sub>2</sub> = u<sup>2</sup><sub>1</sub>: one global dof at the shared node.", 28),
                  D.eqpanel("g_assem", "(2.44b)", colw=760, maxh=230, bg=WHITE) + D.eqpanel("g_KUR", "(2.44d)", colw=760, maxh=60), lw=860),
          notes="K_IJ += k_ij with I, J the global numbers of local i, j.")
D.content("condense", "Block 5 · the support", "Row–column condensation, and the reaction from the struck row",
          D.eqpanel("g_rowcol", "(2.50)–(2.51)", maxw=1500)
          + row(D.card(D.h3("Why [K] is singular") + D.p("Every row adds to zero: equal displacements everywhere produce no force. One known displacement removes the freedom.", 28), extra="flex:1"),
                D.card(D.h3("Cantilever bar") + D.p("U<sub>1</sub> = 0: nothing moves to the right; strike row and column 1, solve, then evaluate row 1 for the reaction.", 28), extra="flex:1"), align="stretch")
          + D.eqpanel("g_react", maxw=1200, bg=WHITE),
          notes="n known dofs reduce N × N to (N − n) × (N − n).")

# ---- block 6 -------------------------------------------------------------------------------
D.divider("d6", "6", "Worked Example 2.1", "The bar of Part 1 with two linear elements, then two quadratic ones — and what the numbers tell us.",
          "Block 6 · 2:15 – 3:00", section="Block 6: Worked Example 2.1 solved and checked; QR Explorer; exit ticket and summary")
D.content("we-a", "Block 6 · elements, assembly, solution", "Two linear elements, L<sub>e</sub> = 2.5 m",
          D.eqpanel("g_we_k", "(2.55)", maxw=1500, maxh=100)
          + row(D.eqpanel("g_we_r", "(2.56)–(2.57)", maxw=560, maxh=110), D.eqpanel("g_we_K", maxw=760, maxh=150), gap=20)
          + row(D.eqpanel("g_we_red", maxw=760, maxh=110, bg=WHITE), D.panel(D.eq("g_we_U", maxw=560), "(2.62)", bg=AMBER_PALE, border=AMBER), gap=20),
          notes="Students follow along on paper; Activity 4 asks them to finish the reaction and stresses.")
D.activity("act4", 4, 8, "pairs · finish the example", "Reaction, end forces and stresses",
           D.card(D.h3("With U<sub>2</sub> = 5.47 × 10<sup>−6</sup> m and U<sub>3</sub> = 9.38 × 10<sup>−6</sup> m") + D.ul(["Evaluate the struck row 1 for B<sub>1</sub>.", "Compute {b} = [k]{u} − {q} for each element.", "Compute EA du/dx in each element. Where is it exact?"], 30, gap=12), extra="width:1050px"),
           figbox(D.fig("fig_bar_we", width=520)),
           "Eight minutes.", notes="Answer on the next slide.")
D.content("we-b", "Activity 4 · answer", "Exact nodal values and end forces; element forces exact at midpoints",
          D.eqpanel("g_we_B", "(2.64)", maxw=1300, maxh=70) + D.eqpanel("g_we_b", "(2.67)–(2.68)", maxw=1500, maxh=120)
          + D.eqpanel("g_we_sig", maxw=1500, maxh=80),
          notes="Key point: recover reactions and member-end forces from {b}, not from EA du/dx.")
D.content("we-c", "Activity 4 · answer", "Two linear elements against the exact solution",
          figbox(D.fig("fig_we21", width=1300)),
          notes="Left: the nodal displacements lie on the exact curve. Right: EA du/dx is constant in each element, 17.5 and 12.5 kN, exact only at the midpoints; the end forces 20, 15 and 10 kN from {b} lie on the exact line.")
D.content("we-q", "Block 6 · two quadratic elements", "Exact everywhere: the exact u is a quadratic",
          D.eqpanel("g_we_q", "(2.71)–(2.72)", maxw=1500) + D.eqpanel("g_we_qU", maxw=1500, bg=WHITE)
          + row(D.card(D.h3("Linear elements") + D.p("Nodal u exact for constant EA, any load; u straight between nodes; force constant per element.", 28), extra="flex:1"),
                D.card(D.h3("Quadratic elements") + D.p("Strain varies linearly: exact here, and far more accurate per dof when the load varies.", 28), extra="flex:1"), align="stretch"),
          notes="Run the Python file to show the five nodal values.")
qr_lab(D, "qr", 10, "Bar Explorer: what the elements get right",
       ["Tab 2: press Worked Example 2.1. Read U<sub>2</sub>, U<sub>3</sub> and B<sub>1</sub>.",
        "Tab 2: sine load, linear elements: compare the nodal values with the exact ones. Then look between the nodes.",
        "Tab 2: plot F(x) and refine until EA du/dx in element 1 is within 1% of the exact support force."],
       [LABS["bar"]], "Pairs, one phone.", notes="Expected: nodal values exact; six elements for 1% (−0.9%). Tabs 3 and 4 (convergence, assembly step by step) are for home.")
D.content("conv", "Block 6 · refining the mesh", "EA du/dx converges; the end force from {b} is exact on every mesh",
          two_col(figbox(D.fig("fig_conv", width=760)),
                  D.card(D.h3("Practice for reports") + D.ul(["Put a node at every change of section and every point load.", "Report reactions and member-end forces from the element equations.", "For stresses inside an element, refine the mesh until the value stops changing."], 28, gap=10)), lw=800),
          notes="The same lesson returns in plane stress: displacements converge first, stresses later.")
D.activity("exit", 5, 6, "individual · exit ticket", "A stepped bar",
           D.card(D.h3("Fixed at the left") + D.ul(["Segment 1: 2 m, A<sub>1</sub> = 0.002 m²; segment 2: 1 m, A<sub>2</sub> = 0.001 m²; E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>.", "60 kN at the step, 20 kN at the tip, both along +x.", "Find U<sub>2</sub>, U<sub>3</sub>, B<sub>1</sub>, σ<sup>1</sup>, σ<sup>2</sup>."], 30, gap=12), extra="width:1000px"),
           figbox(D.fig("fig_stepped", width=560)),
           "Six minutes. Name and matric number on the sheet.",
           notes="U2 = 0.40 mm, U3 = 0.50 mm, B1 = −80 kN, 40 and 20 MPa (Example 2 on the page).")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: the Euler–Bernoulli beam element",
          two_col(D.card(D.h3("Today in four lines") + D.ul(["u = N<sub>i</sub>u<sub>i</sub>; N<sub>i</sub>(x<sub>j</sub>) = δ<sub>ij</sub>, ΣN<sub>i</sub> = 1.", "Galerkin + integration by parts: k<sub>ij</sub>u<sub>j</sub> = q<sub>i</sub> + b<sub>i</sub>; b<sub>i</sub> are the end forces.",
                                                              "[k] = (EA/L)[1 −1; −1 1]; uniform q: qL/2 per node.", "Assemble, strike the support, solve; reaction from the struck row; {b} = [k]{u} − {q}."], 28, gap=10)),
                  col(D.card(D.h3("Before Week 3") + D.ul(["Assignment 1.", "Exercises and Bar Explorer tasks 1–6 of Part 2 (Tabs 2–4).", "Read text §3.1–§3.3 (beam ODE, Hermite shape functions)."], 28, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)), lw=940),
          notes="The beam adds a rotation dof at each node; everything else follows today’s pipeline.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
