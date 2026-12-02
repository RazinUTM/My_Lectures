SEAA 4243 Finite Element Method - Python companion code
========================================================

Buckling of beams and columns as an eigenproblem

Goes with: Eigenproblems, Part 1 (Week 6) (Buckling Explorer)

What it does
  The geometric stiffness matrix, the eigenproblem ([k] - P[kG]){d} = 0, critical loads and buckling modes for the classical end conditions against Euler; the text's Worked Example 5.2.

Files
  fe_buckling.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_buckling.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check the critical load of a column or a frame member by hand and by the eigenproblem.
  - Run a mesh study of P_cr and plot the buckling modes.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
