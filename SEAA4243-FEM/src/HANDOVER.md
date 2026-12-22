# SEAA 4243 — handover note (4 Dec 2026, updated after the core Explorers became bilingual; Dr RJ row 21 Dec 2026)

Read this first in a new session. It records where the work stands, what is still open, and how to build and test.

## Where things stand

- `main` (merge commit `9c3e434`, 4 Dec 2026) carries the whole 1D block, Weeks 1–7, live on GitHub Pages:
  `1d-01-bar-1`, `1d-02-bar-2`, `1d-03-beam`, `1d-04-truss`, `1d-05-frame`, `1d-06-buckling`, `1d-07-vibration`
  (content `src/tools/content_p11.py` … `content_p17.py`, decks `src/mj/build_b1.py` … `build_b7.py`,
  Explorers `src/mj/labs/{bar,beam,truss,frame,buckling,vibration}.src.html`, verified numbers in `code/fe_*.py`).
- A review pass over the seven pages (154 findings, all fixed) is in; its course-wide decisions are listed in
  `DECISIONS.md` (row of 2 Dec 2026) and wait for the lecturer's review.
- Records: `DECISIONS.md`, `AI_USAGE.md`, `shared/whats_new.txt`, `README.md` are up to date to 2 Dec 2026.

## Still open

| Item | Owner | Note |
|---|---|---|
| Dr RJ AI tutor on the 1D pages | lecturer | Switched on 21 Dec 2026: `apps.json` in the separate repo `rz-tutor-worker` now lists p11–p17 (merge `fd6fbd6` on its `main`; the Cloudflare build of the Worker succeeded), with 28 golden questions for them (54–81 in `examples/seaa4243/golden.jsonl`). Golden set run on 21 Dec 2026 (Actions run 50839675442, 81 questions): FAIL on one bar only, question 53 (2D, ANSYS), a rewrite cut off at max_tokens; the 28 1D questions pass every automated bar. Read against the course (4 reviewers, 4 adversarial verifiers): 2 good, 17 acceptable, 9 need fixing (1 high, 22 medium findings). Causes and the proposed batches of fixes: `src/reviews/golden-2026-12-21.md`. Waiting: the lecturer's choice of batch 1 (`data-tex` on every equation so the tutor sees them, a guard for a cut-off rewrite, golden items 65, 68, 73, 77, 78, 80). |
| Decisions of the review pass | lecturer | (1) one reading-time rule (Weeks 3–7 now 65–92 min of notes; Beam Notes §1 = 20 min, Vibration Notes §6 = 21 min, the alternative is to shorten them); (2) “worked example” in place of “contoh bekerja” (one line in `build_part.py` if “contoh penyelesaian” is preferred); (3) wide figures scroll sideways on a phone (all parts); (4) the Malay written by the AI. |
| “contoh bekerja” on 2D pages | — | Still in `content_p1.py` (6), `content_p2.py` (4), `content_p4.py` (2); the 1D pages and the Start-tab label no longer use it. |
| Beam Explorer QR button | — | Only `beam.src.html` hides the floating QR button while scrolling on a phone (lines ~71 and ~801); `lab.css` now leaves room for it in every lab, so this local rule is redundant. Remove it or apply it to all labs. |
| Figure scroll hint | — | `shared/course.js` `eqHints()` fades the edge of a scrollable equation; wide figures now scroll too (`Assets.fig`) but get no fade. |

## Layered Explorers: Weeks 1–7 are built (branch `claude/beautiful-bell-nkrou6`, not merged to `main`)

The lecturer’s request (4 Dec 2026): more Explorers from different perspectives for different layers of students
(those who grasp quickly and those who struggle), Explorers on the math derivations, going beyond the textbook; not
rationed by weekly lecture hours, since they are for exploring outside class. The pilot (Bar weeks) was shown the same
day; the lecturer accepted it and the recommendations with it and asked for Weeks 3–7.

`src/EXPLORER_PLAN.md` is the specification and the record of what was built:

- 21 optional Explorers, three layers per week (1 · Foundation, 2 · Derivation, 3 · Beyond the text), around the seven
  core Explorers, which are unchanged: `labs/bar-*` (6), `beam-*`, `truss-*`, `frame-*`, `buck-*`, `vib-*` (3 each);
  sources `src/mj/labs/<id>.src.html`, shared kit `lab_kit.js` and `lab_kit.css`;
- every 1D part page has the shelf on its Explorer tab (core first, then the layers) and “Explore further · optional”
  boxes in the notes; the course home lists them by week and layer with the tasks done;
- they do not count in the progress bar; each keeps its own ticks in the browser (`seaa4243-lab-<id>`);
- numbers: `src/mj/labs/ref/ref_<id>.py` → `layers_ref.json`; test `src/tools/functest_layers.cjs` with the recipes in
  `functest_layers_<week>.json`: 1065 checks pass; the seven 1D pages pass `functest_1d.cjs` (333 checks).

