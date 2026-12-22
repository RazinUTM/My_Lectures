---
kind: formulas
title: Formula Sheet
pdfpages: 202–205
pages: 196–199
---

## Intro

The formulas that the worked examples use, in the book’s notation and sign conventions. Each is explained, with its assumptions, in the chapter given in brackets; an examination may supply some of them, but knowing what each term means is what earns the marks.

## Fundamentals (Chapter 1)

Bar: $EA\,u'' + q = 0$, $u(0) = 0$ (essential), $EA\,u'(L) = P$ (natural); residual $R = EA\,u'' + q$ for a trial function $u = \sum a_i \phi_i$.

Collocation: $R(x_k) = 0$. Basic WRM: $\int_0^L w_k R\,\mathrm{d}x = 0$, $w_k = 1$, $x$, $x^2, \ldots$; both boundary conditions as rows.

Galerkin weak form ($w = \phi_i$, $w(0) = 0$):

$$
\int_0^L EA\,u'w'\,\mathrm{d}x = \int_0^L qw\,\mathrm{d}x + w(L)P,
$$

$$
k_{ij} = \int_0^L EA\,\phi_i'\phi_j'\,\mathrm{d}x, \qquad q_i = \int_0^L q\,\phi_i\,\mathrm{d}x, \qquad b_i = \phi_i(L)P.
$$

Shape functions: $N_i(x_j) = \delta_{ij}$ and $\sum N_i = 1$. Linear element of length $h$: $N_1 = (x_2 - x)/h$, $N_2 = (x - x_1)/h$.

## Bar element (Chapter 2)

$$
[k]_\text{lin} = \frac{EA}{L} \begin{bmatrix} 1 & -1 \\ -1 & 1 \end{bmatrix}, \qquad
[k]_\text{quad} = \frac{EA}{3L} \begin{bmatrix} 7 & -8 & 1 \\ -8 & 16 & -8 \\ 1 & -8 & 7 \end{bmatrix};
$$

torsion: $GJ$ for $EA$, $\theta$ for $u$ and $T$ for $P$.

Loads on a linear element, $x$ measured from node 1: uniform $\frac{qL}{2}\{1, 1\}$; linear, intensity $q_i$ at node 1 to $q_j$ at node 2: $\frac{L}{6}\{2q_i + q_j,\ q_i + 2q_j\}$; $q = cx^n$: $\left\{\frac{cL^{n+1}}{(n+1)(n+2)},\ \frac{cL^{n+1}}{n+2}\right\}$. Quadratic element, uniform: $\frac{qL}{6}\{1, 4, 1\}$. Body force $f$: $q = fA$.

Results: $\{B\} = [K]\{D\} - \{R\}$ (struck rows), $\{b\}^e = [k]^e\{u\}^e - \{q\}^e$, $N(\text{left}) = -b_1$, $N(\text{right}) = b_2$; strain route $\sigma = E(u_2 - u_1)/L$.

## Beam element (Chapter 3); positive: $w$, $q$ up, $\theta$ anticlockwise, $M$ sagging

$$
N_1 = 1 - \frac{3x^2}{L^2} + \frac{2x^3}{L^3}, \qquad N_2 = x - \frac{2x^2}{L} + \frac{x^3}{L^2},
$$

$$
N_3 = \frac{3x^2}{L^2} - \frac{2x^3}{L^3}, \qquad N_4 = -\frac{x^2}{L} + \frac{x^3}{L^2},
$$

$$
[k] = \frac{EI}{L^3} \begin{bmatrix} 12 & 6L & -12 & 6L \\ 6L & 4L^2 & -6L & 2L^2 \\ -12 & -6L & 12 & -6L \\ 6L & 2L^2 & -6L & 4L^2 \end{bmatrix}.
$$

Equivalent nodal loads $\int_0^L N_k q\,\mathrm{d}x$ at dof $k$, with $x$ measured from node 1; for a uniform $q$, and for a linear load from $q_i$ at node 1 to $q_j$ at node 2:

