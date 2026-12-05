# SPDX-License-Identifier: MIT
"""Reference numbers of the Why-Exact Explorer (labs/bar-exact.html): every number in its "Check answer" texts.
The text's bar: EA = 8e6 kN, L = 5 m, P = 10 kN, q0 = 2 kN/m.  python3 ref_bar_exact.py prints them.

Tab 1  the error at a point x_p, directly and by  e(x_p) = int EA (u - u_h)' (G - G_I)' dx  (Green's function).
Tab 2  the error of the element force EA du_h/dx at the element ends and at the Gauss points, with observed orders.
Tab 3  a tapered bar A(x) = A0 (1 - beta x / L): nodal error of three elements, with observed orders.
Constant-EA finite elements come from code/fe_bar.py; the tapered bar is solved here with numpy."""
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
import fe_bar  # noqa: E402

E, A0, L, P, q0 = 200e6, 0.04, 5.0, 10.0, 2.0
EA = E * A0
GX, GW = np.polynomial.legendre.leggauss(12)


def integ(f, a, b, n=8):
    """Composite 12-point Gauss quadrature of f on [a, b]."""
    h, tot = (b - a) / n, 0.0
    for k in range(n):
        x0, x1 = a + k * h, a + (k + 1) * h
        tot += 0.5 * (x1 - x0) * float(np.sum(GW * f(0.5 * (x1 - x0) * GX + 0.5 * (x1 + x0))))
    return tot


def order(e1, e2):
    """Observed order when the number of elements doubles."""
    return math.log(e1 / e2) / math.log(2.0)


