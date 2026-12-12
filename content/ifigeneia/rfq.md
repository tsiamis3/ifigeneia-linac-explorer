# RFQ

**Physics question:** how do we focus a very slow beam, split it into bunches without losing particles, and accelerate it to a few MeV, all in one structure?

## Electric focusing: why it wins at low velocity

The four vanes carry RF voltage $\pm V/2$; near the axis the potential is quadrupolar, $U = \frac{V}{2a^2}(x^2 - y^2)$, so $E_x = -\frac{V}{a^2}x$. As in [the magnetic case](theory.html?s=magnets#what-a-quadrupole-does), $x'' = F_x/(pv)$, giving

$$
k_E = \frac{qV}{a^2\,p\,v} \propto \frac{1}{\beta^2}, \qquad\text{vs.}\qquad k_B = \frac{qG}{p} \propto \frac{1}{\beta}
$$

An electric quadrupole with $V = 50$ kV and $a = 2$ mm acts on a 1 MeV proton like a magnetic quadrupole of about **900 T/m**, far beyond any magnet. At high energy the magnetic one wins. This is why low-energy hadron linacs start with an RFQ.

![Electric and magnetic quadrupole focusing strength versus energy](assets/img/ifigeneia/electric-vs-magnetic.svg)

Because the RF voltage changes sign every half period, a particle sees the quadrupole alternate between focusing and defocusing in each plane: [alternating-gradient focusing](theory.html?s=magnets#what-a-quadrupole-does) in time instead of in space. Stability is the same condition $|\mathrm{Tr}\,M| < 2$ as in a [periodic lattice](theory.html?s=transverse#periodic-lattices-and-stability).

## Bunching and acceleration: the vane modulation

The vane tips are modulated with period $\beta\lambda$ (one cell $= \beta\lambda/2$, growing from 1.7 mm to about 20 mm between 35 keV and 5 MeV at 750 MHz). The modulation creates a longitudinal field and therefore [energy gain](theory.html?s=longitudinal#energy-gain-in-an-rf-gap) and [phase focusing](theory.html?s=longitudinal#phase-stability).

The trick is **adiabatic bunching**. The synchronous phase starts at $\phi_s = -90°$: no net acceleration, but maximum bunching, and a [bucket](theory.html?s=longitudinal#the-rf-bucket) as large as possible that captures almost the whole continuous beam. Along the RFQ, the modulation and $\phi_s$ are changed slowly toward $\approx -30°$, so the bucket shrinks and moves gently and the particles follow it. If this is done too fast, particles end up outside the separatrix.

Sections: radial matcher (transverse match of the DC beam) → shaper → gentle buncher → accelerator.

## The transverse price of longitudinal focusing

Because $\nabla\cdot\vec E = 0$, a field that bunches longitudinally defocuses transversely ([RF defocusing](theory.html?s=longitudinal#linacs-longitudinal-focusing-and-its-transverse-cost)), and the longitudinal focusing strength scales as $1/(\beta\gamma)^3$. Both are strongest at low energy, exactly where the RFQ works. Its strong electric quadrupole focusing is what keeps the beam together.

## Losses at low energy are cheap

Particles that are not captured are lost inside the RFQ, below the Coulomb barrier of most materials, so they do not activate the structure. Losing particles at 2 MeV costs current; losing them at 20 MeV costs activation and maintenance. Good bunching in the RFQ is also radiation protection.

## What comes out

A tightly bunched beam, but asymmetric: at the exit it converges in one plane and diverges in the other ($\alpha_x \approx -\alpha_y$). These are the initial Twiss parameters for the [MEBT](notes.html?s=mebt). The RFQ simulation in the [explorer](ifigeneia.html) shows the bunching in longitudinal phase space.
