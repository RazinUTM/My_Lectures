---
kind: chapter
chapter: 9
title: Plane Stress
pages: 165–167, 180
---

## Intro

**Textbook:** 2D book, Chapter 3, §3.1–3.5 (Plane Elasticity: Plane Stress). **Course:** Weeks 12–14.

A thin plate loaded in its own plane, such as a wall, the web of a beam or a bracket, stretches and shears without bending out of that plane. Each node now carries two displacements, $u$ and $v$, and the element matrices are built from the same shape functions as the heat element of Chapter 8. The examination asks for the location and the value of global stiffness entries from given element matrices, the numbering and connectivity of a mesh, the displacements and stresses at a point from given nodal displacements, element stiffness entries, and nodal loads.

## What you must know

**The physical picture.** In a thin plate the stresses on its faces are zero, so only $\sigma_{xx}$, $\sigma_{yy}$ and the shear stress $\sigma_{xy}$ act, and they vary over the plate. Equilibrium of a small piece with body forces $f_x$, $f_y$ per unit volume gives (2D book, Eqs. 3.4 and 3.6)

$$
\begin{aligned}
\frac{\partial \sigma_{xx}}{\partial x} + \frac{\partial \sigma_{xy}}{\partial y} + f_x = 0, \qquad \frac{\partial \sigma_{xy}}{\partial x} + \frac{\partial \sigma_{yy}}{\partial y} + f_y = 0. && \text{(9.1)}
\end{aligned}
$$

The strains follow from the displacements $u$ and $v$, and the stresses from the strains:

$$
\begin{aligned}
\begin{gathered}
\begin{Bmatrix} \epsilon_{xx} \\ \epsilon_{yy} \\ \epsilon_{xy} \end{Bmatrix} = \begin{Bmatrix} \partial u/\partial x \\ \partial v/\partial y \\ \partial u/\partial y + \partial v/\partial x \end{Bmatrix}, \\
\begin{Bmatrix} \sigma_{xx} \\ \sigma_{yy} \\ \sigma_{xy} \end{Bmatrix} = \frac{E}{1 - \nu^2} \begin{bmatrix} 1 & \nu & 0 \\ \nu & 1 & 0 \\ 0 & 0 & \frac{1 - \nu}{2} \end{bmatrix} \begin{Bmatrix} \epsilon_{xx} \\ \epsilon_{yy} \\ \epsilon_{xy} \end{Bmatrix},
\end{gathered} && \text{(9.2)}
\end{aligned}
$$

that is $\{\sigma\} = [E]\{\epsilon\}$, in which $E$ is Young’s modulus and $\nu$ Poisson’s ratio. The shear term $E(1 - \nu)/2(1 - \nu^2) = E/2(1 + \nu)$ is the shear modulus $G$. In a thick body that cannot strain through its thickness (plane strain, as in a dam or a tunnel lining) only $[E]$ changes:

$$
[E] = \frac{E}{(1 + \nu)(1 - 2\nu)} \begin{bmatrix} 1 - \nu & \nu & 0 \\ \nu & 1 - \nu & 0 \\ 0 & 0 & \frac{1 - 2\nu}{2} \end{bmatrix}.
$$

::: note textbook | 2D book
§3.1 derives the equilibrium equations and the constitutive and strain–displacement relations; §3.2–3.3 the elements and the stiffness matrix of the four-node rectangle, Eq. (3.42); §3.4 a cantilever (Example 9.7 here). The textbook writes the constitutive matrix $[E]$ and the engineering shear strain $\epsilon_{xy}$; many books write $[D]$ and $\gamma_{xy}$.
:::

**Boundary conditions.** Essential: prescribed displacements $u = \bar{u}$ or $v = \bar{v}$. Natural: prescribed tractions, $b_x = \sigma_{xx} n_x + \sigma_{xy} n_y$ and $b_y = \sigma_{xy} n_x + \sigma_{yy} n_y$ on an edge with outward normal $(n_x,\ n_y)$; a free edge has zero traction.

::figure 9.1

**The four-node element.** Each node has two dofs (Figure 9.1), so an element has eight,

$$
\{d\} = \{u_1,\ v_1,\ u_2,\ v_2,\ u_3,\ v_3,\ u_4,\ v_4\}^{\mathsf T},
$$

and both displacements are interpolated by the Q4 shape functions of Chapter 8, $u = \sum N_i u_i$ and $v = \sum N_i v_i$. Differentiating them gives $\{\epsilon\} = [B]\{d\}$ with

