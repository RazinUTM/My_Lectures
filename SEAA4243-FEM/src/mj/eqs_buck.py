"""LaTeX sources for Eigenproblems, Part 1 (Week 6): buckling of beams and columns
(text: Mohd Yassin et al., MSNM 2018, Sections 5.1-5.2 and 5.5).

Names: k_* notes, x1_* / x2_* / x3_* the three worked examples, d_* slides only. Worked Example 5.2 uses k_we_*.
Signs: P positive in COMPRESSION; the eigenproblem is written ([K] - P[KG]){D} = 0 (the text prints a plus sign,
a slip: see code/fe_buckling.py). Beam signs as Week 3: w and q up +, M sagging + = EI d^2w/dx^2, V = dM/dx.
Every number is printed by code/fe_buckling.py; check_numbers() below recomputes the typed ones and stops on a mismatch.
Run: python3 eqs_buck.py  (needs `npm ci` in this folder once).
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from eqlib import render

EQS = [
 # ---------------- n1: ungoverned by the loads -----------------------------------------------------
 ("k_static", r"\underbrace{[K]\{D\}=\{R\}}_{\text{statics: the load governs }\{D\}}\qquad\longrightarrow\qquad\underbrace{[K]\{D\}=\{0\}\ \text{ with a parameter in }[K]}_{\text{eigenproblem: nothing governs the amplitude}}"),
 ("k_eig", r"\big([A]-\lambda[B]\big)\{d\}=\{0\}\qquad\lambda=\text{eigenvalue},\quad \{d\}=\text{eigenvector}"),
 ("k_table", r"\begin{array}{l|c|c}&\text{free vibration (Week 7)}&\text{buckling (this week)}\\\hline [A]&[K]\ \text{stiffness}&[K]\ \text{stiffness}\\ [B]&[M]\ \text{mass}&[K_G]\ \text{stress stiffness}\\ \lambda&\omega^2\ \text{(natural frequency)}^2&P\ \text{buckling load}\\ \{d\}&\text{mode shape}&\text{buckling mode}\\\hline \text{statement}&\big([K]-\omega^2[M]\big)\{d\}=\{0\}&\big([K]-P[K_G]\big)\{d\}=\{0\}\end{array}"),
 ("k_trivial", r"\begin{aligned}&\big([A]-\lambda[B]\big)\{d\}=\{0\}:\\[2pt] &\quad\{d\}=\{0\}\quad\ \ \text{trivial (no deformation)}\\[2pt] &\quad\big|[A]-\lambda[B]\big|=0\quad\ \ \text{non-trivial}\end{aligned}"),
 ("k_poly", r"\begin{aligned}4\times4:&\quad \lambda^4+\Phi_4\lambda^3+\Phi_3\lambda^2+\Phi_2\lambda+\Phi_1=0\\ n\times n:&\quad \lambda^n+\Phi_n\lambda^{n-1}+\cdots+\Phi_1=0\end{aligned}"),
 ("k_short", r"\begin{aligned}&\underbrace{d_1,\ d_2,\ \ldots,\ d_n,\ \lambda}_{n+1\ \text{unknowns}}\qquad \underbrace{\big([A]-\lambda[B]\big)\{d\}=\{0\}}_{n\ \text{equations}}\\[4pt] &\Rightarrow\quad \text{one equation short: set one } d_k=1\end{aligned}"),

 # ---------------- n2: the ODE with a constant axial load -----------------------------------------------
 ("k_equil_v", r"\sum F_y=0:\quad V+q\,dx-(V+dV)=0\qquad\Rightarrow\qquad \frac{dV}{dx}=q"),
 ("k_equil_m", r"\begin{aligned}\sum M_n=0:&\quad -M+(M+dM)-V\,dx-q\,\frac{dx^2}{2}+P\,dw=0\\ \Rightarrow&\quad \frac{dM}{dx}+P\,\frac{dw}{dx}=V\end{aligned}"),
 ("k_M2", r"\frac{d^2M}{dx^2}+P\,\frac{d^2w}{dx^2}=q"),
 ("k_curv", r"M=EI\,\frac{d^2w}{dx^2}"),
 ("k_ode", r"EI\,\frac{d^4w}{dx^4}+P\,\frac{d^2w}{dx^2}=q"),
 ("k_ode0", r"EI\,\frac{d^4w}{dx^4}+P\,\frac{d^2w}{dx^2}=0"),
 ("k_text_signs", r"\begin{aligned}&\text{text, with }w\text{ and }q\text{ down (Fig. 5.5):}\\ &\quad\frac{dV}{dx}=-q\ \ (5.66),\qquad \frac{dM}{dx}-P\frac{dw}{dx}=V\ \ (5.67)\\ &\quad EI\,\frac{d^2w}{dx^2}=-M\ \ (5.69)\qquad\Rightarrow\qquad\text{the same (5.70)}\end{aligned}"),
 ("k_gen", r"k^2=\frac{P}{EI}:\quad \frac{d^4w}{dx^4}+k^2\frac{d^2w}{dx^2}=0\ \Rightarrow\ w=a_1\sin kx+a_2\cos kx+a_3x+a_4"),
 ("k_pp", r"\begin{aligned}w(0)=\frac{d^2w}{dx^2}\bigg|_{x=0}=0\ &\Rightarrow\ a_2=a_4=0\\ w(L)=\frac{d^2w}{dx^2}\bigg|_{x=L}=0\ &\Rightarrow\ a_3=0,\quad a_1\sin kL=0\end{aligned}"),
 ("k_euler_n", r"\begin{aligned}a_1\neq0:&\quad \sin kL=0\ \Rightarrow\ kL=n\pi\ \Rightarrow\ P_n=\frac{n^2\pi^2EI}{L^2}\\ &\quad w_n=a_1\sin\frac{n\pi x}{L}\qquad(a_1\ \text{any value})\end{aligned}"),

 # ---------------- n3: Galerkin, [k] and [kG] -------------------------------------------------------------
 ("k_interp", r"w(x)=N_1d_1+N_2d_2+N_3d_3+N_4d_4=N_j\,d_j"),
 ("k_N", r"\begin{aligned}N_1&=1-\frac{3x^2}{L^2}+\frac{2x^3}{L^3}, &\qquad N_2&=x-\frac{2x^2}{L}+\frac{x^3}{L^2}\\[4pt] N_3&=\frac{3x^2}{L^2}-\frac{2x^3}{L^3}, &\qquad N_4&=-\frac{x^2}{L}+\frac{x^3}{L^2}\end{aligned}"),
 ("k_resid", r"EI\,\frac{d^4(N_jd_j)}{dx^4}+P\,\frac{d^2(N_jd_j)}{dx^2}\neq0"),
 ("k_weight", r"\int_0^L N_i\left(EI\,\frac{d^4N_j}{dx^4}+P\,\frac{d^2N_j}{dx^2}\right)dx\;d_j=0\qquad i=1,2,3,4"),
 ("k_ibp4", r"\begin{aligned}\int_0^L N_i\,EI\,\frac{d^4N_j}{dx^4}\,dx&=\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\\&\quad+\Big[N_i\,EI\,\frac{d^3N_j}{dx^3}-\frac{dN_i}{dx}\,EI\,\frac{d^2N_j}{dx^2}\Big]_0^L\end{aligned}"),
 ("k_ibpP", r"\int_0^L N_i\,P\,\frac{d^2N_j}{dx^2}\,dx=\Big[N_i\,P\,\frac{dN_j}{dx}\Big]_0^L\;{\color{#8C1D2F}-}\;P\int_0^L\frac{dN_i}{dx}\frac{dN_j}{dx}\,dx"),
 ("k_weak", r"\begin{aligned}&\left(\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\;{\color{#8C1D2F}-}\;P\int_0^L\frac{dN_i}{dx}\frac{dN_j}{dx}\,dx\right)d_j\\ &\qquad=-\Big[N_i\Big(EI\,\frac{d^3w}{dx^3}+P\frac{dw}{dx}\Big)-\frac{dN_i}{dx}\,EI\,\frac{d^2w}{dx^2}\Big]_0^L\end{aligned}"),
 ("k_eig_el", r"\big([k]-P[k_G]\big)\{d\}=\{0\}"),
 ("k_kdef", r"[k]=k_{ij}=\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx=\frac{EI}{L^3}\begin{bmatrix}12&6L&-12&6L\\6L&4L^2&-6L&2L^2\\-12&-6L&12&-6L\\6L&2L^2&-6L&4L^2\end{bmatrix}"),
 ("k_kGdef", r"[k_G]=k_{G\,ij}=\int_0^L\frac{dN_i}{dx}\,\frac{dN_j}{dx}\,dx"),
 ("k_kG13", r"\begin{aligned}k_{G13}&=\int_0^L\frac{d}{dx}\Big(1-\frac{3x^2}{L^2}+\frac{2x^3}{L^3}\Big)\,\frac{d}{dx}\Big(\frac{3x^2}{L^2}-\frac{2x^3}{L^3}\Big)dx\\ &=\int_0^L\Big(-\frac{6x}{L^2}+\frac{6x^2}{L^3}\Big)\Big(\frac{6x}{L^2}-\frac{6x^2}{L^3}\Big)dx\\ &=-\frac{36}{L^6}\int_0^L x^2(L-x)^2\,dx=-\frac{36}{L^6}\cdot\frac{L^5}{30}=-\frac{36}{30L}\end{aligned}"),
 ("k_kG", r"[k_G]=\frac{1}{30L}\begin{bmatrix}36&3L&-36&3L\\3L&4L^2&-3L&-L^2\\-36&-3L&36&-3L\\3L&-L^2&-3L&4L^2\end{bmatrix}"),
 ("k_units", r"k_{11}=\frac{12EI}{L^3}\ \Big[\frac{\mathrm{kN}}{\mathrm{m}}\Big],\qquad P\,k_{G11}=\frac{36P}{30L}\ \Big[\frac{\mathrm{kN}}{\mathrm{m}}\Big]"),
 ("k_we_k", r"[k]^1=[k]^2=\begin{bmatrix}4.00&4.00&-4.00&4.00\\4.00&5.33&-4.00&2.67\\-4.00&-4.00&4.00&-4.00\\4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("k_we_kG", r"[k_G]^1=[k_G]^2=\begin{bmatrix}0.600&0.100&-0.600&0.100\\0.100&0.267&-0.100&-0.067\\-0.600&-0.100&0.600&-0.100\\0.100&-0.067&-0.100&0.267\end{bmatrix}"),

 # ---------------- n4: the eigenproblem -----------------------------------------------------------------
 ("k_eigK", r"\big([K]-P[K_G]\big)\{D\}=\{0\}\qquad\Rightarrow\qquad \big|[K]-P[K_G]\big|=0"),
 ("k_one", r"\theta_1,\ \theta_2\ \text{free}:\qquad [K]=\frac{EI}{L}\begin{bmatrix}4&2\\2&4\end{bmatrix},\qquad [K_G]=\frac{L}{30}\begin{bmatrix}4&-1\\-1&4\end{bmatrix}"),
 ("k_one_det", r"\begin{aligned}\mu=\frac{PL^2}{30EI}:\quad &\begin{vmatrix}4-4\mu&2+\mu\\2+\mu&4-4\mu\end{vmatrix}=(4-4\mu)^2-(2+\mu)^2=0\\ \Rightarrow\quad &4-4\mu=\pm(2+\mu)\end{aligned}"),
 ("k_one_P", r"\begin{aligned}\mu=\tfrac25:&\quad P_1=\frac{12EI}{L^2},\ \ \{\theta_1,\theta_2\}=\{1,-1\}, & &\text{exact }\pi^2=9.87\ (+21.6\%)\\ \mu=2:&\quad P_2=\frac{60EI}{L^2},\ \ \{\theta_1,\theta_2\}=\{1,\ 1\}, & &\text{exact }4\pi^2=39.5\ (+52.0\%)\end{aligned}"),
 ("k_amp", r"\begin{aligned}&\big([K]-P[K_G]\big)\{D\}=\{R\}:\qquad \frac{w}{w_0}\approx\frac{1}{1-P/P_{cr}}\\ &\frac{\big|[K]-P[K_G]\big|}{\big|[K]\big|}=\Big(1-\frac{P}{P_1}\Big)\Big(1-\frac{P}{P_2}\Big)\cdots\Big(1-\frac{P}{P_n}\Big)\end{aligned}"),
 ("k_amp_n", r"\begin{array}{c|ccc}P/P_{cr}&0.5&0.95&0.98\\\hline w/w_0\ \text{exact}&2.004&20.07&50.19\\ w/w_0\ \text{2 elements}&1.988&17.56&36.71\\ 1/(1-P/P_{cr})&2&20&50\end{array}"),

 # ---------------- n5: Worked Example 5.2 ----------------------------------------------------------------
 ("k_we_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad I=\frac{0.2^4}{12}=1.3333\times10^{-4}\ \mathrm{m^4}\\ &EI=26\,666.7\ \mathrm{kN\,m^2},\quad L=4\ \mathrm{m},\quad L_e=2\ \mathrm{m}\end{aligned}"),
 ("k_we_KG", r"[K_G]=\begin{bmatrix}0.600&0.100&-0.600&0.100&0&0\\0.100&0.267&-0.100&-0.067&0&0\\-0.600&-0.100&1.200&0&-0.600&0.100\\0.100&-0.067&0&0.533&-0.100&-0.067\\0&0&-0.600&-0.100&0.600&-0.100\\0&0&0.100&-0.067&-0.100&0.267\end{bmatrix}"),
 ("k_we_K", r"[K]=\begin{bmatrix}4.00&4.00&-4.00&4.00&0&0\\4.00&5.33&-4.00&2.67&0&0\\-4.00&-4.00&8.00&0&-4.00&4.00\\4.00&2.67&0&10.67&-4.00&2.67\\0&0&-4.00&-4.00&4.00&-4.00\\0&0&4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("k_we_red", r"\begin{aligned}D_1=D_5=0:\quad &\left(\begin{bmatrix}5.33&-4.00&2.67&0\\-4.00&8.00&0&4.00\\2.67&0&10.67&2.67\\0&4.00&2.67&5.33\end{bmatrix}\times10^{4}\right.\\ &\qquad\left.-\,P\begin{bmatrix}0.267&-0.100&-0.067&0\\-0.100&1.200&0&0.100\\-0.067&0&0.533&-0.067\\0&0.100&-0.067&0.267\end{bmatrix}\right)\begin{Bmatrix}D_2\\D_3\\D_4\\D_6\end{Bmatrix}=\begin{Bmatrix}0\\0\\0\\0\end{Bmatrix}\end{aligned}"),
 ("k_we_P", r"P=\begin{Bmatrix}16\,573.1\\80\,000.0\\214\,538\\400\,000\end{Bmatrix}\mathrm{kN}=\begin{Bmatrix}1.66\times10^{4}\\8.00\times10^{4}\\2.15\times10^{5}\\4.00\times10^{5}\end{Bmatrix}\mathrm{kN}"),
 ("k_we_poly", r"P^4-7.1111\times10^{5}P^3+1.4649\times10^{11}P^2-9.1022\times10^{15}P+1.1378\times10^{20}=0"),
 ("k_we_modes", r"\begin{array}{c|cccc}\{D_2,\ D_3,\ D_4,\ D_6\}&\text{mode 1}&\text{mode 2}&\text{mode 3}&\text{mode 4}\\\hline D_2=\theta_1&1&1&1&1\\ D_3=w_2&1.2757&0&-0.2090&0\\ D_4=\theta_2&0&-1&0&1\\ D_6=\theta_3&-1&1&-1&1\end{array}"),
 ("k_we_anti", r"\begin{aligned}D_3=w_2=0:\quad P_2&=\frac{12EI}{L_e^2}=\frac{12(26\,666.7)}{2^2}=80\,000\ \mathrm{kN}\\ P_4&=\frac{60EI}{L_e^2}=\frac{60(26\,666.7)}{2^2}=400\,000\ \mathrm{kN}\end{aligned}"),
 ("k_t53", r"\begin{array}{c|ccc|c}P\ (\mathrm{kN})&2\ \text{elements}&4\ \text{elements}&8\ \text{elements}&\text{exact } n^2\pi^2EI/L^2\\\hline \text{mode 1}&16\,573&16\,458&16\,450&16\,449\\ \text{mode 2}&80\,000&66\,292&65\,831&65\,797\\ \text{mode 3}&214\,538&152\,974&148\,414&148\,044\\ \text{mode 4}&400\,000&320\,000&265\,169&263\,189\end{array}"),
 ("k_we_euler", r"P_{cr}=\frac{\pi^2EI}{L^2}=\frac{\pi^2(26\,666.7)}{4^2}=16\,449.3\ \mathrm{kN}\qquad P_1=16\,573.1\ \mathrm{kN}\ \ (+0.75\%)"),

 # ---------------- n6: Euler, effective length, convergence -------------------------------------------------
 ("k_euler", r"P_{cr}=\frac{\pi^2EI}{(KL)^2},\qquad L_{eff}=KL\ \ \text{(effective length)}"),
 ("k_conv", r"\begin{array}{c|c|c}\text{elements}&(P_1^{FE}-P_1)/P_1&\text{ratio}\\\hline 1&2.16\times10^{-1}&\\ 2&7.52\times10^{-3}&28.7\\ 4&5.12\times10^{-4}&14.7\\ 8&3.28\times10^{-5}&15.6\\ 16&2.06\times10^{-6}&15.9\end{array}"),
 ("k_h4", r"\text{error}\ \propto\ h^{4}:\ \ \text{halve }h,\ \text{error}\div2^4=16;\qquad P^{FE}_n\ \geq\ P_n"),
 ("k_next", r"\text{Week 7:}\quad \big([K]-\omega^2[M]\big)\{D\}=\{0\},\quad [M]\ \text{in place of}\ [K_G]"),

 # ---------------- Example 1: Worked Example 5.2 checks -----------------------------------------------------
 ("x1_check", r"\begin{aligned}&\mathtt{eig}([K],[K_G])\ \text{solves}\ [K]\{D\}=P[K_G]\{D\}\ \Rightarrow\ P>0\ \text{(compression)}\\ &\text{with the text's }{+}P:\quad P=-1.66\times10^{4},\ -8.00\times10^{4},\ \ldots\ \text{(tension: wrong)}\end{aligned}"),
 ("x1_row1", r"\begin{aligned}\text{row 1, mode 2 }\{1,0,-1,1\}:\quad &(5.33\times10^{4}-0.267P)(1)+(2.67\times10^{4}+0.067P)(-1)=0\\ &2.67\times10^{4}-0.333P=0\ \Rightarrow\ P=80\,000\ \mathrm{kN}\end{aligned}"),

 # ---------------- Example 2: a fixed-free column, one element by hand -----------------------------------
 ("x2_data", r"E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad I=8.0\times10^{-5}\ \mathrm{m^4},\quad EI=16\,000\ \mathrm{kN\,m^2},\quad L=5\ \mathrm{m}"),
 ("x2_held", r"\begin{aligned}&\text{node 1 fixed: } d_1=w_1=0,\quad d_2=\theta_1=0\\ &\text{node 2 free: } d_3=w_2,\quad d_4=\theta_2\ \text{unknown}\end{aligned}"),
 ("x2_red", r"\begin{aligned}{[K]}&=\frac{EI}{L^3}\begin{bmatrix}12&-6L\\-6L&4L^2\end{bmatrix}=\begin{bmatrix}1536&-3840\\-3840&12\,800\end{bmatrix}\\[4pt] {[K_G]}&=\frac{1}{30L}\begin{bmatrix}36&-3L\\-3L&4L^2\end{bmatrix}=\begin{bmatrix}0.240&-0.100\\-0.100&0.667\end{bmatrix}\end{aligned}"),
 ("x2_det", r"\begin{aligned}&(1536-0.240P)(12\,800-0.667P)-(-3840+0.100P)^2=0\\ &0.150\,P^2-3328\,P+4\,915\,200=0\quad\Rightarrow\quad P^2-22\,186.7\,P+3.2768\times10^{7}=0\end{aligned}"),
 ("x2_P", r"\begin{aligned}P&=\frac{22\,186.7\mp\sqrt{22\,186.7^2-4(3.2768\times10^{7})}}{2}=\frac{22\,186.7\mp19\,004.6}{2}\\ P_1&=1591.0\ \mathrm{kN},\qquad P_2=20\,595.7\ \mathrm{kN}\end{aligned}"),
 ("x2_mode", r"\begin{aligned}\text{row 1 at }P_1:\quad &(1536-0.240P_1)\,w_2+(-3840+0.100P_1)\,\theta_2=0\\ \Rightarrow\quad &\{w_2,\theta_2\}=\{1,\ 0.3136\ \mathrm{m^{-1}}\}\end{aligned}"),
 ("x2_exact", r"\begin{aligned}&P_{cr}=\frac{\pi^2EI}{(2L)^2}=\frac{\pi^2(16\,000)}{10^2}=1579.1\ \mathrm{kN},\qquad P_1=1591.0\ \mathrm{kN}\ (+0.75\%)\\ &w=1-\cos\frac{\pi x}{2L}:\quad \frac{\theta_2}{w_2}=\frac{\pi}{2L}=0.3142\ \mathrm{m^{-1}}\end{aligned}"),
 ("x2_mesh", r"\begin{array}{c|ccc|c}&1\ \text{el.}&2\ \text{el.}&4\ \text{el.}&\text{exact}\\\hline P_1\ (\mathrm{kN})&1591.0&1579.9&1579.2&1579.1\\ P_2\ (\mathrm{kN})&20\,595.7&14\,685.5&14\,247.7&14\,212.2\end{array}"),

 # ---------------- Example 3: a fixed-fixed column of two elements (Exercise 5.2) -------------------------
 ("x3_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad I=5.0\times10^{-5}\ \mathrm{m^4}\\ &EI=10\,000\ \mathrm{kN\,m^2},\quad L=6\ \mathrm{m},\quad L_e=3\ \mathrm{m}\end{aligned}"),
 ("x3_slips", r"\begin{aligned}&\text{printed }(L=1,\ EI=1):\quad k_{24}=4\to2,\quad k_{G24}=1\to-1,\quad k_{G42}=-12\to-1\\ &\text{and the printed }[k_G]\ \text{lacks the factor}\ \tfrac{1}{30L}\end{aligned}"),
 ("x3_k", r"[k]=\frac{EI}{L_e^3}\begin{bmatrix}12&6L_e&-12&6L_e\\&4L_e^2&-6L_e&2L_e^2\\&&12&-6L_e\\ \text{sym.}&&&4L_e^2\end{bmatrix}=\begin{bmatrix}4444.4&6666.7&-4444.4&6666.7\\6666.7&13\,333.3&-6666.7&6666.7\\-4444.4&-6666.7&4444.4&-6666.7\\6666.7&6666.7&-6666.7&13\,333.3\end{bmatrix}"),
 ("x3_kG", r"[k_G]=\frac{1}{30L_e}\begin{bmatrix}36&3L_e&-36&3L_e\\&4L_e^2&-3L_e&-L_e^2\\&&36&-3L_e\\ \text{sym.}&&&4L_e^2\end{bmatrix}=\begin{bmatrix}0.4&0.1&-0.4&0.1\\0.1&0.4&-0.1&-0.1\\-0.4&-0.1&0.4&-0.1\\0.1&-0.1&-0.1&0.4\end{bmatrix}"),
 ("x3_red", r"\begin{aligned}K_{33}&=2\,\frac{12EI}{L_e^3}=8888.9, & K_{44}&=2\,\frac{4EI}{L_e}=26\,666.7, & K_{34}&=-\frac{6EI}{L_e^2}+\frac{6EI}{L_e^2}=0\\[4pt] K_{G33}&=2\,\frac{36}{30L_e}=0.8, & K_{G44}&=2\,\frac{4L_e}{30}=0.8, & K_{G34}&=-\frac{3}{30}+\frac{3}{30}=0\end{aligned}"),
 ("x3_P", r"\begin{aligned}&\begin{bmatrix}8888.9-0.8P&0\\0&26\,666.7-0.8P\end{bmatrix}\begin{Bmatrix}D_3\\D_4\end{Bmatrix}=\begin{Bmatrix}0\\0\end{Bmatrix}\\[4pt] &P_1=\frac{10EI}{L_e^2}=11\,111.1\ \mathrm{kN},\quad \{D_3,D_4\}=\{1,0\}\\[2pt] &P_2=\frac{30EI}{L_e^2}=33\,333.3\ \mathrm{kN},\quad \{D_3,D_4\}=\{0,1\}\end{aligned}"),
 ("x3_exact", r"\begin{aligned}P_1&=\frac{\pi^2EI}{(0.5L)^2}=\frac{4\pi^2(10\,000)}{6^2}=10\,966.2\ \mathrm{kN}\ \ (\text{FE }{+}1.32\%)\\ P_2&=\frac{(8.9868)^2EI}{L^2}=22\,434.1\ \mathrm{kN}\ \ (\text{FE }{+}48.6\%)\end{aligned}"),
 ("x3_mesh", r"\begin{array}{c|ccc|c}&2\ \text{el.}&4\ \text{el.}&8\ \text{el.}&\text{exact}\\\hline P_1\ (\mathrm{kN})&11\,111.1&11\,048.7&10\,971.8&10\,966.2\\ P_2\ (\mathrm{kN})&33\,333.3&23\,009.8&22\,480.2&22\,434.1\end{array}"),
]


def check_numbers():
    """Recompute the numbers typed above with code/fe_buckling.py; stop if one disagrees."""
    import math
    import numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
    import fe_buckling as fb

    def near(a, b, tol, what):
        if abs(a - b) > tol:
            raise SystemExit(f"eqs_buck: {what}: typed {b}, code {a}")

    E, I, L = 200e6, 0.2 ** 4 / 12, 4.0
    EI = E * I
    near(EI, 26666.7, 0.05, "EI")
    # one element, pinned-pinned
    r1 = fb.buckling(1, EI, L)
    near(r1["P"][0] * L ** 2 / EI, 12, 1e-9, "12EI/L^2"); near(r1["P"][1] * L ** 2 / EI, 60, 1e-9, "60EI/L^2")
    near(100 * (r1["P"][0] / fb.euler(EI, L) - 1), 21.6, 0.05, "+21.6%"); near(100 * (r1["P"][1] / (4 * fb.euler(EI, L)) - 1), 52.0, 0.05, "+52.0%")
    near(r1["d"][1, 0], -1, 1e-9, "one-element mode 1"); near(r1["d"][1, 1], 1, 1e-9, "one-element mode 2")
    near(math.pi ** 2, 9.87, 0.005, "pi^2"); near(4 * math.pi ** 2, 39.5, 0.05, "4 pi^2")
    # element matrices of Worked Example 5.2
    k, kg = fb.k_beam(EI, 2.0) / 1e4, fb.kG_beam(2.0)
    for (i, j), t in {(0, 0): 4.00, (1, 1): 5.33, (1, 3): 2.67}.items():
        near(k[i, j], t, 0.005, f"k{i+1}{j+1}")
    for (i, j), t in {(0, 0): 0.600, (0, 1): 0.100, (1, 1): 0.267, (1, 3): -0.067, (2, 3): -0.100}.items():
        near(kg[i, j], t, 5e-4, f"kG{i+1}{j+1}")
    near(fb.kG_integrated(2.0)[0, 2], -36 / 60, 1e-12, "kG13 = -36/(30L)")
    ex = fb.buckling(2, EI, L)
    near(ex["K"][3, 3] / 1e4, 10.67, 0.005, "K44"); near(ex["KG"][2, 2], 1.200, 5e-4, "KG33"); near(ex["KG"][3, 3], 0.533, 5e-4, "KG44")
    assert ex["free"] == [1, 2, 3, 5]
    for v, t in zip(ex["P"], (16573.1, 80000.0, 214538, 400000)):
        near(v, t, 0.6 if t > 1e5 else 0.05, "(5.89)")
    for v, t in zip(fb.char_poly(ex["Kr"], ex["KGr"])[1:], (-7.1111e5, 1.4649e11, -9.1022e15, 1.1378e20)):
        near(v / t, 1, 1e-4, "Phi")
    for j, col in enumerate(((1, 1.2757, 0, -1), (1, 0, -1, 1), (1, -0.2090, 0, -1), (1, 0, 1, 1))):
        for v, t in zip(ex["d"][:, j], col):
            near(v, t, 6e-5, f"mode {j + 1}")
    near(12 * EI / 4, 80000, 0.05, "P2"); near(60 * EI / 4, 400000, 0.2, "P4")
    near(fb.euler(EI, L), 16449.3, 0.05, "Pcr"); near(100 * (ex["P"][0] / fb.euler(EI, L) - 1), 0.75, 0.005, "+0.75%")
    pex = fb.exact_loads(("pinned", "pinned"), EI, L, 4)
    t53 = {2: (16573, 80000, 214538, 400000), 4: (16458, 66292, 152974, 320000), 8: (16450, 65831, 148414, 265169)}
    for ne, row in t53.items():
        for v, t in zip(fb.buckling(ne, EI, L)["P"][:4], row):
            near(v, t, 0.5, f"Table 5.3, {ne} el")
    for v, t in zip(pex, (16449, 65797, 148044, 263189)):
        near(v, t, 0.5, "Table 5.3 exact")
    # amplification under a lateral load (uniform q, pinned-pinned): exact closed form and two elements
    def amp_exact(r):
        P = r * fb.euler(EI, L); kk = math.sqrt(P / EI)
        return (1 / (P * kk ** 2) * (1 / math.cos(kk * L / 2) - 1) - L ** 2 / (8 * P)) / (5 * L ** 4 / (384 * EI))

    def amp_fe(ne, r):
        K, KG, _, Le = fb.assemble(ne, EI, L)
        R = np.zeros(K.shape[0])
        for e in range(ne):
            R[2 * e:2 * e + 4] += np.array([Le / 2, Le ** 2 / 12, Le / 2, -Le ** 2 / 12])
        fr = fb.free_dofs(ne, ("pinned", "pinned")); Kr, KGr = K[np.ix_(fr, fr)], KG[np.ix_(fr, fr)]
        D = np.linalg.solve(Kr - r * fb.euler(EI, L) * KGr, R[fr]); D0 = np.linalg.solve(Kr, R[fr])
        m = fr.index(2 * (ne // 2))
        return D[m] / D0[m]
    for r, te, t2 in ((0.5, 2.004, 1.988), (0.95, 20.07, 17.56), (0.98, 50.19, 36.71)):
        near(amp_exact(r), te, 0.006, f"exact amplification {r}"); near(amp_fe(2, r), t2, 0.006, f"2-element amplification {r}")
        near(amp_fe(64, r), amp_exact(r), 1e-3 * amp_exact(r), "closed form against a fine mesh")
    # n6: the four columns
    for ends, z1, K, pe, p8 in ((("pinned", "pinned"), 3.1416, 1, 16449.3, 16449.9), (("fixed", "free"), 1.5708, 2, 4112.34, 4112.34),
                                (("fixed", "pinned"), 4.4934, 0.6992, 33651.2, 33655.8), (("fixed", "fixed"), 6.2832, 0.5, 65797.4, 65831.1)):
        near(fb.exact_z(ends, 1)[0], z1, 5e-5, f"z1 {ends}"); near(fb.effective_length_factor(ends), K, 5e-5, f"K {ends}")
        near(fb.exact_loads(ends, EI, L, 1)[0], pe, 0.006 if pe < 1e4 else 0.06, f"exact P1 {ends}")
        near(fb.buckling(8, EI, L, ends)["P"][0], p8, 0.006 if pe < 1e4 else 0.06, f"FE P1 {ends}")
    for ne, t in zip((1, 2, 4, 8, 16), (2.16e-1, 7.52e-3, 5.12e-4, 3.28e-5, 2.06e-6)):
        near(fb.buckling(ne, EI, L)["P"][0] / fb.euler(EI, L) - 1, t, 0.006 * t, f"error {ne} el")
    errs = [fb.buckling(ne, EI, L)["P"][0] / fb.euler(EI, L) - 1 for ne in (1, 2, 4, 8, 16)]
    for k, t in enumerate((28.7, 14.7, 15.6, 15.9)):
        near(errs[k] / errs[k + 1], t, 0.05, "error ratio")
    # Example 2: fixed-free, one element
    EI2, L2 = 200e6 * 8.0e-5, 5.0
    r = fb.buckling(1, EI2, L2, ("fixed", "free"))
    for (i, j), t in {(0, 0): 1536, (0, 1): -3840, (1, 1): 12800}.items():
        near(r["Kr"][i, j], t, 1e-6, "Example 2 [K]")
    for (i, j), t in {(0, 0): 0.240, (0, 1): -0.100, (1, 1): 0.667}.items():
        near(r["KGr"][i, j], t, 5e-4, "Example 2 [KG]")
    Kr, Gr = r["Kr"], r["KGr"]
    a2, a1, a0 = np.linalg.det(Gr), -(Kr[0, 0] * Gr[1, 1] + Kr[1, 1] * Gr[0, 0] - 2 * Kr[0, 1] * Gr[0, 1]), np.linalg.det(Kr)
    near(a2, 0.150, 1e-9, "a2"); near(a1, -3328, 1e-6, "a1"); near(a0, 4915200, 1e-3, "a0")
    phi = fb.char_poly(Kr, Gr)
    near(phi[1], -22186.7, 0.05, "Phi2"); near(phi[2] / 3.2768e7, 1, 1e-6, "Phi1")
    near(math.sqrt(phi[1] ** 2 - 4 * phi[2]), 19004.6, 0.05, "sqrt")
    near(r["P"][0], 1591.0, 0.05, "P1"); near(r["P"][1], 20595.7, 0.05, "P2"); near(r["d"][1, 0], 0.3136, 5e-5, "theta2/w2")
    near(fb.euler(EI2, L2, 2.0), 1579.1, 0.05, "Euler K = 2"); near(100 * (r["P"][0] / fb.euler(EI2, L2, 2.0) - 1), 0.75, 0.005, "+0.75%")
    near(math.pi / (2 * L2), 0.3142, 5e-5, "pi/2L")
    for ne, t1, t2 in ((1, 1591.0, 20595.7), (2, 1579.9, 14685.5), (4, 1579.2, 14247.7)):
        P = fb.buckling(ne, EI2, L2, ("fixed", "free"))["P"]
        near(P[0], t1, 0.05, f"Example 2, {ne} el P1"); near(P[1], t2, 0.05, f"Example 2, {ne} el P2")
    near(fb.exact_loads(("fixed", "free"), EI2, L2, 2)[1], 14212.2, 0.05, "exact P2")
    # Example 3: fixed-fixed, two elements
    EI3, L3 = 200e6 * 5.0e-5, 6.0
    r = fb.buckling(2, EI3, L3, ("fixed", "fixed"))
    k3, g3 = fb.k_beam(EI3, 3.0), fb.kG_beam(3.0)
    for (i, j), t in {(0, 0): 4444.4, (0, 1): 6666.7, (1, 1): 13333.3, (1, 3): 6666.7}.items():
        near(k3[i, j], t, 0.05, "Example 3 [k]")
    for (i, j), t in {(0, 0): 0.4, (0, 1): 0.1, (1, 1): 0.4, (1, 3): -0.1, (2, 3): -0.1}.items():
        near(g3[i, j], t, 1e-12, "Example 3 [kG]")
    near(r["Kr"][0, 0], 8888.9, 0.05, "K33"); near(r["Kr"][1, 1], 26666.7, 0.05, "K44"); near(r["Kr"][0, 1], 0, 1e-9, "K34")
    near(r["KGr"][0, 0], 0.8, 1e-12, "KG33"); near(r["KGr"][1, 1], 0.8, 1e-12, "KG44"); near(r["KGr"][0, 1], 0, 1e-12, "KG34")
    near(r["P"][0], 11111.1, 0.05, "P1"); near(r["P"][1], 33333.3, 0.05, "P2")
    pe3 = fb.exact_loads(("fixed", "fixed"), EI3, L3, 2)
    near(pe3[0], 10966.2, 0.05, "exact P1"); near(pe3[1], 22434.1, 0.05, "exact P2"); near(fb.exact_z(("fixed", "fixed"), 2)[1], 8.9868, 5e-5, "z2")
    near(100 * (r["P"][0] / pe3[0] - 1), 1.32, 0.005, "+1.32%"); near(100 * (r["P"][1] / pe3[1] - 1), 48.6, 0.05, "+48.6%")
    for ne, t1, t2 in ((2, 11111.1, 33333.3), (4, 11048.7, 23009.8), (8, 10971.8, 22480.2)):
        P = fb.buckling(ne, EI3, L3, ("fixed", "fixed"))["P"]
        near(P[0], t1, 0.05, f"Example 3, {ne} el P1"); near(P[1], t2, 0.05, f"Example 3, {ne} el P2")
    near(fb.exact_loads(("fixed", "pinned"), EI3, L3 / 2, 1)[0], pe3[1], 1e-6, "antisymmetric = fixed-pinned half")
    print("numbers checked against code/fe_buckling.py")


if __name__ == "__main__":
    check_numbers()
    out = pathlib.Path(__file__).parent / "eqs_buck"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    # MathJax draws the rules of an array (\hline, |) as <line> elements styled only by its own CSS, which the page does
    # not load: give them a stroke here so that the table rules show (currentColor follows the light or dark theme)
    for f in out.glob("*.svg"):
        t = f.read_text()
        if "<line data-line" in t and 'stroke="currentColor"' not in t:
            f.write_text(t.replace("<line data-line", '<line stroke="currentColor" stroke-width="60" data-line'))
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
