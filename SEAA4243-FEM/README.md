# SEAA 4243 Finite Element Method

Faculty of Civil Engineering, Universiti Teknologi Malaysia. One-dimensional elements in the
first half (Weeks 1–7: bar, beam, truss, frame, buckling, vibration), two-dimensional problems in
the second (Weeks 9–15: heat transfer and plane stress by finite elements, then one session with ANSYS).

Website: <https://razinutm.github.io/My_Lectures/SEAA4243-FEM/>

| Part | Folder | Contents |
|---|---|---|
| 1D Bar Element, Part 1 | [`1d-01-bar-1/`](1d-01-bar-1/) | what a numerical method does; the bar ODE from equilibrium; natural and essential conditions; the exact solution; collocation; the weighted residual method (Week 1) |
| 1D Bar Element, Part 2 | [`1d-02-bar-2/`](1d-02-bar-2/) | Galerkin; linear and quadratic shape functions; integration by parts and the boundary terms; [k] and {r}; assembly; row–column condensation; Worked Example 2.1 (Week 2) |
| 1D Beam Element | [`1d-03-beam/`](1d-03-beam/) | beam ODE, Hermite shape functions, two integrations by parts, the 4 × 4 [k] and consistent loads, assembly, supports, moment and shear recovery, Worked Example 3.1 (Week 3) |
| Plane Truss and Frame, Part 1 | [`1d-04-truss/`](1d-04-truss/) | the bar at an angle, direction cosines, [T], [k] in global axes, assembly of a plane truss, member forces, Worked Example 4.1 (Week 4) |
| Plane Truss and Frame, Part 2 | [`1d-05-frame/`](1d-05-frame/) | the beam-column element, 6 × 6 [k′] and [T], member loads, assembly of a plane frame, N, V, M, Worked Example 4.2 (Week 5) |
| Eigenproblems, Part 1 | [`1d-06-buckling/`](1d-06-buckling/) | buckling as an eigenproblem: the geometric stiffness [k_G], critical loads and modes against Euler, Worked Example 5.2 (Week 6) |
| Eigenproblems, Part 2 | [`1d-07-vibration/`](1d-07-vibration/) | free vibration: consistent mass matrices of bar, beam and frame, natural frequencies and modes, Worked Examples 5.1 and 5.3 (Week 7) |
| 2D Heat Transfer, Part 1 | [`01-heat-transfer-1/`](01-heat-transfer-1/) | PDE, boundary conditions, the four-node element, shape functions, gradient and flux |
| 2D Heat Transfer, Part 2 | [`02-heat-transfer-2/`](02-heat-transfer-2/) | Galerkin, integration by parts, [k], assembly, essential conditions, the worked example |
| Plane Stress, Part 1 | [`03-plane-stress-1/`](03-plane-stress-1/) | equilibrium, Hooke’s law (plane stress and plane strain), strain–displacement, boundary conditions, [N] |
| Plane Stress, Part 2 | [`04-plane-stress-2/`](04-plane-stress-2/) | Galerkin, [B], the 8 × 8 [k], consistent loads, assembly, the cantilever solved and checked |
| Plane Stress, Part 3 | [`05-plane-stress-3/`](05-plane-stress-3/) | stress recovery, principal and von Mises stresses, accuracy and singularities, the 8-node element, the project |
| ANSYS demo | [`06-ansys-demo/`](06-ansys-demo/) | the plate and the cantilever rebuilt in Workbench, four wrong models, verification against validation and the stage gates of the project |
| FEM by Hand: Worked Solutions | [`by-hand/`](by-hand/) | the companion draft book as calculation sheets: all 68 worked examples, the short questions and the practice problems of its ten chapters, step by step, with a Try-first mode that checks the reader's own numbers, the formula sheet and the question types (sources and build: [`src/by-hand/`](src/by-hand/)) |

