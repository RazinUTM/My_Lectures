# SEAA 4243 — handover note (4 Dec 2026, updated after the Explorer pilot)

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
| Dr RJ AI tutor on the 1D pages | lecturer | `apps.json` in the separate repo `rz-tutor-worker` has no entries for p11–p17, so the tutor does not answer there. Attach that repo to a session to add them. |
| Decisions of the review pass | lecturer | (1) one reading-time rule (Weeks 3–7 now 65–92 min of notes; Beam Notes §1 = 20 min, Vibration Notes §6 = 21 min, the alternative is to shorten them); (2) “worked example” in place of “contoh bekerja” (one line in `build_part.py` if “contoh penyelesaian” is preferred); (3) wide figures scroll sideways on a phone (all parts); (4) the Malay written by the AI. |
| “contoh bekerja” on 2D pages | — | Still in `content_p1.py` (6), `content_p2.py` (4), `content_p4.py` (2); the 1D pages and the Start-tab label no longer use it. |
| Beam Explorer QR button | — | Only `beam.src.html` hides the floating QR button while scrolling on a phone (lines ~71 and ~801); `lab.css` now leaves room for it in every lab, so this local rule is redundant. Remove it or apply it to all labs. |
| Figure scroll hint | — | `shared/course.js` `eqHints()` fades the edge of a scrollable equation; wide figures now scroll too (`Assets.fig`) but get no fade. |

## Layered Explorers: the pilot is built, awaiting the lecturer

The lecturer’s request (4 Dec 2026): more Explorers from different perspectives for different layers of students
(those who grasp quickly and those who struggle), Explorers on the math derivations, going beyond the textbook; and, in
the next session, not to ration them by weekly lecture hours, since they are for exploring outside class.

The plan of the earlier design workflow was never committed. `src/EXPLORER_PLAN.md` was written afresh on 4 Dec 2026 and
the pilot built from it on branch `claude/beautiful-bell-nkrou6` (not merged to `main`):

- six optional Explorers for the Bar weeks, three layers each week: `labs/bar-slice`, `bar-knob`, `bar-weights`
  (Week 1) and `bar-nodes`, `bar-weak`, `bar-exact` (Week 2); sources `src/mj/labs/bar-*.src.html`, kit `lab_kit.js`;
- the Explorer tab of `1d-01-bar-1` and `1d-02-bar-2` has a shelf (core first, then the layers); the notes have
  “Explore further · optional” boxes;
- `src/tools/functest_layers.cjs`: 304 checks pass; the seven 1D pages pass `functest_1d.cjs` as before.

Decisions waiting for the lecturer before Weeks 3–7 (see `DECISIONS.md`, 4 Dec 2026):

| Decision | Built as | Alternative |
|---|---|---|
| Do the optional Explorers count in the progress bar? | No: own ticks, “done/total” on the card | Count them, or a second “explored” bar |
| Language | Bilingual, own BM/EN button; core Explorers stay English | Make the core Explorers bilingual too (the kit can carry it) |
| Layer names | 1 · Foundation, 2 · Derivation, 3 · Beyond the text | Other names; never named after ability |
| How many per week | Three (one per layer) | More than one per layer where a week has more ideas |
| Course home | Not listed there yet | A row of layered Explorers under each core one |
| QR codes, slides, Dr RJ | Not linked from the decks or the tutor yet | Add once the set is settled |

Then scale to Weeks 3–7 with the same kit: the candidates are in the last table of `EXPLORER_PLAN.md`.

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

Layered Explorers: `cd SEAA4243-FEM/src/mj/labs/ref && python3 layers_ref.py` (reference numbers), then
`cd ../../../tools && node functest_layers.cjs [--shots <dir>] [--only bar-knob]`.

Truss (`1d-04-truss`) needs the tab-switching milestone chain; with only `--ms '#b-we=we41'` it checks the first task.
On 2 Dec 2026 all seven passed (339 checks) and two builds in a row were byte-identical.

Rules kept so far: bilingual strings `B(en, ms)` with Malay narration and English technical terms; numbers only from
`code/fe_*.py`; develop on a `claude/...` branch and merge to `main` only when the lecturer says so.
