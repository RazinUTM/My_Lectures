# Content format of "FEM by Hand: Worked Solutions"

The page `SEAA4243-FEM/by-hand/index.html` shows the book *Finite Element Method: Solving Problems by Hand, Step by
Step* (Ahmad Razin Zainal Abidin, Yip Bao Fang, Airil Yasreen Mohd Yassin; companion of SEAA 4243) as calculation
sheets. Its content lives in `content/`, one Markdown file per item, in the small fixed vocabulary described here.
`tools/mdparse.mjs` is the parser, `tools/check.mjs` checks one file, `tools/build.mjs` builds the page.
`content/ch02/ex-2-2.md` is the reference example: read it beside this file.

## The one rule: the book, word for word

The content files are a transcription of the book, not a rewriting of it.

- Copy the book's sentences as printed: the same words, the same numbers with the same digits, the same symbols and
  sign conventions, the same order. Do not paraphrase, shorten, "improve", translate or add explanations.
- Never compute a number yourself. Every number in a file is a number printed on the book's page. If you think the
  book has a slip, still transcribe what is printed and report it (see "What to report").
- The only things you add are structural: the front matter, the `::: out` result lines (values already printed in that
  step, restated) and the `::ask` lines (values already printed in that step).
- Line breaks and hyphenation of the printed page are not content: join the lines of a paragraph, undo end-of-line
  hyphens ("con-centrated" → "concentrated"), keep real hyphens and the en dashes of ranges ("elements 1–2").
- Use the page images for the mathematics. The extracted page text (`pNNN.txt`) garbles fractions, matrices, integral
  signs and sub/superscripts; it is reliable for running words and for the digits of numbers. Read both.

## Files

```
content/
  front.md            the book's front matter (how to use the book, the side notes, the steps, notation and units)
  formulas.md         Appendix A, the formula sheet
  types.json          Appendix B, the index of question types (written by hand)
  ch01/ … ch10/
    ch.md             chapter opening, x.1 What you must know, x.2 How this chapter is examined, x.6 Key takeaways
    ex-C-N.md         one worked example of x.3
    sq.md             x.4 Short questions
    pp.md             x.5 Practice problems with their answers
```

Every file starts with a front matter block between two `---` lines (`key: value`, one per line).

## Running text

- Paragraphs are separated by a blank line. `**bold**`, `*italic*` as in the book. Curly quotes and dashes as printed.
- Inline mathematics between `$ … $`, display mathematics between `$$` lines (a `$$` line, the TeX, a `$$` line; or
  `$$ … $$` on one line). TeX is typeset by KaTeX: stay inside what KaTeX supports (`aligned`, `bmatrix`, `Bmatrix`,
  `cases`, `array`, `\underbrace`, `\tfrac`, `\dfrac`, `\text{}`, `\mathrm{}`, `\boldsymbol{}` …; no `\label`,
  `\eqref`, `equation`, `align` environments, no `\hfill`).
- Every symbol of the book is mathematics: write `$D_2$`, `$[K]$`, `$\{D\}$`, `$EA/L$`, `$N_1 = 1 - x/L$`, also inside
  a sentence. A bare number with its unit in a sentence stays text, as printed: "a load of 100 kN", "12.5 kN/m",
  "E = 70 GPa" is `$E = 70$ GPa`.
- Notation of the book: square brackets for matrices `[K]`, `[k]^e`; braces for vectors `\{D\}`, `\{R\}`,
  `\begin{Bmatrix} … \end{Bmatrix}`; element numbers as superscripts as printed; transpose as `^{\mathsf T}` (or the
  macro `\T`); `\times 10^{-6}` for powers of ten; thin space in long numbers as printed (`22\,048`); units upright in
  mathematics: `\ \mathrm{kN/m}`, `\ \mathrm{m^2}`, `\ \mathrm{\mu m}`. Derivatives as the book prints them (`u'`,
  `u''`, `\dfrac{du}{dx}`).
- Equation tags of the book, "(i)", "(3.4)": inside `aligned` as a last column `&& \text{(i)}`.
- Keep a display line narrow enough for a column about 600 px wide (roughly 75 characters of rendered formula). Break
  a long chain of equalities over lines with `aligned`, at the places where the book breaks it or at `=` signs. Never
  drop a term to make it fit. `tools/check.mjs --shots` lists the formulas that are too wide.
- Tables as Markdown pipe tables (`| a | b |`, a `|:--|:-:|--:|` line after the head for a table with a head row;
  start the table with that line when it has no head row). Cells may hold mathematics. An escaped bar inside a cell
  is `\|`.
- Lists: `- item` or `1. item`, as in the book. Sub-headings inside a section: `### Title`.
- Escape a literal `$`, `*`, `_`, `` ` ``, `|`, `#` in text with a backslash when it is not markup.
- Cross-references are linked by the page itself: write them as the book does ("Example 2.2", "Figure 2.3",
  "Practice Problem 3.1", "Section 2.1", "Chapter 4", "Appendix A").

