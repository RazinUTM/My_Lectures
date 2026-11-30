"""
SEAA 4243 Finite Element Method - the Euler-Bernoulli beam element
===================================================================

Companion code for the Beam Explorer (1D Beam Element, Week 3).

What it does
    Solves the beam equation EI w'''' = q(x) (3.10) with two-node Hermite beam elements:
    shape functions, the 4 x 4 element stiffness matrix, consistent load vectors (uniform,
    partial uniform, any q(x), point loads and couples anywhere), assembly of any number of
    elements, supports by row-column condensation (w and/or theta held, also settlements),
    reactions from the struck rows, element end forces {b} = [k]{d} - {q}, and the deflection,
    slope, bending moment and shear along the beam. Closed-form solutions of the cantilever
    (the text's (3.52)), the simply supported, the fixed-fixed and the two-span beam are used
    to check it, with a mesh study.

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapter 3)
    w(x) deflection, theta = dw/dx slope (= rotation), q(x) distributed load (force per length),
    E Young's modulus, I second moment of area, EI flexural stiffness.
        beam ODE          EI d4w/dx4 = q                                            (3.10)
        dofs              d1 = w1, d2 = theta1, d3 = w2, d4 = theta2               Fig. 3.2
        shape functions   N1 = 1 - 3x^2/L^2 + 2x^3/L^3,  N2 = x - 2x^2/L + x^3/L^2
                          N3 = 3x^2/L^2 - 2x^3/L^3,      N4 = -x^2/L + x^3/L^2     (3.19)
        stiffness         k_ij = int EI N_i'' N_j'' dx  ->  (3.43)
        loads             q_i = int q N_i dx (3.35); uniform q: qL/2, qL^2/12, qL/2, -qL^2/12 (3.45)
        equilibrium       [k]{d} = {q} + {b} (3.36)-(3.39); end forces {b} = [k]{d} - {q} (3.65)
        global dofs       node n carries D(2n-1) = w_n and D(2n) = theta_n             Fig. 3.5
    Units are yours to choose, but keep them consistent (the text uses kN and m).

Sign conventions (chosen here; say so when you quote numbers)
    * w and the forces d1, d3, b1, b3 are positive UP; theta and the couples d2, d4, b2, b4 are
      positive ANTICLOCKWISE (arrows of Fig. 3.2 / Fig. 3.10a). q and point loads are positive
      UP, so a downward load is negative: Worked Example 3.1 uses q = -2 kN/m and P = -5 kN.
    * Bending moment M is SAGGING positive and V = dM/dx (up on the left face of a cut), so with
      w positive up:  M = EI w'',  V = EI w''',  dV/dx = q.  The text's (3.9) EI w'' = -M is the
      same law written for w positive DOWN, as drawn in Fig. 3.1; the worked example's dofs are
      positive up, so here M = +EI w''. At the ends of an element of length L:
          b1 = V(0),  b2 = -M(0),  b3 = -V(L),  b4 = M(L).
      (Cantilever of Example 3.1: b2 = 36 kNm anticlockwise at the wall = hogging M(0) = -36.)
    * Reactions: B at a held dof, force up / couple anticlockwise positive (text's B1, B2).

Run
    python fe_beam.py
        prints Worked Example 3.1 (cantilever, two elements) step by step with the text's numbers
        in brackets, the four-element results (Tables 3.3, 3.4), the misprints found in the text,
        checks on a simply supported, a fixed-fixed, a two-span and a point-loaded beam, and a mesh study;
        with matplotlib installed it also saves beam_w.png and beam_MV.png.

Use in your own work
    from fe_beam import beam_fem, recover, fe_field, print_matrix
    # two spans of 5 m, pinned at x = 0, 5, 10, uniform load 10 kN/m down, 2 elements per span
    res = beam_fem([0, 2.5, 5, 7.5, 10], EI=26660.0, supports={1: "pin", 3: "pin", 5: "pin"},
                   udl=-10.0)
    print(res["D"]); print(res["reactions"]); print(res["b"][0])
    out = recover(res, [1.0, 5.0])          # out["w"], out["theta"], out["M"], out["V"]
    supports: {node: "fixed" | "pin" | "roller" | "slide" | {"w": value, "theta": value}}
              (node numbers from 1; "slide" holds theta only, as the right end of Fig. 3.13)
    loads:    udl (one value or one per element), patches [(xa, xb, q)], qfun (callable q(x)),
              point_loads [(x, P)], moments [(x, C)] - at a node they go straight into {R}
              (as the text's R(5) = R(5) + P), inside an element as consistent loads P N_i(a).

Requires Python 3.8+ and numpy; matplotlib only for the plots.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math

import numpy as np

_P = np.polynomial.polynomial


# ---------------------------------------------------------------------------
# One element: shape functions (3.19), stiffness (3.43), load vectors (3.35), (3.45)
# ---------------------------------------------------------------------------
def shape_coeffs(Le):
    """Power-series coefficients of N1..N4 in x (x from node 1): row i = [c0, c1, c2, c3] (3.19)."""
    L = float(Le)
    return np.array([[1.0, 0.0, -3.0 / L ** 2, 2.0 / L ** 3],
                     [0.0, 1.0, -2.0 / L, 1.0 / L ** 2],
                     [0.0, 0.0, 3.0 / L ** 2, -2.0 / L ** 3],
                     [0.0, 0.0, -1.0 / L, 1.0 / L ** 2]])


def shape(Le, x, deriv=0):
    """N1..N4 (deriv = 0) or their deriv-th derivative at local x (3.19); shape (4,) or (4, len(x))."""
    C = shape_coeffs(Le)
    return np.array([_P.polyval(x, _P.polyder(c, deriv) if deriv else c) for c in C])


def k_beam(EI, Le):
    """Element stiffness matrix (3.43), dofs (w1, theta1, w2, theta2)."""
    L = float(Le)
    return EI / L ** 3 * np.array([[12.0, 6 * L, -12.0, 6 * L],
                                   [6 * L, 4 * L ** 2, -6 * L, 2 * L ** 2],
                                   [-12.0, -6 * L, 12.0, -6 * L],
                                   [6 * L, 2 * L ** 2, -6 * L, 4 * L ** 2]])


def k_beam_integrated(EI, Le, ngauss=3):
    """The same matrix from its definition k_ij = int EI N_i'' N_j'' dx (3.38), by Gauss quadrature."""
    t, wq = np.polynomial.legendre.leggauss(ngauss)
    xs = 0.5 * Le * (t + 1)
    B = shape(Le, xs, 2)                       # 4 x ngauss
    return EI * 0.5 * Le * (B * wq) @ B.T


def q_uniform(q, Le):
    """Equivalent nodal loads of a uniform load q over the whole element (3.45)."""
    return np.array([q * Le / 2, q * Le ** 2 / 12, q * Le / 2, -q * Le ** 2 / 12])


def q_patch(q, a, b, Le):
    """Uniform load q on the part a <= x <= b of the element (local x): q int_a^b N_i dx, exact."""
    a, b = max(0.0, a), min(float(Le), b)
    if b <= a:
        return np.zeros(4)
    return np.array([q * (_P.polyval(b, _P.polyint(c)) - _P.polyval(a, _P.polyint(c))) for c in shape_coeffs(Le)])


def q_point(P, a, Le):
    """Point load P at local x = a: q_i = P N_i(a) (the integral (3.35) of a concentrated load)."""
    return P * shape(Le, a)


def q_couple(C, a, Le):
    """Couple C (anticlockwise +) at local x = a: q_i = C N_i'(a) (work C theta(a))."""
    return C * shape(Le, a, 1)


