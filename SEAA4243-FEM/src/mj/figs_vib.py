"""Figures for Eigenproblems, Part 2 (Week 7): free vibration. SVG with text as paths. Run: python3 figs_vib.py
Numbers come from code/fe_vibration.py, imported directly, so a figure never disagrees with the code.
The eigenproblem is ([K] - lambda[M]){D} = 0, lambda = omega^2; modes are mass-normalised unless a label says otherwise.
Beam signs as Weeks 3 and 6 (w up, M sagging +)."""
import sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
from figlib import *
import fe_vibration as fv

plt.rcParams["svg.hashsalt"] = "seaa4243-vibration"   # fixed ids inside the SVGs, so a rebuild gives the same bytes

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "figs_vib"
OUT.mkdir(exist_ok=True, parents=True)
rep = []
COL = "#C9D6E4"
GREEN = "#2E7D5B"
STY = ["-", "--", "-.", ":"]
MCOL = [NAVY, MAROON, TEAL, GREEN]

# Worked Example 5.1 data (kN, m, t), as in fe_vibration.py
E, I, A, RHO, L = 200e6, 0.2 ** 4 / 12, 0.04, 76.0, 4.0
EI, RHOA = E * I, RHO * A
CF = ("fixed", "free")


# ---- drawing helpers ---------------------------------------------------------------------
def curve_axes(ax, xlabel="", ylabel="", F=1.0):
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(1.0); ax.spines[s].set_color(INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=INK, labelsize=14 * F)
    ax.set_xlabel(xlabel, fontsize=16 * F, color=INK); ax.set_ylabel(ylabel, fontsize=16 * F, color=INK)
    ax.grid(color="#D6DEE8", lw=0.8)


def wall_v(ax, x, y0, y1, side="left", w=0.22):
    """a hatched vertical wall at x (a clamp), hatching on the given side."""
    sg = -1 if side == "left" else 1
    ax.plot([x, x], [y0, y1], color=NAVY, lw=2.6, zorder=4)
    for yy in np.linspace(y0, y1 - 0.12, 6):
        ax.plot([x, x + sg * w * 0.6], [yy + 0.12, yy], color=NAVY, lw=1.1, zorder=4)


def fixed_h(ax, x, y, w=0.5, up=True):
    """fixed support: a hatched horizontal wall under (up) or over (not up) the member end at (x, y)."""
    sg = 1 if up else -1
    ax.plot([x - w, x + w], [y, y], color=NAVY, lw=2.6, zorder=4)
    for xx in np.linspace(x - w, x + w - 0.13, 7):
        ax.plot([xx, xx + 0.13], [y - sg * 0.13, y], color=NAVY, lw=1.1, zorder=4)


def pin_v(ax, x, y, s=0.28):
    ax.add_patch(Polygon([[x, y], [x - s * 0.7, y - s], [x + s * 0.7, y - s]], closed=True, facecolor=LIGHT, edgecolor=NAVY, lw=1.8, zorder=4))
    yb = y - s
    ax.plot([x - s, x + s], [yb, yb], color=NAVY, lw=1.6, zorder=4)
    for xx in np.linspace(x - s, x + s - 0.12, 5):
        ax.plot([xx, xx + 0.12], [yb - 0.12, yb], color=NAVY, lw=1.0, zorder=4)


def roller_v(ax, x, y, s=0.28):
    ax.add_patch(Polygon([[x, y], [x - s * 0.7, y - s * 0.8], [x + s * 0.7, y - s * 0.8]], closed=True, facecolor=LIGHT, edgecolor=NAVY, lw=1.8, zorder=4))
    for dx in (-0.12, 0.12):
        ax.add_patch(Circle((x + dx, y - s * 0.8 - 0.07), 0.065, facecolor=LIGHT, edgecolor=NAVY, lw=1.4, zorder=4))
    yb = y - s * 0.8 - 0.14
    ax.plot([x - s, x + s], [yb, yb], color=NAVY, lw=1.6, zorder=4)
    for xx in np.linspace(x - s, x + s - 0.12, 5):
        ax.plot([xx, xx + 0.12], [yb - 0.12, yb], color=NAVY, lw=1.0, zorder=4)


def couple(ax, x, y, r=0.28, color=MAROON, lw=2.0, ms=14, t0=-40, t1=220):
    t = np.radians(np.linspace(t0, t1, 60))
    xs, ys = x + r * np.cos(t), y + r * np.sin(t)
    ax.plot(xs[:-3], ys[:-3], color=color, lw=lw, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch((xs[-6], ys[-6]), (xs[-1], ys[-1]), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, shrinkA=0, shrinkB=0))


def scaled_lines(res, j, target, sign=1.0):
    """frame_mode_lines of mode j scaled so that the largest displacement along the drawn lines is target (m)."""
    raw = fv.frame_mode_lines(res, j, scale=1.0, sign=sign)
    mx = max(np.max(np.hypot(X - X0, Y - Y0)) for (X0, Y0, X, Y) in raw)
    return fv.frame_mode_lines(res, j, scale=target / mx, sign=sign), target / mx


