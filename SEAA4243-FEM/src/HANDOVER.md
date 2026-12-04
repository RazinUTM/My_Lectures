# SEAA 4243 — handover note (4 Dec 2026)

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

## Next task: layered Explorers

The lecturer’s request (4 Dec 2026): more Explorers from different perspectives for different layers of students
(those who grasp quickly and those who struggle), Explorers on the math derivations, going beyond the textbook.
A design workflow (map the architecture, the content gaps and the pedagogy; three independent proposals; a judge
that synthesizes one plan with a pilot on the Bar weeks) was run on 4 Dec 2026. Its plan is in
`src/EXPLORER_PLAN.md` (full maps, proposals and scores in `src/design/explorer_design_2026-12-04.json`): the core lab stays
the only tracked Explorer, with three optional routes beside it (Lihat dulu / See it first, Terbitan / Derive it, Cabar / Beyond the text)
shown through a route switcher on the single Explorer iframe. Pilot: the two Bar weeks, six items. The plan lists decisions for the
lecturer (route switcher, chip names, size budgets, beyond-textbook topics, timing); confirm those before building.
Two of the plan's "pending" items are already done: the QR-button overlap (`lab.css`, 2 Dec) and table rules in equations
(`render_eq.js` now strokes MathJax array lines for every set, so the `eqs_buck.py` workaround is no longer needed).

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

Truss (`1d-04-truss`) needs the tab-switching milestone chain; with only `--ms '#b-we=we41'` it checks the first task.
On 2 Dec 2026 all seven passed (339 checks) and two builds in a row were byte-identical.

Rules kept so far: bilingual strings `B(en, ms)` with Malay narration and English technical terms; numbers only from
`code/fe_*.py`; develop on a `claude/...` branch and merge to `main` only when the lecturer says so.
