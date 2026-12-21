"""Figures for Plane Truss and Frame, Part 2: the plane frame (SVG, text as paths). Run: python3 figs_frame.py
Numbers come from code/fe_frame.py, imported directly, so a figure never disagrees with the code.
Signs as in fe_frame.py: q across a member positive along +y'; N tension +, V = dM/dx, M sagging + (tension on the
-y' face: the underside of a member with beta = 0, the right-hand face of a column going up). Bending moment
diagrams are drawn on the tension side."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_frame as ff

plt.rcParams["svg.hashsalt"] = "seaa4243-frame"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_frame"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
GREEN = "#2E7D5B"
MEM = "#33415C"
PURPLE = "#6B4C9A"
MFILL = "#E8B4BC"      # bending moment fill
VFILL = "#B9D3E8"      # shear fill
NFILL = "#C9E3D3"      # axial fill

# ---- the code's numbers ----------------------------------------------------------------------
E, A, I = 200e6, 0.04, 1.333e-4
WE = ff.we42_model()
R = ff.solve_frame(**WE, L=[5.0, 4.0], beta=[90.0, 0.0])
xm2, Mm2, _, _ = ff.moment_extremes(R, 2)
Lb, qq = 4.0, 5.0
PROP = {"nodes": [(0.0, 0.0), (Lb, 0.0)], "members": [(1, 2)], "E": E, "A": 0.04, "I": I,
        "fixed": [1, 2, 3, 5], "loads": {}, "member_loads": {1: [("uniform", -qq)]}}
RP = ff.solve_frame(**PROP)
H, hh, span = 10.0, 5.0, 4.0
Ic, Ib = 1.333e-4, 2 * 1.333e-4
PORT = {"nodes": [(0.0, 0.0), (0.0, hh), (span, hh), (span, 0.0)], "members": [(1, 2), (2, 3), (4, 3)],
        "E": E, "A": 0.04 * 1e4, "I": [Ic, Ib, Ic], "loads": {4: H}, "member_loads": {}}
RF = ff.solve_frame(**PORT, fixed=[1, 2, 3, 10, 11, 12])
PF = ff.portal_fixed_exact(H, hh, span, E, Ic, Ib)
X2N = [(0.0, 0.0), (0.0, 4.0), (6.0, 4.0)]; X2M = [(1, 2), (2, 3)]
X2 = ff.solve_frame(X2N, X2M, E=200e6, A=0.01, I=2e-4, fixed=[1, 2, 3, 7, 8, 9], loads={4: 15.0},
                    member_loads={2: [("uniform", -12.0)]})
X3N = [(0.0, 0.0), (4.0, 3.0)]
X3 = ff.solve_frame(X3N, [(1, 2)], E=200e6, A=0.01, I=1e-4, fixed=[1, 2, 3, 4, 5], loads={},
                    member_loads={1: [("global", 0.0, -6.0)]})


def mn(v, fmt="{:.2f}"):
    """a number with a true minus sign (and no −0.00)"""
    t = fmt.format(v + 0.0)
    if t.startswith("-") and float(t) == 0:
        t = t[1:]
    return t.replace("-", "−")


# ---- drawing helpers ---------------------------------------------------------------------------
def member(ax, p, q, lw=5.0, color=MEM, ls="-", z=2):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)


def jnode(ax, x, y, label=None, r=0.16, fs=12, color=MAROON):
    node(ax, x, y, label, r=r, color=color, fontsize=fs)


def ebox(ax, x, y, label, fs=13):
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=NAVY, zorder=7,
            bbox=dict(boxstyle="square,pad=0.22", facecolor=LIGHT, edgecolor=NAVY, lw=1.2))


def pin(ax, x, y, s=0.3):
    """pin under (x, y)"""
    ax.add_patch(Polygon([(x, y), (x - 0.8 * s, y - 1.2 * s), (x + 0.8 * s, y - 1.2 * s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    g = y - 1.2 * s
    ax.plot([x - 1.4 * s, x + 1.4 * s], [g, g], color=NAVY, lw=1.8)
    for xx in np.linspace(x - 1.3 * s, x + 1.0 * s, 6):
        ax.plot([xx, xx + 0.4 * s], [g - 0.4 * s, g], color=NAVY, lw=1.0)


def roller(ax, x, y, s=0.3):
    ax.add_patch(Polygon([(x, y), (x - 0.8 * s, y - 1.0 * s), (x + 0.8 * s, y - 1.0 * s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    for xx in (x - 0.5 * s, x, x + 0.5 * s):
        ax.add_patch(Circle((xx, y - 1.0 * s - 0.16 * s), 0.16 * s, facecolor=LIGHT, edgecolor=NAVY, lw=1.3, zorder=3))
    g = y - 1.32 * s
    ax.plot([x - 1.4 * s, x + 1.4 * s], [g, g], color=NAVY, lw=1.8)
    for xx in np.linspace(x - 1.3 * s, x + 1.0 * s, 6):
        ax.plot([xx, xx + 0.4 * s], [g - 0.4 * s, g], color=NAVY, lw=1.0)


def fixed(ax, x, y, side="down", s=0.42):
    """a clamp: a hatched wall below (side='down'), to the right ('right') or to the left ('left') of (x, y)"""
    if side == "down":
        ax.plot([x - s, x + s], [y, y], color=NAVY, lw=2.6, zorder=3)
        for xx in np.linspace(x - s, x + s - 0.2 * s, 6):
            ax.plot([xx, xx + 0.28 * s], [y - 0.35 * s, y], color=NAVY, lw=1.1)
    else:
        sg = 1 if side == "right" else -1
        ax.plot([x, x], [y - s, y + s], color=NAVY, lw=2.6, zorder=3)
        for yy in np.linspace(y - s, y + s - 0.2 * s, 6):
            ax.plot([x, x + sg * 0.35 * s], [yy, yy + 0.28 * s], color=NAVY, lw=1.1)


def pin_up(ax, x, y, s=0.3):
    """a pin above (x, y) hanging from a ceiling"""
    ax.add_patch(Polygon([(x, y), (x - 0.8 * s, y + 1.2 * s), (x + 0.8 * s, y + 1.2 * s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    g = y + 1.2 * s
    ax.plot([x - 1.4 * s, x + 1.4 * s], [g, g], color=NAVY, lw=1.8)
    for xx in np.linspace(x - 1.3 * s, x + 1.0 * s, 6):
        ax.plot([xx, xx + 0.4 * s], [g, g + 0.4 * s], color=NAVY, lw=1.0)


def couple(ax, x, y, r=0.32, ccw=True, color=TEAL, lw=1.8, ms=12, t0=None, t1=None):
    """curved arrow about (x, y) from angle t0 to t1 (degrees)"""
    if t0 is None:
        t0, t1 = (-30, 210) if ccw else (210, -30)
    t = np.radians(np.linspace(t0, t1, 60))
    xs, ys = x + r * np.cos(t), y + r * np.sin(t)
    ax.plot(xs[:-3], ys[:-3], color=color, lw=lw, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((xs[-6], ys[-6]), (xs[-1], ys[-1]), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0))


def udl(ax, p, q, ncount=9, h=0.55, color=TEAL, side=1):
    """uniform load drawn as arrows pointing onto the member p -> q from the side `side` (+1: +y' side)"""
    p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]) * side
    ax.plot([p[0] + h * n[0], q[0] + h * n[0]], [p[1] + h * n[1], q[1] + h * n[1]], color=color, lw=1.5)
    for k in np.linspace(0, 1, ncount):
        b = p + k * (q - p)
        arrow(ax, tuple(b + h * n), tuple(b + 0.04 * n), color=color, lw=1.4, ms=9)


def vudl(ax, x0, x1, ytop, ybase, ncount=9, color=TEAL):
    """vertical downward uniform load over x0..x1, arrows from ytop down to the member line ybase(x)"""
    xs = np.linspace(x0, x1, ncount)
    ax.plot([x0, x1], [ytop + ybase(x0), ytop + ybase(x1)], color=color, lw=1.5)
    for xx in xs:
        arrow(ax, (xx, ytop + ybase(xx)), (xx, ybase(xx) + 0.05), color=color, lw=1.4, ms=9)


def dofs3(ax, x, y, lx, ly, lt, ln=0.62, fs=13, color=TEAL, off=0.18, r=0.36, t0=20, t1=250, lt_at=None, sx=0.0, sy=0.0, lo=0.34):
    """global dofs at a node: x arrow, y arrow and an anticlockwise rotation, labelled; sx shifts the y arrow
    sideways and sy the x arrow up or down (where an arrow would lie on a member)"""
    arrow(ax, (x + off, y + sy), (x + off + ln, y + sy), color=color, lw=1.7, ms=12)
    ax.text(x + off + ln + 0.06, y + sy, lx, ha="left", va="center", fontsize=fs, color=color)
    arrow(ax, (x + sx, y + off), (x + sx, y + off + ln), color=color, lw=1.7, ms=12)
    ax.text(x + sx, y + off + ln + 0.06, ly, ha="center", va="bottom", fontsize=fs, color=color)
    couple(ax, x, y, r=r, color=color, t0=t0, t1=t1)
    a = np.radians(lt_at if lt_at is not None else (t0 + t1) / 2)
    ax.text(x + (r + lo) * np.cos(a), y + (r + lo) * np.sin(a), lt, ha="center", va="center", fontsize=fs, color=color)


