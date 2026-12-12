# Ion source & LEBT

**Physics question:** how do we take a continuous 35 keV proton beam from the source and deliver it to the RFQ with the right size and convergence, without spoiling its emittance?

## The source sets the emittance floor

The source extracts protons from a plasma through a small aperture. Its normalised emittance (typically 0.1–0.25 mm·mrad rms) is the smallest the beam will ever have: linear optics conserves it ([Courant–Snyder invariant](theory.html?s=transverse#step-4-the-invariant-i-e-the-phase-space-ellipse)) and every imperfection downstream adds to it ([emittance preservation](theory.html?s=luminosity-emittance#emittance-preservation)).

The extracted current is limited by space charge (Child–Langmuir law, $I \propto V^{3/2}$): the ions' own charge pushes back on the extraction field.

## Why solenoids and not quadrupoles

At 35 keV the rigidity is only $B\rho = 0.027$ T·m. A **solenoid** focuses in both planes at once, with strength

$$
k = \left(\frac{B}{2B\rho}\right)^2, \qquad \frac{1}{f} = \int k\,ds
$$

A 0.5 T solenoid of 10 cm gives $k = 85$ m⁻² and $f \approx 12$ cm. Quadrupoles would be stronger per tesla ($k = G/B\rho$), but they focus in one plane and defocus in the other. With a beam this dominated by space charge, the large beam excursions in the defocusing plane would blow up the emittance. Round, gentle focusing is what the LEBT needs.

## The envelope equation with space charge

For a round beam of radius $R$ the [envelope equation](theory.html?s=transverse#solving-hill-s-equation-the-twiss-parameters) gets one extra term:

$$
R'' + k(s)\,R - \frac{K}{R} - \frac{\varepsilon^2}{R^3} = 0, \qquad K = \frac{2I}{I_0\,(\beta\gamma)^3},\quad I_0 = \frac{4\pi\varepsilon_0 m c^3}{q} \approx 31\ \text{MA (protons)}
$$

$K$ is the **generalised perveance**. The $-K/R$ term is the space-charge push; $-\varepsilon^2/R^3$ is the emittance "pressure". For 5 mA at 35 keV, $K \approx 5\times10^{-4}$. With $R = 2$ mm and $\varepsilon = 23$ mm·mrad, $KR^2/\varepsilon^2 \approx 3.7$: **the LEBT beam is space-charge dominated**. The $1/(\beta\gamma)^3$ makes this disappear quickly with energy, which is why the RFQ is placed as early as possible.

![Space charge versus emittance along the linac](assets/img/ifigeneia/space-charge.svg)

*Ratio of the space-charge and emittance terms in the envelope equation. Above 1 the beam behaves like a plasma, below 1 like a collection of independent particles. Only the low-energy end is space-charge dominated, and only for mA currents.*

**Space-charge compensation.** The beam ionises the residual gas. The electrons stay trapped in the beam's potential and cancel part of its charge, reducing the effective $K$ by a compensation factor $f$: $K \to K(1-f)$. This is why the LEBT pressure is controlled on purpose (see [Diagnostics & vacuum](notes.html?s=diagnostics-vacuum)).

## The first matching of the machine

The RFQ accepts a beam with one specific radius and convergence at its entrance, i.e. specific Twiss parameters $\alpha, \beta$. Two solenoids give exactly two knobs for these two numbers: this is [matching](theory.html?s=transverse#matching) in its simplest form. A wrong setting leaves a mismatch, the beam ellipse [filaments](theory.html?s=transverse#matching) inside the RFQ and the emittance grows.

**Try it:** the LEBT simulation in the [explorer](ifigeneia.html) solves this envelope equation with two solenoids and space charge.

## What is measured here

Faraday cup and current transformer (current), emittance meter (slit–grid or Allison scanner, the phase space directly), and the profile on a screen. See [Instrumentation](theory.html?s=instrumentation#from-profile-to-emittance).
