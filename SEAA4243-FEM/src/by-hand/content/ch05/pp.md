---
kind: practice
chapter: 5
pages: 112–114
---

Final answers are at the end of the section. Work in kN and m.

# Practice Problem 5.1 — A column under wind

A column of length 3 m (Figure 5.8), node 1 at the base and node 2 at the top, has $E = 200$ GPa, $A = 0.02\ \mathrm{m^2}$ and $I = 2 \times 10^{-4}\ \mathrm{m^4}$, and carries a horizontal wind load of 6 kN/m in the $+x$ direction. Determine $[k']$, $\{q'\}$, $[T]$, and the global $[k]$ and $\{r\}$.

::figure 5.8

::: answers
$EA/L = 1.333 \times 10^{6}$, $12EI/L^3 = 17\,778$, $6EI/L^2 = 26\,667$, $4EI/L = 53\,333$, $2EI/L = 26\,667$. $y'$ points in $-x$, so $q = -6$ and $\{q'\} = \{0,\ -9,\ -4.5,\ 0,\ -9,\ 4.5\}^{\mathsf T}$. $[T]$ as in Example 5.1 ($c = 0$, $s = 1$), and

$$
[k] = 10^{3} \begin{bmatrix}
17.78 & 0 & -26.67 & -17.78 & 0 & -26.67 \\
0 & 1333 & 0 & 0 & -1333 & 0 \\
-26.67 & 0 & 53.33 & 26.67 & 0 & 26.67 \\
-17.78 & 0 & 26.67 & 17.78 & 0 & 26.67 \\
0 & -1333 & 0 & 0 & 1333 & 0 \\
-26.67 & 0 & 26.67 & 26.67 & 0 & 53.33
\end{bmatrix},
$$

$\{r\} = \{9,\ 0,\ -4.5,\ 9,\ 0,\ 4.5\}^{\mathsf T}$ (kN, kN, kN.m).
:::

::ask $EA/L$ | 1.333e6 | kN/m
::ask $12EI/L^3$ | 17778 | kN/m
::ask $q'_2$ (second entry of $\{q'\}$) | -9 | kN
::ask $k_{13}$ of the global $[k]$ | -26.67e3 | kN
::ask $r_1$ | 9 | kN
::ask $r_3$ | -4.5 | kN.m

# Practice Problem 5.2 — An inclined member at the other slope

A frame member runs from node 1 at $(0,\ 0)$ to node 2 at $(4,\ 3)$ m, with $EA = 1.0 \times 10^{6}$ kN and $EI = 1.25 \times 10^{4}\ \mathrm{kN\,m^2}$. Determine its global stiffness matrix $[k]$ and compare it with that of Example 5.2.

::: answers
$L = 5$, $c = 0.8$, $s = 0.6$; $a = 2.0 \times 10^{5}$, $b = 1200$, $e = 3000$: $k_{11} = 128\,432$, $k_{12} = 95\,424$, $k_{13} = -1800$, $k_{22} = 72\,768$, $k_{23} = 2400$, $4EI/L = 10\,000$, $2EI/L = 5000$, placed by (5.3). Swapping $c$ and $s$ swaps $k_{11}$ and $k_{22}$ and leaves $k_{12}$ unchanged, while $k_{13} = -se$ and $k_{23} = ce$ become $-1800$ and 2400 (they were $-2400$ and 1800).
:::

::ask $k_{11}$ | 128432 | kN/m
::ask $k_{12}$ | 95424 | kN/m
::ask $k_{13}$ | -1800 | kN
::ask $k_{22}$ | 72768 | kN/m
::ask $k_{23}$ | 2400 | kN

# Practice Problem 5.3 — Bookkeeping for a portal frame

The portal frame of Figure 5.9 is fixed at A and pinned at D. Nodes A, B, C, D are numbered 1–4, and members 1–3 run A→B, B→C and D→C. BC carries 8 kN/m downward, B a horizontal load of 10 kN, and C a clockwise couple of 5 kN.m. (i) Number the dofs and give the size of $[K]$. (ii) Give the dof list of each member, and locate $k^3_{15}$, $k^3_{62}$ and $k^2_{36}$ in $[K]$. (iii) List the restrained dofs and the number of unknowns. (iv) Write $\{R\}$.

