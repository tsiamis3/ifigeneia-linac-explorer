# Beam Instrumentation

Every design quantity from the previous chapters is a prediction. Instrumentation is how you find out what the machine actually does, and most of it measures only **a few things directly**: charge, position, transverse profile, time structure and losses. Everything else (emittance, Twiss parameters, tune, chromaticity) is **inferred** by combining those measurements with the optics model.

## Intensity and current

| Monitor | Principle | Notes |
|---|---|---|
| Faraday cup | stops the beam, measures the charge | absolute, destructive, low-energy beams |
| Beam current transformer (BCT/ACCT/DCCT) | beam = one-turn primary winding of a toroid | non-destructive; DC version (DCCT) for stored beams |
| Fast BCT / wall-current monitor | image current across a resistive gap | bunch-by-bunch charge, bunch shape |

## Position

**Beam position monitors (BPMs)** pick up the image charge on electrodes. With two opposite electrodes A and B:

$$
x \approx \frac{1}{S}\,\frac{V_A - V_B}{V_A + V_B}
$$

($S$ = sensitivity, mm⁻¹). Button BPMs (rings), stripline BPMs (directional, linacs), cavity BPMs (sub-µm resolution). BPMs feed orbit correction, and **turn-by-turn** data give tunes and optics.

## Transverse profile

| Monitor | How | Destructive? |
|---|---|---|
| Scintillating / OTR screen + camera | beam hits a screen, image of the profile | yes (intercepting) |
| SEM grid / harp | secondary emission from wires | partly |
| Wire scanner | thin wire crosses the beam, loss signal vs. position | nearly not |
| Ionisation profile monitor (IPM) | residual-gas ions collected on a detector | no |
| Synchrotron-light monitor | images the emitted light | no (electrons, high-energy p) |

## From profile to emittance

A profile monitor gives $\sigma$. To get $\varepsilon$ you need the optics.

**With known $\beta$ and $D$:**

$$
\varepsilon = \frac{\sigma^2 - D^2\sigma_\delta^2}{\beta}
$$

The uncertainty on $\beta$ (beta-beating!) goes straight into $\varepsilon$.

**Quadrupole scan.** Vary one quadrupole (thin lens, strength $q = kL$) and record the beam size on a screen a drift $L$ downstream. The matrix from the quad to the screen is

$$
M(q) = \begin{pmatrix}1 & L\\0 & 1\end{pmatrix}\begin{pmatrix}1 & 0\\-q & 1\end{pmatrix} = \begin{pmatrix}1 - Lq & L\\ -q & 1\end{pmatrix}
$$

and $\sigma^2 = (M\Sigma_0M^T)_{11}$ with $\Sigma_0$ the unknown beam matrix at the quad. Multiplying out:

$$
\sigma^2(q) = \underbrace{L^2\Sigma_{11}}_{c_2}\,q^2 \;\underbrace{-\,2L\left(\Sigma_{11} + L\Sigma_{12}\right)}_{c_1}\,q \;+\; \underbrace{\Sigma_{11} + 2L\Sigma_{12} + L^2\Sigma_{22}}_{c_0}
$$

a **parabola** in $q$. Fit $c_2, c_1, c_0$ to the measured points and invert:

$$
\Sigma_{11} = \frac{c_2}{L^2},\qquad \Sigma_{12} = -\frac{c_1 + 2L\Sigma_{11}}{2L^2},\qquad \Sigma_{22} = \frac{c_0 - \Sigma_{11} - 2L\Sigma_{12}}{L^2}
$$

then $\varepsilon = \sqrt{\det\Sigma_0}$, $\beta = \Sigma_{11}/\varepsilon$, $\alpha = -\Sigma_{12}/\varepsilon$. No upstream model is needed: only the quad calibration and the drift length.

![Simulated quadrupole scan and parabola fit](assets/img/theory/quad-scan.svg)

*Fifteen points with 4% noise are enough to recover ε and β within a few percent. The scan must cross the minimum, and the minimum should not be so small that it is below the screen resolution.*

**Multi-screen method:** three or more profile monitors at known phase advances; solve $\sigma_i^2 = (M_i\Sigma_0M_i^T)_{11}$ for $\Sigma_0$.

**Slit / pepper-pot (low energy, space charge):** a mask selects beamlets whose divergence is measured downstream. It samples the phase space directly, including non-Gaussian tails.

## Tune, optics, chromaticity

- **Tune:** FFT of turn-by-turn BPM data after a small kick (or a continuous BBQ system). Precision $\sim 10^{-4}$.
- **Beta function:** K-modulation, $\Delta Q = \beta\Delta kL/4\pi$ (vary one quad, read the tune), or phase advance between BPMs from turn-by-turn data.
- **Dispersion:** change the beam energy (or the RF frequency in a ring), measure the orbit shift: $D = \Delta x/\delta$.
- **Chromaticity:** measure the tune at several RF frequencies, $\xi = \Delta Q/\delta$ with $\delta = -\Delta f_{RF}/(\eta f_{RF})$.

## Longitudinal

Wall-current monitor (bunch shape, ns), streak camera (ps, electrons), bunch-shape monitors and RF-deflecting cavities (sub-ps). Energy and energy spread: a spectrometer dipole and a screen at a location of large dispersion, $\sigma_x^2 = \varepsilon\beta + D^2\sigma_\delta^2$ with $D$ chosen to dominate.

## Losses

**Beam loss monitors** (ionisation chambers, scintillators, diamonds) along the machine see the shower from lost particles. They are the main input of machine protection and tell you **where** the aperture or the optics is wrong.

## Rule for the designer

At each place where the design specifies a quantity, ask: *which instrument will confirm it, with what resolution, and is it destructive?* Reserve the space in the lattice (BPM next to each quad, screens at matching points, a dispersive section for energy) from the start.
