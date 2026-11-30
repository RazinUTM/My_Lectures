SEAA 4243 Finite Element Method - Python companion code
========================================================

Free vibration of bars, beams and plane frames

Goes with: Eigenproblems, Part 2 (Week 7) (Vibration Explorer)

What it does
  Consistent mass matrices of the bar, beam and frame elements, the eigenproblem ([k] - w^2 [m]){d} = 0, natural frequencies and mode shapes against the exact ones; the text's Worked Examples 5.1 and 5.3.

Files
  fe_vibration.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_vibration.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check the natural frequencies of a bar, beam or frame by hand and by the code.
  - Run a mesh study of the first frequencies and plot the mode shapes.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
