---
kind: practice
chapter: 4
pages: 87–89
---

Final answers are at the end of the section. Work in kN and m.

# Practice Problem 4.1 — Element matrix of a member at $120^\circ$

A member runs from node 1 at $(0,\ 0)$ to node 2 at $(-1.5,\ 2.598)$ m (Figure 4.8), $EA = 3.0 \times 10^{4}$ kN. (i) Evaluate $[k]$ in global axes. (ii) Node 1 is held and node 2 moves 0.5 mm to the left and 1.0 mm up. Find the member force.

::figure 4.8

::: answers
$L = 3$, $c = -0.5$, $s = 0.8660$ and $EA/L = 1.0 \times 10^{4}$ kN/m, so that

$$
[k] = 10^{4} \begin{bmatrix} 0.25 & -0.4330 & -0.25 & 0.4330 \\ -0.4330 & 0.75 & 0.4330 & -0.75 \\ -0.25 & 0.4330 & 0.25 & -0.4330 \\ 0.4330 & -0.75 & -0.4330 & 0.75 \end{bmatrix}\ \mathrm{kN/m}.
$$

Elongation $u_2' = -0.5(-0.5) + 0.866(1.0) = 1.116$ mm; $N = 11.2$ kN (tension).
:::

::ask $EA/L$ | 1.0e4 | kN/m
::ask $k_{11}$ | 0.25e4 | kN/m
::ask $k_{12}$ | -0.4330e4 | kN/m
::ask $k_{22}$ | 0.75e4 | kN/m
::ask elongation $u_2'$ | 1.116 | mm
::ask member force $N$ (tension positive) | 11.2 | kN

# Practice Problem 4.2 — Numbering and assembly of a Warren truss (textbook Exercise 4.2 type)

For the truss of Figure 4.9 (pin at node 1, roller at node 5), (i) number the dofs, (ii) write the nodal force vector $\{R\}$, (iii) locate $k^2_{11}$, $k^4_{24}$ and $k^7_{43}$ in $[K]$ (each element runs from its lower- to its higher-numbered node), and (iv) give the size of $[K]$ and the number of unknown displacements.

::figure 4.9

::: answers
Node $i$: $D_{2i-1}$, $D_{2i}$. $\{R\} = \{B_1,\ B_2,\ 5,\ -15,\ 0,\ 0,\ 5.0,\ -8.66,\ 0,\ B_{10}\}^{\mathsf T}$ kN. Connectivity: element 2 (1–3) $[1, 2, 5, 6]$, element 4 (2–4) $[3, 4, 7, 8]$, element 7 (4–5) $[7, 8, 9, 10]$; hence $k^2_{11} \to K_{1,1}$, $k^4_{24} \to K_{4,8}$, $k^7_{43} \to K_{10,9}$. $[K]$ is $10 \times 10$; 7 unknown displacements.
:::

::ask $R_7$ | 5.0 | kN
::ask $R_8$ | -8.66 | kN
::ask row of $[K]$ that receives $k^7_{43}$ | 10 | -
::ask column of $[K]$ that receives $k^7_{43}$ | 9 | -
::ask number of rows of $[K]$ | 10 | -
::ask number of unknown displacements | 7 | -

# Practice Problem 4.3 — Two-member truss with a horizontal load, $EA$ constant (textbook Exercise 4.3 type)

Members AB and CB of equal $EA$ meet at B $(4,\ 3)$ m; A $(0,\ 0)$ and C $(4,\ 0)$ are pinned (Figure 4.10). A horizontal load of 15 kN acts at B, to the right. Find the displacement of B in terms of $EA$, the member forces and the reactions.

::figure 4.10

::: answers
Reduced matrix $EA \left[\begin{smallmatrix} 0.128 & 0.096 \\ 0.096 & 0.4053 \end{smallmatrix}\right]$, load $\{15,\ 0\}^{\mathsf T}$: $D_3 = 142.5/EA$, $D_4 = -33.75/EA$. $N_{AB} = 18.75$ kN (T), $N_{CB} = -11.25$ kN (C). Reactions: A $(-15,\ -11.25)$ kN, C $(0,\ 11.25)$ kN.
:::

