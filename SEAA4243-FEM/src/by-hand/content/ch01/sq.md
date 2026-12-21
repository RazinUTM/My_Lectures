---
kind: short
chapter: 1
pages: 13–15
---

# (a) Describe a differential equation and its strong form (textbook Exercise 1(i)).

A differential equation relates an unknown function to its derivatives, such as $EA\,u'' + q = 0$ for the axial displacement of a bar. It follows from equilibrium of a small piece, the material law $\sigma = E\varepsilon$ and the kinematics $\varepsilon = \mathrm{d}u/\mathrm{d}x$. With its boundary conditions it is the strong form, which must hold at every point; an ODE has one independent variable (bar, beam), a PDE several (plate, heat flow in 2D).

# (b) What is a numerical method (Exercise 1(ii))?

A procedure that replaces the continuous problem by a finite set of simultaneous algebraic equations, $[k]\{a\} = \{r\}$, whose solution approximates the exact one; finite element, finite difference, boundary element and meshfree methods are examples. It is needed because exact solutions exist only for simple geometry and loading, and its accuracy improves as the number of unknowns grows.

# (c) What is the finite element method (Exercise 1(iii))?

A numerical method that divides the domain into elements joined at nodes and approximates the field in each element by shape functions times nodal values. The Galerkin weighted residual gives the element equations $[k]\{d\} = \{q\} + \{b\}$, which are assembled into $[K]\{D\} = \{R\}$; the essential conditions are imposed, the system is solved, and strains, stresses and reactions follow from $\{D\}$.

# (d) What are shape functions and degrees of freedom (Exercise 1(iv))?

Shape functions interpolate the field inside an element from its nodal values, $u = \sum N_i u_i$; for one value per node, each equals 1 at its own node and 0 at the others, and together they add up to 1 (Example 1.6). For a beam the rotation functions are zero at both nodes with unit slope at their own node, and $N_1 + N_3 = 1$. The degrees of freedom are the independent nodal unknowns: an axial displacement for a bar, a deflection and a rotation for a beam, a temperature in heat flow. Their number per node fixes the element and the size of $[K]$.

# (e) What are the force (natural) and displacement (essential) boundary conditions, and how is each imposed (Exercise 1(v))?

An essential condition prescribes the primary variable, $u(0) = 0$: the trial function must satisfy it, and in the assembled system its row and column are struck (or its column times the value moved to the right); the struck row returns the reaction (Example 1.5). A natural condition prescribes the secondary variable, $EA\,u' = P$: integration by parts brings it into the right-hand side, $\{b\}$, and a Galerkin solution meets it only approximately (Example 1.3: 8 kN against 6 kN).

# (f) What is the residual, and how do collocation, the weighted residual method and the Galerkin method use it?

The residual $R = EA\,u'' + q$ is what remains when the trial function is put into the ODE; it is zero everywhere only for the exact solution. Collocation sets $R = 0$ at chosen points, so the result depends on the points (Example 1.2: tip error 0 to $-28.6\%$); the weighted residual method sets weighted averages of $R$ to zero, which spreads the error. Galerkin takes the trial functions as weights and integrates by parts, which gives a symmetric matrix, needs only first derivatives and brings in the force condition by itself.

# (g) Explain in words the steps to obtain the deflected shape of a structure (examination type).

(1) Divide the structure into elements, number the nodes and dofs. (2) Choose the shape functions. (3) Form each $[k]$ and the equivalent nodal loads $\int N_i q\,\mathrm{d}x$. (4) Transform inclined members to global axes. (5) Assemble $[K]\{D\} = \{R\}$ by the connectivity and add the point loads. (6) Impose the essential conditions by striking rows and columns. (7) Solve for $\{D\}$. (8) Recover the reactions from the struck rows and the element forces. (9) Check equilibrium and sketch the deflected shape from $\{D\}$ and the shape functions (Example 3.2 gives the beam version).

# (h) Can a problem be solved with more elements, and what improves?

Yes: any number of elements can be used, at the cost of a larger $[K]$. For a bar with constant $EA$ in each element and exactly integrated loads the nodal displacements are already exact with one element; refinement improves the force between the nodes, from one value of 14.0 kN to 17.0 and 11.0 kN with two elements and four values with four, approaching the exact force that falls from 18 to 6 kN (Example 1.4). In 2D elements the nodal values also improve, and the solution converges as the mesh is refined.