::figure 5.9

::: answers
$[K]$ is $12 \times 12$. Lists: member 1 $[1, \dots, 6]$, member 2 $[4, \dots, 9]$, member 3 $[10,\ 11,\ 12,\ 7,\ 8,\ 9]$. Hence $k^3_{15} \to K_{10,8}$, $k^3_{62} \to K_{9,11}$, $k^2_{36} \to K_{6,9}$. Restrained: $D_1$, $D_2$, $D_3$, $D_{10}$, $D_{11}$; 7 unknowns. With $qL/2 = 24$ and $qL^2/12 = 24$,

$$
\{R\} = \{B_1,\ B_2,\ B_3,\ \ 10,\ -24,\ -24,\ \ 0,\ -24,\ 19,\ \ B_{10},\ B_{11},\ 0\}^{\mathsf T},
$$

in which $19 = 24 - 5$: the clockwise couple is negative.
:::

::ask number of rows of $[K]$ | 12 | -
::ask row of $[K]$ that receives $k^3_{15}$ | 10 | -
::ask column of $[K]$ that receives $k^3_{15}$ | 8 | -
::ask number of unknowns | 7 | -
::ask $R_5$ | -24 | kN
::ask $R_9$ | 19 | kN.m

# Practice Problem 5.4 — L-frame with a joint load and a joint couple

The frame of Figure 5.10 is fixed at A and C. Joint B carries 30 kN downward and an anticlockwise couple of 10 kN.m. Find the displacements and rotation of B, the end moments of both members and the reactions, and check the equilibrium of joint B.

::figure 5.10

::: answers
Column ($L = 3$): $EA/L = 6.667 \times 10^{5}$, $12EI/L^3 = 8888.9$, $6EI/L^2 = 13\,333$, $4EI/L = 26\,667$; beam ($L = 4$): $5.0 \times 10^{5}$, 3750, 7500, $2.0 \times 10^{4}$. Reduced system $\left[\begin{smallmatrix} 508\,889 & 0 & 13\,333 \\ 0 & 670\,417 & 7500 \\ 13\,333 & 7500 & 46\,667 \end{smallmatrix}\right] \{D_4,\ D_5,\ D_6\}^{\mathsf T} = \{0,\ -30,\ 10\}^{\mathsf T}$: $D_4 = -5.857 \times 10^{-6}$ m, $D_5 = -4.725 \times 10^{-5}$ m, $D_6 = 2.2355 \times 10^{-4}$ rad. Column: $N = -31.50$ kN, $M_A = -2.90$, $M_B = +5.88$ kN.m; beam: $N = 2.93$ kN, $M_B = -4.12$, $M_C = +1.88$ kN.m. Reactions: A $(-2.93,\ 31.50\ \mathrm{kN},\ 2.90\ \mathrm{kN.m})$, C $(2.93,\ -1.50\ \mathrm{kN},\ 1.88\ \mathrm{kN.m})$. Joint B: $5.88 + 4.12 = 10.0$ kN.m, the applied couple. ✓ C holds the beam down because the couple turns B anticlockwise and lifts BC.
:::

::ask $D_4$ | -5.857e-6 | m
::ask $D_5$ | -4.725e-5 | m
::ask $D_6$ | 2.2355e-4 | rad
::ask $M_B$ of the column | 5.88 | kN.m
::ask $M_C$ of the beam | 1.88 | kN.m
::ask vertical reaction at A | 31.50 | kN

# Practice Problem 5.5 — Three members meeting at one joint (textbook Exercise 4.5)

The frame of Figure 5.11 is fixed at A, B and C, and carries 9.4 kN/m along BD and a vertical load of 20 kN at D. Members 1, 2 and 3 run B→D, D→C and A→D. Every member has $E = 210$ GPa, $A = 0.03\ \mathrm{m^2}$ and $I = 1 \times 10^{-4}\ \mathrm{m^4}$. Determine (i) the displacements of joint D and (ii) the support reactions at A, B and C.

::figure 5.11

