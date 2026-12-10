# Lab S2 · Influence Lines

Teaching package for experiment S2 of *Civil Engineering Laboratory II* (SEAA 3012, Faculty of
Civil Engineering, UTM): a cantilever (Gerber) bridge model with six dial gauges. All material
uses the geometry, halts, notation η_R(x) and sign convention of the revised laboratory manual.

## Course page

`index.html` is a single self-contained page with seven tabs: Start, Notes, Slides, Explorer,
Exercises, Lab and Glossary. It works in any modern browser, on phones as well as projectors. Tabs open
directly with `#notes`, `#slides`, `#explorer`, `#exercises`, `#lab` or `#glossary` after the address, and
a place inside a tab with `#view-anchor`: `#notes-n3`, `#slides-15`, `#exercises-q4`, `#explorer-tk2`.

The header follows the T&L app template (10 Nov 2026): breadcrumb back to For My Students, My Lectures and
SEAA 3012; contact line; kicker, title and a description that folds; a search box over this page only;
Short notes; and the standard settings buttons BM/EN · theme · AA · ⓘ shared by the lecturer's apps
(`web/src/header.css`, the preferences block in `web/src/app.js`). ⓘ opens a screen guide that names
each area of the page and offers a short tour.

Published with GitHub Pages at
<https://razinutm.github.io/My_Lectures/SEAA3012-CE-Lab-II/S2-influence-lines/>
(address in `shared/pages_url.txt`). All QR codes in `figures/` and in the handouts point there,
one per tab (`qr_s2_explorer.png`, `qr_s2_notes.png`, …).

| Feature | Purpose |
|---|---|
| Mark as read, key points, quick checks (Notes) | self-paced reading, short notes, retrieval practice |
| “Try it yourself” boxes at the end of Notes §2, §3 and §5 (`#notes-try-n2`, …) | open the matching Explorer task and lead back to the same place in the notes |
| Annotation toolbar (pencil button, bottom right): five pens, two see-through highlighters, a laser pointer whose line fades by itself, line thickness, an eraser that removes whole lines, undo, clear all, a blank page behind the writing (0–100%); mouse, touch or pen | the lecturer writes on the screen while teaching; while it is on the page cannot be clicked or scrolled, except that the arrow and Page keys (a clicker) still turn the slide |
| Progress bar and tab badges | shows what is done in each part |
| Exercise timer (suggested 60 min), first-attempt score, confidence rating, hint count | self-monitoring during practice |
| Learning record (Start) | summary the student can copy into the report |
| Short notes drawer | formula sheet available from every tab |
| Settings buttons: language (BM / EN), theme (moon / sun), text size (AA: 90, 100, 115, 130 %), screen guide (ⓘ) | Malay explanations with English technical terms; display and reading preferences; what each area does |
| Search box (header; press `/`) | finds notes sections, slides, Explorer tasks, exercises, lab steps and glossary terms on this page |
| Explorer: influence lines R_A to R_F, each switched on or off (all off shows the structure only) | compare lines, or study the structure alone |
| Explorer: group of three loads with chosen values and spacings, with quick fill for a unit load, 2.5 kg and the Test 2 pair | any vehicle or load train |
| Explorer: hover or tap a reaction for its step-by-step calculation (kgf and N) | links each number to the free-body diagrams |
| Lab: example readings for Test 1 and Test 2 | shows what a comparison with theory looks like |
| Feedback tab (last tab): rating 1–5 with "what helped / what would help", muddiest point, report a mistake, like, What's new | tells the lecturer what to improve; anonymous, not for marks or research |

Everything a student enters in the tabs is stored only in that student's browser (`localStorage`):
answers and progress under `s2-il-v3`, and the preferences (language, theme, text size, folded description)
under `seaa3012-prefs`, one key for every SEAA 3012 page. What is written with the annotation toolbar is never
stored; only its pen and its place are remembered (`rz-annotate`).

Every page also has a QR button among the settings buttons (before ⓘ): it shows a large QR code of the page on
the screen, at its public address, for students to scan from the projector. The code is made in the browser (`web/src/rz-share.js`, a copy of the SEAA 4243 file, with
QR Code Generator for JavaScript by Kazuhiko Arase, MIT, embedded unmodified); nothing is stored or sent.

