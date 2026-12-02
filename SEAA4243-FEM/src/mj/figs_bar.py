"""Figures for the 1D Bar Element, Parts 1 and 2 (SVG, text as paths). Run: python3 figs_bar.py
Numbers come from code/fe_bar.py, imported directly, so a figure never disagrees with the code."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_bar as fb

plt.rcParams["svg.hashsalt"] = "seaa4243-bar"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_bar"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
BAR = "#C9D6E4"


def wall(ax, x, y0, y1, side="left", n=7):
    ax.plot([x, x], [y0, y1], color=NAVY, lw=2.6)
    for yy in np.linspace(y0, y1 - (y1 - y0) / n, n):
        if side == "left":
            ax.plot([x - 0.22, x], [yy, yy + (y1 - y0) / n], color=NAVY, lw=1.2)
        else:
            ax.plot([x, x + 0.22], [yy, yy + (y1 - y0) / n], color=NAVY, lw=1.2)


def bar_body(ax, x0, x1, y=0.0, h=0.32, fc=BAR):
    ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor=fc, edgecolor=NAVY, lw=2))


def axial_q(ax, x0, x1, y, n=9, shape=lambda s: 1.0, color=TEAL, hmax=0.42):
    """distributed axial load: small arrows along +x above the bar, length ~ q(x)"""
    xs = np.linspace(x0 + 0.15, x1 - 0.45, n)
    for xx in xs:
        s = (xx - x0) / (x1 - x0); ln = 0.3 * max(0.15, shape(s)) + 0.08
        arrow(ax, (xx, y), (xx + ln, y), color=color, lw=1.8, ms=11)


def fig_bar(name, labels, numbers=False):
    fig, ax = plt.subplots(figsize=(7.6, 2.6))
    ax.set_xlim(-0.6, 7.1); ax.set_ylim(-1.15, 1.05); ax.set_aspect("equal"); ax.axis("off")
    wall(ax, 0, -0.55, 0.55)
    bar_body(ax, 0, 5.6)
    axial_q(ax, 0, 5.6, 0.42, n=11)
    ax.text(2.8, 0.66, labels[0], ha="center", va="bottom", fontsize=16, color=TEAL)
    arrow(ax, (5.6, 0), (6.6, 0), color=MAROON, lw=3, ms=20)
    ax.text(6.65, 0.1, labels[1], ha="left", va="bottom", fontsize=16, color=MAROON)
    dim(ax, (0, -0.62), (5.6, -0.62), labels[2], fontsize=15)
    arrow(ax, (-0.45, -1.05), (0.35, -1.05), color=INK, lw=1.2, ms=10); ax.text(0.42, -1.05, r"$x$", ha="left", va="center", fontsize=15, color=INK)
    alt = "Bar fixed to a wall at x = 0, with a distributed axial load along it and an end load at x = L" + (": q = 2 kN/m, P = 10 kN, L = 5 m" if numbers else "")
    return save_svg(fig, OUT / f"{name}.svg", name, alt)


rep.append(fig_bar("fig_bar", [r"$q(x)$", r"$P$", r"$L$"]))
rep.append(fig_bar("fig_bar_we", [r"$q=2\ \mathrm{kN\,m^{-1}}$", r"$P=10\ \mathrm{kN}$", r"$L=5\ \mathrm{m}$"], True))


def fig_diffel():
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    ax.set_xlim(-0.2, 7.4); ax.set_ylim(-1.0, 1.1); ax.set_aspect("equal"); ax.axis("off")
    bar_body(ax, 2.3, 4.9, h=0.7, fc=FILL)
    for xx in np.linspace(2.5, 4.4, 5):
        arrow(ax, (xx, 0.0), (xx + 0.32, 0.0), color=TEAL, lw=1.8, ms=11)
    ax.text(3.6, 0.5, r"$q\,dx$", ha="center", va="bottom", fontsize=16, color=TEAL)
    arrow(ax, (2.3, 0), (0.9, 0), color=MAROON, lw=2.8, ms=18); ax.text(0.85, 0.12, r"$F$", ha="right", va="bottom", fontsize=17, color=MAROON)
    arrow(ax, (4.9, 0), (6.3, 0), color=MAROON, lw=2.8, ms=18); ax.text(6.35, 0.12, r"$F+dF$", ha="left", va="bottom", fontsize=17, color=MAROON)
    dim(ax, (2.3, -0.55), (4.9, -0.55), r"$dx$", fontsize=16)
    return save_svg(fig, OUT / "fig_diffel.svg", "fig_diffel", "Differential element of length dx: axial force F on the left face, F + dF on the right, distributed load q dx along it")


rep.append(fig_diffel())


def fig_hanger():
    fig, ax = plt.subplots(figsize=(3.4, 5.0))
    ax.set_xlim(-1.6, 1.8); ax.set_ylim(-5.4, 0.7); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([-1.2, 1.2], [0, 0], color=NAVY, lw=2.6)
    for xx in np.linspace(-1.2, 1.0, 9):
        ax.plot([xx, xx + 0.22], [0, 0.22], color=NAVY, lw=1.2)
    ax.add_patch(Rectangle((-0.13, -4.2), 0.26, 4.2, facecolor=BAR, edgecolor=NAVY, lw=2))
    arrow(ax, (0, -4.2), (0, -5.2), color=MAROON, lw=3, ms=18); ax.text(0.15, -5.0, r"$P=50\ \mathrm{kN}$", ha="left", va="center", fontsize=14, color=MAROON)
    for yy in np.linspace(-0.5, -3.7, 6):
        arrow(ax, (-0.42, yy), (-0.42, yy - 0.32), color=TEAL, lw=1.6, ms=10)
    ax.text(-0.55, -2.1, r"$q=\gamma A$", ha="right", va="center", fontsize=14, color=TEAL, rotation=90)
    ax.plot([0.55, 0.55], [0, -4.2], color=INK, lw=1.1); ax.plot([0.48, 0.62], [0, 0], color=INK, lw=1.1); ax.plot([0.48, 0.62], [-4.2, -4.2], color=INK, lw=1.1)
    ax.text(0.68, -2.1, r"$L=4\ \mathrm{m}$", ha="left", va="center", fontsize=14, color=INK, rotation=90)
    arrow(ax, (1.25, -0.4), (1.25, -1.3), color=INK, lw=1.2, ms=10); ax.text(1.35, -1.25, r"$x$", ha="left", va="center", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_hanger.svg", "fig_hanger", "Steel hanger 4 m long fixed to the ceiling, its own weight acting down along it and a 50 kN load at its lower end; x measured downward")


rep.append(fig_hanger())


def curve_axes(ax, xlabel=r"$x\ [\mathrm{m}]$", ylabel=""):
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(1.0); ax.spines[s].set_color(INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=13)
    ax.set_xlabel(xlabel, fontsize=15, color=INK); ax.set_ylabel(ylabel, fontsize=15, color=INK)
    ax.grid(color="#D6DEE8", lw=0.8)


def fig_ue_we11():
    bar = fb.Bar(); xs = np.linspace(0, 5, 101); c = fb.collocation(bar, 4, [5 / 3, 2.5, 10 / 3])
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.plot(xs, bar.u(xs) * 1e6, color=NAVY, lw=2.6, label=r"exact, (1.4)")
    xp = np.array([1, 2, 3, 4.0])
    ax.plot(xp, fb.poly_u(c["a"], xp) * 1e6, "o", ms=9, color=MAROON, mfc="none", mew=2.2, label=r"numerical, (1.17)")
    curve_axes(ax, ylabel=r"$u\times10^{-6}\ [\mathrm{m}]$"); ax.set_xlim(0, 5); ax.set_ylim(0, 10)
    ax.legend(frameon=False, fontsize=13, loc="lower right")
    return save_svg(fig, OUT / "fig_ue_we11.svg", "fig_ue_we11", "Axial displacement along the bar: the exact curve and the collocation values at x = 1, 2, 3, 4 m lie on it")


rep.append(fig_ue_we11())


def fig_resid():
    """R(x) of the quadratic guess under q = q0 (x/L)^2: collocation zero at L/2, weighted residual zero area"""
    s = np.linspace(0, 1, 201)
    Rc, Rw = s ** 2 - 0.25, s ** 2 - 1 / 3
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.2), sharey=True)
    for ax, R, title, mark in ((axs[0], Rc, r"collocation: $R(L/2)=0$", 0.5), (axs[1], Rw, r"weighted residual: $\int_0^L R\,dx=0$", None)):
        ax.axhline(0, color=INK, lw=1)
        ax.fill_between(s, 0, R, where=R > 0, color=MAROON, alpha=0.18, lw=0); ax.fill_between(s, 0, R, where=R < 0, color=TEAL, alpha=0.18, lw=0)
        ax.plot(s, R, color=NAVY, lw=2.4)
        if mark is not None:
            ax.plot([mark], [0], "o", ms=10, color=MAROON)
        curve_axes(ax, xlabel=r"$x/L$", ylabel=r"$R/q_0$" if ax is axs[0] else "")
        ax.set_title(title, fontsize=15, color=INK); ax.set_xlim(0, 1)
    axs[0].text(0.06, 0.55, r"area $\neq0$", fontsize=14, color=MAROON)
    axs[1].text(0.06, 0.55, r"areas cancel", fontsize=14, color=GREEN if "GREEN" in globals() else NAVY)
    return save_svg(fig, OUT / "fig_resid.svg", "fig_resid", "Residual of a quadratic guess under a parabolic load: collocation makes it zero at mid-length, the weighted residual makes its area zero")


GREEN = "#2E7D5B"
rep.append(fig_resid())


def fig_wrm_weights():
    s = np.linspace(0, 1, 201); R = 0.9 - 3.4 * s + 2.6 * s ** 2 + 0.25 * np.sin(5 * s)
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    ax.axhline(0, color=INK, lw=1)
    for w, lab, colr in ((np.ones_like(s), r"$R_1=1\cdot R$", NAVY), (s, r"$R_2=x\,R$", TEAL), (s ** 2, r"$R_3=x^2R$", MAROON)):
        ax.plot(s, w * R, color=colr, lw=2.3, label=lab)
    curve_axes(ax, xlabel=r"$x/L$", ylabel=r"$R_i$"); ax.set_xlim(0, 1)
    ax.legend(frameon=False, fontsize=13, loc="upper right")
    return save_svg(fig, OUT / "fig_wrm_weights.svg", "fig_wrm_weights", "Three weighted residuals R, xR and x squared R of one residual function: each integral set to zero gives one equation")


rep.append(fig_wrm_weights())


def fig_para_u():
    b = fb.Bar(load="parabolic"); xs = np.linspace(0, 5, 101)
    c, w = fb.collocation(b, 2), fb.wrm(b, 2)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
    ax = axs[0]
    ax.plot(xs, b.u(xs) * 1e6, color=NAVY, lw=2.6, label="exact")
    ax.plot(xs, fb.poly_u(w["a"], xs) * 1e6, "--", color=TEAL, lw=2.2, label="weighted residual")
    ax.plot(xs, fb.poly_u(c["a"], xs) * 1e6, ":", color=MAROON, lw=2.6, label="collocation")
    curve_axes(ax, ylabel=r"$u\times10^{-6}\ [\mathrm{m}]$"); ax.set_xlim(0, 5); ax.set_ylim(0, 8.5); ax.legend(frameon=False, fontsize=12, loc="lower right")
    ax = axs[1]
    ax.plot(xs, b.force(xs), color=NAVY, lw=2.6, label="exact")
    ax.plot(xs, fb.poly_F(b, w["a"], xs), "--", color=TEAL, lw=2.2, label="weighted residual")
    ax.plot(xs, fb.poly_F(b, c["a"], xs), ":", color=MAROON, lw=2.6, label="collocation")
    curve_axes(ax, ylabel=r"$F=EA\,du/dx\ [\mathrm{kN}]$"); ax.set_xlim(0, 5); ax.set_ylim(9, 14)
    ax.annotate("reaction 13.33 kN", (0, 13.333), (1.2, 13.6), fontsize=12, color=TEAL, arrowprops=dict(arrowstyle="-", color=TEAL, lw=1))
    ax.annotate("collocation 12.50 kN", (0, 12.5), (0.35, 9.4), fontsize=12, color=MAROON, arrowprops=dict(arrowstyle="-", color=MAROON, lw=1))
    return save_svg(fig, OUT / "fig_para_u.svg", "fig_para_u", "Parabolic load, quadratic guess: displacement and axial force of the exact solution, the weighted residual and collocation; only the weighted residual gives the exact force at the support")


rep.append(fig_para_u())


def shape_panel(ax, xs, ys, xnodes, idx, label, F=1.0, slide=False):
    if slide:
        ax.plot([-0.08, 1.08], [0, 0], color=INK, lw=1)
    else:
        ax.axhline(0, color=INK, lw=1)
    ax.fill_between(xs, 0, ys, color=FILL, alpha=0.9, lw=0)
    ax.plot(xs, ys, color=MAROON, lw=2.6)
    for k, xn in enumerate(xnodes):
        if slide:   # a marker in points stays round on the short, wide canvas
            ax.plot([xn], [0], "o", ms=17, mfc=LIGHT, mec=NAVY, mew=2.0, zorder=5)
            ax.text(xn, 0, str(k + 1), ha="center", va="center", fontsize=11 * F, color=NAVY, fontweight="bold", zorder=6)
        else:
            node(ax, xn, 0, str(k + 1), r=0.07, fontsize=11 * F, color=NAVY)
    ax.plot([xnodes[idx], xnodes[idx]], [0, 1], color=GREY, lw=1, ls="--")
    ax.text(xnodes[idx] + (0.05 if xnodes[idx] < 0.9 else -0.05), 1.04, r"$1$", ha="left" if xnodes[idx] < 0.9 else "right", va="bottom", fontsize=13 * F, color=INK)
    if slide:   # label beside the panel, clear of the "1" over the mid-node; short, wide canvas
        ax.text(-0.12, 0.55, label, ha="right", va="center", fontsize=16 * F, color=INK)
        ax.set_xlim(-0.45, 1.1); ax.set_ylim(-0.3, 1.32); ax.axis("off")
        return
    ax.text(0.5, 1.22, label, ha="center", va="bottom", fontsize=16 * F, color=INK)
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(-0.32, 1.42); ax.set_aspect(0.55); ax.axis("off")


def fig_shape_lin():
    xs = np.linspace(0, 1, 101)
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 2.7))
    shape_panel(axs[0], xs, 1 - xs, [0, 1], 0, r"$N_1=\dfrac{L-x}{L}$")
    shape_panel(axs[1], xs, xs, [0, 1], 1, r"$N_2=\dfrac{x}{L}$")
    return save_svg(fig, OUT / "fig_shape_lin.svg", "fig_shape_lin", "Linear shape functions: N1 falls from 1 at node 1 to 0 at node 2; N2 rises from 0 to 1")


rep.append(fig_shape_lin())


def fig_shape_quad(slide=False):
    """slide=True: a short canvas with larger lettering for the 1920 x 1080 deck (fig_shape_quad_s)"""
    xs = np.linspace(0, 1, 101)
    N = fb.shape_quadratic(1.0, xs)
    F = 1.3 if slide else 1.0
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 1.5) if slide else (10.5, 2.8))
    for i, lab in enumerate([r"$N_1$", r"$N_2$", r"$N_3$"]):
        shape_panel(axs[i], xs, N[i], [0, 0.5, 1], i, lab, F, slide)
    nm = "fig_shape_quad_s" if slide else "fig_shape_quad"
    return save_svg(fig, OUT / f"{nm}.svg", nm, "Quadratic shape functions on nodes at 0, L/2 and L: each equals 1 at its own node and 0 at the other two; the end functions dip below zero")


rep.append(fig_shape_quad())
rep.append(fig_shape_quad(slide=True))


def fig_eqload():
    fig, axs = plt.subplots(2, 1, figsize=(8.2, 4.6))
    for ax, n, labs in ((axs[0], 2, [r"$q_1=qL/2$", r"$q_2=qL/2$"]), (axs[1], 3, [r"$q_1=qL/6$", r"$q_2=2qL/3$", r"$q_3=qL/6$"])):
        ax.set_xlim(-0.3, 9.0); ax.set_ylim(-0.75, 0.85); ax.set_aspect("equal"); ax.axis("off")
        bar_body(ax, 0, 3.4, h=0.26); axial_q(ax, 0, 3.4, 0.36, n=7)
        ax.text(1.7, 0.55, r"$q$", ha="center", va="bottom", fontsize=15, color=TEAL)
        xs = np.linspace(0, 3.4, n)
        for k, xn in enumerate(xs):
            node(ax, xn, 0, str(k + 1), r=0.17, fontsize=11, color=NAVY)
        ax.text(4.05, 0, r"$\Rightarrow$", ha="center", va="center", fontsize=24, color=INK)
        x0 = 4.8; bar_body(ax, x0, x0 + 3.4, h=0.26)
        for k, xn in enumerate(np.linspace(x0, x0 + 3.4, n)):
            arrow(ax, (xn, 0.42), (xn + 0.55, 0.42), color=MAROON, lw=2.4, ms=14)
            node(ax, xn, 0, str(k + 1), r=0.17, fontsize=11, color=NAVY)
            ax.text(xn + 0.1, -0.3, labs[k], ha="center", va="top", fontsize=15, color=MAROON)
    return save_svg(fig, OUT / "fig_eqload.svg", "fig_eqload", "A uniform axial load on an element replaced by equivalent nodal loads: qL/2 at each node of a linear element; qL/6, 2qL/3, qL/6 for a quadratic element")


rep.append(fig_eqload())


def elem_row(ax, xs, gl, y, elems, local=True):
    for (i, j), e in elems:
        ax.plot([xs[i], xs[j]], [y, y], color=NAVY, lw=6, solid_capstyle="butt", alpha=0.5)
        xm = (xs[i] + xs[j]) / 2
        ax.add_patch(Rectangle((xm - 0.17, y + 0.22), 0.34, 0.34, facecolor=LIGHT, edgecolor=NAVY, lw=1.4))
        ax.text(xm, y + 0.39, str(e), ha="center", va="center", fontsize=13, color=NAVY)
    for k, xn in enumerate(xs):
        node(ax, xn, y, str(gl[k]), r=0.17, fontsize=12, color=MAROON)


def fig_assembly():
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    ax.set_xlim(-0.8, 8.6); ax.set_ylim(-2.7, 1.2); ax.set_aspect("equal"); ax.axis("off")
    # local: two separate elements
    elem_row(ax, [0, 2.6], [1, 2], 0.3, [((0, 1), 1)])
    elem_row(ax, [3.6, 6.2], [1, 2], 0.3, [((0, 1), 2)])
    ax.text(3.1, 0.3, "+", ha="center", va="center", fontsize=22, color=INK)
    ax.text(7.0, 0.3, "local", ha="left", va="center", fontsize=14, color=GREY)
    for x, lab in ((0, r"$u^1_1$"), (2.6, r"$u^1_2$"), (3.6, r"$u^2_1$"), (6.2, r"$u^2_2$")):
        ax.text(x, -0.15, lab, ha="center", va="top", fontsize=13, color=TEAL)
    ax.text(3.1, -0.95, r"$\Downarrow$", ha="center", va="center", fontsize=22, color=INK)
    elem_row(ax, [0.6, 3.1, 5.6], [1, 2, 3], -1.9, [((0, 1), 1), ((1, 2), 2)])
    for x, lab in ((0.6, r"$U_1$"), (3.1, r"$U_2=u^1_2=u^2_1$"), (5.6, r"$U_3$")):
        ax.text(x, -2.35, lab, ha="center", va="top", fontsize=13, color=TEAL)
    ax.text(7.0, -1.9, "global", ha="left", va="center", fontsize=14, color=GREY)
    return save_svg(fig, OUT / "fig_assembly.svg", "fig_assembly", "Two linear elements with local node numbers 1 and 2 each, joined at global node 2: the shared node carries one global dof U2")


rep.append(fig_assembly())


def fig_we21():
    bar = fb.Bar(); xs = np.linspace(0, 5, 201); r1 = fb.fem(bar, 2, 1)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
    ax = axs[0]
    ax.plot(xs, bar.u(xs) * 1e6, color=NAVY, lw=2.6, label="exact")
    ax.plot(r1["x"], r1["U"] * 1e6, "-o", color=MAROON, lw=2, ms=8, label="2 linear elements")
    curve_axes(ax, ylabel=r"$u\times10^{-6}\ [\mathrm{m}]$"); ax.set_xlim(0, 5); ax.set_ylim(0, 10.5); ax.legend(frameon=False, fontsize=12, loc="lower right")
    ax = axs[1]
    ax.plot(xs, bar.force(xs), color=NAVY, lw=2.6, label="exact $P+q(L-x)$")
    for e in range(2):
        x0, x1 = r1["x"][e], r1["x"][e + 1]
        ax.plot([x0, x1], [r1["F_mid"][e]] * 2, color=MAROON, lw=2.4, label=r"$EA\,du/dx$" if e == 0 else None)
        ax.plot([x0, x1], [-r1["b"][e][0], r1["b"][e][1]], "s", color=TEAL, ms=8, label=r"end forces $\{b\}$" if e == 0 else None)
    curve_axes(ax, ylabel=r"$F\ [\mathrm{kN}]$"); ax.set_xlim(0, 5); ax.set_ylim(8, 22); ax.legend(frameon=False, fontsize=12, loc="upper right")
    return save_svg(fig, OUT / "fig_we21.svg", "fig_we21", "Worked Example 2.1 with two linear elements: nodal displacements on the exact curve; axial force constant in each element, 17.5 and 12.5 kN, while the end forces 20, 15 and 10 kN lie on the exact line")


rep.append(fig_we21())


def fig_stepped():
    fig, ax = plt.subplots(figsize=(7.6, 2.7))
    ax.set_xlim(-0.6, 7.6); ax.set_ylim(-1.2, 1.1); ax.set_aspect("equal"); ax.axis("off")
    wall(ax, 0, -0.6, 0.6)
    ax.add_patch(Rectangle((0, -0.36), 4.0, 0.72, facecolor=BAR, edgecolor=NAVY, lw=2))
    ax.add_patch(Rectangle((4.0, -0.2), 2.0, 0.4, facecolor=BAR, edgecolor=NAVY, lw=2))
    for k, xn in enumerate([0, 4.0, 6.0]):
        node(ax, xn, 0, str(k + 1), r=0.17, fontsize=12, color=MAROON)
    arrow(ax, (4.0, 0.62), (4.9, 0.62), color=MAROON, lw=2.8, ms=18); ax.text(4.95, 0.62, r"$60\ \mathrm{kN}$", ha="left", va="center", fontsize=14, color=MAROON)
    arrow(ax, (6.17, 0), (7.0, 0), color=MAROON, lw=2.8, ms=18); ax.text(7.0, 0.2, r"$20\ \mathrm{kN}$", ha="left", va="bottom", fontsize=14, color=MAROON)
    ax.text(2.0, 0.0, r"$A_1=0.002\ \mathrm{m^2}$", ha="center", va="center", fontsize=13, color=NAVY)
    ax.text(5.0, -0.42, r"$A_2=0.001$", ha="center", va="top", fontsize=13, color=NAVY)
    dim(ax, (0, -0.85), (4.0, -0.85), r"$2\ \mathrm{m}$", fontsize=14); dim(ax, (4.0, -0.85), (6.0, -0.85), r"$1\ \mathrm{m}$", fontsize=14)
    return save_svg(fig, OUT / "fig_stepped.svg", "fig_stepped", "Stepped bar fixed at the left: a 2 m segment of area 0.002 m squared, then a 1 m segment of area 0.001; 60 kN at the step and 20 kN at the free end")


rep.append(fig_stepped())


def fig_conv():
    bs = fb.Bar(load="sine"); ns = [1, 2, 4, 8, 16]
    F0 = [fb.fem_F(bs, fb.fem(bs, n, 1), [0.0])[0] for n in ns]
    b0 = [-fb.fem(bs, n, 1)["b"][0][0] for n in ns]
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.axhline(bs.force(0.0), color=NAVY, lw=2, label="exact $F(0)=16.37$ kN")
    ax.plot(ns, F0, "-o", color=MAROON, lw=2, ms=8, label=r"$EA\,du/dx$ in element 1")
    ax.plot(ns, b0, "s", color=TEAL, ms=9, label=r"$-b_1$ of element 1")
    ax.set_xscale("log", base=2); ax.set_xticks(ns); ax.set_xticklabels([str(n) for n in ns])
    curve_axes(ax, xlabel="number of linear elements", ylabel=r"$F\ [\mathrm{kN}]$"); ax.set_ylim(12.5, 17.2)
    ax.legend(frameon=False, fontsize=12, loc="lower right")
    return save_svg(fig, OUT / "fig_conv.svg", "fig_conv", "Sine load: the axial force at the support from EA du/dx approaches 16.37 kN as the mesh is refined; the end force from the element equation is exact on every mesh")


rep.append(fig_conv())

for r in rep:
    print(r)
