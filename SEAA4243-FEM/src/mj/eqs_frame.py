"""LaTeX sources for Plane Truss and Frame, Part 2: the plane frame (text: Mohd Yassin et al., MSNM 2018, §4.3).

Names: f_* notes (Worked Example 4.2 uses the f_we_* items), x2_* / x3_* the new worked examples, d_* slides only.
Every number is computed here by code/fe_frame.py (imported), so an equation never disagrees with the code.
Signs: q across a member is positive along +y' (a downward load on a member with beta = 0 is negative, as the
text's MATLAB q = -5); end actions N tension +, V = dM/dx, M sagging + (fe_frame.end_actions).
Run: python3 eqs_frame.py  (needs `npm ci` in this folder once).
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
import numpy as np
from eqlib import render
import fe_frame as ff


# ---- formatting ---------------------------------------------------------------------------
def g3(v, sig=3):
    """v to `sig` significant figures as the text prints it: 1600, 2.56, 6.40, 21.3, -0.49."""
    if abs(v) < 1e-12:
        return "0"
    if abs(v - round(v)) < 1e-9 and abs(v) >= 1:
        return str(int(round(v)))
    r = float(f"{v:.{sig}g}")                    # round first, so 9.997 -> 10.0 (not 10.00)
    if abs(r - round(r)) < 1e-9 and abs(r) >= 10 ** (sig - 1):
        return str(int(round(r)))
    d = sig - 1 - int(math.floor(math.log10(abs(r))))
    return f"{r:.{max(d, 0)}f}"


def sci(v, sig=3):
    """-5.26\\times10^{-6}"""
    if abs(v) < 1e-30:
        return "0"
    e = int(math.floor(math.log10(abs(v))))
    m = v / 10 ** e
    if abs(round(m, sig - 1)) >= 10:
        e += 1; m = v / 10 ** e
    return f"{m:.{sig - 1}f}\\times10^{{{e}}}"


def f2(v, d=2):
    """fixed decimals with a clean zero: 8.42, -0.49, 0.00"""
    t = f"{v + 0.0:.{d}f}"
    return t[1:] if t.startswith("-") and float(t) == 0 else t


def bm(rows):
    return r"\begin{bmatrix}" + r"\\".join("&".join(r) for r in rows) + r"\end{bmatrix}"


def Bm(col):
    return r"\begin{Bmatrix}" + r"\\".join(col) + r"\end{Bmatrix}"


def mat(M, scale=1.0, sig=3):
    return bm([[g3(x / scale, sig) for x in row] for row in np.atleast_2d(M)])


def k3(v):
    """a stiffness in units of 10^3, the text's way: 1600, 2.56, 6.40, 21.3, 2003, 48.0"""
    v = v / 1e3
    if abs(v) < 1e-9:
        return "0"
    if abs(v) >= 1000:
        return f"{v:.0f}"
    return g3(v)


def kmat(M):
    return bm([[k3(x) for x in row] for row in np.atleast_2d(M)])


def khalves(lhs, M):
    """a 6 x 6 stiffness split into columns 1-3 and 4-6, for two equations that sit side by side on a wide
    screen and stack on a phone (each half stays legible instead of one tiny 6 x 6)"""
    body = lambda c: r"\\".join("&".join(k3(x) for x in row[c]) for row in np.atleast_2d(M))
    left = (r"%s=10^{3}\times\underbrace{\left[\begin{matrix}%s\end{matrix}\;\right.}_{\text{columns 1–3}}" % (lhs, body(slice(0, 3))))
    right = (r"\underbrace{\left.\;\begin{matrix}%s\end{matrix}\right]}_{\text{columns 4–6}}" % body(slice(3, 6)))
    return left, right


# ---- the code's numbers -----------------------------------------------------------------
R = ff.solve_frame(**ff.we42_model(), L=[5.0, 4.0], beta=[90.0, 0.0])      # Worked Example 4.2, the text's data
R1 = ff.solve_frame(**ff.we42_model(I=1e-4))                                 # with the caption's I (Software column)
E, A, I = 200e6, 0.04, 1.333e-4
K = R["K"]; D = R["D"]; B = R["B"]
kl1, kl2 = R["k_loc"]; kg1 = R["k"][0]
d1, d2 = R["d_loc"]; b1, b2 = R["b_loc"]
q2 = R["q_loc"][1]
ea1, ea2 = ff.end_actions(R, 1), ff.end_actions(R, 2)
xm2, Mm2, _, _ = ff.moment_extremes(R, 2)
fr = [d - 1 for d in R["free"]]
FEQ = ff.equilibrium(R)
assert max(abs(FEQ)) < 1e-9


def coef(E_, A_, I_, L_):
    return [E_ * A_ / L_, 12 * E_ * I_ / L_ ** 3, 6 * E_ * I_ / L_ ** 2, 4 * E_ * I_ / L_, 2 * E_ * I_ / L_]


C1, C2 = coef(E, A, I, 5.0), coef(E, A, I, 4.0)

# the general node-1 block of [k] = [T]^T[k'][T] (checked against the code for an arbitrary member)
_c, _s = math.cos(math.radians(37.0)), math.sin(math.radians(37.0))
_a, _b, _d, _e, _ = coef(E, 0.01, 2e-4, 4.5)
_kg = ff.k_global(ff.k_local(E, 0.01, 2e-4, 4.5), ff.T_matrix(_c, _s))
assert np.allclose(_kg[:3, :3], [[_a * _c ** 2 + _b * _s ** 2, (_a - _b) * _c * _s, -_d * _s],
                                 [(_a - _b) * _c * _s, _a * _s ** 2 + _b * _c ** 2, _d * _c], [-_d * _s, _d * _c, _e]])
