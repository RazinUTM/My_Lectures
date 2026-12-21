---
kind: chapter
chapter: 5
title: Plane Frame
pages: 91–93, 115
---

## Intro

**Textbook:** 1D book, Chapter 4, §4.3 (Plane Structures: Frame System). **Course:** Week 5, CLO2.

A plane frame is an assembly of members joined rigidly, so that the joints transmit moment as well as force. Each member is a beam-column element: the bar of Chapter 2 and the beam of Chapter 3 side by side, with three dofs per node. The transformation of Chapter 4 carries it to global axes. In the examination the frame appears as element-level questions (the local $[k']$ and $\{q'\}$ of one member, then its global $[k]$ and $\{r\}$), as bookkeeping (size of $[K]$, where an element matrix goes, the global force vector with inclined loads), as the assembly of a two-element frame, and as a “given $\{D\}$” question asking for deflections, member forces and a sketch of the deflected shape.

## What you must know

::: note textbook | 1D book
§4.3.1 builds the beam-column element, Eqs. (4.42)–(4.44); §4.3.2 the transformation, Eqs. (4.45)–(4.51); Worked Example 4.2 a two-member frame. The textbook calls the local dofs $d_1' \dots d_6'$ and the global ones $d_1 \dots d_6$, as here.
:::

**The element.** A frame member stretches and bends, so each node carries an axial displacement, a transverse displacement and a rotation. In the member’s own axes $x'$ (node 1 towards node 2) and $y'$ ($x'$ turned $90^\circ$ anticlockwise) the dofs are $\{d'\} = \{u_1',\ w_1',\ \theta_1,\ u_2',\ w_2',\ \theta_2\}^{\mathsf T}$, and the local stiffness matrix combines the bar and the beam (Figure 5.1a):

