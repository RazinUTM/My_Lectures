---
kind: practice
chapter: 10
pages: 193–195
---

Nine problems, one from each of Chapters 1–9, in random order, as an examination sets them. Name the question type first (Appendix B), then solve. Each answer, at the end of the section, gives its chapter.

# Practice Problem 10.1 — Two members and one free joint

The members AC and BC of Figure 10.5a ($EA = 1.5 \times 10^{5}$ kN) are pinned at A$(0, 0)$ and B$(4, 0)$ m and meet at C$(4, 3)$ m, which carries 30 kN in $+x$. Find the displacements of C and the member forces, and check the joint.

::figure 10.5

::: answers
(Chapter 4) $[K] = \left[\begin{smallmatrix} 19\,200 & 14\,400 \\ 14\,400 & 60\,800 \end{smallmatrix}\right]$ kN/m; $u_C = 1.90 \times 10^{-3}$ m, $v_C = -4.5 \times 10^{-4}$ m; $N_{AC} = 37.5$ kN (tension), $N_{BC} = -22.5$ kN (compression). Joint C: $37.5(-0.8,\ -0.6) + 22.5(0,\ 1) + (30,\ 0) = (0,\ 0)$.
:::

::ask $u_C$ | 1.90e-3 | m
::ask $v_C$ | -4.5e-4 | m
::ask $N_{AC}$ | 37.5 | kN
::ask $N_{BC}$ | -22.5 | kN

# Practice Problem 10.2 — A short aluminium bar

An aluminium bar 1.5 m long ($E = 70$ GPa, $\rho = 2700\ \mathrm{kg/m^3}$) is fixed at one end and free at the other. With one element and the consistent mass matrix, find its lowest natural frequency in rad/s and Hz, and compare it with the exact $\pi c/2L$.

::: answers
(Chapter 7) $c = \sqrt{E/\rho} = 5092$ m/s; $\omega = \sqrt{3}\,c/L = 5879$ rad/s (936 Hz); exact 5332 rad/s, so 10.3% high.
:::

::ask $c$ | 5092 | m/s
::ask $\omega$ with one element | 5879 | rad/s
::ask frequency with one element | 936 | Hz
::ask exact $\omega$ | 5332 | rad/s
::ask error of $\omega$ | 10.3 | %

# Practice Problem 10.3 — A load between two walls

The bar of Figure 10.5b is fixed at both ends: a segment 0.4 m long with $EA = 2.0 \times 10^{5}$ kN, then a segment 0.6 m long with $EA = 1.5 \times 10^{5}$ kN, with 50 kN in $+x$ at the junction. Find the displacement of the junction, the axial forces and the reactions.

::: answers
(Chapter 2) $k_1 = 5.0 \times 10^{5}$, $k_2 = 2.5 \times 10^{5}$ kN/m; $D = 50/7.5 \times 10^{5} = 6.67 \times 10^{-5}$ m; $N_1 = 33.3$ kN (tension), $N_2 = -16.7$ kN (compression); reactions $-33.3$ kN at the left wall and $-16.7$ kN at the right.
:::

::ask $D$ | 6.67e-5 | m
::ask $N_1$ | 33.3 | kN
::ask $N_2$ | -16.7 | kN
::ask reaction at the left wall | -33.3 | kN
::ask reaction at the right wall | -16.7 | kN

# Practice Problem 10.4 — Stresses at the centre

A Q4 element 0.4 m long in $x$ and 0.2 m deep in $y$ ($E = 200 \times 10^{6}\ \mathrm{kN/m^2}$, $\nu = 0.25$, plane stress) has $\{d\} = \{0,\ 0,\ 2,\ 1,\ 3,\ 1,\ 0,\ 0\}^{\mathsf T} \times 10^{-5}$ m, nodes numbered anticlockwise from the lower left. Find the strains and stresses at its centre.

::: answers
(Chapter 9) $\{\epsilon\} = \{6.25,\ 0,\ 5.00\} \times 10^{-5}$; $\{\sigma\} = \{13\,333,\ 3333,\ 4000\}\ \mathrm{kN/m^2}$.
:::

::ask first entry of $\{\epsilon\}$ | 6.25e-5 | -
::ask third entry of $\{\epsilon\}$ | 5.00e-5 | -
::ask first entry of $\{\sigma\}$ | 13333 | $\mathrm{kN/m^2}$
::ask second entry of $\{\sigma\}$ | 3333 | $\mathrm{kN/m^2}$
::ask third entry of $\{\sigma\}$ | 4000 | $\mathrm{kN/m^2}$

# Practice Problem 10.5 — A tip load and a tip couple

The cantilever of Figure 10.5c ($L = 3$ m, $EI = 3.0 \times 10^{4}\ \mathrm{kN\,m^2}$) carries 12 kN downward and an anticlockwise couple of 18 kN.m at its tip. With one element, find the tip deflection and rotation and the reactions at the wall.

