# SPDX-License-Identifier: MIT
"""Reference numbers of the Hermite Explorer (beam-hermite).

1. The cubic w = a1 + a2 x + a3 x^2 + a4 x^3 and the four conditions w(0), w'(0), w(L), w'(L): solving
   [A]{a} = {e_i} gives the coefficients of N_i (3.19); checked against fe_beam.shape_coeffs.
2. k_ij = int EI N_i'' N_j'' dx (3.38), exactly (3.43) and by 1, 2 and 3 Gauss points.
3. q_i = int q N_i dx (3.35) for a uniform load, a triangular load q0 x/L and a point load, exactly and by Gauss points.
EI = 200e6 x 1.333e-4 kN m2, q = q0 = -2 kN/m (down), P = -5 kN (down); L = 1, 2 and 4 m."""
import numpy as np
from fe_beam import k_beam, k_beam_integrated, q_function, q_point, q_uniform, shape, shape_coeffs

E, I = 200e6, 1.333e-4
EI = E * I
Q, P = -2.0, -5.0
LS = (1, 2, 4)


def coeffs(L):
    A = np.array([[1.0, 0, 0, 0], [0, 1.0, 0, 0], [1.0, L, L ** 2, L ** 3], [0, 1.0, 2 * L, 3 * L ** 2]])
    return np.linalg.solve(A, np.eye(4)).T          # row i: a1..a4 of N_(i+1)


def q_gauss(qfun, L, n):
    t, w = np.polynomial.legendre.leggauss(n)
    xs = 0.5 * L * (t + 1)
    return 0.5 * L * shape(L, xs) @ (w * qfun(xs))


def ref():
    out = {"EI": EI}
    for L in LS:
        C = coeffs(L); assert np.allclose(C, shape_coeffs(L))
        k = k_beam(EI, L)
        tri = lambda x, L=L: Q * x / L
        uni = lambda x: Q + 0 * x
        qu, qt = q_uniform(Q, L), q_function(tri, 0.0, L)
        qm, qq = q_point(P, L / 2, L), q_point(P, L / 4, L)
        for i in range(4):
            for j in range(4):
                out[f"L{L}_N{i + 1}_a{j + 1}"] = C[i, j]
                out[f"L{L}_k{i + 1}{j + 1}"] = k[i, j]
                for n in (1, 2, 3): out[f"L{L}_g{n}_k{i + 1}{j + 1}"] = k_beam_integrated(EI, L, n)[i, j]
            out[f"L{L}_qu{i + 1}"], out[f"L{L}_qt{i + 1}"], out[f"L{L}_qm{i + 1}"], out[f"L{L}_qq{i + 1}"] = qu[i], qt[i], qm[i], qq[i]
            for n in (1, 2, 3):
                out[f"L{L}_g{n}_qu{i + 1}"] = q_gauss(uni, L, n)[i]
                out[f"L{L}_g{n}_qt{i + 1}"] = q_gauss(tri, L, n)[i]
    return {key: (0.0 if abs(v) < 1e-9 else float(v)) for key, v in out.items()}


if __name__ == "__main__":
    np.set_printoptions(linewidth=140, precision=5, suppress=True)
    L = 2
    print("coefficients of N1..N4, L = 2:\n", coeffs(L))
    for n in (1, 2, 3): print(f"[k] with {n} Gauss point(s):\n", k_beam_integrated(EI, L, n), " eig:", np.linalg.eigvalsh(k_beam_integrated(EI, L, n)))
    print("uniform:", q_uniform(Q, L), " triangular:", q_function(lambda x: Q * x / L, 0.0, L), " point L/2:", q_point(P, L / 2, L), " point L/4:", q_point(P, L / 4, L))
    for n in (1, 2, 3): print(n, "pts  uniform", q_gauss(lambda x: Q + 0 * x, L, n), " triangular", q_gauss(lambda x: Q * x / L, L, n))
    print(len(ref()), "numbers")
