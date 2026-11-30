SEAA 4243 Finite Element Method - Python companion code
========================================================

All companion code (bar, shape functions, heat conduction, plane stress)

Files
  fe_bar.py
  fe_shape_functions.py
  fe_heat_q4.py
  fe_plane_stress.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_bar.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

Expected output: python fe_bar.py
----------------------------------------
  Cantilever bar, EA = 8e+06 kN, L = 5.0 m, P = 10.0 kN, q = 2.0 kN/m (uniform)
    exact u(L) = 9.3750e-06 m, reaction = 20.00 kN
  
  Worked Example 1.1: collocation, quartic guess, points L/3, L/2, 2L/3
  [k] (x 1):
       1.0000     0.0000     0.0000     0.0000     0.0000
       0.0000  8000000.0000  80000000.0000  600000000.0000  4000000000.0000
       0.0000     0.0000  16000000.0000  80000000.0000  266666666.6667
       0.0000     0.0000  16000000.0000  120000000.0000  600000000.0000
       0.0000     0.0000  16000000.0000  160000000.0000  1066666666.6667
    {r} = [ 0. 10. -2. -2. -2.]
    a1..a5 = [ 0.00e+00  2.50e-06 -1.25e-07  0.00e+00 -0.00e+00]   (text Table 1.1: 0, 2.5e-6, -1.25e-7, 0, 0)
    u at x = 1, 2, 3, 4: [2.375e-06 4.500e-06 6.375e-06 8.000e-06]   (2.38e-6, 4.5e-6, 6.38e-6, 8e-6)
  
  Worked Example 1.2: weighted residual, weights 1, x, x^2
  [k] (x 1):
       1.0000     0.0000     0.0000     0.0000     0.0000
       0.0000  8000000.0000  80000000.0000  600000000.0000  4000000000.0000
       0.0000     0.0000  80000000.0000  600000000.0000  4000000000.0000
       0.0000     0.0000  200000000.0000  2000000000.0000  15000000000.0000
       0.0000     0.0000  666666666.6667  7500000000.0000  60000000000.0000
    {r} = [  0.    10.   -10.   -25.   -83.33]   (text (1.27): 0, 10, -10, -25, -83.33)
    a1..a5 = [ 0.000e+00  2.500e-06 -1.250e-07  3.834e-23 -3.834e-24]
  
  Worked Example 2.1(a): two linear elements
  [k] of each element (x 1e+06):
       3.2000    -3.2000
      -3.2000     3.2000
    {q} of each element = [2.5 2.5] kN
  [K] assembled (x 1e+06):
       3.2000    -3.2000     0.0000
      -3.2000     6.4000    -3.2000
       0.0000    -3.2000     3.2000
    {R} = [ 2.5  5.  12.5]  (+ B1 at node 1)
    U = [0.0000e+00 5.4687e-06 9.3750e-06]   (text (2.62): 0, 5.47e-6, 9.38e-6)
    reaction B1 = -20.00 kN  (text (2.64): -20)
    element 1: b = [-20.  15.] kN, sigma = [-500.  375.] kN/m2, EA du/dx = 17.50 kN
    element 2: b = [-15.  10.] kN, sigma = [-375.  250.] kN/m2, EA du/dx = 12.50 kN
  
  Worked Example 2.1(b): two quadratic elements
  [k] of each element (x 1e+06):
       7.4667    -8.5333     1.0667
      -8.5333    17.0667    -8.5333
       1.0667    -8.5333     7.4667
    {q} of each element = [0.8333 3.3333 0.8333] kN  (qL/6, 2qL/3, qL/6)
    U = [0.0000e+00 2.9297e-06 5.4688e-06 7.6172e-06 9.3750e-06]
    exact at the same x: [0.0000e+00 2.9297e-06 5.4687e-06 7.6172e-06 9.3750e-06]
    reaction B1 = -20.00 kN
  
  When the guess cannot hold the exact solution: parabolic load q = 2 (x/L)^2, quadratic guess
    collocation at L/2   u(L) = 7.0312e-06 m, reaction = 12.500 kN
    weighted residual    u(L) = 7.2917e-06 m, reaction = 13.333 kN
    exact                u(L) = 7.8125e-06 m, reaction = 13.333 kN
  
  Mesh study, sine load q = 2 sin(pi x / L), linear elements
    exact: u(L) = 8.239437e-06 m, u(0.3L) = 2.984147e-06 m, F(0) = 16.3662 kN
    ne   u(L)          u(0.3L)       F at x=0 from EA du/dx   -b1 of element 1
     1   8.239437e-06  2.471831e-06     13.1831                16.3662
     2   8.239437e-06  2.851785e-06     15.2095                16.3662
     4   8.239437e-06  2.956707e-06     16.0489                16.3662
     8   8.239437e-06  2.974521e-06     16.2850                16.3662
    16   8.239437e-06  2.982615e-06     16.3458                16.3662
    The nodal displacements and the end forces b = k u - q are exact on every mesh; between the nodes,
    u and EA du/dx are not, and they converge as the mesh is refined.
    saved bar_u.png
    saved bar_F.png