def diagram(ax, res, e, f, scale, fill, edge, side=-1, labels=(), fs=11, fmt="{:.2f}", n=81, lab_off=0.18, z=1):
    """ordinates f(x) of member e drawn perpendicular to it: side=-1 puts positive values on the -y' face
    (the tension side of a sagging moment), side=+1 on the +y' face. labels: [(x, ha, va, dx, dy)]."""
    i, j = res["members"][e - 1]; p1 = np.array(res["nodes"][i - 1]); c, s, L = res["c"][e - 1], res["s"][e - 1], res["L"][e - 1]
    x = np.linspace(0, L, n); v = f(x)
    nrm = np.array([-s, c]) * side
    X = p1[0] + c * x + nrm[0] * scale * v; Y = p1[1] + s * x + nrm[1] * scale * v
    ax.fill(np.r_[p1[0] + c * x, X[::-1]], np.r_[p1[1] + s * x, Y[::-1]], color=fill, alpha=0.85, lw=0, zorder=z)
    ax.plot(X, Y, color=edge, lw=1.5, zorder=z + 1)
    for (xl, ha, va, dx, dy) in labels:
        vl = float(f(np.array([xl]))[0])
        px = p1[0] + c * xl + nrm[0] * scale * vl; py = p1[1] + s * xl + nrm[1] * scale * vl
        ax.text(px + dx, py + dy, mn(vl, fmt), ha=ha, va=va, fontsize=fs, color=edge, zorder=8)


def Mf(res, e):
    return lambda x: ff.member_actions(res, e, x)[2]


def Vf(res, e):
    return lambda x: ff.member_actions(res, e, x)[1]


def Nf(res, e):
    return lambda x: ff.member_actions(res, e, x)[0]


def frame_lines(ax, res, lw=4.0, color=MEM):
    for (i, j) in res["members"]:
        member(ax, res["nodes"][i - 1], res["nodes"][j - 1], lw=lw, color=color)


# ---- §1 a plane frame (text Fig. 4.7) ----------------------------------------------------------
def fig_typical():
    fig, ax = plt.subplots(figsize=(6.8, 4.6))
    ax.set_xlim(-4.2, 8.6); ax.set_ylim(-1.0, 7.6); ax.set_aspect("equal"); ax.axis("off")
    # after text Fig. 4.7: two beams, an inclined leg clamped at its foot, a middle column on a roller, a right column on a pin
    pts = {"leg": (-2.6, 0), "b": (0, 3.2), "c": (0, 6.2), "m0": (3, 0), "m1": (3, 3.2), "m2": (3, 6.2),
           "d": (6, 0), "e": (6, 3.2), "f": (6, 6.2)}
    for p, q in (("leg", "b"), ("b", "c"), ("b", "m1"), ("m1", "e"), ("c", "m2"), ("m2", "f"),
                 ("m0", "m1"), ("m1", "m2"), ("d", "e"), ("e", "f")):
        member(ax, pts[p], pts[q])
    # rigid joints: filled squares (a pin would be an open circle)
    for k in ("b", "c", "m1", "m2", "e", "f"):
        x, y = pts[k]
        ax.add_patch(Rectangle((x - 0.13, y - 0.13), 0.26, 0.26, facecolor=NAVY, edgecolor=NAVY, lw=1.0, zorder=5))
    fixed(ax, -2.6, -0.03); roller(ax, 3, -0.02); pin(ax, 6, -0.02)
    # a distributed load q(x) on the roof beam
    xs = np.linspace(0.0, 6.0, 9); hs = 0.35 + 0.6 * np.sin(np.pi * xs / 6)
    ax.plot(xs, 6.25 + hs, color=TEAL, lw=1.5)
    for xx, hv in zip(xs, hs):
        arrow(ax, (xx, 6.25 + hv), (xx, 6.3), color=TEAL, lw=1.3, ms=9)
    ax.text(3.0, 7.35, r"$q(x)$", ha="center", fontsize=15, color=TEAL)
    arrow(ax, (-1.6, 6.2), (-0.2, 6.2), color=MAROON, lw=2.6, ms=16); ax.text(-1.75, 6.2, r"$P_2$", ha="right", va="center", fontsize=15, color=MAROON)
    arrow(ax, (-1.6, 3.2), (-0.2, 3.2), color=MAROON, lw=2.6, ms=16); ax.text(-1.75, 3.2, r"$P_1$", ha="right", va="center", fontsize=15, color=MAROON)
    ax.text(-1.0, 1.25, "inclined\nmember", ha="left", va="center", fontsize=11, color=INK)
    ax.text(6.4, 4.7, "\u25A0 rigid joints:\nmembers bend,\nstretch and\nshorten", fontsize=11, color=INK, va="center")
    ax.text(-2.6, -0.75, "fixed", ha="center", fontsize=10.5, color=GREY)
    ax.text(3.75, -0.62, "roller", ha="left", fontsize=10.5, color=GREY)
    ax.text(6.75, -0.62, "pin", ha="left", fontsize=10.5, color=GREY)
    return save_svg(fig, OUT / "fig_typical.svg", "fig_typical", "A plane frame after text Fig. 4.7: two beams joined rigidly to an inclined leg clamped at its foot, a middle column on a roller and a right column on a pin, with a distributed load q(x) on the roof beam and two lateral loads P1 and P2")


rep.append(fig_typical())


# ---- §1 the beam-column element = bar + beam (text Fig. 4.8) -----------------------------------
def fig_bc():
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    ax.set_xlim(-1.2, 8.8); ax.set_ylim(-0.9, 6.0); ax.set_aspect("equal"); ax.axis("off")
    L = 5.0; x0 = 1.0
    def body(y, fc):
        ax.add_patch(Rectangle((x0, y - 0.09), L, 0.18, facecolor=fc, edgecolor=NAVY, lw=1.6, zorder=2))
        for xx, lab in ((x0, "1"), (x0 + L, "2")):
            jnode(ax, xx, y, lab, r=0.16, fs=10)
    # bar
    y = 5.0; body(y, "#E4EBF3")
    for xx, lab in ((x0, r"$d^\prime_1$"), (x0 + L, r"$d^\prime_4$")):
        arrow(ax, (xx + 0.2, y + 0.45), (xx + 0.95, y + 0.45), color=GREEN, lw=1.8, ms=12); ax.text(xx + 1.0, y + 0.45, lab, va="center", fontsize=14, color=GREEN)
    ax.text(x0 - 0.3, y, "bar", ha="right", va="center", fontsize=13, color=INK)
    ax.text(x0 + L + 1.95, y, r"$EA/L$", ha="left", va="center", fontsize=13, color=GREEN)
    ax.text(x0 + L / 2, 4.35, "+", ha="center", va="center", fontsize=22, color=INK)
    # beam
    y = 3.1; body(y, "#E4EBF3")
    for xx, lv, lt in ((x0, r"$d^\prime_2$", r"$d^\prime_3$"), (x0 + L, r"$d^\prime_5$", r"$d^\prime_6$")):
        arrow(ax, (xx, y + 0.2), (xx, y + 0.9), color=TEAL, lw=1.8, ms=12); ax.text(xx + 0.08, y + 0.95, lv, ha="left", va="bottom", fontsize=14, color=TEAL)
        couple(ax, xx, y, r=0.42, color=MAROON, t0=-60, t1=60 + 180 * 0 + 90)
        ax.text(xx + 0.62, y - 0.42, lt, ha="left", va="center", fontsize=14, color=MAROON)
    ax.text(x0 - 0.3, y, "beam", ha="right", va="center", fontsize=13, color=INK)
    ax.text(x0 + L + 1.95, y, r"$EI/L^3$", ha="left", va="center", fontsize=13, color=TEAL)
    ax.text(x0 + L / 2, 2.2, r"$\Downarrow$", ha="center", va="center", fontsize=22, color=INK)
    # beam-column
    y = 0.6; body(y, FILL)
    for xx, la, lv, lt in ((x0, r"$d^\prime_1$", r"$d^\prime_2$", r"$d^\prime_3$"), (x0 + L, r"$d^\prime_4$", r"$d^\prime_5$", r"$d^\prime_6$")):
        arrow(ax, (xx + 0.2, y + 0.42), (xx + 0.95, y + 0.42), color=GREEN, lw=1.8, ms=12); ax.text(xx + 1.0, y + 0.42, la, va="center", fontsize=14, color=GREEN)
        arrow(ax, (xx, y + 0.2), (xx, y + 0.95), color=TEAL, lw=1.8, ms=12); ax.text(xx - 0.08, y + 1.0, lv, ha="right", va="bottom", fontsize=14, color=TEAL)
        couple(ax, xx, y, r=0.42, color=MAROON, t0=-60, t1=150)
        ax.text(xx + 0.62, y - 0.42, lt, ha="left", va="center", fontsize=14, color=MAROON)
    ax.text(x0 - 0.3, y, "beam-column", ha="right", va="center", fontsize=13, color=INK)
    ax.text(x0 + L + 1.95, y, "6 dofs", ha="left", va="center", fontsize=13, color=INK)
    arrow(ax, (x0 + L / 2 - 0.9, -0.55), (x0 + L / 2 + 0.6, -0.55), color=INK, lw=1.2, ms=10); ax.text(x0 + L / 2 + 0.68, -0.55, r"$x'$", va="center", fontsize=13, color=INK)
    return save_svg(fig, OUT / "fig_bc.svg", "fig_bc", "The bar element (axial dofs d'1 and d'4) plus the beam element (transverse dofs d'2, d'5 and rotations d'3, d'6) make the beam-column element with three dofs at each node")