assert np.allclose(_kg[:3, 3:], [[-_a * _c ** 2 - _b * _s ** 2, -(_a - _b) * _c * _s, -_d * _s],
                                 [-(_a - _b) * _c * _s, -_a * _s ** 2 - _b * _c ** 2, _d * _c], [_d * _s, -_d * _c, 2 * E * 2e-4 / 4.5]])

# the classical checks (as in fe_frame's __main__): propped cantilever, pinned and fixed-base portals
Lb, qq = 4.0, 5.0
PROP = {"nodes": [(0.0, 0.0), (Lb, 0.0)], "members": [(1, 2)], "E": E, "A": 0.04, "I": I,
        "fixed": [1, 2, 3, 5], "loads": {}, "member_loads": {1: [("uniform", -qq)]}}
RP = ff.solve_frame(**PROP); PC = ff.propped_cantilever_exact(qq, Lb, E * I, 0.0)
xmp, Mmp, _, _ = ff.moment_extremes(RP, 1)
H, hh, span = 10.0, 5.0, 4.0
Ic, Ib = 1.333e-4, 2 * 1.333e-4
PORT = {"nodes": [(0.0, 0.0), (0.0, hh), (span, hh), (span, 0.0)], "members": [(1, 2), (2, 3), (4, 3)],
        "E": E, "A": 0.04 * 1e4, "I": [Ic, Ib, Ic], "loads": {4: H}, "member_loads": {}}
PF = ff.portal_fixed_exact(H, hh, span, E, Ic, Ib); PP = ff.portal_pinned_exact(H, hh, span, E, Ic, Ib)
RF = ff.solve_frame(**PORT, fixed=[1, 2, 3, 10, 11, 12])
RFa = ff.solve_frame(**dict(PORT, A=0.04), fixed=[1, 2, 3, 10, 11, 12])
RPP = ff.solve_frame(**PORT, fixed=[1, 2, 10, 11])
RPa = ff.solve_frame(**dict(PORT, A=0.04), fixed=[1, 2, 10, 11])
assert abs(ff.end_actions(RF, 1)["M1"] + PF["Mbase"]) < 1e-4 and abs(RF["D"][3] - PF["sway"]) < 1e-8

# Example 2: an L-frame fixed at both far ends, one free joint
X2 = ff.solve_frame([(0.0, 0.0), (0.0, 4.0), (6.0, 4.0)], [(1, 2), (2, 3)], E=200e6, A=0.01, I=2e-4,
                    fixed=[1, 2, 3, 7, 8, 9], loads={4: 15.0}, member_loads={2: [("uniform", -12.0)]})
X2c1, X2c2 = coef(200e6, 0.01, 2e-4, 4.0), coef(200e6, 0.01, 2e-4, 6.0)
x2xm, x2Mm, _, _ = ff.moment_extremes(X2, 2)
X2F = ff.equilibrium(X2); assert max(abs(X2F)) < 1e-9
# Example 3: an inclined member, fixed at the foot, pinned at the top, 6 kN/m vertical per metre of member
X3 = ff.solve_frame([(0.0, 0.0), (4.0, 3.0)], [(1, 2)], E=200e6, A=0.01, I=1e-4, fixed=[1, 2, 3, 4, 5],
                    loads={}, member_loads={1: [("global", 0.0, -6.0)]})
x3ll = X3["loads_loc"][0][0]           # ("uniform", q across, qx along)
x3xm, x3Mm, _, _ = ff.moment_extremes(X3, 1)
x3pc = ff.propped_cantilever_exact(-x3ll[1], 5.0, 200e6 * 1e-4, 0.0)
assert abs(x3Mm - x3pc["Mmax"]) < 1e-9 and abs(ff.end_actions(X3, 1)["M1"] - x3pc["MA"]) < 1e-9

M2x = lambda x: float(ff.member_actions(R, 2, [x])[2][0])

# mesh study (as fe_frame's __main__): WE 4.2 refined keeps its nodal values; the propped cantilever's EI d^2v_h/dx^2
for _n in (2, 4, 8):
    _rr = ff.solve_frame(**ff.refine(ff.we42_model(), _n))
    assert np.allclose(_rr["D"][:9], ff.solve_frame(**ff.we42_model())["D"], rtol=1e-9, atol=1e-15) and abs(_rr["B"][9] - B[9]) < 1e-9
MESH_ERR = []
for _ne in (1, 2, 4, 8):
    _rr = ff.solve_frame(**ff.refine(PROP, _ne)); _Le = Lb / _ne; _err = 0.0
    for _e in range(_ne):
        _xx = np.linspace(0, _Le, 41)
        _err = max(_err, np.abs(ff.member_displacement(_rr, _e + 1, _xx, exact=False)[2] - ff.propped_cantilever_exact(qq, Lb, E * I, _e * _Le + _xx)["M"]).max())
    MESH_ERR.append(_err)

