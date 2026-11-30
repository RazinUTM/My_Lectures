SEAA 4243 Finite Element Method - Python companion code
========================================================

The axial bar: collocation, weighted residuals and Galerkin elements

Goes with: 1D Bar Element Parts 1-2 (Bar Explorer)

What it does
  Exact solution of the cantilever bar for four load shapes; collocation and the weighted residual method with a polynomial guess; linear and quadratic Galerkin elements with the element matrices, assembly, the support by row-column condensation, the reaction, end forces and stresses; Worked Examples 1.1, 1.2 and 2.1; a mesh study.

Files
  fe_bar.py

Quick start
  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib
     (matplotlib is optional; without it the scripts skip the plots).
  2. Run a script:  python fe_bar.py
     It reproduces the course example. Compare the printout with the
     expected output below: if they agree, your setup is right.
  3. Read the docstring at the top of each file: notation, numbering,
     units, and how to call the functions for your own problem.

For an assignment or project
  - Check your collocation or weighted residual system (print c['k'], c['r']).
  - Check a hand-assembled [K], {R}, U, B1 and the element forces of a bar (fem(bar, ne, order)).
  - Run the mesh study an assignment asks for and plot u(x) and F(x) against the exact solution.
  - A hand calculation is still a hand calculation: use the script to
    check your numbers and to go beyond what is practical by hand.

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

Licence
  Code: MIT licence. Use, change and share it, keeping this notice.
  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.
