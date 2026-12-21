---
kind: front
title: How to use this book
pages: i–ii
pdfpages: 3–4
---

## How to use this book

This book trains the *calculation*: how a finite element problem is set up and solved by hand, step by step, and how the answer is checked. The theory is in the two MSNM textbooks (*Finite Element Formulations for Statics and Dynamics of Plane Structures* and *Two-Dimensional Finite Element Formulations for Heat, Solids and Fluids*); this book is their companion, not a third textbook. In this draft it accompanies SEAA 4243 Finite Element Method, and its worked examples are of the kind set in the course’s tests and examinations. Every chapter has the same parts.

|:--|:--|
| **What you must know** | The formulas and the procedure of the chapter on one page. Read it first; come back to it while solving. |
| **How this chapter is examined** | The question types, what is given, what is wanted, and the route to the answer. |
| **Worked examples** | Six or seven examination-style problems solved in numbered steps, with every substitution written out so that you can see where each number comes from. Each solution opens with the *physical picture* (what the structure does and what to expect), states the *plan*, and ends with an *Interpretation*: what the result means, what it does not show, and what to check. |
| **Short questions** | The explain-type parts of examination questions, with model answers. |
| **Practice problems** | Problems with final answers only. Do them under time, then compare. |
| **Key takeaways** | The chapter in ten lines. |

## The side column

The notes in the outer column stand next to the step they belong to. They are short on purpose.

- **KEY POINT** — something that must be remembered or understood.
- **SHORTCUT** — a faster or safer way to the same number, or a ten-second check.
- **PITFALL** — a mistake that costs marks every semester.
- **INSIGHT** — the reason behind a result, or its limits. Not needed to pass, needed to understand.
- **HOW TO ANSWER** — what the examiner expects to see for that type of question.
- **OTHER ROUTES** — other correct ways to the same result, from the simplest to the fullest. Any of them is accepted when it is named and its value is stated where it applies.
- **TEXTBOOK** — where the step is derived in the 1D or 2D textbook.

## At the end of the book

Chapter 10 draws Chapters 1–9 together: which results a finite element model gets exactly, how the error of the others falls as the mesh is refined, which checks catch a mistake, and nine mixed problems, one from each chapter, in random order. Appendix A collects the formulas of all ten chapters, in this book’s notation and sign conventions, each with the chapter that explains it. Appendix B lists every worked example and practice problem under the question type it trains, so that one type can be revised across the chapters before an examination.

## The steps

Every hand calculation follows the same order, whatever the element: **units** $\to$ **mesh, nodes, dofs** $\to$ **element properties** $\to$ **element stiffness matrices** $[k]^e$ $\to$ **element load vectors** $\{q\}^e$ and point loads $\to$ **assembly** of $[K]$ and $\{R\}$ with the reactions as unknowns $B_i$ $\to$ **boundary conditions** (strike the rows and columns of the known dofs) $\to$ **solve** the reduced system $\to$ **reactions** $\{B\} = [K]\{D\} - \{R\}$ $\to$ **element forces** $\{b\}^e = [k]^e \{u\}^e - \{q\}^e$, **stresses** $\to$ **checks**. In the worked examples the steps are numbered in this order. In an examination you may merge steps, but never skip the checks.

## Notation and units

The notation is the textbooks’ notation: lower case for the element ($[k]$, $\{u\}$, $\{r\} = \{q\} + \{b\}$) and upper case for the structure ($[K]$, $\{D\}$, $\{R\}$, reactions $\{B\}$). The bar chapter of the 1D textbook writes the global displacements as $U_i$; this book writes $D_i$ throughout, as the later chapters and the examination papers do.

Two unit systems are used, and a solution never mixes them: **kN–m** ($E$ in $\mathrm{kN/m^2}$, $A$ in $\mathrm{m^2}$, displacements in m) and **N–mm** ($E$ in $\mathrm{N/mm^2}$ = MPa, $A$ in $\mathrm{mm^2}$, displacements in mm). The conversions that matter: $1\ \mathrm{GPa} = 10^{9}\ \mathrm{N/m^2} = 10^{6}\ \mathrm{kN/m^2} = 10^{3}\ \mathrm{N/mm^2}$, and $1\ \mathrm{kN/mm^2} = 1\ \mathrm{GPa}$.

Carry at least four significant figures through a calculation and round only the final answers to three. Intermediate values in this book are printed to four significant figures and final answers to three.
