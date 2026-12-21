---
kind: short
chapter: 8
pages: 161–162
---

# (a) How is a prescribed temperature imposed on $[K]\{D\} = \{R\}$?

The equation of a node with a known temperature is not needed to find the others, so its row is struck out; its column multiplies a known value, so $K_{ij}\bar{T}_j$ is subtracted from the right-hand side of every remaining equation and the column is struck too. The reduced system gives the unknown temperatures, and the struck rows then give the heat that the boundary supplies or removes at those nodes, $[K]\{T\} - \{R\}$ (Example 8.4).

# (b) Why is nothing done at an insulated edge?

An insulated edge is a natural condition with $q_n = 0$, so its boundary term $t \int \{N\} q_n\, \mathrm{d}s$ is zero. The Galerkin formulation satisfies it approximately without any action. A non-zero flux would enter $\{R\}$ at the nodes of that edge (Example 8.3).

# (c) Why does every row of $[k]$ add up to zero, and how is that used?

Since $\sum N_i = 1$, a uniform temperature makes every gradient zero and conducts no heat: $[k]\{1,\ 1,\ \ldots\}^{\mathsf T} = \mathbf{0}$. Consequently $[k]$ and the unrestrained $[K]$ are singular, which is why at least one temperature must be prescribed, and every row of a computed matrix can be checked by adding it up.

# (d) How do the T3 and the Q4 elements differ?

The T3 field is a plane, so its gradient and flux are constant in each element. The Q4 field contains $xy$, so $\partial T/\partial x$ varies with $y$ and $\partial T/\partial y$ with $x$. Both temperature fields vary linearly along every side, so the temperature is continuous between elements, while the flux jumps. On the same nodes the Q4 is usually more accurate, but it is limited to rectangles in this course; triangles fit any shape.

# (e) Why did the temperatures of Example 8.5 not depend on $k$?

With no source and no flux every term of $[K]\{T\} = \{R\}$ is proportional to $k$, and the prescribed temperatures fix the level, so $k$ cancels. The same is true of the size of the elements when their shape is fixed. The heat flow, however, is proportional to $k$.

# (f) When can symmetry be used?

When the geometry, the material, the boundary conditions and the sources are all symmetric about a line, the temperatures at mirror-image nodes are equal and the unknowns can be halved (Examples 8.5 and 8.7). A line of symmetry carries no heat across it, so it behaves as an insulated edge, and an insulated edge can be read as a line of symmetry.
