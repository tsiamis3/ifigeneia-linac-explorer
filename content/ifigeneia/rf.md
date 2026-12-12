# RF system

**Physics question:** how much RF power does the linac need, and how stable must it be for the beam dynamics of the previous notes to hold?

## Power budget

The power from the amplifier goes to the cavity walls and to the beam:

$$
P_{\text{RF}} = P_{\text{wall}} + P_{\text{beam}}, \qquad P_{\text{wall}} = \frac{(E_0 L)^2}{Z L}, \qquad P_{\text{beam}} = \frac{I\,\Delta W}{q}
$$

with $Z$ the effective shunt impedance per unit length (MΩ/m). For a DTL with $E_0 = 5$ MV/m over 4 m and $Z \approx 40$ MΩ/m, $P_{\text{wall}} \approx 2.5$ MW in the pulse, while a 5 mA peak beam gaining 15 MeV takes 75 kW. At low current most of the RF power heats the copper. A pulsed machine with a small duty factor keeps the average power manageable.

The deuteron option roughly doubles the voltages and so quadruples $P_{\text{wall}}$ (see the [overview](notes.html?s=overview)).

## Beam loading

The beam takes energy from the field ($P_{\text{beam}}$). Without correction the cavity amplitude drops during the beam pulse, and the energy gain $qE_0T\cos\phi$ drops with it. The LLRF feedback and feedforward restore it. The time the cavity needs to respond is the filling time $\tau = 2Q_L/\omega$; for $Q_L = 10^4$ at 750 MHz, $\tau \approx 4$ µs.

## Why ±1% and ±1° matter

The energy gain per gap is $\Delta W = qV_0T\cos\phi$ ([energy gain](theory.html?s=longitudinal#energy-gain-in-an-rf-gap)):

- an **amplitude** error shifts the energy of the whole bunch;
- a **phase** error moves the bunch inside the [RF bucket](theory.html?s=longitudinal#the-rf-bucket); because the DTL cells are built for one velocity profile, the bunch drifts away from synchronism, oscillates around the synchronous phase and can be lost if it leaves the bucket;
- in the RFQ and the buncher, wrong amplitude or phase changes the longitudinal Twiss at the DTL entrance: a perfect transverse [match](notes.html?s=mebt) cannot compensate a wrong longitudinal one.

Typical tolerances are a few 0.1% in amplitude and a fraction of a degree in phase. The LLRF simulation in the [explorer](ifigeneia.html) shows beam loading and the feedback gain.