rep.append(fig_bc())


# ---- §3 the inclined beam-column: local and global dofs (text Fig. 4.9) ---------------------------
def fig_incl():
    fig, axs = plt.subplots(1, 2, figsize=(10.6, 4.6), gridspec_kw={"width_ratios": [1.55, 1]})
    ax = axs[0]; ax.set_xlim(-0.9, 7.3); ax.set_ylim(-0.9, 5.4); ax.set_aspect("equal"); ax.axis("off")
    b = np.radians(32.0); c, s = np.cos(b), np.sin(b)
    p1 = np.array([0.9, 0.9]); L = 5.0; p2 = p1 + L * np.array([c, s])
    member(ax, p1, p2, lw=6)
    t = np.array([c, s]); n = np.array([-s, c])
    for p, lab, ls in ((p1, "1", ("1", "2", "3")), (p2, "2", ("4", "5", "6"))):
        jnode(ax, *p, lab, r=0.17, fs=11)
        # global (teal): x, y
        arrow(ax, tuple(p + [0.2, 0]), tuple(p + [0.95, 0]), color=TEAL, lw=1.7, ms=12)
        ax.text(*(p + [1.0, -0.02]), rf"$d_{ls[0]}$", ha="left", va="center", fontsize=13, color=TEAL)
        arrow(ax, tuple(p + [0, -0.2]), tuple(p + [0, -0.95]), color=TEAL, lw=1.7, ms=12, style="<|-")
        ax.text(*(p + [0.1, -0.95]), rf"$d_{ls[1]}$", ha="left", va="center", fontsize=13, color=TEAL)
        # local (maroon): along and across
        arrow(ax, tuple(p + 0.25 * t + 0.42 * n), tuple(p + 1.05 * t + 0.42 * n), color=MAROON, lw=1.7, ms=12)
        ax.text(*(p + 1.12 * t + 0.42 * n), rf"$d^\prime_{ls[0]}$", ha="left", va="center", fontsize=13, color=MAROON)
        arrow(ax, tuple(p - 0.3 * t + 0.2 * n), tuple(p - 0.3 * t + 0.95 * n), color=MAROON, lw=1.7, ms=12)
        ax.text(*(p - 0.3 * t + 1.02 * n), rf"$d^\prime_{ls[1]}$", ha="center", va="bottom", fontsize=13, color=MAROON)
        couple(ax, *p, r=0.42, color=GREY, t0=200, t1=330)
        ax.text(*(p + ([-0.12, -0.62] if lab == "1" else [0.75, -0.62])), rf"$d_{ls[2]}=d^\prime_{ls[2]}$", ha="right" if lab == "1" else "left", va="center", fontsize=12, color=GREY)
    # axes and beta
    o = np.array([-0.5, -0.5])
    arrow(ax, tuple(o), tuple(o + [1.1, 0]), color=INK, lw=1.2, ms=10); ax.text(*(o + [1.16, 0]), r"$x$", va="center", fontsize=13, color=INK)
    arrow(ax, tuple(o), tuple(o + [0, 1.1]), color=INK, lw=1.2, ms=10); ax.text(*(o + [0, 1.16]), r"$y$", ha="center", va="bottom", fontsize=13, color=INK)
    m0 = p1 + 0.38 * L * t
    ax.plot([m0[0], m0[0] + 1.5], [m0[1], m0[1]], color=GREY, lw=1, ls="--")
    th = np.linspace(0, b, 30); ax.plot(m0[0] + 1.15 * np.cos(th), m0[1] + 1.15 * np.sin(th), color=INK, lw=1.2)
    ax.text(m0[0] + 1.3, m0[1] + 0.25, r"$\beta$", fontsize=14, color=INK)
    m = p1 + 0.55 * L * t
    ax.text(*(m + 0.4 * n), r"$x'$", ha="center", va="center", fontsize=13, color=INK)
    # projection (b): d'1 = d1 cos + d2 sin
    ax = axs[1]; ax.set_xlim(-0.6, 4.4); ax.set_ylim(-0.9, 3.8); ax.set_aspect("equal"); ax.axis("off")
    d1v, d2v = 2.6, 1.6; P = np.array([d1v, d2v]); O = np.array([0.0, 0.0])
    arrow(ax, (0, 0), (d1v, 0), color=TEAL, lw=2, ms=13); ax.text(d1v / 2, -0.3, r"$d_1$", ha="center", va="top", fontsize=14, color=TEAL)
    arrow(ax, (d1v, 0), (d1v, d2v), color=TEAL, lw=2, ms=13); ax.text(d1v + 0.12, d2v / 2, r"$d_2$", ha="left", va="center", fontsize=14, color=TEAL)
    ax.plot([0, 3.8 * c], [0, 3.8 * s], color=MEM, lw=4, solid_capstyle="round")
    proj = (P @ t) * t
    arrow(ax, (0, 0), tuple(proj), color=MAROON, lw=2.6, ms=15)
    ax.plot([P[0], proj[0]], [P[1], proj[1]], color=GREY, lw=1, ls="--")
    th = np.linspace(0, b, 30); ax.plot(0.9 * np.cos(th), 0.9 * np.sin(th), color=INK, lw=1.2); ax.text(1.0, 0.18, r"$\beta$", fontsize=13, color=INK)
    ax.text(0.2, 3.35, r"$d^\prime_1=d_1\cos\beta+d_2\sin\beta$", fontsize=14, color=MAROON)
    ax.text(0.2, 2.75, r"$d^\prime_2=-d_1\sin\beta+d_2\cos\beta$", fontsize=14, color=MAROON)
    return save_svg(fig, OUT / "fig_incl.svg", "fig_incl", "An inclined beam-column at angle beta: global dofs d1, d2 along x and y and local dofs d'1, d'2 along and across the member at each node; the rotations are the same in both axes. The local axial dof is the projection d1 cos beta + d2 sin beta")


rep.append(fig_incl())


# ---- §4 Worked Example 4.2 (text Fig. 4.10) --------------------------------------------------------
def fig_we():
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 5.0))
    ax = axs[0]; ax.set_xlim(-1.9, 5.6); ax.set_ylim(-1.5, 6.6); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (0, 5)); member(ax, (0, 5), (4, 5))
    pin(ax, 0, -0.12); fixed(ax, 4.12, 5, side="right", s=0.55)
    ax.add_patch(Circle((0, 0), 0.1, facecolor=LIGHT, edgecolor=NAVY, lw=1.5, zorder=5))
    vudl(ax, 0.05, 3.95, 0.7, lambda x: 5.1 + 0 * x, ncount=9)
    ax.text(2.0, 6.05, r"$5\ \mathrm{kN\,m^{-1}}$", ha="center", fontsize=14, color=TEAL)
    arrow(ax, (-1.7, 5), (-0.12, 5), color=MAROON, lw=2.6, ms=16); ax.text(-1.75, 5.25, r"$10\ \mathrm{kN}$", fontsize=14, color=MAROON)
    dim(ax, (0, -1.15), (4, -1.15), r"$4\ \mathrm{m}$", fontsize=13)
    dim(ax, (-1.2, 0), (-1.2, 5), r"$5\ \mathrm{m}$", side="left", fontsize=13)
    ax.set_title("(a) the frame", fontsize=13, color=INK)
    ax = axs[1]; ax.set_xlim(-1.4, 6.0); ax.set_ylim(-1.5, 6.6); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (0, 5), lw=4); member(ax, (0, 5), (4, 5), lw=4)
    jnode(ax, 0, 0, "1", r=0.2); jnode(ax, 0, 5, "2", r=0.2); jnode(ax, 4, 5, "3", r=0.2)
    ebox(ax, 0.42, 2.5, "1"); ebox(ax, 2.0, 4.55, "2")
    dofs3(ax, 0, 0, r"$D_1$", r"$D_2$", r"$D_3$", t0=195, t1=345, lt_at=250, sx=-0.38, r=0.4)
    dofs3(ax, 0, 5, r"$D_4$", r"$D_5$", r"$D_6$", t0=100, t1=245, lt_at=170, sy=0.38, r=0.4)
    dofs3(ax, 4, 5, r"$D_7$", r"$D_8$", r"$D_9$", t0=200, t1=340, lt_at=270, r=0.4)
    ax.text(0.35, -0.35, "pin", fontsize=11, color=GREY, va="top")
    ax.text(4.75, 4.45, "fixed", fontsize=11, color=GREY, va="top")
    ax.set_title("(b) nodes, elements and dofs", fontsize=13, color=INK)
    return save_svg(fig, OUT / "fig_we.svg", "fig_we", "Worked Example 4.2: a 5 m column pinned at node 1 and a 4 m beam fixed at node 3, with 10 kN sideways at the knee and 5 kN/m down on the beam; nodes 1, 2, 3 carry the dofs D1 to D9")


