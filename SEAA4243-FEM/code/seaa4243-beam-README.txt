SEAA 4243 Finite Element Method - Python companion code
========================================================

The Euler-Bernoulli beam element

Goes with: 1D Beam Element (Week 3) (Beam Explorer)

What it does
  Hermite shape functions, the 4 x 4 beam [k] and consistent load vector, assembly of a continuous beam, supports by row-column condensation, reactions, end forces, deflection, slope, moment and shear along the beam against the exact solution; the text's Worked Example 3.1.

Files
  fe_beam.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_beam.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check a hand-assembled beam [K], {R} and the nodal deflections and rotations.
  - Draw the bending-moment and shear diagrams of your own beam and compare with the exact ones.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
