"""Figures for the 1D Beam Element (Week 3), SVG with text as paths. Run: python3 figs_beam.py
Numbers come from code/fe_beam.py, imported directly, so a figure never disagrees with the code.
Signs as in fe_beam.py: w, loads and forces up +, rotations and couples anticlockwise +, M sagging +, V = dM/dx."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_beam as fb

plt.rcParams["svg.hashsalt"] = "seaa4243-beam"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_beam"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
BEAM = "#C9D6E4"
GREEN = "#2E7D5B"

# Worked Example 3.1 (Fig. 3.7): the data and the solutions, all from the code module
E, I, L, Q, PT = 200e6, 1.333e-4, 4.0, -2.0, -5.0
EI = E * I
R2 = fb.beam_fem([0, 2, 4], EI, {1: "fixed"}, udl=Q, point_loads=[(L, PT)])
R4 = fb.beam_fem([0, 1, 2, 3, 4], EI, {1: "fixed"}, udl=Q, point_loads=[(L, PT)])


# ---- drawing helpers ---------------------------------------------------------------------
def beam_body(ax, x0, x1, y=0.0, h=0.16, fc=BEAM):
    ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor=fc, edgecolor=NAVY, lw=2, zorder=2))


def wall(ax, x, y0, y1, side="left", n=7):
    ax.plot([x, x], [y0, y1], color=NAVY, lw=2.6)
    for yy in np.linspace(y0, y1 - (y1 - y0) / n, n):
        dx = -0.2 if side == "left" else 0.2
        ax.plot([x + dx, x], [yy, yy + (y1 - y0) / n], color=NAVY, lw=1.2)


def pin(ax, x, y, s=0.3, roller=False):
    tri = Polygon([[x, y], [x - s * 0.7, y - s], [x + s * 0.7, y - s]], closed=True, facecolor=LIGHT, edgecolor=NAVY, lw=1.8, zorder=3)
    ax.add_patch(tri)
    yb = y - s
    if roller:
        for xx in (x - s * 0.42, x, x + s * 0.42):
            ax.add_patch(Circle((xx, yb - 0.07), 0.07, facecolor=LIGHT, edgecolor=NAVY, lw=1.4, zorder=3))
        yb -= 0.14
    ax.plot([x - s, x + s], [yb, yb], color=NAVY, lw=1.6)
    for xx in np.linspace(x - s, x + s - 0.12, 5):
        ax.plot([xx, xx + 0.12], [yb - 0.12, yb], color=NAVY, lw=1.0)


def udl_down(ax, x0, x1, ytop, ybeam, n=9, color=TEAL):
    ax.plot([x0, x1], [ytop, ytop], color=color, lw=1.6)
    for xx in np.linspace(x0, x1, n):
        arrow(ax, (xx, ytop), (xx, ybeam), color=color, lw=1.5, ms=10)


def couple(ax, x, y, r=0.28, ccw=True, color=MAROON, lw=2.0, ms=14, t0=None, t1=None):
    """curved arrow (a couple or a rotation) on a circle of radius r about (x, y), from angle t0 to t1 in degrees;
    ccw = anticlockwise. The default arc runs over the top of the point."""
    if t0 is None:
        t0, t1 = (-40, 220) if ccw else (220, -40)
    t = np.radians(np.linspace(t0, t1, 60))
    xs, ys = x + r * np.cos(t), y + r * np.sin(t)
    ax.plot(xs[:-3], ys[:-3], color=color, lw=lw, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((xs[-6], ys[-6]), (xs[-1], ys[-1]), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0))


def curve_axes(ax, xlabel=r"$x\ [\mathrm{m}]$", ylabel=""):
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(1.0); ax.spines[s].set_color(INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=13)
    ax.set_xlabel(xlabel, fontsize=15, color=INK); ax.set_ylabel(ylabel, fontsize=15, color=INK)
    ax.grid(color="#D6DEE8", lw=0.8)


# ---- 1 · the differential element (text Fig. 3.1c), signs of this course -----------------------
def fig_slice(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it"""
    sfx = "" if f == 1.0 else "_s"
    fig, ax = plt.subplots(figsize=(7.4 * f, 3.3 * f))
    ax.set_xlim(-0.2, 7.9); ax.set_ylim(-1.55, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((2.4, -0.55), 2.4, 1.1, facecolor=FILL, edgecolor=NAVY, lw=2))
    for xx in np.linspace(2.6, 4.6, 6):
        arrow(ax, (xx, -1.15), (xx, -0.6), color=TEAL, lw=1.6, ms=10)
    ax.text(3.6, -1.25, r"$q\,dx$  (up $+$)", ha="center", va="top", fontsize=15, color=TEAL)
    arrow(ax, (2.25, -0.45), (2.25, 0.5), color=MAROON, lw=2.6, ms=16); ax.text(2.3, 0.6, r"$V$", ha="left", va="bottom", fontsize=17, color=MAROON)
    arrow(ax, (4.95, 0.5), (4.95, -0.45), color=MAROON, lw=2.6, ms=16); ax.text(5.05, -0.95, r"$V+dV$", ha="left", va="top", fontsize=17, color=MAROON)
    couple(ax, 2.4, 0.0, r=0.95, ccw=False, color=NAVY, t0=235, t1=128, ms=15)
    ax.text(1.3, 0.0, r"$M$", ha="right", va="center", fontsize=17, color=NAVY)
    couple(ax, 4.8, 0.0, r=0.95, ccw=True, color=NAVY, t0=-55, t1=52, ms=15)
    ax.text(5.85, 0.2, r"$M+dM$", ha="left", va="center", fontsize=17, color=NAVY)
    dim(ax, (2.4, 1.15), (4.8, 1.15), r"$dx$", side="above", fontsize=15)
    return save_svg(fig, OUT / f"fig_slice{sfx}.svg", f"fig_slice{sfx}", "Differential element of length dx: shear V up on the left face and V + dV down on the right face, sagging moment M on the left face and M + dM on the right, and the load q dx, positive up")


