"""
SEAA 4243 Finite Element Method - the axial bar, from a guessed polynomial to finite elements
==============================================================================================

Companion code for the Bar Explorer (1D Bar Element, Parts 1 and 2).

What it does
    Solves the bar equation EA u'' = -q(x) on 0 <= x <= L, fixed at x = 0 and with an end load
    P at x = L (the cantilever bar of the text), in four ways, and compares each with the exact
    solution:
      1. collocation        a global polynomial, the residual forced to zero at points   (1.13)
      2. weighted residual   the same polynomial, the residual weighted by 1, x, x^2 ... (1.26)
      3. linear elements     Galerkin finite elements with two nodes per element          (2.41a)
      4. quadratic elements  Galerkin finite elements with three nodes per element        (2.41b)
    For the elements it also returns the element matrices, the assembled [K] and {R}, the
    support reaction, the end forces of every element and the stresses.

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapters 1 and 2)
    u(x) axial displacement, q(x) distributed axial load (force per length), P end load,
    E Young's modulus, A area, F = EA du/dx axial force, sigma = F/A stress.
        guessed solution  u = a1 + a2 x + a3 x^2 + ...                              (1.5)
        shape functions   linear  N1 = (L-x)/L, N2 = x/L                            (2.16)
                          quadratic (2.20); u = N_i u_i                              (2.12)
        element matrix    k_ij = int EA (dN_i/dx)(dN_j/dx) dx                       (2.37)
        load vector       r_i = q_i + b_i,  q_i = int q N_i dx                       (2.34)
    Units are yours to choose, but keep them consistent (the text uses kN and m).

Run
    python fe_bar.py
        prints Worked Examples 1.1 (collocation), 1.2 (weighted residual) and 2.1 (two linear
        and two quadratic elements), a comparison on a parabolic load where the methods differ,
        and a mesh study; with matplotlib installed it also saves bar_u.png and bar_F.png.

Use in your own work
    from fe_bar import Bar, collocation, wrm, fem
    bar = Bar(E=200e6, A=0.04, L=5.0, P=10.0, q0=2.0, load="uniform")
    res = fem(bar, ne=4, order=1)        # res["U"], res["reaction"], res["b"], res["sigma"]
    print(res["K"]); print(res["U"])

Requires Python 3.8+ and numpy; matplotlib only for the plots.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math

import numpy as np

LOADS = ("uniform", "triangular", "parabolic", "sine")


class Bar:
    """The cantilever bar of the text: fixed at x = 0, end load P at x = L, load q(x) = q0 * shape(x/L).

    load: "uniform" q0 · "triangular" q0 x/L · "parabolic" q0 (x/L)^2 · "sine" q0 sin(pi x / L)
    """

    def __init__(self, E=200e6, A=0.04, L=5.0, P=10.0, q0=2.0, load="uniform"):
        if load not in LOADS:
            raise ValueError(f"load must be one of {LOADS}")
        self.E, self.A, self.L, self.P, self.q0, self.load = float(E), float(A), float(L), float(P), float(q0), load
        self.EA = self.E * self.A

    def q(self, x):
        s = np.asarray(x, dtype=float) / self.L
        return self.q0 * {"uniform": np.ones_like(s), "triangular": s, "parabolic": s ** 2,
                          "sine": np.sin(math.pi * s)}[self.load]

    def total_load(self):
        """The resultant of q over the bar: what the support must carry besides P."""
        return self.q0 * self.L * {"uniform": 1.0, "triangular": 0.5, "parabolic": 1.0 / 3.0, "sine": 2.0 / math.pi}[self.load]

    # ---- exact solution: F(x) = P + int_x^L q ds, u(x) = int_0^x F/EA ds -----------------
    def force(self, x):
        x = np.asarray(x, dtype=float); L, q0, s = self.L, self.q0, x / self.L
        rest = {"uniform": q0 * (L - x), "triangular": q0 * L * (1 - s ** 2) / 2,
                "parabolic": q0 * L * (1 - s ** 3) / 3, "sine": q0 * L / math.pi * (1 + np.cos(math.pi * s))}[self.load]
        return self.P + rest

    def u(self, x):
        x = np.asarray(x, dtype=float); L, q0, s = self.L, self.q0, x / self.L
        quad = {"uniform": q0 * (L * x - x ** 2 / 2), "triangular": q0 * L * (x - x * s ** 2 / 3) / 2,
                "parabolic": q0 * L * (x - x * s ** 3 / 4) / 3,
                "sine": q0 * L / math.pi * (x + L / math.pi * np.sin(math.pi * s))}[self.load]
        return (self.P * x + quad) / self.EA


# ---------------------------------------------------------------------------
# Chapter 1: a global polynomial u = a1 + a2 x + ... + a_{n+1} x^n
# ---------------------------------------------------------------------------
def _gauss(f, a, b, n=12):
    """int_a^b f(x) dx by n-point Gauss-Legendre quadrature (exact for polynomials of degree 2n-1)."""
    t, w = np.polynomial.legendre.leggauss(n)
    x = 0.5 * (b - a) * t + 0.5 * (b + a)
    return 0.5 * (b - a) * np.sum(w * f(x))


def _bc_rows(bar, deg):
    """The two equations every guess must satisfy first: u(0) = 0 (1.7) and EA u'(L) = P (1.8)."""
    r0 = np.zeros(deg + 1); r0[0] = 1.0
    r1 = np.array([0.0] + [bar.EA * j * bar.L ** (j - 1) for j in range(1, deg + 1)])
    return [r0, r1], [0.0, bar.P]