## Blocks

A block opens with `::: name …` on its own line and closes with `:::` on its own line.

| Block | Use |
| --- | --- |
| `::: note <type> \| <title>` | A margin note of the book. `<type>` is one of `keypoint` (KEY POINT), `shortcut` (SHORTCUT), `pitfall` (PITFALL), `insight` (INSIGHT), `howto` (HOW TO ANSWER), `routes` (OTHER ROUTES), `textbook` (TEXTBOOK). `<title>` is the note's bold lead-in phrase, as printed, without its final full stop; the body is the rest of the note. A note without a bold lead-in has no ` \| title` part. |
| `::: answer` | A paragraph the book starts with a bold "Answer." (leave the word "Answer." out: the page adds it). |
| `::: check` | A paragraph the book starts with a bold "Check." (leave the word out), or a step that is only checks. |
| `::: box \| Label.` | Any other boxed or labelled paragraph of the book; the label is optional. |
| `::: out` | Examples only: the Output column of a step. One short result per line. |
| `::: answers` | Practice problems only: the book's printed answer of that problem. |

Directives are single lines:

- `::figure 2.2` shows Figure 2.2 of the book (its drawing and caption) at that place. Put it where the book prints the
  figure, or directly after the paragraph that first cites it. The figures were extracted from the PDF; never describe a
  numbered figure in words instead.
- `::sketch 131 | what the drawing shows` marks a drawing of the book that has **no** figure number (a small diagram
  inside a solution, a sketch in a margin). The number is the PDF page. It is replaced later by the drawing itself.
  Tables, matrices and formulas are never sketches: transcribe them.
- `::figure S107a` (an "S", the PDF page, a letter) is such a drawing after it has been cut out of the book
  (`figs/overrides.json`, shown without a figure number, with its printed caption if it has one). Where a file
  already has this line, the drawing is in place: **leave the line as it is**, never turn it back into `::sketch`
  and never describe the drawing in words beside it. Check only that it stands in the step where the book prints it.
- `::ask label | value | unit` (examples and practice problems) is one value the student can type to be checked.
  `label` is short and may hold mathematics (`$D_2$`, `$\sigma^1$ (strain route)`); `value` is the number as the book
  prints it, in the unit given, written plainly or with `e` (`8.798e-6`, `-44.66`, `0.6875`); `unit` is text or
  mathematics, or `-` for none. An optional fourth field is the tolerance, default 1 %: `| 2%`. A student's value
  within the tolerance, or equal to the book's value at the digits the student typed, counts as correct.

## A worked example: `ex-C-N.md`

```
---
kind: example
chapter: 2
number: 2.2
title: Stepped rod with a traction and a point load, both ends fixed
exam: multi-element bar (textbook Exercise 2.1)
tags: Reduced system 2 × 2 | Units: kN–m
pages: 21–25
summary: Three linear bar elements, a uniform traction on element 1 and a point load at node 3; displacements, stresses by two routes and the two wall reactions.
---
```

- `title`: the example's title as printed (may hold `$…$`). `exam`: the text after "Exam type:" in the grey line under
  the title. `tags`: the other entries of that line, separated by ` | ` (for instance "Reduced system 2 × 2",
  "Units: kN–m"); leave the key out when there are none. `pages`: the **book** page numbers the example covers, as
  printed in the page headers (`21–25`, or `21`). `summary`: one plain sentence of at most 160 characters, no
  mathematics markup, saying what is given and what is found; it is the only sentence you write yourself, and it is
  used on the overview cards and by the search.

Then the sections, each a `## ` heading, in the order of the book:

| Heading | Holds |
| --- | --- |
| `## Problem` | The statement of the problem, with its `::figure`. A note printed beside the statement goes here too. Required, first. |
| `## Plan` | The line or paragraph the book starts with "Plan:" (without the word "Plan:"). Only when the book has one. |
| `## Physical picture` | The paragraph the book starts with "Physical picture." (without those words). |
| `## Step 3 — Title` | One step, numbered and titled as printed ("Step 3 — Section properties"). Steps such as "Step 4a" keep their label. |
| `## Interpretation` | The closing "Interpretation" text. |
| `## Any other title` | A titled part of the solution that is none of the above (for instance "Alternative route"), under the book's title. |

The book's bare "Solution" heading is dropped. If an example has no numbered steps in the book, make its parts
`## Step 1 — <the book's label or sub-question, e.g. "(a) Element stiffness matrix">` in the book's order, and say so
in your report.

Inside a step, in this order: the working exactly as printed (text, display mathematics, tables, `::: answer`,
`::: check`), then the notes that the book prints in the margin beside that step, then the `::ask` lines, then the
`::: out` block.

