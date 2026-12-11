# Synchrotron Radiation & Low-Emittance Lattices

Bent charged particles radiate. For electrons this dominates the design: it costs RF power, but it also **damps** the beam to an equilibrium that the lattice controls. For protons it is negligible except at the highest energies (LHC: ~7 keV per turn).

## Radiated power and energy loss per turn

$$
P_\gamma = \frac{e^2 c}{6\pi\varepsilon_0}\frac{\beta^4\gamma^4}{\rho^2}, \qquad
U_0 = C_\gamma\frac{E^4}{\rho}, \quad C_\gamma = 8.85\times10^{-5}\ \frac{\mathrm m}{\mathrm{GeV}^3}\ (\text{electrons})
$$

The $\gamma^4$ makes electrons radiate $(m_p/m_e)^4 \approx 10^{13}$ times more than protons at the same energy. $U_0$ has to be replaced by the RF on every turn, which sets the minimum RF voltage ($qV_0\sin\phi_s = U_0$) and drives the cost of high-energy electron rings (LEP: ~3 GeV per turn at 104 GeV).

Critical photon energy, the point that splits the power spectrum in half:

$$
\varepsilon_c = \frac{3}{2}\frac{\hbar c\,\gamma^3}{\rho} \qquad \left(\varepsilon_c[\mathrm{keV}] = 2.218\,\frac{E^3[\mathrm{GeV}]}{\rho[\mathrm m]}\right)
$$

## Radiation damping

Photons are emitted along the direction of motion, removing transverse and longitudinal momentum alike, while the RF restores only longitudinal momentum. Net effect: oscillations are **damped**, with times

$$
\tau_i = \frac{2}{J_i}\,\frac{E\,T_0}{U_0}, \qquad J_x + J_y + J_E = 4 \quad(\text{Robinson theorem})
$$

Usually $J_x \approx J_y \approx 1$, $J_E \approx 2$. Damping times are typically milliseconds: a few thousand turns.

## Quantum excitation and equilibrium

Photon emission is random. Each emission changes the energy, and if it happens where $D\neq0$ the particle jumps to a new betatron amplitude. Damping against this random excitation gives an **equilibrium** that does not depend on the injected beam:

$$
\left(\frac{\sigma_E}{E}\right)^2 = C_q\frac{\gamma^2}{J_E}\frac{\langle 1/\rho^3\rangle}{\langle 1/\rho^2\rangle}, \qquad
\varepsilon_x = C_q\frac{\gamma^2}{J_x}\frac{\langle\mathcal H/\rho^3\rangle}{\langle 1/\rho^2\rangle}, \qquad C_q = 3.83\times10^{-13}\ \mathrm m
$$

with the **curly-H function**

$$
\mathcal H = \gamma D^2 + 2\alpha D D' + \beta D'^2
$$

The emittance is decided by how large $D$ and $D'$ are **inside the dipoles**. That is the handle the lattice designer has.

## Lattices for low emittance

Scaling with the number of dipoles $N_d$ (bending angle $\theta = 2\pi/N_d$):

$$
\varepsilon_x = F\,C_q\,\frac{\gamma^2\theta^3}{J_x}
$$

| Cell type | $F$ (theoretical minimum) |
|---|---|
| FODO (90°) | ≈ 1.2 (typical, not minimum) |
| Double-bend achromat (DBA) | $1/(4\sqrt{15}) \approx 0.065$ |
| Theoretical minimum emittance (TME) | $1/(12\sqrt{15}) \approx 0.022$ |
| Multi-bend achromat (MBA, $M$ bends) | $\propto 1/M^3$ overall |

Fourth-generation light sources (MAX IV, ESRF-EBS) use 7-bend achromats and reach ~100 pm·rad. Damping wigglers add radiation without much excitation and lower the emittance further. The cost is strong quadrupoles, strong sextupoles and small dynamic aperture.

## Why it matters for brightness

Light-source performance is **brilliance**: photons per second per mm² per mrad² per 0.1% bandwidth. It scales as $1/(\varepsilon_x\varepsilon_y)$, so every factor in emittance is a factor in brilliance.
