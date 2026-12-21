---
kind: chapter
chapter: 10
title: Accuracy, Checks and Mixed Problems
pages: 181–183, 195
---

## Intro

**Textbook:** 1D book, Tables 2.3, 3.3 and 5.2 (results with more elements or higher-order elements); 2D book, §3.4, Tables 3.1 and 3.2 (Q4 and Q8 meshes of the cantilever). **Course:** Week 15 (convergence, accuracy and interpretation).

A finite element answer is worth only as much as the judgement of its accuracy that goes with it. This chapter collects what Chapters 1–9 showed about which results are exact and which are approximate, how the error falls as the mesh is refined, and which checks catch a mistake. It closes with nine mixed problems, one from each chapter, in random order, as an examination sets them.

## What you must know

**What the model gets exactly.** The Galerkin solution is the best that the trial functions can do in the sense of strain energy (Chapter 1), so a quantity is exact when the exact solution, or the part of it that the quantity depends on, lies in the trial family. For elements with constant properties and consistent nodal loads, Chapters 1–9 give:

| Model | Exact | Approximate |
|:--|:--|:--|
| Bar and truss, linear elements | nodal displacements; end forces by the nodal-force route; truss member forces with loads at the joints | displacement between the nodes of a loaded element; the strain-route stress, which is the average of the exact stress over the element |
| Beam and frame, Hermite elements | nodal deflections and rotations; $V$ and $M$ at the element ends from $\{b\}^e$ | deflection between nodes of a loaded element; $M$ by the curvature route |
| Buckling and vibration | the mode shape of a uniform bar at the nodes, with equal elements (Example 7.1) | $P_{cr}$ and $\omega$: upper bounds that fall as the mesh is refined; the shape of the first mode early, its value later |
| Heat and plane stress, Q4 | uniform gradients and stresses (the patch test, Examples 8.6 and 9.6); at the nodes, a field that varies in one direction only, on a mesh aligned with it (Example 8.4); the total of the reactions | other fields; a Q4 model in bending is too stiff |

::: note textbook | 1D and 2D books
1D book: Table 2.3 (two linear against two quadratic elements), Table 3.3 (two against four beam elements) and Table 5.2 (frequencies with 2, 4 and 8 elements). 2D book: §3.4, Tables 3.1 and 3.2 (Q4 and Q8 meshes of the cantilever against commercial software).
:::

::: note keypoint | exact at the nodes
In a one-dimensional model the nodes of a finer mesh join the exact set and the old nodal values do not change (Example 10.3). Refinement improves what lies between the nodes: deflections, forces from derivatives, and the eigenvalues.
:::

**Convergence.** When a quantity is not exact, its error falls as a power of the element size $h$: error $\propto h^p$. Halving $h$ divides the error by $2^p$. For the eigenvalues of Hermite (beam) elements $p = 4$, so the error falls about 16 times per halving; for the eigenvalues of linear (bar) elements and for the nodal values of Q4 models of a smooth field $p = 2$, about four times (Figure 10.1). A clamped corner, where the exact stress is singular, lowers the rate: the corner deflection of the cantilever of Example 9.7 improves about three times per halving, $p \approx 1.5$. Eigenvalues approach the exact values from above. The displacements of a Q4 model in bending approach them from below.

::figure 10.1

**Checks.** A check compares the result with something known independently of it.

- *Element:* $[k]$ is symmetric with a positive diagonal; a rigid translation, and for any element in the plane (truss, beam, frame, Q4 in plane stress) a rigid rotation, gives $[k]\{d\} = \mathbf{0}$; the load vector adds up to the total load on the element; the translation entries of $[m]$ add up to its mass.
- *Structure:* the rows of the unrestrained $[K]$ add up to zero in each direction; the reactions balance the loads in force and in moment; a symmetric structure under a symmetric load deflects symmetrically.
- *Physics:* signs and orders of magnitude agree with the physical picture; eigenvalues lie above the exact values, and so above any lower bound that the picture gives (a coarse model may exceed an upper bound from the picture, which shows a coarse mesh, not an error: Examples 6.4 and 6.5); for heat, the heat leaving equals the heat generated plus the heat entering.

