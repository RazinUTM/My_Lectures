---
kind: practice
chapter: 9
pages: 179–180
---

Final answers are at the end of the section.

# Practice Problem 9.1 — Plane stress and plane strain

For $E = 30 \times 10^{6}\ \mathrm{kN/m^2}$ and $\nu = 0.2$, calculate $[E]$ for plane stress and for plane strain, and compare their entries.

::: answers
Plane stress: $\begin{bmatrix} 31.25 & 6.25 & 0 \\ 6.25 & 31.25 & 0 \\ 0 & 0 & 12.5 \end{bmatrix} \times 10^{6}$; plane strain: $\begin{bmatrix} 33.33 & 8.33 & 0 \\ 8.33 & 33.33 & 0 \\ 0 & 0 & 12.5 \end{bmatrix} \times 10^{6}\ \mathrm{kN/m^2}$. The shear entry, $G$, is the same; plane strain is stiffer in the normal entries.
:::

::ask entry $(1, 1)$ of $[E]$, plane stress | 31.25e6 | $\mathrm{kN/m^2}$
::ask entry $(1, 2)$ of $[E]$, plane stress | 6.25e6 | $\mathrm{kN/m^2}$
::ask entry $(1, 1)$ of $[E]$, plane strain | 33.33e6 | $\mathrm{kN/m^2}$
::ask entry $(1, 2)$ of $[E]$, plane strain | 8.33e6 | $\mathrm{kN/m^2}$
::ask entry $(3, 3)$ of $[E]$, both cases | 12.5e6 | $\mathrm{kN/m^2}$

# Practice Problem 9.2 — A rectangular element

Calculate $s_1$, $s_2$, $s_3$, $s_5$, $s_7$, $s_9$ and $s_{12}$ for a Q4 element with $a = 0.4$ m, $b = 0.2$ m, $E = 200 \times 10^{6}\ \mathrm{kN/m^2}$, $\nu = 0.3$ and $t = 0.01$ m, and check the $u$ entries of row 1.

::: answers
$s_1 = 0.87912 \times 10^{6}$, $s_2 = 0.35714 \times 10^{6}$, $s_3 = -0.10989 \times 10^{6}$, $s_5 = -0.43956 \times 10^{6}$, $s_7 = -0.32967 \times 10^{6}$, $s_9 = 1.59341 \times 10^{6}$, $s_{12} = -1.40110 \times 10^{6}$ kN/m; $0.87912 - 0.10989 - 0.43956 - 0.32967 = 0$.
:::

::ask $s_1$ | 0.87912e6 | kN/m
::ask $s_2$ | 0.35714e6 | kN/m
::ask $s_3$ | -0.10989e6 | kN/m
::ask $s_5$ | -0.43956e6 | kN/m
::ask $s_9$ | 1.59341e6 | kN/m
::ask $s_{12}$ | -1.40110e6 | kN/m

# Practice Problem 9.3 — Linearly varying edge load

A side 0.4 m long carries a load in $y$ that varies linearly from $-30$ kN/m at its first node to $-10$ kN/m at its second. Find the two nodal loads and check their total.

::: answers
$0.4(2(-30) - 10)/6 = -4.67$ kN and $0.4(-30 - 2(10))/6 = -3.33$ kN; total $-8.0$ kN $= -20 \times 0.4$.
:::

::ask nodal load at the first node | -4.67 | kN
::ask nodal load at the second node | -3.33 | kN
::ask total of the two nodal loads | -8.0 | kN

# Practice Problem 9.4 — More global entries

For the structure and element matrix of Example 9.4, find $K_{10,10}$, $K_{7,9}$, $K_{3,9}$, $K_{20,19}$ and $K_{2,9}$.

::: answers
$K_{10,10} = 3(2.44) = 7.32$ (node 5 in elements 1, 3, 4); $K_{7,9} = k^1_{7,5} + k^3_{1,3} = -2.88$; $K_{3,9} = k^1_{3,5} = 0.22$; $K_{20,19} = k^4_{6,5} = 0.83$; $K_{2,9} = k^1_{2,5} = -0.83$.
:::

::ask $K_{10,10}$ | 7.32 | -
::ask $K_{7,9}$ | -2.88 | -
::ask $K_{3,9}$ | 0.22 | -
::ask $K_{20,19}$ | 0.83 | -
::ask $K_{2,9}$ | -0.83 | -

# Practice Problem 9.5 — A rigid rotation

The element of Example 9.1 rotates rigidly by $\theta = 10^{-4}$ rad about node 1. Write $\{d\}$ and show that the strains, and so the stresses, are zero.

::: answers
$u = -\theta y$, $v = \theta x$: $\{d\} = \{0,\ 0,\ 0,\ 0.6,\ -0.4,\ 0.6,\ -0.4,\ 0\}^{\mathsf T} \times 10^{-4}$ m; $\epsilon_{xx} = \epsilon_{yy} = 0$ and $\epsilon_{xy} = -\theta + \theta = 0$ everywhere.
:::

::ask fourth entry of $\{d\}$ | 0.6e-4 | m
::ask fifth entry of $\{d\}$ | -0.4e-4 | m

# Practice Problem 9.6 — One element under an end shear

The plate of Example 9.6, clamped on its left side, carries 10 kN downwards on its right side, shared by nodes 2 and 3 (Figure 9.8). Using antisymmetry, $u_3 = -u_2$ and $v_3 = v_2$, find the deflection of the right side, and compare it with the mean deflection of the right side from a fine mesh, $3.52 \times 10^{-5}$ m.

::figure 9.8

::: answers
Rows $u_2$, $v_2$: $0.87912 \times 10^{6} u_2 - 0.38462 \times 10^{6} v_2 = 0$ and $-0.38462 \times 10^{6} u_2 + 0.38462 \times 10^{6} v_2 = -5$; $u_2 = -u_3 = -1.011 \times 10^{-5}$ m, $v_2 = v_3 = -2.311 \times 10^{-5}$ m, 66% of the fine-mesh mean (Timoshenko beam theory, with $\kappa = 5/6$, gives $3.56 \times 10^{-5}$ m).
:::

::ask $u_2$ | -1.011e-5 | m
::ask $v_2 = v_3$ | -2.311e-5 | m
::ask deflection as a share of the fine-mesh mean | 66 | %
