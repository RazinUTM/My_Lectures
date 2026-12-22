---
kind: practice
chapter: 3
pages: 63–67
---

Final answers are at the end of the section. Work in kN and m and keep four significant figures (five in a $3 \times 3$ elimination).

# Practice Problem 3.1 — Propped cantilever with two elements

The beam in Figure 3.8 is fixed at the left end and rests on a roller at the right end, $L = 2.5$ m, with $E = 70$ GPa and $I = 6.0 \times 10^{6}\ \mathrm{mm^4}$, and carries a uniform load of 25.4 kN/m downward. Using two equal elements, determine the deflection and rotation at mid-span, the rotation at the roller, the three reactions, and the bending moment at the wall and at mid-span. Compare the wall moment with $qL^2/8$ and the roller reaction with $3qL/8$.

::figure 3.8

::: answers
$EI = 420\ \mathrm{kN\,m^2}$; $L_e = 1.25$ m, $EI/L_e^3 = 215.0$; reduced system in $(w_2, \theta_2, \theta_3)$: $\left[\begin{smallmatrix} 5161 & 0 & 1613 \\ 0 & 2688 & 672 \\ 1613 & 672 & 1344 \end{smallmatrix}\right] \{w_2, \theta_2, \theta_3\}^{\mathsf T} = \{-31.75,\ 0,\ 3.307\}^{\mathsf T}$; $w_2 = -12.30$ mm, $\theta_2 = -4.922 \times 10^{-3}$ rad, $\theta_3 = 1.969 \times 10^{-2}$ rad; $B_1 = 39.69$ kN, $B_2 = 19.84$ kN.m, $B_5 = 23.81$ kN ($= 3qL/8$); $\{b\}^1 = \{39.69,\ 19.84,\ -7.94,\ 9.92\}^{\mathsf T}$, $\{b\}^2 = \{7.94,\ -9.92,\ 23.81,\ 0\}^{\mathsf T}$; $M_\text{wall} = -19.84$ kN.m ($= -qL^2/8$, hogging), $M_\text{mid} = +9.92$ kN.m. All nodal values are exact.
:::

::ask $w_2$ (mid-span deflection) | -12.30 | mm
::ask $\theta_2$ (mid-span rotation) | -4.922e-3 | rad
::ask $\theta_3$ (rotation at the roller) | 1.969e-2 | rad
::ask $B_5$ (roller reaction) | 23.81 | kN
::ask $M_\text{wall}$ | -19.84 | kN.m
::ask $M_\text{mid}$ | 9.92 | kN.m

# Practice Problem 3.2 — Fixed–sliding beam (textbook Exercise 3.4)

The beam in Figure 3.9 is fixed at the left end; at the right end a sliding support lets the end move vertically but prevents it from rotating. $L = 2.5$ m, $E = 70$ GPa, $I = 600\ \mathrm{cm^4} = 6.0 \times 10^{6}\ \mathrm{mm^4}$, and a uniform load of 25.4 kN/m acts downward. Using two equal elements, determine (i) the vertical displacement at the right end, (ii) the bending moment at the two ends of the beam, and (iii) whether more than two elements would change the nodal displacements. (The 2019 print states $I = 600\ \mathrm{mm^4}$, a unit slip for $600\ \mathrm{cm^4}$, and calls the support “a roller in vertical direction”; its answer key treats the end as a sliding support, as here.)

::figure 3.9

::: answers
$\theta_3 = 0$ is the only restraint at node 3, so the unknowns are $w_2$, $\theta_2$ and $w_3$. With $L_e = 1.25$ m and $EI/L_e^3 = 215.0$, the reduced system has the right-hand side $\{-31.75,\ 0,\ -15.88\}^{\mathsf T}$ and the matrix $\left[\begin{smallmatrix} 5161 & 0 & -2580 \\ 0 & 2688 & -1613 \\ -2580 & -1613 & 2580 \end{smallmatrix}\right]$. (i) $w_3 = -98.4$ mm, which is $-qL^4/(24EI)$; also $w_2 = -55.4$ mm and $\theta_2 = -5.906 \times 10^{-2}$ rad. (ii) The element nodal forces are

$$
\{b\}^1 = \{63.5,\ 52.92,\ -31.75,\ 6.61\}^{\mathsf T}, \qquad \{b\}^2 = \{31.75,\ -6.61,\ 0,\ 26.46\}^{\mathsf T},
$$