rep.append(fig_slice())


# ---- 2 · supports and the conditions they give ------------------------------------------------
def fig_supports(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it"""
    sfx = "" if f == 1.0 else "_s"
    g = 1.0 if f == 1.0 else 1.4   # line spacing of the labels: larger on the slide, where the text is larger
    fig, axs = plt.subplots(1, 3, figsize=(10.4 * f, 2.6 * f * (1.3 if g > 1 else 1.0)))
    for ax in axs:
        ax.set_xlim(-0.5, 2.6); ax.set_ylim(-0.35 - 1.2 * g, 0.7); ax.set_aspect("equal"); ax.axis("off")
    ax = axs[0]; wall(ax, 0, -0.5, 0.5); beam_body(ax, 0, 2.4)
    ax.text(0.15, -0.75, r"fixed", ha="left", va="top", fontsize=15, color=INK)
    ax.text(0.15, -0.75 - 0.4 * g, r"$w=0,\ \theta=0$", ha="left", va="top", fontsize=15, color=MAROON)
    ax = axs[1]; beam_body(ax, -0.2, 2.4); pin(ax, 1.1, -0.08)
    ax.text(1.1, -0.62, r"pin or roller", ha="center", va="top", fontsize=15, color=INK)
    ax.text(1.1, -0.62 - 0.4 * g, r"$w=0,\ M=0$", ha="center", va="top", fontsize=15, color=MAROON)
    ax = axs[2]; beam_body(ax, -0.2, 1.6)
    arrow(ax, (1.6, 0.6), (1.6, 0.1), color=TEAL, lw=2, ms=14); ax.text(1.72, 0.45, r"$P$", ha="left", va="center", fontsize=15, color=TEAL)
    ax.text(0.8, -0.35, r"free end", ha="center", va="top", fontsize=15, color=INK)
    ax.text(0.8, -0.35 - 0.4 * g, r"$V,\ M$ given", ha="center", va="top", fontsize=15, color=MAROON)
    ax.text(0.8, -0.35 - 0.78 * g, r"(load or zero)", ha="center", va="top", fontsize=13, color=GREY)
    return save_svg(fig, OUT / f"fig_supports{sfx}.svg", f"fig_supports{sfx}", "Three beam ends: a fixed end holds w = 0 and theta = 0; a pin or roller holds w = 0 and leaves M = 0; a free end has V and M given, equal to the applied load or zero")


rep.append(fig_supports())


# ---- 3 · Worked Example 3.1 (text Fig. 3.7) with the two-element mesh ------------------------------
def fig_we(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it;
    the node circles and element boxes grow by 1/f so that they still hold their numbers"""
    sfx = "" if f == 1.0 else "_s"
    g = 1.0 / f   # size of the circles and boxes that hold text
    fig, ax = plt.subplots(figsize=(7.6 * f, 3.0 * f))
    ax.set_xlim(-0.7, 7.4); ax.set_ylim(-1.45, 1.45); ax.set_aspect("equal"); ax.axis("off")
    s = 1.45   # drawing units per metre
    wall(ax, 0, -0.55, 0.55); beam_body(ax, 0, 4 * s)
    udl_down(ax, 0.05, 4 * s - 0.05, 0.62, 0.1, n=11)
    ax.text(2 * s, 0.7, r"$2\ \mathrm{kN\,m^{-1}}$", ha="center", va="bottom", fontsize=15, color=TEAL)
    arrow(ax, (4 * s, 1.25), (4 * s, 0.1), color=MAROON, lw=3, ms=18); ax.text(4 * s + 0.15, 1.0, r"$5\ \mathrm{kN}$", ha="left", va="center", fontsize=15, color=MAROON)
    yn = -0.45 if f == 1.0 else -0.55
    for k, xn in enumerate([0, 2 * s, 4 * s]):
        node(ax, xn, yn, str(k + 1), r=0.17 * g, fontsize=11, color=MAROON)
    for e, xm in ((1, 1 * s), (2, 3 * s)):
        ax.add_patch(Rectangle((xm - 0.16 * g, yn - 0.01 - 0.16 * g), 0.32 * g, 0.32 * g, facecolor=LIGHT, edgecolor=NAVY, lw=1.3))
        ax.text(xm, yn - 0.01, str(e), ha="center", va="center", fontsize=12, color=NAVY)
    yd = -0.95 if f == 1.0 else -1.25
    dim(ax, (0, yd), (4 * s, yd), r"$L=4\ \mathrm{m}$", fontsize=15)
    return save_svg(fig, OUT / f"fig_we{sfx}.svg", f"fig_we{sfx}", "Worked Example 3.1: cantilever 4 m long fixed at the left, uniform load 2 kN/m down and 5 kN down at the free end, meshed with two elements of 2 m (nodes 1, 2, 3)")


rep.append(fig_we())


# ---- 4 · the exact solution of the cantilever, (3.52) -----------------------------------------------
def fig_exact():
    xs = np.linspace(0, L, 201); ex = fb.cantilever_exact(xs, L, EI, Q, PT)
    fig, axs = plt.subplots(1, 3, figsize=(11.0, 3.1))
    axs[0].plot(xs, ex["w"] * 1e3, color=NAVY, lw=2.6); curve_axes(axs[0], ylabel=r"$w\ [\mathrm{mm}]$")
    axs[1].plot(xs, ex["M"], color=MAROON, lw=2.6); curve_axes(axs[1], ylabel=r"$M\ [\mathrm{kN\,m}]$")
    axs[2].plot(xs, ex["V"], color=TEAL, lw=2.6); curve_axes(axs[2], ylabel=r"$V\ [\mathrm{kN}]$")
    e0 = fb.cantilever_exact([0.0, L], L, EI, Q, PT)
    axs[0].annotate(f"{e0['w'][1] * 1e3:.3f} mm", (L, e0["w"][1] * 1e3), (1.6, -6.0), fontsize=12, color=NAVY, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1))
    axs[1].annotate(f"{e0['M'][0]:.0f} kNm", (0, e0["M"][0]), (0.9, -33), fontsize=12, color=MAROON, arrowprops=dict(arrowstyle="-", color=MAROON, lw=1))
    axs[2].set_ylim(0, 14.5)
    axs[2].annotate(f"{e0['V'][0]:.0f} kN", (0, e0["V"][0]), (0.7, 13.4), fontsize=12, color=TEAL, arrowprops=dict(arrowstyle="-", color=TEAL, lw=1))
    for ax in axs:
        ax.set_xlim(0, L)
    fig.tight_layout(w_pad=1.6)
    return save_svg(fig, OUT / "fig_exact.svg", "fig_exact", "Exact solution of the cantilever of Worked Example 3.1: deflection falling to -6.402 mm at the tip; hogging moment from -36 kNm at the wall to 0; shear from 13 kN to 5 kN")


