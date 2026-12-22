---
kind: chapter
chapter: 4
title: Plane Truss
pages: 68–70, 90
---

## Intro

**Textbook:** 1D book, Chapter 4, §4.1–4.2 (Plane Structures: Truss System). **Course:** Week 4, CLO2.

A plane truss is an assembly of bar elements pointing in different directions. Each member is still the bar of Chapter 2; what is new is the bookkeeping: two displacement components at every joint, a transformation from the member’s own axis to the global axes, and a connectivity table that tells where each member’s entries go in the global matrix. In the examination the truss appears as a numbering-and-assembly question (degrees of freedom, nodal force vector, location of $k^e_{ij}$ in $[K]$), as a small truss solved by hand with a $2 \times 2$ or $3 \times 3$ reduced system, and as a “given $\{D\}$” question asking for member forces, reactions and the deflected shape.

## What you must know

::: note textbook | 1D book
§4.2.1 derives $[T]$ and $[k] = [T]^{\mathsf T}[k'][T]$, Eqs. (4.1)–(4.13); §4.2.2 the assembly, Eqs. (4.15)–(4.18); Worked Example 4.1 the whole route. The textbook writes the assembled dofs of a truss as $U_i$; this book keeps $D_i$.
:::

**The model.** The members are straight, joined by frictionless pins, and loaded only at the joints. Each member therefore carries a constant axial force $N$ (tension positive) and no bending. In its own axis $x'$ a member is the two-node bar element,

$$
\begin{aligned}
[k']\{u'\} = \{r'\}, \qquad [k'] = \frac{EA}{L} \begin{bmatrix} 1 & -1 \\ -1 & 1 \end{bmatrix}, && \text{(4.1)}
\end{aligned}
$$

in which $\{u'\} = \{u_1', u_2'\}^{\mathsf T}$ are the displacements of the two ends along the member and primes mark local quantities.

**Transformation.** A joint of a plane truss moves in two directions, so in global axes each member has four dofs, $\{u\} = \{u_1, u_2, u_3, u_4\}^{\mathsf T}$: the $x$ and $y$ displacements of node 1, then of node 2 (Figure 4.1a). Only the component of a joint displacement along the member stretches it (Figure 4.1b):

$$
\begin{aligned}
u_1' = c\,u_1 + s\,u_2, \qquad u_2' = c\,u_3 + s\,u_4; \\
\{u'\} = [T]\{u\}, \qquad [T] = \begin{bmatrix} c & s & 0 & 0 \\ 0 & 0 & c & s \end{bmatrix}, && \text{(4.2)}
\end{aligned}
$$

in which

$$
c = \cos\beta = \frac{x_2 - x_1}{L}, \quad s = \sin\beta = \frac{y_2 - y_1}{L}, \quad L = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2},
$$

and $\beta$ is measured anticlockwise from global $x$ to the member, node 1 towards node 2. The axial force acts along the member, so its global components are $\{r\} = [T]^{\mathsf T}\{r'\}$, and the element stiffness matrix in global axes is

$$
\begin{aligned}
[k] = [T]^{\mathsf T}[k'][T] = \frac{EA}{L} \begin{bmatrix} c^2 & cs & -c^2 & -cs \\ cs & s^2 & -cs & -s^2 \\ -c^2 & -cs & c^2 & cs \\ -cs & -s^2 & cs & s^2 \end{bmatrix}. && \text{(4.3)}
\end{aligned}
$$

::figure 4.1

::: note shortcut | $c$ and $s$ from coordinates
Never compute an angle. $c = \Delta x/L$ and $s = \Delta y/L$ from the node coordinates give the right signs automatically, and only $c^2$, $cs$ and $s^2$ are needed for $[k]$.
:::

**Assembly.** Node $i$ owns the global dofs $D_{2i-1}$ ($x$) and $D_{2i}$ ($y$). Element $e$ from node $i$ to node $j$ has the *connectivity* (dof list) $[2i - 1,\ 2i,\ 2j - 1,\ 2j]$; unless stated otherwise, each element runs from its lower-numbered node to its higher-numbered node. Its entry $k^e_{ab}$ is added to $K_{IJ}$, where $I$ and $J$ are the $a$-th and $b$-th numbers of the list. A truss with $n$ nodes has a $2n \times 2n$ matrix $[K]$. Loads at joints are resolved into $x$ and $y$ components and enter $\{R\}$ directly; an unknown reaction $B_i$ is written at every restrained dof.

::: note keypoint | facts about $[k]$
Symmetric; rows 1 and 3 (and 2 and 4) equal and opposite; a horizontal member ($s = 0$) has entries in the $x$ dofs only, a vertical one ($c = 0$) in the $y$ dofs only; reversing the node order changes the signs of $c$ and $s$ together and leaves $[k]$ unchanged.
:::

**Supports.** A pin restrains both dofs of its joint (two reactions); a roller restrains the dof normal to its rolling surface (one reaction). An unsupported plane truss has three rigid-body motions (two translations and a rotation), so at least three independent restraints are needed before $[K]$ can be inverted.

**Solution and post-processing.** Strike the rows and columns of the restrained dofs, solve the reduced system, and recover the reactions from the struck rows, $\{B\} = [K]\{D\} - \{R\}$. For each member take its four global displacements from $\{D\}$, form $\{u'\} = [T]\{u\}$, and then

$$
\begin{aligned}
N = \frac{EA}{L}\,(u_2' - u_1') = \frac{EA}{L}\,\bigl[ c\,(u_3 - u_1) + s\,(u_4 - u_2) \bigr], && \text{(4.4)}
\end{aligned}
$$

in which $u_2' - u_1'$ is the elongation of the member, and the stress is $\sigma = N/A$. The textbook writes the same result as $\{b'\} = [k']\{u'\}$, so that $b_1' = -N$ and $b_2' = +N$ (the rule of Chapter 2).

::: note routes | member force
(A) elongation route, $N = (EA/L)[c(u_3 - u_1) + s(u_4 - u_2)]$. (B) local end forces, $\{b'\} = [k']\{u'\}$, with $N = b_2' = -b_1'$. (C) equilibrium of a joint with the reactions from the struck rows (method of joints), for a statically determinate truss. With loads at the joints only, all three give the same $N$; any of them is accepted.
:::

**Exactness.** With loads at the joints only, the exact axial displacement in every member is linear, which the bar element represents exactly. The finite element nodal displacements and member forces of a truss are therefore exact with one element per member; no refinement is needed, and subdividing a member is harmful (Short question (e)).

**Units.** kN and m: $E$ in $\mathrm{kN/m^2}$, $A$ in $\mathrm{m^2}$, $EA$ in kN, displacements in m. $E = 200$ GPa and $A = 1000\ \mathrm{mm^2}$ give $EA = (200 \times 10^{6})(1 \times 10^{-3}) = 2.0 \times 10^{5}$ kN.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Transformation | Derive $[T]$ or $[k] = [T]^{\mathsf T}[k'][T]$; evaluate $[k]$ for one member. | Project the joint displacements on the member axis; multiply out. Trap: $\beta$ measured from the wrong end or axis; use $\Delta x/L$, $\Delta y/L$. |
| Numbering and assembly | A truss drawing; wanted: dofs at every node, the nodal force vector, the location of $k^e_{ab}$ in $[K]$, the size of $[K]$. | Connectivity table first, then read the locations from it. Trap: an inclined load not resolved, or the reactions left out of $\{R\}$. |
| Small truss, full solution | $E$, $A$, geometry, one or two loads; wanted: displacements, reactions, member forces. | Reduced system $2 \times 2$ or $3 \times 3$. Trap: assembling all of $[K]$ when only the free rows are needed. |
| Some $[k]^e$ given | Element matrices of some members, the rest to compute; solve and sketch. | Members between two restrained joints do not enter the reduced system. |
| $EA$ constant | Answers in terms of $EA$. | Carry $EA$ as a symbol; forces of a determinate truss do not depend on it. |
| Given $\{D\}$ | The solved displacements; wanted: member forces, stresses, reactions, the deflected shape. | Elongation from (4.4) member by member; equilibrium at each joint. |
| Explain | Why $[K]$ is singular; what a zero-force member is; whether more elements help. | Section 4.4. |

::: note howto | the steps for a truss question
1 units, $EA$ in kN · 2 node coordinates, dofs, connectivity table · 3 for each member $L$, $c$, $s$, $EA/L$ · 4 $[k]^e$ from (4.3) · 5 loads into $\{R\}$ (components), $B_i$ at restrained dofs · 6 assemble (only the free rows if possible) · 7 strike rows/columns · 8 solve · 9 reactions · 10 member forces $N$ and stresses · 11 $\sum F_x = \sum F_y = \sum M = 0$ and joint checks.
:::

Every worked example below follows these steps; its own step numbers group them as the question requires.

## Key takeaways

1. A truss member is the bar element in its own axis. Its four global dofs are the $x$, $y$ displacements of its two joints.
2. $c = \Delta x/L$, $s = \Delta y/L$ from the coordinates; $\{u'\} = [T]\{u\}$ with $[T] = \left[\begin{smallmatrix} c & s & 0 & 0 \\ 0 & 0 & c & s \end{smallmatrix}\right]$; $\{r\} = [T]^{\mathsf T}\{r'\}$; $[k] = [T]^{\mathsf T}[k'][T] = \frac{EA}{L} \begin{bmatrix} c^2 & cs & -c^2 & -cs \\ cs & s^2 & -cs & -s^2 \\ -c^2 & -cs & c^2 & cs \\ -cs & -s^2 & cs & s^2 \end{bmatrix}$.
3. $[k]$ does not depend on which end is node 1. Horizontal and vertical members have only four non-zero entries.
4. Node $i$ owns $D_{2i-1}$, $D_{2i}$; the connectivity table gives each member’s dof list, and $k^e_{ab}$ goes to the row and column of the $a$-th and $b$-th entries of that list.
5. Resolve inclined loads into components; write a reaction $B_i$ at every restrained dof of $\{R\}$.
6. A pin restrains two dofs, a roller one. Three independent restraints and a rigid arrangement of members are needed; otherwise $[K]$ stays singular.
7. Assemble only the rows and columns of the free dofs; members joining two restrained joints contribute nothing.
8. Member force $N = \frac{EA}{L}[c\,\Delta u + s\,\Delta v]$, tension positive; in the textbook’s form $b_1' = -N$, $b_2' = +N$.
9. Truss results are exact with one element per member; do not subdivide members.
10. Finish with equilibrium of the whole truss and of every loaded joint.
