"""Deck: 1D Bar Element, Part 1 (Week 1). Built locally; run python3 build_b1.py (after eqs_bar.py and figs_bar.py)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b1"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_bar" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — 1D Bar Element (Part 1)", "SEAA 4243 · 1D Bar Element — Part 1", HERE / "eqs_bar", HERE / "figs_bar", eq_rep)
LABS["bar"] = (PAGES + "bar.html", "Bar Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — Chapter 1 and §2.2"
ARROW = f'<p style="font-size:56px;font-weight:600;color:{AMBER};align-self:center">→</p>'

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 1 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">1D Bar Element<br>Part 1 of 2</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">What every numerical method does, shown on the bar: the ODE from equilibrium, collocation and the weighted residual method</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Welcome to the course. Today is the foundation for the whole semester: what a numerical method does, on the simplest structural equation. "
            "Three hours, five short activities, a break at about 1h25.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: the course, today’s outcomes and the 3-hour plan")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", True), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Seven weeks of one-dimensional elements, then two-dimensional problems after the break",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 26), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · Assignment 2 (Week 4) · Assignment 3 (Week 6) · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute on the map. Each week adds one idea to the previous one: bar, then beam, then both at angles (truss and frame), then the eigenproblems. "
                "After the mid-semester break the same ideas are used in two dimensions.")

outs = ["Derive the bar ODE EA d²u/dx² = −q from equilibrium and Hooke’s law, and classify its boundary conditions as natural or essential.",
        "Solve the bar ODE exactly for a cantilever bar with a distributed and an end load.",
        "Turn the ODE into [k]{u} = {r} by collocation, starting from a guessed polynomial.",
        "Apply the weighted residual method, and explain why the weight 1 gives the support reaction exactly."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, Chapter 1 and §2.2. Part 2 (next week) turns the weighted residual into the finite element method.", "why"),
          notes="Read the outcomes. They map onto the four blocks after the opening.")

blocks = [("0:00", "What FEM is", 20, "A1 · 5 min", False), ("0:20", "The bar ODE", 25, "", False), ("0:45", "Exact solution", 25, "A2 · 8 min", False), ("1:10", "Collocation", 15, "", False),
          ("1:25", "Break", 10, "", True), ("1:35", "Collocation (cont.)", 20, "Demo + A3", False), ("1:55", "Weighted residual", 40, "QR + A4", False), ("2:35", "To Galerkin", 25, "Exit ticket", False)]
D.content("session", "Session map · 180 minutes", "Five blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 5–8 minutes.", "An answer slide follows Activities 2–4; the exit ticket is answered next week.", "Activities 2–4 are the patterns of Assignment 1."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator and pen.", "The text, Chapter 1.", "A phone for the QR Explorer in Block 4 (about 2:15)."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture.")

# ---- block 1 ----------------------------------------------------------------------------------
D.divider("d1", "1", "What the finite element method is", "“Everything” for the engineer, “nothing” for the mathematician: an approximate solution of a differential equation.",
          "Block 1 · 0:00 – 0:20", section="Block 1: FEM as a solver of differential equations; the idea all numerical methods share; where bars appear in civil engineering",
          notes="Frame the course with the text’s opening: FEM is everything and nothing.")
D.content("everything", "Block 1 · the idea that organises the course", "FEM is “everything” — and FEM is “nothing”",
          row(D.card(D.h3("“Everything”") + D.p("Displacements, forces and stresses of structures far too complex for a closed-form solution: a bridge, a dam, a tall building.", 30), extra="flex:1"),
              D.card(D.h3("“Nothing”") + D.p("Only an approximate solution of an ODE or a PDE. FEM adds no mechanics; it is one more numerical method for differential equations.", 30), extra="flex:1"), align="stretch")
          + callout("The first view motivates the study. The second tells you how to study: every topic starts from the differential equation of the problem.", "why")
          + D.p("Formal description (text §1.1): split the domain into elements joined at nodes; interpolate the nodal unknowns with shape functions; force the residual to zero by a weighted residual method; assemble; impose the boundary conditions; solve.", 28, MUTED),
          notes="Read the formal description slowly. Every term in it will be met in the next two weeks: element, node, shape function, residual, weighted residual, assembly, boundary condition.")
D.content("family", "Block 1 · one idea, many methods", "All numerical methods convert the equation into simultaneous algebraic equations",
          D.eqpanel("d_family", maxw=1400, bg=WHITE)
          + row(D.card(D.h3("The continuous problem") + D.p("An ODE or PDE holds at infinitely many points, with boundary conditions at the ends.", 28), extra="flex:1"), ARROW,
                D.card(D.h3("The “equivalent” discrete problem") + D.p("A finite number of unknowns and as many algebraic equations, in matrix form, for a computer.", 28), extra="flex:1"), align="stretch")
          + D.eqpanel("b_kur", "(1.14)", maxw=900),
          notes="FEM, finite difference, boundary element and meshless methods differ in how; they share what. Today we show the what twice on the bar.")
D.content("civil", "Block 1 · where civil engineers meet the bar", "A member that carries only axial load",
          two_col(figbox(D.fig("fig_bar", width=820))
                  + D.p("Unknown: the axial displacement u(x). Data: E, A, L, the distributed load q(x) along the bar and the end load P.", 28),
                  D.card(D.h3("Bars in structures") + D.ul(["Every member of a pin-jointed truss (Week 4)", "A pile under a head load, resisted by skin friction q(x)", "Hangers and ties under their own weight", "Ground anchors with bond stress along them", "Columns, before buckling (Week 6)"], 28, gap=8)),
                  lw=900),
          notes="Ask for a show of hands: who has designed a truss member, a pile? The bar is not a toy problem; it is the first element of every frame program.")
D.activity("act1", 1, 5, "pairs · think and share", "Everything or nothing?",
           D.card(D.h3("Discuss") + D.ul(["Name two members of a building or a bridge that act as bars. For each, what is q(x), and which end is fixed?",
                                          "A software package gives a tip displacement of 9.4 μm for a 5 m steel bar. What would you check before trusting it?"], 30, gap=12), extra="width:1000px"),
           D.card(D.h3("Hint") + D.p("Think of what FEM is “nothing but”: if it solves a differential equation, what equation, and with which boundary conditions?", 28), extra="flex:1"),
           "Five minutes. Two pairs report.",
           notes="Expected: truss member (q = 0), pile (q = skin friction), hanger (q = self-weight). Checks: units, equilibrium of the reaction, order of magnitude PL/EA.")

# ---- block 2 ----------------------------------------------------------------------------------
D.divider("d2", "2", "The bar equation from equilibrium", "A slice dx, a Taylor series, equilibrium and Hooke’s law: the argument behind every equation of this course.",
          "Block 2 · 0:20 – 1:10", section="Block 2: the differential element, equilibrium, Hooke’s law, the ODE and its two kinds of boundary condition")
D.content("diffel", "Block 2 · the differential element", "The force changes across dx by an amount we do not know",
          two_col(figbox(D.fig("fig_diffel", width=760)) + D.eqpanel("b_taylor", colw=900, maxh=110),
                  D.card(D.h3("The argument") + D.ul(["The change of F across dx is unknown but continuous: a Taylor series represents it.", "For a small dx the higher-order terms are negligible: F + dF.", "The bar moves along x only, so only ΣF<sub>x</sub> = 0 is needed."], 28, gap=10)),
                  lw=900)
          + D.eqpanel("b_equil", "(2.1)–(2.2)", maxw=1300, bg=AMBER_PALE),
          notes="Spend time here. The same four steps give the beam equation, the equation of motion, the heat PDE and the plane-stress PDE.")
D.content("hooke", "Block 2 · Hooke’s law closes the equation", "Equilibrium + material + kinematics = the bar ODE",
          col(D.eqpanel("b_hooke", "(2.3)–(2.5)", maxw=1200), D.eqpanel("b_F", "(2.6)–(2.7)", maxw=1200), D.panel(D.eq("b_ode", maxw=700), "(2.8)", bg=AMBER_PALE, border=AMBER), gap=24)
          + callout("Units check: EA d²u/dx² is kN × m<sup>−1</sup>, the same as q (kN m<sup>−1</sup>).", "ok"),
          notes="Write the three relations, substitute, and box the ODE. It is the domain equation of this week and the next.")
D.content("bcs", "Block 2 · boundary conditions", "Two conditions for a second-order ODE — of two kinds",
          D.eqpanel("b_bc_types", maxw=1300)
          + row(D.card(D.h3("Cantilever bar") + D.eqpanel("b_bcs", "(1.2)–(1.3)", colw=760, maxh=90, bg=WHITE), extra="flex:1"),
                D.card(D.h3("Why the names") + D.p("Force conditions appear by themselves (“naturally”) after integration by parts next week; displacement conditions must be imposed, they are “essential”. At least one essential condition, or the bar slides as a rigid body.", 28), extra="flex:1"), align="stretch"),
          notes="Ask: what if both ends had force conditions? The bar could translate freely; u would not be unique.")
D.content("exact", "Block 2 · the exact solution, the yardstick", "Integrate twice; the two conditions fix the two constants",
          two_col(D.eqpanel("b_integrate", colw=900, maxh=150) + D.eqpanel("b_exact", "(1.4)", colw=900, maxh=100) + D.eqpanel("b_force_exact", colw=900, maxh=90),
                  figbox(D.fig("fig_bar_we", width=700))
                  + callout("The text’s (1.4) prints P + ql: read P + qL.", "warn", 26),
                  lw=900)
          + D.eqpanel("b_we_exact", maxw=1500, maxh=70, bg=WHITE),
          notes="Worked Examples 1.1, 1.2 and 2.1 all use this bar. F(0) = 20 kN: the support carries the whole load.")
D.activity("act2", 2, 8, "pairs · derive and solve", "A steel hanger under its own weight",
           D.card(D.h3("A hanger 4 m long hangs from a ceiling") + D.ul(["A = 5 × 10<sup>−4</sup> m², E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, γ = 77 kN m<sup>−3</sup>, 50 kN at the lower end; x down from the ceiling.",
                                                                "(a) What are q, P and the two boundary conditions? Which kind is each?", "(b) Find u(x), the elongation and the largest stress."], 30, gap=12), extra="width:1050px"),
           figbox(D.fig("fig_hanger", height=520)),
           "Eight minutes. Units: kN and m.",
           notes="Answer on the next slide. Students often forget that the self-weight is a distributed axial load.")
D.content("act2-reveal", "Activity 2 · answer", "The hanger is the cantilever bar turned vertical",
          two_col(D.eqpanel("x1_hang_q", colw=900, maxh=70) + D.eqpanel("x1_hang_u", colw=900, maxh=100) + D.eqpanel("x1_hang_tip", colw=900, maxh=80),
                  callout("u(0) = 0 is essential; EA du/dx = 50 kN at x = L is natural. The self-weight adds only 0.0031 mm to the 2.000 mm elongation.", "ok", 26),
                  lw=900)
          + D.eqpanel("x1_hang_F", maxw=1550, maxh=90, bg=WHITE),
          notes="Example 1 on the page works this in answer-scheme form with marks.")

# ---- block 3: collocation -----------------------------------------------------------------------
D.divider("d3", "3", "Collocation: guess, satisfy, force", "Pretend the exact solution is unknown: guess a polynomial, satisfy the boundary conditions, force the residual to zero at points.",
          "Block 3 · 1:10 – 1:55", section="Block 3: the guessed solution, the residual, collocation, the matrix system, Worked Example 1.1 and a software demo")
D.content("guess", "Block 3 · steps 1 and 2", "Guess with unknown constants, then satisfy the boundary conditions",
          col(D.eqpanel("b_guess", "(1.5)", maxw=1000), D.eqpanel("b_bc1", "(1.6)–(1.7)", maxw=1400), D.eqpanel("b_bc2", "(1.8)", maxw=1400), gap=22)
          + callout("Five unknowns, two equations so far. Three more are needed — from the domain equation.", "why"),
          notes="Ask the class how many equations are still missing before showing the callout.")
D.content("resid", "Block 3 · step 3", "The residual is not zero — so force it to zero at three points",
          D.eqpanel("b_resid", "(1.9)", maxw=1300)
          + two_col(D.eqpanel("b_colloc", "(1.11)", colw=760, maxh=160)
                    + D.p("The domain equation must hold everywhere, so we may evaluate it wherever we like; each point gives one algebraic equation.", 28),
                    D.eqpanel("b_kmat", "(1.13)", colw=840, maxh=440, bg=WHITE),
                    lw=760),
          notes="This is collocation. Grouped in matrix form, the five equations are the equivalent algebraic form of the ODE and its boundary conditions.")

D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push")

D.content("we11", "Block 3 · Worked Example 1.1", "With the numbers: the exact solution comes back",
          two_col(D.eqpanel("b_we11_k", "(1.16)", colw=900, maxh=360, bg=WHITE) + D.eqpanel("b_we11_a", "(1.17)", colw=900, maxh=110),
                  figbox(D.fig("fig_ue_we11", width=640))
                  + callout("Exact because the exact solution is a quadratic, which the quartic guess contains. In general the guess cannot contain it.", "warn", 26),
                  lw=900),
          notes="The next slide solves this system by computer. Emphasise that exactness here is a special case.")
D.content("demo", "Block 3 · software demo", "Worked Example 1.1 by computer",
          D.card(D.ul(["Explorer tab → Run the code in your browser → script ‘Collocation or WRM’ (fe_bar.py).",
                       "It builds [k] and {r} of (1.16) and (1.27) and solves them: a<sub>2</sub> = 2.5 × 10<sup>−6</sup>, a<sub>3</sub> = −1.25 × 10<sup>−7</sup>, a<sub>4</sub> = a<sub>5</sub> = 0, the hand solution.",
                       "The text’s §1.5 MATLAB listing does the same steps."], 28, gap=10)),
          notes="Five minutes, lecturer at the screen: run fe_bar.py and show the same a_i as the hand solution.")
D.activity("act3", 3, 8, "pairs · collocation by hand", "A cubic guess under a triangular load",
           D.card(D.h3("Data") + D.eqpanel("x2c_data", colw=1000, maxh=90, bg=WHITE)
                  + D.ul(["(a) Write R(x).", "(b) Write the four equations: u(0) = 0, EA du/dx|<sub>x=L</sub> = P, R(L/3) = 0, R(2L/3)&#160;=&#160;0.", "(c) Solve. Is the answer exact? Why?"], 30, gap=10), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("q = 6x/2 = 3x kN m<sup>−1</sup>, so R = 1000(2a<sub>3</sub> + 6a<sub>4</sub>x) + 3x.", 28), extra="flex:1"),
           "Eight minutes.",
           notes="Answer on the next slide; Example 2 on the page.")
D.content("act3-reveal", "Activity 3 · answer", "Exact again — because the residual is a straight line",
          two_col(D.eqpanel("x2c_eqs", colw=900, maxh=260) + D.eqpanel("x2c_sol", colw=900, maxh=60),
                  callout("A cubic guess leaves a residual linear in x; zero at two points means zero everywhere.", "ok", 26),
                  lw=900)
          + col(D.eqpanel("x2c_u", maxw=1200, maxh=78, bg=WHITE, pad="16px 40px"),
                D.eqpanel("x2c_exact", maxw=1300, maxh=80, bg=WHITE, pad="16px 40px"), gap=16),
          notes="Ask what a quadratic guess would give: a residual 2EA a3 + 3x that cannot vanish everywhere.")

# ---- block 4: weighted residual -----------------------------------------------------------------------
D.divider("d4", "4", "The weighted residual method", "Make integrals of the residual vanish instead of point values — the step from which FEM is built.",
          "Block 4 · 1:55 – 2:35", section="Block 4: weights, the integrated equations, Worked Example 1.2, the reaction property, when the guess is too simple")
D.content("area", "Block 4 · the idea", "If the residual should not exist, neither should its area",
          two_col(D.eqpanel("b_area", colw=700, maxh=110) + D.eqpanel("b_wrm_w", "(1.23)", colw=900, maxh=110)
                  + D.p("One integral gives one equation. Three independent weights, 1, x and x², give three.", 28),
                  figbox(D.fig("fig_wrm_weights", width=700)),
                  lw=900),
          notes="The integral spreads the error over the whole bar instead of pinning it at points.")
D.content("wrm", "Block 4 · the system and Worked Example 1.2", "Integrate term by term; the same answer as collocation for this load",
          D.eqpanel("b_wrm_res", "(1.24)", maxw=1300, maxh=150)
          + row(D.eqpanel("b_wrm_mat", "(1.26)", maxw=600, maxh=250), D.eqpanel("b_we12_k", "(1.27)", maxw=640, maxh=250, bg=WHITE), gap=24, align="center")
          + callout("Rows 3–5 of (1.26) are (1.24). Solved: a<sub>2</sub> = 2.5 × 10<sup>−6</sup>, a<sub>3</sub> = −1.25 × 10<sup>−7</sup>, a<sub>4</sub> = a<sub>5</sub> = 0, the exact solution again.", "ok", 26),
          notes="Same reason as before: the guess contains the exact solution.")
D.content("react", "Block 4 · what the weight 1 buys", "Overall equilibrium: the support force is exact for any guess",
          D.eqpanel("b_react", maxw=1600)
          + row(D.card(D.h3("Weight 1") + D.p("Force balance of the whole bar: support force = P + total distributed load.", 28), extra="flex:1"),
                D.card(D.h3("Weight x") + D.p("Moment balance about the support: makes the tip displacement exact as well.", 28), extra="flex:1"),
                D.card(D.h3("Collocation") + D.p("Neither: a few point values carry no global balance.", 28), extra="flex:1"), align="stretch"),
          notes="This is the property the finite element method inherits.")
D.content("para", "Block 4 · when the guess is too simple", "Parabolic load, quadratic guess: both approximate, one in equilibrium",
          D.eqpanel("b_para_a3", maxw=1400, maxh=110)
          + row(figbox(D.fig("fig_para_u", width=880)),
                col(D.eqpanel("b_para_tip", maxw=480, maxh=200),
                    D.p("Load q = q<sub>0</sub>(x/L)², guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x². Tip: −10.0% (collocation), −6.7% (WRM). Support force: 12.50 against 13.33 kN, which the weighted residual has exactly.", 26)), gap=24, align="start"),
          notes="Example 3 on the page works this in full.")
qr_lab(D, "qr", 10, "Bar Explorer: when the guess cannot hold the answer",
       ["Tab 1: parabolic load, degree 2: compare collocation and the weighted residual. Which has the exact support force?",
        "Tab 1: same case on the weighted residual: plot R(x). Where is it zero? What about its area?",
        "Tab 1: sine load, collocation: raise the degree until the tip error is below 0.1%."],
       [LABS["bar"]], "Pairs, one phone. The Explorer records the tasks on your Explorer tab too.",
       notes="Walk around. Expected: WRM 13.33 kN exact; R zero at L/√3; degree 6 for the sine load.")
D.activity("act4", 4, 6, "individual · one weighted residual", "Set up and solve one weighted residual",
           D.card(D.h3("A bar, L = 4 m, P = 5 kN, uniform q = 3 kN m<sup>−1</sup>") + D.ul(["Guess u = a<sub>1</sub> + a<sub>2</sub>x + a<sub>3</sub>x²; impose u(0) = 0 and EA du/dx|<sub>x=L</sub> = P.", "Write ∫<sub>0</sub><sup>L</sup> R dx = 0 and find EA·a<sub>3</sub> and EA·a<sub>2</sub>.", "Compare EA·a<sub>2</sub> with P + qL. Is u exact?"], 30, gap=10), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("R = EA d²u/dx² + q = 2EA a<sub>3</sub> + q, so ∫<sub>0</sub><sup>L</sup> R dx = 2EA a<sub>3</sub>L + qL.", 26), extra="flex:1"),
           "Six minutes.",
           notes="Answer: EA a3 = -q/2 = -1.5 kN/m; EA a2 = P + qL = 5 + 12 = 17 kN; exact, because a quadratic holds the exact solution of a uniform load.")
D.content("act4-reveal", "Activity 4 · answer", "A quadratic guess holds the exact solution of a uniform load",
          D.card(D.ul(["R = 2EA a<sub>3</sub> + q, so ∫<sub>0</sub><sup>L</sup> R dx = 2EA a<sub>3</sub>L + qL = 0 → EA a<sub>3</sub> = −q/2 = −1.5 kN m<sup>−1</sup>.",
                       "EA du/dx|<sub>x=L</sub> = P → EA a<sub>2</sub> = P − 2(EA a<sub>3</sub>)L = 5 + 12 = 17 kN = P + qL."], 30, gap=12))
          + callout("Exact: u = (17x − 1.5x²)/EA is (1.4) with P = 5 kN, q = 3 kN m<sup>−1</sup>, because the quadratic guess contains the exact solution.", "ok", 26),
          notes="Thirty seconds; then the exit ticket.")

# ---- block 5 -----------------------------------------------------------------------------------------
D.divider("d5", "5", "From weighted residuals to finite elements", "Three things are still missing; the Galerkin method of Part 2 supplies all three.",
          "Block 5 · 2:35 – 3:00", section="Block 5: the pipeline, what is still missing, a preview of Galerkin and the stiffness matrix; exit ticket and summary")
D.content("pipeline", "Block 5 · the pipeline", "One pipeline for every topic of the course",
          D.eqpanel("b_pipeline", maxw=1600)
          + row(D.card(D.h3("One polynomial for the whole bar") + D.p("Fits badly with steps, supports or point loads. FEM: simple pieces, elements, joined at nodes.", 28), extra="flex:1"),
                D.card(D.h3("Constants with no meaning") + D.p("a<sub>3</sub> = −1.25 × 10<sup>−7</sup>? FEM: shape functions, so the unknowns are nodal displacements.", 28), extra="flex:1"),
                D.card(D.h3("Conditions by hand") + D.p("FEM: force conditions appear by themselves; displacement conditions are imposed at the end.", 28), extra="flex:1"), align="stretch")
          + row(D.eqpanel("b_gal_guess", maxw=760, bg=WHITE), D.eqpanel("b_k_preview", maxw=520, bg=WHITE), gap=40, extra="justify-content:center"),
          notes="Preview only. Next week: shape functions, integration by parts, [k] = EA/L [1 −1; −1 1].")
D.activity("exit", 5, 5, "individual · exit ticket", "Three questions before you leave",
           D.card(D.h3("Questions") + D.ul(["Which boundary condition of the cantilever bar is natural, and which essential?",
                                            "A cubic guess is used. How many collocation points are needed?",
                                            "Which weight makes the support reaction exact in the weighted residual method, and why?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Answers next week") + D.p("Name and matric number on the sheet: for feedback, not marks.", 28), extra="flex:1"),
           "Five minutes.",
           notes="Answers: EA du/dx = P at x = L natural, u(0) = 0 essential; two points; w = 1, because ∫R dx = 0 is the force balance of the whole bar.")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: the Galerkin bar element",
          two_col(D.card(D.h3("Today in four lines") + D.ul(["ΣF<sub>x</sub> = 0 on a slice + Hooke → EA d²u/dx² = −q, (2.8).", "Natural (force) and essential (displacement) conditions; at least one essential.",
                                                              "Collocation: guess, satisfy the conditions, force R = 0 at points → [k]{u} = {r}.", "Weighted residual: ∫w R dx = 0; the weight 1 keeps the bar in equilibrium."], 28, gap=10)),
                  col(D.card(D.h3("Before Bar Part 2") + D.ul(["Read text §2.3–§2.6.", "Exercises on this part’s page (new numbers each attempt).", "Bar Explorer tasks 1–4 of Part 1 (Tab 1).", "Assignment 1 is released next week."], 28, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)),
                  lw=940),
          notes="Close on time.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