Expected output: python fe_shape_functions.py
----------------------------------------
  Q4 element a = 2 m, b = 1 m, point (1.5, 0.3) m
    N1..N4      = [0.175 0.525 0.225 0.075]   (expected 0.175 0.525 0.225 0.075)
    sum N_i     = 1.0
    T           = 136.0 K  (expected 136.0)
    dN/dx       = [-0.35  0.35  0.15 -0.15]   (expected -0.35 0.35 0.15 -0.15)
    gradient    = [20. 20.] K/m  (expected 20 20)
    flux, k = 2 = [-40. -40.] W/m2 (expected -40 -40)
    checks (Kronecker, partition of unity): (True, True)
  
  Q8 element at the centre: N1..N8 = [-0.25 -0.25 -0.25 -0.25  0.5   0.5   0.5   0.5 ]
    corner functions are -0.25 there; sum = 1.0
    checks (Kronecker, partition of unity): (True, True)
  saved shape_functions_q4.png
  saved shape_functions_q8.png

Expected output: python fe_heat_q4.py
----------------------------------------
  Text Sec. 2.3, 2 x 2 mesh
    element s1..s4 = [ 200.  -50. -100.  -50.]  (expected 200 -50 -100 -50)
    [K] =
  [[ 200.  -50.    0.  -50. -100.    0.    0.    0.    0.]
   [ -50.  400.  -50. -100. -100. -100.    0.    0.    0.]
   [   0.  -50.  200.    0. -100.  -50.    0.    0.    0.]
   [ -50. -100.    0.  400. -100.    0.  -50. -100.    0.]
   [-100. -100. -100. -100.  800. -100. -100. -100. -100.]
   [   0. -100.  -50.    0. -100.  400.    0. -100.  -50.]
   [   0.    0.    0.  -50. -100.    0.  200.  -50.    0.]
   [   0.    0.    0. -100. -100. -100.  -50.  400.  -50.]
   [   0.    0.    0.    0. -100.  -50.    0.  -50.  200.]]
    {R} = [ 37.5  75.   37.5  75.  150.   75.   37.5  75.   37.5]
    T2 = T6 = 0.4821, T3 = 0.6214, T5 = 0.3857 degC  (text (2.55): 0.4821, 0.6214, 0.3857)
    heat at fixed nodes [1, 4, 7, 8, 9] = [-100.18 -161.79  -76.07 -161.79 -100.18] W
    energy balance: generated 600.0 W, removed 600.0 W
    T(0.3, 0.2) = 0.2661 degC in element 1  (Activity 6: 0.266)
    flux at the centroid of element 2 = (-70.7, 70.7) W/m2  (-70.5, +70.5)
  
  Mesh study, T at the corner (1, 0); exact 0.5894 degC
     1 x 1   T = 0.7500
     2 x 2   T = 0.6214  change -20.69 %
     4 x 4   T = 0.5968  change -4.13 %
     8 x 8   T = 0.5912  change -0.95 %
    16 x 16  T = 0.5898  change -0.23 %
    32 x 32  T = 0.5895  change -0.06 %
  
  Plate with an inward flux, 2 x 2 mesh
    T5 = 455.56 K, T6 = 511.11 K  (expected 455.56, 511.11)
    heat at nodes 1, 4, 7 = [ -62.5 -125.   -62.5] W; flux in = 250.0 W
  saved temperature_16x16.png

Expected output: python fe_plane_stress.py
----------------------------------------
  Text cantilever, 4-node 2 x 2 mesh, (3.44)-(3.49) (nodes 1-3 along the bottom)
    node 1: u = +0.000000  v = +0.000000 m
    node 2: u = -0.030966  v = -0.045520 m
    node 3: u = -0.041967  v = -0.130578 m
    node 4: u = +0.000000  v = +0.000000 m
    node 5: u = +0.000000  v = -0.043013 m
    node 6: u = +0.000000  v = -0.130421 m
    node 7: u = +0.000000  v = +0.000000 m
    node 8: u = +0.030966  v = -0.045520 m
    node 9: u = +0.041967  v = -0.130578 m
    tip deflection = -0.1306 m  (text: -0.131)
    reactions: Rx = -0.0 N, Ry = 10000.0 N, M = 40000.0 N m  (10 kN up, 40 kN m)
    stress at (3.5, 1.3) = [ 315.2  -44.9 -310.9] kN/m2  (315.2, -44.9, -310.9)
    principal 494.4, -224.1 kN/m2 at -30.0 deg; von Mises 636.8  (494.4, -224.1; 636.8)
  
  Convergence of the tip deflection; Timoshenko beam 0.160 + 0.032 = 0.192 m
    4-node  2 x 1  dofs    12  tip -0.1267 m
    4-node  2 x 2  dofs    18  tip -0.1306 m
    4-node  4 x 2  dofs    30  tip -0.1643 m
    4-node  8 x 4  dofs    90  tip -0.1824 m
    4-node 16 x 8  dofs   306  tip -0.1886 m
    4-node 32 x 16 dofs  1122  tip -0.1906 m
    8-node  2 x 1  dofs    26  tip -0.1780 m
    8-node  4 x 2  dofs    74  tip -0.1885 m
    8-node  8 x 4  dofs   242  tip -0.1906 m
    8-node 16 x 8  dofs   866  tip -0.1913 m
  
  8-node 16 x 8: sxx(2.0, 1.3) = 900.4 kN/m2 (beam theory 900); sxx(3.5, 1.3) = 143.3 (beam 225: end effect, St-Venant)
  
  Fixed corner: sxx at the centroid of the top-left element grows with every refinement (a singularity)
    4-node 8 x 4: 4134 kN/m2
    4-node 16 x 8: 5372 kN/m2
    4-node 32 x 16: 6400 kN/m2
  saved von_mises_q8_16x8.png

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
