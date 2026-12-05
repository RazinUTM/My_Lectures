# SPDX-License-Identifier: MIT
"""Reference numbers of the Slice Explorer (labs/bar-slice.html): every number in its "Check answer" texts.
The text's bar: EA = 8e6 kN, L = 5 m, P = 10 kN, q0 = 2 kN/m.  python3 ref_bar_slice.py prints them."""
import json
import numpy as np

E, A, L, P, q0 = 200e6, 0.04, 5.0, 10.0, 2.0
EA = E * A
GX, GW = np.polynomial.legendre.leggauss(12)


def q(load, x):
    s = x / L
    return q0 * {"uniform": 1.0 + 0 * s, "triangular": s, "parabolic": s * s, "sine": np.sin(np.pi * s)}[load]


def integ(f, a, b, n=8):
    """Composite 12-point Gauss quadrature of f on [a, b]."""
    h, tot = (b - a) / n, 0.0
    for k in range(n):
        x0, x1 = a + k * h, a + (k + 1) * h
        tot += 0.5 * (x1 - x0) * float(np.sum(GW * f(0.5 * (x1 - x0) * GX + 0.5 * (x1 + x0))))
    return tot


def F(load, x):
    """Axial force: the end load plus the load to the right of x."""
    return P + integ(lambda s: q(load, s), x, L)


def u_exact(load, x):
    return integ(lambda s: np.array([F(load, v) for v in s]), 0.0, x) / EA


def tip_sum(load, n, where):
    """Tip displacement as the sum of the elongations of n slices, F taken at the left end, middle or right end."""
    dx = L / n
    off = {"left": 0.0, "mid": 0.5, "right": 1.0}[where]
    return sum(F(load, (k + off) * dx) * dx / EA for k in range(n))


def ref():
    r = {}
    # task 1: uniform load, slice from x = 2 m, dx = 1 m
    r["uni_F2"], r["uni_F3"] = F("uniform", 2.0), F("uniform", 3.0)
    r["uni_dF"] = r["uni_F3"] - r["uni_F2"]
    r["uni_strain2"] = r["uni_F2"] / EA
    # task 2: parabolic load at x = 2.5 m, dx shrinking
    r["par_F25"] = F("parabolic", 2.5)
    r["par_mq25"] = -float(q("parabolic", 2.5))
    for dx in (2.0, 1.0, 0.5, 0.25, 0.1):
        r["par_dFdx_%g" % dx] = (F("parabolic", 2.5 + dx) - F("parabolic", 2.5)) / dx
    # task 3: uniform load, n slices
    r["uni_tip_exact"] = u_exact("uniform", L)
    for n in (1, 2, 4, 8, 16):
        for w in ("left", "mid", "right"):
            r["uni_tip_%s_%d" % (w, n)] = tip_sum("uniform", n, w)
        r["uni_err_left_%d" % n] = 100 * (r["uni_tip_left_%d" % n] / r["uni_tip_exact"] - 1)
    # task 4: parabolic load, F at the middle of each slice
    r["par_tip_exact"] = u_exact("parabolic", L)
    for n in (1, 2, 4, 8, 16):
        r["par_tip_mid_%d" % n] = tip_sum("parabolic", n, "mid")
        r["par_err_mid_%d" % n] = 100 * (r["par_tip_mid_%d" % n] / r["par_tip_exact"] - 1)
        r["par_err_left_%d" % n] = 100 * (tip_sum("parabolic", n, "left") / r["par_tip_exact"] - 1)
    return r


if __name__ == "__main__":
    print(json.dumps(ref(), indent=1))
