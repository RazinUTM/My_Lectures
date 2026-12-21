---
kind: chapter
chapter: 3
title: Beam Element
pages: 41–43, 67
---

## Intro

**Textbook:** 1D book, Chapter 3 (Galerkin Formulation: Beam Element). **Course:** Week 3, CLO1.

The beam element carries transverse load by bending. It has two degrees of freedom at each node, a deflection and a rotation, cubic (Hermite) shape functions and a $4 \times 4$ stiffness matrix; otherwise the route is the bar route of Chapter 2 unchanged. In the examination the beam appears as a cantilever, a propped cantilever, a continuous beam on three supports, a beam with an overhang, and a beam under a varying distributed load. The questions ask for the equivalent nodal loads of a varying load, the element matrices, the slopes and deflections, the reactions, the bending moment at a support, a sketch of the deflected shape, and the procedure in words.

## What you must know

::: note textbook | 1D book
§3.2 derives the ODE, Eqs. (3.4)–(3.10); §3.3 the Hermite shape functions, Eq. (3.19); §3.5 the element matrices, Eqs. (3.43)–(3.45); §3.6–3.7 assembly and boundary conditions; Worked Example 3.1 the whole route.
:::

**The problem.** A beam carries load normal to its axis. With $w(x)$ the deflection, $\theta = \mathrm{d}w/\mathrm{d}x$ the rotation, $EI$ the flexural rigidity and $q(x)$ the distributed load (force per unit length), all positive upward and rotations positive anticlockwise,

$$
\begin{aligned}
EI\,\frac{\mathrm{d}^4 w}{\mathrm{d}x^4} = q(x), \qquad M = EI\,\frac{\mathrm{d}^2 w}{\mathrm{d}x^2}, \qquad V = \frac{\mathrm{d}M}{\mathrm{d}x} = EI\,\frac{\mathrm{d}^3 w}{\mathrm{d}x^3}, && \text{(3.1)}
\end{aligned}
$$

in which $M$ is the bending moment, positive when the beam sags, and $V$ the shear force (Figure 3.1c). Essential boundary conditions prescribe $w$ or $\theta$: a pin or roller fixes $w$, a fixed end fixes $w$ and $\theta$, a sliding (guided) support fixes $\theta$ only, and a free end fixes nothing. Natural boundary conditions prescribe $V$ or $M$: at a free end both are zero, at a pin $M = 0$, at a sliding support $V = 0$. Point loads and couples act at nodes, not inside $q(x)$.

::: note textbook | sign of $M$
The textbook defines the moment through $EI\,w'' = -M$, Eq. (3.9), so its $M$ is positive when hogging. This book reports $M$ as sagging-positive, $M = EI\,w''$, as in structural analysis. The magnitudes are the same; only the sign is reversed.
:::

**Element, dofs, shape functions.** Inside an element $w(x) = N_1 w_1 + N_2 \theta_1 + N_3 w_2 + N_4 \theta_2 = N_i u_i$, with $x$ measured from node 1, $L$ the element length and $\{u\} = \{w_1, \theta_1, w_2, \theta_2\}^{\mathsf T}$ (Figure 3.1a). Because $w$ and $\theta$ must both be continuous between elements, a node carries two dofs and the element needs four conditions, hence a cubic.

::figure 3.1

| | $N_i(x)$ | $N_i''(x)$ |
|:--|:--|:--|
| $N_1$ | $1 - \dfrac{3x^2}{L^2} + \dfrac{2x^3}{L^3}$ | $-\dfrac{6}{L^2} + \dfrac{12x}{L^3}$ |
| $N_2$ | $x - \dfrac{2x^2}{L} + \dfrac{x^3}{L^2}$ | $-\dfrac{4}{L} + \dfrac{6x}{L^2}$ |
| $N_3$ | $\dfrac{3x^2}{L^2} - \dfrac{2x^3}{L^3}$ | $\dfrac{6}{L^2} - \dfrac{12x}{L^3}$ |
| $N_4$ | $-\dfrac{x^2}{L} + \dfrac{x^3}{L^2}$ | $-\dfrac{2}{L} + \dfrac{6x}{L^2}$ |