rep.append(fig_exact())


# ---- 5 · the four dofs of a beam element (text Fig. 3.2) ------------------------------------------------
def fig_dofs():
    fig, ax = plt.subplots(figsize=(6.6, 2.5))
    ax.set_xlim(-0.9, 6.0); ax.set_ylim(-0.95, 1.55); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 5], [0, 0], color=NAVY, lw=4)
    for xn, (dw, dt), lab in ((0, ("d_1", "d_2"), "1"), (5, ("d_3", "d_4"), "2")):
        arrow(ax, (xn, 0.12), (xn, 1.2), color=MAROON, lw=2.4, ms=15)
        ax.text(xn - 0.12, 1.25, rf"${dw}$", ha="right", va="center", fontsize=17, color=MAROON)
        couple(ax, xn, 0.0, r=0.42, ccw=True, color=TEAL, ms=14)
        ax.text(xn + 0.5, 0.45, rf"${dt}$", ha="left", va="center", fontsize=17, color=TEAL)
        node(ax, xn, 0, lab, r=0.17, fontsize=11, color=NAVY)
    ax.text(0, -0.45, r"$x=0$", ha="center", va="top", fontsize=14, color=INK)
    ax.text(5, -0.45, r"$x=L$", ha="center", va="top", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_dofs.svg", "fig_dofs", "Beam element with two nodes: at node 1 the deflection d1 (up) and the rotation d2 (anticlockwise); at node 2 the deflection d3 and the rotation d4; the arrows show the positive directions")


rep.append(fig_dofs())


# ---- 6 · Hermite shape functions (text Fig. 3.3) ------------------------------------------------------------
def fig_hermite(f=1.0):
    """f < 1 draws a slide variant <name>_s: a smaller canvas with larger node numbers and slope labels"""
    sfx = "" if f == 1.0 else "_s"
    fn, fsl, rn = (9, 12, 0.055) if f == 1.0 else (12, 12, 0.105)   # node-number size, slope-label size, node radius
    xs = np.linspace(0, 1, 201); N = fb.shape(1.0, xs); dN = fb.shape(1.0, np.array([0.0, 1.0]), 1)
    labs = [r"$N_1$", r"$N_2\ (\times L)$", r"$N_3$", r"$N_4\ (\times L)$"]
    fig, axs = plt.subplots(1, 4, figsize=(11.6 * f, 2.9 * f))
    for i, ax in enumerate(axs):
        ax.axhline(0, color=INK, lw=1)
        ax.fill_between(xs, 0, N[i], color=FILL, alpha=0.9, lw=0)
        ax.plot(xs, N[i], color=MAROON, lw=2.6)
        for xn, t in ((0.0, dN[i][0]), (1.0, dN[i][1])):
            yn = 1.0 if (i == 0 and xn == 0) or (i == 2 and xn == 1) else 0.0
            if abs(t) > 1e-9:   # slope 1 at the node: draw the tangent
                ax.plot([xn - 0.18, xn + 0.18], [yn - 0.18 * t, yn + 0.18 * t], color=TEAL, lw=2.2)
                ax.text(xn + (0.06 if xn == 0 else -0.06), 0.42, r"slope 1", ha="left" if xn == 0 else "right", va="center", fontsize=fsl, color=TEAL)
        for k, xn in enumerate((0, 1)):
            node(ax, xn, 0, str(k + 1), r=rn, fontsize=fn, color=NAVY)
        ax.text(0.5, 1.22, labs[i], ha="center", va="bottom", fontsize=16, color=INK)
        ax.set_xlim(-0.22, 1.22); ax.set_ylim(-0.32, 1.42); ax.axis("off")
    if f != 1.0:
        fig.subplots_adjust(wspace=0.12)
    return save_svg(fig, OUT / f"fig_hermite{sfx}.svg", f"fig_hermite{sfx}", "Hermite shape functions of the beam element: N1 is 1 at node 1 with zero slope at both nodes; N2 is zero at both nodes with slope 1 at node 1; N3 is 1 at node 2; N4 has slope 1 at node 2")


rep.append(fig_hermite())


# ---- 7 · linear against Hermite interpolation (2 elements, the worked example) -----------------------------
def fig_interp(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it"""
    sfx = "" if f == 1.0 else "_s"
    xs = np.linspace(0, L, 401); ex = fb.cantilever_exact(xs, L, EI, Q, PT); fe = fb.fe_field(R2, xs)
    xn, wn = R2["x"], R2["D"][0::2]
    lin = np.interp(xs, xn, wn); slope_lin = np.where(xs < 2, (wn[1] - wn[0]) / 2, (wn[2] - wn[1]) / 2)
    slide = f != 1.0
    fig, axs = plt.subplots(1, 2, figsize=(10.0 * f, 3.4 * f * (1.25 if slide else 1.0)))
    ax = axs[0]
    ax.plot(xs, ex["w"] * 1e3, color=NAVY, lw=2.6, label="exact (3.52)")
    ax.plot(xs, fe["w"] * 1e3, "--", color=TEAL, lw=2.4, label="Hermite, 2 elements")
    ax.plot(xs, lin * 1e3, ":", color=MAROON, lw=2.6, label="linear, 2 elements")
    ax.plot(xn, wn * 1e3, "o", ms=8, color=MAROON, mfc="none", mew=2)
    curve_axes(ax, ylabel=r"$w\ [\mathrm{mm}]$"); ax.set_xlim(0, L)
    if not slide:
        ax.legend(frameon=False, fontsize=12, loc="lower left")
    ax = axs[1]
    ax.plot(xs, ex["theta"] * 1e3, color=NAVY, lw=2.6, label="exact")
    ax.plot(xs, fe["theta"] * 1e3, "--", color=TEAL, lw=2.4, label=r"Hermite: $\theta$ continuous")
    ax.plot(xs[xs < 2], slope_lin[xs < 2] * 1e3, ":", color=MAROON, lw=2.6, label="linear: slope jumps")
    ax.plot(xs[xs >= 2], slope_lin[xs >= 2] * 1e3, ":", color=MAROON, lw=2.6)
    ax.plot([2, 2], [slope_lin[xs < 2][-1] * 1e3, slope_lin[xs >= 2][0] * 1e3], color=MAROON, lw=1, alpha=0.6)
    curve_axes(ax, ylabel=r"$\theta\ [10^{-3}\,\mathrm{rad}]$" if slide else r"$\theta=dw/dx\ [10^{-3}\,\mathrm{rad}]$"); ax.set_xlim(0, L)
    if slide:   # one legend above both plots: the slide is read from a distance
        fig.legend(*axs[0].get_legend_handles_labels(), frameon=False, fontsize=12, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0), handlelength=1.6, columnspacing=1.0)
        fig.tight_layout(w_pad=1.5, rect=(0, 0, 1, 0.91))
    else:
        ax.legend(frameon=False, fontsize=12, loc="upper right")
        fig.tight_layout(w_pad=2)
    return save_svg(fig, OUT / f"fig_interp{sfx}.svg", f"fig_interp{sfx}", "Two elements on the cantilever of Worked Example 3.1: the Hermite deflection lies on the exact curve and its slope is continuous at node 2; linear interpolation between the same nodal values has a kink, and its slope jumps from -1.050 to -2.151 times 10^-3")


rep.append(fig_interp())


# ---- 8 · equivalent nodal loads (text Fig. 3.4) ---------------------------------------------------------
def fig_eqload(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it"""
    sfx = "" if f == 1.0 else "_s"
    fig, axs = plt.subplots(2, 1, figsize=(9.0 * f, 4.9 * f))
    for ax in axs:
        ax.set_xlim(-0.6, 10.2); ax.set_ylim(-1.15, 1.25); ax.set_aspect("equal"); ax.axis("off")
    # uniform load (drawn down)
    ax = axs[0]
    beam_body(ax, 0, 3.6); udl_down(ax, 0.05, 3.55, 0.6, 0.1, n=8)
    ax.text(1.8, 0.68, r"$q$", ha="center", va="bottom", fontsize=16, color=TEAL)
    for xn, k in ((0, 1), (3.6, 2)):
        node(ax, xn, 0, str(k), r=0.17, fontsize=11, color=NAVY)
    ax.text(4.5, 0, r"$\Rightarrow$", ha="center", va="center", fontsize=24, color=INK)
    x0 = 5.6; beam_body(ax, x0, x0 + 3.6)
    for xn in (x0, x0 + 3.6):
        arrow(ax, (xn, 0.95), (xn, 0.12), color=MAROON, lw=2.4, ms=14)
    ax.text(x0 + 0.12, 0.85, r"$\frac{qL}{2}$", ha="left", va="center", fontsize=17, color=MAROON)
    ax.text(x0 + 3.48, 0.85, r"$\frac{qL}{2}$", ha="right", va="center", fontsize=17, color=MAROON)
    couple(ax, x0, 0, r=0.45, ccw=False, color=TEAL, ms=13)
    couple(ax, x0 + 3.6, 0, r=0.45, ccw=True, color=TEAL, ms=13)
    ax.text(x0, -0.62, r"$\frac{qL^2}{12}$", ha="center", va="top", fontsize=17, color=TEAL)
    ax.text(x0 + 3.6, -0.62, r"$\frac{qL^2}{12}$", ha="center", va="top", fontsize=17, color=TEAL)
    for k, xn in enumerate((x0, x0 + 3.6)):
        node(ax, xn, 0, str(k + 1), r=0.17, fontsize=11, color=NAVY)
    # point load at mid-length
    ax = axs[1]
    beam_body(ax, 0, 3.6); arrow(ax, (1.8, 1.0), (1.8, 0.1), color=TEAL, lw=2.6, ms=16)
    ax.text(1.95, 0.8, r"$P$", ha="left", va="center", fontsize=16, color=TEAL)
    dim(ax, (0, -0.4), (1.8, -0.4), r"$a=L/2$", fontsize=14)
    for xn, k in ((0, 1), (3.6, 2)):
        node(ax, xn, 0, str(k), r=0.17, fontsize=11, color=NAVY)
    ax.text(4.5, 0, r"$\Rightarrow$", ha="center", va="center", fontsize=24, color=INK)
    beam_body(ax, x0, x0 + 3.6)
    for xn in (x0, x0 + 3.6):
        arrow(ax, (xn, 0.95), (xn, 0.12), color=MAROON, lw=2.4, ms=14)
    ax.text(x0 + 0.12, 0.85, r"$\frac{P}{2}$", ha="left", va="center", fontsize=17, color=MAROON)
    ax.text(x0 + 3.48, 0.85, r"$\frac{P}{2}$", ha="right", va="center", fontsize=17, color=MAROON)
    couple(ax, x0, 0, r=0.45, ccw=False, color=TEAL, ms=13)
    couple(ax, x0 + 3.6, 0, r=0.45, ccw=True, color=TEAL, ms=13)
    ax.text(x0, -0.62, r"$\frac{PL}{8}$", ha="center", va="top", fontsize=17, color=TEAL)
    ax.text(x0 + 3.6, -0.62, r"$\frac{PL}{8}$", ha="center", va="top", fontsize=17, color=TEAL)
    for k, xn in enumerate((x0, x0 + 3.6)):
        node(ax, xn, 0, str(k + 1), r=0.17, fontsize=11, color=NAVY)
    return save_svg(fig, OUT / f"fig_eqload{sfx}.svg", f"fig_eqload{sfx}", "Equivalent nodal loads drawn for a downward load: a uniform load q becomes qL/2 at each node with couples qL^2/12, clockwise at node 1 and anticlockwise at node 2; a point load P at mid-length becomes P/2 at each node with couples PL/8")


rep.append(fig_eqload())


# ---- 9 · local and global numbering of two beam elements (text Fig. 3.5) ---------------------------------------
def fig_assembly(f=1.0):
    """f < 1 draws a slide variant <name>_s: a smaller canvas, the elements spread further apart so that the larger
    labels do not collide, the node circles and element boxes grown to hold their numbers, and the words local and
    global moved above and below the drawing to keep it narrow"""
    sfx = "" if f == 1.0 else "_s"
    sl = f != 1.0
    g = 1.0 / f if sl else 1.0                       # size of the circles and boxes that hold text
    fd = 17 if sl else 14                             # size of the dof labels d, D
    fn = 12 if sl else 11                             # size of the node numbers
    a = 0.85 if sl else 0.0                           # extra space between the two local elements
    Le = 3.5 if sl else 3.0                           # drawn length of an element
    xr = 2 * Le + 1.6 + 2 * a + 1.15 if sl else 9.2   # right edge of the drawing
    yb, yt = (-4.3, 2.0) if sl else (-3.6, 1.5)       # bottom and top of the drawing
    fig, ax = plt.subplots(figsize=((xr + 0.8) * 0.86 * f, (yt - yb) * 0.86 * f) if sl else (8.6, 4.4))
    ax.set_xlim(-0.8, xr); ax.set_ylim(yb, yt); ax.set_aspect("equal"); ax.axis("off")
    ya = 0.85 + 0.25 * sl                             # length of the deflection arrows
    rc = 0.32 + 0.12 * sl                             # radius of the rotation arcs

    def dofs(xn, y, lw_, lt, nl, ncol):
        arrow(ax, (xn, y + 0.12), (xn, y + ya), color=MAROON, lw=2, ms=12)
        ax.text(xn - 0.08 - 0.04 * sl, y + ya + 0.07, lw_, ha="right", va="center", fontsize=fd, color=MAROON)
        couple(ax, xn, y, r=rc, ccw=True, color=TEAL, ms=11)
        ax.text(xn + rc + 0.06, y + rc + 0.06, lt, ha="left", va="center", fontsize=fd, color=TEAL)
        node(ax, xn, y, nl, r=0.16 * g * fn / 11, fontsize=fn, color=ncol)

    def ebox(xm, y, e):
        ax.add_patch(Rectangle((xm - 0.17 * g, y - 0.45 - 0.17 * g), 0.34 * g, 0.34 * g, facecolor=LIGHT, edgecolor=NAVY, lw=1.4))
        ax.text(xm, y - 0.45, str(e), ha="center", va="center", fontsize=13, color=NAVY)

    def el(x0, x1, y, labs, e, nodelabs):
        ax.plot([x0, x1], [y, y], color=NAVY, lw=4, alpha=0.6)
        ebox((x0 + x1) / 2, y - 0.15 * sl, e)
        for (xn, (lw_, lt), nl) in zip((x0, x1), labs, nodelabs):
            dofs(xn, y, lw_, lt, nl, NAVY)

    c = Le + 0.8 + a                                  # centre line: the + sign, the arrow and the shared node
    el(0, Le, 0.2, [(r"$d^1_1$", r"$d^1_2$"), (r"$d^1_3$", r"$d^1_4$")], 1, ["1", "2"])
    el(Le + 1.6 + 2 * a, 2 * Le + 1.6 + 2 * a, 0.2, [(r"$d^2_1$", r"$d^2_2$"), (r"$d^2_3$", r"$d^2_4$")], 2, ["1", "2"])
    ax.text(c, 0.2, "+", ha="center", va="center", fontsize=22, color=INK)
    ax.text(c, 1.62, "local", ha="center", va="center", fontsize=14, color=GREY) if sl else ax.text(8.25, 0.2, "local", ha="left", va="center", fontsize=14, color=GREY)
    ax.text(c, -1.0 - 0.2 * sl, r"$\Downarrow$", ha="center", va="center", fontsize=22, color=INK)
    y = -2.6 - 0.4 * sl
    xg = [c - Le, c, c + Le]
    ax.plot([xg[0], xg[2]], [y, y], color=NAVY, lw=4, alpha=0.6)
    for xm, e in (((xg[0] + xg[1]) / 2, 1), ((xg[1] + xg[2]) / 2, 2)):
        ebox(xm, y - 0.15 * sl, e)
    for xn, (lw_, lt), nl in zip(xg, [(r"$D_1$", r"$D_2$"), (r"$D_3$", r"$D_4$"), (r"$D_5$", r"$D_6$")], ["1", "2", "3"]):
        dofs(xn, y, lw_, lt, nl, MAROON)
    ax.text(c, y - 0.78, "global", ha="center", va="center", fontsize=14, color=GREY) if sl else ax.text(8.25, y, "global", ha="left", va="center", fontsize=14, color=GREY)
    return save_svg(fig, OUT / f"fig_assembly{sfx}.svg", f"fig_assembly{sfx}", "Two beam elements, each with local dofs d1 to d4, joined at global node 2: the global dofs are D1, D2 at node 1, D3, D4 at node 2 (shared) and D5, D6 at node 3")


rep.append(fig_assembly())


# ---- 10 · Worked Example 3.1: deflection, 2 and 4 elements against exact (text Figs. 3.8, 3.9) -----------------------
def fig_we_w():
    xs = np.linspace(0, L, 401); ex = fb.cantilever_exact(xs, L, EI, Q, PT)
    f2, f4 = fb.fe_field(R2, xs), fb.fe_field(R4, xs)
    fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.4))
    ax = axs[0]
    ax.plot(xs, ex["w"] * 1e3, color=NAVY, lw=2.6, label="exact (3.52)")
    ax.plot(xs, f2["w"] * 1e3, "--", color=MAROON, lw=2.2, label="2 elements")
    ax.plot(R2["x"], R2["D"][0::2] * 1e3, "o", ms=9, color=MAROON, mfc="none", mew=2)
    ax.plot(R4["x"], R4["D"][0::2] * 1e3, "s", ms=6, color=TEAL, label="4 elements, nodes")
    curve_axes(ax, ylabel=r"$w\ [\mathrm{mm}]$"); ax.set_xlim(0, L); ax.legend(frameon=False, fontsize=12, loc="lower left")
    ax = axs[1]
    ax.axhline(0, color=INK, lw=1)
    ax.plot(xs, (f2["w"] - ex["w"]) * 1e6, color=MAROON, lw=2.4, label="2 elements")
    ax.plot(xs, (f4["w"] - ex["w"]) * 1e6, color=TEAL, lw=2.4, label="4 elements")
    emax = (-Q * 2.0 ** 4 / (384 * EI)) * 1e6
    ax.annotate(rf"$-qL_e^4/384EI={emax:.2f}\ \mu\mathrm{{m}}$", (1.0, emax), (0.1, emax + 1.0), fontsize=12, color=MAROON, arrowprops=dict(arrowstyle="-", color=MAROON, lw=1))
    curve_axes(ax, ylabel=r"$w_h-w\ [\mu\mathrm{m}]$"); ax.set_xlim(0, L); ax.set_ylim(-0.3, 5.0); ax.legend(frameon=False, fontsize=12, loc="upper right")
    fig.tight_layout(w_pad=2)
    return save_svg(fig, OUT / "fig_we_w.svg", "fig_we_w", "Worked Example 3.1: the two-element deflection lies on the exact curve, exact at the nodes; the error between the nodes is at most 3.13 micrometres with two elements and 0.20 with four")


