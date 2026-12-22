---
kind: chapter
chapter: 6
title: Buckling of Beams and Columns
pages: 116–118, 134
---

## Intro

**Textbook:** 1D book, Chapter 5, §5.5 (Buckling of Beam). **Course:** Week 6.

A straight member under axial compression carries the load by shortening, until the load is large enough for a bent shape to be in equilibrium as well. That load is the critical (buckling) load. In the finite element method the beam element of Chapter 3 gains a second matrix, the stress (geometric) stiffness matrix $[k_G]$, and the critical loads become the roots of $\det([K] - P\,[K_G]) = 0$. In the examination this appears as the element matrices $[k]$ and $[k_G]$, their assembly, a $2 \times 2$ determinant giving all the critical loads, and a sketch of the buckled shape.

## What you must know

::: note textbook | 1D book
§5.5.1–5.5.3 derive the equation and $[k_G]$ by the Galerkin method; Worked Example 5.2 (Eqs. 5.85–5.89) is Example 6.6 here. The 2019 print writes $([k] + P\,[k_G])\{d\} = \mathbf{0}$; the 2026 revision writes $([k] - P\,[k_G])\{d\} = \mathbf{0}$ with $P$ positive in compression, as this book does.
:::

**The physical picture.** A column carries an axial load $P$ by shortening. If it is bent slightly, by $w(x)$, the load acquires a lever arm and adds the moment $P\,w$ to the bending, so a compressive load weakens the member’s resistance to bending (Figure 6.1). At the critical load $P_{cr}$ the bending stiffness and this loss balance exactly for one shape, and the bent shape is in equilibrium without any lateral load: the column buckles. The governing equation, with $P > 0$ in compression, is

$$
\begin{aligned}
EI\,\frac{\mathrm{d}^4 w}{\mathrm{d}x^4} + P\,\frac{\mathrm{d}^2 w}{\mathrm{d}x^2} = 0. && \text{(6.1)}
\end{aligned}
$$

::figure 6.1

**The element.** With the Hermite functions of Chapter 3, the Galerkin method gives $([k] - P\,[k_G])\{d\} = \mathbf{0}$, in which $[k]$ is the beam stiffness matrix and

$$
\begin{aligned}
[k_G] = \int_0^L \{N'\}\{N'\}^{\mathsf T}\,\mathrm{d}x = \frac{1}{30L} \begin{bmatrix} 36 & 3L & -36 & 3L \\ 3L & 4L^2 & -3L & -L^2 \\ -36 & -3L & 36 & -3L \\ 3L & -L^2 & -3L & 4L^2 \end{bmatrix}, && \text{(6.2)}
\end{aligned}
$$

the stress stiffness (or geometric stiffness) matrix, for the dofs $\{d\} = \{w_1,\ \theta_1,\ w_2,\ \theta_2\}^{\mathsf T}$. It contains no material property: it depends on the geometry only, and the axial force multiplies it. For a column, $w$ is the sideways displacement and $\theta$ the rotation, anticlockwise positive. With $x'$ along the member and $w$ along $y'$, $x'$ turned $90^\circ$ anticlockwise (Chapter 5), positive $w$ points to the left in a column numbered upward, and to the right in one numbered downward, as in Example 6.5.

::: note keypoint | the two matrices
$[k] = \dfrac{EI}{L^3} \left[\begin{smallmatrix} 12 & 6L & -12 & 6L \\ 6L & 4L^2 & -6L & 2L^2 \\ -12 & -6L & 12 & -6L \\ 6L & 2L^2 & -6L & 4L^2 \end{smallmatrix}\right]$ and $[k_G] = \dfrac{1}{30L} \left[\begin{smallmatrix} 36 & 3L & -36 & 3L \\ 3L & 4L^2 & -3L & -L^2 \\ -36 & -3L & 36 & -3L \\ 3L & -L^2 & -3L & 4L^2 \end{smallmatrix}\right]$. Same sign pattern except the $(2, 4)$ entry: $+2L^2$ in $[k]$, $-L^2$ in $[k_G]$.
:::

**Assembly and the eigenproblem.** $[K]$ and $[K_G]$ are assembled exactly as $[K]$ was in Chapter 3, node $i$ owning $D_{2i-1}$ ($w$) and $D_{2i}$ ($\theta$). If the axial force is not the same in every element, each $[k_G]$ is first multiplied by its element’s share of the load (an element carrying $2P$ contributes $2\,[k_G]$). The rows and columns of the restrained dofs are struck from both matrices, leaving

$$
\begin{aligned}
\bigl( [K] - P\,[K_G] \bigr)\{D\} = \mathbf{0}. && \text{(6.3)}
\end{aligned}
$$

This homogeneous system has a non-zero solution only if

$$
\begin{aligned}
\det \bigl( [K] - P\,[K_G] \bigr) = 0. && \text{(6.4)}
\end{aligned}
$$

For $n$ free dofs the determinant is a polynomial of degree $n$ in $P$. Its $n$ roots are the buckling loads; the lowest, $P_{cr}$, is the one that matters. Each root has a buckling mode $\{D\}$, found from (6.3) as a set of ratios: the amplitude of a mode is undetermined.

