# SPDX-License-Identifier: MIT
"""Reference numbers of the Transformation Explorer (truss-tkt): [k] = [T]^T [k'] [T] one cell at a time, and two
members at one free joint.

Part 1: the 4 x 4 element matrix (4.12)-(4.13) at several angles, its column sums, determinant and eigenvalues
(0, 0, 0 and 2EA/L: rank 1). Part 2: a free joint held by two members whose far ends are pinned: the 2 x 2 joint
stiffness is the sum of the members' node blocks (EA/L)[c2 cs; cs s2] (the assembly of Sec. 4.2.2), with
det = (EA/L1)(EA/L2) sin^2(beta2 - beta1), zero when the two members are in one line.
Uses code/fe_truss.py (k_global, cs_from_beta, solve_truss); independent of the Explorer's script."""
import math, pathlib, sys

import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
from fe_truss import cs_from_beta, k_global, solve_truss

EA, P = 8e6, 10.0                                     # kN; the load on the joint is P downwards
L0 = 5.0
WE2 = (math.hypot(4.0, 5.0), math.degrees(math.atan2(5.0, -4.0)))     # element 2 of Worked Example 4.1: L, beta
ANGLES = {"b0": (L0, 0.0), "b30": (L0, 30.0), "b60": (L0, 60.0), "b90": (L0, 90.0), "we2": WE2}
JOINTS = {"we": (4.0, 180.0, WE2[0], WE2[1]),         # joint 2 of Worked Example 4.1, the far ends held
          "right": (L0, 0.0, L0, 90.0), "j30": (L0, 0.0, L0, 30.0), "j10": (L0, 0.0, L0, 10.0), "line": (L0, 0.0, L0, 180.0)}


def joint(L1, b1, L2, b2):
    """Joint at the origin, far ends at L(cos b, sin b), pinned. The joint is node 3: K[4:6, 4:6] of the assembled truss."""
    (c1, s1), (c2, s2) = cs_from_beta(b1), cs_from_beta(b2)
    nodes = [(L1 * c1, L1 * s1), (L2 * c2, L2 * s2), (0.0, 0.0)]
    K = np.zeros((2, 2))
    for L, b in ((L1, b1), (L2, b2)):
        c, s = cs_from_beta(b)
        K += k_global(EA, L, c, s)[:2, :2]            # the node block of each member
    return nodes, K


def ref():
    out = {}
    for a, (L, beta) in ANGLES.items():
        c, s = cs_from_beta(beta)
        k = k_global(EA, L, c, s)
        out[f"{a}_c"], out[f"{a}_s"], out[f"{a}_EAL"] = c, s, EA / L
        for i in range(4):
            for j in range(4):
                out[f"{a}_k{i + 1}{j + 1}"] = 0.0 if abs(k[i, j]) < 1e-9 * EA / L else float(k[i, j])
        ev = np.linalg.eigvalsh(k)
        out[f"{a}_eigmax"] = float(ev[-1])            # 2 EA / L
        out[f"{a}_nzero"] = float(np.sum(np.abs(ev) < 1e-9 * ev[-1]))   # 3: two translations and a (small) rotation
        assert np.max(np.abs(k.sum(axis=0))) < 1e-9 * EA / L               # every column adds to zero
    for a, (L1, b1, L2, b2) in JOINTS.items():
        nodes, K = joint(L1, b1, L2, b2)
        det = float(np.linalg.det(K))
        det = 0.0 if abs(det) < 1e-9 * (EA / L1) * (EA / L2) else det
        out[f"{a}_K11"], out[f"{a}_K12"], out[f"{a}_K22"] = (0.0 if abs(x) < 1e-6 else float(x) for x in (K[0, 0], K[0, 1], K[1, 1]))
        out[f"{a}_det"] = det
        out[f"{a}_detform"] = (EA / L1) * (EA / L2) * math.sin(math.radians(b2 - b1)) ** 2 if det else 0.0
        if det:
            res = solve_truss(nodes, [(1, 3), (2, 3)], 1.0, EA, [1, 2, 3, 4], {6: -P})   # E A = EA with E = 1
            assert np.allclose(res["K"][4:, 4:], K)
            z = lambda x, tol: 0.0 if abs(x) < tol else float(x)
            out[f"{a}_u"], out[f"{a}_v"] = z(res["U"][4], 1e-15), z(res["U"][5], 1e-15)
            out[f"{a}_N1"], out[f"{a}_N2"] = z(res["N"][0], 1e-9), z(res["N"][1], 1e-9)
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:16s} {r[k]: .10g}")
