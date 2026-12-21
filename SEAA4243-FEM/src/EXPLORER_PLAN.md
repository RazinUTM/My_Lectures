# SEAA 4243 — layered Explorers: plan, pilot and Weeks 3–7 (4 Dec 2026)

`HANDOVER.md` points to this file. The plan of the earlier design workflow was never committed, so this one was
written afresh from the lecturer's request and the code as it stands. It is the specification the pilot was built
from, and the pattern for Weeks 3–7.

## The request

1. More Explorers, from different perspectives, for different layers of students: those who grasp quickly and those who struggle.
2. Explorers on the mathematical derivations.
3. Explorers that go beyond the textbook.
4. (4 Dec 2026, second message) Do not ration them by weekly lecture hours: they are for exploring outside class.

## Design

**One core Explorer per week stays as it is.** Its tasks are tracked, count in the progress bar and are used in
class. Nothing in it changes, so the 339 checks of the review pass still hold.

**Around it, optional Explorers in three layers.** A student picks by need, not by label; no layer is named after ability.

| Layer | Name | Question it answers | Form |
|---|---|---|---|
| 1 | Foundation | “What is actually happening?” | One idea, one thing to drag, the physics before the symbols |
| 2 | Derivation | “Where does each term come from?” | Every symbol of the derivation tied to a number or an area on the screen |
| 3 | Beyond the text | “What if, and why?” | Questions the text does not ask; the answer is found by experiment |

Rules for every layered Explorer:

- **Optional and untracked in the progress bar.** Its own tasks tick inside it (this browser), and the part page
  shows “n of m done” on its card, but the page’s percentage is unchanged. (Request 4; also keeps the study-time
  figures of the page honest.)
- **Small.** One to three views, three or four tasks, each with a “Check answer”. 10–20 minutes.
- **Bilingual**, unlike the core Explorers so far: Malay narration with English technical terms, following the
  course language (`seaa4243-prefs`), with its own BM/EN button. Reason: Layer 1 is for the student who is already
  struggling with the English of the text.
- **Says where it fits**: the Notes sections it supports, and the next layer up.
- **Numbers**: every number in a “Check answer” is printed by `src/mj/labs/ref/layers_ref.py` (numpy, with
  `code/fe_bar.py` where it covers the case), and the browser test compares the Explorer’s own values with them.

## Architecture

```
src/mj/labs/lab_kit.js          shared kit: language, theme, tasks and ticks, plots with draggable handles, bar physics
src/mj/labs/bar-*.src.html      one source per layered Explorer ( /*{{KIT}}*/ placeholder beside CSS, CORE, UI )
src/mj/labs/ref/layers_ref.py   reference numbers → ref/layers_ref.json
src/mj/labs/build_labs.py       POSE gains the new ids; KIT is inlined when the source asks for it
src/tools/sync_labs.py          CODE gains the new ids
src/tools/content_pNN.py        PART["more_labs"] = [...]   and   MORE("id id") markers in the notes
src/tools/build_part.py         the Explorer tab gets a shelf: core first, then the layers; the iframe swaps
shared/course.js, course.css    shelf, done counts, “Explore further” boxes in the notes, back bar
src/tools/functest_layers.cjs   the new Explorers alone (desktop, phone, both languages) and inside the part pages;
                                recipes in functest_layers_<week>.json
```

Part page, Explorer tab:

```
┌ shelf ──────────────────────────────────────────────────────────────────────┐
│ [Core] Bar Explorer   [1 Foundation] Slice   [2 Derivation] Knob   [3 Beyond] Weights │
└─────────────────────────────────────────────────────────────────────────────┘
┌ iframe: the chosen Explorer ───────────────┐ ┌ Tasks · Bar Explorer (tracked) ┐
│                                            │ │ shown for the core only         │
└────────────────────────────────────────────┘ └─────────────────────────────────┘
```

Notes: `MORE("bar-slice")` puts an “Explore further · optional” box in a section, filled by `course.js` from the
shelf; its button opens the Explorer tab on that Explorer, with the same back bar as “Try it yourself”.

## Pilot: the Bar weeks

Text’s bar throughout: E = 200 × 10⁶ kN/m², A = 0.04 m², L = 5 m, P = 10 kN, q₀ = 2 kN/m; loads uniform,
triangular, parabolic, sine as in the Bar Explorer.