rep.append(fig_we_w())


# ---- 11 · Worked Example 3.1: M and V, EI d^2w/dx^2 against the end forces {b} ---------------------------------
def fig_we_MV(f=1.0):
    """f < 1 draws a slide variant <name>_s: the same drawing on a smaller canvas, so the text is larger relative to it"""
    sfx = "" if f == 1.0 else "_s"
    xs = np.linspace(0, L, 401); ex = fb.cantilever_exact(xs, L, EI, Q, PT)
    slide = f != 1.0
    fig, axs = plt.subplots(1, 2, figsize=(10.0 * f, 3.4 * f * (1.25 if slide else 1.0)))
    axs[0].plot(xs, ex["M"], color=NAVY, lw=2.6, label="exact")
    axs[1].plot(xs, ex["V"], color=NAVY, lw=2.6, label="exact")
    for e in range(2):
        x0, x1 = R2["x"][e], R2["x"][e + 1]; xe = np.linspace(x0 + 1e-9, x1 - 1e-9, 41); fe = fb.fe_field(R2, xe); b = R2["b"][e]
        axs[0].plot(xe, fe["M"], "--", color=MAROON, lw=2.2, label=(r"FE field: $EI\,d^2w_h/dx^2$, $EI\,d^3w_h/dx^3$" if slide else r"$EI\,d^2w_h/dx^2$") if e == 0 else None)
        axs[1].plot(xe, fe["V"], "--", color=MAROON, lw=2.2, label=r"$EI\,d^3w_h/dx^3$" if e == 0 else None)
        axs[0].plot([x0, x1], [-b[1], b[3]], "s", ms=9, color=TEAL, label=r"from $\{b\}$" if e == 0 else None)
        axs[1].plot([x0, x1], [b[0], -b[2]], "s", ms=9, color=TEAL, label=r"from $\{b\}$" if e == 0 else None)
    curve_axes(axs[0], ylabel=r"$M\ [\mathrm{kN\,m}]$"); curve_axes(axs[1], ylabel=r"$V\ [\mathrm{kN}]$")
    axs[1].set_ylim(3, 15)
    for ax in axs:
        ax.set_xlim(0, L)
    if slide:   # one legend above both plots: the slide is read from a distance
        fig.legend(*axs[0].get_legend_handles_labels(), frameon=False, fontsize=12, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0), handlelength=1.6, columnspacing=1.0)
        fig.tight_layout(w_pad=1.5, rect=(0, 0, 1, 0.91))
    else:
        axs[0].legend(frameon=False, fontsize=12, loc="lower right"); axs[1].legend(frameon=False, fontsize=12, loc="upper right")
        fig.tight_layout(w_pad=2)
    return save_svg(fig, OUT / f"fig_we_MV{sfx}.svg", f"fig_we_MV{sfx}", "Worked Example 3.1, two elements: EI d^2w/dx^2 is linear in each element and gives -35.33 instead of -36 kNm at the wall; EI d^3w/dx^3 is constant, 11 and 7 kN; the end forces from {b} lie exactly on the exact moment and shear diagrams")