# ---- 1 · harmonic motion of a mode (n1) -------------------------------------------------------------------------
def fig_harmonic():
    r = fv.beam_vibration(2, EI, RHOA, L, CF)          # Worked Example 5.1, two elements
    om, T = r["omega"][0], 1 / r["f"][0]
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.7), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axs[0]
    xs, w = fv.beam_mode_shape(r, 0)
    w = w / w[-1]
    for k, ph in enumerate((0.25, 0.125, 0.0, -0.125, -0.25)):
        a = math.sin(2 * math.pi * ph)
        ax.plot(xs, a * w, color=NAVY if abs(a) > 0.99 else TEAL, lw=2.6 if abs(a) > 0.99 else 1.6, alpha=1 if abs(a) > 0.99 else 0.7,
                ls="-" if abs(a) > 0.99 or a == 0 else (0, (4, 3)))
    ax.plot([0, 0], [-1.3, 1.3], color=NAVY, lw=3)
    for yy in np.linspace(-1.25, 1.1, 7):
        ax.plot([0, -0.18], [yy + 0.15, yy], color=NAVY, lw=1.0)
    ax.annotate("", xy=(4.15, 1.0), xytext=(4.15, -1.0), arrowprops=dict(arrowstyle="<|-|>", color=MAROON, lw=1.6, mutation_scale=14))
    ax.text(4.25, 0.0, r"$2\hat d$", ha="left", va="center", fontsize=15, color=MAROON)
    ax.set_xlim(-0.35, 4.9); ax.set_ylim(-1.45, 1.95); ax.axis("off")
    ax.text(0.2, 1.92, "(a) mode 1 of the cantilever:\none shape at every instant", ha="left", va="top", fontsize=13.5, color=INK, linespacing=1.2)
    ax = axs[1]
    t = np.linspace(0, 2.15 * T, 400)
    ax.plot(t, np.sin(om * t), color=NAVY, lw=2.4)
    ax.axhline(0, color=INK, lw=0.8)
    ax.annotate("", xy=(T + 0.25 * T, 1.18), xytext=(0.25 * T, 1.18), arrowprops=dict(arrowstyle="<|-|>", color=MAROON, lw=1.5, mutation_scale=13))
    ax.text(0.75 * T, 1.24, rf"$T=2\pi/\omega={T:.3f}$ s", ha="center", va="bottom", fontsize=14, color=MAROON)
    curve_axes(ax, r"time $t$ (s)", r"tip $w(L,t)/\hat d$")
    ax.set_ylim(-1.3, 1.65); ax.set_xlim(0, 2.15 * T); ax.set_yticks([-1, 0, 1])
    ax.set_title(rf"(b) $w=\hat d\,\sin\omega t$, $\omega={om:.2f}$ rad/s, $f={r['f'][0]:.3f}$ Hz", fontsize=14, color=INK)
    fig.tight_layout(w_pad=1.6)
    return save_svg(fig, OUT / "fig_harmonic.svg", "fig_harmonic", f"Free vibration in one mode. (a) The cantilever of Worked Example 5.1 vibrating in its first mode: the shape stays the same and only its amplitude changes between plus and minus d-hat. (b) The tip deflection against time is a sine wave of period T = 2 pi / omega = {T:.3f} s, omega = {om:.2f} rad/s")


rep.append(fig_harmonic())


