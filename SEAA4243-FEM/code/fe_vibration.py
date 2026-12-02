"""
SEAA 4243 Finite Element Method - free vibration of bars, beams and plane frames
=================================================================================

Companion code for the Vibration Explorer (1D elements, Week 7: free vibration).

What it does
    Finds the natural frequencies omega and the mode shapes {d} of bars, beams and plane frames
    with consistent ("equivalent") mass matrices (text Secs. 5.1-5.4 and 5.6):
      1. equations of motion   bar  EA u'' - rho A u_tt = -q(x, t)                       (5.10)
                               beam EI w'''' + rho A w_tt = q(x, t)                       (5.36)
         and their free (homogeneous) parts (5.11), (5.37), with u = N_j u_j, w = N_j d_j;
      2. element matrices      bar  [k] (5.18) and [m] = rho A L/6 [2 1; 1 2] (5.23)
                               beam [k] (3.43) = (5.44) and [m] = rho A L/420 [156 22L 54 -13L; ...] (5.49)
                               (with m24 = -3L^2 rho A L/420: (5.49) misprints it -13L^2, see Conventions)
                               plane frame (beam-column) [k'] (4.43) and [m'] (5.90), turned to the
                               global axes with [T] (4.51): [k] = [T]^T[k'][T], [m] = [T]^T[m'][T]
                               (5.92), (5.93); every [m] is also integrated numerically from (5.19),
                               (5.45) as a check;
      3. assembly, supports    by global dof numbers; restrained dofs struck out (row-column condensation);
      4. the eigenproblem      ([K] - lambda [M]){D} = 0, lambda = omega^2   (5.26), (5.52), (5.54), (5.94)
                               solved with numpy only: [M] = C C^T (Cholesky), y = C^T {D}, then
                               C^-1 [K] C^-T y = lambda y is an ordinary symmetric eigenproblem
                               (numpy.linalg.eigh). numpy.linalg.eig of inv([M])[K] - what Matlab's
                               eig([K],[M]) gives - is printed as a cross-check;
      5. results               omega (rad/s) = sqrt(lambda), f (Hz) = omega / (2 pi), the mode shapes
                               (mass-normalised, {D}^T [M] {D} = 1, as Matlab's eig returns them, or
                               with one dof set to 1 - option ii of Sec. 5.2), the characteristic
                               polynomial (5.3)/(5.4);
      6. closed-form checks    a fixed-free (and fixed-fixed) bar, omega_n = (2n-1) pi/(2L) sqrt(E/rho);
                               simply supported, cantilever, fixed-fixed and fixed-pinned beams,
                               omega_n = (beta_n L)^2 sqrt(EI/(rho A L^4)); mode shapes; mesh studies.
    It reproduces Worked Example 5.1 (cantilever beam, Table 5.2) and Worked Example 5.3 (plane
    frame, Table 5.4) number by number, and Exercises 5.2(iii) and 5.3.

Notation (text: Mohd Yassin et al., Finite Element Formulations for Statics and Dynamics of
Plane Structures (with Matlab), MSNM 2018, Chapter 5; Chapters 2-4 for [k] and [T])
    u(x, t) axial displacement, w(x, t) deflection, rho density, A area, rho A mass per length,
    E Young's modulus, I second moment of area, Le (L) element length, omega circular frequency.
        bar dofs            u1, u2 (linear N1 = (L-x)/L, N2 = x/L of (2.16))              (5.13)
        beam dofs           d1 = w1, d2 = theta1, d3 = w2, d4 = theta2 (Hermite N_i (3.19)) (5.39)
        frame dofs          local d'1 ... d'6 = (u', v', theta) at node 1 then node 2 (Fig. 4.8);
                            global d1 ... d6 = (x, y, theta) at node 1 then node 2
        stiffness           k_ij = int EA N_i' N_j' dx (5.18);  int EI N_i'' N_j'' dx (5.44)
        consistent mass     m_ij = rho A int N_i N_j dx                               (5.19), (5.45)
                            m12 (bar) = rho A L/6 (5.22);  m13 (beam) = 54 rho A L/420 (5.48)
        harmonic motion     {d} = {d^} sin(omega t)                                   (5.24), (5.50)
        eigenproblem        ([k] - lambda[m]){d} = 0, |[K] - lambda[M]| = 0     (5.26)-(5.28), (5.52)-(5.54)
        frame               [m'] (5.90), [k'] (4.43), [T] = [[c, s, 0], [-s, c, 0], [0, 0, 1]] per node (4.51)
        global dofs         beam: node n carries D(2n-1) = w_n, D(2n) = theta_n           Fig. 5.3(b)
                            frame: node n carries D(3n-2) = x, D(3n-1) = y, D(3n) = theta  Fig. 5.8(b)
    Units follow each worked example: Worked Example 5.1 in kN and m (E in kN/m2, rho = 76 as
    printed), Worked Example 5.3 in N, kg and m (E = 200e9 N/m2, rho = 7860 kg/m3, as in its
    Matlab code). omega comes out in rad/s whenever the units are consistent.

Conventions (chosen here; say so when you quote numbers)
    * SIGN OF THE EIGENPROBLEM. The general statement (5.1) is ([A] + lambda[B]){d} = 0; for free
      vibration Table 5.1 and (5.26) write ([K] - lambda[M]){d} = 0, i.e. [B] = -[M]. This module
      uses ([K] - lambda[M]){D} = 0 with lambda = omega^2 > 0, which is what eig([K],[M]) solves.
    * Worked Example 5.1 data: E = 200e6 kN/m2, A = 0.04 m2, rho = 76, L = 4 m (two 2 m elements),
      I = 0.2^4/12 = 1.3333e-4 m4 (a 0.2 m square; the caption's 1.33e-4). This I reproduces every
      FEM number of (5.55)-(5.62) and Table 5.2; the Matlab listing's I = 1.333e-4 gives 130.06,
      129.12 and 128.98 for the 2nd-mode column of Table 5.2 instead of the printed 130.08, 129.13,
      128.99 (both are printed). rho = 76 is labelled kg/m3 but with E in kN/m2 a consistent mass
      density is in t/m3 (kN s2/m4); 76 is about the unit WEIGHT of steel in kN/m3. The text's
      numbers use 76, so this module does too (for steel, rho = 7.85 t/m3, every omega would be
      sqrt(76/7.85) = 3.11 times higher).
    * Worked Example 5.3 data (from its Matlab code, Sec. 5.7.3; the figure does not give them):
      column = elements 1, 2 of 1.5 m each (node 1 at the base, beta = 90 deg), beam = elements 3, 4
      of 1.0 m each (beta = 0), square 0.1 m x 0.1 m, A = 0.01 m2, E = 200e9 N/m2, rho = 7860 kg/m3,
      supports D1 = D2 = D14 = 0 (pin at node 1, roller at node 5; the code's fv = [3:13 15]).
      Fig. 5.8 labels the frame 5 m high and 4 m wide, but every matrix and number of the example
      belongs to a 3 m column and a 2 m beam. The listing's I = 8.33e-6 reproduces (5.95), (5.99),
      (5.103), (5.104)-(5.106) and the appendix matrix; I = 0.1^4/12 = 8.3333e-6 reproduces the
      "FEM" row of Table 5.4 (71.78, 139.72, 260.90 Hz against 71.76, 139.69, 260.85 in (5.106))
      and the 6.67 of (5.97), (5.101). Both are run and printed.
    * Mode shapes are defined only up to a factor. solve_eigen returns them mass-normalised,
      {D}^T[M]{D} = 1 (what Matlab's eig([K],[M]) returns for symmetric [K], [M]; this is the
      scaling of Fig. 5.4, where every cantilever mode ends at about 0.57 = 2/sqrt(rho A L)). The
      sign is chosen so that the tip deflection of a beam (the largest translation, otherwise) is
      positive. For printing, a mode may also be scaled so that one dof is 1 (option ii, Sec. 5.2).
    * Supports of a line model (bar or beam) are given per end: "fixed", "pinned" (beam: w held),
      "free"; for a bar "fixed" or "free". The beam runs from node 1 at x = 0 to the last node at
      x = L; Worked Example 5.1 is ends = ("fixed", "free") (D1 = D2 = 0).
    * BEAM MASS (5.49). The text prints entry (2,4) as -13L^2; it is -3L^2 (times rho A L/420): [m] is
      symmetric and (5.49) itself has (4,2) = -3L^2, rho A int N2 N4 dx = -3L^2 rho A L/420, and (5.90) and
      both Matlab listings use -3*L^2. m_beam uses -3L^2, as do all the printed numbers (5.56)-(5.62).
    * RIGID-BODY MODES. A line model with too few supports (beam: ("pinned", "free") one, ("free", "free")
      two; bar: ("free", "free") one) has omega = 0 modes. beam_vibration and bar_vibration keep them, first
      in the list (omega ~ 0 up to round-off), and return their number as res["n_rigid"]; beta_L, exact_beam
      and exact_bar list only the elastic modes. So FEM mode res["n_rigid"] + k pairs with exact mode k
      (mode_error does this pairing itself).

Run
    python fe_vibration.py
        prints the mass matrices (with their integration checks), the fixed-free bar against its
        exact frequencies, Worked Example 5.1 step by step (every matrix and number of (5.55)-(5.62)
        and Table 5.2, the text's values in brackets, 'ok' when they agree to the printed digits),
        the beams against their exact frequencies and mode shapes, Worked Example 5.3 step by step
        ((5.95)-(5.106), the appendix matrix and Table 5.4), a frame mesh study, Exercises 5.2(iii)
        and 5.3, the mesh studies and a list of the misprints found; with matplotlib installed it
        also saves vibration_beam_modes.png (as Fig. 5.4, 8 elements, with the exact modes),
        vibration_frame_modes.png (as Fig. 5.9: the four-element modes and the 32-element ones) and
        vibration_convergence.png (frequency error against the number of elements).

Use in your own work
    from fe_vibration import beam_vibration, beam_mode_shape, bar_vibration, frame_vibration, exact_beam
    res = beam_vibration(ne=8, EI=200e6 * 0.2 ** 4 / 12, rhoA=76 * 0.04, L=4.0, ends=("fixed", "free"))
    print(res["omega"][:3], res["f"][:3])       # rad/s and Hz
    print(exact_beam(("fixed", "free"), 200e6 * 0.2 ** 4 / 12, 76 * 0.04, 4.0, 3))
    xs, w = beam_mode_shape(res, 0)             # first mode along the beam (mass-normalised)
    fr = frame_vibration(nodes=[(0, 0), (0, 3), (2, 3)], members=[(1, 2), (2, 3)], E=200e9, A=0.01,
                         I=8.333e-6, rho=7860, fixed=[1, 2, 3, 8], nsub=4)
    print(fr["f"][:4])                          # Hz; fixed = global dofs held (the text's D numbers)

Requires Python 3.8+ and numpy; matplotlib only for the plots.
Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
Code: MIT licence.
"""
import math

import numpy as np

