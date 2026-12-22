---
kind: practice
chapter: 2
pages: 36–39
---

Final answers are at the end of the section. Work in the stated unit system and keep four significant figures.

# Practice Problem 2.1 — Steel–brass bar fixed at both ends

The bar in Figure 2.8 consists of a steel segment ($E = 200$ GPa, $A = 1200\ \mathrm{mm^2}$, $L = 600$ mm) and a brass segment ($E = 100$ GPa, $A = 800\ \mathrm{mm^2}$, $L = 400$ mm), fixed at both ends, with a load of 120 kN at the interface acting towards the brass. Using one element per material, determine the displacement of the interface, the stress in each material and the two reactions.

::figure 2.8

::: answers
$k_\text{steel} = 200(1200)/600 = 400$ kN/mm, $k_\text{brass} = 100(800)/400 = 200$ kN/mm; reduced equation $(400 + 200)D_2 = 120$, $D_2 = 0.200$ mm; $\sigma_\text{steel} = 200(0.200)/600 = 66.7$ MPa (T), $\sigma_\text{brass} = 100(0 - 0.200)/400 = -50.0$ MPa (C); $B_1 = -80$ kN, $B_3 = -40$ kN (the stiffnesses share the load $2 : 1$).
:::

::ask $D_2$ | 0.200 | mm
::ask $\sigma_\text{steel}$ | 66.7 | MPa
::ask $\sigma_\text{brass}$ | -50.0 | MPa
::ask $B_1$ | -80 | kN
::ask $B_3$ | -40 | kN

# Practice Problem 2.2 — Triangular distributed load

A bar of length 3 m ($E = 200$ GPa, $A = 300\ \mathrm{mm^2}$) is fixed at $x = 0$ and carries an axial load that increases linearly from zero at the support to $q_0 = 30$ kN/m at the free end (Figure 2.9). Using two linear elements of equal length, determine the element load vectors, the nodal displacements, the stress in each element by the strain route and the stress at $x = 0$ by the nodal-force route. Compare with the exact tip displacement $u(L) = q_0 L^2/(3EA)$.

::figure 2.9

::: answers
$q(x) = 10x$ kN/m; $\{q\}^1 = \{3.75,\ 7.5\}^{\mathsf T}$ kN, $\{q\}^2 = \{15.0,\ 18.75\}^{\mathsf T}$ kN (total 45 kN); $D_2 = 1.031$ mm, $D_3 = 1.500$ mm (both exact; $q_0 L^2/3EA = 1.500$ mm); strain route $\sigma^1 = 137.5$ MPa, $\sigma^2 = 62.5$ MPa; nodal-force route $\sigma(0) = 45/300 \times 10^{-6} = 150.0$ MPa (exact), $\sigma(1.5) = 112.5$ MPa, $\sigma(3) = 0$; $B_1 = -45$ kN.
:::

::ask $D_2$ | 1.031 | mm
::ask $D_3$ | 1.500 | mm
::ask $\sigma^1$ (strain route) | 137.5 | MPa
::ask $\sigma^2$ (strain route) | 62.5 | MPa
::ask $\sigma(0)$ (nodal-force route) | 150.0 | MPa

# Practice Problem 2.3 — Rod hanging in a mine shaft under its own weight

A steel rod 100 m long ($E = 200$ GPa, $A = 400\ \mathrm{mm^2}$, unit weight $\gamma = 77\ \mathrm{kN/m^3}$) hangs from its upper end (Figure 2.10). Using four linear elements of 25 m, determine the displacement at each node, the stress in each element, and the stress at the support by the nodal-force route. Compare the elongation with the exact $\gamma L^2/(2E)$ and the support stress with $\gamma L$.

::figure 2.10

::: answers
$q = \gamma A = 0.0308$ kN/m, $EA/L_e = 3200$ kN/m; $D_2 \ldots D_5 = 0.842$, 1.444, 1.805, 1.925 mm (the tip elongation 1.925 mm equals $\gamma L^2/2E$ exactly); strain route $\sigma = 6.74$, 4.81, 2.89 and 0.963 MPa; nodal-force route at the support $\sigma = 3.08/400 \times 10^{-6} = 7.70$ MPa $= \gamma L$; $B_1 = -3.08$ kN (the weight of the rod).
:::

::ask $D_2$ | 0.842 | mm
::ask $D_3$ | 1.444 | mm
::ask $D_5$ (tip) | 1.925 | mm
::ask $\sigma$ in element 1 (strain route) | 6.74 | MPa
::ask $\sigma$ in element 4 (strain route) | 0.963 | MPa
::ask $\sigma$ at the support (nodal-force route) | 7.70 | MPa

# Practice Problem 2.4 — Three-segment shaft with two torques

The shaft in Figure 2.11 is fixed at node 1. Segment 1 is steel ($G = 80$ GPa, $d = 50$ mm, $L = 400$ mm); segment 2 is steel ($d = 40$ mm, $L = 300$ mm); segment 3 is aluminium ($G = 26$ GPa, $d = 40$ mm, $L = 300$ mm). A torque of 2 kN.m acts at node 2 and a torque of 0.8 kN.m acts at node 4 in the opposite sense. Determine the angle of twist at nodes 2, 3 and 4, the torque carried by each segment, the maximum shear stress in each segment and the reaction torque at the wall.

