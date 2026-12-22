# SEAA 4243 sources

Everything the pages, Explorers, decks and slide PDFs are built from. The pages in the folders above are
generated: edit the sources here and rebuild; a hand edit to a built page is lost at the next build.

```
src/
├── build.sh        rebuild the site: Explorers → code packs → part pages → course home → Dr RJ (tools/add_tutor.py)
├── tools/          site builder: sitelib.py (shared pieces), build_part.py, content_pN.py (one per part),
│                   build_home.py, build_code.py (code/ packs and manifest), sync_labs.py, pyrun.py (Run in browser),
│                   make_pdf.py (slide PDFs), functest*.py (Playwright checks)
├── mj/             decks and their material: decklib.py, build_wN.py (one per claude.ai deck), eqs_*.py + eqs_*/
│                   (equations, MathJax SVG), figs_*.py + figs_*/ (figures), web_img/ (images with credits),
│                   deck_wN/ (deck projects as published, with the asset ids), labs/ (Explorer sources);
│                   the 1D decks build_b1.py … build_b7.py → deck_b1/ … deck_b7/ are built locally (decklocal.py), with
│                   eqs_bar/beam/truss/frame/buck/vib.py and figs_*.py beside them (the bar's shared by both bar parts)
└── fonts/          fonts for PDFs and previews: run `npm ci` here once
```

Order of work after a content change:

1. Equations or figures changed: `python3 mj/eqs_<x>.py` or `mj/figs_<x>.py` (equations need `npm ci` in `mj/`).
2. Deck changed: `python3 mj/build_wN.py` (1D: `mj/build_b1.py` … `mj/build_b7.py`, not published), then publish `mj/deck_wN/project/` to its claude.ai deck
   (read the live files first; the site reads the same deck through `tools/build_part.py`). The decks draw their QR codes
   with `segno` (`pip install segno`; `mj/decklib.py`).
3. `./build.sh` for the site; `python3 tools/make_pdf.py <part-folder> <file>.pdf` for a slide PDF.
4. Run the checks: `python3 tools/functest.py 01-heat-transfer-1`, `functest_p2.py` … `functest_p5.py`,
   `NODE_PATH=$(npm root -g) node tools/functest_mini.cjs 01-heat-transfer-1 http://localhost:8765` (the mini-Explorers inside
   the Notes: figures in `tools/mini_p<n>.js`, placed with `MINI("id")`; all thirteen parts have them: give the part's folder name),
   `NODE_PATH=$(npm root -g) node tools/functest_shuffle.cjs http://localhost:8765` (the options of every quick check come in a
   new order on each visit and are lettered by place; a feedback's “(a)” must mean option a),
   `functest_slides.py`, `functest_py.py` (needs a local Pyodide 0.29.5 in `$PYODIDE_DIR`), and
   `functest_prefsdock.cjs` (the settings buttons that stay in reach, on pages of all three courses: `NODE_PATH=$(npm root -g) node src/tools/functest_prefsdock.cjs http://localhost:8765` from a server at the repository root), `functest_try.py` (every “Try it yourself” button of the thirteen parts, at 1400 px and 400 px; in the 1D parts also the Lab tab that the task names), and
   `functest_annotate.py` (the annotation toolbar with a mouse, with touch and a pen, and on a phone;
   `--site <course folder> <page>` runs it on a page of another course), and `functest_slideink.py` (My slide ink and My notebook: writing, per
   slide, eraser, undo, full screen, printing, backup and import, two tabs, blocked storage, the course home, a phone).
   Where Python's Playwright is not installed: `NODE_PATH=$(npm root -g) node tools/functest_1d.cjs 1d-01-bar-1`
   (the 1D pages; `--shots <dir>` saves screenshots, `ALLSLIDES=1` every slide), `functest_annotate.cjs`, and
   `make_pdf.py` prints through `tools/print_pdf.cjs`.

“Try it yourself” boxes: in `tools/content_pN.py`, `TRY("id id")` just before a section's `KP([...])` lists
the Explorer tasks (`LAB_TASKS` ids) that the section prepares. The box is empty in the page;
`shared/course.js` fills it from the task cards. The build stops unless every task is placed exactly once.

Layered Explorers (all seven 1D weeks, three per week, 4 Dec 2026; the plan and the record are `EXPLORER_PLAN.md`): optional Explorers around a
week's core one, in three layers (1 Foundation, 2 Derivation, 3 Beyond the text). Sources `mj/labs/bar-*.src.html`
with the kit `mj/labs/lab_kit.js` and `lab_kit.css` (language, theme, tasks, charts with handles to drag); a part lists
them in `PART["more_labs"]` of its `tools/content_pN.py` and places each in the notes with `MORE("id")`, after `TRY()`
and before `KP()`. The build stops unless every one is placed exactly once. Their numbers: `python3 mj/labs/ref/layers_ref.py`
(numpy) writes `layers_ref.json`; `NODE_PATH=$(npm root -g) node tools/functest_layers.cjs` checks the Explorers
against it, alone and inside the part pages (recipes for the tasks in `tools/functest_layers.json`).

Language and notation in the Explorers and the notes (4 and 21 Dec 2026): all 31 Explorers of the course, the ten core ones
(six for Weeks 1–7 and four 2D ones, `shape`, `heat`, `cant`, `stress`) and the 21 optional ones, follow the course language and
theme and has a BM/EN button. `mj/labs/lab_ui.js` carries it: `UI.i18n(render)` at start-up, `UI.t(en, ms)` in the script,
`<tag data-bm="Malay">English</tag>` in the page. Derivatives are written as fractions, never with primes, in the Explorers
and, since 21 Dec, in the notes of Weeks 1–7 (text, equations, figures, mini-Explorers, slides, PDFs): du/dx, d²w/dx² in a
sentence, a label or a canvas, EA du/dx|<sub>x=L</sub> at a point; stacked (`\frac`; `UI.dd`, `UI.frac`, CSS `.fr` in an
Explorer) in an equation on its own line; partial in Week 7, where u and w depend on x and t. A prime means a local axis or
quantity only (x′, u′₁, {d′}, [k′]); dots stay for time derivatives. Malay: “tepat” for exact, “slope” for slope.
`NODE_PATH=$(npm root -g) node tools/functest_core.cjs` checks that the ten core Explorers show the same numbers in both
languages (`--only shape,heat` for some).

A fresh clone rebuilds to the committed pages byte for byte (checked 24 Nov 2026).
