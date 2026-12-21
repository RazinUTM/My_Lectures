---
kind: practice
chapter: 1
pages: 15–16
---

Final answers are at the end of the section.

# Practice Problem 1.1 — Collocation for a decreasing load

A bar with $L = 3$ m and $EA = 3.0 \times 10^{4}$ kN is fixed at $x = 0$, free at $x = L$, and carries the axial load $q = 10(1 - x/3)$ kN/m (Figure 1.7(a)). With $u = a_1 + a_2 x + a_3 x^2$ and collocation at $x = L/2$, find the matrix system, $u(L/2)$, $u(L)$ and $N(0)$, and compare them with the exact solution.

::figure 1.7

::: answers
$\left[\begin{smallmatrix} 1 & 0 & 0 \\ 0 & 3.0 \times 10^{4} & 1.8 \times 10^{5} \\ 0 & 0 & 6.0 \times 10^{4} \end{smallmatrix}\right] \{a\} = \{0,\ 0,\ -5\}$; $a_2 = 5.000 \times 10^{-4}$, $a_3 = -8.333 \times 10^{-5}\ \mathrm{m^{-1}}$. $u(L/2) = 5.625 \times 10^{-4}$ m (exact $4.375 \times 10^{-4}$, $+28.6\%$); $u(L) = 7.500 \times 10^{-4}$ m (exact $5.000 \times 10^{-4} = q_0 L^2/6EA$ with $q_0 = 10$ kN/m at the wall, $+50.0\%$); $N(0) = 15.0$ kN, exact. The load is replaced by a uniform 5 kN/m with the same total but its resultant at 1.5 m instead of 1.0 m.
:::

::ask $a_2$ | 5.000e-4 | -
::ask $a_3$ | -8.333e-5 | $\mathrm{m^{-1}}$
::ask $u(L/2)$ | 5.625e-4 | m
::ask $u(L)$ | 7.500e-4 | m
::ask $N(0)$ | 15.0 | kN

# Practice Problem 1.2 — Galerkin for the same bar

Solve Practice Problem 1.1 by the Galerkin method with $u = a_2 x + a_3 x^2$, and compare $u(L/2)$, $u(L)$, $N(0)$ and $N(L)$ with the exact values.

::: answers
$\left[\begin{smallmatrix} 9.0 \times 10^{4} & 2.7 \times 10^{5} \\ 2.7 \times 10^{5} & 1.08 \times 10^{6} \end{smallmatrix}\right] \{a_2,\ a_3\} = \{15.00,\ 22.50\}$; $a_2 = 4.1667 \times 10^{-4}$, $a_3 = -8.3333 \times 10^{-5}$. $u(L/2) = 4.375 \times 10^{-4}$ m and $u(L) = 5.000 \times 10^{-4}$ m, both exact; $N(0) = 12.5$ kN (exact 15, $-16.7\%$); $N(L) = -2.5$ kN against the natural condition $N = 0$.
:::

::ask $u(L/2)$ | 4.375e-4 | m
::ask $u(L)$ | 5.000e-4 | m
::ask $N(0)$ | 12.5 | kN
::ask $N(L)$ | -2.5 | kN

# Practice Problem 1.3 — A one-parameter trial function

A bar with $L = 4$ m and $EA = 1.0 \times 10^{5}$ kN, fixed at $x = 0$, carries $q = 5$ kN/m and $P = 20$ kN at $x = L$. With $u = a\,x$: (a) show that collocation cannot determine $a$; (b) find $a$ by the Galerkin method, and compare $u(L)$, $u(L/2)$ and $N$ with the exact values.

::: answers
(a) $R = EA \cdot 0 + q = 5$ kN/m whatever $a$; the natural row alone gives $a = 2.0 \times 10^{-4}$, $u(L) = 8.000 \times 10^{-4}$ m ($-33.3\%$), ignoring $q$. (b) $EAL\,a = qL^2/2 + PL$: $a = 3.000 \times 10^{-4}$; $u(L) = 1.200 \times 10^{-3}$ m, exact; $u(L/2) = 6.000 \times 10^{-4}$ m (exact $7.000 \times 10^{-4}$, $-14.3\%$); $N = 30.0$ kN, constant, the mean of the exact 40 to 20 kN.
:::

::ask $a$ (Galerkin) | 3.000e-4 | -
::ask $u(L)$ (Galerkin) | 1.200e-3 | m
::ask $u(L/2)$ (Galerkin) | 6.000e-4 | m
::ask $N$ (Galerkin) | 30.0 | kN