::figure 2.11

::: answers
$J = 613\,600$ and $251\,300\ \mathrm{mm^4}$; $k_e = 1.227 \times 10^{8}$, $6.702 \times 10^{7}$ and $2.178 \times 10^{7}$ Nmm/rad; $\theta_2 = 9.78 \times 10^{-3}$ rad ($0.560^\circ$), $\theta_3 = -2.16 \times 10^{-3}$ rad ($-0.124^\circ$) and $\theta_4 = -3.89 \times 10^{-2}$ rad ($-2.23^\circ$), with signs in the sense of $T_2$; segment torques $+1.2$, $-0.8$, $-0.8$ kN.m; $\tau_\text{max} = 48.9,\ 63.7,\ 63.7$ MPa; reaction torque $-1.2$ kN.m. (Segments 2 and 3 carry the same torque with the same $J$, so the same $\tau$ although $G$ differs; the twists differ.)
:::

::ask $\theta_2$ | 9.78e-3 | rad
::ask $\theta_3$ | -2.16e-3 | rad
::ask $\theta_4$ | -3.89e-2 | rad
::ask $\tau_\text{max}$ in segment 1 | 48.9 | MPa
::ask $\tau_\text{max}$ in segments 2 and 3 | 63.7 | MPa
::ask reaction torque at the wall | -1.2 | kN.m

# Practice Problem 2.5 — Quadratic load on a cantilever bar with one quadratic element (textbook Exercise 2.3)

A cantilever bar of length 1600 mm ($E = 185$ GPa, $A = 1200\ \mathrm{mm^2}$), fixed at node 1, carries an axial load whose intensity is 200 N/m at node 1, 400 N/m at the mid-node and 1000 N/m at the free end, varying quadratically (Figure 2.12). Using a single three-node element, determine (i) the stiffness matrix and the load vector, and (ii) the maximum stress in the bar, by both the nodal-force route and the shape-function route.

::figure 2.12

::: answers
$q(x) = 200 + 312.5x^2$ N/m ($x$ in m); $[k] = 4.625 \times 10^{7} \left[\begin{smallmatrix} 7 & -8 & 1 \\ -8 & 16 & -8 \\ 1 & -8 & 7 \end{smallmatrix}\right]$ N/m; $\{r\} = \{32.0,\ 469.3,\ 245.3\}^{\mathsf T}$ N (total 746.7 N $= \int_0^L q\,\mathrm{d}x$); $D_2 = 2.364\ \mathrm{\mu m}$, $D_3 = 3.459\ \mathrm{\mu m}$; maximum stress at node 1: nodal-force route $746.7/1200 \times 10^{-6} = 622$ kPa (exact: the total load over $A$), shape-function route $\sigma(0) = E(-3D_1 + 4D_2 - D_3)/L = 693$ kPa. They differ because the exact $u(x)$ is quartic here, beyond a quadratic element; report the nodal-force value. The load vector is *not* $\{q_1 L/6,\ 4q_2 L/6,\ q_3 L/6\}$ with the nodal intensities; that split holds for a uniform load only.
:::

::ask $D_2$ | 2.364 | $\mathrm{\mu m}$
::ask $D_3$ | 3.459 | $\mathrm{\mu m}$
::ask total of the load vector $\{r\}$ | 746.7 | N
::ask maximum stress (nodal-force route) | 622 | kPa
::ask maximum stress (shape-function route) | 693 | kPa

# Practice Problem 2.6 — Reconstruct the loads from the displacements

The four-element bar in Figure 2.13 ($E = 200$ GPa; $A = 1000\ \mathrm{mm^2}$ for elements 1–2 and $500\ \mathrm{mm^2}$ for elements 3–4; all elements 400 mm) is fixed at node 1 and loaded by unknown point loads $P_3$ at node 3 and $P_5$ at node 5. The finite element solution is $\{D\} = \{0,\ 0.13,\ 0.26,\ 0.36,\ 0.46\}^{\mathsf T}$ mm. Determine the stress and internal force in each element, the reaction at the wall, and hence the two loads.

::figure 2.13

::: answers
$\varepsilon = 3.25 \times 10^{-4}$ in elements 1–2 and $2.5 \times 10^{-4}$ in elements 3–4; $\sigma = 65,\ 65,\ 50,\ 50$ MPa; $N = 65,\ 65,\ 25,\ 25$ kN; $B_1 = -65$ kN; the internal force drops by 40 kN at node 3 and by 25 kN at the free end, so $P_3 = 40$ kN and $P_5 = 25$ kN, both in the $+x$ direction.
:::

::ask $\sigma$ in elements 1–2 | 65 | MPa
::ask $\sigma$ in elements 3–4 | 50 | MPa
::ask $N$ in elements 3–4 | 25 | kN
::ask $B_1$ | -65 | kN
::ask $P_3$ | 40 | kN
::ask $P_5$ | 25 | kN