### Week 1 · `1d-01-bar-1`

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `bar-slice` | 1 | Notes §2–§3 | Drags a slice along the bar and changes its width: the free body, F(x) and F(x+dx), ΔF = −∫q dx, and ΔF/dx → −q(x) as dx shrinks. Then cuts the bar into n slices and adds their elongations to get u(L). |
| `bar-knob` | 2 | Notes §4–§5 | The quadratic guess has one free coefficient left after the two boundary conditions. Drags it and watches R(x), R at a movable collocation point, the area ∫R dx, ∫R² dx and a Galerkin-weighted area. Sees that each method is one way of choosing the knob, and that one knob cannot make both the support force and the tip displacement exact. |
| `bar-weights` | 3 | Notes §5–§6 | Five ways to force the residual on the same guess: collocation at equal points, collocation at Gauss points, subdomain, moments (the text), Galerkin in weak form. Finds which give the exact support force or tip displacement, and why Gauss-point collocation behaves like the moments method. |

### Week 2 · `1d-02-bar-2`

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `bar-nodes` | 1 | Notes §2, §5 | Drags the nodal displacements of 1–4 linear elements: u(x) as a sum of hats, the element forces, the out-of-balance force at each node, the potential energy. Balancing every node is the finite element solution; “balance this node” shows why the equations are simultaneous. |
| `bar-weak` | 2 | Notes §3–§4 | Integration by parts with numbers: the boundary term, the stiffness term and the load term of one element. Clicks a cell of [k] to see N′ᵢ EA N′ⱼ and its area, and a row of {q} to see Nᵢ q and its area; linear and quadratic elements. |
| `bar-exact` | 3 | Notes §6 | Three questions: why the nodes are exact (the Green’s function is in the mesh), where the element force is best (Gauss points), and what happens when EA varies inside an element (a tapered bar; exactness lost, and recovered with the exact shape functions). |

## As built (4 Dec 2026)

| id | Name | Views | Tasks |
|---|---|---|---|
| `bar-slice` | Slice Explorer | One slice · From force to displacement | `cut`, `limit`, `sum`, `ode` |
| `bar-knob` | Residual Explorer | one view | `area`, `point`, `lsq`, `two` |
| `bar-weights` | Weights Explorer | one view | `equil`, `tip`, `gauss`, `race` |
| `bar-nodes` | Node Balance Explorer | one view | `one`, `couple`, `energy`, `we21` |
| `bar-weak` | Weak Form Explorer | five steps | `k12`, `k22`, `tri`, `ends` |
| `bar-exact` | Why-Exact Explorer | Nodes · Element force · EA varies | `green`, `gauss`, `taper`, `spring` |

Where the numbers changed the specification:

- `bar-knob`: least squares gives the same a₃ as the weight 1 for every load, since ∂R/∂a₃ is a constant; with the
  parabolic load no a₃ makes both the support force (needs EA·a₃ = −0.3333) and the tip displacement (−0.5) exact.
- `bar-weights`: the equations are solved in s = x/L, because the raw monomial system at L = 5 m loses digits by
  degree 6. Collocation at Gauss points equals the moments method exactly when the degree of the load is at most
  n − 1 (triangular from n = 2, parabolic from n = 3), not at parabolic n = 2. Moments and subdomain also give the
  exact tip displacement for the sine load, by symmetry; only weak-form Galerkin does so for every load and degree.
- `bar-weak`: step 1 shows the residual of the element’s own u = ΣNⱼuⱼ, since the exact u has none. For quadratic
  elements the exact nodal displacements satisfy [k]{u} = {q} + {b} for the uniform and triangular loads only
  (parabolic: 0.056 kN out; sine: 0.24 kN); the Explorer shows the gap.
- `bar-exact`: the taper task uses β = 0.75. With β = 0.5 and the text’s uniform load, F = 20 − 2x is proportional to
  A(x), u is a straight line and every element is exact; that coincidence closes the task. Observed orders: linear
  elements, sine load, EA du/dx 1.00 at the element ends and 1.99 at the midpoints; quadratic 2.00 and 3.00.
- `bar-nodes`: sweeps until the largest out-of-balance force is below 1% of the total load: 1, 8, 15, 25 for one to
  four elements.

