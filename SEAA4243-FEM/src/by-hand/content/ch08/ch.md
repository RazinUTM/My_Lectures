---
kind: chapter
chapter: 8
title: Two-Dimensional Heat Transfer
pages: 148–150, 164
---

## Intro

**Textbook:** 2D book, Chapter 2, §2.1–2.4 (Scalar Element: Heat Transfer). **Course:** Weeks 9–11.

A plate heated at some edges and cooled at others conducts heat from hot to cold, and its temperature $T(x, y)$ settles to a steady field. Temperature is a scalar, so each node of a heat element carries a single dof, and the finite element method turns the field equation into $[k]\{T\} = \{r\}$, in which $[k]$ is the conductance matrix. The examination asks for the shape functions of a three-node or a four-node element, the conductance matrix in terms of $k$, $a$ and $b$, the nodal heat loads, the assembly of identical elements, the essential boundary conditions, and the temperature at a point.

## What you must know

**The physical picture.** Heat flows down the temperature gradient. Fourier’s law gives the heat flux ($\mathrm{W/m^2}$) in each direction,

$$
\begin{aligned}
q_x = -k_x \frac{\partial T}{\partial x}, \qquad q_y = -k_y \frac{\partial T}{\partial y}, && \text{(8.1)}
\end{aligned}
$$

in which $k_x$ and $k_y$ are the thermal conductivities, W/(m K). In the steady state the heat that flows out of a small piece of the plate equals the heat generated inside it, which gives the governing equation (2D book, Eq. 2.11)

$$
\begin{aligned}
\frac{\partial}{\partial x}\left( k_x \frac{\partial T}{\partial x} \right) + \frac{\partial}{\partial y}\left( k_y \frac{\partial T}{\partial y} \right) + Q = 0, && \text{(8.2)}
\end{aligned}
$$

in which $Q$ is the heat generated per unit volume, $\mathrm{W/m^3}$.

::: note textbook | 2D book
§2.1 derives the equation and the boundary conditions; §2.2 the shape functions of the four-node (Q4) and eight-node elements, the Galerkin formulation and the conductance matrix, Eq. (2.49); §2.3 a worked example (Example 8.7 here). The 2026 revision corrects the conductivity of that example to $k = 300$ W/(m °C), the value its matrices use.
:::

**Boundary conditions.** Each part of the boundary has one of two conditions. An *essential* condition prescribes the temperature, $T = \bar{T}$. A *natural* condition prescribes the inward heat flux $q_n$ ($\mathrm{W/m^2}$); an insulated edge has $q_n = 0$.

**The finite element equation.** The Galerkin method applied to (8.2), with one integration by parts, gives for each element

$$
\begin{aligned}
[k]\{T\} &= \{q\} + \{b\} = \{r\}, \\
k_{ij} &= t \int_A \left( k_x \frac{\partial N_i}{\partial x} \frac{\partial N_j}{\partial x} + k_y \frac{\partial N_i}{\partial y} \frac{\partial N_j}{\partial y} \right) \mathrm{d}A, && \text{(8.3)}
\end{aligned}
$$

in which $t$ is the thickness, $\{q\} = t \int_A \{N\} Q\, \mathrm{d}A$ is the heat generated and $\{b\} = t \int_s \{N\} q_n\, \mathrm{d}s$ the heat entering through the element’s boundary. $[k]$ is in W/K, the loads in W. The textbook’s matrices are for unit thickness.

::figure 8.1

**The three-node triangle (T3).** With $T = a_1 + a_2 x + a_3 y$ the temperature is a plane over the element. Its shape functions are $N_i = (\alpha_i + \beta_i x + \gamma_i y)/2A$, in which $2A = (x_2 - x_1)(y_3 - y_1) - (x_3 - x_1)(y_2 - y_1)$ is twice the area for nodes numbered anticlockwise, and, with $i, j, k$ in cyclic order, $\alpha_i = x_j y_k - x_k y_j$, $\beta_i = y_j - y_k$, $\gamma_i = x_k - x_j$. The derivatives are constants, so

$$
\begin{aligned}
[k] = tA \bigl( k_x \{\beta\}\{\beta\}^{\mathsf T} + k_y \{\gamma\}\{\gamma\}^{\mathsf T} \bigr)/(2A)^2. && \text{(8.4)}
\end{aligned}
$$

**The four-node rectangle (Q4).** With $T = a_1 + a_2 x + a_3 y + a_4 xy$ on an element of width $a$ and height $b$ (Figure 8.1a),

$$
\begin{aligned}
N_1 = \frac{(a - x)(b - y)}{ab}, \quad N_2 = \frac{x(b - y)}{ab}, \quad N_3 = \frac{xy}{ab}, \quad N_4 = \frac{y(a - x)}{ab}, && \text{(8.5)}
\end{aligned}
$$

and the integrals in (8.3) give (2D book, Eq. 2.49)

$$
\begin{aligned}
[k] = t \begin{bmatrix} s_1 & s_2 & s_3 & s_4 \\ s_2 & s_1 & s_4 & s_3 \\ s_3 & s_4 & s_1 & s_2 \\ s_4 & s_3 & s_2 & s_1 \end{bmatrix}, \qquad
\begin{aligned}
s_1 &= \frac{b k_x}{3a} + \frac{a k_y}{3b}, & s_2 &= -\frac{b k_x}{3a} + \frac{a k_y}{6b}, \\
s_3 &= -\frac{b k_x}{6a} - \frac{a k_y}{6b}, & s_4 &= \frac{b k_x}{6a} - \frac{a k_y}{3b}.
\end{aligned} && \text{(8.6)}
\end{aligned}
$$