def q_function(qfun, x1, Le, ngauss=10):
    """q_i = int_0^Le q(x1 + x) N_i(x) dx for any load function (3.35), by Gauss quadrature."""
    t, wq = np.polynomial.legendre.leggauss(ngauss)
    xs = 0.5 * Le * (t + 1)
    return 0.5 * Le * shape(Le, xs) @ (wq * np.asarray(qfun(x1 + xs), dtype=float))


# ---------------------------------------------------------------------------
# A beam of several elements: assembly (3.48), supports (3.59), reactions (3.61), end forces (3.65)
# ---------------------------------------------------------------------------
SUPPORTS = {"fixed": ("w", "theta"), "pin": ("w",), "roller": ("w",), "slide": ("theta",)}


def _element_of(x_nodes, x):
    """Index (0-based) of the element containing global x; an inner node goes to the element on its right."""
    e = int(np.searchsorted(x_nodes, x, side="right")) - 1
    return min(max(e, 0), len(x_nodes) - 2)


def beam_fem(x_nodes, EI, supports, udl=0.0, patches=(), qfun=None, point_loads=(), moments=(), tol=1e-9):
    """Assemble and solve a beam of len(x_nodes) - 1 elements between the given node coordinates.

    EI and udl: one value, or one per element. supports: {node (from 1): kind or {"w": v, "theta": v}}.
    patches: [(xa, xb, q)] partial uniform loads; qfun: callable q(x); point_loads: [(x, P)];
    moments: [(x, C)]. Loads at a node go into {R}; inside an element into its {q}.

    Returns a dict:
      x (nodes), Le, EI (per element), conn (global dofs of each element, 0-based), k, q (element matrices
      and load vectors), loads (element loads kept for recovery), K, R (assembled, without reactions),
      fixed (held dofs, 0-based), Kc, Rc (the condensed system (3.59)), D (all dofs), reactions
      ({1-based dof: B}), b (end forces of each element, b = k d - q), d (element dof vectors).
    """
    x = np.asarray(x_nodes, dtype=float)
    ne, nn = len(x) - 1, len(x)
    Le = np.diff(x)
    if np.any(Le <= 0):
        raise ValueError("node coordinates must increase")
    EIe = np.broadcast_to(np.asarray(EI, dtype=float), (ne,)).copy()
    qe = np.broadcast_to(np.asarray(udl, dtype=float), (ne,)).copy()
    loads = [[] for _ in range(ne)]
    R = np.zeros(2 * nn)

    def at_node(xv):
        j = int(np.argmin(abs(x - xv)))
        return j if abs(x[j] - xv) <= tol * max(1.0, abs(x[-1])) else None

    for e in range(ne):
        if qe[e] != 0.0:
            loads[e].append(("udl", qe[e]))
        if qfun is not None:
            loads[e].append(("fun", qfun, x[e]))
    for xa, xb, qv in patches:
        for e in range(ne):
            a, b = max(xa, x[e]) - x[e], min(xb, x[e + 1]) - x[e]
            if b > a:
                loads[e].append(("patch", qv, a, b))
    for xv, Pv in point_loads:
        j = at_node(xv)
        if j is not None:
            R[2 * j] += Pv                     # nodal load: straight into {R}, as R(5) = R(5) + P
        else:
            e = _element_of(x, xv); loads[e].append(("point", Pv, xv - x[e]))
    for xv, Cv in moments:
        j = at_node(xv)
        if j is not None:
            R[2 * j + 1] += Cv
        else:
            e = _element_of(x, xv); loads[e].append(("couple", Cv, xv - x[e]))

    K = np.zeros((2 * nn, 2 * nn))
    conn, ks, qs = [], [], []
    for e in range(ne):
        d = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]; conn.append(d)
        ke = k_beam(EIe[e], Le[e]); qv = element_load(loads[e], Le[e])
        ks.append(ke); qs.append(qv)
        K[np.ix_(d, d)] += ke; R[d] += qv

    D = np.zeros(2 * nn)
    fixed = []
    for node, kind in supports.items():
        vals = {s: 0.0 for s in SUPPORTS[kind]} if isinstance(kind, str) else dict(kind)
        for s, v in vals.items():
            g = 2 * (node - 1) + (0 if s == "w" else 1)
            fixed.append(g); D[g] = v
    fixed = sorted(set(fixed))
    free = [g for g in range(2 * nn) if g not in fixed]
    Kc = K[np.ix_(free, free)]
    Rc = R[free] - K[np.ix_(free, fixed)] @ D[fixed]        # strike the held rows and columns
    D[free] = np.linalg.solve(Kc, Rc)
    reactions = {g + 1: float(K[g] @ D - R[g]) for g in fixed}   # the struck rows: B = K D - R
    ds = [D[c] for c in conn]
    b = [ks[e] @ ds[e] - qs[e] for e in range(ne)]
    return {"x": x, "Le": Le, "EI": EIe, "conn": conn, "k": ks, "q": qs, "loads": loads, "K": K, "R": R,
            "fixed": fixed, "free": free, "Kc": Kc, "Rc": Rc, "D": D, "reactions": reactions, "b": b, "d": ds}