rep.append(fig_we())


# ---- §4 the assembled [K] of Worked Example 4.2, coloured by element -------------------------------
def fig_Kmap():
    K = R["K"]; n = 9
    fig, ax = plt.subplots(figsize=(7.4, 7.0))
    ax.set_xlim(-0.9, n + 0.2); ax.set_ylim(n + 1.3, -0.95); ax.set_aspect("equal"); ax.axis("off")
    struck = {1, 2, 7, 8, 9}
    for r in range(n):
        for cc in range(n):
            in1 = r < 6 and cc < 6; in2 = r >= 3 and cc >= 3
            fc = "#FFFFFF"
            if in1 and in2: fc = "#D8C8E8"
            elif in1: fc = "#CFE0F0"
            elif in2: fc = "#F6E2B5"
            ax.add_patch(Rectangle((cc, r), 1, 1, facecolor=fc, edgecolor="#AEB8C6", lw=0.8, zorder=1))
            v = K[r, cc] / 1e3
            if abs(v) > 1e-9:
                v = round(v) if abs(v) >= 1000 else float(f"{v:.3g}")   # as the text prints them: 2003, 10.0, 2.56
                t = f"{v:.0f}" if abs(v) >= 100 else (f"{v:.1f}" if abs(v) >= 10 else f"{v:.2f}")
                ax.text(cc + 0.5, r + 0.5, t.replace("-", "−"), ha="center", va="center", fontsize=8.6, color=INK, zorder=3)
    for k in struck:
        ax.add_patch(Rectangle((-0.02, k - 1), n + 0.04, 1, facecolor="#8A94A6", alpha=0.28, lw=0, zorder=2))
        ax.add_patch(Rectangle((k - 1, -0.02), 1, n + 0.04, facecolor="#8A94A6", alpha=0.28, lw=0, zorder=2))
    for k in range(n):
        ax.text(k + 0.5, -0.35, str(k + 1), ha="center", va="center", fontsize=11, color=MAROON if (k + 1) not in struck else GREY)
        ax.text(-0.4, k + 0.5, str(k + 1), ha="center", va="center", fontsize=11, color=MAROON if (k + 1) not in struck else GREY)
    ax.add_patch(Rectangle((0, 0), 6, 6, fill=False, edgecolor=TEAL, lw=2.2, zorder=4))
    ax.add_patch(Rectangle((3, 3), 6, 6, fill=False, edgecolor="#B07A10", lw=2.2, ls="--", zorder=4))
    for x, lab, fc in ((0.0, "element 1", "#CFE0F0"), (2.3, "element 2", "#F6E2B5"), (4.6, "both", "#D8C8E8")):
        ax.add_patch(Rectangle((x, n + 0.4), 0.45, 0.45, facecolor=fc, edgecolor="#AEB8C6", lw=0.8))
        ax.text(x + 0.6, n + 0.62, lab, va="center", fontsize=11, color=INK)
    ax.add_patch(Rectangle((6.3, n + 0.4), 0.45, 0.45, facecolor="#8A94A6", alpha=0.28, lw=0))
    ax.text(6.9, n + 0.62, "struck", va="center", fontsize=11, color=INK)
    return save_svg(fig, OUT / "fig_Kmap.svg", "fig_Kmap", "The 9 by 9 assembled stiffness matrix of Worked Example 4.2 in units of 1000: element 1 fills rows and columns 1 to 6, element 2 fills 4 to 9, they add at node 2 (dofs 4, 5, 6, for example K44 = 2.56 + 2000 = 2003); rows and columns 1, 2, 7, 8 and 9 are struck by the supports")


rep.append(fig_Kmap())


# ---- §5 Worked Example 4.2 solved: deformed shape (text Fig. 4.11) ---------------------------------
def fig_we_def():
    fig, ax = plt.subplots(figsize=(6.0, 5.0))
    ax.set_xlim(-1.4, 5.6); ax.set_ylim(-1.0, 6.6); ax.set_aspect("equal"); ax.axis("off")
    sc = 2500.0
    for e, (i, j) in enumerate(R["members"]):
        p1 = np.array(R["nodes"][i - 1]); c, s, L = R["c"][e], R["s"][e], R["L"][e]
        x = np.linspace(0, L, 81); u, v, _ = ff.member_displacement(R, e + 1, x)
        X = p1[0] + c * (x + sc * u) - s * sc * v; Y = p1[1] + s * (x + sc * u) + c * sc * v
        member(ax, R["nodes"][i - 1], R["nodes"][j - 1], lw=1.4, color=GREY, ls="--")
        ax.plot(X, Y, color=TEAL, lw=3.2, solid_capstyle="round", zorder=3)
    pin(ax, 0, -0.12); fixed(ax, 4.12, 5, side="right", s=0.55)
    for k, (x0, y0) in enumerate(R["nodes"]):
        ax.add_patch(Circle((x0 + sc * R["D"][3 * k], y0 + sc * R["D"][3 * k + 1]), 0.08, facecolor=LIGHT, edgecolor=NAVY, lw=1.4, zorder=5))
    ax.text(0.25, 5.95, r"$D_4=%s$" % mn(R["D"][3] * 1e6, "{:.2f}") + r"$\times10^{-6}$", fontsize=11, color=INK)
    ax.text(0.25, 5.55, r"$D_5=%s$" % mn(R["D"][4] * 1e6, "{:.2f}") + r"$\times10^{-6}$", fontsize=11, color=INK)
    ax.text(0.25, 0.35, r"$D_3=%s$" % mn(R["D"][2] * 1e5, "{:.2f}") + r"$\times10^{-5}$", fontsize=11, color=INK)
    ax.text(1.55, 3.6, r"$D_6=%s$" % mn(R["D"][5] * 1e4, "{:.2f}") + r"$\times10^{-4}$", fontsize=11, color=INK)
    ax.text(-1.3, -0.95, "displacements × 2500, dashed: undeformed; the knee moves only 5 μm", fontsize=9.5, color=GREY)
    return save_svg(fig, OUT / "fig_we_def.svg", "fig_we_def", "Worked Example 4.2 deformed, displacements times 2500: the knee moves 5.25e-6 m sideways and 5.26e-6 m down, the beam sags between the knee and the clamp, the pin rotates anticlockwise by 7.62e-5 rad")


rep.append(fig_we_def())


# ---- §5 Worked Example 4.2: N, V, M on the frame ---------------------------------------------------
def fig_we_NVM():
    fig, axs = plt.subplots(1, 3, figsize=(11.0, 4.6), gridspec_kw={"width_ratios": [1.2, 1, 1]})
    for ax in axs:
        ax.set_aspect("equal"); ax.axis("off")
    ax = axs[0]; ax.set_xlim(-0.9, 4.6); ax.set_ylim(-0.4, 7.0)
    frame_lines(ax, R, lw=3)
    ms = 0.11
    diagram(ax, R, 1, Mf(R, 1), ms, MFILL, MAROON, side=-1, labels=[])
    diagram(ax, R, 2, Mf(R, 2), ms, MFILL, MAROON, side=-1, labels=[(0.0, "right", "bottom", -0.05, 0.08), (xm2, "center", "top", 0.0, -0.12), (4.0, "right", "bottom", -0.12, 0.05)], fs=15)
    ax.text(xm2, 5.0 - ms * Mm2 - 0.62, r"$x=%s\ \mathrm{m}$" % f"{xm2:.3f}", ha="center", va="top", fontsize=14, color=MAROON)
    ax.text(-0.8, 6.7, r"$M$ (kN m), tension side", fontsize=15, color=INK)
    ax = axs[1]; ax.set_xlim(-0.9, 4.6); ax.set_ylim(-0.4, 7.0)
    frame_lines(ax, R, lw=3)
    vs = 0.05
    diagram(ax, R, 1, Vf(R, 1), vs * 3, VFILL, TEAL, side=1, labels=[(2.5, "right", "center", -0.15, 0.0)], fmt="{:.3f}", fs=15)
    diagram(ax, R, 2, Vf(R, 2), vs, VFILL, TEAL, side=1, labels=[(0.0, "left", "bottom", 0.05, 0.05), (4.0, "right", "top", -0.05, -0.05)], fs=15)
    ax.text(-0.8, 6.7, r"$V$ (kN)", fontsize=15, color=INK)
    ax.text(0.25, 0.3, "column × 3", fontsize=13, color=GREY)
    ax = axs[2]; ax.set_xlim(-0.9, 4.6); ax.set_ylim(-0.4, 7.0)
    frame_lines(ax, R, lw=3)
    ns = 0.045
    diagram(ax, R, 1, Nf(R, 1), ns, NFILL, GREEN, side=1, labels=[(2.5, "left", "center", 0.1, 0.0)], fs=15)
    diagram(ax, R, 2, Nf(R, 2), ns, NFILL, GREEN, side=1, labels=[(2.0, "center", "top", 0.0, -0.08)], fs=15)
    ax.text(-0.8, 6.7, r"$N$ (kN), tension +", fontsize=15, color=INK)
    fig.tight_layout(w_pad=0.5)
    return save_svg(fig, OUT / "fig_we_NVM.svg", "fig_we_NVM", "Worked Example 4.2: bending moment 0 at the pin, -2.47 kN m at the knee in both members, 4.62 kN m sagging at 1.684 m along the beam and -8.79 kN m at the clamp; shear -0.494 kN in the column and 8.42 to -11.58 kN along the beam; axial force -8.42 kN in the column and -10.49 kN in the beam")


