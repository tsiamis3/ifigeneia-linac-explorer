# Quasi-Alvarez DTL

**Physics question:** how do we accelerate from 5 to 20 MeV in a few metres, and keep the beam focused while the energy, and therefore $B\rho$, changes all the time?

## Synchronism: the length of a cell

An Alvarez DTL runs in the 0-mode: all gaps have the same field sign at the same moment. While the field is decelerating, the particle must be hidden inside a drift tube. So the particle has to travel one cell in one RF period:

$$
L_{\text{cell}} = \beta\lambda
$$

At 750 MHz this is 41 mm at 5 MeV and 81 mm at 20 MeV ([cell lengths](notes.html?s=overview)). Each cell is built for the velocity it is expected to have, so the beam's energy must follow the design. A phase or amplitude error in the RF breaks synchronism (see [RF system](notes.html?s=rf)).

## Energy gain and length

Per cell the synchronous particle gains ([energy gain in a gap](theory.html?s=longitudinal#energy-gain-in-an-rf-gap))

$$
\Delta W = qE_0T\,\beta\lambda\cos\phi_s \quad\Rightarrow\quad \frac{dW}{ds} = qE_0T\cos\phi_s
$$

With $E_0 = 5$ MV/m, $T = 0.8$ and $\phi_s = -25°$, this is 3.6 MeV/m: 15 MeV takes about 4 m. The synchronous phase is the compromise between gain ($\cos\phi_s$) and the size of the [bucket](theory.html?s=longitudinal#the-rf-bucket), i.e. longitudinal acceptance.

## The quasi-Alvarez idea: fewer quadrupoles

In a classic DTL every drift tube holds a quadrupole. In the quasi-Alvarez only every $n$-th tube does (that tube is $2\beta\lambda$ long); the others are short and empty. Fewer magnets, more compact tubes, higher shunt impedance. The price is a **longer focusing period**, and the period must stay stable.

## The focusing period and its stability

Transversely, the DTL is a [FODO lattice](theory.html?s=transverse#the-fodo-cell) whose period contains $n$ accelerating cells per quadrupole. In thin-lens approximation, with half-period $L = n\beta\lambda$ between quadrupoles of focal length $f$,

$$
\sin\frac{\sigma_0}{2} = \frac{L}{2f}
$$

$\sigma_0$ is the zero-current phase advance per period. Stability requires $|\mathrm{Tr}\,M| < 2$, i.e. $f > L/2$ ([periodic stability](theory.html?s=transverse#periodic-lattices-and-stability)). Longer periods (larger $n$) need stronger quadrupoles, which is why PMQs of 100–250 T/m are used. Linac designers also keep $\sigma_0 < 90°$ to avoid space-charge resonances, and include the RF defocusing of the gaps in the period matrix.

As the beam accelerates, $\beta\lambda$ grows and the period gets longer, while $B\rho$ grows and the same gradient gives a smaller $k = G/B\rho$. A real DTL compensates by changing gradients or spacing along the tank, to keep $\sigma_0$ roughly constant.

**Try it:** the [quasi-Alvarez DTL preset](lab.html?preset=qadtl) in the Lab tracks a 5 → 12 MeV toy DTL with one PMQ every three tubes. The initial Twiss are matched to the first period; watch the normalised emittance stay constant while the geometric one shrinks, and the phase advance per period fall because the gradients are kept fixed. The DTL simulation in the [explorer](ifigeneia.html) shows how $n$ sets $\sigma_0$ and $\beta_{\max}$.

## Matching into it

The periodic Twiss of the first period are the target of the [MEBT](notes.html?s=mebt). A mismatched beam "breathes" with a period of about two focusing periods and its emittance grows.
