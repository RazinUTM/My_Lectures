# SPDX-License-Identifier: MIT
"""Reference numbers of the Deep Beam Explorer (beam-deep): three questions beyond the text's beam element.

Section 0.2 m x 0.2 m, E = 200e6 kN/m2 (the text's beam, with I = 0.2^4/12 unrounded), nu = 0.3, shear factor
k_s = 5/6. Conventions of code/fe_beam.py: loads and w up, M = EI w'' sagging positive, V = dM/dx.

1. recover  Cantilever L = 4 m of Worked Example 3.1 (q = -2 kN/m, P = -5 kN), and the same with a triangular
            load q0 x/L, q0 = -2: the error of EI w_h'' at the element ends and at the two Gauss points of each
            element, of EI w_h''' at the ends and at the mid-points, on 1, 2, 4 and 8 elements (fe_beam.beam_fem).
2. shear    Timoshenko cantilever: tip deflection = bending part + shear part, for L/h from 20 to 1.
3. lock     Two-node shear-flexible element with linear w and theta: full (2-point) and reduced (1-point)
            integration of the shear term; tip deflection of the cantilever under P, against the exact one."""
import numpy as np
from fe_beam import beam_fem, fe_field

E, NU, KS, B_, H = 200e6, 0.3, 5.0 / 6.0, 0.2, 0.2
G = E / (2 * (1 + NU))
A, I = B_ * H, B_ * H ** 3 / 12
EI, GA = E * I, KS * G * A
L0, Q, P = 4.0, -2.0, -5.0
NES = (1, 2, 4, 8)
RATIOS = (20, 10, 5, 3, 2, 1)
NE3 = (1, 2, 4, 8, 16, 32, 64)
G2 = 1 / np.sqrt(3.0)


# ---- 1. exact M and V of the cantilever (free at x = L): V(L) = -P, M(L) = 0, dV/dx = q, dM/dx = V ----
def exact_MV(load, x):
    x = np.asarray(x, float)
    if load == "we":
        return P * (L0 - x) + Q * (L0 - x) ** 2 / 2, -P - Q * (L0 - x)
    return P * (L0 - x) + Q / (2 * L0) * (L0 ** 2 * (L0 - x) - (L0 ** 3 - x ** 3) / 3), -P - Q * (L0 ** 2 - x ** 2) / (2 * L0)


def fem(load, ne):
    xn = np.linspace(0, L0, ne + 1)
    if load == "we":
        return beam_fem(xn, EI, {1: "fixed"}, udl=Q, point_loads=[(L0, P)])
    return beam_fem(xn, EI, {1: "fixed"}, qfun=lambda x: Q * x / L0, point_loads=[(L0, P)])


def errors(load, ne):
    res = fem(load, ne); xn = res["x"]; Le = L0 / ne; eps = 1e-9 * Le
    ends = np.concatenate([xn[:-1] + eps, xn[1:] - eps])
    gp = np.concatenate([xn[:-1] + Le * (1 - G2) / 2, xn[:-1] + Le * (1 + G2) / 2])
    mid = xn[:-1] + Le / 2
    def err(xs, k): return float(np.max(np.abs(fe_field(res, xs)[k] - exact_MV(load, xs)[0 if k == "M" else 1])))
    f0 = fe_field(res, [eps])
    return {"eM_end": err(ends, "M"), "eM_gauss": err(gp, "M"), "eV_end": err(ends, "V"), "eV_mid": err(mid, "V"),
            "Mh_wall": float(f0["M"][0]), "Vh_wall": float(f0["V"][0]), "b2_wall": float(res["b"][0][1]), "b1_wall": float(res["b"][0][0])}


# ---- 2. Timoshenko cantilever, section fixed, L = r h ----
def timo(r, load):
    L = r * H
    if load == "P":
        return P * L ** 3 / (3 * EI), P * L / GA
    return Q * L ** 4 / (8 * EI), Q * L ** 2 / (2 * GA)