def _residual_row(bar, deg, x):
    """Coefficients of a_j in R(x) = EA u'' + q, without the q: EA j (j-1) x^(j-2)."""
    return np.array([bar.EA * j * (j - 1) * x ** (j - 2) if j >= 2 else 0.0 for j in range(deg + 1)])


def collocation(bar, deg=4, points=None):
    """Basic numerical technique (text Sec. 1.2): force R(x) = 0 at deg - 1 points.

    points: the collocation points (default: equally spaced, x_k = k L / deg, k = 1 ... deg - 1;
    the text's Worked Example 1.1 uses L/3, L/2, 2L/3 for deg = 4). Returns {a, k, r, points}.
    """
    if deg < 2:
        raise ValueError("deg >= 2: a linear guess has no second derivative to put in the residual")
    pts = list(points) if points is not None else [k * bar.L / deg for k in range(1, deg)]
    if len(pts) != deg - 1:
        raise ValueError(f"deg = {deg} needs {deg - 1} collocation points")
    rows, rhs = _bc_rows(bar, deg)
    for x in pts:
        rows.append(_residual_row(bar, deg, x)); rhs.append(-float(bar.q(x)))
    k, r = np.array(rows), np.array(rhs)
    return {"a": np.linalg.solve(k, r), "k": k, "r": r, "points": pts}


def wrm(bar, deg=4):
    """Weighted residual method (text Sec. 1.3): int_0^L x^m R(x) dx = 0 for m = 0 ... deg - 2.

    Returns {a, k, r}. The first weight, 1, makes the support reaction exact (see reaction())."""
    if deg < 2:
        raise ValueError("deg >= 2")
    rows, rhs = _bc_rows(bar, deg)
    for m in range(deg - 1):
        # int_0^L x^m EA j (j-1) x^(j-2) dx = EA j (j-1) L^(m+j-1) / (m+j-1)   (the text's (1.24))
        rows.append(np.array([bar.EA * j * (j - 1) * bar.L ** (m + j - 1) / (m + j - 1) if j >= 2 else 0.0
                              for j in range(deg + 1)]))
        rhs.append(-_gauss(lambda x: x ** m * bar.q(x), 0, bar.L))
    k, r = np.array(rows), np.array(rhs)
    return {"a": np.linalg.solve(k, r), "k": k, "r": r}


def poly_u(a, x):
    """u(x) of a guessed polynomial with coefficients a1, a2, ... (a[0] = a1)."""
    x = np.asarray(x, dtype=float)
    return sum(c * x ** j for j, c in enumerate(a))


