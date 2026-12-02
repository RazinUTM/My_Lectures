SEAA 4243 Finite Element Method - Python companion code
========================================================

Plane trusses: the bar element at an angle

Goes with: Plane Truss and Frame, Part 1 (Week 4) (Truss Explorer)

What it does
  The bar transformation matrix, the 4 x 4 global element matrix, assembly of a plane truss, supports, nodal displacements, reactions, member forces and stresses; the text's Worked Example 4.1.

Files
  fe_truss.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_truss.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check your [T], [k] in global axes, [K] and member forces for a truss assignment.
  - Change the geometry, areas and loads of your own truss and plot its deformed shape.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