so $M_\text{wall} = -52.9$ kN.m ($-qL^2/3$, hogging) and $M_\text{right end} = +26.5$ kN.m ($qL^2/6$, sagging, carried by the support couple); $V = 0$ at the sliding end. (iii) No: one element already gives $w_3 = -98.4$ mm and the same reactions, because nodal values are exact; more elements only add exact values at new nodes. (The 2019 print’s $-4.72$ m cannot be reproduced; its two moments, $5.29 \times 10^{4}$ and $2.65 \times 10^{4}\ \mathrm{N\,m}$, agree.)
:::

::ask $w_3$ (right end) | -98.4 | mm
::ask $w_2$ | -55.4 | mm
::ask $\theta_2$ | -5.906e-2 | rad
::ask $M_\text{wall}$ | -52.9 | kN.m
::ask $M_\text{right end}$ | 26.5 | kN.m

# Practice Problem 3.3 — Fixed–fixed beam with a central point load

The beam in Figure 3.10 is built in at both ends, $L = 6$ m, $EI = 3.0 \times 10^{4}\ \mathrm{kN\,m^2}$, and carries a point load of 40 kN downward at mid-span. Using two elements, show that the mid-span rotation is zero, and determine the mid-span deflection, the reactions at each wall, and the bending moment at the walls and at mid-span. Compare with $PL^3/(192EI)$ and $PL/8$.

::figure 3.10

::: answers
By symmetry $\theta_2 = 0$ (the mid-span section of a symmetric beam behaves as a sliding support) and the reduced system is the single equation $2(12EI/L_e^3)\, w_2 = -40$ with $L_e = 3$: $w_2 = -1.500$ mm ($= -PL^3/192EI$); each wall: force 20 kN, couple 30 kN.m (anticlockwise at the left wall, clockwise at the right); $\{b\}^1 = \{20,\ 30,\ -20,\ 30\}^{\mathsf T}$, so $M_\text{wall} = -30$ kN.m and $M_\text{mid} = +30$ kN.m ($= PL/8$). With no distributed load the curvature route gives the same moments.
:::

::ask $w_2$ (mid-span deflection) | -1.500 | mm
::ask force at each wall | 20 | kN
::ask couple at each wall (magnitude) | 30 | kN.m
::ask $M_\text{wall}$ | -30 | kN.m
::ask $M_\text{mid}$ | 30 | kN.m

# Practice Problem 3.4 — Cantilever under a triangular load

A cantilever of length 3 m, $EI = 8000\ \mathrm{kN\,m^2}$, carries a downward load that increases linearly from zero at the wall to $q_0 = 12$ kN/m at the free end (Figure 3.11). Using two equal elements, determine the element load vectors (use the linear-load row of the table in Section 3.1), the nodal deflections and rotations, the wall reactions, and the bending moment at the wall and at mid-span. Compare the tip values with the exact $11q_0L^4/(120EI)$ and $q_0L^3/(8EI)$.

::figure 3.11

::: answers
$q$ at the nodes 0, 6, 12 kN/m (downward); $\{q\}^1 = \{-1.35,\ -0.45,\ -3.15,\ +0.675\}^{\mathsf T}$, $\{q\}^2 = \{-5.85,\ -1.575,\ -7.65,\ +1.80\}^{\mathsf T}$ (totals 4.5 and 13.5 kN); $w_2 = -3.829$ mm, $\theta_2 = -4.324 \times 10^{-3}$, $w_3 = -11.14$ mm, $\theta_3 = -5.063 \times 10^{-3}$ rad (tip values exact); $B_1 = 18$ kN, $B_2 = 36$ kN.m; $M_\text{wall} = -36$ kN.m, $M_\text{mid} = b_4^1 = -11.25$ kN.m (exact: the load beyond mid-span, 13.5 kN, at 0.833 m).
:::

::ask $w_2$ | -3.829 | mm
::ask $\theta_2$ | -4.324e-3 | rad
::ask $w_3$ (tip deflection) | -11.14 | mm
::ask $\theta_3$ (tip rotation) | -5.063e-3 | rad
::ask $M_\text{wall}$ | -36 | kN.m
::ask $M_\text{mid}$ | -11.25 | kN.m

# Practice Problem 3.5 — Two-span continuous beam loaded on one span

The beam ABC in Figure 3.12 is simply supported at A, B and C with spans $AB = 4$ m and $BC = 3$ m, $EI = 2.5 \times 10^{4}\ \mathrm{kN\,m^2}$, and carries a uniform load of 20 kN/m downward on span AB only. Using one element per span, determine the three rotations, the three reactions and the bending moment at B. Comment on the sign of the reaction at C.

