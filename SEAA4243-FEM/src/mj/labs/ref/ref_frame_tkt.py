# SPDX-License-Identifier: MIT
"""Reference numbers of the Frame Transformation Explorer (frame-tkt).

One beam-column member of Worked Example 4.2's section (E = 200e6 kN/m2, A = 0.04 m2, I = 1.333e-4 m4), L = 5 m,
at beta = 0, 36.87 (c = 0.8, s = 0.6) and 90 degrees: [k] = [T]^T [k'] [T] (4.47), split into what the bar terms
(rows/columns 1, 4 of [k']) and the beam terms (2, 3, 5, 6) each contribute; and the equivalent nodal loads of
a load of 5 kN/m, across the member or vertical (gravity), in local axes {q'} and in global axes {q} = [T]^T {q'}.
Uses code/fe_frame.py for [k'], [T] and the loads; the split is done here."""
import numpy as np
from fe_frame import k_local, T_matrix, local_loads, q_element

E, A, I, L, W = 200e6, 0.04, 1.333e-4, 5.0, 5.0
ANGLES = {"b0": (1.0, 0.0), "b37": (0.8, 0.6), "b90": (0.0, 1.0)}
BAR = np.zeros((6, 6)); BAR[np.ix_([0, 3], [0, 3])] = 1.0          # where the bar terms sit in [k']


def ref():
    out = {"EA_L": E * A / L, "EI12_L3": 12 * E * I / L ** 3, "EI6_L2": 6 * E * I / L ** 2, "EI4_L": 4 * E * I / L, "EI2_L": 2 * E * I / L}
    kl = k_local(E, A, I, L)
    for name, (c, s) in ANGLES.items():
        T = T_matrix(c, s)
        k = T.T @ kl @ T; kbar = T.T @ (kl * BAR) @ T; kbeam = T.T @ (kl * (1 - BAR)) @ T
        assert np.allclose(k, kbar + kbeam) and np.allclose(k, k.T)
        for i in range(6):
            for j in range(i, 6):
                out[f"k_{name}_{i + 1}{j + 1}"] = k[i, j]
        for i, j in [(0, 0), (0, 1), (0, 2), (1, 1), (0, 3), (2, 2)]:
            out[f"bar_{name}_{i + 1}{j + 1}"] = kbar[i, j]; out[f"beam_{name}_{i + 1}{j + 1}"] = kbeam[i, j]
        for kind, ld in {"across": [("uniform", -W)], "grav": [("global", 0.0, -W)]}.items():
            ll = local_loads(L, c, s, ld)
            ql = q_element(L, ll); qg = T.T @ ql
            out[f"{kind}_{name}_q"], out[f"{kind}_{name}_qx"] = ll[0][1], ll[0][2]       # load across (+y') and along (+x') the member
            for i in range(6):
                out[f"{kind}_{name}_ql{i + 1}"] = ql[i]; out[f"{kind}_{name}_qg{i + 1}"] = qg[i]
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:22s} {r[k]: .8g}")
