"""LaTeX sources for Plane Truss and Frame, Part 1: the plane truss (text: Mohd Yassin et al., MSNM 2018, §4.1-§4.2).

Names: t_* notes, x1_* / x2_* the new worked examples (Worked Example 4.1 itself uses the t_we_* items), d_* slides only.
Every number is computed here by code/fe_truss.py (imported), so an equation never disagrees with the code.
Run: python3 eqs_truss.py  (needs `npm ci` in this folder once).
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
import numpy as np
from eqlib import render
import fe_truss as ft


# ---- formatting ---------------------------------------------------------------------------
def g3(v, sig=3):
    """v to `sig` significant figures as the text prints it: 20, 16, 24.9, -6.10, 4.89."""
    if abs(v) < 1e-12:
        return "0"
    if abs(v - round(v)) < 1e-9 and abs(v) >= 1:
        return str(int(round(v)))
    d = sig - 1 - int(math.floor(math.log10(abs(v))))
    return f"{v:.{max(d, 0)}f}"


def sci(v, sig=3):
    """-4.01\\times10^{-6}"""
    if abs(v) < 1e-30:
        return "0"
    e = int(math.floor(math.log10(abs(v))))
    m = v / 10 ** e
    if abs(round(m, sig - 1)) >= 10:
        e += 1; m = v / 10 ** e
    return f"{m:.{sig - 1}f}\\times10^{{{e}}}"


def bm(rows):
    return r"\begin{bmatrix}" + r"\\".join("&".join(r) for r in rows) + r"\end{bmatrix}"


def Bm(col):
    return r"\begin{Bmatrix}" + r"\\".join(col) + r"\end{Bmatrix}"


def gs(v, sig=4):
    """like g3 with `sig` figures, trailing zeros dropped: 19.09, 5.76, 10.24, 0.432"""
    t = g3(v, sig)
    return t.rstrip("0").rstrip(".") if "." in t else t


def mat(M, scale=1.0, sig=3):
    f = g3 if sig == 3 else gs
    return bm([[f(x / scale, sig) for x in row] for row in np.atleast_2d(M)])


# ---- the code's numbers -----------------------------------------------------------------
E, A, P = 200e6, 0.04, -10.0
NODES = [(0.0, 0.0), (4.0, 0.0), (0.0, 5.0)]
MEMB = [(1, 2), (2, 3), (1, 3)]
TX = ft.solve_truss(NODES, MEMB, E, A, [1, 2, 5], {4: P}, L=[4.0, 6.4, 5.0], beta=[0.0, 128.7, 90.0])   # the text's data
EX = ft.solve_truss(NODES, MEMB, E, A, [1, 2, 5], {4: P})                                             # exact coordinates
MJ = ft.method_of_joints(NODES, MEMB, [1, 2, 5], {4: P})
c2, s2 = TX["c"][1], TX["s"][1]
U = TX["U"]; K = TX["K"]

# Example 1: two bars meeting at a loaded joint, both other ends pinned
X1N = [(0.0, 0.0), (0.0, 3.0), (4.0, 0.0)]; X1M = [(1, 3), (2, 3)]
X1 = ft.solve_truss(X1N, X1M, E, [0.002, 0.003], [1, 2, 3, 4], {6: -20.0})
X1J = ft.method_of_joints(X1N, X1M, [1, 2, 3, 4], {6: -20.0})
# Example 2: the triangular truss, pin + roller, apex load
X2N = [(0.0, 0.0), (6.0, 0.0), (3.0, 4.0)]; X2M = [(1, 2), (2, 3), (1, 3)]
X2 = ft.solve_truss(X2N, X2M, E, A, [1, 2, 4], {6: -16.0})
X2J = ft.method_of_joints(X2N, X2M, [1, 2, 4], {6: -16.0})

u1, u2, u3 = TX["u_loc"]
b1, b2, b3 = TX["b_loc"]

U5, U6 = X1["U"][4], X1["U"][5]
EQS = [
 # ---------------- n1: plane structures, local and global axes ----------------------------------
 ("t_overview", r"\underbrace{[k']\{u'\}=\{r'\}}_{\text{local: 1 dof per node}}\qquad\xrightarrow{\ \ [T]\ \ }\qquad\underbrace{[k]\{u\}=\{r\}}_{\text{global: 2 dofs per node}}"),
 ("t_dofs", r"\text{node } i:\ \ U_{2i-1}\ (x),\ \ U_{2i}\ (y)\qquad n\ \text{nodes}:\ 2n\ \text{dofs}"),
 ("t_elemdofs", r"\{u'\}=\begin{Bmatrix}u'_1\\u'_2\end{Bmatrix},\qquad \{u\}=\begin{Bmatrix}u_1\\u_2\\u_3\\u_4\end{Bmatrix}"),
 # ---------------- n2: the bar at an angle ----------------------------------------------------
 ("t_proj", r"u'_1=u_1\cos\beta+u_2\sin\beta,\qquad u'_2=u_3\cos\beta+u_4\sin\beta"),
 ("t_Tfull", r"\begin{Bmatrix}u'_1\\u'_2\end{Bmatrix}=\begin{bmatrix}\cos\beta&\sin\beta&0&0\\0&0&\cos\beta&\sin\beta\end{bmatrix}\begin{Bmatrix}u_1\\u_2\\u_3\\u_4\end{Bmatrix}"),
 ("t_T", r"\{u'\}=[T]\{u\},\qquad [T]=\begin{bmatrix}c&s&0&0\\0&0&c&s\end{bmatrix}"),
 ("t_cs", r"\begin{gathered}L=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}\\[4pt]c=\cos\beta=\frac{x_2-x_1}{L},\qquad s=\sin\beta=\frac{y_2-y_1}{L}\end{gathered}"),
 ("t_cs_e2", r"\begin{gathered}L_2=\sqrt{(0-4)^2+(5-0)^2}=\sqrt{41}=%.4f\ \mathrm{m}\\[4pt]c=\frac{-4}{\sqrt{41}}=%.4f,\qquad s=\frac{5}{\sqrt{41}}=%.4f\end{gathered}"
  % (EX["L"][1], EX["c"][1], EX["s"][1])),
 # ---------------- n3: forces and the element global matrix -----------------------------------
 ("t_force", r"\begin{aligned}r_1&=r'_1\cos\beta, & r_2&=r'_1\sin\beta\\ r_3&=r'_2\cos\beta, & r_4&=r'_2\sin\beta\end{aligned}"),
 ("t_rT", r"\begin{Bmatrix}r_1\\r_2\\r_3\\r_4\end{Bmatrix}=\begin{bmatrix}c&0\\s&0\\0&c\\0&s\end{bmatrix}\begin{Bmatrix}r'_1\\r'_2\end{Bmatrix}\qquad\Rightarrow\qquad\{r\}=[T]^T\{r'\}"),
 ("t_derive", r"\begin{aligned}{[k']\{u'\}}&=\{r'\}&&\text{bar, (2.38)}\\[2pt]{[k'][T]\{u\}}&=\{r'\}&&\text{put in (4.3)}\\[2pt]{[T]^T[k'][T]\{u\}}&=[T]^T\{r'\}=\{r\}&&\text{by (4.7)}\end{aligned}"),
 ("t_k", r"[k]=[T]^T[k'][T],\qquad [k]\{u\}=\{r\}"),
 ("t_kexp", r"\begin{aligned}{}[k]&=\begin{bmatrix}c&0\\s&0\\0&c\\0&s\end{bmatrix}\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\begin{bmatrix}c&s&0&0\\0&0&c&s\end{bmatrix}\\[6pt]&=\frac{EA}{L}\begin{bmatrix}c^2&cs&-c^2&-cs\\cs&s^2&-cs&-s^2\\-c^2&-cs&c^2&cs\\-cs&-s^2&cs&s^2\end{bmatrix}\end{aligned}"),
 ("t_kspec", r"\beta=0^\circ:\ \frac{EA}{L}\begin{bmatrix}1&0&-1&0\\0&0&0&0\\-1&0&1&0\\0&0&0&0\end{bmatrix}\ \ \beta=90^\circ:\ \frac{EA}{L}\begin{bmatrix}0&0&0&0\\0&1&0&-1\\0&0&0&0\\0&-1&0&1\end{bmatrix}"),
 # the same two matrices stacked, for the page (fits a phone column; the deck keeps t_kspec side by side)
 ("t_kspec_v", r"\begin{aligned}\beta=0^\circ:&\quad [k]=\frac{EA}{L}\begin{bmatrix}1&0&-1&0\\0&0&0&0\\-1&0&1&0\\0&0&0&0\end{bmatrix}\\[6pt]\beta=90^\circ:&\quad [k]=\frac{EA}{L}\begin{bmatrix}0&0&0&0\\0&1&0&-1\\0&0&0&0\\0&-1&0&1\end{bmatrix}\end{aligned}"),
 ("t_k2num", r"\begin{gathered}c=\cos128.7^\circ=%.4f,\qquad s=\sin128.7^\circ=%.4f\\[4pt]\frac{EA}{L}=\frac{8\times10^{6}}{6.4}=1.25\times10^{6}\ \mathrm{kN\,m^{-1}}\end{gathered}"
  % (c2, s2)),
 ("t_k2row", r"\begin{aligned}k^2_{1b}&=\frac{EA}{L}\big(c^2,\ cs,\ -c^2,\ -cs\big)\\&=\big(%s,\ %s,\ %s,\ %s\big)\times10^{5}\ \mathrm{kN\,m^{-1}}\end{aligned}"
  % tuple(g3(v / 1e5) for v in TX["k"][1][0])),
 # ---------------- n4: assembly by dof numbers -------------------------------------------------
 ("t_dofmap", r"i\to j:\quad \{u_1,\ u_2,\ u_3,\ u_4\}\ \longrightarrow\ \{U_{2i-1},\ U_{2i},\ U_{2j-1},\ U_{2j}\}"),
 ("t_map", r"\begin{gathered}\text{element 2 } (2\to3):\ \ \{1,2,3,4\}\ \to\ \{3,4,5,6\}\\[4pt]k^2_{31}\to K_{53},\qquad k^2_{11}\to K_{33},\qquad k^2_{44}\to K_{66}\end{gathered}"),
 ("t_Kasm", r"[K]=\begin{bmatrix}k^1_{11}&k^1_{12}&k^1_{13}&k^1_{14}&0&0\\k^1_{21}&k^1_{22}&k^1_{23}&k^1_{24}&0&0\\k^1_{31}&k^1_{32}&k^1_{33}+k^2_{11}&k^1_{34}+k^2_{12}&k^2_{13}&k^2_{14}\\k^1_{41}&k^1_{42}&k^1_{43}+k^2_{21}&k^1_{44}+k^2_{22}&k^2_{23}&k^2_{24}\\0&0&k^2_{31}&k^2_{32}&k^2_{33}&k^2_{34}\\0&0&k^2_{41}&k^2_{42}&k^2_{43}&k^2_{44}\end{bmatrix}"),
 ("t_Rasm", r"\{R\}=\begin{Bmatrix}r^1_1\\r^1_2\\r^1_3+r^2_1\\r^1_4+r^2_2\\r^2_3\\r^2_4\end{Bmatrix}"),
 ("t_KUR", r"[K]\{U\}=\{R\}"),
 ("t_supp", r"\begin{aligned}&\text{pin at node } i: && U_{2i-1}=U_{2i}=0\\&\text{roller at node } i: && \text{the dof normal to its surface}=0\end{aligned}"),
 # ---------------- n5: Worked Example 4.1, solution -----------------------------------------------
 ("t_we_data", r"\begin{gathered}E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad A=0.04\ \mathrm{m^2},\quad EA=8\times10^{6}\ \mathrm{kN}\\[4pt]L=4,\ 6.4,\ 5\ \mathrm{m},\qquad \beta=0^\circ,\ 128.7^\circ,\ 90^\circ\end{gathered}"),
 ("t_we_kl", r"\begin{gathered}{}[k']^e=\frac{EA}{L_e}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}\\[4pt]\frac{EA}{L_e}=%s,\ \ %s,\ \ %s\ \times10^{6}\ \mathrm{kN\,m^{-1}}\end{gathered}"
  % tuple(f"{TX['k_loc'][e][0, 0] / 1e6:.2f}" for e in range(3))),
 ("t_we_k13", r"\begin{gathered}{}[k]^1=%s\times10^{6}\\[6pt][k]^3=%s\times10^{6}\end{gathered}" % (mat(TX["k"][0], 1e6), mat(TX["k"][2], 1e6))),
 ("t_we_k2", r"[k]^2=%s\times10^{5}" % mat(TX["k"][1], 1e5)),
 ("t_we_K", r"[K]=%s\times10^{5}" % mat(K, 1e5)),
 ("t_we_R", r"\{R\}=\begin{Bmatrix}0+B_1\\0+B_2\\0+0\\0-10\\0+B_5\\0+0\end{Bmatrix}\qquad\qquad U_1=U_2=U_5=0"),
 ("t_we_red", r"%s\times10^{5}\begin{Bmatrix}U_3\\U_4\\U_6\end{Bmatrix}=\begin{Bmatrix}0\\-10\\0\end{Bmatrix}"
  % mat(K[np.ix_([2, 3, 5], [2, 3, 5])], 1e5)),
 ("t_we_U", r"U_3=%s,\quad U_4=%s,\quad U_6=%s\ \mathrm{m}" % (sci(U[2]), sci(U[3]), sci(U[5]))),
 ("t_we_B", r"\begin{Bmatrix}B_1\\B_2\\B_5\end{Bmatrix}=\begin{Bmatrix}K_{1j}U_j\\K_{2j}U_j\\K_{5j}U_j\end{Bmatrix}-\begin{Bmatrix}0\\0\\0\end{Bmatrix}=\begin{Bmatrix}%s\\%s\\%s\end{Bmatrix}\ \mathrm{kN}"
  % (f"{TX['B'][1]:.2f}", f"{TX['B'][2]:.0f}", f"{TX['B'][5]:.2f}")),
 ("t_we_B1", r"B_1=K_{13}U_3=(-20\times10^{5})(%s)=%s\ \mathrm{kN}" % (sci(U[2]), f"{TX['B'][1]:.2f}")),
 # ---------------- n6: back to the members -------------------------------------------------------
 ("t_back", r"\begin{aligned}&\{u\}^e\ \text{from}\ \{U\}\\&\{u'\}^e=[T]^e\{u\}^e&&(4.3)\\&\{b'\}^e=[k']^e\{u'\}^e-\{q'\}^e&&(4.9)\\&\{\sigma\}^e=\{b'\}^e/A\end{aligned}"),
 ("t_N", r"\begin{aligned}N=b'_2=-b'_1&=\frac{EA}{L}\,(u'_2-u'_1)\\&=\frac{EA}{L}\Big[c\,(u_3-u_1)+s\,(u_4-u_2)\Big]\end{aligned}"),
 ("t_we_u", r"\{u\}^1=\begin{Bmatrix}U_1\\U_2\\U_3\\U_4\end{Bmatrix},\qquad\{u\}^2=\begin{Bmatrix}U_3\\U_4\\U_5\\U_6\end{Bmatrix},\qquad\{u\}^3=\begin{Bmatrix}U_1\\U_2\\U_5\\U_6\end{Bmatrix}"),
 ("t_we_e1", r"\begin{gathered}\{u'\}^1=[T]^1\{u\}^1=\begin{Bmatrix}0\\%s\end{Bmatrix}\mathrm{m}\\[4pt]\{b'\}^1=%s\times10^{6}\begin{Bmatrix}0\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\mathrm{kN}\end{gathered}"
  % (sci(u1[1]), mat(TX["k_loc"][0], 1e6), sci(u1[1]), f"{b1[0]:.2f}", f"{b1[1]:.2f}")),
 ("t_we_e2u", r"\{u'\}^2=\begin{bmatrix}c&s&0&0\\0&0&c&s\end{bmatrix}\begin{Bmatrix}%s\\%s\\0\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\mathrm{m}"
  % (sci(U[2]), sci(U[3]), sci(U[5]), sci(u2[0]), sci(u2[1]))),
 ("t_we_e2b", r"\{b'\}^2=%s\times10^{6}\begin{Bmatrix}%s\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\mathrm{kN}"
  % (mat(TX["k_loc"][1], 1e6), sci(u2[0]), sci(u2[1]), f"{b2[0]:.2f}", f"{b2[1]:.2f}")),
 ("t_we_e3", r"\begin{gathered}\{u'\}^3=[T]^3\{u\}^3=\begin{Bmatrix}0\\%s\end{Bmatrix}\mathrm{m}\\[4pt]\{b'\}^3=%s\times10^{6}\begin{Bmatrix}0\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\mathrm{kN}\end{gathered}"
  % (sci(u3[1]), mat(TX["k_loc"][2], 1e6), sci(u3[1]), f"{b3[0]:.0f}", f"{b3[1]:.0f}")),
 ("t_we_sig", r"\begin{gathered}\{\sigma\}^1=\frac{1}{0.04}\begin{Bmatrix}%s\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\\[6pt]\{\sigma\}^2=\begin{Bmatrix}%s\\%s\end{Bmatrix},\qquad \{\sigma\}^3=\begin{Bmatrix}%s\\%s\end{Bmatrix}\ \mathrm{kN\,m^{-2}}\end{gathered}"
  % (f"{b1[0]:.2f}", f"{b1[1]:.2f}", f"{TX['sigma_pair'][0][0]:.1f}", f"{TX['sigma_pair'][0][1]:.1f}",
     f"{TX['sigma_pair'][1][0]:.1f}", f"{TX['sigma_pair'][1][1]:.1f}", f"{TX['sigma_pair'][2][0]:.0f}", f"{TX['sigma_pair'][2][1]:.0f}")),
 ("t_joint2", r"\begin{aligned}\Sigma F_y=0:&\quad \frac{5}{\sqrt{41}}\,N_2-10=0 &&\Rightarrow\ N_2=%s\ \mathrm{kN}\\[2pt]\Sigma F_x=0:&\quad -N_1-\frac{4}{\sqrt{41}}\,N_2=0 &&\Rightarrow\ N_1=%s\ \mathrm{kN}\end{aligned}"
  % (f"{MJ['N'][1]:.2f}", f"{MJ['N'][0]:.2f}")),
 ("t_joint31", r"\text{joint 3: } N_3=%s,\ B_5=%s;\qquad \text{joint 1: } B_1=%s,\ B_2=%s\ \mathrm{kN}"
  % (f"{MJ['N'][2]:.0f}", f"{MJ['B'][5]:.0f}", f"{MJ['B'][1]:.0f}", f"{MJ['B'][2]:.0f}")),
 ("t_exact", r"\begin{gathered}L_2=\sqrt{41},\ \ \beta_2=%.2f^\circ\\[4pt]U_3=%s,\ \ U_4=%s\ \mathrm{m}\\[4pt]N_1=%s,\quad N_2=%s,\quad N_3=%s\ \mathrm{kN}\end{gathered}"
  % (EX["beta"][1], sci(EX["U"][2], 4), sci(EX["U"][3], 5), f"{EX['N'][0]:.2f}", f"{EX['N'][1]:.2f}", f"{EX['N'][2]:.2f}")),

 # ---------------- Example 1: two bars, one free joint ----------------------------------------------
 ("x1_geo", r"\begin{aligned}&\text{el. 1 } (1\to3):\ L=4,\ c=1,\ s=0,\ \tfrac{EA_1}{L}=%s\\&\text{el. 2 } (2\to3):\ L=5,\ c=%s,\ s=%s,\ \tfrac{EA_2}{L}=%s\ \mathrm{kN\,m^{-1}}\end{aligned}"
  % (sci(X1["k_loc"][0][0, 0], 2), g3(X1["c"][1], 2), g3(X1["s"][1], 2), sci(X1["k_loc"][1][0, 0], 2))),
 ("x1_k2", r"\begin{aligned}{}[k]^2&=1.2\times10^{5}\begin{bmatrix}0.64&-0.48&-0.64&0.48\\-0.48&0.36&0.48&-0.36\\-0.64&0.48&0.64&-0.48\\0.48&-0.36&-0.48&0.36\end{bmatrix}\\[6pt]&=%s\times10^{5}\end{aligned}"
  % mat(X1["k"][1], 1e5)),
 ("x1_dofs", r"\{u\}^1\to\{1,2,5,6\},\qquad \{u\}^2\to\{3,4,5,6\},\qquad U_1=\dots=U_4=0"),
 ("x1_K", r"%s\times10^{5}\begin{Bmatrix}U_5\\U_6\end{Bmatrix}=\begin{Bmatrix}0\\-20\end{Bmatrix}" % mat(X1["K"][np.ix_([4, 5], [4, 5])], 1e5, 4)),
 ("x1_U", r"U_5=%s\ \mathrm{m},\qquad U_6=%s\ \mathrm{m}" % (sci(U5, 4), sci(U6, 4))),
 ("x1_N", r"\begin{aligned}N_1&=\frac{EA_1}{L_1}\big[c\,U_5+s\,U_6\big]=10^{5}\,(%s)=%s\ \mathrm{kN}\\[2pt]N_2&=\frac{EA_2}{L_2}\big[c\,U_5+s\,U_6\big]\\&=1.2\times10^{5}\,\big[0.8\,(%s)-0.6\,(%s)\big]\\&=%s\ \mathrm{kN}\end{aligned}"
  % (sci(U5, 4), f"{X1['N'][0]:.2f}", sci(U5, 4), sci(U6, 4), f"{X1['N'][1]:.2f}")),
 ("x1_B", r"B_1=%s,\quad B_2=%s,\quad B_3=%s,\quad B_4=%s\ \mathrm{kN}" % tuple(gs(X1['B'][d]) for d in (1, 2, 3, 4))),
 ("x1_joint", r"\begin{aligned}\Sigma F_y:&\ \ \tfrac35N_2-20=0&&\Rightarrow\ N_2=%s\ \mathrm{kN}\\ \Sigma F_x:&\ \ -N_1-\tfrac45N_2=0&&\Rightarrow\ N_1=%s\ \mathrm{kN}\end{aligned}"
  % (f"{X1J['N'][1]:.2f}", f"{X1J['N'][0]:.2f}")),
 ("x1_sig", r"\begin{gathered}\sigma^1=\frac{%s}{0.002}=%s\ \mathrm{kN\,m^{-2}}=%s\ \mathrm{MPa}\\[4pt]\sigma^2=\frac{%s}{0.003}=%s\ \mathrm{kN\,m^{-2}}=%s\ \mathrm{MPa}\end{gathered}"
  % (f"{X1['N'][0]:.2f}", f"{X1['sigma'][0]:.0f}", f"{X1['sigma'][0] / 1e3:.2f}", f"{X1['N'][1]:.2f}", f"{X1['sigma'][1]:.0f}", f"{X1['sigma'][1] / 1e3:.2f}")),

 # ---------------- Example 2: the triangular truss -------------------------------------------------
 ("x2_geo", r"\begin{aligned}&\text{el. 1 } (1\to2):\ L=6,\ c=1,\ s=0,\ \tfrac{EA}{L}=%s\\&\text{el. 2 } (2\to3):\ L=5,\ c=%s,\ s=%s,\ \tfrac{EA}{L}=%s\\&\text{el. 3 } (1\to3):\ L=5,\ c=%s,\ s=%s,\ \tfrac{EA}{L}=%s\ \mathrm{kN\,m^{-1}}\end{aligned}"
  % (sci(X2["k_loc"][0][0, 0]), g3(X2["c"][1], 1), g3(X2["s"][1], 1), sci(X2["k_loc"][1][0, 0], 2), g3(X2["c"][2], 1), g3(X2["s"][2], 1), sci(X2["k_loc"][2][0, 0], 2))),
 ("x2_k23", r"\begin{gathered}{}[k]^2=%s\times10^{5}\\[6pt][k]^3=%s\times10^{5}\end{gathered}" % (mat(X2["k"][1], 1e5, 4), mat(X2["k"][2], 1e5, 4))),
 ("x2_K", r"[K]=%s\times10^{5}" % mat(X2["K"], 1e5, 4)),
 ("x2_red", r"%s\times10^{5}\begin{Bmatrix}U_3\\U_5\\U_6\end{Bmatrix}=\begin{Bmatrix}0\\0\\-16\end{Bmatrix}"
  % mat(X2["K"][np.ix_([2, 4, 5], [2, 4, 5])], 1e5, 4)),
 ("x2_U", r"U_3=%s,\quad U_5=%s,\quad U_6=%s\ \mathrm{m}" % (sci(X2["U"][2]), sci(X2["U"][4]), sci(X2["U"][5]))),
 ("x2_B", r"B_1=%s,\qquad B_2=%s,\qquad B_4=%s\ \mathrm{kN}"
  % (f"{X2['B'][1] + 0.0:.0f}", f"{X2['B'][2]:.0f}", f"{X2['B'][4]:.0f}")),
 ("x2_N", r"\begin{gathered}N_1=%s\ (\text{T}),\qquad N_2=%s\ (\text{C}),\qquad N_3=%s\ (\text{C})\ \mathrm{kN}\\[4pt]\sigma=N/A=%s,\ \ %s,\ \ %s\ \mathrm{kN\,m^{-2}}\end{gathered}"
  % (f"{X2['N'][0]:+.0f}", f"{X2['N'][1]:.0f}", f"{X2['N'][2]:.0f}", f"{X2['sigma'][0]:.0f}", f"{X2['sigma'][1]:.0f}", f"{X2['sigma'][2]:.0f}")),
 ("x2_e2", r"\begin{gathered}\{u'\}^2=\begin{bmatrix}-0.6&0.8&0&0\\0&0&-0.6&0.8\end{bmatrix}\begin{Bmatrix}%s\\0\\%s\\%s\end{Bmatrix}=\begin{Bmatrix}%s\\%s\end{Bmatrix}\mathrm{m}\\[4pt]N_2=1.6\times10^{6}\,(u'_2-u'_1)=%s\ \mathrm{kN}\end{gathered}"
  % (sci(X2["U"][2], 2), sci(X2["U"][4]), sci(X2["U"][5], 2), sci(X2["u_loc"][1][0], 2), sci(X2["u_loc"][1][1]), f"{X2['N'][1]:.0f}")),
 ("x2_joints", r"\begin{aligned}&\text{joint 3:}&& -0.8\,(N_2+N_3)-16=0\\&\text{symmetry:}&& N_2=N_3\ \Rightarrow\ N_2=N_3=%s\ \mathrm{kN}\\&\text{joint 1 } (B_1=0)\text{:}&& N_1+0.6\,N_3=0\ \Rightarrow\ N_1=%s\ \mathrm{kN}\end{aligned}"
  % (f"{X2J['N'][1]:.0f}", f"{X2J['N'][0]:.0f}")),

 # ---------------- slides only ---------------------------------------------------------------
 ("d_pipeline", r"\text{geometry}\ \to\ c,\,s\ \to\ [k]=[T]^T[k'][T]\ \to\ \text{assemble by dofs}\ \to\ \text{strike supports}\ \to\ \{U\}\ \to\ B\ \to\ \{u'\},\ N,\ \sigma"),
]



if __name__ == "__main__":
    # the checks that tie the printed numbers to the code (they must hold, or the equation would mislead)
    assert abs(MJ["N"][1] - EX["N"][1]) < 1e-9 and abs(X2J["N"][0] - X2["N"][0]) < 1e-9 and abs(X1J["N"][1] - X1["N"][1]) < 1e-9
    out = pathlib.Path(__file__).parent / "eqs_truss"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
