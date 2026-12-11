# Linear Imperfections & Correction

Real magnets are misaligned, mis-powered and slightly wrong. A design is only complete when it says **how big these errors may be**, **what they do**, and **how they are corrected**.

## Dipole errors → orbit distortion

A dipole kick $\theta$ at $s_0$ (from a misaligned quadrupole, $\theta = k L\,\Delta x$, or a dipole field error, $\theta = \Delta B L/B\rho$) displaces the orbit everywhere:

**Transfer line:** downstream of the kick, $\Delta x(s) = \theta\sqrt{\beta(s)\beta_0}\,\sin\big(\psi(s) - \psi_0\big)$.

**Ring:** the orbit must close on itself, giving the **closed-orbit distortion**

$$
\Delta x(s) = \frac{\sqrt{\beta(s)}}{2\sin\pi Q}\sum_i \theta_i\sqrt{\beta_i}\cos\big(\lvert\psi(s) - \psi_i\rvert - \pi Q\big)
$$

It diverges for **integer tunes**, so $Q$ must stay away from integers.

**Where it comes from.** Take the one-turn matrix $M$ starting just after the kick. The closed orbit is the trajectory that, after one turn plus the kick, returns to itself:

$$
\begin{pmatrix}x\\x'\end{pmatrix} = M\begin{pmatrix}x\\x'\end{pmatrix} + \begin{pmatrix}0\\ \theta\end{pmatrix}
\;\Rightarrow\;
\begin{pmatrix}x\\x'\end{pmatrix} = (I - M)^{-1}\begin{pmatrix}0\\ \theta\end{pmatrix}
$$

With $M$ in Twiss form ($\cos\mu$, $\beta\sin\mu$, ...), $\det(I - M) = 2 - 2\cos\mu = 4\sin^2(\mu/2)$, which gives $x_0 = \dfrac{\theta\beta_0}{2}\cot\pi Q$ at the kick. Transporting it around the ring with the Twiss-form matrix gives the formula above. The factor $1/\sin\pi Q$ is the inverse of $\det(I - M)$: at integer $Q$ the kick adds up in phase turn after turn and no closed orbit exists.

![Closed orbit around a ring from a single kick, for three tunes](assets/img/theory/closed-orbit-kick.svg)

*The closed orbit has a kink (cusp) at the kick and oscillates with the tune elsewhere. As $Q$ approaches an integer, the same kick produces a much larger orbit.*

 For many random errors, the rms orbit is

$$
\Delta x_{\text{rms}} \approx \frac{\sqrt{\beta}\,\sqrt{N\langle\beta\rangle}\,\theta_{\text{rms}}}{2\sqrt2\,\lvert\sin\pi Q\rvert}
$$

Kicks matter most where $\beta$ is large, which is why quadrupoles in high-$\beta$ regions (final focus, triplets) have the tightest alignment tolerances.

**Correction.** BPMs measure the orbit; corrector dipoles cancel it. With the response matrix $R_{ij} = \partial x_i/\partial\theta_j$ (computed from the optics, or measured), the corrector settings come from a least-squares inversion, usually by SVD or MICADO. Rule of thumb: about 4 BPMs and correctors per betatron wavelength, in both planes.

## Gradient errors → tune shift and beta-beating

A quadrupole error $\Delta k$ over length $L$ shifts the tune and distorts the $\beta$-function:

$$
\Delta Q = \frac{1}{4\pi}\sum_i \beta_i\,\Delta k_i L_i, \qquad
\frac{\Delta\beta(s)}{\beta(s)} = -\frac{1}{2\sin2\pi Q}\sum_i \beta_i\Delta k_iL_i\cos\big(2\lvert\psi(s)-\psi_i\rvert - 2\pi Q\big)
$$

The beta-beat diverges at **half-integer tunes**.

**Where the tune shift comes from.** A thin gradient error is a thin lens $\begin{pmatrix}1&0\\-\Delta kL&1\end{pmatrix}$. Multiplying it into the one-turn matrix in Twiss form and taking half the trace:

$$
\cos 2\pi(Q + \Delta Q) = \cos 2\pi Q - \frac{\beta\,\Delta kL}{2}\sin 2\pi Q
\;\;\Rightarrow\;\;
\Delta Q \approx \frac{\beta\,\Delta kL}{4\pi}
$$

Carrying the same calculation to the other matrix elements gives the perturbed $\beta$ around the ring; it contains $1/\sin 2\pi Q$, which diverges at half-integer tunes: the half-integer resonance of the beta-beat.

![Exact and first-order tune shift from one gradient error](assets/img/theory/tune-shift.svg)

*For realistic errors the linear formula is excellent. This is also how $\beta$ is measured: change one quadrupole by a known $\Delta k$ and read $\Delta Q$ (K-modulation).*

 Beta-beating changes beam sizes and apertures and is corrected by fitting quadrupole strengths to measured optics (phase advance from turn-by-turn BPM data, $\beta$ from K-modulation).

## Coupling

Skew quadrupole errors (or tilted quads, vertical orbit in sextupoles, solenoids) couple $x$ and $y$. Near the difference resonance $Q_x - Q_y = $ integer the tunes cannot approach closer than the **closest tune approach** $\lvert C^-\rvert$, which is the usual measure of coupling. It is corrected with skew quadrupole families.

## Chromaticity

$$
\xi = \frac{\Delta Q}{\delta}, \qquad \xi_{\text{nat}} = -\frac{1}{4\pi}\oint\beta(s)k(s)\,ds < 0
$$

Large negative chromaticity gives a large tune spread for a beam with momentum spread and drives head–tail instabilities. Sextupoles at locations with dispersion add $\Delta\xi = \frac{1}{4\pi}\oint\beta\, m\, D\,ds$ (with $m$ the normalised sextupole strength) and bring $\xi$ to small positive values. The price: sextupoles are nonlinear and limit the **dynamic aperture**.

## Resonances and the working point

Errors of every order drive resonances $mQ_x + nQ_y = p$ (integers). The working point is chosen in a region of tune space far from low-order lines (order $\lvert m\rvert + \lvert n\rvert \le 3$ or 4), and the tune spread of the beam (chromatic, space charge, beam–beam) must fit in that region.

## Error budget in design

| Error | Typical tolerance | Drives |
|---|---|---|
| Quad transverse offset | 0.1–0.2 mm rms (lower in final focus) | orbit |
| Quad roll | 0.1–0.5 mrad | coupling |
| Dipole field error | $10^{-4}$–$10^{-3}$ | orbit, energy |
| Gradient error | $10^{-4}$–$10^{-3}$ | tune, beta-beat |

Design practice: generate many random error seeds, simulate, correct, and check that orbit, beta-beat and aperture remain acceptable.