rep.append(fig_we_NVM())


# ---- §5 end forces {b'} and the structural signs N, V, M ----------------------------------------------
def fig_signs():
    fig, axs = plt.subplots(1, 2, figsize=(11.0, 3.6))
    ax = axs[0]; ax.set_xlim(-1.3, 6.6); ax.set_ylim(-1.7, 2.1); ax.set_aspect("equal"); ax.axis("off")
    L = 5.0
    ax.add_patch(Rectangle((0, -0.1), L, 0.2, facecolor=FILL, edgecolor=NAVY, lw=1.6, zorder=2))
    for xx, sg, lab in ((0.0, -1, ("1", "2", "3")), (L, 1, ("4", "5", "6"))):
        arrow(ax, (xx - 0.9, -0.55) if xx == 0 else (xx + 0.15, -0.55), (xx - 0.15, -0.55) if xx == 0 else (xx + 0.9, -0.55), color=GREEN, lw=2, ms=13)
        ax.text(xx - 1.0 if xx == 0 else xx + 0.95, -0.55, rf"$b^\prime_{lab[0]}$", ha="right" if xx == 0 else "left", va="center", fontsize=14, color=GREEN)
        arrow(ax, (xx, -1.2), (xx, -0.2), color=TEAL, lw=2, ms=13)
        ax.text(xx + 0.1, -1.25, rf"$b^\prime_{lab[1]}$", ha="left", va="top", fontsize=14, color=TEAL)
        couple(ax, xx, 0, r=0.5, color=MAROON, t0=10, t1=170, lw=2)
        ax.text(xx, 0.75, rf"$b^\prime_{lab[2]}$", ha="center", va="bottom", fontsize=14, color=MAROON)
    arrow(ax, (1.8, 1.45), (3.0, 1.45), color=INK, lw=1.2, ms=10); ax.text(3.08, 1.45, r"$x'$", va="center", fontsize=13, color=INK)
    arrow(ax, (1.8, 1.45), (1.8, 2.05), color=INK, lw=1.2, ms=10); ax.text(1.65, 1.95, r"$y'$", ha="right", va="center", fontsize=13, color=INK)
    ax.set_title(r"(a) $\{b'\}$: the joints act on the member, all positive", fontsize=12, color=INK)
    ax = axs[1]; ax.set_xlim(-0.4, 6.2); ax.set_ylim(-1.7, 2.1); ax.set_aspect("equal"); ax.axis("off")
    xl, xr = 1.7, 4.1
    ax.add_patch(Rectangle((0, -0.1), xl, 0.2, facecolor=FILL, edgecolor=NAVY, lw=1.6, zorder=2))
    ax.add_patch(Rectangle((xr, -0.1), 1.7, 0.2, facecolor=FILL, edgecolor=NAVY, lw=1.6, zorder=2))
    # the left part: its cut face carries N (away), V (down), M (anticlockwise)
    arrow(ax, (xl, 0), (xl + 0.75, 0), color=GREEN, lw=2, ms=13); ax.text(xl + 0.82, 0.0, r"$N$", ha="left", va="center", fontsize=14, color=GREEN)
    arrow(ax, (xl, -0.15), (xl, -0.95), color=TEAL, lw=2, ms=13); ax.text(xl - 0.1, -0.95, r"$V$", ha="right", va="center", fontsize=14, color=TEAL)
    couple(ax, xl, 0, r=0.55, color=MAROON, t0=-75, t1=75, lw=2)
    ax.text(xl + 0.1, 0.72, r"$M$", ha="center", va="bottom", fontsize=14, color=MAROON)
    # the right part: equal and opposite
    arrow(ax, (xr, 0), (xr - 0.75, 0), color=GREEN, lw=2, ms=13); ax.text(xr - 0.82, 0.0, r"$N$", ha="right", va="center", fontsize=14, color=GREEN)
    arrow(ax, (xr, -0.95), (xr, -0.15), color=TEAL, lw=2, ms=13); ax.text(xr + 0.1, -0.95, r"$V$", ha="left", va="center", fontsize=14, color=TEAL)
    couple(ax, xr, 0, r=0.55, color=MAROON, t0=255, t1=105, lw=2)
    ax.text(xr - 0.1, 0.72, r"$M$", ha="center", va="bottom", fontsize=14, color=MAROON)
    ax.text(2.9, -1.55, r"tension $N>0$,  $V=dM/dx$,  sagging $M>0$", ha="center", fontsize=12, color=INK)
    ax.set_title("(b) N, V, M at a cut, positive (structural signs)", fontsize=12, color=INK)
    return save_svg(fig, OUT / "fig_signs.svg", "fig_signs", "Left: the end forces b'1 to b'6 act on the member in the positive local directions. Right: the internal axial force, shear and moment at a cut with the structural signs: tension positive, shear V = dM/dx, sagging moment positive")


rep.append(fig_signs())


# ---- §5 along the beam of Worked Example 4.2: M from statics against EI d^2v_h/dx^2 -------------------------
def fig_beamM():
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.6))
    x = np.linspace(0, 4, 401); M = ff.member_actions(R, 2, x)[2]; V = ff.member_actions(R, 2, x)[1]
    ax = axs[0]
    ax.plot(x, M, color=NAVY, lw=2.6, label=r"$M(x)$ from $\{b'\}$ (exact)")
    cols = {1: MAROON, 2: "#C07A1A", 4: TEAL}
    for nel in (1, 2, 4):
        mr = ff.refine(WE, nel); rr = ff.solve_frame(**mr)
        beam = [e + 1 for e in range(len(mr["members"])) if abs(rr["s"][e]) < 1e-12]
        for k, e in enumerate(beam):
            Le = rr["L"][e - 1]; xe = np.linspace(0, Le, 21)
            x0 = rr["nodes"][rr["members"][e - 1][0] - 1][0]
            Mh = ff.member_displacement(rr, e, xe, exact=False)[2]
            ax.plot(x0 + xe, Mh, "--", color=cols[nel], lw=1.8, label=(r"$EI\,d^2v_h/dx^2$, %d el." % nel) if k == 0 else None)
    ax.plot([xm2], [Mm2], "o", color=NAVY, ms=7)
    ax.annotate(r"$%s$ at $x=%s$" % (mn(Mm2), f"{xm2:.3f}"), (xm2, Mm2), (xm2 + 0.75, Mm2 + 2.7), fontsize=11, color=NAVY,
                arrowprops=dict(arrowstyle="-", color=NAVY, lw=0.8))
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_linewidth(1.0); ax.spines[s_].set_color(INK)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=INK, labelsize=12); ax.grid(color="#D6DEE8", lw=0.8)
    ax.set_xlabel(r"$x$ from node 2 [m]", fontsize=13, color=INK); ax.set_ylabel(r"$M$ [kN m]", fontsize=13, color=INK)
    ax.set_xlim(0, 4); ax.set_ylim(-12, 8.5)
    ax.legend(frameon=False, fontsize=10, loc="lower left", ncol=2, columnspacing=1.0, handlelength=1.6)
    ax = axs[1]
    ax.plot(x, V, color=TEAL, lw=2.6)
    ax.axhline(0, color=INK, lw=0.8)
    ax.plot([xm2], [0], "o", color=TEAL, ms=7)
    ax.text(xm2 + 0.12, 0.8, r"$V=0$ at $x=b^\prime_2/5$", fontsize=11, color=TEAL)
    for s_ in ("left", "bottom"):
        ax.spines[s_].set_linewidth(1.0); ax.spines[s_].set_color(INK)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=INK, labelsize=12); ax.grid(color="#D6DEE8", lw=0.8)
    ax.set_xlabel(r"$x$ from node 2 [m]", fontsize=13, color=INK); ax.set_ylabel(r"$V$ [kN]", fontsize=13, color=INK)
    ax.set_xlim(0, 4)
    fig.tight_layout(w_pad=2)
    return save_svg(fig, OUT / "fig_beamM.svg", "fig_beamM", "Along the beam of Worked Example 4.2: M(x) from the end forces is a parabola from -2.47 to -8.79 kN m with 4.62 kN m at 1.684 m, where V = 0; EI d^2v_h/dx^2 of one element is a straight line and approaches M(x) as the member is split into 2 and 4 elements")


rep.append(fig_beamM())


