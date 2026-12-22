---
kind: chapter
chapter: 2
title: Bar Element
pages: 18–20, 39–40
---

## Intro

**Textbook:** 1D book, Chapter 2 (Galerkin Formulation: Bar Element). **Course:** Week 2, CLO1.

The bar element is the simplest finite element, and every later element is built in the same way. In the examination the bar appears as a stepped or multi-material rod, as a hanging bar under a distributed load, as a rotating bar with a centrifugal body force, as a shaft in torsion (the same element with $GJ$ in place of $EA$), and as a single quadratic element. The questions are short on theory and long on calculation; the same steps answer all of them.

## What you must know

::: note textbook | 1D book
§2.2 derives the ODE, Eqs. (2.8)–(2.9); §2.4 the shape functions; §2.6 the element matrices, Eqs. (2.41)–(2.43); §2.7–2.8 assembly and boundary conditions; Worked Example 2.1 the whole route.
:::

**The problem.** A bar carries load along its axis. With $u(x)$ the axial displacement, $EA$ the axial rigidity and $q(x)$ the distributed axial load (force per unit length, positive along $+x$):

$$
\begin{aligned}
EA\,\frac{\mathrm{d}^2 u}{\mathrm{d}x^2} = -q(x), \qquad N = EA\,\frac{\mathrm{d}u}{\mathrm{d}x}, \qquad \sigma = \frac{N}{A}. && \text{(2.1)}
\end{aligned}
$$

Essential boundary condition: $u$ prescribed. Natural boundary condition: $EA\,\mathrm{d}u/\mathrm{d}x$ prescribed (an end force). Tension is positive. A point load is not part of $q(x)$: it acts at a node.

**Element, dofs, shape functions.** Inside an element $u(x) = N_i u_i$, with $x$ measured from node 1 and $L$ the element length (Figure 2.1).

::figure 2.1

| | Linear (2 nodes) | Quadratic (3 nodes) |
|:--|:--|:--|
| $N_1$ | $1 - \dfrac{x}{L}$ | $\left(1 - \dfrac{2x}{L}\right)\left(1 - \dfrac{x}{L}\right)$ |
| $N_2$ | $\dfrac{x}{L}$ | $\dfrac{4x}{L}\left(1 - \dfrac{x}{L}\right)$ |
| $N_3$ | – | $\dfrac{x}{L}\left(\dfrac{2x}{L} - 1\right)$ |

::: note keypoint | two tests for any shape function
$N_i = 1$ at node $i$ and 0 at the other nodes; $\sum_i N_i = 1$ everywhere. If a derived set fails either test, the algebra is wrong. The same tests apply to beam, heat-transfer and plane-stress elements.
:::

Derivatives: linear $N_1' = -1/L$, $N_2' = 1/L$; quadratic $N_1' = -3/L + 4x/L^2$, $N_2' = 4/L - 8x/L^2$, $N_3' = -1/L + 4x/L^2$.

**Element stiffness matrix**, from $k_{ij} = \int_0^L EA\,N_i' N_j'\,\mathrm{d}x$:

$$
\begin{aligned}
[k]_\text{lin} = \frac{EA}{L} \begin{bmatrix} 1 & -1 \\ -1 & 1 \end{bmatrix}, \qquad
[k]_\text{quad} = \frac{EA}{3L} \begin{bmatrix} 7 & -8 & 1 \\ -8 & 16 & -8 \\ 1 & -8 & 7 \end{bmatrix} && \text{(2.2)}
\end{aligned}
$$

Both are symmetric and every row sums to zero (a rigid translation produces no force).

**Equivalent nodal loads**, $q_i = \int_0^L N_i\,q(x)\,\mathrm{d}x$, and the element load vector $\{r\} = \{q\} + \{b\}$, where $b_i$ are the nodal point loads or, at a support, the reaction:

| Load | Linear element $\{q_1, q_2\}$ | Quadratic $\{q_1, q_2, q_3\}$ |
|:--|:--|:--|
| uniform $q$ | $\dfrac{qL}{2}\{1,\ 1\}$ | $\dfrac{qL}{6}\{1,\ 4,\ 1\}$ |
| linear, $q_i$ (node 1) to $q_j$ (node 2) | $\dfrac{L}{6}\{2q_i + q_j,\ q_i + 2q_j\}$ | integrate |
| power law $q = c\,x^n$ | $\left\{ \dfrac{cL^{n+1}}{(n+1)(n+2)},\ \dfrac{cL^{n+1}}{n+2} \right\}$ | integrate |
| body force $f$ per volume | $q = fA$, then as above | |

::: note shortcut | two checks on any load vector
The entries of $\{q\}^e$ add up to the total load on the element, $\int_0^L q\,\mathrm{d}x$. For a linearly varying load the end with the larger intensity receives more, in the ratio $(2q_i + q_j) : (q_i + 2q_j)$.
:::

**Assembly, boundary conditions, solution.** Element $e$ joining global nodes $i$ and $j$ adds $k^e_{11}$ to $K_{ii}$, $k^e_{12}$ to $K_{ij}$, $k^e_{21}$ to $K_{ji}$ and $k^e_{22}$ to $K_{jj}$; its $\{q\}^e$ adds to $R_i$ and $R_j$. Point loads go straight into $\{R\}$. Write a reaction $B_i$ in $\{R\}$ at every restrained dof. Then strike the rows and columns of the known dofs, solve the reduced system, and recover

$$
\begin{aligned}
\{B\} = [K]\{D\} - \{R\} \ \ \text{(struck rows)}, \qquad \{b\}^e = [k]^e \{u\}^e - \{q\}^e. && \text{(2.3)}
\end{aligned}
$$

**Stress: two routes.** The *strain route* gives one value per linear element, $\sigma^e = E(u_2 - u_1)/L$. The textbook’s *nodal-force route* divides the element end forces by the area, $\sigma(\text{left}) = -b^e_1/A$ and $\sigma(\text{right}) = +b^e_2/A$, two values per element. Without a distributed load the two routes agree. With a distributed load the end values differ, and for a uniform load the strain-route value is exactly their mean. Example 2.2 shows both.

::: note keypoint | reading the signs of $\{b\}^e$
$b^e_1$, $b^e_2$ are the forces the nodes exert *on the element*, positive along $+x$. For an element in tension $N$: $b_1 = -N$, $b_2 = +N$. So $N(\text{left end}) = -b_1$ and $N(\text{right end}) = +b_2$, and $b_1 + b_2 + q_1 + q_2 = 0$ for every element.
:::

**Units.** Choose kN–m or N–mm at the start and convert everything first: $E = 70$ GPa is $70 \times 10^{6}\ \mathrm{kN/m^2}$ or $70\,000\ \mathrm{N/mm^2}$; $d = 76$ mm is 0.076 m; $\rho = 7850\ \mathrm{kg/m^3}$ is a mass density, so a body force is $\rho g$ or $\rho \omega^2 r$ in $\mathrm{N/m^3}$ with no further factor.