::: note routes | critical loads and the mode
(A) expand $\det([K] - P\,[K_G]) = 0$ directly. (B) the coefficients $a$, $b$, $c$ of the quadratic below. (C) for the mode, either row of $([K] - P_{cr}\,[K_G])\{D\} = \mathbf{0}$: both give the same ratio. Any of them is accepted when the working is shown.
:::

**The $2 \times 2$ case.** For two free dofs, write $[K] = \left[\begin{smallmatrix} K_{11} & K_{12} \\ K_{12} & K_{22} \end{smallmatrix}\right]$ and $[K_G] = \left[\begin{smallmatrix} G_{11} & G_{12} \\ G_{12} & G_{22} \end{smallmatrix}\right]$. Then (6.4) is the quadratic

$$
\begin{aligned}
aP^2 + bP + c = 0, && \text{(6.5)}
\end{aligned}
$$

in which $a = G_{11}G_{22} - G_{12}^2$, $b = -(K_{11}G_{22} + K_{22}G_{11} - 2K_{12}G_{12})$ and $c = K_{11}K_{22} - K_{12}^2$. The mode follows from the first row: $D_2/D_1 = -(K_{11} - PG_{11})/(K_{12} - PG_{12})$.

::: note shortcut | check the quadratic
$c = \det[K] > 0$ and $a = \det[K_G] > 0$; the product of the roots is $c/a$ and their sum $-b/a$. If $K_{12}$ and $G_{12}$ are both zero (a decoupled system), each diagonal gives $P = K_{ii}/G_{ii}$ directly.
:::

**Accuracy.** The exact (Euler) loads of a uniform column of length $L$ are $P_E = \pi^2 EI/(KL)^2$, with $K = 1$ (pinned–pinned), 2 (fixed–free), 0.699 (fixed–pinned) and 0.5 (fixed–fixed). Finite element buckling loads are never below the exact ones: the cubic shape functions constrain the bending, so the model is too stiff, and $P$ converges from above as elements are added. One element per member gives the first load within 1% only when the element has a translation and a rotation free; when the only free dofs are rotations, one element per span can be 20–50% high (Examples 6.4 and 6.5).

**Units.** $EI$ in $\mathrm{kN\,m^2}$ and $L$ in m give $[k]$ in kN/m, kN and kN.m, $[k_G]$ in 1/m, 1 and m, and $P$ in kN.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Element matrices | $EI$ and the element lengths; wanted: $[k]$ and $[k_G]$ of each element. | Four numbers for $[k]$, four for $[k_G]$. Trap: dropping the factor $1/(30L)$, or the sign of the $(2, 4)$ entry of $[k_G]$. |
| Critical loads | A beam or column with several supports; wanted: all the buckling loads. | Assemble both matrices, strike the restrained dofs, $\det = 0$, solve the quadratic. Trap: striking a rotation that is free. |
| Lowest load and mode | As above; wanted: the most critical load and a sketch of its mode. | Lowest root; mode ratio from one row; sketch with $w = 0$ at the supports and the slopes from the rotations. |
| Given matrices | $[k]$, $[k_G]$ given numerically. | Assemble, apply the boundary conditions, solve. |
| Explain | Derive the eigenproblem; why the determinant; why the FE load is too high. | Section 6.4. |

::: note howto | the steps for a buckling question
1 $EI$, $L$ of each element · 2 nodes, dofs ($w$, $\theta$), restrained dofs · 3 $[k]$ and $[k_G]$ of each element · 4 axial-force factor of each element · 5 assemble $[K]$, $[K_G]$ · 6 strike restrained rows and columns · 7 $\det([K] - P\,[K_G]) = 0$ · 8 all roots; the lowest is $P_{cr}$ · 9 mode ratio from one row · 10 sketch · 11 compare with the Euler load.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. A compressive force $P$ reduces bending stiffness: $([k] - P\,[k_G])\{d\} = \mathbf{0}$, with $P$ positive in compression.
2. $[k_G] = \frac{1}{30L} \left[\begin{smallmatrix} 36 & 3L & -36 & 3L \\ 3L & 4L^2 & -3L & -L^2 \\ -36 & -3L & 36 & -3L \\ 3L & -L^2 & -3L & 4L^2 \end{smallmatrix}\right]$, from $\int N_i' N_j'\,\mathrm{d}x$; it has no $EI$, and its $(2, 4)$ entry is negative.
3. Assemble $[K]$ and $[K_G]$ like $[K]$ in Chapter 3; scale each $[k_G]$ by its element’s share of the axial force.
4. Strike the restrained rows and columns from both matrices; a roller restrains $w$ only, a fixed end $w$ and $\theta$.
5. $\det([K] - P\,[K_G]) = 0$: a $2 \times 2$ gives $aP^2 + bP + c = 0$ with $a = \det[K_G]$, $c = \det[K]$.
6. All roots are buckling loads; the lowest is $P_{cr}$. A decoupled system gives $P = K_{ii}/G_{ii}$ directly.
7. The mode comes from one row as a ratio; sketch it with $w = 0$ at the supports and the slopes from the rotations.
8. Finite element buckling loads are upper bounds and fall towards the exact value as the mesh is refined.
9. One element per span is accurate (about 1%) when a translation and a rotation are free, and 20–50% high when only rotations are free.
10. Check $P_{cr}$ against the Euler loads $\pi^2 EI/(KL)^2$ of the spans involved; use symmetry to halve a determinant.