rep.append(fig_we_MV())


# ---- 12 · mesh study at the wall: EI d^2w/dx^2 and EI d^3w/dx^3 converge, {b} exact -----------------------------
def fig_conv():
    ns = [1, 2, 4, 8, 16]; ex0 = fb.cantilever_exact([0.0], L, EI, Q, PT)
    eM, eV = [], []
    for n in ns:
        r = fb.beam_fem(np.linspace(0, L, n + 1), EI, {1: "fixed"}, udl=Q, point_loads=[(L, PT)])
        f = fb.fe_field(r, [0.0]); eM.append(abs(f["M"][0] - ex0["M"][0])); eV.append(abs(f["V"][0] - ex0["V"][0]))
    fig, ax = plt.subplots(figsize=(6.4, 3.5))
    ax.loglog(ns, eM, "-o", color=MAROON, lw=2, ms=8, label=r"$|EI\,d^2w_h/dx^2-M|$ at $x=0$, kNm")
    ax.loglog(ns, eV, "-s", color=TEAL, lw=2, ms=8, label=r"$|EI\,d^3w_h/dx^3-V|$ at $x=0$, kN")
    ax.set_xticks(ns); ax.set_xticklabels([str(n) for n in ns]); ax.minorticks_off()
    curve_axes(ax, xlabel="number of elements", ylabel="error at the wall")
    ax.text(3.2, eM[2] * 0.55, "slope 2", fontsize=12, color=MAROON); ax.text(3.2, eV[2] * 1.35, "slope 1", fontsize=12, color=TEAL)
    ax.legend(frameon=False, fontsize=12, loc="lower left")
    return save_svg(fig, OUT / "fig_conv.svg", "fig_conv", "Cantilever of Worked Example 3.1: the error of EI d^2w/dx^2 at the wall falls as the square of the element size and that of EI d^3w/dx^3 as the element size; the end forces from {b} are exact on every mesh")


