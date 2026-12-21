"""Deck: 1D Beam Element (Week 3). Built locally; run python3 build_b3.py (after eqs_beam.py and figs_beam.py).
Every number on a slide is printed by code/fe_beam.py (equations via eqs_beam.py check_numbers(); the activity answers in
the speaker notes were computed with the same module)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b3"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_beam" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — 1D Beam Element (Week 3)", "SEAA 4243 · 1D Beam Element — Week 3", HERE / "eqs_beam", HERE / "figs_beam", eq_rep)
LABS["beam"] = (PAGES + "beam.html", "Beam Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — Chapter 3"
ARROW = f'<p style="font-size:56px;font-weight:600;color:{AMBER};align-self:center">→</p>'
TIGHT = "20px 36px"   # panel padding for slides with several equation rows

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 3 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">1D Beam Element</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">The Euler–Bernoulli beam: the ODE from equilibrium, Hermite shape functions, two integrations by parts, [k] and {{q}}, assembly and the worked example</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Weeks 1 and 2 built the bar element. Today the same pipeline gives the beam element: a fourth-order ODE, two dofs per node, two integrations by parts. "
            "Three hours, five short activities and the QR Explorer, a break at about 1h25. The beam element is used again in the frame (Week 5) and in buckling (Week 6).",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last two weeks in one slide, the course map, today’s outcomes and the plan")

compare = table(["", "Bar (Weeks 1–2)", "Beam (today)"],
                [["Domain equation", "EA d²u/dx² = −q · second order", "EI d⁴w/dx⁴ = q · fourth order"],
                 ["Conditions per end", "one: u or F", "two: w or V, and θ or M"],
                 ["Dofs per node", "one: u", "two: w and θ = dw/dx"],
                 ["Shape functions", "linear, C<sup>0</sup>", "Hermite cubics, C<sup>1</sup>"],
                 ["Integration by parts", "once; [k] is 2 × 2", "twice; [k] is 4 × 4"]], [26, 37, 37], size=24)
D.content("recap", "Recap · Bar Weeks 1–2", "The bar element in one slide, and what changes today",
          D.eqpanel("d_bar_recap", maxw=1500, pad=TIGHT)
          + row(col(compare, extra="flex:1"),
                col(callout("Same pipeline: guess with shape functions, weight the residual with N<sub>i</sub>, integrate by parts, assemble, strike the supports, solve, recover {b}.", "why", 26),
                    callout("New today: a rotation at every node, and a second integration by parts that brings out the end moments.", "ok", 26), gap=20, extra="width:620px"),
                gap=32, align="start")
          + D.eqpanel("d_pipeline", maxw=1500, bg=WHITE, pad=TIGHT),
          notes="Two minutes. Ask a student to read the bar row of the table, then ask what they expect for the beam before showing the right column. "
                "The pipeline at the bottom is the plan of the whole session: block 1 the ODE, block 2 the shape functions, block 3 the two integrations by parts, block 4 [k] and {q}, block 5 assembly and the worked example.")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", True),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", False)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 3 closes CLO1: the last element formulated from its ODE",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("Today: the beam.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24) + D.p("The frame element is today’s beam plus the bar, rotated.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · Assignment 2 (Week 4) · Assignment 3 (Week 6) · Test (Week 7).", 28), extra="flex:1"), align="stretch"),
          notes="One minute. Week 3 is the last week of CLO1: after today students can formulate any 1D element from its ODE. "
                "Week 4 rotates the bar into a truss member; Week 5 joins today’s beam and the bar into the frame element; Week 6 adds the geometric stiffness for buckling.")

outs = ["Derive EI d⁴w/dx⁴ = q from the equilibrium of a slice and M = EI d²w/dx², and classify the four boundary conditions as essential (w, θ) or natural (V, M).",
        "Derive the Hermite shape functions from a cubic and its nodal deflections and slopes, and explain why a beam needs C¹ continuity.",
        "Apply Galerkin with two integrations by parts to obtain [k]{d} = {q} + {b}; evaluate [k] and the consistent loads.",
        "Assemble, impose supports, solve, and recover reactions, end forces, M and V; explain why EI d²w/dx² is poor at element ends."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, Chapter 3 (pp. 65–100). Outcome 4 is the pattern of the beam questions in the Test (Week 7).", "why"),
          notes="Read the outcomes. Outcomes 1 and 2 are blocks 1 and 2; outcome 3 is blocks 3 and 4; outcome 4 is block 5 and the recovery at the end.")

blocks = [("0:00", "The beam ODE", 30, "A1 · 6 min", False), ("0:30", "Hermite shape functions", 30, "A2 · 6 min", False), ("1:00", "Two integrations by parts", 25, "", False),
          ("1:25", "Break", 10, "", True), ("1:35", "[k] and {q}", 25, "A3 · 6 min", False), ("2:00", "Assembly · Example 3.1 · software", 40, "A4 · 8 min", False),
          ("2:40", "Recovery of M, V", 20, "QR + exit", False)]
D.content("session", "Session map · 180 minutes", "Five blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 6–8 minutes.", "The hint is on the slide; the answer is discussed after.", "Activities 3 and 4 are the patterns of the beam questions in the Test."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator and pen.", "The text, Chapter 3.", "A phone for the QR Explorer at 2:40."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture. The recovery segment at 2:40 continues block 5: it uses the worked example just solved.")

# ---- block 1: the beam ODE ---------------------------------------------------------------------
D.divider("d1", "1", "The beam equation from equilibrium", "A slice dx, two equilibrium equations and the moment–curvature law: a fourth-order ODE with two conditions at each end.",
          "Block 1 · 0:00 – 0:30", section="Block 1: the slice, equilibrium, M = EI d²w/dx², the beam ODE, the four boundary quantities and the exact cantilever solution",
          notes="Same four steps as the bar in Week 1: slice, equilibrium, constitutive law, ODE. The beam needs two equilibrium equations instead of one.")
D.content("slice", "Block 1 · the differential element", "Force and moment equilibrium of a slice dx",
          D.eqpanel("e_equil", "(3.4), (3.6)", maxw=1400, maxh=96, pad="10px 36px") + D.eqpanel("e_mom", "(3.5), (3.7)", maxw=1400, maxh=104, pad="10px 36px")
          + row(figbox(D.fig("fig_slice_s", width=580)), col(D.eqpanel("e_M2", maxh=96, pad="10px 30px"), D.eqpanel("e_curv", "(3.9)", maxh=96, pad="10px 30px"), gap=12),
                D.panel(D.eq("e_ode"), "(3.10)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=24, extra="justify-content:center;align-items:center")
          + callout("Here w, q up and M sagging. The text takes w, q down: −q in (3.4), (3.6), (3.8), EI d²w/dx² = −M in (3.9), the same (3.10).", "warn", 24),
          notes="Write ΣFy = 0 and ΣM = 0 on the board, with the slice. The q dx²/2 term is second order and drops. Differentiate (3.7) and substitute (3.6): d²M/dx² = q. "
                "Plane sections stay plane and normal to the axis (Euler–Bernoulli): curvature = d²w/dx², and M = EI d²w/dx². Substitute: EI d⁴w/dx⁴ = q. "
                "Spend a minute on the sign convention: the text draws w and q down; we keep w, q, forces up and rotations anticlockwise, as fe_beam.py and the Explorer do.")
D.content("bcs", "Block 1 · four boundary quantities", "Two conditions at each end, one from each pair",
          D.eqpanel("e_chain", maxw=1500, pad=TIGHT)
          + row(D.eqpanel("e_natural", "natural (3.11)", maxh=150, pad=TIGHT), D.eqpanel("e_essential", "essential (3.12)", maxh=130, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(figbox(D.fig("fig_we_s", width=540)),
                D.eqpanel("e_cant_bcs", "(3.51)", maxh=160, pad=TIGHT), gap=28, extra="justify-content:center"),
          notes="The chain: each derivative of w has a meaning. A fourth-order ODE needs four conditions, two at each end: w or V, and θ or M. "
                "w and θ are essential (geometry, imposed by striking rows and columns); V and M are natural (forces, they enter through the boundary terms after integration by parts). "
                "V0, M0, VL, ML in (3.11) are the text’s end actions; their signs follow its Fig. 3.6. For the cantilever of Worked Example 3.1: w = θ = 0 at the wall, V and M known at the tip.")
D.content("exact", "Block 1 · the exact cantilever solution", "Integrate four times; the four conditions fix the four constants",
          D.eqpanel("e_integrate", maxw=1500, maxh=330, pad=TIGHT)
          + D.panel(D.eq("e_cant_exact", maxw=1300), "(3.52)", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + row(D.eqpanel("e_we_wex", maxw=860, bg=WHITE, pad=TIGHT),
                callout("The yardstick: the FE nodal values of Worked Example 3.1 must reproduce these numbers.", "ok", 26), gap=28),
          notes="Integrate from the top: shear first, then moment, slope, deflection. The two natural conditions at the tip give C1 and C2; the two essential conditions at the wall give C3 = C4 = 0. "
                "With EI = 26 660 kN m², q = −2 kN/m, P = −5 kN, L = 4 m we get the values at x = 2 and 4 m. Later we see that two Hermite elements reproduce them exactly.")
D.activity("act1", 1, 6, "pairs · classify the ends", "Which conditions are known at each end?",
           D.card(D.h3("For each end, write the two known conditions and say which kind each is") + D.ul([
               "(a) A clamped end that can slide up and down but cannot rotate (a guided end).",
               "(b) The right-hand end (x = L), free, carrying an anticlockwise couple of 10 kN m and no force.",
               "(c) A beam with a roller at both ends: how many conditions in all, and how many reactions?",
               "(d) A beam with two free ends and no support: what goes wrong?"], 29, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("The figure shows the three ends of the text’s Fig. 3.6.", 26)
                  + D.p("One condition from {w, V} and one from {θ, M} at every end. A support fixes a geometric quantity; its force is then unknown.", 26)
                  + figbox(D.fig("fig_supports_s", width=580)), extra="flex:1"),
           "Six minutes. Two pairs report.",
           notes="Answers: (a) θ = 0 essential, V = 0 natural (no vertical restraint); the reaction is a couple. "
                 "(b) V = 0 and M(L) = +10 kN m, both natural; w and θ are unknowns. At a left-hand end the same couple would give M(0) = −10 kN m, since b2 = −M(0). In the text’s (3.11) quantities this is −M_L = 10, with the sign of Fig. 3.6. "
                 "(c) w = 0 and M = 0 at each end: four conditions, two essential, two natural; two reactions. "
                 "(d) Only natural conditions: w is not unique, the beam can translate and rotate as a rigid body, and [K] stays singular after the supports.")

# ---- block 2: Hermite shape functions -----------------------------------------------------------
D.divider("d2", "2", "Degrees of freedom and Hermite shape functions", "Four constants in a cubic, four nodal dofs: a deflection and a slope at each end.",
          "Block 2 · 0:30 – 1:00", section="Block 2: the beam dofs, the cubic and its constants, the Hermite shape functions, C¹ continuity and why linear elements fail",
          notes="The bar needed u at each node. The beam needs w and θ at each node, because the weak form will contain d²w/dx².")
D.content("dofs", "Block 2 · four dofs, a cubic", "Evaluate w and dw/dx at both nodes, solve for the constants",
          two_col(figbox(D.fig("fig_dofs", width=520))
                  + D.eqpanel("e_poly", "(3.13)", colw=660, pad=TIGHT)
                  + D.p("d<sub>1</sub> = w<sub>1</sub>, d<sub>2</sub> = θ<sub>1</sub>, d<sub>3</sub> = w<sub>2</sub>, d<sub>4</sub> = θ<sub>2</sub>; arrows are the positive directions: up, anticlockwise.", 26),
                  D.eqpanel("e_nodal", "(3.16)", maxh=300, pad=TIGHT), lw=660)
          + D.eqpanel("e_coef", "(3.17)", maxw=1400, pad=TIGHT),
          notes="Four dofs need four constants: the cubic is the lowest polynomial that can take an independent deflection and slope at each end. "
                "Do the four nodal evaluations on the board; solving gives a1 and a2 at once, then a3 and a4 from the last two rows.")
D.content("hermite", "Block 2 · the Hermite shape functions", "Collect the coefficient of each dof",
          row(D.eqpanel("e_N", "(3.19)", maxh=200, pad=TIGHT), D.eqpanel("e_Nnodes", maxh=220, bg=WHITE, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(figbox(D.fig("fig_hermite_s", width=900)),
                callout("N<sub>2</sub> and N<sub>4</sub> carry a length (m): they multiply rotations. Their value is zero at both nodes; their slope is 1 at their own node.", "why", 26), gap=28)
          + D.eqpanel("e_wN", "(3.18)", maxw=1300, pad=TIGHT),
          notes="Read the table: N1 and N3 are 1 in deflection at their own node; N2 and N4 are 1 in slope at their own node; everything else is zero. "
                "This is the Kronecker property of last week, now for deflections and slopes. N1 + N3 = 1: a rigid translation gives no strain.")
D.content("c1", "Block 2 · why C¹", "Both w and θ continuous between elements",
          row(D.eqpanel("e_C1", maxh=112, pad=TIGHT),
              callout("Shared node, shared w and θ: the slope cannot jump. That is C¹ continuity.", "ok", 26), gap=28)
          + D.eqpanel("e_linfail", maxw=1500, maxh=78, pad=TIGHT)
          + row(figbox(D.fig("fig_interp_s", width=760)), D.eqpanel("e_interp_err", maxw=720, bg=WHITE, pad=TIGHT), gap=28),
          notes="A linear element in w has zero curvature inside, so it stores no bending energy at all, and the slope jumps at every node: a kink, which is a concentrated infinite curvature. "
                "The plot uses the nodal values of Worked Example 3.1: the Hermite field is 3.13 micrometres from the exact curve; the linear one is off by 0.456 mm and its slope is a staircase.")
D.activity("act2", 2, 6, "pairs · evaluate the shape functions", "Deflection between the nodes",
           D.card(D.h3("Element 2 of Worked Example 3.1: L = 2 m, from x = 2 m to x = 4 m") + D.ul([
               "Nodal dofs (×10<sup>−3</sup>): d<sub>1</sub> = −2.101 m, d<sub>2</sub> = −1.825 rad, d<sub>3</sub> = −6.402 m, d<sub>4</sub> = −2.301 rad.",
               "(a) Evaluate N<sub>1</sub> … N<sub>4</sub> at the element midpoint (local x = 1 m).",
               "(b) Find w at x = 3 m with the Hermite functions.",
               "(c) Find it again by linear interpolation of the two deflections. The exact value is −4.135 × 10<sup>−3</sup> m: which is closer?"], 29, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + figbox(D.fig("fig_dofs", width=440))
                  + D.p("Put x/L = 1/2 in (3.19). N<sub>2</sub> and N<sub>4</sub> come out in metres, and multiply rotations.", 26), extra="flex:1"),
           "Six minutes.",
           notes="Answer: N1 = 0.5, N2 = 0.25 m, N3 = 0.5, N4 = −0.25 m (in general L/8 and −L/8). "
                 "w(3) = 0.5(−2.101) + 0.25(−1.825) + 0.5(−6.402) − 0.25(−2.301) = −4.132 × 10⁻³ m. "
                 "Linear: (−2.101 − 6.402)/2 = −4.251 × 10⁻³ m. Exact −4.135 × 10⁻³ m: the Hermite value is 3 micrometres off (q Le⁴/384EI), the linear value 116 micrometres.")

# ---- block 3: Galerkin, two integrations by parts --------------------------------------------------
D.divider("d3", "3", "Galerkin and two integrations by parts", "Weight the residual with each N<sub>i</sub>; integrate by parts twice. The end shears come out first, then the end moments.",
          "Block 3 · 1:00 – 1:25", section="Block 3: the residual, weighting with N_i, the first and second integrations by parts, the boundary terms and the weak form",
          notes="Exactly the bar argument of Week 2, done twice. Go slowly: this is the derivation students are asked to reproduce.")
D.content("weight", "Block 3 · weight the residual", "One equation per dof; the first integration brings out the shears",
          row(D.eqpanel("e_resid", "(3.20)", maxh=80, pad=TIGHT), D.eqpanel("e_weight", "(3.22)", maxw=720, pad=TIGHT), gap=24, extra="justify-content:center")
          + D.eqpanel("e_ibp1", "(3.25)", maxw=1400, pad=TIGHT)
          + row(D.card(D.h3("Why integrate by parts") + D.p("d⁴w/dx⁴ would need C³ shape functions. Each integration moves one derivative from w onto N<sub>i</sub>, until both carry two.", 28), extra="flex:1"),
                D.card(D.h3("What comes out") + D.p("A boundary term [N<sub>i</sub> EI d³w/dx³] at the two ends: EI d³w/dx³ is the shear force, a natural quantity of (3.11).", 28), extra="flex:1"), align="stretch"),
          notes="Galerkin: the weights are the shape functions themselves, i = 1 to 4, giving four equations. The dofs d_j are constants and come out of the integral. "
                "Integration by parts: ∫ u (dv/dx) dx = [u v] − ∫ (du/dx) v dx, with u = N_i and v = EI d³w/dx³.")
D.content("ibp", "Block 3 · the second integration by parts", "The end moments come out; correct two sign slips of the text",
          D.eqpanel("e_ibp1b", "(3.26)", maxw=1400, pad=TIGHT)
          + D.eqpanel("e_ibp2", "(3.27) corrected", maxw=1300, pad=TIGHT)
          + callout("The text’s (3.27) drops the inner minus of (3.26), so its V<sub>L</sub> term has the wrong sign, and (3.28) prints +dN<sub>i</sub>/dx|<sub>x=L</sub>M<sub>L</sub>. "
                    "The lines here are the corrected ones; the text’s final (3.32)–(3.34) and Worked Example 3.1 are right.", "warn", 26),
          notes="Substitute the end shears with the text’s (3.11): EI d³w/dx³ at 0 is V0, at L is −VL. Then integrate the remaining integral by parts again, with u = dN_i/dx and v = EI d²w/dx². "
                "The new boundary term [(dN_i/dx) EI d²w/dx²] holds the end moments. The sign slips are harmless in the text’s final result because N4 = 0 at x = L, but students who copy (3.27)–(3.28) get the wrong boundary terms.")
D.content("weak", "Block 3 · the weak form", "Stiffness, loads and boundary terms",
          D.panel(D.eq("e_weak", maxw=1300), "(3.28) corrected", bg=AMBER_PALE, border=AMBER, pad=TIGHT)
          + D.eqpanel("e_bvec", maxw=1400, bg=WHITE, pad=TIGHT)
          + row(D.eqpanel("e_weak34", "(3.34)", maxw=820, pad=TIGHT),
                callout("Put N<sub>i</sub>(0), N<sub>i</sub>(L), dN<sub>i</sub>/dx|<sub>x=0</sub>, dN<sub>i</sub>/dx|<sub>x=L</sub> from the table: each b<sub>i</sub> is one end force or couple. For i = 4 only −M<sub>L</sub> survives, (3.31).", "ok", 26),
                gap=28),
          notes="Only one of the four boundary values of N_i or dN_i/dx is non-zero for each i, so each equation picks up exactly one end action: b1 = V0, b2 = −M0, b3 = VL, b4 = −ML in the text’s quantities. "
                "In terms of the internal shear and sagging moment: b1 = V(0), b2 = −M(0), b3 = −V(L), b4 = M(L). These are the forces and couples on the element ends, up and anticlockwise positive.")

D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push",
      notes="Ten minutes. Before the break, ask the class to look at the table of N_i values on the Hermite slide: they need it for [k] and {q}.")

# ---- block 4: [k] and {q} -------------------------------------------------------------------------
D.divider("d4", "4", "The element matrix and the consistent loads", "Second derivatives of the Hermite functions give [k]; the shape functions share the load to forces and couples.",
          "Block 4 · 1:35 – 2:00", section="Block 4: k_ij from second derivatives, the 4 × 4 beam stiffness matrix, consistent loads of a uniform load and a point load, two checks",
          notes="Evaluate the two kinds of integral in the weak form: k_ij from the second derivatives of the shape functions, q_i from the load times the shape functions.")
D.content("kmat", "Block 4 · the stiffness matrix", "Second derivatives are linear: each k<sub>ij</sub> is a polynomial integral",
          D.eqpanel("e_kq", maxh=120, pad=TIGHT)
          + row(D.eqpanel("e_d2N", maxh=170, pad=TIGHT), D.panel(D.eq("e_k", maxh=200), "(3.43)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=24, extra="justify-content:center")
          + row(D.eqpanel("e_k12", "(3.41)", maxw=860, pad=TIGHT),
                callout("The text prints +4/L and +2/L in d²N<sub>2</sub>/dx² and d²N<sub>4</sub>/dx² in (3.41)–(3.42): read −4/L and −2/L. Its [k] is right.", "warn", 26), gap=28),
          notes="Do k12 on the board, the rest by the same pattern; k34 = −6EI/L². This is the beam stiffness matrix of structural analysis: 12EI/L³, 6EI/L², 4EI/L, 2EI/L. "
                "Check: [k] times a rigid translation {1, 0, 1, 0} or a rigid rotation {0, 1, L, 1} gives zero.")
D.content("loads", "Block 4 · consistent nodal loads", "Forces and couples that bend the element as the load does",
          row(D.panel(D.eq("e_quni", maxh=420), "(3.45)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
              col(row(figbox(D.fig("fig_eqload_s", width=600)),
                      col(D.p("Point load P at x = a:", 26), D.p("q<sub>i</sub> = P N<sub>i</sub>(a)", 34, DARK, 600),
                          D.p("At a = L/2: P/2, PL/8, P/2, −PL/8.", 26), gap=10), gap=28),
                  D.eqpanel("e_qcheck", maxh=170, bg=WHITE, pad=TIGHT), gap=24, extra="flex:1"), gap=28, align="center"),
          notes="Uniform load: qL/2 at each node, and couples qL²/12 and −qL²/12: the fixed-end moments of structural analysis with the opposite sign, because these are loads on the nodes. "
                "Point load inside an element: P times the shape functions at the load point. Two checks on any set of consistent loads: they add up to the total load, and their moment about node 1 equals that of the load.")
D.activity("act3", 3, 6, "pairs · one element", "Consistent loads and [k] of one element",
           D.card(D.h3("An element of length L = 3 m, EI = 30 000 kN m²") + D.ul([
               "(a) A point load P = −12 kN (down) acts at a = 1 m. Find q<sub>1</sub> … q<sub>4</sub>.",
               "(b) Check them two ways.",
               "(c) Add a uniform load q = −6 kN m<sup>−1</sup> over the element. What is the total {q}?",
               "(d) Evaluate k<sub>11</sub>, k<sub>12</sub> and k<sub>22</sub>."], 29, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("q<sub>i</sub> = P N<sub>i</sub>(a) with a/L = 1/3 in (3.19); N<sub>2</sub>, N<sub>4</sub> in metres.", 26)
                  + D.p("Checks: q<sub>1</sub> + q<sub>3</sub> = P, and q<sub>2</sub> + q<sub>4</sub> + L q<sub>3</sub> = P a.", 26)
                  + D.p("Uniform: qL/2, qL²/12, qL/2, −qL²/12.", 26), extra="flex:1"),
           "Six minutes.",
           notes="Answer: N(a) = 0.741, 0.444 m, 0.259, −0.222 m, so {q} = −8.889, −5.333, −3.111, 2.667 (kN, kN m). "
                 "Checks: −8.889 − 3.111 = −12 = P; −5.333 + 2.667 + 3(−3.111) = −12 = Pa. "
                 "Uniform: −9, −4.5, −9, 4.5; total {q} = −17.889, −9.833, −12.111, 7.167. "
                 "k11 = 12EI/L³ = 13 333 kN/m, k12 = 6EI/L² = 20 000 kN, k22 = 4EI/L = 40 000 kN m.")

# ---- block 5: assembly, supports, Worked Example 3.1, recovery ----------------------------------------
D.divider("d5", "5", "Assembly, supports and Worked Example 3.1", "Two dofs per shared node add; strike the supported dofs; solve; then recover the reactions, end forces, M and V.",
          "Block 5 · 2:00 – 3:00", section="Block 5: assembly of beam elements, supports, Worked Example 3.1 solved, end forces, recovery of M and V; QR Explorer, exit ticket and summary",
          notes="The longest block. 35 minutes on the worked example, 5 on the software application, then 20 on recovery, the QR Explorer and the exit ticket.")
D.content("assem", "Block 5 · assembly", "Shared node, shared w and θ: two rows and two columns overlap",
          row(figbox(D.fig("fig_assembly_s", width=600)),
              col(D.eqpanel("e_KDR", maxw=900, pad=TIGHT),
                  callout("The text’s (3.48) prints k<sup>2</sup><sub>24</sub> in row 2, column 4: read k<sup>1</sup><sub>24</sub>. Rows and columns 1–2 belong to element 1 only.", "warn", 26), gap=20, extra="flex:1"), gap=28)
          + D.eqpanel("e_assem", "(3.48)", maxh=262, pad=TIGHT),
          notes="Local dofs 3 and 4 of element 1 and local dofs 1 and 2 of element 2 are global dofs 3 and 4: the 2 × 2 blocks overlap there. "
                "K_IJ += k_ij with I, J the global numbers of local i, j. The internal end forces at node 2 cancel on assembly; only external loads and reactions remain in {R}.")
D.content("we-a", "Block 5 · Worked Example 3.1 · the elements", "Two elements of 2 m; uniform load on both, tip load at node 3",
          row(col(figbox(D.fig("fig_we_s", width=520)),
                  D.p("E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, I = 1.333 × 10<sup>−4</sup> m<sup>4</sup>, EI = 26 660 kN m²; q = −2 kN m<sup>−1</sup>, P = −5 kN (down).", 26),
                  D.p("The text prints E in kN m<sup>−1</sup>: read kN m<sup>−2</sup>.", 24, MUTED), gap=16, extra="flex:1"),
              D.eqpanel("e_we_r", "(3.54)", maxh=300, pad=TIGHT), gap=28)
          + D.eqpanel("e_we_k", "(3.53)", maxw=1300, pad=TIGHT),
          notes="Both elements have the same [k]: EI/L³ = 3332.5, so 12EI/L³ = 4.00 × 10⁴ and so on. Both have the same consistent loads −2, −0.67, −2, 0.67. "
                "The tip load goes straight into {R} at dof 5. The b_i at node 2 are internal and cancel; at node 1 they are the reactions B1, B2.")
D.content("we-b", "Block 5 · Worked Example 3.1 · assemble, strike, solve", "Strike rows and columns 1 and 2; solve the 4 × 4",
          col(D.eqpanel("e_we_K", maxh=290, pad=TIGHT),
              D.eqpanel("e_we_red", "(3.59)", maxh=185, pad=TIGHT),
              row(D.panel(D.eq("e_we_D", maxh=44), "(3.60)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                  callout("Equal to (3.52) at the nodes.", "ok", 26), gap=24, extra="justify-content:center"), gap=20),
          notes="K33 = 4 + 4 = 8, K44 = 5.33 + 5.33 = 10.66, K34 = −4 + 4 = 0 (×10⁴). R3 = −2 − 2 = −4, R4 = 0.67 − 0.67 = 0, R5 = −2 − 5 = −7, R6 = 0.67. "
                "The wall fixes D1 = D2 = 0: strike rows and columns 1 and 2. Solve with a calculator or numpy. The nodal deflections and slopes agree with the exact solution: Hermite elements are nodally exact for a uniform load.")
D.activity("act4", 4, 8, "pairs · finish the example", "Reactions, end forces, M and V",
           D.card(D.h3("With {D} from (3.60)") + D.eqpanel("e_we_D", colw=1050, bg=WHITE, pad=TIGHT) + D.ul([
               "(a) Evaluate the struck rows 1 and 2 for B<sub>1</sub> and B<sub>2</sub>.",
               "(b) Compute {b}<sup>2</sup> = [k]{d}<sup>2</sup> − {q}<sup>2</sup> for element 2.",
               "(c) Read M and V at x = 2 m and x = 4 m from {b}. Compare with M = −36 + 13x − x², V = 13 − 2x."], 29, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("Row 1: K<sub>13</sub> = −4.00, K<sub>14</sub> = 4.00 (×10<sup>4</sup>), R<sub>1</sub> = −2 + B<sub>1</sub>.", 26)
                  + D.p("{d}<sup>2</sup> = {D<sub>3</sub>, D<sub>4</sub>, D<sub>5</sub>, D<sub>6</sub>}.", 26)
                  + D.p("b<sub>1</sub> = V(0), b<sub>2</sub> = −M(0), b<sub>3</sub> = −V(L), b<sub>4</sub> = M(L) of the element.", 26), extra="flex:1"),
           "Eight minutes.", notes="Answer on the next slide. Walk around: the usual slip is to forget −{q} in {b}, or to read b2 as +M.")
D.content("we-c", "Activity 4 · answer", "Reactions from the struck rows; exact end forces from {b}",
          D.eqpanel("e_we_B", "(3.61)–(3.62)", maxw=1300, pad=TIGHT)
          + row(D.eqpanel("e_we_b", "(3.65)–(3.66)", maxh=210, pad=TIGHT),
                callout("B<sub>1</sub> = 13 kN = 2(4) + 5 and B<sub>2</sub> = 36 kN m = 2(4)(2) + 5(4): statics of the whole cantilever agrees.", "ok", 26), gap=28)
          + D.panel(D.eq("e_we_bMV", maxw=1400), bg=AMBER_PALE, border=AMBER, pad=TIGHT),
          notes="Every end force agrees with the exact M and V. The element end forces are exact for any mesh, because each element is in equilibrium under its end forces and its own load. "
                "The tip: b3 of element 2 is −5 = −V(L), the applied 5 kN down; b4 = 0 is the free end.")
D.content("software", "Block 5 · software application", "Worked Example 3.1 in fe_beam.py, then refine",
          row(D.card(D.h3("1 · Run the script “Worked Example 3.1” (ne = 2)")
                     + D.ul(["D<sub>3</sub> … D<sub>6</sub> = −2.101, −1.825, −6.402, −2.301 × 10<sup>−3</sup> (m, rad): the same as (3.60).",
                             "B<sub>1</sub> = 13 kN, B<sub>2</sub> = 36 kN m: the same as (3.61)–(3.62).",
                             "[K] and {R} are the matrices of your hand solution."], 27, gap=12), extra="flex:1"),
              D.card(D.h3("2 · Refine: 2, 4 and 8 elements")
                     + table(["Elements", "EI d²w/dx² at the wall", "From {b}"],
                             [["2", "−35.33 kN m", "−36 kN m"], ["4", "−35.83 kN m", "−36 kN m"], ["8", "−35.96 kN m", "−36 kN m"]], [26, 44, 30], size=26)
                     + D.p("Set ne = 4, then 8, or run the script “M from EI d²w/dx² or from {b}”: it prints 1 to 16 elements.", 24, MUTED), extra="flex:1"), gap=28, align="stretch")
          + callout("The code does the same steps as your hand solution, for any mesh: use it to check every matrix, and read M from {b}, not from EI d²w/dx².", "ok", 26),
          notes="5 minutes, on screen. This is the CI's software application; the QR Explorer at 2:40 repeats it in the students' hands. "
                "Open this week's page, Explorer tab, the panel “Run the code in your browser” at the bottom: run “Worked Example 3.1” as it is and compare D and the reactions with the board. "
                "Then set ne = 4 and 8 (or run the second script): EI d²w/dx² at the wall creeps towards −36 kN m (−35.33, −35.83, −35.96), while the end force of element 1 is −36 kN m on every mesh. "
                "This leads straight into the recovery slide.")
D.content("recover", "Block 5 · recovery of M and V", "EI d²w/dx² is poor at the element ends; {b} is exact on every mesh",
          row(figbox(D.fig("fig_we_MV_s", width=760)),
              col(D.eqpanel("e_we_feMV", maxw=700, pad=TIGHT), D.eqpanel("e_Merr", maxw=700, pad=TIGHT), gap=20, extra="flex:1"), gap=28)
          + D.eqpanel("e_mesh", maxw=1500, maxh=135, bg=WHITE, pad=TIGHT)
          + callout("Report reactions and member-end forces from {b} = [k]{d} − {q}; inside an element, by statics from {b} and the load. EI d²w/dx² converges, slowly.", "why", 26),
          notes="EI d²w_h/dx² is linear in each element, the exact M is a parabola: the error at the element ends is qLe²/12, 0.67 kN m here. EI d³w_h/dx³ is constant per element, 11 and 7 kN against 13 to 5. "
                "Refining helps M at rate 2 and V at rate 1; {b} is exact on every mesh. The same lesson as the bar: forces from the element equations, not from derivatives of the field.")
qr_lab(D, "qr", 8, "Beam Explorer: what Hermite elements get right",
       ["Tab 1: 2 elements, switch between Linear and Hermite. What happens to the slope at node 2? How large is the error in w between the nodes?",
        "Tab 2: press Worked Example 3.1. Read D<sub>3</sub> … D<sub>6</sub>, B<sub>1</sub>, B<sub>2</sub> and {b} of both elements; check them against your Activity 4.",
        "Tab 2: plot M(x). Compare EI d²w/dx² at the wall with −36 kN m and with {b}. How many elements until EI d²w/dx² is within 1%?"],
       [LABS["beam"]], "Pairs, one phone. The Explorer ticks the tasks on your Explorer tab too.",
       notes="Expected: linear interpolation puts a kink at node 2, slope jumps from about −1.05 to −2.15 × 10⁻³, error up to 0.456 mm against 3.13 micrometres for Hermite. "
             "Worked example: D, B and {b} as in Activity 4. EI d²w/dx² at the wall reaches 1% (−35.64 or better) at 3 elements: −35.70. Tab 3 (assembly step by step) is for home.")
D.activity("exit", 5, 5, "individual · exit ticket", "A simply supported beam, one element",
           D.card(D.h3("L = 6 m, EI = 26 660 kN m², uniform q = −10 kN m<sup>−1</sup>; pin at node 1, roller at node 2") + D.ul([
               "(a) Which dofs are struck? Write the 2 × 2 system left.",
               "(b) Solve for θ<sub>1</sub> and θ<sub>2</sub>.",
               "(c) Find w at midspan from the Hermite functions and compare with the exact 5qL⁴/384EI. Exact or not? Why?"], 29, gap=12), extra="width:1050px"),
           D.card(D.h3("Reminder") + D.p("[k] (3.43) and {q} (3.45) of one element; strike rows and columns 1 and 3.", 26)
                  + D.p("Name and matric number on the sheet: for feedback, not marks.", 26, MUTED), extra="flex:1"),
           "Five minutes.",
           notes="(a) D1 = D3 = 0 struck: (EI/L)[4 2; 2 4]{θ1, θ2} = {qL²/12, −qL²/12} = {−30, 30}. "
                 "(b) θ1 = −3.376 × 10⁻³ rad, θ2 = +3.376 × 10⁻³ rad, equal to the exact qL³/24EI: nodal values are exact. "
                 "(c) w_h(3) = (L/8)(θ1 − θ2) = −5.06 × 10⁻³ m against the exact −6.33 × 10⁻³ m: not exact between the nodes, because the exact w is a quartic and one cubic cannot hold it. "
                 "Bonus: EI d²w_h/dx² at midspan is 30 kN m; statics from {b} gives the exact 45 kN m.")
D.content("summary", "Wrap-up · what to take away and what to prepare", "Next week: the plane truss",
          two_col(D.card(D.h3("Today in five lines") + D.ul(["dV/dx = q, dM/dx = V, M = EI d²w/dx² → EI d⁴w/dx⁴ = q; two conditions per end: w or V, θ or M.",
                                                              "Hermite cubics: w and θ at each node, C¹ between elements; nodal values exact.",
                                                              "Two integrations by parts: k<sub>ij</sub> = ∫ EI (d²N<sub>i</sub>/dx²)(d²N<sub>j</sub>/dx²) dx; b<sub>i</sub> are the end forces and couples.",
                                                              "Uniform q → qL/2, ±qL²/12; point load → P N<sub>i</sub>(a).",
                                                              "Assemble, strike, solve; M and V from {b} = [k]{d} − {q}, not from EI d²w/dx²."], 27, gap=10)),
                  col(D.card(D.h3("Before Week 4") + D.ul(["Exercises on this week’s page (new numbers each attempt).", "Beam Explorer: all four tasks, Tab 3 step by step.",
                                                         "Read text §4.1–§4.2 (pp. 101–120, the plane truss): the bar rotated into the plane.", "Assignment 2 is released in Week 4."], 27, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)),
                  lw=980),
          notes="Close on time. Week 4 rotates today’s bar into the plane (truss); Week 5 joins the beam and the bar into the frame element, with the same [k] as today in its bending part.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
