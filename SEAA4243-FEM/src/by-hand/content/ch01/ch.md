---
kind: chapter
chapter: 1
title: Fundamentals
pages: 1–3, 16–17
---

## Intro

**Textbook:** 1D book, Chapter 1 (Basic Concept of Numerical Techniques), §1.1–1.6, and §2.3 (Fundamental of Galerkin WRM). **Course:** Week 1, CLO1.

Every calculation in this book turns a differential equation into simultaneous algebraic equations, $[k]\{d\} = \{r\}$. This chapter shows how, on a bar under axial load, with the textbook’s two basic routes (collocation and the weighted residual method) and with the Galerkin form that every later chapter uses. It also collects the general ideas that questions ask about in words: the residual, shape functions and degrees of freedom, essential and natural boundary conditions, the procedure, and what more elements improve. Textbook Exercises 1 and 2 ask for these directly; in the examination papers they appear inside the element questions of Chapters 2–9.

## What you must know

::: note textbook | 1D book
§1.2 sets up the bar problem, Eqs. (1.1)–(1.3), and the basic numerical technique (collocation) with Worked Example 1.1; §1.3 the basic weighted residual method with Worked Example 1.2; §2.3 lists how the Galerkin method differs; §2.4–2.5 the shape functions and the discretisation.
:::

**The model problem.** A bar of length $L$ and axial rigidity $EA$ carries a distributed axial load $q(x)$ (force per unit length) and an end load $P$. Equilibrium of a short piece with $N = EA\,\mathrm{d}u/\mathrm{d}x$ gives the ordinary differential equation (ODE) and its two boundary conditions:

$$
\begin{aligned}
EA\,\frac{\mathrm{d}^2 u}{\mathrm{d}x^2} + q = 0 \quad (0 < x < L), \qquad u(0) = 0, \qquad EA\,\frac{\mathrm{d}u}{\mathrm{d}x}\bigg|_{x=L} = P. && \text{(1.1)}
\end{aligned}
$$

For a uniform $q$ two integrations give the exact solution

$$
\begin{aligned}
u = \frac{(P + qL)\,x - qx^2/2}{EA}, \qquad N = EA\,\frac{\mathrm{d}u}{\mathrm{d}x} = P + q(L - x). && \text{(1.2)}
\end{aligned}
$$

Equation (1.1) is the *strong form* (the textbook’s strong statement): it must hold at every point, so $u$ must be twice differentiable.

**Trial function and residual.** A numerical method assumes $u \approx \sum a_i \phi_i(x)$, the textbook’s “guessed function”, for example $u = a_1 + a_2 x + a_3 x^2$. Substituted in the ODE it leaves the *residual*

$$
\begin{aligned}
R(x) = EA\,\frac{\mathrm{d}^2 u}{\mathrm{d}x^2} + q, && \text{(1.3)}
\end{aligned}
$$

which vanishes everywhere only if the trial family contains the exact solution. The $n$ unknowns $a_i$ come from $n$ equations: the boundary conditions, and conditions that make $R$ small. The three routes differ in those conditions:

| | **Collocation** (§1.2) | **Basic WRM** (§1.3) | **Galerkin** (§2.3; Chapters 2–9) |
|:--|:--|:--|:--|
| Domain equations | $R(x_k) = 0$ at chosen points | $\int_0^L w_k R\,\mathrm{d}x = 0$, $w_k = 1,\ x,\ x^2, \ldots$ | weak form (1.4), weights $=$ trial functions |
| $u(0) = 0$ | an algebraic row | an algebraic row | built into the trial function; row struck |
| $EA\,u'(L) = P$ | an algebraic row | an algebraic row | enters the right-hand side as $w(L)P$ |
| Derivatives | $u''$ | $u''$ | $u'$ only |
| Matrix | not symmetric | not symmetric | symmetric |

::: note keypoint | when every route is exact
If the exact solution lies in the trial family, every route returns it and $R \equiv 0$. The routes differ only when the family cannot hold the exact solution (Examples 1.2 and 1.3).
:::

**Weak form.** Multiply the ODE by a weight $w$ that vanishes where $u$ is prescribed, $w(0) = 0$, integrate over the bar, and integrate by parts:

$$
\begin{aligned}
\int_0^L EA\,\frac{\mathrm{d}u}{\mathrm{d}x}\,\frac{\mathrm{d}w}{\mathrm{d}x}\,\mathrm{d}x = \int_0^L q\,w\,\mathrm{d}x + w(L)\,P. && \text{(1.4)}
\end{aligned}
$$

One derivative has moved from $u$ to $w$, so linear functions become admissible, and the force condition appears by itself in the boundary term. With $u = \sum a_j \phi_j$ and $w = \phi_i$ this is $[k]\{a\} = \{q\} + \{b\}$ with $k_{ij} = \int EA\,\phi_i' \phi_j'\,\mathrm{d}x$ (symmetric), $q_i = \int q\,\phi_i\,\mathrm{d}x$ and $b_i = \phi_i(L)\,P$.