BAR_SUPPORTS = {"fixed": (0,), "free": ()}                         # local dof held: 0 = u
BEAM_SUPPORTS = {"pinned": (0,), "fixed": (0, 1), "free": ()}      # local dofs held: 0 = w, 1 = theta
BEAM_CASES = {"pinned-pinned": ("pinned", "pinned"), "fixed-free": ("fixed", "free"),
              "fixed-pinned": ("fixed", "pinned"), "fixed-fixed": ("fixed", "fixed")}


# ---------------------------------------------------------------------------
# Element matrices: bar (5.18), (5.23); beam (3.43), (5.49); frame (4.43), (5.90), (4.51)
# ---------------------------------------------------------------------------
def shape_bar(Le, x):
    """N1 = (L - x)/L, N2 = x/L of (2.16) at x measured from node 1; shape (2, len(x))."""
    x = np.atleast_1d(np.asarray(x, dtype=float))
    return np.array([(Le - x) / Le, x / Le])


def k_bar(EA, Le):
    """Bar stiffness (5.18) = (2.41a): EA/L [1 -1; -1 1]."""
    return EA / Le * np.array([[1.0, -1.0], [-1.0, 1.0]])


def m_bar(rhoA, Le):
    """Bar consistent ('equivalent') mass (5.23): rho A L/6 [2 1; 1 2]."""
    return rhoA * Le / 6.0 * np.array([[2.0, 1.0], [1.0, 2.0]])


def m_bar_lumped(rhoA, Le):
    """Lumped mass rho A L/2 [1 0; 0 1]: half the element's mass at each node (mentioned in Sec. 5.3.2, not used by the text)."""
    return rhoA * Le / 2.0 * np.eye(2)


def shape_beam(Le, x, deriv=0):
    """Hermite N1..N4 of (3.19) (or their deriv-th x-derivative) at x measured from node 1; shape (4, len(x)).

    N1 = 1 - 3x^2/L^2 + 2x^3/L^3,  N2 = x - 2x^2/L + x^3/L^2,  N3 = 3x^2/L^2 - 2x^3/L^3,  N4 = -x^2/L + x^3/L^2
    """
    L = float(Le)
    c = np.array([[1.0, 0.0, -3.0 / L ** 2, 2.0 / L ** 3],
                  [0.0, 1.0, -2.0 / L, 1.0 / L ** 2],
                  [0.0, 0.0, 3.0 / L ** 2, -2.0 / L ** 3],
                  [0.0, 0.0, -1.0 / L, 1.0 / L ** 2]])
    x = np.atleast_1d(np.asarray(x, dtype=float))
    out = []
    for row in c:
        p = np.polynomial.polynomial.polyder(row, deriv) if deriv else row
        out.append(np.polynomial.polynomial.polyval(x, p))
    return np.array(out)


def k_beam(EI, Le):
    """Beam stiffness (3.43) = (5.44): EI/L^3 [12 6L -12 6L; 6L 4L^2 -6L 2L^2; -12 -6L 12 -6L; 6L 2L^2 -6L 4L^2]."""
    L = float(Le)
    return EI / L ** 3 * np.array([[12.0, 6 * L, -12.0, 6 * L],
                                   [6 * L, 4 * L ** 2, -6 * L, 2 * L ** 2],
                                   [-12.0, -6 * L, 12.0, -6 * L],
                                   [6 * L, 2 * L ** 2, -6 * L, 4 * L ** 2]])


def m_beam(rhoA, Le):
    """Beam consistent mass (5.49): rho A L/420 [156 22L 54 -13L; 22L 4L^2 13L -3L^2; 54 13L 156 -22L; -13L -3L^2 -22L 4L^2].

    Entry (2,4) is -3L^2 (symmetric with (4,2), = rho A int N2 N4 dx); the text's (5.49) misprints it -13L^2."""
    L = float(Le)
    return rhoA * L / 420.0 * np.array([[156.0, 22 * L, 54.0, -13 * L],
                                        [22 * L, 4 * L ** 2, 13 * L, -3 * L ** 2],
                                        [54.0, 13 * L, 156.0, -22 * L],
                                        [-13 * L, -3 * L ** 2, -22 * L, 4 * L ** 2]])


def m_integrated(kind, rhoA, Le, ngauss=4):
    """rho A int N_i N_j dx by Gauss quadrature: (5.19) for kind = "bar", (5.45) for kind = "beam".

    N_i N_j is of degree 2 (bar) or 6 (beam), so 2 and 4 Gauss points are exact."""
    t, wq = np.polynomial.legendre.leggauss(ngauss)
    xs = 0.5 * Le * (t + 1)
    N = shape_bar(Le, xs) if kind == "bar" else shape_beam(Le, xs)
    return rhoA * 0.5 * Le * (N * wq) @ N.T


def k_beam_integrated(EI, Le, ngauss=3):
    """(5.44) by Gauss quadrature: int EI N_i'' N_j'' dx."""
    t, wq = np.polynomial.legendre.leggauss(ngauss)
    xs = 0.5 * Le * (t + 1)
    B = shape_beam(Le, xs, 2)
    return EI * 0.5 * Le * (B * wq) @ B.T


def k_frame_local(E, A, I, L):
    """Beam-column stiffness [k'] (4.43), 6 x 6: bar EA/L in rows/columns 1, 4, beam (3.43) in 2, 3, 5, 6."""
    a = E * A / L
    b, c, d, e = 12 * E * I / L ** 3, 6 * E * I / L ** 2, 4 * E * I / L, 2 * E * I / L
    return np.array([[a, 0, 0, -a, 0, 0],
                     [0, b, c, 0, -b, c],
                     [0, c, d, 0, -c, e],
                     [-a, 0, 0, a, 0, 0],
                     [0, -b, -c, 0, b, -c],
                     [0, c, e, 0, -c, d]], dtype=float)


def m_frame_local(rhoA, L):
    """Beam-column consistent mass [m'] (5.90): the bar's (5.23) in rows/columns 1, 4 (140, 70 over 420)
    and the beam's (5.49) in rows/columns 2, 3, 5, 6, all times rho A L/420."""
    L = float(L)
    return rhoA * L / 420.0 * np.array([[140.0, 0, 0, 70.0, 0, 0],
                                        [0, 156.0, 22 * L, 0, 54.0, -13 * L],
                                        [0, 22 * L, 4 * L ** 2, 0, 13 * L, -3 * L ** 2],
                                        [70.0, 0, 0, 140.0, 0, 0],
                                        [0, 54.0, 13 * L, 0, 156.0, -22 * L],
                                        [0, -13 * L, -3 * L ** 2, 0, -22 * L, 4 * L ** 2]])


def cs_from_beta(beta_deg):
    """c = cos(beta), s = sin(beta) as Matlab's cosd, sind (multiples of 90 degrees made exact)."""
    b = float(beta_deg)
    if b % 90.0 == 0.0:
        return [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)][int(round(b / 90.0)) % 4]
    return math.cos(math.radians(b)), math.sin(math.radians(b))


def T_matrix(beta_deg):
    """Transformation matrix (4.51): {d'} = [T]{d}, [[c, s, 0], [-s, c, 0], [0, 0, 1]] on each node, 6 x 6."""
    c, s = cs_from_beta(beta_deg)
    t = np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])
    T = np.zeros((6, 6)); T[:3, :3] = t; T[3:, 3:] = t
    return T


def to_global(a_loc, T):
    """[T]^T [a'] [T]: element global stiffness (5.92) or mass (5.93)."""
    return T.T @ a_loc @ T


# ---------------------------------------------------------------------------
# The eigenproblem ([K] - lambda [M]){D} = 0 with numpy only
# ---------------------------------------------------------------------------
def solve_eigen(Kr, Mr):
    """All lambda = omega^2 and modes of ([K] - lambda[M]){D} = 0 on the reduced matrices, lambda ascending.

    [M] = C C^T (Cholesky; [M] is symmetric positive definite), y = C^T D: C^-1 [K] C^-T y = lambda y
    is a symmetric standard eigenproblem (numpy.linalg.eigh), and D = C^-T y. The modes come out
    mass-normalised, D^T [M] D = 1 (and D^T [K] D = lambda), as Matlab's eig([K],[M]) returns them."""
    try:
        C = np.linalg.cholesky(Mr)
    except np.linalg.LinAlgError:
        raise ValueError("[M] on the free dofs is not positive definite")
    Ci = np.linalg.inv(C)
    S = Ci @ Kr @ Ci.T
    lam, Y = np.linalg.eigh(0.5 * (S + S.T))
    return lam, Ci.T @ Y


def solve_eigen_inv(Kr, Mr):
    """The same lambda from numpy.linalg.eig(inv([M]) [K]): what Matlab's eig([K],[M]) computes."""
    lam = np.linalg.eigvals(np.linalg.solve(Mr, Kr))
    return np.sort(lam.real)


def omega_f(lam):
    """omega = sqrt(lambda) in rad/s (rigid-body lambda ~ 0 is clipped to 0) and f = omega / (2 pi) in Hz."""
    om = np.sqrt(np.clip(np.asarray(lam, dtype=float), 0.0, None))
    return om, om / (2 * math.pi)


def char_poly(Kr, Mr):
    """Coefficients [1, Phi_n, ..., Phi_1] of the monic characteristic polynomial (5.4) of |[K] - lambda[M]| = 0.

    det([K] - lambda[M]) = det(-[M]) (lambda^n + Phi_n lambda^(n-1) + ... + Phi_1); its roots are the lambda."""
    return np.poly(solve_eigen(Kr, Mr)[0])


def _sign_and_split(d, sign_dof):
    """Flip each mode so that its entry sign_dof (or, if that is ~0, its largest entry) is positive."""
    d = d.copy()
    for j in range(d.shape[1]):
        col = d[:, j]
        ref = col[sign_dof] if sign_dof is not None and abs(col[sign_dof]) > 1e-6 * np.max(np.abs(col)) \
            else col[np.argmax(np.abs(col))]
        if ref < 0:
            d[:, j] = -col
    return d


def unit_dof(d, dof):
    """Modes scaled so that entry dof of each is 1 (option ii of Sec. 5.2: 'set any of the dofs as unity')."""
    out = d / d[dof, :]
    out[np.abs(out) < 1e-12] = 0.0
    return out


# ---------------------------------------------------------------------------
# Line models: a bar and a beam of ne equal elements
# ---------------------------------------------------------------------------
def bar_vibration(ne, EA, rhoA, L, ends=("fixed", "free"), lumped=False):
    """Axial free vibration of a bar of ne equal linear elements (Sec. 5.3).

    Returns a dict: K, M (assembled), free (0-based), Kr, Mr, lam, omega, f, d (mass-normalised modes on the
    free dofs, one per column, largest |u| positive), D (on all dofs), x (nodes), Le, ne, L, ends, n_rigid
    (number of rigid-body modes, omega ~ 0, listed first: 1 for ("free", "free"), else 0; exact_bar skips them)."""
    Le, n = L / ne, ne + 1
    K, M = np.zeros((n, n)), np.zeros((n, n))
    ke, me = k_bar(EA, Le), (m_bar_lumped if lumped else m_bar)(rhoA, Le)
    for e in range(ne):
        K[e:e + 2, e:e + 2] += ke
        M[e:e + 2, e:e + 2] += me
    held = [loc for loc in BAR_SUPPORTS[ends[0]]] + [n - 1 + loc for loc in BAR_SUPPORTS[ends[1]]]
    free = [i for i in range(n) if i not in held]
    Kr, Mr = K[np.ix_(free, free)], M[np.ix_(free, free)]
    lam, d = solve_eigen(Kr, Mr)
    d = _sign_and_split(d, None)
    om, f = omega_f(lam)
    D = np.zeros((n, len(lam))); D[free, :] = d
    return {"K": K, "M": M, "free": free, "Kr": Kr, "Mr": Mr, "lam": lam, "omega": om, "f": f, "d": d, "D": D,
            "x": np.linspace(0.0, L, n), "Le": Le, "ne": ne, "L": L, "ends": tuple(ends),
            "n_rigid": 0 if held else 1}