Not done in the pilot (the course home lists them since Weeks 3–7 were added): the layered Explorers are not in the QR
posters, in the decks or in Dr RJ’s manifest; the core Explorers are still English only (done later the same day: see the last section); the task recipes of the test set the Explorer’s state directly
(real clicks and drags were checked by hand while building, not by the suite).

## Test

```bash
cd SEAA4243-FEM/src/mj/labs/ref && python3 layers_ref.py            # reference numbers
cd SEAA4243-FEM/src/tools && export NODE_PATH=$(npm root -g)
node functest_layers.cjs [--shots <dir>]                            # the six Explorers, alone and in the pages
node functest_1d.cjs 1d-01-bar-1 --ms '#b-we11=we11'                # the pages as before (see HANDOVER.md)
```

## Weeks 3–7 (approved by the lecturer on 4 Dec 2026, after the pilot)

The lecturer accepted the pilot and the recommendations with it: the optional Explorers stay out of the progress bar,
the three layer names stay, three per week (one per layer), the core Explorers become bilingual as separate work, and
the listing on the course home, the QR posters, the decks and Dr RJ’s manifest follows once the wording is settled.

Same kit and the same rules as the pilot. Every number comes from `ref/ref_<id>.py` (numpy, importing `code/fe_*.py`
where it covers the case). Sign conventions and data are those of the week’s notes and of its `fe_*.py`.

### Week 3 · `1d-03-beam` (Worked Example 3.1: cantilever, L = 4 m, EI = 200e6 × 1.333e-4 kN m², q = 2 kN/m and P = 5 kN down)

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `beam-bend` · Bending Explorer | 1 | Notes §1–§2 | One element. Drags its four dofs w₁, θ₁, w₂, θ₂: w(x) = ΣNᵢdᵢ, the slope, the curvature w″, M = EI w″ (a straight line) and V = EI w‴ (a constant), and the end forces [k]{d}. Rigid-body motions (translation, rotation) bend nothing; θ₁ = −θ₂ is pure bending; one unit dof gives a column of [k]. |
| `beam-hermite` · Hermite Explorer | 2 | Notes §2–§4 | The cubic w = a₁ + a₂x + a₃x² + a₄x³ and the four conditions that turn it into N₁ … N₄ (a 4 × 4 system shown with numbers). A cell of [k] as the area under Nᵢ″ EI Nⱼ″, a row of {q} as the area under q Nᵢ (uniform, triangular, a point load), and how many Gauss points each needs. |
| `beam-deep` · Deep Beam Explorer | 3 | Notes §6 | Three questions the text does not ask: where between the nodes is EI w″ best (the two Gauss points; the end forces are exact); when does shear deformation matter (Timoshenko against Euler–Bernoulli as L/h falls); and why a linear shear-flexible element locks with full integration and recovers with one point. |

### Week 4 · `1d-04-truss` (Worked Example 4.1: nodes (0, 0), (4, 0), (0, 5); EA = 8 × 10⁶ kN; P = 10 kN down at node 2)

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `truss-turn` · Projection Explorer | 1 | Notes §1–§2 | One member, turned by dragging its end; the displacement of that end is a vector the student drags. Its projection on the member, u′ = u c + v s, is the only part that stretches it: N = (EA/L)(u′₂ − u′₁), and the member pushes back with N c and N s. A displacement across the member costs nothing (to first order). |
| `truss-tkt` · Transformation Explorer | 2 | Notes §3–§4 | [k] = [T]ᵀ[k′][T] one cell at a time: unit displacement at dof j → projection (c or s) → axial force EA/L → resolved back at dof i (c or s). Every column is a set of forces in equilibrium, so [k] is singular. Then two members at one free joint: the 2 × 2 joint stiffness as a sum, singular when the members are in one line. |
| `truss-stable` · Stability Explorer | 3 | Notes §4–§6 | When [K] cannot be solved, and when it nearly cannot. A shallow two-bar truss: forces and deflection grow as the rise falls. A panel with and without its diagonal: the zero eigenvalue of [K] and the mechanism it draws. Counting m + r against 2j is necessary, not sufficient. |

