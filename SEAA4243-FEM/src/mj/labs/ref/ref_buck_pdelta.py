# SPDX-License-Identifier: MIT
"""Reference numbers of the P–Δ Explorer (buck-pdelta): a rigid column on a rotational spring, one dof.

Rigid bar of length L, pinned at its base on a rotational spring k (kN m/rad), with an axial compression P and a
side load H at the top. Small angles; moments about the base on the DEFLECTED bar:  k theta = H L + P L theta,
so (k - P L) theta = H L, the one-dof form of ([K] - P[KG]){D} = {R}; P_cr = k / L. By hand increments the tip
deflection is D0 = H L^2 / k, then D_n = (P/P_cr) D_(n-1): a geometric series with sum D0 / (1 - P/P_cr).
Data chosen for round numbers: L = 4 m (the column of Worked Example 5.2), k = 4000 kN m/rad, so P_cr = 1000 kN;
H = 10 kN. Independent of the Explorer's code: numpy only."""
import numpy as np

L, k, H = 4.0, 4000.0, 10.0
Pcr = k / L
D0 = H * L ** 2 / k                      # first-order tip deflection (m)


def terms_for(r, tol=0.01):
    """Smallest number of terms N (the first-order term counts as 1) whose sum is within tol of the limit: r^N <= tol."""
    return int(np.ceil(np.log(tol) / np.log(r) - 1e-12))


def ref():
    out = {"Pcr": Pcr, "D0": D0, "keff_075": k - 0.75 * Pcr * L, "amp_075": 1 / (1 - 0.75),
           "hold_050": (k - 0.5 * Pcr * L) * 0.1 / L,      # moment that holds a tip offset of 0.1 m at P = 0.5 Pcr, H = 0 (kN m)
           "hold_100": (k - 1.0 * Pcr * L) * 0.1 / L,      # the same at P = Pcr: zero
           "hold_110": (k - 1.1 * Pcr * L) * 0.1 / L}      # above Pcr: negative, the bar runs away
    for tag, r in (("050", 0.5), ("075", 0.75), ("080", 0.8), ("090", 0.9)):
        out[f"limit_{tag}"] = D0 / (1 - r)                 # the sum of the series = the direct solution H L^2 / (k - P L)
        out[f"direct_{tag}"] = H * L ** 2 / (k - r * Pcr * L)
        out[f"terms_{tag}"] = terms_for(r)
    for n in range(6):                                     # r = 0.5: the increments and the running sum
        out[f"inc_050_{n}"] = D0 * 0.5 ** n
        out[f"sum_050_{n}"] = D0 * (1 - 0.5 ** (n + 1)) / 0.5
    for n in range(4):                                     # r = 1 and r = 1.1: the increments do not shrink
        out[f"inc_100_{n}"] = D0 * 1.0 ** n
        out[f"inc_110_{n}"] = D0 * 1.1 ** n
    return out


if __name__ == "__main__":
    r = ref()
    for kk in sorted(r): print(f"{kk:14s} {r[kk]: .10g}")
