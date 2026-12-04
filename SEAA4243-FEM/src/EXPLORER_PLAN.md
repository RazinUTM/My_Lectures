# Layered Explorers — plan (design workflow, 4 Dec 2026)

Synthesized by a judge from three independent proposals (student-layers-first, derivation-first, feasibility-first), each checked against the code. Full maps, proposals and scores: `src/design/explorer_design_2026-12-04.json`. Nothing here is built yet; the lecturer reviews the pilot before Weeks 3–7.

## Scores

| Proposal | Pedagogy | Coverage | Feasibility | Maintainability | Beyond | Comment |
|---|---|---|---|---|---|---|
| Proposal 1 (student-layers-first) | 5 | 5 | 2.5 | 3 | 4.5 | Best teaching design: concreteness fading in the Lihat route, faded completion items, predict-first gates, a private 'Semak pantas' route suggestion, and every Lihat item aimed at a week's ERRSPOT slip. Toolchain claims are mostly right. Function names in code/fe_*.py exist (e.g. fe_bar.collocation(points=...), fe_truss.solve_truss raising on a singular [K], fe_beam.k_beam_integrated(ngauss=3)). The sync_labs CODE citation is off by a few lines (CODE is at lines 13-16).

One substantive error, checked numerically against fe_bar: it says the Π(a2,a3) minimum 'coincides with the Galerkin/WRM answer'.
- That holds only for the uniform load, where every method is exact.
- With the parabolic load and u = a2 x + a3 x², the Ritz minimum (a2 = 1.75e-6, a3 = -3.75e-8) equals ONE QUADRATIC FE ELEMENT (Week 2). Its tip is exact (7.8125e-6 m) and its reaction is 14.00 kN.
- The Week 1 WRM gives a3 = -4.17e-8, an exact reaction (13.33 kN), a tip 6.7% low and a higher Π (-4.8843e-5 against -4.9063e-5 kN·m).

Scale is the weak point:
- about 20 new labs and 90-110 days
- a pilot of about 3 weeks that builds four engines and four labs at once
- a course.js change that is described only loosely |
| Proposal 2 (derivation-first) | 4 | 5 | 3 | 3 | 5 | Most precise on the toolchain:
- render_eq.js line numbers are right (fontCache 'local' at line 15, currentColor replaced at line 36, id prefixes at lines 44-45). The map's lines 91/112/120 are wrong: the file has 52 lines.
- numpy 2.5 is present and sympy is absent: both true.
- Its energy claim is correct (dΠ/da_i = 0 is the Galerkin form with w = du/da_i).

Ideas worth grafting:
- detail levels on one derivation
- predict gates whose wrong options fail a live two-sided numeric check
- EQ() reuse of the eqs_* TeX, with \class{chg} and a build stop if the substring is missing
- a review sheet for the lecturer
- hash deep links to a step
- Phase 1 needs no course.js change

Weaknesses:
- The twin xp mini-CAS (symbolic d/dx, Gauss, matrices, in both Python and JS with golden files) is a large new language to maintain.
- The 320 KB cap is too generous.
- 'Lihat' as the brief level of a derivation is still symbolic, which is weak for students who struggle.
- 'A misprinted version visibly fails the check' is not true for typographic misprints. For example, P+ql read as P+qL is numerically identical when l = L, so it can only be a flag. |
| Proposal 3 (feasibility-first) | 4 | 5 | 4 | 5 | 4 | The best spine:
- A registry replaces POSE and CODE (it removes the silent-skip and KeyError traps found in build_labs.py:7-13 and sync_labs.py).
- Optional LIB/REF/EQS placeholder passes leave the existing sources untouched.
- A switcher on the single #labframe works with rz-share target(), which reads the live iframe.
- Route milestones are kept out of ST.lab.
- Numbers come from ref JSON exported from fe_*.py, with a --check.
- Tests loop over the registry.
- It ranks items by value for effort.

False or risky details:
- R23 says fe_buckling.solve_eigen_inv has 'per-step history'. It is numpy eigvals of inv([KG])[K], with no iteration, so an inverse-iteration function must be written.
- R13 says the Π minimum 'lands exactly on the Galerkin/WRM coefficients of the Week 1 guess tab'. That is false (see the Proposal 1 comment).
- The proposed hash '#lab/<id>' clashes with the existing 'lab/code' anchor that course.js fromHash parses (course.js:145-147), so it needs a distinct prefix.
- build_labs asserts /*{{CORE}}*/ in every lab. New 1D labs do not need the 20 KB of 2D fe_core.js, so CORE should become optional.
- The 4-6 day pilot estimate is optimistic. |

## Thesis

Each 1D week keeps its one tested core Explorer (Teras). Three optional routes go beside it, named by purpose, never by ability:
- Lihat dulu / See it first: picture first, one idea per screen, typed answers with feedback aimed at that week's ERRSPOT slip.
- Terbitan / Derive it: a step-through of the notes' own derivations. Each step is checked live with numbers on both sides; misprints appear as flagged options.
- Cabar / Beyond the text: results the textbook does not have, starting with energy and Rayleigh-Ritz.

All routes show in the part page's single Explorer iframe through a route switcher. Only the core lab's LAB_TASKS count towards progress. So a struggling student loses nothing by starting with pictures, and a strong student is never made to sit through scaffolding.

The new labs are thin pages on a few shared, tested pieces:
- a lab registry
- a language and theme bridge
- reference numbers exported from code/fe_*.py
- a 1D kernel in JS
- an answer-check widget
- one derivation-stepper template fed by data files that reuse the eqs_* TeX

This keeps the number of hand-built pages, and the risk of numbers drifting, small as the catalogue grows. The pilot covers the two Bar weeks (Parts 11 and 12), with one Explorer in each new route and one predict-first upgrade to the core Bar lab.

## Architecture

**Spine and grafts.** The spine is Proposal 3. From Proposal 2: detail levels, predict gates that visibly fail the numeric check, EQ() reuse with \class{chg}, a review sheet, and step deep links. From Proposal 1: Malay-first fading screens, a 'Laluan lain / Other routes' aside in the notes, the predict-first gate in Teras, and a private route suggestion (deferred). Rejected: Proposal 2's twin symbolic xp language (too much to maintain) and runtime MathJax (2.1 MB).

**Facts verified in the code:**
- build.sh runs build_labs.py, then build_part.py for every part, then sync_labs.py, then add_tutor.py.
- build_labs.py builds only ids in POSE, raises KeyError on an unregistered name, and asserts one <header class="top"> and the CSS, CORE and UI placeholders.
- sync_labs.py silently copies only ids in CODE.
- render_eq.js (52 lines) hard-codes fontCache 'local' at line 15, writes a fixed colour at line 36 and prefixes glyph ids at lines 44-45. Sitelib's Assets.eq recolours to currentColor.
- build_part.py emits one COURSE.lab {id, milestones from LAB_TASKS} and one iframe #labframe, and stops unless every LAB_TASKS id sits in exactly one TRY box.
- course.js drops postMessages whose lab is not C.lab.id (course.js:439), uses one labKey, and routes TRY boxes through setLabTab on #labframe by hash. fromHash already parses '#lab/code', so new hash routes need a distinct anchor prefix.
- rz-share target() reads #labframe's live location and the .tab[aria-selected] label.
- UI.milestone(lab,id) writes 'seaa4243-lab-<lab>' and posts {lab,id}.
- No lab source uses class en or ms.
- code/fe_bar.py has Bar (four loads), _gauss(n=12), collocation(points=), wrm, poly_u, poly_F, reaction, shape_linear/quadratic, k_linear/quadratic, q_element and fem. There is no energy, Ritz or norm function yet.
- numpy is present; sympy and scipy are absent.

**1. Registry.** src/mj/labs/registry.py holds, for each lab: pose, code link, layer, parts, title (en, ms), core_js (bool), budget_kb and milestones [(id, selector)].
- build_labs.py and sync_labs.py import POSE and CODE from it. The first commit leaves every built byte the same.
- build_labs writes labs/registry.json, for functest_labs.cjs and later for functest_share.cjs and make_qr_posters.cjs.

**2. build_labs.py passes.** All are optional per lab, so the 10 existing sources are untouched.
- /*{{CORE}}*/ is required only when core_js is true. New 1D labs skip the 2D fe_core.js and save 20 KB.
- /*{{LIB:name}}*/ inlines src/mj/labs/lib/<name>.js, with the same no-'</script' rule.
- /*{{REF:topic}}*/ inlines src/mj/labs/ref/<topic>.json as a frozen constant.
- <!--{{EQS:set}}--> inlines one shared <defs> of glyphs plus one <svg class="step"> per equation. Fills are recoloured to currentColor and sized in em, not 1920-canvas px.
- A lab with template 'derive' is generated from derive.src.html plus src/mj/labs/derive/<topic>.py.
- A size assert enforces budget_kb.

