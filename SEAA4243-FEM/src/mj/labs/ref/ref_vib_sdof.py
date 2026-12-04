# SPDX-License-Identifier: MIT
"""Reference numbers of the Oscillator Explorer (vib-sdof): one mass on a bar, then two.

One mass m on a massless bar of stiffness k = EA/L: m u_tt + k u = 0, released from rest at u0:
u = u0 cos(omega t), omega = sqrt(k/m), T = 2 pi / omega; strain energy k u^2 / 2, kinetic energy m v^2 / 2.
Two equal masses on two equal bars (wall - k - m - k - m): [K] = k [[2, -1], [-1, 1]], [M] = m [I];
([K] - lambda [M]){d} = 0 solved with fe_vibration.solve_eigen (the course's own eigen-solver), the modes scaled
so that the end mass is 1, and a release from rest written as the sum of the two modes.
Units: kN, m, t (1 t = 1 kN s2/m), so omega is in rad/s. Independent of the Explorer's code."""
import math
import numpy as np
from fe_vibration import k_bar, solve_eigen

KS, MS = [10, 20, 40, 80, 160], [0.25, 0.5, 1, 2, 4]


def two(k, m):
    ke = k_bar(k, 1.0)                                   # EA/L = k
    K = np.zeros((3, 3)); K[0:2, 0:2] += ke; K[1:3, 1:3] += ke
    Kr, Mr = K[1:, 1:], m * np.eye(2)
    lam, d = solve_eigen(Kr, Mr)
    phi = d / d[1, :]                                    # end mass = 1
    return Kr, Mr, lam, phi


def release(k, m, u0, t):
    Kr, Mr, lam, phi = two(k, m)
    a = np.array([phi[:, j] @ Mr @ u0 / (phi[:, j] @ Mr @ phi[:, j]) for j in range(2)])
    u = sum(a[j] * phi[:, j] * math.cos(math.sqrt(lam[j]) * t) for j in range(2))
    return a, u


def ref():
    out = {}
    for k in KS:
        for m in MS:
            out[f"T_k{k:g}_m{m:g}"] = 2 * math.pi * math.sqrt(m / k)
    k, m, u0, t = 40.0, 1.0, 0.03, 0.3
    om = math.sqrt(k / m)
    u, v = u0 * math.cos(om * t), -u0 * om * math.sin(om * t)
    out.update(one_omega=om, one_f=om / (2 * math.pi), e_u=u, e_v=v, e_strain=0.5 * k * u * u, e_kin=0.5 * m * v * v,
               e_total=0.5 * k * u0 * u0)
    Kr, Mr, lam, phi = two(k, m)
    out.update(two_om1=math.sqrt(lam[0]), two_om2=math.sqrt(lam[1]), two_T1=2 * math.pi / math.sqrt(lam[0]),
               two_T2=2 * math.pi / math.sqrt(lam[1]), two_p1=phi[0, 0], two_p2=phi[0, 1])
    a, uu = release(k, m, np.array([0.0, 0.03]), 1.0)     # only the end mass pulled
    out.update(two_a1=a[0], two_a2=a[1], two_u1_t1=uu[0], two_u2_t1=uu[1])
    a, uu = release(k, m, 0.03 * phi[:, 0], 1.0)          # released in the shape of mode 1
    out.update(two_m1_a2=a[1], two_m1_u2_t1=uu[1])
    out["two_om1_k160_m0.25"] = math.sqrt(two(160.0, 0.25)[2][0])
    return out


if __name__ == "__main__":
    r = ref()
    for k in sorted(r): print(f"{k:22s} {r[k]: .10g}")
