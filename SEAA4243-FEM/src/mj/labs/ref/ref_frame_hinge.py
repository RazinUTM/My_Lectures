# SPDX-License-Identifier: MIT
"""Reference numbers of the Release Explorer (frame-hinge): hinges at member ends, which the text's element lacks.

1. One member (the 4 m beam of Worked Example 4.2, EI = 200e6 x 1.333e-4 kN m2): its beam part [k] (4 x 4: v1, th1, v2,
   th2) and the load vector of q = -5 kN/m, with the rotation at end 2, end 1 or both released by static condensation,
   k* = k_aa - k_ab k_bb^-1 k_ba, q* = q_a - k_ab k_bb^-1 q_b. Checked here against 3EI/L, 3EI/L^2, 3EI/L^3 and the
   propped cantilever 5qL/8, qL^2/8, 3qL/8.
2. The portal of the Notes, Sec. 6: 5 m high, 4 m wide, Ib = 2 Ic, H = 10 kN at the top of the left column, real A.
   Bases fixed or pinned; knees rigid, the left one hinged, or both hinged (the beam end's rotation released). Nodes
   1 (0, 0), 2 (0, 5), 3 (4, 5), 4 (4, 0); members column 1 -> 2, beam 2 -> 3, column 4 -> 3.
3. Fixed bases, rigid knees, rho = (Ib / span) / (Ic / h) from 0.01 to 100.
The rigid-knee cases are checked against code/fe_frame.py's solve_frame."""
import numpy as np
from fe_frame import k_local, T_matrix, solve_frame

E, A, IC, H, HT, SPAN = 200e6, 0.04, 1.333e-4, 10.0, 5.0, 4.0
NODES = [(0.0, 0.0), (0.0, HT), (SPAN, HT), (SPAN, 0.0)]
MEMBERS = [(1, 2, 0.0, 1.0, HT), (2, 3, 1.0, 0.0, SPAN), (4, 3, 0.0, 1.0, HT)]     # node i, node j, c, s, L
BASES = {"fixed": [1, 2, 3, 10, 11, 12], "pinned": [1, 2, 10, 11]}
KNEES = {"rigid": [], "left": [2], "both": [2, 5]}                                # released local dofs of the beam (0-based)


def condense(k, q, rel):
    """Release the dofs rel of an element: the matrix and load vector that the other dofs see (zeros at rel)."""
    k = np.array(k, dtype=float); q = np.array(q, dtype=float)
    if not rel: return k, q, np.zeros((0, len(q))), np.zeros(0)
    kbb = k[np.ix_(rel, rel)]
    G = np.linalg.solve(kbb, k[rel, :])            # the released dofs follow the others: d_b = -G d + kbb^-1 q_b
    ks, qs = k - k[:, rel] @ G, q - k[:, rel] @ np.linalg.solve(kbb, q[rel])
    ks[np.abs(ks) < 1e-9 * np.abs(k).max()] = 0.0  # the released rows and columns are zero: drop the round-off
    qs[np.abs(qs) < 1e-9 * max(np.abs(q).max(), 1e-300)] = 0.0
    return ks, qs, G, np.linalg.solve(kbb, q[rel])


def portal(base, knee, Ib):
    K = np.zeros((12, 12)); mem = []
    for e, (i, j, c, s, L) in enumerate(MEMBERS):
        kl = k_local(E, A, Ib if e == 1 else IC, L)
        if e == 1: kl = condense(kl, np.zeros(6), KNEES[knee])[0]
        T = T_matrix(c, s); d = [3 * i - 3, 3 * i - 2, 3 * i - 1, 3 * j - 3, 3 * j - 2, 3 * j - 1]
        K[np.ix_(d, d)] += T.T @ kl @ T; mem.append((kl, T, d))
    R = np.zeros(12); R[3] = H
    free = [d for d in range(12) if d + 1 not in BASES[base]]
    lam = np.linalg.eigvalsh(K[np.ix_(free, free)])
    out = {"lam": lam[0] / lam[-1]}
    if out["lam"] < 1e-9: return out               # a mechanism: nothing to solve
    D = np.zeros(12); D[free] = np.linalg.solve(K[np.ix_(free, free)], R[free])
    b = [kl @ (T @ D[d]) for kl, T, d in mem]
    Bv = K @ D - R
    out.update(sway=D[3], M1=b[0][2], M2=b[0][5], M3=b[2][5], M4=b[2][2], Mb2=b[1][2], Mb3=b[1][5],
               H1=Bv[0], V1=Bv[1], H4=Bv[9], V4=Bv[10])
    return out