**3. Equations.** render_eq.js gains a --global flag (fontCache 'global', with defs collected once per set). eqlib.render(items, outdir, global_cache=True) calls it; existing pages keep the current path. Derivation TeX comes only from eqs_*.py via EQ(key, chg='substring'), which wraps the substring in \class{chg}{...}. The build stops if the key or the substring is missing.

**4. One source of numbers.**
- src/tools/export_refs.py runs first in build.sh. It imports code/fe_*.py and writes ref/<topic>.json, holding every number a new lab states, checks or uses for feedback, including wrong-answer values keyed to misconceptions.
- --check fails when the JSON is stale.
- lib/fe1d.js is a small JS kernel (Gauss rules, dense solve; bar now; beam, truss, frame, kG and mass later). It is tested in Node against the refs.
- New beyond-textbook numbers need a new tested function in code/fe_*.py first.

**5. Shared widgets.**
- lib/check.js: typed number with unit-aware tolerance, keyed wrong answers, a 3-level hint ladder, a predict-then-reveal gate with 'Just show me', and choice questions.
- lib/stepper.js plus derive.src.html: step cards with a subgoal, a pre-rendered SVG, a 'Kenapa langkah ni? / Why this step?' rule card, a live two-sided numeric check, predict gates, numeric blanks, and 'Teks tulis / Text prints' misprint flags.
- A level switch: Ringkas/Brief or Penuh/Full (Rigorous comes later).
- Hash #<set>[/<step>].
- The per-topic numeric checks live in lib/checks_<topic>.js, as named JS functions over fe1d, so the same code runs in the browser and in the Node test.

**6. Bilingual and theme.**
- lab_ui.js reads localStorage 'seaa4243-prefs' {lang, theme} (same origin) and sets data-lang and data-theme on <html>.
- It listens for 'storage' events and exposes UI.lang(), UI.L(en,ms) and UI.onLang(cb).
- lab.css mirrors course.css: :root[data-lang=ms] .en{display:none}, :root:not([data-lang=ms]) .ms{display:none}.
- data-ms is not used, because it holds milestone ids.
- The core labs gain the page's theme toggle and stay English until a separate translation pass.

**7. Part page: a route switcher on the one iframe.**
- content_pN.py gains an optional ROUTES list [(lab_id, tab, [milestone ids])]. build_part.py emits COURSE.routes and a chip row above #labframe: Teras (core name) | Lihat | Terbitan | Cabar.
- course.js:
  - showRoute(id, tab) sets lf.src and resets labLoaded.
  - setLabTab restores the core src first, so TRY boxes and 'Tab N:' tasks still land on the core lab.
  - Messages from route ids only update private chip counters, never ST.lab, MS or the progress average.
  - Hash '#lab/r:<id>[:<tab>]' opens a route.
- sitelib.ROUTE(lab, tab) emits <aside class="route">. course.js fills it with a button that opens the route and shows the existing 'Back to notes' bar. It is not a TRY box, so the build_part TRY check is unchanged.
- Pages without ROUTES behave exactly as today.

**8. Milestone ids.** They are namespaced (see.*, der.*, cab.*), stored in each route lab's own key and never in LAB_TASKS. The tutor-manifest selectors .tk[data-ms] stay unique.