# ---- 2 · the slices with the inertia force (text Figs. 5.1c, 5.2b) ------------------------------------------------
def fig_slices(slide=False):
    """slide=True: the two slices stacked, with larger lettering, for the 1920 x 1080 deck (fig_slices_s)"""
    F = 1.2 if slide else 1.0
    if slide:
        fig, axs = plt.subplots(2, 1, figsize=(6.2, 6.5))
    else:
        fig, axs = plt.subplots(1, 2, figsize=(11.2, 3.6), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axs[0]
    ax.set_xlim(-0.9, 6.0); ax.set_ylim(-1.75, 1.75); ax.set_aspect("equal"); ax.axis("off")
    x0, x1, h = 1.5, 3.9, 0.9
    ax.add_patch(Rectangle((x0, -h / 2), x1 - x0, h, facecolor=FILL, edgecolor=NAVY, lw=2))
    arrow(ax, (x0, 0), (x0 - 1.3, 0), color=MAROON, lw=2.6, ms=16); ax.text(x0 - 1.35, 0.15, r"$F$", ha="left", va="bottom", fontsize=17 * F, color=MAROON)
    arrow(ax, (x1, 0), (x1 + 1.3, 0), color=MAROON, lw=2.6, ms=16); ax.text(x1 + 0.4, 0.15, r"$F+dF$", ha="left", va="bottom", fontsize=17 * F, color=MAROON)
    arrow(ax, (x0 + 0.35, h / 2 + 0.35), (x1 - 0.35, h / 2 + 0.35), color=TEAL, lw=1.8, ms=13); ax.text(2.7, h / 2 + 0.47, r"$q\,dx$", ha="center", va="bottom", fontsize=15 * F, color=TEAL)
    arrow(ax, (x1 - 0.35, -h / 2 - 0.35), (x0 + 0.35, -h / 2 - 0.35), color=AMBER, lw=2.2, ms=14)
    ax.text(2.7, -h / 2 - 0.48, r"$\rho A\,\ddot u\,dx$ (inertia)", ha="center", va="top", fontsize=15 * F, color="#9A6A00")
    arrow(ax, (4.95, -1.25), (5.75, -1.25), color=INK, lw=1.3, ms=11); ax.text(5.8, -1.25, r"$x,\ u$", ha="left", va="center", fontsize=14 * F, color=INK)
    ax.text(-0.85, 1.7, "(a) bar", ha="left", va="top", fontsize=15 * F, color=INK)
    ax = axs[1]
    ax.set_xlim(-1.2, 6.3); ax.set_ylim(-1.85, 1.95); ax.set_aspect("equal"); ax.axis("off")
    x0, x1, h = 1.6, 3.9, 0.9
    ax.add_patch(Rectangle((x0, -h / 2), x1 - x0, h, facecolor=FILL, edgecolor=NAVY, lw=2))
    for xx in np.linspace(x0 + 0.25, x1 - 0.25, 5):
        arrow(ax, (xx, -h / 2 - 0.7), (xx, -h / 2 - 0.08), color=TEAL, lw=1.4, ms=10)
    ax.text(x0 - 0.1, -h / 2 - 0.55, r"$q\,dx$", ha="right", va="center", fontsize=15 * F, color=TEAL)
    arrow(ax, (2.75, h / 2 + 0.95), (2.75, h / 2 + 0.1), color=AMBER, lw=2.4, ms=15)
    ax.text(2.9, h / 2 + 0.62, r"$\rho A\,\ddot w\,dx$", ha="left", va="center", fontsize=15 * F, color="#9A6A00")
    arrow(ax, (x0 - 0.15, -0.42), (x0 - 0.15, 0.42), color=MAROON, lw=2.4, ms=15); ax.text(x0 - 0.05, 0.55, r"$V$", ha="left", va="bottom", fontsize=17 * F, color=MAROON)
    arrow(ax, (x1 + 0.15, 0.42), (x1 + 0.15, -0.42), color=MAROON, lw=2.4, ms=15); ax.text(x1 + 0.32, -0.62, r"$V+dV$", ha="left", va="top", fontsize=17 * F, color=MAROON)
    couple(ax, x0, 0.0, r=0.8, color=NAVY, t0=232, t1=128, ms=14); ax.text(x0 - 0.9, -0.3, r"$M$", ha="right", va="center", fontsize=17 * F, color=NAVY)
    couple(ax, x1, 0.0, r=0.8, color=NAVY, t0=-52, t1=52, ms=14); ax.text(x1 + 0.92, 0.55, r"$M+dM$", ha="left", va="bottom", fontsize=17 * F, color=NAVY)
    xw = 6.2 if slide else 5.3          # the w axis, clear of the V + dV label
    arrow(ax, (xw, -1.45), (xw, -0.75), color=INK, lw=1.3, ms=11); ax.text(xw + 0.1, -0.95, r"$w$", ha="left", va="center", fontsize=14 * F, color=INK)
    ax.text(-1.15, 1.9, "(b) beam", ha="left", va="top", fontsize=15 * F, color=INK)
    fig.tight_layout(w_pad=0.4, h_pad=0.8)
    nm = "fig_slices_s" if slide else "fig_slices"
    return save_svg(fig, OUT / f"{nm}.svg", nm, "The slices dx with d'Alembert's inertia force. (a) Bar: axial force F on the left face and F + dF on the right, load q dx along +x, inertia rho A u-double-dot dx against +x. (b) Beam: shear V up on the left face and V + dV down on the right, sagging moments M and M + dM, load q dx up and inertia rho A w-double-dot dx down")


rep.append(fig_slices())
rep.append(fig_slices(True))


# ---- 3 · two entries of the beam [m]: m13 > 0 and m24 < 0 (n3) ------------------------------------------------------
def fig_m24(slide=False):
    """slide=True: a smaller canvas with larger lettering for the deck (fig_m24_s)"""
    F = 1.2 if slide else 1.0
    xs = np.linspace(0, 1, 201)
    N = fv.shape_beam(1.0, xs)
    fig, axs = plt.subplots(1, 2, figsize=(8.8, 3.7) if slide else (10.6, 3.6))
    for ax, (i, j), name, val in ((axs[0], (0, 2), r"$m_{13}=\rho A\!\int N_1N_3\,dx=+\frac{54}{420}\rho AL$", None), (axs[1], (1, 3), r"$m_{24}=\rho A\!\int N_2N_4\,dx=-\frac{3L^2}{420}\rho AL$", None)):
        p = N[i] * N[j] * (10 if i == 1 else 1)
        ax.fill_between(xs, 0, p, color=MAROON if p.sum() < 0 else TEAL, alpha=0.28, lw=0)
        ax.plot(xs, N[i], color=NAVY, lw=2, ls=(0, (5, 3)), label=rf"$N_{i + 1}$")
        ax.plot(xs, N[j], color=GREY, lw=2, ls=(0, (2, 2)), label=rf"$N_{j + 1}$")
        ax.plot(xs, p, color=MAROON if p.sum() < 0 else TEAL, lw=2.6, label=(r"$10\,N_2N_4$" if i == 1 else rf"$N_{i + 1}N_{j + 1}$"))
        ax.axhline(0, color=INK, lw=0.8)
        curve_axes(ax, r"$x/L$ (here $L=1$)", "", F)
        ax.set_xlim(0, 1); ax.set_title(name, fontsize=14.5 * F, color=INK)
        ax.legend(frameon=False, fontsize=13 * F, loc="upper right" if i == 0 else "lower center", ncol=1 if i == 0 else 3,
                  handlelength=1.2 if slide else 1.8, columnspacing=0.6 if slide else 1.0, handletextpad=0.4 if slide else 0.8)
    axs[0].set_ylim(-0.1, 1.08); axs[1].set_ylim(-0.36 if slide else -0.29, 0.2)
    fig.tight_layout(w_pad=2.2)
    nm = "fig_m24_s" if slide else "fig_m24"
    return save_svg(fig, OUT / f"{nm}.svg", nm, "Two entries of the beam mass matrix as areas. Left: N1 and N3 are both positive, so their product and m13 = 54 rho A L / 420 are positive. Right: N2 is positive and N4 negative along the whole element, so N2 N4 is negative everywhere and m24 = -3L^2 rho A L / 420; the -13L^2 printed in (5.49) is a misprint")


rep.append(fig_m24())
rep.append(fig_m24(True))


# ---- 4 · the fixed-free bar: one, two and eight elements against the exact modes (n4) --------------------------------
def fig_bar_modes(slide=False):
    """slide=True: a smaller canvas with larger lettering for the deck (fig_bar_modes_s)"""
    F = 1.15 if slide else 1.0
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 4.4) if slide else (10.4, 3.6))
    xs = np.linspace(0, L, 201)
    ex = fv.exact_bar(CF, E, RHO, L, 2)
    for j, ax in enumerate(axs):
        ue = fv.exact_bar_mode(CF, j + 1, L, xs); ue = ue / ue[-1]
        ax.plot(xs / L, ue, color=GREY, lw=2.4, ls=(0, (4, 3)), label=rf"exact {ex[j]:.1f}" if slide else rf"exact, $\omega={ex[j]:.1f}$")
        for c, ne in enumerate((1, 2, 8)):
            r = fv.bar_vibration(ne, E * A, RHOA, L, CF)
            if len(r["omega"]) <= j:
                continue
            u = r["D"][:, j] / r["D"][-1, j]
            ax.plot(r["x"] / L, u, "o-", color=MCOL[c], lw=2.0, ms=6, mfc=LIGHT, mew=1.6, label=rf"{ne} el. {r['omega'][j]:.1f}" if slide else rf"{ne} el., $\omega={r['omega'][j]:.1f}$")
        ax.axhline(0, color=INK, lw=0.8)
        curve_axes(ax, r"$x/L$", r"$u$ (tip $=1$)", F)
        ax.set_xlim(-0.02, 1.02); ax.set_title(f"mode {j + 1}" + (" (ω in rad/s)" if slide else ""), fontsize=15 * F, color=INK)
        if slide:
            ax.legend(frameon=False, fontsize=12 * F, loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=2, handlelength=1.4, columnspacing=0.8, handletextpad=0.4)
        else:
            ax.legend(frameon=False, fontsize=12 * F, loc="lower right" if j == 0 else "upper left", handlelength=1.6, borderaxespad=0.3)
    axs[0].set_ylim(-0.05, 1.12); axs[1].set_ylim(-1.25, 1.35 if slide else 2.3)
    fig.tight_layout(w_pad=2)
    nm = "fig_bar_modes_s" if slide else "fig_bar_modes"
    return save_svg(fig, OUT / f"{nm}.svg", nm, f"Axial modes of the fixed-free bar (E, A, rho of Worked Example 5.1, L = 4 m) by one, two and eight linear elements against the exact quarter and three-quarter sine waves; omega in rad/s, exact {ex[0]:.1f} and {ex[1]:.1f}")