The pages follow the lecturer's T&L app template, the same as the SEAA 4333 Units: a header with the
way back (For My Students › My Lectures › SEAA 4243 › part), the lecturer's email, a foldable
description, a search box over the page, the part switcher, Short notes, and the settings buttons
(BM/EN · theme · text size AA · screen guide ⓘ with a tour). Each part page has eight tabs: Start (plan
and progress), Notes (with quick checks and “Try it yourself” boxes that open the matching Explorer task
and lead back to the same place in the notes), Slides (viewer and PDF), Examples (model answers in exam
form), Exercises (new numbers each attempt), Explorer, Glossary and Feedback. The slide viewer has first/last buttons, a page
slider, mouse-wheel and swipe paging, and a PDF download. Explanations switch between English and
Bahasa Melayu; technical terms stay in English.

## Folder layout

```
SEAA4243-FEM/
├── index.html                course home: parts, Explorers, Python code, My notebook, progress export
├── 1d-01-bar-1/              one folder per part: the 1D parts (Weeks 1–7) start with 1d-
├── 01-heat-transfer-1/       … and the 2D parts (Weeks 9–15) keep their numbers
│   ├── index.html            the part page (engine and styles inlined)
│   ├── slides/deck.html      slide sections, loaded by the Slides tab
│   ├── slides/img/           slide images
│   └── pdf/                  slides as PDF
├── by-hand/index.html        FEM by Hand: Worked Solutions, one self-contained page (built from src/by-hand/)
├── labs/                     the Explorers (interactive, also linked by QR codes in the slides)
├── code/                     companion Python code and READMEs (the pages zip them on download)
├── tutor/                    course.json and extra/ for Dr RJ (each part folder has its own tutor/)
├── tools/                    add_tutor.py and the pinned rz-tutor panel and feedback code
├── src/                      the sources the pages are built from (see src/README.md)
└── shared/                   course.css and course.js, the engine the pages inline; annotate.js, the annotation toolbar; slideink.js, the students' own ink on the slides (prototype); avatar/; tutor_endpoint.txt; whats_new.txt
```

Progress, language, theme and text size are kept in the student's own browser
(localStorage); the course home can export and import it.

Every page has a pencil button at the bottom right: the annotation toolbar, for writing on the screen while
teaching (five pens, two see-through highlighters, a laser pointer whose line fades by itself, line thickness, an
eraser that removes whole lines, undo, clear all, and a blank page behind the writing from 0% to 100%; mouse,
touch or pen). While it is on, the page cannot be clicked or scrolled; Esc or the pencil turns it off. With a
slide on screen, the arrow keys and Page Up/Down (a clicker) still turn the slide, and each slide keeps its own
writing. What is written stays only while the page is open and
is never stored or sent; the browser remembers only the pen and where the toolbar was put (`rz-annotate`).
The code is one file, `shared/annotate.js`: the source of record for the lecturer's other courses, which carry a copy.

Every page also has a QR button among the settings buttons (before ⓘ), or as a round button at the bottom left on
an Explorer opened on its own: it shows a large QR code of the page on the screen, at its public address, for
students to scan from the projector; when a page shows its Explorer, the code opens the Explorer itself on the tab
that is open. The code is made in the browser (`shared/rz-share.js`, the source of record for the other courses,
with QR Code Generator for JavaScript by Kazuhiko Arase, MIT, embedded unmodified); nothing is stored or sent.

A printed QR poster for the classroom, `qr/qr-poster.pdf` (A4: the course home, then one code per page and per Explorer), is made by
`SEAA4243-FEM/src/tools/make_qr_posters.cjs`; run it again when a page is added or renamed.