A printed QR poster for the classroom, `../qr/qr-poster.pdf` (A4: the course home, then one code per page and per Explorer), is made by
`SEAA4243-FEM/src/tools/make_qr_posters.cjs`; run it again when a page is added or renamed.

Two things leave the browser. A question typed to Dr RJ once his AI is switched on goes through the course's
rz-tutor Worker to the Claude API (Anthropic) to be answered; the Worker keeps counts (questions, the sections
he points to), never the text, and the panel asks students not to type names, matric numbers or other personal
details. What a student sends on the Feedback tab goes, anonymously, to the same Worker for the lecturer's
report: free text is cleaned of e-mail addresses, phone, IC and matric-like numbers, the browser is kept only as
a salted hash, and rows are deleted after about 18 months. While `shared/tutor_endpoint.txt` holds no address,
nothing leaves the browser (the Feedback forms stay disabled); the AI switch `AI_SEAA3012` affects only Dr RJ.
If `shared/analytics_token.txt` holds a Cloudflare Web Analytics token, the page also loads Cloudflare's
cookie-free visit counter.

## Dr RJ, the guide panel and AI tutor

Beside the tabs stands a guide panel fronted by the lecturer's avatar, Dr RJ (Dr Razin Junior). His
answers are built from this page's own content and cite it: he explains from the notes, says where to read
more, suggests one exercise or Explorer task to practise, and his "Go to" buttons open the right tab,
section or slide. He is instructed never to give the final values of an exercise or write any part of a lab
report, and to remind students once that work handed in for marks must be their own; a golden set of test
questions in rz-tutor-worker checks this before each release. On phones the panel moves below the content and a round
Dr RJ button brings it back into view.

The answers come from the rz-tutor Worker (Cloudflare), which holds the API key and reads the files in
`tutor/` and `../tutor/` from this website. Those files and the panel are written by `web/add_tutor.py`
on every build; exercise answers, hints and worked solutions are left out of them. The tutor files come in
two languages: `tutor/blocks-s2.json` is the page as it reads in English, `tutor/blocks-s2.ms.json` as it reads
in BM (the reviewed Malay text, with the technical terms in English), and a question in Malay is answered from the
Malay one, so Dr RJ quotes the page's own Malay instead of pasting its English (rz-tutor-worker 0.4.0). While
`shared/tutor_endpoint.txt` holds no Worker address, or the Worker's switch `AI_SEAA3012` is off (the page asks
the Worker first), Dr RJ is in offline mode: he points to the sections
whose titles match the question, and no request is made.

## Feedback and visits

The last tab, Feedback, asks for a 1–5 rating with "what helped" and "what would help", the muddiest point,
mistakes (tied to a section) and a like, and shows the lecturer's "What's new" list from
`shared/whats_new.txt` (one line per change: `YYYY-MM-DD | English | Bahasa Melayu`; edit it on GitHub and
rebuild). Likes and the mean rating appear on the page only once at least 10 students have given them. The
lecturer reads everything at `https://rz-tutor.arazin.workers.dev/report` (with the report token), with CSV
downloads; it also shows which sections Dr RJ sends students to and his 👍/👎. Visit counts come from
Cloudflare Web Analytics once its token is in `shared/analytics_token.txt`. Details: rz-tutor-worker README,
"Feedback, visits and the owner's report".

Earlier versions of the page are kept in [`archive/`](archive/), each with a banner that points here.

**The exercise answers are embedded in the page**, so the online Exercises tab is for formative
practice. Use the printed sheet for graded work.

## Printed material

| Item | Source | Built PDF |
|---|---|---|
| Lecture notes (9 pp, A4) | `notes/s2_lecture_notes.tex` | `pdf/s2_lecture_notes.pdf` |
| Slides (28 frames, 16:9, Beamer/metropolis) | `slides/s2_slides.tex` | `pdf/s2_slides.pdf` |
| Exercise sheet, student version (10 questions, 60 marks + 4 bonus) | `exercises/s2_exercises.tex` | `pdf/s2_exercises_student.pdf` |
| Exercise sheet, instructor key | same source with `\def\showkey{1}` | not published here |
| One-page activity handout (predict, scan, check) | `activity/s2_activity_sheet.tex` | `pdf/s2_activity_sheet.pdf` |