rep.append(fig_bar_modes())
rep.append(fig_bar_modes(True))


# ---- 5 · Worked Example 5.1: the cantilever and its dofs (text Fig. 5.3) ----------------------------------------------
def fig_we51():
    fig, ax = plt.subplots(figsize=(8.6, 3.3))
    ax.set_xlim(-1.0, 6.6); ax.set_ylim(-1.75, 1.5); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 5.4], [0, 0], color=NAVY, lw=4)
    wall_v(ax, 0, -0.65, 0.65)
    for k, xn in enumerate((0, 2.7, 5.4)):
        node(ax, xn, 0, str(k + 1), r=0.2, fontsize=12, color=NAVY)
        arrow(ax, (xn, 0.22), (xn, 1.05), color=MAROON, lw=2.2, ms=14)
        ax.text(xn + 0.1, 1.05, rf"$D_{{{2 * k + 1}}}$", ha="left", va="center", fontsize=16, color=MAROON)
        couple(ax, xn, 0, r=0.45, color=TEAL, ms=13, t0=200, t1=340)
        ax.text(xn + 0.5, -0.5, rf"$D_{{{2 * k + 2}}}$", ha="left", va="top", fontsize=16, color=TEAL)
    for e, xm in ((1, 1.35), (2, 4.05)):
        ax.add_patch(Rectangle((xm - 0.18, 0.25), 0.36, 0.36, facecolor=LIGHT, edgecolor=NAVY, lw=1.3))
        ax.text(xm, 0.43, str(e), ha="center", va="center", fontsize=12, color=NAVY)
    dim(ax, (0, -1.35), (5.4, -1.35), r"$4\ \mathrm{m}$ (two elements of 2 m)", side="below", fontsize=14)
    return save_svg(fig, OUT / "fig_we51.svg", "fig_we51", "Worked Example 5.1: a cantilever 4 m long clamped at node 1, two elements of 2 m, nodes 1, 2 and 3; node n carries the deflection D(2n-1) and the rotation D(2n); the clamp holds D1 and D2")


