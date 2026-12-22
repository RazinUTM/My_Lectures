"""LaTeX sources for the 1D Bar Element, Parts 1 and 2 (text: Mohd Yassin et al., MSNM 2018, Chapters 1-2).

Names: b_* Part 1 notes, g_* Part 2 notes, x1_* / x2_* the worked examples of Parts 1 / 2, d_* slides only.
Numbers are those printed by code/fe_bar.py. Run: python3 eqs_bar.py  (needs `npm ci` in this folder once).
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from eqlib import render

EQS = [
 # ---------------- Part 1: the bar ODE -------------------------------------------------------
 ("b_ode", r"EA\,\frac{d^2u}{dx^2}=-q"),
 ("b_bcs", r"EA\,\frac{du}{dx}\bigg|_{x=L}=P\qquad\qquad u\big|_{x=0}=0"),
 ("b_exact", r"u=\left(\frac{P+qL}{EA}\right)x-\left(\frac{q}{2EA}\right)x^2"),
 ("b_force_exact", r"F(x)=EA\,\frac{du}{dx}=P+q\,(L-x)"),
 ("b_taylor", r"F(x+dx)=F+\frac{dF}{dx}\,dx+\frac{1}{2!}\frac{d^2F}{dx^2}\,dx^2+\cdots\;\approx\;F+dF"),
 ("b_equil", r"\sum F_x=0=-F+(F+dF)+q\,dx\qquad\Rightarrow\qquad \frac{dF}{dx}=-q"),
 ("b_hooke", r"\sigma=E\,\epsilon,\qquad \sigma=\frac{F}{A},\qquad \epsilon=\frac{du}{dx}"),
 ("b_F", r"F=EA\,\frac{du}{dx}\qquad\Rightarrow\qquad \frac{dF}{dx}=EA\,\frac{d^2u}{dx^2}"),
 ("b_bc_types", r"\begin{aligned}&\text{natural (force):}&& EA\,\frac{du}{dx}=F\ \text{ given at an end}\\[4pt]&\text{essential (displacement):}&& u=\bar u\ \text{ given at an end}\end{aligned}"),
 ("b_integrate", r"\begin{aligned}EA\,\frac{du}{dx}&=-qx+C_1, & EA\,\frac{du}{dx}\Big|_{L}=P\ &\Rightarrow\ C_1=P+qL\\[4pt]EA\,u&=-\frac{qx^2}{2}+C_1x+C_2, & u\big|_{0}=0\ &\Rightarrow\ C_2=0\end{aligned}"),
 ("b_we_data", r"E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad A=0.04\ \mathrm{m^2},\quad EA=8\times10^{6}\ \mathrm{kN},\quad L=5\ \mathrm{m},\quad P=10\ \mathrm{kN},\quad q=2\ \mathrm{kN\,m^{-1}}"),
 ("b_we_exact", r"u_e=2.5\times10^{-6}\,x-1.25\times10^{-7}\,x^2\ \ \mathrm{m},\qquad u_e(L)=9.375\times10^{-6}\ \mathrm{m},\qquad F(0)=20\ \mathrm{kN}"),
 # collocation
 ("b_guess", r"u=a_1+a_2x+a_3x^2+a_4x^3+a_5x^4"),
 ("b_bc1", r"u\big|_{x=0}=a_1+a_2(0)+a_3(0)^2+a_4(0)^3+a_5(0)^4=0\qquad\Rightarrow\qquad a_1=0"),
 ("b_bc2", r"EA\,\frac{du}{dx}\bigg|_{x=L}=EA\left(a_2+2a_3L+3a_4L^2+4a_5L^3\right)=P"),
 ("b_resid", r"R(x)=EA\,\frac{d^2u}{dx^2}+q=EA\left(2a_3+6a_4x+12a_5x^2\right)+q\;\neq\;0"),
 ("b_colloc", r"R\Big(\frac{L}{3}\Big)=0,\qquad R\Big(\frac{L}{2}\Big)=0,\qquad R\Big(\frac{2L}{3}\Big)=0"),
 ("b_kmat", r"\begin{bmatrix}1&0&0&0&0\\0&EA&2EAL&3EAL^2&4EAL^3\\0&0&2EA&6EA\big(\tfrac{L}{3}\big)&12EA\big(\tfrac{L}{3}\big)^2\\0&0&2EA&6EA\big(\tfrac{L}{2}\big)&12EA\big(\tfrac{L}{2}\big)^2\\0&0&2EA&6EA\big(\tfrac{2L}{3}\big)&12EA\big(\tfrac{2L}{3}\big)^2\end{bmatrix}\begin{Bmatrix}a_1\\a_2\\a_3\\a_4\\a_5\end{Bmatrix}=\begin{Bmatrix}0\\P\\-q\\-q\\-q\end{Bmatrix}"),
 ("b_kur", r"[k]\{u\}=\{r\}\qquad\text{or}\qquad k_{ij}\,u_j=r_i"),
 ("b_we11_k", r"\begin{bmatrix}1&0&0&0&0\\0&8.00{\times}10^{6}&8.00{\times}10^{7}&6.00{\times}10^{8}&4.00{\times}10^{9}\\0&0&1.60{\times}10^{7}&8.00{\times}10^{7}&2.67{\times}10^{8}\\0&0&1.60{\times}10^{7}&1.20{\times}10^{8}&6.00{\times}10^{8}\\0&0&1.60{\times}10^{7}&1.60{\times}10^{8}&1.07{\times}10^{9}\end{bmatrix}\begin{Bmatrix}a_1\\a_2\\a_3\\a_4\\a_5\end{Bmatrix}=\begin{Bmatrix}0\\10\\-2\\-2\\-2\end{Bmatrix}"),
 ("b_we11_a", r"\begin{gathered}a_1=0,\quad a_2=2.5\times10^{-6},\quad a_3=-1.25\times10^{-7},\quad a_4=a_5=0\\ \Rightarrow\quad u_n=2.5\times10^{-6}\,x-1.25\times10^{-7}\,x^2\end{gathered}"),
 # weighted residual
 ("b_area", r"\int_0^L R(x)\,dx=0"),
 ("b_wrm_w", r"\int_0^L 1\cdot R\,dx=0,\qquad \int_0^L x\,R\,dx=0,\qquad \int_0^L x^2R\,dx=0"),
 ("b_wrm_res", r"\begin{aligned}2EAL\,a_3+3EAL^2a_4+4EAL^3a_5+qL&=0\\EAL^2a_3+2EAL^3a_4+3EAL^4a_5+\tfrac12qL^2&=0\\\tfrac23EAL^3a_3+\tfrac32EAL^4a_4+\tfrac{12}{5}EAL^5a_5+\tfrac13qL^3&=0\end{aligned}"),
 ("b_wrm_mat", r"\begin{bmatrix}1&0&0&0&0\\0&EA&2EAL&3EAL^2&4EAL^3\\0&0&2EAL&3EAL^2&4EAL^3\\0&0&EAL^2&2EAL^3&3EAL^4\\0&0&\tfrac23EAL^3&\tfrac32EAL^4&\tfrac{12}{5}EAL^5\end{bmatrix}\begin{Bmatrix}a_1\\a_2\\a_3\\a_4\\a_5\end{Bmatrix}=\begin{Bmatrix}0\\P\\-qL\\-\tfrac12qL^2\\-\tfrac13qL^3\end{Bmatrix}"),
 ("b_we12_k", r"\begin{bmatrix}1&0&0&0&0\\0&8{\times}10^{6}&8{\times}10^{7}&6{\times}10^{8}&4{\times}10^{9}\\0&0&8{\times}10^{7}&6{\times}10^{8}&4{\times}10^{9}\\0&0&2{\times}10^{8}&2{\times}10^{9}&1.5{\times}10^{10}\\0&0&6.67{\times}10^{8}&7.5{\times}10^{9}&6{\times}10^{10}\end{bmatrix}\begin{Bmatrix}a_1\\a_2\\a_3\\a_4\\a_5\end{Bmatrix}=\begin{Bmatrix}0\\10\\-10\\-25\\-83.33\end{Bmatrix}"),
 ("b_react", r"\int_0^L R\,dx=EA\frac{du}{dx}\bigg|_{L}-EA\frac{du}{dx}\bigg|_{0}+\int_0^L q\,dx=0\quad\Rightarrow\quad \underbrace{EA\frac{du}{dx}\bigg|_{0}}_{\text{force at the support}}=P+\int_0^L q\,dx"),
 ("b_para_load", r"q(x)=q_0\left(\frac{x}{L}\right)^{2},\qquad u=a_1+a_2x+a_3x^2,\qquad R(x)=2EA\,a_3+q_0\frac{x^2}{L^2}"),
 ("b_para_a3", r"\text{collocation at }\tfrac{L}{2}:\ \ a_3=-\frac{q_0}{8EA}\qquad\qquad \text{weight }1:\ \ 2EA\,a_3L+\frac{q_0L}{3}=0\ \Rightarrow\ a_3=-\frac{q_0}{6EA}"),
 ("b_para_tip", r"u(L)=\frac{PL}{EA}+\frac{q_0L^2}{EA}\times\begin{cases}\tfrac18 & \text{collocation}\\[2pt]\tfrac16 & \text{weighted residual}\\[2pt]\tfrac14 & \text{exact}\end{cases}"),
 # towards Galerkin
 ("b_gal_guess", r"u=a_1+a_2x\qquad\longrightarrow\qquad u=N_1u_1+N_2u_2"),
 ("b_gal_weight", r"\int_0^L N_i\left(EA\,\frac{d^2u}{dx^2}+q\right)dx=0,\qquad i=1,2"),
 ("b_k_preview", r"[k]=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}"),
 ("b_pipeline", r"\text{ODE}+\text{BCs}\ \xrightarrow{\ \text{guess}\ }\ R(x)\neq0\ \xrightarrow{\ \text{force }R\to0\ }\ [k]\{u\}=\{r\}\ \xrightarrow{\ \text{solve}\ }\ u(x)"),

 # ---------------- Part 2: Galerkin bar element -------------------------------------------------
 ("g_compare", r"\underbrace{u=a_1+a_2x}_{\text{basic WRM: coefficients}}\qquad\longrightarrow\qquad\underbrace{u=N_1u_1+N_2u_2}_{\text{Galerkin: shape functions and dofs}}"),
 ("g_poly", r"u=a_1+a_2x\quad\text{(linear)},\qquad u=a_1+a_2x+a_3x^2\quad\text{(quadratic)}"),
 ("g_ui", r"u(x)=N_i\,u_i\qquad i=1,2\ \text{(linear)},\quad i=1,2,3\ \text{(quadratic)}"),
 ("g_lin_nodes", r"u\big|_{x=0}=a_1=u_1,\qquad u\big|_{x=L}=a_1+a_2L=u_2"),
 ("g_lin_coef", r"a_1=u_1,\qquad a_2=\frac{u_2-u_1}{L}"),
 ("g_lin_u", r"u(x)=\frac{L-x}{L}\,u_1+\frac{x}{L}\,u_2"),
 ("g_lin_N", r"N_1=\frac{L-x}{L},\qquad N_2=\frac{x}{L}"),
 ("g_quad_nodes", r"u\big|_{0}=a_1=u_1,\qquad u\big|_{L/2}=a_1+a_2\tfrac{L}{2}+a_3\tfrac{L^2}{4}=u_2,\qquad u\big|_{L}=a_1+a_2L+a_3L^2=u_3"),
 ("g_quad_coef", r"a_1=u_1,\qquad a_2=\frac{-3u_1+4u_2-u_3}{L},\qquad a_3=\frac{2u_1-4u_2+2u_3}{L^2}"),
 ("g_quad_N", r"N_1=\frac{(L-2x)(L-x)}{L^2},\qquad N_2=\frac{4x(L-x)}{L^2},\qquad N_3=-\frac{x(L-2x)}{L^2}"),
 ("g_kron", r"N_i(x_j)=\delta_{ij}=\begin{cases}1,&i=j\\0,&i\neq j\end{cases}\qquad\qquad \sum_i N_i(x)=1"),
 ("g_resid", r"N_i\left(EA\,\frac{d^2(N_ju_j)}{dx^2}+q\right)\neq0=R_i"),
 ("g_weight", r"\int_0^L N_i\,EA\,\frac{d^2(N_ju_j)}{dx^2}\,dx+\int_0^L N_i\,q\,dx=0"),
 ("g_ibp_rule", r"\int_0^L N_i\,\frac{d}{dx}\Big(EA\frac{du}{dx}\Big)dx=\Big[N_i\,EA\frac{du}{dx}\Big]_0^L-\int_0^L\frac{dN_i}{dx}\,EA\,\frac{du}{dx}\,dx"),
 ("g_ibp", r"\left(\int_0^L\frac{dN_i}{dx}\,EA\,\frac{dN_j}{dx}\,dx\right)u_j=\int_0^L q\,N_i\,dx+\Big[N_i\,EA\frac{du}{dx}\Big]_0^L"),
 ("g_bterm", r"\Big[N_i\,F\Big]_0^L=N_i(L)\,F(L)-N_i(0)\,F(0)\qquad\Rightarrow\qquad b_1=-F(0),\quad b_2=F(L)\ \ \text{(linear)}"),
 ("g_weak", r"\left(\int_0^L\frac{dN_i}{dx}\,EA\,\frac{dN_j}{dx}\,dx\right)u_j=\int_0^L q\,N_i\,dx+b_i"),
 ("g_kij", r"k_{ij}=\int_0^L\frac{dN_i}{dx}\,EA\,\frac{dN_j}{dx}\,dx,\qquad q_i=\int_0^L q\,N_i\,dx,\qquad r_i=q_i+b_i,\qquad k_{ij}u_j=r_i"),
 ("g_k12", r"k_{12}=\int_0^L\Big(-\frac1L\Big)EA\Big(\frac1L\Big)dx=-\frac{EA}{L}"),
 ("g_klin", r"[k]=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}"),
 ("g_dNq", r"\frac{dN_1}{dx}=-\frac{3}{L}+\frac{4x}{L^2},\qquad\frac{dN_2}{dx}=\frac{4}{L}-\frac{8x}{L^2},\qquad\frac{dN_3}{dx}=-\frac{1}{L}+\frac{4x}{L^2}"),
 ("g_k12q", r"k_{12}=\int_0^L\Big(-\frac3L+\frac{4x}{L^2}\Big)EA\Big(\frac4L-\frac{8x}{L^2}\Big)dx=-\frac{8EA}{3L}"),
 ("g_kquad", r"[k]=\frac{EA}{3L}\begin{bmatrix}7&-8&1\\-8&16&-8\\1&-8&7\end{bmatrix}"),
 ("g_qlin", r"\{r\}=\begin{Bmatrix}\dfrac{qL}{2}+b_1\\[8pt]\dfrac{qL}{2}+b_2\end{Bmatrix}"),
 ("g_qquad", r"\{r\}=\begin{Bmatrix}\dfrac{qL}{6}+b_1\\[8pt]\dfrac{2qL}{3}+b_2\\[8pt]\dfrac{qL}{6}+b_3\end{Bmatrix}"),
 ("g_qtri", r"q=q_0\frac{x}{L}:\qquad q_1=\int_0^L q_0\frac{x}{L}\frac{L-x}{L}dx=\frac{q_0L}{6},\qquad q_2=\int_0^L q_0\frac{x}{L}\frac{x}{L}dx=\frac{q_0L}{3}"),
 ("g_assem", r"\begin{bmatrix}k^1_{11}&k^1_{12}&0\\k^1_{21}&k^1_{22}+k^2_{11}&k^2_{12}\\0&k^2_{21}&k^2_{22}\end{bmatrix}\begin{Bmatrix}U_1\\U_2\\U_3\end{Bmatrix}=\begin{Bmatrix}r^1_1\\r^1_2+r^2_1\\r^2_2\end{Bmatrix}"),
 ("g_KUR", r"[K]\{U\}=\{R\}"),
 ("g_rowcol", r"\begin{bmatrix}a_1&a_2&a_3\\b_1&b_2&b_3\\c_1&c_2&c_3\end{bmatrix}\begin{Bmatrix}U\\\hat V\\W\end{Bmatrix}=\begin{Bmatrix}d\\e\\f\end{Bmatrix}\ \ \Rightarrow\ \ \begin{bmatrix}a_1&a_3\\c_1&c_3\end{bmatrix}\begin{Bmatrix}U\\W\end{Bmatrix}=\begin{Bmatrix}d-a_2\hat V\\f-c_2\hat V\end{Bmatrix}"),
 ("g_react", r"B_1=K_{1j}\,U_j-R_1\qquad\text{(the struck row, after the solution; }R_1\text{ = known load at node 1, without }B_1\text{)}"),
 ("g_endforce", r"\{b\}^e=[k]^e\{u\}^e-\{q\}^e,\qquad \sigma^e=E\,\frac{u_2-u_1}{L_e}\ \text{(constant in a linear element)}"),
 # Worked Example 2.1
 ("g_we_k", r"[k]^1=[k]^2=\frac{EA}{L_e}\begin{bmatrix}1&-1\\-1&1\end{bmatrix}=\begin{bmatrix}3.2&-3.2\\-3.2&3.2\end{bmatrix}\times10^{6},\qquad \frac{qL_e}{2}=\frac{2(2.5)}{2}=2.5\ \mathrm{kN}"),
 ("g_we_r", r"\{r\}^1=\begin{Bmatrix}2.5+b^1_1\\2.5+0\end{Bmatrix},\qquad\{r\}^2=\begin{Bmatrix}2.5+0\\2.5+10\end{Bmatrix}"),
 ("g_we_K", r"10^{6}\begin{bmatrix}3.2&-3.2&0\\-3.2&6.4&-3.2\\0&-3.2&3.2\end{bmatrix}\begin{Bmatrix}U_1\\U_2\\U_3\end{Bmatrix}=\begin{Bmatrix}2.5+B_1\\5.0\\12.5\end{Bmatrix}"),
 ("g_we_red", r"U_1=0:\qquad 10^{6}\begin{bmatrix}6.4&-3.2\\-3.2&3.2\end{bmatrix}\begin{Bmatrix}U_2\\U_3\end{Bmatrix}=\begin{Bmatrix}5.0\\12.5\end{Bmatrix}"),
 ("g_we_U", r"U_2=5.47\times10^{-6}\ \mathrm{m},\qquad U_3=9.38\times10^{-6}\ \mathrm{m}"),
 ("g_we_B", r"B_1=3.2\times10^{6}\,(0)-3.2\times10^{6}\,(5.47\times10^{-6})-2.5=-20\ \mathrm{kN}"),
 ("g_we_b", r"\{b\}^1=\begin{Bmatrix}-17.5\\17.5\end{Bmatrix}-\begin{Bmatrix}2.5\\2.5\end{Bmatrix}=\begin{Bmatrix}-20\\15\end{Bmatrix}\mathrm{kN},\qquad \{b\}^2=\begin{Bmatrix}-12.5\\12.5\end{Bmatrix}-\begin{Bmatrix}2.5\\2.5\end{Bmatrix}=\begin{Bmatrix}-15\\10\end{Bmatrix}\mathrm{kN}"),
 ("g_we_sig", r"\sigma^1=\frac{17.5}{0.04}=437.5,\qquad \sigma^2=\frac{12.5}{0.04}=312.5\ \mathrm{kN\,m^{-2}}\qquad\text{(exact at the element midpoints)}"),
 ("g_we_q", r"[k]^e=\frac{EA}{3L_e}\begin{bmatrix}7&-8&1\\-8&16&-8\\1&-8&7\end{bmatrix}=\begin{bmatrix}7.47&-8.53&1.07\\-8.53&17.07&-8.53\\1.07&-8.53&7.47\end{bmatrix}\times10^{6},\qquad\{q\}^e=\begin{Bmatrix}0.833\\3.333\\0.833\end{Bmatrix}"),
 ("g_we_qU", r"\{U\}=\{0,\ 2.93,\ 5.47,\ 7.62,\ 9.38\}\times10^{-6}\ \mathrm{m}\quad\text{at }x=0,\ 1.25,\ 2.5,\ 3.75,\ 5\ \mathrm{m}\quad(=u_e\ \text{everywhere})"),

 # ---------------- Part 1 worked examples -------------------------------------------------------
 ("x1_hang_data", r"L=4\ \mathrm{m},\quad A=5\times10^{-4}\ \mathrm{m^2},\quad E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad \gamma=77\ \mathrm{kN\,m^{-3}},\quad P=50\ \mathrm{kN}"),
 ("x1_hang_q", r"q=\gamma A=77(5\times10^{-4})=0.0385\ \mathrm{kN\,m^{-1}},\qquad EA=1.0\times10^{5}\ \mathrm{kN}"),
 ("x1_hang_u", r"u(x)=\frac{(P+qL)\,x-\tfrac12qx^2}{EA}=\frac{50.154\,x-0.01925\,x^2}{1.0\times10^{5}}\ \mathrm{m}"),
 ("x1_hang_tip", r"u(L)=\frac{50.154(4)-0.01925(16)}{1.0\times10^{5}}=2.003\times10^{-3}\ \mathrm{m}=2.003\ \mathrm{mm}"),
 ("x1_hang_F", r"F(0)=P+qL=50+0.154=50.154\ \mathrm{kN},\qquad \sigma_{\max}=\frac{F(0)}{A}=\frac{50.154}{5\times10^{-4}}=1.003\times10^{5}\ \mathrm{kN\,m^{-2}}=100.3\ \mathrm{MPa}"),
 ("x2c_data", r"L=2\ \mathrm{m},\quad EA=1000\ \mathrm{kN},\quad P=4\ \mathrm{kN},\quad q=6\,\frac{x}{L}\ \mathrm{kN\,m^{-1}},\quad u=a_1+a_2x+a_3x^2+a_4x^3"),
 ("x2c_eqs", r"\begin{aligned}u(0)=0:&\quad a_1=0\\EA\,\frac{du}{dx}\bigg|_{x=L}=P:&\quad 1000\,(a_2+4a_3+12a_4)=4\\R(\tfrac23)=0:&\quad 1000\,(2a_3+4a_4)+2=0\\R(\tfrac43)=0:&\quad 1000\,(2a_3+8a_4)+4=0\end{aligned}"),
 ("x2c_sol", r"a_4=-5\times10^{-4},\qquad a_3=0,\qquad a_2=0.004-12a_4=0.010"),
 ("x2c_u", r"u=0.010\,x-5\times10^{-4}\,x^3\ \mathrm{m},\qquad u(L)=0.016\ \mathrm{m},\qquad EA\,\frac{du}{dx}\bigg|_{x=0}=10\ \mathrm{kN}"),
 ("x2c_exact", r"EA\,\frac{d^2u}{dx^2}=-6\frac{x}{2}\ \Rightarrow\ EA\,u=-\frac{x^3}{2}+C_1x,\ \ C_1=P+\frac{q_0L}{2}=10\ \Rightarrow\ u=\frac{10x-0.5x^3}{1000}"),
 ("x3_colloc", r"\text{collocation: } a_3=-\frac{2}{8(8\times10^{6})}=-3.125\times10^{-8},\quad a_2=\frac{P}{EA}-2a_3L=1.5625\times10^{-6}"),
 ("x3_wrm", r"\text{weighted residual: } a_3=-\frac{2}{6(8\times10^{6})}=-4.167\times10^{-8},\quad a_2=\frac{P}{EA}-2a_3L=1.667\times10^{-6}"),
 ("x3_tips", r"u(L):\quad 7.031\times10^{-6}\ (-10.0\%),\qquad 7.292\times10^{-6}\ (-6.7\%),\qquad u_e(L)=7.813\times10^{-6}\ \mathrm{m}"),
 ("x3_react", r"EA\,\frac{du}{dx}\bigg|_{x=0}=EA\,a_2:\qquad 12.50\ \mathrm{kN}\ \ \text{(collocation)},\qquad 13.33\ \mathrm{kN}\ \ \text{(weighted residual)},\qquad P+\frac{q_0L}{3}=13.33\ \mathrm{kN}"),
 ("x3_exact", r"u_e=\frac{1}{EA}\left[\Big(P+\frac{q_0L}{3}\Big)x-\frac{q_0x^4}{12L^2}\right],\qquad u_e(L)=\frac{PL+q_0L^2/4}{EA}"),

 # ---------------- Part 2 worked examples -------------------------------------------------------
 ("y1_tri", r"q_1=\int_0^{L}q_0\frac{x}{L}\cdot\frac{L-x}{L}\,dx=\frac{q_0}{L^2}\Big[\frac{Lx^2}{2}-\frac{x^3}{3}\Big]_0^L=\frac{q_0L}{6},\qquad q_2=\int_0^{L}q_0\frac{x^2}{L^2}\,dx=\frac{q_0L}{3}"),
 ("y1_k", r"k_{11}=\int_0^L\Big(-\frac1L\Big)^2EA\,dx=\frac{EA}{L},\qquad k_{12}=k_{21}=-\frac{EA}{L},\qquad k_{22}=\frac{EA}{L}"),
 ("y1_num", r"\frac{EA}{L}=\frac{(70\times10^{6})(0.002)}{2}=7.0\times10^{4}\ \mathrm{kN\,m^{-1}},\qquad q_1=\frac{12(2)}{6}=4\ \mathrm{kN},\quad q_2=\frac{12(2)}{3}=8\ \mathrm{kN}"),
 ("y2_k", r"k^1=\frac{(200\times10^{6})(0.002)}{2}=2\times10^{5},\qquad k^2=\frac{(200\times10^{6})(0.001)}{1}=2\times10^{5}\ \mathrm{kN\,m^{-1}}"),
 ("y2_K", r"10^{5}\begin{bmatrix}2&-2&0\\-2&4&-2\\0&-2&2\end{bmatrix}\begin{Bmatrix}U_1\\U_2\\U_3\end{Bmatrix}=\begin{Bmatrix}B_1\\60\\20\end{Bmatrix}"),
 ("y2_red", r"10^{5}\begin{bmatrix}4&-2\\-2&2\end{bmatrix}\begin{Bmatrix}U_2\\U_3\end{Bmatrix}=\begin{Bmatrix}60\\20\end{Bmatrix}\ \Rightarrow\ U_2=4.0\times10^{-4}\ \mathrm{m},\quad U_3=5.0\times10^{-4}\ \mathrm{m}"),
 ("y2_B", r"B_1=10^{5}\,[\,2(0)-2(4.0\times10^{-4})\,]-0=-80\ \mathrm{kN}"),
 ("y2_sig", r"\sigma^1=E\frac{U_2-U_1}{L_1}=200\times10^{6}\,\frac{4.0\times10^{-4}}{2}=4.0\times10^{4}\ \mathrm{kN\,m^{-2}},\qquad \sigma^2=200\times10^{6}\,\frac{1.0\times10^{-4}}{1}=2.0\times10^{4}\ \mathrm{kN\,m^{-2}}"),

 # ---------------- slides only ----------------------------------------------------------------
 ("d_family", r"\text{FEM}\quad\text{FDM}\quad\text{BEM}\quad\text{meshfree}\quad\longrightarrow\quad[k]\{u\}=\{r\}"),
 ("d_kur_idx", r"k_{ij}\,u_j=r_i\ \ \equiv\ \ \sum_{j}k_{ij}\,u_j=r_i"),
 ("d_strong_weak", r"\underbrace{EA\,\frac{d^2u}{dx^2}=-q}_{\text{strong: }d^2u/dx^2\text{ needed}}\qquad\longrightarrow\qquad\underbrace{\int_0^L\frac{dN_i}{dx}\,EA\,\frac{du}{dx}\,dx=\int_0^L qN_i\,dx+b_i}_{\text{weak: only }du/dx\text{ needed}}"),
]


if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "eqs_bar"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
