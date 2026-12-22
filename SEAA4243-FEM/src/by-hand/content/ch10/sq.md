---
kind: short
chapter: 10
pages: 192
---

# (a) What is nodal exactness, and when does it hold?

For bars and beams with constant properties in each element and consistent nodal loads, the finite element nodal displacements equal the exact ones, because the element’s shape functions contain the exact solution of the unloaded element. It holds for the nodal values and the nodal-force end actions, not for values between the nodes (Example 10.3), and not, in general, in two dimensions.

# (b) Why are finite element buckling loads and frequencies upper bounds?

With consistent matrices the model can deform only in the shapes its shape functions allow, which constrains it; a constrained structure is stiffer, so its eigenvalues are higher. Refinement relaxes the constraint and the eigenvalues fall towards the exact ones (Example 10.4).

# (c) A bar is remeshed from two elements to four. What changes?

The nodal displacements at the old nodes do not change, since they were already exact. The new nodes add exact values, the strain-route stresses become averages over shorter elements and so follow the exact stress more closely, and eigenvalues, if any, fall.

# (d) A solution passes the symmetry check. Is it right?

Not necessarily. Symmetry tests only one kind of error; a wrong diagonal entry or a sign error repeated in both places keeps $[K]$ symmetric. The rigid-body checks, the load total and the reactions test other kinds (Examples 10.1 and 10.2).

# (e) What does a jump in stress between two elements show?

Where the section and the material are continuous and no point load acts, the exact stress is continuous, so a jump there is an error of the model. A large jump marks where the mesh is too coarse, and its size is a rough measure of the local error (Example 2.3). At a point load or a change of section the exact stress jumps as well (Practice Problem 10.3).

# (f) How can the error of a result be estimated without an exact solution?

Solve with two meshes, $h$ and $h/2$; the change between them divided by $2^p - 1$ estimates the error of the finer one, (10.1). A third mesh confirms the rate $p$ (Example 10.5).

# (g) Why is a coarse Q4 mesh too stiff for a beam, and what helps?

The straight sides of a Q4 force a parasitic shear strain when it bends; relative to the bending energy, its energy grows with the square of the element length over the depth of the member. Refining along the length, so that the elements are short compared with that depth, removes most of the error; refining through the depth alone does not, because every layer keeps the same parasitic shear (Example 10.6).

# (h) What should accompany a finite element result in a report?

The model and the mesh, the route by which each quantity was obtained, whether it is exact or approximate, and an error estimate as a signed percentage against an exact value or a finer mesh.
