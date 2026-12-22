---
kind: short
chapter: 7
pages: 145–146
---

# (a) What is a consistent mass matrix, and why is it not diagonal?

It is $[m] = \int \rho A\,\{N\}\{N\}^{\mathsf T}\mathrm{d}x$, the mass matrix obtained with the same shape functions as the stiffness matrix; “consistent” means consistent with the assumed displacement field. The off-diagonal terms appear because the material between two nodes moves with both of them, so accelerating one node also requires a force at the other. The four translation entries together still add up to the element’s mass, each row to half of it (side note, Section 7.1).

# (b) Why are finite element natural frequencies higher than the exact ones?

$\omega^2$ is a ratio of stiffness to mass over the mode shape. The element allows only cubic (or linear) shapes between nodes, so the structure is constrained to stiffer shapes than it would choose freely, and the ratio, hence $\omega$, is too high. With consistent mass the finite element frequencies are therefore upper bounds that fall with mesh refinement (Examples 7.1 and 7.2).

# (c) Why must the units be consistent, and which pairs are consistent?

$\omega^2$ has the units of stiffness over mass, N/m per kg, which is $\mathrm{s^{-2}}$ only if force, mass, length and time are in N, kg, m, s, or in kN, t, m, s. Mixing kN with kg is wrong by a factor of 1000 in $\omega^2$ and $\sqrt{1000} = 31.6$ in $\omega$ (Example 7.4).

# (d) What does a mode shape show, and how can it be checked?

It shows the relative movement of the dofs when the structure vibrates at that frequency: which points move most, which do not move (nodes of the mode), which move in opposite directions. Its size is undetermined. Two modes of different frequency are orthogonal, $\boldsymbol{\phi}_i^{\mathsf T}\,[M]\,\boldsymbol{\phi}_j = 0$ and $\boldsymbol{\phi}_i^{\mathsf T}\,[K]\,\boldsymbol{\phi}_j = 0$, which checks a hand calculation (Example 7.1).

# (e) How does an axial force change the natural frequencies?

Compression subtracts $P\,[K_G]$ from the stiffness and lowers the frequencies; the lowest becomes zero at the critical load, which is when the structure no longer returns to its straight position. Tension adds $\lvert P \rvert\,[K_G]$ and raises them, as in a tightened string. Approximately, $\omega_1^2 = \omega_{10}^2 (1 - P/P_{cr})$ (Example 7.6).

# (f) Why do higher modes need more elements?

Each higher mode has more half-waves and more inflection points. One cubic element represents about one curved segment well; a mode needs enough elements for each of its half-waves. In Example 7.2 one element gives $\omega_1$ within 0.5% but $\omega_2$ 58% high; two elements bring $\omega_2$ within 1%.
