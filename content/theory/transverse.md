# Transverse Linear Optics

This is the core of beamline design: given the magnets, where do the particles go, and how big is the beam everywhere? The **Beamline Lab** implements exactly the equations of this chapter.

## Equation of motion: Hill's equation

In the curvilinear frame that follows the design orbit, a particle with momentum deviation $\delta = \Delta p/p_0$ moving through dipoles (curvature $1/\rho$) and quadrupoles (strength $k$) obeys, to first order,

$$
x'' + \left(\frac{1}{\rho^2(s)} - k(s)\right)x = \frac{\delta}{\rho(s)}, \qquad
y'' + k(s)\,y = 0
$$

For $\delta = 0$ both are **Hill's equation**, $u'' + K(s)\,u = 0$: a harmonic oscillator whose "spring constant" $K(s)$ changes along the line. The oscillations around the design orbit are called **betatron oscillations**.

## Transfer matrices

Because the equation is linear, the motion through any element is a matrix:

$$
\begin{pmatrix}u\\u'\end{pmatrix}_{s} = M\begin{pmatrix}u\\u'\end{pmatrix}_{s_0}, \qquad
M_{\text{line}} = M_n\cdots M_2 M_1, \qquad \det M = 1
$$

$\det M = 1$ is Liouville's theorem: phase-space area is conserved (without acceleration or radiation).

| Element | Matrix |
|---|---|
| Drift, length $L$ | $\begin{pmatrix}1 & L\\ 0 & 1\end{pmatrix}$ |
| Thin lens, focal length $f$ | $\begin{pmatrix}1 & 0\\ -1/f & 1\end{pmatrix}$ |
| Focusing quad ($k>0$), $\phi = \sqrt{k}\,L$ | $\begin{pmatrix}\cos\phi & \sin\phi/\sqrt k\\ -\sqrt k\sin\phi & \cos\phi\end{pmatrix}$ |
| Defocusing quad ($k<0$), $\phi = \sqrt{\lvert k\rvert}L$ | $\begin{pmatrix}\cosh\phi & \sinh\phi/\sqrt{\lvert k\rvert}\\ \sqrt{\lvert k\rvert}\sinh\phi & \cosh\phi\end{pmatrix}$ |
| Sector dipole (bend plane), $\theta = L/\rho$ | $\begin{pmatrix}\cos\theta & \rho\sin\theta\\ -\sin\theta/\rho & \cos\theta\end{pmatrix}$ |

A quadrupole that focuses in $x$ uses the $\cosh$ form in $y$. A sector dipole acts as a drift in the non-bending plane. A **rectangular** dipole adds an edge kick at each face, $\begin{pmatrix}1&0\\ \tan(\theta/2)/\rho & 1\end{pmatrix}$ in $x$ (defocusing) and the opposite sign in $y$: the edges cancel the horizontal weak focusing and focus vertically.

## Twiss parameters and emittance

Floquet's theorem gives the solution of Hill's equation the form

$$
u(s) = \sqrt{\varepsilon\,\beta(s)}\,\cos\big(\psi(s) + \psi_0\big), \qquad
\psi(s) = \int_0^s \frac{ds'}{\beta(s')}
$$

with the **Twiss (Courant–Snyder) parameters**