# ---- §6 classical checks: the propped cantilever and the fixed-base portal ----------------------------
def fig_checks():
    fig, axs = plt.subplots(1, 2, figsize=(11.0, 4.6), gridspec_kw={"width_ratios": [1.0, 1]})
    ax = axs[0]; ax.set_xlim(-0.9, 4.9); ax.set_ylim(-2.4, 3.2); ax.set_aspect("equal"); ax.axis("off")
    yb = 1.6
    member(ax, (0, yb), (Lb, yb), lw=4)
    fixed(ax, -0.05, yb, side="left", s=0.5); roller(ax, Lb, yb - 0.06, s=0.25)
    vudl(ax, 0.05, Lb - 0.05, 0.55, lambda x: yb + 0.1 + 0 * x, ncount=9)
    ax.text(Lb / 2, yb + 0.85, r"$q=5\ \mathrm{kN\,m^{-1}}$", ha="center", fontsize=14, color=TEAL)
    RPs = dict(RP, nodes=[(0.0, -0.6), (Lb, -0.6)])
    member(ax, (0, -0.6), (Lb, -0.6), lw=1.6, color=GREY)
    ms = 0.1
    diagram(ax, RPs, 1, Mf(RP, 1), ms, MFILL, MAROON, side=-1, labels=[(0.0, "left", "bottom", 0.08, 0.05), (2.5, "center", "top", 0, -0.08)], fmt="{:.3f}", fs=13)
    ax.text(2.5, -0.6 - ms * 5.625 - 0.45, r"$x=\frac{5}{8}L=2.5\ \mathrm{m}$", ha="center", va="top", fontsize=13, color=MAROON)
    ax.text(4.25, -0.6, r"$M$", ha="left", va="center", fontsize=14, color=MAROON)
    ax.set_title("(a) propped cantilever, one element", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-1.9, 5.6); ax.set_ylim(-1.0, 6.6); ax.set_aspect("equal"); ax.axis("off")
    frame_lines(ax, RF, lw=3)
    fixed(ax, 0, -0.03); fixed(ax, span, -0.03)
    arrow(ax, (-1.7, hh), (-0.12, hh), color=MAROON, lw=2.4, ms=15); ax.text(-1.75, hh + 0.25, r"$H=10\ \mathrm{kN}$", fontsize=14, color=MAROON)
    ms2 = 0.045
    diagram(ax, RF, 1, Mf(RF, 1), ms2, MFILL, MAROON, side=-1, labels=[(0.0, "right", "center", -0.1, 0.25), (hh, "left", "top", 0.08, -0.3)], fs=13)
    diagram(ax, RF, 2, Mf(RF, 2), ms2, MFILL, MAROON, side=-1, labels=[])
    diagram(ax, RF, 3, Mf(RF, 3), ms2, MFILL, MAROON, side=-1, labels=[(0.0, "right", "center", -0.1, 0.25), (hh, "left", "top", 0.12, -0.3)], fs=13)
    ax.text(span / 2, 6.25, r"$\rho=2.5$:  $\mp13.28$, $\pm11.72$ by slope-deflection", ha="center", fontsize=13, color=INK)
    ax.set_title(r"(b) fixed-base portal, $I_b=2I_c$, $A\times10^4$", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_checks.svg", "fig_checks", "Two classical checks: a propped cantilever with one element gives -10 kN m at the clamp and 5.625 kN m at 2.5 m; a fixed-base portal under 10 kN sideways gives base moments of 13.28 and top moments of 11.72 kN m, as slope-deflection does")


rep.append(fig_checks())


# ---- Example 2: the L-frame fixed at both ends ----------------------------------------------------------
def fig_x2():
    fig, axs = plt.subplots(1, 2, figsize=(11.2, 4.6))
    ax = axs[0]; ax.set_xlim(-2.1, 7.2); ax.set_ylim(-1.5, 5.8); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (0, 4)); member(ax, (0, 4), (6, 4))
    fixed(ax, 0, -0.03, s=0.5); fixed(ax, 6.05, 4, side="right", s=0.55)
    vudl(ax, 0.05, 5.95, 0.65, lambda x: 4.1 + 0 * x, ncount=11)
    ax.text(3.0, 4.95, r"$12\ \mathrm{kN\,m^{-1}}$", ha="center", fontsize=13, color=TEAL)
    arrow(ax, (-1.8, 4), (-0.12, 4), color=MAROON, lw=2.6, ms=16); ax.text(-1.85, 4.25, r"$15\ \mathrm{kN}$", fontsize=13, color=MAROON)
    jnode(ax, 0, 0, "1", r=0.2); jnode(ax, 0, 4, "2", r=0.2); jnode(ax, 6, 4, "3", r=0.2)
    ebox(ax, 0.45, 2.0, "1"); ebox(ax, 3.0, 3.55, "2")
    dim(ax, (0, -1.1), (6, -1.1), r"$6\ \mathrm{m}$", fontsize=13)
    dim(ax, (-1.2, 0), (-1.2, 4), r"$4\ \mathrm{m}$", side="left", fontsize=13)
    ax.set_title("(a) the frame", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-2.1, 7.6); ax.set_ylim(-1.5, 6.6); ax.set_aspect("equal"); ax.axis("off")
    frame_lines(ax, X2, lw=3)
    ms = 0.045
    x2m = ff.moment_extremes(X2, 2)
    diagram(ax, X2, 1, Mf(X2, 1), ms, MFILL, MAROON, side=-1, labels=[(0.0, "left", "bottom", 0.1, 0.1)], fs=14)
    diagram(ax, X2, 2, Mf(X2, 2), ms, MFILL, MAROON, side=-1, labels=[(0.0, "right", "bottom", -0.1, 0.1), (x2m[0], "center", "top", 0, -0.1), (6.0, "left", "center", 0.12, 0.0)], fs=14)
    ax.text(x2m[0], 4.0 - ms * x2m[1] - 0.55, r"$x=%s$" % f"{x2m[0]:.3f}", ha="center", va="top", fontsize=13, color=MAROON)
    ax.set_title("(b) bending moment (kN m), tension side", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_x2.svg", "fig_x2", "Example 2: a 4 m column fixed at node 1 and a 6 m beam fixed at node 3, 15 kN sideways at the knee and 12 kN/m on the beam; the moment is 9.96 kN m at the base, -20.93 kN m at the knee, 22.26 kN m in the span and -43.75 kN m at the clamp")


rep.append(fig_x2())


# ---- Example 3: an inclined member, fixed at the foot and pinned at the top ---------------------------------
def fig_x3():
    fig, axs = plt.subplots(1, 2, figsize=(11.0, 4.5))
    c, s = X3["c"][0], X3["s"][0]
    ax = axs[0]; ax.set_xlim(-1.6, 6.2); ax.set_ylim(-1.6, 5.2); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (4, 3))
    fixed(ax, -0.05, 0, side="left", s=0.5)
    sp = 0.42   # a pin on a wall to the right of node 2
    ax.add_patch(Polygon([(4, 3), (4 + 1.2 * sp, 3 + 0.8 * sp), (4 + 1.2 * sp, 3 - 0.8 * sp)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    ax.plot([4 + 1.2 * sp, 4 + 1.2 * sp], [3 - 1.4 * sp, 3 + 1.4 * sp], color=NAVY, lw=1.8)
    for yy in np.linspace(3 - 1.3 * sp, 3 + 1.0 * sp, 6):
        ax.plot([4 + 1.2 * sp, 4 + 1.6 * sp], [yy, yy + 0.4 * sp], color=NAVY, lw=1.0)
    vudl(ax, 0.1, 3.9, 0.9, lambda x: 0.75 * x + 0.12, ncount=9)
    ax.text(-1.5, 3.9, r"$w=6\ \mathrm{kN}$ per m", ha="left", fontsize=15, color=TEAL)
    ax.text(-1.5, 3.4, "of member, vertical", ha="left", fontsize=15, color=TEAL)
    jnode(ax, 0, 0, "1", r=0.18); jnode(ax, 4, 3, "2", r=0.18)
    dim(ax, (0, -1.1), (4, -1.1), r"$4\ \mathrm{m}$", fontsize=15)
    dim(ax, (5.3, 0), (5.3, 3), r"$3\ \mathrm{m}$", side="right", fontsize=15)
    # components of w, drawn below the member
    t = np.array([c, s]); n = np.array([-s, c])
    m = np.array([2.6, 1.95 - 0.18])
    arrow(ax, tuple(m), tuple(m + [0, -1.25]), color=MAROON, lw=2.2, ms=13)
    ax.text(*(m + [0.1, -1.3]), r"$w_y=-6$", fontsize=15, color=MAROON, ha="left", va="top")
    arrow(ax, tuple(m), tuple(m - 1.25 * c * n), color=GREEN, lw=1.8, ms=12)
    ax.text(*(m - 1.25 * c * n + [0.1, 0.0]), r"$q=-4.8$", fontsize=15, color=GREEN, ha="left", va="center")
    m2 = np.array([1.2, 0.9]) - 0.55 * n
    arrow(ax, tuple(m2), tuple(m2 - 1.0 * t), color=GREEN, lw=1.8, ms=12)
    ax.text(*(m2 - 0.4 * t + [0.15, -0.2]), r"$q_x=-3.6$", fontsize=15, color=GREEN, ha="left", va="top")
    ax.set_title("(a) the member and its load", fontsize=15, color=INK)
    ax = axs[1]; ax.set_xlim(-1.4, 6.2); ax.set_ylim(-1.6, 5.2); ax.set_aspect("equal"); ax.axis("off")
    frame_lines(ax, X3, lw=3)
    xm, Mm, _, _ = ff.moment_extremes(X3, 1)
    diagram(ax, X3, 1, Mf(X3, 1), 0.07, MFILL, MAROON, side=-1, labels=[(0.0, "right", "bottom", -0.1, 0.1), (xm, "left", "top", 0.1, -0.05)], fmt="{:.2f}", fs=15)
    ax.text(1.2, -1.0, r"$M_{\max}$ at $x=\frac{5}{8}L=3.125\ \mathrm{m}$", fontsize=14, color=MAROON)
    ax.set_title("(b) bending moment (kN m), tension side", fontsize=15, color=INK)
    return save_svg(fig, OUT / "fig_x3.svg", "fig_x3", "Example 3: a 5 m member at 36.87 degrees, fixed at its foot and pinned at its top, under 6 kN per metre of member acting vertically; across the member the load is 4.8 kN/m and along it 3.6 kN/m; the moment is -15 kN m at the clamp and 8.4375 kN m at 3.125 m, as in a propped cantilever")


rep.append(fig_x3())


# ---- slide variants for the deck (build_b5.py) ----------------------------------------------------
# The same drawings with lettering about twice as large relative to the figure, so that the smallest label is
# at least ~22 px on the 1920 px slide (the deck text is 24-28 px). The page keeps the originals above.
SFS = 22      # slide label size (pt); the deck shows these figures at about 1:1


def fig_typical_s():
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    ax.set_xlim(-4.4, 8.4); ax.set_ylim(-1.6, 8.2); ax.set_aspect("equal"); ax.axis("off")
    pts = {"leg": (-2.6, 0), "b": (0, 3.2), "c": (0, 6.2), "m0": (3, 0), "m1": (3, 3.2), "m2": (3, 6.2),
           "d": (6, 0), "e": (6, 3.2), "f": (6, 6.2)}
    for p, q in (("leg", "b"), ("b", "c"), ("b", "m1"), ("m1", "e"), ("c", "m2"), ("m2", "f"),
                 ("m0", "m1"), ("m1", "m2"), ("d", "e"), ("e", "f")):
        member(ax, pts[p], pts[q], lw=6)
    for k in ("b", "c", "m1", "m2", "e", "f"):
        x, y = pts[k]
        ax.add_patch(Rectangle((x - 0.2, y - 0.2), 0.4, 0.4, facecolor=NAVY, edgecolor=NAVY, lw=1.0, zorder=5))
    fixed(ax, -2.6, -0.03, s=0.6); roller(ax, 3, -0.02, s=0.42); pin(ax, 6, -0.02, s=0.42)
    xs = np.linspace(0.0, 6.0, 9); hs = 0.35 + 0.6 * np.sin(np.pi * xs / 6)
    ax.plot(xs, 6.3 + hs, color=TEAL, lw=2.0)
    for xx, hv in zip(xs, hs):
        arrow(ax, (xx, 6.3 + hv), (xx, 6.35), color=TEAL, lw=1.8, ms=13)
    ax.text(3.0, 7.3, r"$q(x)$", ha="center", va="bottom", fontsize=SFS + 2, color=TEAL)
    arrow(ax, (-1.9, 6.2), (-0.25, 6.2), color=MAROON, lw=3.0, ms=20); ax.text(-2.05, 6.2, r"$P_2$", ha="right", va="center", fontsize=SFS + 2, color=MAROON)
    arrow(ax, (-1.9, 3.2), (-0.25, 3.2), color=MAROON, lw=3.0, ms=20); ax.text(-2.05, 3.2, r"$P_1$", ha="right", va="center", fontsize=SFS + 2, color=MAROON)
    ax.text(-0.75, 1.15, "inclined\nmember", ha="left", va="center", fontsize=SFS, color=INK, linespacing=1.0)
    ax.add_patch(Rectangle((-4.3, 7.62), 0.4, 0.4, facecolor=NAVY, edgecolor=NAVY, lw=1.0))
    ax.text(-3.7, 7.82, "rigid joint", ha="left", va="center", fontsize=SFS, color=INK)
    ax.text(-2.6, -0.65, "fixed", ha="center", va="top", fontsize=SFS, color=INK)
    ax.text(3.0, -0.95, "roller", ha="center", va="top", fontsize=SFS, color=INK)
    ax.text(6.0, -0.95, "pin", ha="center", va="top", fontsize=SFS, color=INK)
    return save_svg(fig, OUT / "fig_typical_s.svg", "fig_typical_s", "A plane frame after text Fig. 4.7: rigid joints, an inclined leg clamped at its foot, a middle column on a roller and a right column on a pin, with a distributed load q(x) on the roof beam and two lateral loads P1 and P2")


def fig_bc_s():
    fig, ax = plt.subplots(figsize=(8.4, 6.4))
    ax.set_xlim(-1.2, 9.4); ax.set_ylim(-1.0, 7.0); ax.set_aspect("equal"); ax.axis("off")
    L = 5.0; x0 = 1.6
    def body(y, fc):
        ax.add_patch(Rectangle((x0, y - 0.11), L, 0.22, facecolor=fc, edgecolor=NAVY, lw=1.8, zorder=2))
        for xx, lab in ((x0, "1"), (x0 + L, "2")):
            jnode(ax, xx, y, lab, r=0.24, fs=16)
    def ax_arrow(xx, y, lab):
        arrow(ax, (xx + 0.3, y + 0.55), (xx + 1.2, y + 0.55), color=GREEN, lw=2.2, ms=16); ax.text(xx + 1.27, y + 0.55, lab, va="center", fontsize=SFS, color=GREEN)
    def tr_arrow(xx, y, lab, ha):
        arrow(ax, (xx, y + 0.28), (xx, y + 1.15), color=TEAL, lw=2.2, ms=16)
        ax.text(xx + (0.1 if ha == "left" else -0.1), y + 1.2, lab, ha=ha, va="bottom", fontsize=SFS, color=TEAL)
    def rot(xx, y, lab):
        couple(ax, xx, y, r=0.52, color=MAROON, lw=2.2, ms=16, t0=-60, t1=150)
        ax.text(xx + 0.7, y - 0.55, lab, ha="left", va="center", fontsize=SFS, color=MAROON)
    y = 6.0; body(y, "#E4EBF3")
    ax_arrow(x0, y, r"$d^\prime_1$"); ax_arrow(x0 + L, y, r"$d^\prime_4$")
    ax.text(x0 - 0.4, y, "bar", ha="right", va="center", fontsize=SFS, color=INK)
    ax.text(x0 + L / 2, 5.0, "+", ha="center", va="center", fontsize=30, color=INK)
    y = 3.5; body(y, "#E4EBF3")
    tr_arrow(x0, y, r"$d^\prime_2$", "left"); rot(x0, y, r"$d^\prime_3$")
    tr_arrow(x0 + L, y, r"$d^\prime_5$", "left"); rot(x0 + L, y, r"$d^\prime_6$")
    ax.text(x0 - 0.4, y, "beam", ha="right", va="center", fontsize=SFS, color=INK)
    ax.text(x0 + L / 2, 2.35, r"$\Downarrow$", ha="center", va="center", fontsize=30, color=INK)
    y = 0.6; body(y, FILL)
    for xx, la, lv, lt in ((x0, r"$d^\prime_1$", r"$d^\prime_2$", r"$d^\prime_3$"), (x0 + L, r"$d^\prime_4$", r"$d^\prime_5$", r"$d^\prime_6$")):
        ax_arrow(xx, y, la); tr_arrow(xx, y, lv, "right"); rot(xx, y, lt)
    ax.text(x0 - 0.4, y - 0.05, "beam-\ncolumn", ha="right", va="center", fontsize=SFS, color=INK, linespacing=1.0)
    ax.text(x0 + L / 2, -0.55, "6 dofs: bar + beam", ha="center", va="center", fontsize=SFS, color=INK)
    return save_svg(fig, OUT / "fig_bc_s.svg", "fig_bc_s", "The bar element (axial dofs d'1 and d'4) plus the beam element (transverse dofs d'2, d'5 and rotations d'3, d'6) make the beam-column element with three dofs at each node")


def fig_we_s():
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 5.6))
    ax = axs[0]; ax.set_xlim(-2.4, 5.4); ax.set_ylim(-2.0, 7.0); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (0, 5), lw=6); member(ax, (0, 5), (4, 5), lw=6)
    pin(ax, 0, -0.14, s=0.42); fixed(ax, 4.12, 5, side="right", s=0.7)
    ax.add_patch(Circle((0, 0), 0.13, facecolor=LIGHT, edgecolor=NAVY, lw=1.8, zorder=5))
    vudl(ax, 0.05, 3.95, 0.8, lambda x: 5.1 + 0 * x, ncount=7)
    ax.text(2.0, 6.15, r"$5\ \mathrm{kN/m}$", ha="center", va="bottom", fontsize=SFS, color=TEAL)
    arrow(ax, (-2.1, 5), (-0.16, 5), color=MAROON, lw=3.0, ms=20); ax.text(-2.3, 5.25, r"$10\ \mathrm{kN}$", ha="left", va="bottom", fontsize=SFS, color=MAROON)
    dim(ax, (0, -1.3), (4, -1.3), r"$4\ \mathrm{m}$", fontsize=SFS)
    dim(ax, (-1.3, 0), (-1.3, 5), r"$5\ \mathrm{m}$", side="left", fontsize=SFS)
    ax.text(2.6, 0.2, "pin at 1\nfixed at 3", ha="center", va="center", fontsize=SFS, color=INK, linespacing=1.05)
    ax = axs[1]; ax.set_xlim(-2.2, 6.4); ax.set_ylim(-2.0, 7.0); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (0, 5), lw=4); member(ax, (0, 5), (4, 5), lw=4)
    jnode(ax, 0, 0, "1", r=0.3, fs=17); jnode(ax, 0, 5, "2", r=0.3, fs=17); jnode(ax, 4, 5, "3", r=0.3, fs=17)
    ebox(ax, 0.55, 2.5, "1", fs=SFS); ebox(ax, 2.0, 4.3, "2", fs=SFS)
    kw = dict(ln=0.95, fs=SFS, off=0.32, r=0.6, lo=0.62)
    dofs3(ax, 0, 0, r"$D_1$", r"$D_2$", r"$D_3$", t0=195, t1=345, lt_at=240, sx=-0.6, **kw)
    dofs3(ax, 0, 5, r"$D_4$", r"$D_5$", r"$D_6$", t0=100, t1=245, lt_at=175, sy=0.6, **kw)
    dofs3(ax, 4, 5, r"$D_7$", r"$D_8$", r"$D_9$", t0=200, t1=340, lt_at=270, **kw)
    return save_svg(fig, OUT / "fig_we_s.svg", "fig_we_s", "Worked Example 4.2: a 5 m column pinned at node 1 and a 4 m beam fixed at node 3, with 10 kN sideways at the knee and 5 kN/m down on the beam; nodes 1, 2, 3 carry the dofs D1 to D9")