def beam_assemble(ne, EI, rhoA, L):
    """Global [K] and [M] of ne equal beam elements; element e joins nodes e, e+1 and adds into D(2e-1)...D(2e+2),
    as the text's Matlab: K(1:4,1:4) += k1; K(3:6,3:6) += k2 (and the same for M)."""
    Le, n = L / ne, 2 * (ne + 1)
    K, M = np.zeros((n, n)), np.zeros((n, n))
    ke, me = k_beam(EI, Le), m_beam(rhoA, Le)
    for e in range(ne):
        s = slice(2 * e, 2 * e + 4)
        K[s, s] += ke
        M[s, s] += me
    return K, M, np.linspace(0.0, L, ne + 1), Le


def beam_free_dofs(ne, ends):
    """0-based free dofs of a beam once its two ends are supported (ends = (node 1, last node))."""
    n = 2 * (ne + 1)
    held = [loc for loc in BEAM_SUPPORTS[ends[0]]] + [n - 2 + loc for loc in BEAM_SUPPORTS[ends[1]]]
    return [i for i in range(n) if i not in held]


def beam_vibration(ne, EI, rhoA, L, ends=("fixed", "free")):
    """Free vibration of a beam of ne equal Hermite elements (Sec. 5.4).

    Returns a dict: K, M (assembled), free (0-based free dofs), Kr, Mr (reduced), lam (ascending), omega (rad/s),
    f (Hz), d (mass-normalised modes on the free dofs, one per column, w at the far end - or the largest w -
    positive), D (on all dofs, held = 0), x (nodes), Le, ne, L, ends, EI, rhoA, n_rigid.

    n_rigid is the number of rigid-body modes (omega ~ 0) the supports leave: 2 minus the number of held dofs
    (fixed-free, pinned-pinned, ... 0; pinned-free 1; free-free 2). They come first in lam/omega; beta_L and
    exact_beam list only the elastic modes, so omega[n_rigid + k] pairs with exact_beam(...)[k]."""
    for end in ends:
        if end not in BEAM_SUPPORTS:
            raise ValueError(f"ends must be two of {tuple(BEAM_SUPPORTS)}")
    K, M, x, Le = beam_assemble(ne, EI, rhoA, L)
    free = beam_free_dofs(ne, ends)
    Kr, Mr = K[np.ix_(free, free)], M[np.ix_(free, free)]
    lam, d = solve_eigen(Kr, Mr)
    D = np.zeros((K.shape[0], len(lam))); D[free, :] = d
    # sign: tip deflection positive if the tip moves, else the largest deflection
    wdofs = list(range(0, K.shape[0], 2))
    for j in range(len(lam)):
        w = D[wdofs, j]
        ref = w[-1] if abs(w[-1]) > 1e-6 * np.max(np.abs(w)) else w[np.argmax(np.abs(w))]
        if ref < 0:
            D[:, j] *= -1
    d = D[free, :]
    om, f = omega_f(lam)
    return {"K": K, "M": M, "free": free, "Kr": Kr, "Mr": Mr, "lam": lam, "omega": om, "f": f, "d": d, "D": D,
            "x": x, "Le": Le, "ne": ne, "L": L, "ends": tuple(ends), "EI": EI, "rhoA": rhoA,
            "n_rigid": max(0, 2 - (K.shape[0] - len(free)))}


