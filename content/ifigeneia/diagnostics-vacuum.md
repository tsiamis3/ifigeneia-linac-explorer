# Diagnostics & vacuum

**Physics question:** which of the design numbers can be checked on the real machine, with what, and what does the residual gas do to the beam?

## A measurement plan, section by section

The [Instrumentation](theory.html?s=instrumentation) chapter lists what each monitor measures directly. For IFIGENEIA the plan looks like this:

| Section | Design quantity | How it is checked |
|---|---|---|
| Source / LEBT | current, emittance, Twiss at RFQ entrance | Faraday cup, current transformer; slit–grid or Allison emittance meter |
| RFQ exit / MEBT | transmission, energy, Twiss for the DTL | current transformers before/after; BPM phase (time of flight); profiles at 3+ points or a [quadrupole scan](theory.html?s=instrumentation#from-profile-to-emittance) |
| DTL | energy, phase setting of each tank | time of flight between BPMs vs. RF phase (phase scan) |
| HEBT / target | position, spot size, losses, current on target | BPMs, profile monitor or screen, beam loss monitors, current transformer |

**Energy from time of flight.** Two BPMs a distance $L$ apart measure the arrival times; $\beta = L/(c\,\Delta t)$ and then $T = m_0c^2(\gamma - 1)$. Because $\Delta\beta/\beta = \Delta p/(\gamma^2 p)$ ([Fundamentals](theory.html?s=fundamentals#relativistic-kinematics)), at low energy time of flight is a very sensitive energy meter.

**The inverse problem.** Most beam parameters at the source or the RFQ exit cannot be measured where they matter; they are reconstructed from measurements downstream with the optics model ([inferred quantities](glossary.html)). Doing this robustly, including with machine learning trained on simulations, is part of the IFIGENEIA beam-dynamics work.

## Vacuum and the beam

Collisions with residual gas scatter the beam by small angles. Each scattering adds to the emittance as ([emittance preservation](theory.html?s=luminosity-emittance#emittance-preservation))

$$
\Delta\varepsilon = \tfrac12\,\beta\,\langle\theta^2\rangle
$$

so the effect is largest where $\beta$ is large and at low energy (scattering angles scale as $1/(p\beta)$). Pressures of $10^{-7}$–$10^{-8}$ mbar make it negligible in a linac of a few metres.

The LEBT is the exception: there **some** gas is wanted, because the electrons it produces compensate the space charge (see [Ion source & LEBT](notes.html?s=source-lebt)). The pressure is a design parameter, set as a compromise between compensation and scattering or neutralisation losses.

## Losses and activation

Beam loss monitors along the line show **where** particles are lost. Above a few MeV lost protons activate the material; a common design rule is to keep uncontrolled losses below about 1 W/m. Most losses come from halo created by [mismatch](notes.html?s=mebt), so good matching and good diagnostics are also radiation protection.