def fig_Kmap_s():
    """the blocks of the assembled [K], with only the four shared-dof values written in (the equation panel lists them)"""
    K = R["K"]; n = 9
    fs = 16     # shown at about 1.4:1 in the deck, so 16 pt is about 22 px
    fig, ax = plt.subplots(figsize=(7.0, 8.0))
    ax.set_xlim(-0.85, n + 0.05); ax.set_ylim(n + 1.75, -0.85); ax.set_aspect("equal"); ax.axis("off")
    struck = {1, 2, 7, 8, 9}
    show = {(3, 3), (4, 4), (5, 5), (4, 5), (5, 4)}
    for r in range(n):
        for cc in range(n):
            in1 = r < 6 and cc < 6; in2 = r >= 3 and cc >= 3
            fc = "#FFFFFF"
            if in1 and in2: fc = "#D8C8E8"
            elif in1: fc = "#CFE0F0"
            elif in2: fc = "#F6E2B5"
            ax.add_patch(Rectangle((cc, r), 1, 1, facecolor=fc, edgecolor="#AEB8C6", lw=0.8, zorder=1))
            if (r, cc) in show:
                v = K[r, cc] / 1e3
                v = round(v) if abs(v) >= 1000 else float(f"{v:.3g}")
                t = f"{v:.0f}" if abs(v) >= 100 else f"{v:.1f}"
                ax.text(cc + 0.5, r + 0.5, t, ha="center", va="center", fontsize=fs - 1, color=INK, zorder=3)
    for k in struck:
        ax.add_patch(Rectangle((-0.02, k - 1), n + 0.04, 1, facecolor="#8A94A6", alpha=0.28, lw=0, zorder=2))
        ax.add_patch(Rectangle((k - 1, -0.02), 1, n + 0.04, facecolor="#8A94A6", alpha=0.28, lw=0, zorder=2))
    for k in range(n):
        colr = MAROON if (k + 1) not in struck else GREY
        ax.text(k + 0.5, -0.4, str(k + 1), ha="center", va="center", fontsize=fs, color=colr)
        ax.text(-0.4, k + 0.5, str(k + 1), ha="center", va="center", fontsize=fs, color=colr)
    ax.add_patch(Rectangle((0, 0), 6, 6, fill=False, edgecolor=TEAL, lw=2.6, zorder=4))
    ax.add_patch(Rectangle((3, 3), 6, 6, fill=False, edgecolor="#B07A10", lw=2.6, ls="--", zorder=4))
    for x, y, lab, fc, al in ((0.0, n + 0.3, "element 1", "#CFE0F0", 1.0), (4.6, n + 0.3, "element 2", "#F6E2B5", 1.0),
                              (0.0, n + 1.05, "both", "#D8C8E8", 1.0), (4.6, n + 1.05, "struck", "#8A94A6", 0.28)):
        ax.add_patch(Rectangle((x, y), 0.55, 0.55, facecolor=fc, edgecolor="#AEB8C6", lw=0.8, alpha=al))
        ax.text(x + 0.75, y + 0.28, lab, va="center", fontsize=fs, color=INK)
    return save_svg(fig, OUT / "fig_Kmap_s.svg", "fig_Kmap_s", "The 9 by 9 assembled stiffness matrix of Worked Example 4.2 by blocks: element 1 fills rows and columns 1 to 6, element 2 fills 4 to 9, and they add at node 2; the shared entries are K44 = 2003, K55 = 1605, K66 = 48.0 and K56 = 10.0 (times 1000); rows and columns 1, 2, 7, 8 and 9 are struck by the supports")


