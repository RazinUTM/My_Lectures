# SPDX-License-Identifier: MIT
"""Reference numbers of the Weak Form Explorer (labs/bar-weak.html), printed by numpy and code/fe_bar.py.
Every number in a "Check answer" of that Explorer is taken from here; the browser test compares
window.WeakLab.values() with ref().   python3 ref_bar_weak.py"""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "code"))
import fe_bar

T, W = np.polynomial.legendre.leggauss(12)


def integ(f, a, b, n=4):
    h = (b - a) / n; s = 0.0
    for k in range(n):
        x = a + k * h + 0.5 * h * (T + 1); s += 0.5 * h * np.sum(W * f(x))
    return float(s)


def shapes(order, Le):
    N = fe_bar.shape_linear if order == 1 else fe_bar.shape_quadratic
    dN = (lambda Le, x: fe_bar.dshape_linear(Le)[:, None] * np.ones_like(x)) if order == 1 else fe_bar.dshape_quadratic
    return (lambda s: N(Le, s)), (lambda s: dN(Le, s))


def by_parts(bar, order, ne, e):
    """The three terms of (2.27) for the exact u on element e (1-based): boundary, stiffness, load, for each i."""
    Le = bar.L / ne; x1 = (e - 1) * Le; x2 = x1 + Le; N, dN = shapes(order, Le); rows = []
    for i in range(order + 1):
        bnd = float(N(np.array([Le]))[i, 0] * bar.force(x2) - N(np.array([0.0]))[i, 0] * bar.force(x1))
        stf = -integ(lambda x: dN(x - x1)[i] * bar.force(x), x1, x2)
        lod = integ(lambda x: N(x - x1)[i] * bar.q(x), x1, x2)
        rows.append((bnd, stf, lod))
    return rows


def k_by_integral(bar, order, Le):
    N, dN = shapes(order, Le); n = order + 1
    return np.array([[integ(lambda s: bar.EA * dN(s)[i] * dN(s)[j], 0, Le) for j in range(n)] for i in range(n)])


def element_equation(bar, order, ne, e):
    """[k]{u_exact} - {q} against the end forces {-F(x1), (0,) +F(x2)}; returns (b, ends)."""
    Le = bar.L / ne; x1 = (e - 1) * Le; xn = x1 + np.linspace(0, Le, order + 1)
    k = fe_bar.k_linear(bar.EA, Le) if order == 1 else fe_bar.k_quadratic(bar.EA, Le)
    b = k @ bar.u(xn) - fe_bar.q_element(bar, x1, Le, order)
    ends = np.zeros(order + 1); ends[0] = -bar.force(x1); ends[-1] = bar.force(x1 + Le)
    return b, ends


def ref():
    out = {}
    bar = fe_bar.Bar()                                  # uniform load
    Le = bar.L / 2
    kl = k_by_integral(bar, 1, Le); kq = k_by_integral(bar, 2, Le)
    assert np.allclose(kl, fe_bar.k_linear(bar.EA, Le)) and np.allclose(kq, fe_bar.k_quadratic(bar.EA, Le))
    out.update(k12_lin=kl[0, 1], k11_lin=kl[0, 0], integrand12_lin=bar.EA * (-1 / Le) * (1 / Le),
               k11_quad=kq[0, 0], k12_quad=kq[0, 1], k13_quad=kq[0, 2], k22_quad=kq[1, 1])
    tri = fe_bar.Bar(load="triangular"); q = fe_bar.q_element(tri, 0.0, tri.L, 1)
    out.update(q1_tri=float(q[0]), q2_tri=float(q[1]), qsum_tri=float(q.sum()))
    rows = by_parts(bar, 1, 2, 2)                       # two linear elements, uniform load, element 2
    out.update(bnd1=rows[0][0], stf1=rows[0][1], lod1=rows[0][2], bnd2=rows[1][0], stf2=rows[1][1], lod2=rows[1][2],
               sum1=sum(rows[0]), sum2=sum(rows[1]))
    # the element equation with the exact nodal displacements: largest |b - end forces| over the elements, kN
    for load in fe_bar.LOADS:
        bl = fe_bar.Bar(load=load)
        for order, name in ((1, "lin"), (2, "quad")):
            d = 0.0
            for ne in (1, 2, 4):
                for e in range(1, ne + 1):
                    b, ends = element_equation(bl, order, ne, e); d = max(d, float(np.max(np.abs(b - ends))))
            out[f"eqgap_{name}_{load}"] = d
    b, ends = element_equation(fe_bar.Bar(load="parabolic"), 2, 2, 1)
    out.update(gapq_par_b1=float(b[0]), gapq_par_b2=float(b[1]), gapq_par_b3=float(b[2]), gapq_par_e1=float(ends[0]), gapq_par_e3=float(ends[2]))
    return {k: float(v) for k, v in out.items()}


if __name__ == "__main__":
    print(json.dumps(ref(), indent=1))