def beam_mode_shape(res, j, xs=None, nsub=20):
    """w(x) of mode j (0-based) of a beam_vibration result, Hermite-interpolated (3.19) in each element.

    Keeps the mass normalisation of res (int rho A w^2 dx = 1 to the accuracy of the mesh)."""
    if xs is None:
        xs = np.linspace(0.0, res["L"], res["ne"] * nsub + 1)
    xs = np.asarray(xs, dtype=float)
    Le, D = res["Le"], res["D"][:, j]
    w = np.empty_like(xs)
    for i, xv in enumerate(xs):
        e = min(int(xv // Le), res["ne"] - 1)
        w[i] = float(shape_beam(Le, xv - e * Le)[:, 0] @ D[2 * e:2 * e + 4])
    return xs, w


def bar_mode_shape(res, j, xs=None, nsub=10):
    """u(x) of mode j of a bar_vibration result (linear between the nodes)."""
    if xs is None:
        xs = np.linspace(0.0, res["L"], res["ne"] * nsub + 1)
    return xs, np.interp(xs, res["x"], res["D"][:, j])


# ---------------------------------------------------------------------------
# Closed-form solutions
# ---------------------------------------------------------------------------
def exact_bar(ends, E, rho, L, n=4):
    """Natural frequencies (rad/s) of a uniform bar: EA u'' = rho A u_tt, c = sqrt(E/rho).

    fixed-free  omega_k = (2k - 1) pi c / (2L);  fixed-fixed  omega_k = k pi c / L;  free-free k pi c / L (k >= 1)."""
    c, k = math.sqrt(E / rho), np.arange(1, n + 1)
    name = "-".join(sorted(ends))
    if name == "fixed-free":
        return (2 * k - 1) * math.pi * c / (2 * L)
    if name in ("fixed-fixed", "free-free"):
        return k * math.pi * c / L
    raise ValueError("ends: fixed/free")


def exact_bar_mode(ends, k, L, xs):
    """Exact mode k (from 1) of a fixed-free (fixed at x = 0) or fixed-fixed bar, max |u| = 1."""
    xs = np.asarray(xs, dtype=float)
    if tuple(ends) == ("fixed", "free"):
        return np.sin((2 * k - 1) * math.pi * xs / (2 * L))
    if tuple(ends) == ("free", "fixed"):
        return np.sin((2 * k - 1) * math.pi * (L - xs) / (2 * L))
    return np.sin(k * math.pi * xs / L)


def _canonical(ends):
    """Name of a beam case independent of which end is node 1, and whether the picture is mirrored."""
    order = {"fixed": 0, "pinned": 1, "free": 2}
    a, b = ends
    flipped = order[a] > order[b]
    first, second = (b, a) if flipped else (a, b)
    return f"{first}-{second}", flipped


def _char_beam(name, z):
    """Characteristic equation f(z) = 0 in z = beta L of EI w'''' = omega^2 rho A w (scaled so it never overflows)."""
    if name == "fixed-free":
        return np.cos(z) + 1.0 / np.cosh(z)                  # cos z cosh z = -1
    if name in ("fixed-fixed", "free-free"):
        return np.cos(z) - 1.0 / np.cosh(z)                  # cos z cosh z = 1
    if name in ("fixed-pinned", "pinned-free"):
        return np.sin(z) - np.cos(z) * np.tanh(z)           # tan z = tanh z
    if name == "pinned-pinned":
        return np.sin(z)
    raise ValueError(f"no closed form coded for {name}")


def beta_L(ends, n=4):
    """The first n roots z = beta_n L (beta^4 = omega^2 rho A / EI) of the beam's characteristic equation.

    pinned-pinned n pi; fixed-free 1.8751, 4.6941, 7.8548, ...; fixed-fixed 4.7300, 7.8532, ...;
    fixed-pinned 3.9266, 7.0686, ... (bisection; the rigid-body root z = 0 of free ends is skipped)."""
    name, _ = _canonical(ends)
    if name == "pinned-pinned":
        return math.pi * np.arange(1, n + 1)
    f = lambda z: _char_beam(name, z)
    roots, z = [], 0.5
    step = 0.01
    while len(roots) < n:
        a, b = z, z + step
        if f(a) * f(b) < 0:
            for _ in range(100):
                mid = 0.5 * (a + b)
                if f(a) * f(mid) <= 0:
                    b = mid
                else:
                    a = mid
            roots.append(0.5 * (a + b))
        z += step
    return np.array(roots)


def exact_beam(ends, EI, rhoA, L, n=4):
    """Exact natural frequencies (rad/s): omega_n = (beta_n L)^2 sqrt(EI / (rho A L^4))."""
    return beta_L(ends, n) ** 2 * math.sqrt(EI / (rhoA * L ** 4))


def exact_beam_mode(ends, z, L, xs):
    """Exact mode shape (unnormalised) for beta L = z, x from node 1 (mirrored if the supports are given the other way)."""
    name, flipped = _canonical(ends)
    xs = np.asarray(xs, dtype=float)
    t = z * ((L - xs) if flipped else xs) / L
    if name == "pinned-pinned":
        return np.sin(t)
    if name == "fixed-free":
        s = (math.cosh(z) + math.cos(z)) / (math.sinh(z) + math.sin(z))
        return np.cosh(t) - np.cos(t) - s * (np.sinh(t) - np.sin(t))
    if name in ("fixed-fixed", "fixed-pinned"):
        s = (math.cosh(z) - math.cos(z)) / (math.sinh(z) - math.sin(z))
        return np.cosh(t) - np.cos(t) - s * (np.sinh(t) - np.sin(t))
    if name == "free-free":
        s = (math.cosh(z) - math.cos(z)) / (math.sinh(z) - math.sin(z))
        return np.cosh(t) + np.cos(t) - s * (np.sinh(t) + np.sin(t))
    if name == "pinned-free":
        return np.sin(t) + math.sin(z) / math.sinh(z) * np.sinh(t)
    raise ValueError(name)


def _trapz(y, x):
    return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2.0)


def mass_normalise(w, xs, rhoA):
    """w / sqrt(int rho A w^2 dx) (trapezoidal rule on the given points)."""
    return w / math.sqrt(rhoA * _trapz(w * w, xs))


def mode_error(res, j, npts=801):
    """max |w_FE - w_exact| / max |w_exact| for elastic beam mode j (0-based), both mass-normalised, same sign.

    j counts the elastic modes only: FEM mode res["n_rigid"] + j is compared with exact mode j."""
    xs = np.linspace(0.0, res["L"], npts)
    _, w = beam_mode_shape(res, res.get("n_rigid", 0) + j, xs)
    z = beta_L(res["ends"], j + 1)[j]
    we = mass_normalise(exact_beam_mode(res["ends"], z, res["L"], xs), xs, res["rhoA"])
    if np.dot(w, we) < 0:
        we = -we
    return float(np.max(np.abs(w - we)) / np.max(np.abs(we)))


# ---------------------------------------------------------------------------
# Plane frame (Sec. 5.6)
# ---------------------------------------------------------------------------
def frame_vibration(nodes, members, E, A, I, rho, fixed, nsub=1):
    """Free vibration of a plane frame of beam-column elements (Sec. 5.6).

    nodes   [(x, y), ...]: node n (from 1) at nodes[n-1]
    members [(i, j), ...]: member e (from 1) from node i to node j (beta from i to j, Fig. 4.9)
    E, A, I, rho  scalars or one per member;   fixed  global dofs held, numbered as the text (from 1)
    nsub    each member is cut into nsub equal elements (the extra nodes are numbered after the
            given ones, so the given dof numbers keep their meaning).
    Returns a dict: elements [(i, j, member)], L, beta, k_loc, m_loc, T, k, m (per element), K, M,
    free (0-based), Kr, Mr, lam, omega (rad/s), f (Hz), D (mass-normalised modes on all dofs, largest
    translation positive), nodes (all, as an array), n_nodes_given."""
    nm = len(members)
    per = lambda v: list(v) if np.ndim(v) else [v] * nm
    E, A, I, rho = per(E), per(A), per(I), per(rho)
    xy = [tuple(map(float, p)) for p in nodes]
    elements = []
    for m, (i, j) in enumerate(members):
        chain = [i]
        for k in range(1, nsub):
            t = k / nsub
            xy.append((xy[i - 1][0] + t * (xy[j - 1][0] - xy[i - 1][0]), xy[i - 1][1] + t * (xy[j - 1][1] - xy[i - 1][1])))
            chain.append(len(xy))
        chain.append(j)
        elements += [(chain[k], chain[k + 1], m) for k in range(nsub)]
    nn = len(xy)
    K, M = np.zeros((3 * nn, 3 * nn)), np.zeros((3 * nn, 3 * nn))
    out = {k: [] for k in ("L", "beta", "k_loc", "m_loc", "T", "k", "m")}
    for (i, j, m) in elements:
        dx, dy = xy[j - 1][0] - xy[i - 1][0], xy[j - 1][1] - xy[i - 1][1]
        L, beta = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
        kl, ml, T = k_frame_local(E[m], A[m], I[m], L), m_frame_local(rho[m] * A[m], L), T_matrix(beta)
        kg, mg = to_global(kl, T), to_global(ml, T)
        dofs = [3 * i - 3, 3 * i - 2, 3 * i - 1, 3 * j - 3, 3 * j - 2, 3 * j - 1]
        K[np.ix_(dofs, dofs)] += kg
        M[np.ix_(dofs, dofs)] += mg
        for key, val in zip(("L", "beta", "k_loc", "m_loc", "T", "k", "m"), (L, beta, kl, ml, T, kg, mg)):
            out[key].append(val)
    held = [d - 1 for d in fixed]
    free = [d for d in range(3 * nn) if d not in held]
    Kr, Mr = K[np.ix_(free, free)], M[np.ix_(free, free)]
    lam, d = solve_eigen(Kr, Mr)
    D = np.zeros((3 * nn, len(lam))); D[free, :] = d
    trans = [k for k in range(3 * nn) if k % 3 != 2]
    for c in range(len(lam)):
        t = D[trans, c]
        if t[np.argmax(np.abs(t))] < 0:
            D[:, c] *= -1
    om, f = omega_f(lam)
    out.update({"elements": elements, "K": K, "M": M, "free": free, "Kr": Kr, "Mr": Mr, "lam": lam,
                "omega": om, "f": f, "D": D, "nodes": np.array(xy), "n_nodes_given": len(nodes)})
    return out


def frame_mode_lines(res, j, scale=None, npts=11, sign=1.0):
    """Undeformed and deformed lines of frame mode j, for plotting: [(X0, Y0, X, Y), ...] per element.

    Along each element the local axial displacement is linear (2.16) and the transverse one Hermite (3.19);
    scale defaults to 15 % of the frame's size over the largest node translation."""
    D, xy = sign * res["D"][:, j], res["nodes"]
    size = max(np.ptp(xy[:, 0]), np.ptp(xy[:, 1]))
    tmax = np.max(np.abs(D[[k for k in range(len(D)) if k % 3 != 2]]))
    scale = 0.15 * size / tmax if scale is None else scale
    lines = []
    for e, (i, k, _) in enumerate(res["elements"]):
        L, T = res["L"][e], res["T"][e]
        c, s = T[0, 0], T[0, 1]
        dl = T @ D[[3 * i - 3, 3 * i - 2, 3 * i - 1, 3 * k - 3, 3 * k - 2, 3 * k - 1]]
        xi = np.linspace(0.0, L, npts)
        u = shape_bar(L, xi).T @ dl[[0, 3]]
        v = shape_beam(L, xi).T @ dl[[1, 2, 4, 5]]
        X0, Y0 = xy[i - 1][0] + xi * c, xy[i - 1][1] + xi * s
        lines.append((X0, Y0, X0 + scale * (c * u - s * v), Y0 + scale * (s * u + c * v)))
    return lines


def we53_model(I=8.33e-6):
    """Worked Example 5.3 (Fig. 5.8, Matlab code of Sec. 5.7.3): column 2 x 1.5 m (nodes 1-2-3), beam 2 x 1.0 m
    (nodes 3-4-5), 0.1 m square, E = 200e9 N/m2, rho = 7860 kg/m3, D1 = D2 = D14 = 0."""
    return {"nodes": [(0.0, 0.0), (0.0, 1.5), (0.0, 3.0), (1.0, 3.0), (2.0, 3.0)],
            "members": [(1, 2), (2, 3), (3, 4), (4, 5)],
            "E": 200e9, "A": 0.01, "I": I, "rho": 7860.0, "fixed": [1, 2, 14]}


# ---------------------------------------------------------------------------
# Comparison with printed numbers, printing and plotting
# ---------------------------------------------------------------------------
DIFFERS = []          # every printed number this code does not reproduce (filled while running)


def agrees(value, text):
    """True when value rounds to the printed number text (e.g. '4.24e2', '-0.376', '1333')."""
    t = text.strip().lower().replace("x10^", "e").replace("−", "-")
    mant, ex = (t.split("e") + ["0"])[:2]
    dec = len(mant.split(".")[1]) if "." in mant else 0
    scale = 10.0 ** int(ex)
    return abs(value / scale - float(mant)) <= 0.5 * 10.0 ** (-dec) * (1 + 1e-9) + 1e-12


def check(label, value, text, unit="", fmt="{: .4f}", note=""):
    ok = agrees(value, text)
    if not ok:
        DIFFERS.append(f"{label}: {value:.6g} vs text {text}" + (f" ({note})" if note else ""))
    print(f"    {label:<14} = {fmt.format(value)} {unit:<5} [text {text}]  {'ok' if ok else 'DIFFERS'}"
          + (f"  - {note}" if note and not ok else ""))
    return ok


def check_matrix(name, M, text_rows, scale=1.0):
    """Compare a matrix entry by entry with the text's printed entries (strings, times scale)."""
    bad = []
    for r, row in enumerate(text_rows):
        for c, t in enumerate(row.split()):
            if not agrees(M[r, c] / scale, t):
                bad.append(f"({r + 1},{c + 1}) {M[r, c] / scale:.4g} vs {t}")
    n = sum(len(row.split()) for row in text_rows)
    if bad:
        DIFFERS.append(f"{name}: " + "; ".join(bad))
    print(f"    {name}: {n - len(bad)} of {n} entries agree with the text to the printed digits"
          + ("" if not bad else "; differ: " + "; ".join(bad)))
    return not bad


def print_matrix(M, scale=1.0, name="[K]", fmt="{:9.4f}"):
    print(f"  {name} (x {scale:g}):")
    for row in np.atleast_2d(M) / scale:
        print("    " + "  ".join(fmt.format(v + 0.0) for v in row))


def vec(v, fmt="{:.4g}"):
    return "[" + ", ".join(fmt.format(float(x)) for x in np.atleast_1d(v)) + "]"


def sci(v):
    """A value as the text prints it: three significant figures, x 10^n."""
    return f"{v:.2e}"


def plot(beam_res, frame_res, study=None, frame_fine=None, filename_beam="vibration_beam_modes.png",
         filename_frame="vibration_frame_modes.png", filename_conv="vibration_convergence.png"):
    """Beam modes (like Fig. 5.4), frame modes (like Fig. 5.9) and the frequency errors against the mesh."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib not installed: no plots)")
        return
    styles = ["-", "--", "-.", ":"]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    zs = beta_L(beam_res["ends"], 4)
    for j in range(4):
        xs, w = beam_mode_shape(beam_res, j)
        ax.plot(xs, w, styles[j], color="k", lw=1.5, label=f"Mode {j + 1}")
        we = mass_normalise(exact_beam_mode(beam_res["ends"], zs[j], beam_res["L"], xs), xs, beam_res["rhoA"])
        we = we if np.dot(we, w) > 0 else -we
        ax.plot(xs, we, "o", ms=2.5, color="C1", markevery=8, label="exact" if j == 0 else None)
    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xlabel("x [m]"); ax.set_ylabel("Magnitude (mass-normalised)")
    ax.set_title(f"Cantilever, {beam_res['ne']} elements", fontsize=10)
    ax.legend(fontsize=8, ncol=3); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(filename_beam, dpi=150); plt.close(fig)
    print(f"  saved {filename_beam}")

    fig, axs = plt.subplots(2, 2, figsize=(6.4, 7.0))
    for j, ax in enumerate(axs.flat):
        for k, (X0, Y0, X, Y) in enumerate(frame_mode_lines(frame_res, j)):
            ax.plot(X0, Y0, "k-", lw=1.8)
            ax.plot(X, Y, "--", color="C0", lw=1.4, label=f"{len(frame_res['elements'])} elements" if k == 0 else None)
        title = f"Mode {j + 1}: {frame_res['f'][j]:.2f} Hz"
        if frame_fine is not None:
            ng = 3 * frame_res["n_nodes_given"]
            sgn = 1.0 if np.dot(frame_fine["D"][:ng, j], frame_res["D"][:ng, j]) >= 0 else -1.0
            for k, (_, _, X, Y) in enumerate(frame_mode_lines(frame_fine, j, sign=sgn, npts=5)):
                ax.plot(X, Y, ":", color="C3", lw=1.2, label=f"{len(frame_fine['elements'])} elements" if k == 0 else None)
            title += f" ({frame_fine['f'][j]:.2f} Hz)"
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title, fontsize=9)
        if j == 0:
            ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout(); fig.savefig(filename_frame, dpi=150); plt.close(fig)
    print(f"  saved {filename_frame}")

    if study:
        fig, ax = plt.subplots(figsize=(5.6, 4.0))
        for name, (nes, errs) in study.items():
            ax.loglog(nes, errs, "o-", label=name)
        ax.set_xlabel("number of elements"); ax.set_ylabel("relative error of omega")
        ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
        fig.tight_layout(); fig.savefig(filename_conv, dpi=150); plt.close(fig)
        print(f"  saved {filename_conv}")


if __name__ == "__main__":
    np.set_printoptions(linewidth=120)
    E, A, rho, Lb = 200e6, 0.04, 76.0, 4.0           # Worked Example 5.1: kN/m2, m2, as printed, m
    I = 0.2 ** 4 / 12                                # 1.3333e-4 m4 (the caption's 1.33e-4)
    EI, EA, rhoA = E * I, E * A, rho * A

    # ---- 1. mass matrices ------------------------------------------------------
    print("Consistent ('equivalent') mass matrices, checked by integrating rho A int N_i N_j dx (5.19), (5.45)")
    print(f"  bar,  Le = 2: m12 = rho A int N1 N2 dx = {m_integrated('bar', rhoA, 2.0)[0, 1]:.6f}"
          f" = rho A L/6 = {rhoA * 2 / 6:.6f}  (5.22);  max |m (5.23) - integrated| ="
          f" {np.max(np.abs(m_bar(rhoA, 2.0) - m_integrated('bar', rhoA, 2.0))):.1e}")
    print(f"  beam, Le = 2: m13 = rho A int N1 N3 dx = {m_integrated('beam', rhoA, 2.0)[0, 2]:.6f}"
          f" = 54 rho A L/420 = {54 * rhoA * 2 / 420:.6f}  (5.48);  max |m (5.49) - integrated| ="
          f" {np.max(np.abs(m_beam(rhoA, 2.0) - m_integrated('beam', rhoA, 2.0))):.1e}")
    mi = m_integrated('beam', rhoA, 2.0) * 420 / (rhoA * 2.0)
    print(f"  beam, Le = 2: m24 = rho A int N2 N4 dx = {mi[1, 3] / 2.0 ** 2:.6f} L^2 rho A L/420 (= m42,"
          f" {mi[3, 1] / 2.0 ** 2:.6f} L^2 rho A L/420).")
    print("    MISPRINT: (5.49) prints m24 = -13L^2 rho A L/420; it is -3L^2 ([m] is symmetric, (5.49)'s own m42,")
    print("    (5.90) and both listings have -3L^2). m_beam and every printed number of Worked Example 5.1 use -3L^2.")
    print(f"  sum of the translational entries of [m] = total mass: bar {m_bar(rhoA, 2.0).sum():.4f},"
          f" beam (rows/columns 1, 3) {m_beam(rhoA, 2.0)[np.ix_([0, 2], [0, 2])].sum():.4f}, rho A L = {rhoA * 2:.4f}")
    fl = to_global(m_frame_local(rhoA, 2.0), T_matrix(30.0))
    rig = np.array([1.0, 0, 0, 1.0, 0, 0])
    print(f"  frame [m'] (5.90) = bar (5.23) in dofs 1, 4 + beam (5.49) in dofs 2, 3, 5, 6; turned through 30 deg,"
          f" a rigid\n  move in global x gives {{d}}^T[T]^T[m'][T]{{d}} = {rig @ fl @ rig:.4f} = rho A L: the axial (140, 70)/420"
          f" and transverse\n  (156, 54)/420 blocks carry the same total mass, so [m] does not depend on the direction.")

    # ---- 2. the bar ------------------------------------------------------------
    print("\nFree vibration of a bar (Sec. 5.3): fixed at x = 0, free at x = L (E, A, rho of Worked Example 5.1, L = 4 m)")
    c = math.sqrt(E / rho)
    exb = exact_bar(("fixed", "free"), E, rho, Lb, 3)
    print(f"  exact omega_n = (2n - 1) pi c / (2L), c = sqrt(E/rho) = {c:.2f} m/s:  {vec(exb, '{:.3f}')} rad/s")
    b1 = bar_vibration(1, EA, rhoA, Lb)
    print(f"  one element: (EA/L - lambda rho A L/3) u2 = 0  ->  omega = sqrt(3) c / L = {math.sqrt(3) * c / Lb:.3f}"
          f" rad/s (code {b1['omega'][0]:.3f}; exact pi/2 c/L = {exb[0]:.3f}, +{(b1['omega'][0] / exb[0] - 1) * 100:.1f} %)")
    b2 = bar_vibration(2, EA, rhoA, Lb)
    mu = (10 - math.sqrt(72)) / 14
    print(f"  two elements: with mu = lambda rho Le^2/(6E), |[K] - lambda[M]| = 7 mu^2 - 10 mu + 1 = 0, mu = {mu:.5f}:"
          f" omega1 = sqrt(6 mu) c / Le = {math.sqrt(6 * mu) * c / (Lb / 2):.3f} (code {b2['omega'][0]:.3f})")
    print("  ne   omega1 (consistent)  error      ratio   omega1 (lumped)  error      omega2 (consistent)  error")
    prev, bar_study = None, ([], [])
    for ne in (1, 2, 4, 8, 16, 32):
        r, rl = bar_vibration(ne, EA, rhoA, Lb), bar_vibration(ne, EA, rhoA, Lb, lumped=True)
        e1, el = r["omega"][0] / exb[0] - 1, rl["omega"][0] / exb[0] - 1
        e2 = f"{r['omega'][1]:12.3f}         {r['omega'][1] / exb[1] - 1: .3e}" if ne > 1 else "           -"
        print(f"  {ne:2d}   {r['omega'][0]:12.3f}       {e1: .3e}   {prev / e1 if prev else float('nan'):5.2f}"
              f"   {rl['omega'][0]:12.3f}   {el: .3e}   {e2}")
        prev = e1; bar_study[0].append(ne); bar_study[1].append(e1)
    xs = np.linspace(0, Lb, 401)
    r8 = bar_vibration(8, EA, rhoA, Lb)
    errs = []
    for k in range(3):
        _, u = bar_mode_shape(r8, k, xs)
        ue = exact_bar_mode(("fixed", "free"), k + 1, Lb, xs)
        u = u / np.max(np.abs(u)); u = u if np.dot(u, ue) > 0 else -u
        errs.append(np.max(np.abs(u - ue)))
    print("  The consistent mass gives frequencies above the exact ones, the lumped mass (not used by the text)")
    print("  below them; both errors fall about 4 times each time the mesh is halved (linear elements: ~h^2).")
    print(f"  8 elements: mode shapes u_n(x) against sin((2n-1) pi x/2L), max |difference| (max |u| = 1): {vec(errs, '{:.1e}')}")

    # ---- 3. Worked Example 5.1 ------------------------------------------------
    print("\n" + "=" * 100)
    print("Worked Example 5.1: cantilever beam, L = 4 m, two elements of 2 m (Fig. 5.3)")
    print(f"  E = {E:.0e} kN/m2, I = 0.2^4/12 = {I:.4e} m4, A = {A} m2, rho = {rho:g}; EI = {EI:.2f} kN m2,"
          f" rho A = {rhoA:.2f}")
    print(f"  check of (5.44), (5.45) by Gauss quadrature: max |k - k_integrated| = "
          f"{np.max(np.abs(k_beam(EI, 2.0) - k_beam_integrated(EI, 2.0))):.1e},"
          f" max |m - m_integrated| = {np.max(np.abs(m_beam(rhoA, 2.0) - m_integrated('beam', rhoA, 2.0))):.1e}")
    ke, me = k_beam(EI, 2.0), m_beam(rhoA, 2.0)
    print_matrix(ke, 1e4, "[k1] = [k2] (5.55)", "{:8.3f}")
    check_matrix("[k] (5.55)", ke, ["4.00 4.00 -4.00 4.00", "4.00 5.33 -4.00 2.67", "-4.00 -4.00 4.00 -4.00",
                                    "4.00 2.67 -4.00 5.33"], 1e4)
    print_matrix(me, 1.0, "[m1] = [m2] (5.56)", "{:8.4f}")
    check_matrix("[m] (5.56)", me, ["2.258 0.637 0.782 -0.376", "0.637 0.232 0.376 -0.174",
                                    "0.782 0.376 2.258 -0.637", "-0.376 -0.174 -0.637 0.232"])
    we51 = beam_vibration(2, EI, rhoA, Lb, ("fixed", "free"))
    print_matrix(we51["K"], 1e4, "[K] (5.57)", "{:8.3f}")
    check_matrix("[K] (5.57)", we51["K"], ["4.00 4.00 -4.00 4.00 0 0", "4.00 5.33 -4.00 2.67 0 0",
                                           "-4.00 -4.00 8.00 0 -4.00 4.00", "4.00 2.67 0 10.7 -4.00 2.67",
                                           "0 0 -4.00 -4.00 4.00 -4.00", "0 0 4.00 2.67 -4.00 5.33"], 1e4)
    print_matrix(we51["M"], 1.0, "[M] (5.58)", "{:8.4f}")
    check_matrix("[M] (5.58)", we51["M"], ["2.258 0.637 0.782 -0.376 0 0", "0.637 0.232 0.376 -0.174 0 0",
                                           "0.782 0.376 4.517 0 0.782 -0.376", "-0.376 -0.174 0 0.463 0.376 -0.174",
                                           "0 0 0.782 0.376 2.258 -0.637", "0 0 -0.376 -0.174 -0.637 0.232"])
    print("  D1 = D2 = 0 (the clamp): free dofs D" + ", D".join(str(i + 1) for i in we51["free"]),
          "  (the listing's K(3:end,3:end))")
    print_matrix(we51["Kr"], 1e4, "[K] reduced (5.60)", "{:8.3f}")
    check_matrix("[K] reduced (5.60)", we51["Kr"], ["8.00 0 -4.00 4.00", "0 10.7 -4.00 2.67",
                                                     "-4.00 -4.00 4.00 -4.00", "4.00 2.67 -4.00 5.33"], 1e4)
    print_matrix(we51["Mr"], 1.0, "[M] reduced (5.60)", "{:8.4f}")
    check_matrix("[M] reduced (5.60)", we51["Mr"], ["4.517 0 0.782 -0.376", "0 0.463 0.376 -0.174",
                                                     "0.782 0.376 2.258 -0.637", "-0.376 -0.174 -0.637 0.232"])
    print("  Eigenvalues (5.61), lambda = omega^2 (1/s^2):")
    for j, t in enumerate(["4.24e2", "1.69e4", "1.94e5", "1.63e6"]):
        check(f"lambda{j + 1}", we51["lam"][j], t, "", "{:12.2f}")
    print("    eig(inv([M])[K]) gives", vec(solve_eigen_inv(we51["Kr"], we51["Mr"]), "{:.2f}"), "(the same)")
    print("  Natural frequencies (5.62), omega = sqrt(lambda) (rad/s), and f = omega/(2 pi) (Hz, not printed in the text):")
    for j, t in enumerate(["2.06e1", "1.30e2", "4.40e2", "1.28e3"]):
        check(f"omega{j + 1}", we51["omega"][j], t, "rad/s", "{:12.4f}")
    print("    f =", vec(we51["f"], "{:.3f}"), "Hz")
    phi = char_poly(we51["Kr"], we51["Mr"])
    print("  Characteristic polynomial (5.3): lambda^4 + Phi4 lambda^3 + Phi3 lambda^2 + Phi2 lambda + Phi1 = 0 with")
    print("    Phi4..Phi1 =", vec(phi[1:], "{:.6e}"))
    dets = [np.linalg.det(we51["Kr"] - l * we51["Mr"]) / np.linalg.det(we51["Kr"]) for l in we51["lam"]]
    print("    |[K] - lambda[M]| / |[K]| at the four roots:", vec(dets, "{:.1e}"))
    d = we51["d"]
    print(f"  Orthogonality: max |D^T M D - I| = {np.max(np.abs(d.T @ we51['Mr'] @ d - np.eye(4))):.1e},"
          f" max |D^T K D - diag(lambda)| / lambda4 = {np.max(np.abs(d.T @ we51['Kr'] @ d - np.diag(we51['lam']))) / we51['lam'][-1]:.1e}")
    print("  Mode shapes {D3, D4, D5, D6} (w2, theta2, w3, theta3):")
    print("    mass-normalised (D^T M D = 1, as eig returns them; tip deflection D5 made positive):")
    for j in range(4):
        print(f"      mode {j + 1}: {vec(d[:, j], '{:9.4f}')}")
    print("    with the tip deflection D5 = 1 (option ii of Sec. 5.2):")
    du = unit_dof(d, 2)
    for j in range(4):
        print(f"      mode {j + 1}: {vec(du[:, j], '{:9.4f}')}")

    print("\n  Table 5.2: omega (rad/s) by FEM and exact")
    t52 = {2: ("20.59", "130.08"), 4: ("20.58", "129.13"), 8: ("20.58", "128.99")}
    beams = {ne: beam_vibration(ne, EI, rhoA, Lb, ("fixed", "free")) for ne in (2, 4, 8)}
    for ne in (2, 4, 8):
        for j in range(2):
            check(f"{ne} el. mode {j + 1}", beams[ne]["omega"][j], t52[ne][j], "rad/s")
    exw = exact_beam(("fixed", "free"), EI, rhoA, Lb, 4)
    zc = beta_L(("fixed", "free"), 4)
    check("exact mode 1", exw[0], "20.58", "rad/s")
    check("exact mode 2", exw[1], "128.96", "rad/s",
          note="exact (beta L)^2 sqrt(EI/rho A L^4) with beta2 L = 4.694091 is 128.98; see the notes after"
               " Table 5.2 and the misprint list")
    print(f"    beta_n L = {vec(zc, '{:.6f}')}; omega_n = (beta_n L)^2 sqrt(EI/(rho A L^4)), sqrt(...) ="
          f" {math.sqrt(EI / (rhoA * Lb ** 4)):.5f} 1/s")
    EIm = E * 1.333e-4
    sm = math.sqrt(EIm / (rhoA * Lb ** 4))
    print(f"    The text's exact 128.96 comes back with the listing's I = 1.333e-4 and beta2 L cut to 4.694:"
          f" 4.694^2 x {sm:.5f} = {4.694 ** 2 * sm:.3f}")
    print(f"    (and its 20.58 with 1.875^2 x {sm:.5f} = {1.875 ** 2 * sm:.3f}); with the exact roots and I = 1.333e-4:"
          f" {zc[0] ** 2 * sm:.3f}, {zc[1] ** 2 * sm:.3f}.")
    print("    With the listing's I = 1.333e-4 the FEM columns would read:")
    for ne in (2, 4, 8):
        rm = beam_vibration(ne, EIm, rhoA, Lb, ("fixed", "free"))
        print(f"      {ne} elements: {rm['omega'][0]:.2f}, {rm['omega'][1]:.2f}   (text {t52[ne][0]}, {t52[ne][1]})")
    print("    so the printed FEM columns were computed with I = 0.2^4/12; the third and fourth modes, not in")
    print(f"    Table 5.2, are {vec(beams[8]['omega'][2:4], '{:.2f}')} (8 elements) against exact {vec(exw[2:4], '{:.2f}')} rad/s:"
          " two elements\n    are far too coarse for them (439.94 and 1276.91 rad/s in (5.62)).")
    tip = 2 / math.sqrt(rhoA * Lb)
    print(f"  Fig. 5.4 (mass-normalised modes): every cantilever mode ends at w(L) = 2/sqrt(rho A L) = {tip:.4f}"
          " (int phi^2 dx = L phi(L)^2/4);")
    print(f"    8 elements give w(L) = {vec(beams[8]['D'][-2, :4], '{:.4f}')} for modes 1-4 (2 elements:"
          f" {vec(we51['D'][-2, :4], '{:.4f}')}), so Fig. 5.4 was drawn with a finer mesh than two elements.")

    # ---- 4. beams against exact solutions --------------------------------------
    print("\nThe four classical beams (EI, rho A, L of Worked Example 5.1), 8 elements, against the exact frequencies")
    print("  case            beta_n L (exact)                     omega FEM / exact (rad/s), modes 1-3           mode-shape error 1-3")
    for name, ends in BEAM_CASES.items():
        r = beam_vibration(8, EI, rhoA, Lb, ends)
        ex = exact_beam(ends, EI, rhoA, Lb, 3)
        cells = "  ".join(f"{r['omega'][j]:.3f}/{ex[j]:.3f}" for j in range(3))
        print(f"  {name:14s}  {vec(beta_L(ends, 3), '{:.4f}'):28s}  {cells}   {vec([mode_error(r, j) for j in range(3)], '{:.1e}')}")
    rp = beam_vibration(8, EI, rhoA, Lb, ("pinned", "free"))
    exp_ = exact_beam(("pinned", "free"), EI, rhoA, Lb, 3)
    nr = rp["n_rigid"]
    cells = "  ".join(f"{rp['omega'][nr + j]:.3f}/{exp_[j]:.3f}" for j in range(3))
    print(f"  {'pinned-free':14s}  {vec(beta_L(('pinned', 'free'), 3), '{:.4f}'):28s}  {cells}   "
          f"{vec([mode_error(rp, j) for j in range(3)], '{:.1e}')}")
    print(f"    pinned-free has n_rigid = {nr} rigid-body mode (rotation about the pin), FEM omega = {rp['omega'][0]:.1e}"
          " ~ 0, listed first;\n    its elastic modes are res['omega'][n_rigid:], which is what exact_beam and mode_error count.")
    print("  (mode-shape error: max |w_FE - w_exact| / max |w_exact|, both mass-normalised)")

    # ---- 5. Worked Example 5.3 -------------------------------------------------
    print("\n" + "=" * 100)
    print("Worked Example 5.3: plane frame (Fig. 5.8), column = elements 1, 2 (1.5 m each, beta = 90 deg),")
    print("  beam = elements 3, 4 (1.0 m each, beta = 0), 0.1 m square, E = 200e9 N/m2, rho = 7860 kg/m3,")
    print("  I = 8.33e-6 m4 (Matlab listing, Sec. 5.7.3); D1 = D2 = D14 = 0 (pin at node 1, roller at node 5)")
    fr = frame_vibration(**we53_model(8.33e-6))
    print_matrix(fr["k_loc"][0], 1e6, "[k'1] = [k'2] (5.95)", "{:10.3f}")
    check_matrix("[k'1] (5.95)", fr["k_loc"][0], ["1333 0 0 -1333 0 0", "0 5.92 4.44 0 -5.92 4.44", "0 4.44 4.44 0 -4.44 2.22",
                                                   "-1333 0 0 1333 0 0", "0 -5.92 -4.44 0 5.92 -4.44", "0 4.44 2.22 0 -4.44 4.44"], 1e6)
    print_matrix(fr["m_loc"][0], 1.0, "[m'1] = [m'2] (5.96)", "{:9.3f}")
    check_matrix("[m'1] (5.96)", fr["m_loc"][0], ["39.300 0 0 19.650 0 0", "0 43.791 9.264 0 15.159 -5.474",
                                                   "0 9.264 2.526 0 5.474 -1.895", "19.650 0 0 39.300 0 0",
                                                   "0 15.159 5.474 0 43.791 -9.264", "0 -5.474 -1.895 0 -9.264 2.526"])
    print_matrix(fr["k_loc"][2], 1e6, "[k'3] = [k'4] (5.97)", "{:10.3f}")
    txt597 = ["2000 0 0 -2000 0 0", "0 20 10 0 -20 10", "0 10 6.67 0 -10 3.33", "-2000 0 0 200 0 0",
              "0 -20 -10 0 20 -10", "0 10 3.33 0 -10 6.67"]
    check_matrix("[k'3] (5.97)", fr["k_loc"][2], txt597, 1e6)
    print("      ((4,4): misprint, EA/L = 2e9 N/m, printed correctly as 2000 in (5.101); (3,3), (6,6): 4EI/L = 6.664e6 with")
    print("       I = 8.33e-6 - the 6.66 of (5.103) and the appendix - while 6.67 belongs to I = 0.1^4/12, as below)")
    fx = frame_vibration(**we53_model(0.1 ** 4 / 12))
    check_matrix("[k'3] (5.97), I = 0.1^4/12", fx["k_loc"][2], txt597[:3] + ["-2000 0 0 2000 0 0"] + txt597[4:], 1e6)
    check_matrix("[k'1] (5.95), I = 0.1^4/12", fx["k_loc"][0], ["1333 0 0 -1333 0 0", "0 5.92 4.44 0 -5.92 4.44"], 1e6)
    print("      (so (5.95) was printed with I = 8.33e-6 - 12EI/L^3 = 5.924e6 - and (5.97) with I = 0.1^4/12)")
    print_matrix(fr["m_loc"][2], 1.0, "[m'3] = [m'4] (5.98)", "{:9.3f}")
    check_matrix("[m'3] (5.98)", fr["m_loc"][2], ["26.200 0 0 13.100 0 0", "0 29.194 4.117 0 10.106 -2.433",
                                                   "0 4.117 0.749 0 2.433 -0.561", "13.100 0 0 26.200 0 0",
                                                   "0 10.106 2.433 0 29.194 -4.117", "0 -2.433 -0.561 0 -4.117 0.749"])
    print("\n  Element global matrices, [k] = [T]^T[k'][T] (5.92), [m] = [T]^T[m'][T] (5.93); [T] of (4.51):")
    print("    elements 1, 2: beta = 90 deg, [T] rows on each node", fr["T"][0][:3, :3].tolist())
    print_matrix(fr["k"][0], 1e6, "[k1] = [k2] (5.99)", "{:10.3f}")
    check_matrix("[k1] (5.99)", fr["k"][0], ["5.92 0 -4.44 -5.92 0 -4.44", "0 1333 0 0 -1333 0", "-4.44 0 4.44 4.44 0 2.22",
                                              "-5.92 0 4.44 5.92 0 4.44", "0 -1333 0 0 1333 0", "-4.44 0 2.22 4.44 0 4.44"], 1e6)
    print_matrix(fr["m"][0], 1.0, "[m1] = [m2] (5.100)", "{:9.3f}")
    check_matrix("[m1] (5.100)", fr["m"][0], ["43.791 0 -9.264 15.159 0 5.474", "0 39.300 0 0 19.650 0",
                                               "-9.264 0 2.526 -5.474 0 -1.895", "15.159 0 -5.474 43.791 0 9.264",
                                               "0 19.650 0 0 39.300 0", "5.474 0 -1.895 9.264 0 2.526"])
    print("    elements 3, 4: beta = 0, [T] = I, so [k3] = [k'3] (5.101) and [m3] = [m'3] (5.102)")
    check_matrix("[k3] (5.101), I = 8.33e-6", fr["k"][2], txt597[:3] + ["-2000 0 0 2000 0 0"] + txt597[4:], 1e6)
    check_matrix("[k3] (5.101), I = 0.1^4/12", fx["k"][2], txt597[:3] + ["-2000 0 0 2000 0 0"] + txt597[4:], 1e6)
    check_matrix("[m3] (5.102)", fr["m"][2], ["26.200 0 0 13.100 0 0", "0 29.194 4.117 0 10.106 -2.433",
                                               "0 4.117 0.749 0 2.433 -0.561", "13.100 0 0 26.200 0 0",
                                               "0 10.106 2.433 0 29.194 -4.117", "0 -2.433 -0.561 0 -4.117 0.749"])

    print("\n  Assembled [K] and [M] (5.103), 15 x 15 (the corners printed in the text, the rest in its appendix):")
    K, M = fr["K"], fr["M"]
    check_matrix("[K] (5.103) top-left", K[:3, :3], ["5.92 0 -4.44", "0 1333 0", "-4.44 0 4.44"], 1e6)
    check_matrix("[K] (5.103) bottom-right", K[12:, 12:], ["2000 0 0", "0 20 -10", "0 -10 6.66"], 1e6)
    check_matrix("[M] (5.103) top-left", M[:3, :3], ["43.791 0 -9.264", "0 39.300 0", "-9.264 0 2.526"])
    check_matrix("[M] (5.103) bottom-right", M[12:, 12:], ["26.200 0 0", "0 29.194 -4.117", "0 -4.117 0.749"])
    z = lambda k: " ".join(["0"] * k)
    appK = ["5.92e6 0 -4.44e6 -5.92e6 0 -4.44e6 " + z(9),
            "0 1.33e9 0 0 -1.33e9 0 " + z(9),
            "-4.44e6 0 4.44e6 4.44e6 0 2.22e6 " + z(9),
            "-5.92e6 0 4.44e6 1.18e7 0 0 -5.92e6 0 -4.44e6 " + z(6),
            "0 -1.33e9 0 0 2.67e9 0 0 -1.33e9 0 " + z(6),
            "-4.44e6 0 2.22e6 0 0 8.89e6 4.44e6 0 2.22e6 " + z(6),
            "0 0 0 -5.92e6 0 4.44e6 2.01e9 0 4.44e6 -2.00e9 " + z(5),
            "0 0 0 0 -1.33e9 0 0 1.35e9 1.00e7 0 -2.00e7 1.00e7 0 0 0",
            "0 0 0 -4.44e6 0 2.22e6 4.44e6 1.00e7 1.11e7 0 -1.00e7 3.33e6 0 0 0",
            z(6) + " -2.00e9 0 0 4.00e9 0 0 -2.00e9 0 0",
            z(7) + " -2.00e7 -1.00e7 0 4.00e7 0 0 -2.00e7 1.00e7",
            z(7) + " 1.00e7 3.33e6 0 0 1.33e7 0 -1.00e7 3.33e6",
            z(9) + " -2.00e9 0 0 2.00e9 0 0",
            z(10) + " -2.00e7 -1.00e7 0 2.00e7 -1.00e7",
            z(10) + " 1.00e7 3.33e6 0 -1.00e7 6.66e6"]
    appM = ["43.791 0 -9.264 15.159 0 5.474 " + z(9),
            "0 39.300 0 0 19.650 0 " + z(9),
            "-9.264 0 2.526 -5.474 0 -1.895 " + z(9),
            "15.159 0 -5.474 87.583 0 0 15.159 0 5.474 " + z(6),
            "0 19.650 0 0 78.600 0 0 19.650 0 " + z(6),
            "5.474 0 -1.895 0 0 5.053 -5.474 0 -1.895 " + z(6),
            "0 0 0 15.159 0 -5.474 69.991 0 9.264 13.100 " + z(5),
            "0 0 0 0 19.650 0 0 68.494 4.117 0 10.106 -2.433 0 0 0",
            "0 0 0 5.474 0 -1.895 9.264 4.117 3.275 0 2.433 -0.561 0 0 0",
            z(6) + " 13.100 0 0 52.400 0 0 13.100 0 0",
            z(7) + " 10.106 2.433 0 58.389 0 0 10.106 -2.433",
            z(7) + " -2.433 -0.561 0 0 1.497 0 2.433 -0.561",
            z(9) + " 13.100 0 0 26.200 0 0",
            z(10) + " 10.106 2.433 0 29.194 -4.117",
            z(10) + " -2.433 -0.561 0 -4.117 0.749"]
    check_matrix("[K] full (appendix, p. 248)", K, appK)
    check_matrix("[M] full (appendix, p. 248)", M, appM)
    print("    free dofs D" + ", D".join(str(i + 1) for i in fr["free"]), " (the listing's fv = [3:13 15])")

    print("  Eigenvalues (5.104), lambda = omega^2 (1/s^2):")
    for j, t in enumerate(["4.32e2", "4.90e4", "2.03e5", "7.70e5", "2.69e6"]):
        check(f"lambda{j + 1}", fr["lam"][j], t, "", "{:14.2f}")
    print("    eig(inv([M])[K]) gives", vec(solve_eigen_inv(fr["Kr"], fr["Mr"])[:5], "{:.2f}"), "(the same)")
    print("  Natural frequencies (5.105), omega (rad/s):")
    for j, t in enumerate(["20.78", "221.46", "450.90", "877.70", "1638.95"]):
        check(f"omega{j + 1}", fr["omega"][j], t, "rad/s", "{:12.4f}")
    print("  (5.106), f = omega/(2 pi) (Hz):")
    for j, t in enumerate(["3.31", "35.25", "71.76", "139.69", "260.85"]):
        check(f"f{j + 1}", fr["f"][j], t, "Hz", "{:12.4f}")
    print("  Table 5.4, 'FEM' row (f, Hz): the same model with I = 0.1^4/12 = 8.3333e-6 m4")
    for j, t in enumerate(["3.31", "35.25", "71.78", "139.72", "260.90"]):
        check(f"FEM f{j + 1}", fx["f"][j], t, "Hz", "{:12.4f}")
    print(f"    (with I = 8.33e-6 the Table's last three would be {vec(fr['f'][2:5], '{:.2f}')}, i.e. (5.106); with")
    print(f"     I = 0.1^4/12, (5.106) would read {vec(fx['f'][:5], '{:.2f}')}: the two I's of the text.)")
    print("  Mode shapes (Fig. 5.9), node translations (x, y), each mode scaled so its largest translation is 1:")
    for j in range(4):
        Dm = fr["D"][:, j] / np.max(np.abs(fr["D"][[k for k in range(15) if k % 3 != 2], j]))
        Dm = np.round(Dm, 3) + 0.0
        cells = "  ".join(f"n{n + 1}({Dm[3 * n]:+.3f},{Dm[3 * n + 1]:+.3f})" for n in range(5))
        print(f"    mode {j + 1} ({fr['f'][j]:7.2f} Hz): {cells}")
    print("    mode 1: the frame sways sideways on its pin and roller (nodes 3-5 move together in x), as Fig. 5.9;")
    print("    mode 2: the column bends with node 2 out and node 3 back, the beam follows; mode 3: mostly the beam")
    print("    (node 4 moves most), the column a little; mode 4: column and beam together in a higher wave. Signs are")
    print("    arbitrary (Fig. 5.9 draws mode 3 with node 4 down). Fig. 5.9 joins the nodes with straight lines; the")
    print("    plot below draws the Hermite shape inside each element and the 32-element mode for comparison - the")
    print("    four-element mode 4 (139.7 Hz) is far from the converged one (123.5 Hz).")

    print("\n  Mesh study of Worked Example 5.3 (each member cut into more elements, I = 0.1^4/12) against Cook et al.:")
    print("    elements   f1        f2        f3        f4        f5   (Hz)")
    frame_study = {}
    for ns in (1, 2, 4, 8, 16, 25):
        r = frame_vibration(**we53_model(0.1 ** 4 / 12), nsub=ns)
        frame_study[4 * ns] = r["f"][:5]
        print(f"    {4 * ns:5d}    " + "  ".join(f"{v:8.3f}" for v in r["f"][:5]))
    print("    Cook   " + "  ".join(f"{v:>8s}" for v in ("3.32", "35.08", "70.78", "122.7", "226")) + "   (Table 5.4)")
    print("    The text's four elements are converged for modes 1-2 only; refined, modes 4 and 5 drop by 12-13 %")
    print("    to 123.5 and 228.4 Hz, within about 1 % of Cook's 122.7 and 226; Table 5.4's 139.72 and 260.90 are")
    print("    12-15 % above Cook because four elements are too few, not because the formulation differs.")

    # ---- 6. a closed-form check of the frame element ---------------------------
    print("\nCheck of the frame element: a cantilever inclined at 30 deg, 8 beam-column elements, must give exactly the")
    print("bar's axial and the beam's bending frequencies (the two parts of [k'] and [m'] do not couple, at any angle):")
    Lc, cc, ss = 4.0, math.cos(math.radians(30)), math.sin(math.radians(30))
    nodes_i = [(0.0, 0.0), (Lc * cc, Lc * ss)]
    fi = frame_vibration(nodes_i, [(1, 2)], E, A, I, rho, fixed=[1, 2, 3], nsub=8)
    merged = np.sort(np.concatenate([bar_vibration(8, EA, rhoA, Lc)["omega"], beam_vibration(8, EI, rhoA, Lc)["omega"]]))
    print(f"  frame  omega(1..5) = {vec(fi['omega'][:5], '{:.4f}')}")
    print(f"  bar + beam         = {vec(merged[:5], '{:.4f}')};  max relative difference over all {len(merged)}:"
          f" {np.max(np.abs(fi['omega'] / merged - 1)):.1e}")

    # ---- 7. exercises ------------------------------------------------------------
    print("\nExercise 5.2(iii): fixed-fixed beam of two unit elements (Fig. 5.10), the printed k and m (no factors)")
    kx = k_beam(1.0, 1.0); mx = m_beam(420.0, 1.0)
    print("  free dofs: w and theta at B (D3, D4);  [K] =", (kx[2:, 2:] + kx[:2, :2]).tolist(), " [M] =", (mx[2:, 2:] + mx[:2, :2]).tolist())
    ex2 = solve_eigen((kx[2:, 2:] + kx[:2, :2]), (mx[2:, 2:] + mx[:2, :2]))[0]
    print(f"  lambda = {vec(ex2, '{:.6f}')} (24/312 and 8/8), omega = {vec(np.sqrt(ex2), '{:.5f}')}")
    print(f"  with the factors back (k = EI/L^3 [...], m = rho A L/420 [...], Le = 1): omega = sqrt(420 lambda) sqrt(EI/rho A Le^4) ="
          f" {vec(np.sqrt(420 * ex2), '{:.4f}')}")
    print(f"  exact fixed-fixed beam of length 2 Le: omega = {vec(exact_beam(('fixed', 'fixed'), 1.0, 1.0, 2.0, 2), '{:.4f}')}"
          " sqrt(EI/rho A Le^4) (4.730^2/4 and 7.853^2/4): two elements carry only")
    print("  two modes: the symmetric mode 1 (w(B) only, +1.6 %) and the antisymmetric mode 2 (theta(B) only, w(B) = 0,")
    print("  +33 %: one cubic per half-span is a poor guess for it).")
    print("  (In k of Exercise 5.2, entry (2,4) = 4 is a misprint for 2: k must be symmetric, (4,2) = 2.)")

    print("\nExercise 5.3: column AB and beam BC fixed at A and C (Fig. 5.11), the printed k1, m1 (global) and k2, m2")
    ka = to_global(k_frame_local(1.0, 60.0, 45.0, 2.0), T_matrix(90.0)); ma = to_global(m_frame_local(126.0, 2.0), T_matrix(90.0))
    kb = k_frame_local(1.0, 60.0, 45.0, 6.0); mb = m_frame_local(126.0, 6.0)
    check_matrix("k1 (Ex. 5.3)", ka, ["67.5 0 -67.5 -67.5 0 -67.5", "0 30.0 0 0 -30.0 0", "-67.5 0 90.0 67.5 0 45.0",
                                      "-67.5 0 67.5 67.5 0 67.5", "0 -30.0 0 0 30.0 0", "-67.5 0 45.0 67.5 0 90.0"])
    check_matrix("m1 (Ex. 5.3)", ma, ["93.6 0 -26.4 32.4 0 15.6", "0 84.0 0 0 42.0 0", "-26.4 0 9.6 -15.6 0 -7.2",
                                      "32.4 0 -15.6 93.6 0 26.4", "0 42.0 0 0 84.0 0", "15.6 0 -7.2 26.4 0 9.6"])
    check_matrix("k2 (Ex. 5.3)", kb, ["10.0 0 0 -10.0 0 0", "0 2.5 7.5 0 -2.5 7.5", "0 7.5 30.0 0 -7.5 15.0",
                                      "-10.0 0 0 10.0 0 0", "0 -2.5 -7.5 0 2.5 -7.5", "0 7.5 15.0 0 -7.5 30.0"])
    check_matrix("m2 (Ex. 5.3)", mb, ["252.0 0 0 126.0 0 0", "0 280.8 237.6 0 97.2 -140.4", "0 237.6 259.2 0 140.4 -194.4",
                                      "126.0 0 0 252.0 0 0", "0 97.2 140.4 0 280.8 -237.6", "0 -140.4 -194.4 0 -237.6 259.2"])
    print("  (the printed matrices are those of EI = 45, EA = 60, rho A = 126 with L1 = 2 and L2 = 6 - not the 2.4 m and")
    print("   4.8 m of Fig. 5.11; the exercise is solved with the matrices as printed)")
    KB, MB = ka[3:, 3:] + kb[:3, :3], ma[3:, 3:] + mb[:3, :3]
    print_matrix(KB, 1.0, "  [K] at node B (x, y, theta)", "{:8.2f}")
    print_matrix(MB, 1.0, "  [M] at node B", "{:8.2f}")
    l53 = solve_eigen(KB, MB)[0]
    print(f"  lambda = {vec(l53, '{:.6f}')}, omega = {vec(np.sqrt(l53), '{:.5f}')} (units of the printed matrices);"
          f" fundamental omega = {math.sqrt(l53[0]):.5f}")

    # ---- 8. mesh studies against exact ------------------------------------------
    print("\nMesh study: omega1 of the classical beams (EI, rho A, L of Worked Example 5.1), relative error and its ratio")
    study = {"bar fixed-free (linear)": bar_study}
    for name in ("fixed-free", "pinned-pinned"):
        ends = BEAM_CASES[name]
        ex = exact_beam(ends, EI, rhoA, Lb, 3)
        print(f"  {name}: exact omega1..3 = {vec(ex, '{:.4f}')} rad/s")
        print("    ne   omega1          rel. error   ratio    omega2          rel. error   omega3 rel. error")
        prev, nes, errs = None, [], []
        for ne in (1, 2, 4, 8, 16):
            r = beam_vibration(ne, EI, rhoA, Lb, ends)
            e1 = r["omega"][0] / ex[0] - 1
            e2 = f"{r['omega'][1]:12.4f}    {r['omega'][1] / ex[1] - 1:10.3e}" if len(r["omega"]) > 1 else "           -"
            e3 = f"{r['omega'][2] / ex[2] - 1:10.3e}" if len(r["omega"]) > 2 else "     -"
            print(f"    {ne:2d}   {r['omega'][0]:12.4f}    {e1:10.3e}   {prev / e1 if prev else float('nan'):5.1f}    {e2}   {e3}")
            prev = e1; nes.append(ne); errs.append(e1)
        study[f"beam {name} (Hermite)"] = (nes, errs)
    print("  FEM frequencies with the consistent mass are always above the exact ones (Rayleigh-Ritz), and the")
    print("  error of a Hermite beam falls about 16 times each time the mesh is halved (~h^4), of a linear bar 4 times.")
    r1 = beam_vibration(1, EI, rhoA, Lb, ("fixed", "free"))
    print(f"  one cantilever element: omega1 = {r1['omega'][0] / math.sqrt(EI / (rhoA * Lb ** 4)):.4f} sqrt(EI/rho A L^4)"
          f" against the exact 1.8751^2 = {beta_L(('fixed', 'free'), 1)[0] ** 2:.4f} (+0.5 %).")
    assert abs(b1["omega"][0] - math.sqrt(3) * c / Lb) < 1e-9 * c

    # ---- 9. misprints -------------------------------------------------------------
    print("\nMisprints and inconsistencies found in the text (Secs. 5.3-5.6)")
    print("  Sec. 5.3 (bar)")
    print("  * Sec. 5.3.2 calls [m] of (5.17) 'the equivalent mass matrix of the beam' (of the bar), and Sec. 5.3.3 cites")
    print("    (5.28) before it is written; (5.26) writes {u} for the amplitudes {u^}.")
    print("  Sec. 5.4 (beam)")
    print("  * (5.49), entry (2,4): -13L^2 should be -3L^2 (times rho A L/420). [m] is symmetric and (5.49)'s own")
    print("    (4,2) is -3L^2; rho A int N2 N4 dx = -3L^2 rho A L/420; (5.90) and both listings use -3*L^2, and so do")
    print("    the numbers (5.56)-(5.62). With -13L^2 [m] would not be symmetric.")
    print("  * (5.31), moment equilibrium: the term -V dx (moment of the shear force over dx) is missing. As printed,")
    print("    -M + (M + dM/dx dx) + q dx^2/2 - rho A w_tt dx^2/2 = 0 gives dM/dx = 0 after the dx^2 terms are dropped,")
    print("    not (5.33) dM/dx = V; with -V dx (as in the buckling counterpart (5.65)) it gives (5.33). No number changes.")
    print("  Worked Example 5.1")
    print("  * 'The assembled global mass matrix can be given as' introduces (5.57), which is the stiffness matrix [K].")
    print("  * Table 5.2, exact 2nd mode 128.96: for the data that give the FEM columns (I = 0.2^4/12), the exact value")
    print(f"    is {exw[1]:.2f} rad/s (beta2 L = 4.694091); 128.96 comes from I = 1.333e-4 with beta2 L cut to 4.694. With")
    print("    128.98, the FEM values 130.08, 129.13, 128.99 approach it from above, as they must.")
    print("  * Fig. 5.3 and the listing give I = 1.33e-4 and 1.333e-4; the FEM columns of Table 5.2 need 0.2^4/12 =")
    print("    1.3333e-4 (with 1.333e-4: 130.06, 129.12, 128.98). The other printed numbers agree with either.")
    print("  * rho = 76 'kg/m3' with E in kN/m2: consistent units make it 76 t/m3; 76 is the unit weight of steel in")
    print("    kN/m3 (steel: rho = 7.85 t/m3, which would raise every omega 3.11 times). The numbers use 76.")
    print("  Worked Example 5.3")
    print("  * Fig. 5.8 labels the frame 5 m x 4 m; the matrices (5.95)-(5.98) and the listing (L1 = L2 = 1.5,")
    print("    L3 = L4 = 1.0) belong to a 3 m column and a 2 m beam. rho = 7860 kg/m3 is given only in the listing,")
    print("    whose E = 200e9 is in N/m2 (not 'kN/m'); the example is in N, kg, m.")
    print("  * (5.97), entry (4,4): 200 should be 2000 (x 10^6), as in (5.101).")
    print("  * (5.95), (5.99), (5.103) and the appendix use the listing's I = 8.33e-6 (12EI/L^3 = 5.92e6, 4EI/L = 6.66e6);")
    print("    (5.97), (5.101) print 4EI/L = 6.67e6, which needs I = 0.1^4/12.")
    print("  * Table 5.4's 'FEM' row (71.78, 139.72, 260.90 Hz) is the same four-element model with I = 0.1^4/12, not")
    print("    (5.106) (71.76, 139.69, 260.85). The table is headed '50 beam elements', but four elements give these")
    print("    numbers; refined, the model converges to 3.31, 35.08, 70.97, 123.5, 228.4 Hz, close to Cook's column.")
    print("  * 'similar local mass matrix and local mass matrix' (stiffness and mass); 'thus the frequency, lambda can be")
    print("    obtained by' before (5.105) (omega); the footnote dates Cook et al. 1974 against '(2002)' in the text.")
    print("  Exercises")
    print("  * Ex. 5.2: k(2,4) = 4 should be 2; in kG, (2,4) = 1 and (4,2) = -12 should be -1 (see fe_buckling.py).")
    print("  * Ex. 5.3: the printed matrices belong to L1 = 2 m and L2 = 6 m, not the 2.4 m and 4.8 m of Fig. 5.11.")

    print("\nPrinted numbers this code does not reproduce (all explained above):")
    for s in DIFFERS:
        print("  -", s)

    plot(beams[8], fr, study, frame_vibration(**we53_model(8.33e-6), nsub=8))

    # ---- your problem: edit and run -------------------------------------
    # EI_mine, rhoA_mine, L_mine = 200e6 * 8.0e-5, 7.85 * 0.01, 6.0      # kN m2, t/m, m (rad/s comes out)
    # res = beam_vibration(ne=8, EI=EI_mine, rhoA=rhoA_mine, L=L_mine, ends=("fixed", "pinned"))
    # print(res["omega"][:3], res["f"][:3]); print(exact_beam(("fixed", "pinned"), EI_mine, rhoA_mine, L_mine, 3))
    # fr = frame_vibration(nodes=[(0, 0), (0, 4), (6, 4), (6, 0)], members=[(1, 2), (2, 3), (3, 4)],
    #                      E=200e9, A=0.01, I=8.333e-6, rho=7860, fixed=[1, 2, 3, 10, 11, 12], nsub=4)
    # print(fr["f"][:4])                                                 # a portal frame, fixed feet, Hz
