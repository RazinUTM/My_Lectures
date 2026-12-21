---
kind: practice
chapter: 6
pages: 132–134
---

Final answers are at the end of the section. Work in kN and m.

# Practice Problem 6.1 — Element matrices

Calculate $[k]$ and $[k_G]$ for a beam element of length 2.5 m with $EI = 2.4\ \mathrm{kN\,m^2}$.

::: answers
$12EI/L^3 = 1.8432$, $6EI/L^2 = 2.304$, $4EI/L = 3.84$, $2EI/L = 1.92$; and

$$
[k_G] = \frac{1}{75} \begin{bmatrix} 36 & 7.5 & -36 & 7.5 \\ 7.5 & 25 & -7.5 & -6.25 \\ -36 & -7.5 & 36 & -7.5 \\ 7.5 & -6.25 & -7.5 & 25 \end{bmatrix},
$$

that is 0.48, 0.1, 0.3333, $-0.0833$ in the pattern of (6.2).
:::

::ask $12EI/L^3$ | 1.8432 | kN/m
::ask $4EI/L$ | 3.84 | kN.m
::ask entry $(1, 1)$ of $[k_G]$ | 0.48 | $\mathrm{m^{-1}}$
::ask entry $(2, 2)$ of $[k_G]$ | 0.3333 | m
::ask entry $(2, 4)$ of $[k_G]$ | -0.0833 | m

# Practice Problem 6.2 — Pinned–pinned column, one element

For the column of Figure 6.8a modelled with one element, find both buckling loads in terms of $EI/L^2$ and their modes, and compare with $\pi^2 EI/L^2$ and $4\pi^2 EI/L^2$.

::figure 6.8

::: answers
Free $\theta_1$, $\theta_2$:

$$
[K] = \frac{EI}{L} \begin{bmatrix} 4 & 2 \\ 2 & 4 \end{bmatrix}, \qquad [K_G] = \frac{L}{30} \begin{bmatrix} 4 & -1 \\ -1 & 4 \end{bmatrix}.
$$

$\theta_2 = -\theta_1$ (symmetric): $P = 12EI/L^2$ ($\pi^2 = 9.87$, $+21.6\%$); $\theta_2 = \theta_1$ (antisymmetric): $P = 60EI/L^2$ ($4\pi^2 = 39.5$, $+52\%$).
:::

::ask lower buckling load, symmetric mode | 12 | $EI/L^2$
::ask higher buckling load, antisymmetric mode | 60 | $EI/L^2$
::ask error of the lower load against $\pi^2 EI/L^2$ | 21.6 | %
::ask error of the higher load against $4\pi^2 EI/L^2$ | 52 | %

# Practice Problem 6.3 — Fixed–pinned column

For the column of Figure 6.8b, find $P_{cr}$ with one element, compare it with the exact $20.19EI/L^2$, and explain the size of the error.

::: answers
Only $\theta_2$ is free: $P = (4EI/L)/(4L/30) = 30EI/L^2$, 49% above $20.19EI/L^2$. The single cubic has its largest curvature at the pin, where the exact moment is zero, so it is far too stiff; two elements give $20.71EI/L^2$ ($+2.6\%$).
:::

::ask $P_{cr}$ with one element | 30 | $EI/L^2$
::ask error above the exact $20.19EI/L^2$ | 49 | %

# Practice Problem 6.4 — Beam on three supports with equal spans

Repeat Example 6.4 for the beam of Figure 6.9 (spans 2 m and 2 m, $EI = 90\ \mathrm{kN\,m^2}$): all critical loads and the first mode.

::figure 6.9

::: answers
Free $\theta_B$, $\theta_C$: $[K] = \left[\begin{smallmatrix} 360 & 90 \\ 90 & 180 \end{smallmatrix}\right]$, $[K_G] = \left[\begin{smallmatrix} 0.5333 & -0.0667 \\ -0.0667 & 0.2667 \end{smallmatrix}\right]$; $0.13778P^2 - 204P + 56\,700 = 0$: $P_1 = 370.8$ kN, $P_2 = 1110$ kN; modes $\theta_C/\theta_B = -\sqrt{2}$ and $+\sqrt{2}$. (Exact first load 287.5 kN: one element per span is 29% high.)
:::

::ask $P_1$ | 370.8 | kN
::ask $P_2$ | 1110 | kN

# Practice Problem 6.5 — Column with equal spans

Repeat Example 6.5 for the column of Figure 6.10 (spans 2 m and 2 m, $EI = 2.4\ \mathrm{kN\,m^2}$): the reduced matrices, $P_{cr}$ and the first mode.

::figure 6.10

::: answers
Free $\theta_C$, $\theta_B$: $[K] = \left[\begin{smallmatrix} 4.8 & 2.4 \\ 2.4 & 9.6 \end{smallmatrix}\right]$, $[K_G] = \left[\begin{smallmatrix} 0.2667 & -0.0667 \\ -0.0667 & 0.5333 \end{smallmatrix}\right]$; $0.13778P^2 - 5.44P + 40.32 = 0$: $P_{cr} = 9.89$ kN ($P_2 = 29.6$ kN); $\theta_B/\theta_C = -0.707$. (Exact 7.67 kN: 29% high.)
:::

::ask $P_{cr}$ | 9.89 | kN
::ask $P_2$ | 29.6 | kN
::ask first mode, $\theta_B/\theta_C$ | -0.707 | -

# Practice Problem 6.6 — Stepped column fixed at both ends

The column of Figure 6.11 is fixed at A and C (C free to move vertically) and changes section at B. With one element per segment, find both buckling loads and the first mode.

::figure 6.11

::: answers
Free $w_B$, $\theta_B$: $[K] = \left[\begin{smallmatrix} 47\,778 & 3333 \\ 3333 & 93\,333 \end{smallmatrix}\right]$, $[K_G] = \left[\begin{smallmatrix} 1.0 & 0 \\ 0 & 0.6667 \end{smallmatrix}\right]$; $0.6667P^2 - 125\,185P + 4.448 \times 10^{9} = 0$: $P_1 = 47\,600$ kN, $P_2 = 140\,200$ kN; first mode almost pure sway at B, $\theta_B/w_B = -0.054\ \mathrm{m^{-1}}$ (nodes numbered upward from A). (Exact first load $46\,960$ kN: 1.4% high, because $w_B$ is free.)
:::

::ask $P_1$ | 47600 | kN
::ask $P_2$ | 140200 | kN
::ask first mode, $\theta_B/w_B$ | -0.054 | $\mathrm{m^{-1}}$
