# Luminosity & Emittance Preservation

The design ends at the user: a collision point, a target, a beamline. Two questions close the loop: **what rate does the user get**, and **how much of the source's beam quality survives the trip**.

## Luminosity

The event rate of a process with cross-section $\sigma_p$ is $\dot N = \mathcal L\,\sigma_p$. For two identical Gaussian beams colliding head-on:

$$
\mathcal L = \frac{N_b^2\,n_b\,f_{\text{rev}}}{4\pi\,\sigma_x^*\sigma_y^*}\,F
= \frac{N_b^2\,n_b\,f_{\text{rev}}\,\gamma_r}{4\pi\,\varepsilon_n\,\beta^*}\,F
$$

- $N_b$ particles per bunch, $n_b$ bunches, $f_{\text{rev}}$ revolution frequency,
- $\sigma^* = \sqrt{\varepsilon\beta^*}$ at the interaction point,
- $F \le 1$ geometric reduction from the **crossing angle** $\theta_c$ (Piwinski angle $\phi = \theta_c\sigma_s/2\sigma_x^*$): $F \approx 1/\sqrt{1+\phi^2}$, and from the **hourglass effect** when $\beta^* \lesssim \sigma_s$.

**Where the formula comes from.** Two bunches with densities $\rho_1(x,y,s)$ and $\rho_2$ (normalised to $N_b$ particles) pass through each other. The number of interactions per crossing is $\sigma_p$ times the **overlap integral** $\int\rho_1\rho_2\,dx\,dy\,ds$ (integrated over the collision), so

$$
\mathcal L = n_b f_{\text{rev}}\,N_b^2\int\hat\rho_1(x,y)\,\hat\rho_2(x,y)\,dx\,dy
$$

with $\hat\rho$ the normalised transverse distributions. For identical round Gaussians of rms $\sigma^*$, $\int \hat\rho^2\,dx\,dy = 1/(4\pi\sigma_x^*\sigma_y^*)$, which gives the expression above. A crossing angle or a $\beta$ that changes along the bunch length reduce the overlap: that is the factor $F$.

![Luminosity reduction from crossing angle and hourglass effect](assets/img/theory/luminosity-reduction.svg)

*Left: $F = 1/\sqrt{1+\phi^2}$ for a crossing angle (Piwinski angle $\phi$). Right: when $\beta^*$ is comparable to the bunch length, the beams are larger away from the IP and $F$ drops. Both limit how far $\beta^*$ is worth squeezing.*

What the design levers do:

| Lever | Limit |
|---|---|
| $N_b$ ↑ | beam–beam tune shift, collective instabilities, IBS |
| $n_b$ ↑ | electron cloud, parasitic crossings → larger crossing angle |
| $\varepsilon_n$ ↓ | injectors; preserved only with care (below) |
| $\beta^*$ ↓ | large $\beta$ in the final triplet → aperture, chromaticity, alignment |

**Fixed-target equivalent.** For a beam on a target of thickness $l$ and number density $n$, $\mathcal L = \dot N_{\text{beam}}\,n\,l$. This is the number that matters for an isotope-production linac: yield = flux × areal density × cross-section, integrated over the energy loss in the target.

> **Example (LHC design).** $N_b = 1.15\times10^{11}$, $n_b = 2808$, $f_{\text{rev}} = 11.245$ kHz, $\gamma_r = 7461$, $\varepsilon_n = 3.75$ µm, $\beta^* = 0.55$ m, $F = 0.84$ gives $\mathcal L \approx 1.0\times10^{34}$ cm⁻²s⁻¹.

## Emittance preservation

The normalised emittance is conserved by ideal linear optics. Everything below **increases** it, and the design must budget each contribution from the source to the user.

| Mechanism | Where | Mitigation |
|---|---|---|
| **Optics mismatch** at injection | any transfer between machines | match $\beta,\alpha,D,D'$; growth $\varepsilon_f/\varepsilon = \tfrac12(\beta_0\gamma_m - 2\alpha_0\alpha_m + \gamma_0\beta_m)$ |
| **Injection steering error** $\Delta x$ | injection | filamentation adds $\Delta\varepsilon = \tfrac12(\gamma\Delta x^2 + 2\alpha\Delta x\Delta x' + \beta\Delta x'^2)$; precise injection, feedback |
| **Scattering in foils / windows / gas** | stripping foils, vacuum windows, residual gas | $\Delta\varepsilon = \tfrac12\beta\,\langle\theta^2\rangle$: put thin material where $\beta$ is **small** |
| **Space charge** | low-energy hadron beams (linac front ends, injectors) | high injection energy, short low-energy sections, matched/round beams |
| **Nonlinear fields, chromatic effects** | large-amplitude or off-momentum particles | sextupole/octupole correction, small $\delta$ |
| **Dispersion mismatch** | rings with $\sigma_\delta\neq0$ | match $D$ at injection |
| **IBS, collective instabilities** | dense bunches, long stores | see IBS chapter; feedback systems |
| **Noise, ground motion, RF phase noise** | colliders, long stores | transverse feedback, stable power converters |

Two rules a designer keeps in mind:

1. **Small $\beta$ where there is material** (foils, windows, wire scanners): the emittance growth from scattering is proportional to the local $\beta$.
2. **Match at every hand-over**: the mismatch formula is the price list for not doing so.

## The design loop

1. Particle, energy, intensity → $B\rho$, $P_{\text{beam}}$, target/luminosity requirement.
2. Lattice (dipoles, FODO/doublets/triplets), Twiss and dispersion → apertures and magnet specifications.
3. RF → energy gain, bucket, bunch length.
4. Errors and correction → tolerances.
5. Collective effects (space charge, IBS, instabilities) → intensity limit.
6. Instrumentation plan → how each number will be verified.
7. Emittance budget → what reaches the user.

The **Beamline Lab** lets you play with steps 1–3 for a transfer line.