**9. Tests.**
- test_fe1d_refs.py (Python).
- test_1d.cjs (Node: fe1d against the refs, every derive step's two-sided check, misprint options failing, eq keys present).
- functest_labs.cjs (Playwright over registry.json).
- functest_1d.cjs extended with a route round trip.
- Existing tests unchanged.

**10. Not done.** No second iframe, no runtime math library, no new CDN, no reordering of core tabs (additions are appended last), no change to progress weighting, no ability labels, and no data leaves the browser.

## Layers

| Layer (EN) | Layer (MS) | Who | Pattern |
|---|---|---|---|
| See it first | Lihat dulu | Students who lose the thread at signs, boundary conditions, load sharing, units or bookkeeping, or who missed the lecture. Open to all; the chip describes the activity, never the student. | Concreteness fading: a picture or physical analogue, then a pictorial model, then the matrix or equation, with the changing term highlighted.

Each screen holds one idea, at most two controls and Malay-first narration with English technical terms. It ends in a faded item: step 1 shown, then one number or one choice to make.

check.js gives:
- feedback keyed to the week's ERRSPOT slip, e.g. EA u′(L)=0 instead of P, or qL instead of qL/2
- a 3-level hint ladder: nudge, the equation, the step
- a 'Just show me' escape

Ends with a 'Now try it in Core' button. Milestones see.*, untracked. |
| Core | Teras | Everyone. The only route whose tasks (LAB_TASKS) count towards the part's progress, so progress means the same thing whatever else a student does. | The existing labs keep their tabs, TRY boxes and functest_1d unchanged. Light upgrades:
- predict-first gates replace free <details> Check answers, keeping 'Just show me'
- 'You do it' assembly mode (later)
- missing views appended as last, untracked tabs (beam convergence, buckling characteristic polynomial)
- theme sync now; Malay interface later |
| Derive it | Terbitan | Students who want to know where [k], {r}, [T]ᵀ[k′][T], [kG] and [m] come from, and students who lose marks on signs. Also revision for derivation questions in tests and the final. | One stepper template filled from a data file per topic. Each step card has:
- a subgoal label
- the notes' own equation (same eqs_* key) with the changed term highlighted
- a rule card 'Kenapa langkah ni? / Why this step?'
- a live two-sided numeric check, where the student picks values and test functions
- at 2-3 junctions, a 'what comes next?' gate whose wrong options are the ERRSPOT slip or a sign misprint, which visibly fails the check

Typographic misprints get a 'Teks tulis' flag instead. Ringkas (brief) and Penuh (full) levels show the same steps. Course conventions throughout: up-positive w and q, sagging-positive M, b_i the external nodal force in +x, P positive in compression in the minus form. Milestones der.*, untracked. |
| Beyond the text | Cabar | Curious and strong students, future FYP or MSc students, or the whole class when the lecturer sets one as a short task. | Open sandboxes with worked steps hidden by default, a predict-then-run challenge, a 'break it' task, and a 'modify the Python' link to the fe_*.py function behind the numbers.

Organised by cross-week threads:
- energy and Rayleigh: why FE is stiff and converges from above
- error and superconvergence: why nodal values are exact
- modelling
- physics extensions

Every result outside the text is tagged 'Di luar buku teks / Beyond the textbook' with a reference. Design-related items are tagged 'teaser, not a design code'. Milestones cab.*, untracked. |

## Shared engines

| Engine | File | Does |
|---|---|---|
| Lab registry | `src/mj/labs/registry.py (+ generated labs/registry.json)` | Lists every Explorer once: pose, code link, layer, parts, bilingual title, core_js flag, size budget and milestone selectors. build_labs.py and sync_labs.py read POSE and CODE from it, so a new lab can no longer be silently skipped or raise KeyError. The tests read registry.json. |
| build_labs passes | `src/mj/labs/build_labs.py` | Adds the optional /*{{LIB:x}}*/, /*{{REF:t}}*/ and <!--{{EQS:set}}--> passes, makes CORE optional, generates labs from the 'derive' template, and asserts each lab's size budget. Existing sources build byte-identical. |
| Global glyph-cache renderer | `src/mj/render_eq.js (--global flag) + eqlib.render(global_cache=True)` | Renders a derivation set with one shared <defs> of glyphs, recoloured to currentColor and sized in em. This is about 40% smaller than the local cache (measured 26+14 KB against 68 KB for 6 equations). Existing pages are unaffected. |
| Language and theme bridge | `src/mj/labs/lab_ui.js + lab.css` | Reads 'seaa4243-prefs' {lang, theme} and sets data-lang and data-theme. It listens for 'storage' and exposes UI.lang, UI.L(en,ms) and UI.onLang. lab.css gets the .en/.ms rules. Every lab now follows the page's theme toggle, and new labs are bilingual. |
| Reference export | `src/tools/export_refs.py -> src/mj/labs/ref/<topic>.json` | Imports code/fe_*.py and writes every number a new lab states, checks or keys feedback on, including the wrong-answer values. --check fails the build when the JSON is stale. |
| 1D kernel | `src/mj/labs/lib/fe1d.js` | Gauss rules, a dense solve and Bar exact u, F and u′ for four loads. It also covers polynomial guesses (collocation and WRM with any points), Π and Ritz, linear and quadratic N, k and q_element, and FE solves. Later it grows Hermite beam, truss and frame [T]/k, kG, consistent and lumped mass, and a symmetric generalised eigensolver. Tested in Node against ref JSON. |
| Answer-check widget | `src/mj/labs/lib/check.js` | A typed number with unit-aware tolerance, wrong answers mapped to misconception ids and bilingual messages, a 3-level hint ladder, a predict-then-reveal gate with 'Just show me', and choice items. Events go through UI.milestone only on completion. |
| Derivation stepper | `src/mj/labs/derive.src.html + lib/stepper.js + derive/<topic>.py + lib/checks_<topic>.js` | Step cards with a subgoal, an EQ(key, chg) SVG, a bilingual rule card, a two-sided numeric check (a named JS function evaluated live and in Node), predict gates, numeric blanks and misprint flags. Levels Ringkas/Penuh, hash #set/step, and a window.DeriveLab test hook. The build also writes out/derive-<topic>.review.html (a sheet for the lecturer to sign off) and out/derive-<topic>.steps.json (for the tests). |
| Route switcher | `src/tools/build_part.py, shared/course.js, shared/course.css, src/tools/sitelib.py (ROUTE())` | COURSE.routes plus a chip row above the single #labframe. showRoute swaps src; setLabTab restores the core lab first. Route milestones update private chip counters only. Hash #lab/r:<id>[:<tab>]. Route asides in the notes reuse the 'Back to notes' bar. |
| Test harness | `src/tools/test_fe1d_refs.py, src/mj/labs/test_1d.cjs, src/tools/functest_labs.cjs, src/tools/functest_1d.cjs (extended)` | test_fe1d_refs.py checks the new Python functions and export_refs --check. test_1d.cjs checks fe1d and step checks against the refs. functest_labs.cjs covers every registered lab: every tab, no page errors, SVG sizes, the ms toggle, milestones and 390 px width. functest_1d.cjs adds a route round trip and a check that progress is unchanged. |
| Later engines (phase 2) | `lib/matstep.js, lib/roots.js, lib/modes.js, lib/fade.js` | - matstep.js: row×column and assembly stepper ([T]ᵀ[k′][T], the frame mass transform, 'You do it' assembly).
- roots.js: graphical root finder for sin z, tan z = z, cos βL cosh βL = −1 and spring ends.
- modes.js: eigenvector animator.
- fade.js: three-pane picture, model and matrix scenes. |

## Catalog

| Week | Explorer | Layer | Engine | What the student does | Concept | Beyond | Numbers | Effort | Phase |
|---|---|---|---|---|---|---|---|---|---|
| W1 (1d-01-bar-1) | see-bar #bc · Asli atau esensial? / Natural or essential? | Lihat | check.js, fe1d.js, ref/bar.json, bridge | Three screens: 1. Taps the direction of the internal force on each face of a bar slice, with sign feedback. 2. Sorts six boundary statements into essential or natural, at the fixed end and at the loaded end. 3. Types EA u′(L) for the loaded end. Typing 0 gets the ERRSPOT message and an overlay of the wrong F(x) and u(L) (3.125e-6 m) against the right ones (9.375e-6 m, F(0) = 20 kN). | Free-body sign convention; natural against essential BCs; the loaded-end condition EA u′(L)=P (ERRSPOT C1 of Week 1, QUICK a2). | False | fe_bar.Bar.u and Bar.force (existing), exported to ref/bar.json, with the wrong-BC values computed from the same formula with P=0. | S | pilot |
| W2 (1d-02-bar-2) | see-bar #load · Kongsi beban / Share the load | Lihat | check.js, fe1d.js, ref/bar.json | Types the nodal shares of a distributed load in three cases: - one linear element under uniform q (qLe/2 each) - triangular q (qLe/6, qLe/3) - one quadratic element under uniform q (1/6, 4/6, 1/6 of qLe)  'Sum = total load' turns green first, then 'same work for a linear virtual displacement'. qL gets keyed feedback, and so do thirds for the quadratic element. | Consistent, work-equivalent nodal loads (2.42b), (2.43b), g_qtri; the qL against qL/2 slip. | False | fe_bar.q_element (existing), exported to ref/bar.json. | S | pilot |
| W1 (1d-01-bar-1) | derive-bar #exact · Hirisan ke ODE, kamir dua kali / Slice to ODE, integrate twice | Terbitan | stepper, EQS (eqs_bar), checks_bar.js, check.js | Penuh steps through b_taylor, b_equil, b_hooke, b_F, b_ode, b_bcs, b_integrate, b_exact and b_force_exact. Ringkas starts at b_ode. - A dx slider shows the Taylor remainder shrinking like dx² (parabolic or sine load). - Gate: force on the left face. - Gate: the BC at x=L, with distractors EA u′(L)=0 and u(L)=0. - Numeric blank: C1 = 20 kN for the worked-example data. - A 'Teks tulis' flag on P+ql. - The final check reads u(L) = 9.375e-6 m against the exact value. | Equilibrium plus Hooke gives the strong form; one boundary condition per constant of integration. | False | eqs_bar keys (existing TeX); Bar.u and Bar.force via fe1d, checked against ref/bar.json. | M | pilot |
| W2 (1d-02-bar-2) | derive-bar #weak · Bentuk lemah langkah demi langkah / The weak form step by step | Terbitan | stepper, EQS (eqs_bar), checks_bar.js, check.js | Steps through g_resid, g_weight, g_ibp_rule, g_ibp, g_bterm, g_weak, g_kij, g_k12 and g_klin. - Integration-by-parts check panel: the student picks a test u (the exact solution for the parabolic or sine load, or a cubic) and N_i. Both sides agree to 1e-12, and the wrong-sign option visibly does not. - Gates:   - the Galerkin weight (N_i, not 1, x, x²)   - the sign of the x=0 term (b1 = −F(0))   - which N_i survives at x=L, with the Kronecker table lit - Blank: k12 = −3.2e6 kN/m for EA = 8e6, Le = 2.5. EA·Le gets a units hint. - Final card: symmetry, rows summing to zero, and 1-point Gauss equal to the closed form. | Galerkin weighting, integration by parts, natural BCs as end forces, the element stiffness. | False | eqs_bar g_* keys; fe_bar.shape_linear, dshape_linear, k_linear and _gauss via fe1d and ref/bar.json. | M | pilot |
| W1+W2 (both Bar parts) | energy #bar · Landskap tenaga Π / The energy landscape | Cabar | fe1d.js (Π, Ritz), UI.contours, check.js, ref/bar.json | For u = a2 x + a3 x², sees Π = ½∫EA u′² dx − ∫qu dx − P u(L) as a contour map. It drags a marker or presses 'Roll downhill'. The map also marks the Week 1 collocation point and WRM point, and the minimum.  It predicts first: - which point has the lowest Π - which point gives the exact tip - which point gives the exact reaction  It then learns: - the minimum (Ritz) is ONE QUADRATIC FE ELEMENT of Week 2 - the Ritz tip is exact, the reaction is not - the WRM's weight 1 gives the exact reaction at a higher Π - U_FE ≤ U_exact, and Π = −U at the minimum | Minimum total potential energy; Rayleigh-Ritz equals Galerkin with w = ∂u/∂a_i; why FE is stiff; the link between Week 1 weights and Week 2 nodal exactness. | True | New fe_bar.potential_energy(bar, a) and fe_bar.ritz(bar, deg), tested against fe_bar.fem(bar, 1, 2) and fe_bar.wrm/collocation. Parabolic-load values: - Ritz a2 = 1.75e-6, a3 = −3.75e-8; tip 7.8125e-6 m (exact); reaction 14.00 kN - Π (kN·m): Ritz −4.906250e-5, WRM −4.884259e-5, collocation −4.856771e-5, exact −4.910714e-5 | M | pilot |
| W1 (1d-01-bar-1) | bar Tab 1 predict-first gate (core lab upgrade) | Teras | check.js inlined via LIB into bar.src.html | Before the parabolic-load 'Check answer' opens, picks which method gives the exact support force (collocation, weighted residual, both, neither). The existing explanation follows (13.33 kN against 12.50 kN; tip −10.0% and −6.7%). A 'Just show me' escape stays. Milestone 'para' is unchanged. | Committed prediction before reveal (POE) on an existing contrasting case. | False | Existing bar lab text; the gate values are moved into ref/bar.json from fe_bar.collocation and fe_bar.wrm. | S | pilot |
| W2 (1d-02-bar-2) | see-bar #shape · Kotak pasir fungsi bentuk / Shape-function sandbox | Lihat | fe1d.js, check.js | Drags u1 and u2 (and u3 for the quadratic element) and watches u = ΣN_i u_i rebuild. Live checks show N_i(x_j) = δ_ij and ΣN_i = 1; equal values give a rigid shift with zero strain. Challenge: approximate a sine with 1, 2 or 4 elements. | Interpolation, Kronecker delta, partition of unity (2.13)-(2.18). | False | fe_bar.shape_linear and shape_quadratic. | S | phase2 |
| W1 (1d-01-bar-1) | energy #wrm · Keluarga reja berpemberat / The weighted-residual family | Cabar | fe1d.js, check.js | Drags the collocation points (presets: L/3, L/2, 2L/3 against the Gauss points) and switches between collocation, subdomain, least squares and Galerkin, with the residual area shaded. Challenge: make the tip or the reaction exact with the fewest terms. | The weighted-residual family; orthogonal collocation; why weight 1 gives the reaction and weight x the tip. | True | fe_bar.collocation(points=) and wrm (existing); new fe_bar.subdomain and least_squares, tested. | M | phase2 |
| W2 (1d-02-bar-2) | derive-bar #shapefn and #kquad · N from nodal values; quadratic k by integration | Terbitan | stepper | Solves a1 and a2 from the nodal equations (g_lin_nodes, g_lin_coef, g_lin_u, g_quad_*). Integrates g_k12q and types k13 of the quadratic element, then sees 1-point Gauss under-integrate it. | Deriving shape functions; element stiffness and quadrature exactness. | False | fe_bar.shape_quadratic, k_quadratic, _gauss. | S | phase2 |
| W2 (1d-02-bar-2) | beyond-error · Norma ralat dan superkonvergens / Error norms and superconvergence | Cabar | fe1d.js, UI.lineChart | Plots the L2 error of u and the energy-norm error against h and against dofs, for linear and quadratic elements. Marks the nodes (u exact) and the midpoint or Barlow points (stress superconvergent). A Green's-function panel shows why the nodal u is exact. | Error norms, rates p+1 and p, h- against p-refinement, nodal superconvergence (Tong 1969), Barlow points (Barlow 1976). | True | New fe_bar.error_norms and fe_bar.green, tested: nodal error at round-off, slopes within 0.05. | M | phase2 |
| W2-W4 | 'Anda buat / You do it' assembly mode in the bar, beam and truss Assembly tabs, plus quadratic bar assembly | Teras | matstep.js, check.js | Clicks the global cell for each k^e_ij before Next reveals it. A wrong cell gets feedback on the dof map. The mode is untracked; the existing assem milestones are unchanged. | The local-to-global map as a completion problem. | False | fe_bar.fem, fe_beam.beam_fem, fe_truss.assembly_map. | M | phase2 |
| W3 (1d-03-beam) | beam Tab 4 'conv' (appended, untracked) | Teras | existing beam solver + ref/beam.json | Refines 1-32 elements for the cantilever, propped and fixed-fixed beams. On log-log axes it sees EI w″ at the wall falling as h², EI w‴ as h, and −b2 from {b} exact. It predicts the slope first. | Recovery by derivative against recovery by statics; Hermite convergence rates. | False | fe_beam.beam_fem, recover, cantilever_exact, fixed_fixed_exact. | S | phase2 |
| W3 (1d-03-beam) | see-beam · Pasangan BC dan tanda / BC pairs, signs and consistent couples | Lihat | check.js, fe1d (beam) | Picks w or V and θ or M at each end, across five support types. Flips between the text's down-positive and the course's up-positive convention. Places ±qL²/12 against the fixed-end moments; the q4 sign slip gets keyed feedback. | BC pairing; sign conventions (e_text_signs); consistent loads (3.45); b1 = V(0), b2 = −M(0). | False | fe_beam.q_uniform, q_point. | S | phase2 |
| W3 (1d-03-beam) | derive-beam #ibp2, #hermite, #k · Two integrations by parts, Hermite N, k and rigid-body tests | Terbitan | stepper, EQS (eqs_beam), checks_beam.js | Steps (3.13)-(3.19), (3.20)-(3.28) and (3.31)-(3.34), with the text's two sign slips as failing options and a Kronecker table selecting b1-b4. Then k_ij (3.41)-(3.43), with the N″ misprint flagged, and [k]{d}=0 for rigid modes. | Weak form of a fourth-order equation, C¹ continuity, end forces and moments as natural terms. | False | fe_beam.shape_coeffs, shape(deriv=2), k_beam, k_beam_integrated. | M | phase2 |
| W3 (1d-03-beam) | energy #beam · Rayleigh-Ritz untuk rasuk / Rayleigh-Ritz for a beam | Cabar | fe1d.js, UI.contours | Uses a one- or two-term sine or polynomial for a simply supported and a cantilever beam. Compares Π and the midspan deflection with Hermite FE and the exact solution. | The energy method for beams; FE as the best function in its space. | True | New fe_beam.potential_energy and ritz, tested against simply_supported_exact and beam_fem. | S | phase2 |
| W4 (1d-04-truss) | see-truss #project and #sign · Unjuran dan tegangan / Projection and tension | Lihat | check.js, fe1d (truss) | Drags node 2 in any quadrant and sees the stretch against the rigid rotation, with u′ = c u1 + s u2 written out live. A quadrant quiz on c and s. Reads tension or compression from b′2 or from the elongation; reading b′1 negative as compression gets keyed feedback. A node-order flip shows the same [k]. | Projection (4.1), [T], member force signs (ERRSPOT of Week 4). | False | fe_truss.direction_cosines, T_matrix, k_global_explicit. | S | phase2 |
| W4 (1d-04-truss) | see-truss #wobble · Kira dan goyang / Count it, then wobble it | Lihat | check.js, modes.js | Counts m + r against 2n for small trusses. Removes a member or changes a pin to a roller, and watches the mechanism mode animate as [K] goes singular. | Determinacy, mechanisms, a singular reduced [K]. | False | fe_truss.solve_truss (raises on a singular [K]); new fe_truss.mechanism_modes (numpy eigh), tested. | S | phase2 |
| W4+W5 (+W7 frame mass) | derive-transform #truss, #frame · [T]ᵀ[k′][T] multiplied out | Terbitan | stepper + matstep.js, EQS (eqs_truss, eqs_frame) | Clicks an entry and sees a row of [T]ᵀ times a column of [k′][T], symbolic (4.13) and numeric for its own β. Checks: symmetry, rank 1 or 3, [T][T]ᵀ = I. Gate: forces by [T] or [T]ᵀ, where the wrong reaction is visible. The frame (4.45)-(4.47) and the mass transform (5.91)-(5.94) use the same engine. | Coordinate transformation of stiffness, forces and mass (ERRSPOT of Week 5). | False | fe_truss.T_matrix, k_global; fe_frame.T_matrix, k_local, k_global; fe_vibration.T_matrix, m_frame_local. | M | phase2 |
| W4 (1d-04-truss) | derive-transform #recover · Pemulihan daya ahli / Back to member force and stress | Terbitan | stepper | Steps (4.33)-(4.41) for a member of WE 4.1, with (4.35) and (4.40) flagged. The check uses the method of joints. | Recovery of member actions. | False | fe_truss.solve_truss, method_of_joints, we41_exact. | S | phase2 |
| W4 (1d-04-truss) | beyond-truss · Studio kekuda / Truss studio | Cabar | fe1d (truss), modes.js | Pratt, Warren and Howe presets. Adds a redundant member and sees the forces redistribute. Applies temperature, lack of fit or settlement. Checks a displacement by unit-load virtual work. Renumbers the nodes and watches the bandwidth change. | Indeterminacy, initial strain, energy checks, bandwidth. | True | fe_truss.solve_truss(prescribed=) (existing); new initial-strain load and bandwidth functions, tested. | L | later |
| W5 (1d-05-frame) | see-frame #unit · Lajur [k′] / Columns of [k′] | Lihat | fe1d (frame), check.js | Clicks column j of the 6×6 [k′]. The member deforms with d′_j = 1, and end-force arrows match the column. Toggle the slope-deflection 4EI/L and 2EI/L. Predicts the signs first. | A stiffness column as end forces; bar plus beam (f_kmap); rank 3. | False | fe_frame.k_local, hermite. | S | phase2 |
| W5 (1d-05-frame) | see-frame #face · Muka mana tegang? / Which face is in tension? | Lihat | check.js | Clicks the tension face of each member of the WE 4.2 portal and a fixed portal. Checks moment continuity round each joint as a free-body diagram. Corner mistakes get keyed feedback. | Sagging on columns, joint equilibrium (QUICK a6, a7). | False | fe_frame.solve_frame, member_actions, we42_model, portal_fixed_exact. | M | phase2 |
| W5 (1d-05-frame) | derive-transform #actions · Daya hujung ke gambar rajah / End forces to N, V, M | Terbitan | stepper | Steps (4.69)-(4.72), f_endact and f_along for a WE 4.2 member, from global d to M(x) by statics. Checked against the frame lab. | Member diagrams from nodal results; M from statics, not EI v″. | False | fe_frame.end_actions, member_actions. | M | phase2 |
| W5 (1d-05-frame) | beyond-frame · Studio kerangka dan P-Δ / Frame studio and P-Δ | Cabar | fe1d (frame, kG) | Semi-rigid joints and member releases, multi-bay and multi-storey portals, the portal method against FE, a symmetric and antisymmetric load split, and a P-Δ sway amplification teaser leading into Week 6. | Connection stiffness, approximate methods, second-order effects. | True | New fe_frame release, rotational-spring and portal_method functions and a combined frame kG, tested against portal_*_exact and 1/(1−P/Pcr). | L | later |
| W6 (1d-06-buckling) | buckling Tab 4 'poly' (appended, untracked) · Characteristic polynomial | Teras | existing buckling solver + ref/buckling.json | Plots det([K] − P[K_G]) against P for 1-4 elements and four end conditions, with Euler markers. Drags P to a root. Predicts whether the roots move up or down with refinement. | An eigenvalue as a loss of uniqueness; FE roots as upper bounds. | False | fe_buckling.char_poly, exact_loads, assemble, free_dofs. | S | phase2 |
| W6 (1d-06-buckling) | see-eigen · Nilai eigen tanpa beban / An eigenvalue without a load | Lihat | check.js, modes.js | A rigid bar on a rotational spring, then two bars and two springs. Raising P drains a stiffness gauge; at det = 0 a shape appears whose amplitude the slider cannot fix. Narration: 'P mencuri kekakuan / P steals stiffness'. | The meaning of the eigenproblem, det = 0, the minus sign. | False | New fe_buckling.spring_column (closed-form 2×2), tested. | S | phase2 |
| W6+W7 | derive-eigen #roots · Persamaan ciri secara graf / Characteristic equation by graph | Terbitan | stepper + roots.js | Chooses the end conditions; the general solution reduces to sin z = 0, cos z = 0, tan z = z or the fixed-fixed equation. Drags z to the root to get Pcr and K. The same screen solves cos βL cosh βL = −1 for vibration. | ODE plus BCs gives a transcendental characteristic equation; effective length. | False | fe_buckling.char_eq, exact_z, effective_length_factor; fe_vibration.beta_L, exact_beam. | M | phase2 |
| W6 (1d-06-buckling) | derive-eigen #ibpP and #one · Tanda tolak dan satu elemen / The minus sign and one element by hand | Terbitan | stepper, EQS (eqs_buck) | Steps (5.72)-(5.76); the printed +P fails the check. Builds k_G13 by Gauss. Expands the one-element 2×2 determinant to 12EI/L² and 60EI/L², against π²EI/L² (21.6% and 52% high). | Geometric stiffness, the minus form, the single-element upper bound. | False | fe_buckling.k_beam, kG_beam, kG_integrated, char_poly. | M | phase2 |
| W6 (1d-06-buckling) | energy #column · Hasil bagi Rayleigh untuk Pcr / Rayleigh quotient for Pcr | Cabar | fe1d.js | Chooses an assumed shape (parabola, sine, cubic, or a blend with one free parameter) and sees ∫EI w″²/∫w′² above Euler except for the exact shape. A parabola gives 12EI/L², the same as one element. Minimises over the parameter and compares with FE. | The energy method for stability; why FE buckling loads converge from above. | True | New fe_buckling.rayleigh_quotient, tested (sine gives Euler; parabola gives 12EI/L²). | S | phase2 |
| W6 (1d-06-buckling) | beyond-column · Tiang tak sempurna, hujung pegas / Imperfect columns and spring-restrained ends | Cabar | fe1d (kG), roots.js | Initial crookedness and amplification; the Perry-Robertson failure load against slenderness, with the squash load (the 411 MPa note), labelled a teaser. Rotational end springs move K continuously between 0.5 and 2, and beyond for sway. | Real columns fail below Euler; effective length as a function of end restraint. | True | New fe_buckling.perry_robertson and a spring-end buckling option with its exact characteristic equation, tested at the limits. | M | later |
| W7 (1d-07-vibration) | see-dyn #sdof · SDOF dan unit / SDOF and units | Lihat | check.js | Sliders for k and m; a bouncing mass with ω, f and T shown. Types f from a given λ; λ/2π gets keyed feedback. Flags ρ = 76 as a unit weight, and works t/m³ with kN. | λ = ω², f = √λ/2π, consistent units (ERRSPOT of Week 7). | False | fe_vibration.omega_f; WE 5.1 eigenvalues from beam_vibration, in ref/vibration.json. | S | phase2 |
| W7 (1d-07-vibration) | see-dyn #daf · Resonans / Resonance and dynamic amplification | Cabar | fe1d, check.js | Sets the forcing frequency and the damping ratio on an SDOF or on mode 1 of a floor beam. Sees the DAF curve, then Example y2 (floor and pump) and a 2 Hz footbridge. Predicts the resonant amplitude for ζ = 2%. | Forced harmonic response, resonance, damping. | True | New fe_vibration.daf (closed form, tested at r = 0, 1, ∞); y2 numbers checked against the content_p17 example. | M | phase2 |
| W7 (1d-07-vibration) | derive-eigen #mass and #sep · [m] dengan kamiran; pemisahan ke penentu / [m] by integration; separation to the determinant | Terbitan | stepper, EQS (eqs_vib) | Integrates ρA N_i N_j with a Gauss check. At m24, chooses −13L² as printed or −3L²; the symmetry and mass-sum checks expose the misprint. Then steps (5.24)-(5.28) and expands two bar elements by hand (v_bar2). | Consistent mass; harmonic separation; the frequency equation. | False | fe_vibration.m_bar, m_beam, m_integrated, bar_vibration, char_poly. | M | phase2 |
| W7 (1d-07-vibration) | energy #dynamic · Hasil bagi Rayleigh untuk ω / Rayleigh quotient for ω, with a tip mass | Cabar | fe1d.js | Picks an assumed shape for a cantilever and sees ω² above the exact value. Adds a tip mass, predicting first which way f moves. | Rayleigh's method; the upper bound with consistent mass. | True | New fe_vibration.rayleigh_quotient, tested against exact_beam and beam_vibration. | S | phase2 |
| W6+W7 | beyond-eigen · Beban paksi lawan frekuensi; lelaran songsang / Axial load against frequency; inverse iteration | Cabar | fe1d (eigen), modes.js | Raises compressive P on a pinned column and sees ω₁² fall linearly to 0 at Pcr; tension stiffens it. Presses 'iterate' to watch inverse iteration converge to mode 1, or to mode 2 from an orthogonal start. | One stiffness, two eigenproblems; how eigensolvers work. | True | New fe_vibration.freq_under_axial (tested against ω₀²(1−P/Pcr)). A new fe_buckling.inverse_iteration with a per-step history; the existing solve_eigen_inv is numpy eigvals, not iterative. | S | phase2 |
| W7 (1d-07-vibration) | beyond-mass · Matriks jisim dan superposisi mod / Mass matrices and mode superposition | Cabar | fe1d (mass, eigen) | Consistent, lumped and HRZ mass for the bar and the beam: errors from above, from below and cancelling. A lumped beam has a singular [M]. Then [M]-orthogonality, participation factors and effective mass leading to a response-spectrum teaser. | Mass discretisation bounds; modal participation (a civil hook). | True | fe_vibration.m_bar_lumped, beam_vibration, mass_normalise (existing); new m_bar_hrz, m_beam_lumped and modal_participation, tested. | L | later |
| W3 (1d-03-beam) | beyond-beam · Timoshenko dan Winkler / Timoshenko against Euler-Bernoulli; beam on a Winkler foundation | Cabar | fe1d (beam) | Moves span/depth from 20 down to 2. A linear Timoshenko element locks; reduced integration cures it. Then a strip footing on soil springs, from rigid to local behaviour, against Hetényi. | Shear deformation and locking; soil-structure interaction. | True | New fe_beam.timoshenko_element, timoshenko_cantilever_exact, a Winkler term and winkler_exact, tested. | L | later |

## Pilot spec (Bar weeks)

**PILOT: the Bar weeks (1d-01-bar-1 = Part 11, 1d-02-bar-2 = Part 12).**

One Explorer per new route, one predict-first upgrade to the core Bar lab, and the shared infrastructure that Weeks 3-7 will reuse.

Estimate: 9-11 working days. All existing tests stay green after every commit.

---

**A. Commit order (each commit builds and passes the tests)**

**C1. Registry, no output change.**
- Add src/mj/labs/registry.py with the 10 existing labs, using today's POSE and CODE values.
- build_labs.py and sync_labs.py import from it. sync_labs reaches it through a sys.path insert of src/mj/labs.
- build_labs writes labs/registry.json.
- Gate: every labs/*.html is byte-identical to before (`git diff --exit-code labs/`).

**C2. Language and theme bridge.**
- lab_ui.js reads 'seaa4243-prefs' in a try/catch, defaulting to lang 'en' and theme ''.
- It sets data-lang and data-theme on <html> and listens for 'storage' on that key.
- It exports UI.lang, UI.L(en,ms) and UI.onLang(cb).
- lab.css: `:root[data-lang="ms"] .en{display:none}` and `:root:not([data-lang="ms"]) .ms{display:none}`.
- Gate: the 10 labs differ only in the inlined lab_ui and lab.css. functest_1d is green for all 7 slugs; test_core.js is green.

**C3. Build passes.**
- In build_labs.py:
  - /*{{CORE}}*/ is required only if registry core_js is true.
  - Add /*{{LIB:name}}*/ (src/mj/labs/lib/<name>.js, asserting no '</script').
  - Add /*{{REF:topic}}*/ (inlines `const REF_<TOPIC>=Object.freeze(<json>)`).
  - Add <!--{{EQS:set}}-->.
  - Generate labs from the 'derive' template.
  - Assert budget_kb.
- render_eq.js gains `--global`:
  - `new SVG({fontCache: global ? 'global' : 'local'})`
  - after the loop, writes `_defs.svg` with the shared glyph paths
  - skips the fixed-colour replace and keeps currentColor
  - writes width and height in ex units
- eqlib.render(items, outdir, global_cache=False) passes the flag.
- Gate: the same byte-identical check as C2 for the existing labs.

**C4. Numbers.**
- code/fe_bar.py gains two functions:
  - `potential_energy(bar, a)`: Π = ½∫EA u′² dx − ∫q u dx − P u(L) for a polynomial a (a[0] = a1), by _gauss.
  - `ritz(bar, deg=2)`: minimises Π over a2..a_deg with a1 = 0, by the Galerkin equations EA∫(u′)(x^m)′ = ∫q x^m + P L^m. Returns {a, K, r}.
- Their docstrings state that Ritz equals one FE element of order deg-1 for deg = 2, and that the natural BC is weak.
- New src/tools/test_fe1d_refs.py:
  - (i) ritz(Bar(load), 2) nodal values at x = L/2 and L equal fem(bar, 1, 2)['U'] to 1e-12 relative, for all four loads
  - (ii) parabolic load: a = [0, 1.75e-6, −3.75e-8]; tip = 7.8125e-6 = bar.u(L); reaction EA a2 = 14.00
  - (iii) Π ordering: Π_exact ≤ Π_ritz ≤ Π_wrm ≤ Π_coll for the parabolic and sine loads. Parabolic values in kN·m: −4.910714e-5, −4.906250e-5, −4.884259e-5, −4.856771e-5.
  - (iv) Π_ritz = −U_ritz (Clapeyron), and U_ritz ≤ U_exact (4.906250e-5 ≤ 4.910714e-5)
  - (v) uniform load: all four methods equal −7.291667e-5
- New src/tools/export_refs.py writes src/mj/labs/ref/bar.json from fe_bar. Keys:
  - `data`: E, A, L, P, q0, EA
  - `exact`: u(L) and F(0) for each load
  - `wrong_bc`: u(L) and F(x) samples with P dropped from EA u′(L) (uniform: 3.125e-6)
  - `C1` = 20
  - `colloc` and `wrm`: deg 2 and 4; tip and reaction for each load
  - `ritz` and `pi`: as in (ii)-(v)
  - `q_element`: linear uniform, linear triangular and quadratic uniform, for Le = 2.5, q0 = 2
  - `k12` = −3.2e6
  - `witness`: three parameter sets
- `export_refs.py --check` exits 1 if the file is stale.
- build.sh order: export_refs.py --check || export_refs.py, then build_labs.py, then the build_part loop, then sync_labs.py, then add_tutor.py.
- src/mj/labs/lib/fe1d.js (bar subset) provides:
  - gaussLegendre(n), with nodes and weights for n = 1-12 hard-coded to 16 digits
  - solveDense
  - Bar(load){q, u, F, du, total}
  - polyU, polyF, colloc(bar, deg, pts), wrm(bar, deg)
  - potential(bar, a), ritz(bar, deg)
  - Nlin, dNlin, Nquad, kLin, kQuad, qElement(bar, x1, Le, order)
- New src/mj/labs/test_1d.cjs (Node, no browser) asserts that every ref/bar.json value is reproduced by fe1d.js to 1e-9 relative.

**C5. Widgets.**
- src/mj/labs/lib/check.js:
  - `Check.number(el, {answer, tol, unit, keyed: [{value, tol, id, en, ms}], hints: [[en,ms] x3], onDone})`
  - `Check.choice(el, {options: [{html_en, html_ms, ok, id, en, ms}], onDone})`
  - `Check.predict(el, {question, options, reveal: node})`, which hides `reveal` until an answer is committed or 'Just show me' is pressed
- src/mj/labs/lib/stepper.js and src/mj/labs/derive.src.html (the template).
- Data schema in src/mj/labs/derive/bar.py: `SETS = [Set(id, title=(en,ms), part, steps=[Step(id, eq=EQ(key, chg=...), level='brief'|'full', subgoal=(en,ms), rule=rule_id, check=js_fn_name or None, gate=Gate(...) or None, blank=Blank(ref_key, tol, unit) or None, flag=(en,ms) or None)])]`.
- RULES: about 10 bilingual rule cards (Taylor truncation, Hooke, equilibrium, one BC per constant, Galerkin weight, integration by parts, Kronecker selection, substitute u = N_j u_j, Gauss exactness 2n−1, rigid-body rows sum to zero).
- src/mj/labs/lib/checks_bar.js: named functions returning {lhs, rhs, scale} for given inputs, plus a `wrong` variant for each failing distractor.
- The build also writes src/mj/labs/out/derive-bar.steps.json and out/derive-bar.review.html (each step's SVG beside its check function's source and its gate options, for the lecturer to sign off).

**C6. The four pilot Explorers.**

**C7. Part-page switcher and route asides.**

---

**B. The pilot Explorers**

**(1) Lihat: labs/see-bar.html**
- Source src/mj/labs/see-bar.src.html. Registry: layer see, parts [11, 12], core_js False, budget 150 KB. Pose to be chosen (e.g. 'explain').
- Two tabs: button.tab[data-tab=bc] with .n 1, and [data-tab=load] with .n 2. Each sets aria-selected; hash routing as in the bar lab.
- Tab 1 'bc', Malay-first, all text in .en/.ms spans:
  - screen 1: tap the force direction on each face of the slice
  - screen 2: sort 6 BC cards into Essential, Natural or Wrong-for-this-bar, at x = 0 and at x = L
  - screen 3: type EA u′(L) at the loaded end. Correct is 10 kN. 0 is keyed to w1-natbc, and the wrong u(L) and F curves are drawn from ref.wrong_bc beside the right ones.
  - Milestone see.bc when all three screens are complete (fired only after a trusted user action, as in bar.src.html).
- Tab 2 'load':
  - linear uniform: 2.5 and 2.5 kN for Le = 2.5, q0 = 2. 5 is keyed to w2-qL.
  - linear triangular: shares from ref.q_element.
  - quadratic uniform: 5/6, 10/3, 5/6 kN. Thirds are keyed.
  - 'sum = total' check, then 'same work' check.
  - Milestone see.load.
- Window test hook: window.SeeBarLab {state, tab, answer(id, value)}.

**(2) Terbitan: labs/derive-bar.html**
- Generated from derive.src.html and derive/bar.py. Registry: layer derive, parts [11, 12], core_js False, budget 220 KB.
- Tabs (one per set): 1 'exact' (Part 11) and 2 'weak' (Part 12).
- Level switch Ringkas/Penuh is a per-viewer localStorage convenience. Hash #exact/3 opens step 3.
- Set 'exact', 9 equations:
  - b_taylor: check taylor_remainder(dx) ~ dx²
  - b_equil: gate on the left-face force, with option '+F on both faces' keyed
  - b_hooke
  - b_F
  - b_ode (brief starts here): check ode_residual(x) at round-off, for the exact u of the chosen load
  - b_bcs: gate on the x=L condition, with options EA u′(L)=P, EA u′(L)=0 (w1-natbc, which fails the check F(L)=P) and u(L)=0
  - b_integrate: blank C1 = 20 kN, with qL = 10 keyed; flag 'Teks tulis: P+ql, read P+qL'
  - b_exact: check u(L) = 9.375e-6
  - b_force_exact: check F(0) = 20
  - Milestone der.exact when the last step is reached at any level with every gate on the way committed.
- Set 'weak', 9 equations:
  - g_resid (brief)
  - g_weight: gate N_i against 1, x, x², keyed 'that is the Week 1 WRM'
  - g_ibp_rule (brief): check ibp(u_test, i) agreeing to 1e-12. The wrong-sign variant must differ by more than 1e-3·scale. Test-function menu: exact u for the parabolic load, exact u for the sine load, a cubic.
  - g_ibp
  - g_bterm (brief): gate on the sign of the x=0 term, with b1 = +F(0) keyed to w2-b1sign; gate on which N_i survives at x=L, with the Kronecker table lit by Nlin(0) and Nlin(Le)
  - g_weak
  - g_kij
  - g_k12 (brief): blank −3.2e6 kN/m, with EA·Le = 2e7 keyed 'check units'
  - g_klin (brief): check symmetry, rows summing to zero, and 1-point Gauss equal to the closed form
  - Milestone der.weak.
- 18 equations in all. Expected size about 150-190 KB with the global cache. If it exceeds 220 KB, drop b_hooke and b_F to a combined card. No other fallback is allowed.
- Window test hook: window.DeriveLab {sets, level(l), go(set, step), revealAll(), answer(gateId, optionIdx), check(stepId) -> {lhs, rhs}}.

**(3) Cabar: labs/energy.html**
- Registry: layer beyond, parts [11, 12] (later also 13, 16 and 17), core_js False, budget 150 KB.
- One tab, 'bar' (.n 1). Later tabs (wrm, beam, column, dynamic) are appended.
- Controls: load (default parabolic). Guess u = a2 x + a3 x² with a1 = 0.
- Contour of Π on scaled axes: a2·EA/P from 0 to 2, a3·EA·L/P from −1 to 0.5. Drawn with UI.contours on a canvas that redraws on UI.onTheme and UI.onLang.
- Draggable marker. Readouts: Π, U, tip, reaction, % errors.
- Markers: collocation at L/2, the Week 1 WRM, and the Ritz minimum (shown after a prediction). The Π_exact level is a dashed contour.
- 'Roll downhill': a Newton step animated over 20 frames.
- Predict items (check.js): lowest Π (Ritz); exact tip (Ritz); exact reaction (WRM).
- Reveal panel: 'Sama dengan satu quadratic element (Minggu 2) / The same as one quadratic element (Week 2)', with U at L/2 and L equal to fe1d's one-element FE: 4.140625e-6 and 7.8125e-6.
- Tagged 'Di luar buku teks', with a 'modify the Python' link to fe_bar.ritz.
- Milestones:
  - cab.min: marker within 0.1% of Π_min, by drag or roll after a drag
  - cab.compare: all three predictions committed
- Window test hook: window.EnergyLab {state, setA(a2, a3), pi(), minimum()}.

**(4) Teras: bar.src.html, Tab 1**
- Inline lib/check.js via /*{{LIB:check}}*/ (registry core_js stays True).
- Wrap the 'para' Check answer (line ~110) in Check.predict, with options collocation, WRM, both, neither. The existing explanation becomes the reveal node. 'Just show me' is present.
- The milestone logic, the ids and the window.BarLab hook are untouched. The size stays under 175 KB.

---

**C. Part pages**

**content_p11.py** gains:
- `ROUTES = [("see-bar", "bc", ["see.bc"]), ("derive-bar", "exact", ["der.exact"]), ("energy", "bar", ["cab.min", "cab.compare"])]`
- In the notes, three ROUTE() asides:
  - under the BC/exact-solution section: see-bar#bc
  - under the b_integrate chain: derive-bar#exact
  - at the end of the WRM section ('what does energy say?'): energy#bar

**content_p12.py** gains:
- `ROUTES = [("see-bar", "load", ["see.load"]), ("derive-bar", "weak", ["der.weak"]), ("energy", "bar", ["cab.min", "cab.compare"])]`
- ROUTE() asides:
  - under g_ibp/g_bterm: derive-bar#weak
  - under the consistent loads: see-bar#load
  - under the WE 2.1 lesson 'nodal u exact': energy#bar

**No change** to LAB_TASKS, the TRY() markers, the 'Tab N:' strings, PART['lab'] or PART['inclass'].

**sitelib.py:** `ROUTE(lab, tab)` returns `<aside class="route" data-route="lab" data-tab="tab"></aside>`.

**build_part.py:**
- Emits `COURSE.routes = [{id, file: '../labs/<id>.html', tab, layer, name: [en, ms], blurb: [en, ms], ms: [ids]}]`, with the name and layer from registry.json.
- Renders, above #labframe, `<div class="routes" role="group">` with button.route[data-route] chips:
  - first the core chip: 'Teras · <LAB name>'
  - then Lihat dulu, Terbitan and Cabar, each with a bilingual one-line blurb and a <span class="rc">0/n</span> counter
- Also an 'Open this route in its own tab' link that follows the selected chip.
- Verifies that every ROUTE() aside names a route listed in ROUTES.
- Pages without ROUTES render nothing new.

**course.js** (about 70 lines in a block next to labKey):
- `RT = C.routes || []` and `cur = C.lab.id`.
- `showRoute(id, tab)`: labLoaded = false; set lf.src to the core file or the route file plus '#' + tab; update aria-pressed on the chips; set cur.
- setLabTab(n): if cur !== C.lab.id, call showRoute(C.lab.id) first, then the existing go() on load.
- Message listener:
  - unchanged for d.lab === C.lab.id
  - else if RT contains d.lab, call routeCount(d.lab) only, which reads 'seaa4243-lab-' + id and counts the listed ids
  - never writes ST.lab
- 'storage' events for route keys refresh the counters.
- fromHash: view 'lab' with an anchor matching /^r:([a-z0-9-]+)(?::([a-z0-9-]+))?$/ calls showRoute. The existing 'lab/code' anchor is unaffected.
- Route asides are filled with a heading 'Laluan lain · Other routes', the chip blurb, and a button that opens the Explorer view, calls showRoute and shows the existing tryBar back bar, reusing tryRet.
- The reset button also removes the listed route ids for this part from their keys.

**course.css:**
- the chip row scrolls sideways inside its own box, never the page
- chips carry no ability wording

**QR:** rz-share needs no change. The route labs set aria-selected on their tabs, so the QR label reads correctly.

---

**D. Tests**

- **python3 src/tools/test_fe1d_refs.py:** (i)-(v) above, plus `export_refs.py --check`.
- **node src/mj/labs/test_1d.cjs:**
  - fe1d reproduces ref/bar.json to 1e-9 relative
  - every derive-bar step with a check: |lhs − rhs| ≤ 1e-9·scale at all three witness sets
  - every gate option marked wrong with a `wrong` variant: |lhs − rhs| ≥ 1e-3·scale
  - every EQ key exists in eqs_bar/_items.json and every chg substring was found (from steps.json)
  - every Step has non-empty en and ms subgoals
- **NODE_PATH=$(npm root -g) node src/tools/functest_labs.cjs**, looping over registry.json entries of layer see, derive or beyond, served standalone. For each lab:
  - no pageerror
  - every tab is opened by hash and gets aria-selected=true
  - derive-bar: DeriveLab.revealAll(), then every svg.step has width > 0; the brief level shows exactly the brief steps
  - set localStorage 'seaa4243-prefs' to {lang:'ms'} and dispatch a storage event: no element with class en is visible while its .ms sibling is, and the canvas redraws with no error; the same for {theme:'dark'}
  - each registry milestone is fired through its hook and its localStorage key holds the id
  - at 390 px, scrollWidth ≤ innerWidth, and the body padding-bottom leaves room for the QR button
- **functest_1d.cjs (extended), for 1d-01-bar-1 and 1d-02-bar-2:** if COURSE.routes:
  - each chip changes the frame URL to labs/<id>.html
  - a TRY 'Open in the Explorer' button returns the frame to labs/bar.html with the task's tab selected
  - calling UI.milestone('energy', 'cab.min') inside the energy frame updates the chip counter to 1/2 and leaves the progress badge and the .tk ticks unchanged
  - the hash #lab/r:derive-bar:weak opens the route
  - the existing --ms checks (#b-we11 = we11, #b-we21 = we21) still pass
- **Unchanged and green:**
  - functest_1d for 1d-03 to 1d-07
  - functest_try.py
  - functest_share.cjs, with the three new ids added from registry.json
  - test_core.js
  - the 2D part functests

---

**E. Acceptance criteria**

1. The 10 existing labs build byte-identical after C1 and C3, and differ only in lab_ui and lab.css after C2.
2. Sizes: see-bar ≤ 150 KB, derive-bar ≤ 220 KB, energy ≤ 150 KB, bar ≤ 175 KB. build_labs asserts these.
3. Every number shown by the new labs comes from REF_BAR or from fe1d functions tested against it. No literal result numbers are left in the lab sources: a grep test rejects literal floats with 4 or more significant digits outside ref.
4. The energy lab shows the values above. Ritz equals one quadratic element. Π_exact ≤ Π_ritz ≤ Π_wrm ≤ Π_coll.
5. Every user-visible string in the new labs exists in both en and ms. Technical terms stay in English inside the Malay.
6. The progress of Parts 11 and 12 is identical before and after any route activity.
7. All tests in D pass. There are no page errors at 1440 px or 390 px.
8. out/derive-bar.review.html exists for the lecturer to sign off.

---

**F. Records**

- Add a DECISIONS.md row: the layered-routes pilot, open to the lecturer's review.
- HANDOVER.md: how to add a route lab (registry entry, source or derive data, refs, ROUTES, tests).

## Risks and mitigations

- **Wrong physics stated with authority.**

Two of the three proposals claimed the Π minimum equals the Week 1 WRM. It does not: Ritz equals one quadratic FE element, with an exact tip and a reaction of 14.00 kN, while the WRM gives the exact reaction of 13.33 kN.

Mitigation:
- every Cabar claim gets a test in Python first (test_fe1d_refs.py), and the lab reads its numbers from the ref JSON
- every derivation step is checked on both sides in Node at three witness sets
- each derivation set is signed off by the lecturer from the generated review sheet before its ROUTE asides go live
- **Misprints and sign conventions.**

The textbook slips at exactly the steps being animated: (3.27)-(3.28), (3.41)-(3.42), (5.49) m24 and the +P in (5.75).

Mitigation:
- the steps follow the corrected course conventions
- sign and number misprints appear only as gate options that the test proves fail
- typographic ones (P+ql) appear as 'Teks tulis' flags, because a numeric check cannot catch them
- the TeX is taken only from the reviewed eqs_* keys
- **Engine regression on the part page.**

The switcher touches the paths behind TRY boxes, the QR button and progress.

Mitigation:
- the core lab stays the default src
- setLabTab restores the core lab first
- route messages never touch ST.lab
- the hash prefix 'r:' avoids the existing 'lab/code' anchor
- functest_1d gains a route and TRY round trip and an unchanged-progress check
- pages without ROUTES are byte-identical
- **File size and phone load.**

Pre-rendered equations cost 11-13 KB each today.

Mitigation:
- the global glyph cache (measured 26+14 KB against 68 KB for 6 equations)
- CORE is optional for 1D labs, saving 20 KB
- per-lab budgets are asserted in the build
- a ceiling of 18 equations in derive-bar
- one derive lab per topic

New labs load only when their chip is pressed.
- **Number drift as the labs multiply.**

Mitigation:
- export_refs --check
- fe1d.js tested against the refs
- a grep test against literal result numbers

The core labs keep their own inline solvers and English Check answers until migrated; this is recorded as a backlog item, not hidden.
- **Bilingual load and review bottleneck.**

The Malay of the five new 1D pages is still pending (DECISIONS.md:20).

Mitigation:
- the pilot is small: about 250 strings
- strings live in the data files and lab sources in one place each
- Malay review uses the terjemah-bm-dbp workflow, with English technical terms kept
- no Lihat screen ships in English only
- **Low uptake of optional routes.**

Struggling students are the least likely to choose help on their own (Kirschner & van Merriënboer 2013).

Mitigation:
- route asides sit at the exact place in the notes where the difficulty occurs
- the chips sit above the iframe
- the lecturer can name one route per week in class or in the Start plan
- a private route suggestion ('Semak pantas') is deferred to phase 2, subject to the lecturer's approval

Usage cannot be measured until a PDPA-safe, opt-in collection path exists. That would come through the Feedback tab or the pending rz-tutor-worker.
- **Expertise reversal and stigma.**

Mitigation:
- routes are named by purpose
- they are never shown to others
- they never count towards progress
- hints are on demand, always with 'Just show me'
- Cabar hides worked steps by default

Learning-styles matching is explicitly not the rationale.
- **Phone layout.**

The floating QR button already covers the foot of an Explorer on phones; it is hidden only on beam.

Mitigation:
- every new lab inherits lab.css's 96 px bottom padding
- the stepper's Next button sits at the top of each card, not at the page foot
- functest_labs checks 390 px

Fixing the QR overlap course-wide stays a separate pending item.
- **Scope creep.**

The full catalogue is about 38 items.

Mitigation:
- a pilot gate
- phase 2 in value-per-effort order: the S items first (beam conv, buckling poly, see-truss, see-frame, see-eigen, see-dyn, energy column and dynamic), then derive-beam, derive-transform and derive-eigen
- the L studios (truss, frame, Timoshenko and Winkler, mass and modal) are deferred and could become assignment or FYP material
- **Other pending work competes for the same time.**

Pending items besides rz-tutor-worker:
- the Malay of the five new 1D pages
- the tutor Worker's apps.json lacks p11-p17
- the table-rules workaround is applied only in eqs_buck.py
- the QR button overlaps the foot of an Explorer on phones

Mitigation: make these explicit in the schedule and let the lecturer order them against the pilot.

## Decisions for the lecturer

- Approve the route switcher on the single Explorer iframe. The alternative is plain links that open new tabs, with no course.js change. Also approve the chip names: 'Lihat dulu / See it first', 'Teras / Core', 'Terbitan / Derive it', 'Cabar / Beyond the text'.
- Confirm that route milestones never count towards progress (recommended), or name any that should count.
- Sign off each derivation set from its review sheet: the step granularity, the corrected course conventions, and the choice of gate distractors.
- Decide whether textbook misprints appear inside derivations as flagged wrong options (erroneous examples), or only the corrected lines are shown.
- Malay: who reviews the new strings, the register for Lihat narration, and whether new route labs wait until the Malay of the five pending 1D pages is cleared.
- Accept the size budgets: about 150 KB for see and beyond labs, about 220 KB for derive labs, against 134-168 KB today.
- Choose the beyond-textbook topics and their framing: which to build (Timoshenko, Winkler, Perry-Robertson, response spectrum, studios), which carry a 'teaser, not a design code' label, and which become assignments or FYP topics instead.
- Decide whether to add a private two-item 'Semak pantas' that suggests a starting route, and whether to collect anonymous, opt-in usage data later (PDPA 2010), through the Feedback tab or rz-tutor-worker.
- Timing: Weeks 1-7 have already been taught this semester. Ship the Bar pilot now for revision before the final, or target the next intake for the full set.
- Decide where the new verified Python functions live: inside fe_bar.py and the student code packs, or in a separate fe_energy.py module and zip.
- Decide whether and when to translate the six core labs' interface (currently English-only) into Malay.
- Order the pilot against the other pending items: the Malay of the five 1D pages, the apps.json for p11-p17 in the rz-tutor Worker, the table-rules workaround beyond eqs_buck.py, and the QR button overlap on phones.