rep.append(fig_we51())


# ---- 6 · Worked Example 5.1: the four modes, two and eight elements against exact (text Fig. 5.4) ----------------------
def fig_modes51():
    fig, axs = plt.subplots(1, 2, figsize=(10.8, 3.9), sharey=True)
    xs = np.linspace(0, L, 161)
    zs = fv.beta_L(CF, 4)
    for ax, ne in zip(axs, (2, 8)):
        r = fv.beam_vibration(ne, EI, RHOA, L, CF)
        for j in range(4):
            we = fv.mass_normalise(fv.exact_beam_mode(CF, zs[j], L, xs), xs, RHOA)
            if we[-1] < 0:
                we = -we
            ax.plot(xs, we, "o", color=MCOL[j], ms=3.2, alpha=0.55)
            x, w = fv.beam_mode_shape(r, j)
            ax.plot(x, w, color=MCOL[j], lw=2.3, ls=STY[j], label=f"mode {j + 1}")
            ax.plot(r["x"], r["D"][0::2, j], "o", color=MCOL[j], ms=6, mfc=LIGHT, mew=1.6)
        ax.axhline(0, color=INK, lw=0.8)
        curve_axes(ax, r"$x$ (m)", r"$w$ (mass-normalised)" if ne == 2 else "")
        ax.set_xlim(-0.05, 4.05); ax.set_ylim(-1.15, 1.2)
        ax.set_title(f"{ne} elements (lines) and exact (dots)", fontsize=14.5, color=INK)
    axs[0].legend(frameon=False, fontsize=12.5, loc="lower left", ncol=2)
    fig.tight_layout(w_pad=1.5)
    return save_svg(fig, OUT / "fig_modes51.svg", "fig_modes51", "The first four modes of the cantilever of Worked Example 5.1, mass-normalised. With two elements modes 1 and 2 follow the exact modes, but mode 3 and especially mode 4 do not; with eight elements all four lie on the exact curves, and every tip ends near 2 / sqrt(rho A L) = 0.57")


rep.append(fig_modes51())


# ---- 7 · convergence: beam ~ h^4, bar ~ h^2, from above (n5) ---------------------------------------------------------------
def fig_conv(slide=False):
    """slide=True: a smaller canvas with larger lettering for the deck (fig_conv_s)"""
    F = 1.15 if slide else 1.0
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.9) if slide else (10.8, 4.0))
    ax = axs[0]
    nes = [1, 2, 4, 8, 16]
    ex = fv.exact_beam(CF, EI, RHOA, L, 3)
    for j in range(3):
        es, ns = [], []
        for ne in nes:
            w = fv.beam_vibration(ne, EI, RHOA, L, CF)["omega"]
            if len(w) > j:
                es.append(w[j] / ex[j] - 1); ns.append(ne)
        ax.loglog(ns, es, "o" + STY[j], color=MCOL[j], lw=2, ms=6, label=f"beam {j + 1}" if slide else f"beam, mode {j + 1}")
    eb = fv.exact_bar(CF, E, RHO, L, 1)[0]
    ebar = [fv.bar_vibration(ne, E * A, RHOA, L, CF)["omega"][0] / eb - 1 for ne in nes]
    ax.loglog(nes, ebar, "s-", color=GREEN, lw=2, ms=6, label="bar" if slide else "bar, consistent")
    ax.plot([8, 16, 16, 8], [1.2e-2, 1.2e-2, 3e-3, 1.2e-2], color=INK, lw=1.1); ax.text(17.2, 6e-3, "2", fontsize=13 * F, color=INK, va="center"); ax.text(11.3, 1.4e-2, "1", fontsize=13 * F, color=INK, ha="center", va="bottom")
    ax.plot([8, 8, 16, 8], [3.2e-7, 2e-8, 2e-8, 3.2e-7], color=INK, lw=1.1); ax.text(7.3, 8e-8, "4", fontsize=13 * F, color=INK, ha="right", va="center"); ax.text(11.3, 1.6e-8, "1", fontsize=13 * F, color=INK, ha="center", va="top")
    curve_axes(ax, "number of elements", r"relative error of $\omega$", F)
    ax.set_xticks(nes); ax.set_xticklabels([str(n) for n in nes]); ax.minorticks_off()
    ax.grid(color="#D6DEE8", lw=0.8, which="both"); ax.legend(frameon=False, fontsize=11.5 * F, loc="lower left", ncol=1)
    ax.set_ylim(4e-10 if slide else 6e-9, 2); ax.set_xlim(0.8, 22)
    ax.set_title("errors on log-log axes", fontsize=14.5 * F, color=INK)
    ax = axs[1]
    w2 = [fv.beam_vibration(ne, EI, RHOA, L, CF)["omega"][1] for ne in nes]
    ax.semilogx(nes, w2, "o-", color=MAROON, lw=2.2, ms=7, label="FE, mode 2")
    ax.axhline(ex[1], color=GREY, lw=1.6, ls=(0, (4, 3)), label=rf"exact {ex[1]:.2f}")
    for ne, w in zip(nes, w2):
        if ne == 2:
            ax.text(1.88, w - 0.3, f"{w:.2f}", ha="right", va="bottom", fontsize=12 * F, color=MAROON)
        elif ne > 2:
            ax.text(ne, w + (2.2 if not slide or ne == 8 else 6.0), f"{w:.2f}", ha="center", va="bottom", fontsize=12 * F, color=MAROON)
    curve_axes(ax, "number of elements", r"$\omega_2$ (rad/s)", F)
    ax.set_xticks(nes); ax.set_xticklabels([str(n) for n in nes]); ax.minorticks_off()
    ax.set_ylim(125, 150); ax.legend(frameon=False, fontsize=12.5 * F, loc="upper right")
    ax.set_title("mode 2: from above" if slide else "cantilever, mode 2: from above", fontsize=14.5 * F, color=INK)
    ax.text(2.15, 141.8, rf"1 element: {w2[0]:.1f} (off scale)", fontsize=12 * F, color=MAROON, ha="left", va="top")
    fig.tight_layout(w_pad=2.0)
    nm = "fig_conv_s" if slide else "fig_conv"
    return save_svg(fig, OUT / f"{nm}.svg", nm, "Left: relative frequency errors against the number of elements on log-log axes. The cantilever beam modes fall with slope 4 (16 times per halving), the fixed-free bar with slope 2 (4 times); the consistent mass is above the exact frequency and the lumped mass below. Right: the second cantilever frequency approaching the exact 128.98 rad/s from above")


