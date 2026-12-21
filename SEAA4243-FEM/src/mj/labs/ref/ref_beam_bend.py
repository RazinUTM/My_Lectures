# SPDX-License-Identifier: MIT
"""Reference numbers of the Bending Explorer (beam-bend): one Hermite beam element and its four dofs.

Element of Worked Example 3.1: L = 2 m, EI = 200e6 x 1.333e-4 = 26 660 kN m2. Conventions of code/fe_beam.py:
w and forces up, theta and couples anticlockwise, M = EI w'' sagging positive, V = EI w'''. The end forces
needed to hold the element in the shape {d} are [k]{d} (no load on the element)."""
import numpy as np
from fe_beam import k_beam, shape

E, I, L = 200e6, 1.333e-4, 2.0
EI = E * I
k = k_beam(EI, L)


def field(d, x):
    """w, theta, M, V of the element field at local x."""
    d = np.asarray(d, float)
    return (float(shape(L, x) @ d), float(shape(L, x, 1) @ d), float(EI * shape(L, x, 2) @ d), float(EI * shape(L, x, 3) @ d))


def ref():
    out = {"EI": EI, "k11": k[0, 0], "k12": k[0, 1], "k22": k[1, 1], "k24": k[1, 3]}
    # pure bending: theta1 = -1 mrad, theta2 = +1 mrad
    d = np.array([0.0, -1e-3, 0.0, 1e-3]); b = k @ d
    out.update(pure_M=field(d, 0.7)[2], pure_b2=b[1], pure_b4=b[3], pure_wmid=field(d, L / 2)[0],
               pure_U=0.5 * d @ k @ d, pure_kappa=field(d, 0.7)[2] / EI)
    # one dof at a time: a column of [k] (times 1 mm or 1 mrad)
    for j, name in ((2, "col3"), (3, "col4")):
        d = np.zeros(4); d[j] = 1e-3; b = k @ d
        for i in range(4): out[f"{name}_b{i + 1}"] = b[i]
        out[f"{name}_M0"], out[f"{name}_ML"], out[f"{name}_V"] = field(d, 0.0)[2], field(d, L)[2], field(d, 1.0)[3]
    # the cantilever with a 5 kN tip load (down): exact dofs of the free end, and what the sliders' grid reaches
    P = -5.0
    w2, th2 = P * L ** 3 / (3 * EI), P * L ** 2 / (2 * EI)
    d = np.array([0.0, 0.0, w2, th2]); b = k @ d
    out.update(cant_w2=w2, cant_th2=th2, cant_M0=field(d, 0.0)[2], cant_V=field(d, 0.3)[3], cant_b1=b[0], cant_b2=b[1], cant_b3=b[2])
    out["grid_b3"] = float((k @ np.array([0.0, 0.0, -0.5e-3, -0.375e-3]))[2])
    return out


if __name__ == "__main__":
    r = ref()
    for key in sorted(r): print(f"{key:14s} {r[key]: .10g}")
    d = np.array([0.0, 1e-3, 2e-3, 1e-3]); print("rigid rotation: max |k d| =", np.abs(k @ d).max())
    print("eigenvalues of [k]:", np.linalg.eigvalsh(k))
