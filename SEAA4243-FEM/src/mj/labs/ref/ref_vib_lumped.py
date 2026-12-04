# SPDX-License-Identifier: MIT
"""Reference numbers of the Lumped Mass Explorer (vib-lumped).

The fixed-free bar of Worked Example 5.1's material (EA = 8e6 kN, rho A = 3.04, L = 4 m) cut into ne equal linear
elements, with the mass matrix [M] = alpha [M consistent] + (1 - alpha) [M lumped]: alpha = 1 is the text's (5.23),
alpha = 0 puts half of each element's mass at its nodes. [K] and both [M] come from fe_vibration.bar_vibration, the
eigenproblem from fe_vibration.solve_eigen, the exact frequencies from exact_bar. Modes are mass-normalised with the
free end positive. Independent of the Explorer's code."""
import math
import numpy as np
from fe_vibration import bar_vibration, solve_eigen, exact_bar

E, A, RHO, L = 200e6, 0.04, 76.0, 4.0
NES, ALPHAS = [1, 2, 4, 8, 16, 32], [0.0, 0.5, 1.0]


def solve(ne, alpha):
    c, l = bar_vibration(ne, E * A, RHO * A, L), bar_vibration(ne, E * A, RHO * A, L, lumped=True)
    Mr = alpha * c["Mr"] + (1 - alpha) * l["Mr"]
    lam, d = solve_eigen(c["Kr"], Mr)
    d = d * np.sign(d[-1, :])                              # free end positive
    return np.sqrt(lam), d, c["Kr"], Mr


def within(ne, alpha, tol):
    om, ex = solve(ne, alpha)[0], exact_bar(("fixed", "free"), E, RHO, L, ne)
    err = np.abs(om / ex - 1)
    n = 0
    while n < ne and err[n] <= tol: n += 1                 # modes 1 ... n are all within tol
    return n


def ref():
    out = {}
    ex = exact_bar(("fixed", "free"), E, RHO, L, 32)
    for k in range(3): out[f"exact_{k + 1}"] = ex[k]
    for ne in NES:
        for al in ALPHAS:
            om = solve(ne, al)[0]
            for k in range(min(3, ne)): out[f"om_ne{ne}_a{al:g}_{k + 1}"] = om[k]
            out[f"top_ne{ne}_a{al:g}"] = om[-1] / ex[ne - 1] - 1          # relative error of the highest mode
    out["om_ne4_a0.25_1"] = solve(4, 0.25)[0][0]
    for al in ALPHAS:                                                      # observed order of mode 1 between 8 and 16 elements
        e8, e16 = abs(solve(8, al)[0][0] / ex[0] - 1), abs(solve(16, al)[0][0] / ex[0] - 1)
        out[f"order_a{al:g}"] = math.log2(e8 / e16)      # (the average's error with 32 elements, 1e-8, is too near round-off to compare)
        for tol, tag in ((0.05, "5"), (0.01, "1")): out[f"within{tag}_ne16_a{al:g}"] = within(16, al, tol)
    for al in (0.0, 1.0):                                                  # orthogonality, three elements
        om, d, Kr, Mr = solve(3, al)
        for i in range(3):
            for j in range(i, 3):
                tag = f"ne3_a{al:g}_{i + 1}{j + 1}"
                out["dot_" + tag], out["M_" + tag] = d[:, i] @ d[:, j], d[:, i] @ Mr @ d[:, j]
                kij = d[:, i] @ Kr @ d[:, j]                                # = lambda_i when i = j; else relative to the diagonal
                if i == j: out["K_" + tag] = kij
                else: out["Kn_" + tag] = kij / math.sqrt((d[:, i] @ Kr @ d[:, i]) * (d[:, j] @ Kr @ d[:, j]))
        u0 = np.arange(1, 4) / 3.0                                         # the straight line x/L in the modes: a_k = phi_k^T [M] u0
        for k in range(3): out[f"part_ne3_a{al:g}_{k + 1}"] = d[:, k] @ Mr @ u0
    return out


if __name__ == "__main__":
    r = ref()
    ex = [r[f"exact_{k}"] for k in (1, 2, 3)]
    for k in sorted(r):
        if k.startswith(("order", "within", "top", "dot", "M_", "K_", "Kn_", "part")): print(f"{k:24s} {r[k]: .8g}")
    for mode in (1, 2):
        print(f"mode {mode}: error % of omega")
        for ne in NES:
            if ne < mode: continue
            print(f"  ne {ne:2d}: " + "  ".join(f"a={al:g}: {100 * (r[f'om_ne{ne}_a{al:g}_{mode}'] / ex[mode - 1] - 1):+.5f}" for al in ALPHAS))
