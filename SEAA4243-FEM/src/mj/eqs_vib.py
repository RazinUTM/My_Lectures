"""LaTeX sources for Eigenproblems, Part 2 (Week 7): free vibration of bars, beams and plane frames
(text: Mohd Yassin et al., MSNM 2018, Sections 5.1-5.4 and 5.6).

Names: v_* notes, x1_* / x2_* / x3_* the three worked examples, d_* slides only. Worked Example 5.1 uses v_we_*,
Worked Example 5.3 v_f_*. The eigenproblem is ([K] - lambda[M]){D} = 0 with lambda = omega^2 (Table 5.1, (5.26)).
Beam signs as Weeks 3 and 6: w and q up +, M sagging + = EI d^2w/dx^2, V = dM/dx; the text draws w and q down, and its
equations differ in sign but give the same (5.36). The beam mass uses m24 = -3L^2 rho A L/420: (5.49) misprints -13L^2.
Every number is printed by code/fe_vibration.py; check_numbers() below recomputes the typed ones and stops on a mismatch.
Run: python3 eqs_vib.py  (needs `npm ci` in this folder once).
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from eqlib import render

R = r"{\color{#8C1D2F}"          # highlight colour (maroon) for corrected or key entries

EQS = [
 # ---------------- n1: free vibration as an eigenproblem ----------------------------------------------
 ("v_static", r"\underbrace{[K]\{D\}=\{R\}}_{\text{statics (Weeks 1–5)}}\qquad\longrightarrow\qquad\underbrace{[K]\{D\}+[M]\{\ddot D\}=\{0\}}_{\text{free vibration: no load, but inertia}}"),
 ("v_sdof", r"\begin{aligned}&m\,\ddot u+k\,u=0,\qquad u=\hat u\,\sin\omega t\ \ \Rightarrow\ \ (k-\omega^2m)\,\hat u=0\\ &\hat u\neq0:\quad \omega^2=\frac{k}{m},\qquad \omega=\sqrt{\frac{k}{m}}\end{aligned}"),
 ("v_table", r"\begin{array}{l|c|c}&\text{free vibration (this week)}&\text{buckling (Week 6)}\\\hline [A]&[K]\ \text{stiffness}&[K]\ \text{stiffness}\\ [B]&-[M]\ \text{mass}&-[K_G]\ \text{stress stiffness}\\ \lambda&\omega^2\ \ (\text{natural frequency})^2&P\ \text{buckling load}\\ \{d\}&\{\hat d\}\ \text{mode shape}&\text{buckling mode}\\\hline \text{statement}&\big([K]-\omega^2[M]\big)\{\hat d\}=\{0\}&\big([K]-P[K_G]\big)\{d\}=\{0\}\end{array}"),
 ("v_units", r"\omega=\sqrt{\lambda}\ \ [\mathrm{rad\,s^{-1}}],\qquad f=\frac{\omega}{2\pi}\ \ [\mathrm{Hz}=\mathrm{s^{-1}}],\qquad T=\frac{1}{f}=\frac{2\pi}{\omega}\ \ [\mathrm{s}]"),
 ("v_kmunits", r"\lambda=\frac{k}{m}:\qquad \frac{\mathrm{kN\,m^{-1}}}{\mathrm{t}}=\frac{\mathrm{t\,m\,s^{-2}\,m^{-1}}}{\mathrm{t}}=\mathrm{s^{-2}}\qquad(\text{or N/m over kg})"),

 # ---------------- n2: the equations of motion --------------------------------------------------------
 ("v_bar_eq", r"\begin{aligned}\sum F_x=0:\quad &-F+(F+dF)+q\,dx-\rho A\,\frac{\partial^2u}{\partial t^2}\,dx=0\\ \Rightarrow\quad &\frac{\partial F}{\partial x}-\rho A\,\frac{\partial^2u}{\partial t^2}=-q(x,t)\end{aligned}"),
 ("v_bar_pde", r"EA\,\frac{\partial^2u}{\partial x^2}-\rho A\,\frac{\partial^2u}{\partial t^2}=-q(x,t)"),
 ("v_bar_free", r"EA\,\frac{\partial^2u}{\partial x^2}-\rho A\,\frac{\partial^2u}{\partial t^2}=0,\qquad u\big|_{x=0}=u_0,\quad u\big|_{x=L}=u_L\ \ \text{(where held)}"),
 ("v_beam_v", r"\begin{aligned}\sum F_y=0:\quad &V+q\,dx-\rho A\,\frac{\partial^2w}{\partial t^2}\,dx-(V+dV)=0\\ \Rightarrow\quad &\frac{\partial V}{\partial x}=q-\rho A\,\frac{\partial^2w}{\partial t^2}\end{aligned}"),
 ("v_beam_m", r"\begin{aligned}\sum M=0:\quad &-M+(M+dM)-V\,dx-\big(q-\rho A\,\ddot w\big)\frac{dx^2}{2}=0\\ \Rightarrow\quad &\frac{\partial M}{\partial x}=V\qquad(dx^2\ \text{terms dropped})\end{aligned}"),
 ("v_beam_pde", r"M=EI\,\frac{\partial^2w}{\partial x^2}:\qquad EI\,\frac{\partial^4w}{\partial x^4}+\rho A\,\frac{\partial^2w}{\partial t^2}=q(x,t)"),
 ("v_beam_free", r"EI\,\frac{\partial^4w}{\partial x^4}+\rho A\,\frac{\partial^2w}{\partial t^2}=0,\qquad w,\ \frac{\partial w}{\partial x}\ \text{given where held}"),
 ("v_text_signs", r"\begin{aligned}&\text{text, with }w\text{ and }q\text{ down (Fig. 5.2):}\\ &\quad\frac{\partial V}{\partial x}-\rho A\,\frac{\partial^2w}{\partial t^2}=-q\ \ (5.32),\qquad EI\,\frac{\partial^2w}{\partial x^2}=-M\ \ (5.35)\\ &\quad\Rightarrow\quad\text{the same (5.36)}\end{aligned}"),
 ("v_bar_sep", r"\begin{aligned}u=U(x)\sin\omega t:\quad &EA\,\frac{d^2U}{dx^2}+\rho A\,\omega^2U=0\quad\Rightarrow\quad \frac{d^2U}{dx^2}+\Big(\frac{\omega}{c}\Big)^2U=0\\ &c=\sqrt{\frac{E}{\rho}},\qquad U=a\sin\frac{\omega x}{c}+b\cos\frac{\omega x}{c}\end{aligned}"),
 ("v_bar_exact", r"\begin{aligned}&U(0)=0\ \Rightarrow\ b=0;\qquad EA\,\frac{dU}{dx}\bigg|_{x=L}=0\ \Rightarrow\ \cos\frac{\omega L}{c}=0\\ &\omega_n=\frac{(2n-1)\,\pi c}{2L},\qquad U_n=\sin\frac{(2n-1)\pi x}{2L}\qquad n=1,2,3,\ldots\end{aligned}"),
 ("v_bar_exact_n", r"\begin{aligned}&c=\sqrt{\frac{200\times10^{6}}{76}}=1622.21\ \mathrm{m\,s^{-1}},\qquad L=4\ \mathrm{m}:\\ &\omega_n=637.04,\ \ 1911.13,\ \ 3185.21\ \mathrm{rad\,s^{-1}}\end{aligned}"),
 ("v_beam_exact", r"\begin{aligned}&\omega_n=(\beta_nL)^2\sqrt{\frac{EI}{\rho A L^4}}\\ &\text{cantilever: }\cos\beta L\,\cosh\beta L=-1,\qquad \beta_nL=1.8751,\ 4.6941,\ 7.8548,\ \ldots\end{aligned}"),

 # ---------------- n3: Galerkin and the consistent mass matrices -----------------------------------------
 ("v_bar_interp", r"u(x,t)=N_1u_1+N_2u_2=N_j\,u_j(t),\qquad N_1=\frac{L-x}{L},\quad N_2=\frac{x}{L}"),
 ("v_bar_weight", r"\int_0^L N_i\left(EA\,\frac{\partial^2(N_ju_j)}{\partial x^2}-\rho A\,\frac{\partial^2(N_ju_j)}{\partial t^2}\right)dx=0\qquad i=1,2"),
 ("v_bar_ibp", r"\begin{aligned}\int_0^L N_i\,EA\,\frac{\partial^2(N_ju_j)}{\partial x^2}\,dx&=\Big[N_i\,EA\,\frac{\partial u}{\partial x}\Big]_0^L-\int_0^L\frac{dN_i}{dx}\,EA\,\frac{dN_j}{dx}\,dx\;u_j\\ \int_0^L N_i\,\rho A\,\frac{\partial^2(N_ju_j)}{\partial t^2}\,dx&=\rho A\int_0^L N_iN_j\,dx\;\ddot u_j\qquad(N_j\ \text{depends on }x\text{ only})\end{aligned}"),
 ("v_bar_kmu", r"\begin{aligned}&\underbrace{\int_0^L\frac{dN_i}{dx}\,EA\,\frac{dN_j}{dx}\,dx}_{k_{ij}}\;u_j+\underbrace{\rho A\int_0^L N_iN_j\,dx}_{m_{ij}}\;\ddot u_j=0\\ &\Rightarrow\qquad [k]\{u\}+[m]\{\ddot u\}=\{0\}\end{aligned}"),
 ("v_m12", r"m_{12}=\rho A\int_0^L\frac{L-x}{L}\cdot\frac{x}{L}\,dx=\frac{\rho A}{L^2}\Big[\frac{Lx^2}{2}-\frac{x^3}{3}\Big]_0^L=\frac{\rho AL}{6}"),
 ("v_mbar", r"[k]=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix},\qquad [m]=\frac{\rho AL}{6}\begin{bmatrix}2&1\\1&2\end{bmatrix}"),
 ("v_beam_gal", r"\begin{aligned}&\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\;d_j+\rho A\int_0^L N_iN_j\,dx\;\ddot d_j=0\\ &\Rightarrow\qquad [k]\{d\}+[m]\{\ddot d\}=\{0\},\qquad m_{ij}=\rho A\int_0^L N_iN_j\,dx\end{aligned}"),
 ("v_m13", r"\begin{aligned}m_{13}&=\rho A\int_0^L\Big(1-\frac{3x^2}{L^2}+\frac{2x^3}{L^3}\Big)\Big(\frac{3x^2}{L^2}-\frac{2x^3}{L^3}\Big)dx\\ &=\rho AL\int_0^1(1-3\xi^2+2\xi^3)(3\xi^2-2\xi^3)\,d\xi=\frac{9}{70}\,\rho AL=\frac{54}{420}\,\rho AL\end{aligned}"),
 ("v_m24", r"\begin{aligned}N_2N_4&=x\Big(1-\frac{x}{L}\Big)^2\cdot\Big(-\frac{x^2}{L}\Big)\Big(1-\frac{x}{L}\Big)=-\frac{x^3}{L}\Big(1-\frac{x}{L}\Big)^3\ \le 0\\ m_{24}&=-\rho AL^3\int_0^1\xi^3(1-\xi)^3\,d\xi=-\frac{\rho AL^3}{140}={\color{#8C1D2F}-3L^2}\cdot\frac{\rho AL}{420}\end{aligned}"),
 ("v_mbeam", r"[m]=\frac{\rho AL}{420}\begin{bmatrix}156&22L&54&-13L\\22L&4L^2&13L&" + R + r"-3L^2}\\54&13L&156&-22L\\-13L&-3L^2&-22L&4L^2\end{bmatrix}"),
 ("v_msum", r"\begin{aligned}&\text{bar: }\ \frac{\rho AL}{6}(2+1+1+2)=\rho AL\\ &\text{beam, }w\text{ rows and columns: }\ \frac{\rho AL}{420}(156+54+54+156)=\rho AL\\ &\{1\ 0\ 1\ 0\}\,[m]\,\{1\ 0\ 1\ 0\}^T=\rho AL:\ \text{a rigid translation carries the whole mass}\end{aligned}"),
 ("v_lumped", r"[m]_{\text{lumped}}=\frac{\rho AL}{2}\begin{bmatrix}1&0\\0&1\end{bmatrix}\qquad\text{(not used in the text)}"),
 ("v_we_mm", r"\begin{aligned}&\rho A=76(0.04)=3.04,\quad L_e=2:\\ &[m]^1=[m]^2=\begin{bmatrix}2.258&0.637&0.782&-0.376\\0.637&0.232&0.376&-0.174\\0.782&0.376&2.258&-0.637\\-0.376&-0.174&-0.637&0.232\end{bmatrix}\end{aligned}"),

 # ---------------- n4: the eigenproblem statement ----------------------------------------------------------
 ("v_harm", r"\{d\}=\{\hat d\}\sin\omega t\qquad\Rightarrow\qquad \{\ddot d\}=-\omega^2\{\hat d\}\sin\omega t"),
 ("v_eig", r"\begin{aligned}&[k]\{\hat d\}\sin\omega t-\omega^2[m]\{\hat d\}\sin\omega t=\{0\}\\ &\xrightarrow{\ \lambda=\omega^2\ }\qquad \big([k]-\lambda[m]\big)\{\hat d\}=\{0\}\end{aligned}"),
 ("v_det", r"\begin{aligned}&\big|[K]-\lambda[M]\big|=0\quad\Rightarrow\quad \lambda^n+\Phi_n\lambda^{n-1}+\cdots+\Phi_1=0\\ &\Rightarrow\quad \lambda_1<\lambda_2<\cdots<\lambda_n\end{aligned}"),
 ("v_norm", r"\begin{aligned}&\text{mass-normalised (as }\mathtt{eig}\text{):}\quad \{D\}_i^T[M]\{D\}_i=1,\qquad \{D\}_i^T[K]\{D\}_i=\lambda_i\\ &\text{or one dof set to 1 (the text's option ii)};\qquad \{D\}_i^T[M]\{D\}_j=0\ \ (i\neq j)\end{aligned}"),
 ("v_bar1", r"\begin{aligned}u_1=0:\quad &\Big(\frac{EA}{L}-\lambda\,\frac{2\rho AL}{6}\Big)\hat u_2=0\quad\Rightarrow\quad \lambda=\frac{3E}{\rho L^2}\\ &\omega=\sqrt3\,\frac{c}{L}=1.732\,\frac{c}{L}\qquad\text{exact }\ \frac{\pi}{2}\,\frac{c}{L}=1.571\,\frac{c}{L}\\ &702.44\ \text{against}\ 637.04\ \mathrm{rad\,s^{-1}}\ \ (+10.3\%)\end{aligned}"),
 ("v_bar2", r"\begin{aligned}&L_e=\frac L2,\ \ u_1=0:\qquad \frac{EA}{L_e}\begin{bmatrix}2&-1\\-1&1\end{bmatrix}-\lambda\,\frac{\rho AL_e}{6}\begin{bmatrix}4&1\\1&2\end{bmatrix},\qquad \mu=\frac{\lambda\rho L_e^2}{6E}\\ &\begin{vmatrix}2-4\mu&-1-\mu\\-1-\mu&1-2\mu\end{vmatrix}=7\mu^2-10\mu+1=0\\ &\mu=\frac{5\mp\sqrt{18}}{7}=0.10819,\ \ 1.32038\end{aligned}"),
 ("v_bar2_om", r"\begin{aligned}&\omega=\sqrt{6\mu}\,\frac{c}{L_e}:\qquad \omega_1=653.52,\quad \omega_2=2282.98\ \mathrm{rad\,s^{-1}}\\ &\text{exact }637.04,\ 1911.13:\qquad +2.59\%,\ \ +19.5\%\end{aligned}"),
 ("v_bar2_modes", r"\{\hat u_2,\hat u_3\}:\qquad \text{mode 1 }\{0.7071,\ 1\},\qquad \text{mode 2 }\{-0.7071,\ 1\}"),
 ("v_beam1", r"\begin{aligned}&\text{one cantilever element: }\ \omega=3.5327,\ \ 34.807\ \sqrt{\frac{EI}{\rho AL^4}}\\ &\text{exact }\ 3.5160,\ \ 22.034\ \sqrt{\frac{EI}{\rho AL^4}}\qquad(+0.48\%,\ +58\%)\end{aligned}"),

 # ---------------- n5: Worked Example 5.1 -----------------------------------------------------------------
 ("v_we_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad A=0.04\ \mathrm{m^2},\quad \rho=76\\ &I=\frac{0.2^4}{12}=1.3333\times10^{-4}\ \mathrm{m^4},\quad EI=26\,666.7\ \mathrm{kN\,m^2},\quad \rho A=3.04\\ &L=4\ \mathrm{m},\quad L_e=2\ \mathrm{m}\end{aligned}"),
 ("v_we_k", r"[k]^1=[k]^2=\begin{bmatrix}4.00&4.00&-4.00&4.00\\4.00&5.33&-4.00&2.67\\-4.00&-4.00&4.00&-4.00\\4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("v_we_K", r"[K]=\begin{bmatrix}4.00&4.00&-4.00&4.00&0&0\\4.00&5.33&-4.00&2.67&0&0\\-4.00&-4.00&8.00&0&-4.00&4.00\\4.00&2.67&0&10.67&-4.00&2.67\\0&0&-4.00&-4.00&4.00&-4.00\\0&0&4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("v_we_M", r"[M]=\begin{bmatrix}2.258&0.637&0.782&-0.376&0&0\\0.637&0.232&0.376&-0.174&0&0\\0.782&0.376&4.517&0&0.782&-0.376\\-0.376&-0.174&0&0.463&0.376&-0.174\\0&0&0.782&0.376&2.258&-0.637\\0&0&-0.376&-0.174&-0.637&0.232\end{bmatrix}"),
 ("v_we_redK", r"D_1=D_2=0:\qquad [K]_r=\begin{bmatrix}8.00&0&-4.00&4.00\\0&10.67&-4.00&2.67\\-4.00&-4.00&4.00&-4.00\\4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("v_we_redM", r"[M]_r=\begin{bmatrix}4.517&0&0.782&-0.376\\0&0.463&0.376&-0.174\\0.782&0.376&2.258&-0.637\\-0.376&-0.174&-0.637&0.232\end{bmatrix}"),
 ("v_we_poly", r"\begin{aligned}&\lambda^4-1.8414\times10^{6}\lambda^3+3.4723\times10^{11}\lambda^2\\ &\qquad-5.4866\times10^{15}\lambda+2.2641\times10^{18}=0\end{aligned}"),
 ("v_we_lam", r"\begin{array}{c|cccc}\text{mode}&1&2&3&4\\\hline \lambda\ (\mathrm{s^{-2}})&424.01&16\,920.0&193\,551&1\,630\,489\\ \omega=\sqrt\lambda\ (\mathrm{rad\,s^{-1}})&20.59&130.08&439.94&1276.91\\ f=\omega/2\pi\ (\mathrm{Hz})&3.277&20.70&70.02&203.23\end{array}"),
 ("v_we_modes", r"\begin{array}{c|cccc}\{D_3,\ D_4,\ D_5,\ D_6\}&\text{mode 1}&\text{mode 2}&\text{mode 3}&\text{mode 4}\\\hline D_3=w_2&0.3395&-0.7218&0.1017&0.2532\\ D_4=\theta_2&0.2908&0.1086&-1.9119&1.3011\\ D_5=w_3&1&1&1&1\\ D_6=\theta_3&0.3441&1.2036&2.4111&4.8325\end{array}"),
 ("v_we_mn", r"\begin{aligned}&\text{mode 1, mass-normalised:}\\ &\{D_3,D_4,D_5,D_6\}=\{0.1949,\ 0.1669,\ 0.5741,\ 0.1976\},\qquad \{D\}^T[M]_r\{D\}=1\end{aligned}"),
 ("v_we_exact", r"\begin{aligned}&\sqrt{\frac{EI}{\rho AL^4}}=\sqrt{\frac{26\,666.7}{3.04(4^4)}}=5.8537\ \mathrm{s^{-1}}\\ &\omega_n=(\beta_nL)^2(5.8537)=20.58,\ \ 128.98,\ \ 361.15,\ \ 707.72\ \mathrm{rad\,s^{-1}}\end{aligned}"),
 ("v_we_err", r"\begin{array}{c|cccc}&\text{mode 1}&\text{mode 2}&\text{mode 3}&\text{mode 4}\\\hline \omega\ \text{2 elements}&20.59&130.08&439.94&1276.91\\ \omega\ \text{exact}&20.58&128.98&361.15&707.72\\ \text{error}&+0.048\%&+0.85\%&+21.8\%&+80.4\%\end{array}"),
 ("v_t52", r"\begin{array}{c|ccc|c}\omega\ (\mathrm{rad\,s^{-1}})&2\ \text{elements}&4\ \text{elements}&8\ \text{elements}&\text{exact}\\\hline \text{1st mode}&20.59&20.58&20.58&20.58\\ \text{2nd mode}&130.08&129.13&128.99&" + R + r"128.98}\end{array}"),
 ("v_tip", r"\begin{aligned}&\text{mass-normalised cantilever modes:}\quad w_n(L)=\frac{2}{\sqrt{\rho AL}}=\frac{2}{\sqrt{12.16}}=0.5735\\ &8\text{ elements: }0.5735,\ 0.5736,\ 0.5742,\ 0.5760\end{aligned}"),
 ("v_conv", r"\begin{array}{c|cc|cc}&\text{beam }\omega_1&&\text{bar }\omega_1&\\ \text{elements}&\text{error}&\text{ratio}&\text{error}&\text{ratio}\\\hline 1&4.75\times10^{-3}&&1.03\times10^{-1}&\\ 2&4.83\times10^{-4}&9.8&2.59\times10^{-2}&3.97\\ 4&3.27\times10^{-5}&14.8&6.44\times10^{-3}&4.02\\ 8&2.08\times10^{-6}&15.7&1.61\times10^{-3}&4.01\\ 16&1.31\times10^{-7}&15.9&4.02\times10^{-4}&4.00\end{array}"),
 ("v_h", r"\begin{aligned}&\text{halve }h:\quad \text{beam (Hermite) error}\div2^4=16,\qquad \text{bar (linear) error}\div2^2=4\\ &\omega^{FE}_n\ \ge\ \omega_n\ \ \text{with the consistent mass}\end{aligned}"),

 # ---------------- n6: the plane frame, Worked Example 5.3 ------------------------------------------------------
 ("v_mframe", r"[m']=\frac{\rho AL}{420}\begin{bmatrix}140&0&0&70&0&0\\0&156&22L&0&54&-13L\\0&22L&4L^2&0&13L&-3L^2\\70&0&0&140&0&0\\0&54&13L&0&156&-22L\\0&-13L&-3L^2&0&-22L&4L^2\end{bmatrix}"),
 ("v_mframe_why", r"\underbrace{140,\ 70}_{\text{bar (5.23)}\ \times\,\frac{420}{6}\ \text{in dofs 1, 4}}\qquad\qquad \underbrace{156,\ 22L,\ 54,\ \ldots}_{\text{beam (5.49) in dofs 2, 3, 5, 6}}"),
 ("v_transform", r"\begin{aligned}&[k]=[T]^T[k'][T],\qquad [m]=[T]^T[m'][T],\qquad \big|[K]-\lambda[M]\big|=0\\ &[T]_{\text{node}}=\begin{bmatrix}c&s&0\\-s&c&0\\0&0&1\end{bmatrix},\qquad c=\cos\beta,\ \ s=\sin\beta\end{aligned}"),
 ("v_mrigid", r"\begin{aligned}&\{d\}=\{1,\ 0,\ 0,\ 1,\ 0,\ 0\}^T\ \text{(rigid move along global }x):\\ &\{d\}^T[T]^T[m'][T]\{d\}=\rho AL\ \ \text{for every }\beta\end{aligned}"),
 ("v_f_data", r"\begin{aligned}&\text{column: elements 1, 2, } L=1.5\ \mathrm{m},\ \beta=90^\circ\\ &\text{beam: elements 3, 4, } L=1.0\ \mathrm{m},\ \beta=0^\circ\\ &A=0.01\ \mathrm{m^2},\quad I=8.33\times10^{-6}\ \mathrm{m^4},\quad E=200\times10^{9}\ \mathrm{N\,m^{-2}},\quad \rho=7860\ \mathrm{kg\,m^{-3}}\\ &D_1=D_2=D_{14}=0\ \ \text{(pin at node 1, roller at node 5)}\end{aligned}"),
 ("v_f_m1", r"[m'_1]=[m'_2]=\begin{bmatrix}39.300&0&0&19.650&0&0\\0&43.791&9.264&0&15.159&-5.474\\0&9.264&2.526&0&5.474&-1.895\\19.650&0&0&39.300&0&0\\0&15.159&5.474&0&43.791&-9.264\\0&-5.474&-1.895&0&-9.264&2.526\end{bmatrix}"),
 ("v_f_mg", r"\begin{aligned}&\beta=90^\circ:\quad [m_1]=[T]^T[m'_1][T]\\ &=\begin{bmatrix}43.791&0&-9.264&15.159&0&5.474\\0&39.300&0&0&19.650&0\\-9.264&0&2.526&-5.474&0&-1.895\\15.159&0&-5.474&43.791&0&9.264\\0&19.650&0&0&39.300&0\\5.474&0&-1.895&9.264&0&2.526\end{bmatrix}\end{aligned}"),
 ("v_f_k3", r"[k'_3]=\begin{bmatrix}2000&0&0&-2000&0&0\\0&19.99&10.00&0&-19.99&10.00\\0&10.00&6.66&0&-10.00&3.33\\-2000&0&0&" + R + r"2000}&0&0\\0&-19.99&-10.00&0&19.99&-10.00\\0&10.00&3.33&0&-10.00&6.66\end{bmatrix}\times10^{6}"),
 ("v_f_res", r"\begin{array}{c|ccccc}\text{mode}&1&2&3&4&5\\\hline \lambda\ (\mathrm{s^{-2}})&431.78&49\,046.7&203\,308&770\,365&2\,686\,152\\ \omega\ (\mathrm{rad\,s^{-1}})&20.78&221.46&450.90&877.70&1638.95\\ f\ (\mathrm{Hz})&3.31&35.25&71.76&139.69&260.85\end{array}"),
 ("v_t54", r"\begin{array}{c|ccccc}f\ (\mathrm{Hz})&\text{1st}&\text{2nd}&\text{3rd}&\text{4th}&\text{5th}\\\hline \text{4 el., }I=8.33\times10^{-6}&3.31&35.25&71.76&139.69&260.85\\ \text{4 el., }I=0.1^4/12&3.31&35.25&71.78&139.72&260.90\\ \text{8 elements}&3.31&35.09&71.02&124.14&230.72\\ \text{32 elements}&3.31&35.08&70.97&123.55&228.44\\\hline \text{Cook et al.}&3.32&35.08&70.78&122.7&226\end{array}"),

 # ---------------- Example 1: Worked Example 5.1 in exam form -------------------------------------------------
 ("x1_k", r"\begin{aligned}&\frac{EI}{L_e^3}=\frac{26\,666.7}{2^3}=3333.3:\qquad k_{11}=12(3333.3)=4.00\times10^{4}\\ &k_{12}=6L_e(3333.3)=4.00\times10^{4},\qquad k_{22}=4L_e^2(3333.3)=5.33\times10^{4}\end{aligned}"),
 ("x1_m", r"\begin{aligned}&\frac{\rho AL_e}{420}=\frac{3.04(2)}{420}=0.014476:\qquad m_{11}=156(0.014476)=2.258\\ &m_{13}=54(0.014476)=0.782,\qquad m_{24}=-3(2^2)(0.014476)=-0.174\end{aligned}"),
 ("x1_mm", r"[m]^1=[m]^2=\begin{bmatrix}2.258&0.637&0.782&-0.376\\0.637&0.232&0.376&-0.174\\0.782&0.376&2.258&-0.637\\-0.376&-0.174&-0.637&0.232\end{bmatrix}"),
 ("x1_row", r"\begin{aligned}&\text{row 3 (tip), mode 1 }\{0.3395,\ 0.2908,\ 1,\ 0.3441\}:\\ &[K]_r\{D\}=10^{4}\,(-4.00\times0.3395-4.00\times0.2908\\ &\qquad\qquad+4.00-4.00\times0.3441)=1024\\ &[M]_r\{D\}=0.782\times0.3395+0.376\times0.2908\\ &\qquad\qquad+2.258-0.637\times0.3441=2.414\\ &\lambda\approx\frac{1024}{2.414}=424\qquad(\text{computer }424.01)\end{aligned}"),

 # ---------------- Example 2: a fixed-fixed floor beam, two elements -------------------------------------------
 ("x2_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad I=3.0\times10^{-4}\ \mathrm{m^4},\quad EI=60\,000\ \mathrm{kN\,m^2}\\ &\rho A=0.6\ \mathrm{t\,m^{-1}},\quad L=8\ \mathrm{m},\quad L_e=4\ \mathrm{m}\end{aligned}"),
 ("x2_red", r"\begin{aligned}K_{33}&=2\,\frac{12EI}{L_e^3}=22\,500, & M_{33}&=2\,\frac{156\,\rho AL_e}{420}=1.7829\\[3pt] K_{44}&=2\,\frac{4EI}{L_e}=120\,000, & M_{44}&=2\,\frac{4L_e^2\,\rho AL_e}{420}=0.7314\\[3pt] K_{34}&=-\frac{6EI}{L_e^2}+\frac{6EI}{L_e^2}=0, & M_{34}&=\frac{\rho AL_e}{420}(-22L_e+22L_e)=0\end{aligned}"),
 ("x2_lam", r"\begin{aligned}&\begin{bmatrix}22\,500-1.7829\lambda&0\\0&120\,000-0.7314\lambda\end{bmatrix}\begin{Bmatrix}D_3\\D_4\end{Bmatrix}=\begin{Bmatrix}0\\0\end{Bmatrix}\\[4pt] &\lambda_1=\frac{22\,500}{1.7829}=12\,620,\quad \omega_1=112.34\ \mathrm{rad\,s^{-1}},\quad f_1=17.88\ \mathrm{Hz}\\ &\qquad \{D_3,D_4\}=\{1,0\}\ \ \text{(symmetric)}\\[2pt] &\lambda_2=\frac{120\,000}{0.7314}=164\,063,\quad \omega_2=405.05\ \mathrm{rad\,s^{-1}},\quad f_2=64.47\ \mathrm{Hz}\\ &\qquad \{D_3,D_4\}=\{0,1\}\ \ \text{(antisymmetric)}\end{aligned}"),
 ("x2_closed", r"\begin{aligned}&\omega_1=\sqrt{\frac{420(24)}{312}}\sqrt{\frac{EI}{\rho AL_e^4}}=5.6840\,(19.764)=112.34\ \mathrm{rad\,s^{-1}}\\ &\omega_2=\sqrt{420}\,(19.764)=405.05\ \mathrm{rad\,s^{-1}}\end{aligned}"),
 ("x2_exact", r"\begin{aligned}&\sqrt{\frac{EI}{\rho AL^4}}=\sqrt{\frac{60\,000}{0.6(8^4)}}=4.9411\ \mathrm{s^{-1}}\\ &\omega_1=4.7300^2(4.9411)=110.55\ \mathrm{rad\,s^{-1}},\quad f_1=17.59\ \mathrm{Hz}\ \ (\text{FE }{+}1.62\%)\\ &\omega_2=7.8532^2(4.9411)=304.73\ \mathrm{rad\,s^{-1}},\quad f_2=48.50\ \mathrm{Hz}\ \ (\text{FE }{+}32.9\%)\end{aligned}"),
 ("x2_res", r"f_{\text{machine}}=\frac{1000}{60}=16.67\ \mathrm{Hz}:\qquad \frac{f_{\text{machine}}}{f_1}=\frac{16.67}{17.59}=0.95"),
 ("x2_mesh", r"\begin{array}{c|cccc|c}f\ (\mathrm{Hz})&2\ \text{el.}&4\ \text{el.}&8\ \text{el.}&16\ \text{el.}&\text{exact}\\\hline \text{mode 1}&17.88&17.62&17.60&17.59&17.59\\ \text{mode 2}&64.47&48.95&48.53&48.50&48.50\end{array}"),

 # ---------------- Example 3: an L-frame fixed at both ends (Exercise 5.3 type) ---------------------------------
 ("x3_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad A=0.01\ \mathrm{m^2},\quad I=2.0\times10^{-4}\ \mathrm{m^4}\\ &\rho=7.85\ \mathrm{t\,m^{-3}},\quad \rho A=0.0785\ \mathrm{t\,m^{-1}}\\ &\text{column AB: }L=4\ \mathrm{m},\ \beta=90^\circ;\qquad \text{beam BC: }L=6\ \mathrm{m},\ \beta=0^\circ\\ &\text{free: }D_4=x_B,\ \ D_5=y_B,\ \ D_6=\theta_B\end{aligned}"),
 ("x3_colk", r"\begin{aligned}&\text{column, node B }(c=0,\ s=1):\\ &[k]_{BB}=\begin{bmatrix}\frac{12EI}{L^3}&0&\frac{6EI}{L^2}\\0&\frac{EA}{L}&0\\\frac{6EI}{L^2}&0&\frac{4EI}{L}\end{bmatrix}=\begin{bmatrix}7500&0&15\,000\\0&500\,000&0\\15\,000&0&40\,000\end{bmatrix}\end{aligned}"),
 ("x3_colm", r"[m]_{BB}=\frac{\rho AL}{420}\begin{bmatrix}156&0&22L\\0&140&0\\22L&0&4L^2\end{bmatrix}=\begin{bmatrix}0.11663&0&0.06579\\0&0.10467&0\\0.06579&0&0.04785\end{bmatrix}"),
 ("x3_beamk", r"\begin{aligned}&\text{beam, node B }(c=1,\ s=0):\\ &[k]_{BB}=\begin{bmatrix}\frac{EA}{L}&0&0\\0&\frac{12EI}{L^3}&\frac{6EI}{L^2}\\0&\frac{6EI}{L^2}&\frac{4EI}{L}\end{bmatrix}=\begin{bmatrix}333\,333&0&0\\0&2222.2&6666.7\\0&6666.7&26\,666.7\end{bmatrix}\end{aligned}"),
 ("x3_beamm", r"[m]_{BB}=\frac{\rho AL}{420}\begin{bmatrix}140&0&0\\0&156&22L\\0&22L&4L^2\end{bmatrix}=\begin{bmatrix}0.15700&0&0\\0&0.17494&0.14803\\0&0.14803&0.16149\end{bmatrix}"),
 ("x3_KM", r"[K]=\begin{bmatrix}340\,833&0&15\,000\\0&502\,222&6666.7\\15\,000&6666.7&66\,666.7\end{bmatrix}"),
 ("x3_M", r"[M]=\begin{bmatrix}0.27363&0&0.06579\\0&0.27961&0.14803\\0.06579&0.14803&0.20933\end{bmatrix}"),
 ("x3_res", r"\begin{array}{c|ccc}&\text{mode 1}&\text{mode 2}&\text{mode 3}\\\hline \omega\ (\mathrm{rad\,s^{-1}})&549.14&1133.99&1817.38\\ f\ (\mathrm{Hz})&87.40&180.48&289.24\\\hline D_4=x_B&0.019&1&0.314\\ D_5=y_B&0.091&-0.204&1\\ D_6=\theta_B&1&-0.159&-0.874\end{array}"),
 ("x3_ray", r"\begin{aligned}&\theta_B\ \text{alone}:\quad \omega\approx\sqrt{\frac{K_{66}}{M_{66}}}=\sqrt{\frac{66\,666.7}{0.20933}}=564.3\ \mathrm{rad\,s^{-1}}\\ &564.3\ \ge\ \omega_1=549.14\quad(+2.8\%)\end{aligned}"),
 ("x3_mesh", r"\begin{array}{c|ccccc}\text{elements per member}&1&2&4&8&16\\\hline f_1\ (\mathrm{Hz})&87.40&58.15&57.52&57.47&57.47\\ f_2\ (\mathrm{Hz})&180.48&122.54&120.75&120.61&120.60\end{array}"),
 ("x3_bounds", r"\begin{aligned}&\text{beam BC alone, 6 m, fixed–pinned: }\ 15.418\sqrt{\frac{EI}{\rho AL^4}}=305.7\ \mathrm{rad\,s^{-1}}\\ &\text{fixed–fixed: }\ 22.373\sqrt{\frac{EI}{\rho AL^4}}=443.6\ \mathrm{rad\,s^{-1}}\end{aligned}"),

 # ---------------- slides only ---------------------------------------------------------------------------------
 ("d_pipeline", r"\begin{aligned}&\text{ODE or PDE from a slice}\ \to\ \text{Galerkin}\ \to\ [k],\ \{r\},\ [k_G],\ [m]\ \to\ [T]^T(\cdot)[T]\ \to\ \text{assemble}\\ &\to\ \text{strike held dofs}\ \to\ [K]\{D\}=\{R\}\ \ \text{or}\ \ \big|[K]-P[K_G]\big|=0\ \ \text{or}\ \ \big|[K]-\lambda[M]\big|=0\end{aligned}"),
 ("d_recap", r"\underbrace{\big([K]-P\,[K_G]\big)\{D\}=\{0\}}_{\text{Week 6: buckling, }P\text{ the eigenvalue}}\qquad\longrightarrow\qquad\underbrace{\big([K]-\omega^2[M]\big)\{D\}=\{0\}}_{\text{today: vibration, }\lambda=\omega^2}"),
 ("d_N24", r"\begin{aligned}&N_2=x\Big(1-\frac{x}{L}\Big)^2,\qquad N_4=-\frac{x^2}{L}\Big(1-\frac{x}{L}\Big)\qquad(3.19)\\ &m_{24}=\rho A\int_0^L N_2N_4\,dx\qquad\text{(5.49) prints }{-13L^2}\cdot\frac{\rho AL}{420}\end{aligned}"),
 ("d_bar2_q", r"\begin{aligned}&\Bigg(\frac{EA}{L_e}\begin{bmatrix}2&-1\\-1&1\end{bmatrix}-\lambda\,\frac{\rho AL_e}{6}\begin{bmatrix}4&1\\1&2\end{bmatrix}\Bigg)\begin{Bmatrix}\hat u_2\\ \hat u_3\end{Bmatrix}=\begin{Bmatrix}0\\0\end{Bmatrix}\\ &L_e=\frac L2,\qquad \mu=\frac{\lambda\rho L_e^2}{6E}\end{aligned}"),
]


def check_numbers():
    """Recompute the numbers typed above with code/fe_vibration.py; stop if one disagrees."""
    import math
    import numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
    import fe_vibration as fv

    def near(a, b, tol, what):
        if abs(a - b) > tol:
            raise SystemExit(f"eqs_vib: {what}: typed {b}, code {a}")

    E, I, A, rho, L = 200e6, 0.2 ** 4 / 12, 0.04, 76.0, 4.0
    EI, rhoA = E * I, rho * A
    near(EI, 26666.7, 0.05, "EI"); near(rhoA, 3.04, 1e-12, "rhoA")
    # bar, exact and one/two elements
    c = math.sqrt(E / rho); near(c, 1622.21, 0.005, "c")
    for v, t in zip(fv.exact_bar(("fixed", "free"), E, rho, L, 3), (637.04, 1911.13, 3185.21)):
        near(v, t, 0.005, "exact bar")
    b1, b2 = fv.bar_vibration(1, E * A, rhoA, L), fv.bar_vibration(2, E * A, rhoA, L)
    near(b1["omega"][0], 702.44, 0.005, "one bar element"); near(100 * (b1["omega"][0] / (math.pi / 2 * c / L) - 1), 10.3, 0.05, "+10.3%")
    near(math.sqrt(3), 1.732, 5e-4, "sqrt3"); near(math.pi / 2, 1.571, 5e-4, "pi/2")
    mu = np.array([(5 - math.sqrt(18)) / 7, (5 + math.sqrt(18)) / 7])
    near(mu[0], 0.10819, 5e-6, "mu1"); near(mu[1], 1.32038, 5e-6, "mu2"); near(7 * mu[0] ** 2 - 10 * mu[0] + 1, 0, 1e-12, "7mu2")
    near(b2["omega"][0], 653.52, 0.005, "bar 2 el w1"); near(b2["omega"][1], 2282.98, 0.005, "bar 2 el w2")
    near(np.sqrt(6 * mu[0]) * c / 2, b2["omega"][0], 1e-6, "mu -> omega")
    near(100 * (b2["omega"][0] / 637.04203 - 1), 2.59, 0.005, "+2.59%"); near(100 * (b2["omega"][1] / 1911.12609 - 1), 19.5, 0.05, "+19.5%")
    um = fv.unit_dof(b2["d"], 1); near(um[0, 0], 0.7071, 5e-5, "bar mode 1"); near(um[0, 1], -0.7071, 5e-5, "bar mode 2")
    # one cantilever element
    s = math.sqrt(EI / (rhoA * L ** 4)); near(s, 5.8537, 5e-5, "sqrt(EI/rhoA L^4)")
    r1 = fv.beam_vibration(1, EI, rhoA, L)
    near(r1["omega"][0] / s, 3.5327, 5e-5, "one element w1"); near(r1["omega"][1] / s, 34.807, 5e-4, "one element w2")
    bl = fv.beta_L(("fixed", "free"), 4)
    near(bl[0] ** 2, 3.5160, 5e-5, "1.875^2"); near(bl[1] ** 2, 22.034, 5e-4, "4.694^2")
    near(100 * (r1["omega"][0] / s / bl[0] ** 2 - 1), 0.48, 0.005, "+0.48%"); near(100 * (r1["omega"][1] / s / bl[1] ** 2 - 1), 58, 0.5, "+58%")
    for v, t in zip(bl, (1.8751, 4.6941, 7.8548)):
        near(v, t, 5e-5, "beta L")
    # mass matrices
    m = fv.m_beam(rhoA, 2.0)
    for (i, j), t in {(0, 0): 2.258, (0, 1): 0.637, (0, 2): 0.782, (0, 3): -0.376, (1, 1): 0.232, (1, 2): 0.376, (1, 3): -0.174, (2, 3): -0.637}.items():
        near(m[i, j], t, 5e-4, f"m{i+1}{j+1}")
    mi = fv.m_integrated("beam", 1.0, 1.0)
    near(mi[0, 2], 54 / 420, 1e-12, "m13 integral"); near(mi[1, 3], -3 / 420, 1e-12, "m24 integral"); near(mi[1, 3], -1 / 140, 1e-12, "1/140")
    near(9 / 70, 54 / 420, 1e-15, "9/70")
    near(fv.m_integrated("bar", 1.0, 1.0)[0, 1], 1 / 6, 1e-12, "m12 integral")
    near(rhoA * 2 / 420, 0.014476, 5e-7, "rhoAL/420")
    # Worked Example 5.1
    r = fv.beam_vibration(2, EI, rhoA, L)
    near(r["K"][3, 3] / 1e4, 10.67, 0.005, "K44"); near(r["M"][2, 2], 4.517, 5e-4, "M33"); near(r["M"][3, 3], 0.463, 5e-4, "M44")
    for v, t, tol in zip(r["lam"], (424.01, 16920.0, 193551, 1630489), (0.005, 0.05, 0.5, 0.5)):
        near(v, t, tol, "lambda (5.61)")
    for v, t, tol in zip(r["omega"], (20.59, 130.08, 439.94, 1276.91), (0.005, 0.005, 0.005, 0.005)):
        near(v, t, tol, "omega (5.62)")
    for v, t, tol in zip(r["f"], (3.277, 20.70, 70.02, 203.23), (5e-4, 0.005, 0.005, 0.005)):
        near(v, t, tol, "f")
    for v, t in zip(fv.char_poly(r["Kr"], r["Mr"])[1:], (-1.8414e6, 3.4723e11, -5.4866e15, 2.2641e18)):
        near(v / t, 1, 5e-5, "Phi")
    u = fv.unit_dof(r["d"], 2)
    tab = ((0.3395, 0.2908, 1, 0.3441), (-0.7218, 0.1086, 1, 1.2036), (0.1017, -1.9119, 1, 2.4111), (0.2532, 1.3011, 1, 4.8325))
    for j, col in enumerate(tab):
        for v, t in zip(u[:, j], col):
            near(v, t, 5e-5, f"mode {j + 1}")
    for v, t in zip(r["d"][:, 0], (0.1949, 0.1669, 0.5741, 0.1976)):
        near(v, t, 5e-5, "mass-normalised mode 1")
    ex = fv.exact_beam(("fixed", "free"), EI, rhoA, L, 4)
    for v, t in zip(ex, (20.58, 128.98, 361.15, 707.72)):
        near(v, t, 0.005, "exact beam")
    for v, t, tol in zip(100 * (r["omega"] / ex - 1), (0.048, 0.85, 21.8, 80.4), (5e-4, 0.005, 0.05, 0.05)):
        near(v, t, tol, "errors")
    for ne, t1, t2 in ((2, 20.59, 130.08), (4, 20.58, 129.13), (8, 20.58, 128.99)):
        w = fv.beam_vibration(ne, EI, rhoA, L)["omega"]; near(w[0], t1, 0.005, "Table 5.2"); near(w[1], t2, 0.005, "Table 5.2")
    near(2 / math.sqrt(rhoA * L), 0.5735, 5e-5, "tip 2/sqrt(rhoAL)")
    r8 = fv.beam_vibration(8, EI, rhoA, L)
    for j, t in enumerate((0.5735, 0.5736, 0.5742, 0.5760)):
        near(r8["D"][-2, j], t, 5e-5, "8-element tips")
    prev = None
    for ne, t, rt in ((1, 4.75e-3, None), (2, 4.83e-4, 9.8), (4, 3.27e-5, 14.8), (8, 2.08e-6, 15.7), (16, 1.31e-7, 15.9)):
        e = fv.beam_vibration(ne, EI, rhoA, L)["omega"][0] / ex[0] - 1
        near(e / t, 1, 0.006, f"beam error {ne}")
        if rt: near(prev / e, rt, 0.05, f"beam ratio {ne}")
        prev = e
    prev = None
    for ne, t, rt in ((1, 1.03e-1, None), (2, 2.59e-2, 3.97), (4, 6.44e-3, 4.02), (8, 1.61e-3, 4.01), (16, 4.02e-4, 4.00)):
        e = fv.bar_vibration(ne, E * A, rhoA, L)["omega"][0] / 637.0420264 - 1
        near(e / t, 1, 0.006, f"bar error {ne}")
        if rt: near(prev / e, rt, 0.005, f"bar ratio {ne}")
        prev = e
    # Example 1: row check
    d = np.round(u[:, 0], 4); Kr = np.round(r["Kr"] / 1e4, 2) * 1e4; Mr = np.round(r["Mr"], 3)
    near(Kr[2] @ d, 1024, 0.5, "row 3 K d"); near(Mr[2] @ d, 2.414, 5e-4, "row 3 M d"); near((Kr[2] @ d) / (Mr[2] @ d), 424, 0.5, "row 3 lambda")
    # Worked Example 5.3
    fr = fv.frame_vibration(**fv.we53_model(8.33e-6))
    for v, t, tol in zip(fr["lam"], (431.78, 49046.7, 203308, 770365, 2686152), (0.005, 0.05, 0.5, 0.5, 0.5)):
        near(v, t, tol, "lambda (5.104)")
    for v, t in zip(fr["omega"], (20.78, 221.46, 450.90, 877.70, 1638.95)):
        near(v, t, 0.005, "omega (5.105)")
    for v, t in zip(fr["f"], (3.31, 35.25, 71.76, 139.69, 260.85)):
        near(v, t, 0.005, "f (5.106)")
    for (i, j), t in {(0, 0): 39.300, (0, 3): 19.650, (1, 1): 43.791, (1, 2): 9.264, (1, 4): 15.159, (1, 5): -5.474, (2, 2): 2.526, (2, 4): 5.474, (2, 5): -1.895}.items():
        near(fr["m_loc"][0][i, j], t, 5e-4, "[m'1]")
    for (i, j), t in {(0, 0): 43.791, (0, 2): -9.264, (0, 3): 15.159, (0, 5): 5.474, (1, 1): 39.300, (3, 5): 9.264}.items():
        near(fr["m"][0][i, j], t, 5e-4, "[m1]")
    k3 = fr["k_loc"][2] / 1e6
    for (i, j), t in {(0, 0): 2000, (3, 3): 2000, (1, 1): 19.99, (1, 2): 10.00, (2, 2): 6.66, (2, 5): 3.33}.items():
        near(k3[i, j], t, 0.005, "[k'3]")
    fT = fv.frame_vibration(**fv.we53_model(0.1 ** 4 / 12))
    for v, t in zip(fT["f"], (3.31, 35.25, 71.78, 139.72, 260.90)):
        near(v, t, 0.005, "Table 5.4 FEM")
    for ns, row in ((2, (3.31, 35.09, 71.02, 124.14, 230.72)), (8, (3.31, 35.08, 70.97, 123.55, 228.44))):
        for v, t in zip(fv.frame_vibration(**fv.we53_model(0.1 ** 4 / 12), nsub=ns)["f"], row):
            near(v, t, 0.005, f"frame mesh {ns}")
    # Example 2: fixed-fixed floor beam
    EI2, rA2, L2 = 200e6 * 3.0e-4, 0.6, 8.0
    r2 = fv.beam_vibration(2, EI2, rA2, L2, ("fixed", "fixed"))
    near(r2["Kr"][0, 0], 22500, 1e-6, "K33"); near(r2["Kr"][1, 1], 120000, 1e-6, "K44"); near(r2["Kr"][0, 1], 0, 1e-9, "K34")
    near(r2["Mr"][0, 0], 1.7829, 5e-5, "M33"); near(r2["Mr"][1, 1], 0.7314, 5e-5, "M44"); near(r2["Mr"][0, 1], 0, 1e-12, "M34")
    near(r2["lam"][0], 12620, 0.5, "lam1"); near(r2["lam"][1], 164063, 0.5, "lam2")
    near(r2["omega"][0], 112.34, 0.005, "w1"); near(r2["omega"][1], 405.05, 0.005, "w2"); near(r2["f"][0], 17.88, 0.005, "f1"); near(r2["f"][1], 64.47, 0.005, "f2")
    near(math.sqrt(420 * 24 / 312), 5.6840, 5e-5, "5.6840"); near(math.sqrt(EI2 / (rA2 * 4 ** 4)), 19.764, 5e-4, "19.764")
    s2 = math.sqrt(EI2 / (rA2 * L2 ** 4)); near(s2, 4.9411, 5e-5, "4.9411")
    e2 = fv.exact_beam(("fixed", "fixed"), EI2, rA2, L2, 2); bff = fv.beta_L(("fixed", "fixed"), 2)
    near(bff[0], 4.7300, 5e-5, "4.7300"); near(bff[1], 7.8532, 5e-5, "7.8532")
    near(e2[0], 110.55, 0.005, "exact w1"); near(e2[1], 304.73, 0.005, "exact w2"); near(e2[0] / 2 / math.pi, 17.59, 0.005, "exact f1"); near(e2[1] / 2 / math.pi, 48.50, 0.005, "exact f2")
    near(100 * (r2["omega"][0] / e2[0] - 1), 1.62, 0.005, "+1.62%"); near(100 * (r2["omega"][1] / e2[1] - 1), 32.9, 0.05, "+32.9%")
    near(1000 / 60, 16.67, 0.005, "machine"); near(1000 / 60 / (e2[0] / 2 / math.pi), 0.95, 0.005, "ratio")
    for ne, t1, t2 in ((2, 17.88, 64.47), (4, 17.62, 48.95), (8, 17.60, 48.53), (16, 17.59, 48.50)):
        f = fv.beam_vibration(ne, EI2, rA2, L2, ("fixed", "fixed"))["f"]; near(f[0], t1, 0.005, f"Ex 2 {ne} f1"); near(f[1], t2, 0.005, f"Ex 2 {ne} f2")
    # Example 3: L-frame
    E3, A3, I3, rho3 = 200e6, 0.01, 2.0e-4, 7.85
    mdl = dict(nodes=[(0, 0), (0, 4), (6, 4)], members=[(1, 2), (2, 3)], E=E3, A=A3, I=I3, rho=rho3, fixed=[1, 2, 3, 7, 8, 9])
    f3 = fv.frame_vibration(**mdl)
    kc, mc, kb, mb = f3["k"][0][3:, 3:], f3["m"][0][3:, 3:], f3["k"][1][:3, :3], f3["m"][1][:3, :3]
    for (i, j), t in {(0, 0): 7500, (1, 1): 500000, (0, 2): 15000, (2, 2): 40000}.items():
        near(kc[i, j], t, 1e-6, "column k")
    for (i, j), t in {(0, 0): 0.11663, (1, 1): 0.10467, (0, 2): 0.06579, (2, 2): 0.04785}.items():
        near(mc[i, j], t, 5e-6, "column m")
    for (i, j), t in {(0, 0): 333333, (1, 1): 2222.2, (1, 2): 6666.7, (2, 2): 26666.7}.items():
        near(kb[i, j], t, 0.5, "beam k")
    for (i, j), t in {(0, 0): 0.15700, (1, 1): 0.17494, (1, 2): 0.14803, (2, 2): 0.16149}.items():
        near(mb[i, j], t, 5e-6, "beam m")
    for (i, j), t in {(0, 0): 340833, (1, 1): 502222, (0, 2): 15000, (1, 2): 6666.7, (2, 2): 66666.7}.items():
        near(f3["Kr"][i, j], t, 0.5, "[K] at B")
    for (i, j), t in {(0, 0): 0.27363, (1, 1): 0.27961, (0, 2): 0.06579, (1, 2): 0.14803, (2, 2): 0.20933}.items():
        near(f3["Mr"][i, j], t, 5e-6, "[M] at B")
    for v, t in zip(f3["omega"], (549.14, 1133.99, 1817.38)):
        near(v, t, 0.005, "Ex 3 omega")
    for v, t in zip(f3["f"], (87.40, 180.48, 289.24)):
        near(v, t, 0.005, "Ex 3 f")
    tab = ((0.019, 0.091, 1), (1, -0.204, -0.159), (0.314, 1, -0.874))
    for j, col in enumerate(tab):
        dd = f3["D"][3:6, j]; dd = dd / dd[np.argmax(np.abs(dd))]
        for v, t in zip(dd, col):
            near(v, t, 5e-4, f"Ex 3 mode {j + 1}")
    near(math.sqrt(f3["Kr"][2, 2] / f3["Mr"][2, 2]), 564.3, 0.05, "Rayleigh"); near(100 * (564.3326 / f3["omega"][0] - 1), 2.8, 0.05, "+2.8%")
    for ns, t1, t2 in ((1, 87.40, 180.48), (2, 58.15, 122.54), (4, 57.52, 120.75), (8, 57.47, 120.61), (16, 57.47, 120.60)):
        f = fv.frame_vibration(**mdl, nsub=ns)["f"]; near(f[0], t1, 0.005, f"Ex 3 mesh {ns}"); near(f[1], t2, 0.005, f"Ex 3 mesh {ns}")
    s6 = math.sqrt(E3 * I3 / (rho3 * A3 * 6 ** 4))
    near(fv.beta_L(("fixed", "pinned"), 1)[0] ** 2, 15.418, 5e-4, "15.418"); near(fv.beta_L(("fixed", "fixed"), 1)[0] ** 2, 22.373, 5e-4, "22.373")
    near(fv.exact_beam(("fixed", "pinned"), E3 * I3, rho3 * A3, 6.0, 1)[0], 305.7, 0.05, "fixed-pinned 6 m"); near(fv.exact_beam(("fixed", "fixed"), E3 * I3, rho3 * A3, 6.0, 1)[0], 443.6, 0.05, "fixed-fixed 6 m")
    print("numbers checked against code/fe_vibration.py")


if __name__ == "__main__":
    check_numbers()
    out = pathlib.Path(__file__).parent / "eqs_vib"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    # MathJax draws the rules of an array (\hline, |) as <line> elements styled only by its own CSS, which the page does
    # not load: give them a stroke here so that the table rules show (currentColor follows the light or dark theme)
    for f in out.glob("*.svg"):
        t = f.read_text()
        if "<line data-line" in t and 'stroke="currentColor"' not in t:
            f.write_text(t.replace("<line data-line", '<line stroke="currentColor" stroke-width="60" data-line'))
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
