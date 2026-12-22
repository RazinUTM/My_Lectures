---
kind: short
chapter: 4
pages: 86–87
---

# (a) Why does a truss joint have two degrees of freedom, when the bar element of Chapter 2 had one per node?

In a bar along a line every node moves along that line, so one displacement describes it. In a plane truss the members meet at different angles, and a joint shared by several members can move in any direction of the plane; two components, $x$ and $y$, are needed to describe that movement, and each member then picks out, through $[T]$, the component along its own axis.

# (b) The displacements transform with $[T]$. Why do the forces transform with $[T]^{\mathsf T}$?

The work done by the nodal forces must not depend on the axes used to describe it: $\{r'\}^{\mathsf T} \{u'\} = \{r\}^{\mathsf T} \{u\}$. Substituting $\{u'\} = [T]\{u\}$ gives $\{r'\}^{\mathsf T} [T] \{u\} = ([T]^{\mathsf T} \{r'\})^{\mathsf T} \{u\}$, so $\{r\} = [T]^{\mathsf T} \{r'\}$. The same argument makes $[k] = [T]^{\mathsf T} [k'] [T]$ symmetric.

# (c) Why is the assembled $[K]$ of a truss singular before the supports are applied, and what makes it singular after?

An unsupported plane truss can translate in $x$ and $y$ and rotate without straining any member; these three rigid-body motions are non-zero vectors $\{D\}$ with $[K]\{D\} = \mathbf{0}$. At least three independent restraints remove them. If the restraints are not independent (for example three rollers all restraining $y$), or the members do not form a rigid arrangement (a mechanism, such as a square panel without a diagonal), a zero-energy motion remains and the reduced matrix is still singular.

# (d) What is a zero-force member, and how is it recognised from $\{D\}$?

A member whose joints move by the same amount along its axis does not change length and carries no force under that load case. At an unloaded joint where two non-collinear members meet, both are zero-force members; at a joint where three members meet, two of them collinear, the third is a zero-force member if no load acts across the line. In $\{D\}$, the test is $c\,\Delta u + s\,\Delta v = 0$ (Example 4.6).

# (e) Would dividing each truss member into two bar elements improve the results?

No. With loads at the joints only, the member forces and joint displacements are already exact. Worse, the new mid-node of a pin-jointed straight member has stiffness along the member but none across it, so its perpendicular movement is a mechanism and the reduced $[K]$ becomes singular. Truss members are modelled with one element each.

# (f) How are the reactions found when $\{D\}$ is given but $[K]$ is not?

From the member forces: at each support joint, the reaction balances the forces of the members meeting there (Example 4.6). Alternatively, the struck rows of $[K]\{D\} - \{R\}$ give them, but that requires the rows of $[K]$ belonging to the support dofs.
