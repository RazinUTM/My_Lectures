---
kind: practice
chapter: 7
pages: 146–147
---

Final answers are at the end of the section.

# Practice Problem 7.1 — Bar fixed at both ends

The bar of Example 7.1 is fixed at both ends. With two elements, find $\omega_1$ and compare it with the exact $\pi c/L$.

::: answers
One free node: $K = 2EA/h = 4 \times 10^{8}$ N/m, $M = 4\rho Ah/6 = 5.233$ kg; $\omega_1 = \sqrt{K/M} = \sqrt{3}\,c/h = 8743$ rad/s, against $\pi c/L = 7929$ rad/s: 10.3% high.
:::

::ask $K$ | 4e8 | N/m
::ask $M$ | 5.233 | kg
::ask $\omega_1$ | 8743 | rad/s
::ask error of $\omega_1$ against the exact $\pi c/L$ | 10.3 | %

# Practice Problem 7.2 — Element mass matrix

Calculate the consistent mass matrix of a beam element of length 2.5 m with $\rho A = 3.2$ kg/m, and check its translation entries.

::: answers
$\rho AL/420 = 8/420 = 0.019048$:

$$
[m] = \begin{bmatrix} 2.9714 & 1.0476 & 1.0286 & -0.6190 \\ 1.0476 & 0.4762 & 0.6190 & -0.3571 \\ 1.0286 & 0.6190 & 2.9714 & -1.0476 \\ -0.6190 & -0.3571 & -1.0476 & 0.4762 \end{bmatrix}\ \text{(kg, kg m, kg m}^2\text{)};
$$

$2.9714 + 1.0286 + 1.0286 + 2.9714 = 8.0\ \mathrm{kg} = \rho AL$. ✓
:::

::ask entry $(1, 1)$ of $[m]$ | 2.9714 | kg
::ask entry $(1, 2)$ of $[m]$ | 1.0476 | kg m
::ask entry $(1, 3)$ of $[m]$ | 1.0286 | kg
::ask entry $(2, 2)$ of $[m]$ | 0.4762 | $\mathrm{kg\,m^2}$
::ask sum of the translation entries | 8.0 | kg

# Practice Problem 7.3 — Simply supported beam, one element

A simply supported beam is modelled with one element (free $\theta_1$, $\theta_2$). Find both frequencies in units of $\sqrt{EI/\rho AL^4}$ and compare them with $\pi^2$ and $4\pi^2$.

::: answers
$[K] = \frac{EI}{L} \left[\begin{smallmatrix} 4 & 2 \\ 2 & 4 \end{smallmatrix}\right]$, $[M] = \frac{\rho AL^3}{420} \left[\begin{smallmatrix} 4 & -3 \\ -3 & 4 \end{smallmatrix}\right]$: $\omega = 10.95$ and 50.20 (times $\sqrt{EI/\rho AL^4}$), 11% and 27% above $\pi^2$ and $4\pi^2$; modes $\theta_2 = -\theta_1$ and $\theta_2 = \theta_1$.
:::

::ask lower frequency, mode $\theta_2 = -\theta_1$ | 10.95 | $\sqrt{EI/\rho AL^4}$
::ask higher frequency, mode $\theta_2 = \theta_1$ | 50.20 | $\sqrt{EI/\rho AL^4}$
::ask error of the lower frequency above $\pi^2$ | 11 | %
::ask error of the higher frequency above $4\pi^2$ | 27 | %

# Practice Problem 7.4 — Beam on three supports

The beam of Example 6.4 (without $P$) has $EI = 90\ \mathrm{kN\,m^2}$ and $\rho A = 20$ kg/m. With its two elements, find the natural frequencies and modes.

::: answers
Free $\theta_B$, $\theta_C$; in N and kg: $[K] = \left[\begin{smallmatrix} 360\,000 & 60\,000 \\ 60\,000 & 120\,000 \end{smallmatrix}\right]$, $[M] = \left[\begin{smallmatrix} 5.7857 & -3.8571 \\ -3.8571 & 5.1429 \end{smallmatrix}\right]$; $\omega_1 = 119.0$ rad/s, $\omega_2 = 433.7$ rad/s; $\theta_C/\theta_B = -2.43$ and $+0.93$. (Exact $\omega_1 = 97.6$ rad/s: 22% high.)
:::

::ask $\omega_1$ | 119.0 | rad/s
::ask $\omega_2$ | 433.7 | rad/s
::ask first mode, $\theta_C/\theta_B$ | -2.43 | -
::ask second mode, $\theta_C/\theta_B$ | 0.93 | -

# Practice Problem 7.5 — Column with equal spans

The column of Practice Problem 6.5 (spans 2 m and 2 m, $EI = 2.4\ \mathrm{kN\,m^2}$) has $\rho A = 3.2$ kg/m. Find the lowest natural frequency and its mode.

::: answers
$[K] = \left[\begin{smallmatrix} 4800 & 2400 \\ 2400 & 9600 \end{smallmatrix}\right]$ N m, $[M] = \left[\begin{smallmatrix} 0.24381 & -0.18286 \\ -0.18286 & 0.48762 \end{smallmatrix}\right]\ \mathrm{kg\,m^2}$; $\omega_1 = 91.2$ rad/s ($f_1 = 14.5$ Hz), $\theta_B/\theta_C = -0.707$; $\omega_2 = 238.2$ rad/s. (Exact $\omega_1 = 78.8$ rad/s.)
:::

::ask $\omega_1$ | 91.2 | rad/s
::ask $f_1$ | 14.5 | Hz
::ask first mode, $\theta_B/\theta_C$ | -0.707 | -
::ask $\omega_2$ | 238.2 | rad/s

# Practice Problem 7.6 — Cantilever column under load

The cantilever column of Example 6.2 ($L = 3$ m, $EI = 2.0 \times 10^{4}\ \mathrm{kN\,m^2}$) has $A = 0.02\ \mathrm{m^2}$ and $\rho = 7.85\ \mathrm{t/m^3}$. With one element, find $\omega_1$ without axial load and with $P = P_{cr}/2$.

::: answers
$\rho A = 0.157$ t/m. $\omega_1 = 140.1$ rad/s without load; with $P = P_{cr}/2 = 2762$ kN, $\omega_1 = 100.2$ rad/s, a ratio of 0.715, close to $\sqrt{0.5} = 0.707$.
:::

::ask $\rho A$ | 0.157 | t/m
::ask $\omega_1$ without axial load | 140.1 | rad/s
::ask $P = P_{cr}/2$ | 2762 | kN
::ask $\omega_1$ with $P = P_{cr}/2$ | 100.2 | rad/s
::ask ratio of the two frequencies | 0.715 | -
