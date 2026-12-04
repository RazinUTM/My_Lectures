# SEAA 4243 — layered Explorers: plan and pilot (4 Dec 2026)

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

Not done in the pilot: the layered Explorers are not on the course home, in the QR posters, in the decks or in Dr RJ’s
manifest; the core Explorers are still English only; the task recipes of the test set the Explorer’s state directly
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

Open decisions for the lecturer are listed in `HANDOVER.md`.
