---
kind: short
chapter: 3
pages: 62–63
---

Explanation parts carry three to seven marks each. Answer with one claim, one reason and one consequence, and one equation where possible.

# (a) Why does a beam node carry two degrees of freedom, and why is the element cubic?

The governing equation $EI\,w'''' = q$ is of fourth order, and its weak form, after two integrations by parts, contains $w''$: the approximation must therefore have a continuous first derivative between elements, which a nodal rotation $\theta = w'$ enforces. With $w$ and $\theta$ at each of two nodes there are four conditions, and the lowest complete polynomial with four constants is the cubic, $w = a_1 + a_2 x + a_3 x^2 + a_4 x^3$. A bar element needs only $u$ at each node because its weak form contains $u'$ only.

# (b) Explain in words the step-by-step procedure for obtaining the deflected shape of a beam by the finite element method.

Number the nodes and give each two dofs. For every element form $[k]^e$ from $EI/L^3$ and the standard pattern, and $\{q\}^e$ by integrating $N_i q$ over the element. Assemble $[K]$ and $\{R\}$ by adding the element contributions at the shared dofs, and put point loads and couples into $\{R\}$ at their nodes. Impose the supports by striking the rows and columns of the restrained dofs, keeping the reactions as unknowns in those rows. Solve the reduced system for the free dofs. The deflected shape of each element is then $w(x) = N_1 w_1 + N_2 \theta_1 + N_3 w_2 + N_4 \theta_2$ with the solved values; the reactions follow from the struck rows and the moments from $\{b\}^e = [k]^e \{u\}^e - \{q\}^e$.

# (c) An additional vertical point load and a couple act at an interior support. How are they included in an existing calculation?

Both enter the global load vector at the dofs of that node, the force at the deflection dof and the couple at the rotation dof, with their signs (upward and anticlockwise positive). The stiffness matrix, the equivalent nodal loads and the boundary conditions are unchanged. Since the deflection dof at a support is restrained, the point load does not alter the reduced system and appears only in the reaction at that support; the couple alters the reduced right-hand side, so the reduced system is solved again with the same matrix.

# (d) The nodal deflections of a beam model are exact, yet the bending moment from the shape functions is not. Explain, and say which route gives the moment at a support.

With consistent nodal loads the Galerkin solution coincides with the exact solution at the nodes for any $q(x)$, because the exact solution of a fourth-order ODE with element-wise constant $EI$ is captured at the nodes by the Hermite cubics. Inside an element, however, a cubic has a linear curvature, whereas the exact moment under a distributed load is a polynomial of higher degree; the curvature route $M = EI\,N_i'' u_i$ can therefore be in error even at the nodes (Example 3.3, 7% at the wall). The moment at a support is read from the element nodal forces, $M(0^+) = -b_2$ or $M(L^-) = b_4$, which reproduce statics exactly.

# (e) A propped cantilever under a uniform load is analysed with two elements. Would more elements improve the nodal displacements?

No. The nodal displacements of the two-element model are already exact, so a finer mesh returns the same values at those nodes and merely adds exact values at new nodes. What improves is the deflected shape and the moment *between* the nodes, which the cubic interpolation and its linear curvature can only approximate under a distributed load; refinement also moves the position of the maximum deflection and moment closer to the truth. For the design quantities, the wall moment and the reactions, two elements suffice.

# (f) A calculation gives a reaction couple of $+36$ kN.m at a fixed end and a reaction force of $-9$ kN at a pin. What do the signs mean, and what must be true at a pin?

The couple is anticlockwise (positive in the convention of the dofs), which is the restraint a wall provides against downward loads to its right; the bending moment just inside the wall is $M = -b_2 = -36$ kN.m, hogging. The negative force means the pin pulls the beam *down*: the support must be able to resist uplift, and a roller there would lift off. At any pin or roller the bending moment is zero, so $b_4$ (or $-b_2$) of the element ending there must come out as zero; a non-zero value signals an error in $\{u\}^e$ or $\{q\}^e$.