EQS = [
 # ---------------- n1: frames and the beam-column element ---------------------------------------
 ("f_dofvec", r"\{d'\}=\begin{Bmatrix}d'_1\\d'_2\\d'_3\\d'_4\\d'_5\\d'_6\end{Bmatrix}\begin{array}{l}\leftarrow\ \text{node 1, along }x'\ \text{(bar)}\\ \leftarrow\ \text{node 1, across, along }y'\ \text{(beam)}\\ \leftarrow\ \text{node 1, rotation (beam)}\\ \leftarrow\ \text{node 2, along }x'\ \text{(bar)}\\ \leftarrow\ \text{node 2, across, along }y'\ \text{(beam)}\\ \leftarrow\ \text{node 2, rotation (beam)}\end{array}"),
 ("f_parts", r"\begin{gathered}{[k']}_{\text{bar}}=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\ \ (2.41\text{a})\\[8pt] [k']_{\text{beam}}=\frac{EI}{L^3}\begin{bmatrix}12&6L&-12&6L\\6L&4L^2&-6L&2L^2\\-12&-6L&12&-6L\\6L&2L^2&-6L&4L^2\end{bmatrix}\ \ (3.43)\end{gathered}"),
 ("f_gdofs", r"\begin{gathered}\text{node } i:\ \ D_{3i-2}\ (x),\ \ D_{3i-1}\ (y),\ \ D_{3i}\ (\theta)\\ n\ \text{nodes}:\ 3n\ \text{dofs},\ \ [K]\ \text{is}\ 3n\times3n\end{gathered}"),
 ("f_edofs", r"\begin{gathered}\text{element } i\to j:\quad \{d_1,\ d_2,\ d_3,\ d_4,\ d_5,\ d_6\}\\ \big\downarrow\\ \{D_{3i-2},\ D_{3i-1},\ D_{3i},\ D_{3j-2},\ D_{3j-1},\ D_{3j}\}\end{gathered}"),

 # ---------------- n2: [k'] and the member loads -------------------------------------------------
 ("f_kloc", r"[k']=\begin{bmatrix}\dfrac{EA}{L}&0&0&-\dfrac{EA}{L}&0&0\\[8pt]0&\dfrac{12EI}{L^3}&\dfrac{6EI}{L^2}&0&-\dfrac{12EI}{L^3}&\dfrac{6EI}{L^2}\\[8pt]0&\dfrac{6EI}{L^2}&\dfrac{4EI}{L}&0&-\dfrac{6EI}{L^2}&\dfrac{2EI}{L}\\[8pt]-\dfrac{EA}{L}&0&0&\dfrac{EA}{L}&0&0\\[8pt]0&-\dfrac{12EI}{L^3}&-\dfrac{6EI}{L^2}&0&\dfrac{12EI}{L^3}&-\dfrac{6EI}{L^2}\\[8pt]0&\dfrac{6EI}{L^2}&\dfrac{2EI}{L}&0&-\dfrac{6EI}{L^2}&\dfrac{4EI}{L}\end{bmatrix}"),
 ("f_kmap", r"\begin{aligned}&\text{rows and columns } 1,\,4\ \leftarrow\ \text{bar (2.41a)}\\ &\text{rows and columns } 2,\,3,\,5,\,6\ \leftarrow\ \text{beam (3.43)}\\ &\text{bar–beam entries } k'_{12},\,k'_{13},\,k'_{15},\dots\ =0\end{aligned}"),
 ("f_rloc", r"[k']\{d'\}=\{r'\},\qquad \{r'\}=\{q'\}+\{b'\}"),
 ("f_quni", r"\{q'\}=\Big\{\frac{q_xL}{2},\ \ \frac{qL}{2},\ \ \frac{qL^2}{12},\ \ \frac{q_xL}{2},\ \ \frac{qL}{2},\ \ -\frac{qL^2}{12}\Big\}^T"),
 ("f_qpt", r"\{q'\}=\begin{Bmatrix}P_x\,b/L\\[2pt] P\,b^2(3a+b)/L^3\\[2pt] P\,a\,b^2/L^2\\[2pt] P_x\,a/L\\[2pt] P\,a^2(a+3b)/L^3\\[2pt] -P\,a^2b/L^2\end{Bmatrix},\qquad b=L-a"),
 ("f_we_coef", r"\begin{array}{l|ccccc} (\times10^{3}) & EA/L & 12EI/L^3 & 6EI/L^2 & 4EI/L & 2EI/L\\ \hline \text{el. 1, } L=5 & %s & %s & %s & %s & %s\\ \text{el. 2, } L=4 & %s & %s & %s & %s & %s\end{array}"
  % tuple(k3(v) for v in C1 + C2)),
 ("f_we_k1", r"[k']^1=%s\times10^{3}" % kmat(kl1)),
 ("f_we_k2", r"[k']^2=%s\times10^{3}" % kmat(kl2)),
 ("f_we_k1L", khalves("[k']^1", kl1)[0]), ("f_we_k1R", khalves("[k']^1", kl1)[1]),
 ("f_we_k2L", khalves("[k']^2", kl2)[0]), ("f_we_k2R", khalves("[k']^2", kl2)[1]),
 ("f_we_r", r"\{r'\}^1=\begin{Bmatrix}0+b'^1_1\\0+b'^1_2\\0+0\\0+0\\0+0\\0+0\end{Bmatrix}\ (4.53),\qquad \{r'\}^2=\begin{Bmatrix}0+0\\%s+0\\%s+0\\0+b'^2_4\\%s+b'^2_5\\%s+b'^2_6\end{Bmatrix}\ (4.55)"
  % (g3(q2[1]), g3(q2[2]), g3(q2[4]), g3(q2[5]))),
 ("f_we_q", r"q=-5\ \mathrm{kN\,m^{-1}}:\qquad \frac{qL}{2}=%s\ \mathrm{kN},\qquad \frac{qL^2}{12}=%s\ \mathrm{kN\,m}" % (g3(q2[1]), g3(q2[2]))),

 # ---------------- n3: the transformation -------------------------------------------------------
 ("f_proj", r"\begin{aligned}d'_1&=d_1\cos\beta+d_2\sin\beta, & d'_4&=d_4\cos\beta+d_5\sin\beta\\ d'_2&=-d_1\sin\beta+d_2\cos\beta, & d'_5&=-d_4\sin\beta+d_5\cos\beta\\ d'_3&=d_3, & d'_6&=d_6\end{aligned}"),
 ("f_T", r"[T]=\begin{bmatrix}\cos\beta&\sin\beta&0&0&0&0\\-\sin\beta&\cos\beta&0&0&0&0\\0&0&1&0&0&0\\0&0&0&\cos\beta&\sin\beta&0\\0&0&0&-\sin\beta&\cos\beta&0\\0&0&0&0&0&1\end{bmatrix}"),
 ("f_trans", r"\{d'\}=[T]\{d\},\qquad \{r\}=[T]^T\{r'\},\qquad [k]=[T]^T[k'][T]"),
 ("f_derive", r"\begin{aligned}{[k']\{d'\}}&=\{r'\}&&\text{local, (4.43)–(4.44)}\\[2pt]{[k'][T]\{d\}}&=\{r'\}&&\text{put in (4.45)}\\[2pt]{[T]^T[k'][T]\{d\}}&=[T]^T\{r'\}=\{r\}&&\text{multiply by }[T]^T\text{, (4.46)}\end{aligned}"),
 ("f_kblock", r"\begin{aligned}k_{11}&=\frac{EA}{L}c^2+\frac{12EI}{L^3}s^2, & k_{12}&=\Big(\frac{EA}{L}-\frac{12EI}{L^3}\Big)cs\\[4pt] k_{22}&=\frac{EA}{L}s^2+\frac{12EI}{L^3}c^2, & k_{13}&=-\frac{6EI}{L^2}\,s\\[4pt] k_{33}&=\frac{4EI}{L}, & k_{23}&=\frac{6EI}{L^2}\,c\end{aligned}"),
 ("f_T90", r"\begin{gathered}\beta=90^\circ,\ c=0,\ s=1\\[4pt] \text{each node:}\ \ \begin{bmatrix}0&1&0\\-1&0&0\\0&0&1\end{bmatrix}\\[4pt] d'_1=d_2,\qquad d'_2=-d_1,\qquad d'_3=d_3\end{gathered}"),
 ("f_we_kg1", r"[k]^1=%s\times10^{3}" % kmat(kg1)),
 ("f_we_kg1L", khalves("[k]^1", kg1)[0]), ("f_we_kg1R", khalves("[k]^1", kg1)[1]),
 ("f_r57", r"\{r\}^1=[T]^T\{r'\}^1=\begin{Bmatrix}c\,b'^1_1-s\,b'^1_2\\s\,b'^1_1+c\,b'^1_2\\0\\0\\0\\0\end{Bmatrix}=\begin{Bmatrix}-b'^1_2\\b'^1_1\\0\\0\\0\\0\end{Bmatrix}=\begin{Bmatrix}B_1\\B_2\\0\\0\\0\\0\end{Bmatrix}"),
 ("f_gload", r"\begin{gathered}\text{load per metre of member } (w_x,\ w_y)\ \text{in global axes:}\\[2pt] q=-s\,w_x+c\,w_y\ \ (\text{across}),\qquad q_x=c\,w_x+s\,w_y\ \ (\text{along})\end{gathered}"),
 ("f_gload_r", r"\begin{gathered}\{q\}=[T]^T\{q'\}:\\[2pt] q_1=q_4=\frac{w_xL}{2},\qquad q_2=q_5=\frac{w_yL}{2},\qquad q_3=-q_6=\frac{qL^2}{12}\end{gathered}"),

 # ---------------- n4: assembly, supports, solution, reactions ------------------------------------
 ("f_we_map", r"\begin{aligned}\text{element 1 } (1\to2):&\quad \{d\}^1\to\{1,\,2,\,3,\,4,\,5,\,6\}\\ \text{element 2 } (2\to3):&\quad \{d\}^2\to\{4,\,5,\,6,\,7,\,8,\,9\}\end{aligned}"),
 ("f_we_K", r"[K]=%s\times10^{3}" % kmat(K)),
 ("f_K44", r"\begin{aligned}K_{44}&=k^1_{44}+k^2_{11}=%s+%s=%s\\ K_{55}&=k^1_{55}+k^2_{22}=%s+%s=%s\\ K_{66}&=k^1_{66}+k^2_{33}=%s+%s=%s\\ K_{56}&=k^1_{56}+k^2_{23}=0+%s=%s\qquad(\times10^{3})\end{aligned}"
  % (k3(kg1[3, 3]), k3(kl2[0, 0]), k3(K[3, 3]), k3(kg1[4, 4]), k3(kl2[1, 1]), k3(K[4, 4]), k3(kg1[5, 5]), k3(kl2[2, 2]), k3(K[5, 5]), k3(kl2[1, 2]), k3(K[4, 5]))),
 ("f_we_R", r"\{R\}=\begin{Bmatrix}0+B_1\\0+B_2\\0+0\\10+0\\%s+0\\%s+0\\0+B_7\\%s+B_8\\%s+B_9\end{Bmatrix}\begin{matrix}\\ \\ \\ \leftarrow\ \text{joint load}\\ \leftarrow\ [T]^T\{q'\}^2\\ \leftarrow\ [T]^T\{q'\}^2\\ \\ \leftarrow\ [T]^T\{q'\}^2\\ \leftarrow\ [T]^T\{q'\}^2\end{matrix}"
  % (g3(R["R"][4]), g3(R["R"][5]), g3(R["R"][7]), g3(R["R"][8]))),
 ("f_supp", r"\begin{aligned}&\text{pin at node } i: && D_{3i-2}=D_{3i-1}=0,\ \ D_{3i}\ \text{free}\\&\text{fixed support at node } i: && D_{3i-2}=D_{3i-1}=D_{3i}=0\\&\text{roller on a level surface}: && D_{3i-1}=0\end{aligned}"),
 ("f_we_red", r"%s\times10^{3}\begin{Bmatrix}D_3\\D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}0\\10\\-10\\%s\end{Bmatrix}" % (kmat(K[np.ix_(fr, fr)]), g3(R["R"][5]))),
 ("f_we_D", r"\begin{aligned}D_3&=%s\ \mathrm{rad}, & D_4&=%s\ \mathrm{m}\\ D_5&=%s\ \mathrm{m}, & D_6&=%s\ \mathrm{rad}\end{aligned}"
  % (sci(D[2]), sci(D[3]), sci(D[4]), sci(D[5]))),
 ("f_we_B", r"\begin{aligned}&\{B\}=[K]\{D\}-\{R\}\quad\text{(rows 1, 2, 7, 8, 9)}\\ &B_1=%s,\quad B_2=%s\ \mathrm{kN}\\ &B_7=%s,\quad B_8=%s\ \mathrm{kN},\quad B_9=%s\ \mathrm{kN\,m}\end{aligned}"
  % (f2(B[1]), f2(B[2]), f2(B[7]), f2(B[8]), f2(B[9]))),
 ("f_we_B1", r"\begin{aligned}B_1&=K_{13}D_3+K_{14}D_4+K_{16}D_6-R_1\qquad(R_1=0)\\&=(%s)(%s)+(%s)(%s)\\&\quad+(%s)(%s)=%s\ \mathrm{kN}\end{aligned}"
  % (g3(K[0, 2], 4), sci(D[2], 4), g3(K[0, 3], 4), sci(D[3], 4), g3(K[0, 5], 4), sci(D[5], 4), f2(B[1]))),
 ("f_we_eq", r"\begin{aligned}\Sigma F_x:&\ \ B_1+B_7+10=%s-%s+10=0\\ \Sigma F_y:&\ \ B_2+B_8-5(4)=%s+%s-20=0\\ \Sigma M_{\text{node 1}}:&\ \ B_9+4B_8-5B_7-10(5)-20(2)\\ &\ \ =%s+%s+%s-50-40=0\end{aligned}"
  % (f2(B[1]), f2(-B[7]), f2(B[2]), f2(B[8]), f2(B[9]), f2(4 * B[8]), f2(-5 * B[7]))),

 # ---------------- n5: back to the members ---------------------------------------------------------
 ("f_back", r"\begin{aligned}&\{d\}^e\ \text{picked from}\ \{D\} &&(4.67),\ (4.68)\\ &\{d'\}^e=[T]^e\{d\}^e &&(4.45)\\ &\{b'\}^e=[k']^e\{d'\}^e-\{q'\}^e &&(4.8),\ \{r'\}=\{q'\}+\{b'\}\end{aligned}"),
 ("f_we_d1", r"\{d'\}^1=[T]^1\{d\}^1=\begin{Bmatrix}D_2\\-D_1\\D_3\\D_5\\-D_4\\D_6\end{Bmatrix}=\begin{Bmatrix}0\\0\\%s\\%s\\%s\\%s\end{Bmatrix}"
  % (sci(d1[2]), sci(d1[3]), sci(d1[4]), sci(d1[5]))),
 ("f_we_b1", r"\{b'\}^1=[k']^1\{d'\}^1-\{0\}=\begin{Bmatrix}%s\\%s\\%s\\%s\\%s\\%s\end{Bmatrix}\begin{matrix}\mathrm{kN}\\ \mathrm{kN}\\ \mathrm{kN\,m}\\ \mathrm{kN}\\ \mathrm{kN}\\ \mathrm{kN\,m}\end{matrix}" % tuple(f2(v) for v in b1)),
 ("f_we_d2", r"\{d'\}^2=\{d\}^2=\begin{Bmatrix}D_4\\D_5\\D_6\\0\\0\\0\end{Bmatrix}=\begin{Bmatrix}%s\\%s\\%s\\0\\0\\0\end{Bmatrix}" % (sci(d2[0]), sci(d2[1]), sci(d2[2]))),
 ("f_we_b2", r"\{b'\}^2=[k']^2\{d'\}^2-\{q'\}^2=\begin{Bmatrix}%s\\%s\\%s\\%s\\%s\\%s\end{Bmatrix}\begin{matrix}\mathrm{kN}\\ \mathrm{kN}\\ \mathrm{kN\,m}\\ \mathrm{kN}\\ \mathrm{kN}\\ \mathrm{kN\,m}\end{matrix}" % tuple(f2(v) for v in b2)),
 ("f_we_b2row", r"\begin{aligned}b'^2_2&=k'^2_{22}d'_2+k'^2_{23}d'_3-q'_2\\&=(%s)(%s)+(%s)(%s)\\&\quad-(%s)=%s\ \mathrm{kN}\end{aligned}"
  % (k3(kl2[1, 1] * 1e3), sci(d2[1]), k3(kl2[1, 2] * 1e3), sci(d2[2]), g3(q2[1]), f2(b2[1]))),
 ("f_endact", r"\begin{aligned}\text{end 1:}&\quad N_1=-b'_1, & V_1&=b'_2, & M_1&=-b'_3\\ \text{end 2:}&\quad N_2=b'_4, & V_2&=-b'_5, & M_2&=b'_6\end{aligned}"),
 ("f_along", r"\begin{gathered}N(x)=-b'_1-q_x\,x,\qquad V(x)=b'_2+q\,x\\[2pt] M(x)=-b'_3+b'_2\,x+\tfrac12\,q\,x^2\end{gathered}"),
 ("f_we_col", r"\begin{gathered}\text{column (el. 1):}\quad N=%s\ \mathrm{kN},\qquad V=%s\ \mathrm{kN}\\[2pt] M(x)=%s\,x:\qquad M(0)=0,\qquad M(5)=%s\ \mathrm{kN\,m}\end{gathered}"
  % (f2(ea1["N1"]), f2(ea1["V1"], 3), f2(ea1["V1"], 3), f2(ea1["M2"]))),
 ("f_we_beam", r"\begin{aligned}\text{beam (el. 2):}\quad &N=%s\ \mathrm{kN},\qquad V(x)=%s-5x\\ &M(x)=%s+%s\,x-2.5\,x^2\\ &V=0\ \text{at}\ x=b'_2/5=%s\ \mathrm{m}:\\ &M_{\max}=%s\ \mathrm{kN\,m};\qquad M(4)=%s\ \mathrm{kN\,m}=B_9\end{aligned}"
  % (f2(ea2["N1"]), f2(b2[1]), f2(-b2[2]), f2(b2[1]), f"{xm2:.3f}", f2(Mm2), f2(ea2["M2"]))),
 ("f_joint", r"\begin{gathered}\text{rigid joint 2:}\quad M^{1}_{2}=b'^1_6=%s,\qquad M^{2}_{1}=-b'^2_3=%s\ \mathrm{kN\,m}\\[2pt] b'^1_6+b'^2_3=0\ \ \text{(no couple applied at the joint)}\end{gathered}" % (f2(b1[5]), f2(-b2[2]))),
 ("f_soft", r"\begin{gathered}I=1\times10^{-4}\ \mathrm{m^4}:\\[2pt] B_1,\ B_2,\ B_7,\ B_8,\ B_9=%s,\ %s,\ %s,\ %s,\ %s\\[2pt] b'^1_6=%s\ \mathrm{kN\,m}\end{gathered}" % tuple(f"{v:.3f}" for v in (R1["B"][1], R1["B"][2], R1["B"][7], R1["B"][8], R1["B"][9], R1["b_loc"][0][5]))),
 ("f_prop", r"\begin{aligned}&q=5\ \mathrm{kN\,m^{-1}},\quad L=4\ \mathrm{m}:\\ &R_A=\tfrac58qL=%s\ \mathrm{kN},\qquad M_A=-\tfrac18qL^2=%s\ \mathrm{kN\,m}\\ &R_B=\tfrac38qL=%s\ \mathrm{kN}\\ &M_{\max}=\tfrac{9}{128}qL^2=%s\ \mathrm{kN\,m}\ \ \text{at}\ x=\tfrac58L=%s\ \mathrm{m}\end{aligned}"
  % (f"{PC['RA']:.3f}", f"{PC['MA']:.3f}", f"{PC['RB']:.3f}", f"{PC['Mmax']:.3f}", f"{PC['xmax']:.1f}")),
 ("f_prop_fe", r"\begin{aligned}&\text{one element, } D_1=D_2=D_3=D_5=0:\\ &\frac{4EI}{L}\,D_6=-\frac{qL^2}{12}\ \Rightarrow\ D_6=%s\ \mathrm{rad}\\ &B_2=%s,\qquad B_3=%s,\qquad B_5=%s\end{aligned}"
  % (sci(RP["D"][5], 4), f"{RP['B'][2]:.3f}", f"{RP['B'][3]:.3f}", f"{RP['B'][5]:.3f}")),
 ("f_portal", r"\begin{aligned}&\rho=\frac{I_b/L_b}{I_c/h}=%s\\ &|M_{\text{base}}|=\frac{Hh}{2}\,\frac{1+3\rho}{1+6\rho}=%s\ \mathrm{kN\,m}\\ &|M_{\text{top}}|=\frac{Hh}{2}\,\frac{3\rho}{1+6\rho}=%s\ \mathrm{kN\,m}\\ &\Delta=\frac{Hh^3\,(2+3\rho)}{12\,EI_c\,(1+6\rho)}=%s\ \mathrm{m}\end{aligned}"
  % (f"{PF['rho']:.1f}", f"{PF['Mbase']:.3f}", f"{PF['Mtop']:.3f}", sci(PF["sway"], 4))),
 ("f_portal_fe", r"\begin{array}{l|ccc} & M_{\text{base}}\ (\mathrm{kN\,m}) & M_{\text{top}}\ (\mathrm{kN\,m}) & \text{sway } D_4\ (\mathrm{m})\\ \hline \text{slope-deflection} & -%s & %s & %s\\ \text{FE, } A\times10^4 & %s,\ %s & %s,\ %s & %s\\ \text{FE, } A=0.04\ \mathrm{m^2} & %s,\ %s & %s,\ %s & %s\end{array}"
  % (f"{PF['Mbase']:.2f}", f"{PF['Mtop']:.2f}", sci(PF["sway"], 4),
     f"{ff.end_actions(RF, 1)['M1']:.2f}", f"{ff.end_actions(RF, 3)['M1']:.2f}", f"{ff.end_actions(RF, 1)['M2']:.2f}", f"{ff.end_actions(RF, 3)['M2']:.2f}", sci(RF["D"][3], 4),
     f"{ff.end_actions(RFa, 1)['M1']:.2f}", f"{ff.end_actions(RFa, 3)['M1']:.2f}", f"{ff.end_actions(RFa, 1)['M2']:.2f}", f"{ff.end_actions(RFa, 3)['M2']:.2f}", sci(RFa["D"][3], 4))),
 ("f_pinned", r"\begin{aligned}&\text{pinned bases:}\quad \Delta=\frac{Hh^2}{12}\Big(\frac{2h}{EI_c}+\frac{L_b}{EI_b}\Big)=%s\ \mathrm{m}\\ &\text{FE } (A\times10^4):\quad D_4=%s\ \mathrm{m}\\ &M_{\text{knee}}=\frac{Hh}{2}=%s\ \mathrm{kN\,m}\ \text{in both}\end{aligned}"
  % (sci(PP["sway"], 4), sci(RPP["D"][3], 4), f"{PP['Mknee']:.0f}")),
 ("f_mesh", r"\begin{aligned}&\text{Worked Example 4.2, 1, 2, 4, 8 elements per member:}\\ &\quad D_3,\ D_4,\ D_6,\ B_9\ \text{unchanged}\\ &\text{propped cantilever, 1, 2, 4, 8 elements:}\\ &\quad \max\bigg|EI\,\frac{d^2v_h}{dx^2}-M\bigg|=%s\ \mathrm{kN\,m}\ \ (\text{ratio } 4)\end{aligned}"
  % r",\ ".join(g3(v) for v in MESH_ERR)),
 ("x2_coef", r"\begin{array}{l|ccccc} (\times10^{3}) & EA/L & 12EI/L^3 & 6EI/L^2 & 4EI/L & 2EI/L\\ \hline \text{el. 1, column, } L=4 & %s & %s & %s & %s & %s\\ \text{el. 2, beam, } L=6 & %s & %s & %s & %s & %s\end{array}"
  % tuple(g3(v / 1e3, 4) for v in X2c1 + X2c2)),
 ("x2_blocks", r"\begin{gathered}{[k]}^1_{\text{node 2}}=\begin{bmatrix}%s&0&%s\\0&%s&0\\%s&0&%s\end{bmatrix}\\[6pt] [k]^2_{\text{node 2}}=\begin{bmatrix}%s&0&0\\0&%s&%s\\0&%s&%s\end{bmatrix}\ \ (\times10^{3})\end{gathered}"
  % tuple(g3(v / 1e3, 4) for v in (X2["k"][0][3, 3], X2["k"][0][3, 5], X2["k"][0][4, 4], X2["k"][0][5, 3], X2["k"][0][5, 5],
                                   X2["k"][1][0, 0], X2["k"][1][1, 1], X2["k"][1][1, 2], X2["k"][1][2, 1], X2["k"][1][2, 2]))),
 ("x2_R", r"\begin{gathered}q=-12:\quad \{q'\}^2=\{0,\ %s,\ %s,\ 0,\ %s,\ %s\}^T\\[2pt] R_4=15,\qquad R_5=%s,\qquad R_6=%s\end{gathered}"
  % (g3(X2["q_loc"][1][1]), g3(X2["q_loc"][1][2]), g3(X2["q_loc"][1][4]), g3(X2["q_loc"][1][5]), g3(X2["R"][4]), g3(X2["R"][5]))),
 ("x2_red", r"%s\times10^{3}\begin{Bmatrix}D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}15\\%s\\%s\end{Bmatrix}"
  % (bm([[g3(v / 1e3, 4) for v in row] for row in X2["K"][3:6, 3:6]]), g3(X2["R"][4]), g3(X2["R"][5]))),
 ("x2_D", r"\begin{aligned}D_4&=%s\ \mathrm{m}, & D_5&=%s\ \mathrm{m}\\ D_6&=%s\ \mathrm{rad}\end{aligned}" % (sci(X2["D"][3]), sci(X2["D"][4]), sci(X2["D"][5]))),
 ("x2_d", r"\begin{aligned}\{d'\}^1&=[T]^1\{d\}^1=\{0,\ 0,\ 0,\ D_5,\ -D_4,\ D_6\}^T\\ \{d'\}^2&=\{d\}^2=\{D_4,\ D_5,\ D_6,\ 0,\ 0,\ 0\}^T\end{aligned}"),
 ("x2_b", r"\begin{gathered}\{b'\}^1=[k']^1\{d'\}^1=\begin{Bmatrix}%s\\%s\\%s\\%s\\%s\\%s\end{Bmatrix}\\[6pt] \{b'\}^2=[k']^2\{d'\}^2-\{q'\}^2=\begin{Bmatrix}%s\\%s\\%s\\%s\\%s\\%s\end{Bmatrix}\end{gathered}"
  % tuple(f2(v) for v in list(X2["b_loc"][0]) + list(X2["b_loc"][1]))),
 ("x2_B", r"\begin{array}{l|ccc} & B_x\ (\mathrm{kN}) & B_y\ (\mathrm{kN}) & B_\theta\ (\mathrm{kN\,m})\\ \hline \text{node 1: } [T]^T\{b'\}^1 & B_1=-b'^1_2=%s & B_2=b'^1_1=%s & B_3=b'^1_3=%s\\ \text{node 3: } \{b'\}^2 & B_7=b'^2_4=%s & B_8=b'^2_5=%s & B_9=b'^2_6=%s\end{array}"
  % (f2(X2["B"][1]), f2(X2["B"][2]), f2(X2["B"][3]), f2(X2["B"][7]), f2(X2["B"][8]), f2(X2["B"][9]))),
 ("x2_eq", r"\Sigma F_x:\ %s-%s+15=0,\qquad \Sigma F_y:\ %s+%s-12(6)=0" % (f2(X2["B"][1]), f2(-X2["B"][7]), f2(X2["B"][2]), f2(X2["B"][8]))),
 ("x2_M", r"\begin{aligned}\text{column:}&\quad M(x)=%s-%s\,x:\quad M(0)=%s,\ \ M(4)=%s\\ \text{beam:}&\quad M(x)=%s+%s\,x-6x^2\\ &\quad M_{\max}=%s\ \text{at}\ x=%s\ \mathrm{m},\quad M(6)=%s\ \ (\mathrm{kN\,m})\end{aligned}"
  % (f2(-X2["b_loc"][0][2]), f2(-X2["b_loc"][0][1]), f2(-X2["b_loc"][0][2]), f2(X2["b_loc"][0][5]), f2(-X2["b_loc"][1][2]), f2(X2["b_loc"][1][1]),
     f2(x2Mm), f"{x2xm:.3f}", f2(X2["b_loc"][1][5]))),

 # ---------------- Example 3: an inclined member, propped ----------------------------------------------
 ("x3_geo", r"\begin{gathered}L=\sqrt{4^2+3^2}=5\ \mathrm{m},\qquad c=%s,\qquad s=%s\\[2pt] EI=20\,000\ \mathrm{kN\,m^2},\qquad EA/L=4\times10^{5}\ \mathrm{kN\,m^{-1}}\end{gathered}"
  % (g3(X3["c"][0], 1), g3(X3["s"][0], 1))),
 ("x3_load", r"\begin{aligned}&w_x=0,\quad w_y=-6\ \mathrm{kN\,m^{-1}}:\\ &q=-s\,w_x+c\,w_y=%s\ \mathrm{kN\,m^{-1}}\ \ (\text{across})\\ &q_x=c\,w_x+s\,w_y=%s\ \mathrm{kN\,m^{-1}}\ \ (\text{along})\end{aligned}"
  % (g3(x3ll[1]), g3(x3ll[2]))),
 ("x3_q", r"\begin{gathered}\{q'\}=\{%s,\ %s,\ %s,\ %s,\ %s,\ %s\}^T\\[2pt] \{q\}=[T]^T\{q'\}=\{%s,\ %s,\ %s,\ %s,\ %s,\ %s\}^T\end{gathered}"
  % tuple(g3(v) if abs(v) > 1e-9 else "0" for v in list(X3["q_loc"][0]) + list(X3["q_glob"][0]))),
 ("x3_solve", r"\begin{gathered}D_1=\dots=D_5=0:\qquad k_{66}\,D_6=R_6\\[2pt] \frac{4EI}{L}\,D_6=%s\times10^{3}\,D_6=%s\quad\Rightarrow\quad D_6=%s\ \mathrm{rad}\end{gathered}"
  % (g3(X3["k"][0][5, 5] / 1e3), g3(X3["R"][5]), sci(X3["D"][5]))),
 ("x3_b", r"\begin{gathered}\{d'\}=[T]\{d\}=\{0,\ 0,\ 0,\ 0,\ 0,\ D_6\}^T\\[2pt] \{b'\}=[k']\{d'\}-\{q'\}=\{%s,\ %s,\ %s,\ %s,\ %s,\ %s\}^T\end{gathered}"
  % tuple(g3(v) if abs(v) > 1e-9 else "0" for v in X3["b_loc"][0])),
 ("x3_B", r"\begin{aligned}B_1&=c\,b'_1-s\,b'_2=%s, & B_2&=s\,b'_1+c\,b'_2=%s\\ B_4&=c\,b'_4-s\,b'_5=%s, & B_5&=s\,b'_4+c\,b'_5=%s\\ B_3&=b'_3=%s\ \mathrm{kN\,m} & &\end{aligned}"
  % (g3(X3["B"][1]), g3(X3["B"][2]), g3(X3["B"][4]), g3(X3["B"][5]), g3(X3["B"][3]))),
 ("x3_M", r"\begin{aligned}&N(x)=%s+%s\,x,\qquad V(x)=%s-%s\,x\\ &M(x)=%s+%s\,x-%s\,x^2\\ &V=0\ \text{at}\ x=%s\ \mathrm{m}=\tfrac58L:\quad M_{\max}=%s\ \mathrm{kN\,m}\end{aligned}"
  % (g3(-X3["b_loc"][0][0]), g3(-x3ll[2]), g3(X3["b_loc"][0][1]), g3(-x3ll[1]), g3(-X3["b_loc"][0][2]), g3(X3["b_loc"][0][1]), g3(-x3ll[1] / 2), f"{x3xm:.3f}", f"{x3Mm:.4f}")),
 ("x3_classic", r"\begin{aligned}&\text{propped cantilever with } |q|=4.8\ \mathrm{kN\,m^{-1}}:\\ &M_A=-\tfrac18|q|L^2=%s,\qquad R_{B}=\tfrac38|q|L=%s\\ &M_{\max}=\tfrac{9}{128}|q|L^2=%s\end{aligned}"
  % (g3(x3pc["MA"]), g3(x3pc["RB"]), f"{x3pc['Mmax']:.4f}")),
 ("d_pipeline", r"\begin{gathered}{[k']},\ \{q'\}\ \to\ [T]\ \to\ [k]=[T]^T[k'][T],\ \{q\}=[T]^T\{q'\}\ \to\ \text{assemble}\\ \to\ \text{strike supports}\ \to\ \{D\}\ \to\ B\ \to\ \{d'\},\ \{b'\}\ \to\ N,\,V,\,M\end{gathered}"),
]


if __name__ == "__main__":
    # the checks that tie the printed numbers to the code (they must hold, or an equation would mislead)
    assert abs(B[1] + B[7] + 10) < 1e-9 and abs(B[2] + B[8] - 20) < 1e-9
    assert abs(B[9] + 4 * B[8] - 5 * B[7] - 50 - 40) < 1e-9
    assert abs(b1[5] + b2[2]) < 1e-12 and abs(xm2 - b2[1] / 5) < 1e-9
    assert abs(M2x(4.0) - B[9]) < 1e-9
    out = pathlib.Path(__file__).parent / "eqs_frame"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
    for n, r in rep.items():
        if r.get("w", 0) > 1300:
            print("  wide:", n, r["w"])