def element_load(loads, Le):
    """{q} of one element: the sum of the consistent loads of everything acting on it."""
    out = np.zeros(4)
    for ld in loads:
        if ld[0] == "udl":
            out += q_uniform(ld[1], Le)
        elif ld[0] == "patch":
            out += q_patch(ld[1], ld[2], ld[3], Le)
        elif ld[0] == "point":
            out += q_point(ld[1], ld[2], Le)
        elif ld[0] == "couple":
            out += q_couple(ld[1], ld[2], Le)
        elif ld[0] == "fun":
            out += q_function(ld[1], ld[2], Le)
    return out


# ---------------------------------------------------------------------------
# Along the beam: the FE field itself, and recovery by statics from {b}
# ---------------------------------------------------------------------------
def fe_field(res, xs):
    """The finite element field: w = N_i d_i, theta = N_i' d_i, M = EI N_i'' d_i, V = EI N_i''' d_i.

    w and theta are cubic and quadratic inside an element; M is linear and V constant, so they are
    only approximate when the element carries a load (they converge as the mesh is refined)."""
    out = {k: [] for k in ("w", "theta", "M", "V")}
    for xv in np.atleast_1d(xs):
        e = _element_of(res["x"], xv); s = xv - res["x"][e]; L = res["Le"][e]; d = res["d"][e]
        out["w"].append(shape(L, s) @ d); out["theta"].append(shape(L, s, 1) @ d)
        out["M"].append(res["EI"][e] * shape(L, s, 2) @ d); out["V"].append(res["EI"][e] * shape(L, s, 3) @ d)
    return {k: np.array(v) for k, v in out.items()}


