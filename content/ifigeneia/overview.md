# The machine in numbers

IFIGENEIA is a compact proton (and possibly deuteron) linac for radioisotope production: an **ion source** and **LEBT**, an **RFQ** up to a few MeV, an **MEBT** for matching, a **quasi-Alvarez DTL** up to 10–20 MeV, and an **HEBT** to one or more targets.

> The numbers in these notes are indicative values from comparable small linacs (the same ones used in the [explorer](ifigeneia.html)): 35 keV source, RFQ to 5 MeV, DTL to 20 MeV, RF at 750 MHz. They are **not** the IFIGENEIA specifications. The point is to show how each number follows from the theory chapters.

## What the theory says at each stage

All values below follow from $\gamma = 1 + T/m_0c^2$, $\beta = \sqrt{1-1/\gamma^2}$, $B\rho = p/q$ and the cell length $\beta\lambda$ ([Fundamentals](theory.html?s=fundamentals)). At 750 MHz, $\lambda = c/f = 0.40$ m.

| | Source exit | RFQ exit | DTL exit |
|---|---|---|---|
| Kinetic energy $T$ (protons) | 35 keV | 5 MeV | 20 MeV |
| $\beta = v/c$ | 0.0086 | 0.103 | 0.203 |
| $\gamma$ | 1.00004 | 1.0053 | 1.021 |
| $p$ [MeV/c] | 8.1 | 97 | 195 |
| $B\rho$ [T·m] | 0.027 | 0.32 | 0.65 |
| RFQ cell $\beta\lambda/2$ | 1.7 mm | 20.6 mm | — |
| DTL cell $\beta\lambda$ | — | 41 mm | 81 mm |
| Geometric emittance for $\varepsilon_n = 0.2$ mm·mrad | 23 mm·mrad | 1.9 mm·mrad | 0.96 mm·mrad |

Three things stand out:

1. **The protons are slow.** Over the machine $\beta$ grows by a factor of 24. Every accelerating cell must be built for the local velocity (synchronism), so the RFQ and DTL are tailored to one particle species and one energy profile.
2. **The rigidity is small.** At 20 MeV, $B\rho = 0.65$ T·m: a 1 T dipole bends the beam on a 65 cm radius. Compact magnets are enough, which is what makes a hospital-sized machine possible.
3. **The geometric emittance shrinks by a factor of 24** from source to target even if nothing goes wrong. That is [adiabatic damping](theory.html?s=transverse#normalised-emittance-and-adiabatic-damping): the normalised emittance is the quantity that must be preserved, and the source sets its lower limit.

![Cell lengths and magnetic rigidity along the linac](assets/img/ifigeneia/cells-and-rigidity.svg)

*Left: RFQ ($\beta\lambda/2$) and DTL ($\beta\lambda$) cell lengths at 750 MHz for protons and deuterons. Right: $B\rho$. A deuteron at the same kinetic energy is slower and twice as rigid as a proton.*

## Protons or deuterons?

¹⁷⁷Lu is made with deuterons (see [HEBT & target](notes.html?s=hebt-target)). For deuterons, $q/A = 1/2$:

- at the same kinetic energy **per nucleon** they have the same velocity as protons, so the same cell lengths, but twice the rigidity;
- to reach the same velocity profile in the same structure, the RF voltages and fields must roughly double, so the RF power ($\propto V^2$) roughly quadruples.

Deuterons are therefore a choice for the whole machine, not a setting.

## Beam power

$P = I\,T/Z$ ([beam power](theory.html?s=fundamentals#beam-current-particle-flux-and-power)). At 20 MeV, an average current of 10–200 µA gives 0.2–4 kW on the target. Every watt becomes heat in a few hundred µm of material: the target is a thermal design problem as much as a nuclear one.

## How the notes connect

Each following note takes one part of the machine, states the physics question it solves, and links to the theory chapter that answers it. Terms with a dotted underline open their glossary definition. Where a Lab preset illustrates the point, it is linked.