- **Margin notes** belong to the step they stand beside: the step whose text is at the same height on the page. A note
  that starts beside one step and runs on beside the next belongs to the step where it starts. A note beside the
  problem statement goes into `## Problem`; one beside the Physical picture or the Interpretation goes there.
  TEXTBOOK notes are shown in the Ref. column, the others in the Output column; that is done by the page.
- **`::: out`**: one to four short lines giving what the step produced, with units, in the book's own numbers and
  symbols, e.g. `$D_2 = 8.798 \times 10^{-6}$ m`. A step that produces no value gets a short phrase from the step
  itself ("Reduced system $2 \times 2$", "Unknowns: $D_2$, $D_3$") or no `out` block. No new numbers, no conversions.
- **`::ask`**: for each step in which numbers are computed, one to four values a student should obtain in that step,
  with the book's printed value. Choose the results that later steps depend on and the final answers. Do not ask for
  given data, for values that are zero by a boundary condition, or for more than four per step. Steps of pure
  reasoning or algebra have none. Where a value is printed as `8.798 × 10⁻⁶ m`, ask for it in that unit
  (`8.798e-6 | m`).

## Short questions: `sq.md`

```
---
kind: short
chapter: 2
pages: 36
---

The section's opening paragraph, as printed.

# (a) Why is the assembled $[K]$ singular before the essential boundary conditions are imposed?

$[K]$ maps displacements to forces, and … (the model answer, as printed; several paragraphs, mathematics, a
`::figure` or a list where the book has them)

# (b) …
```

The bold sentence after "(a)" is the question (the `#` line, on one line); the text that follows it is the model
answer. Every question of the section, in order, with its letter.

## Practice problems: `pp.md`

```
---
kind: practice
chapter: 2
pages: 36–39
---

The section's opening paragraph, as printed.

# Practice Problem 2.1 — Steel–brass bar fixed at both ends

The bar in Figure 2.8 consists of … determine the displacement of the interface, the stress in each material and the
two reactions.

::figure 2.8

::: answers
$k_\text{steel} = 200(1200)/600 = 400$ kN/mm, … (the whole printed answer of 2.1 from the "Answers" list)
:::

::ask $D_2$ | 0.200 | mm
::ask $\sigma_\text{steel}$ | 66.7 | MPa
::ask $\sigma_\text{brass}$ | -50.0 | MPa
::ask $B_1$ | -80 | kN
::ask $B_3$ | -40 | kN
```

One `# Practice Problem C.N — Title` per problem, in order, each with exactly one `::: answers` block holding the
whole printed answer of that problem, and two to six `::ask` lines: the final values the problem asks for, taken from
the printed answer, each with a label that tells the student which quantity is meant without giving the value away.
A problem whose answer is purely algebraic or a derivation may have fewer, or none; say so in your report.

## Chapter text: `ch.md`

```
---
kind: chapter
chapter: 2
title: Bar Element
pages: 18–19, 39
---

## Intro
(the chapter's opening: the paragraph(s) and any box before section x.1, as printed)

## What you must know
(section x.1 in full: text, formulas, tables, figures, margin notes as `::: note` where they stand)

## How this chapter is examined
(section x.2 in full)

## Key takeaways
(section x.6 in full; the numbered takeaways as a `1.` list)
```

Exactly these four headings, in this order. Sub-headings of the book inside a section are `### Title`. Margin notes
are written where they stand beside the text, as `::: note` blocks between paragraphs.

## What to report

When you finish a file, report (do not write these into the file):

- **suspect**: places where you believe the book itself has a slip (an arithmetic inconsistency, a wrong sign, a
  mismatch between a figure and the text), with the page and the printed text. Transcribe as printed all the same.
- **unreadable**: anything you could not read with certainty from the page image and the page text, and what you wrote.
- **sketches**: every `::sketch` you placed (PDF page, what it shows).
- **deviations**: anything in the file that is not word for word the book, and why.

## Checking a file

```
NODE_PATH=$(npm root -g) node tools/check.mjs content/ch02/ex-2-2.md --pages <dir with pNNN.txt> --shots <dir>
```

It must print `ok`. Then read every line it prints:

- `ERROR …`: the file does not parse or a formula does not compile; fix it.
- `numbers in the file that these book pages do NOT contain`: each is a typing slip or a number you produced
  yourself; compare with the page and fix, or explain in your report (for instance a number split across lines in
  the page text).
- `decimal numbers on these book pages that the file does not contain`: the list includes other items on the same
  pages; make sure none of them belongs to your item.
- `wide formula …`: break that formula over lines.
- The `shots:` images are the rendered file: look at every one and compare with the page images, formula by formula.

**A question that uses the figure of another one.** Write the statement as the book does ("For the element of
Example 9.2 (Figure 9.3), …") and add nothing. The page shows that figure again under the statement by itself, with a
line that says where it comes from: the figures the statement cites, else the figure of the first example or practice
problem it names. Do not copy a `::figure` line into such a statement: the build counts each figure once, where the
book prints it.
