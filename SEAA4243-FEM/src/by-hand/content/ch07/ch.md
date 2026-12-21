---
kind: chapter
chapter: 7
title: Free Vibration of Bars, Beams and Frames
pages: 135–136, 147
---

## Intro

**Textbook:** 1D book, Chapter 5, §5.3, §5.4 and §5.6 (Free Vibration of Bar, of Beam, and of Plane Frame). **Course:** Week 7.

A structure displaced and released vibrates at its natural frequencies, in shapes called modes. In the finite element method each element gains a mass matrix $[m]$, built from the same shape functions as $[k]$, and the natural frequencies become the roots of $\det([K] - \omega^2 [M]) = 0$. The examination asks for element mass matrices, the global $[K]$ and $[M]$, the lowest natural frequency from a $2 \times 2$ determinant, and the mode shapes; the textbook adds bars and frames.

## What you must know

**The physical picture.** A vibrating member stores energy alternately as strain energy, measured by $[k]$, and as kinetic energy, measured by the mass. The stiffer the member and the lighter it is, the faster it vibrates: for any single mode $\omega^2$ is a ratio of stiffness to mass. The equations of motion without load are

$$
\begin{aligned}
\text{bar: } EA\,\frac{\partial^2 u}{\partial x^2} = \rho A\,\frac{\partial^2 u}{\partial t^2}, \qquad \text{beam: } EI\,\frac{\partial^4 w}{\partial x^4} + \rho A\,\frac{\partial^2 w}{\partial t^2} = 0, && \text{(7.1)}
\end{aligned}
$$

in which $\rho A$ is the mass per unit length. In free vibration every point moves harmonically in the same shape, $\{d\}(t) = \boldsymbol{\phi} \sin \omega t$, so that the second time derivative becomes a factor $-\omega^2$.

::: note textbook | 1D book
§5.3 (bar) and §5.4 (beam) derive the equations of motion and the consistent mass matrices; Worked Example 5.1 is Example 7.2 here; §5.6 and Worked Example 5.3 treat a frame. The 2026 revision corrects the density of Worked Example 5.1 to $\rho = 7.85\ \mathrm{t/m^3}$. The 2019 print shows $m_{24} = -13L^2$ in Eq. (5.49); it is $-3L^2$.
:::

**The consistent mass matrices.** The Galerkin method applied to (7.1) gives $([k] - \omega^2 [m])\boldsymbol{\phi} = \mathbf{0}$ with $[m] = \int_0^L \rho A\,\{N\}\{N\}^{\mathsf T}\mathrm{d}x$, built from the same shape functions as $[k]$:

$$
\begin{aligned}
[m]_\text{bar} &= \frac{\rho AL}{6} \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}, \\
[m]_\text{beam} &= \frac{\rho AL}{420} \begin{bmatrix} 156 & 22L & 54 & -13L \\ 22L & 4L^2 & 13L & -3L^2 \\ 54 & 13L & 156 & -22L \\ -13L & -3L^2 & -22L & 4L^2 \end{bmatrix}. && \text{(7.2)}
\end{aligned}
$$

::: note keypoint | checks on $[m]$
The entries in the translation rows and columns add up to the element mass: $(2 + 1 + 1 + 2)/6 = 1$ for the bar, $(156 + 54 + 54 + 156)/420 = 1$ for the beam. $[m]$ is symmetric and every diagonal entry positive.
:::