rep.append(fig_conv())
rep.append(fig_conv(True))


# ---- 8 · Worked Example 5.3: the frame and its elements (text Fig. 5.8b, with the dimensions of the matrices) ----------
def fig_we53(slide=False):
    """slide=True: larger lettering, nodes and element tags for the deck (fig_we53_s)"""
    F = 1.55 if slide else 1.0
    G = 1.35 if slide else 1.0          # size of the node circles and element tags
    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    ax.set_xlim(-1.6, 3.9); ax.set_ylim(-0.85, 3.9); ax.set_aspect("equal"); ax.axis("off")
    P = [(0, 0), (0, 1.5), (0, 3), (1, 3), (2, 3)]
    ax.plot([0, 0, 2], [0, 3, 3], color=NAVY, lw=4, solid_joinstyle="miter")
    pin_v(ax, 0, -0.12)
    roller_v(ax, 2, 2.88)
    for k, (x, y) in enumerate(P):
        node(ax, x, y, str(k + 1), r=0.14 * G, fontsize=11 * F, color=NAVY)
    for e, (x, y) in enumerate(((0, 0.75), (0, 2.25), (0.5, 3), (1.5, 3))):
        dx, dy = (0.32 * G, 0) if e < 2 else (0, 0.32 * G)
        ax.add_patch(Rectangle((x + dx - 0.13 * G, y + dy - 0.13 * G), 0.26 * G, 0.26 * G, facecolor=LIGHT, edgecolor=NAVY, lw=1.2))
        ax.text(x + dx, y + dy, str(e + 1), ha="center", va="center", fontsize=11 * F, color=NAVY)
    dim(ax, (-0.75, 0), (-0.75, 3), r"$3\ \mathrm{m}$", side="left", fontsize=14 * F)
    dim(ax, (0, 3.6), (2, 3.6), r"$2\ \mathrm{m}$", side="above", fontsize=14 * F)
    arrow(ax, (2.35, 0.3), (3.1, 0.3), color=MAROON, lw=1.6, ms=12); ax.text(3.15, 0.3, r"$x$", ha="left", va="center", fontsize=14 * F, color=MAROON)
    arrow(ax, (2.35, 0.3), (2.35, 1.05), color=MAROON, lw=1.6, ms=12); ax.text(2.35, 1.1, r"$y$", ha="center", va="bottom", fontsize=14 * F, color=MAROON)
    couple(ax, 2.35, 0.3, r=0.3, color=TEAL, ms=11, t0=-20, t1=200); ax.text(2.75, 0.75, r"$\theta$", ha="left", va="center", fontsize=14 * F, color=TEAL)
    ax.text(0.2 * G + 0.05 * (G - 1), 1.4, "0.1 m × 0.1 m\nsquare", ha="left", va="center", fontsize=12.5 * F, color=GREY, linespacing=1.2)
    ax.text(0.25, -0.55, r"$D_1=D_2=0$", ha="left", va="center", fontsize=13 * F, color=GREY)
    ax.text(2.35, 2.45, r"$D_{14}=0$", ha="left", va="center", fontsize=13 * F, color=GREY)
    nm = "fig_we53_s" if slide else "fig_we53"
    return save_svg(fig, OUT / f"{nm}.svg", nm, "Worked Example 5.3: a column 3 m high (elements 1 and 2, nodes 1 to 3) and a beam 2 m long (elements 3 and 4, nodes 3 to 5); a pin at node 1 holds D1 and D2 and a roller at node 5 holds D14; each node carries x, y and theta")


rep.append(fig_we53())
rep.append(fig_we53(True))