::: note routes | stress in a loaded element
(A) strain route, $\sigma = E(u_2 - u_1)/L$: the element average. (B) nodal-force route, $\sigma = \mp b_i/A$ from $\{b\}^e = [k]^e \{u\}^e - \{q\}^e$: exact at the nodes. (C) a cut through the bar at the point, with the reaction from its struck row: $N$ by statics. Any of them is accepted, from the simplest to the fullest; name it and say where its value applies.
:::

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Derive the shape functions | $u = a_1 + a_2 x$ (or quadratic); find $N_i$. | Evaluate at the nodes, solve for $a_i$, regroup by $u_i$. Trap: not verifying $N_i(x_j) = \delta_{ij}$. |
| Stepped or multi-material bar | $L$, $A$, $E$ per segment; point loads; sometimes a traction; wanted: displacements, stresses, reactions. | Full route; reduced system $2 \times 2$ or $3 \times 3$. Trap: the traction’s nodal load at the support is part of the reaction. |
| Hanging bar, self-weight | Load along the whole bar plus an end load; wanted: displacement, stress at a node. | Same route with $x$ along the bar. Trap: a stress *at a node* needs the nodal-force route or an average. |
| Body force (rotation, gravity) | $f$ per unit volume varying with position; wanted: load vectors, displacements, stresses. | $q = fA$ varies, so $\{q\}^e$ differs between elements; use $(2q_i + q_j,\ q_i + 2q_j)$. Trap: dividing by $g$ when $\rho$ is a mass density. |
| Torsion shaft | $G$, $d$, $L$ per segment, torques; wanted: angles of twist. | Same element with $GJ$, $\theta$, $T$. Trap: $J = \pi d^4/32$ uses $d$, not $r$. |
| Quadratic element | One 3-node element, often a varying load; wanted: $[k]$, $\{q\}$, stress. | $[k]$ from (2.2); $\{q\}$ by integration; stress from $E\,\mathrm{d}u/\mathrm{d}x$ is linear. Trap: the $\{1, 4, 1\}$ split holds for a uniform load only. |
| Given $\{D\}$ | The solved displacements; wanted: stresses, forces, reactions, or the loads. | Go straight to the element level; check equilibrium at every node. |
| Explain | Why $[K]$ is singular; why nodal values are exact; what a nodal load is. | Three to five lines each; Section 2.4. |

::: note howto | the steps for a bar question
1 units · 2 mesh, nodes, dofs · 3 $A$ and $EA/L$ per element · 4 $[k]^e$ · 5 $\{q\}^e$ and point loads · 6 assemble $[K]$, $\{R\}$ with $B_i$ · 7 strike rows/columns · 8 solve · 9 reactions · 10 $\{b\}^e$ and stresses · 11 $\sum F_x = 0$. Write the unit after every number.
:::

The steps in the side note are the ones numbered in every worked example below.

## Key takeaways

1. The bar element is $[k] = \frac{EA}{L} \begin{bmatrix} 1 & -1 \\ -1 & 1 \end{bmatrix}$ with $N_1 = 1 - x/L$, $N_2 = x/L$; the quadratic element is $\frac{EA}{3L} \begin{bmatrix} 7 & -8 & 1 \\ -8 & 16 & -8 \\ 1 & -8 & 7 \end{bmatrix}$. Torsion uses the same element with $GJ$, $\theta$ and $T$.
2. Equivalent nodal loads are $q_i = \int_0^L N_i q\,\mathrm{d}x$: $\frac{qL}{2}\{1, 1\}$ for a uniform load, $\frac{L}{6}\{2q_i + q_j,\ q_i + 2q_j\}$ for a linear variation, $\frac{qL}{6}\{1, 4, 1\}$ for a uniform load on a quadratic element. Their sum is the total load.
3. A body force becomes $q = fA$; if it varies with position, $\{q\}^e$ differs from element to element.
4. Point loads enter $\{R\}$ directly at a node; a point load inside an element means the mesh needs a node there.
5. A chain of linear elements gives a tridiagonal $[K]$ whose interior diagonal entries are sums of two element stiffnesses. Every row sums to zero until a dof is fixed.
6. Impose boundary conditions by striking rows and columns; solve the $2 \times 2$ or $3 \times 3$ system by elimination; recover the reactions from the struck rows, remembering any equivalent nodal load at the support.
7. Stress has two routes: the element (average) stress $E(u_2 - u_1)/L$, and the end stresses $\mp b^e_i/A$ from the element nodal forces. With linear elements the nodal displacements and the nodal-force stresses are exact; the strain-route stress is exact only when no distributed load acts on the element.
8. Refining a linear mesh does not change the nodal displacements of a bar; it improves the stress between the nodes. A quadratic element reproduces a uniform-load solution exactly.
9. “Given $\{D\}$” questions are answered at the element level: strain, stress, internal force, then the reactions from the end elements.
10. Finish every problem with $\sum F_x = 0$ for the whole bar and equilibrium at every loaded node.

**Reference.** Tong, P. (1969). Exact solution of certain problems by finite-element method. *AIAA Journal*, 7(1), 178–180.
