"""
SEAA 4243 Finite Element Method - buckling of beams and columns with Hermite beam elements
===========================================================================================

Companion code for the Buckling Explorer (1D Beam Element, Week 6).

What it does
    Finds the buckling (critical) loads P and the buckling modes {d} of a straight column of
    flexural stiffness EI and length L under a constant axial compression P (text Sec. 5.5):
      * the element stiffness matrix [k] (the beam's, (3.43) = (5.77)) and the stress (geometric)
        stiffness matrix [kG] (5.82), both also integrated numerically from (5.77) and (5.78);
      * assembly of any number of equal elements and the supports of the column ends
        (pinned, fixed or free), imposed by striking rows and columns (row-column condensation);
      * the generalized eigenproblem ([K] - P[KG]){D} = 0 on the free dofs, solved with numpy
        only (Cholesky of [KG], then the symmetric eigenproblem; numpy.linalg.eig of
        inv([KG])[K], the text's eig([K],[KG]), is used as a cross-check);
      * the characteristic polynomial (5.3)/(5.4) of the reduced problem;
      * the closed-form solutions (critical loads and mode shapes) of the pinned-pinned,
        fixed-free, fixed-pinned and fixed-fixed columns, Euler's P_cr = pi^2 EI / (K L)^2, and a
        mesh study against them.
    It reproduces Worked Example 5.2 (pinned-pinned column, 4 m, two elements) and Table 5.3.

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapter 5)
    w(x) deflection, theta = dw/dx slope (rotation), P constant axial COMPRESSION (positive),
    E Young's modulus, I second moment of area, EI flexural stiffness, Le element length.
        ODE with axial load   EI d4w/dx4 + P d2w/dx2 = q                                (5.70)
        buckling ODE          EI d4w/dx4 + P d2w/dx2 = 0                                (5.71)
        interpolation         w = N1 d1 + N2 d2 + N3 d3 + N4 d4, Hermite N_i of (3.19)   (5.72)
        dofs                  d1 = w1, d2 = theta1, d3 = w2, d4 = theta2   (as in Chapter 3)
        stiffness             k_ij  = int EI N_i'' N_j'' dx                              (5.77)
        stress stiffness      kG_ij = int N_i' N_j' dx  ->  1/(30 Le) [36 3L -36 3L; ...]  (5.78), (5.82)
        eigenproblem          ([k] - P[kG]){d} = 0  ->  |[K] - P[KG]| = 0           (5.76), (5.83), (5.84)
        global dofs           node n carries D(2n-1) = w_n and D(2n) = theta_n         Fig. 5.6(b)
        Euler                 P_cr = pi^2 EI / (K L)^2, K = 1, 2, 0.699, 0.5 for pinned-pinned,
                              fixed-free, fixed-pinned, fixed-fixed
    Units follow the text: kN and m (E in kN/m2, so P is in kN).

Conventions (chosen here; say so when you quote numbers)
    * SIGN OF THE EIGENPROBLEM. The text writes ([k] + P[kG]){d} = 0 in (5.75), (5.76), (5.83),
      (5.84), (5.87), (5.88), Table 5.1 and Exercise 5.1. One integration by parts of the axial
      term gives int N_i P N_j'' dx = [N_i P N_j'] - P int N_i' N_j' dx, i.e. a MINUS sign:
      ([k] - P[kG]){d} = 0, with P > 0 in compression as in (5.70). The text's numbers come from
      Matlab eig([K],[KG]), which solves [K]{d} = P[KG]{d} - the minus form - so its positive P
      ARE the compressive buckling loads. This module uses the minus form throughout; with the
      text's plus sign the same loads come out negative.
    * The column runs along x from node 1 (x = 0) to the last node (x = L); ends = (end at node 1,
      end at the last node). In Fig. 5.6 node 1 is the TOP of the column; "fixed-free" here is
      fixed at node 1 and free at the last node (turn the picture over for a flagpole).
    * Worked Example 5.2 data: E = 200e6 kN/m2 and I = 0.2^4/12 = 1.3333e-4 m4 (a 0.2 m square,
      A = 0.04 m2; the text's 1.33e-4 of Fig. 5.3). The Matlab listing of Sec. 5.7.2 types
      I = 1.333e-4, which gives 2.1448e5 for the third two-element load (2.14e5 at three figures,
      printed 2.15e5); I = 1.3333e-4 gives 2.1454e5 = 2.15e5 and is used here (the printout
      shows both). Three printed values of Table 5.3 (P1 by 8 elements and exact, 1.6449e4 and
      1.6450e4) sit on the rounding edge: the text prints 1.65e4, i.e. it rounded 1.645e4 again;
      at three figures they are 1.64e4. Every printed number of the example is reproduced when
      the four-figure values are rounded to three, as the printout shows.
    * Buckling modes are only defined up to a factor. For printing, the vector is scaled so that
      theta at node 1 is 1 (the text's option ii, Sec. 5.2: "set any of the dofs as unity");
      for plotting, the shape w(x) is scaled so that max |w| = 1 (as Fig. 5.7), with the sign
      chosen so that the first point from node 1 where |w| > 0.5 is positive.

Run
    python fe_buckling.py
        prints Worked Example 5.2 step by step with the text's numbers in brackets (element
        [kG], global [KG], the reduced problem (5.88), the loads (5.89) and Table 5.3), the
        misprints found in the text, Exercise 5.2, the four classical columns against Euler and
        a mesh study; with matplotlib installed it also saves buckling_modes.png (as Fig. 5.7)
        and buckling_convergence.png.

Use in your own work
    from fe_buckling import buckling, exact_loads, mode_shape, print_matrix
    res = buckling(ne=4, EI=26666.67, L=4.0, ends=("fixed", "pinned"))
    print(res["P"][:3])                       # the lowest three buckling loads (kN)
    print(exact_loads(("fixed", "pinned"), 26666.67, 4.0, 3))
    xs, w = mode_shape(res, 0)                # first buckling mode along the column, max |w| = 1
    print_matrix(res["Kr"], 1e4, "[K] reduced"); print_matrix(res["KGr"], 1.0, "[KG] reduced")
    ends: each "pinned" (w held), "fixed" (w and theta held) or "free" (nothing held)

Requires Python 3.8+ and numpy; matplotlib only for the plots.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math

import numpy as np

SUPPORTS = {"pinned": (0,), "fixed": (0, 1), "free": ()}     # local dofs held: 0 = w, 1 = theta
CASES = {"pinned-pinned": ("pinned", "pinned"), "fixed-free": ("fixed", "free"),
         "fixed-pinned": ("fixed", "pinned"), "fixed-fixed": ("fixed", "fixed")}


# ---------------------------------------------------------------------------
# One element: Hermite shape functions (3.19), [k] (5.77), [kG] (5.78), (5.82)
# ---------------------------------------------------------------------------
def shape(Le, x, deriv=0):
    """N1..N4 of (3.19) (or their deriv-th x-derivative) at x measured from node 1; shape (4, len(x)).

    N1 = 1 - 3x^2/L^2 + 2x^3/L^3,  N2 = x - 2x^2/L + x^3/L^2,  N3 = 3x^2/L^2 - 2x^3/L^3,  N4 = -x^2/L + x^3/L^2
    """
    L = float(Le)
    c = np.array([[1.0, 0.0, -3.0 / L ** 2, 2.0 / L ** 3],
                  [0.0, 1.0, -2.0 / L, 1.0 / L ** 2],
                  [0.0, 0.0, 3.0 / L ** 2, -2.0 / L ** 3],
                  [0.0, 0.0, -1.0 / L, 1.0 / L ** 2]])
    x = np.atleast_1d(np.asarray(x, dtype=float))
    out = []
    for row in c:
        p = np.polynomial.polynomial.polyder(row, deriv) if deriv else row
        out.append(np.polynomial.polynomial.polyval(x, p))
    return np.array(out)


def k_beam(EI, Le):
    """Element stiffness (3.43) = (5.77): EI/L^3 [12 6L -12 6L; 6L 4L^2 -6L 2L^2; ...]."""
    L = float(Le)
    return EI / L ** 3 * np.array([[12.0, 6 * L, -12.0, 6 * L],
                                   [6 * L, 4 * L ** 2, -6 * L, 2 * L ** 2],
                                   [-12.0, -6 * L, 12.0, -6 * L],
                                   [6 * L, 2 * L ** 2, -6 * L, 4 * L ** 2]])


def kG_beam(Le):
    """Stress stiffness matrix (5.82): 1/(30L) [36 3L -36 3L; 3L 4L^2 -3L -L^2; -36 -3L 36 -3L; 3L -L^2 -3L 4L^2].

    It does not contain EI: it multiplies the axial load P, which carries the force units."""
    L = float(Le)
    return 1.0 / (30 * L) * np.array([[36.0, 3 * L, -36.0, 3 * L],
                                      [3 * L, 4 * L ** 2, -3 * L, -L ** 2],
                                      [-36.0, -3 * L, 36.0, -3 * L],
                                      [3 * L, -L ** 2, -3 * L, 4 * L ** 2]])


def _gauss_matrix(Le, deriv, ngauss):
    t, wq = np.polynomial.legendre.leggauss(ngauss)
    xs = 0.5 * Le * (t + 1)
    B = shape(Le, xs, deriv)                              # (4, ngauss)
    return 0.5 * Le * (B * wq) @ B.T


def k_integrated(EI, Le, ngauss=3):
    """(5.77) by Gauss quadrature: int EI N_i'' N_j'' dx (exact with 2 or more points)."""
    return EI * _gauss_matrix(Le, 2, ngauss)


def kG_integrated(Le, ngauss=3):
    """(5.78) by Gauss quadrature: int N_i' N_j' dx (N' is quadratic, so 3 points are exact)."""
    return _gauss_matrix(Le, 1, ngauss)


# ---------------------------------------------------------------------------
# Assembly, supports and the eigenproblem (5.83), (5.84)
# ---------------------------------------------------------------------------
def assemble(ne, EI, L):
    """Global [K] and [KG] of ne equal elements over a column of length L; returns K, KG, x_nodes, Le.

    Element e (from 1) connects nodes e and e+1 and its dofs go to D(2e-1) ... D(2e+2), as in the
    text's Matlab: K(1:4,1:4) += k1; K(3:6,3:6) += k2."""
    Le = L / ne
    n = 2 * (ne + 1)
    K, KG = np.zeros((n, n)), np.zeros((n, n))
    ke, kge = k_beam(EI, Le), kG_beam(Le)
    for e in range(ne):
        d = slice(2 * e, 2 * e + 4)
        K[d, d] += ke
        KG[d, d] += kge
    return K, KG, np.linspace(0.0, L, ne + 1), Le


def free_dofs(ne, ends):
    """0-based free dofs once the two column ends are supported (ends = (node 1, last node))."""
    n = 2 * (ne + 1)
    held = [loc for loc in SUPPORTS[ends[0]]] + [n - 2 + loc for loc in SUPPORTS[ends[1]]]
    return [i for i in range(n) if i not in held]


def solve_eigen(Kr, KGr):
    """All P and {d} of ([K] - P[KG]){d} = 0 on the reduced (supported) matrices, P ascending.

    Symmetric reduction: [KG] = C C^T (Cholesky), y = C^T d, then C^-1 [K] C^-T y = P y is an
    ordinary symmetric eigenproblem (numpy.linalg.eigh); d = C^-T y."""
    try:
        C = np.linalg.cholesky(KGr)
    except np.linalg.LinAlgError:
        raise ValueError("[KG] on the free dofs is singular: the column is not supported against rigid-body motion")
    Ci = np.linalg.inv(C)
    P, Y = np.linalg.eigh(Ci @ Kr @ Ci.T)
    return P, Ci.T @ Y


def solve_eigen_inv(Kr, KGr):
    """The same loads from numpy.linalg.eig(inv([KG]) [K]) - what Matlab's eig([K],[KG]) returns."""
    lam = np.linalg.eigvals(np.linalg.solve(KGr, Kr))
    return np.sort(lam.real)


def buckling(ne, EI, L, ends=("pinned", "pinned")):
    """Buckling analysis of a column of ne equal Hermite elements.

    Returns a dict: K, KG (assembled, before supports), free (0-based free dofs), Kr, KGr (reduced),
    P (all buckling loads, ascending), d (mode vectors on the free dofs, one per column, scaled so
    that the first free dof is 1 - or the largest entry, if the first is zero), D (the same vectors
    on all dofs, held dofs = 0; mode_shape gives w(x) with max |w| = 1), x (nodes), Le, ends, EI, L, ne."""
    if ends[0] not in SUPPORTS or ends[1] not in SUPPORTS:
        raise ValueError(f"ends must be two of {tuple(SUPPORTS)}")
    K, KG, x, Le = assemble(ne, EI, L)
    free = free_dofs(ne, ends)
    if not free:
        raise ValueError("no free dofs: use more elements")
    Kr, KGr = K[np.ix_(free, free)], KG[np.ix_(free, free)]
    P, d = solve_eigen(Kr, KGr)
    for j in range(d.shape[1]):                     # option ii of Sec. 5.2: one dof set to unity
        piv = d[0, j] if abs(d[0, j]) > 1e-9 * np.max(np.abs(d[:, j])) else d[np.argmax(np.abs(d[:, j])), j]
        d[:, j] /= piv
    d[np.abs(d) < 1e-12] = 0.0
    D = np.zeros((K.shape[0], len(P)))
    D[free, :] = d
    return {"K": K, "KG": KG, "free": free, "Kr": Kr, "KGr": KGr, "P": P, "d": d, "D": D,
            "x": x, "Le": Le, "ends": tuple(ends), "EI": EI, "L": L, "ne": ne}


def char_poly(Kr, KGr):
    """Coefficients [1, Phi_n, ..., Phi_1] of the monic characteristic polynomial (5.4) of |[K] - P[KG]| = 0.

    det([K] - P[KG]) = det(-[KG]) * (P^n + Phi_n P^(n-1) + ... + Phi_1); its roots are the loads."""
    return np.poly(solve_eigen(Kr, KGr)[0])


def mode_shape(res, j, xs=None, nsub=20):
    """w(x) of buckling mode j (0-based) interpolated with (3.19) inside each element, max |w| = 1."""
    if xs is None:
        xs = np.linspace(0.0, res["L"], res["ne"] * nsub + 1)
    xs = np.asarray(xs, dtype=float)
    Le, D = res["Le"], res["D"][:, j]
    w = np.empty_like(xs)
    for i, xv in enumerate(xs):
        e = min(int(xv // Le), res["ne"] - 1)
        w[i] = float(shape(Le, xv - e * Le)[:, 0] @ D[2 * e:2 * e + 4])
    return xs, _normalise(w)


def _normalise(w):
    w = np.asarray(w, dtype=float) / np.max(np.abs(w))
    first = np.argmax(np.abs(w) > 0.5)
    return w if w[first] > 0 else -w


# ---------------------------------------------------------------------------
# Closed-form solutions of EI w'''' + P w'' = 0, k^2 = P / EI, w = a1 sin kx + a2 cos kx + a3 x + a4
# ---------------------------------------------------------------------------
def char_eq(ends, z):
    """Characteristic equation f(z) = 0 in z = kL = L sqrt(P/EI) of the four classical columns.

    pinned-pinned  sin z = 0             z = n pi
    fixed-free     cos z = 0             z = (2n - 1) pi / 2
    fixed-pinned   sin z - z cos z = 0   (tan z = z)  z = 4.4934, 7.7253, ...
    fixed-fixed    2(1 - cos z) - z sin z = 0         z = 2 pi, 8.9868, 4 pi, ...
    """
    z = np.asarray(z, dtype=float)
    name = "-".join(ends)
    if name == "pinned-pinned":
        return np.sin(z)
    if name == "fixed-free":
        return np.cos(z)
    if name in ("fixed-pinned", "pinned-fixed"):
        return np.sin(z) - z * np.cos(z)
    if name == "fixed-fixed":
        return 2 * (1 - np.cos(z)) - z * np.sin(z)
    raise ValueError(f"no closed form coded for {name}; use one of {tuple(CASES)}")


def exact_z(ends, n=4):
    """The first n roots z = kL of char_eq (sign changes on a fine grid, then bisection)."""
    zs, z0, step = [], 0.3, 0.01
    f0 = char_eq(ends, z0)
    while len(zs) < n:
        z1 = z0 + step
        f1 = char_eq(ends, z1)
        if f0 == 0.0 or f0 * f1 < 0:
            a, b, fa = z0, z1, f0
            for _ in range(60):
                m = 0.5 * (a + b)
                fm = char_eq(ends, m)
                if fa * fm <= 0:
                    b = m
                else:
                    a, fa = m, fm
            zs.append(0.5 * (a + b))
        z0, f0 = z1, f1
    return np.array(zs)


def exact_loads(ends, EI, L, n=4):
    """The first n exact buckling loads P = EI (z/L)^2."""
    return EI * (exact_z(ends, n) / L) ** 2


def effective_length_factor(ends):
    """K of Euler's P_cr = pi^2 EI / (K L)^2 from the first root: K = pi / z1."""
    return math.pi / exact_z(ends, 1)[0]


def euler(EI, L, K=1.0):
    """Euler's critical load pi^2 EI / (K L)^2."""
    return math.pi ** 2 * EI / (K * L) ** 2


def exact_mode(ends, z, L, xs):
    """Exact buckling mode for root z: the null vector of the four end conditions, max |w| = 1.

    pinned: w = 0, w'' = 0 · fixed: w = 0, w' = 0 · free: w'' = 0 and shear EI w''' + P w' = 0."""
    k = z / L

    def rows(x0, kind):
        s, c = math.sin(k * x0), math.cos(k * x0)
        w, w1 = [s, c, x0, 1.0], [k * c, -k * s, 1.0, 0.0]
        w2, shear = [-k * k * s, -k * k * c, 0.0, 0.0], [0.0, 0.0, k * k, 0.0]
        return {"pinned": [w, w2], "fixed": [w, w1], "free": [w2, shear]}[kind]

    B = np.array(rows(0.0, ends[0]) + rows(L, ends[1]))
    a = np.linalg.svd(B)[2][-1]
    xs = np.asarray(xs, dtype=float)
    return _normalise(a[0] * np.sin(k * xs) + a[1] * np.cos(k * xs) + a[2] * xs + a[3])


# ---------------------------------------------------------------------------
# Printing and plotting
# ---------------------------------------------------------------------------
def print_matrix(M, scale=1.0, name="[K]", fmt="{:9.4f}"):
    print(f"{name}" + (f" (x {scale:g}):" if scale != 1.0 else ":"))
    for row in np.atleast_2d(M) / scale:
        print("  " + "  ".join(fmt.format(v) for v in row))


def vec(v, fmt="{:.4g}"):
    return "[" + ", ".join(fmt.format(float(a)) for a in np.atleast_1d(v)) + "]"


def sci(v):
    """A value as the text prints it: three significant figures, x 10^n."""
    return f"{v:.2e}"


def plot(res, nmodes=4, filename_modes="buckling_modes.png", filename_conv="buckling_convergence.png", study=None):
    """Mode shapes of res against the exact ones (like Fig. 5.7) and the error of P1 against ne."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plots)")
        return
    styles = ["-", "--", "-.", ":"]
    zs = exact_z(res["ends"], nmodes)
    fig, ax = plt.subplots(figsize=(5.8, 5.6))
    for j in range(nmodes):
        xs, w = mode_shape(res, j)
        ax.plot(w, xs, styles[j % 4], color="k", lw=1.5, label=f"Mode {j + 1}")
        ax.plot(exact_mode(res["ends"], zs[j], res["L"], xs), xs, "o", ms=2.5, color="C1",
                label="exact" if j == 0 else None, markevery=4)
    ax.axvline(0, color="0.6", lw=0.8)
    ax.set_xlim(-1.05, 1.05); ax.set_xlabel("Magnitude"); ax.set_ylabel("x from node 1 [m]")
    ax.set_title(f"{'-'.join(res['ends'])}, {res['ne']} elements", fontsize=10)
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.02, 0.5)); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(filename_modes, dpi=150); plt.close(fig)
    print(f"  saved {filename_modes}")
    if study:
        fig, ax = plt.subplots(figsize=(5.6, 4.0))
        for name, (nes, errs) in study.items():
            ax.loglog(nes, errs, "o-", label=name)
        ax.set_xlabel("number of elements"); ax.set_ylabel("relative error of P1")
        ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(filename_conv, dpi=150); plt.close(fig)
        print(f"  saved {filename_conv}")


if __name__ == "__main__":
    np.set_printoptions(linewidth=110)
    E, I, L = 200e6, 0.2 ** 4 / 12, 4.0          # Worked Examples 5.1/5.2: kN/m2, m4 (0.2 m square), m
    EI = E * I
    print("Worked Example 5.2: pinned-pinned column, L = 4 m, two elements of 2 m (Fig. 5.6)")
    print(f"  E = {E:.0e} kN/m2, I = 0.2^4/12 = {I:.4e} m4, EI = {EI:.1f} kN m2")

    print("\nElement matrices; check of (5.77), (5.78) by Gauss quadrature")
    Le = 2.0
    print(f"  max |k - k_integrated| = {np.max(np.abs(k_beam(EI, Le) - k_integrated(EI, Le))):.1e},"
          f"  max |kG - kG_integrated| = {np.max(np.abs(kG_beam(Le) - kG_integrated(Le))):.1e}")
    print(f"  kG13 = int N1' N3' dx = {kG_integrated(Le)[0, 2]:.4f} = -36/(30L) = {-36 / (30 * Le):.4f}  (5.81)")
    print_matrix(k_beam(EI, Le), 1e4, "[k1] = [k2] (5.55)", "{:7.2f}")
    print("  (text: 4.00 4.00 -4.00 4.00 / 4.00 5.33 -4.00 2.67 / ... x 10^4)")
    print_matrix(kG_beam(Le), 1.0, "[kG1] = [kG2] (5.85)", "{:7.3f}")
    print("  (text: 0.600 0.100 -0.600 0.100 / 0.100 0.267 -0.100 -0.067 / -0.600 -0.100 0.600 -0.100 /"
          " 0.100 -0.067 -0.100 0.267)")

    ex = buckling(2, EI, L, ("pinned", "pinned"))
    print_matrix(ex["K"], 1e4, "\n[K] (5.57)", "{:7.2f}")
    print_matrix(ex["KG"], 1.0, "[KG] (5.86)", "{:7.3f}")
    print("  (text (5.86): row 3 = -0.600 -0.100 1.200 0 -0.600 0.100, row 4 = 0.100 -0.067 0 0.533 -0.100 -0.067)")
    print("\nSupports D1 = D5 = 0 (w at nodes 1 and 3): free dofs D" + ", D".join(str(i + 1) for i in ex["free"]),
          "  (text's fv = [2 3 4 6])")
    print_matrix(ex["Kr"], 1e4, "[K] reduced (5.88)", "{:7.2f}")
    print("  (text: 5.33 -4.00 2.67 0 / -4.00 8.00 0 4.00 / 2.67 0 10.7 2.67 / 0 4.00 2.67 5.33)")
    print_matrix(ex["KGr"], 1.0, "[KG] reduced (5.88)", "{:7.3f}")
    print("  (text: 0.267 -0.100 -0.067 0 / -0.100 1.200 0 0.100 / -0.067 0 0.533 -0.067 / 0 0.100 -0.067 0.267)")

    Pt = (1.66e4, 8.00e4, 2.15e5, 4.00e5)
    print("\nBuckling loads (5.89), ([K] - P[KG]){D} = 0:")
    for j, p in enumerate(ex["P"]):
        print(f"  P{j + 1} = {p:12.1f} kN = {sci(p)}   (text {sci(Pt[j])})")
    print("  eig(inv([KG]) [K]) gives", vec(solve_eigen_inv(ex["Kr"], ex["KGr"]), "{:.1f}"), "(same)")
    print(f"  P2 = 12 EI/Le^2 = {12 * EI / Le ** 2:.1f} and P4 = 60 EI/Le^2 = {60 * EI / Le ** 2:.1f}: the antisymmetric modes"
          " have D3 = 0, so each half\n  buckles as one pinned-pinned element of 2 m (one element gives 12 and 60 EI/L^2 against"
          " pi^2 = 9.87 and 4 pi^2 = 39.5).")
    phi = char_poly(ex["Kr"], ex["KGr"])
    print("  characteristic polynomial (5.3): P^4 + Phi4 P^3 + Phi3 P^2 + Phi2 P + Phi1 = 0 with")
    print("    Phi4..Phi1 =", vec(phi[1:], "{:.4e}"))
    print("  modes {d} = {D2, D3, D4, D6} with D2 = 1 (one dof set to unity, Sec. 5.2):")
    for j in range(4):
        print(f"    mode {j + 1}: {vec(ex['d'][:, j], '{:9.4f}')}")
    print("  (D3 is the mid-height deflection in m per unit rotation at node 1; zero in modes 2 and 4.)")
    print("  With the text's plus sign, ([K] + P[KG]){D} = 0, the same numbers come out as P =",
          vec(-ex["P"], "{:.3g}"), "kN.")

    print("\nTable 5.3: P (kN) by FEM and exact (pi^2 n^2 EI / L^2)")
    table = {2: Pt, 4: (1.65e4, 6.63e4, 1.53e5, 3.2e5), 8: (1.65e4, 6.58e4, 1.48e5, 2.65e5)}
    Pex = exact_loads(("pinned", "pinned"), EI, L, 4)
    rows = {ne: buckling(ne, EI, L, ("pinned", "pinned"))["P"][:4] for ne in (2, 4, 8)}
    print("  (four figures, text's three in brackets)")
    print("  mode   2 elements             4 elements             8 elements             exact")
    for j in range(4):
        cells = "".join(f"{rows[ne][j]:.3e} ({sci(table[ne][j])})  " for ne in (2, 4, 8))
        print(f"  {j + 1}      {cells}{Pex[j]:.3e} ({sci((1.65e4, 6.58e4, 1.48e5, 2.63e5)[j])})")
    print(f"  exact values: {vec(Pex, '{:.1f}')} kN")
    print("  With the Matlab listing's I = 1.333e-4 instead:")
    EIm = E * 1.333e-4
    print(f"    2 elements P3 = {buckling(2, EIm, L)['P'][2]:.0f} kN = {sci(buckling(2, EIm, L)['P'][2])},"
          f" 8 elements P1 = {buckling(8, EIm, L)['P'][0]:.0f} kN = {sci(buckling(8, EIm, L)['P'][0])},"
          f" exact P1 = {euler(EIm, L):.0f} kN = {sci(euler(EIm, L))}")

    print("\nMisprints in the text (Sec. 5.5)")
    print("  * Sign: (5.75), (5.76), (5.83), (5.84), (5.87), (5.88), Table 5.1 and Exercise 5.1 have ([k] + P[kG]);")
    print("    integration by parts of int N_i P N_j'' dx gives -P int N_i' N_j' dx, so the statement for (5.71) with P")
    print("    compressive is ([k] - P[kG]){d} = 0 - which is what eig([K],[KG]) in Sec. 5.7.2 actually solves.")
    print(f"  * Table 5.3, 1st mode by 8 elements ({rows[8][0]:.1f} kN) and exact (pi^2 EI / L^2 = {Pex[0]:.1f} kN): both are")
    print("    1.64e4 at three figures; the text's 1.65e4 is 1.645e4 rounded a second time (a rounding slip, not an")
    print("    error in the method). All the other entries of Table 5.3 and (5.89) round correctly.")
    print("  * Table 5.3 heading 'P (N)': with E in kN/m2 and lengths in m the loads are in kN.")
    print("  * Sec. 5.7.2 comment '%Calculate Consistent Mass Matrix' above kg1, kg2: these are stress stiffness")
    print("    matrices; and its I = 1.333e-4 does not give the printed 2.15e5 (see above).")
    print("  * Exercise 5.2 (Fig. 5.10): in k, entry (2,4) = 4 should be 2 (k is symmetric, entry (4,2) = 2);")
    print("    in kG, entries (2,4) = 1 and (4,2) = -12 should both be -1, and the printed kG is 30 L x (5.82)")
    print("    (L = 1), so the loads it gives must be multiplied by 30 L - see below.")

    print("\nExercise 5.2: fixed-fixed column of two unit elements (EI = 1, Le = 1)")
    e2 = buckling(2, 1.0, 2.0, ("fixed", "fixed"))
    print_matrix(e2["Kr"], 1.0, "  [K] reduced (D3, D4)", "{:7.2f}")
    print_matrix(e2["KGr"], 1.0, "  [KG] reduced (D3, D4)", "{:7.4f}")
    print(f"  P = {vec(e2['P'], '{:.4f}')} EI/Le^2   (with the exercise's kG without 1/(30L): P = 24/72 = 1/3 and 8/8 = 1)")
    print(f"  exact fixed-fixed, L = 2: P = {vec(exact_loads(('fixed', 'fixed'), 1.0, 2.0, 2), '{:.4f}')}"
          f"  (first = 4 pi^2 EI / L^2 = pi^2 = {math.pi ** 2:.4f})")

    print("\nThe four classical columns (EI and L of Worked Example 5.2), 8 elements, against Euler")
    print("  case            K (exact)  Euler P_cr       FEM P1           error     P2 FEM / exact")
    for name, ends in CASES.items():
        K = effective_length_factor(ends)
        r8 = buckling(8, EI, L, ends)
        Pe = exact_loads(ends, EI, L, 2)
        print(f"  {name:14s}  {K:.4f}     {euler(EI, L, K):12.2f}   {r8['P'][0]:12.2f}   {(r8['P'][0] / Pe[0] - 1):9.2e}"
              f"   {r8['P'][1]:.1f} / {Pe[1]:.1f}")
    print("  (Euler with the code-book K = 0.7 for fixed-pinned: "
          f"{euler(EI, L, 0.7):.1f} kN; the exact K = 0.6992 comes from tan(kL) = kL, kL = 4.4934.)")
    print("  mode shapes, 8 elements, max |w_FE - w_exact| over the column (both scaled to max |w| = 1):")
    for name, ends in CASES.items():
        r8 = buckling(8, EI, L, ends)
        zs = exact_z(ends, 3)
        errs = []
        for j in range(3):
            xs, w = mode_shape(r8, j)
            errs.append(np.max(np.abs(w - exact_mode(ends, zs[j], L, xs))))
        print(f"    {name:14s} modes 1-3: {vec(errs, '{:.1e}')}")

    print("\nMesh study: first buckling load, relative error and its ratio from mesh to mesh (Hermite: error ~ h^4)")
    study = {}
    for name, ends in CASES.items():
        Pe = exact_loads(ends, EI, L, 1)[0]
        print(f"  {name}: exact P1 = {Pe:.3f} kN")
        print("    ne   P1 (kN)          rel. error   ratio")
        prev, nes, errs = None, [], []
        for ne in (1, 2, 4, 8, 16):
            try:
                p1 = buckling(ne, EI, L, ends)["P"][0]
            except ValueError:
                print(f"    {ne:2d}   (no free dof)")
                continue
            err = p1 / Pe - 1
            ratio = f"{prev / err:6.1f}" if prev else "     -"
            print(f"    {ne:2d}   {p1:14.4f}   {err:10.3e}   {ratio}")
            prev = err
            nes.append(ne); errs.append(err)
        study[name] = (nes, errs)
    print("  FEM loads are always above the exact ones (the Hermite cubic is a stiffer guess, Rayleigh-Ritz),")
    print("  and the error falls about 16 times each time the mesh is halved. (A fixed-free column of length L is")
    print("  half of a pinned-pinned column of 2L, so its errors are the pinned-pinned ones with twice the elements.)")
    r1 = buckling(1, EI, L, ("pinned", "pinned"))
    assert abs(r1["P"][0] - 12 * EI / L ** 2) < 1e-6 * EI and abs(r1["P"][1] - 60 * EI / L ** 2) < 1e-6 * EI
    print(f"  closed-form check: one pinned-pinned element gives exactly 12 EI/L^2 = {12 * EI / L ** 2:.1f} and 60 EI/L^2 kN.")

    plot(buckling(8, EI, L, ("pinned", "pinned")), 4, study=study)

    # ---- your problem: edit and run -------------------------------------
    # EI_mine, L_mine = 200e6 * 8.0e-5, 6.0          # kN m2, m
    # res = buckling(ne=6, EI=EI_mine, L=L_mine, ends=("fixed", "pinned"))
    # print(res["P"][:3]); print(exact_loads(("fixed", "pinned"), EI_mine, L_mine, 3))
    # print_matrix(res["Kr"], 1e4); print_matrix(res["KGr"])
    # xs, w = mode_shape(res, 0)