::: note keypoint | four tests for the Hermite functions
$N_1$ and $N_3$ are unity at their own node and zero at the other, with zero slope at both; $N_2$ and $N_4$ are zero at both nodes with unit slope at their own node. Also $N_1 + N_3 = 1$ and $N_2 + LN_3 + N_4 = x$: a rigid translation and a rigid rotation are reproduced exactly.
:::

**Element stiffness matrix**, from $k_{ij} = \int_0^L EI\,N_i'' N_j''\,\mathrm{d}x$:

$$
\begin{aligned}
[k] = \frac{EI}{L^3} \begin{bmatrix} 12 & 6L & -12 & 6L \\ 6L & 4L^2 & -6L & 2L^2 \\ -12 & -6L & 12 & -6L \\ 6L & 2L^2 & -6L & 4L^2 \end{bmatrix}. && \text{(3.2)}
\end{aligned}
$$

It is symmetric; rows 1 and 3 are equal and opposite, since a rigid translation produces no force. The four distinct numbers to compute are $12EI/L^3$, $6EI/L^2$, $4EI/L$ and $2EI/L$.

**Equivalent nodal loads**, $q_i = \int_0^L N_i\,q(x)\,\mathrm{d}x$, and the element load vector $\{r\} = \{q\} + \{b\}$, where $b_1$, $b_3$ are nodal forces and $b_2$, $b_4$ nodal couples (point loads, or reactions at a support). A load that acts downward enters with a negative sign.

| Load on the element | $q_1$ | $q_2$ | $q_3$ | $q_4$ |
|:--|:--|:--|:--|:--|
| uniform $q$ | $\dfrac{qL}{2}$ | $\dfrac{qL^2}{12}$ | $\dfrac{qL}{2}$ | $-\dfrac{qL^2}{12}$ |
| linear, $q_i$ (node 1) to $q_j$ (node 2) | $\dfrac{L(7q_i + 3q_j)}{20}$ | $\dfrac{L^2(3q_i + 2q_j)}{60}$ | $\dfrac{L(3q_i + 7q_j)}{20}$ | $-\dfrac{L^2(2q_i + 3q_j)}{60}$ |
| $q = x$ | $\dfrac{3L^2}{20}$ | $\dfrac{L^3}{30}$ | $\dfrac{7L^2}{20}$ | $-\dfrac{L^3}{20}$ |
| $q = x^2$ | $\dfrac{L^3}{15}$ | $\dfrac{L^4}{60}$ | $\dfrac{4L^3}{15}$ | $-\dfrac{L^4}{30}$ |
| $q = x^3$ | $\dfrac{L^4}{28}$ | $\dfrac{L^5}{105}$ | $\dfrac{3L^4}{14}$ | $-\dfrac{L^5}{42}$ |

::: note shortcut | two checks on any beam load vector
$q_1 + q_3$ equals the total load on the element, and $q_2 + Lq_3 + q_4$ equals the moment of the load about node 1, $\int_0^L xq\,\mathrm{d}x$. Both follow from $N_1 + N_3 = 1$ and $N_2 + LN_3 + N_4 = x$. A load vector that fails either check is wrong.
:::

A polynomial load is integrated term by term from the last three rows: for $q = c_0 + c_1 x + c_2 x^2 + c_3 x^3$ each $q_i$ is $c_0$ times the uniform-load entry plus $c_1$, $c_2$, $c_3$ times the entries for $x$, $x^2$, $x^3$. A load given in a global coordinate must first be rewritten in the local $x$ of the element (Example 3.2). A partial load is integrated over the loaded part only (Practice Problem 3.6).

