# Longitudinal Dynamics & RF

Magnets cannot change the energy; **RF cavities** do. Because the field oscillates, particles must arrive at the right moment, and the beam naturally gathers into **bunches**.

## Energy gain in an RF gap

A particle crossing a gap with peak voltage $V_0$ at RF phase $\phi$ gains

$$
\Delta W = qV_0\,T\cos\phi \qquad(\text{linac convention: crest at }\phi = 0)
$$

$T \le 1$ is the **transit-time factor**: the field changes while the particle crosses the gap. For a gap of length $g$, $T \approx \dfrac{\sin(\pi g/\beta\lambda)}{\pi g/\beta\lambda}$, which is small for slow particles in long gaps. In a linac the **accelerating gradient** $E_0T\cos\phi_s$ (MV/m) sets the length of the machine: $L \approx \Delta W/(qE_0T\cos\phi_s)$.

Synchronism in a drift-tube (Alvarez) linac: the cell length must be $\beta\lambda$ (or $\beta\lambda/2$ for $\pi$-mode structures), so **the cells grow as the beam speeds up**. This is why low-$\beta$ hadron linacs are tailored to one particle species and one velocity profile, and why an RFQ is used first: it bunches, focuses and accelerates the beam from the source energy.

## Phase stability

Take the synchronous particle at phase $\phi_s$. Particles arriving slightly early or late must get a **restoring** energy difference.

- In a **linac** (or a ring **below transition**), a faster particle arrives earlier; it must receive **less** energy, so the synchronous phase sits on the **rising slope** of the RF wave: $-90° < \phi_s < 0$ (linac convention).
- **Above transition** in a ring the situation reverses (next section).

![Early, synchronous and late particles on the RF wave](assets/img/theory/rf-phase-focusing.svg)

*An early particle (smaller $\phi$) sits lower on the rising slope and gains less energy than the synchronous one; it slows down relative to it and drifts back. A late particle gains more and catches up. They oscillate around $\phi_s$ instead of escaping.*

The price of stability: the synchronous particle gains $qV_0T\cos\phi_s$, less than on crest. Typical linac values: $\phi_s \approx -20°$ to $-35°$.

## Momentum compaction and transition (rings)

In a ring the revolution time depends on both speed and path length:

$$
\frac{\Delta C}{C} = \alpha_c\,\delta, \qquad
\eta = \frac{\Delta T/T}{\delta} = \alpha_c - \frac{1}{\gamma^2}, \qquad
\gamma_t = \frac{1}{\sqrt{\alpha_c}}
$$

$\alpha_c = \frac1C\oint \frac{D}{\rho}\,ds$ is the **momentum compaction factor**, set by the dispersion in the dipoles. Below $\gamma_t$ ($\eta<0$) faster particles come round sooner; above it ($\eta>0$) they come round **later**, because the longer path wins. Crossing transition requires a jump of the RF phase from $\phi_s$ to $\pi - \phi_s$.

![Phase-slip factor versus energy and transition](assets/img/theory/slip-factor.svg)

*$\eta$ goes from $-1$ (very slow particles, only speed matters) through zero at $\gamma_t$ to $+\alpha_c$ (ultra-relativistic, only path length matters). At $\eta = 0$ there is no phase focusing at all: the bunch becomes very short and very sensitive.*

## Synchrotron oscillations: deriving the equations

Follow a particle with energy deviation $\Delta E$ and RF phase $\phi$, relative to the synchronous particle ($\Delta E = 0$, $\phi = \phi_s$), once per turn (ring, synchrotron convention: gain $qV_0\sin\phi$).

**Energy.** Each turn the particle gains $qV_0\sin\phi$, the synchronous one $qV_0\sin\phi_s$:

$$
\Delta E_{n+1} = \Delta E_n + qV_0\left(\sin\phi_n - \sin\phi_s\right)
$$

**Phase.** An energy error changes the revolution time by $\Delta T/T_0 = \eta\,\delta = \eta\,\Delta E/(\beta^2E)$. The RF advances $h$ periods per turn, so the phase slips by

