"""LaTeX sources for the 1D Beam Element, Week 3 (text: Mohd Yassin et al., MSNM 2018, Chapter 3).

Names: e_* notes, y1_* / y2_* the new worked examples, d_* slides only. Worked Example 3.1 uses e_we_*.
Signs as code/fe_beam.py: w, q, P, forces up +; rotations and couples anticlockwise +; M sagging +; V = dM/dx.
Every number is printed by code/fe_beam.py; check_numbers() below recomputes the typed ones and stops on a mismatch.
Run: python3 eqs_beam.py  (needs `npm ci` in this folder once).
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from eqlib import render

EQS = [
 # ---------------- n1: the beam ODE -------------------------------------------------------------
 ("e_equil", r"\sum F_y=0:\quad V+q\,dx-(V+dV)=0\qquad\Rightarrow\qquad \frac{dV}{dx}=q"),
 ("e_mom", r"\sum M=0:\quad -M+(M+dM)-V\,dx-q\,\frac{dx^2}{2}=0\qquad\Rightarrow\qquad \frac{dM}{dx}=V"),
 ("e_M2", r"\frac{d^2M}{dx^2}=q"),
 ("e_curv", r"M=EI\,\frac{d^2w}{dx^2}"),
 ("e_ode", r"EI\,\frac{d^4w}{dx^4}=q"),
 ("e_text_signs", r"\begin{aligned}&\text{text, with }w\text{ and }q\text{ down (Fig. 3.1):}\\ &\quad\frac{dV}{dx}=-q\ \ (3.6),\qquad EI\,\frac{d^2w}{dx^2}=-M\ \ (3.9)\qquad\Rightarrow\qquad EI\,\frac{d^4w}{dx^4}=q\ \ (3.10)\end{aligned}"),
 ("e_chain", r"w\ \xrightarrow{\ d/dx\ }\ \theta=\frac{dw}{dx}\ \xrightarrow{\ EI\,d/dx\ }\ M=EI\,\frac{d^2w}{dx^2}\ \xrightarrow{\ d/dx\ }\ V=EI\,\frac{d^3w}{dx^3}\ \xrightarrow{\ d/dx\ }\ q=EI\,\frac{d^4w}{dx^4}"),
 ("e_natural", r"\begin{aligned}EI\,\frac{d^3w}{dx^3}\bigg|_{x=0}&=V_0, & EI\,\frac{d^3w}{dx^3}\bigg|_{x=L}&=-V_L\\[4pt] EI\,\frac{d^2w}{dx^2}\bigg|_{x=0}&=M_0, & EI\,\frac{d^2w}{dx^2}\bigg|_{x=L}&=-M_L\end{aligned}"),
 ("e_essential", r"\begin{aligned}\frac{dw}{dx}\bigg|_{x=0}&=\theta_0, &\qquad \frac{dw}{dx}\bigg|_{x=L}&=\theta_L\\[4pt] w\big|_{x=0}&=w_0, &\qquad w\big|_{x=L}&=w_L\end{aligned}"),
 ("e_cant_bcs", r"\begin{aligned}EI\,\frac{d^3w}{dx^3}\bigg|_{x=4}&=-V_L=5\ \mathrm{kN}, &\qquad EI\,\frac{d^2w}{dx^2}\bigg|_{x=4}&=-M_L=0\\[4pt] \frac{dw}{dx}\bigg|_{x=0}&=\theta_0=0, &\qquad w\big|_{x=0}&=w_0=0\end{aligned}"),
 ("e_integrate", r"\begin{aligned}EI\,\frac{d^3w}{dx^3}&=qx+C_1, & EI\,\frac{d^3w}{dx^3}\bigg|_{x=L}&=-P\ \Rightarrow\ C_1=-P-qL\\[3pt]EI\,\frac{d^2w}{dx^2}&=\tfrac12qx^2+C_1x+C_2, & EI\,\frac{d^2w}{dx^2}\bigg|_{x=L}&=0\ \Rightarrow\ C_2=-\tfrac12qL^2-C_1L\\[3pt]EI\,\frac{dw}{dx}&=\tfrac16qx^3+\tfrac12C_1x^2+C_2x+C_3, & \frac{dw}{dx}\bigg|_{x=0}&=0\ \Rightarrow\ C_3=0\\[3pt]EI\,w&=\tfrac1{24}qx^4+\tfrac16C_1x^3+\tfrac12C_2x^2+C_4, & w(0)&=0\ \Rightarrow\ C_4=0\end{aligned}"),
 ("e_cant_exact", r"w_{exact}=\frac{qx^4}{24EI}+\frac{(-P-qL)\,x^3}{6EI}-\frac{qL^2x^2}{4EI}-\frac{(-P-qL)\,Lx^2}{2EI}"),
 ("e_we_data", r"\begin{aligned}&E=200\times10^{6}\ \mathrm{kN\,m^{-2}},\quad I=1.333\times10^{-4}\ \mathrm{m^4}\\ &EI=26\,660\ \mathrm{kN\,m^2},\quad L=4\ \mathrm{m},\quad q=-2\ \mathrm{kN\,m^{-1}},\quad P=-5\ \mathrm{kN}\end{aligned}"),
 ("e_we_MV", r"\begin{aligned}&M(x)=-36+13x-x^2\ \ \mathrm{kN\,m},\qquad V(x)=13-2x\ \ \mathrm{kN}\\ &B_1=V(0)=13\ \mathrm{kN},\qquad B_2=-M(0)=36\ \mathrm{kN\,m}\end{aligned}"),
 ("e_we_wex", r"\begin{aligned}x=2:&\quad w=-2.101\times10^{-3}\ \mathrm{m},\quad \theta=-1.825\times10^{-3}\ \mathrm{rad}\\ x=4:&\quad w=-6.402\times10^{-3}\ \mathrm{m},\quad \theta=-2.301\times10^{-3}\ \mathrm{rad}\end{aligned}"),

 # ---------------- n2: dofs and Hermite shape functions ----------------------------------------------
 ("e_poly", r"w(x)=a_1+a_2x+a_3x^2+a_4x^3"),
 ("e_wN", r"w(x)=N_1d_1+N_2d_2+N_3d_3+N_4d_4=N_i\,d_i\qquad i=1,2,3,4"),
 ("e_nodal", r"\begin{aligned}w\big|_{x=0}&=a_1=d_1\\ \tfrac{dw}{dx}\big|_{x=0}&=a_2=d_2\\ w\big|_{x=L}&=a_1+a_2L+a_3L^2+a_4L^3=d_3\\ \tfrac{dw}{dx}\big|_{x=L}&=a_2+2a_3L+3a_4L^2=d_4\end{aligned}"),
 ("e_coef", r"\begin{aligned}&a_1=d_1,\qquad a_2=d_2\\ &a_3=-\frac{3d_1+2Ld_2-3d_3+Ld_4}{L^2},\qquad a_4=\frac{2d_1+Ld_2-2d_3+Ld_4}{L^3}\end{aligned}"),
 ("e_N", r"\begin{aligned}N_1&=1-\frac{3x^2}{L^2}+\frac{2x^3}{L^3}, &\qquad N_2&=x-\frac{2x^2}{L}+\frac{x^3}{L^2}\\[4pt] N_3&=\frac{3x^2}{L^2}-\frac{2x^3}{L^3}, &\qquad N_4&=-\frac{x^2}{L}+\frac{x^3}{L^2}\end{aligned}"),
 ("e_Nnodes", r"\begin{array}{c|cccc}&N_1&N_2&N_3&N_4\\\hline N_i(0)&1&0&0&0\\ \frac{dN_i}{dx}\big|_{x=0}&0&1&0&0\\ N_i(L)&0&0&1&0\\ \frac{dN_i}{dx}\big|_{x=L}&0&0&0&1\end{array}"),
 ("e_C1", r"\begin{aligned}&w^{1}(L_1)=w^{2}(0)=D_3,\qquad \frac{dw^{1}}{dx}(L_1)=\frac{dw^{2}}{dx}(0)=D_4\\ &\Rightarrow\quad w\ \text{and}\ \theta\ \text{continuous across the node}\ (C^1)\end{aligned}"),
 ("e_linfail", r"w=\frac{L-x}{L}\,w_1+\frac{x}{L}\,w_2\quad\Rightarrow\quad \frac{d^2w}{dx^2}=0\ \text{inside}\quad\Rightarrow\quad \int_0^L EI\Big(\frac{d^2w}{dx^2}\Big)^2dx=0"),
 ("e_interp_err", r"\begin{aligned}\text{Hermite:}&\quad \max|w_h-w|=\frac{|q|\,L_e^4}{384\,EI}=3.13\times10^{-6}\ \mathrm{m}\\ \text{linear:}&\quad \max|w_h-w|=4.56\times10^{-4}\ \mathrm{m}\end{aligned}"),

 # ---------------- n3: Galerkin, two integrations by parts ---------------------------------------------
 ("e_resid", r"EI\,\frac{d^4(N_jd_j)}{dx^4}-q\neq0\qquad j=1,2,3,4"),
 ("e_weight", r"\int_0^L N_i\left(EI\,\frac{d^4(N_jd_j)}{dx^4}-q\right)dx=0\qquad i=1,2,3,4"),
 ("e_ibp1", r"-\left(\int_0^L\frac{dN_i}{dx}\,EI\,\frac{d^3N_j}{dx^3}\,dx\right)d_j=\int_0^L q\,N_i\,dx-\Big[N_i\,EI\,\frac{d^3w}{dx^3}\Big]_0^L"),
 ("e_ibp1b", r"-\left(\int_0^L\frac{dN_i}{dx}\,EI\,\frac{d^3N_j}{dx^3}\,dx\right)d_j=\int_0^L q\,N_i\,dx-\big(-N_i\big|_{L}V_L-N_i\big|_{0}V_0\big)"),
 ("e_ibp2", r"\begin{aligned}\left(\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\right)d_j=\int_0^L q\,N_i\,dx&+N_i\big|_{L}V_L+N_i\big|_{0}V_0\\&+\Big[\frac{dN_i}{dx}\,EI\,\frac{d^2w}{dx^2}\Big]_0^L\end{aligned}"),
 ("e_weak", r"\begin{aligned}\left(\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\right)d_j=\int_0^L q\,N_i\,dx&+N_i\big|_{L}V_L+N_i\big|_{0}V_0\\&-\frac{dN_i}{dx}\Big|_{L}M_L-\frac{dN_i}{dx}\Big|_{0}M_0\end{aligned}"),
 ("e_i4", r"\begin{aligned}&i=4:\quad \left(\int_0^L\frac{d^2N_4}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\right)d_j\\&\qquad=\int_0^L qN_4\,dx+(0)V_L+(0)V_0-(1)M_L-(0)M_0=\int_0^L qN_4\,dx-M_L\end{aligned}"),
 ("e_bvec", r"\begin{aligned}\text{text (3.11):}&\quad b_1=V_0,\qquad b_2=-M_0,\qquad b_3=V_L,\qquad b_4=-M_L\\ \text{internal }M, V:&\quad b_1=V(0),\quad b_2=-M(0),\quad b_3=-V(L),\quad b_4=M(L)\end{aligned}"),
 ("e_weak34", r"\left(\int_0^L\frac{d^2N_i}{dx^2}\,EI\,\frac{d^2N_j}{dx^2}\,dx\right)d_j=\int_0^L q\,N_i\,dx+b_i"),

 # ---------------- n4: [k] and {q} -------------------------------------------------------------------
 ("e_kq", r"\begin{aligned}&q_i=\int_0^L qN_i\,dx\ \ (3.35),\qquad k_{ij}=\int_0^L EI\,\frac{d^2N_i}{dx^2}\frac{d^2N_j}{dx^2}\,dx\ \ (3.38)\\ &r_i=q_i+b_i\ \ (3.38),\qquad k_{ij}d_j=r_i\ \ (3.37)\end{aligned}"),
 ("e_d2N", r"\begin{aligned}\frac{d^2N_1}{dx^2}&=-\frac{6}{L^2}+\frac{12x}{L^3}, &\qquad \frac{d^2N_2}{dx^2}&=-\frac{4}{L}+\frac{6x}{L^2}\\[4pt] \frac{d^2N_3}{dx^2}&=\frac{6}{L^2}-\frac{12x}{L^3}, &\qquad \frac{d^2N_4}{dx^2}&=-\frac{2}{L}+\frac{6x}{L^2}\end{aligned}"),
 ("e_k12", r"k_{12}=\int_0^L\Big(-\frac{6}{L^2}+\frac{12x}{L^3}\Big)EI\Big(-\frac{4}{L}+\frac{6x}{L^2}\Big)dx=\frac{6EI}{L^2}"),
 ("e_k34", r"k_{34}=\int_0^L\Big(\frac{6}{L^2}-\frac{12x}{L^3}\Big)EI\Big(-\frac{2}{L}+\frac{6x}{L^2}\Big)dx=-\frac{6EI}{L^2}"),
 ("e_k", r"[k]=\frac{EI}{L^3}\begin{bmatrix}12&6L&-12&6L\\6L&4L^2&-6L&2L^2\\-12&-6L&12&-6L\\6L&2L^2&-6L&4L^2\end{bmatrix}"),
 ("e_quni", r"\{r\}=\begin{Bmatrix}\dfrac{qL}{2}+b_1\\[6pt]\dfrac{qL^2}{12}+b_2\\[6pt]\dfrac{qL}{2}+b_3\\[6pt]-\dfrac{qL^2}{12}+b_4\end{Bmatrix}"),
 ("e_qpoint", r"\begin{aligned}&q_i=\int_0^L P\,\delta(x-a)\,N_i\,dx=P\,N_i(a)\\ &a=\frac{L}{2}:\quad \{q\}=\Big\{\frac{P}{2},\ \frac{PL}{8},\ \frac{P}{2},\ {-}\frac{PL}{8}\Big\}\end{aligned}"),
 ("e_qcheck", r"\begin{aligned}q_1+q_3&=\int_0^L q\,dx & &\text{(the total load)}\\ q_2+q_4+L\,q_3&=\int_0^L q\,x\,dx & &\text{(its moment about node 1)}\end{aligned}"),
 ("e_rigid", r"[k]\begin{Bmatrix}1\\0\\1\\0\end{Bmatrix}=\{0\}\ \ \text{(translation)},\qquad [k]\begin{Bmatrix}0\\1\\L\\1\end{Bmatrix}=\{0\}\ \ \text{(rotation)}"),

 # ---------------- n5: assembly, supports, Worked Example 3.1 ------------------------------------------
 ("e_assem", r"\begin{bmatrix}k^1_{11}&k^1_{12}&k^1_{13}&k^1_{14}&0&0\\k^1_{21}&k^1_{22}&k^1_{23}&k^1_{24}&0&0\\k^1_{31}&k^1_{32}&k^1_{33}+k^2_{11}&k^1_{34}+k^2_{12}&k^2_{13}&k^2_{14}\\k^1_{41}&k^1_{42}&k^1_{43}+k^2_{21}&k^1_{44}+k^2_{22}&k^2_{23}&k^2_{24}\\0&0&k^2_{31}&k^2_{32}&k^2_{33}&k^2_{34}\\0&0&k^2_{41}&k^2_{42}&k^2_{43}&k^2_{44}\end{bmatrix}\begin{Bmatrix}D_1\\D_2\\D_3\\D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}r^1_1\\r^1_2\\r^1_3+r^2_1\\r^1_4+r^2_2\\r^2_3\\r^2_4\end{Bmatrix}"),
 ("e_KDR", r"[K]\{D\}=\{R\},\qquad D_{2n-1}=w_n,\quad D_{2n}=\theta_n\ \ \text{at node }n"),
 ("e_we_k", r"[k]^1=[k]^2=\begin{bmatrix}4.00&4.00&-4.00&4.00\\4.00&5.33&-4.00&2.67\\-4.00&-4.00&4.00&-4.00\\4.00&2.67&-4.00&5.33\end{bmatrix}\times10^{4}"),
 ("e_we_r", r"\begin{gathered}\{r\}^1=\begin{Bmatrix}-2+b^1_1\\-0.67+b^1_2\\-2+0\\0.67+0\end{Bmatrix},\qquad \{r\}^2=\begin{Bmatrix}-2+0\\-0.67+0\\-2-5\\0.67+0\end{Bmatrix}\\[4pt] \frac{qL_e}{2}=-2,\qquad \frac{qL_e^2}{12}=-0.67\end{gathered}"),
 ("e_we_K", r"10^{4}\begin{bmatrix}4.00&4.00&-4.00&4.00&0&0\\4.00&5.33&-4.00&2.67&0&0\\-4.00&-4.00&8.00&0&-4.00&4.00\\4.00&2.67&0&10.66&-4.00&2.67\\0&0&-4.00&-4.00&4.00&-4.00\\0&0&4.00&2.67&-4.00&5.33\end{bmatrix}\begin{Bmatrix}D_1\\D_2\\D_3\\D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}-2+B_1\\-0.67+B_2\\-4\\0\\-7\\0.67\end{Bmatrix}"),
 ("e_we_red", r"D_1=D_2=0:\qquad 10^{4}\begin{bmatrix}8.00&0&-4.00&4.00\\0&10.66&-4.00&2.67\\-4.00&-4.00&4.00&-4.00\\4.00&2.67&-4.00&5.33\end{bmatrix}\begin{Bmatrix}D_3\\D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}-4\\0\\-7\\0.67\end{Bmatrix}"),
 ("e_we_D", r"\{D\}=\{0,\ 0,\ {-2.101},\ {-1.825},\ {-6.402},\ {-2.301}\}\times10^{-3}"),
 ("e_we_B", r"\begin{aligned}B_1&=K_{13}D_3+K_{14}D_4-R_1=84.00-73.00+2.00=13\ \mathrm{kN}\\ B_2&=K_{23}D_3+K_{24}D_4-R_2=84.00-48.67+0.67=36\ \mathrm{kN\,m}\end{aligned}"),

 # ---------------- n6: end forces and recovery of M and V ------------------------------------------------
 ("e_endf", r"\{b\}^e=[k]^e\{d\}^e-\{q\}^e\qquad(3.65)\text{–}(3.66)"),
 ("e_we_b", r"\{b\}^1=\begin{Bmatrix}13\\36\\-9\\-14\end{Bmatrix},\qquad \{b\}^2=\begin{Bmatrix}9\\14\\-5\\0\end{Bmatrix}\qquad(\mathrm{kN},\ \mathrm{kN\,m})"),
 ("e_we_bMV", r"\begin{aligned}M(0)&=-b^1_2=-36, & M(2)&=b^1_4=-b^2_2=-14, & M(4)&=b^2_4=0\ \ \mathrm{kN\,m}\\ V(0)&=b^1_1=13, & V(2)&=-b^1_3=b^2_1=9, & V(4)&=-b^2_3=5\ \ \mathrm{kN}\end{aligned}"),
 ("e_feMV", r"\begin{aligned}M_h&=EI\,\frac{d^2N_i}{dx^2}\,d_i & &\text{(linear in each element)}\\ V_h&=EI\,\frac{d^3N_i}{dx^3}\,d_i & &\text{(constant in each element)}\end{aligned}"),
 ("e_we_feMV", r"\begin{aligned}x=0:&\quad EI\,\frac{d^2w_h}{dx^2}=-35.33\ \text{ against }\ M=-36\ \mathrm{kN\,m}\\ &\quad EI\,\frac{d^3w_h}{dx^3}=11\ \text{ against }\ V=13\ \mathrm{kN}\end{aligned}"),
 ("e_Merr", r"EI\,\frac{d^2w_h}{dx^2}\bigg|_{x=0}-M(0)=-\frac{qL_e^2}{12}=-\frac{(-2)(2)^2}{12}=0.67\ \mathrm{kN\,m}"),
 ("e_recover", r"\begin{aligned}&V(t)=b_1+\int_0^t q\,ds,\qquad M(t)=-b_2+b_1t+\int_0^t q\,(t-s)\,ds\\ &\text{element 1:}\quad M=-36+13t-t^2,\qquad V=13-2t\end{aligned}"),
 ("e_mesh", r"\begin{aligned}EI\,\frac{d^2w_h}{dx^2}\bigg|_{x=0}&=-33.33,\ {-}35.33,\ {-}35.70,\ {-}35.83,\ {-}35.96\ \ \text{for 1, 2, 3, 4, 8 elements}\\ -b^1_2&=-36.00\ \ \text{on every mesh}\end{aligned}"),

 # ---------------- Example 1: a point load inside one element ---------------------------------------------
 ("y1_data", r"\begin{aligned}&EI=26\,660\ \mathrm{kN\,m^2},\quad L=6\ \mathrm{m},\quad P=-20\ \mathrm{kN}\ \text{at}\ a=2\ \mathrm{m}\ (b=4\ \mathrm{m})\\ &w_1=w_2=0\ \text{(pin and roller)}\end{aligned}"),
 ("y1_N", r"\begin{aligned}\frac{a}{L}=\frac13:\qquad N_1(a)&=1-\frac39+\frac2{27}=0.741, &\qquad N_2(a)&=2-\frac{8}{6}+\frac{8}{36}=0.889\ \mathrm{m}\\[4pt] N_3(a)&=\frac39-\frac2{27}=0.259, &\qquad N_4(a)&=-\frac46+\frac8{36}=-0.444\ \mathrm{m}\end{aligned}"),
 ("y1_q", r"\begin{gathered}\{q\}=P\{N(a)\}=-20\begin{Bmatrix}0.741\\0.889\\0.259\\-0.444\end{Bmatrix}=\begin{Bmatrix}-14.815\\-17.778\\-5.185\\8.889\end{Bmatrix}\\[4pt] q_1+q_3=-20=P\ \checkmark,\qquad q_2+q_4+Lq_3=-40=Pa\ \checkmark\end{gathered}"),
 ("y1_k", r"\frac{EI}{L^3}=123.43:\qquad [k]=\begin{bmatrix}1481.1&4443.3&-1481.1&4443.3\\4443.3&17\,773.3&-4443.3&8886.7\\-1481.1&-4443.3&1481.1&-4443.3\\4443.3&8886.7&-4443.3&17\,773.3\end{bmatrix}"),
 ("y1_red", r"\begin{gathered}d_1=d_3=0:\qquad\begin{bmatrix}17\,773.3&8886.7\\8886.7&17\,773.3\end{bmatrix}\begin{Bmatrix}\theta_1\\\theta_2\end{Bmatrix}=\begin{Bmatrix}-17.778\\8.889\end{Bmatrix}\\[4pt] \theta_1=-1.667\times10^{-3}\ \mathrm{rad},\qquad \theta_2=1.334\times10^{-3}\ \mathrm{rad}\end{gathered}"),
 ("y1_B", r"\begin{aligned}B_1&=k_{12}\theta_1+k_{14}\theta_2-q_1=4443.3(-1.667+1.334)\times10^{-3}+14.815=13.33\ \mathrm{kN}\\ B_3&=k_{32}\theta_1+k_{34}\theta_2-q_3=-4443.3(-1.667+1.334)\times10^{-3}+5.185=6.67\ \mathrm{kN}\end{aligned}"),
 ("y1_w", r"\begin{aligned}w_h(a)&=N_2(a)\,\theta_1+N_4(a)\,\theta_2=0.889(-1.667\times10^{-3})-0.444(1.334\times10^{-3})\\&=-2.075\times10^{-3}\ \mathrm{m}\end{aligned}"),
 ("y1_exact", r"\begin{aligned}&w(a)=\frac{P\,a^2b^2}{3EIL}=\frac{-20(2)^2(4)^2}{3(26\,660)(6)}=-2.667\times10^{-3}\ \mathrm{m}\\ &\theta_1=\frac{P\,ab\,(L+b)}{6EIL}=-1.667\times10^{-3}\ \mathrm{rad}\ \checkmark\end{aligned}"),
 ("y1_M", r"\begin{aligned}&\{b\}=\{13.33,\ 0,\ 6.67,\ 0\}:\quad M(a)=b_1\,a=13.33(2)=26.67\ \mathrm{kN\,m}\ \Big(=\frac{|P|ab}{L}\Big)\\ &\text{FE field:}\quad EI\,\frac{d^2w_h}{dx^2}\bigg|_{x=a}=14.81\ \mathrm{kN\,m}\end{aligned}"),

 # ---------------- Example 2: fixed, roller, overhang ------------------------------------------------------
 ("y2_data", r"\begin{aligned}&EI=200\times10^{6}\,(2\times10^{-4})=40\,000\ \mathrm{kN\,m^2}\\ &L_1=5\ \mathrm{m},\ q=-12\ \mathrm{kN\,m^{-1}};\qquad L_2=2\ \mathrm{m},\ P=-10\ \mathrm{kN}\ \text{at node 3}\end{aligned}"),
 ("y2_k", r"\begin{gathered}[k]^1=\begin{bmatrix}3840&9600&-3840&9600\\9600&32\,000&-9600&16\,000\\-3840&-9600&3840&-9600\\9600&16\,000&-9600&32\,000\end{bmatrix}\\[6pt] [k]^2=10^4\begin{bmatrix}6&6&-6&6\\6&8&-6&4\\-6&-6&6&-6\\6&4&-6&8\end{bmatrix}\end{gathered}"),
 ("y2_q", r"\begin{aligned}&\{q\}^1=\Big\{\frac{qL_1}{2},\ \frac{qL_1^2}{12},\ \frac{qL_1}{2},\ {-}\frac{qL_1^2}{12}\Big\}=\{-30,\ {-}25,\ {-}30,\ 25\}\\ &\{q\}^2=\{0\},\qquad R_5=P=-10\end{aligned}"),
 ("y2_K", r"\begin{bmatrix}3840&9600&-3840&9600&0&0\\9600&32\,000&-9600&16\,000&0&0\\-3840&-9600&63\,840&50\,400&-60\,000&60\,000\\9600&16\,000&50\,400&112\,000&-60\,000&40\,000\\0&0&-60\,000&-60\,000&60\,000&-60\,000\\0&0&60\,000&40\,000&-60\,000&80\,000\end{bmatrix}\begin{Bmatrix}D_1\\D_2\\D_3\\D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}-30+B_1\\-25+B_2\\-30+B_3\\25\\-10\\0\end{Bmatrix}"),
 ("y2_red", r"D_1=D_2=D_3=0:\qquad\begin{bmatrix}112\,000&-60\,000&40\,000\\-60\,000&60\,000&-60\,000\\40\,000&-60\,000&80\,000\end{bmatrix}\begin{Bmatrix}D_4\\D_5\\D_6\end{Bmatrix}=\begin{Bmatrix}25\\-10\\0\end{Bmatrix}"),
 ("y2_D", r"\begin{aligned}D_4&=\theta_2=1.5625\times10^{-4}\ \mathrm{rad}\\ D_5&=w_3=-3.5417\times10^{-4}\ \mathrm{m}\\ D_6&=\theta_3=-3.4375\times10^{-4}\ \mathrm{rad}\end{aligned}"),
 ("y2_B", r"\begin{aligned}B_1&=K_{14}D_4-R_1=9600(1.5625\times10^{-4})+30=31.5\ \mathrm{kN}\\ B_2&=K_{24}D_4-R_2=16\,000(1.5625\times10^{-4})+25=27.5\ \mathrm{kN\,m}\\ B_3&=K_{34}D_4+K_{35}D_5+K_{36}D_6-R_3=7.875+21.25-20.625+30=38.5\ \mathrm{kN}\end{aligned}"),
 ("y2_b", r"\{b\}^1=\{31.5,\ 27.5,\ 28.5,\ {-}20\},\qquad \{b\}^2=\{10,\ 20,\ {-}10,\ 0\}\qquad(\mathrm{kN},\ \mathrm{kN\,m})"),
 ("y2_M", r"\begin{aligned}&M(0)=-27.5,\quad M(5)=-20\ \mathrm{kN\,m}\\ &V(t)=31.5-12t=0\ \Rightarrow\ t=2.625\ \mathrm{m}\\ &M_{\max}=-27.5+31.5t-6t^2=13.84\ \mathrm{kN\,m}\end{aligned}"),
 ("y2_check", r"\begin{aligned}&31.5+38.5=70=12(5)+10\ \checkmark\\ &\textstyle\sum M_{x=0}:\ 27.5+38.5(5)=220=60(2.5)+10(7)\ \checkmark\end{aligned}"),

 # ---------------- slides only ----------------------------------------------------------------------------
 ("d_bar_recap", r"u=N_i\,u_i,\qquad k_{ij}=\int_0^L EA\,\frac{dN_i}{dx}\frac{dN_j}{dx}\,dx,\qquad [k]=\frac{EA}{L}\begin{bmatrix}1&-1\\-1&1\end{bmatrix},\qquad \{b\}=[k]\{u\}-\{q\}"),
 ("d_pipeline", r"EI\,\frac{d^4w}{dx^4}=q\ \xrightarrow{\ w=N_id_i\ }\ \int N_i\,R\,dx=0\ \xrightarrow{\ \text{IBP}\times2\ }\ [k]\{d\}=\{q\}+\{b\}\ \xrightarrow{\ \text{assemble}\ }\ [K]\{D\}=\{R\}"),
]


def check_numbers():
    """Recompute the numbers typed above with code/fe_beam.py; stop if one disagrees."""
    import numpy as np
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "code"))
    import fe_beam as fb

    def near(a, b, tol, what):
        if abs(a - b) > tol:
            raise SystemExit(f"eqs_beam: {what}: typed {b}, code {a}")

    EI = 200e6 * 1.333e-4
    r2 = fb.beam_fem([0, 2, 4], EI, {1: "fixed"}, udl=-2.0, point_loads=[(4.0, -5.0)])
    for v, t in zip(r2["D"][2:], (-2.101e-3, -1.825e-3, -6.402e-3, -2.301e-3)):
        near(v, t, 6e-7, "Worked Example 3.1 D")
    near(r2["reactions"][1], 13, 1e-6, "B1"); near(r2["reactions"][2], 36, 1e-6, "B2")
    for v, t in zip(np.r_[r2["b"][0], r2["b"][1]], (13, 36, -9, -14, 9, 14, -5, 0)):
        near(v, t, 1e-6, "{b}")
    near(r2["K"][3, 3] / 1e4, 10.66, 0.005, "K44"); near(r2["k"][0][1, 1] / 1e4, 5.33, 3e-3, "k22")
    K, D, R = r2["K"], r2["D"], r2["R"]
    near(K[0, 2] * D[2], 84.00, 0.01, "K13 D3"); near(K[0, 3] * D[3], -73.00, 0.01, "K14 D4"); near(K[1, 3] * D[3], -48.67, 0.01, "K24 D4")
    f = fb.fe_field(r2, [0.0]); near(f["M"][0], -35.33, 0.005, "EI d^2w/dx^2 at x = 0"); near(f["V"][0], 11, 1e-6, "EI d^3w/dx^3 at x = 0")
    for ne, t in ((1, -33.33), (2, -35.33), (3, -35.70), (4, -35.83), (8, -35.96)):
        r = fb.beam_fem(np.linspace(0, 4, ne + 1), EI, {1: "fixed"}, udl=-2.0, point_loads=[(4.0, -5.0)])
        near(fb.fe_field(r, [0.0])["M"][0], t, 0.005, f"EI d^2w/dx^2 at x = 0, {ne} elements")
    ex = fb.cantilever_exact([2.0, 4.0], 4.0, EI, -2.0, -5.0)
    near(ex["w"][0], -2.101e-3, 6e-7, "w(2)"); near(ex["theta"][1], -2.301e-3, 6e-7, "theta(4)")
    xs = np.linspace(0, 4, 401); fe = fb.fe_field(r2, xs); exs = fb.cantilever_exact(xs, 4.0, EI, -2.0, -5.0)
    near(abs(fe["w"] - exs["w"]).max(), 3.13e-6, 6e-9, "Hermite error")
    near(abs(np.interp(xs, r2["x"], r2["D"][0::2]) - exs["w"]).max(), 4.56e-4, 6e-7, "linear error")
    # Example 1
    rp = fb.beam_fem([0.0, 6.0], EI, {1: "pin", 2: "pin"}, point_loads=[(2.0, -20.0)])
    for v, t in zip(rp["q"][0], (-14.815, -17.778, -5.185, 8.889)):
        near(v, t, 6e-4, "Example 1 {q}")
    near(rp["D"][1], -1.667e-3, 6e-7, "theta1"); near(rp["D"][3], 1.334e-3, 6e-7, "theta2")
    near(rp["reactions"][1], 13.33, 0.005, "B1"); near(rp["reactions"][3], 6.67, 0.005, "B3")
    near(fb.fe_field(rp, [2.0])["w"][0], -2.075e-3, 6e-7, "w_h(a)"); near(fb.recover(rp, [2.0])["w"][0], -2.667e-3, 6e-7, "w(a)")
    near(fb.recover(rp, [2.0])["M"][0], 26.67, 0.005, "M(a)"); near(fb.fe_field(rp, [2.0])["M"][0], 14.81, 0.005, "EI d^2w_h/dx^2 at x = a")
    near(rp["k"][0][1, 1], 17773.3, 0.05, "k22"); near(rp["k"][0][0, 1], 4443.3, 0.05, "k12")
    # Example 2
    ry = fb.beam_fem([0, 5, 7], 40000.0, {1: "fixed", 2: "roller"}, udl=[-12.0, 0.0], point_loads=[(7.0, -10.0)])
    for v, t in zip(ry["D"][3:], (1.5625e-4, -3.5417e-4, -3.4375e-4)):
        near(v, t, 6e-9, "Example 2 D")
    for g, t in ((1, 31.5), (2, 27.5), (3, 38.5)):
        near(ry["reactions"][g], t, 1e-6, f"Example 2 B{g}")
    for v, t in zip(np.r_[ry["b"][0], ry["b"][1]], (31.5, 27.5, 28.5, -20, 10, 20, -10, 0)):
        near(v, t, 1e-6, "Example 2 {b}")
    near(fb.recover(ry, [2.625])["M"][0], 13.84, 0.005, "Mmax")
    near(ry["K"][2, 3] * ry["D"][3], 7.875, 1e-6, "K34 D4"); near(ry["K"][2, 4] * ry["D"][4], 21.25, 1e-6, "K35 D5"); near(ry["K"][2, 5] * ry["D"][5], -20.625, 1e-6, "K36 D6")
    print("numbers checked against code/fe_beam.py")


if __name__ == "__main__":
    check_numbers()
    out = pathlib.Path(__file__).parent / "eqs_beam"
    rep = render([{"name": n, "tex": t} for n, t in EQS], out)
    bad = [n for n, r in rep.items() if "error" in r]
    print(len(rep), "equations;", "errors:" if bad else "no errors", bad or "")