The instructor key PDF is deliberately left out of this public repository; rebuild it locally
with `./build.sh`. The answers are, however, also in `exercises/s2_exercises.tex`.

## Building

```bash
./build.sh                                           # XeLaTeX with Latin Modern; also builds the page and Dr RJ
python3 web/build_web.py && python3 web/add_tutor.py  # course page with Dr RJ only
```

`web/add_tutor.py` needs beautifulsoup4 (`python3 -m pip install --user beautifulsoup4`). It refuses to run
twice on the same `index.html`; run `web/build_web.py` first. `web/rz-tutor/` is a pinned copy of the panel,
widget and tools of rz-tutor-worker (MIT; see its `VERSION`).

`web/src/` holds the page sources (two CSS files, three HTML parts and `app.js`).
`web/build_web.py` inserts the photo and QR code from `shared/*_b64.txt` and writes `index.html`
and `activity/influence-line-explorer.html` (the form published as a claude.ai artifact).
`shared/s2_numbers.py` computes every number used in the notes, slides and keys.

The mini-Explorers inside the Notes are in `web/src/mini_s2.js`, on `web/src/mini.js` and `web/src/mini.css` (copies of
`SEAA4243-FEM/shared/mini.js` and of its rules in `course.css`: change them there, then copy). A figure is placed with
`<div class="mini" data-mini="id"></div>` in the notes; the build stops if a marker and a figure do not match. Check with
`NODE_PATH=$(npm root -g) node web/functest_mini.cjs http://localhost:8765` (a local server at the repository root).

The annotation toolbar is `web/src/annotate.js`, a copy of `SEAA4243-FEM/shared/annotate.js` (the source of record:
change it there, then copy it); `web/build_web.py` adds it to the page as its own script.

A “Try it yourself” box is one empty line in `web/src/p1_start_notes.html`, at the end of a notes section,
just before its “Mark this section as read” line: `<aside class="try" data-tasks="tk3 tk4"></aside>`, with the
ids of the Explorer task cards. `web/src/app.js` fills the box from those cards when the page loads; an id
with no card hides the box. Every Explorer task belongs in exactly one box.

The practice readings in Exercise Question 6 and the Lab tab are synthetic (theory ± 1–2
divisions) and labelled as illustrative. Replace them with a real data set when one is available.

## Avatar and slide PDFs

`avatar/` holds the author's avatar: the original sheet (`avatar_sheet.png`), ten cut-out poses as PNG (used by the LaTeX
files) and WebP (embedded in the page by `web/build_web.py`), and a round head badge. The page shows a pose in each tab, the
badge in the header, the footer and every slide footer.

`pdf/s2_slides_online_EN.pdf` and `_BM.pdf` are vector prints of the 21 slides of the page, linked from the slide toolbar.
Regenerate them after changing the slides with `node web/make_slide_pdfs.js <dir>`, where `<dir>/node_modules` contains
`mathjax` 3.2.2 and `@ibm/plex-sans`, `@ibm/plex-serif`, `@ibm/plex-mono` (npm), and poppler's `pdfunite` is installed.
The script prints `index.html` as it stands, so run it after `web/build_web.py` and before `web/add_tutor.py`;
run after the panel is added, it prints Dr RJ's panel beside every slide.

## Bahasa Melayu check

`web/termbase-bm.csv` records the page's language decisions: the technical and app terms that stay in English
(tier 2: *load*, *beam*, *influence line*, *halt*, *Explorer*, …) and the Malay words chosen for the rest (tier 1:
*jisim*, *jambatan*, *halaman*, *skrin penuh*, *pelayar*, *Sebelumnya*, …), with a PRPM link where the word has
been checked. The workflow `.github/workflows/bm-lint-s2.yml` runs bm-l10n on the four page sources in every pull
request that touches them; the report is on the run's Summary page, and a FIX finding fails the check. Edit the
termbase in the browser when a decision changes.

## Copyright

© 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia (Faculty of Civil Engineering). Free to share and adapt for non-commercial teaching and learning.