# ---- 9 · Worked Example 5.3: the first four frame modes, 4 and 32 elements (text Fig. 5.9) ------------------------------
def fig_frame_modes():
    m4 = fv.frame_vibration(**fv.we53_model(8.33e-6))
    m32 = fv.frame_vibration(**fv.we53_model(8.33e-6), nsub=8)
    fig, axs = plt.subplots(2, 2, figsize=(8.0, 8.4))
    axs = axs.ravel()
    for j, ax in enumerate(axs):
        ax.plot([0, 0, 2], [0, 3, 3], color=GREY, lw=1.4, ls=(0, (3, 2)))
        # align the sign of the fine mode with the coarse one (node 3, then node 4)
        sgn = 1.0
        for dof in (6, 10, 3):
            a, b = m4["D"][dof, j], m32["D"][dof, j]
            if abs(a) > 1e-3 * np.max(np.abs(m4["D"][:, j])) and abs(b) > 1e-9:
                sgn = 1.0 if a * b > 0 else -1.0
                break
        fine, sc32 = scaled_lines(m32, j, 0.55, sgn)
        coarse, sc = scaled_lines(m4, j, 0.55)
        for (X0, Y0, X, Y) in fine:
            ax.plot(X, Y, color=MAROON, lw=1.8, ls=(0, (4, 2)))
        for (X0, Y0, X, Y) in coarse:
            ax.plot(X, Y, color=NAVY, lw=2.6)
        xy = m4["nodes"]
        ax.plot(xy[:, 0] + sc * m4["D"][0::3, j], xy[:, 1] + sc * m4["D"][1::3, j], "o", color=NAVY, ms=5, mfc=LIGHT, mew=1.5)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-0.9, 2.8); ax.set_ylim(-0.3, 3.9)
        ax.set_title(f"mode {j + 1}: {m4['f'][j]:.2f} Hz\n(32 elements: {m32['f'][j]:.2f} Hz)", fontsize=14, color=INK, linespacing=1.3)
    axs[0].plot([], [], color=NAVY, lw=2.6, label="4 elements"); axs[0].plot([], [], color=MAROON, lw=1.8, ls=(0, (4, 2)), label="32 elements")
    axs[0].legend(frameon=False, fontsize=13, loc="lower right")
    fig.tight_layout(w_pad=0.2, h_pad=1.0)
    return save_svg(fig, OUT / "fig_frame_modes.svg", "fig_frame_modes", "The first four modes of the frame of Worked Example 5.3 with four elements (solid, Hermite shape inside each element) and with 32 elements (dashed). Mode 1 (3.31 Hz) is a sideways sway on the pin and the roller; mode 2 (35.25 Hz) bends the column; mode 3 (71.76 Hz) is mainly the beam; mode 4 (139.69 Hz with four elements) changes most when the mesh is refined, to 123.52 Hz")


rep.append(fig_frame_modes())


# ---- 10 · Example 2: the fixed-fixed floor beam and its two-element modes ---------------------------------------------------
def fig_x2():
    EI2, rA2, L2 = 200e6 * 3.0e-4, 0.6, 8.0
    FF = ("fixed", "fixed")
    r = fv.beam_vibration(2, EI2, rA2, L2, FF)
    zs = fv.beta_L(FF, 2)
    fig, axs = plt.subplots(1, 2, figsize=(10.8, 3.4), gridspec_kw={"width_ratios": [1.0, 1.25]})
    ax = axs[0]
    ax.set_xlim(-0.9, 9.0); ax.set_ylim(-1.9, 2.1); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 8], [0, 0], color=NAVY, lw=4)
    wall_v(ax, 0, -0.7, 0.7, "left"); wall_v(ax, 8, -0.7, 0.7, "right")
    ax.add_patch(Rectangle((3.35, 0.3), 1.3, 0.75, facecolor=AMBER, edgecolor=NAVY, lw=1.4, alpha=0.85))
    ax.plot([4.0, 4.0], [0.22, 0.3], color=NAVY, lw=2)
    ax.text(4.0, 0.68, "pump", ha="center", va="center", fontsize=12, color=NAVY)
    couple(ax, 5.2, 0.7, r=0.28, color=MAROON, ms=11, t0=-60, t1=240)
    ax.text(5.6, 0.7, "1000 rpm", ha="left", va="center", fontsize=12.5, color=MAROON)
    for k, xn in enumerate((0, 4, 8)):
        node(ax, xn, 0, str(k + 1), r=0.22, fontsize=11, color=NAVY)
    dim(ax, (0, -1.25), (8, -1.25), r"$8\ \mathrm{m}$, two elements", side="below", fontsize=13.5)
    ax.text(-0.85, 2.05, r"$EI=60\,000$ kN m$^2$, $\rho A=0.6$ t/m", ha="left", va="top", fontsize=12.5, color=INK)
    ax = axs[1]
    xs = np.linspace(0, L2, 161)
    for j in range(2):
        we = fv.mass_normalise(fv.exact_beam_mode(FF, zs[j], L2, xs), xs, rA2)
        x, w = fv.beam_mode_shape(r, j, xs=xs)
        k = np.argmax(np.abs(w)); s = 1 / w[k]
        se = np.sign(we[k]) / np.max(np.abs(we))
        ax.plot(xs, we * se, "o", color=MCOL[j], ms=3.2, alpha=0.5)
        ax.plot(x, w * s, color=MCOL[j], lw=2.4, ls=STY[j], label=f"mode {j + 1}: {r['f'][j]:.2f} Hz (exact {fv.exact_beam(FF, EI2, rA2, L2, 2)[j] / 2 / math.pi:.2f})")
    ax.axhline(0, color=INK, lw=0.8)
    curve_axes(ax, r"$x$ (m)", r"$w$ (max $=1$)"); ax.set_xlim(0, 8); ax.set_ylim(-1.3, 1.75)
    ax.legend(frameon=False, fontsize=11.5, loc="upper left")
    fig.tight_layout(w_pad=1.2)
    return save_svg(fig, OUT / "fig_x2.svg", "fig_x2", "Example 2: a floor beam 8 m long fixed at both ends, carrying a pump at mid-span, modelled by two elements. Right: the two modes, symmetric (17.88 Hz, exact 17.59) and antisymmetric (64.47 Hz, exact 48.50), with the exact modes as dots")