$$
\begin{aligned}
[B] = \frac{1}{ab} \begin{bmatrix} -(b - y) & 0 & b - y & 0 & y & 0 & -y & 0 \\ 0 & -(a - x) & 0 & -x & 0 & x & 0 & a - x \\ -(a - x) & -(b - y) & -x & b - y & x & y & a - x & -y \end{bmatrix}, && \text{(9.3)}
\end{aligned}
$$

and the Galerkin method gives

$$
[k]\{d\} = \{q\} + \{b\} = \{r\}, \qquad [k] = t \int_A [B]^{\mathsf T} [E] [B]\, \mathrm{d}A.
$$

For a rectangle the integrals give the $8 \times 8$ matrix of the 2D book, Eq. (3.42):

$$
\begin{aligned}
[k] = \begin{bmatrix}
s_1 & s_2 & s_3 & s_4 & s_5 & s_6 & s_7 & s_8 \\
s_2 & s_9 & s_8 & s_{10} & s_6 & s_{11} & s_4 & s_{12} \\
s_3 & s_8 & s_1 & s_6 & s_7 & s_4 & s_5 & s_2 \\
s_4 & s_{10} & s_6 & s_9 & s_8 & s_{12} & s_2 & s_{11} \\
s_5 & s_6 & s_7 & s_8 & s_1 & s_2 & s_3 & s_4 \\
s_6 & s_{11} & s_4 & s_{12} & s_2 & s_9 & s_8 & s_{10} \\
s_7 & s_4 & s_5 & s_2 & s_3 & s_8 & s_1 & s_6 \\
s_8 & s_{12} & s_2 & s_{11} & s_4 & s_{10} & s_6 & s_9
\end{bmatrix}, && \text{(9.4)}
\end{aligned}
$$

in which, with $\bar{E} = E/(1 - \nu^2)$, the $u$–$u$ values (left) and the $v$–$v$ values (right, the same with $a$ and $b$ swapped) are

$$
\begin{aligned}
s_1 &= \frac{\bar{E}t}{6ab} \bigl[ 2b^2 + (1 - \nu)a^2 \bigr], & s_9 &= \frac{\bar{E}t}{6ab} \bigl[ 2a^2 + (1 - \nu)b^2 \bigr], \\
s_3 &= \frac{\bar{E}t}{12ab} \bigl[ (1 - \nu)a^2 - 4b^2 \bigr], & s_{12} &= \frac{\bar{E}t}{12ab} \bigl[ (1 - \nu)b^2 - 4a^2 \bigr], \\
s_5 &= -\frac{\bar{E}t}{12ab} \bigl[ (1 - \nu)a^2 + 2b^2 \bigr], & s_{11} &= -\frac{\bar{E}t}{12ab} \bigl[ (1 - \nu)b^2 + 2a^2 \bigr], \\
s_7 &= \frac{\bar{E}t}{6ab} \bigl[ b^2 - (1 - \nu)a^2 \bigr], & s_{10} &= \frac{\bar{E}t}{6ab} \bigl[ a^2 - (1 - \nu)b^2 \bigr],
\end{aligned}
$$

and the $u$–$v$ values are

$$
s_2 = -s_6 = \frac{Et}{8(1 - \nu)}, \qquad s_8 = -s_4 = \frac{\bar{E}t\,(1 - 3\nu)}{8}.
$$

::: note keypoint | reading $[k]$
The $u$–$u$ entries ($s_1$, $s_3$, $s_5$, $s_7$) are the conductance matrix of Chapter 8 with $k_x = E/(1 - \nu^2)$ and $k_y = G$; the $v$–$v$ entries the same with $k_x$ and $k_y$ swapped. The $u$–$v$ entries ($s_2$, $s_4$, $s_6$, $s_8$) do not depend on $a$ or $b$.
:::

::: check
$[k]$ is symmetric; in every row the $u$ entries add up to zero, and so do the $v$ entries (a rigid translation needs no force); a rigid rotation also gives $[k]\{d\} = \mathbf{0}$.
:::

**Loads.** A uniform edge load $p$ per unit length (traction times $t$) on a side of length $\ell$ gives $p\ell/2$ at each of its two nodes, in the direction of the load; a linearly varying one gives $\ell(2p_i + p_j)/6$ and $\ell(p_i + 2p_j)/6$. A body force such as self-weight, $\gamma$ per unit volume, gives $\gamma tab/4$ at each node.

