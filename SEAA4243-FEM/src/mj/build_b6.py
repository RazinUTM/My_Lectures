"""Deck: Eigenproblems, Part 1 (Week 6): buckling. Built locally; run python3 build_b6.py (after eqs_buck.py and
figs_buck.py). Follows the notes of content_p16.py: the same equations (eqs_buck/) and figures (figs_buck/); every number
on a slide comes from code/fe_buckling.py through those files, and the activity answers in the speaker notes were checked
with fe_buckling (kG_beam, kG_integrated, buckling, euler, exact_loads, effective_length_factor).
P is positive in compression and the eigenproblem is ([K] - P[KG]){D} = 0; the text's printed "+P" is flagged as a slip."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b6"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_buck" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — Eigenproblems (Part 1)", "SEAA 4243 · Eigenproblems — Part 1", HERE / "eqs_buck", HERE / "figs_buck", eq_rep)
LABS["buckling"] = (PAGES + "buckling.html", "Buckling Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — §5.1–§5.2 and §5.5"
TIGHT = "20px 36px"   # panel padding for slides with several equation rows
KG = "K<sub>G</sub>"; kG = "k<sub>G</sub>"

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 6 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">Eigenproblems<br>Part 1 of 2 · Buckling</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">Ungoverned by the loads: the beam with a constant axial load, the stress stiffness matrix, and critical loads as eigenvalues of ([K] − P[{KG}]){{D}} = 0</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Week 6: buckling, the first of the two eigenproblems of the course. Until now the load vector decided the displacements; today the load vector is zero "
            "and the structure can still deform. The beam of Week 3 gains a constant axial load P. "
            "Three hours, four activities, the QR Explorer and an exit ticket, a break at about 1h25. Assignment 3 is released today.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last weeks in one slide, the course map, today’s outcomes and the plan")

D.content("recap", "Recap · Weeks 3 and 5", "The beam element, and the frame where axial force and bending stayed apart",
          D.eqpanel("k_kdef", "(5.77), (3.43)", maxw=1300, pad=TIGHT)
          + row(D.card(D.h3("Week 3 · the beam") + D.p("Hermite cubics N<sub>1</sub>…N<sub>4</sub> on w<sub>1</sub>, θ<sub>1</sub>, w<sub>2</sub>, θ<sub>2</sub>; EI d⁴w/dx⁴ = q; Galerkin with two integrations by parts gives the 4 × 4 [k] above.", 27), extra="flex:1"),
                D.card(D.h3("Week 5 · the frame") + D.p("The beam-column element put the bar and the beam side by side in one 6 × 6 matrix. The axial force N did not change the bending stiffness: the two were uncoupled.", 27), extra="flex:1"),
                D.card(D.h3("Today · they couple") + D.p("A compressive P acting on a bent member makes a moment. The bending stiffness becomes [k] − P[" + kG + "], and at the critical load it is used up.", 27), extra="flex:1"), align="stretch"),
          notes="Two minutes. Ask: how many dofs has a beam element, and what are they? (Four: w1, theta1, w2, theta2.) What is k22? (4EI/L.) "
                "In the frame of Week 5 the axial and bending parts sat in separate rows and columns of the 6 x 6 matrix: a large axial force did not make the member any softer in bending. "
                "That is the linear theory. Today we drop one assumption: equilibrium is written on the deflected member, so the axial force P has a lever arm and softens the beam. "
                "The [k] above is reused unchanged; one new matrix, [kG], is added.")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", True), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 6 opens the eigenproblems: buckling now, vibration next week",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("Today’s ODE is the beam’s with one more term.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24) + D.p("Today: the critical loads of a column as an eigenproblem.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · Assignment 2 (Week 4) · <b>Assignment 3 (released today)</b> · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute. Weeks 6 and 7 are the two eigenproblems: the same matrix problem ([K] - lambda[B]){D} = 0 with [B] the stress stiffness matrix today and the mass matrix next week. "
                "Assignment 3 is released today and uses this week's code and Explorer. The test is in Week 7.")

outs = ["Explain “ungoverned by the loads” and why a non-trivial solution of ([A] − λ[B]){d} = 0 needs a zero determinant.",
        "Derive EI d⁴w/dx⁴ + P d²w/dx² = q from a deflected slice, and Euler’s load of a pinned column from its homogeneous form.",
        "Derive ([k] − P[" + kG + "]){d} = 0 by Galerkin with the right sign, and evaluate entries of [" + kG + "].",
        "Assemble and solve for the critical loads and modes, and compare with π²EI/(KL)² and the effective length."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, §5.1–§5.2 and §5.5 (pp. 151–154 and 172–182), and follow Worked Example 5.2. Next week the same eigenproblem with the mass matrix: free vibration.", "why"),
          notes="Read the outcomes. Outcome 1 is block 1; outcome 2 is block 2; outcome 3 is block 3; outcome 4 is blocks 4 and 5.")

blocks = [("0:00", "Eigen&shy;problems", 20, "A1 · 5 min", False), ("0:20", "ODE from a slice", 30, "A2 · 8 min", False), ("0:50", "Galerkin, [k<sub>G</sub>]", 35, "A3 · 6 min", False),
          ("1:25", "Break", 10, "", True), ("1:35", "Critical loads", 25, "A4 · 8 min", False), ("2:00", "Worked Example 5.2", 30, "QR · 10 min", False),
          ("2:30", "Euler, convergence", 30, "A5 exit", False)]
D.content("session", "Session map · 180 minutes", "Five blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 5–8 minutes.", "Hints on the slide; we go through the answers together.", "Activities 3 and 4 are the hand steps of this part’s exercises."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator and pen.", "Your Week 3 notes: Hermite shape functions and [k].", "A phone for the QR Explorer in Block 4."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture. Block 4 (1:35 to 2:30) holds both the one-element hand calculation and Worked Example 5.2; the QR Explorer closes it.")

# ---- block 1: the eigenproblem ------------------------------------------------------------------
D.divider("d1", "1", "Ungoverned by the loads", "A straight column with no lateral load can still bend: deformation that no load vector decides.",
          "Block 1 · 0:00 – 0:20", section="Block 1: governed and ungoverned problems, the eigenproblem statement, trivial and non-trivial solutions",
          notes="Twenty minutes, one activity. The aim is the idea: an eigenproblem is a homogeneous system with a parameter, and it has a non-trivial solution only at special values of that parameter.")
D.content("ungoverned", "Block 1 · two kinds of problem", "The load decides the deflection — except when it does not",
          row(figbox(D.fig("fig_ungoverned", width=1000)),
              D.card(D.h3("Governed and ungoverned") + D.ul(["Statics: {R} decides {D}. Double the load, double the deflection.",
                                                            "Buckling: no lateral load, {R} = {0}. Yet at certain P a bent shape is in equilibrium too, of any size.",
                                                            "“Eigen” = own: the loads and shapes belong to the structure (E, I, L, supports)."], 27, gap=10), extra="flex:1"), gap=28, align="stretch")
          + D.eqpanel("k_static", maxw=1500, pad=TIGHT),
          notes="Draw a ruler between two fingers and push. Below a certain force it stays straight; above it, it bows sideways, although nothing pushes it sideways. "
                "In every problem so far the load vector decided the displacements. Here the load vector is zero and the structure deforms because of what it is: "
                "E, I, the length and the supports. Point at the amplitude in the right sketch: it is not fixed by anything.")
D.content("eigen", "Block 1 · the statement", "One standard form for both eigenproblems of the course",
          D.eqpanel("k_eig", "(5.1)", pad=TIGHT)
          + D.eqpanel("k_table", "Table 5.1", maxh=330, pad=TIGHT)
          + callout("The text prints ([A] + λ[B]){d} = 0 in (5.1) and ([K] + P[" + KG + "]){d} = 0 in Table 5.1. With P positive in compression the derivation gives a minus sign, as the vibration column already has. These slides use the minus sign throughout.", "warn", 26),
          notes="Square matrices [A] and [B] of known numbers and one unknown constant lambda. Buckling: [A] = [K], [B] = [KG], lambda = P. Vibration next week: [B] = [M], lambda = omega squared. "
                "The sign: block 3 shows where the minus comes from. The text's numbers are still right, because its MATLAB command eig([K],[KG]) solves [K]{d} = P[KG]{d}, which is the minus form.")
D.content("trivial", "Block 1 · trivial and non-trivial solutions", "{d} = {0} always works; anything else needs a zero determinant",
          D.eqpanel("k_trivial", "(5.2)", pad=TIGHT)
          + row(D.eqpanel("k_poly", "(5.3), (5.4)", pad=TIGHT),
                callout("An n × n problem has n roots, the eigenvalues: here the buckling loads P<sub>1</sub> &lt; P<sub>2</sub> &lt; …; the lowest is the critical load.", "why", 26), gap=24, align="stretch")
          + D.eqpanel("k_short", pad=TIGHT, bg=WHITE)
          + callout("The amplitude of a mode is genuinely undetermined. The text’s option (ii), used in this course: set one dof to 1.", "ok", 26),
          notes="{d} = 0 always solves a homogeneous system: no deformation, of no interest. A second solution needs a singular matrix. "
                "Expanding the determinant gives the characteristic polynomial; a 4 x 4 problem gives a quartic, which is what Worked Example 5.2 will produce. "
                "Each root put back gives a vector, but one equation is always missing: n equations, n + 1 unknowns. So we fix the size ourselves.")
D.activity("act1", 1, 5, "pairs · think and compute", "A column with no lateral load",
           D.card(D.h3("Discuss, then compute") + D.ul(["A straight pinned column carries an axial P and no lateral load. What is {R}? Which {D} always satisfies the equations?",
                                                       "For ([A] − λ[B]){d} = {0} with [A] = [2 −1; −1 2] and [B] = [I], find the two λ that allow {d} ≠ {0}.",
                                                       "For each λ, find {d} with d<sub>1</sub> = 1. Now double {d}: are the equations still satisfied? What does that say about the amplitude?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("|[A] − λ[I]| = (2 − λ)² − 1. Set it to zero, then put each root back into the first row to get d<sub>2</sub>.", 28), extra="flex:1"),
           "Five minutes. Two pairs report.",
           notes="Answer: {R} = {0}; {D} = {0} (the straight column) always works, the trivial solution. "
                 "(2 - lambda)^2 - 1 = 0 gives lambda = 1 and 3. lambda = 1: first row (2 - 1)d1 - d2 = 0, so {d} = {1, 1}; lambda = 3: -d1 - d2 = 0, so {d} = {1, -1}. "
                 "Doubling {d} still satisfies the equations, because the system is homogeneous: the amplitude is undetermined and only the shape and lambda belong to the structure. "
                 "In buckling lambda is P and the lowest root is the critical load.")

# ---- block 2: the ODE --------------------------------------------------------------------------
D.divider("d2", "2", "The beam equation with an axial load", "Draw the slice deflected: the compressive P gains a lever arm dw, and the beam of Week 3 gains a term P&nbsp;d²w/dx².",
          "Block 2 · 0:20 – 0:50", section="Block 2: the deflected slice, equilibrium, EI d^4w/dx^4 + P d^2w/dx^2 = q, the buckling statement, Euler from the ODE",
          notes="Thirty minutes, one activity. Students derive the moment equation themselves from the slice; the next slides close the ODE and solve it for a pinned column.")
D.activity("act2", 2, 8, "pairs · derive", "Moments on a deflected slice",
           D.card(D.h3("The slice of text Fig. 5.5, in the signs of Week 3")
                  + D.p("P is the same on both faces: no axial load acts along the member. Over dx the right face rises dw. Vertical equilibrium is that of Week 3:", 27)
                  + D.eq("k_equil_v", maxw=836)
                  + D.ul(["(a) Take ΣM<sub>n</sub> = 0 about point n on the right face. Which term is new?",
                          "(b) Divide by dx, differentiate once, and use dV/dx = q.",
                          "(c) Put M = EI d²w/dx². Write the ODE, and its form when q = 0."], 29, gap=10), extra="width:900px"),
           col(figbox(D.fig("fig_slice", width=660)),
               D.card(D.h3("Hint") + D.p("The left-hand P has a lever arm dw about n. Drop q dx²/2: it is of order dx².", 27)), gap=24, extra="flex:1"),
           "Eight minutes. Units: kN and m.",
           notes="Answer on the next slide: -M + (M + dM) - V dx - q dx^2/2 + P dw = 0, so dM/dx + P dw/dx = V (5.67). Differentiating and using dV/dx = q: d^2M/dx^2 + P d^2w/dx^2 = q (5.68). "
                 "With M = EI d^2w/dx^2: EI d^4w/dx^4 + P d^2w/dx^2 = q (5.70); with q = 0, EI d^4w/dx^4 + P d^2w/dx^2 = 0 (5.71). "
                 "Common slips: expanding P as P + dP (it is constant here, unlike the bar of Week 1), and forgetting the slice must be drawn deflected for P to have a lever arm.")
D.content("ode", "Activity 2 · answer", "EI d⁴w/dx⁴ + P d²w/dx² = q: the beam with a constant axial load",
          D.eqpanel("k_equil_m", "(5.65), (5.67)", pad=TIGHT)
          + row(D.eqpanel("k_M2", "(5.68)", pad=TIGHT), D.eqpanel("k_curv", "(5.69)", pad=TIGHT),
                D.panel(D.eq("k_ode"), "(5.70)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=20, extra="justify-content:center")
          + row(D.panel(D.eq("k_ode0"), "(5.71)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                callout("The text draws w and q down, so its (5.66), (5.67) and (5.69) carry other signs; they cancel and (5.70) is the same.", "warn", 26), gap=24, align="center"),
          notes="(5.70) is still a bending problem: with q not zero the deflection is governed by q, amplified by P (block 4 shows how much). "
                "The buckling statement is the homogeneous part (5.71), with P now the unknown. As an eigenproblem it needs no force conditions; the essential conditions of the supports are all the finite element method needs.")
D.content("euler", "Block 2 · Euler from the ODE", "Solve (5.71) for a pinned column: the eigenproblem in miniature",
          D.eqpanel("k_gen", pad=TIGHT)
          + row(D.eqpanel("k_pp", pad=TIGHT),
                callout("A pin holds w and carries no moment: w = 0 and d²w/dx² = 0 at both ends. Four conditions, four constants.", "why", 26), gap=24, align="stretch")
          + row(D.panel(D.eq("k_euler_n"), bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                callout("Either a<sub>1</sub> = 0, the straight column, or sin kL = 0 — only at the loads P<sub>n</sub>, and then a<sub>1</sub> is free. P<sub>1</sub> = π²EI/L² is Euler’s load; FE gives the same picture as a matrix.", "ok", 26), gap=24, align="stretch"),
          notes="k^2 = P/EI turns (5.71) into an ODE with constant coefficients; the general solution has four constants. Pinned ends give a2 = a4 = a3 = 0 and a1 sin kL = 0. "
                "This is exactly the trivial / non-trivial choice of block 1: the 'determinant' here is sin kL. "
                "The higher loads need the column held at the inflection points of the lower modes. Keep pi^2 EI/L^2 = 16 449.3 kN for the worked example's column in mind.")

# ---- block 3: Galerkin ---------------------------------------------------------------------------
D.divider("d3", "3", "Galerkin: [k] and the stress stiffness [k<sub>G</sub>]", "The Hermite cubics of Week 3, one more integration by parts, and a minus sign the text loses.",
          "Block 3 · 0:50 – 1:25", section="Block 3: the Hermite guess, residual and weights, integration by parts, the element eigenproblem, [k] and [kG]",
          notes="Thirty-five minutes, one activity. Everything is Week 3 except the term P d^2w/dx^2, which is integrated by parts once.")
D.content("galerkin", "Block 3 · the guess, the residual, the weights", "One beam element: Hermite cubics on w<sub>1</sub>, θ<sub>1</sub>, w<sub>2</sub>, θ<sub>2</sub>",
          row(D.eqpanel("k_interp", "(5.72)", maxw=720, pad=TIGHT), D.eqpanel("k_resid", "(5.73)", maxw=520, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(D.eqpanel("k_N", "(3.19)", maxh=190, pad=TIGHT, bg=WHITE),
                callout("The same N<sub>i</sub> as Week 3: each is 1 at its own dof and 0 at the other three.", "why", 26), gap=24, align="stretch")
          + D.eqpanel("k_weight", "(5.74)", pad=TIGHT),
          notes="The guess is the Hermite interpolation of Week 3. Substituted into (5.71) it leaves a residual. Galerkin: weight the residual with each shape function in turn, four equations for the four dofs. "
                "The dofs d_j are constants and come out of the integral.")
D.content("ibp", "Block 3 · integration by parts", "Twice on EI d⁴w/dx⁴, as in Week 3 — once on P d²w/dx², and watch the sign",
          D.eqpanel("k_ibp4", pad=TIGHT)
          + D.panel(D.eq("k_ibpP"), bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(callout("The text’s (5.75), (5.76), (5.83), (5.84), (5.87), (5.88) and Exercise 5.1 print “+P”. Integration by parts gives −P, so for a compressive P the statement is ([k] − P[" + kG + "]){d} = 0.", "warn", 26),
                callout("With “+P” every buckling load would come out negative, a tension. eig([K],[" + KG + "]) solves [K]{d} = P[" + KG + "]{d}, the minus form.", "ok", 26), gap=24, align="stretch"),
          notes="Work the second integration on the board: integral of u dv = [u v] - integral of v du with u = N_i and dv = P (d^2N_j/dx^2) dx. The minus sign in maroon is the whole point. "
                "Ask: if the text's plus sign were right, what sign would the buckling loads have? (Negative: tension, which cannot buckle a column.)")
D.content("matrices", "Block 3 · the element eigenproblem", "Collect the integrals: [k] of Week 3 and the new [k<sub>G</sub>]",
          row(D.eqpanel("k_weak", "(5.75)", maxw=820, pad=TIGHT),
              col(D.panel(D.eq("k_eig_el"), "(5.76)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                  callout("No force or couple is applied: the boundary terms vanish at a free end and are reactions on struck dofs at a support.", "why", 26), gap=20, extra="flex:1"), gap=24, align="stretch")
          + row(D.eqpanel("k_kGdef", "(5.78)", maxw=520, pad=TIGHT), D.panel(D.eq("k_kG", maxw=700), "(5.82)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=24, extra="justify-content:center"),
          notes="The first integral is the beam stiffness matrix of Week 3, the recap slide. The second has no EI: it is the stress (geometric) stiffness matrix. "
                "Read [k] - P[kG] as the stiffness of the element under P: compression subtracts stiffness. "
                "Checks on [kG]: symmetric; [kG]{1, 0, 1, 0} = {0}, a rigid translation: columns 1 and 3 cancel in every row (36 - 36, and 3L - 3L); its entries are in 1/m, dimensionless or in m (36/30L, 3L/30L, 4L^2/30L), so P[kG] has the units of [k] entry by entry: kN/m, kN, kN m. "
                "As the text says, the integrations by parts here lower the continuity needed of N_i; they do not bring in force conditions.")
D.activity("act3", 3, 6, "pairs · integrate", "Two entries of [k<sub>G</sub>] by integration",
           D.card(D.h3("The Hermite shape functions (3.19)") + D.eq("k_N", maxw=900)
                  + D.ul(["(a) Differentiate N<sub>1</sub> and N<sub>3</sub>. How are dN<sub>1</sub>/dx and dN<sub>3</sub>/dx related?",
                          "(b) Evaluate k<sub>G13</sub> = ∫<sub>0</sub><sup>L</sup> (dN<sub>1</sub>/dx)(dN<sub>3</sub>/dx) dx and compare with (5.82).",
                          "(c) Evaluate k<sub>G22</sub> = ∫<sub>0</sub><sup>L</sup> (dN<sub>2</sub>/dx)² dx; then both entries for L = 2 m."], 29, gap=10), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("N<sub>3</sub> = 1 − N<sub>1</sub>, so dN<sub>3</sub>/dx = −dN<sub>1</sub>/dx. With u = x/L, dx = L du and ∫<sub>0</sub><sup>1</sup> u²(1 − u)² du = 1/30.", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer: dN1/dx = -6x/L^2 + 6x^2/L^3 and dN3/dx = -dN1/dx. kG13 = -(36/L^6) integral of x^2 (L - x)^2 dx = -(36/L^6)(L^5/30) = -36/(30L), as in (5.79)-(5.81). "
                 "dN2/dx = 1 - 4x/L + 3x^2/L^2; kG22 = L integral of (1 - 4u + 3u^2)^2 du = 4L/30 = 2L/15. "
                 "For L = 2 m: kG13 = -0.600 and kG22 = 0.267, the entries of (5.85) used in Worked Example 5.2 (checked with fe_buckling.kG_integrated).")

D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push",
      notes="Ten minutes. After the break: the eigenproblem assembled and solved, first one element by hand, then Worked Example 5.2.")

# ---- block 4: critical loads, modes and Worked Example 5.2 -----------------------------------------
D.divider("d4", "4", "Critical loads and modes", "Set the determinant to zero: one element by hand, the lateral load that shows why, then Worked Example 5.2 assembled, solved and checked.",
          "Block 4 · 1:35 – 2:30", section="Block 4: one element by hand, the lateral-load amplification, Worked Example 5.2 assembled, solved and checked; QR Explorer",
          notes="Fifty-five minutes: one activity, the worked example and the QR Explorer. The pipeline is the one of Weeks 2 to 5; only the last step changes: instead of solving [K]{D} = {R}, find the P that make the determinant zero.")
D.activity("act4", 4, 8, "pairs · one element by hand", "A pinned–pinned column as one element",
           D.card(D.h3("L = 4 m, EI = 26&nbsp;666.7 kN m², pinned at both ends")
                  + D.p("Assemble, strike the held dofs, then set the determinant to zero, (5.83)–(5.84):", 27) + D.eq("k_eigK", maxw=900)
                  + D.p("Striking rows and columns 1 and 3 of (5.77) and (5.82) leaves", 27)
                  + D.eq("k_one", maxw=960)
                  + D.ul(["(a) Why are w<sub>1</sub> and w<sub>2</sub> struck, and not θ<sub>1</sub>, θ<sub>2</sub>?",
                          "(b) Find both P in terms of EI/L², then in kN.",
                          "(c) Find each mode {θ<sub>1</sub>, θ<sub>2</sub>} with θ<sub>1</sub> = 1 and sketch it. Compare P<sub>1</sub> with π²EI/L²."], 29, gap=10), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("With μ = PL²/(30EI) the matrix is (EI/L)[4&nbsp;−&nbsp;4μ, 2&nbsp;+&nbsp;μ; 2&nbsp;+&nbsp;μ, 4&nbsp;−&nbsp;4μ]. Its determinant is a difference of two squares.", 28), extra="flex:1"),
           "Eight minutes.",
           notes="Answer on the next slide. (a) A pin holds the deflection and leaves the rotation free. "
                 "(b) (4 - 4mu)^2 - (2 + mu)^2 = 0 gives 4 - 4mu = +(2 + mu), mu = 2/5, P1 = 12EI/L^2 = 20 000 kN; or 4 - 4mu = -(2 + mu), mu = 2, P2 = 60EI/L^2 = 100 000 kN. "
                 "(c) P1: {1, -1}, a single bow; P2: {1, 1}, an S shape. Euler pi^2 EI/L^2 = 16 449.3 kN: one element is 21.6% high; P2 against 4 pi^2 EI/L^2 = 65 797.4 kN is 52.0% high (fe_buckling.buckling(1, ...)).")
D.content("onel", "Activity 4 · answer", "Two dofs, two loads, two modes — and one element is too stiff",
          figbox(D.fig("fig_onel", width=1000))
          + D.panel(D.eq("k_one_P"), bg=AMBER_PALE, border=AMBER, pad=TIGHT),
          notes="With mu = PL^2/(30EI): (4 - 4mu)^2 - (2 + mu)^2 = 0, so 4 - 4mu = +-(2 + mu), mu = 2/5 or 2. The roots in increasing order are the buckling loads; the lowest is the critical load, the one that matters in design. "
                "Mode 1, rotations opposite, is a single bow close to the half sine; mode 2, rotations equal, is the S of the full sine. "
                "An assumed shape is always stiffer than the real one, so both loads are high. Block 5 shows the error vanishing quickly as elements are added.")
D.content("amp", "Block 4 · why the load is critical", "A small lateral load shows why: P amplifies the deflection",
          row(D.eqpanel("k_amp", maxh=190, pad=TIGHT), D.eqpanel("k_amp_n", maxh=190, pad=TIGHT, bg=WHITE), gap=24, align="stretch", extra="justify-content:center")
          + row(figbox(D.fig("fig_amp", width=940)),
                callout("The deflection doubles at 0.5 P<sub>cr</sub> and grows twenty-fold at 0.95 P<sub>cr</sub>, whatever q is. At P<sub>cr</sub> the matrix is singular: {D} ≠ {0} with {R} = {0}, the buckling mode. Real, crooked columns follow the left curve and fail before P<sub>cr</sub>.", "ok", 26),
                gap=24, align="center"),
          notes="This answers the opening question: why a non-trivial solution with no load. Solve (5.70) instead of (5.71): ([K] - P[KG]){D} = {R}. As P rises the same q gives more deflection, because [K] - P[KG] is being used up. "
                "The determinant ratio is the product of (1 - P/Pi): it reaches zero at P1. Two elements reach P1 at 1.0075 Pcr, so they give 17.56 instead of 20.07 at 0.95 Pcr.")
D.content("we-a", "Block 4 · Worked Example 5.2 · data and assembly", "Two elements of 2 m; node 2 collects from both",
          two_col(figbox(D.fig("fig_we52", width=460))
                  + D.card(D.h3("Data") + D.p("E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴, EI = 26&nbsp;666.7 kN m², L = 4 m, L<sub>e</sub> = 2 m.", 24)
                           + D.p("K(1:4,1:4) += k<sup>1</sup>; K(3:6,3:6) += k<sup>2</sup>.", 24, MUTED), pad=24, gap=10),
                  D.eqpanel("k_we_K", "(5.57)", maxh=245, pad=TIGHT) + D.eqpanel("k_we_KG", "(5.86)", maxh=245, pad=TIGHT),
                  lw=560, gap=36),
          notes="Both elements are 2 m long, so they share [k] (5.55) and [kG] (5.85). Node 2 collects from both: K33 = 4.00 + 4.00, K44 = 5.33 + 5.33 (x 10^4), KG33 = 0.600 + 0.600, KG44 = 0.267 + 0.267 and KG34 = -0.100 + 0.100 = 0. "
                "A slip in the MATLAB listing: it types I = 1.333e-4, which gives P3 = 2.14e5 instead of the printed 2.15e5; a 0.2 m square has I = 1.3333e-4, which reproduces every printed load. "
                "The listing also labels kg1 and kg2 'Consistent Mass Matrix', a comment copied from the vibration code.")
D.content("we-b", "Block 4 · Worked Example 5.2 · supports and roots", "Strike D<sub>1</sub> and D<sub>5</sub>; four free dofs give four buckling loads",
          D.eqpanel("k_we_red", "(5.88)", maxh=370, pad=TIGHT)
          + row(D.panel(D.eq("k_we_P", maxh=170), "(5.89)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                D.eqpanel("k_we_anti", maxw=800, pad=TIGHT, bg=WHITE), gap=24, align="stretch", extra="justify-content:center"),
          notes="The pins hold the deflections at nodes 1 and 3; the rotations stay free (MATLAB fv = [2 3 4 6]). The reduced eigenproblem is written here with the correct minus sign. The characteristic polynomial is P^4 - 7.1111e5 P^3 + 1.4649e11 P^2 - 9.1022e15 P + 1.1378e20 = 0. "
                "P1 = 16 573.1 kN is the critical load. The others need the column to be braced at the inflection points of the lower modes. "
                "Two loads check by hand (right panel): modes 2 and 4 have D3 = w2 = 0, so each half buckles as one pinned-pinned element of 2 m and Activity 4 gives 12EI/Le^2 = 80 000 kN and 60EI/Le^2 = 400 000 kN, exactly.")
D.content("we-c", "Block 4 · Worked Example 5.2 · the modes", "Each load put back with D<sub>2</sub> = 1 gives its mode",
          row(D.eqpanel("k_we_modes", maxh=220, pad=TIGHT),
              callout("Modes 1 and 3 are symmetric (D<sub>4</sub> = θ<sub>2</sub> = 0); modes 2 and 4 antisymmetric (D<sub>3</sub> = w<sub>2</sub> = 0). Two elements fit one cubic per half, so modes 3 and 4 are rough; eight elements put all four on the sine waves.", "why", 26),
              gap=24, align="stretch")
          + figbox(D.fig("fig_modes_s", width=1500)),
          notes="Read the table column by column: mode 1 is a single bow (D3 = w2 = 1.2757 at mid-height), mode 2 an S with node 2 fixed in place, and so on. "
                "The amplitude was fixed by D2 = 1; the figure scales each mode to max |w| = 1, like the text's Fig. 5.7. "
                "The figure: two elements can place only one cubic in each half, so modes 3 and 4 are rough; eight elements put all four on the exact sine waves.")
D.content("we-d", "Block 4 · Worked Example 5.2 · validation", "Two elements give the critical load within 0.75%",
          D.panel(D.eq("k_we_euler"), bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + D.eqpanel("k_t53", "Table 5.3", maxh=262, pad=TIGHT, bg=WHITE)
          + row(callout("Table 5.3 heads its column “P (N)”: with E in kN m<sup>−2</sup> and m, P is in kN. Mode 1 by 8 elements and exact are both 1.64 × 10<sup>4</sup> to three figures; the printed 1.65 × 10<sup>4</sup> is a double rounding.", "warn", 26),
                callout("Higher modes need more elements: mode 4 is 52.0%, 21.6% and 0.75% high with 2, 4 and 8 elements.", "ok", 26), gap=24, align="stretch"),
          notes="Read Table 5.3 down the columns: every finite element load is above the exact one, and the error falls quickly with more elements. "
                "Read it across the rows: the higher the mode, the more elements it needs, because it has more half-waves to fit. "
                "One more check, for the engineer: sigma = Pcr/A = 16 449/0.04 = 411 MPa, above the yield stress of ordinary structural steel. This stocky column would squash before it buckled.")
qr_lab(D, "qr", 10, "Buckling Explorer: the eigenproblem live",
       ["Tab 1: press <b>Worked Example 5.2</b>. Read the four buckling loads and {d} of mode 1. Which two modes have D<sub>3</sub> = 0?",
        "Tab 2: put a small lateral load on the column and raise P to 0.95 P<sub>cr</sub>. How many times the P = 0 deflection? What does det([K] − P[" + KG + "]) do?",
        "Tab 1: take 8 elements and go through the four supports. Which effective length factor K does each give?"],
       [LABS["buckling"]], "Pairs, one phone. The Explorer records the tasks on your Explorer tab too. Task 4 (Tab 3, convergence) is for Block 5 and home.",
       notes="Walk around. Expected: P = 16 573.1, 80 000, 214 538 and 400 000 kN; mode 1 {1, 1.2757, 0, -1}; modes 2 and 4 have D3 = 0. "
             "Tab 2: 20.07 times the P = 0 deflection at 0.95 Pcr (exact; 17.56 with two elements, 20.06 with eight); the determinant falls to zero at P1. "
             "Tab 1, 8 elements: K = 1, 2, 0.699 and 0.5 (P1 = 16 449.9, 4112.34, 33 655.8 and 65 831.1 kN). The third task leads into block 5.")

# ---- block 5: Euler, effective length and convergence -------------------------------------------------
D.divider("d5", "5", "Euler, the effective length and convergence", "Four classical columns against π²EI/(KL)², loads that converge from above, and what linear buckling does not tell you.",
          "Block 5 · 2:30 – 3:00", section="Block 5: effective length of four columns, convergence with h^4 from above, limits; exit ticket and summary",
          notes="Thirty minutes including the exit ticket and summary.")
cases = table(["Ends (node 1, last node)", "Characteristic equation", "K = π/z<sub>1</sub>", "P<sub>1</sub> exact (kN)", "P<sub>1</sub> FE, 8 el. (kN)"],
              [["pinned–pinned", "sin z = 0", "1", "16&nbsp;449.3", "16&nbsp;449.9"],
               ["fixed–free", "cos z = 0", "2", "4112.34", "4112.34"],
               ["fixed–pinned", "tan z = z", "0.6992", "33&nbsp;651.2", "33&nbsp;655.8"],
               ["fixed–fixed", "2(1 − cos z) − z sin z = 0", "0.5", "65&nbsp;797.4", "65&nbsp;831.1"]], [24, 30, 14, 16, 16], size=24)
D.content("cases", "Block 5 · the effective length", "L<sub>eff</sub> = KL: the length of the equivalent pinned column",
          row(D.eqpanel("k_euler", pad=TIGHT),
              callout("L<sub>eff</sub> is the distance between the inflection points of the mode, where M = EI d²w/dx² = 0. P ∝ 1/K²: fixed–fixed carries 16 times the fixed–free load.", "why", 26), gap=24, align="stretch")
          + row(col(cases, D.p("z = kL = L√(P/EI); EI and L of Worked Example 5.2. Design tables round K = 0.6992 to 0.7 (33&nbsp;570.1 kN, 0.24% lower).", 24, MUTED), gap=16, extra="flex:1"),
                figbox(D.fig("fig_cases", width=800)), gap=28, align="start"),
          notes="Solving (5.71) with the conditions of each pair of ends (fixed: w = dw/dx = 0; pinned: w = d^2w/dx^2 = 0; free: d^2w/dx^2 = 0 and EI d^3w/dx^3 + P dw/dx = 0) gives a characteristic equation in z; its first root sets K. "
                "Read K off the modes in the figure: the fixed-free column is half of a pinned column of length 2L (K = 2); the fixed-fixed mode has inflection points at L/4 and 3L/4 (K = 0.5). "
                "Every FE load in the last column is a little above the exact one.")
D.content("conv", "Block 5 · convergence · table: pinned–pinned", "Halve the elements and the error falls towards 1/16 — always from above",
          row(D.eqpanel("k_conv", maxh=330, pad=TIGHT, bg=WHITE), figbox(D.fig("fig_conv", width=920)), gap=28, align="center")
          + row(D.eqpanel("k_h4", maxw=900, pad=TIGHT),
                callout("Linear buckling gives the elastic load of a perfectly straight column. Stocky columns yield first (411 MPa here); real columns are crooked. Design codes use P<sub>cr</sub> as one input.", "warn", 26), gap=24, align="stretch"),
          notes="The ratio tends to 16 = 2^4: the error is proportional to h^4. The Hermite cubics restrict the shapes the column may take, which makes the model stiffer than the real column, "
                "so every FE load is an upper bound and the loads converge from above. Higher modes have more half-waves to fit: a rule of thumb from these numbers is two elements per half-wave for about 1%. "
                "Ask: a student reports a two-element load below Euler's. What went wrong? (A slip: most often the sign of P or a wrong kG entry.)")
D.activity("exit", 5, 5, "individual · exit ticket", "Effective lengths",
           D.card(D.h3("Four columns, each EI = 20&nbsp;000 kN m² and L = 3 m") + D.ul(["(a) Give K and L<sub>eff</sub> for pinned–pinned, fixed–free, fixed–pinned and fixed–fixed.",
                                                                                   "(b) Find P<sub>cr</sub> of the fixed–free column. How many times larger is the fixed–fixed one?",
                                                                                   "(c) Two elements give 16&nbsp;573 kN for a column whose Euler load is 16&nbsp;449 kN. Can a finer mesh give less than 16&nbsp;449 kN? Why?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("L<sub>eff</sub> is the distance between inflection points (M = 0). P<sub>cr</sub> = π²EI/(KL)² ∝ 1/K². Name and matric number on the sheet: for feedback, not marks.", 28), extra="flex:1"),
           "Five minutes.",
           notes="Answers: (a) K = 1, 2, 0.699 (0.7 in design) and 0.5; Leff = 3, 6, 2.10 and 1.5 m. "
                 "(b) fixed-free Pcr = pi^2 (20 000)/6^2 = 5483 kN; fixed-fixed is 16 times larger, 87 730 kN (fe_buckling.exact_loads). "
                 "(c) No: the Hermite FE loads converge from above (an upper bound), with error proportional to h^4; the assumed cubic shapes make the model stiffer.")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: free vibration, the other eigenproblem",
          two_col(D.card(D.h3("Today in four lines") + D.ul(["{R} = {0}: |[K] − P[" + KG + "]| = 0 for a non-trivial {D}; one dof of each mode set to 1.", "EI d⁴w/dx⁴ + P d²w/dx² = q (5.70); buckling: EI d⁴w/dx⁴ + P d²w/dx² = 0 (5.71).",
                                                              "[" + kG + "] = ∫(dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx) dx = (1/30L)[36 3L −36 3L; …] (5.82); the text’s +P is a slip.", "Worked Example 5.2: P<sub>1</sub> = 16&nbsp;573.1 kN, 0.75% above π²EI/L²; K = 1, 2, 0.699, 0.5."], 28, gap=10))
                  + D.eqpanel("k_next", maxw=820, pad=TIGHT, bg=WHITE),
                  col(D.card(D.h3("Before vibration") + D.ul(["Assignment 3, released today.", "Exercises on this part’s page (new numbers each attempt).", "Buckling Explorer tasks 1–4.", "Read text §5.3–§5.4 and §5.6 (pp. 154–171 and 182–192)."], 28, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)),
                  lw=940),
          notes="Close on time. Next week the same eigenproblem with the mass matrix in place of [KG] and omega squared in place of P. Assignment 3 is released today; the test is in Week 7.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