def _load_effect(loads, t):
    """Resultant S and moment Mc about the section t of the element loads on 0 <= s < t (local)."""
    S = Mc = 0.0
    for ld in loads:
        kind = ld[0]
        if kind == "udl":
            S += ld[1] * t; Mc += ld[1] * t ** 2 / 2
        elif kind == "patch":
            qv, a, b = ld[1:]
            if t > a:
                c = min(t, b); S += qv * (c - a); Mc += qv * ((t - a) ** 2 - (t - c) ** 2) / 2
        elif kind == "point":
            if t > ld[2]:
                S += ld[1]; Mc += ld[1] * (t - ld[2])
        elif kind == "couple":
            if t > ld[2]:
                Mc -= ld[1]                    # an anticlockwise couple lowers the sagging moment
        elif kind == "fun" and t > 0:
            g, wq = np.polynomial.legendre.leggauss(16)
            ss = 0.5 * t * (g + 1); qq = np.asarray(ld[1](ld[2] + ss), dtype=float)
            S += 0.5 * t * np.sum(wq * qq); Mc += 0.5 * t * np.sum(wq * qq * (t - ss))
    return S, Mc


def _M_local(res, e, t):
    b = res["b"][e]
    S, Mc = _load_effect(res["loads"][e], t)
    return -b[1] + b[0] * t + Mc, b[0] + S


def recover(res, xs, nsub=8):
    """w, theta, M, V at global points xs by statics on each element, from its end forces {b}.

    Free body of the element from its node 1 to the section t:  V(t) = b1 + (loads on 0..t),
    M(t) = -b2 + b1 t + (moment of the loads about t);  theta(t) = d2 + int_0^t M/EI,
    w(t) = d1 + d2 t + int_0^t (t - s) M(s)/EI ds.  Because the nodal values of the Hermite element are
    exact for EI w'''' = q (with consistent loads), these are the exact values everywhere."""
    out = {k: [] for k in ("w", "theta", "M", "V")}
    g, wq = np.polynomial.legendre.leggauss(6)
    for xv in np.atleast_1d(xs):
        e = _element_of(res["x"], xv); t = xv - res["x"][e]; d = res["d"][e]; EI = res["EI"][e]
        M, V = _M_local(res, e, t)
        # integrate M/EI on [0, t], split at the load breakpoints so each piece is smooth
        brk = {0.0, t}
        for ld in res["loads"][e]:
            for p in (ld[2:4] if ld[0] == "patch" else ld[2:3] if ld[0] in ("point", "couple") else ()):
                if 0 < p < t:
                    brk.add(p)
        pts = sorted(brk)
        th = w = 0.0
        for a, c in zip(pts[:-1], pts[1:]):
            for k in range(nsub):
                lo, hi = a + (c - a) * k / nsub, a + (c - a) * (k + 1) / nsub
                ss = 0.5 * (hi - lo) * (g + 1) + lo
                Ms = np.array([_M_local(res, e, s)[0] for s in ss])
                th += 0.5 * (hi - lo) * np.sum(wq * Ms) / EI
                w += 0.5 * (hi - lo) * np.sum(wq * Ms * (t - ss)) / EI
        out["w"].append(d[0] + d[1] * t + w); out["theta"].append(d[1] + th)
        out["M"].append(M); out["V"].append(V)
    return {k: np.array(v) for k, v in out.items()}


# ---------------------------------------------------------------------------
# Closed-form solutions (w up, q and P up, M sagging, V = dM/dx)
# ---------------------------------------------------------------------------
def cantilever_exact(x, L, EI, q=0.0, P=0.0):
    """Fixed at x = 0, free at x = L, uniform q and end load P: the text's (3.52) and its derivatives."""
    x = np.asarray(x, dtype=float); A = -P - q * L
    w = q * x ** 4 / (24 * EI) + A * x ** 3 / (6 * EI) - q * L ** 2 * x ** 2 / (4 * EI) - A * L * x ** 2 / (2 * EI)
    th = q * x ** 3 / (6 * EI) + A * x ** 2 / (2 * EI) - q * L ** 2 * x / (2 * EI) - A * L * x / EI
    M = q * x ** 2 / 2 + A * x - q * L ** 2 / 2 - A * L
    V = q * x + A
    return {"w": w, "theta": th, "M": M, "V": V, "B1": A, "B2": q * L ** 2 / 2 + A * L}   # B1 = V(0), B2 = -M(0)


def simply_supported_exact(x, L, EI, q):
    """Pinned at both ends, uniform q: w = q x (L^3 - 2 L x^2 + x^3) / (24 EI)."""
    x = np.asarray(x, dtype=float)
    return {"w": q * x * (L ** 3 - 2 * L * x ** 2 + x ** 3) / (24 * EI),
            "theta": q * (L ** 3 - 6 * L * x ** 2 + 4 * x ** 3) / (24 * EI),
            "M": q * x * (x - L) / 2, "V": q * (2 * x - L) / 2}


def fixed_fixed_exact(x, L, EI, q):
    """Both ends fixed, uniform q (up +): w = q x^2 (L - x)^2 / (24 EI); M(0) = M(L) = qL^2/12, M(L/2) = -qL^2/24.

    For q down (q < 0) the end moments qL^2/12 are negative, i.e. hogging; reactions -qL/2 up, -qL^2/12 at x = 0."""
    x = np.asarray(x, dtype=float)
    return {"w": q * x ** 2 * (L - x) ** 2 / (24 * EI), "theta": q * x * (L - x) * (L - 2 * x) / (12 * EI),
            "M": q * (6 * x ** 2 - 6 * L * x + L ** 2) / 12, "V": q * (2 * x - L) / 2}