**Assembly and numbering.** Node $i$ owns the global dofs $U_i$ (number $2i - 1$) and $V_i$ (number $2i$), and $[K]$ is $2n \times 2n$. The local dofs $2m - 1$, $2m$ of element node $m$ go to the global dofs of the node it is joined to. $K_{IJ}$ is the sum of $k^e_{ij}$ over the elements that contain both global dofs; it is zero if no element contains both.

**Results.** After solving, $\{\epsilon\} = [B]\{d\}$ and $\{\sigma\} = [E]\{\epsilon\}$ give the strains and stresses at any point of an element, from its own nodal displacements. In a Q4, $\epsilon_{xx}$ varies with $y$ and $\epsilon_{yy}$ with $x$, so the stresses vary inside an element and jump between neighbours.

::: note routes | stress in an element
(A) at a point: $\{\sigma\} = [E][B]\{d\}$ with $[B]$ evaluated there. (B) one value for the element: route (A) at its centre. (C) at a node shared by several elements: the value from one of them, or the average of all. Any of them is accepted when it is named and its point stated; check reactions by the resultants of the whole plate.
:::

**Units.** kN and m (stresses in $\mathrm{kN/m^2}$) or N and m ($\mathrm{N/m^2}$); $t$ in m.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Global stiffness entries | Element $[k]$ (often identical elements), a numbered mesh; wanted: $K_{IJ}$. | Dof → node → elements containing both → local positions → sum. Trap: node number taken for dof number. |
| Numbering and connectivity | A mesh without numbers; wanted: node, element and dof numbers, the connectivity table. | Number row by row, nodes of each element anticlockwise from the lower-left corner. |
| Displacement and stress at a point | Nodal displacements of an element; wanted: $u$, $v$, $\sigma$ at $(x_1, y_1)$. | $N_i$ and $[B]$ at the point, then $[E]$. Trap: global coordinates in $N_i$; the factor $(1 - \nu)/2$. |
| Element stiffness | $a$, $b$, $E$, $\nu$, $t$; wanted: entries of $[k]$. | $s_1$ to $s_{12}$ or two integrals. Trap: plane stress and plane strain mixed. |
| Nodal loads | Edge load or body force; wanted: $\{r\}$. | Equal shares for uniform loads. Trap: traction per area against load per length. |
| Explain | Plane stress against plane strain; how to obtain $\sigma$ at a point; why Q4 is stiff in bending. | Section 9.4. |

::: note howto | the steps for a plane stress question
1 units and thickness · 2 node and dof numbers, connectivity · 3 $[E]$, plane stress or strain · 4 $[k]$: $s_1$ to $s_{12}$, or given · 5 loads: edge loads and body forces · 6 assemble: $K_{IJ} = \sum k^e_{ij}$ · 7 strike the restrained dofs · 8 solve (by computer beyond a few unknowns) · 9 $\{\epsilon\} = [B]\{d\}$, $\{\sigma\} = [E]\{\epsilon\}$ at the point · 10 checks: reactions balance the loads.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. Plane stress, $\sigma_{zz} = 0$: $\{\sigma\} = [E]\{\epsilon\}$ with $[E]$ of (9.2); plane strain, $\epsilon_{zz} = 0$, changes only $[E]$.
2. Two dofs per node, both interpolated by the Q4 functions of Chapter 8.
3. $\{\epsilon\} = [B]\{d\}$, $\{\sigma\} = [E]\{\epsilon\}$, $[k] = t \int [B]^{\mathsf T} [E] [B]\, \mathrm{d}A$, with twelve values $s_i$.
4. The $u$–$u$ block is a heat conductance with $k_x = E/(1 - \nu^2)$ and $k_y = G$; the $v$–$v$ block the same with $k_x$ and $k_y$ swapped; the $u$–$v$ entries do not depend on $a$ or $b$.
5. Checks: symmetry; $u$ entries and $v$ entries of each row add up to zero; a rigid rotation gives zero forces.
6. Loads: $p\ell/2$ per node for a uniform edge load (per unit length), $\gamma tab/4$ for self-weight; only in the direction of the load.
7. $U_i$ is dof $2i - 1$, $V_i$ is $2i$; $K_{IJ}$ sums $k^e_{ij}$ over the elements containing both.
8. Stresses at a point come from that element’s nodes; they vary inside a Q4 and jump between elements.
9. A uniform stress is reproduced exactly (patch test); supports that prevent the Poisson contraction stiffen the model.
10. Coarse Q4 meshes are too stiff in bending (parasitic shear): refine, or use Q8.
