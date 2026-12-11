# Fundamentals

Every accelerator design starts from the same few numbers: **which particle**, **what energy**, **how much beam**. Everything else (magnet strengths, machine size, RF power, shielding) follows from them.

## Relativistic kinematics

For a particle of rest mass $m_0$ and charge $q$:

$$
\gamma = \frac{E}{m_0c^2} = 1 + \frac{T}{m_0c^2}, \qquad
\beta = \frac{v}{c} = \sqrt{1-\frac{1}{\gamma^2}}, \qquad
p = \gamma\beta\, m_0 c
$$

with total energy $E = T + m_0c^2$ and $E^2 = (pc)^2 + (m_0c^2)^2$. The product $\beta\gamma = p/(m_0c)$ is the **normalised momentum** and appears constantly in beam optics.

Useful differential relations (for small changes):

$$
\frac{\Delta p}{p} = \frac{1}{\beta^2}\frac{\Delta E}{E}, \qquad
\frac{\Delta \beta}{\beta} = \frac{1}{\gamma^2}\frac{\Delta p}{p}
$$

Both follow from differentiating the definitions. From $E^2 = (pc)^2 + (m_0c^2)^2$: $E\,dE = c^2 p\,dp$, so $\dfrac{dp}{p} = \dfrac{E^2}{(pc)^2}\dfrac{dE}{E} = \dfrac{1}{\beta^2}\dfrac{dE}{E}$. From $p = m_0c\,\beta\gamma$ and $\gamma = (1-\beta^2)^{-1/2}$: $d(\beta\gamma) = \gamma^3 d\beta$, so $\dfrac{dp}{p} = \gamma^2\dfrac{d\beta}{\beta}$.

The second one is why **velocity still changes** in low-energy hadron linacs (a 3 MeV proton has $\beta \approx 0.08$) but **not** for electrons above a few MeV ($\beta \to 1$). It decides the cell lengths of a drift-tube linac and the existence of transition in rings.

| Particle | $m_0c^2$ [MeV] | $T$ for $\beta = 0.5$ |
|---|---|---|
| electron | 0.511 | 0.079 MeV |
| proton | 938.272 | 145 MeV |
| deuteron | 1875.613 | 290 MeV |

![Velocity versus kinetic energy for electrons, protons and deuterons](assets/img/theory/beta-vs-energy.svg)

*$\beta(T)$ on a log scale. The vertical lines mark the energy range of a compact hadron linac (source, RFQ, DTL): there the proton velocity changes by a factor of ~25, which is why every linac cell is built for one specific $\beta$.*

For ions, energy is usually quoted **per nucleon**, $T/A$, and the charge is $q = Ze$ with $Z$ the charge state (not necessarily the atomic number).

## The Lorentz force

$$
\frac{d\vec p}{dt} = q\left(\vec E + \vec v \times \vec B\right)
$$

- **Electric fields change the energy.** The work done along the path is $\Delta E = q\int \vec E\cdot d\vec s$; the magnetic term does no work because $\vec v\times\vec B \perp \vec v$.
- **Magnetic fields steer.** For a relativistic particle, a 1 T field acts like an electric field of $cB \approx 300$ MV/m, far beyond what any electrode can hold. So we **accelerate with RF electric fields and guide with magnets**.

## Magnetic rigidity

Balancing the Lorentz force against the centripetal force on a circle of radius $\rho$:

$$
B\rho = \frac{p}{q}
\qquad\Longrightarrow\qquad
B\rho\,[\mathrm{T\,m}] \approx 3.3356\,\frac{p\,[\mathrm{GeV}/c]}{Z}
$$

**Derivation.** For motion perpendicular to $\vec B$, $|\vec v\times\vec B| = vB$ and $d\vec p/dt$ only turns the momentum: $|d\vec p/dt| = p\,v/\rho$ (the momentum vector rotates at the angular rate $v/\rho$). Equating, $qvB = pv/\rho$, so $B\rho = p/q$. With $p$ in GeV/c, $p\,[\mathrm{kg\,m/s}] = p\,[\mathrm{GeV}/c]\times 10^9 e/c$, giving $B\rho = 10^9\,p/(c\,Z) = 3.3356\,p/Z$ T·m.

$B\rho$ tells you how hard the beam is to bend. Magnet strengths are always normalised to it, so the same lattice works at any energy if all fields scale with $p$.

> **Worked example (lecture I).** LHC: $p = 7000$ GeV/c, $B = 8.33$ T. Then $B\rho = 23\,350$ T·m and $\rho = 2803$ m. With 1232 dipoles of 14.3 m, the total bending length is 17.6 km of the 26.7 km ring.

A circular machine must bend by $2\pi$ in total: $\sum_i B_i L_i = 2\pi\, B\rho$. Choosing the dipole field fixes the dipole length, and with it the size, and the cost, of the ring. Iron-dominated magnets saturate around 2 T; above that the magnets must be superconducting.

## Beam current, particle flux and power

| Quantity | Relation | Note |
|---|---|---|
| Particle flux | $\dot N = I/(Ze)$ | particles per second |
| Beam power | $P = \dot N\, T = I\,T/(Ze)$ | with $T$ in eV: $P[\mathrm W] = I[\mathrm A]\cdot T[\mathrm{eV}]/Z$ |
| Average current (pulsed) | $\bar I = I_{\text{peak}}\cdot \text{duty factor}$ | duty = pulse length × repetition rate |
| Bunch charge | $Q_b = N_b Ze$ | $N_b$ particles per bunch |

> **Example.** A 10 MeV proton beam of 1 mA average carries $P = 10^{-3}\times 10^{7} = 10$ kW, i.e. $6.2\times10^{15}$ protons/s. Ten kilowatts deposited in a target is a cooling problem, not only a physics one.

## Phase space and coordinates

We describe each particle relative to a **reference (synchronous) particle** that follows the design orbit with the design momentum $p_0$. Along the path $s$:

- transverse: $x, x' = dx/ds$ and $y, y' = dy/ds$,
- longitudinal: $z$ (distance ahead of the reference) and $\delta = \Delta p/p_0$.

The six numbers $(x, x', y, y', z, \delta)$ form the **6D phase space**. The next chapters show how magnets and RF move particles around in it.