# ---- Tab 1: the error at a point, and the Green's function -------------------------------------------------
def point_error(load, ne, xp):
    """(direct, by the integral, max |EA (G - G_I)|) for linear elements."""
    bar = fe_bar.Bar(load=load); res = fe_bar.fem(bar, ne, 1); Le = L / ne
    direct = float(bar.u(xp) - fe_bar.fem_u(bar, res, [xp])[0])
    e = min(int(xp // Le + 1e-12), ne - 1); x1, x2 = e * Le, (e + 1) * Le
    th = (xp - x1) / Le                                   # slope of EA G_I inside the element; EA G' is 1 before x_p, 0 after
    Fh = float(fe_bar.fem_F(bar, res, [0.5 * (x1 + x2)])[0])
    dF = lambda x: bar.force(x) - Fh                      # EA (u - u_h)'
    integral = (integ(dF, x1, xp) * (1 - th) + integ(dF, xp, x2) * (-th)) / EA
    return direct, integral, (xp - x1) * (1 - th)          # the largest gap of EA G to its interpolant is at x_p


# ---- Tab 2: the element force at the ends and at the Gauss points ------------------------------------------
def force_errors(load, ne, o):
    """(largest |EA du_h/dx - F| at the element ends, the same at the Gauss points) in kN."""
    bar = fe_bar.Bar(load=load); res = fe_bar.fem(bar, ne, o); Le = L / ne
    gp = [0.5] if o == 1 else [0.5 - 0.5 / math.sqrt(3), 0.5 + 0.5 / math.sqrt(3)]
    dN = fe_bar.dshape_linear if o == 1 else fe_bar.dshape_quadratic
    end = gau = 0.0
    for e in range(ne):
        Ue = res["U"][res["conn"][e]]
        Fh = lambda s: EA * float(dN(Le, s) @ Ue)
        end = max(end, abs(Fh(0.0) - float(bar.force(e * Le))), abs(Fh(Le) - float(bar.force((e + 1) * Le))))
        gau = max([gau] + [abs(Fh(g * Le) - float(bar.force((e + g) * Le))) for g in gp])
    return end, gau


# ---- Tab 3: the tapered bar ---------------------------------------------------------------------------------
def qf(load, x, on=True):
    s = x / L
    return (q0 if on else 0.0) * {"uniform": 1.0 + 0 * s, "triangular": s, "parabolic": s * s, "sine": np.sin(np.pi * s)}[load]


def taper_exact(load, beta, x, on=True):
    """u(x) = int_0^x F / (E A) ds with F(s) = P + int_s^L q."""
    F = lambda s: P + np.array([integ(lambda t: qf(load, t, on), si, L, 4) for si in np.atleast_1d(s)])
    return integ(lambda s: F(s) / (EA * (1 - beta * s / L)), 0.0, x, 16)


def flex(beta, x1, x2):
    """int dx / EA between x1 and x2."""
    return (x2 - x1) / EA if beta == 0 else L / (EA * beta) * math.log((1 - beta * x1 / L) / (1 - beta * x2 / L))


def taper_fem(load, beta, ne, choice, on=True):
    """Nodal displacements with (a) EA at the element's middle, (b) the exact spring 1/int dx/EA with linear-N loads,
    (c) the exact spring with the exact shape functions N2 = int_0^s dx/EA / int_0^Le dx/EA."""
    Le = L / ne; K = np.zeros((ne + 1, ne + 1)); R = np.zeros(ne + 1)
    for e in range(ne):
        x1, x2 = e * Le, (e + 1) * Le
        k = EA * (1 - beta * (x1 + x2) / (2 * L)) / Le if choice == "a" else 1.0 / flex(beta, x1, x2)
        if choice == "c":
            N2 = lambda x: np.array([flex(beta, x1, xi) for xi in np.atleast_1d(x)]) / flex(beta, x1, x2)
        else:
            N2 = lambda x: (x - x1) / Le
        r2 = integ(lambda x: N2(x) * qf(load, x, on), x1, x2, 4); r1 = integ(lambda x: qf(load, x, on), x1, x2, 4) - r2
        K[e:e + 2, e:e + 2] += k * np.array([[1, -1], [-1, 1]]); R[e] += r1; R[e + 1] += r2
    R[-1] += P
    U = np.zeros(ne + 1); U[1:] = np.linalg.solve(K[1:, 1:], R[1:])
    return U


def taper_err(load, beta, ne, choice, on=True):
    """Largest nodal error, relative to the largest displacement (the tip's)."""
    U = taper_fem(load, beta, ne, choice, on)
    ex = np.array([taper_exact(load, beta, i * L / ne, on) for i in range(ne + 1)])
    return float(np.max(np.abs(U - ex)) / ex[-1])


def clean(v, tol):
    """Round-off shown as an exact zero."""
    return 0.0 if abs(v) < tol else float(v)


def ref():
    r = {}
    # Tab 1, task "green": sine load, 3 linear elements; x_p at the middle of element 2, then on node 3 (x = 2L/3)
    umax = float(fe_bar.Bar(load="sine").u(L)); r["green_umax"] = umax
    for tag, xp in (("mid", 2.5), ("node", 2 * L / 3)):
        d, i, g = point_error("sine", 3, xp)
        r[f"green_{tag}_direct"], r[f"green_{tag}_integral"], r[f"green_{tag}_gap"] = clean(d, 1e-12 * umax), clean(i, 1e-12 * umax), clean(g, 1e-12)
    r["green_mid_pct"] = 100 * r["green_mid_direct"] / umax
    # Tab 2, task "gauss": largest error of EA du_h/dx at the element ends and at the Gauss points (kN), and observed orders
    for ld, o in (("sine", 1), ("uniform", 1), ("triangular", 2), ("parabolic", 2), ("sine", 2)):
        tag = f"gauss_{ld}_{'lin' if o == 1 else 'quad'}"
        err = {ne: [clean(v, 1e-9) for v in force_errors(ld, ne, o)] for ne in (2, 4, 8, 16, 32)}
        for ne in (2, 4, 8):
            r[f"{tag}_end_{ne}"], r[f"{tag}_gp_{ne}"] = err[ne]
        for k, name in ((0, "end"), (1, "gp")):
            if err[4][k] > 0 and err[8][k] > 0:
                r[f"{tag}_{name}_order_4_8"] = order(err[4][k], err[8][k])
                r[f"{tag}_{name}_order_16_32"] = order(err[16][k], err[32][k])
    # Tab 3, tasks "taper" and "spring": beta = 0.75, uniform load, with q and with P only; largest nodal error / tip displacement
    for ch in "abc":
        for ne in (1, 2, 4, 8):
            r[f"taper_{ch}_{ne}"] = clean(taper_err("uniform", 0.75, ne, ch), 1e-11)
            r[f"taper_noq_{ch}_{ne}"] = clean(taper_err("uniform", 0.75, ne, ch, on=False), 1e-11)
    r["taper_a_order_4_8"] = order(r["taper_a_4"], r["taper_a_8"])
    r["taper_b_order_4_8"] = order(r["taper_b_4"], r["taper_b_8"])
    r["taper_noq_a_order_4_8"] = order(r["taper_noq_a_4"], r["taper_noq_a_8"])
    r["taper_tip_exact"] = taper_exact("uniform", 0.75, L)
    r["taper_tip_a_2"] = float(taper_fem("uniform", 0.75, 2, "a")[-1])
    r["taper_k1_mid"] = EA * (1 - 0.75 * 1.25 / L) / 2.5         # element 1 of 2: EA at the middle / Le
    r["taper_k1_exact"] = 1.0 / flex(0.75, 0.0, 2.5)             # the exact spring 1 / int dx/EA
    # beta = 0.5 with the text's uniform load: F = 20 - 2x is proportional to A, the stress is uniform, u is a straight line
    r["taper50_a_2"] = clean(taper_err("uniform", 0.5, 2, "a"), 1e-11)
    r["taper50_sine_a_2"] = clean(taper_err("sine", 0.5, 2, "a"), 1e-11)
    r["taper0_a_2"] = clean(taper_err("sine", 0.0, 2, "a"), 1e-11)
    return r


if __name__ == "__main__":
    print(json.dumps(ref(), indent=1))
