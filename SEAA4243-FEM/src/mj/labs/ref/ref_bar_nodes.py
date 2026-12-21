# SPDX-License-Identifier: MIT
"""Reference numbers of the Node Balance Explorer (labs/bar-nodes.html), printed by numpy and code/fe_bar.py.
Every number in a "Check answer" of that Explorer is taken from here; the browser test compares
window.NodesLab.values() with ref().   python3 ref_bar_nodes.py"""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
import fe_bar


def system(bar, ne):
    r = fe_bar.fem(bar, ne=ne, order=1)
    return r, r["K"], r["R"]


def sweeps_to_balance(K, R, tol):
    """Gauss-Seidel from U = 0 over the free nodes 2, 3, ...: sweeps until max |R - K U| (free nodes) < tol."""
    n = len(R); U = np.zeros(n); k = 0
    while True:
        k += 1
        for i in range(1, n):
            U[i] = (R[i] - K[i] @ U + K[i, i] * U[i]) / K[i, i]
        if np.max(np.abs((R - K @ U)[1:])) < tol:
            return k, U
        if k > 10000:
            raise RuntimeError("no convergence")


def ref():
    bar = fe_bar.Bar()                      # the text's bar, uniform load
    total = bar.P + bar.total_load()
    out = {"total": total}
    for ne in (1, 2, 3, 4):
        r, K, R = system(bar, ne)
        U = r["U"]
        out[f"pi{ne}"] = float(0.5 * U @ K @ U - U @ R)          # potential energy at the solution, kN m
        out[f"sweeps{ne}"] = sweeps_to_balance(K, R, 0.01 * total)[0]
        out[f"B1_{ne}"] = r["reaction"]
        out[f"tip{ne}"] = float(U[-1])
    r, K, R = system(bar, 1); out["U2_ne1"] = float(r["U"][1])
    r, K, R = system(bar, 2); out["U2_ne2"] = float(r["U"][1]); out["U3_ne2"] = float(r["U"][2])
    out["R2_ne2"] = float(R[1]); out["R3_ne2"] = float(R[2]); out["k_ne2"] = float(bar.EA / 2.5)
    # two elements: balance node 2, then node 3, from zero; node 2 is then out of balance again by r2
    U = np.zeros(3)
    U[1] = (R[1] + K[1, 1] * 0 - K[1] @ U) / K[1, 1]; out["gs_U2_first"] = float(U[1])
    U[2] = (R[2] - K[2] @ U + K[2, 2] * U[2]) / K[2, 2]; out["gs_U3_first"] = float(U[2])
    out["gs_r2_after"] = float((R - K @ U)[1])
    # the out-of-balance force at node 2 after 2 and 3 full sweeps from zero, and the element forces at the solution
    for n in (2, 3):
        V = np.zeros(3)
        for _ in range(n):
            for i in (1, 2):
                V[i] = (R[i] - K[i] @ V + K[i, i] * V[i]) / K[i, i]
        out[f"gs_r2_s{n}"] = float((R - K @ V)[1])
    out["Fe1_ne2"], out["Fe2_ne2"] = [float(v) for v in r["F_mid"]]
    # exact potential energy: -1/2 (P u(L) + int q u dx)
    t, w = np.polynomial.legendre.leggauss(12); xs = 0.5 * bar.L * (t + 1)
    out["pi_exact"] = float(-0.5 * (bar.P * bar.u(bar.L) + 0.5 * bar.L * np.sum(w * bar.q(xs) * bar.u(xs))))
    out["u_exact_L"] = float(bar.u(bar.L)); out["u_exact_mid"] = float(bar.u(bar.L / 2))
    return out


if __name__ == "__main__":
    print(json.dumps(ref(), indent=1))
