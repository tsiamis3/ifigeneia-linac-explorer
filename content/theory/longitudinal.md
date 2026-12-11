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

The price of stability: the synchronous particle gains $qV_0T\cos\phi_s$, less than on crest. Typical linac values: $\phi_s \approx -20°$ to $-35°$.

## Momentum compaction and transition (rings)

In a ring the revolution time depends on both speed and path length:

$$
\frac{\Delta C}{C} = \alpha_c\,\delta, \qquad
\eta = \frac{\Delta T/T}{\delta} = \alpha_c - \frac{1}{\gamma^2}, \qquad
\gamma_t = \frac{1}{\sqrt{\alpha_c}}
$$

$\alpha_c = \frac1C\oint \frac{D}{\rho}\,ds$ is the **momentum compaction factor**, set by the dispersion in the dipoles. Below $\gamma_t$ ($\eta<0$) faster particles come round sooner; above it ($\eta>0$) they come round **later**, because the longer path wins. Crossing transition requires a jump of the RF phase from $\phi_s$ to $\pi - \phi_s$.

## Synchrotron oscillations

Small deviations from the synchronous particle oscillate in phase and energy. In a ring (synchrotron convention, $\sin$ form):

$$
Q_s = \sqrt{\frac{h\,\lvert\eta\cos\phi_s\rvert\, qV_0}{2\pi\,\beta^2 E}}
$$

with $h$ the harmonic number ($f_{RF} = h f_{rev}$). $Q_s$ is usually $\ll 1$: one longitudinal oscillation takes hundreds to thousands of turns.

## The RF bucket

The longitudinal motion is that of a pendulum. The separatrix encloses the **bucket**, the region of $(\phi, \Delta E)$ where particles stay captured. For a stationary bucket ($\phi_s = 0$, no acceleration) the half-height is

$$
\left(\frac{\Delta E}{E}\right)_{\max} = \beta\sqrt{\frac{2qV_0}{\pi h\,\lvert\eta\rvert\,E}}
$$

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
