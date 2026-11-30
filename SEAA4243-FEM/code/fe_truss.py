"""
SEAA 4243 Finite Element Method - the plane truss: inclined bar elements, transformation and assembly
=====================================================================================================

Companion code for the Truss Explorer (1D elements, Part 4: plane truss).

What it does
    Solves a plane pin-jointed truss with the two-node bar element of Chapter 2, turned into the
    global x-y axes by the bar transformation matrix [T]:
      1. direction cosines   c = cos(beta), s = sin(beta) of each member, from its end coordinates or,
                             as in the text, from a given length L and angle beta in degrees  (4.4)
      2. local matrix        [k'] = EA/L [[1, -1], [-1, 1]]                              (2.41a), (4.8)
      3. global element      [k] = [T]^T [k'] [T], 4 x 4, explicit form in c and s      (4.12), (4.13)
      4. assembly            by global dof numbers, dofs 2i-1 (x) and 2i (y) at node i  (4.15)-(4.17)
      5. supports and loads  joint loads straight into {R}; restrained rows and columns struck out,
                             the reduced system solved, reactions B = [K]{U} - {R}      (4.26)-(4.31)
      6. back to the member  {u'} = [T]{u} (4.3), {b'} = [k']{u'} - {q'} (4.9), axial force
                             N (tension positive) and stress sigma = N / A               (4.33)-(4.41)
    It also solves a statically determinate truss by the method of joints (equilibrium alone, no
    stiffness) and compares it with the finite element answer, and gives closed-form solutions.

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapter 4, Sections 4.1-4.2)
    u1 ... u4   element global dofs (x, y at element node 1, then x, y at element node 2), Fig. 4.2
    u'1, u'2    local (axial) dofs, primed;  r, r' global and local element forces           (4.5)-(4.7)
        {u'} = [T]{u},   [T] = [[c, s, 0, 0], [0, 0, c, s]]                                  (4.3), (4.4)
        {r}  = [T]^T {r'}                                                                     (4.7)
        [k]  = [T]^T [k'] [T] = EA/L [[c2, cs, -c2, -cs], [cs, s2, -cs, -s2], ...]            (4.12), (4.13)
        [K]{U} = {R}, with {R} = loads + reactions B at the restrained dofs                   (4.18)
        {b'} = [k']{u'} - {q'}  (end forces of the member in its own axis; q' = 0 for joint loads)
    beta is the angle from the global x axis to the member axis x', measured anticlockwise and
    pointing from element node 1 to element node 2 (Fig. 4.2).
    Units: kN and m, as in the text (E in kN/m2, stresses in kN/m2).

Conventions chosen here (and where they come from)
    - Global dofs: node i carries U_{2i-1} (x) and U_{2i} (y), as in Fig. 4.4 and Fig. 4.5(b).
      Python indexes from 0 inside the code; every dof and node number printed is the text's (from 1).
    - Element node order = the order of the member's end nodes in `members`: Worked Example 4.1 uses
      element 1: 1 -> 2, element 2: 2 -> 3, element 3: 1 -> 3 (the MATLAB code of Sec. 4.4.1
      assembles element 3 into dofs [1 2 5 6]), which gives beta = 0, 128.7 and 90 degrees.
    - Member force: the text prints the pair {b'} = {b'1, b'2} and the state (Table 4.3). Here the
      single axial force is N = b'2 = -b'1, tension positive, and sigma = N / A. The text's stress
      pair {sigma} = {b'}/A of (4.39)-(4.41) is printed too.
    - Supports: a list of restrained global dofs (the text's U1 = U2 = U5 = 0), loads: {dof: value}.
    - Geometry: give node coordinates (then L, c, s are exact), or give the text's L and beta per
      member (Worked Example 4.1 and its MATLAB code use L2 = 6.4 m and beta2 = 128.7 deg, both
      rounded; the exact values are sqrt(41) = 6.4031 m and 128.6598 deg). Both runs are printed.

Run
    python fe_truss.py
        prints the assembly map of Fig. 4.4, Worked Example 4.1 in full (every matrix and number of
        Eqs. (4.19)-(4.41) and Tables 4.1-4.3, the text's values in brackets), the same truss from
        exact coordinates, the closed-form solution and an input-precision study, and a small
        determinate truss checked by the method of joints; with matplotlib installed it also saves
        truss_deformed.png (the text's Fig. 4.6).

Use in your own work
    from fe_truss import solve_truss, method_of_joints
    nodes = [(0, 0), (4, 0), (0, 5)]                 # node i at nodes[i-1], in m
    members = [(1, 2), (2, 3), (1, 3)]               # element e joins these nodes (node 1 -> node 2)
    res = solve_truss(nodes, members, E=200e6, A=0.04, fixed=[1, 2, 5], loads={4: -10.0})
    print(res["U"]); print(res["B"]); print(res["N"])   # dofs, reactions {dof: B}, member forces

Requires Python 3.8+ and numpy; matplotlib only for the plot.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math

import numpy as np


# ---------------------------------------------------------------------------
# One member: geometry, [T], [k'], [k]
# ---------------------------------------------------------------------------
def direction_cosines(xy1, xy2):
    """Length L, c = cos(beta), s = sin(beta) and beta (degrees) of a member from node 1 to node 2."""
    dx, dy = xy2[0] - xy1[0], xy2[1] - xy1[1]
    L = math.hypot(dx, dy)
    if L == 0.0:
        raise ValueError("a member cannot join a node to itself")
    return L, dx / L, dy / L, math.degrees(math.atan2(dy, dx))


def cs_from_beta(beta_deg):
    """c, s from an angle in degrees, as the text's MATLAB code does with cosd and sind.

    Multiples of 90 degrees are made exact (cosd(90) is exactly 0 in MATLAB; math.cos is 6e-17)."""
    b = float(beta_deg)
    if b % 90.0 == 0.0:
        q = int(round(b / 90.0)) % 4
        return [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)][q]
    r = math.radians(b)
    return math.cos(r), math.sin(r)


def T_matrix(c, s):
    """Bar transformation matrix (4.4): {u'} = [T]{u}, 2 x 4."""
    return np.array([[c, s, 0.0, 0.0], [0.0, 0.0, c, s]])


def k_local(EA, L):
    """Local stiffness of the two-node bar (2.41a), the text's [k'] (4.8)."""
    return EA / L * np.array([[1.0, -1.0], [-1.0, 1.0]])


def k_global(EA, L, c, s):
    """Element global stiffness [k] = [T]^T [k'] [T] (4.12), 4 x 4."""
    T = T_matrix(c, s)
    return T.T @ k_local(EA, L) @ T


def k_global_explicit(EA, L, c, s):
    """The same matrix written out in c and s, the second line of (4.13)."""
    c2, s2, cs = c * c, s * s, c * s
    return EA / L * np.array([[c2, cs, -c2, -cs], [cs, s2, -cs, -s2],
                              [-c2, -cs, c2, cs], [-cs, -s2, cs, s2]])


def element_dofs(i, j):
    """Global dofs (text numbering, from 1) of a member from node i to node j: 2i-1, 2i, 2j-1, 2j."""
    return [2 * i - 1, 2 * i, 2 * j - 1, 2 * j]


def assembly_map(i, j):
    """Where each k_ab of a member i -> j lands in [K]: {(a, b): (row, column)}, all from 1 (Sec. 4.2.2)."""
    d = element_dofs(i, j)
    return {(a + 1, b + 1): (d[a], d[b]) for a in range(4) for b in range(4)}


# ---------------------------------------------------------------------------
# The whole truss
# ---------------------------------------------------------------------------
def _per_member(v, m, name):
    if np.ndim(v) == 0:
        return [float(v)] * m
    if len(v) != m:
        raise ValueError(f"{name} needs one value per member ({m})")
    return [float(x) for x in v]


def solve_truss(nodes, members, E, A, fixed, loads, L=None, beta=None, prescribed=None):
    """Finite element solution of a plane truss (Sec. 4.2).

    nodes      [(x, y), ...]   node i is nodes[i-1]
    members    [(i, j), ...]   element e (from 1) runs from node i to node j (element nodes 1 and 2)
    E, A       one value, or one per member
    fixed      restrained global dofs, text numbering (e.g. [1, 2, 5])
    loads      {dof: joint load}, text numbering (e.g. {4: -10.0}); kN
    L, beta    optional per-member length and angle in degrees, to use the text's (rounded) data in
               place of the coordinates; if beta is given and L is not, L comes from the coordinates
    prescribed optional {dof: value} for a restrained dof that moves (support settlement); default 0

    Returns a dict (dofs and nodes in the text's numbering in every key printed; arrays 0-based):
      L, beta, c, s, T, k_loc (= [k']), k (= [k], 4 x 4), dofs (per member, from 1),
      K, R (loads only, before the reactions), U (all dofs), free, fixed,
      B {dof: reaction}, u_glob (element global dofs {u}), u_loc ({u'}), b_loc ({b'}),
      N (axial force, tension +), sigma (N/A), sigma_pair ({b'}/A as the text prints it), elong.
    """
    m = len(members); nn = len(nodes); ndof = 2 * nn
    E = _per_member(E, m, "E"); A = _per_member(A, m, "A")
    Ls, betas, cs_, ss_ = [], [], [], []
    for e, (i, j) in enumerate(members):
        Lg, c, s, bdeg = direction_cosines(nodes[i - 1], nodes[j - 1])
        if beta is not None:
            bdeg = float(beta[e]); c, s = cs_from_beta(bdeg)
        if L is not None:
            Lg = float(L[e])
        Ls.append(Lg); betas.append(bdeg); cs_.append(c); ss_.append(s)

    K = np.zeros((ndof, ndof)); R = np.zeros(ndof)
    Ts, kls, kgs, dofs = [], [], [], []
    for e, (i, j) in enumerate(members):
        T = T_matrix(cs_[e], ss_[e]); kl = k_local(E[e] * A[e], Ls[e]); kg = T.T @ kl @ T
        d = element_dofs(i, j); d0 = [x - 1 for x in d]
        K[np.ix_(d0, d0)] += kg                      # (4.15): k^e_ab -> K_{d_a d_b}
        Ts.append(T); kls.append(kl); kgs.append(kg); dofs.append(d)
    for dof, P in loads.items():
        R[dof - 1] += P                              # joint loads go straight into {R} (4.26)

    fixed0 = sorted(int(d) - 1 for d in fixed)
    free0 = [d for d in range(ndof) if d not in fixed0]
    U = np.zeros(ndof)
    for dof, v in (prescribed or {}).items():
        U[dof - 1] = v
    rhs = R[free0] - K[np.ix_(free0, fixed0)] @ U[fixed0]
    Kff = K[np.ix_(free0, free0)]
    if np.linalg.matrix_rank(Kff) < len(free0):
        raise ValueError("the reduced [K] is singular: the truss is a mechanism or is not supported enough")
    U[free0] = np.linalg.solve(Kff, rhs)             # (4.28), "\" in the text's MATLAB code
    Bvec = K @ U - R                                 # (4.30): the struck rows, evaluated afterwards
    B = {d + 1: float(Bvec[d]) for d in fixed0}

    u_glob, u_loc, b_loc, N, sig, sig_pair, elong = [], [], [], [], [], [], []
    for e in range(m):
        ug = U[[x - 1 for x in dofs[e]]]
        ul = Ts[e] @ ug                              # (4.3)
        bl = kls[e] @ ul - 0.0                       # (4.9) with {q'} = 0 for joint loads
        u_glob.append(ug); u_loc.append(ul); b_loc.append(bl)
        N.append(float(bl[1])); sig.append(float(bl[1]) / A[e]); sig_pair.append(bl / A[e])
        elong.append(float(ul[1] - ul[0]))
    return {"L": Ls, "beta": betas, "c": cs_, "s": ss_, "T": Ts, "k_loc": kls, "k": kgs, "dofs": dofs,
            "K": K, "R": R, "U": U, "free": [d + 1 for d in free0], "fixed": [d + 1 for d in fixed0],
            "B": B, "u_glob": u_glob, "u_loc": u_loc, "b_loc": b_loc, "N": N, "sigma": sig,
            "sigma_pair": sig_pair, "elong": elong, "E": E, "A": A}


def state(N, tol=1e-9):
    return "tension" if N > tol else ("compression" if N < -tol else "zero")


# ---------------------------------------------------------------------------
# Method of joints: equilibrium only (no E, no A), for a statically determinate truss
# ---------------------------------------------------------------------------
def method_of_joints(nodes, members, fixed, loads):
    """Member forces N (tension +) and reactions from the 2 x (nodes) joint equilibrium equations.

    At every joint: sum over its members of N_e * (unit vector from the joint towards the far end)
    + reactions + loads = 0. Unknowns: one N per member and one reaction per restrained dof. The
    truss must be statically determinate (members + reactions = 2 x nodes, and stable).
    Returns {N: [...], B: {dof: reaction}}.
    """
    nn = len(nodes); m = len(members); fixed = sorted(fixed)
    n_unk = m + len(fixed)
    if n_unk != 2 * nn:
        raise ValueError(f"not statically determinate: {m} members + {len(fixed)} reactions != 2 x {nn} joints")
    Aeq = np.zeros((2 * nn, n_unk)); rhs = np.zeros(2 * nn)
    for e, (i, j) in enumerate(members):
        _, c, s, _ = direction_cosines(nodes[i - 1], nodes[j - 1])
        Aeq[2 * (i - 1), e] += c;  Aeq[2 * (i - 1) + 1, e] += s     # at joint i the bar pulls towards j
        Aeq[2 * (j - 1), e] -= c;  Aeq[2 * (j - 1) + 1, e] -= s     # at joint j it pulls towards i
    for k, dof in enumerate(fixed):
        Aeq[dof - 1, m + k] = 1.0
    for dof, P in loads.items():
        rhs[dof - 1] -= P
    if np.linalg.matrix_rank(Aeq) < n_unk:
        raise ValueError("the joint equations are singular: the truss is unstable (a mechanism)")
    x = np.linalg.solve(Aeq, rhs)
    return {"N": list(x[:m]), "B": {dof: float(x[m + k]) for k, dof in enumerate(fixed)}}


# ---------------------------------------------------------------------------
# Closed-form solutions
# ---------------------------------------------------------------------------
def we41_exact(a=4.0, h=5.0, P=10.0, EA=8e6):
    """Truss of Worked Example 4.1 with exact geometry: node 1 (0, 0) pinned, node 2 (a, 0) loaded by
    P downwards, node 3 (0, h) on a roller that stops x (U5 = 0). Statically determinate, so
      joint 2:  N2 = P L2 / h (tension),  N1 = -P a / h;   joint 3: N3 = -P,  B5 = -P a / h
      joint 1:  B1 = P a / h,  B2 = P
      U3 = N1 a / EA,  U6 = N3 h / EA,  and member 2's stretch N2 L2 / EA = (a U3 + h (U6 - U4)) / L2
      gives U4 = -(P / EA) (h + a^3 / h^2 + L2^3 / h^2).
    """
    L2 = math.hypot(a, h)
    N = [-P * a / h, P * L2 / h, -P]
    U3 = N[0] * a / EA; U6 = N[2] * h / EA
    U4 = -(P / EA) * (h + a ** 3 / h ** 2 + L2 ** 3 / h ** 2)
    return {"U": np.array([0.0, 0.0, U3, U4, 0.0, U6]), "N": N,
            "B": {1: P * a / h, 2: P, 5: -P * a / h}, "L2": L2, "beta2": math.degrees(math.atan2(h, -a))}


def triangle_exact(span=6.0, height=4.0, P=16.0, EA=8e6):
    """Symmetric triangular truss: node 1 (0, 0) pinned, node 2 (span, 0) on a roller (y fixed),
    apex node 3 (span/2, height) loaded by P downwards. With alpha the slope of the rafters
    (tan alpha = 2 height / span) and l their length:
      rafters (members 2: 2 -> 3 and 3: 1 -> 3)  N = -P / (2 sin alpha)   (compression)
      tie     (member 1: 1 -> 2)                 N = P / (2 tan alpha)    (tension)
      reactions B2 = B4 = P / 2, B1 = 0
      apex deflection (unit load / virtual work)  d = [2 l / (4 sin^2 alpha) + span / (4 tan^2 alpha)] P / EA
      roller movement                             U3 = N_tie span / EA
      apex sideways                               U5 = U3 / 2 (symmetry)
    """
    l = math.hypot(span / 2, height); sa, ta = height / l, 2 * height / span
    N_raft, N_tie = -P / (2 * sa), P / (2 * ta)
    d = (2 * l / (4 * sa ** 2) + span / (4 * ta ** 2)) * P / EA
    U3 = N_tie * span / EA
    return {"N": [N_tie, N_raft, N_raft], "B": {1: 0.0, 2: P / 2, 4: P / 2},
            "U": np.array([0.0, 0.0, U3, 0.0, U3 / 2, -d])}


# ---------------------------------------------------------------------------
# Printing and plotting
# ---------------------------------------------------------------------------
def print_matrix(M, scale=1.0, name="[K]", fmt="{:9.4f}"):
    print(f"  {name} (x {scale:g}):")
    for row in np.atleast_2d(M) / scale:
        print("    " + "  ".join(fmt.format(v + 0.0) for v in row))


def e3(v):
    """A number the way the text prints it: three significant figures, x 10^n."""
    return "0" if v == 0 else f"{v:.2e}"


def plot(nodes, members, res, scale=None, filename="truss_deformed.png"):
    """Undeformed (dashed) and magnified deformed (solid) truss, like the text's Fig. 4.6."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plot)")
        return
    xy = np.array(nodes, dtype=float); U = res["U"].reshape(-1, 2)
    span = np.ptp(xy, axis=0).max()
    if scale is None:
        scale = 0.08 * span / max(np.abs(U).max(), 1e-30)
    d = xy + scale * U
    fig, ax = plt.subplots(figsize=(4.8, 4.8))
    for e, (i, j) in enumerate(members):
        ax.plot(xy[[i - 1, j - 1], 0], xy[[i - 1, j - 1], 1], "k--", lw=1)
        ax.plot(d[[i - 1, j - 1], 0], d[[i - 1, j - 1], 1], "-", lw=2.5,
                color="tab:red" if res["N"][e] < 0 else "tab:blue")
        mx, my = d[[i - 1, j - 1]].mean(axis=0)
        ax.text(mx, my, f" {e + 1}: {res['N'][e]:+.2f} kN", fontsize=8)
    for n, (x, y) in enumerate(xy):
        ax.text(x, y, f"  {n + 1}", fontsize=9, va="top")
    ax.set_aspect("equal"); ax.set_title(f"deformed shape x {scale:.3g} (blue tension, red compression)", fontsize=9)
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(filename, dpi=150); plt.close(fig)
    print(f"  saved {filename}")


def report(res, text=None):
    """Print the back-substitution of a solved truss member by member. text: optional dict of printed values."""
    for e in range(len(res["N"])):
        ul, bl = res["u_loc"][e], res["b_loc"][e]
        t = (text or {}).get(e + 1, {})
        print(f"  Element {e + 1}: beta = {res['beta'][e]:.4g} deg, L = {res['L'][e]:.4f} m, dofs {res['dofs'][e]}")
        print(f"    {{u'}} = [T]{{u}} = [{e3(ul[0])}, {e3(ul[1])}] m" + (f"   (text {t['u']})" if "u" in t else ""))
        print(f"    {{b'}} = [k']{{u'}} = [{bl[0]:.3f}, {bl[1]:.3f}] kN" + (f"   (text {t['b']})" if "b" in t else ""))
        sp = res["sigma_pair"][e]
        print(f"    {{sigma}} = {{b'}}/A = [{sp[0]:.2f}, {sp[1]:.2f}] kN/m2" + (f"   (text {t['s']})" if "s" in t else ""))
        print(f"    N = b'2 = {res['N'][e]:+.3f} kN ({state(res['N'][e])}), sigma = N/A = {res['sigma'][e]:+.2f} kN/m2"
              + (f"   (text Table 4.3: {t['N']})" if "N" in t else ""))


if __name__ == "__main__":
    np.set_printoptions(linewidth=110)

    # ---- Sec. 4.2.2, Fig. 4.4: where an element's k_ab goes in [K] ----------------------
    print("Assembly map of Fig. 4.4 (element 1: node 1 -> 2, element 2: node 2 -> 3)")
    for e, (i, j) in enumerate([(1, 2), (2, 3)]):
        mp = assembly_map(i, j)
        print(f"  element {e + 1}: dofs {element_dofs(i, j)};  " +
              "  ".join(f"k{a}{b}->K{r}{c}" for (a, b), (r, c) in mp.items() if a in (1, 3) and b in (1, 3)))
    print("  k^2_31 -> K%d%d  (text: K53)" % assembly_map(2, 3)[(3, 1)])

    # ---- Worked Example 4.1, with the text's data -------------------------------------
    E, A, P = 200e6, 0.04, -10.0
    nodes = [(0.0, 0.0), (4.0, 0.0), (0.0, 5.0)]
    members = [(1, 2), (2, 3), (1, 3)]
    fixed, loads = [1, 2, 5], {4: P}
    print("\nWorked Example 4.1 (Fig. 4.5): E = 200e6 kN/m2, A = 0.04 m2, 10 kN down at node 2, U1 = U2 = U5 = 0")
    print("  text's data, as in its MATLAB code (Sec. 4.4.1): L = 4, 6.4, 5 m; beta = 0, 128.7, 90 deg")
    tx = solve_truss(nodes, members, E, A, fixed, loads, L=[4.0, 6.4, 5.0], beta=[0.0, 128.7, 90.0])

    print("\n  Local stiffness (4.19)-(4.21):")
    for e, txt in enumerate(["2.00", "1.25", "1.60"]):
        print(f"    [k'{e + 1}] = {tx['k_loc'][e][0, 0] / 1e6:.4f} x 1e6 [[1, -1], [-1, 1]]   (text {txt} x 1e6)")
    print("\n  Element global stiffness [k] = [T]^T [k'] [T]  (4.22)-(4.24):")
    print_matrix(tx["k"][0], 1e6, "[k1], beta = 0 deg   (text (4.22): 2.00, -2.00 at (1,1), (1,3), (3,1), (3,3))")
    print_matrix(tx["k"][1], 1e5, "[k2], beta = 128.7 deg (text (4.23): 4.89, -6.10, -4.89, 6.10 / 7.61 ...)")
    print_matrix(tx["k"][2], 1e6, "[k3], beta = 90 deg  (text (4.24): 1.60, -1.60 at (2,2), (2,4), (4,2), (4,4))")
    err = max(np.abs(tx["k"][e] - k_global_explicit(E * A, tx["L"][e], tx["c"][e], tx["s"][e])).max() for e in range(3))
    print(f"    explicit form (4.13) agrees with [T]^T[k'][T] to {err:.1e} kN/m")
    print(f"    c, s of element 2 = {tx['c'][1]:.5f}, {tx['s'][1]:.5f}")

    print("\n  Assembled [K] (4.25):   (text: 20 0 -20 0 0 0 / 0 16 0 0 0 -16 / -20 0 24.9 -6.10 -4.89 6.10 /")
    print("                           0 0 -6.10 7.61 6.10 -7.61 / 0 0 -4.89 6.10 4.89 -6.10 / 0 -16 6.10 -7.61 -6.10 23.6)")
    print_matrix(tx["K"], 1e5, "[K]")
    print("  {R} (4.26) =", tx["R"], "+ B1, B2, B5 at dofs 1, 2, 5   (text: 0+B1, 0+B2, 0+0, 0-10, 0+B5, 0+0)")
    print("  reduced system (4.28): free dofs", tx["free"])
    print_matrix(tx["K"][np.ix_([2, 3, 5], [2, 3, 5])], 1e5, "[K] reduced  (text: 24.9 -6.10 6.10 / -6.10 7.61 -7.61 / 6.10 -7.61 23.6)")

    U = tx["U"]
    print("\n  Solution (4.29):")
    txtU = ["0", "0", "-4.01e-6", "-2.26e-5", "0", "-6.25e-6"]
    for d in range(6):
        print(f"    U{d + 1} = {U[d]: .5e} m   (text {txtU[d]})")
    print("  [K]{U} (4.30) =", np.array2string(tx["K"] @ U, precision=3, suppress_small=True), "  (text: 8, 10, 0, -10, -8, 0)")
    print("  Reactions (4.31), Table 4.2:")
    for d, txt in zip((1, 2, 5), ("8", "10", "-8")):
        print(f"    B{d} = {tx['B'][d]: .4f} kN   (text {txt})")
    print(f"    check: sum of x forces = {tx['B'][1] + tx['B'][5]:.1e}, sum of y forces = {tx['B'][2] + P:.1e}")

    print("\n  Element global dofs (4.32): " + "; ".join(
        f"u^{e + 1} = [" + ", ".join(e3(v) for v in tx["u_glob"][e]) + "]" for e in range(3)))
    print("  Back to the members (4.33)-(4.41):")
    report(tx, {1: {"u": "0, -4.01e-6", "b": "8, -8", "s": "200, -200", "N": "8 compression"},
                2: {"u": "-1.51e5 [misprint, read -1.51e-5], -4.9e-6", "b": "-12.8, 12.8", "s": "-320.2, 320.2",
                    "N": "12.8 tension"},
                3: {"u": "0, -6.25e-6", "b": "10, -10", "s": "250, -250", "N": "10 compression"}})

    print("\n  Where the text differs from this printout")
    print("   * (4.35): u'1 of element 2 is printed -1.51 x 10^5. It is -1.51 x 10^-5 m:")
    print(f"       c U3 + s U4 = {tx['c'][1]:.4f} x ({e3(U[2])}) + {tx['s'][1]:.4f} x ({e3(U[3])}) = {tx['u_loc'][1][0]:.4e} m;")
    print("       (4.36) then gives b' = 1.25e6 x (-1.51e-5 + 4.88e-6) = -12.8 kN only with the negative exponent.")
    print(f"   * (4.40): sigma2 is printed 320.2 kN/m2. The text's own data (beta2 = 128.7 deg) give N2 = {tx['N'][1]:.4f} kN,")
    print(f"       sigma2 = {tx['sigma'][1]:.2f} -> 320.3; 320.2 is the exact-geometry value 2 sqrt(41) / 0.04 = "
          f"{2 * math.sqrt(41) / 0.04:.2f} (below).")
    print("       Every other printed number is the text's data to the printed digits (B1 = 8.01, N1 = 8.01 print as 8).")
    print("   * (4.24): the product for element 3 is written with [k'2]; it is [k'3] (the result, 1.60e6, is right).")
    print("   * Sec. 4.2.2, element 1, last row: 'k14 -> K44' should read k44 -> K44.")
    print("   * Table 4.1 is titled 'local dofs' but lists the global nodal dofs U1 ... U6; the local dofs of")
    print(f"       element 2 are [{e3(tx['u_loc'][1][0])}, {e3(tx['u_loc'][1][1])}] m, not U3, U4.")

    # ---- the same truss from exact coordinates, and the closed form --------------------
    print("\nThe same truss from the node coordinates (L2 = sqrt(41) m, beta2 = atan2(5, -4))")
    ex = solve_truss(nodes, members, E, A, fixed, loads)
    cf = we41_exact(4.0, 5.0, -P, E * A)
    print(f"  beta2 = {ex['beta'][1]:.4f} deg, L2 = {ex['L'][1]:.4f} m, EA/L2 = {ex['k_loc'][1][0, 0] / 1e6:.5f} x 1e6")
    print("  dof   FEM (coordinates)   closed form         FEM (text's data)")
    for d in range(6):
        print(f"  U{d + 1}   {ex['U'][d]: .6e}     {cf['U'][d]: .6e}     {tx['U'][d]: .6e}")
    for e in range(3):
        print(f"  N{e + 1}   {ex['N'][e]: .6f}        {cf['N'][e]: .6f}        {tx['N'][e]: .6f} kN")
    for d in (1, 2, 5):
        print(f"  B{d}   {ex['B'][d]: .6f}        {cf['B'][d]: .6f}        {tx['B'][d]: .6f} kN")
    print(f"  max |FEM - closed form|: U {np.abs(ex['U'] - cf['U']).max():.1e} m,"
          f" N {max(abs(a - b) for a, b in zip(ex['N'], cf['N'])):.1e} kN")
    mj = method_of_joints(nodes, members, fixed, loads)
    print(f"  method of joints (no stiffness): N = {np.round(mj['N'], 4)}, B = "
          + ", ".join(f"B{d} = {v:.4f}" for d, v in mj["B"].items()))

    print("\nInput-precision study: beta2 and L2 given to more digits (the bar element itself is exact here,")
    print("so the only error in Worked Example 4.1 is the rounding of the input data)")
    print("  beta2 (deg)    L2 (m)       U3 (m)          U4 (m)          sigma2 (kN/m2)   |U4 error|")
    b_ex, L_ex = cf["beta2"], cf["L2"]
    for nd in (1, 2, 3, 4, 6, 10):
        bb, LL = round(b_ex, nd), round(L_ex, nd)
        r = solve_truss(nodes, members, E, A, fixed, loads, L=[4.0, LL, 5.0], beta=[0.0, bb, 90.0])
        print(f"  {bb:<13.{nd}f}  {LL:<11.{min(nd, 8)}f}  {r['U'][2]: .6e}   {r['U'][3]: .6e}   {r['sigma'][1]:10.4f}"
              f"       {abs(r['U'][3] - cf['U'][3]):.2e}")
    print(f"  exact          {L_ex:<11.8f}  {cf['U'][2]: .6e}   {cf['U'][3]: .6e}   {cf['N'][1] / A:10.4f}")
    print("  (the text's row is beta2 = 128.7, L2 = 6.4)")

    # ---- a small determinate truss: method of joints vs FEM vs closed form --------------
    print("\nA small determinate truss: span 6 m, height 4 m, 16 kN down at the apex; node 1 pinned,")
    print("node 2 on a roller (U4 = 0); members 1: 1 -> 2 (tie), 2: 2 -> 3, 3: 1 -> 3 (rafters); EA = 8e6 kN")
    tn = [(0.0, 0.0), (6.0, 0.0), (3.0, 4.0)]; tm = [(1, 2), (2, 3), (1, 3)]
    tf, tl = [1, 2, 4], {6: -16.0}
    joints = method_of_joints(tn, tm, tf, tl)
    fe = solve_truss(tn, tm, E, A, tf, tl)
    tc = triangle_exact(6.0, 4.0, 16.0, E * A)
    print("  Joint 3: 2 N sin(alpha) = -16 with sin(alpha) = 4/5 -> rafters N = -10 kN; joint 1: N_tie = -N cos(alpha) = 6 kN")
    print("  member  joints      FEM         closed form")
    for e in range(3):
        print(f"  {e + 1}       {joints['N'][e]: .4f}   {fe['N'][e]: .4f}    {tc['N'][e]: .4f} kN  ({state(fe['N'][e])})")
    for d in tf:
        print(f"  B{d}      {joints['B'][d]: .4f}   {fe['B'][d]: .4f}    {tc['B'][d]: .4f} kN")
    print(f"  apex deflection: FEM U6 = {fe['U'][5]:.6e} m, virtual work = {tc['U'][5]:.6e} m;"
          f" roller U3 = {fe['U'][2]:.4e} ({tc['U'][2]:.4e}) m")
    print("  span/height   N_rafter FEM / exact      U6 FEM / exact (m)")
    for hgt in (1.0, 2.0, 4.0, 8.0):
        r = solve_truss([(0, 0), (6, 0), (3, hgt)], tm, E, A, tf, tl); c_ = triangle_exact(6.0, hgt, 16.0, E * A)
        print(f"  {6 / hgt:<12.3g}  {r['N'][1]:9.4f} / {c_['N'][1]:9.4f}   {r['U'][5]: .5e} / {c_['U'][5]: .5e}")
    print("  With joint loads only, u is linear along every member, which is exactly the two-node element's")
    print("  shape: the finite element answer equals the closed form on the coarsest mesh.")

    plot(nodes, members, tx)

    # ---- your problem: edit and run -------------------------------------
    # nodes   = [(0, 0), (3, 0), (3, 4)]          # node i -> nodes[i-1], m
    # members = [(1, 2), (2, 3), (1, 3)]          # element e: node i -> node j (beta measured from i)
    # res = solve_truss(nodes, members, E=200e6, A=0.04, fixed=[1, 2, 4], loads={5: 20.0})
    # print_matrix(res["K"], 1e5); print(res["U"]); print(res["B"]); report(res)
    # print(method_of_joints(nodes, members, [1, 2, 4], {5: 20.0}))   # determinate trusses only
