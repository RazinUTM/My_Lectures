"""Figures for Eigenproblems, Part 1 (Week 6): buckling. SVG with text as paths. Run: python3 figs_buck.py
Numbers come from code/fe_buckling.py, imported directly, so a figure never disagrees with the code.
P is positive in compression; the eigenproblem is ([K] - P[KG]){D} = 0. Beam signs as Week 3 (w up, M sagging +)."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_buckling as fb

plt.rcParams["svg.hashsalt"] = "seaa4243-buckling"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_buck"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
COL = "#C9D6E4"
GREEN = "#2E7D5B"
STY = ["-", "--", "-.", (0, (7, 2.5))]   # no dotted style: the exact solution is drawn with dots
MCOL = [NAVY, MAROON, TEAL, GREEN]

# Worked Example 5.2 data (E, I = 0.2^4/12, L), as in fe_buckling.py
E, I, L = 200e6, 0.2 ** 4 / 12, 4.0
EI = E * I
PCR = fb.euler(EI, L)


# ---- drawing helpers ---------------------------------------------------------------------
def pin_v(ax, x, y, s=0.28, up=True):
    """pin support whose apex is at (x, y); the triangle points up (support below) or down (support above)."""
    sg = 1 if up else -1
    ax.add_patch(Polygon([[x, y], [x - s * 0.7, y - sg * s], [x + s * 0.7, y - sg * s]], closed=True, facecolor=LIGHT, edgecolor=NAVY, lw=1.8, zorder=4))
    yb = y - sg * s
    ax.plot([x - s, x + s], [yb, yb], color=NAVY, lw=1.6, zorder=4)
    for xx in np.linspace(x - s, x + s - 0.12, 5):
        ax.plot([xx, xx + 0.12], [yb - sg * 0.12, yb], color=NAVY, lw=1.0, zorder=4)


def roller_guide(ax, x, y, s=0.28):
    """top support of a column that holds w but lets the end slide axially: a pin between two vertical guides."""
    ax.add_patch(Circle((x, y), 0.07, facecolor=LIGHT, edgecolor=NAVY, lw=1.6, zorder=5))
    for dx in (-0.2, 0.2):
        ax.plot([x + dx, x + dx], [y - 0.32, y + 0.32], color=NAVY, lw=1.8, zorder=4)
        for yy in np.linspace(y - 0.3, y + 0.2, 4):
            ax.plot([x + dx, x + dx + np.sign(dx) * 0.11], [yy, yy + 0.11], color=NAVY, lw=1.0)


def fixed_h(ax, x, y, w=0.5, up=True):
    """fixed support: a hatched horizontal wall under (up) or over (not up) the column end at (x, y)."""
    sg = 1 if up else -1
    ax.plot([x - w, x + w], [y, y], color=NAVY, lw=2.6, zorder=4)
    for xx in np.linspace(x - w, x + w - 0.13, 7):
        ax.plot([xx, xx + 0.13], [y - sg * 0.13, y], color=NAVY, lw=1.1, zorder=4)


def curve_axes(ax, xlabel="", ylabel=""):
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(1.0); ax.spines[s].set_color(INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=14)
    ax.set_xlabel(xlabel, fontsize=16, color=INK); ax.set_ylabel(ylabel, fontsize=16, color=INK)
    ax.grid(color="#D6DEE8", lw=0.8)


def couple(ax, x, y, r=0.28, ccw=True, color=MAROON, lw=2.0, ms=14, t0=None, t1=None):
    if t0 is None:
        t0, t1 = (-40, 220) if ccw else (220, -40)
    t = np.radians(np.linspace(t0, t1, 60))
    xs, ys = x + r * np.cos(t), y + r * np.sin(t)
    ax.plot(xs[:-3], ys[:-3], color=color, lw=lw, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((xs[-6], ys[-6]), (xs[-1], ys[-1]), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0))


# ---- 1 · governed by the load, or not (n1) -------------------------------------------------------
def fig_ungoverned():
    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.9), gridspec_kw={"width_ratios": [1.45, 1]})
    ax = axs[0]
    ax.set_xlim(-0.6, 6.0); ax.set_ylim(-2.25, 1.5); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 5.2], [0, 0], color=GREY, lw=1.2, ls=(0, (4, 3)))
    xs = np.linspace(0, 5.2, 101); w = -0.75 * np.sin(np.pi * xs / 5.2)
    ax.plot(xs, w, color=NAVY, lw=4, solid_capstyle="round")
    ax.plot([0, 5.2], [0.62, 0.62], color=TEAL, lw=1.5)
    for xx in np.linspace(0.1, 5.1, 9):
        arrow(ax, (xx, 0.62), (xx, 0.12), color=TEAL, lw=1.4, ms=10)
    ax.text(2.6, 0.72, r"$q$", ha="center", va="bottom", fontsize=17, color=TEAL)
    pin_v(ax, 0, -0.05); pin_v(ax, 5.2, -0.05)
    ax.text(2.6, -1.05, r"one solution: $w\propto q$", ha="center", va="top", fontsize=15, color=NAVY)
    ax.text(2.6, -1.55, r"$[K]\{D\}=\{R\}$", ha="center", va="top", fontsize=16, color=INK)
    ax.text(-0.5, 1.4, r"(a) statics", ha="left", va="top", fontsize=15, color=INK)
    ax = axs[1]
    ax.set_xlim(-1.9, 2.3); ax.set_ylim(-0.75, 5.85); ax.set_aspect("equal"); ax.axis("off")
    H = 4.0
    ys = np.linspace(0, H, 101)
    ax.plot([0, 0], [0, H], color=NAVY, lw=4, solid_capstyle="round")
    for a, al in ((0.35, 0.9), (0.7, 0.75), (1.05, 0.6)):
        ax.plot(a * np.sin(np.pi * ys / H), ys, color=MAROON, lw=2.2, ls=(0, (5, 3)), alpha=al)
    pin_v(ax, 0, -0.02); pin_v(ax, 0, H + 0.02, up=False)
    arrow(ax, (0, H + 1.05), (0, H + 0.36), color=MAROON, lw=3, ms=18)
    ax.text(0.2, H + 0.75, r"$P=P_{cr}$", ha="left", va="center", fontsize=16, color=MAROON)
    ax.text(1.25, 1.4, "straight, or\nbent by any\namount", ha="left", va="center", fontsize=14, color=MAROON, linespacing=1.25)
    ax.text(-1.85, 5.82, r"(b) buckling", ha="left", va="top", fontsize=15, color=INK)
    ax.text(0.2, -0.45, r"$([K]-P[K_G])\{D\}=\{0\}$", ha="center", va="top", fontsize=15, color=INK)
    fig.tight_layout(w_pad=0.5)
    return save_svg(fig, OUT / "fig_ungoverned.svg", "fig_ungoverned", "Two problems. (a) A simply supported beam under a load q: the deflection is unique and proportional to q, [K]{D} = {R}. (b) A pinned column under P = Pcr: the straight shape and bent shapes of any amplitude all satisfy equilibrium, ([K] - P[KG]){D} = {0}")


rep.append(fig_ungoverned())


# ---- 2 · the deflected slice with the constant axial load (text Fig. 5.5) --------------------------------
def fig_slice():
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.set_xlim(-1.4, 8.2); ax.set_ylim(-1.75, 2.45); ax.set_aspect("equal"); ax.axis("off")
    x0, x1, h, dw = 2.4, 4.9, 1.1, 0.6
    ax.add_patch(Polygon([[x0, -h / 2], [x1, dw - h / 2], [x1, dw + h / 2], [x0, h / 2]], closed=True, facecolor=FILL, edgecolor=NAVY, lw=2))
    ax.plot([x0, x1], [0, dw], color=NAVY, lw=1.2, ls=(0, (4, 3)))
    ax.plot([x0, x1], [0, 0], color=GREY, lw=1.0, ls=(0, (2, 2)))
    for xx in np.linspace(x0 + 0.2, x1 - 0.2, 6):
        yb = (xx - x0) / (x1 - x0) * dw - h / 2
        arrow(ax, (xx, yb - 0.55), (xx, yb - 0.05), color=TEAL, lw=1.5, ms=10)
    ax.text(3.65, -1.25, r"$q\,dx$", ha="center", va="top", fontsize=15, color=TEAL)
    arrow(ax, (x0 - 0.15, -0.45), (x0 - 0.15, 0.45), color=MAROON, lw=2.4, ms=15); ax.text(x0 - 0.05, 0.62, r"$V$", ha="left", va="bottom", fontsize=17, color=MAROON)
    arrow(ax, (x1 + 0.15, dw + 0.45), (x1 + 0.15, dw - 0.45), color=MAROON, lw=2.4, ms=15); ax.text(x1 + 0.3, dw - 0.55, r"$V+dV$", ha="left", va="top", fontsize=17, color=MAROON)
    couple(ax, x0, 0.0, r=0.82, ccw=False, color=NAVY, t0=232, t1=128, ms=14)
    ax.text(x0 - 0.95, -0.35, r"$M$", ha="right", va="center", fontsize=17, color=NAVY)
    couple(ax, x1, dw, r=0.82, ccw=True, color=NAVY, t0=-52, t1=52, ms=14)
    ax.text(x1 + 0.95, dw + 0.62, r"$M+dM$", ha="left", va="bottom", fontsize=17, color=NAVY)
    arrow(ax, (x0 - 2.0, 0), (x0 - 0.05, 0), color=AMBER, lw=3.2, ms=18); ax.text(x0 - 2.05, 0.12, r"$P$", ha="left", va="bottom", fontsize=17, color="#9A6A00")
    arrow(ax, (x1 + 2.6, dw), (x1 + 0.05, dw), color=AMBER, lw=3.2, ms=18); ax.text(x1 + 2.55, dw + 0.12, r"$P$", ha="right", va="bottom", fontsize=17, color="#9A6A00")
    ax.add_patch(Circle((x1, dw), 0.07, facecolor=NAVY, edgecolor=NAVY, zorder=6)); ax.text(x1 - 0.12, dw + 0.12, r"$n$", ha="right", va="bottom", fontsize=15, color=NAVY)
    ax.plot([x1 - 0.3, x1 - 0.3], [0, dw * (x1 - 0.3 - x0) / (x1 - x0)], color=INK, lw=1.2)
    ax.text(x1 - 0.4, dw * 0.38, r"$dw$", ha="right", va="center", fontsize=15, color=INK)
    dim(ax, (x0, 1.55), (x1, 1.55), r"$dx$", side="above", fontsize=15)
    return save_svg(fig, OUT / "fig_slice.svg", "fig_slice", "The slice dx of a beam with a constant axial compression P: its right face is higher than its left face by dw. Shear V up on the left face and V + dV down on the right, sagging moment M and M + dM, load q dx up, and P pushing on both faces; about the point n on the right face the left P has a lever arm dw")


rep.append(fig_slice())


# ---- 3 · Worked Example 5.2: the column and its two elements (text Fig. 5.6) ----------------------------
def fig_we52():
    fig, ax = plt.subplots(figsize=(7.4, 5.0))
    ax.set_xlim(-2.4, 6.2); ax.set_ylim(-1.3, 5.6); ax.set_aspect("equal"); ax.axis("off")
    H = 4.0
    ax.add_patch(Rectangle((-0.11, 0), 0.22, H, facecolor=COL, edgecolor=NAVY, lw=2, zorder=2))
    pin_v(ax, 0, -0.02); pin_v(ax, 0, H + 0.02, up=False)
    arrow(ax, (0, H + 1.2), (0, H + 0.36), color=MAROON, lw=3, ms=18); ax.text(0.2, H + 0.95, r"$P$", ha="left", va="center", fontsize=17, color=MAROON)
    arrow(ax, (0, -1.2), (0, -0.36), color=MAROON, lw=3, ms=18); ax.text(0.2, -0.95, r"$P$", ha="left", va="center", fontsize=17, color=MAROON)
    dim(ax, (-0.9, 0), (-0.9, H), r"$4\ \mathrm{m}$", side="left", fontsize=15)
    ax.text(-2.3, 5.5, r"(a)", ha="left", va="top", fontsize=15, color=INK)
    xb = 3.2
    ax.plot([xb, xb], [0, H], color=NAVY, lw=4)
    for k, yn in enumerate((H, H / 2, 0)):
        node(ax, xb, yn, str(k + 1), r=0.2, fontsize=12, color=NAVY)
        arrow(ax, (xb + 0.22, yn), (xb + 1.15, yn), color=MAROON, lw=2.2, ms=14)
        ax.text(xb + 1.22, yn, rf"$D_{{{2 * k + 1}}}$", ha="left", va="center", fontsize=16, color=MAROON)
        couple(ax, xb, yn, r=0.45, ccw=True, color=TEAL, ms=13, t0=110, t1=250)
        ax.text(xb - 0.55, yn + 0.32, rf"$D_{{{2 * k + 2}}}$", ha="right", va="bottom", fontsize=16, color=TEAL)
    for e, ym in ((1, 3 * H / 4), (2, H / 4)):
        ax.add_patch(Rectangle((xb + 0.25, ym - 0.18), 0.36, 0.36, facecolor=LIGHT, edgecolor=NAVY, lw=1.3))
        ax.text(xb + 0.43, ym, str(e), ha="center", va="center", fontsize=12, color=NAVY)
    ax.text(xb - 1.3, 5.5, r"(b)", ha="left", va="top", fontsize=15, color=INK)
    ax.text(xb + 2.6, 0.2, "held:\n" + r"$D_1=D_5=0$", ha="center", va="bottom", fontsize=14, color=GREY, linespacing=1.3)
    return save_svg(fig, OUT / "fig_we52.svg", "fig_we52", "Worked Example 5.2: (a) a column 4 m long, pinned at both ends, compressed by P; (b) two elements of 2 m with nodes 1 (top), 2 and 3; node n carries the deflection D(2n-1) and the rotation D(2n); the pins hold D1 and D5")


rep.append(fig_we52())


# ---- 4 · one element, pinned-pinned: the two modes against the exact ones (n4) ----------------------------
def fig_onel():
    r1 = fb.buckling(1, 1.0, 1.0)
    zs = fb.exact_z(("pinned", "pinned"), 2)
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.2))
    labs = [r"mode 1: $12EI/L^2$ (exact $\pi^2EI/L^2$)", r"mode 2: $60EI/L^2$ (exact $4\pi^2EI/L^2$)"]
    for j, ax in enumerate(axs):
        xs, w = fb.mode_shape(r1, j)
        ax.plot(xs, fb.exact_mode(("pinned", "pinned"), zs[j], 1.0, xs), color=GREY, lw=2.2, ls=(0, (4, 3)), label="exact")
        ax.plot(xs, w, color=MCOL[j], lw=2.8, label="one Hermite element")
        ax.axhline(0, color=INK, lw=0.8)
        ax.plot([0, 1], [0, 0], "o", ms=9, color=NAVY, mfc=LIGHT, mew=2)
        curve_axes(ax, r"$x/L$", r"$w$ (max $=1$)"); ax.set_xlim(-0.02, 1.02); ax.set_ylim(-1.25, 1.35)
        ax.set_title(labs[j], fontsize=15, color=INK)
        ax.legend(frameon=False, fontsize=13, loc="lower left")
    fig.tight_layout(w_pad=2)
    return save_svg(fig, OUT / "fig_onel.svg", "fig_onel", "One pinned-pinned element: mode 1 has end rotations 1 and -1 and is close to the exact half sine wave; mode 2 has equal end rotations and approximates the full sine wave. The loads are 12 and 60 EI/L^2 against 9.87 and 39.5 EI/L^2")


rep.append(fig_onel())


# ---- 5 · a small lateral load amplified by P (n4) ----------------------------------------------------------
def amp_exact(r):
    P = r * PCR; kk = math.sqrt(P / EI)
    return (1 / (P * kk ** 2) * (1 / math.cos(kk * L / 2) - 1) - L ** 2 / (8 * P)) / (5 * L ** 4 / (384 * EI))


def amp_fe(ne, r):
    K, KG, _, Le = fb.assemble(ne, EI, L)
    R = np.zeros(K.shape[0])
    for e in range(ne):
        R[2 * e:2 * e + 4] += np.array([Le / 2, Le ** 2 / 12, Le / 2, -Le ** 2 / 12])
    fr = fb.free_dofs(ne, ("pinned", "pinned")); Kr, KGr = K[np.ix_(fr, fr)], KG[np.ix_(fr, fr)]
    D = np.linalg.solve(Kr - r * PCR * KGr, R[fr]); D0 = np.linalg.solve(Kr, R[fr])
    m = fr.index(2 * (ne // 2))
    return D[m] / D0[m]


def fig_amp():
    rs = np.linspace(0.0, 0.985, 200)
    r2 = fb.buckling(2, EI, L)
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.8))
    ax = axs[0]
    ax.plot(rs, [1 / (1 - r) for r in rs], color=GREY, lw=2, ls=(0, (4, 3)), label=r"$1/(1-P/P_{cr})$")
    ax.plot(rs[1:], [amp_exact(r) for r in rs[1:]], color=NAVY, lw=2.8, label="exact, (5.70)")
    ax.plot(rs, [amp_fe(2, r) for r in rs], color=MAROON, lw=2.2, ls="--", label="FE, 2 elements")
    ax.axvline(1.0, color=INK, lw=1)
    curve_axes(ax, r"$P/P_{cr}$", r"$w/w_0$ at mid-height"); ax.set_xlim(0, 1.04); ax.set_ylim(0, 30)
    ax.legend(frameon=False, fontsize=13, loc="upper left")
    ax.annotate(f"{amp_exact(0.95):.2f} at 0.95", (0.95, amp_exact(0.95)), (0.38, 14), fontsize=13, color=NAVY, arrowprops=dict(arrowstyle="-", color=NAVY, lw=1))
    ax = axs[1]
    rr = np.linspace(0, 1.6, 300)
    ax.plot(rr, [np.prod(1 - r * PCR / r2["P"]) for r in rr], color=MAROON, lw=2.6)
    ax.axhline(0, color=INK, lw=0.9)
    p1 = r2["P"][0] / PCR
    ax.plot([p1], [0], "o", ms=8, color=MAROON, mfc=LIGHT, mew=2)
    ax.annotate(rf"$P_1/P_{{cr}}={p1:.4f}$" + "\n(2 elements)", (p1, 0), (0.98, 0.55), fontsize=13, color=MAROON, arrowprops=dict(arrowstyle="-", color=MAROON, lw=1))
    curve_axes(ax, r"$P/P_{cr}$", r"$|[K]-P[K_G]|\ /\ |[K]|$"); ax.set_xlim(0, 1.6); ax.set_ylim(-0.35, 1.05)
    fig.tight_layout(w_pad=2.4)
    return save_svg(fig, OUT / "fig_amp.svg", "fig_amp", "Left: the mid-height deflection of the pinned column of Worked Example 5.2 under a small uniform lateral load, divided by its value without P, against P/Pcr: exact, two elements and 1/(1 - P/Pcr); all grow without bound as P approaches the critical load. Right: the determinant of [K] - P[KG] divided by that of [K] for two elements falls to zero at the first buckling load, 1.0075 Pcr")


rep.append(fig_amp())


# ---- 6 · the first four buckling modes, 2 and 8 elements (text Fig. 5.7) -----------------------------------
def fig_modes():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 5.6), sharey=True)
    zs = fb.exact_z(("pinned", "pinned"), 4)
    for ax, ne in zip(axs, (2, 8)):
        res = fb.buckling(ne, EI, L)
        for j in range(4):
            xs, w = fb.mode_shape(res, j)
            ax.plot(w, xs, ls=STY[j], color=MCOL[j], lw=2.4, label=f"mode {j + 1}: {res['P'][j]:,.0f} kN".replace(",", " "))
            xe = np.linspace(0, L, 17)
            ax.plot(fb.exact_mode(("pinned", "pinned"), zs[j], L, xe), xe, "o", ms=4, color=MCOL[j], alpha=0.75)
        ax.plot(np.zeros(ne + 1), res["x"], "s", ms=6, color=INK)
        ax.axvline(0, color=GREY, lw=0.8)
        curve_axes(ax, "magnitude", r"$x$ from node 1 [m]" if ne == 2 else "")
        ax.set_xlim(-1.08, 1.08); ax.set_ylim(L + 0.05, -0.05)
        ax.set_title(f"{ne} elements; dots: exact", fontsize=15, color=INK)
        ax.legend(frameon=False, fontsize=13, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1, handlelength=2.2)
    fig.tight_layout(w_pad=1.5)
    return save_svg(fig, OUT / "fig_modes.svg", "fig_modes", "The first four buckling modes of the pinned column of Worked Example 5.2, node 1 at the top: with two elements modes 1 and 2 are close to the exact half and full sine waves, modes 3 and 4 are rough; with eight elements all four lie on the exact shapes")


rep.append(fig_modes())


def fig_modes_s():
    """Slide version of fig_modes for deck_b6 (build_b6.py): the same modes with the column drawn horizontally, in two wide
    panels with larger text, so that it reads on a 1920 x 1080 slide below the table of mode vectors."""
    fig, axs = plt.subplots(1, 2, figsize=(15.6, 3.7), sharey=True)
    zs = fb.exact_z(("pinned", "pinned"), 4)
    for ax, ne in zip(axs, (2, 8)):
        res = fb.buckling(ne, EI, L)
        for j in range(4):
            xs, w = fb.mode_shape(res, j)
            ax.plot(xs, w, ls=STY[j], color=MCOL[j], lw=2.6, label=f"{j + 1}: {res['P'][j]:,.0f} kN".replace(",", " "))
            xe = np.linspace(0, L, 17)
            ax.plot(xe, fb.exact_mode(("pinned", "pinned"), zs[j], L, xe), "o", ms=4.5, color=MCOL[j], alpha=0.75)
        ax.plot(res["x"], np.zeros(ne + 1), "s", ms=7, color=INK)
        ax.axhline(0, color=GREY, lw=0.8)
        curve_axes(ax, r"$x$ from node 1 [m]", "$w$ (max = 1)" if ne == 2 else "")
        ax.tick_params(labelsize=16); ax.xaxis.label.set_size(18); ax.yaxis.label.set_size(18)
        ax.set_xlim(-0.05, L + 0.05); ax.set_ylim(-1.15, 1.15)
        ax.set_title(f"{ne} elements; dots: exact", fontsize=18, color=INK)
        lg = ax.legend(frameon=False, fontsize=16, loc="center left", bbox_to_anchor=(1.0, 0.5), title="mode: P", title_fontsize=16, handlelength=2.0)
        lg._legend_box.align = "left"
    fig.tight_layout(w_pad=2.0)
    return save_svg(fig, OUT / "fig_modes_s.svg", "fig_modes_s", "The first four buckling modes of the pinned column of Worked Example 5.2 with two and with eight elements, drawn along the column: two elements give modes 1 and 2 close to the exact sine waves and modes 3 and 4 rough; eight elements put all four on the exact shapes")


rep.append(fig_modes_s())


# ---- 7 · the four classical columns (n6) ------------------------------------------------------------------
def fig_cases():
    fig, ax = plt.subplots(figsize=(10.4, 4.7))
    ax.set_xlim(-1.0, 13.4); ax.set_ylim(-2.0, 5.0); ax.set_aspect("equal"); ax.axis("off")
    H = 3.6
    for c, (name, ends) in enumerate(fb.CASES.items()):
        x0 = c * 3.5 + 0.5
        res = fb.buckling(8, EI, L, ends)
        xs, w = fb.mode_shape(res, 0)
        z1 = fb.exact_z(ends, 1)[0]
        ys = xs / L * H
        ax.plot([x0, x0], [0, H], color=GREY, lw=1, ls=(0, (3, 3)))
        ax.plot(x0 + 0.85 * w, ys, color=NAVY, lw=3.2, solid_capstyle="round")
        xe = np.linspace(0, L, 13)
        ax.plot(x0 + 0.85 * fb.exact_mode(ends, z1, L, xe), xe / L * H, "o", ms=4, color=AMBER)
        e0, e1 = ends
        if e0 == "fixed":
            fixed_h(ax, x0, 0)
        else:
            pin_v(ax, x0, 0)
        top = x0 + 0.85 * w[-1]
        if e1 == "fixed":
            fixed_h(ax, top, H, up=False)
        elif e1 == "pinned":
            pin_v(ax, x0, H, up=False)
        arrow(ax, (top, H + 0.95), (top, H + 0.32 if e1 != "free" else H + 0.05), color=MAROON, lw=2.6, ms=15)
        K = fb.effective_length_factor(ends)
        ax.text(x0 + 0.3, -0.45, name.replace("-", "–"), ha="center", va="top", fontsize=14, color=INK)
        ax.text(x0 + 0.3, -0.92, rf"$K={K:.4g}$".replace("0.6992", "0.699"), ha="center", va="top", fontsize=14, color=MAROON)
        ax.text(x0 + 0.3, -1.38, rf"$P_1={fb.exact_loads(ends, EI, L, 1)[0]:.0f}$ kN", ha="center", va="top", fontsize=14, color=MAROON)
    ax.text(13.3, 4.95, "line: 8 elements\ndots: exact", ha="right", va="top", fontsize=12, color=GREY, linespacing=1.3)
    return save_svg(fig, OUT / "fig_cases.svg", "fig_cases", "The first buckling modes of four columns with the worked example's EI and L = 4 m, node 1 at the bottom: pinned-pinned, K = 1, 16 449 kN; fixed-free, K = 2, 4112 kN; fixed-pinned, K = 0.699, 33 651 kN; fixed-fixed, K = 0.5, 65 797 kN. Eight elements (lines) lie on the exact shapes (dots)")


rep.append(fig_cases())


# ---- 8 · convergence of the buckling loads (n6) ------------------------------------------------------------
def fig_conv():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 4.2))
    ax = axs[0]
    for c, (name, ends) in enumerate(fb.CASES.items()):
        pe = fb.exact_loads(ends, EI, L, 1)[0]
        nes, errs = [], []
        for ne in (1, 2, 4, 8, 16):
            try:
                p = fb.buckling(ne, EI, L, ends)["P"][0]
            except ValueError:
                continue
            nes.append(ne); errs.append(p / pe - 1)
        ax.loglog(nes, errs, marker="o", ls=STY[c], color=MCOL[c], lw=2, ms=6, label=name.replace("-", "–"))
    ax.plot([8, 16, 16, 8], [1e-1, 1e-1, 1e-1 / 16, 1e-1], color=INK, lw=1.2)
    ax.text(17.0, 2.5e-2, "4", fontsize=13, color=INK, va="center"); ax.text(11.3, 1.4e-1, "1", fontsize=13, color=INK, ha="center")
    curve_axes(ax, "number of elements", r"relative error of $P_1$"); ax.set_xticks([1, 2, 4, 8, 16]); ax.set_xticklabels(["1", "2", "4", "8", "16"])
    ax.grid(color="#D6DEE8", lw=0.8, which="both"); ax.legend(frameon=False, fontsize=12.5, loc="lower left", handlelength=3.2)
    ax.set_title("mode 1, four columns", fontsize=15, color=INK)
    ax = axs[1]
    pex = fb.exact_loads(("pinned", "pinned"), EI, L, 4)
    nes = [1, 2, 4, 8, 16]
    for j in range(4):
        errs = []
        for ne in nes:
            P = fb.buckling(ne, EI, L)["P"]
            errs.append(100 * (P[j] / pex[j] - 1) if len(P) > j else np.nan)
        ax.semilogx(nes, errs, marker="o", ls=STY[j], color=MCOL[j], lw=2, ms=6, label=f"mode {j + 1}")
    ax.axhline(1.0, color=GREY, lw=1, ls=(0, (3, 3))); ax.text(1.05, 2.8, "1 %", fontsize=12, color=GREY, ha="left")
    curve_axes(ax, "number of elements", r"error of $P_n$ [%]"); ax.set_xticks(nes); ax.set_xticklabels([str(n) for n in nes]); ax.minorticks_off()
    ax.set_ylim(-3, 60); ax.legend(frameon=False, fontsize=12.5, loc="upper right", handlelength=3.2)
    ax.set_title("pinned–pinned, modes 1–4", fontsize=15, color=INK)
    fig.tight_layout(w_pad=2.4)
    return save_svg(fig, OUT / "fig_conv.svg", "fig_conv", "Left: the relative error of the first buckling load against the number of elements on log-log axes for the four columns; every line tends to slope 4, about 16 times per halving once the mesh is fine enough, and the error is always positive. Right: the percentage error of modes 1 to 4 of the pinned column; mode 4 needs eight elements to come within 1 %")


rep.append(fig_conv())

print(f"{len(rep)} figures:", ", ".join(f"{r['name']} {r['w']}x{r['h']}" for r in rep))