# Practice Problem 1.4 — The basic weighted residual method with $w = x$

Repeat Example 1.2 with the domain equation $\int_0^L x\,R\,\mathrm{d}x = 0$ in place of the collocation point, keeping both boundary rows. Find $u(L)$, $u(1)$ and $N(0)$.

::: answers
Third row $[0 \ \ 0 \ \ 8.0 \times 10^{4}]\,\{a\} = -16$: $a_3 = -2.000 \times 10^{-4}\ \mathrm{m^{-1}}$, $a_2 = 1.100 \times 10^{-3}$; $u(L) = 1.400 \times 10^{-3}$ m (exact), $u(1) = 9.000 \times 10^{-4}$ m ($+5.9\%$), $N(0) = 22$ kN ($+22.2\%$): the same as collocation at $2L/3$.
:::

::ask $u(L)$ | 1.400e-3 | m
::ask $u(1)$ | 9.000e-4 | m
::ask $N(0)$ | 22 | kN

# Practice Problem 1.5 — Weak form of one-dimensional heat conduction

A slab $0 < x < L$ conducts heat with $k\,\mathrm{d}^2T/\mathrm{d}x^2 + Q = 0$, in which $T(0) = T_0$ and a flux $\bar{q}$ leaves through $x = L$: $-k\,\mathrm{d}T/\mathrm{d}x\,|_L = \bar{q}$ (Figure 1.7(b)). (a) Derive the weak form and classify the boundary conditions. (b) With one linear element, $L = 0.10$ m, $k = 40$ W/(m K), $Q = 2.0 \times 10^{5}\ \mathrm{W/m^3}$, $\bar{q} = 2000\ \mathrm{W/m^2}$ and $T_0 = 20\,^\circ\mathrm{C}$, find $T(L)$ and the heat flux through $x = 0$, and compare with the exact $T(L/2)$.

::: answers
(a) $\int_0^L kT'w'\,\mathrm{d}x = \int_0^L Qw\,\mathrm{d}x - \bar{q}\,w(L)$ with $w(0) = 0$; $T(0)$ essential, the flux natural. (b) $[k] = 400 \left[\begin{smallmatrix} 1 & -1 \\ -1 & 1 \end{smallmatrix}\right]\ \mathrm{W/(m^2\,K)}$, $\{q\} = \{1.0 \times 10^{4},\ 1.0 \times 10^{4}\}\ \mathrm{W/m^2}$, $\{b\} = \{b_1,\ -2000\}$: $T(L) = 20 + (10\,000 - 2000)/400 = 40.0\,^\circ\mathrm{C}$, exact; $b_1 = -1.80 \times 10^{4}\ \mathrm{W/m^2}$, so 18 $\mathrm{kW/m^2}$ leaves through $x = 0$ (energy: $20\,000 = 18\,000 + 2000$). Exact $T = 20 + 450x - 2500x^2$: $T(L/2) = 36.25\,^\circ\mathrm{C}$ against the element’s 30.0 °C, 6.25 °C low.
:::

::ask $T(L)$ | 40.0 | °C
::ask $b_1$ | -1.80e4 | $\mathrm{W/m^2}$
::ask heat flux leaving through $x = 0$ | 18 | $\mathrm{kW/m^2}$
::ask exact $T(L/2)$ | 36.25 | °C

# Practice Problem 1.6 — Shape functions of the quadratic element

A three-node element has nodes at $x = 0$, $L/2$ and $L$. From $u = a_1 + a_2 x + a_3 x^2$, derive $N_1$, $N_2$, $N_3$, check them, evaluate them at $x = L/4$, and interpolate $u$ at $x = 0.5$ and 1.5 m for $L = 2$ m and the nodal values 0, 0.850 and 1.400 mm of Example 1.4.

::: answers
$N_1 = (1 - x/L)(1 - 2x/L)$, $N_2 = 4(x/L)(1 - x/L)$, $N_3 = (x/L)(2x/L - 1)$; $\delta_{ij}$, $\sum N_i = 1$ and $\sum N_i x_i = x$ hold; at $L/4$: 0.375, 0.750, $-0.125$. $u(0.5) = 0.4625$ mm and $u(1.5) = 1.1625$ mm, the Galerkin solution of Example 1.3.
:::

::ask $N_1(L/4)$ | 0.375 | -
::ask $N_2(L/4)$ | 0.750 | -
::ask $N_3(L/4)$ | -0.125 | -
::ask $u(0.5)$ | 0.4625 | mm
::ask $u(1.5)$ | 1.1625 | mm