def ref():
    out = {}
    # 1. one member
    EI, L, q = E * IC, SPAN, -5.0
    kb = k_local(E, A, IC, L)[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])]
    qv = np.array([q * L / 2, q * L ** 2 / 12, q * L / 2, -q * L ** 2 / 12])
    for name, rel in {"none": [], "rel2": [3], "rel1": [1], "both": [1, 3]}.items():
        ks, qs, G, g0 = condense(kb, qv, rel)
        for i in range(4):
            out[f"{name}_q{i + 1}"] = qs[i]
            for j in range(i, 4): out[f"{name}_k{i + 1}{j + 1}"] = ks[i, j]
        if name == "rel2":
            a = 3 * EI / L ** 3
            assert np.allclose(ks, a * np.array([[1, L, -1, 0], [L, L * L, -L, 0], [-1, -L, 1, 0], [0, 0, 0, 0]]), atol=1e-9 * a)
            assert np.allclose(qs, [5 * q * L / 8, q * L ** 2 / 8, 3 * q * L / 8, 0])
            out["rel2_th_v1"], out["rel2_th_t1"], out["rel2_th_v2"], out["rel2_th_q"] = -G[0, 0], -G[0, 1], -G[0, 2], g0[0]
    out["EI3_L"], out["EI4_L"], out["EI2_L"] = 3 * EI / L, 4 * EI / L, 2 * EI / L
    # 2. the portal, Ib = 2 Ic
    for base in BASES:
        for knee in KNEES:
            r = portal(base, knee, 2 * IC)
            for k, v in r.items(): out[f"p_{base}_{knee}_{k}"] = v
            out[f"p_{base}_{knee}_dsi"] = (3 if base == "fixed" else 1) - len(KNEES[knee])
    for base in BASES:                              # rigid knees: the same frame through solve_frame
        rr = solve_frame(NODES, [(1, 2), (2, 3), (4, 3)], E, A, [IC, 2 * IC, IC], BASES[base], loads={4: H})
        assert abs(rr["D"][3] / out[f"p_{base}_rigid_sway"] - 1) < 1e-9 and abs(rr["b_loc"][0][2] - out[f"p_{base}_rigid_M1"]) < 1e-8
    assert abs(abs(out["p_pinned_left_M3"]) / (H * HT) - 1) < 1e-9          # three hinges: statics alone
    assert abs((abs(out["p_fixed_both_M1"]) + abs(out["p_fixed_both_M4"])) / (H * HT) - 1) < 1e-9
    out["sway_left_over_rigid_pinned"] = out["p_pinned_left_sway"] / out["p_pinned_rigid_sway"]
    out["sway_both_over_rigid_fixed"] = out["p_fixed_both_sway"] / out["p_fixed_rigid_sway"]
    # 3. the stiffness ratio
    for tag, rho in {"r001": 0.01, "r01": 0.1, "r1": 1.0, "r25": 2.5, "r10": 10.0, "r100": 100.0}.items():
        r = portal("fixed", "rigid", rho * IC * SPAN / HT)
        for k in ("M1", "M2", "sway"): out[f"{tag}_{k}"] = r[k]
        out[f"{tag}_infl"] = HT * r["M1"] / (r["M1"] + r["M2"])     # height of the point of zero moment in the left column
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:28s} {r[k]: .8g}")