def fig_we_NVM_s():
    fig, axs = plt.subplots(1, 3, figsize=(10.4, 4.4), gridspec_kw={"width_ratios": [1.25, 1, 1]})
    for ax in axs:
        ax.set_aspect("equal"); ax.axis("off")
    fs = SFS
    ax = axs[0]; ax.set_xlim(-1.4, 4.9); ax.set_ylim(-0.3, 7.4)
    frame_lines(ax, R, lw=3.4)
    ms = 0.12
    diagram(ax, R, 1, Mf(R, 1), ms, MFILL, MAROON, side=-1, labels=[])
    diagram(ax, R, 2, Mf(R, 2), ms, MFILL, MAROON, side=-1, labels=[(0.0, "right", "bottom", -0.08, 0.1), (xm2, "center", "top", 0.0, -0.12), (4.0, "right", "bottom", -0.15, 0.08)], fs=fs)
    ax.text(-1.3, 7.3, r"$M$ (kN m)", va="top", fontsize=fs, color=INK)
    ax = axs[1]; ax.set_xlim(-1.6, 4.6); ax.set_ylim(-0.3, 7.4)
    frame_lines(ax, R, lw=3.4)
    vs = 0.06
    diagram(ax, R, 1, Vf(R, 1), vs * 3, VFILL, TEAL, side=1, labels=[(2.5, "right", "center", -0.15, 0.0)], fmt="{:.2f}", fs=fs)
    diagram(ax, R, 2, Vf(R, 2), vs, VFILL, TEAL, side=1, labels=[(0.0, "left", "bottom", 0.05, 0.05), (4.0, "right", "top", -0.05, -0.08)], fs=fs)
    ax.text(-1.5, 7.3, r"$V$ (kN)", va="top", fontsize=fs, color=INK)
    ax.text(0.3, 0.2, "column × 3", va="bottom", fontsize=fs, color=GREY)
    ax = axs[2]; ax.set_xlim(-1.6, 4.6); ax.set_ylim(-0.3, 7.4)
    frame_lines(ax, R, lw=3.4)
    ns = 0.05
    diagram(ax, R, 1, Nf(R, 1), ns, NFILL, GREEN, side=1, labels=[(2.5, "left", "center", 0.12, 0.0)], fs=fs)
    diagram(ax, R, 2, Nf(R, 2), ns, NFILL, GREEN, side=1, labels=[(2.0, "center", "top", 0.0, -0.1)], fs=fs)
    ax.text(-1.5, 7.3, r"$N$ (kN)", va="top", fontsize=fs, color=INK)
    fig.tight_layout(w_pad=0.3)
    return save_svg(fig, OUT / "fig_we_NVM_s.svg", "fig_we_NVM_s", "Worked Example 4.2: bending moment 0 at the pin, -2.47 kN m at the knee in both members, 4.62 kN m sagging at 1.684 m along the beam and -8.79 kN m at the clamp; shear -0.49 kN in the column and 8.42 to -11.58 kN along the beam; axial force -8.42 kN in the column and -10.49 kN in the beam")


rep += [fig_typical_s(), fig_bc_s(), fig_we_s(), fig_Kmap_s(), fig_we_NVM_s()]

for r in rep:
    print(r)
