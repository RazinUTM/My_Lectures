SEAA 4243 Finite Element Method - Python companion code
========================================================

All companion code (bar, beam, truss, frame, buckling, vibration, shape functions, heat conduction, plane stress)

Files
  fe_bar.py
  fe_beam.py
  fe_truss.py
  fe_frame.py
  fe_buckling.py
  fe_vibration.py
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

Expected output: python fe_beam.py
----------------------------------------
  Worked Example 3.1: cantilever, L = 4 m, EI = 200e6 x 1.333e-4 = 26660 kNm2, q = -2 kN/m, P = -5 kN
  
  Element stiffness (3.53), both elements, Le = 2 m
  [k1] = [k2] (x 10000):
       4.00     4.00    -4.00     4.00
       4.00     5.33    -4.00     2.67
      -4.00    -4.00     4.00    -4.00
       4.00     2.67    -4.00     5.33
    (text: 4.00 4.00 -4.00 4.00 / 4.00 5.33 -4.00 2.67 / -4.00 -4.00 4.00 -4.00 / 4.00 2.67 -4.00 5.33)
    12EI/L^3 = 6EI/L^2 = 39990, 4EI/L = 53320, 2EI/L = 26660 kN(m)
    same matrix by Gauss quadrature of (3.38): max difference 2.2e-11
  Element loads {q} (3.54), (3.55): [-2.00, -0.67, -2.00, 0.67]  (text: -2, -0.67, -2, 0.67, each element)
    plus the end load P = -5 kN added to R5 (the text writes it in {r2} as -2 - 5)
  [K] assembled (3.56) (x 10000):
       4.00     4.00    -4.00     4.00     0.00     0.00
       4.00     5.33    -4.00     2.67     0.00     0.00
      -4.00    -4.00     8.00     0.00    -4.00     4.00
       4.00     2.67     0.00    10.66    -4.00     2.67
       0.00     0.00    -4.00    -4.00     4.00    -4.00
       0.00     0.00     4.00     2.67    -4.00     5.33
    (text row 4: 4.00 2.67 0 10.7 -4.00 2.67)
  {R} (3.57) without reactions: [-2.00, -0.67, -4.00, 0.00, -7.00, 0.67]  (text: -2 + B1, -0.67 + B2, -4, 0, -7, 0.67)
  condensed [K], D1 = D2 = 0 struck (3.59) (x 10000):
       8.00     0.00    -4.00     4.00
       0.00    10.66    -4.00     2.67
      -4.00    -4.00     4.00    -4.00
       4.00     2.67    -4.00     5.33
    {R} condensed: [-4.00, 0.00, -7.00, 0.67]   (text: -4, 0, -7, 0.67)
  D (3.60): [0.000e+00, 0.000e+00, -2.101e-03, -1.825e-03, -6.402e-03, -2.301e-03]
    (text: 0, 0, -2.10e-3, -1.83e-3, -6.40e-3, -2.30e-3)
    exact (3.52) at x = 2: w = -2.101e-03, theta = -1.825e-03; at x = 4: w = -6.402e-03, theta = -2.301e-03
  Reactions (3.62): B1 = 13.00 kN (13), B2 = 36.00 kNm (36); statics: 13 kN, 36 kNm
  Element end forces {b} = [k]{d} - {q}:
    element 1 (3.65): [13.00, 36.00, -9.00, -14.00]  (text: 13, 36, -9, -14)
    element 2 (3.66): [9.00, 14.00, -5.00, 0.00]  (text: 9, 14, -5, 0)
    meaning (sagging M, V = dM/dx): V(0) = 13, M(0) = -36, V(2) = 9, M(2) = -14, V(4-) = 5, M(4) = 0
  
  Tables 3.1 and 3.3: deflection w [m]
    x            0          1          2          3          4
    exact      0.00e+00  -5.97e-04  -2.10e-03  -4.14e-03  -6.40e-03   (text: 0, -6.0e-4, -2.1e-3, -4.1e-3, -6.4e-3)
    FEM-2      0.00e+00  -5.94e-04  -2.10e-03  -4.13e-03  -6.40e-03   (text: 0, -, -2.1e-3, -, -6.4e-3; x = 1, 3 by N_i d_i)
    FEM-4      0.00e+00  -5.97e-04  -2.10e-03  -4.14e-03  -6.40e-03   (text: 0, -6.0e-4, -2.1e-3, -4.1e-3, -6.4e-3)
    FEM-2 at x = 1, 3 differs from exact by 3.13e-06, 3.13e-06 m = -q Le^4/(384 EI): the nodal values are exact; between
    the nodes the cubic interpolation misses the quartic part only (the text calls the 2-element result poor,
    but it shows FE values at the nodes only, Fig. 3.8).
  Tables 3.2 and 3.4: B1, B2 with 4 elements = 13.00, 36.00  (13, 36)
  
  Bending moment and shear along the beam, 2 elements (exact M = -36 + 13x - x^2, V = 13 - 2x)
    x       M exact  M=EI w''  M from {b}    V exact  V=EI w'''  V from {b}   w from {b}  w exact
    0.000   -36.000   -35.333    -36.000     13.000    11.000     13.000   0.0000e+00 0.0000e+00
    1.000   -24.000   -24.333    -24.000     11.000    11.000     11.000   -5.9702e-04 -5.9702e-04
    1.999   -14.009   -13.344    -14.009      9.002    11.000      9.002   -2.0987e-03 -2.0987e-03
    2.000   -14.000   -13.333    -14.000      9.000     7.000      9.000   -2.1005e-03 -2.1005e-03
    3.000    -6.000    -6.333     -6.000      7.000     7.000      7.000   -4.1354e-03 -4.1354e-03
    4.000     0.000     0.667      0.000      5.000     7.000      5.000   -6.4016e-03 -6.4016e-03
    EI w'' and EI w''' of the elements are linear and constant: right on average, wrong at the ends of a
    loaded element; statics from {b} (recover) gives the exact M, V and w.
  
  Misprints in the text (Chapter 3)
    * Fig. 3.7 and the Matlab code: E = 200e6 kN m^-1 should read kN m^-2 (kN/m2).
    * (3.41): d2N2/dx2 = -4/L + 6x/L^2, printed as 6x/L^2 + 4/L; (3.42): d2N4/dx2 = -2/L + 6x/L^2, printed
      as 6x/L^2 + 2/L. The results 6EI/L^2 and -6EI/L^2 are still right because int N1'' dx = int N3'' dx = 0.
    * (3.27), (3.28): with (3.11a-d) the boundary terms should read
          + Ni|L VL + Ni|0 V0 - dNi/dx|L ML - dNi/dx|0 M0,   i.e. b1 = V0, b2 = -M0, b3 = VL, b4 = -ML.
      (3.26) has the shear terms right, -(-Ni|L VL - Ni|0 V0). (3.27) drops the inner minus and prints
      -(Ni|L VL - Ni|0 V0), so its VL term has the wrong sign; (3.28) keeps that slip and also prints
      +dNi/dx|L ML where -dNi/dx|L ML is right ([Ni' EI w'']_0^L with EI w''(L) = -ML, (3.11d)); its
      -dNi/dx|0 M0 term is right. (3.31) has both moment terms right but still the VL slip; for i = 4 that
      does no harm (N4|L = 0), so (3.32) and (3.33) are right. Check with Example 3.1:
      b3 of element 2 = -5.00 = VL (VL = -5 kN in (3.51a)), b4 = 0.00 = -ML.
    * (3.48), p. 84: row 2, column 4 is printed k^2_24; it should be k^1_24. Rows and columns 1-2 belong to
      element 1 only (row 1 has k^1_14 correctly, and [K] is symmetric with k^1_42 in row 4, column 2).
      The right-hand side r1^1, r2^1, r3^1 + r1^2, r4^1 + r2^2, r3^2, r4^2 is right.
    * Wording: after (3.30), 'what remains on the right side of Eq. (3.30)' means Eq. (3.28); p. 79 says
      '(3.36) has been derived for one particular bar element' and p. 82 (Sec. 3.6) 'two bar elements',
      both meaning beam elements.
    * Matlab code: R(3:6) = R(3:6) + r1 should be + r2 (no effect here since r1 = r2); '% Bar length'
      means beam length.
  
  Simply supported beam, L = 6.0 m, EI = 26660 kNm2, q = -10.0 kN/m
    2 elements: w(L/2) = -6.32971e-03 m, exact 5qL^4/(384EI) = -6.32971e-03 m
    theta(0) = -3.37584e-03, exact qL^3/(24EI) = -3.37584e-03
    reactions B1, B5 = 30.000, 30.000 kN (exact -qL/2 = 30.000)
    M(L/2): EI w'' = 52.500, from {b} = 45.000, exact -qL^2/8 = 45.000 kNm
  
  Fixed-fixed beam, L = 6.0 m, q = -10.0 kN/m, 2 elements
    w(L/2) = -1.26594e-03 m, exact qL^4/(384EI) = -1.26594e-03 m
    reactions B1, B2, B5, B6 = 30.000, 30.000, 30.000, -30.000  (exact -qL/2 = 30.000 kN, -/+ qL^2/12 = 30.000 kNm)
    M from {b} at x = 0, L/4, L/2, L: [-30.000, 3.750, 15.000, -30.000]  exact: [-30.000, 3.750, 15.000, -30.000]  (qL^2/12 at the ends, hogging)
    max |w from {b} - w|, |theta from {b} - theta| = 4.3e-19, 4.9e-19
  
  Two-span continuous beam, spans 5.0 m, q = -10.0 kN/m, 2 elements per span
    reactions = 18.750, 62.500, 18.750 kN  (exact 3qL/8, 10qL/8, 3qL/8 = 18.750, 62.500, 18.750)
    M over the middle support = -31.250 kNm  (exact qL^2/8 = -31.250, hogging)
  
  One element, simply supported, P = -20.0 kN at x = L/3 (inside the element): {q} = [-14.815, -17.778, -5.185, 8.889]
    theta(0) = -1.66708e-03, exact P a b (L + b)/(6 EI L) = -1.66708e-03
    w(L/3): N_i d_i = -2.07459e-03, from {b} = -2.66733e-03, exact P a^2 b^2 / (3 EI L) = -2.66733e-03 m
  
  Mesh study, simply supported beam, L = 6.0 m, q = -10.0 kN/m: largest error along the beam
    (nodal w and theta are exact on every mesh; the FE field between the nodes converges)
    ne   max|w_h - w|  rate   max|EI w_h'' - M|  rate   max|EI w_h''' - V|  rate   max|M from {b} - M|
     1   1.266e-03          3.000e+01               3.000e+01                2.1e-14
     2   7.912e-05   4.00   7.500e+00        2.00   1.500e+01         1.00   4.4e-14
     4   4.945e-06   4.00   1.875e+00        2.00   7.500e+00         1.00   9.9e-14
     8   3.090e-07   4.00   4.688e-01        2.00   3.750e+00         1.00   2.3e-12
    16   1.931e-08   4.00   1.172e-01        2.00   1.875e+00         1.00   3.1e-11
    Rates 4, 2, 1: w_h is the cubic interpolant of the exact w (error q Le^4/(384 EI) at mid-element),
    M_h = EI w_h'' is linear and V_h = EI w_h''' constant in each element.
    Sine load q = -10 sin(pi x / L) (consistent loads by Gauss quadrature):
      ne = 1: max nodal error in w = 6.1e-19 m, w(L/2) from {b} = -4.990515e-03 (exact -4.990515e-03)
      ne = 2: max nodal error in w = 8.7e-19 m, w(L/2) from {b} = -4.990515e-03 (exact -4.990515e-03)
      ne = 4: max nodal error in w = 5.2e-18 m, w(L/2) from {b} = -4.990515e-03 (exact -4.990515e-03)
    saved beam_w.png
    saved beam_MV.png

Expected output: python fe_truss.py
----------------------------------------
  Assembly map of Fig. 4.4 (element 1: node 1 -> 2, element 2: node 2 -> 3)
    element 1: dofs [1, 2, 3, 4];  k11->K11  k13->K13  k31->K31  k33->K33
    element 2: dofs [3, 4, 5, 6];  k11->K33  k13->K35  k31->K53  k33->K55
    k^2_31 -> K53  (text: K53)
  
  Worked Example 4.1 (Fig. 4.5): E = 200e6 kN/m2, A = 0.04 m2, 10 kN down at node 2, U1 = U2 = U5 = 0
    text's data, as in its MATLAB code (Sec. 4.4.1): L = 4, 6.4, 5 m; beta = 0, 128.7, 90 deg
  
    Local stiffness (4.19)-(4.21):
      [k'1] = 2.0000 x 1e6 [[1, -1], [-1, 1]]   (text 2.00 x 1e6)
      [k'2] = 1.2500 x 1e6 [[1, -1], [-1, 1]]   (text 1.25 x 1e6)
      [k'3] = 1.6000 x 1e6 [[1, -1], [-1, 1]]   (text 1.60 x 1e6)
  
    Element global stiffness [k] = [T]^T [k'] [T]  (4.22)-(4.24):
    [k1], beta = 0 deg   (text (4.22): 2.00, -2.00 at (1,1), (1,3), (3,1), (3,3)) (x 1e+06):
         2.0000     0.0000    -2.0000     0.0000
         0.0000     0.0000     0.0000     0.0000
        -2.0000     0.0000     2.0000     0.0000
         0.0000     0.0000     0.0000     0.0000
    [k2], beta = 128.7 deg (text (4.23): 4.89, -6.10, -4.89, 6.10 / 7.61 ...) (x 100000):
         4.8866    -6.0995    -4.8866     6.0995
        -6.0995     7.6134     6.0995    -7.6134
        -4.8866     6.0995     4.8866    -6.0995
         6.0995    -7.6134    -6.0995     7.6134
    [k3], beta = 90 deg  (text (4.24): 1.60, -1.60 at (2,2), (2,4), (4,2), (4,4)) (x 1e+06):
         0.0000     0.0000     0.0000     0.0000
         0.0000     1.6000     0.0000    -1.6000
         0.0000     0.0000     0.0000     0.0000
         0.0000    -1.6000     0.0000     1.6000
      explicit form (4.13) agrees with [T]^T[k'][T] to 1.2e-10 kN/m
      c, s of element 2 = -0.62524, 0.78043
  
    Assembled [K] (4.25):   (text: 20 0 -20 0 0 0 / 0 16 0 0 0 -16 / -20 0 24.9 -6.10 -4.89 6.10 /
                             0 0 -6.10 7.61 6.10 -7.61 / 0 0 -4.89 6.10 4.89 -6.10 / 0 -16 6.10 -7.61 -6.10 23.6)
    [K] (x 100000):
        20.0000     0.0000   -20.0000     0.0000     0.0000     0.0000
         0.0000    16.0000     0.0000     0.0000     0.0000   -16.0000
       -20.0000     0.0000    24.8866    -6.0995    -4.8866     6.0995
         0.0000     0.0000    -6.0995     7.6134     6.0995    -7.6134
         0.0000     0.0000    -4.8866     6.0995     4.8866    -6.0995
         0.0000   -16.0000     6.0995    -7.6134    -6.0995    23.6134
    {R} (4.26) = [  0.   0.   0. -10.   0.   0.] + B1, B2, B5 at dofs 1, 2, 5   (text: 0+B1, 0+B2, 0+0, 0-10, 0+B5, 0+0)
    reduced system (4.28): free dofs [3, 4, 6]
    [K] reduced  (text: 24.9 -6.10 6.10 / -6.10 7.61 -7.61 / 6.10 -7.61 23.6) (x 100000):
        24.8866    -6.0995     6.0995
        -6.0995     7.6134    -7.6134
         6.0995    -7.6134    23.6134
  
    Solution (4.29):
      U1 =  0.00000e+00 m   (text 0)
      U2 =  0.00000e+00 m   (text 0)
      U3 = -4.00576e-06 m   (text -4.01e-6)
      U4 = -2.25940e-05 m   (text -2.26e-5)
      U5 =  0.00000e+00 m   (text 0)
      U6 = -6.25000e-06 m   (text -6.25e-6)
    [K]{U} (4.30) = [  8.012  10.     -0.    -10.     -8.012   0.   ]   (text: 8, 10, 0, -10, -8, 0)
    Reactions (4.31), Table 4.2:
      B1 =  8.0115 kN   (text 8)
      B2 =  10.0000 kN   (text 10)
      B5 = -8.0115 kN   (text -8)
      check: sum of x forces = 0.0e+00, sum of y forces = 0.0e+00
  
    Element global dofs (4.32): u^1 = [0, 0, -4.01e-06, -2.26e-05]; u^2 = [-4.01e-06, -2.26e-05, 0, -6.25e-06]; u^3 = [0, 0, 0, -6.25e-06]
    Back to the members (4.33)-(4.41):
    Element 1: beta = 0 deg, L = 4.0000 m, dofs [1, 2, 3, 4]
      {u'} = [T]{u} = [0, -4.01e-06] m   (text 0, -4.01e-6)
      {b'} = [k']{u'} = [8.012, -8.012] kN   (text 8, -8)
      {sigma} = {b'}/A = [200.29, -200.29] kN/m2   (text 200, -200)
      N = b'2 = -8.012 kN (compression), sigma = N/A = -200.29 kN/m2   (text Table 4.3: 8 compression)
    Element 2: beta = 128.7 deg, L = 6.4000 m, dofs [3, 4, 5, 6]
      {u'} = [T]{u} = [-1.51e-05, -4.88e-06] m   (text -1.51e5 [misprint, read -1.51e-5], -4.9e-6)
      {b'} = [k']{u'} = [-12.813, 12.813] kN   (text -12.8, 12.8)
      {sigma} = {b'}/A = [-320.34, 320.34] kN/m2   (text -320.2, 320.2)
      N = b'2 = +12.813 kN (tension), sigma = N/A = +320.34 kN/m2   (text Table 4.3: 12.8 tension)
    Element 3: beta = 90 deg, L = 5.0000 m, dofs [1, 2, 5, 6]
      {u'} = [T]{u} = [0, -6.25e-06] m   (text 0, -6.25e-6)
      {b'} = [k']{u'} = [10.000, -10.000] kN   (text 10, -10)
      {sigma} = {b'}/A = [250.00, -250.00] kN/m2   (text 250, -250)
      N = b'2 = -10.000 kN (compression), sigma = N/A = -250.00 kN/m2   (text Table 4.3: 10 compression)
  
    Where the text differs from this printout
     * (4.35): u'1 of element 2 is printed -1.51 x 10^5. It is -1.51 x 10^-5 m:
         c U3 + s U4 = -0.6252 x (-4.01e-06) + 0.7804 x (-2.26e-05) = -1.5128e-05 m;
         (4.36) then gives b' = 1.25e6 x (-1.51e-5 + 4.88e-6) = -12.8 kN only with the negative exponent.
     * (4.40): sigma2 is printed 320.2 kN/m2. The text's own data (beta2 = 128.7 deg) give N2 = 12.8134 kN,
         sigma2 = 320.34 -> 320.3; 320.2 is the exact-geometry value 2 sqrt(41) / 0.04 = 320.16 (below).
         Every other printed number is the text's data to the printed digits (B1 = 8.01, N1 = 8.01 print as 8).
     * (4.24): the product for element 3 is written with [k'2]; it is [k'3] (the result, 1.60e6, is right).
     * Sec. 4.2.2, element 1, last row: 'k14 -> K44' should read k44 -> K44.
     * Table 4.1 is titled 'local dofs' but lists the global nodal dofs U1 ... U6; the local dofs of
         element 2 are [-1.51e-05, -4.88e-06] m, not U3, U4.
  
  The same truss from the node coordinates (L2 = sqrt(41) m, beta2 = atan2(5, -4))
    beta2 = 128.6598 deg, L2 = 6.4031 m, EA/L2 = 1.24939 x 1e6
    dof   FEM (coordinates)   closed form         FEM (text's data)
    U1    0.000000e+00      0.000000e+00      0.000000e+00
    U2    0.000000e+00      0.000000e+00      0.000000e+00
    U3   -4.000000e-06     -4.000000e-06     -4.005755e-06
    U4   -2.257640e-05     -2.257640e-05     -2.259396e-05
    U5    0.000000e+00      0.000000e+00      0.000000e+00
    U6   -6.250000e-06     -6.250000e-06     -6.250000e-06
    N1   -8.000000        -8.000000        -8.011511 kN
    N2    12.806248         12.806248         12.813442 kN
    N3   -10.000000        -10.000000        -10.000000 kN
    B1    8.000000         8.000000         8.011511 kN
    B2    10.000000         10.000000         10.000000 kN
    B5   -8.000000        -8.000000        -8.011511 kN
    max |FEM - closed form|: U 0.0e+00 m, N 0.0e+00 kN
    method of joints (no stiffness): N = [ -8.      12.8062 -10.    ], B = B1 = 8.0000, B2 = 10.0000, B5 = -8.0000
  
  Input-precision study: beta2 and L2 given to more digits (the bar element itself is exact here,
  so the only error in Worked Example 4.1 is the rounding of the input data)
    beta2 (deg)    L2 (m)       U3 (m)          U4 (m)          sigma2 (kN/m2)   |U4 error|
    128.7          6.4          -4.005755e-06   -2.259396e-05     320.3361       1.76e-08
    128.66         6.40         -4.000027e-06   -2.257011e-05     320.1571       6.29e-09
    128.660        6.403        -4.000027e-06   -2.257626e-05     320.1571       1.40e-10
    128.6598       6.4031       -3.999999e-06   -2.257635e-05     320.1562       5.46e-11
    128.659808     6.403124     -4.000000e-06   -2.257640e-05     320.1562       6.38e-13
    128.6598082541  6.40312424   -4.000000e-06   -2.257640e-05     320.1562       6.14e-17
    exact          6.40312424   -4.000000e-06   -2.257640e-05     320.1562
    (the text's row is beta2 = 128.7, L2 = 6.4)
  
  A small determinate truss: span 6 m, height 4 m, 16 kN down at the apex; node 1 pinned,
  node 2 on a roller (U4 = 0); members 1: 1 -> 2 (tie), 2: 2 -> 3, 3: 1 -> 3 (rafters); EA = 8e6 kN
    Joint 3: 2 N sin(alpha) = -16 with sin(alpha) = 4/5 -> rafters N = -10 kN; joint 1: N_tie = -N cos(alpha) = 6 kN
    member  joints      FEM         closed form
    1        6.0000    6.0000     6.0000 kN  (tension)
    2       -10.0000   -10.0000    -10.0000 kN  (compression)
    3       -10.0000   -10.0000    -10.0000 kN  (compression)
    B1       0.0000    0.0000     0.0000 kN
    B2       8.0000    8.0000     8.0000 kN
    B4       8.0000    8.0000     8.0000 kN
    apex deflection: FEM U6 = -9.500000e-06 m, virtual work = -9.500000e-06 m; roller U3 = 4.5000e-06 (4.5000e-06) m
    span/height   N_rafter FEM / exact      U6 FEM / exact (m)
    6              -25.2982 /  -25.2982   -5.86228e-05 / -5.86228e-05
    3              -14.4222 /  -14.4222   -1.84680e-05 / -1.84680e-05
    1.5            -10.0000 /  -10.0000   -9.50000e-06 / -9.50000e-06
    0.75            -8.5440 /   -8.5440   -1.01674e-05 / -1.01674e-05
    With joint loads only, u is linear along every member, which is exactly the two-node element's
    shape: the finite element answer equals the closed form on the coarsest mesh.
    saved truss_deformed.png

Expected output: python fe_frame.py
----------------------------------------
  Worked Example 4.2 (Fig. 4.10): E = 200e6 kN/m2, A = 0.04 m2, I = 1.333e-4 m4 (the MATLAB code's value)
    element 1: node 1 -> 2, L = 5 m, beta = 90 deg; element 2: node 2 -> 3, L = 4 m, beta = 0
    10 kN in +x at node 2 (D4), 5 kN/m down on element 2 (q = -5), D1 = D2 = D7 = D8 = D9 = 0
  
    Local stiffness (4.52), (4.54):
    [k'1] (x 1000):
       1600.000      0.000      0.000  -1600.000      0.000      0.000
          0.000      2.559      6.398      0.000     -2.559      6.398
          0.000      6.398     21.328      0.000     -6.398     10.664
      -1600.000      0.000      0.000   1600.000      0.000      0.000
          0.000     -2.559     -6.398      0.000      2.559     -6.398
          0.000      6.398     10.664      0.000     -6.398     21.328
      [k'1] (4.52): 36 of 36 entries agree with the text to the printed digits
    [k'2] (x 1000):
       2000.000      0.000      0.000  -2000.000      0.000      0.000
          0.000      4.999      9.997      0.000     -4.999      9.997
          0.000      9.997     26.660      0.000     -9.997     13.330
      -2000.000      0.000      0.000   2000.000      0.000      0.000
          0.000     -4.999     -9.997      0.000      4.999     -9.997
          0.000      9.997     13.330      0.000     -9.997     26.660
      [k'2] (4.54): 36 of 36 entries agree with the text to the printed digits
    Local loads {q'} (4.53), (4.55):  (the b' are the unknown end forces at the supports)
      {q'1} = [0. 0. 0. 0. 0. 0.]    (text: 0, 0, 0, 0, 0, 0)
      {q'2} = [  0.     -10.      -6.6667   0.     -10.       6.6667]    (text: 0, -10, -6.67, 0, -10, 6.67)
  
    Element global stiffness [k] = [T]^T [k'] [T]  (4.56), (4.58):
      [T1] (beta = 90 deg): rows [[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]] on each node
    [k1] (x 1000):
          2.559      0.000     -6.398     -2.559      0.000     -6.398
          0.000   1600.000      0.000      0.000  -1600.000      0.000
         -6.398      0.000     21.328      6.398      0.000     10.664
         -2.559      0.000      6.398      2.559      0.000      6.398
          0.000  -1600.000      0.000      0.000   1600.000      0.000
         -6.398      0.000     10.664      6.398      0.000     21.328
      [k1] (4.56): 36 of 36 entries agree with the text to the printed digits
      [k2] (4.58) (= [k'2], beta = 0): 36 of 36 entries agree with the text to the printed digits
    {r} = [T]^T {r'}  (4.57), (4.59): {r2} = [  0.     -10.      -6.6667   0.     -10.       6.6667] + [T2]^T {b'2}
  
    Assembled [K] (4.60):
    [K] (x 1000):
          2.559      0.000     -6.398     -2.559      0.000     -6.398      0.000      0.000      0.000
          0.000   1600.000      0.000      0.000  -1600.000      0.000      0.000      0.000      0.000
         -6.398      0.000     21.328      6.398      0.000     10.664      0.000      0.000      0.000
         -2.559      0.000      6.398   2002.559      0.000      6.398  -2000.000      0.000      0.000
          0.000  -1600.000      0.000      0.000   1604.999      9.997      0.000     -4.999      9.997
         -6.398      0.000     10.664      6.398      9.997     47.988      0.000     -9.997     13.330
          0.000      0.000      0.000  -2000.000      0.000      0.000   2000.000      0.000      0.000
          0.000      0.000      0.000      0.000     -4.999     -9.997      0.000      4.999     -9.997
          0.000      0.000      0.000      0.000      9.997     13.330      0.000     -9.997     26.660
      [K] (4.60): 81 of 81 entries agree with the text to the printed digits
    {R} (4.61) = [  0.       0.       0.      10.     -10.      -6.6667   0.     -10.       6.6667] + B1, B2, B7, B8, B9
      (text: 0+B1, 0+B2, 0+0, 0+10, -10+0, -6.67+0, 0+B7, -10+B8, 6.67+B9)
    Reduced system (4.63), free dofs [3, 4, 5, 6]
    [K] reduced (x 1000):
         21.328      6.398      0.000     10.664
          6.398   2002.559      0.000      6.398
          0.000      0.000   1604.999      9.997
         10.664      6.398      9.997     47.988
      reduced [K] (4.63): 16 of 16 entries agree with the text to the printed digits
      right-hand side = [  0.      10.     -10.      -6.6667]   (text: 0, 10, -10, -6.67)
  
    Solution (4.64):
      D3       =  7.6151e-05 m/rad [text 7.62e-5]  ok
      D4       =  5.2470e-06 m     [text 5.25e-6]  ok
      D5       = -5.2622e-06 m     [text -5.26e-6]  ok
      D6       = -1.5545e-04 m/rad [text -1.55e-4]  ok
      D1 = D2 = D7 = D8 = D9 = 0 (supports)
  
    Reactions (4.65)-(4.66), B = [K]{D} - {R}:
      B1       =  0.4940 kN    [text 0.49]  ok
      B2       =  8.4196 kN    [text 8.42]  ok
      B7       = -10.4940 kN    [text -10.49]  ok
      B8       =  11.5804 kN    [text 11.58]  ok
      B9       = -8.7914 kN m  [text -8.79]  ok
      whole-frame equilibrium: sum Fx = 0.0e+00, sum Fy = 0.0e+00 kN, sum M = 0.0e+00 kN m
      (B1 + B7 = -10.0000 = -10;  B2 + B8 = 20.0000 = 5 x 4)
  
    Element 1: {d'1} = [T1]{d1}  (4.67), (4.69)
      d'1      =  0.0000e+00       [text 0]  ok
      d'2      =  0.0000e+00       [text 0]  ok
      d'3      =  7.6151e-05       [text 7.62e-5]  ok
      d'4      = -5.2622e-06       [text -5.26e-6]  ok
      d'5      = -5.2470e-06       [text -5.25e-6]  ok
      d'6      = -1.5545e-04       [text -1.55e-4]  ok
    {b'1} = [k'1]{d'1} - {q'1}  (4.70)
      b'1      =  8.4196 kN    [text 8.42]  ok
      b'2      = -0.4940 kN    [text -0.49]  ok
      b'3      =  0.0000 kN m  [text 0.00]  ok
      b'4      = -8.4196 kN    [text -8.42]  ok
      b'5      =  0.4940 kN    [text 0.49]  ok
      b'6      = -2.4698 kN m  [text -2.47]  ok
    Element 2: {d'2} = [T2]{d2} = {d2}  (4.68), (4.71)
      d'1      =  5.2470e-06       [text 5.25e-6]  ok
      d'2      = -5.2622e-06       [text -5.26e-6]  ok
      d'3      = -1.5545e-04       [text -1.55e-4]  ok
      d'4      =  0.0000e+00       [text 0]  ok
      d'5      =  0.0000e+00       [text 0]  ok
      d'6      =  0.0000e+00       [text 0]  ok
    {b'2} = [k'2]{d'2} - {q'2}  (4.72)
      b'1      =  10.4940 kN    [text 10.49]  ok
      b'2      =  8.4196 kN    [text 8.42]  ok
      b'3      =  2.4698 kN m  [text 2.47]  ok
      b'4      = -10.4940 kN    [text -10.49]  ok
      b'5      =  11.5804 kN    [text 11.58]  ok
      b'6      = -8.7914 kN m  [text -8.79]  ok
    Element 1 end forces in global axes, [T1]^T {b'1} = [ 0.494   8.4196  0.     -0.494  -8.4196 -2.4698]
      node 1 part = (B1, B2, 0): the support reactions come back, as in (4.57) done right (below).
  
    Tables 4.4-4.6 (Present = this code; the text's 'Software' column alongside)
      Table 4.4  D3 = 7.62e-05, D4 = 5.25e-06, D5 = -5.26e-06, D6 = -1.55e-04  (text Present: 7.62e-5, 5.25e-6, -5.26e-6, -1.55e-4;
                 Software: 0, 5.00e-6, -5.00e-6, 0)
      Table 4.5  B1, B2, B7, B8, B9 = 0.49  8.42  -10.49  11.58  -8.79   (Software: 0.50, 8.43, -10.50, 11.58, -8.78)
      Table 4.6  b'1 of element 1 = 8.42  -0.49  0.00  -8.42  0.49  -2.47   (Software: 8.43, -0.50, 0, -4.43 [read -8.43], 0.50, -2.48)
  
    Member end actions (structural signs: N tension +, V = dM/dx, M sagging +; not in the text)
    Element 1: nodes (1, 2), beta = 90 deg, L = 5.0000 m, dofs [1, 2, 3, 4, 5, 6]
      {d'} = 0  0  7.62e-05  -5.26e-06  -5.25e-06  -1.55e-04
      {b'} = 8.420  -0.494  0.000  -8.420  0.494  -2.470
      end 1: N =   -8.420 kN, V =   -0.494 kN, M =   -0.000 kN m;  end 2: N =   -8.420 kN, V =   -0.494 kN, M =   -2.470 kN m
    Element 2: nodes (2, 3), beta = 0 deg, L = 4.0000 m, dofs [4, 5, 6, 7, 8, 9]
      {d'} = 5.25e-06  -5.26e-06  -1.55e-04  0  0  0
      {b'} = 10.494  8.420  2.470  -10.494  11.580  -8.791
      end 1: N =  -10.494 kN, V =    8.420 kN, M =   -2.470 kN m;  end 2: N =  -10.494 kN, V =  -11.580 kN, M =   -8.791 kN m
    Along element 2 (the beam), x from node 2:
       x (m)    N (kN)    V (kN)    M (kN m)   v (mm, across the beam)
       0.00   -10.494     8.420     -2.470   -0.00526
       0.50   -10.494     5.920      1.115   -0.08848
       1.00   -10.494     3.420      3.450   -0.16221
       1.50   -10.494     0.920      4.535   -0.20457
       2.00   -10.494    -1.580      4.369   -0.20539
       2.50   -10.494    -4.080      2.954   -0.16621
       3.00   -10.494    -6.580      0.289   -0.10030
       3.50   -10.494    -9.080     -3.626   -0.03266
       4.00   -10.494   -11.580     -8.791    0.00000
      V = 0 at x = b'2 / 5 = 1.6839 m: largest sagging moment M = 4.6192 kN m; hogging -8.7914 kN m at the clamp
    Element 1 (the column): M goes linearly from 0 at the pin to -2.4698 kN m at node 2; joint 2: M2(col) - M1(beam) = -8.9e-16
  
    Where the text differs from this printout
     * Fig. 4.10 caption: I = 1e-4 m4. Every printed matrix and the MATLAB code (Sec. 4.4.2) use
         I = 1.333e-4 m4: 12EI/L^3 for L = 5 m is 2.5594 e3 -> 2.56e3 (with 1e-4 it would be 1.92 e3).
       With I = 1e-4 the frame gives B1, B2, B7, B8, B9 = 0.495, 8.424, -10.495, 11.576, -8.781 and b'6 of element 1 = -2.477:
         these round to the 'Software' column of Tables 4.5 and 4.6 (0.50, -10.50, 11.58, -8.78, -2.48),
         except B2 = 8.424 (Software 8.43); so the software run appears to have used the caption's I.
         Its D4, D5 (5.00e-6, -5.00e-6) are not reproduced by either I (I = 1e-4: 5.25e-06, -5.27e-06).
     * (4.57): the middle vector {b'2, -b'1, 0, ...} is [T]{r'}, not [T]^T{r'}. With beta = 90 deg,
         [T]^T{r'} = {cos b'1 - sin b'2, sin b'1 + cos b'2, ...} = {-b'2, b'1, 0, ...}; so the support reactions
         are B1 = -b'2 = 0.4940 and B2 = b'1 = 8.4196 kN, as (4.66) and (4.70) print.
     * (4.65): the left side should be the reactions alone, {B1, B2, 0, 0, 0, 0, B7, B8, B9}, and the subtracted
         vector should hold all the known loads, including the 10 kN at D4: {B} = [K]{D} - {0, 0, 0, 10, -10,
         -6.67, 0, -10, 6.67}. Only rows 1, 2, 7, 8, 9 are used, and there the printed vectors are right,
         so (4.66) is correct.
     * Table 4.4 is titled 'local dofs' but lists the global D1 ... D9, and its dof labels are garbled
         (node 1: d'1, d'3, d'4; node 2: d'1, d'2, d'3). The local dofs of element 1 at node 2 are
         d'4 = -5.26e-06 (= D5) and d'5 = -5.25e-06 (= -D4), Eq. (4.69).
     * Table 4.6, Software b'4 = -4.43: read -8.43 (the axial force is constant in an unloaded column: b'4 = -b'1).
     * Before (4.70) and (4.72): 'By inserting this equation into Eq. (4.45), the local force ...': the local
         forces come from Eq. (4.8), {b'} = [k']{d'} - {q'}, as the text itself says after (4.68).
     * MATLAB code, Sec. 4.4.2: the comment on E reads [kN/m]; it is kN/m2. The code stops at D; the reactions
         and the local forces are computed here as in (4.65)-(4.72).
       Every other printed number of Worked Example 4.2 is reproduced to the printed digits (no mismatch).
  
  Worked Example 4.2 with every member split into n elements (original dofs keep their numbers)
    n    D3 (rad)        D4 (m)          D6 (rad)         B9 (kN m)   largest sagging M in the beam
    1     7.615054e-05    5.246978e-06   -1.554493e-04   -8.791415   4.619172
    2     7.615054e-05    5.246978e-06   -1.554493e-04   -8.791415   4.619172
    4     7.615054e-05    5.246978e-06   -1.554493e-04   -8.791415   4.619172
    8     7.615054e-05    5.246978e-06   -1.554493e-04   -8.791415   4.619172
    Euler-Bernoulli elements with the consistent loads (3.45) give the exact nodal values on any mesh:
    one element per member is already the exact answer of the frame model.
  
  Classical check 1: propped cantilever, L = 4.0 m, q = 5.0 kN/m down, EI = 2.666e+04 kN m2
    one element: R_A = 12.500000 (5qL/8 = 12.500000), M_A = -10.000000 (-qL^2/8 = -10.000000), R_B = 7.500000 (3qL/8 = 7.500000)
    largest sagging M = 5.625000 kN m at x = 2.5000 m (9qL^2/128 = 5.625000 at 5L/8 = 2.5000)
    deflection along the member (end dofs + clamped-member part): max |v - v_exact| = 5.0e-19 m, v_max = -2.600388e-04 m
    [T] check: a cantilever (fixed at node 1, free at node 2) under q across it, level and at 30 deg
      {b'} level    = [ 0. 20. 40.  0.  0. -0.]  (qL = 20.0, qL^2/2 = 40.0)
      {b'} at 30 deg = [-0. 20. 40.  0. -0. -0.]  (difference 8.7e-13)
      tip deflection across the member -6.001500e-03 m (qL^4/8EI = -6.001500e-03); global D4, D5 = 3.0008e-03, -5.1975e-03 = v' (-sin, cos)
  
  Classical check 2: portal frame on two pins, h = 5.0 m, span = 4.0 m, H = 10.0 kN at node 2, Ic = 0.0001333, Ib = 0.0002666 m4
                        FEM (A x 1e4)     classical
    base shear B1, B10   -5.000000, -5.000000   -5.000000 each
    vertical B2, B11     -12.500000,  12.500000   -12.500000,  12.500000
    knee moment           25.000000            25.000000 (tension on the inside face of the column)
    sway D4 (m)           9.377346e-03       9.377344e-03
    with the real A = 0.04 m2: sway 9.398125e-03 m, base shears -5.0005, -4.9995 kN (axial shortening of the beam shifts a little shear)
  
  Classical check 3: the same portal with fixed bases (slope-deflection)
    rho = (Ib/span)/(Ic/h) = 2.5000
    base moment  M1 of column 1 = -13.281252, column 2 = -13.281250   classical |M_base| = 13.281250
    top moment   M2 of column 1 =  11.718750, column 2 =  11.718749   classical |M_top|  = 11.718750
    (signs: the bases are hogging, tension on the outside faces; the tops sagging, tension inside)
    sway D4 = 2.319916e-03 m   classical 2.319916e-03 m;  base shears -5.000000, -5.000000 (-H/2 = -5.0)
  
  Mesh study: the propped cantilever (check 1) with ne elements; the bare finite element field
  (Hermite cubic v, EI v'') against the exact solution, at x = 0.3 L and over the beam
    exact: v(0.3L) = -1.51237809e-04 m, M(0.3L) = 1.400000 kN m
    ne   v_h(0.3L)          error      EI v_h''(0.3L)   error      max|EI v_h'' - M|   M by statics (0.3L)
    1    -6.30157539e-05  8.82e-05   -0.333333      1.73e+00   6.6667e+00                   1.400000
    2    -1.44036009e-04  7.20e-06    0.666667      7.33e-01   1.6667e+00  (ratio 4.00)     1.400000
    4    -1.51037759e-04  2.00e-07    1.416667      1.67e-02   4.1667e-01  (ratio 4.00)     1.400000
    8    -1.51209677e-04  2.81e-08    1.354167      4.58e-02   1.0417e-01  (ratio 4.00)     1.400000
    16   -1.51237028e-04  7.81e-10    1.401042      1.04e-03   2.6042e-02  (ratio 4.00)     1.400000
    32   -1.51237700e-04  1.10e-10    1.397135      2.86e-03   6.5104e-03  (ratio 4.00)     1.400000
    The nodal dofs are exact on every mesh. Between the nodes the cubic v_h converges like h^4 and its
    curvature moment EI v_h'' like h^2 (error ratio 4 per halving); M from the end forces {b'} and statics
    (member_actions) is exact on any mesh, which is why the text works from {b'}.
    saved frame_deformed.png
    saved frame_moment.png

Expected output: python fe_buckling.py
----------------------------------------
  Worked Example 5.2: pinned-pinned column, L = 4 m, two elements of 2 m (Fig. 5.6)
    E = 2e+08 kN/m2, I = 0.2^4/12 = 1.3333e-04 m4, EI = 26666.7 kN m2
  
  Element matrices; check of (5.77), (5.78) by Gauss quadrature
    max |k - k_integrated| = 1.5e-11,  max |kG - kG_integrated| = 1.1e-16
    kG13 = int N1' N3' dx = -0.6000 = -36/(30L) = -0.6000  (5.81)
  [k1] = [k2] (5.55) (x 10000):
       4.00     4.00    -4.00     4.00
       4.00     5.33    -4.00     2.67
      -4.00    -4.00     4.00    -4.00
       4.00     2.67    -4.00     5.33
    (text: 4.00 4.00 -4.00 4.00 / 4.00 5.33 -4.00 2.67 / ... x 10^4)
  [kG1] = [kG2] (5.85):
      0.600    0.100   -0.600    0.100
      0.100    0.267   -0.100   -0.067
     -0.600   -0.100    0.600   -0.100
      0.100   -0.067   -0.100    0.267
    (text: 0.600 0.100 -0.600 0.100 / 0.100 0.267 -0.100 -0.067 / -0.600 -0.100 0.600 -0.100 / 0.100 -0.067 -0.100 0.267)
  
  [K] (5.57) (x 10000):
       4.00     4.00    -4.00     4.00     0.00     0.00
       4.00     5.33    -4.00     2.67     0.00     0.00
      -4.00    -4.00     8.00     0.00    -4.00     4.00
       4.00     2.67     0.00    10.67    -4.00     2.67
       0.00     0.00    -4.00    -4.00     4.00    -4.00
       0.00     0.00     4.00     2.67    -4.00     5.33
  [KG] (5.86):
      0.600    0.100   -0.600    0.100    0.000    0.000
      0.100    0.267   -0.100   -0.067    0.000    0.000
     -0.600   -0.100    1.200    0.000   -0.600    0.100
      0.100   -0.067    0.000    0.533   -0.100   -0.067
      0.000    0.000   -0.600   -0.100    0.600   -0.100
      0.000    0.000    0.100   -0.067   -0.100    0.267
    (text (5.86): row 3 = -0.600 -0.100 1.200 0 -0.600 0.100, row 4 = 0.100 -0.067 0 0.533 -0.100 -0.067)
  
  Supports D1 = D5 = 0 (w at nodes 1 and 3): free dofs D2, D3, D4, D6   (text's fv = [2 3 4 6])
  [K] reduced (5.88) (x 10000):
       5.33    -4.00     2.67     0.00
      -4.00     8.00     0.00     4.00
       2.67     0.00    10.67     2.67
       0.00     4.00     2.67     5.33
    (text: 5.33 -4.00 2.67 0 / -4.00 8.00 0 4.00 / 2.67 0 10.7 2.67 / 0 4.00 2.67 5.33)
  [KG] reduced (5.88):
      0.267   -0.100   -0.067    0.000
     -0.100    1.200    0.000    0.100
     -0.067    0.000    0.533   -0.067
      0.000    0.100   -0.067    0.267
    (text: 0.267 -0.100 -0.067 0 / -0.100 1.200 0 0.100 / -0.067 0 0.533 -0.067 / 0 0.100 -0.067 0.267)
  
  Buckling loads (5.89), ([K] - P[KG]){D} = 0:
    P1 =      16573.1 kN = 1.66e+04   (text 1.66e+04)
    P2 =      80000.0 kN = 8.00e+04   (text 8.00e+04)
    P3 =     214538.0 kN = 2.15e+05   (text 2.15e+05)
    P4 =     400000.0 kN = 4.00e+05   (text 4.00e+05)
    eig(inv([KG]) [K]) gives [16573.1, 80000.0, 214538.0, 400000.0] (same)
    P2 = 12 EI/Le^2 = 80000.0 and P4 = 60 EI/Le^2 = 400000.0: the antisymmetric modes have D3 = 0, so each half
    buckles as one pinned-pinned element of 2 m (one element gives 12 and 60 EI/L^2 against pi^2 = 9.87 and 4 pi^2 = 39.5).
    characteristic polynomial (5.3): P^4 + Phi4 P^3 + Phi3 P^2 + Phi2 P + Phi1 = 0 with
      Phi4..Phi1 = [-7.1111e+05, 1.4649e+11, -9.1022e+15, 1.1378e+20]
    modes {d} = {D2, D3, D4, D6} with D2 = 1 (one dof set to unity, Sec. 5.2):
      mode 1: [   1.0000,    1.2757,    0.0000,   -1.0000]
      mode 2: [   1.0000,    0.0000,   -1.0000,    1.0000]
      mode 3: [   1.0000,   -0.2090,    0.0000,   -1.0000]
      mode 4: [   1.0000,    0.0000,    1.0000,    1.0000]
    (D3 is the mid-height deflection in m per unit rotation at node 1; zero in modes 2 and 4.)
    With the text's plus sign, ([K] + P[KG]){D} = 0, the same numbers come out as P = [-1.66e+04, -8e+04, -2.15e+05, -4e+05] kN.
  
  Table 5.3: P (kN) by FEM and exact (pi^2 n^2 EI / L^2)
    (four figures, text's three in brackets)
    mode   2 elements             4 elements             8 elements             exact
    1      1.657e+04 (1.66e+04)  1.646e+04 (1.65e+04)  1.645e+04 (1.65e+04)  1.645e+04 (1.65e+04)
    2      8.000e+04 (8.00e+04)  6.629e+04 (6.63e+04)  6.583e+04 (6.58e+04)  6.580e+04 (6.58e+04)
    3      2.145e+05 (2.15e+05)  1.530e+05 (1.53e+05)  1.484e+05 (1.48e+05)  1.480e+05 (1.48e+05)
    4      4.000e+05 (4.00e+05)  3.200e+05 (3.20e+05)  2.652e+05 (2.65e+05)  2.632e+05 (2.63e+05)
    exact values: [16449.3, 65797.4, 148044.1, 263189.5] kN
    With the Matlab listing's I = 1.333e-4 instead:
      2 elements P3 = 214484 kN = 2.14e+05, 8 elements P1 = 16446 kN = 1.64e+04, exact P1 = 16445 kN = 1.64e+04
  
  Misprints in the text (Sec. 5.5)
    * Sign: (5.75), (5.76), (5.83), (5.84), (5.87), (5.88), Table 5.1 and Exercise 5.1 have ([k] + P[kG]);
      integration by parts of int N_i P N_j'' dx gives -P int N_i' N_j' dx, so the statement for (5.71) with P
      compressive is ([k] - P[kG]){d} = 0 - which is what eig([K],[KG]) in Sec. 5.7.2 actually solves.
    * Table 5.3, 1st mode by 8 elements (16449.9 kN) and exact (pi^2 EI / L^2 = 16449.3 kN): both are
      1.64e4 at three figures; the text's 1.65e4 is 1.645e4 rounded a second time (a rounding slip, not an
      error in the method). All the other entries of Table 5.3 and (5.89) round correctly.
    * Table 5.3 heading 'P (N)': with E in kN/m2 and lengths in m the loads are in kN.
    * Sec. 5.7.2 comment '%Calculate Consistent Mass Matrix' above kg1, kg2: these are stress stiffness
      matrices; and its I = 1.333e-4 does not give the printed 2.15e5 (see above).
    * Exercise 5.2 (Fig. 5.10): in k, entry (2,4) = 4 should be 2 (k is symmetric, entry (4,2) = 2);
      in kG, entries (2,4) = 1 and (4,2) = -12 should both be -1, and the printed kG is 30 L x (5.82)
      (L = 1), so the loads it gives must be multiplied by 30 L - see below.
  
  Exercise 5.2: fixed-fixed column of two unit elements (EI = 1, Le = 1)
    [K] reduced (D3, D4):
      24.00     0.00
       0.00     8.00
    [KG] reduced (D3, D4):
     2.4000   0.0000
     0.0000   0.2667
    P = [10.0000, 30.0000] EI/Le^2   (with the exercise's kG without 1/(30L): P = 24/72 = 1/3 and 8/8 = 1)
    exact fixed-fixed, L = 2: P = [9.8696, 20.1907]  (first = 4 pi^2 EI / L^2 = pi^2 = 9.8696)
  
  The four classical columns (EI and L of Worked Example 5.2), 8 elements, against Euler
    case            K (exact)  Euler P_cr       FEM P1           error     P2 FEM / exact
    pinned-pinned   1.0000         16449.34       16449.88    3.28e-05   65831.1 / 65797.4
    fixed-free      2.0000          4112.34        4112.34    2.06e-06   37017.1 / 37011.0
    fixed-pinned    0.6992         33651.21       33655.78    1.36e-04   99580.2 / 99465.9
    fixed-fixed     0.5000         65797.36       65831.06    5.12e-04   134881.4 / 134604.9
    (Euler with the code-book K = 0.7 for fixed-pinned: 33570.1 kN; the exact K = 0.6992 comes from tan(kL) = kL, kL = 4.4934.)
    mode shapes, 8 elements, max |w_FE - w_exact| over the column (both scaled to max |w| = 1):
      pinned-pinned  modes 1-3: [6.1e-05, 9.1e-04, 4.9e-03]
      fixed-free     modes 1-3: [3.8e-06, 1.5e-04, 1.2e-03]
      fixed-pinned   modes 1-3: [1.7e-04, 1.4e-03, 4.7e-03]
      fixed-fixed    modes 1-3: [4.5e-04, 2.6e-03, 5.6e-03]
  
  Mesh study: first buckling load, relative error and its ratio from mesh to mesh (Hermite: error ~ h^4)
    pinned-pinned: exact P1 = 16449.341 kN
      ne   P1 (kN)          rel. error   ratio
       1       20000.0000    2.159e-01        -
       2       16573.0780    7.522e-03     28.7
       4       16457.7650    5.121e-04     14.7
       8       16449.8796    3.277e-05     15.6
      16       16449.3746    2.060e-06     15.9
    fixed-free: exact P1 = 4112.335 kN
      ne   P1 (kN)          rel. error   ratio
       1        4143.2695    7.522e-03        -
       2        4114.4413    5.121e-04     14.7
       4        4112.4699    3.277e-05     15.6
       8        4112.3436    2.060e-06     15.9
      16        4112.3357    1.290e-07     16.0
    fixed-pinned: exact P1 = 33651.214 kN
      ne   P1 (kN)          rel. error   ratio
       1       50000.0000    4.858e-01        -
       2       34514.6677    2.566e-02     18.9
       4       33720.3544    2.055e-03     12.5
       8       33655.7796    1.357e-04     15.1
      16       33651.5036    8.599e-06     15.8
    fixed-fixed: exact P1 = 65797.363 kN
      ne   P1 (kN)          rel. error   ratio
       1   (no free dof)
       2       66666.6667    1.321e-02        -
       4       66292.3120    7.522e-03      1.8
       8       65831.0602    5.121e-04     14.7
      16       65799.5186    3.277e-05     15.6
    FEM loads are always above the exact ones (the Hermite cubic is a stiffer guess, Rayleigh-Ritz),
    and the error falls about 16 times each time the mesh is halved. (A fixed-free column of length L is
    half of a pinned-pinned column of 2L, so its errors are the pinned-pinned ones with twice the elements.)
    closed-form check: one pinned-pinned element gives exactly 12 EI/L^2 = 20000.0 and 60 EI/L^2 kN.
    saved buckling_modes.png
    saved buckling_convergence.png

Expected output: python fe_vibration.py
----------------------------------------
  Consistent ('equivalent') mass matrices, checked by integrating rho A int N_i N_j dx (5.19), (5.45)
    bar,  Le = 2: m12 = rho A int N1 N2 dx = 1.013333 = rho A L/6 = 1.013333  (5.22);  max |m (5.23) - integrated| = 8.9e-16
    beam, Le = 2: m13 = rho A int N1 N3 dx = 0.781714 = 54 rho A L/420 = 0.781714  (5.48);  max |m (5.49) - integrated| = 4.4e-16
    beam, Le = 2: m24 = rho A int N2 N4 dx = -3.000000 L^2 rho A L/420 (= m42, -3.000000 L^2 rho A L/420).
      MISPRINT: (5.49) prints m24 = -13L^2 rho A L/420; it is -3L^2 ([m] is symmetric, (5.49)'s own m42,
      (5.90) and both listings have -3L^2). m_beam and every printed number of Worked Example 5.1 use -3L^2.
    sum of the translational entries of [m] = total mass: bar 6.0800, beam (rows/columns 1, 3) 6.0800, rho A L = 6.0800
    frame [m'] (5.90) = bar (5.23) in dofs 1, 4 + beam (5.49) in dofs 2, 3, 5, 6; turned through 30 deg, a rigid
    move in global x gives {d}^T[T]^T[m'][T]{d} = 6.0800 = rho A L: the axial (140, 70)/420 and transverse
    (156, 54)/420 blocks carry the same total mass, so [m] does not depend on the direction.
  
  Free vibration of a bar (Sec. 5.3): fixed at x = 0, free at x = L (E, A, rho of Worked Example 5.1, L = 4 m)
    exact omega_n = (2n - 1) pi c / (2L), c = sqrt(E/rho) = 1622.21 m/s:  [637.042, 1911.126, 3185.210] rad/s
    one element: (EA/L - lambda rho A L/3) u2 = 0  ->  omega = sqrt(3) c / L = 702.439 rad/s (code 702.439; exact pi/2 c/L = 637.042, +10.3 %)
    two elements: with mu = lambda rho Le^2/(6E), |[K] - lambda[M]| = 7 mu^2 - 10 mu + 1 = 0, mu = 0.10819: omega1 = sqrt(6 mu) c / Le = 653.515 (code 653.515)
    ne   omega1 (consistent)  error      ratio   omega1 (lumped)  error      omega2 (consistent)  error
     1        702.439        1.027e-01     nan        573.539   -9.968e-02              -
     2        653.515        2.586e-02    3.97        620.795   -2.550e-02       2282.984          1.946e-01
     4        641.143        6.437e-03    4.02        632.957   -6.413e-03       2022.575          5.832e-02
     8        638.066        1.607e-03    4.01        636.019   -1.606e-03       1938.862          1.451e-02
    16        637.298        4.016e-04    4.00        636.786   -4.015e-04       1918.041          3.618e-03
    32        637.106        1.004e-04    4.00        636.978   -1.004e-04       1912.853          9.038e-04
    The consistent mass gives frequencies above the exact ones, the lumped mass (not used by the text)
    below them; both errors fall about 4 times each time the mesh is halved (linear elements: ~h^2).
    8 elements: mode shapes u_n(x) against sin((2n-1) pi x/2L), max |difference| (max |u| = 1): [4.8e-03, 4.3e-02, 1.2e-01]
  
  ====================================================================================================
  Worked Example 5.1: cantilever beam, L = 4 m, two elements of 2 m (Fig. 5.3)
    E = 2e+08 kN/m2, I = 0.2^4/12 = 1.3333e-04 m4, A = 0.04 m2, rho = 76; EI = 26666.67 kN m2, rho A = 3.04
    check of (5.44), (5.45) by Gauss quadrature: max |k - k_integrated| = 1.5e-11, max |m - m_integrated| = 4.4e-16
    [k1] = [k2] (5.55) (x 10000):
         4.000     4.000    -4.000     4.000
         4.000     5.333    -4.000     2.667
        -4.000    -4.000     4.000    -4.000
         4.000     2.667    -4.000     5.333
      [k] (5.55): 16 of 16 entries agree with the text to the printed digits
    [m1] = [m2] (5.56) (x 1):
        2.2583    0.6370    0.7817   -0.3764
        0.6370    0.2316    0.3764   -0.1737
        0.7817    0.3764    2.2583   -0.6370
       -0.3764   -0.1737   -0.6370    0.2316
      [m] (5.56): 16 of 16 entries agree with the text to the printed digits
    [K] (5.57) (x 10000):
         4.000     4.000    -4.000     4.000     0.000     0.000
         4.000     5.333    -4.000     2.667     0.000     0.000
        -4.000    -4.000     8.000     0.000    -4.000     4.000
         4.000     2.667     0.000    10.667    -4.000     2.667
         0.000     0.000    -4.000    -4.000     4.000    -4.000
         0.000     0.000     4.000     2.667    -4.000     5.333
      [K] (5.57): 36 of 36 entries agree with the text to the printed digits
    [M] (5.58) (x 1):
        2.2583    0.6370    0.7817   -0.3764    0.0000    0.0000
        0.6370    0.2316    0.3764   -0.1737    0.0000    0.0000
        0.7817    0.3764    4.5166    0.0000    0.7817   -0.3764
       -0.3764   -0.1737    0.0000    0.4632    0.3764   -0.1737
        0.0000    0.0000    0.7817    0.3764    2.2583   -0.6370
        0.0000    0.0000   -0.3764   -0.1737   -0.6370    0.2316
      [M] (5.58): 36 of 36 entries agree with the text to the printed digits
    D1 = D2 = 0 (the clamp): free dofs D3, D4, D5, D6   (the listing's K(3:end,3:end))
    [K] reduced (5.60) (x 10000):
         8.000     0.000    -4.000     4.000
         0.000    10.667    -4.000     2.667
        -4.000    -4.000     4.000    -4.000
         4.000     2.667    -4.000     5.333
      [K] reduced (5.60): 16 of 16 entries agree with the text to the printed digits
    [M] reduced (5.60) (x 1):
        4.5166    0.0000    0.7817   -0.3764
        0.0000    0.4632    0.3764   -0.1737
        0.7817    0.3764    2.2583   -0.6370
       -0.3764   -0.1737   -0.6370    0.2316
      [M] reduced (5.60): 16 of 16 entries agree with the text to the printed digits
    Eigenvalues (5.61), lambda = omega^2 (1/s^2):
      lambda1        =       424.01       [text 4.24e2]  ok
      lambda2        =     16920.02       [text 1.69e4]  ok
      lambda3        =    193550.82       [text 1.94e5]  ok
      lambda4        =   1630489.23       [text 1.63e6]  ok
      eig(inv([M])[K]) gives [424.01, 16920.02, 193550.82, 1630489.23] (the same)
    Natural frequencies (5.62), omega = sqrt(lambda) (rad/s), and f = omega/(2 pi) (Hz, not printed in the text):
      omega1         =      20.5915 rad/s [text 2.06e1]  ok
      omega2         =     130.0770 rad/s [text 1.30e2]  ok
      omega3         =     439.9441 rad/s [text 4.40e2]  ok
      omega4         =    1276.9061 rad/s [text 1.28e3]  ok
      f = [3.277, 20.702, 70.019, 203.226] Hz
    Characteristic polynomial (5.3): lambda^4 + Phi4 lambda^3 + Phi3 lambda^2 + Phi2 lambda + Phi1 = 0 with
      Phi4..Phi1 = [-1.841384e+06, 3.472259e+11, -5.486560e+15, 2.264073e+18]
      |[K] - lambda[M]| / |[K]| at the four roots: [-4.5e-13, 2.4e-13, -4.7e-13, -2.7e-09]
    Orthogonality: max |D^T M D - I| = 6.7e-16, max |D^T K D - diag(lambda)| / lambda4 = 8.6e-16
    Mode shapes {D3, D4, D5, D6} (w2, theta2, w3, theta3):
      mass-normalised (D^T M D = 1, as eig returns them; tip deflection D5 made positive):
        mode 1: [   0.1949,    0.1669,    0.5741,    0.1976]
        mode 2: [  -0.4181,    0.0629,    0.5792,    0.6971]
        mode 3: [   0.0655,   -1.2315,    0.6442,    1.5531]
        mode 4: [   0.2739,    1.4074,    1.0817,    5.2274]
      with the tip deflection D5 = 1 (option ii of Sec. 5.2):
        mode 1: [   0.3395,    0.2908,    1.0000,    0.3441]
        mode 2: [  -0.7218,    0.1086,    1.0000,    1.2036]
        mode 3: [   0.1017,   -1.9119,    1.0000,    2.4111]
        mode 4: [   0.2532,    1.3011,    1.0000,    4.8325]
  
    Table 5.2: omega (rad/s) by FEM and exact
      2 el. mode 1   =  20.5915 rad/s [text 20.59]  ok
      2 el. mode 2   =  130.0770 rad/s [text 130.08]  ok
      4 el. mode 1   =  20.5822 rad/s [text 20.58]  ok
      4 el. mode 2   =  129.1327 rad/s [text 129.13]  ok
      8 el. mode 1   =  20.5816 rad/s [text 20.58]  ok
      8 el. mode 2   =  128.9928 rad/s [text 128.99]  ok
      exact mode 1   =  20.5816 rad/s [text 20.58]  ok
      exact mode 2   =  128.9825 rad/s [text 128.96]  DIFFERS  - exact (beta L)^2 sqrt(EI/rho A L^4) with beta2 L = 4.694091 is 128.98; see the notes after Table 5.2 and the misprint list
      beta_n L = [1.875104, 4.694091, 7.854757, 10.995541]; omega_n = (beta_n L)^2 sqrt(EI/(rho A L^4)), sqrt(...) = 5.85366 1/s
      The text's exact 128.96 comes back with the listing's I = 1.333e-4 and beta2 L cut to 4.694: 4.694^2 x 5.85293 = 128.961
      (and its 20.58 with 1.875^2 x 5.85293 = 20.577); with the exact roots and I = 1.333e-4: 20.579, 128.966.
      With the listing's I = 1.333e-4 the FEM columns would read:
        2 elements: 20.59, 130.06   (text 20.59, 130.08)
        4 elements: 20.58, 129.12   (text 20.58, 129.13)
        8 elements: 20.58, 128.98   (text 20.58, 128.99)
      so the printed FEM columns were computed with I = 0.2^4/12; the third and fourth modes, not in
      Table 5.2, are [361.37, 709.30] (8 elements) against exact [361.15, 707.72] rad/s: two elements
      are far too coarse for them (439.94 and 1276.91 rad/s in (5.62)).
    Fig. 5.4 (mass-normalised modes): every cantilever mode ends at w(L) = 2/sqrt(rho A L) = 0.5735 (int phi^2 dx = L phi(L)^2/4);
      8 elements give w(L) = [0.5735, 0.5736, 0.5742, 0.5760] for modes 1-4 (2 elements: [0.5741, 0.5792, 0.6442, 1.0817]), so Fig. 5.4 was drawn with a finer mesh than two elements.
  
  The four classical beams (EI, rho A, L of Worked Example 5.1), 8 elements, against the exact frequencies
    case            beta_n L (exact)                     omega FEM / exact (rad/s), modes 1-3           mode-shape error 1-3
    pinned-pinned   [3.1416, 6.2832, 9.4248]      57.774/57.773  231.153/231.093  520.629/519.960   [3.3e-05, 5.2e-04, 2.6e-03]
    fixed-free      [1.8751, 4.6941, 7.8548]      20.582/20.582  128.993/128.982  361.374/361.155   [4.9e-06, 1.6e-04, 1.2e-03]
    fixed-pinned    [3.9266, 7.0686, 10.2102]     90.257/90.253  292.599/292.477  611.309/610.231   [7.9e-05, 7.8e-04, 3.4e-03]
    fixed-fixed     [4.7300, 7.8532, 10.9956]     130.977/130.966  361.240/361.012  709.405/707.728   [1.7e-04, 1.2e-03, 4.4e-03]
    pinned-free     [3.9266, 7.0686, 10.2102]     90.257/90.253  292.595/292.477  611.255/610.231   [8.0e-05, 7.9e-04, 3.2e-03]
      pinned-free has n_rigid = 1 rigid-body mode (rotation about the pin), FEM omega = 0.0e+00 ~ 0, listed first;
      its elastic modes are res['omega'][n_rigid:], which is what exact_beam and mode_error count.
    (mode-shape error: max |w_FE - w_exact| / max |w_exact|, both mass-normalised)
  
  ====================================================================================================
  Worked Example 5.3: plane frame (Fig. 5.8), column = elements 1, 2 (1.5 m each, beta = 90 deg),
    beam = elements 3, 4 (1.0 m each, beta = 0), 0.1 m square, E = 200e9 N/m2, rho = 7860 kg/m3,
    I = 8.33e-6 m4 (Matlab listing, Sec. 5.7.3); D1 = D2 = D14 = 0 (pin at node 1, roller at node 5)
    [k'1] = [k'2] (5.95) (x 1e+06):
        1333.333       0.000       0.000   -1333.333       0.000       0.000
           0.000       5.924       4.443       0.000      -5.924       4.443
           0.000       4.443       4.443       0.000      -4.443       2.221
       -1333.333       0.000       0.000    1333.333       0.000       0.000
           0.000      -5.924      -4.443       0.000       5.924      -4.443
           0.000       4.443       2.221       0.000      -4.443       4.443
      [k'1] (5.95): 36 of 36 entries agree with the text to the printed digits
    [m'1] = [m'2] (5.96) (x 1):
         39.300      0.000      0.000     19.650      0.000      0.000
          0.000     43.791      9.264      0.000     15.159     -5.474
          0.000      9.264      2.526      0.000      5.474     -1.895
         19.650      0.000      0.000     39.300      0.000      0.000
          0.000     15.159      5.474      0.000     43.791     -9.264
          0.000     -5.474     -1.895      0.000     -9.264      2.526
      [m'1] (5.96): 36 of 36 entries agree with the text to the printed digits
    [k'3] = [k'4] (5.97) (x 1e+06):
        2000.000       0.000       0.000   -2000.000       0.000       0.000
           0.000      19.992       9.996       0.000     -19.992       9.996
           0.000       9.996       6.664       0.000      -9.996       3.332
       -2000.000       0.000       0.000    2000.000       0.000       0.000
           0.000     -19.992      -9.996       0.000      19.992      -9.996
           0.000       9.996       3.332       0.000      -9.996       6.664
      [k'3] (5.97): 33 of 36 entries agree with the text to the printed digits; differ: (3,3) 6.664 vs 6.67; (4,4) 2000 vs 200; (6,6) 6.664 vs 6.67
        ((4,4): misprint, EA/L = 2e9 N/m, printed correctly as 2000 in (5.101); (3,3), (6,6): 4EI/L = 6.664e6 with
         I = 8.33e-6 - the 6.66 of (5.103) and the appendix - while 6.67 belongs to I = 0.1^4/12, as below)
      [k'3] (5.97), I = 0.1^4/12: 36 of 36 entries agree with the text to the printed digits
      [k'1] (5.95), I = 0.1^4/12: 10 of 12 entries agree with the text to the printed digits; differ: (2,2) 5.926 vs 5.92; (2,5) -5.926 vs -5.92
        (so (5.95) was printed with I = 8.33e-6 - 12EI/L^3 = 5.924e6 - and (5.97) with I = 0.1^4/12)
    [m'3] = [m'4] (5.98) (x 1):
         26.200      0.000      0.000     13.100      0.000      0.000
          0.000     29.194      4.117      0.000     10.106     -2.433
          0.000      4.117      0.749      0.000      2.433     -0.561
         13.100      0.000      0.000     26.200      0.000      0.000
          0.000     10.106      2.433      0.000     29.194     -4.117
          0.000     -2.433     -0.561      0.000     -4.117      0.749
      [m'3] (5.98): 36 of 36 entries agree with the text to the printed digits
  
    Element global matrices, [k] = [T]^T[k'][T] (5.92), [m] = [T]^T[m'][T] (5.93); [T] of (4.51):
      elements 1, 2: beta = 90 deg, [T] rows on each node [[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]]
    [k1] = [k2] (5.99) (x 1e+06):
           5.924       0.000      -4.443      -5.924       0.000      -4.443
           0.000    1333.333       0.000       0.000   -1333.333       0.000
          -4.443       0.000       4.443       4.443       0.000       2.221
          -5.924       0.000       4.443       5.924       0.000       4.443
           0.000   -1333.333       0.000       0.000    1333.333       0.000
          -4.443       0.000       2.221       4.443       0.000       4.443
      [k1] (5.99): 36 of 36 entries agree with the text to the printed digits
    [m1] = [m2] (5.100) (x 1):
         43.791      0.000     -9.264     15.159      0.000      5.474
          0.000     39.300      0.000      0.000     19.650      0.000
         -9.264      0.000      2.526     -5.474      0.000     -1.895
         15.159      0.000     -5.474     43.791      0.000      9.264
          0.000     19.650      0.000      0.000     39.300      0.000
          5.474      0.000     -1.895      9.264      0.000      2.526
      [m1] (5.100): 36 of 36 entries agree with the text to the printed digits
      elements 3, 4: beta = 0, [T] = I, so [k3] = [k'3] (5.101) and [m3] = [m'3] (5.102)
      [k3] (5.101), I = 8.33e-6: 34 of 36 entries agree with the text to the printed digits; differ: (3,3) 6.664 vs 6.67; (6,6) 6.664 vs 6.67
      [k3] (5.101), I = 0.1^4/12: 36 of 36 entries agree with the text to the printed digits
      [m3] (5.102): 36 of 36 entries agree with the text to the printed digits
  
    Assembled [K] and [M] (5.103), 15 x 15 (the corners printed in the text, the rest in its appendix):
      [K] (5.103) top-left: 9 of 9 entries agree with the text to the printed digits
      [K] (5.103) bottom-right: 9 of 9 entries agree with the text to the printed digits
      [M] (5.103) top-left: 9 of 9 entries agree with the text to the printed digits
      [M] (5.103) bottom-right: 9 of 9 entries agree with the text to the printed digits
      [K] full (appendix, p. 248): 225 of 225 entries agree with the text to the printed digits
      [M] full (appendix, p. 248): 225 of 225 entries agree with the text to the printed digits
      free dofs D3, D4, D5, D6, D7, D8, D9, D10, D11, D12, D13, D15  (the listing's fv = [3:13 15])
    Eigenvalues (5.104), lambda = omega^2 (1/s^2):
      lambda1        =         431.78       [text 4.32e2]  ok
      lambda2        =       49046.67       [text 4.90e4]  ok
      lambda3        =      203308.26       [text 2.03e5]  ok
      lambda4        =      770365.32       [text 7.70e5]  ok
      lambda5        =     2686152.26       [text 2.69e6]  ok
      eig(inv([M])[K]) gives [431.78, 49046.67, 203308.26, 770365.32, 2686152.26] (the same)
    Natural frequencies (5.105), omega (rad/s):
      omega1         =      20.7792 rad/s [text 20.78]  ok
      omega2         =     221.4648 rad/s [text 221.46]  ok
      omega3         =     450.8972 rad/s [text 450.90]  ok
      omega4         =     877.7046 rad/s [text 877.70]  ok
      omega5         =    1638.9485 rad/s [text 1638.95]  ok
    (5.106), f = omega/(2 pi) (Hz):
      f1             =       3.3071 Hz    [text 3.31]  ok
      f2             =      35.2472 Hz    [text 35.25]  ok
      f3             =      71.7625 Hz    [text 71.76]  ok
      f4             =     139.6910 Hz    [text 139.69]  ok
      f5             =     260.8468 Hz    [text 260.85]  ok
    Table 5.4, 'FEM' row (f, Hz): the same model with I = 0.1^4/12 = 8.3333e-6 m4
      FEM f1         =       3.3078 Hz    [text 3.31]  ok
      FEM f2         =      35.2543 Hz    [text 35.25]  ok
      FEM f3         =      71.7767 Hz    [text 71.78]  ok
      FEM f4         =     139.7188 Hz    [text 139.72]  ok
      FEM f5         =     260.8951 Hz    [text 260.90]  ok
      (with I = 8.33e-6 the Table's last three would be [71.76, 139.69, 260.85], i.e. (5.106); with
       I = 0.1^4/12, (5.106) would read [3.31, 35.25, 71.78, 139.72, 260.90]: the two I's of the text.)
    Mode shapes (Fig. 5.9), node translations (x, y), each mode scaled so its largest translation is 1:
      mode 1 (   3.31 Hz): n1(+0.000,+0.000)  n2(+0.620,+0.000)  n3(+1.000,+0.000)  n4(+1.000,-0.048)  n5(+1.000,+0.000)
      mode 2 (  35.25 Hz): n1(+0.000,+0.000)  n2(+1.000,+0.000)  n3(-0.399,+0.000)  n4(-0.400,+0.405)  n5(-0.400,+0.000)
      mode 3 (  71.76 Hz): n1(+0.000,+0.000)  n2(-0.245,+0.009)  n3(+0.039,+0.017)  n4(+0.039,+1.000)  n5(+0.040,+0.000)
      mode 4 ( 139.69 Hz): n1(+0.000,+0.000)  n2(-0.945,+0.024)  n3(+0.629,+0.047)  n4(+0.659,+1.000)  n5(+0.669,+0.000)
      mode 1: the frame sways sideways on its pin and roller (nodes 3-5 move together in x), as Fig. 5.9;
      mode 2: the column bends with node 2 out and node 3 back, the beam follows; mode 3: mostly the beam
      (node 4 moves most), the column a little; mode 4: column and beam together in a higher wave. Signs are
      arbitrary (Fig. 5.9 draws mode 3 with node 4 down). Fig. 5.9 joins the nodes with straight lines; the
      plot below draws the Hermite shape inside each element and the 32-element mode for comparison - the
      four-element mode 4 (139.7 Hz) is far from the converged one (123.5 Hz).
  
    Mesh study of Worked Example 5.3 (each member cut into more elements, I = 0.1^4/12) against Cook et al.:
      elements   f1        f2        f3        f4        f5   (Hz)
          4       3.308    35.254    71.777   139.719   260.895
          8       3.308    35.088    71.019   124.139   230.723
         16       3.308    35.076    70.974   123.585   228.592
         32       3.308    35.075    70.972   123.547   228.438
         64       3.308    35.075    70.971   123.545   228.428
        100       3.308    35.075    70.971   123.545   228.427
      Cook       3.32     35.08     70.78     122.7       226   (Table 5.4)
      The text's four elements are converged for modes 1-2 only; refined, modes 4 and 5 drop by 12-13 %
      to 123.5 and 228.4 Hz, within about 1 % of Cook's 122.7 and 226; Table 5.4's 139.72 and 260.90 are
      12-15 % above Cook because four elements are too few, not because the formulation differs.
  
  Check of the frame element: a cantilever inclined at 30 deg, 8 beam-column elements, must give exactly the
  bar's axial and the beam's bending frequencies (the two parts of [k'] and [m'] do not couple, at any angle):
    frame  omega(1..5) = [20.5816, 128.9928, 361.3743, 638.0659, 709.3042]
    bar + beam         = [20.5816, 128.9928, 361.3743, 638.0659, 709.3042];  max relative difference over all 24: 2.2e-11
  
  Exercise 5.2(iii): fixed-fixed beam of two unit elements (Fig. 5.10), the printed k and m (no factors)
    free dofs: w and theta at B (D3, D4);  [K] = [[24.0, 0.0], [0.0, 8.0]]  [M] = [[312.0, 0.0], [0.0, 8.0]]
    lambda = [0.076923, 1.000000] (24/312 and 8/8), omega = [0.27735, 1.00000]
    with the factors back (k = EI/L^3 [...], m = rho A L/420 [...], Le = 1): omega = sqrt(420 lambda) sqrt(EI/rho A Le^4) = [5.6840, 20.4939]
    exact fixed-fixed beam of length 2 Le: omega = [5.5933, 15.4182] sqrt(EI/rho A Le^4) (4.730^2/4 and 7.853^2/4): two elements carry only
    two modes: the symmetric mode 1 (w(B) only, +1.6 %) and the antisymmetric mode 2 (theta(B) only, w(B) = 0,
    +33 %: one cubic per half-span is a poor guess for it).
    (In k of Exercise 5.2, entry (2,4) = 4 is a misprint for 2: k must be symmetric, (4,2) = 2.)
  
  Exercise 5.3: column AB and beam BC fixed at A and C (Fig. 5.11), the printed k1, m1 (global) and k2, m2
      k1 (Ex. 5.3): 36 of 36 entries agree with the text to the printed digits
      m1 (Ex. 5.3): 36 of 36 entries agree with the text to the printed digits
      k2 (Ex. 5.3): 36 of 36 entries agree with the text to the printed digits
      m2 (Ex. 5.3): 36 of 36 entries agree with the text to the printed digits
    (the printed matrices are those of EI = 45, EA = 60, rho A = 126 with L1 = 2 and L2 = 6 - not the 2.4 m and
     4.8 m of Fig. 5.11; the exercise is solved with the matrices as printed)
      [K] at node B (x, y, theta) (x 1):
         77.50      0.00     67.50
          0.00     32.50      7.50
         67.50      7.50    120.00
      [M] at node B (x 1):
        345.60      0.00     26.40
          0.00    364.80    237.60
         26.40    237.60    268.80
    lambda = [0.073606, 0.127372, 1.131338], omega = [0.27130, 0.35689, 1.06364] (units of the printed matrices); fundamental omega = 0.27130
  
  Mesh study: omega1 of the classical beams (EI, rho A, L of Worked Example 5.1), relative error and its ratio
    fixed-free: exact omega1..3 = [20.5816, 128.9825, 361.1546] rad/s
      ne   omega1          rel. error   ratio    omega2          rel. error   omega3 rel. error
       1        20.6794     4.754e-03     nan        203.7478     5.797e-01        -
       2        20.5915     4.834e-04     9.8        130.0770     8.486e-03    2.182e-01
       4        20.5822     3.271e-05    14.8        129.1327     1.165e-03    7.742e-03
       8        20.5816     2.083e-06    15.7        128.9928     7.996e-05    6.082e-04
      16        20.5816     1.308e-07    15.9        128.9831     5.108e-06    3.975e-05
    pinned-pinned: exact omega1..3 = [57.7733, 231.0933, 519.9599] rad/s
      ne   omega1          rel. error   ratio    omega2          rel. error   omega3 rel. error
       1        64.1236     1.099e-01     nan        293.8515     2.716e-01        -
       2        58.0013     3.947e-03    27.8        256.4946     1.099e-01    2.399e-01
       4        57.7883     2.597e-04    15.2        232.0054     3.947e-03    1.827e-02
       8        57.7743     1.644e-05    15.8        231.1533     2.597e-04    1.287e-03
      16        57.7734     1.031e-06    15.9        231.0971     1.644e-05    8.279e-05
    FEM frequencies with the consistent mass are always above the exact ones (Rayleigh-Ritz), and the
    error of a Hermite beam falls about 16 times each time the mesh is halved (~h^4), of a linear bar 4 times.
    one cantilever element: omega1 = 3.5327 sqrt(EI/rho A L^4) against the exact 1.8751^2 = 3.5160 (+0.5 %).
  
  Misprints and inconsistencies found in the text (Secs. 5.3-5.6)
    Sec. 5.3 (bar)
    * Sec. 5.3.2 calls [m] of (5.17) 'the equivalent mass matrix of the beam' (of the bar), and Sec. 5.3.3 cites
      (5.28) before it is written; (5.26) writes {u} for the amplitudes {u^}.
    Sec. 5.4 (beam)
    * (5.49), entry (2,4): -13L^2 should be -3L^2 (times rho A L/420). [m] is symmetric and (5.49)'s own
      (4,2) is -3L^2; rho A int N2 N4 dx = -3L^2 rho A L/420; (5.90) and both listings use -3*L^2, and so do
      the numbers (5.56)-(5.62). With -13L^2 [m] would not be symmetric.
    * (5.31), moment equilibrium: the term -V dx (moment of the shear force over dx) is missing. As printed,
      -M + (M + dM/dx dx) + q dx^2/2 - rho A w_tt dx^2/2 = 0 gives dM/dx = 0 after the dx^2 terms are dropped,
      not (5.33) dM/dx = V; with -V dx (as in the buckling counterpart (5.65)) it gives (5.33). No number changes.
    Worked Example 5.1
    * 'The assembled global mass matrix can be given as' introduces (5.57), which is the stiffness matrix [K].
    * Table 5.2, exact 2nd mode 128.96: for the data that give the FEM columns (I = 0.2^4/12), the exact value
      is 128.98 rad/s (beta2 L = 4.694091); 128.96 comes from I = 1.333e-4 with beta2 L cut to 4.694. With
      128.98, the FEM values 130.08, 129.13, 128.99 approach it from above, as they must.
    * Fig. 5.3 and the listing give I = 1.33e-4 and 1.333e-4; the FEM columns of Table 5.2 need 0.2^4/12 =
      1.3333e-4 (with 1.333e-4: 130.06, 129.12, 128.98). The other printed numbers agree with either.
    * rho = 76 'kg/m3' with E in kN/m2: consistent units make it 76 t/m3; 76 is the unit weight of steel in
      kN/m3 (steel: rho = 7.85 t/m3, which would raise every omega 3.11 times). The numbers use 76.
    Worked Example 5.3
    * Fig. 5.8 labels the frame 5 m x 4 m; the matrices (5.95)-(5.98) and the listing (L1 = L2 = 1.5,
      L3 = L4 = 1.0) belong to a 3 m column and a 2 m beam. rho = 7860 kg/m3 is given only in the listing,
      whose E = 200e9 is in N/m2 (not 'kN/m'); the example is in N, kg, m.
    * (5.97), entry (4,4): 200 should be 2000 (x 10^6), as in (5.101).
    * (5.95), (5.99), (5.103) and the appendix use the listing's I = 8.33e-6 (12EI/L^3 = 5.92e6, 4EI/L = 6.66e6);
      (5.97), (5.101) print 4EI/L = 6.67e6, which needs I = 0.1^4/12.
    * Table 5.4's 'FEM' row (71.78, 139.72, 260.90 Hz) is the same four-element model with I = 0.1^4/12, not
      (5.106) (71.76, 139.69, 260.85). The table is headed '50 beam elements', but four elements give these
      numbers; refined, the model converges to 3.31, 35.08, 70.97, 123.5, 228.4 Hz, close to Cook's column.
    * 'similar local mass matrix and local mass matrix' (stiffness and mass); 'thus the frequency, lambda can be
      obtained by' before (5.105) (omega); the footnote dates Cook et al. 1974 against '(2002)' in the text.
    Exercises
    * Ex. 5.2: k(2,4) = 4 should be 2; in kG, (2,4) = 1 and (4,2) = -12 should be -1 (see fe_buckling.py).
    * Ex. 5.3: the printed matrices belong to L1 = 2 m and L2 = 6 m, not the 2.4 m and 4.8 m of Fig. 5.11.
  
  Printed numbers this code does not reproduce (all explained above):
    - exact mode 2: 128.982 vs text 128.96 (exact (beta L)^2 sqrt(EI/rho A L^4) with beta2 L = 4.694091 is 128.98; see the notes after Table 5.2 and the misprint list)
    - [k'3] (5.97): (3,3) 6.664 vs 6.67; (4,4) 2000 vs 200; (6,6) 6.664 vs 6.67
    - [k'1] (5.95), I = 0.1^4/12: (2,2) 5.926 vs 5.92; (2,5) -5.926 vs -5.92
    - [k3] (5.101), I = 8.33e-6: (3,3) 6.664 vs 6.67; (6,6) 6.664 vs 6.67
    saved vibration_beam_modes.png
    saved vibration_frame_modes.png
    saved vibration_convergence.png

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
