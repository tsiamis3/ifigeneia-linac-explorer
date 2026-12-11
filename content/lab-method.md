The Lab solves the **linear equations of motion** of the [Transverse Linear Optics](theory.html?s=transverse) chapter, element by element. Nothing is fitted or approximated beyond linear optics. Every number on the page comes from the steps below, and the **M** button on each element shows the actual matrices it used.

### 1. State of one particle and of the beam

In each plane a particle is the vector $v = (u,\ u',\ \delta)$, with $u = x$ or $y$ [m], $u' = du/ds$ [rad] and $\delta = \Delta p/p$.

The **beam** is described by its second moments, the 3×3 **beam (sigma) matrix**

$$
\Sigma = \langle v v^T\rangle =
\begin{pmatrix}
\varepsilon\beta + D^2\sigma_\delta^2 & -\varepsilon\alpha + DD'\sigma_\delta^2 & D\sigma_\delta^2\\
\cdot & \varepsilon\gamma + D'^2\sigma_\delta^2 & D'\sigma_\delta^2\\
\cdot & \cdot & \sigma_\delta^2
\end{pmatrix}
$$

It is built from your inputs: $\varepsilon = \varepsilon_n/(\beta_r\gamma_r)$, the initial $\beta, \alpha$, $D, D'$ (horizontal only) and $\sigma_\delta$. The upper-left 2×2 block without dispersion is the **betatron** part.

### 2. One matrix per element

Linear optics means that every element maps $v_{\text{out}} = M\,v_{\text{in}}$ with a 3×3 matrix (the formulas are in the pop-up of each element type):

- **drift**: $M_{12} = L$,
- **quadrupole**: $\cos/\sin$ in the focusing plane, $\cosh/\sinh$ in the other, with $k = G/B\rho$,
- **dipole**: rotation by $\theta = L/\rho$ plus the dispersion column $(\rho(1-\cos\theta),\ \sin\theta)$, edge kicks $\tan e/\rho$,
- **RF gap**: $\operatorname{diag}(1,\ r,\ r)$ with $r = p_0/p_1$,
- **screen**: identity.

The magnet matrices are evaluated with the rigidity $B\rho$ **at that element**, so if the beam has been accelerated upstream, the same gradient focuses less.

### 3. Transport: $\Sigma_{\text{out}} = M\,\Sigma_{\text{in}}\,M^T$

Because $\Sigma$ is an average of $vv^T$, it transforms as $\Sigma \to M\Sigma M^T$. The Lab applies this element after element. After each step it reads the Twiss parameters back from the betatron block:

$$
\varepsilon = \sqrt{\Sigma_{11}\Sigma_{22}-\Sigma_{12}^2},\qquad \beta = \frac{\Sigma_{11}}{\varepsilon},\qquad \alpha = -\frac{\Sigma_{12}}{\varepsilon},\qquad \gamma = \frac{\Sigma_{22}}{\varepsilon}
$$

and the dispersion from the third column: $D = \Sigma_{13}/\sigma_\delta^2$, $D' = \Sigma_{23}/\sigma_\delta^2$.

Thick elements are cut into slices of at most 2 cm. This only makes the plots smooth; the product of the slice matrices equals the element's exact matrix.

### 4. Acceleration and adiabatic damping

An RF gap adds $\Delta W = |Z|\,V_0\,T\cos\phi$. The transverse momentum $p_u$ does not change in a thin gap, but $p$ grows, so the angle $u' = p_u/p$ is multiplied by $r = p_0/p_1$. Keeping the absolute momentum spread, $\delta$ also scales by $r$. Hence $M = \operatorname{diag}(1, r, r)$ and $\det M = r^2 < 1$:

- the geometric emittance shrinks, $\varepsilon_1 = r\,\varepsilon_0$,
- the normalised emittance $\varepsilon_n = \beta_r\gamma_r\varepsilon$ stays **exactly** constant (the Lab checks this),
- the dispersive size $D\sigma_\delta$ is unchanged ($D \to D/r$).

### 5. Phase advance

For each slice with matrix $M$ and incoming $\beta, \alpha$:

$$
\Delta\psi = \arctan\frac{M_{12}}{\beta M_{11} - \alpha M_{12}}
$$

summed along the line (μ in the tables).

### 6. Periodic (matched) solution

When **Use periodic solution** is on, the Lab multiplies the matrices of the chosen period, $M_{\text{cell}}$, and solves for the Twiss parameters that repeat themselves:

$$
\cos\mu = \tfrac12\operatorname{Tr}M,\qquad \beta = \frac{M_{12}}{\sin\mu},\qquad \alpha = \frac{M_{11}-M_{22}}{2\sin\mu},\qquad
\begin{pmatrix}D\\D'\end{pmatrix} = (I - M_{2\times2})^{-1}\begin{pmatrix}M_{13}\\M_{23}\end{pmatrix}
$$

A solution exists only if $|\operatorname{Tr}M| < 2$ (stable cell). Periods with RF gaps are refused, because the energy, and with it the matrices, change from cell to cell.

### 7. What is derived from the result

- $\sigma_u = \sqrt{\Sigma_{11}}$, $\sigma_{u'} = \sqrt{\Sigma_{22}}$, envelope $n\sigma$,
- $\gamma_r, \beta_r, p, B\rho$ from $T$; particle flux $I/(|Z|e)$; beam power $I\,T/|Z|$,
- checks: $n\sigma$ against the quadrupole aperture or the beam pipe, pole-tip field $GR$, dipole field $B = B\rho/\rho$, conservation of $\varepsilon_n$, achromat ($D = D' = 0$ at the exit).

### 8. What is *not* in the model (yet)

Space charge, RF defocusing and the longitudinal motion (bunching, phase slippage), chromatic effects ($k$ depending on $\delta$), coupling ($x$–$y$), fringe fields beyond the hard edge, misalignments, rings (closed orbit, tune). For real designs use TRAVEL, TraceWin, MAD-X or Xsuite.
