# SEAA 4243 — handover note (21 Dec 2026)

Read this first in a new session. It records where the work stands, what is still open, and how to build and test.

## Where things stand

- `main` carries all thirteen part pages, live on GitHub Pages: the 1D block, Weeks 1–7 (`1d-01-bar-1` … `1d-07-vibration`,
  content `src/tools/content_p11.py` … `content_p17.py`, decks `src/mj/build_b1.py` … `build_b7.py`), and the 2D block,
  Parts 1–6 (`01-heat-transfer-1` … `06-ansys-demo`, `content_p1.py` … `content_p6.py`). Numbers come only from `code/fe_*.py`.
- Merged since the last note (4 Dec): the 21 layered Explorers and the bilingual core Explorers of Weeks 1–7 (pull request
  #16, 5 Dec); then, by other sessions, 8–12 Dec: Short notes in the tab bar, full-width pages, the phone view, mini-Explorers
  in the notes of all thirteen parts with two quick checks per section, quick-check options shuffled on every visit,
  settings buttons that stay in reach, and the fixes agreed on 12 Dec (#17–#39). `DECISIONS.md` has a row for each.
- On branch `claude/beautiful-bell-nkrou6` (21 Dec, restarted from `main`; not merged): the notes follow the Explorers'
  notation, the four 2D Explorers are bilingual, and three Malay terms are made one across the course. See below.

## 21 Dec 2026: the notes in the lecturer's notation; the 2D Explorers in two languages

The lecturer: “teruskan kerja-kerja open item”, then “saya setuju guna tepat” (21 Dec 2026).

- **Derivatives as fractions in the notes of Weeks 1–7**: page text, equations, figures, mini-Explorers, slides and slide
  PDFs, in English and Malay (541 derivative primes in the sources, counted by script: Bar Parts 1–2 98, Beam 233, Frame 25, Buckling 140, Vibration 45; Truss had none). Linear in a sentence (EA d²u/dx² = −q, (dN<sub>i</sub>/dx)(dN<sub>j</sub>/dx));
  a bar and a subscript at a point (EA du/dx|<sub>x=L</sub> = P); stacked in a displayed equation; partial in Week 7, where
  u and w depend on x and t; ASCII d^2w/dx^2 in the figure descriptions and speaker notes, which are ASCII on purpose.
  A prime now means only a local axis or local quantity of the text (x′, {d′}, [k′], m′), on the pages as in the
  Explorers. Dots stay for time derivatives ([m]{d̈}, ρA ü).
- **Malay terms**: “tepat” for exact everywhere (the lecturer's decision; the core Explorers said “exact”: 163 places in the six core Explorers, `bar-exact`, `bar-weights`, `buck-kg` and `lab_kit.js`: 125 Malay strings that said “exact” and 38 English-only strings that showed “exact” on the Malay screen; the symbols w<sub>exact</sub>, ω<sub>exact</sub> and the ids stay);
  “slope” for slope (“cerun”, “kecerunan”: 23 times, in the notes of four 1D and four 2D parts and in `buck-imperf`, `buck-kg`); “worked example” for the calque “contoh bekerja” left in the 2D
  notes (12) and the course-home descriptions (2).
- **The four 2D Explorers** (`shape`, `heat`, `cant`, `stress`) follow the course language and theme and have the BM/EN
  button, by the mechanism of the 1D ones (`UI.i18n`, `UI.t`, `data-bm` in `lab_ui.js`): about 220 English–Malay pairs (`shape` 31, `heat` 65, `cant` 75, `stress` 49); where a page task quotes a label of its Explorer, the Malay task quotes the Malay label.

## Still open

| Item | Owner | Note |
|---|---|---|
| Malay of the ten core Explorers | lecturer | Written by the AI: about 840 pairs in the six of Weeks 1–7 (4 Dec) and about 220 in the four 2D ones (21 Dec). Words to look at first in the 2D ones: “Ketik plat” (tap), “Kajian bucu” (corner study), “titik kuliah” (lecture point), “Data model”, “lawan beam” (a table head kept short), “Bentuk terubah”, “koordinat natural”, “lenturan”. The page tasks quote the new labels. The optional Explorers were checked by the lecturer on 4 Dec. |
| Dr RJ AI tutor on the 1D pages | lecturer | Switched on 21 Dec 2026: `apps.json` in the separate repo `rz-tutor-worker` now lists p11–p17 (merge `fd6fbd6` on its `main`; the Cloudflare build of the Worker succeeded), with 28 golden questions for them (54–81 in `examples/seaa4243/golden.jsonl`). Golden set run on 21 Dec 2026 (Actions run 50839675442, 81 questions): FAIL on one bar only, question 53 (2D, ANSYS), a rewrite cut off at max_tokens; the 28 1D questions pass every automated bar. Read against the course (4 reviewers, 4 adversarial verifiers): 2 good, 17 acceptable, 9 need fixing (1 high, 22 medium findings). Causes and the proposed batches of fixes: `src/reviews/golden-2026-12-21.md`. Waiting: the lecturer's choice of batch 1 (`data-tex` on every equation so the tutor sees them, a guard for a cut-off rewrite, golden items 65, 68, 73, 77, 78, 80). |
| Dr RJ and the optional Explorers | — | The tutor's manifest does not list them: the “Explore further” boxes are filled by script and the shelf is not a section the pinned `tools/rz-tutor` extracts. |
| QR posters and decks | — | No poster or slide points to an optional Explorer yet. |
| Decisions of the 2 Dec review pass | lecturer | (1) one reading-time rule (Weeks 3–7 show 65–92 min of notes; Beam Notes §1 = 20 min, Vibration Notes §6 = 21 min; the alternative is to shorten them); (2) wide figures scroll sideways on a phone. |
| Time derivatives | lecturer | Dots kept ({d̈}, ü), as the notes write them; the notation card would allow d²{d}/dt². Changing it means the notes and the Explorers together. One display mixes the two: `v_beam_m` in `eqs_vib.py` writes ẅ beside ∂²w/∂t² in `v_beam_v` and `v_beam_pde` (as before 21 Dec). |
| Malay boxes Answer, Check, Plan | lecturer | Found on 21 Dec, not changed: `ANS()` and `PLAN()` in `sitelib.py` take one English string, in all thirteen parts (63 and 39 boxes; about 41 and 35 of them hold English sentences, the rest symbols and numbers), and 27 of the 51 `CHK()` boxes have no Malay (13 with sentences). Their labels “Answer.”, “Check.”, “Plan.” are English only, while `PIC()` and `INTERP()` take (en, ms). The record of 2 Dec says the Check lines were translated: only part of them were. |
| Malay for curvature | lecturer | Both “kelengkungan” (5 times) and “curvature” (about 8 times) appear in the Malay text; not changed. |
| Primes in `code/fe_*.py` | lecturer | Comments and printouts of the companion modules still write u', w'': that is the lecturer's code, left alone. The Beam page's in-browser Python (“Course example”) runs `code/fe_beam.py`, so that printout still shows w''. |
| Beam Explorer QR button | — | Only `beam.src.html` hides the floating QR button while scrolling on a phone; `lab.css` leaves room for it in every lab, so the local rule is redundant. |
| Figure scroll hint | — | `shared/course.js` `eqHints()` fades the edge of a scrollable equation; wide figures scroll too but get no fade. |
| Real devices | — | Touch dragging of the Explorers was tested with touch emulation, not on a phone or an iPad. |
| 2D Explorers on a phone | — | Seen in the screenshots at 390 px on 21 Dec, in both languages and as before: the 8-node table of `shape` cuts its last column, the “Temperature (°C)” option of `heat` is cut, a mesh-study label overlaps, and the QR button covers some text. |
| Python tests | — | `functest.py`, `functest_p2.py` … `functest_p5.py`, `functest_try.py`, `functest_slideink.py` need Python's Playwright, which the cloud sessions do not have; the Node tests below cover the 1D pages, the mini-Explorers and the Explorers. |

## Build and test

```bash
bash SEAA4243-FEM/src/build.sh
```

The build does not redo equations, figures, decks or PDFs; run those first when their sources change (see `src/README.md`):
equations `cd SEAA4243-FEM/src/mj && python3 eqs_<set>.py` (needs `npm ci` in `src/mj` for MathJax), figures
`python3 figs_<set>.py`, decks `python3 build_bN.py` (needs the Python package `segno`), slide PDFs
`cd SEAA4243-FEM/src/tools && python3 make_pdf.py <slug> <name>-slides.pdf` (needs `npm ci` in `src/fonts`). The 1D sets:
Bar Parts 1–2 `eqs_bar`/`figs_bar` (shared), Beam `eqs_beam`, Truss `eqs_truss`, Frame `eqs_frame`, Buckling `eqs_buck`,
Vibration `eqs_vib`, each with its `figs_*`. On 21 Dec 2026 a rebuild of `main` changed nothing, and every equation, figure
and deck re-rendered byte for byte; a re-made PDF differs only in its creation date.

Browser tests (Node Playwright; Python Playwright is not installed):

```bash
cd SEAA4243-FEM/src/tools && export NODE_PATH=$(npm root -g)
node functest_1d.cjs 1d-01-bar-1 --ms '#b-we11=we11'
node functest_1d.cjs 1d-02-bar-2 --ms '#b-we21=we21'
node functest_1d.cjs 1d-03-beam --ms '#b-we=we'
node functest_1d.cjs 1d-04-truss --ms '#b-we=we41'
node functest_1d.cjs 1d-05-frame --ms '#b-we=we42'
node functest_1d.cjs 1d-07-vibration --ms '#b-m24=m24' --ms '#b-we=we51'
node functest_1d.cjs 1d-06-buckling --ms '#b-we=we52' --ms 'label[for="ne-5"]=we52' --ms 'label[for="cs-1"]=we52' --ms 'label[for="cs-2"]=we52' --ms 'label[for="cs-3"]=euler' --ms 'button.tab[data-tab="load"]=euler' --ms '#b-r98=amplify' --ms 'button.tab[data-tab="conv"]=amplify' --ms 'label[for="cvm-3"]=conv'
```

Truss (`1d-04-truss`) needs the tab-switching milestone chain; with only `--ms '#b-we=we41'` it checks the first task.

With a static server on port 8765 (`python3 -m http.server 8765` in the repository root):
`node functest_mini.cjs <part folder> http://localhost:8765` (the mini-Explorers of a part), `node functest_shuffle.cjs
http://localhost:8765`, `node functest_prefsdock.cjs http://localhost:8765`, and `node functest_share.cjs
http://localhost:8765` (needs `npm i jsqr@1.4.0 pngjs@7.0.0` on its NODE_PATH).

The ten core Explorers in two languages: `node functest_core.cjs [--only bar,heat] [--left] [--shots <dir>] [--snap <file>]
[--compare <file>]` (the same numbers in Malay as in English after every step of a fixed walk; `--snap` before a change of
wording and `--compare` after it show that no English number moved; `--left` lists strings that read the same in both
languages). Layered Explorers: `node functest_layers.cjs [--only bar-knob] [--page 1d-03-beam]` (about 20 minutes for all).

On 21 Dec 2026: two full builds in a row were byte-identical (2101 files), and every check passed with 0 failures: `functest_1d.cjs`, seven pages, 376 checks; `functest_mini.cjs`, thirteen parts, 426; `functest_core.cjs`, the ten core Explorers, 280 (on `main` the four 2D ones failed their 32 language checks); `functest_layers.cjs` 1065; `functest_shuffle.cjs` 78; `functest_prefsdock.cjs` 358; `functest_annotate.cjs` 93; `functest_share.cjs` 803. The tutor's server is not reachable from a cloud session, so Dr RJ ran offline in the tests.

Rules kept so far: bilingual strings `B(en, ms)` with Malay narration and English technical terms; numbers only from
`code/fe_*.py`; develop on a `claude/...` branch and merge to `main` only when the lecturer says so.