::ask $EA \cdot D_3$ (the number over $EA$ in $D_3$) | 142.5 | -
::ask $EA \cdot D_4$ (the number over $EA$ in $D_4$) | -33.75 | -
::ask $N_{AB}$ | 18.75 | kN
::ask $N_{CB}$ | -11.25 | kN
::ask vertical reaction at A | -11.25 | kN
::ask vertical reaction at C | 11.25 | kN

# Practice Problem 4.4 — Three-member truss with a horizontal load

The truss of Example 4.2 is now pinned at node 1 and supported by a roller at node 2 (restraining vertical movement) instead of the wall roller at node 3, and it is loaded by 20 kN to the right at node 3 (Figure 4.11). With the same $E$ and $A$, find the joint displacements, the reactions and the member forces.

::figure 4.11

::: answers
Free dofs $D_3$, $D_5$, $D_6$; $D_3 = 1.000 \times 10^{-5}$, $D_5 = 7.055 \times 10^{-5}$, $D_6 = 1.563 \times 10^{-5}$ m. $N_1 = 20.0$ kN (T), $N_2 = -32.0$ kN (C), $N_3 = 25.0$ kN (T). Reactions: node 1 $(-20,\ -25)$ kN, node 2 25 kN upward.
:::

::ask $D_3$ | 1.000e-5 | m
::ask $D_5$ | 7.055e-5 | m
::ask $D_6$ | 1.563e-5 | m
::ask $N_1$ | 20.0 | kN
::ask $N_2$ | -32.0 | kN
::ask $N_3$ | 25.0 | kN

# Practice Problem 4.5 — Given the displacements of a square truss

The truss of Figure 4.12 ($EA = 1.2 \times 10^{5}$ kN for every member; pin at node 1, roller at node 2) carries 9 kN to the right and 15 kN downward at node 3. Its solution is $\{D\} = \{0,\ 0,\ 0.225,\ 0,\ 1.311,\ -0.375,\ 1.086,\ 0.225\}^{\mathsf T}$ mm. Find the member forces and the reactions, and check equilibrium at node 3.

::figure 4.12

::: answers
Members (1–2, 2–3, 3–4, 4–1, 2–4): elongations 0.225, $-0.375$, 0.225, 0.225, $-0.450$ mm; $N = 9.0,\ -15.0,\ 9.0,\ 9.0,\ -12.7$ kN. Reactions: node 1 $(-9.0,\ -9.0)$ kN, node 2 24.0 kN upward. Node 3: $(-9 + 9,\ 15 - 15) = (0,\ 0)$. ✓
:::

::ask $N$ of member 1–2 | 9.0 | kN
::ask $N$ of member 2–3 | -15.0 | kN
::ask $N$ of member 2–4 | -12.7 | kN
::ask elongation of member 2–4 | -0.450 | mm
::ask horizontal reaction at node 1 | -9.0 | kN
::ask reaction at node 2 (upward positive) | 24.0 | kN

# Practice Problem 4.6 — The three-bar truss without its middle bar

Remove bar 2 (OB) from the truss of Example 4.7. Solve the remaining two-bar truss by the stiffness method, check the bar forces by statics, and compare the deflection of O and the bar forces with those of Example 4.7.

::: answers
Reduced matrix $\left[\begin{smallmatrix} 16\,039 & -761 \\ -761 & 21\,639 \end{smallmatrix}\right]$: $D_1 = -1.10 \times 10^{-4}$, $D_2 = -2.315 \times 10^{-3}$ m. $N_{OA} = 35.7$ kN, $N_{OC} = 30.3$ kN (statics: $-0.6N_{OA} + 0.7071N_{OC} = 0$, $0.8N_{OA} + 0.7071N_{OC} = 50$). Without bar 2 the joint drops more than twice as far (2.31 against 1.07 mm) and the two remaining bars carry about twice their previous forces.
:::

::ask $D_1$ | -1.10e-4 | m
::ask $D_2$ | -2.315e-3 | m
::ask $N_{OA}$ | 35.7 | kN
::ask $N_{OC}$ | 30.3 | kN