rep.append(fig_x2())


# ---- 11 · Example 3: the L-frame and its first mode ----------------------------------------------------------------------
def fig_x3():
    mdl = dict(nodes=[(0, 0), (0, 4), (6, 4)], members=[(1, 2), (2, 3)], E=200e6, A=0.01, I=2.0e-4, rho=7.85, fixed=[1, 2, 3, 7, 8, 9])
    f1 = fv.frame_vibration(**mdl)
    f16 = fv.frame_vibration(**mdl, nsub=16)
    fig, axs = plt.subplots(1, 2, figsize=(10.8, 4.1))
    ax = axs[0]
    ax.set_xlim(-1.7, 7.3); ax.set_ylim(-0.9, 5.3); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 0, 6], [0, 4, 4], color=NAVY, lw=4, solid_joinstyle="miter")
    fixed_h(ax, 0, -0.02, w=0.45, up=True)
    wall_v(ax, 6.02, 3.4, 4.6, "right")
    for k, (x, y, lab) in enumerate(((0, 0, "A"), (0, 4, "B"), (6, 4, "C"))):
        node(ax, x, y, None, r=0.13, color=NAVY)
        ax.text(x + (-0.3 if k < 2 else 0.15), y + (0.3 if k else -0.35), lab, ha="right" if k < 2 else "left", va="center", fontsize=15, color=NAVY, fontweight="bold")
    arrow(ax, (0.15, 4.0), (1.0, 4.0), color=MAROON, lw=1.8, ms=12); ax.text(1.0, 3.75, r"$D_4$", ha="center", va="top", fontsize=14, color=MAROON)
    arrow(ax, (0.0, 4.15), (0.0, 5.0), color=MAROON, lw=1.8, ms=12); ax.text(0.15, 5.0, r"$D_5$", ha="left", va="center", fontsize=14, color=MAROON)
    couple(ax, 0, 4, r=0.45, color=TEAL, ms=12, t0=200, t1=340); ax.text(0.45, 3.35, r"$D_6$", ha="left", va="top", fontsize=14, color=TEAL)
    dim(ax, (-0.8, 0), (-0.8, 4), r"$4\ \mathrm{m}$", side="left", fontsize=14)
    dim(ax, (0, 4.75), (6, 4.75), r"$6\ \mathrm{m}$", side="above", fontsize=14)
    ax.text(1.0, 1.6, "fixed at A and C\nfree joint B", ha="left", va="center", fontsize=12.5, color=GREY, linespacing=1.25)
    ax = axs[1]
    ax.plot([0, 0, 6], [0, 4, 4], color=GREY, lw=1.4, ls=(0, (3, 2)))
    s16 = np.sign(f16["D"][5, 0] * f1["D"][5, 0]) or 1.0
    for (X0, Y0, X, Y) in scaled_lines(f16, 0, 0.9, s16)[0]:
        ax.plot(X, Y, color=MAROON, lw=1.9, ls=(0, (4, 2)))
    for (X0, Y0, X, Y) in scaled_lines(f1, 0, 0.9)[0]:
        ax.plot(X, Y, color=NAVY, lw=2.6)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.2, 6.8); ax.set_ylim(-1.6, 5.2)
    ax.plot([], [], color=NAVY, lw=2.6, label=f"1 element per member: {f1['f'][0]:.2f} Hz")
    ax.plot([], [], color=MAROON, lw=1.9, ls=(0, (4, 2)), label=f"16 per member: {f16['f'][0]:.2f} Hz")
    ax.legend(frameon=False, fontsize=12, loc="lower right")
    ax.set_title("mode 1 (largest displacement drawn 0.9 m)", fontsize=13.5, color=INK)
    fig.tight_layout(w_pad=0.5)
    return save_svg(fig, OUT / "fig_x3.svg", "fig_x3", "Example 3: an L-frame, column AB 4 m and beam BC 6 m, fixed at A and C, with the free dofs D4, D5, D6 at joint B. Right: mode 1 with one element per member (87.40 Hz, mostly a rotation of B) and with sixteen elements per member (57.47 Hz, the beam bending in a single bow)")


rep.append(fig_x3())

print(f"{len(rep)} figures:", ", ".join(f"{r['name']} {r['w']}x{r['h']}" for r in rep))