$$
\phi_{n+1} = \phi_n + \frac{2\pi h\,\eta}{\beta^2 E}\,\Delta E_{n+1}
$$

These two lines are exactly what a tracking code iterates. Over many turns they become differential equations (per turn $\to d/dn$):

$$
\frac{d\phi}{dn} = \frac{2\pi h\eta}{\beta^2 E}\Delta E, \qquad \frac{d\Delta E}{dn} = qV_0\left(\sin\phi - \sin\phi_s\right)
$$

and eliminating $\Delta E$:

$$
\frac{d^2\phi}{dn^2} = \frac{2\pi h\eta\,qV_0}{\beta^2E}\left(\sin\phi - \sin\phi_s\right)
$$

**Small oscillations.** With $\phi = \phi_s + \varphi$, $\sin\phi - \sin\phi_s \approx \varphi\cos\phi_s$, giving a harmonic oscillator $\varphi'' + (2\pi Q_s)^2\varphi = 0$ with

$$
Q_s = \sqrt{\frac{h\,\lvert\eta\cos\phi_s\rvert\, qV_0}{2\pi\,\beta^2 E}}
$$

Stability requires $\eta\cos\phi_s < 0$: below transition ($\eta<0$) $\cos\phi_s>0$, above transition ($\eta>0$) $\cos\phi_s<0$. That is the phase jump at transition.

**Large oscillations: a pendulum.** The full equation has a conserved "energy" (Hamiltonian)

$$
\mathcal H(\phi, \Delta E) = \frac{\pi h\eta}{\beta^2E}\Delta E^2 + qV_0\Big[\cos\phi - \cos\phi_s + (\phi - \phi_s)\sin\phi_s\Big]
$$

Particles move on its level lines. Small $\mathcal H$: closed curves around $\phi_s$ (captured). The level through the **unstable fixed point** $\phi = \pi - \phi_s$ is the **separatrix**. Outside it, particles drift away in phase and are lost from the bucket.

## The RF bucket

The longitudinal motion is that of a pendulum. The separatrix encloses the **bucket**, the region of $(\phi, \Delta E)$ where particles stay captured. For a stationary bucket ($\phi_s = 0$, no acceleration) the half-height is

$$
\left(\frac{\Delta E}{E}\right)_{\max} = \beta\sqrt{\frac{2qV_0}{\pi h\,\lvert\eta\rvert\,E}}
$$

![Longitudinal phase-space trajectories, separatrix and RF bucket](assets/img/theory/rf-bucket.svg)

*Level lines of $\mathcal H$. With $\phi_s = 0$ (no acceleration) the buckets touch each other. When accelerating, the potential tilts: the bucket becomes the "fish" shape, shorter in phase and lower in energy.*

Accelerating ($\phi_s \neq 0$) shrinks the bucket. The bucket area is the **longitudinal acceptance**; the area occupied by the bunch is the **longitudinal emittance** (eV·s). As in the transverse plane, the designer must keep $\varepsilon_L$ well inside the acceptance.

## Linacs: longitudinal focusing and its transverse cost

In a linac the same physics gives a longitudinal phase advance per cell

$$
k_l^2 \propto \frac{qE_0T\,\lvert\sin\phi_s\rvert}{m_0c^2\,\beta^3\gamma^3\,\lambda}
$$

The $1/\beta^3\gamma^3$ means focusing is strong at low energy and fades as the beam gets faster. Because $\nabla\cdot\vec E = 0$, a gap that bunches longitudinally **defocuses transversely** (RF defocusing). Quadrupoles (in drift tubes, or the RFQ vanes) must overcome it: one more reason low-energy hadron linacs need strong, frequent focusing.

## Bunch length, energy spread and what is measured

- Bunch length $\sigma_t$ (or $\sigma_z = \beta c\,\sigma_t$) and energy spread $\sigma_\delta$ are linked through the bucket shape and $\varepsilon_L \approx \pi\sigma_t\sigma_E$.
- They are measured with wall-current monitors / fast BPM sums (time), spectrometer dipoles plus a screen at high dispersion (energy), Feschenko-type bunch-shape monitors or deflecting cavities (very short bunches).
