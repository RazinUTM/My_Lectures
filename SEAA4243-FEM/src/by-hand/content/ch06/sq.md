---
kind: short
chapter: 6
pages: 131–132
---

# (a) Why does a compressive force reduce the bending stiffness of a member?

When a member under axial compression bends or rotates, the load keeps its direction but acquires a lever arm: the moment $Pw$ adds to the bending and pushes the member further in the direction it is already deflected. In matrix form the term $-P\,[k_G]$ subtracts from $[k]$; for a rigid rotation the axial load exerts the couple $P\theta L$, the forces $P\,[k_G]\{d\}$, that increases the rotation (Example 6.1). At $P_{cr}$ the net stiffness $[K] - P\,[K_G]$ vanishes for one shape, the buckling mode.

# (b) Why is the determinant $\bigl\lvert [K] - P\,[K_G] \bigr\rvert$ set to zero (textbook Exercise 5.1(ii))?

After the boundary conditions, $([K] - P\,[K_G])\{D\} = \mathbf{0}$ is a homogeneous system: there is no load vector. It always has the trivial solution $\{D\} = \mathbf{0}$, the straight column. A non-zero solution, a bent shape in equilibrium, exists only if the matrix is singular, that is, if its determinant is zero. The values of $P$ that make it singular are the buckling loads; for each, the singular system gives the shape, but not its size.

# (c) Why are finite element buckling loads higher than the exact ones?

The element restricts the deflection to cubic pieces, which is a constraint on how the member may bend; a constrained member is stiffer, and a stiffer member needs a larger load to buckle. The finite element load is therefore an upper bound, and it decreases towards the exact value as elements are added (Example 6.6). The error is largest when an element’s only free dofs are rotations (Examples 6.4 and 6.5).

# (d) What does the eigenvector give, and why can its size not be found?

It gives the shape of the buckled member as ratios of the free dofs, for example $\theta_C/\theta_B = -2.73$ in Example 6.4. At $P_{cr}$ the linear theory finds a bent shape of any amplitude in equilibrium, so the amplitude is undetermined. The real amplitude depends on initial imperfections and on the large-deflection behaviour after buckling, which this linear analysis does not include.

# (e) Can a tensile force cause buckling?

No. With $P < 0$ the matrix $[K] - P\,[K_G] = [K] + \lvert P \rvert\,[K_G]$ is the sum of two positive definite matrices and is never singular: tension stiffens the member. For the same reason a tensile force raises the natural frequencies of a member, and a compressive one lowers them (Chapter 7).

# (f) What changes when the axial force differs between members, as in a frame?

Each element’s $[k_G]$ is multiplied by its own axial force, written as a multiple of one load parameter (Example 6.7). In a frame those forces are not known in advance: a static analysis under the applied loads comes first, and the buckling analysis then uses the member forces it gives. The textbook (§5.6) states only that frame buckling follows the same procedure; the static analysis comes first.