$$
\beta(s), \qquad \alpha = -\frac{\beta'}{2}, \qquad \gamma = \frac{1+\alpha^2}{\beta}
$$

Eliminating the phase gives the **Courant–Snyder invariant**:

$$
\gamma u^2 + 2\alpha u u' + \beta u'^2 = \varepsilon
$$

an ellipse in $(u, u')$ of area $\pi\varepsilon$. **The lattice decides the shape of the ellipse ($\alpha,\beta,\gamma$); the beam decides its size ($\varepsilon$).**

For a beam (many particles) with second moments $\langle u^2\rangle, \langle uu'\rangle, \langle u'^2\rangle$:

$$
\varepsilon_{\text{rms}} = \sqrt{\langle u^2\rangle\langle u'^2\rangle - \langle uu'\rangle^2}, \qquad
\beta = \frac{\langle u^2\rangle}{\varepsilon}, \quad \alpha = -\frac{\langle uu'\rangle}{\varepsilon}
$$

and the beam (sigma) matrix

$$
\Sigma = \begin{pmatrix}\langle u^2\rangle & \langle uu'\rangle\\ \langle uu'\rangle & \langle u'^2\rangle\end{pmatrix} = \varepsilon\begin{pmatrix}\beta & -\alpha\\ -\alpha & \gamma\end{pmatrix},
\qquad \Sigma_1 = M\,\Sigma_0\,M^{T}
$$

Transporting $\Sigma$ with the transfer matrix is how the Lab moves the Twiss parameters from element to element.

**Beam size and divergence**

$$
\sigma_u = \sqrt{\varepsilon\beta + D^2\sigma_\delta^2}, \qquad \sigma_{u'} = \sqrt{\varepsilon\gamma}
$$

(the dispersion term is explained below).

## Normalised emittance and adiabatic damping

$\varepsilon$ is conserved only at constant momentum. During acceleration $x' = p_x/p$ shrinks, and the **geometric emittance** shrinks with it. The conserved quantity is the **normalised emittance**:

$$
\varepsilon_n = \beta_r\gamma_r\,\varepsilon \quad(\text{relativistic }\beta_r\gamma_r)
$$

So a beam accelerated from $p_1$ to $p_2$ has $\varepsilon_2 = \varepsilon_1\,p_1/p_2$: **adiabatic damping**. Any growth of $\varepsilon_n$ is a real degradation (mismatch, nonlinearities, scattering, space charge); see the last chapter.

## Transport of the Twiss parameters

For a transfer matrix $M = \begin{pmatrix}C & S\\ C' & S'\end{pmatrix}$:

$$
\begin{pmatrix}\beta\\ \alpha\\ \gamma\end{pmatrix}_1 =
\begin{pmatrix}C^2 & -2SC & S^2\\ -CC' & SC' + S'C & -SS'\\ C'^2 & -2S'C' & S'^2\end{pmatrix}
\begin{pmatrix}\beta\\ \alpha\\ \gamma\end{pmatrix}_0
$$

**In a drift** $\beta(s) = \beta_0 - 2\alpha_0 s + \gamma_0 s^2$: a parabola. At a **waist** ($\alpha = 0$), $\beta(s) = \beta^* + s^2/\beta^*$. The beam doubles its area $\beta^*$ away from the waist. This is why the focus at a collision point or a target can never be both small and long.

The phase advance between two points follows from $\tan\Delta\psi = S/(\beta_0 C - \alpha_0 S)$.

## Periodic lattices and stability

For a periodic cell (or a full ring turn) with matrix $M$, the Twiss parameters must repeat. Writing

$$
M = \begin{pmatrix}\cos\mu + \alpha\sin\mu & \beta\sin\mu\\ -\gamma\sin\mu & \cos\mu - \alpha\sin\mu\end{pmatrix}
$$

gives $\cos\mu = \tfrac12\operatorname{Tr}M$. Motion is **stable only if**

$$
\left|\operatorname{Tr} M\right| < 2
$$

and then $\beta = M_{12}/\sin\mu$, $\alpha = (M_{11}-M_{22})/(2\sin\mu)$. In a ring, the **tune** $Q = \mu_{\text{turn}}/2\pi$ is the number of betatron oscillations per turn. A smooth-approximation estimate is $Q \approx R/\langle\beta\rangle$.

## The FODO cell

Focusing quad, drift $L$, defocusing quad, drift $L$: the workhorse of accelerators. In thin-lens approximation with $\pm f$:

$$
\sin\frac{\mu}{2} = \frac{L}{2f}, \qquad
\beta^{\pm} = \frac{2L\left(1 \pm \sin\frac{\mu}{2}\right)}{\sin\mu}
$$

($\beta^+$ at the focusing quad, $\beta^-$ at the defocusing one). Stability requires $f > L/2$. The FODO optics depends only on $\kappa = f/L$; the scale $L$ just stretches it, so $\beta \propto L$ and beam size $\propto\sqrt L$.

- Minimum $\beta^+$ (flat beams): $\mu = 76°$.
- Minimum $\beta_x^2 + \beta_y^2$ (round beams, best acceptance): $\mu = 90°$.

## Dispersion

An off-momentum particle is bent differently in the dipoles. Its orbit is shifted by

$$
x_D(s) = D(s)\,\delta, \qquad D'' + K(s)D = \frac{1}{\rho(s)}
$$

$D$ is created only in dipoles. It is propagated with 3×3 matrices; for a sector dipole

$$
\begin{pmatrix}x\\x'\\ \delta\end{pmatrix}_1 =
\begin{pmatrix}\cos\theta & \rho\sin\theta & \rho(1-\cos\theta)\\ -\sin\theta/\rho & \cos\theta & \sin\theta\\ 0 & 0 & 1\end{pmatrix}
\begin{pmatrix}x\\x'\\ \delta\end{pmatrix}_0
$$

Where the dispersion must vanish (injection, interaction points, targets), designers use **dispersion suppressors** or **achromats**: bends arranged so that $D = D' = 0$ at the exit.

Quadrupoles focus off-momentum particles more weakly, $k \to k/(1+\delta)$: this is **chromaticity** $\xi = \Delta Q/\delta$, natural value negative, corrected with sextupoles placed where $D \ne 0$.

## Matching

In practice $\beta, \alpha, D, D'$ are fixed at the entrance (from the source or the previous machine) and required at the exit (next machine, target, experiment), with aperture limits in between. Choosing the quadrupole strengths that achieve this is **matching**, done numerically (MAD-X, Xsuite, TRACE3D, TRAVEL...) with multi-variable minimisation. A beam whose ellipse does not match the periodic Twiss parameters of the following lattice **filaments** and its emittance grows:

$$
\frac{\varepsilon_{\text{final}}}{\varepsilon} = \tfrac12\left(\beta_0\gamma_m - 2\alpha_0\alpha_m + \gamma_0\beta_m\right) \;\ge 1
$$

(subscript $m$: matched lattice values; $0$: actual beam).

> **Worked example (lecture II exercise).** LHC quads: $k = 9.4\times10^{-3}$ m⁻², $L = 3.1$ m gives $\phi = \sqrt k L = 0.30$ rad, close enough to the thin lens limit ($\cos\phi \approx 0.955$). The thin lens $f = 1/(kL) = 34$ m.