For a frame member, the local mass matrix places the bar terms (140 and 70, over 420) on the axial dofs and the beam terms on the bending dofs, and $[m] = [T]^{\mathsf T} [m'] [T]$ as for $[k]$ (Chapter 5).

::: note routes | frequencies and modes
(A) expand $\det([K] - \lambda [M]) = 0$ with $\lambda = \omega^2$. (B) the coefficients $a$, $b$, $c$ of Chapter 6, with $[M]$ in place of $[K_G]$. (C) for the mode, either row of $([K] - \lambda [M])\boldsymbol{\Phi} = \mathbf{0}$. Any of them is accepted; give $\omega$ in rad/s, and $f = \omega/2\pi$ in Hz when asked.
:::

**Assembly and the eigenproblem.** $[M]$ is assembled exactly as $[K]$. Striking the rows and columns of the restrained dofs from both leaves

$$
\begin{aligned}
\bigl( [K] - \omega^2 [M] \bigr)\boldsymbol{\Phi} = \mathbf{0}, \qquad \det \bigl( [K] - \omega^2 [M] \bigr) = 0. && \text{(7.3)}
\end{aligned}
$$

For $n$ free dofs there are $n$ natural frequencies $\omega_1 < \omega_2 < \ldots$ (in rad/s), each with its mode $\boldsymbol{\Phi}$, a shape known only as ratios. The cyclic frequency is $f = \omega/2\pi$ (Hz) and the period $T = 1/f$. For two free dofs the determinant is the quadratic $a\lambda^2 + b\lambda + c = 0$ in $\lambda = \omega^2$, with $a$, $b$, $c$ formed from $[K]$ and $[M]$ exactly as in (6.5) with $[M]$ in place of $[K_G]$.

**Accuracy.** The exact frequencies of uniform beams are

$$
\omega = (\beta L)^2 \sqrt{\frac{EI}{\rho AL^4}},
$$

with $\beta L = 1.8751$ and 4.6941 (cantilever), $\pi$ and $2\pi$ (pinned–pinned), 4.7300 and 7.8532 (fixed–fixed), and $\omega = (2n - 1)\pi c/2L$ for a fixed–free bar, $c = \sqrt{E/\rho}$. With consistent mass matrices the finite element frequencies are upper bounds and fall towards the exact values as elements are added; higher modes, which have more half-waves, need more elements.

**Axial load.** A compressive force $P$ softens a member (Chapter 6) and lowers its frequencies: $([K] - P\,[K_G] - \omega^2 [M])\boldsymbol{\Phi} = \mathbf{0}$. The lowest frequency falls to zero at $P_{cr}$ (Example 7.6).

**Units.** $\omega^2$ is stiffness over mass, so the units must be consistent: N, kg, m, s, or kN, tonne (t), m, s. $EI$ in $\mathrm{kN\,m^2}$ with $\rho A$ in kg/m gives $\omega$ wrong by a factor $\sqrt{1000}$.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Element mass matrix | $\rho A$ (or $\rho$, $A$) and $L$; wanted: $[m]$ of each element. | The factor $\rho AL/420$ times the integer pattern. Trap: $L$ inside the pattern ($22L$, $4L^2$). |
| Lowest frequency | A beam, column or bar; wanted: the lowest $\omega$ (or $f$). | $[K]$ and $[M]$, strike, $2 \times 2$, quadratic in $\omega^2$. Trap: inconsistent units. |
| Modes | As above; wanted: the mode shapes. | Ratio from one row; nodes and supports in the sketch. |
| Given matrices | $[k]$ and $[m]$ given numerically. | Assemble at the free joint; $2 \times 2$ or $3 \times 3$. |
| Explain | Consistent mass; why the FE frequency is high; effect of axial load. | Section 7.4. |

::: note howto | the steps for a vibration question
1 units: N–kg or kN–t · 2 nodes, dofs, restrained dofs · 3 $[k]$ and $[m]$ of each element · 4 assemble $[K]$, $[M]$ · 5 strike restrained rows and columns · 6 $\det([K] - \omega^2 [M]) = 0$ in $\lambda = \omega^2$ · 7 roots, $\omega = \sqrt{\lambda}$, $f = \omega/2\pi$ · 8 mode ratios from one row · 9 sketch the modes · 10 compare with an exact value or a bound.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. Free vibration: $([K] - \omega^2 [M])\boldsymbol{\Phi} = \mathbf{0}$, $\det([K] - \omega^2 [M]) = 0$; $\omega$ in rad/s, $f = \omega/2\pi$, $T = 1/f$.
2. Consistent mass: $[m] = \int \rho A\{N\}\{N\}^{\mathsf T}\mathrm{d}x$; bar $\frac{\rho AL}{6} \left[\begin{smallmatrix} 2 & 1 \\ 1 & 2 \end{smallmatrix}\right]$; beam $\frac{\rho AL}{420}$ times the pattern of (7.2), first row $156$, $22L$, $54$, $-13L$.
3. The translation entries of $[m]$ add up to the element mass; $[m]$ is symmetric and not diagonal.
4. Assemble $[M]$ like $[K]$; for frame members $[m] = [T]^{\mathsf T} [m'] [T]$.
5. Units: N–kg–m–s or kN–t–m–s, never kN with kg.
6. A $2 \times 2$ gives a quadratic in $\omega^2$; take the larger root from the formula and the smaller from $\lambda_1 = c/(a\lambda_2)$.
7. Modes are ratios; two modes are orthogonal through $[M]$ and $[K]$.
8. Finite element frequencies are upper bounds; higher modes need more elements, and one element per span with rotations only puts $\omega_1$ some 10–25% high.
9. A $3 \times 3$ with a zero coupling expands by its first row; Newton’s method from $\lambda = 0$ finds the lowest root.
10. Compression lowers $\omega$, tension raises it; $\omega_1^2 \approx \omega_{10}^2 (1 - P/P_{cr})$, and $\omega_1 = 0$ at buckling.