### Week 5 · `1d-05-frame` (Worked Example 4.2: column 5 m, beam 4 m, E = 200e6 kN/m², A = 0.04 m², I = 1.333e-4 m⁴)

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `frame-joint` · Rigid Joint Explorer | 1 | Notes §1–§2 | A column and a beam meeting at one free joint with three dofs. Drags u, v and θ of the joint: both members deform (stretch and bend), the angle between them stays 90°, and the joint needs forces to hold it there. A rotation shares the moment in proportion to 4EI/L; a sway bends the column and stretches the beam. Balancing the joint under the load is the finite element solution. |
| `frame-tkt` · Frame Transformation Explorer | 2 | Notes §2–§3 | The 6 × 6 [k] = [T]ᵀ[k′][T] as the member turns: each cell split into its bar part and its beam part, k₁₁ = (EA/L)c² + (12EI/L³)s². Then member loads: a load across an inclined member, its fixed-end forces {q′} in local axes and {q} = [T]ᵀ{q′} at the joints; a vertical (gravity) load resolved into its two parts. |
| `frame-hinge` · Release Explorer | 3 | Notes §5–§6 | Hinges, which the text’s element does not have. Condensing the end rotation out of [k′] gives 3EI/L in place of 4EI/L. A portal frame with rigid knees, one hinge, two hinges: where the moment goes, how the sway grows, and when the frame becomes a mechanism. The beam-to-column stiffness ratio from 0 to ∞. |

### Week 6 · `1d-06-buckling` (Worked Example 5.2: pinned–pinned column, L = 4 m, EI = 200e6 × 0.2⁴/12 kN m²)

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `buck-pdelta` · P–Δ Explorer | 1 | Notes §1–§2 | A rigid column on a rotational spring, one dof, with a small side load H and an axial load P. Equilibrium on the deflected shape, by hand increments: each extra deflection is P/P_cr of the last, a geometric series with sum 1/(1 − P/P_cr). The effective stiffness k − PL is [K] − P[K_G] with one dof; at P_cr it is zero and any deflection is in equilibrium. |
| `buck-kg` · Stress Stiffness Explorer | 2 | Notes §3–§4 | Where [k_G] comes from: the ends of a bent element come closer by ½∫(w′)² dx and P does work on that shortening. A cell of [k_G] as the area under Nᵢ′Nⱼ′. Then the Rayleigh quotient P = ∫EI(w″)² dx / ∫(w′)² dx for a shape the student drags: never below P_cr. |
| `buck-imperf` · Imperfection Explorer | 3 | Notes §6 | Real columns are not straight. An initial bow a₀ grows as a₀/(1 − P/P_cr); the Southwell plot reads P_cr from measurements taken well below it; first yield (Perry–Robertson) puts the failure load under Euler’s. Then the finite element side: P₁ always from above, and a stepped column with no closed form. |

### Week 7 · `1d-07-vibration` (Worked Example 5.1: cantilever, L = 4 m, EI as Week 6, ρA = 76 × 0.04 = 3.04)

| id | Layer | Supports | What the student does |
|---|---|---|---|
| `vib-sdof` · Oscillator Explorer | 1 | Notes §1–§2 | One mass on a bar: pull it, let go, time the period (animated from the exact solution). T = 2π√(m/k) does not depend on the amplitude; strain and kinetic energy trade places. Then two masses: released in a mode shape they move in step at one frequency; released anyhow, the motion is the sum of the two modes. |
| `vib-mass` · Mass Matrix Explorer | 2 | Notes §3–§4 | Where [m] comes from: the inertia load ρA ü of an accelerating element is a distributed load, and its equivalent nodal loads are [m]{d̈} (for the bar, the triangular load of Week 2). The entries add to the mass of the element. Then the Rayleigh quotient ω² = {d}ᵀ[K]{d} / {d}ᵀ[M]{d} for a shape the student drags: never below ω₁². |
| `vib-lumped` · Lumped Mass Explorer | 3 | Notes §4–§5 | Consistent mass gives frequencies from above, lumped mass from below; the average of the two is better than either by orders. Modes are orthogonal through [M] and [K], not as plain vectors. The highest modes of a mesh are not to be trusted: how many modes per element count. |

### Building them: the contract (as in the pilot)

- Files of one Explorer: `src/mj/labs/<id>.src.html`, `src/mj/labs/ref/ref_<id with _>.py`; of one week:
  `src/tools/functest_layers_<week>.json` and the week’s `content_p1N.py` (`more_labs`, three `MORE("id")` markers,
  each after a `TRY()` if the section has one and before its `KP()`).
- Header: eyebrow, `<h1>`, `<span class="lvl lN">`, lede, `.fits` (supports, before, after, and the core Explorer).
  Three or four tasks (`<li data-ms>`), each with “Check answer”; a milestone fires only from `render()` through `K.done()`.
