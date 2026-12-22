---
kind: short
chapter: 2
pages: 36
---

Explanation parts of examination questions carry three to five marks each. Answer with one claim, one reason and one consequence, and one equation where possible.

# (a) Why is the assembled $[K]$ singular before the essential boundary conditions are imposed?

$[K]$ maps displacements to forces, and a rigid translation of the whole bar ($D_1 = D_2 = \cdots = D_n$) produces no strain and therefore no force; a non-zero vector that $[K]$ maps to zero means $\det [K] = 0$ (every row sums to zero). Physically, the unrestrained bar can move freely, so the equations have no unique solution. Fixing at least one dof removes the rigid-body mode.

# (b) The nodal displacements of a bar model are exact, yet the stresses are not. Explain.

With linear elements and exactly integrated loads the Galerkin solution is nodally exact for any $q(x)$. Between the nodes the element can only represent a linear displacement, so its strain, and hence its stress, is the *average* of the exact value over the element. The exact stresses at the nodes can still be recovered from the element nodal forces, $\sigma = \mp b_i/A$.

# (c) What is an equivalent nodal load, and why is it not simply “half the load to each node” for a varying load?

The equivalent nodal loads are the nodal forces that do the same work on the shape functions as the distributed load, $q_i = \int_0^L N_i q\, \mathrm{d}x$. Because $N_1$ is largest near node 1 and $N_2$ near node 2, a load that is heavier near one end is weighted towards that end: for a linear variation from $q_i$ to $q_j$ the split is $(2q_i + q_j) : (q_i + 2q_j)$. “Half each” is the special case of a uniform load.

# (d) A point load acts at the middle of a bar modelled by one linear element. What goes wrong, and how is it fixed?

The load has no node to act on. Lumping it to the nodes by $N_i(L/2) = \tfrac{1}{2}$ each gives the right end displacement but loses the kink in $u(x)$ at the load, so the strain on either side of it is averaged into one value. The fix is a node under the load and two elements.

# (e) Would three quadratic elements or six linear elements give the better stress distribution under a varying axial load, if both have the same number of nodes?

Both have the same number of unknowns and both are exact at the inter-element nodes (the mid-node values of the quadratic elements are not exact in general). The quadratic elements give a stress that varies linearly inside each element with small jumps at the boundaries; the linear elements give a piecewise-constant stress with large jumps at every node. The quadratic mesh gives the better stress distribution for the same cost; the linear mesh gives the simpler calculation.
