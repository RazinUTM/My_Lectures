# SPDX-License-Identifier: MIT
"""Reference numbers of the Weights Explorer (labs/bar-weights.html): five ways of forcing the residual of a
polynomial guess of degree n on the text's bar (EA = 8e6 kN, L = 5 m, P = 10 kN, q0 = 2 kN/m).

  ceq     collocation at equal points x = kL/n, k = 1 ... n-1
  cgauss  collocation at the n-1 Gauss points of [0, L]
  sub     subdomain: the integral of R over each of n-1 equal parts is zero
  mom     moments, the text's weighted residual method: weights 1, x, ..., x^(n-2)
  gal     Galerkin in weak form: only u(0) = 0 is imposed, EA u'(L) = P enters through the boundary term

The guess is written as u = (L/EA) sum c_j s^j with s = x/L, so the c_j are forces (kN) and the equations
are well scaled.  python3 ref_bar_weights.py prints a table; --json prints the dict of ref()."""
import json
import sys
import numpy as np

E, A, L, P, q0 = 200e6, 0.04, 5.0, 10.0, 2.0
EA = E * A
GX, GW = np.polynomial.legendre.leggauss(16)
METHODS = ("ceq", "cgauss", "sub", "mom", "gal")
LOADS = ("uniform", "triangular", "parabolic", "sine")
DEGREES = (2, 3, 4, 5, 6)
TINY = 1e-7          # a percentage below this is round-off: reported as 0


def qs(load, s):
    """q as a function of s = x/L."""
    s = np.asarray(s, float)
    return q0 * {"uniform": 1.0 + 0 * s, "triangular": s, "parabolic": s * s, "sine": np.sin(np.pi * s)}[load]


def integ(f, a, b, n=8):
    h, tot = (b - a) / n, 0.0
    for k in range(n):
        x0, x1 = a + k * h, a + (k + 1) * h
        tot += 0.5 * (x1 - x0) * float(np.sum(GW * f(0.5 * (x1 - x0) * GX + 0.5 * (x1 + x0))))
    return tot


def Qx(load, x):
    """Load between 0 and x."""
    s = x / L
    return q0 * {"uniform": x, "triangular": x * s / 2, "parabolic": x * s * s / 3, "sine": L / np.pi * (1 - np.cos(np.pi * s))}[load]


def Gx(load, x):
    """Integral of Qx from 0 to x."""
    s = x / L
    return q0 * {"uniform": x * x / 2, "triangular": x * x * s / 6, "parabolic": x * x * s * s / 12,
                 "sine": L / np.pi * (x - L / np.pi * np.sin(np.pi * s))}[load]


def u_exact(load, x):
    return ((P + Qx(load, L)) * x - Gx(load, x)) / EA


def F_exact(load, x):
    return P + Qx(load, L) - Qx(load, x)


def solve(load, n, method):
    """c[0..n] of u = (L/EA) sum c_j s^j."""
    ql = lambda s: L * qs(load, s)                                       # L q, a force (kN)
    if method == "gal":
        K = np.array([[i * j / (i + j - 1.0) for j in range(1, n + 1)] for i in range(1, n + 1)])
        r = np.array([P + integ(lambda s: s ** i * ql(s), 0.0, 1.0) for i in range(1, n + 1)])
        return np.concatenate([[0.0], np.linalg.solve(K, r)])
    rows = [[1.0] + [0.0] * n, [float(j) for j in range(n + 1)]]         # u(0) = 0 and EA u'(L) = P
    rhs = [0.0, P]
    if method in ("ceq", "cgauss"):
        pts = [k / n for k in range(1, n)] if method == "ceq" else list(0.5 * (np.polynomial.legendre.leggauss(n - 1)[0] + 1))
        for s in pts:
            rows.append([j * (j - 1) * s ** (j - 2) if j >= 2 else 0.0 for j in range(n + 1)]); rhs.append(-float(ql(s)))
    elif method == "sub":
        for k in range(n - 1):
            a, b = k / (n - 1), (k + 1) / (n - 1)
            rows.append([j * (b ** (j - 1) - a ** (j - 1)) if j >= 2 else 0.0 for j in range(n + 1)]); rhs.append(-integ(ql, a, b))
    elif method == "mom":
        for m in range(n - 1):
            rows.append([j * (j - 1) / (m + j - 1.0) if j >= 2 else 0.0 for j in range(n + 1)])
            rhs.append(-integ(lambda s: s ** m * ql(s), 0.0, 1.0))
    return np.linalg.solve(np.array(rows), np.array(rhs))


def measures(load, n, method):
    c = solve(load, n, method)
    u = lambda s: L / EA * sum(c[j] * s ** j for j in range(n + 1))
    F = lambda s: sum(j * c[j] * s ** (j - 1) for j in range(1, n + 1))  # EA u'
    ss = np.linspace(0, 1, 401)
    uex = u_exact(load, ss * L)
    return {"tip": u(1.0), "tipx": u_exact(load, L), "F0": F(0.0), "F0x": F_exact(load, 0.0), "FL": F(1.0),
            "mx": float(np.max(np.abs(u(ss) - uex)) / np.max(np.abs(uex)))}


def tidy(p):
    return 0.0 if abs(p) < TINY else p


def ref():
    r = {}
    for load in LOADS:
        for x in (0.7, 2.5, 5.0):       # the closed forms against plain quadrature
            assert abs(Qx(load, x) - L * integ(lambda s: qs(load, s), 0, x / L)) < 1e-12
            assert abs(Gx(load, x) - integ(lambda t: np.array([Qx(load, v) for v in t]), 0, x)) < 1e-12
        for n in DEGREES:
            for m in METHODS:
                v = measures(load, n, m)
                key = "%s_%d_%s_" % (load, n, m)
                r[key + "tip_err"] = tidy(100 * (v["tip"] / v["tipx"] - 1))
                r[key + "F0"] = v["F0"]
                r[key + "F0_err"] = tidy(100 * (v["F0"] / v["F0x"] - 1))
                r[key + "FL"] = v["FL"]
                r[key + "mx"] = tidy(100 * v["mx"])
        r[load + "_tipx"], r[load + "_F0x"] = u_exact(load, L), F_exact(load, 0.0)
    return r


if __name__ == "__main__":
    R = ref()
    if "--json" in sys.argv:
        print(json.dumps(R, indent=1))
    else:
        for load in LOADS:
            print("\n%s   exact u(L) = %.6e m, F(0) = %.4f kN" % (load, R[load + "_tipx"], R[load + "_F0x"]))
            print("  n  method   tip err %    F(0) kN    F0 err %    EA u'(L)    max err %")
            for n in DEGREES:
                for m in METHODS:
                    k = "%s_%d_%s_" % (load, n, m)
                    print("  %d  %-7s %11.6f  %9.4f  %10.6f  %9.4f  %11.7f" % (n, m, R[k + "tip_err"], R[k + "F0"], R[k + "F0_err"], R[k + "FL"], R[k + "mx"]))
        near = [(k, v) for k, v in R.items() if 0 < abs(v) < 1e-4 and not k.endswith("tipx")]
        print("\nvalues between round-off and 1e-4:", near)