- Bilingual: `data-bm` on static text, `K.t(en, ms)` in the script; Malay narration, English technical terms.
- `window.<Name>Lab = { state(), set(obj), values() }`; `values()` has exactly the keys of `ref()`, to 1e-6 relative.
- Fits 390 px without sideways scroll; touch drags do not scroll the page (`K.drag`); dark theme through the CSS variables.
- Build and test one week: `python3 build_labs.py <ids>`, `python3 ../../tools/sync_labs.py <ids>`,
  `python3 ref/layers_ref.py <ids>`, `python3 build_part.py content_p1N`, `node functest_layers.cjs --page <slug>`,
  then `node functest_1d.cjs <slug> --ms …` as in `HANDOVER.md`.

### As built, Weeks 3–7 (4 Dec 2026)

| id | Name | Layer | Notes | Views | Tasks |
|---|---|---|---|---|---|
| `beam-bend` | Bending Explorer | 1 | §1–§2 | one view | `rigid`, `pure`, `column`, `cant` |
| `beam-hermite` | Hermite Explorer | 2 | §2–§4 | From the cubic to Nᵢ · A cell of [k] · A row of {q} | `n3`, `k24`, `one`, `load` |
| `beam-deep` | Deep Beam Explorer | 3 | §6 | Where is EI w″ best? · When does shear matter? · Why does an element lock? | `gauss`, `order`, `shear`, `lock` |
| `truss-turn` | Projection Explorer | 1 | §1–§2 | one view | `along`, `proj`, `across`, `we41` |
| `truss-tkt` | Transformation Explorer | 2 | §3–§4 | One cell of [k] · Two members at a joint | `k12`, `b90`, `column`, `joint` |
| `truss-stable` | Stability Explorer | 3 | §4–§6 | A shallow truss · A panel and its diagonal | `shallow`, `flat`, `mech`, `count` |
| `frame-joint` | Rigid Joint Explorer | 1 | §1–§2 | one view | `rotate`, `sway`, `balance`, `scale` |
| `frame-tkt` | Frame Transformation Explorer | 2 | §2–§3 | [k], cell by cell · Loads on the member | `mix`, `k12`, `k33`, `gravity` |
| `frame-hinge` | Release Explorer | 3 | §5–§6 | One member, one hinge · A portal with hinges · Stiff beam, soft beam | `cond`, `three`, `mech`, `ratio` |
| `buck-pdelta` | P–Δ Explorer | 1 | §1–§2 | one view | `half`, `grow`, `stiff`, `eigen` |
| `buck-kg` | Stress Stiffness Explorer | 2 | §3–§4 | Shortening and work · A cell of [k_G] · Rayleigh quotient | `short`, `kg13`, `gauss`, `rayleigh` |
| `buck-imperf` | Imperfection Explorer | 3 | §6 | An initial bow · First yield · A stepped column | `bow`, `southwell`, `yield`, `step` |
| `vib-sdof` | Oscillator Explorer | 1 | §1–§2 | One mass · Two masses, two modes | `period`, `mass`, `mode`, `sum` |
| `vib-mass` | Mass Matrix Explorer | 2 | §3–§4 | Inertia load becomes [m] · Rayleigh quotient | `tri`, `rigid`, `rq`, `bound` |
| `vib-lumped` | Lumped Mass Explorer | 3 | §4–§5 | Consistent or lumped? · Orthogonal, but how? · Which modes to trust? | `sides`, `half`, `orth`, `high` |

Where the numbers changed the specification:

- `beam-deep`: for the uniform load of Worked Example 3.1, EI w″ is exact at the two Gauss points and EI w‴ at the
  mid-point, so there is no order to observe; a triangular load was added (orders 3 and 2 there, 2 and 1 at the element
  ends). The locking study runs to 64 elements (L/h = 20, full integration: 3.0% of the exact tip deflection with 2
  elements, 66.6% with 16, 88.9% with 32). It takes I = 0.2⁴/12 (EI = 26 666.7), ν = 0.3 and k_s = 5/6; the other two
  Beam Explorers keep the text’s EI = 26 660. One-point integration of the Hermite [k] leaves three zero-energy modes.
