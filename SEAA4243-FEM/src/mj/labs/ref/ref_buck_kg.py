# SPDX-License-Identifier: MIT
"""Reference numbers of the Stress Stiffness Explorer (buck-kg).

1. Shortening. A column bent into w(x) has its ends closer by Delta = 1/2 int (w')^2 dx (second order in w); the axial
   compression P does the work P Delta, and bending stores U = 1/2 int EI (w'')^2 dx. For w = a sin(pi x/L):
   Delta = a^2 pi^2 / (4L), U = EI a^2 pi^4 / (4 L^3), and P Delta = U at P = pi^2 EI / L^2 for every a.
2. [kG]. kG_ij = int N_i' N_j' dx (5.78), (5.82), from code/fe_buckling.py, and the same by 1, 2 and 3 Gauss points
   (the integrand is a quartic: 3 points are exact); [k] (5.77) by 1 and 2 points (a quadratic: 2 are exact).
3. Rayleigh quotient R = int EI (w'')^2 dx / int (w')^2 dx of a trial shape on the pinned-pinned column of Worked
   Example 5.2 (L = 4 m, EI = 200e6 x 0.2^4/12): the polynomial family w = s(1-s) + c s^2 (1-s)^2, s = x/L (c = 0 the
   parabola, c = 1 the deflection of a uniformly loaded beam), and the family sin(pi s) + a2 sin(2 pi s) + a3 sin(3 pi s).
Numbers by numpy polynomials and Gauss quadrature, independent of the Explorer's code."""
import numpy as np
from numpy.polynomial import polynomial as Pn

import fe_buckling as fb

E, I, L, Le = 200e6, 0.2 ** 4 / 12, 4.0, 2.0
EI = E * I
Pcr = np.pi ** 2 * EI / L ** 2
_gx, _gw = np.polynomial.legendre.leggauss(40)


def integ(f, a, b):
    x = 0.5 * (b - a) * _gx + 0.5 * (b + a)
    return 0.5 * (b - a) * float(np.dot(_gw, f(x)))


def poly_parts(c):
    """Numerator int_0^1 (w_ss)^2 ds and denominator int_0^1 (w_s)^2 ds of the polynomial trial, in s = x/L."""
    w = Pn.polyadd([0, 1, -1], c * np.array(Pn.polypow([0, 1, -1], 2)))
    w1, w2 = Pn.polyder(w), Pn.polyder(w, 2)
    def I01(p): q = Pn.polyint(p); return Pn.polyval(1.0, q) - Pn.polyval(0.0, q)
    return I01(Pn.polymul(w2, w2)), I01(Pn.polymul(w1, w1))


def R_poly(c):
    n, d = poly_parts(c)
    return EI / L ** 2 * n / d


def c_best():
    """Rayleigh-Ritz on the two functions s(1-s) and s^2(1-s)^2: the lowest root and its c."""
    f = [np.array([0, 1, -1.0]), np.array(Pn.polypow([0, 1, -1.0], 2))]
    def I01(p): q = Pn.polyint(p); return Pn.polyval(1.0, q) - Pn.polyval(0.0, q)
    A = np.array([[I01(Pn.polymul(Pn.polyder(a, 2), Pn.polyder(b, 2))) for b in f] for a in f])
    B = np.array([[I01(Pn.polymul(Pn.polyder(a), Pn.polyder(b))) for b in f] for a in f])
    lam, V = np.linalg.eig(np.linalg.solve(B, A))
    j = int(np.argmin(lam.real)); v = V[:, j].real
    return v[1] / v[0], EI / L ** 2 * lam[j].real


def R_sine(a2, a3):
    w1 = lambda x: np.pi / L * (np.cos(np.pi * x / L) + 2 * a2 * np.cos(2 * np.pi * x / L) + 3 * a3 * np.cos(3 * np.pi * x / L))
    w2 = lambda x: -(np.pi / L) ** 2 * (np.sin(np.pi * x / L) + 4 * a2 * np.sin(2 * np.pi * x / L) + 9 * a3 * np.sin(3 * np.pi * x / L))
    return EI * integ(lambda x: w2(x) ** 2, 0, L) / integ(lambda x: w1(x) ** 2, 0, L)


def ref():
    out = {"EI": EI, "Pcr": Pcr}
    for tag, a in (("a10", 0.10), ("a20", 0.20)):
        out[f"short_{tag}"] = integ(lambda x: 0.5 * (a * np.pi / L * np.cos(np.pi * x / L)) ** 2, 0, L)
        out[f"U_{tag}"] = integ(lambda x: 0.5 * EI * (a * (np.pi / L) ** 2 * np.sin(np.pi * x / L)) ** 2, 0, L)
        out[f"Pbal_{tag}"] = out[f"U_{tag}"] / out[f"short_{tag}"]         # the P at which P Delta = U
    kg, k = fb.kG_beam(Le), fb.k_beam(EI, Le)
    for i in range(4):
        for j in range(i, 4):
            out[f"kg_{i + 1}{j + 1}"] = kg[i, j]
            out[f"k_{i + 1}{j + 1}"] = k[i, j]
            for n in (1, 2, 3): out[f"kg_g{n}_{i + 1}{j + 1}"] = fb.kG_integrated(Le, n)[i, j]
            for n in (1, 2): out[f"k_g{n}_{i + 1}{j + 1}"] = fb.k_integrated(EI, Le, n)[i, j]
    for tag, c in (("c000", 0.0), ("c050", 0.5), ("c100", 1.0), ("c150", 1.5), ("c200", 2.0)):
        out[f"R_poly_{tag}"] = R_poly(c)
    cb, Rb = c_best()
    out["c_best"], out["R_poly_best"] = cb, Rb
    for tag, a2, a3 in (("00_00", 0.0, 0.0), ("20_00", 0.2, 0.0), ("00_20", 0.0, 0.2), ("30_10", 0.3, 0.1), ("50_00", 0.5, 0.0)):
        out[f"R_sine_{tag}"] = R_sine(a2, a3)
    out["P1_fe2"] = fb.buckling(2, EI, L)["P"][0]                          # two Hermite elements, (5.89)
    out["P1_fe4"] = fb.buckling(4, EI, L)["P"][0]
    return out


if __name__ == "__main__":
    r = ref()
    for kk in sorted(r): print(f"{kk:14s} {r[kk]: .10g}")
    print("ratios to Pcr:", {kk: round(r[kk] / Pcr, 6) for kk in r if kk.startswith(("R_", "P1_"))})
