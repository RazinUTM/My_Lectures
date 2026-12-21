# FEM by Hand: Worked Solutions (sources)

The page `SEAA4243-FEM/by-hand/index.html` shows the draft book *Finite Element Method: Solving Problems by
Hand, Step by Step* (Ahmad Razin Zainal Abidin, Yip Bao Fang and Airil Yasreen Mohd Yassin; the companion of
SEAA 4243) as calculation sheets: every worked example, short question and practice problem of the ten
chapters, the chapter notes, the formula sheet (Appendix A) and the question types (Appendix B). It is one
self-contained file, generated from this folder. Edit the sources and rebuild; a hand edit to the built page
is lost at the next build.

```
by-hand/
├── AUTHORING.md    the content format and the rule of fidelity (the book, word for word; no number is computed)
├── content/        chNN/ch.md (chapter notes), ex-C-N.md (worked examples), sq.md (short questions),
│                   pp.md (practice problems and the book's answers); front.md, formulas.md, types.json
├── figs/           the book's figures as vector SVG, figs.json (page and box of each), overrides.json (boxes
│                   given by hand, and the drawings without a figure number, "S<pdf page><letter>"),
│                   captions.json (captions with their mathematics typeset)
├── app/            shell.html, app.css, app.js (the engine), macros.json (TeX macros)
├── tools/          mdparse.mjs (parser), build.mjs (build and consistency checks), check.mjs (one content file
│                   against the book's pages), functest.cjs (Playwright checks of the built page),
│                   extract_figs.py (figures out of the PDF; needs PyMuPDF, a build-time tool only)
└── vendor/katex/   KaTeX 0.16.47 (MIT), inlined into the page
```

The book's PDF is not part of the repository. Only `extract_figs.py` and `check.mjs --pages` need it.

```bash
node tools/build.mjs                                            # writes ../../by-hand/index.html; stops on any error
NODE_PATH=$(npm root -g) node tools/functest.cjs               # every route at 1440 and 390 px, and the interactions
NODE_PATH=$(npm root -g) node tools/check.mjs content/ch02/ex-2-2.md --pages <dir of pNNN.txt> --shots <dir>
python3 tools/extract_figs.py <book.pdf>                        # only when a figure box changes
```

`build.mjs` refuses to write the page when a file does not parse, a formula does not typeset, a figure or a
cross-reference leads nowhere, a figure is never shown, or the counts of examples and practice problems differ
from the book's. `check.mjs` compares every number of a content file with the text of the book pages it comes
from and renders the file for a visual comparison with the page.

The page shares `shared/rz-share.js` (QR code) and `shared/annotate.js` (annotation toolbar) with the course
pages, and the course preferences (`seaa4243-prefs`: language, theme, text size). Its own progress is kept in
`seaa4243-byhand-v1`, in the reader's browser only.