- `truss-turn`: dragging changes the angle only (L = 5 m); movements are in hundredths of a millimetre so that the
  forces have the size of Worked Example 4.1. `truss-tkt` uses the exact coordinates of that example (−6.09, 24.88, 7.62
  against the text’s rounded −6.10, 24.9, 7.61). `truss-stable`: linear theory only, so snap-through is not shown; the
  case “count met, still a mechanism” is the same panel with pins at both feet and no diagonal.
- `frame-joint`: EA/L is about 781 times 12EI/L³, so the beam carries 99.87% of a side load in tension and the drawing
  needs two magnifications (translations × 50 000, rotations × 2 000); seeing it at one scale is the fourth task.
  `frame-hinge`: with the real A, fixed bases and both knees hinged give 25.004 and 24.996 kN m, not 25 exactly.
- `buck-pdelta`: rigid bar of 4 m on a spring of 4000 kN m/rad, so P_cr = 1000 kN. `buck-kg`: two Gauss points give
  k_G13 = −0.5 in place of −0.6 (three are exact); the best polynomial trial is +0.056% above P_cr, not exact.
  `buck-imperf`: the Southwell plot is exact for a first-mode bow, so a third-mode part can be switched on (−3.25% with
  readings to 0.3 P_cr, −0.44% to 0.9); f_y = 275 MPa; for the text’s column the squash load (11 000 kN) is below
  Euler’s (16 449 kN) and first yield is at 8754 kN. Stepped column, middle half stiffened twice: +67.6%.
- `vib-sdof`: a soft bar (k = 10–160 kN/m, m = 0.25–4 t) so that the period, 0.25–4 s, can be timed; the motion is drawn
  from the exact solution. `vib-mass`: the Rayleigh quotient is on the fixed–free bar (1.7321 with one element, 1.6114
  with two, exact π/2). `vib-lumped`: consistent mass +0.644%, lumped −0.641% (4 elements, mode 1); their average is of
  fourth order but comes from below, so it is not a bound; within 5%, about a third of the modes of a mesh can be
  trusted (16 elements: 6 lumped, 11 average, 6 consistent).

Not done: the QR posters and the decks do not point to the optional Explorers; Dr RJ’s manifest does not list them (the
tutor files are made by the pinned `tools/rz-tutor`); the core Explorers are still English only (done later the same day: see the next section); dark theme was looked
at on twelve of the fifteen, not all; the Malay and the task wording are the AI’s and wait for the lecturer.

## Core Explorers in two languages, and derivatives as fractions (4 Dec 2026)

The lecturer, after checking Weeks 3–7: make the core Explorers bilingual and, if possible, write the mathematics of
the Explorers in the notation he usually uses, such as the derivative terms.

Language. The six core Explorers of Weeks 1–7 (`bar`, `beam`, `truss`, `frame`, `buckling`, `vibration`) now follow
the course language and theme and carry the same BM/EN button as the optional ones. The mechanism moved from the kit
into `lab_ui.js`, so that an Explorer does not need the kit to be bilingual: `UI.i18n(render)` once at start-up (button,
stored language and theme, `render` again when the language changes), `UI.t(en, ms)` in the script,
`<tag data-bm="Malay">English</tag>` and `data-bm-aria` in the page. The kit (`K.init`, `K.t`) now calls the same code.
The strip and the licence footer that `tools/sync_labs.py` puts around an Explorer opened on its own follow the language
too. About 840 pairs of strings in the six sources.

Rules kept: Malay narration, technical terms in English; the tasks reuse the Malay of the part pages
(`tools/content_p1N.py`); no id, task id, control, number or English wording changed (notation apart). These stay
English in both languages because the notes, the pages and the optional Explorers refer to them by name: the
Explorer's name, the eyebrow, the tab names, the “Worked Example n.n” buttons, “Next”, “Back”, “Reset”, the options
that are technical terms (Collocation, Weighted residual, Linear, Quadratic, the support names), symbols and units.

Notation, in all 27 Explorers of Weeks 1–7 and in both languages (the lecturer's notation card and the equations of the
notes: derivatives are fractions, never primes):