def poly_F(bar, a, x):
    """Axial force EA du/dx of the guessed polynomial."""
    x = np.asarray(x, dtype=float)
    return bar.EA * sum(j * c * x ** (j - 1) for j, c in enumerate(a) if j >= 1)


def reaction(bar, a):
    """Support reaction of a guess: the force the support must supply, EA u'(0) (= P + total load if exact)."""
    return float(poly_F(bar, a, 0.0))


# ---------------------------------------------------------------------------
# Chapter 2: Galerkin finite elements
# ---------------------------------------------------------------------------
def shape_linear(Le, x):
    """N1 = (Le - x)/Le, N2 = x/Le, x measured from node 1 (2.16)."""
    return np.array([(Le - x) / Le, x / Le])


def dshape_linear(Le, x=None):
    return np.array([-1.0 / Le, 1.0 / Le])


def shape_quadratic(Le, x):
    """N1, N2 (mid-node), N3 (2.20): nodes at x = 0, Le/2, Le."""
    return np.array([(Le - 2 * x) * (Le - x) / Le ** 2, 4 * x * (Le - x) / Le ** 2, -x * (Le - 2 * x) / Le ** 2])


def dshape_quadratic(Le, x):
    return np.array([(4 * x - 3 * Le) / Le ** 2, (4 * Le - 8 * x) / Le ** 2, (4 * x - Le) / Le ** 2])


def k_linear(EA, Le):
    """(2.41a): EA/L [[1, -1], [-1, 1]]."""
    return EA / Le * np.array([[1.0, -1.0], [-1.0, 1.0]])


def k_quadratic(EA, Le):
    """(2.41b): EA/(3L) [[7, -8, 1], [-8, 16, -8], [1, -8, 7]]."""
    return EA / (3 * Le) * np.array([[7.0, -8.0, 1.0], [-8.0, 16.0, -8.0], [1.0, -8.0, 7.0]])


def q_element(bar, x1, Le, order):
    """Equivalent nodal loads q_i = int q N_i dx over one element starting at x1 (2.34)."""
    N = shape_linear if order == 1 else shape_quadratic
    t, w = np.polynomial.legendre.leggauss(8)
    xs = 0.5 * Le * (t + 1)
    return np.array([0.5 * Le * np.sum(w * bar.q(x1 + xs) * N(Le, xs)[i]) for i in range(order + 1)])


def fem(bar, ne=2, order=1):
    """Galerkin solution with ne equal elements of the given order (1 linear, 2 quadratic).

    Global dofs are numbered from x = 0, as in the text's Fig. 2.6: U1 at the support.
    Returns a dict:
      x (nodes), conn (global dofs of each element, 0-based), k (element matrices), q (element loads),
      K, R (assembled, before the support is imposed), U (all nodal displacements, U[0] = 0),
      reaction (B1 of the text, negative = acts towards -x), b (end forces of each element, b = k u - q,
      the text's (2.67)), sigma (b / A at the element ends), F_mid (EA du/dx at each element's middle).
    """
    Le = bar.L / ne; nn = ne * order + 1
    x = np.linspace(0, bar.L, nn)
    kfun = k_linear if order == 1 else k_quadratic
    conn, ks, qs = [], [], []
    K = np.zeros((nn, nn)); R = np.zeros(nn)
    for e in range(ne):
        d = list(range(e * order, e * order + order + 1)); conn.append(d)
        ke = kfun(bar.EA, Le); qe = q_element(bar, x[d[0]], Le, order)
        ks.append(ke); qs.append(qe)
        K[np.ix_(d, d)] += ke; R[d] += qe
    R[-1] += bar.P                       # the end load is a boundary term b at the last node
    free = list(range(1, nn))            # U1 = 0: strike row and column 1 (row-column condensation, 2.52)
    U = np.zeros(nn)
    U[free] = np.linalg.solve(K[np.ix_(free, free)], R[free])
    reaction = float(K[0] @ U - R[0])    # the struck row, evaluated afterwards: B1 = K1j Uj - R1
    b = [ks[e] @ U[conn[e]] - qs[e] for e in range(ne)]
    dN = dshape_linear if order == 1 else dshape_quadratic
    F_mid = [bar.EA * float(dN(Le, Le / 2) @ U[conn[e]]) for e in range(ne)]
    return {"x": x, "conn": conn, "k": ks, "q": qs, "K": K, "R": R, "U": U, "reaction": reaction,
            "b": b, "sigma": [be / bar.A for be in b], "F_mid": F_mid, "Le": Le, "order": order}


