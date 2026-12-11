# Intra-Beam Scattering & Touschek

So far each particle moved independently. Inside a dense bunch particles also **scatter off each other** (Coulomb collisions). Two regimes matter for design:

| | Intra-beam scattering (IBS) | Touschek effect |
|---|---|---|
| Collisions | many, small-angle | rare, large-angle |
| What happens | momentum is redistributed between planes | one collision moves a particle outside the acceptance |
| Effect | **emittance and energy-spread growth** (diffusion) | **particle loss** → beam lifetime |
| Worst for | dense hadron/ion beams, low-emittance electron rings | low-emittance, low-energy electron rings |

## Why momentum transfer heats the beam

In the beam frame, transverse momenta (from emittance) are usually much larger than longitudinal ones. Collisions push toward equilibrium: transverse momentum is transferred to longitudinal. In the lab frame a longitudinal kick $\Delta p$ becomes a change of $\delta$; where $D\neq0$ this is also a jump in betatron amplitude. So IBS grows **both** the energy spread and (through dispersion, via $\mathcal H$) the horizontal emittance.

## Growth rates

Full theories: Piwinski (1974), Bjorken–Mtingwa (1983), with high-energy approximations (Bane; Nagaitsev). They give growth rates $1/T_i = \frac{1}{\varepsilon_i}\frac{d\varepsilon_i}{dt}$. The scaling a designer should remember:

$$
\frac{1}{T_{p}} \;\propto\; \frac{r_0^2\,c\,N_b\,(\log)}{\gamma^4\,\varepsilon_x^{3/2}\varepsilon_y^{3/2}\,\sigma_s\,\sigma_\delta}\times\langle\dots\rangle_{\text{lattice}}
$$

- grows with **bunch population** $N_b$ (density),
- grows steeply as **emittances shrink**: the price of brightness,
- falls fast with **energy** ($\gamma^{-4}$).

In electron rings the IBS growth competes with radiation damping and **raises the equilibrium emittance** above the zero-current value; this is critical for 4th-generation light sources and for damping rings. In hadron/ion rings (no damping) IBS slowly blows up the beam during long stores. LHC lead ions are the classic case.

## Touschek lifetime

A single large-angle collision can transfer enough transverse momentum into $\delta$ to exceed the **momentum acceptance** $\delta_{\text{acc}}$ (set by the RF bucket or by the dynamic/physical aperture where $D\ne0$). The particle is lost. The loss rate gives the Touschek lifetime $\tau_T$:

$$
\frac{1}{\tau_T} \;\propto\; \frac{r_0^2\,c\,N_b}{\gamma^3\,\sigma_x\sigma_y\sigma_s\,\delta_{\text{acc}}^{2}}\;C(\xi)
$$

Design levers:

- larger **momentum acceptance** (more RF voltage, sextupole optimisation; Touschek lifetime scales roughly as $\delta_{\text{acc}}^{2\text{–}3}$),
- **longer bunches** (harmonic / bunch-lengthening cavities in light sources),
- some coupling or a larger vertical emittance (trades brightness for lifetime),
- higher energy.

## Where it appears in the course

IBS and Touschek connect the lattice (via $\beta$, $D$, $\mathcal H$), the RF (bucket height, bunch length) and the beam intensity. They are often the effects that decide the **maximum useful intensity** of a low-emittance design. Codes compute both along the real lattice (e.g. Xsuite's IBS module, MAD-X `IBS`, elegant `touschekLifetime`).