::: answers
(Chapter 3) $\tfrac{EI}{L^3} \left[\begin{smallmatrix} 12 & -18 \\ -18 & 36 \end{smallmatrix}\right] \begin{Bmatrix} w \\ \theta \end{Bmatrix} = \begin{Bmatrix} -12 \\ 18 \end{Bmatrix}$: $w = -0.90$ mm, $\theta = 0$ (the rotations of the load and the couple cancel); $\{b\} = \{12,\ 18,\ -12,\ 18\}$: the wall reactions are $b_1 = 12$ kN upward and $b_2 = 18$ kN.m anticlockwise, so $M(0) = -b_2 = -18$ kN.m (hogging). Exact, as one element must be.
:::

::ask tip deflection $w$ | -0.90 | mm
::ask tip rotation $\theta$ | 0 | rad
::ask $b_1$ | 12 | kN
::ask $b_2$ | 18 | kN.m
::ask $M(0)$ | -18 | kN.m

# Practice Problem 10.6 — A one-parameter Galerkin solution

A bar ($L = 2$ m, $EA = 1.0 \times 10^{5}$ kN) fixed at $x = 0$ and free at $x = L$ carries $q = q_0 x/L$ with $q_0 = 30$ kN/m. With the trial function $u = ax$ and the Galerkin method, find $a$, $u(L)$ and the axial force, and compare them with the exact solution.

::: answers
(Chapter 1) $aEAL = q_0 L^2/3$: $a = 2.0 \times 10^{-4}$, $u(L) = 0.40$ mm, exact; $N = EAa = 20$ kN, constant, the average of the exact $N = q_0(L^2 - x^2)/2L$, which falls from 30 to 0 kN.
:::

::ask $a$ | 2.0e-4 | -
::ask $u(L)$ | 0.40 | mm
::ask $N$ | 20 | kN

# Practice Problem 10.7 — One heat element

The square element of Figure 10.5d (0.4 m by 0.4 m, $k = 50$ W/(m K), $t = 0.02$ m) generates $Q = 10^{4}\ \mathrm{W/m^3}$; its left side is held at 80 °C and its other sides are insulated. Find $T_2$ and $T_3$ and the heat that leaves through the left side, and compare $T_2$ with the exact one-dimensional solution.

::: answers
(Chapter 8) With $T_2 = T_3$ by symmetry, row 2: $kt\left[\tfrac{1}{2} T_2 - \tfrac{1}{2}(80)\right] = tQab/4$, so $T_2 = T_3 = 96$ °C; exact $80 + QL^2/2k = 96$ °C. Heat out: 16 W at each of nodes 1 and 4, 32 W $= Q \times$ volume.
:::

::ask $T_2 = T_3$ | 96 | °C
::ask heat out at each of nodes 1 and 4 | 16 | W
::ask total heat out through the left side | 32 | W

# Practice Problem 10.8 — A cantilever column

A column 3 m high with $EI = 4500\ \mathrm{kN\,m^2}$ is fixed at its base and free at its top. With one element, find the critical load and the mode, and compare with the exact $\pi^2 EI/4L^2$.

::: answers
(Chapter 6) $0.15P^2 - 2600P + 3.0 \times 10^{6} = 0$: $P_{cr} = 1243$ kN, against the exact 1234 kN ($+0.75\%$); mode $\theta_2/w_2 = 0.523\ \mathrm{m^{-1}}$.
:::

::ask $P_{cr}$ with one element | 1243 | kN
::ask exact $P_{cr}$ | 1234 | kN
::ask error of $P_{cr}$ | 0.75 | %
::ask mode $\theta_2/w_2$ | 0.523 | $\mathrm{m^{-1}}$

# Practice Problem 10.9 — An inclined frame member

A frame member runs from $(0, 0)$ to $(3, 4)$ m with $EA = 2.0 \times 10^{6}$ kN and $EI = 4.0 \times 10^{4}\ \mathrm{kN\,m^2}$. Find $k_{11}$, $k_{12}$, $k_{13}$, $k_{22}$, $k_{23}$, $k_{33}$ and $k_{36}$ of its global stiffness matrix, and $\{r\}$ for a uniform load of 10 kN/m at right angles to it, pressing on its upper side.

::: answers
(Chapter 5) $a = 4.0 \times 10^{5}$, $b = 3840$, $e = 9600$: $k_{11} = 146\,458$, $k_{12} = 190\,157$, $k_{22} = 257\,382$ kN/m, $k_{13} = -7680$, $k_{23} = 5760$ kN, $k_{33} = 32\,000$, $k_{36} = 16\,000$ kN.m; $\{q'\} = \{0,\ -25,\ -20.83,\ 0,\ -25,\ 20.83\}$, $\{r\} = \{20,\ -15,\ -20.83,\ 20,\ -15,\ 20.83\}^{\mathsf T}$ (kN, kN.m).
:::

::ask $k_{11}$ | 146458 | kN/m
::ask $k_{12}$ | 190157 | kN/m
::ask $k_{22}$ | 257382 | kN/m
::ask $k_{13}$ | -7680 | kN
::ask $k_{33}$ | 32000 | kN.m
::ask first entry of $\{r\}$ | 20 | kN