$$
\left\{ \frac{qL}{2},\ \frac{qL^2}{12},\ \frac{qL}{2},\ -\frac{qL^2}{12} \right\},
$$

$$
\left\{ \frac{L(7q_i + 3q_j)}{20},\ \frac{L^2(3q_i + 2q_j)}{60},\ \frac{L(3q_i + 7q_j)}{20},\ -\frac{L^2(2q_i + 3q_j)}{60} \right\}.
$$

Checks on the nodal loads $q_1$ to $q_4$: $q_1 + q_3 = \int_0^L q\,\mathrm{d}x$, $q_2 + Lq_3 + q_4 = \int_0^L xq\,\mathrm{d}x$.

End actions: $V(0^+) = b_1$, $M(0^+) = -b_2$, $V(L^-) = -b_3$, $M(L^-) = b_4$.

## Plane truss (Chapter 4)

$c = \Delta x/L$, $s = \Delta y/L$ (node 1 to node 2); $\{u'\} = [T]\{u\}$, $[T] = \left[\begin{smallmatrix} c & s & 0 & 0 \\ 0 & 0 & c & s \end{smallmatrix}\right]$;

$$
[k] = \frac{EA}{L} \begin{bmatrix} c^2 & cs & -c^2 & -cs \\ cs & s^2 & -cs & -s^2 \\ -c^2 & -cs & c^2 & cs \\ -cs & -s^2 & cs & s^2 \end{bmatrix},
$$

$$
N = \frac{EA}{L} \bigl[ c\,(u_3 - u_1) + s\,(u_4 - u_2) \bigr] \quad \text{(tension positive)}.
$$

Node $i$: dofs $2i - 1$ ($x$), $2i$ ($y$); member $i \to j$: dof list $[2i - 1,\ 2i,\ 2j - 1,\ 2j]$.

## Plane frame (Chapter 5)

Local $[k']$: bar terms $EA/L$ on $u'$; beam terms $12EI/L^3$, $6EI/L^2$, $4EI/L$, $2EI/L$ on $w'$, $\theta$. $\{d'\} = [T]\{d\}$ with $\boldsymbol{\lambda} = \left[\begin{smallmatrix} c & s & 0 \\ -s & c & 0 \\ 0 & 0 & 1 \end{smallmatrix}\right]$ per node; $[k] = [T]^{\mathsf T}[k'][T]$, $\{r\} = [T]^{\mathsf T}\{q'\}$.

Global entries ($a = EA/L$, $b = 12EI/L^3$, $e = 6EI/L^2$): $k_{11} = c^2 a + s^2 b$, $k_{12} = cs(a - b)$, $k_{13} = -se$, $k_{22} = s^2 a + c^2 b$, $k_{23} = ce$, $k_{33} = 4EI/L$, $k_{36} = 2EI/L$; the other entries by the pattern of Eq. 5.3.

Uniform loads $q$ (along $y'$) and $q_x$ (along $x'$):

$$
\{q'\} = \left\{ \frac{q_x L}{2},\ \frac{qL}{2},\ \frac{qL^2}{12},\ \frac{q_x L}{2},\ \frac{qL}{2},\ -\frac{qL^2}{12} \right\}^{\mathsf T}.
$$

End forces $\{b'\} = [k']\{d'\} - \{q'\}$: $N(0^+) = -b_1'$, $V(0^+) = b_2'$, $M(0^+) = -b_3'$, $N(L^-) = b_4'$, $V(L^-) = -b_5'$, $M(L^-) = b_6'$; $N > 0$ is tension, and $M > 0$ puts the right-hand face in tension, looking from node 1 to node 2. Node $i$: dofs $3i - 2$, $3i - 1$, $3i$.

## Buckling (Chapter 6); $P > 0$ in compression

$$
[k_G] = \frac{1}{30L} \begin{bmatrix} 36 & 3L & -36 & 3L \\ 3L & 4L^2 & -3L & -L^2 \\ -36 & -3L & 36 & -3L \\ 3L & -L^2 & -3L & 4L^2 \end{bmatrix},
$$

$$
\bigl( [K] - P\,[K_G] \bigr) \{D\} = \mathbf{0}, \qquad \det \bigl( [K] - P\,[K_G] \bigr) = 0.
$$

Two free dofs: $aP^2 + bP + c = 0$ with $a = G_{11}G_{22} - G_{12}^2$, $b = -(K_{11}G_{22} + K_{22}G_{11} - 2K_{12}G_{12})$, $c = K_{11}K_{22} - K_{12}^2$; mode $D_2/D_1 = -(K_{11} - PG_{11})/(K_{12} - PG_{12})$.

Euler: $P_E = \pi^2 EI/(KL)^2$, $K = 1$ (pinned–pinned), 2 (fixed–free), 0.699 (fixed–pinned), 0.5 (fixed–fixed). A member with axial force $\alpha P$ contributes $\alpha\,[k_G]$.

## Free vibration (Chapter 7)

$$
[m]_\text{bar} = \frac{\rho AL}{6} \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}, \qquad \det \bigl( [K] - \omega^2 [M] \bigr) = 0,
$$

$$
[m]_\text{beam} = \frac{\rho AL}{420} \begin{bmatrix} 156 & 22L & 54 & -13L \\ 22L & 4L^2 & 13L & -3L^2 \\ 54 & 13L & 156 & -22L \\ -13L & -3L^2 & -22L & 4L^2 \end{bmatrix}.
$$

Two free dofs: as for buckling with $\lambda = \omega^2$ and $[M]$ for $[K_G]$; $f = \omega/2\pi$. With an axial load: $([K] - P[K_G] - \omega^2[M])\boldsymbol{\Phi} = \mathbf{0}$.

Exact: beams $\omega = (\beta L)^2\sqrt{EI/\rho AL^4}$, $\beta L = 1.8751$, 4.6941 (cantilever), $\pi$, $2\pi$ (pinned–pinned), 4.7300, 7.8532 (fixed–fixed); fixed–free bar $\omega = (2n - 1)\pi c/2L$, $c = \sqrt{E/\rho}$.

## Two-dimensional heat transfer (Chapter 8)

$q_x = -k_x\,\partial T/\partial x$, $q_y = -k_y\,\partial T/\partial y$; $[k]\{T\} = \{q\} + \{b\}$, $k_{ij} = t\int_A (k_x N_{i,x} N_{j,x} + k_y N_{i,y} N_{j,y})\,\mathrm{d}A$, with $N_{i,x} = \partial N_i/\partial x$.

T3: $N_i = (\alpha_i + \beta_i x + \gamma_i y)/2A$, $\alpha_i = x_j y_k - x_k y_j$, $\beta_i = y_j - y_k$, $\gamma_i = x_k - x_j$ ($i, j, k$ cyclic, anticlockwise); $[k] = tA(k_x\{\beta\}\{\beta\}^{\mathsf T} + k_y\{\gamma\}\{\gamma\}^{\mathsf T})/(2A)^2$.

Q4 ($a \times b$, nodes anticlockwise from the lower left): $N_1 = \frac{(a-x)(b-y)}{ab}$, $N_2 = \frac{x(b-y)}{ab}$, $N_3 = \frac{xy}{ab}$, $N_4 = \frac{y(a-x)}{ab}$;

$$
[k] = t \begin{bmatrix} s_1 & s_2 & s_3 & s_4 \\ s_2 & s_1 & s_4 & s_3 \\ s_3 & s_4 & s_1 & s_2 \\ s_4 & s_3 & s_2 & s_1 \end{bmatrix},
$$

$$
s_1 = \frac{bk_x}{3a} + \frac{ak_y}{3b}, \quad s_2 = -\frac{bk_x}{3a} + \frac{ak_y}{6b}, \quad s_3 = -\frac{bk_x}{6a} - \frac{ak_y}{6b}, \quad s_4 = \frac{bk_x}{6a} - \frac{ak_y}{3b}.
$$

Loads: source $tQab/4$ per Q4 node, $tQA/3$ per T3 node; inward flux $tq_n\ell/2$ per node of the side. Prescribed $T_j$: strike row and column $j$ and subtract $K_{ij}\bar{T}_j$ from the right-hand sides.

## Plane stress (Chapter 9); $\bar{E} = E/(1 - \nu^2)$

$$
\text{plane stress:}\quad [E] = \bar{E} \begin{bmatrix} 1 & \nu & 0 \\ \nu & 1 & 0 \\ 0 & 0 & \frac{1-\nu}{2} \end{bmatrix},
$$

$$
\text{plane strain:}\quad [E] = \frac{E}{(1 + \nu)(1 - 2\nu)} \begin{bmatrix} 1-\nu & \nu & 0 \\ \nu & 1-\nu & 0 \\ 0 & 0 & \frac{1-2\nu}{2} \end{bmatrix},
$$

$$
[B] = \frac{1}{ab} \begin{bmatrix} -(b-y) & 0 & b-y & 0 & y & 0 & -y & 0 \\ 0 & -(a-x) & 0 & -x & 0 & x & 0 & a-x \\ -(a-x) & -(b-y) & -x & b-y & x & y & a-x & -y \end{bmatrix},
$$

$$
\{\epsilon\} = [B]\{d\}, \qquad \{\sigma\} = [E]\{\epsilon\}.
$$

$[k]$ pattern (Eq. 9.4) with $s_1 = \frac{\bar{E}t}{6ab}[2b^2 + (1-\nu)a^2]$, $s_3 = \frac{\bar{E}t}{12ab}[(1-\nu)a^2 - 4b^2]$, $s_5 = -\frac{\bar{E}t}{12ab}[(1-\nu)a^2 + 2b^2]$, $s_7 = \frac{\bar{E}t}{6ab}[b^2 - (1-\nu)a^2]$; $s_9$, $s_{12}$, $s_{11}$, $s_{10}$ are $s_1$, $s_3$, $s_5$, $s_7$ with $a$ and $b$ swapped; $s_2 = -s_6 = \frac{Et}{8(1-\nu)}$, $s_8 = -s_4 = \frac{\bar{E}t(1-3\nu)}{8}$.

Loads: uniform edge load $p$ (per length) $p\ell/2$ per node; linear $\ell(2p_i + p_j)/6$, $\ell(p_i + 2p_j)/6$; body force $\gamma tab/4$ per node. Node $i$: $U_i$ dof $2i - 1$, $V_i$ dof $2i$.

## Accuracy and checks (Chapter 10)

Exact with consistent loads (bars, trusses, beams, frames): nodal values and the end actions from $\{b\}^e$; the strain-route force of a linear bar element is the mean of the exact force over the element.

Error $\propto h^p$: $p = 4$ for Hermite eigenvalues ($\div 16$ per halving), $p = 2$ for bar frequencies and Q4 nodal values of smooth fields ($\div 4$; less at a clamped corner). Consistent eigenvalues are upper bounds.

$$
Q \approx Q_{h/2} + \frac{Q_{h/2} - Q_h}{2^p - 1}, \qquad 2^p \approx \frac{Q_h - Q_{h/2}}{Q_{h/2} - Q_{h/4}}.
$$

Checks: $[k]$ symmetric, $k_{ii} > 0$; rigid translation, $[k]\{d\} = \mathbf{0}$ (rows add up to zero in each direction); rigid rotation, $[k]\{d\} = \mathbf{0}$, for a beam $k_{i2} + Lk_{i3} + k_{i4} = 0$ (not for $[k_G]$); $\sum q_i$ (translations) $=$ total load; translation entries of $[m]$ add up to $\rho AL$; reactions balance the loads; heat out $=$ heat generated $+$ heat in.

Q4 in pure bending, one element of length $a$ through the full depth $b$: $\theta_\text{Q4}/\theta_\text{exact} = (1 - \nu^2) \big/ \bigl[ 1 + \frac{1-\nu}{2}(a/b)^2 \bigr]$; in a mesh, what governs is the element length over the depth of the member.
