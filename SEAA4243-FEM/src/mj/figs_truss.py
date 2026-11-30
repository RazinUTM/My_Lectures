"""Figures for Plane Truss and Frame, Part 1: the plane truss (SVG, text as paths). Run: python3 figs_truss.py
Numbers come from code/fe_truss.py, imported directly, so a figure never disagrees with the code."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_truss as ft

plt.rcParams["svg.hashsalt"] = "seaa4243-truss"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_truss"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
GREEN = "#2E7D5B"
MEM = "#33415C"

# ---- the code's numbers ----------------------------------------------------------------------
E, A = 200e6, 0.04
WN = [(0.0, 0.0), (4.0, 0.0), (0.0, 5.0)]; WM = [(1, 2), (2, 3), (1, 3)]
TX = ft.solve_truss(WN, WM, E, A, [1, 2, 5], {4: -10.0}, L=[4.0, 6.4, 5.0], beta=[0.0, 128.7, 90.0])
EX = ft.solve_truss(WN, WM, E, A, [1, 2, 5], {4: -10.0})
MJ = ft.method_of_joints(WN, WM, [1, 2, 5], {4: -10.0})
X1N = [(0.0, 0.0), (0.0, 3.0), (4.0, 0.0)]; X1M = [(1, 3), (2, 3)]
X2N = [(0.0, 0.0), (6.0, 0.0), (3.0, 4.0)]; X2M = [(1, 2), (2, 3), (1, 3)]
X2 = ft.solve_truss(X2N, X2M, E, A, [1, 2, 4], {6: -16.0})


# ---- drawing helpers ---------------------------------------------------------------------------
def member(ax, p, q, lw=4.0, color=MEM, ls="-", z=2):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=z)


def pin(ax, x, y, s=0.32, down=True):
    """pin support under (x, y): triangle and hatched ground"""
    ax.add_patch(Polygon([(x, y), (x - s, y - 1.25 * s), (x + s, y - 1.25 * s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    g = y - 1.25 * s
    ax.plot([x - 1.6 * s, x + 1.6 * s], [g, g], color=NAVY, lw=1.8)
    for xx in np.linspace(x - 1.5 * s, x + 1.3 * s, 6):
        ax.plot([xx, xx + 0.28 * s * 1.4], [g, g - 0.4 * s], color=NAVY, lw=1.0)


def roller(ax, x, y, s=0.32):
    """roller under (x, y): rolls along x, stops y"""
    ax.add_patch(Polygon([(x, y), (x - s, y - 1.05 * s), (x + s, y - 1.05 * s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    for xx in (x - 0.55 * s, x, x + 0.55 * s):
        ax.add_patch(Circle((xx, y - 1.05 * s - 0.17 * s), 0.17 * s, facecolor=LIGHT, edgecolor=NAVY, lw=1.4, zorder=3))
    g = y - 1.05 * s - 0.34 * s
    ax.plot([x - 1.6 * s, x + 1.6 * s], [g, g], color=NAVY, lw=1.8)
    for xx in np.linspace(x - 1.5 * s, x + 1.3 * s, 6):
        ax.plot([xx, xx + 0.4 * s], [g, g - 0.4 * s], color=NAVY, lw=1.0)


def roller_wall(ax, x, y, s=0.32):
    """roller against a wall on the left of (x, y): stops x, rolls along y"""
    for yy in (y - 0.55 * s, y, y + 0.55 * s):
        ax.add_patch(Circle((x - 0.17 * s, yy), 0.17 * s, facecolor=LIGHT, edgecolor=NAVY, lw=1.4, zorder=3))
    w = x - 0.34 * s
    ax.plot([w, w], [y - 1.4 * s, y + 1.4 * s], color=NAVY, lw=1.8)
    for yy in np.linspace(y - 1.3 * s, y + 1.1 * s, 6):
        ax.plot([w, w - 0.4 * s], [yy, yy + 0.4 * s], color=NAVY, lw=1.0)


def pin_wall(ax, x, y, s=0.32):
    """pin on a wall to the left of (x, y)"""
    ax.add_patch(Polygon([(x, y), (x - 1.25 * s, y + s), (x - 1.25 * s, y - s)], closed=True, facecolor=FILL, edgecolor=NAVY, lw=1.8, zorder=3))
    w = x - 1.25 * s
    ax.plot([w, w], [y - 1.6 * s, y + 1.6 * s], color=NAVY, lw=1.8)
    for yy in np.linspace(y - 1.5 * s, y + 1.3 * s, 6):
        ax.plot([w, w - 0.4 * s], [yy, yy + 0.4 * s], color=NAVY, lw=1.0)


def jnode(ax, x, y, label, r=0.17, fs=14):
    node(ax, x, y, label, r=r, color=MAROON, fontsize=fs)


def ebox(ax, x, y, label, fs=14):
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=NAVY, zorder=7,
            bbox=dict(boxstyle="square,pad=0.22", facecolor=LIGHT, edgecolor=NAVY, lw=1.2))


def dofs(ax, x, y, lx, ly, ln=0.75, fs=15, color=TEAL, off=0.2, sx=0.0, sy=0.0):
    """global dof arrows at a node: x then y, labelled; sx shifts the y arrow sideways, sy the x arrow up/down
    (used where an arrow would lie on a member)"""
    arrow(ax, (x + off, y + sy), (x + off + ln, y + sy), color=color, lw=1.8, ms=13)
    ax.text(x + off + ln + 0.06, y + sy, lx, ha="left", va="center", fontsize=fs, color=color)
    arrow(ax, (x + sx, y + off), (x + sx, y + off + ln), color=color, lw=1.8, ms=13)
    ax.text(x + sx, y + off + ln + 0.06, ly, ha="center", va="bottom", fontsize=fs, color=color)


def mn(v, fmt="{:+.2f}"):
    """a signed number with a true minus sign"""
    return fmt.format(v).replace("-", "\u2212")


# ---- §1 a typical plane truss (text Fig. 4.1) ----------------------------------------------------
def fig_typical():
    fig, ax = plt.subplots(figsize=(7.6, 3.0))
    ax.set_xlim(-0.8, 12.8); ax.set_ylim(-1.2, 4.4); ax.set_aspect("equal"); ax.axis("off")
    bot = [(3 * i, 0.0) for i in range(5)]; top = [(3 * i + 1.5, 3.0) for i in range(4)]
    for i in range(4):
        member(ax, bot[i], bot[i + 1]); member(ax, bot[i], top[i]); member(ax, top[i], bot[i + 1])
    for i in range(3):
        member(ax, top[i], top[i + 1])
    for p in bot + top:
        ax.add_patch(Circle(p, 0.12, facecolor=LIGHT, edgecolor=NAVY, lw=1.6, zorder=5))
    pin(ax, 0, -0.12); roller(ax, 12, -0.12)
    arrow(ax, (4.5, 4.3), (4.5, 3.2), color=MAROON, lw=2.8, ms=18); ax.text(4.65, 4.0, r"$P_1$", ha="left", fontsize=16, color=MAROON)
    arrow(ax, (6.0, -0.2), (6.0, -1.15), color=MAROON, lw=2.8, ms=18); ax.text(6.15, -0.95, r"$P_2$", ha="left", fontsize=16, color=MAROON)
    return save_svg(fig, OUT / "fig_typical.svg", "fig_typical", "A typical plane truss: triangles of straight members joined by pins, on a pin and a roller, loaded at two joints by P1 and P2")


rep.append(fig_typical())


# ---- §2 the inclined bar: dofs and their projection (text Fig. 4.2) ---------------------------------
def fig_incl():
    fig, axs = plt.subplots(1, 2, figsize=(8.8, 3.65), gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axs[0]
    ax.set_xlim(-0.4, 7.4); ax.set_ylim(-0.6, 5.2); ax.set_aspect("equal"); ax.axis("off")
    b = np.radians(33.69); c, s = np.cos(b), np.sin(b)
    p1 = np.array([2.0, 1.33]); p2 = p1 + 3.6 * np.array([c, s])
    # global axes
    arrow(ax, (0, 0), (6.9, 0), color=INK, lw=1.4, ms=12); ax.text(6.95, -0.05, r"$x$", va="center", fontsize=16, color=INK)
    arrow(ax, (0, 0), (0, 5.0), color=INK, lw=1.4, ms=12); ax.text(0.08, 5.0, r"$y$", va="center", fontsize=16, color=INK)
    # local axis x' through the member (dashed from the origin)
    ax.plot([0, p1[0]], [0, p1[1]], color=GREY, lw=1.4, ls="--")
    arrow(ax, (0, 0), (-0.85 * s * 1.3, 0.85 * c * 1.3), color=GREY, lw=1.2, ms=10); ax.text(-0.75 * s * 1.3 - 0.05, 0.95 * c * 1.3, r"$y'$", ha="right", fontsize=15, color=GREY)
    ax.text(1.35 * c - 0.05, 1.35 * s + 0.12, r"$x'$", ha="right", fontsize=15, color=GREY)
    th = np.linspace(0, b, 30); ax.plot(0.95 * np.cos(th), 0.95 * np.sin(th), color=MAROON, lw=1.4)
    ax.text(1.08, 0.28, r"$\beta$", fontsize=16, color=MAROON)
    member(ax, p1, p2, lw=5)
    for p, lab in ((p1, "1"), (p2, "2")):
        jnode(ax, *p, lab)
    dofs(ax, *p1, r"$u_1$", r"$u_2$", ln=0.7)
    dofs(ax, *p2, r"$u_3$", r"$u_4$", ln=0.7)
    # local dofs along the member
    ev, nv = np.array([c, s]), np.array([-s, c])
    q0 = p1 + 0.85 * ev + 0.36 * nv; q1 = q0 + 0.85 * ev            # u'1 beside the member, past the u2 arrow
    arrow(ax, tuple(q0), tuple(q1), color=MAROON, lw=2.0, ms=13)
    ax.text(*(q1 + [0.08, 0.02]), r"$u'_1$", ha="left", va="bottom", fontsize=15, color=MAROON)
    q0 = p2 + 0.28 * ev; q1 = q0 + 0.85 * ev                         # u'2 on the extension of the member (as in Fig. 4.2)
    arrow(ax, tuple(q0), tuple(q1), color=MAROON, lw=2.0, ms=13)
    ax.text(*(q1 + [0.06, 0.06]), r"$u'_2$", ha="left", va="bottom", fontsize=15, color=MAROON)
    ax.set_title("(a) local and element global dofs", fontsize=14, color=INK)
    # (b) the projection
    ax = axs[1]
    ax.set_xlim(-0.3, 3.6); ax.set_ylim(-0.6, 3.1); ax.set_aspect("equal"); ax.axis("off")
    u1, u2 = 2.4, 1.6
    o = np.array([0.2, 0.3])
    arrow(ax, tuple(o), tuple(o + [u1, 0]), color=TEAL, lw=2.2, ms=14); ax.text(o[0] + u1 / 2, o[1] - 0.1, r"$u_1$", ha="center", va="top", fontsize=16, color=TEAL)
    arrow(ax, tuple(o + [u1, 0]), tuple(o + [u1, u2]), color=TEAL, lw=2.2, ms=14); ax.text(o[0] + u1 + 0.1, o[1] + u2 / 2, r"$u_2$", va="center", fontsize=16, color=TEAL)
    ax.plot([o[0], o[0] + 3.2 * c], [o[1], o[1] + 3.2 * s], color=MEM, lw=1.6, ls="--")
    d = u1 * c + u2 * s; foot = o + d * np.array([c, s])
    arrow(ax, tuple(o), tuple(foot), color=MAROON, lw=2.6, ms=15)
    ax.plot([o[0] + u1, foot[0]], [o[1] + u2, foot[1]], color=GREY, lw=1.2, ls=":")
    ax.text(*(o + 0.5 * d * np.array([c, s]) + [-0.12, 0.2]), r"$u'_1$", ha="right", fontsize=16, color=MAROON)
    th = np.linspace(0, b, 30); ax.plot(o[0] + 0.7 * np.cos(th), o[1] + 0.7 * np.sin(th), color=MAROON, lw=1.2)
    ax.text(o[0] + 0.8, o[1] + 0.1, r"$\beta$", fontsize=14, color=MAROON)
    ax.text(1.75, -0.45, r"$u'_1=u_1\cos\beta+u_2\sin\beta$", ha="center", va="top", fontsize=15, color=INK)
    ax.set_title("(b) projection on the member", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_incl.svg", "fig_incl", "An inclined bar at angle beta to the global x axis: each node has two global dofs, x and y, and one local dof along the member; the local dof is the projection u1 cos beta + u2 sin beta")


rep.append(fig_incl())


# ---- §3 forces: the axial force resolved into x and y (text Fig. 4.3) --------------------------------
def fig_rforce():
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    ax.set_xlim(-0.3, 7.4); ax.set_ylim(-0.9, 3.4); ax.set_aspect("equal"); ax.axis("off")
    b = np.radians(33.69); c, s = np.cos(b), np.sin(b)
    p1 = np.array([0.4, 0.3]); p2 = p1 + 3.2 * np.array([c, s])
    member(ax, p1, p2, lw=5); jnode(ax, *p1, "1"); jnode(ax, *p2, "2")
    t0 = p2 + 0.22 * np.array([c, s]); q = p2 + 1.5 * np.array([c, s])
    arrow(ax, tuple(t0), tuple(q), color=MAROON, lw=2.6, ms=16); ax.text(q[0] - 0.2, q[1] + 0.1, r"$r'_2$", ha="right", va="bottom", fontsize=16, color=MAROON)
    ax.plot([t0[0], q[0]], [q[1], q[1]], color=GREY, lw=0.9, ls=":"); ax.plot([q[0], q[0]], [t0[1], q[1]], color=GREY, lw=0.9, ls=":")
    yb = p2[1] - 0.55
    arrow(ax, (t0[0], yb), (q[0], yb), color=TEAL, lw=2.0, ms=13); ax.text((t0[0] + q[0]) / 2, yb - 0.12, r"$r_3=r'_2\cos\beta$", ha="center", va="top", fontsize=14, color=TEAL)
    xr = q[0] + 0.4
    arrow(ax, (xr, t0[1]), (xr, q[1]), color=TEAL, lw=2.0, ms=13); ax.text(xr + 0.12, (t0[1] + q[1]) / 2, r"$r_4=r'_2\sin\beta$", ha="left", va="center", fontsize=14, color=TEAL)
    ax.text(p1[0] + 0.3, p1[1] - 0.45, r"$\{r\}=[T]^T\{r'\}$", fontsize=15, color=INK, va="top")
    return save_svg(fig, OUT / "fig_rforce.svg", "fig_rforce", "The axial force r'2 at node 2 of an inclined bar resolved into r3 = r'2 cos beta along x and r4 = r'2 sin beta along y")


rep.append(fig_rforce())


# ---- §4 assembly of two elements (text Fig. 4.4) -----------------------------------------------
def fig_assem():
    fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.0), gridspec_kw={"width_ratios": [1.25, 1]})
    pts = [np.array([0.0, 0.0]), np.array([3.0, 1.8]), np.array([6.0, 0.0])]
    ax = axs[0]; ax.set_xlim(-0.6, 9.6); ax.set_ylim(-0.6, 4.2); ax.set_aspect("equal"); ax.axis("off")
    gap = np.array([2.0, 0.0])
    a1, b1 = pts[0], pts[1]; a2, b2 = pts[1] + gap, pts[2] + gap
    member(ax, a1, b1); member(ax, a2, b2)
    for p, l, xl, yl, e in ((a1, "1", r"$u^1_1$", r"$u^1_2$", 1), (b1, "2", r"$u^1_3$", r"$u^1_4$", 1), (a2, "1", r"$u^2_1$", r"$u^2_2$", 2), (b2, "2", r"$u^2_3$", r"$u^2_4$", 2)):
        jnode(ax, *p, l, r=0.2, fs=12)
        dofs(ax, *p, xl, yl, ln=0.6, fs=14, off=0.24)
    ebox(ax, *(0.5 * (a1 + b1) + [0.35, -0.45]), "1"); ebox(ax, *(0.5 * (a2 + b2) + [-0.35, -0.45]), "2")
    ax.set_title("(a) separate: local numbers", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-0.6, 8.0); ax.set_ylim(-0.6, 4.2); ax.set_aspect("equal"); ax.axis("off")
    member(ax, pts[0], pts[1]); member(ax, pts[1], pts[2])
    for i, (p, xl, yl) in enumerate(((pts[0], r"$U_1$", r"$U_2$"), (pts[1], r"$U_3$", r"$U_4$"), (pts[2], r"$U_5$", r"$U_6$"))):
        jnode(ax, *p, str(i + 1), r=0.2, fs=12)
        dofs(ax, *p, xl, yl, ln=0.6, fs=14, off=0.24, color=MAROON)
    ebox(ax, *(0.5 * (pts[0] + pts[1]) + [0.35, -0.45]), "1"); ebox(ax, *(0.5 * (pts[1] + pts[2]) + [-0.35, -0.45]), "2")
    ax.set_title("(b) assembled: global numbers", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_assem.svg", "fig_assem", "Two inclined elements: (a) separately, each with its own dofs u1 to u4; (b) joined at node 2, with global dofs U1 to U6, two per node; element 2's u1, u2 become U3, U4")


rep.append(fig_assem())


# ---- §4 where each element lands in [K]: Worked Example 4.1 -----------------------------------------
def fig_Kmap():
    K = TX["K"] / 1e5
    cols = {1: "#D3E4F3", 2: "#F3D6DB", 3: "#D9EEDF"}
    fig, ax = plt.subplots(figsize=(6.6, 6.0))
    ax.set_xlim(-1.2, 6.2); ax.set_ylim(-0.4, 7.3); ax.set_aspect("equal"); ax.axis("off")
    who = [[[e + 1 for e in range(3) if (r + 1) in TX["dofs"][e] and (cc + 1) in TX["dofs"][e] and abs(TX["k"][e][TX["dofs"][e].index(r + 1), TX["dofs"][e].index(cc + 1)]) > 1e-9]
            for cc in range(6)] for r in range(6)]
    for r in range(6):
        for cc in range(6):
            x, y = cc, 5 - r; es = who[r][cc]
            if len(es) == 1:
                fc = cols[es[0]]
            elif len(es) > 1:
                fc = "#FBE7B5"
            else:
                fc = "white"
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor=fc, edgecolor="#9AA5B5", lw=0.8))
            v = K[r, cc]
            t = "0" if abs(v) < 1e-9 else (f"{v:.0f}" if abs(v - round(v)) < 1e-9 else f"{v:.3g}" if abs(v) >= 10 else f"{v:.2f}")
            ax.text(x + 0.5, y + 0.55, t.replace("-", "\u2212"), ha="center", va="center", fontsize=12.5, color=INK if es else GREY)
            if len(es) > 1:
                ax.text(x + 0.5, y + 0.18, "+".join(str(e) for e in es), ha="center", va="center", fontsize=9.5, color=MAROON)
    for i in range(6):
        ax.text(i + 0.5, 6.25, rf"$U_{i + 1}$", ha="center", va="center", fontsize=14, color=INK)
        ax.text(-0.45, 5.5 - i, rf"$U_{i + 1}$", ha="center", va="center", fontsize=14, color=INK)
    ax.add_patch(Rectangle((0, 0), 6, 6, facecolor="none", edgecolor=NAVY, lw=1.8))
    leg = [(cols[1], "el. 1: dofs 1, 2, 3, 4"), (cols[2], "el. 2: dofs 3, 4, 5, 6"), (cols[3], "el. 3: dofs 1, 2, 5, 6"), ("#FBE7B5", "sum of two elements")]
    for i, (fc, t) in enumerate(leg):
        xx = 0.0 if i % 2 == 0 else 3.1; yy = 6.95 if i < 2 else 6.6
        ax.add_patch(Rectangle((xx, yy - 0.12), 0.28, 0.24, facecolor=fc, edgecolor="#9AA5B5", lw=0.8))
        ax.text(xx + 0.38, yy, t, va="center", fontsize=11, color=INK)
    ax.text(3.0, -0.25, r"$[K]\times10^{-5}\ \ (\mathrm{kN\,m^{-1}})$", ha="center", va="center", fontsize=13, color=INK)
    return save_svg(fig, OUT / "fig_Kmap.svg", "fig_Kmap", "The 6 by 6 global stiffness matrix of Worked Example 4.1 in units of 10 to the 5 kN per m, each cell coloured by the element that fills it; K33 = 24.9 and K66 = 23.6 are sums of two elements")


rep.append(fig_Kmap())


# ---- §5 Worked Example 4.1 (text Fig. 4.5) ----------------------------------------------------------
def fig_we41():
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 4.4))
    n = [np.array(p) for p in WN]
    ax = axs[0]; ax.set_xlim(-2.0, 6.0); ax.set_ylim(-1.8, 7.4); ax.set_aspect("equal"); ax.axis("off")
    for i, j in WM:
        member(ax, n[i - 1], n[j - 1], lw=5)
    pin(ax, 0, -0.08, s=0.38); roller_wall(ax, -0.06, 5.0, s=0.38)
    arrow(ax, (4.0, -0.15), (4.0, -1.35), color=MAROON, lw=3, ms=18); ax.text(4.15, -1.15, r"$10\ \mathrm{kN}$", fontsize=15, color=MAROON)
    dim(ax, (0, -1.6), (4, -1.6), r"$4\ \mathrm{m}$", fontsize=15)
    dim(ax, (-1.4, 0), (-1.4, 5), r"$5\ \mathrm{m}$", side="left", fontsize=15)
    ax.set_title("(a) the truss", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-1.6, 6.4); ax.set_ylim(-1.8, 7.4); ax.set_aspect("equal"); ax.axis("off")
    for e, (i, j) in enumerate(WM):
        member(ax, n[i - 1], n[j - 1], lw=4)
    for k, p in enumerate(n):
        jnode(ax, *p, str(k + 1), r=0.22, fs=13)
        sh = (-0.32, -0.32) if k == 0 else (0.0, 0.0)
        dofs(ax, *p, rf"$U_{2 * k + 1}$", rf"$U_{2 * k + 2}$", ln=0.75, fs=14, off=0.26, color=MAROON, sx=sh[0], sy=sh[1])
    ebox(ax, 2.0, -0.45 + 0.9, "1"); ebox(ax, 2.35, 2.75, "2"); ebox(ax, 0.45, 2.5, "3")
    ax.text(2.2, 6.95, r"el. 1: $1\to2$, el. 2: $2\to3$, el. 3: $1\to3$", ha="center", fontsize=12.5, color=INK)
    ax.set_title("(b) elements and global dofs", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_we41.svg", "fig_we41", "Worked Example 4.1: a right-angled truss 4 m wide and 5 m tall, pinned at node 1, on a roller against a wall at node 3, with 10 kN down at node 2; three elements and global dofs U1 to U6")


rep.append(fig_we41())


# ---- §6 the solved truss: deformed shape and member forces (text Fig. 4.6) ---------------------------
def deformed(ax, nodes, members, res, scale, fs=13, offs=None):
    xy = np.array(nodes); d = xy + scale * res["U"].reshape(-1, 2)
    for e, (i, j) in enumerate(members):
        member(ax, xy[i - 1], xy[j - 1], lw=1.4, color=GREY, ls="--", z=1)
        N = res["N"][e]; col = TEAL if N > 1e-9 else (MAROON if N < -1e-9 else GREY)
        member(ax, d[i - 1], d[j - 1], lw=4.5, color=col)
        m = 0.5 * (d[i - 1] + d[j - 1]) + (offs[e] if offs else 0)
        ax.text(*m, mn(N) + " kN\n" + ("tension" if N > 0 else "compression"), ha="center", va="center", fontsize=fs, color=col,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=LIGHT, edgecolor="none", alpha=0.9), zorder=8)
    for k, p in enumerate(d):
        jnode(ax, *p, str(k + 1), r=0.2, fs=12)
    return d


def fig_we41_def():
    fig, ax = plt.subplots(figsize=(6.2, 5.6))
    ax.set_xlim(-2.6, 6.4); ax.set_ylim(-2.7, 6.6); ax.set_aspect("equal"); ax.axis("off")
    sc = 4e4
    deformed(ax, WN, WM, TX, sc, offs=[np.array([0.0, -0.8]), np.array([1.25, 0.45]), np.array([-1.35, 0.0])])
    pin(ax, 0, -0.08, s=0.34); roller_wall(ax, -0.06, 5.0 + sc * TX["U"][5], s=0.34)
    arrow(ax, (4.0 + sc * TX["U"][2], -0.15 + sc * TX["U"][3]), (4.0 + sc * TX["U"][2], -1.3 + sc * TX["U"][3]), color=INK, lw=2.4, ms=16)
    ax.text(4.15 + sc * TX["U"][2], -1.0 + sc * TX["U"][3], r"$10\ \mathrm{kN}$", fontsize=13, color=INK)
    ax.text(1.9, 6.35, rf"displacements $\times{sc:.0f}$ (dashed: undeformed)", ha="center", fontsize=12, color=INK)
    ax.text(1.9, 5.85, rf"$B_1={TX['B'][1]:.2f},\ B_2={TX['B'][2]:.0f},\ B_5={TX['B'][5]:.2f}\ \mathrm{{kN}}$", ha="center", fontsize=12.5, color=INK)
    return save_svg(fig, OUT / "fig_we41_def.svg", "fig_we41_def", "Worked Example 4.1 solved: the deformed shape magnified 40000 times; member 1 in compression 8.01 kN, member 2 in tension 12.81 kN, member 3 in compression 10 kN")


rep.append(fig_we41_def())


# ---- §6 equilibrium of joint 2: free body and force polygon ---------------------------------------
def fig_joint2():
    N1, N2 = MJ["N"][0], MJ["N"][1]
    e2 = np.array([-4.0, 5.0]) / np.hypot(4, 5)
    f1 = N1 * np.array([-1.0, 0.0]); f2 = N2 * e2; P = np.array([0.0, -10.0])
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.7), gridspec_kw={"width_ratios": [1.15, 1]})
    ax = axs[0]; ax.set_xlim(-3.6, 2.0); ax.set_ylim(-2.4, 2.8); ax.set_aspect("equal"); ax.axis("off")
    member(ax, (0, 0), (-2.6, 0), lw=7, color="#E3E8EF", z=0); member(ax, (0, 0), tuple(2.7 * e2), lw=7, color="#E3E8EF", z=0)
    jnode(ax, 0, 0, "2", r=0.22, fs=13)
    arrow(ax, (-0.25, 0), (-1.9, 0), color=MAROON, lw=2.6, ms=16); ax.text(-1.9, 0.18, r"$N_1$", ha="center", va="bottom", fontsize=16, color=MAROON)
    arrow(ax, tuple(0.25 * e2), tuple(2.05 * e2), color=TEAL, lw=2.6, ms=16); ax.text(*(2.05 * e2 + [0.25, 0.0]), r"$N_2$", ha="left", fontsize=16, color=TEAL)
    arrow(ax, (0, -0.25), (0, -1.9), color=INK, lw=2.6, ms=16); ax.text(0.15, -1.55, r"$10\ \mathrm{kN}$", fontsize=14, color=INK)
    ax.text(-3.5, -2.35, "forces drawn as\ntension (pulling)", fontsize=11, color=INK, va="bottom")
    ax.set_title("(a) free body of joint 2", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-1.6, 11.0); ax.set_ylim(-11.6, 1.8); ax.set_aspect("equal"); ax.axis("off")
    o = np.array([0.0, 0.0]); a = o + P; b_ = a + f1; c_ = b_ + f2
    arrow(ax, tuple(o), tuple(a), color=INK, lw=2.6, ms=16); ax.text(-0.3, -5, r"$10$", ha="right", va="center", fontsize=15, color=INK)
    arrow(ax, tuple(a), tuple(b_), color=MAROON, lw=2.6, ms=16); ax.text(4.0, -10.5, rf"$|N_1|={abs(N1):.2f}$", ha="center", va="top", fontsize=15, color=MAROON)
    arrow(ax, tuple(b_), tuple(c_), color=TEAL, lw=2.6, ms=16); ax.text(4.6, -4.4, rf"$N_2={N2:.2f}$", ha="left", va="center", fontsize=15, color=TEAL)
    ax.text(5.0, 1.0, "closes: the joint is in equilibrium", ha="center", fontsize=12, color=GREEN)
    ax.set_title("(b) force polygon, head to tail (kN)", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_joint2.svg", "fig_joint2", "Joint 2 of Worked Example 4.1: the 10 kN load, the push of member 1 (8 kN) and the pull of member 2 (12.81 kN) form a closed force triangle")


rep.append(fig_joint2())


# ---- Example 1: two bars meeting at a loaded joint ------------------------------------------------
def fig_x1():
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    ax.set_xlim(-2.2, 6.6); ax.set_ylim(-1.9, 4.4); ax.set_aspect("equal"); ax.axis("off")
    n = [np.array(p) for p in X1N]
    for i, j in X1M:
        member(ax, n[i - 1], n[j - 1], lw=5)
    pin_wall(ax, -0.08, 0.0, s=0.34); pin_wall(ax, -0.08, 3.0, s=0.34)
    for k, p in enumerate(n):
        jnode(ax, *p, str(k + 1), r=0.21, fs=13)
    dofs(ax, *n[2], r"$U_5$", r"$U_6$", ln=0.7, fs=14, off=0.26, color=MAROON)
    arrow(ax, (4.0, -0.25), (4.0, -1.35), color=MAROON, lw=3, ms=18); ax.text(4.15, -1.25, r"$20\ \mathrm{kN}$", fontsize=14, color=MAROON)
    ebox(ax, 2.0, -0.42, "1"); ebox(ax, 2.25, 1.85, "2")
    ax.text(1.0, -0.95, r"$A_1=0.002\ \mathrm{m^2}$", ha="center", fontsize=12.5, color=NAVY)
    ax.text(3.0, 2.25, r"$A_2=0.003\ \mathrm{m^2}$", ha="left", fontsize=12.5, color=NAVY)
    dim(ax, (0, -1.7), (4, -1.7), r"$4\ \mathrm{m}$", fontsize=14)
    dim(ax, (-1.35, 0), (-1.35, 3), r"$3\ \mathrm{m}$", side="left", fontsize=14)
    return save_svg(fig, OUT / "fig_x1.svg", "fig_x1", "Two bars pinned to a wall at nodes 1 and 2, 3 m apart, meeting at node 3, 4 m from the wall, which carries 20 kN downward")


rep.append(fig_x1())


# ---- Example 2: the triangular truss ---------------------------------------------------------
def fig_x2():
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.8))
    n = [np.array(p) for p in X2N]
    ax = axs[0]; ax.set_xlim(-1.4, 7.6); ax.set_ylim(-2.1, 5.6); ax.set_aspect("equal"); ax.axis("off")
    for i, j in X2M:
        member(ax, n[i - 1], n[j - 1], lw=4.5)
    pin(ax, 0, -0.22, s=0.34); roller(ax, 6, -0.22, s=0.34)
    for k, p in enumerate(n):
        jnode(ax, *p, str(k + 1), r=0.21, fs=13)
    arrow(ax, (3.0, 5.55), (3.0, 4.3), color=INK, lw=3, ms=18); ax.text(3.15, 5.25, r"$16\ \mathrm{kN}$", fontsize=14, color=INK)
    ebox(ax, 3.0, 0.4, "1"); ebox(ax, 4.85, 2.3, "2"); ebox(ax, 1.15, 2.3, "3")
    dim(ax, (0, -1.85), (6, -1.85), r"$6\ \mathrm{m}$", fontsize=14)
    dim(ax, (7.1, 0), (7.1, 4), r"$4\ \mathrm{m}$", side="right", fontsize=14)
    ax.set_title("(a) the truss", fontsize=14, color=INK)
    ax = axs[1]; ax.set_xlim(-2.4, 8.4); ax.set_ylim(-2.1, 5.6); ax.set_aspect("equal"); ax.axis("off")
    deformed(ax, X2N, X2M, X2, 6e4, fs=12, offs=[np.array([0.0, -0.75]), np.array([1.75, 0.3]), np.array([-1.75, 0.3])])
    ax.text(3.0, 5.2, r"displacements $\times60000$", ha="center", fontsize=12, color=INK)
    ax.set_title("(b) solved", fontsize=14, color=INK)
    return save_svg(fig, OUT / "fig_x2.svg", "fig_x2", "A triangular truss of span 6 m and height 4 m on a pin and a roller with 16 kN at the apex; solved, the tie carries 6 kN tension and both rafters 10 kN compression")


rep.append(fig_x2())

for r in rep:
    print(r)