A failed check proves an error; a passed check proves nothing about an error that the check cannot see (Example 10.1).

**Estimating the error.** Without an exact solution, two meshes, of size $h$ and $h/2$, and the rate $p$ give an estimate of the converged value (Richardson extrapolation):

$$
\begin{aligned}
Q \approx Q_{h/2} + \frac{Q_{h/2} - Q_h}{2^p - 1}, && \text{(10.1)}
\end{aligned}
$$

in which $Q_h$ and $Q_{h/2}$ are the results of the coarse and the halved mesh. The second term is the estimated error of $Q_{h/2}$, with the sign reversed. A third mesh gives the rate itself, $2^p \approx (Q_h - Q_{h/2})/(Q_{h/2} - Q_{h/4})$. The estimate holds only when both meshes are fine enough for the error to follow the rate (Example 10.5).

::: note shortcut | 16 and 4
Halving the element size divides the error of a Hermite eigenvalue by about 16, and that of a bar frequency or of a Q4 nodal value of a smooth field by about 4. Successive changes that shrink by a factor far from this, either way, mean that the meshes are outside the range of the rate, or that the rate is lower, as at a clamped corner.
:::

**Reporting a result.** State the model and the mesh; for each quantity, its route (the OTHER ROUTES notes of Chapters 2–9) and whether it is exact or approximate; and its error against an exact value or a finer mesh, as a percentage with its sign.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Check a solution | A worked solution or a matrix; wanted: is it right, and where is the error? | Element checks, then load totals, then reactions, then symmetry. Trap: trusting a check that the error cannot fail. |
| Judge the accuracy | A result and an exact value or a finer mesh; wanted: the error and its cause. | Error as a signed percentage; the mechanism; what refinement changes. Trap: “more elements are better” without saying what improves. |
| What more elements change | A coarse model; wanted: which results change. | Nodal values and nodal-force end actions of bars and beams: none; values between nodes, strain- and curvature-route forces, eigenvalues: all. Trap: claiming that the nodal displacements of a bar change. |
| Interpret and report | Computer results; wanted: comments. | Route, exactness, error estimate from two meshes. |
| Any type (mixed problems) | A question of any chapter. | Name the question type first (Appendix B), then follow that chapter’s steps. |

::: note howto | the steps for an accuracy question
1 say what the model represents exactly · 2 name the quantity and its route · 3 compare it with an exact value or a finer mesh, as a signed percentage · 4 name the mechanism of the error · 5 say what refinement changes, and what it does not.
:::

The worked examples below follow these steps where they judge accuracy, and the check list of Section 10.1 where they check a solution.

## Key takeaways

1. A result is exact when the exact solution, or the part it depends on, lies in the trial family.
2. Bars, trusses, beams and frames with consistent loads: nodal values and nodal-force end actions are exact; values between nodes are not.
3. Refinement adds exact points in one dimension and leaves the old ones unchanged; it improves values between nodes, forces by the strain and curvature routes, and eigenvalues.
4. Consistent eigenvalues are upper bounds; the $n$-th mode needs about $n$ times the elements of the first.
5. Error $\propto h^p$: about $\div 16$ per halving for Hermite eigenvalues, $\div 4$ for bar frequencies and Q4 nodal values of smooth fields; less at a clamped corner.
6. Two meshes and the rate estimate the converged value, (10.1); a third confirms the rate.
7. Checks: symmetry, rigid translation and rotation, load and mass totals, reactions, symmetry of the response, lower bounds from the physical picture. Each sees one kind of error.
8. A passed check is not proof; an energy balance holds for every mesh, however coarse.
9. Q4 elements lock in bending: refine along a bending member until the elements are short compared with its depth; refining through the depth alone does not remove the locking.
10. Report every result with its model, route, exactness and a signed error estimate.