def ss_sine_exact(x, L, EI, q0):
    """Pinned at both ends, q = q0 sin(pi x / L): w = q0 L^4 / (pi^4 EI) sin(pi x / L)."""
    x = np.asarray(x, dtype=float); s = math.pi / L
    return {"w": q0 / (s ** 4 * EI) * np.sin(s * x), "M": -q0 / s ** 2 * np.sin(s * x), "V": -q0 / s * np.cos(s * x)}


# ---------------------------------------------------------------------------
# Printing and plots
# ---------------------------------------------------------------------------
def print_matrix(M, scale=1.0, name="[K]", fmt="{:9.4f}"):
    print(f"{name} (x {scale:g}):")
    for row in np.atleast_2d(M) / scale:
        print("  " + "  ".join(fmt.format(v) for v in row))


def vec(v, fmt="{:.4g}"):
    return "[" + ", ".join(fmt.format(0.0 if abs(float(x)) < 1e-10 else float(x)) for x in v) + "]"


def plot(L, EI, q, P, results, filename_w="beam_w.png", filename_MV="beam_MV.png"):
    """Deflection, moment and shear of the cantilever of Example 3.1: exact against each FE result."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plots)")
        return
    xs = np.linspace(0, L, 201); ex = cantilever_exact(xs, L, EI, q, P)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(xs, ex["w"] * 1e3, "k-", lw=2, label="exact (3.52)")
    for (label, res), mk in zip(results, ("o", "+", "x")):
        ax.plot(xs, fe_field(res, xs)["w"] * 1e3, "--", lw=1.2, label=label)
        ax.plot(res["x"], res["D"][0::2] * 1e3, mk, ms=8, mfc="none", color=ax.lines[-1].get_color())
    ax.set_xlabel("x [m]"); ax.set_ylabel("w [mm]"); ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(filename_w, dpi=150); plt.close(fig)
    print(f"  saved {filename_w}")
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.4, 5.6), sharex=True)
    a1.plot(xs, ex["M"], "k-", lw=2, label="exact"); a2.plot(xs, ex["V"], "k-", lw=2, label="exact")
    for label, res in results:
        f = fe_field(res, xs)
        a1.plot(xs, f["M"], "--", lw=1.4, label=f"{label}: EI w''"); a2.plot(xs, f["V"], "--", lw=1.4, label=f"{label}: EI w'''")
    a1.set_ylabel("M [kNm] (sagging +)"); a2.set_ylabel("V [kN]"); a2.set_xlabel("x [m]")
    for a in (a1, a2):
        a.grid(alpha=0.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(filename_MV, dpi=150); plt.close(fig)
    print(f"  saved {filename_MV}")


if __name__ == "__main__":
    np.set_printoptions(linewidth=110)
    # Worked Example 3.1 (Fig. 3.7): cantilever, L = 4 m, E = 200e6 kN/m2, I = 1.333e-4 m4,
    # q = 2 kN/m down, P = 5 kN down at the free end -> q = -2, P = -5 (up positive)
    E, I, L, q, P = 200e6, 1.333e-4, 4.0, -2.0, -5.0
    EI = E * I
    print(f"Worked Example 3.1: cantilever, L = {L:g} m, EI = 200e6 x 1.333e-4 = {EI:.0f} kNm2, q = {q:g} kN/m, P = {P:g} kN")

    ex = cantilever_exact([0, 1, 2, 3, 4], L, EI, q, P)
    r2 = beam_fem([0, 2, 4], EI, {1: "fixed"}, udl=q, point_loads=[(4.0, P)])
    print("\nElement stiffness (3.53), both elements, Le = 2 m")
    print_matrix(r2["k"][0], 1e4, "[k1] = [k2]", "{:7.2f}")
    print("  (text: 4.00 4.00 -4.00 4.00 / 4.00 5.33 -4.00 2.67 / -4.00 -4.00 4.00 -4.00 / 4.00 2.67 -4.00 5.33)")
    print(f"  12EI/L^3 = 6EI/L^2 = {12 * EI / 8:.0f}, 4EI/L = {4 * EI / 2:.0f}, 2EI/L = {2 * EI / 2:.0f} kN(m)")
    print(f"  same matrix by Gauss quadrature of (3.38): max difference {np.abs(k_beam_integrated(EI, 2.0) - r2['k'][0]).max():.1e}")
    print("Element loads {q} (3.54), (3.55):", vec(r2["q"][0], "{:.2f}"), " (text: -2, -0.67, -2, 0.67, each element)")
    print("  plus the end load P = -5 kN added to R5 (the text writes it in {r2} as -2 - 5)")
    print_matrix(r2["K"], 1e4, "[K] assembled (3.56)", "{:7.2f}")
    print("  (text row 4: 4.00 2.67 0 10.7 -4.00 2.67)")
    print("{R} (3.57) without reactions:", vec(r2["R"], "{:.2f}"), " (text: -2 + B1, -0.67 + B2, -4, 0, -7, 0.67)")
    print_matrix(r2["Kc"], 1e4, "condensed [K], D1 = D2 = 0 struck (3.59)", "{:7.2f}")
    print("  {R} condensed:", vec(r2["Rc"], "{:.2f}"), "  (text: -4, 0, -7, 0.67)")
    D = r2["D"]
    print("D (3.60):", vec(D, "{:.3e}"))
    print("  (text: 0, 0, -2.10e-3, -1.83e-3, -6.40e-3, -2.30e-3)")
    print(f"  exact (3.52) at x = 2: w = {ex['w'][2]:.3e}, theta = {ex['theta'][2]:.3e};"
          f" at x = 4: w = {ex['w'][4]:.3e}, theta = {ex['theta'][4]:.3e}")
    print(f"Reactions (3.62): B1 = {r2['reactions'][1]:.2f} kN (13), B2 = {r2['reactions'][2]:.2f} kNm (36);"
          f" statics: {ex['B1']:.0f} kN, {ex['B2']:.0f} kNm")
    print("Element end forces {b} = [k]{d} - {q}:")
    print("  element 1 (3.65):", vec(r2["b"][0], "{:.2f}"), " (text: 13, 36, -9, -14)")
    print("  element 2 (3.66):", vec(r2["b"][1], "{:.2f}"), " (text: 9, 14, -5, 0)")
    print("  meaning (sagging M, V = dM/dx): V(0) = 13, M(0) = -36, V(2) = 9, M(2) = -14, V(4-) = 5, M(4) = 0")

    r4 = beam_fem([0, 1, 2, 3, 4], EI, {1: "fixed"}, udl=q, point_loads=[(4.0, P)])
    print("\nTables 3.1 and 3.3: deflection w [m]")
    print("  x            0          1          2          3          4")
    print("  exact    " + " ".join(f"{v:10.2e}" for v in ex["w"]) + "   (text: 0, -6.0e-4, -2.1e-3, -4.1e-3, -6.4e-3)")
    f2 = fe_field(r2, [0, 1, 2, 3, 4])["w"]
    print("  FEM-2    " + " ".join(f"{v:10.2e}" for v in f2) + "   (text: 0, -, -2.1e-3, -, -6.4e-3; x = 1, 3 by N_i d_i)")
    print("  FEM-4    " + " ".join(f"{v:10.2e}" for v in r4["D"][0::2]) + "   (text: 0, -6.0e-4, -2.1e-3, -4.1e-3, -6.4e-3)")
    print(f"  FEM-2 at x = 1, 3 differs from exact by {f2[1] - ex['w'][1]:.2e}, {f2[3] - ex['w'][3]:.2e} m"
          " = -q Le^4/(384 EI): the nodal values are exact; between")
    print("  the nodes the cubic interpolation misses the quartic part only (the text calls the 2-element result poor,")
    print("  but it shows FE values at the nodes only, Fig. 3.8).")
    print(f"Tables 3.2 and 3.4: B1, B2 with 4 elements = {r4['reactions'][1]:.2f}, {r4['reactions'][2]:.2f}  (13, 36)")

    print("\nBending moment and shear along the beam, 2 elements (exact M = -36 + 13x - x^2, V = 13 - 2x)")
    xs = np.array([0.0, 1.0, 1.999, 2.0, 3.0, 4.0])
    fe, rc, exx = fe_field(r2, xs), recover(r2, xs), cantilever_exact(xs, L, EI, q, P)
    print("  x       M exact  M=EI w''  M from {b}    V exact  V=EI w'''  V from {b}   w from {b}  w exact")
    for i, xv in enumerate(xs):
        print(f"  {xv:5.3f} {exx['M'][i]:9.3f} {fe['M'][i]:9.3f} {rc['M'][i]:10.3f}   {exx['V'][i]:8.3f} {fe['V'][i]:9.3f}"
              f" {rc['V'][i]:10.3f}   {rc['w'][i]:.4e} {exx['w'][i]:.4e}")
    print("  EI w'' and EI w''' of the elements are linear and constant: right on average, wrong at the ends of a")
    print("  loaded element; statics from {b} (recover) gives the exact M, V and w.")

    print("\nMisprints in the text (Chapter 3)")
    print("  * Fig. 3.7 and the Matlab code: E = 200e6 kN m^-1 should read kN m^-2 (kN/m2).")
    print("  * (3.41): d2N2/dx2 = -4/L + 6x/L^2, printed as 6x/L^2 + 4/L; (3.42): d2N4/dx2 = -2/L + 6x/L^2, printed")
    print("    as 6x/L^2 + 2/L. The results 6EI/L^2 and -6EI/L^2 are still right because int N1'' dx = int N3'' dx = 0.")
    print("  * (3.27), (3.28): with (3.11a-d) the boundary terms should read")
    print("        + Ni|L VL + Ni|0 V0 - dNi/dx|L ML - dNi/dx|0 M0,   i.e. b1 = V0, b2 = -M0, b3 = VL, b4 = -ML.")
    print("    (3.26) has the shear terms right, -(-Ni|L VL - Ni|0 V0). (3.27) drops the inner minus and prints")
    print("    -(Ni|L VL - Ni|0 V0), so its VL term has the wrong sign; (3.28) keeps that slip and also prints")
    print("    +dNi/dx|L ML where -dNi/dx|L ML is right ([Ni' EI w'']_0^L with EI w''(L) = -ML, (3.11d)); its")
    print("    -dNi/dx|0 M0 term is right. (3.31) has both moment terms right but still the VL slip; for i = 4 that")
    print("    does no harm (N4|L = 0), so (3.32) and (3.33) are right. Check with Example 3.1:")
    print(f"    b3 of element 2 = {r2['b'][1][2]:.2f} = VL (VL = -5 kN in (3.51a)), b4 = {vec([r2['b'][1][3]], '{:.2f}')[1:-1]} = -ML.")
    print("  * (3.48), p. 84: row 2, column 4 is printed k^2_24; it should be k^1_24. Rows and columns 1-2 belong to")
    print("    element 1 only (row 1 has k^1_14 correctly, and [K] is symmetric with k^1_42 in row 4, column 2).")
    print("    The right-hand side r1^1, r2^1, r3^1 + r1^2, r4^1 + r2^2, r3^2, r4^2 is right.")
    print("  * Wording: after (3.30), 'what remains on the right side of Eq. (3.30)' means Eq. (3.28); p. 79 says")
    print("    '(3.36) has been derived for one particular bar element' and p. 82 (Sec. 3.6) 'two bar elements',")
    print("    both meaning beam elements.")
    print("  * Matlab code: R(3:6) = R(3:6) + r1 should be + r2 (no effect here since r1 = r2); '% Bar length'")
    print("    means beam length.")

    # ---- simply supported beam, uniform load: closed form ----------------------------------
    Ls, qs = 6.0, -10.0
    print(f"\nSimply supported beam, L = {Ls} m, EI = {EI:.0f} kNm2, q = {qs} kN/m")
    rs = beam_fem(np.linspace(0, Ls, 3), EI, {1: "pin", 3: "pin"}, udl=qs)
    exs = simply_supported_exact([0, Ls / 2, Ls], Ls, EI, qs)
    print(f"  2 elements: w(L/2) = {rs['D'][2]:.5e} m, exact 5qL^4/(384EI) = {exs['w'][1]:.5e} m")
    print(f"  theta(0) = {rs['D'][1]:.5e}, exact qL^3/(24EI) = {exs['theta'][0]:.5e}")
    print(f"  reactions B1, B5 = {rs['reactions'][1]:.3f}, {rs['reactions'][5]:.3f} kN (exact -qL/2 = {-qs * Ls / 2:.3f})")
    print(f"  M(L/2): EI w'' = {fe_field(rs, [Ls / 2])['M'][0]:.3f}, from {{b}} = {recover(rs, [Ls / 2])['M'][0]:.3f},"
          f" exact -qL^2/8 = {-qs * Ls ** 2 / 8:.3f} kNm")

    # ---- fixed-fixed beam, uniform load: closed form -------------------------------------------
    rf = beam_fem(np.linspace(0, Ls, 3), EI, {1: "fixed", 3: "fixed"}, udl=qs)
    xf = np.array([0.0, Ls / 4, Ls / 2, Ls])
    exf, rcf = fixed_fixed_exact(xf, Ls, EI, qs), recover(rf, xf)
    print(f"\nFixed-fixed beam, L = {Ls} m, q = {qs} kN/m, 2 elements")
    print(f"  w(L/2) = {rf['D'][2]:.5e} m, exact qL^4/(384EI) = {exf['w'][2]:.5e} m")
    print(f"  reactions B1, B2, B5, B6 = {rf['reactions'][1]:.3f}, {rf['reactions'][2]:.3f}, {rf['reactions'][5]:.3f},"
          f" {rf['reactions'][6]:.3f}  (exact -qL/2 = {-qs * Ls / 2:.3f} kN, -/+ qL^2/12 = {-qs * Ls ** 2 / 12:.3f} kNm)")
    print("  M from {b} at x = 0, L/4, L/2, L:", vec(rcf["M"], "{:.3f}"), " exact:", vec(exf["M"], "{:.3f}"),
          " (qL^2/12 at the ends, hogging)")
    print(f"  max |w from {{b}} - w|, |theta from {{b}} - theta| = {np.abs(rcf['w'] - exf['w']).max():.1e},"
          f" {np.abs(rcf['theta'] - exf['theta']).max():.1e}")

    # ---- a continuous beam: two equal spans, uniform load ------------------------------------
    Lc = 5.0
    rc2 = beam_fem(np.linspace(0, 2 * Lc, 5), EI, {1: "pin", 3: "pin", 5: "pin"}, udl=qs)
    print(f"\nTwo-span continuous beam, spans {Lc} m, q = {qs} kN/m, 2 elements per span")
    print(f"  reactions = {rc2['reactions'][1]:.3f}, {rc2['reactions'][5]:.3f}, {rc2['reactions'][9]:.3f} kN"
          f"  (exact 3qL/8, 10qL/8, 3qL/8 = {-3 * qs * Lc / 8:.3f}, {-10 * qs * Lc / 8:.3f}, {-3 * qs * Lc / 8:.3f})")
    print(f"  M over the middle support = {recover(rc2, [Lc])['M'][0]:.3f} kNm  (exact qL^2/8 = {qs * Lc ** 2 / 8:.3f}, hogging)")

    # ---- a point load inside an element: consistent load P N_i(a) -----------------------------
    Pm = -20.0
    rp = beam_fem([0.0, Ls], EI, {1: "pin", 2: "pin"}, point_loads=[(Ls / 3, Pm)])
    a_, b_ = Ls / 3, 2 * Ls / 3
    print(f"\nOne element, simply supported, P = {Pm} kN at x = L/3 (inside the element): {{q}} = {vec(rp['q'][0], '{:.3f}')}")
    print(f"  theta(0) = {rp['D'][1]:.5e}, exact P a b (L + b)/(6 EI L) = {Pm * a_ * b_ * (Ls + b_) / (6 * EI * Ls):.5e}")
    print(f"  w(L/3): N_i d_i = {fe_field(rp, [a_])['w'][0]:.5e}, from {{b}} = {recover(rp, [a_])['w'][0]:.5e},"
          f" exact P a^2 b^2 / (3 EI L) = {Pm * a_ ** 2 * b_ ** 2 / (3 * EI * Ls):.5e} m")

    # ---- mesh study -----------------------------------------------------------------------------
    print(f"\nMesh study, simply supported beam, L = {Ls} m, q = {qs} kN/m: largest error along the beam")
    print("  (nodal w and theta are exact on every mesh; the FE field between the nodes converges)")
    print("  ne   max|w_h - w|  rate   max|EI w_h'' - M|  rate   max|EI w_h''' - V|  rate   max|M from {b} - M|")
    xs = np.linspace(0, Ls, 601); exs = simply_supported_exact(xs, Ls, EI, qs); prev = None
    for ne in (1, 2, 4, 8, 16):
        rr = beam_fem(np.linspace(0, Ls, ne + 1), EI, {1: "pin", ne + 1: "pin"}, udl=qs)
        f = fe_field(rr, xs)
        err = [np.abs(f[k] - exs[k]).max() for k in ("w", "M", "V")]
        rec = np.abs(recover(rr, xs[::20])["M"] - exs["M"][::20]).max()
        rate = ["" if prev is None else f"{math.log2(p / c):4.2f}" for p, c in zip(prev or err, err)]
        print(f"  {ne:2d}   {err[0]:.3e}   {rate[0]:4s}   {err[1]:.3e}        {rate[1]:4s}   {err[2]:.3e}        "
              f" {rate[2]:4s}   {rec:.1e}")
        prev = err
    print("  Rates 4, 2, 1: w_h is the cubic interpolant of the exact w (error q Le^4/(384 EI) at mid-element),")
    print("  M_h = EI w_h'' is linear and V_h = EI w_h''' constant in each element.")
    print("  Sine load q = -10 sin(pi x / L) (consistent loads by Gauss quadrature):")
    for ne in (1, 2, 4):
        rr = beam_fem(np.linspace(0, Ls, ne + 1), EI, {1: "pin", ne + 1: "pin"},
                      qfun=lambda x: -10.0 * np.sin(math.pi * x / Ls))
        print(f"    ne = {ne}: max nodal error in w = {np.abs(rr['D'][0::2] - ss_sine_exact(rr['x'], Ls, EI, -10.0)['w']).max():.1e} m,"
              f" w(L/2) from {{b}} = {recover(rr, [Ls / 2])['w'][0]:.6e} (exact {ss_sine_exact(Ls / 2, Ls, EI, -10.0)['w']:.6e})")

    plot(L, EI, q, P, [("2 elements", r2), ("4 elements", r4)])

    # ---- your problem: edit and run -------------------------------------
    # x_nodes = [0.0, 3.0, 6.0, 8.0]            # node coordinates [m]; elements join consecutive nodes
    # res = beam_fem(x_nodes, EI=200e6 * 1e-4,    # kN/m2 x m4 (one value, or one per element)
    #                supports={1: "fixed", 3: "roller"},   # "fixed", "pin", "roller", "slide", {"w": -0.005}
    #                udl=[-10.0, -10.0, 0.0],     # kN/m on each element (up +)
    #                point_loads=[(8.0, -6.0)],   # (x, P) kN, up +
    #                moments=[(1.5, 4.0)])        # (x, C) kNm, anticlockwise +
    # print(res["D"]); print(res["reactions"]); print(res["b"])
    # out = recover(res, np.linspace(0, 8.0, 17)); print(out["M"]); print(out["V"])