$$
\begin{aligned}
[k'] = \begin{bmatrix}
\frac{EA}{L} & 0 & 0 & -\frac{EA}{L} & 0 & 0 \\[5pt]
0 & \frac{12EI}{L^3} & \frac{6EI}{L^2} & 0 & -\frac{12EI}{L^3} & \frac{6EI}{L^2} \\[5pt]
0 & \frac{6EI}{L^2} & \frac{4EI}{L} & 0 & -\frac{6EI}{L^2} & \frac{2EI}{L} \\[5pt]
-\frac{EA}{L} & 0 & 0 & \frac{EA}{L} & 0 & 0 \\[5pt]
0 & -\frac{12EI}{L^3} & -\frac{6EI}{L^2} & 0 & \frac{12EI}{L^3} & -\frac{6EI}{L^2} \\[5pt]
0 & \frac{6EI}{L^2} & \frac{2EI}{L} & 0 & -\frac{6EI}{L^2} & \frac{4EI}{L}
\end{bmatrix}. && \text{(5.1)}
\end{aligned}
$$

Axial and bending dofs do not couple in local axes: the zeros are the bar and the beam keeping to themselves.

::figure 5.1

**Transformation.** With $c = \Delta x/L$ and $s = \Delta y/L$ as in Chapter 4, the displacements of each node rotate into the member’s axes and the rotation is unchanged:

$$
\begin{aligned}
\{d'\} = [T]\{d\}, \qquad [T] = \begin{bmatrix} \boldsymbol{\lambda} & \mathbf{0} \\ \mathbf{0} & \boldsymbol{\lambda} \end{bmatrix}, \qquad \boldsymbol{\lambda} = \begin{bmatrix} c & s & 0 \\ -s & c & 0 \\ 0 & 0 & 1 \end{bmatrix}, && \text{(5.2)}
\end{aligned}
$$

and, as for the truss, $[k] = [T]^{\mathsf T}[k'][T]$, while a vector of local nodal forces $\{r'\}$ transforms as $\{r\} = [T]^{\mathsf T}\{r'\}$.

::: note shortcut | $[k]$ without multiplying $6 \times 6$ matrices
With $a = EA/L$, $b = 12EI/L^3$, $e = 6EI/L^2$: $k_{11} = c^2 a + s^2 b$, $k_{12} = cs(a - b)$, $k_{13} = -se$, $k_{22} = s^2 a + c^2 b$, $k_{23} = ce$, $k_{33} = 4EI/L$, $k_{36} = 2EI/L$. The other entries follow from the pattern in (5.3).
:::

**The global element matrix.** Multiplying out gives every entry in terms of seven numbers:

$$
\begin{aligned}
[k] = \begin{bmatrix}
k_{11} & k_{12} & k_{13} & -k_{11} & -k_{12} & k_{13} \\[5pt]
k_{12} & k_{22} & k_{23} & -k_{12} & -k_{22} & k_{23} \\[5pt]
k_{13} & k_{23} & \frac{4EI}{L} & -k_{13} & -k_{23} & \frac{2EI}{L} \\[5pt]
-k_{11} & -k_{12} & -k_{13} & k_{11} & k_{12} & -k_{13} \\[5pt]
-k_{12} & -k_{22} & -k_{23} & k_{12} & k_{22} & -k_{23} \\[5pt]
k_{13} & k_{23} & \frac{2EI}{L} & -k_{13} & -k_{23} & \frac{4EI}{L}
\end{bmatrix}, && \text{(5.3)}
\end{aligned}
$$

with $k_{11}$, $k_{12}$, $k_{13}$, $k_{22}$, $k_{23}$ from the side note. Two cases cover most examination frames. A horizontal member drawn left to right has $c = 1$, $s = 0$, and $[k] = [k']$. A vertical member drawn bottom to top has $c = 0$, $s = 1$: then $k_{11} = 12EI/L^3$, $k_{22} = EA/L$, $k_{13} = -6EI/L^2$, $k_{12} = k_{23} = 0$, so the axial terms move to the $y$ dofs and the bending terms to the $x$ dofs.

**Loads.** A uniform load $q$ per unit length acting along $y'$ and a uniform axial load $q_x$ along $x'$ give the local equivalent nodal loads

$$
\begin{aligned}
\{q'\} = \left\{ \frac{q_x L}{2},\ \frac{qL}{2},\ \frac{qL^2}{12},\ \frac{q_x L}{2},\ \frac{qL}{2},\ -\frac{qL^2}{12} \right\}^{\mathsf T}, \qquad \{r\} = [T]^{\mathsf T}\{q'\}. && \text{(5.4)}
\end{aligned}
$$

Point loads at joints are resolved into $x$ and $y$ components; a couple at a joint goes into its $\theta$ dof.

::: note keypoint | reading $N$, $V$ and $M$
From $\{b'\} = [k']\{d'\} - \{q'\}$: $N(0^+) = -b_1'$, $V(0^+) = b_2'$, $M(0^+) = -b_3'$; $N(L^-) = b_4'$, $V(L^-) = -b_5'$, $M(L^-) = b_6'$. $N > 0$ is tension. $M > 0$ puts the right-hand face in tension when looking from node 1 to node 2: the bottom of a beam drawn left to right, the right face of a column drawn upward.
:::

**Assembly and supports.** Node $i$ owns $D_{3i-2}$ ($x$), $D_{3i-1}$ ($y$) and $D_{3i}$ ($\theta$); element $e$ from node $i$ to node $j$ has the dof list $[3i - 2,\ 3i - 1,\ 3i,\ 3j - 2,\ 3j - 1,\ 3j]$, and $[K]$ is $3n \times 3n$. A fixed support restrains all three dofs of its node, a pin the two translations, a roller one translation, and a sliding support one translation and the rotation.

**Solution and post-processing.** Strike the restrained rows and columns, solve, and recover the reactions. For each member, $\{d'\} = [T]\{d\}$ and

$$
\begin{aligned}
\{b'\} = [k']\{d'\} - \{q'\}, && \text{(5.5)}
\end{aligned}
$$

whose entries are the end forces of the member in its own axes (side note). At a rigid joint without an external couple, the end couples of the members meeting there add up to zero. With consistent loads the joint displacements and member end forces are exact; between the joints, $N$, $V$ and $M$ follow from statics of the member.

::: note routes | member end actions
(A) local: $\{b'\} = [k']\{d'\} - \{q'\}$. (B) global, then rotated: $\{b\} = [k]\{d\} - \{r\}$ and $\{b'\} = [T]\{b\}$, the same numbers. (C) statics of the member: once both end moments are known, $V$ follows from its moment equilibrium and $N$ from the axial balance. Any of them is accepted; name it.
:::

**Units.** kN and m: $EA$ in kN, $EI$ in $\mathrm{kN\,m^2}$. $E = 200$ GPa, $A = 0.01\ \mathrm{m^2}$, $I = 1 \times 10^{-4}\ \mathrm{m^4}$ give $EA = 2.0 \times 10^{6}$ kN and $EI = 2.0 \times 10^{4}\ \mathrm{kN\,m^2}$.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| One element, local and global | $E$, $A$, $I$, $L$, a load on one member; wanted: $[k']$, $\{q'\}$, then $[k] = [T]^{\mathsf T}[k'][T]$ and $\{r\} = [T]^{\mathsf T}\{q'\}$. | Five stiffness numbers, then the pattern; $\{q'\}$ in local axes first. Trap: the direction of $y'$ on a column. |
| Bookkeeping | A frame drawing; wanted: size of $[K]$, where $[k]^e$ goes, restrained dofs, the global $\{R\}$. | Three dofs per node; dof list per member. Trap: forgetting the $\theta$ dof, or the equivalent couples of a distributed load. |
| Two-element frame | $[k]^1$, $[k]^2$ numerically, then $[K]$ ($9 \times 9$) with the transformation. | Transform the column, place both, add at the shared node. |
| One free joint | A corner joint between fixed supports; wanted: its three displacements, reactions, moments. | $3 \times 3$ reduced system from the two $3 \times 3$ blocks at the joint. |
| Given $\{D\}$ | The solved displacements; wanted: deflections at points, member end forces, sketch. | Element level: $\{d'\} = [T]\{d\}$, $\{b'\} = [k']\{d'\} - \{q'\}$. Trap: forgetting $-\{q'\}$ on loaded members. |
| Explain | More than two elements? Why rotations are shared at a rigid joint? | Section 5.4. |

::: note howto | the steps for a frame question
1 units, $EA$, $EI$ · 2 nodes, three dofs each, dof lists · 3 per member $L$, $c$, $s$ and $EA/L$, $12EI/L^3$, $6EI/L^2$, $4EI/L$, $2EI/L$ · 4 $[k]^e$ from (5.3) · 5 $\{q'\}$ in local axes, $\{r\} = [T]^{\mathsf T}\{q'\}$, joint loads · 6 assemble · 7 strike rows/columns · 8 solve · 9 $\{d'\}$, $\{b'\}$ per member · 10 reactions · 11 joint and global equilibrium.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. A frame member is the bar and the beam side by side: three dofs per node ($u'$, $w'$, $\theta$), and in local axes the axial and bending terms do not couple.
2. $[T] = \mathrm{diag}(\boldsymbol{\lambda}, \boldsymbol{\lambda})$ with $\boldsymbol{\lambda} = \left[\begin{smallmatrix} c & s & 0 \\ -s & c & 0 \\ 0 & 0 & 1 \end{smallmatrix}\right]$. $[k] = [T]^{\mathsf T}[k'][T]$ is built from $k_{11} = c^2 a + s^2 b$, $k_{12} = cs(a - b)$, $k_{13} = -se$, $k_{22} = s^2 a + c^2 b$, $k_{23} = ce$, $4EI/L$ and $2EI/L$.
3. A horizontal member drawn left to right has $[k] = [k']$. A vertical member drawn upward moves $EA/L$ to the $y$ dofs and $12EI/L^3$ to the $x$ dofs, with $k_{13} = -6EI/L^2$.
4. $y'$ is $x'$ turned $90^\circ$ anticlockwise: on a column drawn upward it points in $-x$, so a wind load in $+x$ is negative in local axes.
5. A distributed load gives equivalent forces *and couples* ($\pm qL^2/12$): work out $\{q'\}$ in local axes, then $\{r\} = [T]^{\mathsf T}\{q'\}$. A joint couple goes into the $\theta$ entry, anticlockwise positive.
6. Node $i$ owns $D_{3i-2}$, $D_{3i-1}$, $D_{3i}$. A fixed support restrains three dofs, a pin two, a roller one, and a sliding support one translation and the rotation.
7. With one free joint, only the $3 \times 3$ blocks of the members at that joint are needed; eliminate first whichever unknown has the sparsest row.
8. $\{d'\} = [T]\{d\}$ and $\{b'\} = [k']\{d'\} - \{q'\}$; $N(0^+) = -b_1'$, $V(0^+) = b_2'$, $M(0^+) = -b_3'$, $M(L^-) = b_6'$. Draw $M$ on the tension side.
9. Check every solution: the end couples at a joint add up to the applied couple, and the reactions satisfy $\sum F_x = \sum F_y = \sum M = 0$.
10. Joint values are exact with one element per member; between the joints, use statics or add nodes. Unlike a truss member, a frame member may be subdivided.
