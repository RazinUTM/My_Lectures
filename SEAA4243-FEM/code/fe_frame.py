"""
SEAA 4243 Finite Element Method - the plane frame: beam-column elements, transformation and assembly
====================================================================================================

Companion code for the Frame Explorer (1D elements, Part 5: plane frame).

What it does
    Solves a plane rigid-jointed frame with the two-node beam-column element of the text: the bar
    element of Chapter 2 and the Euler-Bernoulli beam element of Chapter 3 put together, three
    dofs per node (u, v, theta), turned into the global x-y axes by a 6 x 6 transformation matrix:
      1. local matrix        [k'] (6 x 6) = bar (EA/L) + beam (12EI/L^3, 6EI/L^2, 4EI/L, 2EI/L)   (4.43)
      2. member loads        {q'} = equivalent nodal loads of a uniform load perpendicular to the
                             member (qL/2, qL^2/12, qL/2, -qL^2/12), an axial uniform load (qL/2,
                             qL/2) and point loads on the member                     (3.45), (2.42b)
      3. transformation      {d'} = [T]{d}, [T] from beta (4.51); [k] = [T]^T[k'][T],
                             {r} = [T]^T{r'}                                        (4.45)-(4.51)
      4. assembly            by global dof numbers, dofs 3i-2 (x), 3i-1 (y), 3i (theta) at node i
      5. supports and loads  joint loads straight into {R}; restrained rows and columns struck out,
                             the reduced system solved, reactions B = [K]{D} - {R}    (4.60)-(4.66)
      6. back to the member  {d'} = [T]{d}, {b'} = [k']{d'} - {q'}                   (4.69)-(4.72)
                             and from {b'} the end actions N, V, M at both ends, and N(x), V(x),
                             M(x) and the exact deflected shape along every member.
    It reproduces Worked Example 4.2 number by number, and checks the element against classical
    results: a propped cantilever, a pinned-base and a fixed-base portal frame (slope-deflection).

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapter 4, Section 4.3)
    d1 ... d6   element global dofs: x, y, theta at element node 1, then at element node 2 (Fig. 4.9)
    d'1 ... d'6 local dofs (primed): d'1, d'4 along the member (bar), d'2, d'5 across it and
                d'3, d'6 rotations (beam), Fig. 4.8                                         (4.42)
        [k'] = beam-column stiffness, 6 x 6                                                 (4.43)
        {r'} = {q'} + {b'}: equivalent nodal loads + end forces                             (4.44)
        {d'} = [T]{d},  {r} = [T]^T{r'},  [k] = [T]^T[k'][T]                     (4.45)-(4.47)
        [T] = [[c, s, 0], [-s, c, 0], [0, 0, 1]] on each node, c = cos(beta), s = sin(beta)  (4.51)
        [K]{D} = {R}, {R} = loads + reactions B at the restrained dofs                  (4.60)-(4.62)
        {b'} = [k']{d'} - {q'}  (the end forces of the member in its own axes; Eq. (4.8))  (4.70)
        Hermite shape functions N1 ... N4 of the beam (3.19); the bar part is linear (2.16).
    beta is the angle from the global x axis to the member axis x', anticlockwise, pointing from
    element node 1 to element node 2 (Fig. 4.9); y' is x' turned 90 degrees anticlockwise.
    Units: kN and m, as in the text (E in kN/m2, I in m4, moments in kN m).

Conventions chosen here (and where they come from)
    - Global dofs: node i carries D_{3i-2} (x), D_{3i-1} (y), D_{3i} (theta, anticlockwise), as in
      Fig. 4.10(b). Python indexes from 0 inside the code; every dof and node number printed is the
      text's (from 1).
    - Element node order = the order of the member's end nodes in `members`. Worked Example 4.2:
      element 1 runs from node 1 (the pin) up to node 2 (beta = 90 deg), element 2 from node 2 to
      node 3 (beta = 0), as in its MATLAB code (Sec. 4.4.2: th1 = 90, th2 = 0).
    - Member loads are given in the member's local axes: a uniform load q (kN/m) is positive along
      +y', so a downward load on a member with beta = 0 is negative (the MATLAB code's q = -5).
      Loads given per unit length in global x, y (self-weight, say) are turned into local ones.
    - {b'} are the forces and moments that the joints apply to the member's ends, in the local dof
      directions (the text's b'). The end actions printed for design use the structural signs:
          N  tension positive          N1 = -b'1,  N2 = +b'4
          V  = dM/dx (upward resultant on the part of the member to the left of the section)
                                       V1 = +b'2,  V2 = -b'5
          M  sagging positive (tension on the -y' face: the underside of a member with beta = 0,
             the right-hand face of a column going up, beta = 90)
                                       M1 = -b'3,  M2 = +b'6
      and along the member  N(x) = -b'1 - qx x,  V(x) = b'2 + q x,  M(x) = -b'3 + b'2 x + q x^2 / 2
      (plus the point loads). The text itself stops at {b'}; N, V, M are added here.
    - Worked Example 4.2 uses I = 1.333e-4 m4, the value in its MATLAB code and the value behind every
      printed matrix (12EI/L^3 = 2.56e3 for L = 5 m). The caption of Fig. 4.10 says 1e-4 (see the
      printout: that is what the "Software" columns of Tables 4.5 and 4.6 appear to have used).
    - Supports: a list of restrained global dofs (the text's D1 = D2 = D7 = D8 = D9 = 0), joint loads:
      {dof: value}, member loads: {element: [("uniform", q), ("axial", qx), ("point", a, P),
      ("point_axial", a, P), ("global", wx, wy)]}.

Run
    python fe_frame.py               Worked Example 4.2 in full (every matrix and number of Eqs.
                                     (4.52)-(4.72) and Tables 4.4-4.6, the text's values in brackets,
                                     'ok' when they agree to the printed digits), member end actions
                                     and the moment along each member, the classical checks and a
                                     mesh study; with matplotlib also frame_deformed.png (the text's
                                     Fig. 4.11) and frame_moment.png (bending moment diagram).
    python fe_frame.py --exercises   also solves Exercises 4 and 5 of Sec. 4.5 (frames).

Use in your own work
    from fe_frame import solve_frame, end_actions, member_actions
    nodes = [(0, 0), (0, 5), (4, 5)]                 # node i at nodes[i-1], in m
    members = [(1, 2), (2, 3)]                       # element e joins these nodes (node 1 -> node 2)
    res = solve_frame(nodes, members, E=200e6, A=0.04, I=1.333e-4, fixed=[1, 2, 7, 8, 9],
                      loads={4: 10.0}, member_loads={2: [("uniform", -5.0)]})
    print(res["D"]); print(res["B"]); print(res["b_loc"][1])     # dofs, reactions {dof: B}, {b'2}
    print(end_actions(res, 2)); print(member_actions(res, 2, [0, 1, 2, 3, 4]))

Requires Python 3.8+ and numpy; matplotlib only for the plots.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math
import sys

import numpy as np


# ---------------------------------------------------------------------------
# One member: geometry, [T], [k'], [k], {q'}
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
    """Beam-column transformation matrix (4.51): {d'} = [T]{d}, 6 x 6."""
    t = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    T = np.zeros((6, 6)); T[:3, :3] = t; T[3:, 3:] = t
    return T


def k_local(E, A, I, L):
    """Local stiffness of the beam-column element (4.43), 6 x 6: bar (2.41a) in rows/columns 1, 4 and
    Euler-Bernoulli beam (3.43) in rows/columns 2, 3, 5, 6."""
    a = E * A / L
    b, c, d, e = 12 * E * I / L ** 3, 6 * E * I / L ** 2, 4 * E * I / L, 2 * E * I / L
    return np.array([[a, 0, 0, -a, 0, 0],
                     [0, b, c, 0, -b, c],
                     [0, c, d, 0, -c, e],
                     [-a, 0, 0, a, 0, 0],
                     [0, -b, -c, 0, b, -c],
                     [0, c, e, 0, -c, d]], dtype=float)


def k_global(k_loc, T):
    """Element global stiffness [k] = [T]^T [k'] [T] (4.47)."""
    return T.T @ k_loc @ T


def q_uniform(L, q, qx=0.0):
    """Equivalent nodal loads {q'} of a uniform load q across the member (+y') and qx along it (+x'):
    bar part (2.42b) qx L/2, qx L/2; beam part (3.45) qL/2, qL^2/12, qL/2, -qL^2/12."""
    return np.array([qx * L / 2, q * L / 2, q * L ** 2 / 12, qx * L / 2, q * L / 2, -q * L ** 2 / 12])


def q_point(L, a, P, Px=0.0):
    """Equivalent nodal loads {q'} = int P delta(x - a) N_i dx of a point load P across the member (+y')
    and Px along it, at distance a from element node 1 (Hermite N_i of (3.19), linear N_i of (2.16))."""
    b = L - a
    return np.array([Px * b / L, P * b ** 2 * (3 * a + b) / L ** 3, P * a * b ** 2 / L ** 2,
                     Px * a / L, P * a ** 2 * (a + 3 * b) / L ** 3, -P * a ** 2 * b / L ** 2])


def local_loads(L, c, s, loads):
    """Turn a member's load list into local components: [("uniform", q, qx), ("point", a, P, Px), ...].

    ("uniform", q)          q per unit length across the member (+y')
    ("axial", qx)           qx per unit length along the member (+x')
    ("point", a, P)         P across the member at a from element node 1
    ("point_axial", a, P)   P along the member at a
    ("global", wx, wy)      per unit length of member, in global x and y (wy = -self weight)
    """
    out = []
    for ld in loads or []:
        kind = ld[0]
        if kind == "uniform":
            out.append(("uniform", float(ld[1]), float(ld[2]) if len(ld) > 2 else 0.0))
        elif kind == "axial":
            out.append(("uniform", 0.0, float(ld[1])))
        elif kind == "global":
            wx, wy = float(ld[1]), float(ld[2])
            out.append(("uniform", -s * wx + c * wy, c * wx + s * wy))
        elif kind == "point":
            out.append(("point", float(ld[1]), float(ld[2]), float(ld[3]) if len(ld) > 3 else 0.0))
        elif kind == "point_axial":
            out.append(("point", float(ld[1]), 0.0, float(ld[2])))
        else:
            raise ValueError(f"unknown member load {kind!r}")
        if out[-1][0] == "point" and not 0.0 <= out[-1][1] <= L:
            raise ValueError("a point load must lie on the member: 0 <= a <= L")
    return out


def q_element(L, loads_loc):
    """{q'} of a member: the sum of the equivalent nodal loads of its (local) loads."""
    q = np.zeros(6)
    for ld in loads_loc:
        q += q_uniform(L, ld[1], ld[2]) if ld[0] == "uniform" else q_point(L, ld[1], ld[2], ld[3])
    return q


def element_dofs(i, j):
    """Global dofs (text numbering, from 1) of a member from node i to node j."""
    return [3 * i - 2, 3 * i - 1, 3 * i, 3 * j - 2, 3 * j - 1, 3 * j]


def hermite(L, x):
    """Hermite shape functions (3.19) and their second derivatives, for v = N1 v1 + N2 th1 + N3 v2 + N4 th2."""
    xi = np.asarray(x, dtype=float) / L
    N = np.array([1 - 3 * xi ** 2 + 2 * xi ** 3, L * (xi - 2 * xi ** 2 + xi ** 3),
                  3 * xi ** 2 - 2 * xi ** 3, L * (-xi ** 2 + xi ** 3)])
    N2 = np.array([(-6 + 12 * xi) / L ** 2, (-4 + 6 * xi) / L, (6 - 12 * xi) / L ** 2, (-2 + 6 * xi) / L])
    return N, N2


# ---------------------------------------------------------------------------
# The whole frame
# ---------------------------------------------------------------------------
def _per_member(v, m, name):
    if np.ndim(v) == 0:
        return [float(v)] * m
    if len(v) != m:
        raise ValueError(f"{name} needs one value per member ({m})")
    return [float(x) for x in v]


def solve_frame(nodes, members, E, A, I, fixed, loads=None, member_loads=None, L=None, beta=None,
                prescribed=None):
    """Finite element solution of a plane frame (Sec. 4.3).

    nodes        [(x, y), ...]   node i is nodes[i-1]
    members      [(i, j), ...]   element e (from 1) runs from node i to node j (element nodes 1 and 2)
    E, A, I      one value, or one per member
    fixed        restrained global dofs, text numbering (e.g. [1, 2, 7, 8, 9])
    loads        {dof: joint load}, text numbering (e.g. {4: 10.0}); kN or kN m
    member_loads {element: [load, ...]} with the loads of local_loads(), e.g. {2: [("uniform", -5.0)]}
    L, beta      optional per-member length and angle in degrees, to use given (rounded) data in place
                 of the coordinates
    prescribed   optional {dof: value} for a restrained dof that moves (support settlement); default 0

    Returns a dict (arrays 0-based; dof and node numbers in lists are the text's, from 1):
      L, beta, c, s, T, k_loc ([k']), k ([k]), q_loc ({q'}), q_glob ([T]^T{q'}), dofs, loads_loc,
      K, R (known loads: joint loads + [T]^T{q'}), D (all dofs), free, fixed, B {dof: reaction},
      d_glob ({d}), d_loc ({d'}), b_loc ({b'} = [k']{d'} - {q'}), b_glob ([T]^T{b'}), E, A, I.
    """
    m = len(members); nn = len(nodes); ndof = 3 * nn
    E = _per_member(E, m, "E"); A = _per_member(A, m, "A"); I = _per_member(I, m, "I")
    Ls, betas, cs_, ss_ = [], [], [], []
    for e, (i, j) in enumerate(members):
        Lg, c, s, bdeg = direction_cosines(nodes[i - 1], nodes[j - 1])
        if beta is not None:
            bdeg = float(beta[e]); c, s = cs_from_beta(bdeg)
        elif abs(c) < 1e-14 or abs(s) < 1e-14:
            c, s = cs_from_beta(round(bdeg))         # vertical or horizontal: exact 0 and 1
        if L is not None:
            Lg = float(L[e])
        Ls.append(Lg); betas.append(bdeg); cs_.append(c); ss_.append(s)

    K = np.zeros((ndof, ndof)); R = np.zeros(ndof)
    Ts, kls, kgs, qls, qgs, dofs, lls = [], [], [], [], [], [], []
    for e, (i, j) in enumerate(members):
        T = T_matrix(cs_[e], ss_[e]); kl = k_local(E[e], A[e], I[e], Ls[e]); kg = k_global(kl, T)
        ll = local_loads(Ls[e], cs_[e], ss_[e], (member_loads or {}).get(e + 1, []))
        ql = q_element(Ls[e], ll); qg = T.T @ ql     # (4.46) for the load part of {r'}
        d = element_dofs(i, j); d0 = [x - 1 for x in d]
        K[np.ix_(d0, d0)] += kg                      # assembly: k^e_ab -> K_{d_a d_b}
        R[d0] += qg
        Ts.append(T); kls.append(kl); kgs.append(kg); qls.append(ql); qgs.append(qg); dofs.append(d); lls.append(ll)
    for dof, P in (loads or {}).items():
        R[dof - 1] += P                              # joint loads go straight into {R} (Sec. 4.3.3)

    fixed0 = sorted(int(d) - 1 for d in fixed)
    free0 = [d for d in range(ndof) if d not in fixed0]
    D = np.zeros(ndof)
    for dof, v in (prescribed or {}).items():
        D[dof - 1] = v
    rhs = R[free0] - K[np.ix_(free0, fixed0)] @ D[fixed0]
    Kff = K[np.ix_(free0, free0)]
    if np.linalg.matrix_rank(Kff) < len(free0):
        raise ValueError("the reduced [K] is singular: the frame is a mechanism or is not supported enough")
    D[free0] = np.linalg.solve(Kff, rhs)             # (4.63)-(4.64), "\" in the text's MATLAB code
    Bvec = K @ D - R                                 # (4.65): the struck rows, evaluated afterwards
    B = {d + 1: float(Bvec[d]) for d in fixed0}

    d_glob, d_loc, b_loc, b_glob = [], [], [], []
    for e in range(m):
        dg = D[[x - 1 for x in dofs[e]]]             # (4.67), (4.68)
        dl = Ts[e] @ dg                              # (4.45): (4.69), (4.71)
        bl = kls[e] @ dl - qls[e]                    # Eq. (4.8): (4.70), (4.72)
        d_glob.append(dg); d_loc.append(dl); b_loc.append(bl); b_glob.append(Ts[e].T @ bl)
    return {"L": Ls, "beta": betas, "c": cs_, "s": ss_, "T": Ts, "k_loc": kls, "k": kgs, "q_loc": qls,
            "q_glob": qgs, "dofs": dofs, "loads_loc": lls, "K": K, "R": R, "D": D,
            "free": [d + 1 for d in free0], "fixed": [d + 1 for d in fixed0], "B": B,
            "d_glob": d_glob, "d_loc": d_loc, "b_loc": b_loc, "b_glob": b_glob, "E": E, "A": A, "I": I,
            "nodes": [tuple(map(float, p)) for p in nodes], "members": [tuple(mm) for mm in members],
            "joint_loads": dict(loads or {})}


# ---------------------------------------------------------------------------
# Inside a member: end actions, N(x), V(x), M(x), deflected shape
# ---------------------------------------------------------------------------
def end_actions(res, e):
    """N, V, M at both ends of element e (from 1), structural signs (see the module docstring)."""
    b = res["b_loc"][e - 1]
    return {"N1": -b[0], "V1": b[1], "M1": -b[2], "N2": b[3], "V2": -b[4], "M2": b[5]}


def member_actions(res, e, x):
    """N(x), V(x), M(x) along element e (from 1) at distances x from element node 1, by statics from
    the end forces {b'} and the member loads (exact for Euler-Bernoulli members). Returns (N, V, M)."""
    x = np.atleast_1d(np.asarray(x, dtype=float)); b = res["b_loc"][e - 1]
    N = -b[0] + 0 * x; V = b[1] + 0 * x; M = -b[2] + b[1] * x
    for ld in res["loads_loc"][e - 1]:
        if ld[0] == "uniform":
            q, qx = ld[1], ld[2]
            N = N - qx * x; V = V + q * x; M = M + q * x ** 2 / 2
        else:
            a, P, Px = ld[1], ld[2], ld[3]
            past = (x > a).astype(float)
            N = N - Px * past; V = V + P * past; M = M + P * (x - a) * past
    return N, V, M


def _particular(L, EA, EI, loads_loc, x):
    """Displacements of a member with both ends clamped under its own loads (exact Euler-Bernoulli):
    u_p (along) and v_p (across), and v_p''. Added to the end-dof interpolation they give the exact field."""
    up = 0 * x; vp = 0 * x; vp2 = 0 * x
    for ld in loads_loc:
        if ld[0] == "uniform":
            q, qx = ld[1], ld[2]
            vp = vp + q * x ** 2 * (L - x) ** 2 / (24 * EI)
            vp2 = vp2 + q * (L ** 2 - 6 * L * x + 6 * x ** 2) / (12 * EI)
            up = up + qx * x * (L - x) / (2 * EA)
        else:
            a, P, Px = ld[1], ld[2], ld[3]; b = L - a
            left = x <= a
            xl = np.where(left, x, L - x); al, bl = np.where(left, a, b), np.where(left, b, a)
            vp = vp + P * bl ** 2 * xl ** 2 * (3 * al * L - xl * (3 * al + bl)) / (6 * EI * L ** 3)
            vp2 = vp2 + P * bl ** 2 * (6 * al * L - 6 * xl * (3 * al + bl)) / (6 * EI * L ** 3)
            up = up + np.where(left, Px * b * x, Px * a * (L - x)) / (EA * L)
    return up, vp, vp2


def member_displacement(res, e, x, exact=True):
    """Local displacements u'(x), v'(x) and the curvature moment EI v'' along element e (from 1).

    exact=True adds the clamped-member solution of the member loads to the shape-function
    interpolation of the end dofs (exact for Euler-Bernoulli); exact=False is the bare finite
    element field (linear u, Hermite cubic v), whose EI v'' converges to M(x) as the mesh is refined.
    Returns (u, v, EIv2)."""
    x = np.atleast_1d(np.asarray(x, dtype=float)); i = e - 1
    L, d = res["L"][i], res["d_loc"][i]
    EA, EI = res["E"][i] * res["A"][i], res["E"][i] * res["I"][i]
    N, N2 = hermite(L, x)
    u = (1 - x / L) * d[0] + x / L * d[3]
    v = N.T @ d[[1, 2, 4, 5]]
    M = EI * (N2.T @ d[[1, 2, 4, 5]])
    if exact:
        up, vp, vp2 = _particular(L, EA, EI, res["loads_loc"][i], x)
        u, v, M = u + up, v + vp, M + EI * vp2
    return u, v, M


def moment_extremes(res, e):
    """Where M(x) can peak in element e: its ends, the points where V(x) = 0 inside a uniformly loaded
    stretch, and the point loads. Returns (x_max, M_max, x_min, M_min), exact (no sampling)."""
    L = res["L"][e - 1]; cand = [0.0, L]
    pts = sorted(ld[1] for ld in res["loads_loc"][e - 1] if ld[0] == "point")
    cand += pts
    q = sum(ld[1] for ld in res["loads_loc"][e - 1] if ld[0] == "uniform")
    if q != 0.0:
        for lo, hi in zip([0.0] + pts, pts + [L]):          # V is linear between point loads
            V0 = member_actions(res, e, [lo + 1e-12 * L])[1][0] - q * 1e-12 * L
            xs = lo - V0 / q
            if lo < xs < hi:
                cand.append(xs)
    x = np.array(cand); M = member_actions(res, e, x)[2]
    return x[np.argmax(M)], M.max(), x[np.argmin(M)], M.min()


def equilibrium(res):
    """Resultant of all loads + reactions on the whole frame: (sum Fx, sum Fy, sum M about the origin)."""
    F = np.zeros(3)
    def add(fx, fy, mz, x, y):
        F[0] += fx; F[1] += fy; F[2] += mz + x * fy - y * fx
    for dof, P in list(res["joint_loads"].items()) + list(res["B"].items()):
        n, k = (dof - 1) // 3, (dof - 1) % 3
        x, y = res["nodes"][n]
        add(P if k == 0 else 0.0, P if k == 1 else 0.0, P if k == 2 else 0.0, x, y)
    for e, (i, j) in enumerate(res["members"]):
        c, s, L = res["c"][e], res["s"][e], res["L"][e]; x1, y1 = res["nodes"][i - 1]
        for ld in res["loads_loc"][e]:
            if ld[0] == "uniform":
                fl, fx_, at = ld[1] * L, ld[2] * L, L / 2
            else:
                fl, fx_, at = ld[2], ld[3], ld[1]
            add(c * fx_ - s * fl, s * fx_ + c * fl, 0.0, x1 + c * at, y1 + s * at)
    return F


def refine(model, n):
    """Split every member of a model dict into n equal elements (new nodes numbered after the old ones,
    so the original dof numbers are kept). Member loads follow their element."""
    nodes = [tuple(p) for p in model["nodes"]]; members, ml = [], {}
    props = {k: _per_member(model[k], len(model["members"]), k) for k in ("E", "A", "I")}
    newp = {k: [] for k in props}
    for e, (i, j) in enumerate(model["members"]):
        p1, p2 = np.array(nodes[i - 1], float), np.array(nodes[j - 1], float)
        L = float(np.linalg.norm(p2 - p1)); chain = [i]
        for k in range(1, n):
            nodes.append(tuple(p1 + (p2 - p1) * k / n)); chain.append(len(nodes))
        chain.append(j)
        for k in range(n):
            members.append((chain[k], chain[k + 1]))
            for key in props:
                newp[key].append(props[key][e])
            sub = []
            for ld in model.get("member_loads", {}).get(e + 1, []):
                if ld[0] in ("point", "point_axial"):
                    a = ld[1] - k * L / n
                    if 0 <= a < L / n or (k == n - 1 and abs(a - L / n) < 1e-12):
                        sub.append((ld[0], a) + tuple(ld[2:]))
                else:
                    sub.append(ld)
            if sub:
                ml[len(members)] = sub
    out = dict(model); out.update(nodes=nodes, members=members, member_loads=ml, **newp)
    return out


# ---------------------------------------------------------------------------
# Classical results (structural analysis, Euler-Bernoulli members)
# ---------------------------------------------------------------------------
def propped_cantilever_exact(q, L, EI, x):
    """Beam fixed at x = 0, on a roller at x = L, uniform load q downwards (q > 0):
      R_A = 5qL/8, M_A = -qL^2/8 (hogging), R_B = 3qL/8, M(x) = -qL^2/8 + 5qLx/8 - qx^2/2,
      max sagging 9qL^2/128 at x = 5L/8, deflection (upwards) v(x) = -q x^2 (3L^2 - 5Lx + 2x^2) / (48 EI)."""
    x = np.asarray(x, dtype=float)
    return {"RA": 5 * q * L / 8, "MA": -q * L ** 2 / 8, "RB": 3 * q * L / 8, "Mmax": 9 * q * L ** 2 / 128,
            "xmax": 5 * L / 8, "M": -q * L ** 2 / 8 + 5 * q * L * x / 8 - q * x ** 2 / 2,
            "v": -q * x ** 2 * (3 * L ** 2 - 5 * L * x + 2 * x ** 2) / (48 * EI)}


def portal_pinned_exact(H, h, span, E, Ic, Ib):
    """Portal frame on two pins, sideways load H at the top of the left column, axial deformation
    neglected (the classical hand result). By antisymmetry each base takes H/2 sideways; statics give
    vertical reactions -H h / span (left, holding down) and +H h / span (right) and knee moments H h / 2; virtual work gives the sway
      Delta = (H h^2 / 12) (2 h / (E Ic) + span / (E Ib))."""
    return {"Hbase": -H / 2, "V1": -H * h / span, "V4": H * h / span, "Mknee": H * h / 2,
            "sway": H * h ** 2 / 12 * (2 * h / (E * Ic) + span / (E * Ib))}


def portal_fixed_exact(H, h, span, E, Ic, Ib):
    """Portal frame with fixed bases, sideways load H at the top of the left column, axial deformation
    neglected. Slope-deflection with rho = (Ib / span) / (Ic / h) (antisymmetric: equal knee rotations):
      |M_base| = (H h / 2)(1 + 3 rho)/(1 + 6 rho),  |M_top| = (H h / 2)(3 rho)/(1 + 6 rho),
      sway Delta = H h^3 (2 + 3 rho) / (12 E Ic (1 + 6 rho));  each base takes H/2 sideways.
    rho -> infinity: Hh/4 at both ends, Delta = H h^3 / (24 E Ic); rho -> 0: two cantilevers."""
    rho = (Ib / span) / (Ic / h)
    return {"rho": rho, "Mbase": H * h / 2 * (1 + 3 * rho) / (1 + 6 * rho),
            "Mtop": H * h / 2 * 3 * rho / (1 + 6 * rho),
            "sway": H * h ** 3 * (2 + 3 * rho) / (12 * E * Ic * (1 + 6 * rho))}


# ---------------------------------------------------------------------------
# Comparison with printed numbers, printing and plotting
# ---------------------------------------------------------------------------
DIFFERS = []          # every printed number that this code does not reproduce (filled while running)


def agrees(value, text):
    """True when value rounds to the printed number text (e.g. '7.62e-5', '-0.49', '2003')."""
    t = text.strip().lower().replace("x10^", "e").replace("−", "-")
    mant, ex = (t.split("e") + ["0"])[:2]
    dec = len(mant.split(".")[1]) if "." in mant else 0
    scale = 10.0 ** int(ex)
    return abs(value / scale - float(mant)) <= 0.5 * 10.0 ** (-dec) * (1 + 1e-9) + 1e-12


def check(label, value, text, unit="", fmt="{: .4f}"):
    ok = agrees(value, text)
    if not ok:
        DIFFERS.append(f"{label}: {value:.6g} vs text {text}")
    print(f"    {label:<8} = {fmt.format(value)} {unit:<5} [text {text}]  {'ok' if ok else 'DIFFERS'}")
    return ok


def check_matrix(name, M, text_rows, scale):
    """Compare a matrix entry by entry with the text's printed entries (strings, times scale)."""
    bad = []
    for r, row in enumerate(text_rows):
        for c, t in enumerate(row.split()):
            if not agrees(M[r, c] / scale, t):
                bad.append(f"({r + 1},{c + 1}) {M[r, c] / scale:.4g} vs {t}")
    n = sum(len(row.split()) for row in text_rows)
    if bad:
        DIFFERS.append(f"{name}: " + "; ".join(bad))
    print(f"    {name}: {n - len(bad)} of {n} entries agree with the text to the printed digits"
          + ("" if not bad else "; differ: " + "; ".join(bad)))


def print_matrix(M, scale=1.0, name="[K]", fmt="{:9.4f}"):
    print(f"  {name} (x {scale:g}):")
    for row in np.atleast_2d(M) / scale:
        print("    " + "  ".join(fmt.format(v + 0.0) for v in row))


def e3(v):
    """A number the way the text prints it: three significant figures, x 10^n."""
    return "0" if abs(v) < 1e-300 else f"{v:.2e}"


def plot(res, scale=None, filename_d="frame_deformed.png", filename_m="frame_moment.png"):
    """Deformed shape (exact inside every member; dashed undeformed) like the text's Fig. 4.11, and the
    bending moment diagram drawn on the tension side of each member."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plots)")
        return
    xy = np.array(res["nodes"]); span = np.ptp(xy, axis=0).max()
    dmax = max(max(np.abs(np.r_[member_displacement(res, e + 1, np.linspace(0, res["L"][e], 61))[:2]]).max()
                   for e in range(len(res["members"]))), 1e-30)
    if scale is None:
        scale = 0.1 * span / dmax
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    for e, (i, j) in enumerate(res["members"]):
        c, s, L = res["c"][e], res["s"][e], res["L"][e]; p1 = xy[i - 1]
        x = np.linspace(0, L, 61); u, v, _ = member_displacement(res, e + 1, x)
        X = p1[0] + c * (x + scale * u) - s * scale * v; Y = p1[1] + s * (x + scale * u) + c * scale * v
        ax.plot(xy[[i - 1, j - 1], 0], xy[[i - 1, j - 1], 1], "k--", lw=1)
        ax.plot(X, Y, "-", lw=2.5, color="tab:blue")
        ax.text(*(p1 + 0.5 * (xy[j - 1] - p1)), f"  [{e + 1}]", fontsize=9, color="gray")
    for n, (x0, y0) in enumerate(xy):
        ax.text(x0, y0, f"  {n + 1}", fontsize=9, va="top")
    ax.set_aspect("equal"); ax.set_title(f"deformed shape x {scale:.3g}", fontsize=9)
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(filename_d, dpi=150); plt.close(fig)
    print(f"  saved {filename_d}")

    Mall = [member_actions(res, e + 1, np.linspace(0, res["L"][e], 81))[2] for e in range(len(res["members"]))]
    ms = 0.15 * span / max(max(np.abs(M).max() for M in Mall), 1e-30)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    for e, (i, j) in enumerate(res["members"]):
        c, s, L = res["c"][e], res["s"][e], res["L"][e]; p1 = xy[i - 1]
        x = np.linspace(0, L, 81); M = Mall[e]
        X = p1[0] + c * x + s * ms * M; Y = p1[1] + s * x - c * ms * M      # sagging drawn on the -y' face
        ax.plot(xy[[i - 1, j - 1], 0], xy[[i - 1, j - 1], 1], "k-", lw=2)
        ax.fill(np.r_[p1[0] + c * x, X[::-1]], np.r_[p1[1] + s * x, Y[::-1]], color="tab:red", alpha=0.25)
        ax.plot(X, Y, "-", color="tab:red", lw=1.4)
        xmx, _, xmn, _ = moment_extremes(res, e + 1)
        for xv in sorted({0.0, xmx, xmn, L}):
            Mv = member_actions(res, e + 1, [xv])[2][0]
            ax.text(p1[0] + c * xv + s * ms * Mv, p1[1] + s * xv - c * ms * Mv, f" {Mv + 0.0:.2f}", fontsize=8)
    ax.set_aspect("equal"); ax.set_title("bending moment (kN m), drawn on the tension side", fontsize=9)
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)"); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(filename_m, dpi=150); plt.close(fig)
    print(f"  saved {filename_m}")


def report(res, elements=None):
    """Print {d'}, {b'} and the end actions N, V, M of each element of a solved frame."""
    for e in elements or range(1, len(res["members"]) + 1):
        ea = end_actions(res, e)
        print(f"  Element {e}: nodes {res['members'][e - 1]}, beta = {res['beta'][e - 1]:.4g} deg, "
              f"L = {res['L'][e - 1]:.4f} m, dofs {res['dofs'][e - 1]}")
        print("    {d'} =", "  ".join(e3(v) for v in res["d_loc"][e - 1]))
        print("    {b'} =", "  ".join(f"{v:.3f}" for v in res["b_loc"][e - 1]))
        print(f"    end 1: N = {ea['N1']:8.3f} kN, V = {ea['V1']:8.3f} kN, M = {ea['M1']:8.3f} kN m;"
              f"  end 2: N = {ea['N2']:8.3f} kN, V = {ea['V2']:8.3f} kN, M = {ea['M2']:8.3f} kN m")


# ---------------------------------------------------------------------------
# The models of the text
# ---------------------------------------------------------------------------
def we42_model(I=1.333e-4):
    """Worked Example 4.2 (Fig. 4.10): column 5 m pinned at node 1, beam 4 m clamped at node 3,
    10 kN sideways at node 2, 5 kN/m down on the beam; E = 200e6 kN/m2, A = 0.04 m2, I as given."""
    return {"nodes": [(0.0, 0.0), (0.0, 5.0), (4.0, 5.0)], "members": [(1, 2), (2, 3)],
            "E": 200e6, "A": 0.04, "I": I, "fixed": [1, 2, 7, 8, 9], "loads": {4: 10.0},
            "member_loads": {2: [("uniform", -5.0)]}}


def exercise4_model():
    """Exercise 4 of Sec. 4.5 (Fig. 4.15): A pinned at the foot of a 2.4 m column AB (A1 = 0.03 m2,
    I1 = 1e-4 m4), beam BC 4.8 m (A2 = 0.06 m2, I2 = 2e-4 m4) on a roller at C, 18.5 kN/m down on BC,
    E = 200 GPa. Node numbers chosen here: A = 1, B = 2, C = 3 (dofs 1-3, 4-6, 7-9), roller fixes D8."""
    return {"nodes": [(0.0, 0.0), (0.0, 2.4), (4.8, 2.4)], "members": [(1, 2), (2, 3)],
            "E": 200e6, "A": [0.03, 0.06], "I": [1e-4, 2e-4], "fixed": [1, 2, 8], "loads": {},
            "member_loads": {2: [("uniform", -18.5)]}}


def exercise5_model():
    """Exercise 5 of Sec. 4.5 (Fig. 4.16): A, B, C fixed; column AD 7 m, beam BD 5 m with 9.4 kN/m down,
    beam DC 3 m; 20 kN down at D; A = 0.03 m2, I = 1e-4 m4, E = 210e9 N/m2 = 210e6 kN/m2.
    Node numbers chosen here: A = 1 (5, 0), B = 2 (0, 7), C = 3 (8, 7), D = 4 (5, 7); elements
    1: A -> D, 2: B -> D, 3: D -> C. Free dofs 10, 11, 12 (joint D)."""
    return {"nodes": [(5.0, 0.0), (0.0, 7.0), (8.0, 7.0), (5.0, 7.0)], "members": [(1, 4), (2, 4), (4, 3)],
            "E": 210e6, "A": 0.03, "I": 1e-4, "fixed": list(range(1, 10)), "loads": {11: -20.0},
            "member_loads": {2: [("uniform", -9.4)]}}


if __name__ == "__main__":
    np.set_printoptions(linewidth=120)

    # ---- Worked Example 4.2, with the text's data -------------------------------------
    model = we42_model()
    print("Worked Example 4.2 (Fig. 4.10): E = 200e6 kN/m2, A = 0.04 m2, I = 1.333e-4 m4 (the MATLAB code's value)")
    print("  element 1: node 1 -> 2, L = 5 m, beta = 90 deg; element 2: node 2 -> 3, L = 4 m, beta = 0")
    print("  10 kN in +x at node 2 (D4), 5 kN/m down on element 2 (q = -5), D1 = D2 = D7 = D8 = D9 = 0")
    res = solve_frame(**model, L=[5.0, 4.0], beta=[90.0, 0.0])

    print("\n  Local stiffness (4.52), (4.54):")
    print_matrix(res["k_loc"][0], 1e3, "[k'1]", "{:9.3f}")
    check_matrix("[k'1] (4.52)", res["k_loc"][0], ["1600 0 0 -1600 0 0", "0 2.56 6.40 0 -2.56 6.40",
                 "0 6.40 21.3 0 -6.40 10.7", "-1600 0 0 1600 0 0", "0 -2.56 -6.40 0 2.56 -6.40",
                 "0 6.40 10.7 0 -6.40 21.3"], 1e3)
    print_matrix(res["k_loc"][1], 1e3, "[k'2]", "{:9.3f}")
    txt_k2 = ["2000 0 0 -2000 0 0", "0 5.00 10 0 -5.00 10", "0 10 26.7 0 -10 13.3", "-2000 0 0 2000 0 0",
              "0 -5.00 -10 0 5.00 -10", "0 10 13.3 0 -10 26.7"]
    check_matrix("[k'2] (4.54)", res["k_loc"][1], txt_k2, 1e3)
    print("  Local loads {q'} (4.53), (4.55):  (the b' are the unknown end forces at the supports)")
    print("    {q'1} =", res["q_loc"][0], "   (text: 0, 0, 0, 0, 0, 0)")
    print("    {q'2} =", np.round(res["q_loc"][1], 4), "   (text: 0, -10, -6.67, 0, -10, 6.67)")
    for k, t in enumerate(["0", "-10", "-6.67", "0", "-10", "6.67"]):
        if not agrees(res["q_loc"][1][k], t):
            DIFFERS.append(f"q'2_{k + 1}")

    print("\n  Element global stiffness [k] = [T]^T [k'] [T]  (4.56), (4.58):")
    print("    [T1] (beta = 90 deg): rows", res["T"][0][:3, :3].tolist(), "on each node")
    print_matrix(res["k"][0], 1e3, "[k1]", "{:9.3f}")
    check_matrix("[k1] (4.56)", res["k"][0], ["2.56 0 -6.40 -2.56 0 -6.40", "0 1600 0 0 -1600 0",
                 "-6.40 0 21.3 6.40 0 10.7", "-2.56 0 6.40 2.56 0 6.40", "0 -1600 0 0 1600 0",
                 "-6.40 0 10.7 6.40 0 21.3"], 1e3)
    check_matrix("[k2] (4.58) (= [k'2], beta = 0)", res["k"][1], txt_k2, 1e3)
    print("  {r} = [T]^T {r'}  (4.57), (4.59): {r2} =", np.round(res["q_glob"][1], 4), "+ [T2]^T {b'2}")

    print("\n  Assembled [K] (4.60):")
    print_matrix(res["K"], 1e3, "[K]", "{:9.3f}")
    check_matrix("[K] (4.60)", res["K"], ["2.56 0 -6.40 -2.56 0 -6.40 0 0 0", "0 1600 0 0 -1600 0 0 0 0",
                 "-6.40 0 21.3 6.40 0 10.7 0 0 0", "-2.56 0 6.40 2003 0 6.40 -2000 0 0",
                 "0 -1600 0 0 1605 10 0 -5 10", "-6.40 0 10.7 6.40 10 48 0 -10 13.3",
                 "0 0 0 -2000 0 0 2000 0 0", "0 0 0 0 -5 -10 0 5 -10", "0 0 0 0 10 13.3 0 -10 26.7"], 1e3)
    print("  {R} (4.61) =", np.round(res["R"], 4), "+ B1, B2, B7, B8, B9")
    print("    (text: 0+B1, 0+B2, 0+0, 0+10, -10+0, -6.67+0, 0+B7, -10+B8, 6.67+B9)")
    for k, t in enumerate(["0", "0", "0", "10", "-10", "-6.67", "0", "-10", "6.67"]):
        if not agrees(res["R"][k], t):
            DIFFERS.append(f"R{k + 1}")
    fr = [d - 1 for d in res["free"]]
    print("  Reduced system (4.63), free dofs", res["free"])
    print_matrix(res["K"][np.ix_(fr, fr)], 1e3, "[K] reduced", "{:9.3f}")
    check_matrix("reduced [K] (4.63)", res["K"][np.ix_(fr, fr)],
                 ["21.3 6.40 0 10.7", "6.40 2003 0 6.40", "0 0 1605 10", "10.7 6.40 10 48"], 1e3)
    print("    right-hand side =", np.round(res["R"][fr], 4), "  (text: 0, 10, -10, -6.67)")

    D = res["D"]
    print("\n  Solution (4.64):")
    for d, t in zip(res["free"], ["7.62e-5", "5.25e-6", "-5.26e-6", "-1.55e-4"]):
        check(f"D{d}", D[d - 1], t, "m/rad" if d % 3 == 0 else "m", "{: .4e}")
    print("    D1 = D2 = D7 = D8 = D9 = 0 (supports)")
    print("\n  Reactions (4.65)-(4.66), B = [K]{D} - {R}:")
    for d, t in zip([1, 2, 7, 8, 9], ["0.49", "8.42", "-10.49", "11.58", "-8.79"]):
        check(f"B{d}", res["B"][d], t, "kN m" if d % 3 == 0 else "kN")
    F = equilibrium(res)
    print(f"    whole-frame equilibrium: sum Fx = {F[0]:.1e}, sum Fy = {F[1]:.1e} kN, sum M = {F[2]:.1e} kN m")
    print(f"    (B1 + B7 = {res['B'][1] + res['B'][7]:.4f} = -10;  B2 + B8 = {res['B'][2] + res['B'][8]:.4f} = 5 x 4)")

    print("\n  Element 1: {d'1} = [T1]{d1}  (4.67), (4.69)")
    for k, t in enumerate(["0", "0", "7.62e-5", "-5.26e-6", "-5.25e-6", "-1.55e-4"]):
        check(f"d'{k + 1}", res["d_loc"][0][k], t, "", "{: .4e}")
    print("  {b'1} = [k'1]{d'1} - {q'1}  (4.70)")
    for k, t in enumerate(["8.42", "-0.49", "0.00", "-8.42", "0.49", "-2.47"]):
        check(f"b'{k + 1}", res["b_loc"][0][k], t, "kN m" if k in (2, 5) else "kN")
    print("  Element 2: {d'2} = [T2]{d2} = {d2}  (4.68), (4.71)")
    for k, t in enumerate(["5.25e-6", "-5.26e-6", "-1.55e-4", "0", "0", "0"]):
        check(f"d'{k + 1}", res["d_loc"][1][k], t, "", "{: .4e}")
    print("  {b'2} = [k'2]{d'2} - {q'2}  (4.72)")
    for k, t in enumerate(["10.49", "8.42", "2.47", "-10.49", "11.58", "-8.79"]):
        check(f"b'{k + 1}", res["b_loc"][1][k], t, "kN m" if k in (2, 5) else "kN")
    print("  Element 1 end forces in global axes, [T1]^T {b'1} =", np.round(res["b_glob"][0], 4))
    print("    node 1 part = (B1, B2, 0): the support reactions come back, as in (4.57) done right (below).")

    print("\n  Tables 4.4-4.6 (Present = this code; the text's 'Software' column alongside)")
    print("    Table 4.4  D3 = %s, D4 = %s, D5 = %s, D6 = %s  (text Present: 7.62e-5, 5.25e-6, -5.26e-6, -1.55e-4;"
          % tuple(e3(D[k]) for k in (2, 3, 4, 5)))
    print("               Software: 0, 5.00e-6, -5.00e-6, 0)")
    print("    Table 4.5  B1, B2, B7, B8, B9 =", "  ".join(f"{res['B'][d]:.2f}" for d in (1, 2, 7, 8, 9)),
          "  (Software: 0.50, 8.43, -10.50, 11.58, -8.78)")
    print("    Table 4.6  b'1 of element 1 =", "  ".join(f"{v:.2f}" for v in res["b_loc"][0]),
          "  (Software: 8.43, -0.50, 0, -4.43 [read -8.43], 0.50, -2.48)")

    print("\n  Member end actions (structural signs: N tension +, V = dM/dx, M sagging +; not in the text)")
    report(res)
    print("  Along element 2 (the beam), x from node 2:")
    print("     x (m)    N (kN)    V (kN)    M (kN m)   v (mm, across the beam)")
    xs = np.linspace(0, 4, 9); Nx, Vx, Mx = member_actions(res, 2, xs); _, vx, _ = member_displacement(res, 2, xs)
    for k in range(len(xs)):
        print(f"    {xs[k]:5.2f}  {Nx[k]:8.3f}  {Vx[k]:8.3f}  {Mx[k]:9.3f}  {vx[k] * 1e3:9.5f}")
    x0, M0, _, _ = moment_extremes(res, 2)
    print(f"    V = 0 at x = b'2 / 5 = {x0:.4f} m: largest sagging moment M = {M0:.4f} kN m;"
          f" hogging {end_actions(res, 2)['M2']:.4f} kN m at the clamp")
    print(f"  Element 1 (the column): M goes linearly from 0 at the pin to {end_actions(res, 1)['M2']:.4f} kN m at node 2;"
          f" joint 2: M2(col) - M1(beam) = {end_actions(res, 1)['M2'] - end_actions(res, 2)['M1']:.1e}")

    print("\n  Where the text differs from this printout")
    print("   * Fig. 4.10 caption: I = 1e-4 m4. Every printed matrix and the MATLAB code (Sec. 4.4.2) use")
    print(f"       I = 1.333e-4 m4: 12EI/L^3 for L = 5 m is {12 * 200e6 * 1.333e-4 / 125 / 1e3:.4f} e3 -> 2.56e3 (with 1e-4"
          f" it would be {12 * 200e6 * 1e-4 / 125 / 1e3:.2f} e3).")
    r1 = solve_frame(**we42_model(I=1e-4))
    print("     With I = 1e-4 the frame gives B1, B2, B7, B8, B9 =",
          ", ".join(f"{r1['B'][d]:.3f}" for d in (1, 2, 7, 8, 9)), "and b'6 of element 1 =",
          f"{r1['b_loc'][0][5]:.3f}:")
    print("       these round to the 'Software' column of Tables 4.5 and 4.6 (0.50, -10.50, 11.58, -8.78, -2.48),")
    print(f"       except B2 = {r1['B'][2]:.3f} (Software 8.43); so the software run appears to have used the caption's I.")
    print(f"       Its D4, D5 (5.00e-6, -5.00e-6) are not reproduced by either I (I = 1e-4: {e3(r1['D'][3])}, {e3(r1['D'][4])}).")
    print("   * (4.57): the middle vector {b'2, -b'1, 0, ...} is [T]{r'}, not [T]^T{r'}. With beta = 90 deg,")
    print("       [T]^T{r'} = {cos b'1 - sin b'2, sin b'1 + cos b'2, ...} = {-b'2, b'1, 0, ...}; so the support reactions")
    print(f"       are B1 = -b'2 = {-res['b_loc'][0][1]:.4f} and B2 = b'1 = {res['b_loc'][0][0]:.4f} kN, as (4.66) and (4.70) print.")
    print("   * (4.65): the left side should be the reactions alone, {B1, B2, 0, 0, 0, 0, B7, B8, B9}, and the subtracted")
    print("       vector should hold all the known loads, including the 10 kN at D4: {B} = [K]{D} - {0, 0, 0, 10, -10,")
    print("       -6.67, 0, -10, 6.67}. Only rows 1, 2, 7, 8, 9 are used, and there the printed vectors are right,")
    print("       so (4.66) is correct.")
    print("   * Table 4.4 is titled 'local dofs' but lists the global D1 ... D9, and its dof labels are garbled")
    print("       (node 1: d'1, d'3, d'4; node 2: d'1, d'2, d'3). The local dofs of element 1 at node 2 are")
    print(f"       d'4 = {e3(res['d_loc'][0][3])} (= D5) and d'5 = {e3(res['d_loc'][0][4])} (= -D4), Eq. (4.69).")
    print("   * Table 4.6, Software b'4 = -4.43: read -8.43 (the axial force is constant in an unloaded column: b'4 = -b'1).")
    print("   * Before (4.70) and (4.72): 'By inserting this equation into Eq. (4.45), the local force ...': the local")
    print("       forces come from Eq. (4.8), {b'} = [k']{d'} - {q'}, as the text itself says after (4.68).")
    print("   * MATLAB code, Sec. 4.4.2: the comment on E reads [kN/m]; it is kN/m2. The code stops at D; the reactions")
    print("       and the local forces are computed here as in (4.65)-(4.72).")
    print("     Every other printed number of Worked Example 4.2 is reproduced to the printed digits"
          + (" (no mismatch)." if not DIFFERS else f"; mismatches: {DIFFERS}"))

    # ---- mesh: more elements per member do not change the nodal values ---------------
    print("\nWorked Example 4.2 with every member split into n elements (original dofs keep their numbers)")
    print("  n    D3 (rad)        D4 (m)          D6 (rad)         B9 (kN m)   largest sagging M in the beam")
    for n in (1, 2, 4, 8):
        mr = refine(model, n); rr = solve_frame(**mr)
        beam = [e + 1 for e in range(len(mr["members"])) if abs(rr["s"][e]) < 1e-12]
        Mmax = max(moment_extremes(rr, e)[1] for e in beam)
        print(f"  {n:<3d}  {rr['D'][2]: .6e}   {rr['D'][3]: .6e}   {rr['D'][5]: .6e}   {rr['B'][9]: .6f}   {Mmax:.6f}")
    print("  Euler-Bernoulli elements with the consistent loads (3.45) give the exact nodal values on any mesh:")
    print("  one element per member is already the exact answer of the frame model.")

    # ---- classical checks --------------------------------------------------------------
    E, I, q, Lb = 200e6, 1.333e-4, 5.0, 4.0; EI = E * I
    print(f"\nClassical check 1: propped cantilever, L = {Lb} m, q = {q} kN/m down, EI = {EI:.4g} kN m2")
    pc = propped_cantilever_exact(q, Lb, EI, 0.0)
    prop = {"nodes": [(0.0, 0.0), (Lb, 0.0)], "members": [(1, 2)], "E": E, "A": 0.04, "I": I,
            "fixed": [1, 2, 3, 5], "loads": {}, "member_loads": {1: [("uniform", -q)]}}
    rp = solve_frame(**prop); ea = end_actions(rp, 1); xm, Mm, _, _ = moment_extremes(rp, 1)
    xs_ = np.linspace(0, Lb, 2001)
    print(f"  one element: R_A = {rp['B'][2]:.6f} (5qL/8 = {pc['RA']:.6f}), M_A = {ea['M1']:.6f} (-qL^2/8 = {pc['MA']:.6f}),"
          f" R_B = {rp['B'][5]:.6f} (3qL/8 = {pc['RB']:.6f})")
    print(f"  largest sagging M = {Mm:.6f} kN m at x = {xm:.4f} m (9qL^2/128 = {pc['Mmax']:.6f} at 5L/8 = {pc['xmax']:.4f})")
    vv = member_displacement(rp, 1, xs_)[1]; ve = propped_cantilever_exact(q, Lb, EI, xs_)["v"]
    print(f"  deflection along the member (end dofs + clamped-member part): max |v - v_exact| = {np.abs(vv - ve).max():.1e} m,"
          f" v_max = {vv.min():.6e} m")
    print("  [T] check: a cantilever (fixed at node 1, free at node 2) under q across it, level and at 30 deg")
    canti = dict(prop, fixed=[1, 2, 3])
    rl = solve_frame(**canti)
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))
    rc = solve_frame(**dict(canti, nodes=[(0.0, 0.0), (Lb * c30, Lb * s30)]))
    print(f"    {{b'}} level    = {np.round(rl['b_loc'][0], 6)}  (qL = {q * Lb}, qL^2/2 = {q * Lb ** 2 / 2})")
    print(f"    {{b'}} at 30 deg = {np.round(rc['b_loc'][0], 6)}  (difference {np.abs(rc['b_loc'][0] - rl['b_loc'][0]).max():.1e})")
    print(f"    tip deflection across the member {rc['d_loc'][0][4]:.6e} m (qL^4/8EI = {-q * Lb ** 4 / (8 * EI):.6e});"
          f" global D4, D5 = {rc['D'][3]:.4e}, {rc['D'][4]:.4e} = v' (-sin, cos)")

    H, h, span = 10.0, 5.0, 4.0
    Ic, Ib = 1.333e-4, 2.0 * 1.333e-4
    big = 1e4                                       # A large: axial deformation negligible, as in hand methods
    portal = {"nodes": [(0.0, 0.0), (0.0, h), (span, h), (span, 0.0)], "members": [(1, 2), (2, 3), (4, 3)],
              "E": E, "A": 0.04 * big, "I": [Ic, Ib, Ic], "loads": {4: H}, "member_loads": {}}
    print(f"\nClassical check 2: portal frame on two pins, h = {h} m, span = {span} m, H = {H} kN at node 2,"
          f" Ic = {Ic:.4g}, Ib = {Ib:.4g} m4")
    pp = portal_pinned_exact(H, h, span, E, Ic, Ib)
    rpp = solve_frame(**portal, fixed=[1, 2, 10, 11])
    print("                      FEM (A x 1e4)     classical")
    print(f"  base shear B1, B10   {rpp['B'][1]: .6f}, {rpp['B'][10]: .6f}   {pp['Hbase']: .6f} each")
    print(f"  vertical B2, B11     {rpp['B'][2]: .6f}, {rpp['B'][11]: .6f}   {pp['V1']: .6f}, {pp['V4']: .6f}")
    print(f"  knee moment          {end_actions(rpp, 1)['M2']: .6f}           {pp['Mknee']: .6f} (tension on the inside face of the column)")
    print(f"  sway D4 (m)          {rpp['D'][3]: .6e}      {pp['sway']: .6e}")
    rpa = solve_frame(**dict(portal, A=0.04), fixed=[1, 2, 10, 11])
    print(f"  with the real A = 0.04 m2: sway {rpa['D'][3]:.6e} m, base shears {rpa['B'][1]:.4f}, {rpa['B'][10]:.4f} kN"
          " (axial shortening of the beam shifts a little shear)")

    print(f"\nClassical check 3: the same portal with fixed bases (slope-deflection)")
    pf = portal_fixed_exact(H, h, span, E, Ic, Ib)
    rpf = solve_frame(**portal, fixed=[1, 2, 3, 10, 11, 12])
    print(f"  rho = (Ib/span)/(Ic/h) = {pf['rho']:.4f}")
    print(f"  base moment  M1 of column 1 = {end_actions(rpf, 1)['M1']: .6f}, column 2 = {end_actions(rpf, 3)['M1']: .6f}"
          f"   classical |M_base| = {pf['Mbase']:.6f}")
    print(f"  top moment   M2 of column 1 = {end_actions(rpf, 1)['M2']: .6f}, column 2 = {end_actions(rpf, 3)['M2']: .6f}"
          f"   classical |M_top|  = {pf['Mtop']:.6f}")
    print("  (signs: the bases are hogging, tension on the outside faces; the tops sagging, tension inside)")
    print(f"  sway D4 = {rpf['D'][3]:.6e} m   classical {pf['sway']:.6e} m;  base shears {rpf['B'][1]:.6f}, {rpf['B'][10]:.6f}"
          f" (-H/2 = {-H / 2})")

    # ---- convergence of the bare finite element field ----------------------------------
    print(f"\nMesh study: the propped cantilever (check 1) with ne elements; the bare finite element field")
    print("(Hermite cubic v, EI v'') against the exact solution, at x = 0.3 L and over the beam")
    xe = 0.3 * Lb; ex = propped_cantilever_exact(q, Lb, EI, np.array([xe]))
    print(f"  exact: v(0.3L) = {ex['v'][0]:.8e} m, M(0.3L) = {ex['M'][0]:.6f} kN m")
    print("  ne   v_h(0.3L)          error      EI v_h''(0.3L)   error      max|EI v_h'' - M|   M by statics (0.3L)")
    prev = None
    for ne in (1, 2, 4, 8, 16, 32):
        rm = refine(prop, ne); rr = solve_frame(**rm)
        Le = Lb / ne; e = min(int(xe // Le), ne - 1)
        # elements of refine() for one member are numbered 1..ne from x = 0
        loc = xe - e * Le
        u_, v_, M_ = member_displacement(rr, e + 1, [loc], exact=False)
        Ms = member_actions(rr, e + 1, [loc])[2][0]
        errmax = 0.0
        for ee in range(ne):
            xx = np.linspace(0, Le, 21)
            errmax = max(errmax, np.abs(member_displacement(rr, ee + 1, xx, exact=False)[2]
                                        - propped_cantilever_exact(q, Lb, EI, ee * Le + xx)["M"]).max())
        rate = "" if prev is None else f"  (ratio {prev / errmax:.2f})"
        prev = errmax
        print(f"  {ne:<3d}  {v_[0]: .8e}  {abs(v_[0] - ex['v'][0]):.2e}   {M_[0]: .6f}      {abs(M_[0] - ex['M'][0]):.2e}"
              f"   {errmax:.4e}{rate:16s}  {Ms: .6f}")
    print("  The nodal dofs are exact on every mesh. Between the nodes the cubic v_h converges like h^4 and its")
    print("  curvature moment EI v_h'' like h^2 (error ratio 4 per halving); M from the end forces {b'} and statics")
    print("  (member_actions) is exact on any mesh, which is why the text works from {b'}.")

    # ---- exercises (answers for checking) -----------------------------------------------
    if "--exercises" in sys.argv:
        print("\nExercise 4 (Fig. 4.15): k1, k2 and K (node numbers A = 1, B = 2, C = 3 chosen here)")
        r4 = solve_frame(**exercise4_model())
        print_matrix(r4["k_loc"][0], 1e3, "[k'1] column AB", "{:9.3f}")
        print_matrix(r4["k_loc"][1], 1e3, "[k'2] beam BC", "{:9.3f}")
        print_matrix(r4["k"][0], 1e3, "[k1] = [T]^T[k'1][T], beta = 90 deg", "{:9.3f}")
        print_matrix(r4["K"], 1e3, "[K]", "{:9.3f}")
        print("  free dofs", r4["free"], " D =", "  ".join(e3(r4["D"][d - 1]) for d in r4["free"]))
        print("  reactions", {d: round(v, 4) + 0.0 for d, v in r4["B"].items()},
              f" largest M in BC = {moment_extremes(r4, 2)[1]:.4f} kN m (qL^2/8 = {18.5 * 4.8 ** 2 / 8:.4f}: determinate)")
        report(r4)
        print("  More elements: yes, split any member (refine()); the nodal answers do not change, M(x) inside")
        print("  comes from statics either way.")
        print("\nExercise 5 (Fig. 4.16): joint D (node 4, dofs 10, 11, 12); A = 1, B = 2, C = 3 chosen here")
        r5 = solve_frame(**exercise5_model())
        print("  D10, D11, D12 =", "  ".join(e3(r5["D"][d - 1]) for d in (10, 11, 12)), "(m, m, rad)")
        for nm, nd in (("A", 1), ("B", 2), ("C", 3)):
            b = [r5["B"][3 * nd - 2], r5["B"][3 * nd - 1], r5["B"][3 * nd]]
            print(f"  reactions at {nm}: Fx = {b[0]:9.4f} kN, Fy = {b[1]:9.4f} kN, M = {b[2]:9.4f} kN m")
        report(r5)
        print(f"  check: sum of vertical reactions = {sum(r5['B'][3 * n - 1] for n in (1, 2, 3)):.4f} kN = 9.4 x 5 + 20")

    plot(res)
    if DIFFERS:
        print("\nPrinted numbers not reproduced:", *DIFFERS, sep="\n  ")

    # ---- your problem: edit and run -------------------------------------
    # nodes   = [(0, 0), (0, 4), (6, 4), (6, 0)]          # node i -> nodes[i-1], m
    # members = [(1, 2), (2, 3), (4, 3)]                  # element e: node i -> node j (beta measured from i)
    # res = solve_frame(nodes, members, E=200e6, A=0.01, I=2e-4, fixed=[1, 2, 3, 10, 11, 12],
    #                   loads={4: 15.0}, member_loads={2: [("uniform", -12.0)]})
    # print_matrix(res["K"], 1e3); print(res["D"]); print(res["B"]); report(res)
    # print(member_actions(res, 2, [0, 1.5, 3, 4.5, 6]))   # N, V, M along the beam
