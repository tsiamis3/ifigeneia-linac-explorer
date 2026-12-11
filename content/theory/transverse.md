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

## Solving Hill's equation: the Twiss parameters

Transfer matrices give the motion through each element, but they hide the overall picture. To see *how* a particle moves through a whole lattice, we solve Hill's equation in general.

### Step 1: an amplitude and a phase that both depend on $s$

With constant $K$ the solution would be $u = A\cos(\sqrt K s + \psi_0)$. When $K$ varies along the line, we keep the same form but let the amplitude and the phase change with $s$ (Floquet's ansatz):

$$
u(s) = A\,w(s)\cos\big(\psi(s) + \psi_0\big)
$$

$A$ and $\psi_0$ are constants that differ from particle to particle. $w(s)$ and $\psi(s)$ are the same for every particle and are set by the lattice alone.

### Step 2: substitute into $u'' + K(s)\,u = 0$

Writing $\phi = \psi + \psi_0$ and differentiating twice:

$$
u' = A\left(w'\cos\phi - w\psi'\sin\phi\right)
$$

$$
u'' = A\left[\left(w'' - w\psi'^2\right)\cos\phi - \left(2w'\psi' + w\psi''\right)\sin\phi\right]
$$

Inserting into Hill's equation:

$$
A\left[\left(w'' - w\psi'^2 + Kw\right)\cos\phi - \left(2w'\psi' + w\psi''\right)\sin\phi\right] = 0
$$

This must hold for **every** particle, i.e. for every $\psi_0$. That is only possible if the coefficients of $\cos\phi$ and $\sin\phi$ vanish separately.

**The $\sin\phi$ term** gives the phase:

$$
2w'\psi' + w\psi'' = \frac{1}{w}\frac{d}{ds}\left(w^2\psi'\right) = 0
\;\Rightarrow\; w^2\psi' = \text{const} \equiv 1
\;\Rightarrow\; \psi'(s) = \frac{1}{w^2(s)}
$$

(the constant can be set to 1 by absorbing it into $A$).

**The $\cos\phi$ term** gives the **envelope equation**:

$$
w'' + K(s)\,w = \frac{1}{w^3}
$$

It is non-linear, but it involves only the lattice $K(s)$. It is solved once for the machine, not once per particle.

### Step 3: define the Twiss parameters

It is customary to work with $\beta = w^2$ and to write $A = \sqrt\varepsilon$:

$$
\beta(s) = w^2(s), \qquad \alpha(s) = -\frac{\beta'(s)}{2} = -ww', \qquad \gamma(s) = \frac{1+\alpha^2}{\beta}, \qquad
\psi(s) = \int_0^s\frac{ds'}{\beta(s')}
$$

The solution and its derivative become

$$
u(s) = \sqrt{\varepsilon\beta(s)}\,\cos\phi(s), \qquad
u'(s) = -\sqrt{\frac{\varepsilon}{\beta(s)}}\,\Big(\alpha(s)\cos\phi(s) + \sin\phi(s)\Big)
$$

Read this as: **a harmonic oscillation whose amplitude $\sqrt{\varepsilon\beta(s)}$ and local wavelength $2\pi\beta(s)$ follow the focusing.** Where $\beta$ is large, the beam is wide and the phase advances slowly; where $\beta$ is small, the beam is narrow and the phase advances quickly.

In terms of $\beta$ the envelope equation reads $2\beta\beta'' - \beta'^2 + 4\beta^2 K = 4$, which is how optics codes can propagate $\beta$ directly.

![Betatron oscillations of several particles in a FODO line and the envelope](assets/img/theory/betatron-trajectories.svg)

*Six particles with different amplitudes $\varepsilon_i$ and phases $\psi_i$ in the same FODO line. Each one oscillates inside its own envelope $\sqrt{\varepsilon_i\beta(s)}$; the shaded band is the envelope of the largest one. Red boxes: quadrupoles (up = focusing, down = defocusing).*

### Step 4: the invariant, i.e. the phase-space ellipse

Eliminate the phase. From the two equations above:

$$
\cos\phi = \frac{u}{\sqrt{\varepsilon\beta}}, \qquad \sin\phi = -\frac{\alpha u + \beta u'}{\sqrt{\varepsilon\beta}}
$$

and $\cos^2\phi + \sin^2\phi = 1$ gives, after dividing by $\beta$,

$$
\boxed{\;\gamma u^2 + 2\alpha u u' + \beta u'^2 = \varepsilon\;}
$$

the **Courant–Snyder invariant**. At every location $s$ the particle sits on an ellipse in $(u, u')$ of area $\pi\varepsilon$. The ellipse changes shape along the machine but its area does not (Liouville).

![Geometry of the Courant–Snyder ellipse](assets/img/theory/twiss-ellipse.svg)

*Reading the Twiss parameters off the ellipse: the maximum position $\sqrt{\varepsilon\beta}$ (beam size), the maximum angle $\sqrt{\varepsilon\gamma}$ (divergence), the intercepts with the axes, and the tilt given by $\alpha$.*

| Twiss parameter | Geometric meaning |
|---|---|
| $\beta$ | $u_{\max} = \sqrt{\varepsilon\beta}$: how **wide** the ellipse is → beam size |
| $\gamma$ | $u'_{\max} = \sqrt{\varepsilon\gamma}$: how **tall** it is → divergence |
| $\alpha$ | the **tilt**, i.e. the correlation between $u$ and $u'$ |
| $\varepsilon$ | the **area**/$\pi$, set by the beam, not by the lattice |

![Sign of alpha](assets/img/theory/alpha-sign.svg)

*The sign of $\alpha$ says where the beam is going: $\alpha > 0$ means particles with positive $u$ have negative $u'$ (the beam converges toward a focus); $\alpha = 0$ is a waist; $\alpha < 0$ means the beam diverges.*

### Step 5: transfer matrix written with the Twiss parameters

Expanding $\cos(\phi_0 + \Delta\psi)$ and $\sin(\phi_0 + \Delta\psi)$ and eliminating $\phi_0$ with the values at $s_0$ gives the transfer matrix from $s_0$ to $s$ in terms of the Twiss parameters at both ends and the phase advance $\Delta\psi$ between them:

$$
M(s_0\to s) =
\begin{pmatrix}
\sqrt{\dfrac{\beta}{\beta_0}}\left(\cos\Delta\psi + \alpha_0\sin\Delta\psi\right) & \sqrt{\beta\beta_0}\,\sin\Delta\psi\\[3mm]
\dfrac{(\alpha_0 - \alpha)\cos\Delta\psi - (1 + \alpha\alpha_0)\sin\Delta\psi}{\sqrt{\beta\beta_0}} & \sqrt{\dfrac{\beta_0}{\beta}}\left(\cos\Delta\psi - \alpha\sin\Delta\psi\right)
\end{pmatrix}
$$

This is the bridge between the two descriptions. The matrix computed by multiplying magnet matrices must equal this one, which is how the Twiss parameters are extracted from a lattice. Two practical consequences:

- $M_{12} = \sqrt{\beta\beta_0}\sin\Delta\psi$: a kick $\theta$ at $s_0$ moves the beam at $s$ by $\theta\sqrt{\beta\beta_0}\sin\Delta\psi$. **Kicks and errors matter most where $\beta$ is large**, and a corrector and a BPM 90° apart are most effective.
- $\tan\Delta\psi = \dfrac{M_{12}}{\beta_0 M_{11} - \alpha_0 M_{12}}$: the phase advance follows from any matrix and the incoming Twiss (the Lab uses exactly this).

### Step 6: moving the Twiss parameters through a matrix

The invariant must keep the same value before and after an element. Substituting $(u, u')_0 = M^{-1}(u, u')$ into $\gamma_0 u_0^2 + 2\alpha_0 u_0u_0' + \beta_0 u_0'^2$ and comparing coefficients gives, for $M = \begin{pmatrix}C & S\\ C' & S'\end{pmatrix}$,

$$
\begin{pmatrix}\beta\\ \alpha\\ \gamma\end{pmatrix}_1 =
\begin{pmatrix}C^2 & -2SC & S^2\\ -CC' & SC' + S'C & -SS'\\ C'^2 & -2S'C' & S'^2\end{pmatrix}
\begin{pmatrix}\beta\\ \alpha\\ \gamma\end{pmatrix}_0
$$

Equivalent and more compact: the **beam matrix** transforms as $\Sigma_1 = M\,\Sigma_0\,M^T$ with $\Sigma = \varepsilon\begin{pmatrix}\beta & -\alpha\\ -\alpha & \gamma\end{pmatrix}$.

Two special cases build intuition:

- **Thin lens** $f$: $\beta$ is unchanged (the position does not jump) but $\alpha_1 = \alpha_0 + \beta_0/f$. A focusing lens rotates the ellipse toward convergence.
- **Drift** $L$: $\beta(s) = \beta_0 - 2\alpha_0 s + \gamma_0 s^2$, a parabola; $\alpha(s) = \alpha_0 - \gamma_0 s$; $\gamma$ constant.

### Beam waist

At a **waist** $\alpha = 0$ and $\beta = \beta^*$ is minimal; around it

$$
\beta(s) = \beta^* + \frac{s^2}{\beta^*}
$$

At $s = \beta^*$ the beam area has doubled. A smaller spot ($\beta^*$ small) therefore means a faster growth away from it. That is why a final focus can never be both small and long, and why the depth of a target matters. Over a drift of length $L$, the smallest $\beta$ at both ends is obtained with the waist in the middle and $\beta^* = L/2$.

![Drift: beta parabola and the sheared ellipse](assets/img/theory/drift-waist.svg)

*In a drift, positions change but angles do not: the ellipse is sheared horizontally. Upstream of the waist it is tilted "converging", at the waist it is upright, downstream it is tilted "diverging". The area is the same in all three.*

### Normalised (Floquet) coordinates

The ellipse is "a circle seen through the lattice". With

$$
X = \frac{u}{\sqrt\beta}, \qquad X' = \frac{\alpha u + \beta u'}{\sqrt\beta}
$$

the invariant becomes $X^2 + X'^2 = \varepsilon$, a circle of radius $\sqrt\varepsilon$, and the motion from one point to another is a **pure rotation** by the phase advance $\Delta\psi$. All the complexity of the lattice is in the transformation; what is left is a harmonic oscillator.

In a ring, a particle observed at one location turn after turn jumps around its ellipse by $2\pi Q$ each turn, where $Q$ is the tune. In normalised coordinates these points sit on a circle, equally spaced in angle.

![Turn-by-turn points on the ellipse and in normalised coordinates](assets/img/theory/turn-by-turn.svg)

## Emittance of a beam

So far $\varepsilon$ was the invariant of **one** particle. A beam has a distribution of invariants. Its **rms emittance** is defined from the second moments:

$$
\varepsilon_{\text{rms}} = \sqrt{\langle u^2\rangle\langle u'^2\rangle - \langle uu'\rangle^2} = \sqrt{\det\Sigma}, \qquad
\Sigma = \begin{pmatrix}\langle u^2\rangle & \langle uu'\rangle\\ \langle uu'\rangle & \langle u'^2\rangle\end{pmatrix} = \varepsilon_{\text{rms}}\begin{pmatrix}\beta & -\alpha\\ -\alpha & \gamma\end{pmatrix}
$$

and, if the beam is matched to the lattice, its $\beta = \langle u^2\rangle/\varepsilon$ and $\alpha = -\langle uu'\rangle/\varepsilon$ are the lattice values.

![A Gaussian beam and its rms ellipses](assets/img/theory/beam-rms-ellipse.svg)

*3000 particles of a Gaussian beam. The ellipse with $\varepsilon = \varepsilon_{\text{rms}}$ (the "1σ" ellipse) contains only 39% of a 2D Gaussian beam; the 2σ and 3σ ellipses ($4\varepsilon$, $9\varepsilon$) contain 86% and 99%. Apertures are therefore designed for several σ.*

**Beam size and divergence:**

$$
\sigma_u = \sqrt{\varepsilon\beta + D^2\sigma_\delta^2}, \qquad \sigma_{u'} = \sqrt{\varepsilon\gamma}
$$

(the dispersion term is explained below).

Emittance conventions vary: rms (used here and in the Lab), 95% or 100% emittance (a multiple of rms), and some authors include the factor $\pi$ in the units ("π mm·mrad"). Always check which one a number uses.

## Normalised emittance and adiabatic damping

$\varepsilon$ is conserved only at constant momentum. During acceleration $u' = p_u/p$ shrinks, and the **geometric emittance** shrinks with it. The conserved quantity is the **normalised emittance**:

$$
\varepsilon_n = \beta_r\gamma_r\,\varepsilon \quad(\text{relativistic }\beta_r\gamma_r)
$$

So a beam accelerated from $p_1$ to $p_2$ has $\varepsilon_2 = \varepsilon_1\,p_1/p_2$: **adiabatic damping**. Any growth of $\varepsilon_n$ is a real degradation (mismatch, nonlinearities, scattering, space charge); see the last chapter.

## Periodic lattices and stability

For a periodic cell (or a full ring turn) the Twiss parameters must repeat: $\beta(s_0 + C) = \beta(s_0)$, $\alpha(s_0 + C) = \alpha(s_0)$. Setting $\beta = \beta_0$, $\alpha = \alpha_0$ in the Twiss form of the matrix (Step 5) gives the **one-period matrix**

$$
M = \begin{pmatrix}\cos\mu + \alpha\sin\mu & \beta\sin\mu\\ -\gamma\sin\mu & \cos\mu - \alpha\sin\mu\end{pmatrix}
= I\cos\mu + J\sin\mu, \qquad J = \begin{pmatrix}\alpha & \beta\\ -\gamma & -\alpha\end{pmatrix}
$$

where $\mu$ is the phase advance per period. Since $J^2 = -I$ (because $\beta\gamma - \alpha^2 = 1$), $J$ behaves like the imaginary unit, and **de Moivre** gives

$$
M^N = I\cos N\mu + J\sin N\mu
$$

The motion after $N$ periods stays bounded only if $\mu$ is real, i.e.

$$
\left|\operatorname{Tr} M\right| = \left|2\cos\mu\right| < 2
$$

**Recipe for any periodic lattice:** multiply the element matrices of one period to get $M$, then

$$
\cos\mu = \tfrac12\operatorname{Tr}M, \qquad \beta = \frac{M_{12}}{\sin\mu}, \qquad \alpha = \frac{M_{11} - M_{22}}{2\sin\mu}, \qquad \gamma = -\frac{M_{21}}{\sin\mu}
$$

($\sin\mu$ takes the sign of $M_{12}$ so that $\beta > 0$). These are the **matched** Twiss parameters: a beam injected with them keeps the same ellipse at every period. In a ring the **tune** $Q = \mu_{\text{turn}}/2\pi$ is the number of betatron oscillations per turn; a smooth-approximation estimate is $Q \approx R/\langle\beta\rangle$.

## The FODO cell

Focusing quad, drift $L$, defocusing quad, drift $L$: the workhorse of accelerators. In thin-lens approximation with $\pm f$ the period matrix gives

$$
\sin\frac{\mu}{2} = \frac{L}{2f}, \qquad
\beta^{\pm} = \frac{2L\left(1 \pm \sin\frac{\mu}{2}\right)}{\sin\mu}
$$

($\beta^+$ at the focusing quad, $\beta^-$ at the defocusing one). Stability requires $f > L/2$. The FODO optics depends only on $\kappa = f/L$; the scale $L$ just stretches it, so $\beta \propto L$ and beam size $\propto\sqrt L$.

- Minimum $\beta^+$ (flat beams): $\mu = 76°$.
- Minimum $\beta_x^2 + \beta_y^2$ (round beams, best acceptance): $\mu = 90°$.

![FODO beta functions and phase-space ellipses](assets/img/theory/fodo-beta-ellipses.svg)

*A 90° FODO line (thick quadrupoles, periodic solution). $\beta_x$ peaks in the focusing quads and $\beta_y$ in the defocusing ones. Below: the matched ellipses of both planes (same emittance) at three locations. At the quad centres they are upright ($\alpha = 0$, by symmetry); in the drift they are tilted.*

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
