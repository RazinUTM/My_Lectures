"""Deck: Eigenproblems, Part 2 (Week 7): free vibration. Built locally; run python3 build_b7.py (after eqs_vib.py and
figs_vib.py). Follows the notes of content_p17.py: the same equations (eqs_vib/) and figures (figs_vib/); every number
on a slide comes from code/fe_vibration.py through those files, and the activity answers in the speaker notes were checked
with fe_vibration (omega_f, m_bar, m_beam, bar_vibration, exact_bar, beam_vibration, frame_vibration).
The eigenproblem is ([K] - lambda[M]){D} = 0 with lambda = omega^2; the beam mass uses m24 = -3L^2 rhoAL/420, since (5.49)
misprints -13L^2, and (5.97) k'44 is 2000 (x 10^6), not 200. The Test is this week: the last block revises Weeks 1-7."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decklib import *
import decklocal

HERE = pathlib.Path(__file__).parent
ROOT = HERE / "deck_b7"
decklocal.prepare(ROOT)
eq_rep = {x["name"]: x for x in json.loads((HERE / "eqs_vib" / "_report.json").read_text())}
D = Deck(ROOT, "FEM — Eigenproblems (Part 2)", "SEAA 4243 · Eigenproblems — Part 2", HERE / "eqs_vib", HERE / "figs_vib", eq_rep)
LABS["vibration"] = (PAGES + "vibration.html", "Vibration Explorer")
TEXT = "Text: Mohd Yassin et al., <i>Finite Element Formulations for Statics and Dynamics of Plane Structures (with Matlab)</i>, MSNM 2018 — §5.1–§5.4 and §5.6"
TIGHT = "20px 36px"   # panel padding for slides with several equation rows
KG = "K<sub>G</sub>"; kG = "k<sub>G</sub>"

# ---- opening -------------------------------------------------------------------------------
D.add("cover",
      f'<div style="display:flex;flex-direction:column;gap:28px;flex:1;justify-content:center">'
      f'<p style="font-size:26px;font-weight:600;letter-spacing:4px;text-transform:uppercase;color:{AMBER}">SEAA 4243 Finite Element Method · Week 7 · 2L + 1T</p>'
      f'<h1 style="font-family:{SERIF};font-size:112px;font-weight:600;line-height:1.05;color:{LIGHT_ON_DARK}">Eigenproblems<br>Part 2 of 2 · Vibration</h1>'
      f'<p style="font-size:40px;line-height:1.3;color:{SOFT_ON_DARK};width:1300px">Free vibration: the equations of motion, the consistent mass matrix, and natural frequencies and mode shapes from ([K] − ω²[M]){{D}} = 0</p>'
      f'</div>'
      f'<div style="display:flex;flex-direction:row;gap:64px;align-items:end">'
      f'<div style="display:flex;flex-direction:column;gap:6px"><p style="font-size:26px;color:{LIGHT_ON_DARK};font-weight:600">Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin · Dr. Yip Bao Fang</p>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK}">Faculty of Civil Engineering, Universiti Teknologi Malaysia</p></div>'
      f'<div style="flex:1"></div>'
      f'<p style="font-size:24px;color:{SOFT_ON_DARK};text-align:right;width:640px">{TEXT}</p></div>',
      notes="Week 7: free vibration, the second eigenproblem of the course and the last 1D week before the mid-semester break. "
            "Last week the load vector was zero and a column could still bend at a critical P. Today the load vector is zero again and the structure moves: "
            "pulled aside and let go, it vibrates at its own natural frequencies, in its own mode shapes. The bar and the beam gain d'Alembert's inertia force and a mass matrix. "
            "Three hours, four activities, the QR Explorer and an exit ticket, a break at about 1h25. The Test is this week: the last block revises Weeks 1 to 7.",
      bg=DARK, color=LIGHT_ON_DARK, transition="push", section="Opening: last week in one slide, the course map, today’s outcomes and the plan")

D.content("recap", "Recap · Week 6", "Buckling was ([K] − P[K<sub>G</sub>]){D} = 0; today one matrix changes",
          D.eqpanel("d_recap", maxw=1250, pad=TIGHT)
          + row(D.card(D.h3("Week 6 · buckling") + D.p("{R} = {0}, yet a bent shape exists at P<sub>1</sub>, P<sub>2</sub>, …: the roots of |[K] − P[" + KG + "]| = 0. Worked Example 5.2: P<sub>1</sub> = 16&nbsp;573.1&nbsp;kN, 0.75% above Euler, from above.", 27), extra="flex:1"),
                D.card(D.h3("Weeks 3 and 5 · reused") + D.p("The Hermite cubics and the beam [k] of Week 3; the beam-column [k′] and the rotation [T] of Weeks 4–5. Nothing in them changes today.", 27), extra="flex:1"),
                D.card(D.h3("Today · mass instead of [" + KG + "]") + D.p("No load, no axial force: the structure moves, and inertia resists it. [" + KG + "] becomes the mass matrix [M], and P becomes λ = ω², the square of a natural frequency.", 27), extra="flex:1"), align="stretch")
          + callout("Same code as Week 6: eig([K],[" + KG + "]) becomes eig([K],[M]). Its roots are λ = ω² in s<sup>−2</sup>, not ω.", "ok", 26),
          notes="Two minutes. Ask: what made the buckling problem an eigenproblem? (The load vector was zero; a non-trivial {D} needed a zero determinant.) "
                "What was the critical load of Worked Example 5.2, and was it above or below Euler's? (16 573.1 kN, 0.75% above: an assumed shape is stiffer than the real one.) "
                "Today the same algebra with a different second matrix: the consistent mass matrix, built from the same shape functions with rho A in place of EI. "
                "Every result today will again come out above the exact value, for the same reason.")

weeks = [("1", "Bar 1", "ODE · collocation · WRM", False), ("2", "Bar 2", "Galerkin · [k] · Asg 1", False), ("3", "Beam", "Euler–Bernoulli · 4 dofs", False),
         ("4", "Truss", "transformation · Asg 2", False), ("5", "Frame", "beam-column element", False), ("6", "Buckling", "eigenproblem · Asg 3", False), ("7", "Vibration", "[m] · frequencies · Test", True)]
cells = "".join(f'<div style="flex:1;background:{AMBER if now else WHITE};border:1px solid {HAIR};border-radius:14px;padding:22px 18px;display:flex;flex-direction:column;gap:8px">'
                f'<p style="font-size:24px;font-weight:600;letter-spacing:2px;color:{MAROON}">{w}</p><p style="font-size:28px;font-weight:600;line-height:1.2;color:{DARK}">{t}</p>'
                f'<p style="font-size:24px;line-height:1.3;color:{BODY}">{s}</p></div>' for w, t, s, now in weeks)
D.content("map", "Course map · the first half", "Week 7 closes the 1D half: vibration, then the Test",
          f'<div style="display:flex;flex-direction:row;gap:14px">{cells}</div>'
          + row(D.card(D.h3("CLO1 · Weeks 1–3") + D.p("Formulate 1D finite element problems and solve by hand calculation and computer software.", 26) + D.p("Today the bar and beam ODEs of Weeks 1 and 3 gain an inertia term and become equations of motion.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("CLO2 · Weeks 4–7") + D.p("Apply 1D finite element formulation to various complex structural engineering problems including truss, frame, buckling &amp; vibration and solve by hand calculation and computer software.", 24) + D.p("Today: natural frequencies and mode shapes of a beam and a plane frame.", 24, MUTED), extra="flex:1"),
                D.card(D.h3("Assessment on this block") + D.p("Assignment 1 (Week 2) · Assignment 2 (Week 4) · Assignment 3 (Week 6) · <b>Test (this week), Weeks 1–7</b>.", 28), extra="flex:1"), align="stretch"),
          notes="One minute. Seven weeks, one pipeline: a differential equation from a slice, Galerkin, element matrices, transformation, assembly, supports, solve. "
                "Week 7 adds the mass matrix and closes the first half. The Test this week covers Weeks 1 to 7; the last block today is a one-page revision. "
                "After the mid-semester break, Week 9 takes the same pipeline into two dimensions with heat transfer.")

outs = ["Explain free vibration as an eigenproblem, write ([K] − ω²[M]){D} = 0 from harmonic motion, and turn λ into ω (rad/s), f (Hz) and T.",
        "Derive the equations of motion of the bar and the beam from a slice with d’Alembert’s inertia force, and the exact bar frequencies.",
        "Derive the consistent mass matrices by Galerkin, evaluate entries by integration, and check them (symmetry, total mass, the m<sub>24</sub> misprint).",
        "Assemble [K] and [M] of beams and frames, find frequencies and modes, and judge them against exact values and convergence."]
D.content("outcomes", "Learning outcomes · today", "By the end of this session you should be able to",
          col(*[D.step(i + 1, o, 32) for i, o in enumerate(outs)], gap=22)
          + callout("All four are in the text, §5.1–§5.4 and §5.6 (pp. 151–172 and 182–192), with Worked Examples 5.1 and 5.3. The Test this week covers Weeks 1–7.", "why"),
          notes="Read the outcomes. Outcome 1 is block 1; outcome 2 is block 2; outcome 3 is block 3; outcome 4 is blocks 4 and 5. Block 5 ends with the revision for the Test.")

blocks = [("0:00", "Free vibration", 20, "A1 · 5 min", False), ("0:20", "Equations of motion", 30, "A2 · 8 min", False), ("0:50", "Galerkin, [m]", 35, "A3 · 6 min", False),
          ("1:25", "Break", 10, "", True), ("1:35", "Eigen&shy;problem, WE 5.1", 45, "A4 + QR", False), ("2:20", "Conver&shy;gence, frame", 25, "", False),
          ("2:45", "Weeks 1–7", 15, "A5 exit", False)]
D.content("session", "Session map · 180 minutes", "Five blocks, five short activities, one break", session_map(blocks)
          + row(D.card(D.h3("How the activities work") + D.ul(["Amber slide = your turn. Pairs, on paper, 5–8 minutes.", "Hints on the slide; we go through the answers together.", "Activities 3 and 4 are the hand steps of this part’s exercises."], 28), extra="flex:1"),
                D.card(D.h3("What to have ready") + D.ul(["Calculator and pen.", "Week 3 notes: Hermite shape functions and [k].", "A phone for the QR Explorer in Block 4."], 28), extra="flex:1"), align="stretch"),
          notes="Time stamps are from the start of the lecture. Block 4 (1:35 to 2:20) holds the two-element bar by hand, Worked Example 5.1 and the QR Explorer. "
                "Block 5 has convergence, the frame of Worked Example 5.3, and the revision for the Test with the exit ticket.")

# ---- block 1: free vibration as an eigenproblem ------------------------------------------------------
D.divider("d1", "1", "Free vibration: the second eigenproblem", "Pulled aside and let go, a structure moves with no load at all: at its own frequencies, in its own shapes.",
          "Block 1 · 0:00 – 0:20", section="Block 1: natural frequency and mode shape, one spring and one mass, Table 5.1, units of λ, ω, f and T",
          notes="Twenty minutes, one activity. The aim is the idea: stiffness and mass alone decide how a structure vibrates, and the algebra is the eigenproblem of Week 6.")
D.content("harmonic", "Block 1 · natural frequency and mode shape", "One shape that keeps its form, a size that changes as sin ωt",
          row(figbox(D.fig("fig_harmonic", width=1010)),
              D.card(D.h3("Free vibration") + D.ul(["No load and no damping: the structure moves in special patterns, the <b>mode shapes</b>.",
                                                    "In each, every point moves in step as d̂ sin ωt at one <b>natural frequency</b> ω.",
                                                    "n dofs give n of them. A load varying near one drives large motion: <b>resonance</b>."], 26, gap=8), extra="flex:1"), gap=28, align="stretch")
          + row(D.eqpanel("v_sdof", maxh=140, pad=TIGHT),
                callout("The amplitude û cancels: any size is allowed, but only at ω = √(k/m). Stiffer → faster; heavier → slower.", "why", 26), gap=24, align="stretch"),
          notes="Pull a ruler clamped to the desk and let go: it swings at its own rate whatever the pull. The left figure is the cantilever of Worked Example 5.1 in its first mode: one shape, only its size changes; the tip traces a sine of period T = 2 pi / omega. "
                "One spring and one mass hold the whole idea: m u-double-dot + k u = 0; try u = u-hat sin(omega t) and the amplitude cancels, leaving omega squared = k/m. "
                "With many dofs k becomes [K] and m becomes [M]. Footbridges, floors with machines, towers in wind: the designer keeps the natural frequencies away from the frequency of the loading.")
D.content("eigen", "Block 1 · the statement", "Inertia replaces the load; Table 5.1 puts both eigenproblems side by side",
          D.eqpanel("v_static", maxh=110, pad=TIGHT)
          + row(D.eqpanel("v_table", "Table 5.1, adapted", maxh=250, pad=TIGHT),
                col(callout("The text lists [B] = [M], [" + KG + "] under ([A] + λ[B]){d} = 0, yet prints ([K] − λ[M]){d} = 0 and ([K] + P[" + KG + "]){d} = 0. Adapted here: both in the minus form that eig solves.", "warn", 25),
                    callout("λ = ω² is in s<sup>−2</sup>: kN m<sup>−1</sup> over t, or N m<sup>−1</sup> over kg.", "ok", 25), gap=20, extra="width:500px;flex:none"), gap=24, align="stretch"),
          notes="Statics: {R} decides {D}. Free vibration: no {R}, but d'Alembert's inertia force -[M]{D double-dot} acts like a load. "
                "Table 5.1: buckling has [KG] and P; vibration has [M] and lambda = omega squared; the eigenvector is the mode shape. "
                "Units: with E in kN/m^2 and lengths in m, a consistent mass is in tonnes (1 kN = 1 t m/s^2), and lambda comes out in s^-2. "
                "This matters for Worked Example 5.1, whose density is printed as 76 kg/m^3 but is used as 76 t/m^3.")
D.activity("act1", 1, 5, "pairs · compute and judge", "Resonance: why ω matters",
           D.card(D.h3("A pump on a floor, as one mass on one spring")
                  + D.eq("v_units", maxw=960)
                  + D.ul(["(a) m = 12 t, k = 2.0 × 10<sup>5</sup> kN m<sup>−1</sup>. Find λ, ω, f and T.",
                          "(b) The pump runs at 1200 rpm. Compare its frequency with f. What happens when it starts?",
                          "(c) Name two changes that move f away from the pump, and say which way each moves it."], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("λ = k/m: kN m<sup>−1</sup> over t gives s<sup>−2</sup>. 1200 rpm is 1200/60 revolutions per second, in Hz. f ∝ √(k/m).", 28), extra="flex:1"),
           "Five minutes. Two pairs report.",
           notes="Answer (fe_vibration.omega_f): lambda = 2.0e5/12 = 16 667 s^-2; omega = 129.10 rad/s; f = 20.55 Hz; T = 0.0487 s. "
                 "(b) The pump runs at 1200/60 = 20 Hz, 0.97 of the natural frequency: close to resonance; the floor would shake hard. Design rules keep the ratio below about 0.8 or above about 1.2. "
                 "(c) Stiffen the floor (f grows as root k; to reach 24 Hz, 1.2 x 20, k must rise to 2.73e5 kN/m, 36% more); add mass (f falls: 18 t gives 16.78 Hz); or change the pump speed or isolate it. "
                 "The finite element method gives these frequencies for real structures with many dofs.")

# ---- block 2: equations of motion ----------------------------------------------------------------
D.divider("d2", "2", "The equations of motion", "The slices of Weeks 1 and 3 with one more force: d’Alembert’s inertia, ρA times the acceleration, against the motion.",
          "Block 2 · 0:20 – 0:50", section="Block 2: d'Alembert's inertia force on the bar and beam slices, (5.10) and (5.36), the text's slips, exact frequencies",
          notes="Thirty minutes, one activity. Students derive the equations themselves from the slices; the next slides give the answers and the exact frequencies used later as yardsticks.")
D.activity("act2", 2, 8, "pairs · derive", "Newton on a slice, written as equilibrium",
           col(D.card(D.h3("Text Figs. 5.1c and 5.2b, in the signs of Weeks 1 and 3")
                      + D.p("ρA is the mass per unit length. By d’Alembert, an inertia force ρA ü dx (bar) or ρA ẅ dx (beam) resists the motion, acting against the positive acceleration.", 26)
                      + D.ul(["(a) Bar: write ΣF<sub>x</sub> = 0 with F, F + dF, q dx and the inertia force. Divide by dx.",
                              "(b) Put F = EA ∂u/∂x. Write the PDE, and its form for free vibration (q = 0).",
                              "(c) Beam: add ρA ẅ dx to the vertical forces of Week 3; the moments are as in Week 3. With M = EI ∂²w/∂x², write the PDE."], 27, gap=6), pad=28, gap=10),
               D.card(D.h3("Hint") + D.p("Treat the inertia force as one more load on the slice, with a minus sign. In the moment equation the new terms are of order dx²: drop them.", 26), pad=24, gap=6),
               gap=16, extra="width:1010px"),
           figbox(D.fig("fig_slices_s", width=590)),
           "Eight minutes. Units: kN, t and m.",
           notes="Answer on the next slide. (a) -F + (F + dF) + q dx - rho A d^2u/dt^2 dx = 0, so dF/dx - rho A d^2u/dt^2 = -q (5.5)-(5.7). "
                 "(b) EA d^2u/dx^2 - rho A d^2u/dt^2 = -q (5.10); free vibration: EA d^2u/dx^2 - rho A d^2u/dt^2 = 0 (5.11). "
                 "(c) V + q dx - rho A d^2w/dt^2 dx - (V + dV) = 0 gives dV/dx = q - rho A d^2w/dt^2; moments give dM/dx = V; with M = EI d^2w/dx^2: EI d^4w/dx^4 + rho A d^2w/dt^2 = q (5.36), and = 0 for free vibration (5.37). "
                 "Common slips: putting the inertia force along the acceleration (it opposes it), and forgetting that rho A, not rho, is the mass per unit length.")
D.content("eom", "Activity 2 · answer", "EA ∂²u/∂x² − ρA ∂²u/∂t² = −q and EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q",
          row(D.card(D.h3("Bar · (5.5)–(5.10)") + D.eq("v_bar_eq", maxw=720)
                     + D.panel(D.eq("v_bar_pde", maxw=560), "(5.10)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), extra="flex:1", gap=18),
              D.card(D.h3("Beam · (5.30)–(5.36)") + D.eq("v_beam_v", maxw=640) + D.eq("v_beam_m", maxw=700)
                     + D.panel(D.eq("v_beam_pde", maxw=540), "(5.36)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), extra="flex:1", gap=18), gap=28, align="stretch")
          + row(callout("Free vibration: q = 0, and only the essential conditions of the supports, as for buckling.", "why", 26),
                callout("The text draws w and q down; the signs cancel and (5.36) is the same. But (5.31) misses −V dx, and (5.6) writes the inertia force without its dx.", "warn", 26), gap=24, align="stretch"),
          notes="Both equations are partial differential equations in x and t: the statics ODEs of Weeks 1 and 3 plus one inertia term. "
                "The text's slips change no number: (5.31) as printed would give dM/dx = 0, not (5.33); put back -V dx. And (5.6) loses the dx of the inertia force; divide by dx only after putting it back. "
                "As for buckling, the eigenproblem needs no force conditions: in free vibration nothing is applied at a free end.")
D.content("exact", "Block 2 · the yardsticks", "Exact frequencies: the eigenproblem in miniature",
          row(D.eqpanel("v_bar_sep", maxh=150, pad=TIGHT),
              callout("c = √(E/ρ) is the speed of an axial wave. U(x) is the mode shape, ω the natural frequency.", "why", 26), gap=24, align="stretch")
          + row(D.eqpanel("v_bar_exact", maxh=128, pad=TIGHT), D.eqpanel("v_bar_exact_n", maxh=128, pad=TIGHT, bg=WHITE), gap=24, align="stretch")
          + row(D.eqpanel("v_beam_exact", maxh=128, pad=TIGHT),
                callout("Every finite element frequency today is checked against one of these. Fixed–free bar: a quarter sine, then three quarters…", "ok", 26), gap=24, align="stretch"),
          notes="Try u = U(x) sin(omega t) in (5.11): an ODE in x with omega as a parameter. The fixed end gives b = 0; the free end needs cos(omega L / c) = 0, possible with a not zero only at special omega: the 'determinant' here is the cosine. "
                "Numbers with the material of Worked Example 5.1 (E = 200e6, rho = 76) and L = 4 m: c = 1622.21 m/s, omega = 637.04, 1911.13, 3185.21 rad/s. "
                "The beam has a fourth-order equation; for a cantilever cos(beta L) cosh(beta L) = -1 gives beta L = 1.8751, 4.6941, 7.8548: Worked Example 5.1 is judged with these.")

# ---- block 3: Galerkin and the consistent mass ----------------------------------------------------------
D.divider("d3", "3", "Galerkin: the consistent mass matrix", "The shape functions of Weeks 2 and 3 carry x; the nodal dofs carry t. One new integral: ρA∫N<sub>i</sub>N<sub>j</sub> dx.",
          "Block 3 · 0:50 – 1:25", section="Block 3: Galerkin with time, [k] and [m] of the bar, the beam's [m] by integration, the (5.49) misprint, checks on [m]",
          notes="Thirty-five minutes, one activity. Everything is Weeks 2 and 3 except the time derivative, which is never integrated by parts.")
D.content("galerkin", "Block 3 · the bar, step by step", "Weight, integrate by parts in x only, and two matrices appear",
          D.eqpanel("v_bar_weight", "(5.14)–(5.15)", maxh=100, pad=TIGHT)
          + D.eqpanel("v_bar_ibp", maxh=190, pad=TIGHT)
          + row(D.eqpanel("v_bar_kmu", maxh=150, pad=TIGHT),
                col(D.panel(D.eq("v_mbar", maxh=80), "(5.18), (5.23)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                    D.p("(5.16)–(5.19). The text works m<sub>12</sub> = ρA∫<sub>0</sub><sup>L</sup> N<sub>1</sub>N<sub>2</sub> dx = ρAL/6 (5.20)–(5.22).", 26, MUTED), gap=14, extra="flex:1"), gap=24, align="center"),
          notes="Guess u(x, t) = N_j(x) u_j(t) (5.13): the shape functions depend on x only, so the time variation is carried by the nodal dofs. "
                "Weight with N_i. The space derivative is integrated by parts once, as in Week 2; the boundary term holds the end forces: zero at a free end, a reaction at a held dof. "
                "The time derivative is not an x derivative and is not integrated by parts: N_j comes out of it. Change the sign of the whole equation and two matrices appear: [k] of Week 2, and the consistent mass matrix. "
                "The text calls it 'equivalent' because it comes from the shape functions, like the equivalent nodal loads of Week 2. Its entries add up to rho A L, the mass of the element.")
D.content("mbeam", "Block 3 · the beam", "The Hermite cubics again: twice by parts for [k], not at all for [m]",
          row(D.eqpanel("v_beam_gal", "(5.42)–(5.45)", maxh=150, pad=TIGHT),
              callout("EI ∂⁴w/∂x⁴ twice by parts, as in Week 3: [k] (3.43). The inertia term not at all.", "why", 26), gap=24, align="stretch")
          + row(col(D.eqpanel("v_m13", maxw=720, pad=TIGHT),
                    callout("(5.46)–(5.48): with ξ = x/L every entry is a polynomial integral from 0 to 1. Read entries as areas: N<sub>2</sub>N<sub>4</sub> ≤ 0 all along, so m<sub>24</sub> &lt; 0.", "ok", 26), gap=20),
                figbox(D.fig("fig_m24_s", width=800)), gap=24, align="start"),
          notes="The fourth derivative is integrated by parts twice, exactly as in Week 3, giving [k] (3.43). The inertia term gives m_ij = rho A integral N_i N_j dx, sixteen entries, symmetric. "
                "The text shows m13 = 54 rho A L/420 (5.48). The figure is the argument for Activity 3: the sign of an entry can be read from the sign of the product of its shape functions.")
D.activity("act3", 3, 6, "pairs · integrate", "m<sub>24</sub> by integration — and a misprint",
           D.card(D.h3("Two Hermite shape functions of Week 3")
                  + D.eq("d_N24", maxw=900)
                  + D.ul(["(a) Factor N<sub>2</sub>N<sub>4</sub> and show that it is never positive on 0 ≤ x ≤ L.",
                          "(b) Evaluate m<sub>24</sub> with ξ = x/L. Compare with (5.49), which prints −13L² in row 2 but −3L² in row 4.",
                          "(c) For the 2 m elements of Worked Example 5.1 (ρA = 3.04): m<sub>24</sub> = ? Which value does (5.56) print?"], 29, gap=10), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("N<sub>2</sub>N<sub>4</sub> = −(x³/L)(1 − x/L)³. With x = Lξ, dx = L dξ and ∫<sub>0</sub><sup>1</sup> ξ³(1 − ξ)³ dξ = 1/140. A mass matrix must be symmetric: m<sub>ij</sub> = m<sub>ji</sub>.", 28), extra="flex:1"),
           "Six minutes.",
           notes="Answer on the next slide. (a) N2 N4 = x(1 - x/L)^2 times -(x^2/L)(1 - x/L) = -(x^3/L)(1 - x/L)^3, never positive. "
                 "(b) m24 = -rho A L^3 integral xi^3 (1 - xi)^3 dxi = -rho A L^3/140 = -3L^2 rho A L/420. (5.49) prints -13L^2 in row 2 and -3L^2 in row 4: not symmetric, so row 2 is the misprint. "
                 "(c) -3(2^2)(3.04)(2)/420 = -0.174, the value in (5.56) (fe_vibration.m_beam); -13L^2 would give -0.753. (5.90) and both MATLAB listings use -3L^2.")
D.content("m24", "Activity 3 · answer", "m<sub>24</sub> = −3L² · ρAL/420: (5.49) misprints −13L²",
          D.eqpanel("v_m24", maxh=170, pad=TIGHT)
          + row(D.panel(D.eq("v_mbeam", maxh=220), "(5.49)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                col(callout("Corrected entry in maroon. (5.90), both MATLAB listings and every number of Worked Example 5.1 use −3L².", "warn", 26),
                    callout("Checks on any [m]: symmetric, positive diagonal, and a rigid move carries the whole mass: 156 + 54 + 54 + 156 = 420.", "ok", 26), gap=20, extra="flex:1"), gap=24, align="stretch"),
          notes="The figure on the previous slide predicted the sign. The integral fixes the size: -rho A L^3/140. "
                "The total-mass check: {1 0 1 0}[m]{1 0 1 0}^T = rho A L (420/420 in the w rows and columns); for the bar (rho A L/6)(2 + 1 + 1 + 2) = rho A L. "
                "The text mentions, and sets aside, the lumped mass matrix (half the mass at each node); the course code computes it only for comparison. "
                "For Worked Example 5.1: m11 = 156(0.014476) = 2.258, m13 = 0.782, m24 = -0.174.")

D.add("break", f'<div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;align-items:center">'
               f'<p style="font-family:{SERIF};font-size:140px;font-weight:600;color:{LIGHT_ON_DARK}">Break</p>'
               f'<p style="font-size:40px;color:{SOFT_ON_DARK}">10 minutes · back at 1:35</p></div>', bg=DARK, color=LIGHT_ON_DARK, transition="push",
      notes="Ten minutes. After the break: the eigenproblem itself, a bar by hand, then Worked Example 5.1 assembled, solved and checked.")

# ---- block 4: the eigenproblem and Worked Example 5.1 -----------------------------------------------------
D.divider("d4", "4", "Natural frequencies and modes", "Harmonic motion removes time; a zero determinant gives λ = ω². A bar by hand, then the text’s cantilever, Worked Example 5.1.",
          "Block 4 · 1:35 – 2:20", section="Block 4: harmonic motion, |[K] - lambda[M]| = 0, scaling of modes, a two-element bar by hand, Worked Example 5.1, QR Explorer",
          notes="Forty-five minutes: one activity, the worked example and the QR Explorer. The pipeline is that of Weeks 2 to 6; only the second matrix is new.")
D.content("eig", "Block 4 · the eigenproblem", "{d} = {d̂} sin ωt turns [k]{d} + [m]{d̈} = {0} into ([k] − λ[m]){d̂} = {0}",
          row(D.eqpanel("v_harm", maxh=44, pad=TIGHT),
              D.panel(D.eq("v_eig", maxh=120), "(5.26), (5.52)", bg=AMBER_PALE, border=AMBER, pad=TIGHT), gap=24, align="center", extra="justify-content:center")
          + D.eqpanel("v_det", "(5.28), (5.54)", maxh=96, pad=TIGHT)
          + D.eqpanel("v_norm", maxh=96, pad=TIGHT, bg=WHITE)
          + row(callout("ω<sub>1</sub> = √λ<sub>1</sub>, the lowest, is the <b>fundamental frequency</b>. Each λ<sub>i</sub> put back gives its mode {D}<sub>i</sub>, with one equation missing.", "why", 26),
                callout("Two scalings, one shape: eig returns {D}<sup>T</sup>[M]{D} = 1; the text’s option (ii) sets one dof to 1.", "ok", 26), gap=24, align="stretch"),
          notes="Every dof moves harmonically with its own amplitude and one common omega. Substitute, divide by sin(omega t), and time is gone. "
                "Assemble, strike the held dofs, and a non-trivial {D} needs a zero determinant: the characteristic polynomial of Week 6, now in lambda = omega^2. "
                "The modes are orthogonal through [M] and [K]; the next chapter of the text (dynamics under time-varying loads) is built on that. "
                "Ask: eig gives mode 1 as {0.1949, 0.1669, 0.5741, 0.1976} and a classmate writes {0.3395, 0.2908, 1, 0.3441}. Who is right? (Both: divide by 0.5741.)")
D.activity("act4", 4, 8, "pairs · two elements by hand", "A fixed–free bar as two elements",
           D.card(D.h3("L = 4 m, E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, ρ = 76, fixed at node 1")
                  + D.p("Two elements of L<sub>e</sub> = L/2; u<sub>1</sub> = 0 is struck out:", 27) + D.eq("d_bar2_q", maxw=760)
                  + D.ul(["(a) Where do the 2 and the 4 on the diagonal come from?",
                          "(b) Divide by EA/L<sub>e</sub>, write the determinant in μ and solve for both μ.",
                          "(c) ω = √(6μ) c/L<sub>e</sub> with c = 1622.21 m s<sup>−1</sup>: find ω<sub>1</sub>, ω<sub>2</sub>, the % errors against 637.04 and 1911.13, and each mode with û<sub>3</sub> = 1."], 28, gap=10), extra="width:1050px"),
           col(D.card(D.h3("Warm-up: one element") + D.p("u<sub>1</sub> = 0 leaves (EA/L − λ·2ρAL/6) û<sub>2</sub> = 0, so λ = 3E/(ρL²) and ω = √3 c/L = 702.44 rad s<sup>−1</sup>: +10.3% against the exact 637.04.", 27)),
               D.card(D.h3("Hint") + D.p("The matrix becomes [2 − 4μ, −1 − μ; −1 − μ, 1 − 2μ]: a quadratic in μ.", 27)), gap=20, extra="flex:1"),
           "Eight minutes.",
           notes="Answer on the next slide. (a) Node 2 collects from both elements: EA/Le (1 + 1) and rho A Le/6 (2 + 2). "
                 "(b) (2 - 4mu)(1 - 2mu) - (1 + mu)^2 = 7mu^2 - 10mu + 1 = 0, mu = (5 -+ root 18)/7 = 0.10819 and 1.32038. "
                 "(c) c/Le = 811.10 s^-1: omega1 = 653.52 rad/s (+2.59%), omega2 = 2282.98 rad/s (+19.5%); modes {u2, u3} = {0.7071, 1} and {-0.7071, 1} (fe_vibration.bar_vibration(2, ...)). "
                 "One element gave 702.44 (+10.3%): the error falls about four times per halving, from above.")
D.content("bar2", "Activity 4 · answer", "Two roots, two modes — both above the exact values",
          two_col(D.eqpanel("v_bar2", maxw=760, pad=TIGHT) + D.eqpanel("v_bar2_om", maxw=700, pad=TIGHT) + D.eqpanel("v_bar2_modes", maxw=700, pad=TIGHT, bg=WHITE)
                  + D.eqpanel("v_beam1", maxw=540, pad=TIGHT, bg=WHITE),
                  figbox(D.fig("fig_bar_modes_s", width=770))
                  + callout("An assumed shape is stiffer than the real one: with the consistent mass every ω is above the exact, and the higher mode is worse.", "ok", 26),
                  lw=832, gap=24),
          notes="Mode 1 is close to the quarter sine (u2/u3 = 0.7071 against sin 45 degrees = 0.7071 exactly at mid-length); mode 2 has to reverse within two linear pieces and is 19.5% high. "
                "The figure adds eight elements: the first two modes are then on the exact curves. The same 'from above' holds for the beam, with a far better first mode: one cantilever element gives 3.5327 against 3.5160 root(EI/rho A L^4), +0.48%.")
D.content("we-a", "Block 4 · Worked Example 5.1 · data and assembly", "The cantilever of Worked Example 3.1, two elements of 2 m",
          two_col(figbox(D.fig("fig_we51", width=480))
                  + D.card(D.h3("Data") + D.p("E = 200 × 10<sup>6</sup> kN m<sup>−2</sup>, A = 0.04 m², I = 0.2⁴/12 = 1.3333 × 10<sup>−4</sup> m⁴, EI = 26&nbsp;666.7 kN m², ρ = 76, ρA = 3.04, L = 4 m.", 24)
                           + D.p("Node n carries D<sub>2n−1</sub> = w<sub>n</sub>, D<sub>2n</sub> = θ<sub>n</sub>. K(1:4,1:4) += k<sup>1</sup>; K(3:6,3:6) += k<sup>2</sup>.", 24, MUTED), pad=24, gap=10),
                  D.eqpanel("v_we_K", "(5.57)", maxh=240, pad=TIGHT) + D.eqpanel("v_we_M", "(5.58)", maxh=240, pad=TIGHT),
                  lw=560, gap=36),
          notes="Both elements are 2 m long, so they share [k] (5.55) and [m] (5.56). Node 2 collects from both: K33 = 4.00 + 4.00, K44 = 5.33 + 5.33 (x 10^4); M33 = 2.258 + 2.258 = 4.517, M44 = 0.232 + 0.232 = 0.463, M34 = -0.637 + 0.637 = 0. "
                "The w entries of [M] add up to 12.16 t = rho A L. The text introduces (5.57) as 'the assembled global mass matrix', but it is [K]. "
                "Two data slips: Fig. 5.3 gives I = 1.33e-4, but Table 5.2 needs the exact 0.2^4/12; and rho = 76 is labelled kg/m^3 but used in t/m^3 (steel is 7.85 t/m^3, which would give every omega 3.11 times higher).")
D.content("we-b", "Block 4 · Worked Example 5.1 · the clamp and the roots", "Strike D<sub>1</sub> and D<sub>2</sub>; four free dofs give four frequencies",
          row(D.eqpanel("v_we_redK", "(5.60)", maxh=145, pad=TIGHT), D.eqpanel("v_we_redM", maxh=145, pad=TIGHT), gap=20, extra="justify-content:center")
          + row(D.panel(D.eq("v_we_lam", maxh=190), "(5.61)–(5.62)", bg=AMBER_PALE, border=AMBER, pad=TIGHT),
                callout("λ is in s<sup>−2</sup>; ω = √λ in rad s<sup>−1</sup>; f = ω/2π in Hz. The fundamental period is 1/3.277 = 0.31 s.", "ok", 26), gap=24, align="stretch")
          + row(D.eqpanel("v_we_poly", "(5.3)", maxh=84, pad=TIGHT, bg=WHITE),
                callout("Hand check of mode 1 on the tip row: [K]<sub>r</sub>{D} / [M]<sub>r</sub>{D} = 1024/2.414 = 424.", "why", 26), gap=24, align="stretch"),
          notes="The clamp holds w1 and theta1: the listing keeps K(3:end,3:end) and M(3:end,3:end). The determinant is a quartic in lambda; eig([K],[M]) returns its roots, (5.61): 424.01, 16 920.0, 193 551 and 1 630 489 s^-2, printed in the text as 4.24e2, 1.69e4, 1.94e5, 1.63e6. "
                "Their square roots (5.62): 20.59, 130.08, 439.94, 1276.91 rad/s. A quick hand check of mode 1 on the tip row of [K]r{D} = lambda [M]r{D} gives 1024/2.414 = 424 (Example 1 on the page).")
D.content("we-c", "Block 4 · Worked Example 5.1 · modes and validation", "Two elements: ω<sub>1</sub> within 0.05%, ω<sub>4</sub> 80% high",
          row(D.eqpanel("v_we_modes", maxh=176, pad=TIGHT), D.eqpanel("v_we_err", maxh=150, pad=TIGHT, bg=WHITE), gap=20, align="stretch", extra="justify-content:center")
          + figbox(D.fig("fig_modes51", width=1120)),
          notes="Modes with the tip deflection D5 set to 1 (option ii). Mode 1 is a single curve; mode 2 crosses the axis once; modes 3 and 4 two and three times. "
                "Exact: root(EI/rho A L^4) = 5.8537 s^-1 times (beta_n L)^2: 20.58, 128.98, 361.15, 707.72 rad/s. "
                "Four dofs cannot follow two or three crossings of the axis: modes 3 and 4 are 21.8% and 80.4% high. The figure: with eight elements all four modes lie on the exact curves (text Fig. 5.4, mass-normalised).")
qr_lab(D, "qr", 10, "Vibration Explorer: [m] and Worked Example 5.1 live",
       ["Tab 1: press <b>m<sub>24</sub></b>. What is ρA∫N<sub>2</sub>N<sub>4</sub> dx for L = 2 m, ρA = 3.04? Choose ‘as printed (5.49)’: what goes wrong?",
        "Tab 2: press <b>Worked Example 5.1</b>. Read λ<sub>1</sub> … λ<sub>4</sub> and ω<sub>1</sub> … ω<sub>4</sub>. How close are ω<sub>1</sub>, ω<sub>2</sub> to exact? Why are modes 3 and 4 so far off?",
        "Tab 4: press <b>Worked Example 5.3</b>, read f<sub>1</sub> … f<sub>5</sub>, then cut each member into 8 elements. Which frequencies change? Compare with Cook et al. (Table 5.4)."],
       [LABS["vibration"]], "Pairs, one phone. The Explorer records the tasks on your Explorer tab too. Task 3 (Tab 3, convergence) is for Block 5 and home.",
       notes="Walk around. Expected: m24 = -0.1737; as printed, -13L^2 gives -0.7528 in row 2 only, so [m] is not symmetric. "
             "Worked Example 5.1: lambda = 424.01, 16 920.0, 193 551, 1 630 489; omega = 20.59, 130.08, 439.94, 1276.91 rad/s against exact 20.58, 128.98, 361.15, 707.72: +0.05%, +0.85%, then too few dofs. "
             "Worked Example 5.3 (listing I): f = 3.31, 35.25, 71.76, 139.69, 260.85 Hz with 4 elements; with 8 per member (32): 3.31, 35.07, 70.96, 123.52, 228.39 Hz. Modes 1 and 2 hardly move; modes 4 and 5 drop about 12%, to within about 1% of Cook's 122.7 and 226.")

# ---- block 5: convergence, the frame, and Weeks 1-7 ------------------------------------------------------
D.divider("d5", "5", "Convergence, the frame, and Weeks 1–7", "Refine the cantilever, turn [m′] with [T] for a frame, Worked Example 5.3 — and the whole first half on one page for the Test.",
          "Block 5 · 2:20 – 3:00", section="Block 5: Table 5.2 and convergence, the frame mass (5.90), Worked Example 5.3 and Table 5.4, revision of Weeks 1-7; exit ticket and summary",
          notes="Forty minutes including the revision, the exit ticket and the summary.")
D.content("conv", "Block 5 · convergence", "Halve h: error ÷16 for the beam, ÷4 for the bar — from above",
          row(D.eqpanel("v_t52", "Table 5.2", maxh=140, pad=TIGHT, bg=WHITE),
              callout("Table 5.2 prints the exact 2nd mode as 128.96; it is 128.98 for I = 0.2⁴/12. The 8-element 128.99 is 0.008% high.", "warn", 26), gap=24, align="stretch")
          + row(D.eqpanel("v_conv", maxh=290, pad=TIGHT, bg=WHITE), figbox(D.fig("fig_conv_s", width=870)), gap=24, align="center"),
          notes="Read Table 5.2 down the columns: every frequency is at or above the exact one and falls toward it. "
                "The ratio column tends to 16 = 2^4 for the Hermite beam and 4 = 2^2 for the linear bar, as for the buckling loads of Week 6. "
                "With the consistent mass, finite element frequencies are upper bounds. The lumped mass, not used in the text, comes from below for the bar (620.79 rad/s with two elements against 637.04), so a coarse model can look better than it is. "
                "Rule of thumb from these numbers: higher modes need more elements, about two per half-wave for 1%.")
D.content("frame", "Block 5 · the plane frame", "The frame mass: bar plus beam, turned with the 6 × 6 [T] of Week 5",
          two_col(D.eqpanel("v_mframe", "(5.90)", maxh=240, pad=TIGHT)
                  + D.eqpanel("v_transform", "(5.91)–(5.94)", maxh=120, pad=TIGHT)
                  + callout("Bar (5.23) × 420/6 in the axial dofs 1, 4; beam (5.49) in dofs 2, 3, 5, 6. Both sets add up to 420/420: a rigid move carries ρAL at any angle β, so [T]<sup>T</sup>[m′][T] stays a proper mass matrix.", "ok", 25),
                  figbox(D.fig("fig_we53_s", height=440))
                  + D.card(D.h3("Worked Example 5.3", 28) + D.p("Column 3 m, beam 2 m, two elements each; 0.1 m square; E = 200 × 10<sup>9</sup> N m<sup>−2</sup>, ρ = 7860 kg m<sup>−3</sup>; D<sub>1</sub> = D<sub>2</sub> = D<sub>14</sub> = 0.", 24), pad=22, gap=8),
                  lw=960, gap=28),
          notes="No new mechanics: as the stiffness of Week 5 put the bar and the beam side by side, so does the mass. The local matrices turn with [T] (4.51), assemble by global dof numbers, and the supported eigenproblem is solved as before. "
                "Worked Example 5.3: the data come from the MATLAB listing of section 5.7.3. Fig. 5.8 labels the frame 5 m x 4 m, but every matrix belongs to a 3 m column and a 2 m beam. Units are N, kg and m, so omega is still in rad/s. "
                "Node n carries D(3n-2) = x, D(3n-1) = y, D(3n) = theta: the pin holds D1, D2 and the roller at node 5 holds D14, the vertical translation.")
D.content("we53", "Block 5 · Worked Example 5.3 · results", "Twelve free dofs; the frame sways first, at 3.31 Hz",
          row(figbox(D.fig("fig_frame_modes", height=590)),
              col(D.eqpanel("v_f_res", "(5.104)–(5.106)", maxw=760, pad=TIGHT),
                  D.eqpanel("v_t54", "Table 5.4", maxw=820, pad=TIGHT, bg=WHITE),
                  callout("(5.97) prints k′<sub>44</sub> = 200: it is EA/L = 2000 (× 10<sup>6</sup>). Table 5.4’s FEM row is the 4-element model, not “50 elements”; eight per member bring modes 4 and 5 within about 1% of Cook et al.", "warn", 26),
                  gap=20, extra="flex:1"), gap=24, align="start"),
          notes="Assembled 15 x 15, with D1, D2 and D14 struck out (listing fv = [3:13 15]): twelve free dofs. "
                "Mode 1 at 3.31 Hz is a sideways sway: the pin and the roller do not stop the frame from leaning, only the column's bending resists it. Mode 2 bends the column, mode 3 mainly the beam. "
                "Table 5.4: modes 1 and 2 are converged with four elements; modes 4 and 5 drop by about 12% with eight per member. The 14% gap in mode 4 of the text's table is the coarse mesh, not a different formulation.")

review = table(["Week", "Element and equation", "Element matrices", "System and results"],
               [["1–2", "Bar: EA d²u/dx² = −q (2.8); WRM, Galerkin", "[k] = (EA/L)[1 −1; −1 1]; consistent {r}", "[K]{U} = {R}; reactions; σ = EΔu/L"],
                ["3", "Beam: EI d⁴w/dx⁴ = q; Hermite, 4 dofs", "[k] (3.43); consistent loads of q", "[K]{D} = {R}; M = EI d²w/dx², V = dM/dx"],
                ["4", "Truss: the bar at an angle β", "[k] = [T]<sup>T</sup>[k′][T], 4 × 4", "member force N = b′<sub>2</sub> from the local {u′}"],
                ["5", "Frame: beam-column, 6 dofs", "[k′] (4.43), [T] (4.51)", "N, V, M of each element"],
                ["6", "Buckling: EI d⁴w/dx⁴ + P d²w/dx² = 0", "[k], [" + kG + "] (5.82)", "([K] − P[" + KG + "]){D} = 0; P<sub>cr</sub> = π²EI/(KL)²"],
                ["7", "Vibration: <span style=\"white-space:nowrap\">EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = 0</span>, <span style=\"white-space:nowrap\">EA ∂²u/∂x² − ρA ∂²u/∂t² = 0</span>", "[k], [m] (5.23), (5.49), (5.90)", "([K] − ω²[M]){D} = 0; ω = √λ, f = ω/2π"]],
               [8, 32, 28, 32], size=24)
D.content("review", "Block 5 · Weeks 1–7 on one page", "One pipeline for the whole first half — and for the Test",
          D.eqpanel("d_pipeline", maxw=1440, pad=TIGHT, bg=WHITE)
          + review
          + callout("Checks: units, symmetry of [k] and [m], equilibrium, rigid moves (zero force, full mass), eigenvalues above exact.", "ok", 26),
          notes="Five minutes. Every week followed the same pipeline; only the equation, the element matrices and the last step changed. "
                "For the Test: be able to derive an element matrix entry by integration, assemble two elements by hand, impose the supports, and solve a 2 x 2 system or eigenproblem. "
                "Use each week's Explorer and code to check a hand calculation, and the find-the-slip questions on the pages to practise the checks.")
D.activity("exit", 5, 5, "individual · exit ticket", "Weeks 1–7 in four questions",
           D.card(D.h3("A bar element, L = 2 m, EA = 4 × 10<sup>5</sup> kN, ρA = 3 t m<sup>−1</sup>")
                  + D.ul(["(a) Write its [k] and its consistent [m] with numbers.",
                          "(b) Fixed at node 1, free at node 2: find λ, ω and f.",
                          "(c) Which matrix of which week turns a frame element’s [m′] into the global [m]?",
                          "(d) Buckling loads and frequencies from Hermite elements: above or below the exact values? Why?"], 30, gap=12), extra="width:1050px"),
           D.card(D.h3("Hint") + D.p("[k] = (EA/L)[1 −1; −1 1], [m] = (ρAL/6)[2 1; 1 2]. Strike row and column 1: λ = k<sub>22</sub>/m<sub>22</sub>. Name and matric number on the sheet: for feedback, not marks.", 28), extra="flex:1"),
           "Five minutes.",
           notes="Answers (fe_vibration.k_bar, m_bar, bar_vibration(1, ...)): (a) [k] = 2 x 10^5 [1 -1; -1 1] kN/m; [m] = [2 1; 1 2] t (rho A L/6 = 1 t). "
                 "(b) lambda = 2e5/2 = 1.0 x 10^5 s^-2, omega = 316.2 rad/s, f = 50.3 Hz (the closed form 3E/(rho L^2) gives the same). "
                 "(c) the 6 x 6 [T] of Week 5 (4.51): [m] = [T]^T[m'][T], as for [k]. "
                 "(d) Above, both: an assumed shape is stiffer than the real one; with the consistent mass the frequencies converge from above, with error proportional to h^4 for Hermite elements.")
D.content("summary", "Wrap-up · what to take away and what to prepare", "After the break: two-dimensional heat transfer",
          two_col(D.card(D.h3("Today in four lines") + D.ul(["{R} = 0, inertia instead: ([K] − ω²[M]){D} = 0, λ = ω², f = ω/2π.", "<span style=\"white-space:nowrap\">EA ∂²u/∂x² − ρA ∂²u/∂t² = −q (5.10)</span>; <span style=\"white-space:nowrap\">EI ∂⁴w/∂x⁴ + ρA ∂²w/∂t² = q (5.36).</span>",
                                                              "m<sub>ij</sub> = ρA∫N<sub>i</sub>N<sub>j</sub> dx; beam m<sub>24</sub> = −3L²ρAL/420, not −13L² (5.49).", "Worked Example 5.1: ω = 20.59, 130.08 rad/s against 20.58, 128.98; error ÷16 per halving."], 28, gap=10)),
                  col(D.card(D.h3("Before the Test, and Week 9") + D.ul(["Revise Weeks 1–7 with the one-page table (§6 of this part).", "Exercises on this part’s page (new numbers each attempt).", "Vibration Explorer tasks 1–4.", "Week 9: read the 2D heat transfer page (Part 1)."], 28, gap=10)),
                      D.p("Questions: arazin@utm.my · Office M50-02-29", 26, MUTED)),
                  lw=940),
          notes="Close on time. The Test is this week and covers Weeks 1 to 7. After the mid-semester break, Week 9 starts two-dimensional heat transfer: the same pipeline on a plate, with triangles and rectangles instead of line elements.")

order = D.write("2026-11-30T09:00:00Z")
decklocal.finish(ROOT)
print(len(order), "slides:", order)
