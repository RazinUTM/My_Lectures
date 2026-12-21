# SPDX-License-Identifier: MIT
"""Reference numbers of the Residual Explorer (bar-knob): the quadratic guess with one free constant.

u = a2 x + a3 x^2 with u(0) = 0 and EA u'(L) = P imposed, so EA a2 = P - 2 c L with c = EA a3 (kN/m), and
R(x) = 2 c + q(x). Each criterion is one equation for c. Independent of the Explorer's code: numpy only."""
import numpy as np

E, A, L, P, q0 = 200e6, 0.04, 5.0, 10.0, 2.0
EA = E * A
LOADS = {"uniform": lambda x: q0 + 0 * x, "triangular": lambda x: q0 * x / L,
         "parabolic": lambda x: q0 * (x / L) ** 2, "sine": lambda x: q0 * np.sin(np.pi * x / L)}
_gx, _gw = np.polynomial.legendre.leggauss(40)


def integ(f, a=0.0, b=L):
    x = 0.5 * (b - a) * _gx + 0.5 * (b + a)
    return 0.5 * (b - a) * float(np.dot(_gw, f(x)))


def ref():
    out = {"parabolic_xstar": L / np.sqrt(3.0)}
    for name, q in LOADS.items():
        Q = integ(q)                               # total load
        M1 = integ(lambda x: x * q(x))             # its first moment about x = 0
        F0x = P + Q                                # exact support force
        tipx = (P * L + M1) / EA                   # exact tip displacement: u(L) = (1/EA) int_0^L F dx
        phi = lambda x: x * x - 2 * L * x
        c = {"colloc": -float(q(np.array(L / 2))) / 2,            # R(L/2) = 0
             "area": -Q / (2 * L),                                # int R dx = 0 (also least squares)
             "gal": -integ(lambda x: phi(x) * q(x)) / (2 * integ(phi)),   # int phi R dx = 0
             "tip": -M1 / L ** 2}                                 # the c that makes u(L) exact
        out[f"{name}_F0x"], out[f"{name}_tipx"] = F0x, tipx
        for m, cv in c.items():
            out[f"{name}_{m}_c"] = cv
            out[f"{name}_{m}_F0"] = P - 2 * cv * L                # EA u'(0)
            out[f"{name}_{m}_tip"] = (P * L - cv * L * L) / EA    # u(L)
            out[f"{name}_{m}_sq"] = integ(lambda x: (2 * cv + q(x)) ** 2)
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:28s} {r[k]: .10g}")
    q = "parabolic"
    for m in ("colloc", "area", "gal", "tip"):
        print(f"{m:7s} c = {r[f'{q}_{m}_c']:+.4f}  F0 = {r[f'{q}_{m}_F0']:.2f} ({100 * (r[f'{q}_{m}_F0'] / r[f'{q}_F0x'] - 1):+.2f}%)"
              f"  tip {100 * (r[f'{q}_{m}_tip'] / r[f'{q}_tipx'] - 1):+.2f}%")