::: note keypoint | reading $V$ and $M$ from $\{b\}^e$
$\{b_1, b_2, b_3, b_4\}$ are the force, couple, force, couple that the nodes exert *on the element*, positive upward and anticlockwise. Hence $V(0^+) = b_1$, $M(0^+) = -b_2$, $V(L^-) = -b_3$, $M(L^-) = +b_4$, with $M$ sagging-positive. Element equilibrium: $b_1 + b_3 + q_1 + q_3 = 0$.
:::

**Assembly, boundary conditions, solution.** Node $i$ owns global dofs $2i - 1$ (deflection) and $2i$ (rotation). Element $e$ joining nodes $i$ and $j$ occupies the rows and columns $2i - 1$, $2i$, $2j - 1$, $2j$ of $[K]$; where two elements share a node their $2 \times 2$ blocks add. Point loads and couples go straight into $\{R\}$ at the node. Write a reaction $B$ in $\{R\}$ at every restrained dof: one force at a pin or roller, a force and a couple at a fixed end. Strike the rows and columns of the known dofs, solve, and recover

$$
\begin{aligned}
\{B\} = [K]\{D\} - \{R\} \ \ \text{(struck rows)}, \qquad \{b\}^e = [k]^e \{u\}^e - \{q\}^e. && \text{(3.3)}
\end{aligned}
$$

::: note routes | moment and shear
(A) nodal-force route: $V$ and $M$ at the element ends from $\{b\}^e$, exact at the nodes. (B) curvature route, $M = EI\,N_i'' u_i$, anywhere in the element: approximate between the nodes, and at the nodes of a loaded element. (C) statics of a free body with the reactions from the struck rows: $V$ and $M$ at any section. Any of them is accepted; name it.
:::

**Bending moment: two routes.** The *nodal-force route* reads $V$ and $M$ at the element ends from $\{b\}^e$, as in the side note; with consistent nodal loads these values are exact, like the nodal displacements (Tong, 1969). The *curvature route* differentiates the interpolation, $M = EI\,w'' = EI\,N_i'' u_i$, and gives a moment that varies linearly along the element; it is exact only where the true moment is linear, that is, where no distributed load acts within the element. Under a distributed load the curvature route is in error even at the nodes (Example 3.3: 7% low at the wall). Report the nodal-force value at supports and nodes.

**Deflected shape.** Between nodes $w(x) = N_i u_i$. A sketch needs only the nodal values: $w$ at the nodes, the sign of $\theta$ (anticlockwise positive means the beam rises to the right), zero slope at a fixed end, and the sign of $M$ (sagging between supports, hogging over an interior support and at a fixed end).

**Units.** Work in kN and m throughout: $E$ in $\mathrm{kN/m^2}$, $I$ in $\mathrm{m^4}$, so that $EI$ is in $\mathrm{kN\,m^2}$, $w$ in m, $\theta$ in rad, forces in kN and moments in kN.m. Convert $I$ first: $1\ \mathrm{mm^4} = 10^{-12}\ \mathrm{m^4}$, $1\ \mathrm{cm^4} = 10^{-8}\ \mathrm{m^4}$.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Derive the shape functions, or $k_{ij}$ | $w = a_1 + a_2 x + a_3 x^2 + a_4 x^3$; find $N_i$; show an entry of $[k]$. | Four nodal conditions, solve for $a_i$, regroup. Trap: forgetting that $\theta = w'$ gives two of the four conditions. |
| Equivalent nodal loads of a varying load | $q(x)$ cubic or quadratic, possibly in a global coordinate; wanted $q_i$ for one element. | Integrate $N_i q$ term by term with the table. Traps: the sign of a downward load; not shifting the origin for the second element. |
| Cantilever or propped cantilever | $EI$, $L$, a uniform load, a tip load; wanted deflection, rotation, reactions, wall moment. | Full route; reduced system $2 \times 2$ or $3 \times 3$. Trap: a wall has two reactions, force *and* couple. |
| Continuous beam on three supports | $EI$, spans, a load on one span, a couple at a support; wanted the slopes and reactions. | Only the rotations are unknown: $3 \times 3$. Trap: the equivalent nodal loads at a support belong to the reaction. |
| Beam with an overhang | Fixed end, roller, free end; wanted $w$ and $\theta$ at the free end, reactions, moment at the roller. | $3 \times 3$ in $\theta_2, w_3, \theta_3$. Trap: cancellation in the elimination; carry five figures. |
| Given $\{D\}$ | The solved displacements; wanted reactions, moments, the deflected shape, a comparison of meshes. | Element level only: $\{b\}^e$, then $V$, $M$ at the nodes; interpolate for the shape. Trap: using the curvature route at a loaded node. |
| Explain | The procedure in words; how to add a point load or couple at a node; why two dofs per node; whether more elements help. | Three to five lines each; Section 3.4. |

