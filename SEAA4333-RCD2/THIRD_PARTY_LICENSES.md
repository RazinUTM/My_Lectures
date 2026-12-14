# Third-party components

What the SEAA 4333 pages use that was written by others, how, and under which licence. Four things in this
list are copied into the repository: the equation glyphs noted under MathJax, three.js, KaTeX, and the QR encoder in `shared/rz-share.js`.

| Component | Used for | How it reaches the page | Licence |
|---|---|---|---|
| MathJax 3.2.2 (`mathjax-full`, npm) | equations rendered to SVG at build time (each Unit's `web/tex2svg.js`) | the SVG output, with glyph outlines from MathJax's TeX font data, is inlined in `index.html`; the package itself stays in `web/node_modules/` (not committed) | Apache License 2.0 |
| IBM Plex Sans, Source Serif 4, JetBrains Mono, Archivo, Atkinson Hyperlegible | page, slide and Lab typefaces | loaded at run time from Google Fonts; system fonts take over offline. The slide PDF embeds subsets, as the licence allows | SIL Open Font License 1.1 |
| Pillow | WebP figures (`web/make_figs.py`), image sizes in the build | build time only | MIT-CMU (HPND) |
| Beautiful Soup 4, lxml | page assembly and the tutor manifest | build time only | MIT; BSD-3-Clause |
| Playwright with Chromium | the slide PDF (`web/make_slides_pdf.py`) and the page checks | build time only | Apache License 2.0; Chromium BSD-3-Clause |
| three.js 0.185.1 (`three`, npm; released 1 July 2026) | the solids of the 3D model in tab 7 of the Column Lab (`labs/column3d.js`): WebGL drawing of the column, beams, footing, bars and links | two build files copied unmodified from the npm package `three-0.185.1.tgz` into `labs/vendor/three-0.185.1/` (`three.module.min.js`, SHA-256 `86bcee248b64f44bcfc23c331ae74619061957d59cab040171dcb6fb5900beb6`; `three.core.min.js`, SHA-256 `05b2609338c76cd65daf74f3ac515bc9a5045e1b3b33edc07d8c9bd55250fa90`), with the package's `LICENSE` beside them; each file keeps its copyright and SPDX header. Loaded by the browser from this site, only when tab 7 is first opened. Only the library's core is used: none of its examples or add-ons (the camera control is the Lab's own) | MIT |
| KaTeX 0.19.1 (`katex`, npm) | the equations of the Calculator view (`shared/calc.js`), typeset in the browser because their numbers are typed by the reader | `dist/katex.min.js`, `dist/katex.min.css` and the 20 `dist/fonts/*.woff2` files copied unmodified from the npm package into `shared/vendor/katex-0.19.1/`, with its `LICENSE`; fetched by a page when its Calculator tab is first opened (Unit 7 only, a trial) | MIT (Khan Academy and other contributors), as the package's `LICENSE` states, fonts included. Checked on 14 Dec 2026: the SIL Open Font License 1.1 entry in Debian's copyright record of KaTeX is for `src/fonts/xbbold.mf`, a font source file that is not among the files copied here; other projects that redistribute `katex.min.js`, `katex.min.css` and `fonts/KaTeX_*` list them under the MIT licence |
| QR Code Generator for JavaScript (qrcode-generator 2.0.4, npm; Kazuhiko Arase) | the QR code of the QR button | `dist/qrcode.js` embedded unmodified in `shared/rz-share.js`, between the markers `==QRCODE-GENERATOR-BEGIN==` and `==END==`, with its copyright header; inlined in the pages or loaded by the Explorers | MIT (Copyright (c) 2009 Kazuhiko Arase). “QR Code” is a registered trademark of DENSO WAVE INCORPORATED |
| jsQR 1.4.0, pngjs 7.0.0 | reading the QR codes back in the test `SEAA4243-FEM/src/tools/functest_share.cjs` | test time only, installed outside the repository; not distributed | Apache-2.0; MIT |
| segno | the QR code on the first slide of each Unit deck (`img/qr_explorer.webp`) | generated once; the image is the output, not the library | BSD-3-Clause |

Own components under the owners' MIT licence, listed for completeness: the course engine (`shared/course.js`,
derived from SEAA 4243), the header and settings buttons (SEAA 3012 Lab S2, rz-settings-buttons), and the guide
panel with the tutor widget (rz-tutor-worker 0.3.0, pinned in each Unit's `web/rz-tutor/`).