Decided by the lecturer on 4 Dec 2026: not counted in progress; the three layer names; three per week; bilingual.

Still open:

| Item | Note |
|---|---|
| Wording | The 21 optional Explorers: checked by the lecturer on 4 Dec 2026. The Malay of the six core Explorers (about 840 strings, the AI’s) waits for him. |
| Core Explorers bilingual | Done on 4 Dec 2026 for the six of Weeks 1–7 (`UI.i18n`, `UI.t`, `data-bm` in `lab_ui.js`; record in `EXPLORER_PLAN.md`, last section). The four 2D Explorers (`shape`, `heat`, `cant`, `stress`) are still English only. |
| Notation of derivatives | Done in all 27 Explorers of Weeks 1–7: fractions, never primes (du/dx, d²w/dx²; stacked in an equation line). Not done in the part pages: about 330 primes in the text of `content_p11.py`–`content_p17.py`, about 20 equation lines (`eqs_bar.py`, `eqs_beam.py`: w'', w_h'') and some figure labels. Decide whether the notes follow. |
| exact / tepat, slope / cerun | The core Explorers say “nilai exact” and “slope”; the part pages say “nilai tepat” and “cerun” for the same tasks. One decision, then one of the two is changed. |
| Time derivatives | Dots are kept ({d̈}, ü), as the notes write them. The lecturer's notation card prefers fractions (d²{d}/dt²): change both the notes and the Explorers, or neither. |
| QR posters and decks | No poster or slide points to an optional Explorer yet. |
| Dr RJ | The tutor’s manifest does not list them: the “Explore further” boxes are filled by script and the shelf is not a section the pinned `tools/rz-tutor` extracts. |
| Real devices | Touch dragging was tested in a desktop browser with touch emulation, not on a phone. |
| More than three per week | Possible with the same kit: add a source, a `ref_*.py`, an entry in `more_labs` and a `MORE()` marker. |

## Build and test

```bash
bash SEAA4243-FEM/src/build.sh
```

Decks: `cd SEAA4243-FEM/src/mj && python3 build_bN.py`; slide PDFs: `cd SEAA4243-FEM/src/tools && python3 make_pdf.py <slug> <name>-slides.pdf`.
Equations: `cd SEAA4243-FEM/src/mj && python3 eqs_<set>.py`. Explorers: `build.sh` runs `build_labs.py` and `sync_labs.py`.

Browser tests (Node Playwright; Python Playwright is not installed; serve nothing yourself, the test serves the folder):

```bash
cd SEAA4243-FEM/src/tools && export NODE_PATH=$(npm root -g)
node functest_1d.cjs 1d-01-bar-1 --ms '#b-we11=we11'
node functest_1d.cjs 1d-02-bar-2 --ms '#b-we21=we21'
node functest_1d.cjs 1d-03-beam --ms '#b-we=we'
node functest_1d.cjs 1d-05-frame --ms '#b-we=we42'
node functest_1d.cjs 1d-07-vibration --ms '#b-m24=m24' --ms '#b-we=we51'
node functest_1d.cjs 1d-06-buckling --ms '#b-we=we52' --ms 'label[for="ne-5"]=we52' --ms 'label[for="cs-1"]=we52' --ms 'label[for="cs-2"]=we52' --ms 'label[for="cs-3"]=euler' --ms 'button.tab[data-tab="load"]=euler' --ms '#b-r98=amplify' --ms 'button.tab[data-tab="conv"]=amplify' --ms 'label[for="cvm-3"]=conv'
```

Core Explorers in two languages: `node functest_core.cjs [--only bar] [--left] [--shots <dir>] [--snap <file>] [--compare <file>]`
(the same numbers in Malay as in English after every step of a fixed walk; `--snap` before a change of wording and
`--compare` after it show that no English number moved; `--left` lists strings that read the same in both languages).
On 4 Dec 2026: 168 checks pass.

Layered Explorers: `cd SEAA4243-FEM/src/mj/labs/ref && python3 layers_ref.py` (reference numbers), then
`cd ../../../tools && node functest_layers.cjs [--shots <dir>] [--only bar-knob] [--page 1d-03-beam]` (about 20 minutes for all).

Truss (`1d-04-truss`) needs the tab-switching milestone chain; with only `--ms '#b-we=we41'` it checks the first task.
On 2 Dec 2026 all seven passed (339 checks) and two builds in a row were byte-identical.
On 4 Dec 2026, with the layered Explorers in, all seven passed again (333 checks; the truss run with `--ms '#b-we=we41'` only),
and again after the core Explorers became bilingual.

Rules kept so far: bilingual strings `B(en, ms)` with Malay narration and English technical terms; numbers only from
`code/fe_*.py`; develop on a `claude/...` branch and merge to `main` only when the lecturer says so.
