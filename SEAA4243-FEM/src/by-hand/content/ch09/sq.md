---
kind: short
chapter: 9
pages: 178–179
---

# (a) When is a problem plane stress and when plane strain?

Plane stress applies to a body that is thin in $z$ and loaded in its plane, such as a wall or a web: its faces are free, so $\sigma_{zz} = 0$, and it may strain through the thickness. Plane strain applies to a body long in $z$ and uniform along it, such as a dam or a tunnel: each slice is held by its neighbours, so $\epsilon_{zz} = 0$, and a stress $\sigma_{zz} = \nu(\sigma_{xx} + \sigma_{yy})$ develops. Only $[E]$ changes; plane strain is the stiffer of the two.

# (b) How are the displacements and stresses at a point $(x_1, y_1)$ obtained (examination type)?

From the element containing the point: its nodal displacements, the shape functions at the point’s local coordinates for $u$ and $v$, and $[B]$ at the same point for the strains, then $\{\sigma\} = [E]\{\epsilon\}$ (Example 9.1).

# (c) What does the size of $[K]$ depend on, and what does its band depend on?

Its size is twice the number of nodes. Its band depends on the numbering: an entry $K_{IJ}$ is non-zero only if some element contains both dofs, so numbering the nodes so that each element’s nodes have close numbers keeps the non-zero entries near the diagonal (Example 9.5).

# (d) What checks does an element stiffness matrix offer?

Symmetry; positive diagonal; the $u$ entries and the $v$ entries of each row add up to zero, because a rigid translation needs no force; a rigid rotation also gives zero forces (Example 9.2).

# (e) Why do the stresses of neighbouring elements differ at their shared side?

Each element computes its stresses from its own nodes through the derivatives of its shape functions. The displacements are continuous between elements, but their derivatives are not. Hence the strains and stresses jump. The jump shrinks as the mesh is refined, and averaging the values at a node is the usual remedy.

# (f) Why is a coarse Q4 mesh too stiff for a cantilever?

The element’s sides stay straight, so it can rotate a cross-section only by shearing; the spurious shear stores energy and resists the bending. With $2 \times 2$ elements the deflection is a third too small (Example 9.7).
