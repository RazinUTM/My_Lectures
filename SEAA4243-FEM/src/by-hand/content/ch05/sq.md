---
kind: short
chapter: 5
pages: 111
---

# (a) Why does each node of a plane frame have three degrees of freedom, and why do all the members meeting at a rigid joint share one rotation?

A frame member stretches and bends, so its end can move in two directions and turn; in the plane these are $u$, $v$ and $\theta$. A rigid joint keeps the angles between its members unchanged (the right angle at B in Example 5.4 stays a right angle in the deflected shape), so all of them turn through the same angle and one rotation per joint describes them. Sharing the rotation is the compatibility condition at the joint. Its partner, the equilibrium condition, is that the end couples of the members add up to the couple applied at the joint (Example 5.7).

# (b) A truss member must not be divided into several elements (Chapter 4), but a frame member may be. Why?

A node inside a straight pin-jointed member is held only along the member; nothing resists its movement across it, so the reduced $[K]$ becomes singular. A frame member resists movement across its axis through its bending stiffness, so a node inside it is held in every direction. Dividing a frame member leaves the values at the joints unchanged, since they are already exact, and gives exact values at the new nodes (Example 5.5(d)).

# (c) Why is the assembled $[K]$ of a frame singular before the supports are applied, and what is the least support a plane frame needs?

Unsupported, the frame can translate in $x$ and $y$ and rotate as a rigid body without straining any member: three non-zero $\{D\}$ with $[K]\{D\} = \mathbf{0}$. At least three independent restraints remove them, for example one fixed support (Examples 5.4 and 5.6 have two), or a pin and a roller (Example 5.5). A pin and a roller whose reaction passes through the pin would not do: the frame could still turn about the pin.

# (d) When is the finite element solution of a frame exact, and where is it not?

With prismatic members, and loads either at the joints or distributed and replaced by their consistent equivalent nodal loads, the joint displacements and member end forces are exact (Tong, 1969); Examples 5.5 and 5.7 reproduce statics wherever statics applies. Between the joints, the cubic interpolation of $w'$ is exact only for an unloaded member. Under a uniform load it misses the quartic part of the deflection (2.57 mm against 3.21 mm at mid-span in Example 5.5), so values inside a loaded member are found from statics with the exact end forces, or by placing a node there.

# (e) How do a couple at a joint, a point load inside a member and a distributed load enter $\{R\}$?

A couple at a joint goes straight into that joint’s $\theta$ entry, positive anticlockwise (Practice Problem 5.4). A point load inside a member is handled by placing a node under it, where it becomes a joint load resolved into $x$ and $y$. A distributed load enters through its equivalent nodal forces and couples, first in local axes as $\{q'\}$, then as $\{r\} = [T]^{\mathsf T} \{q'\}$; it must be subtracted again in $\{b'\} = [k']\{d'\} - \{q'\}$.

# (f) How is the bending moment diagram of a frame drawn from the end forces?

For each member, $M(0^+) = -b'_3$ and $M(L^-) = b'_6$. Between them $M$ is linear in an unloaded member and parabolic under a uniform load, $M(x) = M(0^+) + V(0^+)\,x + q\,x^2/2$ with $q$ signed along $y'$. Positive $M$ is drawn on the right-hand face looking from node 1 to node 2, which is the tension side. At a joint without an external couple the diagram turns the corner: the tension face of one member continues into the tension face of the next, as on the outside of the corner at B in Example 5.4.
