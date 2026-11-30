SEAA 4243 Finite Element Method - Python companion code
========================================================

Plane frames: the beam-column element

Goes with: Plane Truss and Frame, Part 2 (Week 5) (Frame Explorer)

What it does
  The 6 x 6 beam-column element matrix, its transformation, member loads, assembly of a plane frame, supports, displacements, reactions and member end forces (N, V, M); the text's Worked Example 4.2.

Files
  fe_frame.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_frame.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check the member end forces and the moment diagram of a frame assignment.
  - Model your own portal frame and compare a rigid joint with a pinned one.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
