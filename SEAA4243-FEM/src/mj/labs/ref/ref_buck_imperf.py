# SPDX-License-Identifier: MIT
"""Reference numbers of the Imperfection Explorer (buck-imperf): the column of Worked Example 5.2, made real.

Pinned-pinned column, L = 4 m, 0.2 m square (A = 0.04 m2, I = 0.2^4/12 m4), E = 200e6 kN/m2: P_cr = pi^2 EI/L^2.
1. Initial bow w0 = a0 sin(pi x/L): under P the midspan deflection is a0 / (1 - P/P_cr); the part added by the load is
   delta = a0 r/(1 - r), r = P/P_cr. A part a3 sin(3 pi x/L) grows with P/(9 P_cr) and subtracts at midspan.
2. Southwell plot: delta/P against delta is the straight line delta/P = delta/P_cr + a0/P_cr; a least-squares line
   through readings at P = 0.1, 0.2, ... P_cr gives P_cr = 1/slope and a0 = intercept/slope.
3. First yield (Perry-Robertson): the largest stress P/A + P a c/I with a = a0/(1 - P/P_E), c = h/2, reaches the yield
   stress sigma_y (taken as 275 MPa = 275e3 kN/m2) at
       sigma = 1/2 [sigma_y + (1 + eta) sigma_E] - sqrt(1/4 [sigma_y + (1 + eta) sigma_E]^2 - sigma_y sigma_E),
   eta = a0 c / r_g^2, r_g^2 = I/A, sigma_E = P_E/A.
4. Stepped column: the middle half (or the two end quarters) has beta EI. Hermite elements of code/fe_buckling.py
   ([k] (5.77), [kG] (5.82)) with EI element by element, and the exact load from the two-segment solution
   k2 sin(k1 a) sin(k2 b) = k1 cos(k1 a) cos(k2 b), k_i^2 = P/EI_i, a = end segment, b = half the middle segment.
numpy only, independent of the Explorer's code."""
import math

import numpy as np

import fe_buckling as fb

E, h, L0 = 200e6, 0.2, 4.0
A, I = h * h, h ** 4 / 12
EI = E * I
SY = 275e3                                # yield stress, kN/m2 (275 MPa, as the exercise of the part page)
RMAX = (0.3, 0.6, 0.9)


def euler(L): return math.pi ** 2 * EI / L ** 2


def delta(r, a1, a3=0.0):
    """Midspan deflection added by the load, r = P/P_cr."""
    return a1 * r / (1 - r) - a3 * (r / 9) / (1 - r / 9)


def southwell(rmax, a1, a3=0.0, L=L0):
    """Least-squares line through (delta, delta/P) at r = 0.1, 0.2, ..., rmax: (P_cr estimate, a0 estimate)."""
    rs = np.arange(1, int(round(rmax * 10)) + 1) / 10
    x = np.array([delta(r, a1, a3) for r in rs]); y = x / (rs * euler(L))
    slope, icpt = np.polyfit(x, y, 1)
    return 1 / slope, icpt / slope


def perry(L, a0):
    """First-yield load of the bowed column (kN)."""
    sE = euler(L) / A
    eta = a0 * (h / 2) / (I / A)
    m = 0.5 * (SY + (1 + eta) * sE)
    return A * (m - math.sqrt(m * m - SY * sE))


def stress_max(P, L, a0):
    return P / A + P * (a0 / (1 - P / euler(L))) * (h / 2) / I


def stepped_fe(ne, beta, where="middle", L=L0):
    """P1 of the stepped column with ne equal Hermite elements (ne a multiple of 4)."""
    Le = L / ne
    n = 2 * (ne + 1)
    K, KG = np.zeros((n, n)), np.zeros((n, n))
    for e in range(ne):
        xm = (e + 0.5) * Le
        mid = L / 4 < xm < 3 * L / 4
        f = beta if (mid if where == "middle" else not mid) else 1.0
        d = slice(2 * e, 2 * e + 4)
        K[d, d] += fb.k_beam(f * EI, Le); KG[d, d] += fb.kG_beam(Le)
    free = fb.free_dofs(ne, ("pinned", "pinned"))
    return fb.solve_eigen(K[np.ix_(free, free)], KG[np.ix_(free, free)])[0][0]


def stepped_exact(beta, where="middle", L=L0):
    EI1, EI2 = (EI, beta * EI) if where == "middle" else (beta * EI, EI)      # end segments, middle segment
    a = b = L / 4
    def g(P):
        k1, k2 = math.sqrt(P / EI1), math.sqrt(P / EI2)
        return k2 * math.sin(k1 * a) * math.sin(k2 * b) - k1 * math.cos(k1 * a) * math.cos(k2 * b)
    lo, hi = euler(L) * min(1.0, beta) * 0.999999, euler(L) * max(1.0, beta) * 1.000001
    assert g(lo) * g(hi) <= 0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(lo) * g(mid) <= 0: hi = mid
        else: lo = mid
    return 0.5 * (lo + hi)


def ref():
    Pcr = euler(L0)
    out = {"EI": EI, "Pcr": Pcr, "Py": SY * A, "L_trans": math.pi * math.sqrt(EI / (SY * A))}   # L at which P_E = P_y
    a0 = L0 / 1000
    for tag, r in (("050", 0.5), ("080", 0.8), ("090", 0.9)):
        out[f"total_{tag}"] = a0 / (1 - r)
        out[f"delta_{tag}"] = delta(r, a0)
    for rm in RMAX:
        t = f"{int(rm * 100):03d}"
        out[f"sw1_P_{t}"], out[f"sw1_a_{t}"] = southwell(rm, a0)                  # first mode only: exact for any range
        out[f"sw3_P_{t}"], out[f"sw3_a_{t}"] = southwell(rm, a0, a0 / 2)          # with a third-mode part a3 = a0/2
    for Lc in (2.0, 4.0, 8.0, 12.0):
        t = f"L{int(Lc):02d}"
        Pf = perry(Lc, Lc / 1000)
        out[f"PE_{t}"], out[f"Pf_{t}"] = euler(Lc), Pf
        out[f"smax_{t}"] = stress_max(Pf, Lc, Lc / 1000)                        # = sigma_y, a check of the formula
    out["Pf_L04_250"] = perry(4.0, 4.0 / 250)
    out["Pf_L04_500"] = perry(4.0, 4.0 / 500)
    for where in ("middle", "ends"):
        for beta in (2.0, 4.0):
            t = f"{where}_b{int(beta)}"
            out[f"step_{t}_exact"] = stepped_exact(beta, where)
            for ne in (4, 8, 16): out[f"step_{t}_ne{ne}"] = stepped_fe(ne, beta, where)
    out["step_uniform_ne4"] = stepped_fe(4, 1.0)
    return out


if __name__ == "__main__":
    r = ref()
    for kk in sorted(r): print(f"{kk:22s} {r[kk]: .10g}")
    Pcr = r["Pcr"]
    print({kk: round(r[kk] / Pcr, 5) for kk in r if kk.startswith(("step_", "sw", "Pf_", "Py"))})