# ---- 3. the linear shear-flexible element: dofs (w1, theta1, w2, theta2), shear strain w' - theta ----
def k_lin(Le, reduced):
    a, b = (Le / 4, Le / 4) if reduced else (Le / 3, Le / 6)          # int N1 N1, int N1 N2: 1 point or exact
    kb = EI / Le * np.array([[0, 0, 0, 0], [0, 1, 0, -1], [0, 0, 0, 0], [0, -1, 0, 1.0]])
    ks = GA * np.array([[1 / Le, 0.5, -1 / Le, 0.5], [0.5, a, -0.5, b], [-1 / Le, -0.5, 1 / Le, -0.5], [0.5, b, -0.5, a]])
    return kb + ks


def tip_lin(r, ne, reduced):
    L = r * H; Le = L / ne; n = 2 * (ne + 1)
    K = np.zeros((n, n)); R = np.zeros(n); R[n - 2] = P
    for e in range(ne):
        d = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]; K[np.ix_(d, d)] += k_lin(Le, reduced)
    D = np.linalg.solve(K[2:, 2:], R[2:])
    return float(D[-2])


def ref():
    out = {"EI": EI, "GA": GA}
    for load in ("we", "tri"):
        out[f"{load}_M_wall"], out[f"{load}_V_wall"] = (float(v) for v in exact_MV(load, 0.0))
        for ne in NES:
            e = errors(load, ne)
            for key in ("eM_end", "eV_end", "Mh_wall", "Vh_wall", "b2_wall", "b1_wall"): out[f"{load}_ne{ne}_{key}"] = e[key]
            if load == "tri": out[f"tri_ne{ne}_eM_gauss"], out[f"tri_ne{ne}_eV_mid"] = e["eM_gauss"], e["eV_mid"]
    for load in ("P", "q"):
        for r in RATIOS:
            wb, ws = timo(r, load)
            out[f"{load}_r{r}_wb"], out[f"{load}_r{r}_ws"], out[f"{load}_r{r}_share"] = wb, ws, ws / wb
        c = (3.0 if load == "P" else 4.0) * EI / (GA * H ** 2)       # shear part / bending part = c (h/L)^2
        out[f"{load}_r_10pct"] = float(np.sqrt(c / 0.10))
    for r in (20, 10, 5, 2):
        wb, ws = timo(r, "P")
        out[f"lock_r{r}_exact"] = wb + ws
        for ne in NE3:
            out[f"lock_r{r}_ne{ne}_full"] = tip_lin(r, ne, False) / (wb + ws)
            out[f"lock_r{r}_ne{ne}_red"] = tip_lin(r, ne, True) / (wb + ws)
    return out


if __name__ == "__main__":
    r = ref()
    for load in ("we", "tri"):
        print(f"\n{load}: exact M(0) = {r[load + '_M_wall']:.4f}, V(0) = {r[load + '_V_wall']:.4f}")
        print("  ne   Mh(0)     b2(0)    eM_end     eM_gauss    eV_end     eV_mid")
        for ne in NES:
            e = errors(load, ne)
            print(f"  {ne:2d} {e['Mh_wall']:9.4f} {e['b2_wall']:8.4f} {e['eM_end']:10.3e} {e['eM_gauss']:10.3e} {e['eV_end']:10.3e} {e['eV_mid']:10.3e}")
    print("\nshear part / bending part of the tip deflection")
    for r_ in RATIOS: print(f"  L/h = {r_:2d}:  P {100 * r['P_r%d_share' % r_]:7.3f}%   q {100 * r['q_r%d_share' % r_]:7.3f}%")
    print(f"  10% at L/h = {r['P_r_10pct']:.3f} (P), {r['q_r_10pct']:.3f} (q)")
    print("\nlinear shear-flexible element, tip deflection / exact:  full | reduced")
    for r_ in (20, 10, 5, 2):
        print(f"  L/h = {r_:2d}: " + "  ".join(f"ne={ne}: {r['lock_r%d_ne%d_full' % (r_, ne)]:.4f} | {r['lock_r%d_ne%d_red' % (r_, ne)]:.4f}" for ne in NE3))
    # closed forms: reduced = (ws + wb (1 - 1/(4 n^2))) / (ws + wb)
    wb, ws = timo(20, "P"); print("  check, reduced ne=2, L/h=20:", (ws + wb * (1 - 1 / 16)) / (ws + wb))
    print(len(r), "numbers")