$s_1$ is the diagonal, $s_2$ couples the two nodes of a horizontal side (1–2, 3–4), $s_4$ those of a vertical side (1–4, 2–3), and $s_3$ the diagonal pairs (1–3, 2–4). In $s_2$ and $s_4$, $k_x$ goes with $b/a$ and $k_y$ with $a/b$.

::: note keypoint | checks on $[k]$
$[k]$ is symmetric and every row adds up to zero: a uniform temperature conducts no heat. For a square with $k_x = k_y = k$: $s_1 = 2k/3$, $s_2 = s_4 = -k/6$, $s_3 = -k/3$, whatever the size of the square.
:::

**Loads.** A uniform $Q$ is shared equally among the nodes: $tQab/4$ at each node of a Q4 and $tQA/3$ at each node of a T3. A uniform inward flux $q_n$ on a side of length $\ell$ gives $t q_n \ell/2$ at each of the two nodes of that side. An insulated side gives nothing.

**Solution and results.** Assemble $[K]$ and $\{R\}$ as for bars, strike the rows and columns of the nodes with prescribed temperatures, subtracting $K_{ij}\bar{T}_j$ from the right-hand side of every remaining equation, and solve. The struck rows give the heat that leaves or enters at those nodes, $[K]\{T\} - \{R\}$. Inside an element, $T(x, y) = \sum N_i T_i$ and the flux follows from (8.1) with the derivatives of $N_i$.

::: note routes | heat through a boundary
(A) the struck rows, $[K]\{T\} - \{R\}$ at the nodes of prescribed temperature. (B) the overall balance: heat generated plus heat entering equals heat leaving; (A) and (B) agree exactly. (C) Fourier’s law along each element side, $-k\,\partial T/\partial n$ times the side length and $t$: approximate, from the element’s gradient. Any of them is accepted; name it.
:::

**Units.** W, m and K, or °C: every row of $[k]$ adds up to zero, so $[k]\{T\}$ depends only on temperature differences. $Q$ in $\mathrm{W/m^3}$ is multiplied by $t$; a heat source given in $\mathrm{W/m^2}$, per unit area of the plate, already contains the thickness.

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Shape functions | Node coordinates and the interpolation polynomial; wanted: $N_i$. | Nodal conditions, solve for $a_i$, collect the $T_i$. Trap: no check of $N_i = 1$ at node $i$ and 0 at the others. |
| Conductance matrix | $a$, $b$, $k_x$, $k_y$ (and $t$); wanted: $[k]$, often in terms of $k$. | $s_1$ to $s_4$ and the pattern of (8.6). Trap: $b/a$ and $a/b$ swapped. |
| Heat loads | $Q$ or $q_n$ on an element; wanted: $\{r\}$. | Equal shares. Trap: $Q$ in $\mathrm{W/m^2}$ against $\mathrm{W/m^3}$. |
| Assembly and solution | Identical elements, prescribed temperatures, insulated edges; wanted: the free nodal temperatures. | $K_{ii}$ is $s_1$ times the number of elements at node $i$; strike the fixed nodes; use symmetry. |
| Temperature at a point | Nodal temperatures; wanted: $T(x, y)$, sometimes the flux. | Find the element, use its local coordinates. Trap: global $x$, $y$ in $N_i$. |
| Explain | Imposing $T = \bar{T}$; insulated edges; why a row adds up to zero. | Section 8.4. |

::: note howto | the steps for a heat question
1 units and thickness · 2 nodes, elements, local node order (anticlockwise) · 3 $[k]$ of each element: $s_1$ to $s_4$, or (8.4) · 4 $\{r\}$ from $Q$ and $q_n$ · 5 assemble · 6 strike the prescribed temperatures, subtract $K_{ij}\bar{T}_j$ from the right · 7 solve, using symmetry · 8 heat flows at the fixed nodes · 9 $T$ and $q$ at a point · 10 checks: row sums, energy balance.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. Steady conduction: $\partial_x (k_x \partial_x T) + \partial_y (k_y \partial_y T) + Q = 0$; essential $T = \bar{T}$, natural $q_n$ (insulated: $q_n = 0$).
2. Element equation $[k]\{T\} = \{q\} + \{b\}$; $k_{ij} = t \int (k_x N_{i,x} N_{j,x} + k_y N_{i,y} N_{j,y})\mathrm{d}A$; one dof (temperature) per node.
3. T3: $N_i$ from $T = a_1 + a_2 x + a_3 y$; constant gradient; $[k] = tA(k_x \beta\beta^{\mathsf T} + k_y \gamma\gamma^{\mathsf T})/(2A)^2$.
4. Q4: $N_1 = (a - x)(b - y)/ab, \ldots$; $[k] = t[s_1\ s_2\ s_3\ s_4; \ldots]$; for a square with $k_x = k_y$: $2k/3$, $-k/6$, $-k/3$, $-k/6$.
5. Every row of $[k]$ adds up to zero; $N_i = 1$ at node $i$, 0 at the others, $\sum N_i = 1$.
6. Uniform loads in equal shares: $tQab/4$ (Q4), $tQA/3$ (T3), $t q_n \ell/2$ per side node; insulated sides give nothing; $\mathrm{W/m^2}$ sources already contain $t$.
7. Identical elements: $K_{ii} = s_1 \times$ (elements at $i$); a shared side adds twice.
8. Prescribed temperatures: strike rows and columns, subtract $K_{ij}\bar{T}_j$ from the right; the struck rows give the heat flows, which must balance the heat put in.
9. $T(x, y) = \sum N_i T_i$ in local coordinates; $q = -k\nabla T$ from the derivatives of $N_i$.
10. Linear fields are reproduced exactly; smooth curved fields converge as $h^2$ (more slowly near re-entrant corners), and the error is not one-sided. Use symmetry; keep elements near square.
