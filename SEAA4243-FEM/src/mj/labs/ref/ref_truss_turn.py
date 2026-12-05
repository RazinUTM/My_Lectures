# SPDX-License-Identifier: MIT
"""Reference numbers of the Projection Explorer (truss-turn): one member at an angle, its node 1 held, its node 2 moved.

{u'} = [T]{u} (4.3): only the projection u'2 = u3 c + u4 s of the movement of node 2 stretches the member;
N = (EA/L)(u'2 - u'1), tension positive, and the member's end forces in global axes are {r} = [T]^T{r'} (4.7).
The exact change of length is printed beside the projection: what the linear theory leaves out is of second order.
Uses code/fe_truss.py (T_matrix, k_local, cs_from_beta, solve_truss); independent of the Explorer's script."""
import math, pathlib, sys

import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
from fe_truss import T_matrix, cs_from_beta, k_local, solve_truss

EA = 8e6                                              # kN, the text's E = 200e6 kN/m2 and A = 0.04 m2
ANGLES = {"b0": 0.0, "b30": 30.0, "b60": 60.0, "b90": 90.0, "b135": 135.0}
MOVES = {"x": (1e-5, 0.0), "y": (0.0, 1e-5), "xy": (1e-5, 1e-5)}     # movement of node 2 in m (0.010 mm)
L0 = 5.0


def member(beta, L, u, v):
    """u'2 (m), N (kN), r3, r4 (kN) and the exact change of length (m) for node 2 moved by (u, v), node 1 held."""
    c, s = cs_from_beta(beta)
    T = T_matrix(c, s)
    ul = T @ np.array([0.0, 0.0, u, v])               # (4.3)
    b = k_local(EA, L) @ ul                           # (4.9), {q'} = 0
    r = T.T @ b                                       # (4.7)
    H = math.hypot(L * c + u, L * s + v)              # the new length
    true = (2.0 * L * ul[1] + u * u + v * v) / (H + L)   # H - L without cancellation
    return float(ul[1]), float(b[1]), float(r[2]), float(r[3]), true


def ref():
    out = {"EA_over_L": EA / L0}
    for a, beta in ANGLES.items():
        c, s = cs_from_beta(beta)
        out[f"{a}_c"], out[f"{a}_s"] = c, s
        for m, (u, v) in MOVES.items():
            up, N, r3, r4, true = member(beta, L0, u, v)
            out[f"{a}_{m}_up"], out[f"{a}_{m}_N"], out[f"{a}_{m}_r3"], out[f"{a}_{m}_r4"], out[f"{a}_{m}_true"] = up, N, r3, r4, true
    # a movement of 0.010 mm exactly across the member at 60 degrees: no force, and a change of length of second order
    c, s = cs_from_beta(60.0)
    up, N, _, _, true = member(60.0, L0, -1e-5 * s, 1e-5 * c)
    out["across_up"], out["across_N"], out["across_true"] = (0.0 if abs(up) < 1e-18 else up), (0.0 if abs(N) < 1e-9 else N), true
    # element 2 of Worked Example 4.1 from the coordinates: node 2 (4, 0) -> node 3 (0, 5); the movement of its node 2 relative to its node 1
    res = solve_truss([(0, 0), (4, 0), (0, 5)], [(1, 2), (2, 3), (1, 3)], 200e6, 0.04, [1, 2, 5], {4: -10.0})
    ug = res["u_glob"][1]
    out["we_L"], out["we_beta"], out["we_c"], out["we_s"] = res["L"][1], res["beta"][1], res["c"][1], res["s"][1]
    out["we_du"], out["we_dv"] = float(ug[2] - ug[0]), float(ug[3] - ug[1])
    out["we_up"], out["we_N"] = res["elong"][1], res["N"][1]
    out["we_r3"], out["we_r4"] = res["N"][1] * res["c"][1], res["N"][1] * res["s"][1]
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:16s} {r[k]: .10g}")