def fem_u(bar, res, xs):
    """u at any points xs, interpolated with the shape functions of the element that contains each point."""
    out = []
    for xv in np.atleast_1d(xs):
        e = min(int(xv // res["Le"]), len(res["conn"]) - 1)
        loc = xv - e * res["Le"]
        N = (shape_linear if res["order"] == 1 else shape_quadratic)(res["Le"], loc)
        out.append(float(N @ res["U"][res["conn"][e]]))
    return np.array(out)


def fem_F(bar, res, xs):
    """Axial force EA du/dx at any points (constant inside a linear element, linear inside a quadratic one)."""
    out = []
    for xv in np.atleast_1d(xs):
        e = min(int(xv // res["Le"]), len(res["conn"]) - 1)
        loc = xv - e * res["Le"]
        dN = (dshape_linear if res["order"] == 1 else dshape_quadratic)(res["Le"], loc)
        out.append(bar.EA * float(dN @ res["U"][res["conn"][e]]))
    return np.array(out)


def print_matrix(M, scale=1.0, name="[K]"):
    print(f"{name} (x {scale:g}):")
    for row in np.atleast_2d(M) / scale:
        print("  " + "  ".join(f"{v:9.4f}" for v in row))


def plot(bar, results, filename_u="bar_u.png", filename_F="bar_F.png"):
    """u(x) and F(x) of the exact solution and of each result in results = [(label, kind, res)]."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plots)")
        return
    xs = np.linspace(0, bar.L, 201)
    for fname, ex, lab, approx in ((filename_u, bar.u, "u(x)", "u"), (filename_F, bar.force, "F(x)", "F")):
        fig, ax = plt.subplots(figsize=(6.4, 3.6))
        ax.plot(xs, ex(xs), "k-", lw=2, label="exact")
        for label, kind, res in results:
            if kind == "poly":
                ys = poly_u(res["a"], xs) if approx == "u" else poly_F(bar, res["a"], xs)
            else:
                ys = fem_u(bar, res, xs) if approx == "u" else fem_F(bar, res, xs)
            ax.plot(xs, ys, "--", lw=1.6, label=label)
        ax.set_xlabel("x"); ax.set_ylabel(lab); ax.grid(alpha=0.3); ax.legend()
        fig.tight_layout(); fig.savefig(fname, dpi=150); plt.close(fig)
        print(f"  saved {fname}")


if __name__ == "__main__":
    np.set_printoptions(linewidth=110)
    bar = Bar()           # Worked Examples 1.1, 1.2, 2.1: E = 200e6 kN/m2, A = 0.04 m2, L = 5 m, P = 10 kN, q = 2 kN/m
    print("Cantilever bar, EA =", f"{bar.EA:.3g} kN, L = {bar.L} m, P = {bar.P} kN, q = {bar.q0} kN/m (uniform)")
    print(f"  exact u(L) = {bar.u(bar.L):.4e} m, reaction = {bar.P + bar.total_load():.2f} kN")

    print("\nWorked Example 1.1: collocation, quartic guess, points L/3, L/2, 2L/3")
    c = collocation(bar, 4, points=[bar.L / 3, bar.L / 2, 2 * bar.L / 3])
    print_matrix(c["k"], 1.0, "[k]")
    print("  {r} =", c["r"])
    print("  a1..a5 =", np.array2string(c["a"], precision=4), "  (text Table 1.1: 0, 2.5e-6, -1.25e-7, 0, 0)")
    print("  u at x = 1, 2, 3, 4:", np.array2string(poly_u(c["a"], [1, 2, 3, 4]), precision=4), "  (2.38e-6, 4.5e-6, 6.38e-6, 8e-6)")

    print("\nWorked Example 1.2: weighted residual, weights 1, x, x^2")
    w = wrm(bar, 4)
    print_matrix(w["k"], 1.0, "[k]")
    print("  {r} =", np.array2string(w["r"], precision=2), "  (text (1.27): 0, 10, -10, -25, -83.33)")
    print("  a1..a5 =", np.array2string(w["a"], precision=4))

    print("\nWorked Example 2.1(a): two linear elements")
    f1 = fem(bar, 2, 1)
    print_matrix(f1["k"][0], 1e6, "[k] of each element")
    print("  {q} of each element =", f1["q"][0], "kN")
    print_matrix(f1["K"], 1e6, "[K] assembled")
    print("  {R} =", f1["R"], " (+ B1 at node 1)")
    print("  U =", np.array2string(f1["U"], precision=4), "  (text (2.62): 0, 5.47e-6, 9.38e-6)")
    print(f"  reaction B1 = {f1['reaction']:.2f} kN  (text (2.64): -20)")
    for e in range(2):
        print(f"  element {e + 1}: b = {np.array2string(f1['b'][e], precision=2)} kN, sigma = {np.array2string(f1['sigma'][e], precision=1)} kN/m2,"
              f" EA du/dx = {f1['F_mid'][e]:.2f} kN")

    print("\nWorked Example 2.1(b): two quadratic elements")
    f2 = fem(bar, 2, 2)
    print_matrix(f2["k"][0], 1e6, "[k] of each element")
    print("  {q} of each element =", np.array2string(f2["q"][0], precision=4), "kN  (qL/6, 2qL/3, qL/6)")
    print("  U =", np.array2string(f2["U"], precision=4))
    print("  exact at the same x:", np.array2string(bar.u(f2["x"]), precision=4))
    print(f"  reaction B1 = {f2['reaction']:.2f} kN")

    print("\nWhen the guess cannot hold the exact solution: parabolic load q = 2 (x/L)^2, quadratic guess")
    bp = Bar(load="parabolic")
    for name, s in (("collocation at L/2", collocation(bp, 2)), ("weighted residual", wrm(bp, 2))):
        print(f"  {name:20s} u(L) = {poly_u(s['a'], bp.L):.4e} m, reaction = {reaction(bp, s['a']):.3f} kN")
    print(f"  {'exact':20s} u(L) = {bp.u(bp.L):.4e} m, reaction = {bp.P + bp.total_load():.3f} kN")

    print("\nMesh study, sine load q = 2 sin(pi x / L), linear elements")
    bs = Bar(load="sine")
    print(f"  exact: u(L) = {bs.u(bs.L):.6e} m, u(0.3L) = {bs.u(0.3 * bs.L):.6e} m, F(0) = {bs.force(0.0):.4f} kN")
    print("  ne   u(L)          u(0.3L)       F at x=0 from EA du/dx   -b1 of element 1")
    for ne in (1, 2, 4, 8, 16):
        r1 = fem(bs, ne, 1)
        print(f"  {ne:2d}   {r1['U'][-1]:.6e}  {fem_u(bs, r1, [0.3 * bs.L])[0]:.6e}  {fem_F(bs, r1, [0.0])[0]:10.4f}"
              f"               {-r1['b'][0][0]:8.4f}")
    print("  The nodal displacements and the end forces b = k u - q are exact on every mesh; between the nodes,")
    print("  u and EA du/dx are not, and they converge as the mesh is refined.")

    plot(bar, [("collocation (deg 4)", "poly", c), ("2 linear elements", "fem", f1)])

    # ---- your problem: edit and run -------------------------------------
    # mine = Bar(E=..., A=..., L=..., P=..., q0=..., load="uniform")
    # res = fem(mine, ne=4, order=1)
    # print_matrix(res["K"], 1e6); print(res["U"]); print(res["reaction"])
