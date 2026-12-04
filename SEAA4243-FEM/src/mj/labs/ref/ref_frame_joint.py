# SPDX-License-Identifier: MIT
"""Reference numbers of the Rigid Joint Explorer (frame-joint).

The column (5 m, up) and the beam (4 m, to the right) of Worked Example 4.2 meet at one joint; both far ends are
fixed here, so the joint's three dofs u, v, theta are the only unknowns. Solved with code/fe_frame.py: node 1 (0, 0)
fixed, node 2 (0, 5) the joint (dofs 4, 5, 6), node 3 (4, 5) fixed. Loads at the joint, one at a time:
H = 10 kN along +x, V = 10 kN down, C = 10 kN m anticlockwise."""
import numpy as np
from fe_frame import solve_frame

E, A, I = 200e6, 0.04, 1.333e-4
NODES, MEMBERS, FIXED = [(0.0, 0.0), (0.0, 5.0), (4.0, 5.0)], [(1, 2), (2, 3)], [1, 2, 3, 7, 8, 9]
LOADS = {"H": {4: 10.0}, "V": {5: -10.0}, "C": {6: 10.0}}
TOL = 0.1                                          # kN or kN m: 1 % of the load


def ref():
    out = {}
    res = solve_frame(NODES, MEMBERS, E, A, I, FIXED, loads=LOADS["H"])
    K = res["K"][3:6, 3:6]                         # the joint's 3 x 3
    for n, (i, j) in {"Kuu": (0, 0), "Kvv": (1, 1), "Ktt": (2, 2), "Kuv": (0, 1), "Kut": (0, 2), "Kvt": (1, 2)}.items():
        out[n] = K[i, j]
    kc, kb = res["k"][0][3:6, 3:6], res["k"][1][0:3, 0:3]      # what the column and the beam each add
    out.update(col_uu=kc[0, 0], col_vv=kc[1, 1], col_tt=kc[2, 2], col_ut=kc[0, 2],
               beam_uu=kb[0, 0], beam_vv=kb[1, 1], beam_tt=kb[2, 2], beam_vt=kb[1, 2])
    out["ratio_axial_sway"] = kb[0, 0] / kc[0, 0]              # beam EA/L over column 12EI/L^3
    for name, ld in LOADS.items():
        r = solve_frame(NODES, MEMBERS, E, A, I, FIXED, loads=ld)
        u, v, th = r["D"][3:6]
        out[f"{name}_u"], out[f"{name}_v"], out[f"{name}_t"] = u, v, th
        b1, b2 = r["b_loc"][0], r["b_loc"][1]
        out[f"{name}_Mcol"], out[f"{name}_Mcol_far"] = b1[5], b1[2]      # column: moment at the joint, at the base
        out[f"{name}_Mbeam"], out[f"{name}_Mbeam_far"] = b2[2], b2[5]    # beam: at the joint, at the far end
        out[f"{name}_Fxcol"], out[f"{name}_Fxbeam"] = (r["b_glob"][0][3], r["b_glob"][1][0])   # shares of a force along x
        out[f"{name}_Fycol"], out[f"{name}_Fybeam"] = (r["b_glob"][0][4], r["b_glob"][1][1])
    # task "rotate": the couple, joint turned only (u = v = 0) until the moment row balances
    C = 10.0
    t0 = C / K[2, 2]
    out.update(rot_t=t0, rot_Mcol=kc[2, 2] * t0, rot_Mbeam=kb[2, 2] * t0, rot_DFcol=kc[2, 2] / K[2, 2], rot_DFbeam=kb[2, 2] / K[2, 2],
               rot_far_col=0.5 * kc[2, 2] * t0, rot_far_beam=0.5 * kb[2, 2] * t0, rot_rx=-K[0, 2] * t0, rot_ry=-K[1, 2] * t0)
    # task "sway": H, joint moved along x only until the x row balances
    u0 = 10.0 / K[0, 0]
    out.update(sway_u=u0, sway_Fxbeam=kb[0, 0] * u0, sway_Fxcol=kc[0, 0] * u0, sway_rt=-K[0, 2] * u0)
    # task "balance": the couple; theta, then u, then v balanced one at a time (the others held)
    D = np.zeros(3); R = np.array([0.0, 0.0, C])
    for i in (2, 0, 1):
        D[i] = (R[i] - K[i] @ D + K[i, i] * D[i]) / K[i, i]
    r = R - K @ D
    out.update(gs_u=D[0], gs_v=D[1], gs_t=D[2], gs_rt=r[2])
    assert np.max(np.abs(r)) < TOL
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:22s} {r[k]: .8g}")