::: answers
Stiffness numbers for $L = 7,\ 5,\ 3$: $EA/L = 9.0 \times 10^{5}$, $1.26 \times 10^{6}$, $2.1 \times 10^{6}$; $12EI/L^3 = 734.7$, 2016, 9333.3; $6EI/L^2 = 2571.4$, 5040, $14\,000$; $4EI/L = 12\,000$, $16\,800$, $28\,000$. Reduced system $\left[\begin{smallmatrix} 2\,169\,333 & 0 & 14\,000 \\ 0 & 2\,102\,751 & 2468.6 \\ 14\,000 & 2468.6 & 56\,800 \end{smallmatrix}\right] \{u_D,\ v_D,\ \theta_D\}^{\mathsf T} = \{0,\ -52.9,\ 38.383\}^{\mathsf T}$: $u_D = -4.375 \times 10^{-6}$ m, $v_D = -2.595 \times 10^{-5}$ m, $\theta_D = 6.780 \times 10^{-4}$ rad. Reactions: A $(-9.45,\ 54.50\ \mathrm{kN},\ 9.43\ \mathrm{kN.m})$, B $(3.94,\ 34.66\ \mathrm{kN},\ 42.52\ \mathrm{kN.m})$, C $(5.51,\ -3.36\ \mathrm{kN},\ 5.56\ \mathrm{kN.m})$; $\sum F_y = 85.80 = 9.4(7) + 20$. ✓ The answers printed in the 2019 edition differ from these.
:::

::ask $u_D$ | -4.375e-6 | m
::ask $v_D$ | -2.595e-5 | m
::ask $\theta_D$ | 6.780e-4 | rad
::ask vertical reaction at A | 54.50 | kN
::ask vertical reaction at B | 34.66 | kN
::ask vertical reaction at C | -3.36 | kN

# Practice Problem 5.6 — Given the displacements of the frame of Example 5.5

The solution of Example 5.5 is, in m and rad,

$$
\begin{aligned}
\{D\} = \{ & 0,\ 0,\ -2.1275 \times 10^{-3},\ 5.1060 \times 10^{-3},\ -1.7760 \times 10^{-5}, \\
& -2.1275 \times 10^{-3},\ 5.1060 \times 10^{-3},\ 0,\ 2.1349 \times 10^{-3} \}^{\mathsf T}.
\end{aligned}
$$

(i) Determine the end forces of both members and the reactions. (ii) Show that the column carries no bending moment, and explain why the frame sways although no horizontal load acts. (iii) Find the largest bending moment in BC.

::: answers
(i) Column ($c = 0$, $s = 1$): $\{d'\} = \{0,\ 0,\ -2.1275 \times 10^{-3},\ -1.776 \times 10^{-5},\ -5.106 \times 10^{-3},\ -2.1275 \times 10^{-3}\}^{\mathsf T}$ and $\{b'\} = \{44.4,\ 0,\ 0,\ -44.4,\ 0,\ 0\}^{\mathsf T}$: $N = -44.4$ kN, $V = 0$, $M = 0$. Beam: $[k']\{d'\} = \{0,\ 0,\ -35.52,\ 0,\ 0,\ 35.52\}^{\mathsf T}$, so $\{b'\} = [k']\{d'\} - \{q'\} = \{0,\ 44.4,\ 0,\ 0,\ 44.4,\ 0\}^{\mathsf T}$: $N = 0$, $V(0^+) = 44.4$ kN, $M_B = M_C = 0$. Reactions: A $(0,\ 44.4)$ kN, C 44.4 kN upward. (ii) In the column’s $b_2'$, the sway term $17\,361(5.106 \times 10^{-3}) = 88.65$ cancels the rotation term $20\,833(-4.255 \times 10^{-3}) = -88.65$, and $b_3'$, $b_6'$ vanish in the same way. With no moment in the column, nothing resists the rotation of B; the column turns with B as a rigid body ($D_3 = D_6$), and its top moves $2.4(2.1275 \times 10^{-3}) = 5.106$ mm to the right. (iii) $M_\text{max} = 44.4(2.4) - 18.5(2.4)^2/2 = 53.28$ kN.m $= qL^2/8$, at mid-span.
:::

::ask $N$ in the column | -44.4 | kN
::ask $V(0^+)$ of the beam | 44.4 | kN
::ask vertical reaction at A | 44.4 | kN
::ask reaction at C (upward positive) | 44.4 | kN
::ask movement of the column top to the right | 5.106 | mm
::ask $M_\text{max}$ in BC | 53.28 | kN.m