| Where | Written | Example |
|---|---|---|
| A sentence, a label, a table head, a readout, a canvas | linear, with superscripts | EA d²u/dx² = −q, EI d²w/dx², dNᵢ/dx, (dNᵢ/dx)(dNⱼ/dx) |
| At a point | a bar and a subscript in HTML; “at x = L” in plain text | EA du/dx\|ₓ₌L = P; “EA du/dx at x = 0” |
| An equation on its own line (`.eqn`) | stacked: `UI.dd("u", "x", 2)`, `UI.frac(a, b)`, CSS `.fr` in `lab.css` | bar-weak steps 1–3, bar-weights, bar-exact, beam-bend, beam-hermite, buck-kg |
| Not derivatives: left as they are | the primes of the text's local axes and local quantities | x′, y′, u′₁, {d′}, {b′}, {q′}, [k′], m′ |
| Time derivatives | dots, as the notes write them; the two wave equations of the Vibration Explorer as ∂²/∂t², as the notes write those | {d̈}, ü; EA ∂²u/∂x² − ρA ∂²u/∂t² = 0 |

Matrices and vectors were already in that notation ([k], [K], {u}, {R}, [T]ᵀ). No derivative prime is left in any of
the 27 sources; Truss, Frame and Vibration keep their primes because every one of them is a local quantity.

Test: `tools/functest_core.cjs` walks each core Explorer the same way in English and in Malay (every tab; the last and
the first option of every segmented control; every button), at 1280 px and 390 px, and after each step compares every
number shown, in the page and on the canvases: the Malay must carry the same numbers as the English, and the English
numbers must be those recorded before the work (`--compare`; about 55 000 numbers per width over 174 steps). 168 checks
pass; the layered test (1065) and the seven part pages (333) pass on the same build; two builds in a row are
byte-identical.

Small changes on the way: readout labels and control headings of the Bar and Buckling Explorers keep the case of their
symbols (they were forced to capitals: “EA DU/DX”); in the Beam Explorer the heads of the end-force table are
“EI d²w/dx²” and “EI d³w/dx³” (the “M =” and “V =” in front made the table scroll sideways); in `bar-weak` the y-axis of
the step-3 chart reads “integrand” (the full product is in the caption above it); the theme of a core Explorer now
follows the course preference, as the optional ones do.

Not done: the four 2D Explorers (`shape`, `heat`, `cant`, `stress`) are still English only (their tests need Python's
Playwright, which this environment does not have); the text of the part pages still writes derivatives with primes
(about 330 in `tools/content_p11.py`–`content_p17.py`, about 20 lines of the notes' equations and some figure labels),
so a task in the page can read “EA u′” where the Explorer reads “EA du/dx”; the Malay of the six core Explorers is the
AI's and waits for the lecturer; a few words differ from the part pages on purpose of the rule “technical terms in
English” (“nilai exact” in the Explorers, “nilai tepat” in the pages; “slope” against “cerun”) and need one decision.

## The 2D Explorers in two languages; the notes follow the notation (21 Dec 2026)

The lecturer: “teruskan kerja-kerja open item” and “saya setuju guna tepat” (21 Dec 2026).

The four 2D Explorers (`shape`, `heat`, `cant`, `stress`) now follow the course language and theme and carry the BM/EN
button, by the mechanism of the six 1D core Explorers (`UI.i18n(render)`, `UI.t`, `data-bm`): about 220 English–Malay pairs (`shape` 31, `heat` 65, `cant` 75, `stress` 49); where a page task quotes a label of its Explorer, the Malay task quotes the Malay label. Stay English, as in
the 1D ones: the Explorer's name, the “Worked Example”, “Text example” and “Reset” buttons, option names the pages quote in
English (“Fixed: u = v = 0”, “Vertical only: v = 0”, ANSYS's “Averaged”), symbols and units. `tools/functest_core.cjs`
now walks all ten core Explorers; on `main` the four 2D ones failed their 32 language checks (16 for each pair), and now pass.

Malay terms made one with the pages: the core Explorers and `bar-exact` say “tepat” for exact (163 places, with `bar-weights`, `buck-kg` and the kit's `pct()`; the rule of
4 Dec had kept “exact”), and `buck-imperf` and `buck-kg` say “slope” for slope where they said “cerun” (5 times).

The notes now write derivatives as the Explorers do (text, equations, figures, mini-Explorers and slides of Weeks 1–7; see
`DECISIONS.md`, 21 Dec 2026), so a task on a page and its Explorer read the same: the gap named in the section above is
closed. A prime means only a local axis or local quantity of the text, on the pages as in the Explorers.

Open decisions for the lecturer are listed in `HANDOVER.md`.