rep.append(fig_conv())


# ---- 13-14 · Example 1: a point load inside one element -------------------------------------------------------
LS, AP, PP = 6.0, 2.0, -20.0
RP = fb.beam_fem([0.0, LS], EI, {1: "pin", 2: "pin"}, point_loads=[(AP, PP)])


def fig_y1():
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    ax.set_xlim(-0.6, 7.0); ax.set_ylim(-1.35, 1.35); ax.set_aspect("equal"); ax.axis("off")
    s = 1.05
    beam_body(ax, 0, LS * s); pin(ax, 0, -0.08); pin(ax, LS * s, -0.08, roller=True)
    arrow(ax, (AP * s, 1.2), (AP * s, 0.1), color=MAROON, lw=3, ms=18); ax.text(AP * s + 0.15, 0.95, r"$20\ \mathrm{kN}$", ha="left", va="center", fontsize=15, color=MAROON)
    dim(ax, (0, -0.85), (AP * s, -0.85), r"$2\ \mathrm{m}$", fontsize=14); dim(ax, (AP * s, -0.85), (LS * s, -0.85), r"$4\ \mathrm{m}$", fontsize=14)
    node(ax, 0, 0.42, "1", r=0.17, fontsize=11, color=MAROON); node(ax, LS * s, 0.42, "2", r=0.17, fontsize=11, color=MAROON)
    return save_svg(fig, OUT / "fig_y1.svg", "fig_y1", "Example 1: simply supported beam 6 m long, pinned at the left and on a roller at the right, a 20 kN point load down at 2 m from the left; one element between nodes 1 and 2")