::: note howto | the steps for a beam question
1 units ($EI$ in $\mathrm{kN\,m^2}$) · 2 mesh, nodes, two dofs per node · 3 $EI/L^3$ per element · 4 $[k]^e$ · 5 $\{q\}^e$ with signs, point loads · 6 assemble $[K]$, $\{R\}$ with $B$ at every restrained dof · 7 strike rows/columns · 8 solve · 9 reactions · 10 $\{b\}^e$, then $V$ and $M$ at the nodes · 11 $\sum F = 0$, $\sum M = 0$, $M = 0$ at a pin.
:::

The steps in the side note are the ones numbered in every worked example below; they are the bar steps with two dofs per node.

## Key takeaways

1. A beam node has two dofs, $w$ and $\theta = w'$, because the weak form of $EI\,w'''' = q$ needs $w'$ continuous; the element is cubic with the four Hermite functions, and $N_1 + N_3 = 1$, $N_2 + LN_3 + N_4 = x$.
2. $[k] = \frac{EI}{L^3} \begin{bmatrix} 12 & 6L & -12 & 6L \\ 6L & 4L^2 & -6L & 2L^2 \\ -12 & -6L & 12 & -6L \\ 6L & 2L^2 & -6L & 4L^2 \end{bmatrix}$: compute $12EI/L^3$, $6EI/L^2$, $4EI/L$, $2EI/L$ once per element.
3. The equivalent nodal loads $q_i = \int_0^L N_i q\,\mathrm{d}x$ of a uniform load are $\{qL/2,\ qL^2/12,\ qL/2,\ -qL^2/12\}$; a polynomial load uses the power table for $x$, $x^2$, $x^3$, and a load in a global coordinate is first shifted to the element’s own $x$. Downward loads are negative.
4. Two checks on every load vector: $q_1 + q_3$ is the total load, and $q_2 + Lq_3 + q_4$ is the moment of the load about node 1.
5. Node $i$ owns dofs $2i - 1$ and $2i$. Where elements share a node their $2 \times 2$ blocks add. A pin or roller restrains $w$ (one reaction); a fixed end restrains $w$ and $\theta$ (force and couple); a sliding support restrains $\theta$ only (a couple).
6. When all deflections are restrained, as on a continuous beam, only the rotations are unknown and only $4EI/L$ and $2EI/L$ enter the reduced matrix. Carry five figures in a $3 \times 3$ elimination.
7. A point load or couple at a node goes into $\{R\}$ at that node’s dof; nothing else changes. On a restrained dof it changes only the reaction.
8. Read $V$ and $M$ from $\{b\}^e = [k]^e \{u\}^e - \{q\}^e$: $V(0^+) = b_1$, $M(0^+) = -b_2$, $V(L^-) = -b_3$, $M(L^-) = b_4$, sagging-positive. These, like the nodal displacements, are exact. The curvature route $M = EI\,N_i'' u_i$ is approximate under a distributed load.
9. Refinement does not change nodal values that are already exact; it adds nodes where deflections and moments are wanted. Put a node wherever a result is wanted.
10. Finish with $\sum F = 0$, $\sum M = 0$ about a support, $M = 0$ at every pin, and continuity of $M$ at interior nodes from both elements.

**Reference.** Tong, P. (1969). Exact solution of certain problems by finite-element method. *AIAA Journal*, 7(1), 178–180.
