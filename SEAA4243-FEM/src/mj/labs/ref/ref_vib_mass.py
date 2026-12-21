# SPDX-License-Identifier: MIT
"""Reference numbers of the Mass Matrix Explorer (vib-mass).

1. An element with accelerations {a} at its dofs moves with acceleration N_j a_j along its length; d'Alembert's
   inertia load is rho A N_j a_j per length, and its equivalent nodal loads are f_i = int rho A (N_j a_j) N_i dx
   = [m]{a}. Here they are integrated numerically from the shape functions and checked against fe_vibration's
   m_bar (5.23) and m_beam (5.49, with m24 = -3L^2).  Element of Worked Example 5.1: L = 2 m, rho A = 3.04.
2. The Rayleigh quotient R = {d}^T[K]{d} / {d}^T[M]{d} of the fixed-free bar of ne linear elements (EA = 8e6 kN,
   rho A = 3.04, L = 4 m) for a few shapes, against lambda_1 of the mesh and the exact omega_1 = pi c / (2L).
Independent of the Explorer's code."""
import math
import numpy as np
from fe_vibration import m_bar, m_beam, shape_bar, shape_beam, bar_vibration, exact_bar

RHOA, LE = 76.0 * 0.04, 2.0
E, A, RHO, L = 200e6, 0.04, 76.0, 4.0
_gx, _gw = np.polynomial.legendre.leggauss(8)
XS, WS = 0.5 * LE * (_gx + 1), 0.5 * LE * _gw


def forces(kind, acc):
    """f_i = int rho A (N_j a_j) N_i dx by Gauss quadrature."""
    N = shape_bar(LE, XS) if kind == "bar" else shape_beam(LE, XS)
    load = RHOA * (np.asarray(acc, dtype=float) @ N)        # inertia load per length
    return (N * load) @ WS


def rq(res, d):
    d = np.asarray(d, dtype=float)
    return float(d @ res["Kr"] @ d / (d @ res["Mr"] @ d))


def ref():
    out = {"mass": RHOA * LE}
    mb, mm = m_bar(RHOA, LE), m_beam(RHOA, LE)
    for i in range(2):
        for j in range(2): out[f"bar_m{i + 1}{j + 1}"] = mb[i, j]
    for i in range(4):
        for j in range(4): out[f"beam_m{i + 1}{j + 1}"] = mm[i, j]
    cases = {"bar_u1": ("bar", [1, 0]), "bar_u2": ("bar", [0, 1]), "bar_rigid": ("bar", [1, 1]),
             "beam_rigid": ("beam", [1, 0, 1, 0]), "beam_rot": ("beam", [-LE / 2, 1, LE / 2, 1]), "beam_d2": ("beam", [0, 1, 0, 0])}
    for name, (kind, acc) in cases.items():
        f = forces(kind, acc)
        assert np.allclose(f, (mb if kind == "bar" else mm) @ np.asarray(acc, dtype=float), rtol=1e-12, atol=1e-13), name
        for i, v in enumerate(f): out[f"{name}_f{i + 1}"] = v
    f = forces("beam", cases["beam_rot"][1])
    out["beam_rot_force"] = f[0] + f[2]                                   # resultant force of a rotation about the centre: 0
    out["beam_rot_moment"] = -f[0] * LE / 2 + f[1] + f[2] * LE / 2 + f[3]  # resultant moment about the centre: rho A L^3 / 12
    out["bar_sum"], out["beam_sum_w"] = mb.sum(), mm[np.ix_([0, 2], [0, 2])].sum()
    # ---- Rayleigh quotient, fixed-free bar
    c = math.sqrt(E / RHO)
    out["c"], out["om_exact"] = c, exact_bar(("fixed", "free"), E, RHO, L, 1)[0]
    for ne in (1, 2, 3, 4):
        res = bar_vibration(ne, E * A, RHO * A, L)
        s = res["x"][1:] / L
        out[f"rq_ne{ne}_lam1"], out[f"rq_ne{ne}_lammax"] = res["lam"][0], res["lam"][-1]
        out[f"rq_ne{ne}_line"] = rq(res, s)                               # u = x/L
        out[f"rq_ne{ne}_para"] = rq(res, 2 * s - s * s)                   # the shape under its own weight
        out[f"rq_ne{ne}_sine"] = rq(res, np.sin(math.pi * s / 2))         # the exact mode at the nodes
    res = bar_vibration(2, E * A, RHO * A, L)
    out["rq_ne2_ratio"] = res["d"][0, 0] / res["d"][1, 0]                 # u2/u3 of the mesh's first mode
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:22s} {r[k]: .10g}")
    c, L_ = r["c"], L
    for ne in (1, 2, 3, 4):
        print(f"ne {ne}: sqrt(R) L/c  line {math.sqrt(r[f'rq_ne{ne}_line']) * L_ / c:.4f}  para {math.sqrt(r[f'rq_ne{ne}_para']) * L_ / c:.4f}"
              f"  sine {math.sqrt(r[f'rq_ne{ne}_sine']) * L_ / c:.4f}  min {math.sqrt(r[f'rq_ne{ne}_lam1']) * L_ / c:.4f}"
              f" ({100 * (math.sqrt(r[f'rq_ne{ne}_lam1']) / r['om_exact'] - 1):+.3f}%)  max {math.sqrt(r[f'rq_ne{ne}_lammax']) * L_ / c:.4f}")
    print("exact", r["om_exact"] * L_ / c, r["om_exact"])