::figure 3.12

::: answers
Reduced system in $(\theta_A, \theta_B, \theta_C)$, with right-hand side $\{-26.67,\ +26.67,\ 0\}^{\mathsf T}$ and matrix $\left[\begin{smallmatrix} 25\,000 & 12\,500 & 0 \\ 12\,500 & 58\,333 & 16\,667 \\ 0 & 16\,667 & 33\,333 \end{smallmatrix}\right]$; $\theta_A = -1.524 \times 10^{-3}$, $\theta_B = 9.143 \times 10^{-4}$, $\theta_C = -4.571 \times 10^{-4}$ rad; $B_A = 34.29$ kN, $B_B = 53.33$ kN, $B_C = -7.62$ kN; $M_B = -22.86$ kN.m. The reaction at C is downward: the unloaded span is lifted by the hogging at B, so C must be a support that can hold the beam down; a roller would lift off and the analysis would then be invalid.
:::

::ask $\theta_A$ | -1.524e-3 | rad
::ask $\theta_B$ | 9.143e-4 | rad
::ask $\theta_C$ | -4.571e-4 | rad
::ask $B_A$ | 34.29 | kN
::ask $B_C$ | -7.62 | kN
::ask $M_B$ | -22.86 | kN.m

# Practice Problem 3.6 — Equivalent nodal loads of a partial uniform load (textbook Exercise 3.1)

A single beam element of length 9 m carries a uniform load of 10 kN/m downward over the part $2 \le x \le 5$ m only (Figure 3.13). Determine the four equivalent nodal loads $F_1$, $M_1$, $F_2$, $M_2$ by integrating $N_i q$ over the loaded part, and verify them with the two checks (total load, and moment about node 1).

::figure 3.13

::: answers
With $L = 9$ m and the integrals taken from $x = 2$ to 5: $F_1 = -19.73$ kN, $M_1 = -37.13$ kN.m, $F_2 = -10.27$ kN, $M_2 = 24.54$ kN.m. Checks: $F_1 + F_2 = -30.0$ kN; $M_1 + 9F_2 + M_2 = -105.0$ kN.m $= -10(5^2 - 2^2)/2$. (The textbook’s 37.13 and $-24.54$ take the load as positive.)
:::

::ask $F_1$ | -19.73 | kN
::ask $M_1$ | -37.13 | kN.m
::ask $F_2$ | -10.27 | kN
::ask $M_2$ | 24.54 | kN.m

# Practice Problem 3.7 — Given the displacements: shear, moment and reactions

The simply supported beam in Figure 3.14 ($L = 6$ m, $EI = 4.0 \times 10^{4}\ \mathrm{kN\,m^2}$) carries a uniform load of 10 kN/m and a point load of 30 kN at mid-span, both downward. A two-element model gives $\{D\} = \{0,\ -3.9375 \times 10^{-3},\ -7.5938 \times 10^{-3},\ 0,\ 0,\ 3.9375 \times 10^{-3}\}^{\mathsf T}$ (m, rad). Determine $\{b\}^1$ and $\{b\}^2$, the reactions, the shear force just to the left and just to the right of mid-span, and the mid-span moment by the nodal-force route and by the curvature route. Compare with $PL/4 + qL^2/8$.

::figure 3.14

::: answers
$L_e = 3$, $EI/L_e^3 = 1481$; $\{q\}^e = \{-15,\ -7.5,\ -15,\ +7.5\}^{\mathsf T}$; $\{b\}^1 = \{45,\ 0,\ -15,\ 90\}^{\mathsf T}$, $\{b\}^2 = \{-15,\ -90,\ 45,\ 0\}^{\mathsf T}$; $B_1 = B_5 = 45$ kN; $V(\text{left of mid}) = -b_3^1 = +15$ kN, $V(\text{right}) = b_1^2 = -15$ kN, a jump of 30 kN $= P$; $M_\text{mid} = b_4^1 = -b_2^2 = 90.0$ kN.m $= PL/4 + qL^2/8$ (exact); curvature route 97.5 kN.m, 8% high.
:::

::ask $B_1 = B_5$ | 45 | kN
::ask $V$ just left of mid-span | 15 | kN
::ask $V$ just right of mid-span | -15 | kN
::ask $M_\text{mid}$ (nodal-force route) | 90.0 | kN.m
::ask $M_\text{mid}$ (curvature route) | 97.5 | kN.m