**From the WRM to the finite element method** (textbook §2.3). (1) The trial function is written with shape functions and nodal degrees of freedom (dofs), $u = N_1 u_1 + N_2 u_2$, instead of constants $a_i$. (2) Integration by parts gives the weak form and brings in the natural boundary condition. (3) The essential boundary condition is imposed after assembly, by striking rows. Weights equal to the shape functions give the Bubnov–Galerkin method used in this book; other weights, such as the $1$, $x$, $x^2$ of the basic WRM, give a Petrov–Galerkin method.

**Shape functions and dofs.** For a two-node element from $x_1$ to $x_2$ ($h = x_2 - x_1$), $N_1 = (x_2 - x)/h$ and $N_2 = (x - x_1)/h$. Every set of shape functions with one value per node (bar, truss, heat and plane elements) passes two tests: $N_i(x_j) = \delta_{ij}$ (1 at its own node, 0 at the others) and $\sum N_i = 1$. The beam’s Hermite functions also carry slopes, and pass the value-and-slope versions instead, such as $N_1 + N_3 = 1$ (Chapter 3).

**Boundary conditions.** An *essential* (displacement, geometric) condition prescribes the primary variable $u$; it is built into the trial function or imposed by striking a row, and the struck row later gives the reaction. A *natural* (force) condition prescribes the secondary variable $EA\,\mathrm{d}u/\mathrm{d}x$; it enters through the boundary term, $\{b\}$, and a Galerkin solution meets it only approximately.

**Units.** The coefficients carry units: in $u = a_1 + a_2 x + a_3 x^2$ with $u$ and $x$ in m, $a_1$ is in m, $a_2$ is dimensionless and $a_3$ is in $\mathrm{m^{-1}}$. A sine or cosine needs a dimensionless argument, in radians (Example 1.7).

## How this chapter is examined

| Question type | Given and wanted | Plan and the usual trap |
|:--|:--|:--|
| Equivalent algebraic equations | ODE, boundary conditions and a trial function (textbook Exercise 2); wanted: the matrix system by collocation or by the WRM, and its solution. | Boundary rows $\to$ $R(x)$ $\to$ one domain row per remaining unknown $\to$ matrix. Trap: leaving out the boundary rows; sin and cos in degrees. |
| Weak form and Galerkin equations | ODE and boundary conditions; wanted: the weak form, $k_{ij}$, $q_i$, $b_i$. | Multiply by $w$, integrate by parts, read the boundary terms. Trap: the sign of the boundary term; imposing the natural condition as a row. |
| Shape functions | An assumed polynomial and the nodes; wanted: $N_i$ (Examples 2.1 and 8.1). | Nodal conditions $\to$ solve for $a_i$ $\to$ collect the nodal values $\to$ checks. Trap: skipping the checks. |
| Boundary conditions | Explain essential and natural conditions and how each is imposed. | Primary against secondary variable; strike rows; the struck row gives the reaction. |
| Explain | Definitions (textbook Exercise 1), the procedure in words, more elements. | Claim, reason, consequence; Section 1.4. |

::: note howto | the steps for equivalent algebraic equations
1 trial function and its derivatives · 2 essential row, $u(0) = 0$ · 3 natural row, $EA\,u'(L) = P$ · 4 residual $R(x)$ · 5 one domain equation per remaining unknown: $R(x_k) = 0$, or $\int w_k R\,\mathrm{d}x = 0$ · 6 matrix form $[k]\{a\} = \{r\}$ · 7 solve if asked · 8 checks: $R$ after solving; the exact solution where one exists.
:::

The worked examples below follow these steps in order; each example numbers its own steps.

## Key takeaways

1. A numerical method turns the ODE and its boundary conditions into simultaneous algebraic equations; $n$ unknowns need $n$ equations.
2. The residual $R = EA\,u'' + q$ vanishes everywhere only if the trial family contains the exact solution; then every route is exact (textbook Worked Examples 1.1–1.2).
3. Collocation: $R(x_k) = 0$ at chosen points, both boundary conditions as rows; the answer depends on the points.
4. Basic WRM: $\int w_k R\,\mathrm{d}x = 0$ with $w_k = 1,\ x,\ x^2, \ldots$; the equation with $w = 1$ is the overall equilibrium.
5. Galerkin: weights $=$ trial functions, integration by parts, weak form: first derivatives only, symmetric $[k]$, force condition in $\{b\}$.
6. Essential condition ($u$): on the trial function, or by striking the row; the struck row gives the reaction; without it $[K]$ is singular.
7. Natural condition ($EA\,u' = P$): enters through $\{b\}$; a Galerkin solution meets it only approximately.
8. Shape functions: force the polynomial through the nodal values; check $N_i(x_j) = \delta_{ij}$ and $\sum N_i = 1$ (beam: values and slopes, $N_1 + N_3 = 1$).
9. For a bar with constant $EA$ per element and consistent loads, linear elements give exact nodal displacements; refinement improves the forces between the nodes.
10. Check every numerical answer against an exact or converged one: a correct procedure with a poor trial family gives a poor answer.

**Reference.** Tong, P. (1969). Exact solution of certain problems by finite-element method. *AIAA Journal*, 7(1), 178–180.