def fig_y1_w():
    xs = np.linspace(0, LS, 301); fe = fb.fe_field(RP, xs); rc = fb.recover(RP, xs)
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    ax.plot(xs, rc["w"] * 1e3, color=NAVY, lw=2.6, label=r"exact = recovered from $\{b\}$")
    ax.plot(xs, fe["w"] * 1e3, "--", color=MAROON, lw=2.4, label=r"FE field $N_i\,d_i$, 1 element")
    w_fe, w_rc = fb.fe_field(RP, [AP])["w"][0], fb.recover(RP, [AP])["w"][0]
    ax.plot([AP], [w_rc * 1e3], "o", ms=8, color=NAVY); ax.plot([AP], [w_fe * 1e3], "o", ms=8, color=MAROON, mfc="none", mew=2)
    ax.annotate(f"{w_rc * 1e3:.3f} mm", (AP, w_rc * 1e3), (0.2, -3.25), fontsize=12, color=NAVY, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1))
    ax.annotate(f"{w_fe * 1e3:.3f} mm", (AP, w_fe * 1e3), (2.45, -1.35), fontsize=12, color=MAROON, arrowprops=dict(arrowstyle="-", color=MAROON, lw=1))
    curve_axes(ax, ylabel=r"$w\ [\mathrm{mm}]$"); ax.set_xlim(0, LS); ax.set_ylim(-3.75, 0.3)
    ax.legend(frameon=False, fontsize=11, loc="lower right")
    return save_svg(fig, OUT / "fig_y1_w.svg", "fig_y1_w", "Example 1: deflection of the simply supported beam with one element; the cubic field from the two nodal rotations gives -2.075 mm under the load, the exact deflection recovered from the end forces is -2.667 mm")


