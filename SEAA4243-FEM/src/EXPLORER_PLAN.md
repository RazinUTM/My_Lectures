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
src/tools/functest_layers.cjs   the new Explorers alone (desktop, phone, both languages) and inside the part pages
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

## Scale to Weeks 3–7 (after the lecturer has seen the pilot)

Same three layers per week, same kit. First candidates:

| Week | 1 Foundation | 2 Derivation | 3 Beyond the text |
|---|---|---|---|
| 3 Beam | Curvature from two rotated sections; build v(x) by dragging four DOFs | Hermite shape functions from the four conditions; [k] cell ↔ ∫N″ᵢ EI N″ⱼ | Shear deformation (Timoshenko) and locking; where M is best |
| 4 Truss | One member, its local and global axes: rotate it, watch c and s | [T]ᵀ[k][T] term by term | Mechanisms and near-singular [K]; member force sensitivity |
| 5 Frame | Bar + beam in one member; which DOF moves what | Transformation of the 6 × 6 and fixed-end forces | Releases (hinges), axial–bending coupling |
| 6 Buckling | The P–Δ effect on one column, by hand increments | [k_G] from the work of P on the shortening | Imperfection sensitivity; eigenvalue convergence from above |
| 7 Vibration | One mass on a bar: release and count the period | Consistent mass from ∫Nᵢ ρA Nⱼ; Rayleigh quotient | Lumped against consistent mass; mode orthogonality |

Open decisions for the lecturer are listed in `HANDOVER.md`.