**My slide ink (prototype, Heat Transfer Parts 1–2, 30 Nov 2026).** On the Slides tab, under the slide bar, “✎ My
ink” lets the student write on the slide with a pen, a finger or the mouse (four pens and a white one for dark slides,
a highlighter, an eraser that removes whole lines, undo, clear the slide), as the students used to do on the PDF of
the slides. The ink is kept for each slide, in slide units (1920 × 1080), so it lies on the same words on every
screen; while writing, a click or a swipe on the slide does not turn it, and the arrow keys still do. “My notebook”
lists the slides of the part that carry ink, goes to any of them, prints them (or all the slides, with the ink) one
per landscape page, ready to save as a PDF, and saves or imports a backup file. The ink stays in the student's
browser (`seaa4243-slideink-v1` in localStorage) and is never sent; the course home shows a line per part, its
progress export carries the ink, its import merges it, and “Erase all progress” keeps it. The code is one file,
`shared/slideink.js`, inlined only on the pages whose course config has a `slideink` entry (`SLIDEINK_PARTS` in
`src/tools/sitelib.py`). It replaced the typed “My notes” tried the same day.

## Dr RJ, the guide panel

Each part page has the guide panel with Dr RJ (Dr Razin Junior), the lecturer's avatar, beside the
contents. In offline mode he points to the matching sections of the page and nothing typed leaves the
browser. When the AI tutor is switched on (the secret `AI_SEAA4243` of the rz-tutor Worker, app
`seaa4243` in [RazinUTM/rz-tutor-worker](https://github.com/RazinUTM/rz-tutor-worker)), his panel shows a
notice first; the questions then typed to him go through the course server to an AI service (Anthropic,
model Claude Haiku 5.5) to be answered from this part's material, and the server keeps counts only, not
the questions. Exercise answers, hints and worked solutions are never sent to the AI.

The tutor files are generated from the pages: `<part>/tutor/` (manifest, blocks and plain text, in
English and as the page reads in Bahasa Melayu), `tutor/course.json` for the course, and
`tutor/extra/` (the lecturer's rz-tools heat-conduction text, a supplementary document for Parts 1–2).
`tools/add_tutor.py` writes them and adds the panel; `tools/rz-tutor/` is the pinned panel code
(see its VERSION); `shared/tutor_endpoint.txt` holds the Worker address.

The Feedback tab (rating, the point still unclear, mistake report, and "What's new" from
`shared/whats_new.txt`) sends to the same Worker (`/v1/feedback`). Its forms stay disabled until the
Worker has `"feedback": true` for app `seaa4243`.

## Python code

`code/fe_bar.py`, `fe_beam.py`, `fe_truss.py`, `fe_frame.py`, `fe_buckling.py`, `fe_vibration.py`, `code/fe_shape_functions.py`, `code/fe_heat_q4.py` and `code/fe_plane_stress.py` follow the notes
step by step in the text's notation. Each reproduces the course example when run; the README
next to it lists the expected output. Requires Python 3.8+ and numpy (matplotlib for plots).

Each part's Explorer tab also has a **Run in browser** panel (trial): three short scripts that
import the part's module, editable and run in the student's browser with Pyodide 0.29.5
(Python 3.13, numpy, matplotlib), in a Web Worker so Stop can end a runaway loop. The first run
downloads about 9 MB (about 20 MB once a script plots); nothing is sent anywhere. It runs on
GitHub Pages and on a local server; other hosts show the scripts with a link here.

## Text and licence

Texts: Mohd Yassin, Zainal Abidin, Kasiman, Mohd Noor and Jamil Abd Nazir, *Finite Element
Formulations for Statics and Dynamics of Plane Structures (with Matlab)*, MSNM 2018 (revised 2019),
for the 1D parts; Mohd Yassin et al., *Two-Dimensional Finite Element Formulations for Heat, Solids
and Fluids (with Matlab)*, MSNM 2020, for the 2D parts. Course material: CC BY-NC-SA 4.0; code: MIT. See
[`LICENSE.md`](LICENSE.md). Third-party images are credited where they appear. The QR encoder in `shared/rz-share.js` is
qrcode-generator 2.0.4 (Copyright (c) 2009 Kazuhiko Arase, MIT licence), embedded unmodified with its header; the QR test
reads the codes back with jsQR (Apache-2.0) and pngjs (MIT), installed outside the repository.

Lecturers: Assoc. Prof. Ts. Dr. Ahmad Razin Zainal Abidin (arazin@utm.my) and Dr. Yip Bao Fang.