rep.append(fig_y1()); rep.append(fig_y1_w())


# ---- 15-16 · Example 2: a propped beam with an overhang ------------------------------------------------------
EI2, QY, PY = 200e6 * 2e-4, -12.0, -10.0
RY = fb.beam_fem([0, 5, 7], EI2, {1: "fixed", 2: "roller"}, udl=[QY, 0.0], point_loads=[(7.0, PY)])


def fig_y2():
    fig, ax = plt.subplots(figsize=(7.6, 2.9))
    ax.set_xlim(-0.7, 7.6); ax.set_ylim(-1.45, 1.45); ax.set_aspect("equal"); ax.axis("off")
    s = 0.95
    wall(ax, 0, -0.55, 0.55); beam_body(ax, 0, 7 * s); pin(ax, 5 * s, -0.08, roller=True)
    udl_down(ax, 0.05, 5 * s - 0.05, 0.62, 0.1, n=10)
    ax.text(2.5 * s, 0.7, r"$12\ \mathrm{kN\,m^{-1}}$", ha="center", va="bottom", fontsize=15, color=TEAL)
    arrow(ax, (7 * s, 1.25), (7 * s, 0.1), color=MAROON, lw=3, ms=18); ax.text(7 * s - 0.15, 1.05, r"$10\ \mathrm{kN}$", ha="right", va="center", fontsize=15, color=MAROON)
    for k, xn in enumerate([0, 5 * s, 7 * s]):
        node(ax, xn + (0.32 if k < 2 else 0), (-0.42, 0.42, -0.42)[k], str(k + 1), r=0.16, fontsize=11, color=MAROON)
    dim(ax, (0, -0.95), (5 * s, -0.95), r"$5\ \mathrm{m}$", fontsize=14); dim(ax, (5 * s, -0.95), (7 * s, -0.95), r"$2\ \mathrm{m}$", fontsize=14)
    return save_svg(fig, OUT / "fig_y2.svg", "fig_y2", "Example 2: beam fixed at the left, on a roller at 5 m and overhanging 2 m; uniform load 12 kN/m down on the 5 m span and 10 kN down at the free end; nodes 1, 2, 3")


def fig_y2_M():
    xs = np.linspace(0, 7, 1401); rc = fb.recover(RY, xs)
    fig, ax = plt.subplots(figsize=(6.8, 3.4))
    ax.axhline(0, color=INK, lw=1)
    ax.plot(xs, rc["M"], color=NAVY, lw=2.6, label=r"exact, by statics from $\{b\}$")
    for e in range(2):
        xe = np.linspace(RY["x"][e] + 1e-9, RY["x"][e + 1] - 1e-9, 41)
        ax.plot(xe, fb.fe_field(RY, xe)["M"], "--", color=MAROON, lw=2.2, label=r"$EI\,d^2w_h/dx^2$" if e == 0 else None)
    i = np.argmax(rc["M"][:1001])
    ax.annotate(f"{rc['M'][i]:.2f} kNm at x = {xs[i]:.3f} m", (xs[i], rc["M"][i]), (0.15, 16.2), fontsize=12, color=NAVY, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1))
    m0, m5 = fb.recover(RY, [0.0, 5.0])["M"]
    ax.annotate(f"{m0:.1f}", (0, m0), (0.25, -26.0), fontsize=12, color=NAVY)
    ax.annotate(f"{m5:.1f}", (5, m5), (5.2, -22.0), fontsize=12, color=NAVY)
    curve_axes(ax, ylabel=r"$M\ [\mathrm{kN\,m}]$ (sagging $+$)"); ax.set_xlim(0, 7); ax.set_ylim(-31, 20)
    ax.legend(frameon=False, fontsize=12, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    return save_svg(fig, OUT / "fig_y2_M.svg", "fig_y2_M", "Example 2: bending moment diagram, hogging -27.5 kNm at the wall and -20 kNm over the roller, largest sagging 13.84 kNm at 2.625 m; EI d^2w/dx^2 of one element in the span is a straight line far from it, in the overhang it is exact")


rep.append(fig_y2()); rep.append(fig_y2_M())

# slide variants for the deck (build_b3.py): larger text when projected
rep += [fig_slice(0.66), fig_supports(0.58), fig_interp(0.62), fig_eqload(0.68), fig_we_MV(0.64),
        fig_we(0.6), fig_hermite(0.7), fig_assembly(0.5)]

for r in rep:
    print(r)
