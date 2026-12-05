# SPDX-License-Identifier: MIT
"""Reference numbers of the Stability Explorer (truss-stable): when [K] cannot be solved, and when it nearly cannot.

Linear (small-displacement) theory throughout, as in the course.
Part 1, a shallow two-bar truss: supports at (-a, 0) and (a, 0), apex at (0, h) with P downwards. N = -P/(2 sin b),
v = -P L/(2 EA sin^2 b); the apex stiffness is diag(2EA c^2/L, 2EA s^2/L), condition number (a/h)^2.
Part 2, a square panel of side a, nodes 1 (0,0), 2 (a,0), 3 (a,a), 4 (0,a), with H along +x at node 4:
  A  four sides, pin at 1, roller at 2            m + r = 7 < 2j = 8   one zero eigenvalue of the reduced [K]
  B  A + the diagonal 1-3                         m + r = 8            stable, statically determinate
  C  B + the diagonal 2-4                         m + r = 9            stable, one redundant
  D  four sides, pins at 1 and 2, no diagonal     m + r = 8            still a mechanism: the count is not sufficient
Uses code/fe_truss.py (solve_truss for the solved cases; k_global for the matrices that solve_truss refuses)."""
import math, pathlib, sys

import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
from fe_truss import direction_cosines, element_dofs, k_global, method_of_joints, solve_truss

EA, P, H, A_HALF, SIDE = 8e6, 10.0, 10.0, 4.0, 4.0
RISES = [4.0, 2.0, 1.0, 0.5, 0.1]
PN = [(0.0, 0.0), (SIDE, 0.0), (SIDE, SIDE), (0.0, SIDE)]
SIDES = [(1, 2), (2, 3), (3, 4), (4, 1)]
ARR = {"A": (SIDES, [1, 2, 4]), "B": (SIDES + [(1, 3)], [1, 2, 4]), "C": (SIDES + [(1, 3), (2, 4)], [1, 2, 4]), "D": (SIDES, [1, 2, 3, 4])}


def reduced(nodes, members, fixed):
    K = np.zeros((2 * len(nodes), 2 * len(nodes)))
    for i, j in members:
        L, c, s, _ = direction_cosines(nodes[i - 1], nodes[j - 1])
        d = [x - 1 for x in element_dofs(i, j)]
        K[np.ix_(d, d)] += k_global(EA, L, c, s)
    free = [d for d in range(K.shape[0]) if d + 1 not in fixed]
    return K[np.ix_(free, free)], free


def ref():
    out = {}
    for h in RISES:
        t = "h" + f"{h:g}".replace(".", "p")
        nodes = [(-A_HALF, 0.0), (A_HALF, 0.0), (0.0, h)]
        res = solve_truss(nodes, [(1, 3), (2, 3)], 1.0, EA, [1, 2, 3, 4], {6: -P})
        Kj = res["K"][4:, 4:]
        out[f"{t}_N"], out[f"{t}_v"] = res["N"][0], float(res["U"][5])
        out[f"{t}_Kxx"], out[f"{t}_Kyy"] = float(Kj[0, 0]), float(Kj[1, 1])
        out[f"{t}_cond"] = float(Kj[0, 0] / Kj[1, 1]) if Kj[0, 0] > Kj[1, 1] else float(Kj[1, 1] / Kj[0, 0])
        out[f"{t}_beta"] = math.degrees(math.atan2(h, A_HALF))
    out["ratio_N_0p5"], out["ratio_v_0p5"] = out["h0p5_N"] / out["h4_N"], out["h0p5_v"] / out["h4_v"]
    out["ratio_N_0p1"], out["ratio_v_0p1"] = out["h0p1_N"] / out["h4_N"], out["h0p1_v"] / out["h4_v"]
    Kr, _ = reduced([(-A_HALF, 0.0), (A_HALF, 0.0), (0.0, 0.0)], [(1, 3), (2, 3)], [1, 2, 3, 4])
    out["h0_Kxx"], out["h0_Kyy"] = float(Kr[0, 0]), float(Kr[1, 1])              # 2EA/a and 0: singular
    for a, (members, fixed) in ARR.items():
        Kr, free = reduced(PN, members, fixed)
        ev, vec = np.linalg.eigh(Kr)
        nz = int(np.sum(ev < 1e-9 * ev[-1]))
        out[f"{a}_m"], out[f"{a}_r"], out[f"{a}_count"] = len(members), len(fixed), len(members) + len(fixed) - 2 * len(PN)
        out[f"{a}_nzero"] = nz
        out[f"{a}_lmin"] = 0.0 if nz else float(ev[0])
        out[f"{a}_lmax"] = float(ev[-1])
        if nz:                                        # the mechanism: the eigenvector of the zero eigenvalue, scaled to u at node 4 = 1
            full = np.zeros(2 * len(PN)); full[free] = vec[:, 0]; full /= full[6]
            for d in range(8): out[f"{a}_mode{d + 1}"] = 0.0 if abs(full[d]) < 1e-9 else float(full[d])
        else:
            res = solve_truss(PN, members, 1.0, EA, fixed, {7: H})
            for d in range(8): out[f"{a}_U{d + 1}"] = 0.0 if abs(res["U"][d]) < 1e-15 else float(res["U"][d])
            for e, N in enumerate(res["N"]): out[f"{a}_N{e + 1}"] = 0.0 if abs(N) < 1e-9 else float(N)
            for d, Bv in res["B"].items(): out[f"{a}_B{d}"] = 0.0 if abs(Bv) < 1e-9 else float(Bv)
            if len(members) + len(fixed) == 2 * len(PN):
                mj = method_of_joints(PN, members, fixed, {7: H})
                assert np.allclose(mj["N"], res["N"], atol=1e-9)
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:16s} {r[k]: .10g}")
