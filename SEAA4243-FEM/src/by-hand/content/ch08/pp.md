---
kind: practice
chapter: 8
pages: 162–163
---

Final answers are at the end of the section. Unit thickness unless stated.

# Practice Problem 8.1 — Shape functions of a right triangle

For the triangle with nodes 1 $(0, 0)$, 2 $(a, 0)$, 3 $(0, b)$ (Figure 8.9a), derive $N_1$, $N_2$, $N_3$ from $T = a_1 + a_2 x + a_3 y$, and find $[k]$ for $a = 0.4$ m, $b = 0.3$ m, $k_x = 20$, $k_y = 10$ W/(m K), $t = 0.01$ m.

::figure 8.9

::: answers
$N_1 = 1 - x/a - y/b$, $N_2 = x/a$, $N_3 = y/b$, and

$$
\begin{aligned}
[k] &= \frac{t}{2} \begin{bmatrix} k_x b/a + k_y a/b & -k_x b/a & -k_y a/b \\ -k_x b/a & k_x b/a & 0 \\ -k_y a/b & 0 & k_y a/b \end{bmatrix} \\
&= \begin{bmatrix} 0.14167 & -0.075 & -0.06667 \\ -0.075 & 0.075 & 0 \\ -0.06667 & 0 & 0.06667 \end{bmatrix}\ \mathrm{W/K}.
\end{aligned}
$$
:::

::ask entry $(1, 1)$ of $[k]$ | 0.14167 | W/K
::ask entry $(1, 2)$ of $[k]$ | -0.075 | W/K
::ask entry $(1, 3)$ of $[k]$ | -0.06667 | W/K
::ask entry $(2, 2)$ of $[k]$ | 0.075 | W/K
::ask entry $(3, 3)$ of $[k]$ | 0.06667 | W/K

# Practice Problem 8.2 — Orthotropic rectangle

Calculate $s_1$ to $s_4$ for a Q4 element with $a = 0.4$ m, $b = 0.2$ m, $k_x = 20$, $k_y = 10$ W/(m K) and $t = 0.01$ m, and check a row of $[k]$.

::: answers
$s_1 = 0.1$, $s_2 = 0$, $s_3 = -0.05$, $s_4 = -0.05$ W/K (with $t$ included); row 1: $0.1 + 0 - 0.05 - 0.05 = 0$. Here the coupling along the horizontal sides vanishes, because $bk_x/3a = ak_y/6b$.
:::

::ask $s_1$ | 0.1 | W/K
::ask $s_2$ | 0 | W/K
::ask $s_3$ | -0.05 | W/K
::ask $s_4$ | -0.05 | W/K

# Practice Problem 8.3 — Temperature and flux at a point

A Q4 element 0.4 m by 0.3 m has nodal temperatures 20, 40, 60 and 30 °C (Figure 8.9b), and $k = 15$ W/(m K). Find $T$, $q_x$ and $q_y$ at the centre and at the local point $(0.1,\ 0.2)$.

::: answers
Centre: $N_i = 0.25$, $T = 37.5$ °C, $\partial T/\partial x = 62.5$, $\partial T/\partial y = 50$ K/m, $q_x = -938$, $q_y = -750\ \mathrm{W/m^2}$. At $(0.1,\ 0.2)$: $N = \{0.25,\ 0.0833,\ 0.1667,\ 0.5\}$, $T = 33.3$ °C, $\partial T/\partial x = 66.7$, $\partial T/\partial y = 41.7$ K/m, $q_x = -1000$, $q_y = -625\ \mathrm{W/m^2}$; the gradient varies because $T_1 - T_2 + T_3 - T_4 \neq 0$.
:::

::ask $T$ at the centre | 37.5 | °C
::ask $q_x$ at the centre | -938 | $\mathrm{W/m^2}$
::ask $q_y$ at the centre | -750 | $\mathrm{W/m^2}$
::ask $T$ at $(0.1,\ 0.2)$ | 33.3 | °C
::ask $q_x$ at $(0.1,\ 0.2)$ | -1000 | $\mathrm{W/m^2}$
::ask $q_y$ at $(0.1,\ 0.2)$ | -625 | $\mathrm{W/m^2}$

# Practice Problem 8.4 — L-shaped plate

The L-shaped plate of Figure 8.10 consists of three identical square elements of side 1 m, with $k_x = k_y = k$. The left edge and the top edge of the upper square are at 300 K, the right edge of the right square is at 100 K, and all other edges are insulated. Find the temperatures at P and R.

::figure 8.10

::: answers
$T_P = 4800/23 = 208.7$ K, $T_R = 5400/23 = 234.8$ K, independent of $k$.
:::

::ask $T_P$ | 208.7 | K
::ask $T_R$ | 234.8 | K

# Practice Problem 8.5 — One element

Solve Example 8.7 with a single element, and compare $T(1, 0)$ with the $2 \times 2$ result and the exact value.

::: answers
Only node $(1, 0)$ is free: $(2k/3)T = Qab/4 = 150$, $T = 0.75$ °C; 27% above the exact 0.589, against 5.4% for the $2 \times 2$ mesh.
:::

::ask $T(1, 0)$ with one element | 0.75 | °C
::ask error of $T(1, 0)$ above the exact value | 27 | %

# Practice Problem 8.6 — Flux and source together

Repeat Example 8.6 with an internal heat generation of $10^{7}\ \mathrm{W/m^3}$ added. Find $T_5$ and $T_6$, and compare them with the exact solution of the one-dimensional equation $kT'' + Q = 0$.

::: answers
Each node of each element receives 7.8125 W more. $T_5 = 476.4$ K, $T_6 = 538.9$ K; the exact $T = 400 + (q_n + Q\ell)x/k - Qx^2/2k$, with $\ell = 0.05$ m, gives the same values: for a field in one variable the nodal values are exact.
:::

::ask $T_5$ | 476.4 | K
::ask $T_6$ | 538.9 | K
