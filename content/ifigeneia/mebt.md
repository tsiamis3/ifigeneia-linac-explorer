# MEBT: matching RFQ → DTL

**Physics question:** the RFQ delivers one beam ellipse; the DTL accepts another. How do we transform one into the other, in all three planes?

## Six numbers to hit

The DTL is a periodic lattice, so it has [matched (periodic) Twiss parameters](theory.html?s=transverse#periodic-lattices-and-stability) at its entrance: $\alpha_x, \beta_x, \alpha_y, \beta_y$ transversely and $\alpha_z, \beta_z$ longitudinally. The beam must arrive with exactly these. With the transfer matrix of the MEBT, the Twiss parameters move as

$$
\Sigma_{\text{DTL}} = M_{\text{MEBT}}\,\Sigma_{\text{RFQ}}\,M_{\text{MEBT}}^T
$$

([Step 6](theory.html?s=transverse#step-6-moving-the-twiss-parameters-through-a-matrix)). Four transverse conditions need **four independent knobs**: four quadrupoles. The two longitudinal conditions need one or two **buncher** cavities.

## The buncher: rotating the longitudinal ellipse

A buncher runs at $\phi = -90°$: the synchronous particle gains nothing ($\cos(-90°) = 0$), but particles ahead lose and particles behind gain energy in proportion to their phase. In longitudinal phase space this is a thin lens ([energy gain in a gap](theory.html?s=longitudinal#energy-gain-in-an-rf-gap)): it changes $\alpha_z$ without changing the bunch length. The drift that follows turns it into a shorter bunch. Without it, the bunch would debunch (lengthen) in the drift between RFQ and DTL.

## Mismatch: the price of getting it wrong

If the incoming ellipse (Twiss $\beta_0, \alpha_0$) differs from the matched one ($\beta_m, \alpha_m$), the beam [filaments](theory.html?s=transverse#matching) in the DTL and its emittance grows by

$$
\frac{\varepsilon_{\text{final}}}{\varepsilon} = \tfrac12\left(\beta_0\gamma_m - 2\alpha_0\alpha_m + \gamma_0\beta_m\right) \ge 1
$$

A typical design target is a few % per plane. In a space-charge beam a mismatch also drives envelope oscillations that push particles into a **halo**, the main source of losses further down.

**Try it:** the MEBT simulation in the [explorer](ifigeneia.html) matches the RFQ output to the DTL with four quadrupoles and shows the mismatch factor. In the Lab, the [triplet preset](lab.html?preset=triplet) solves the related problem of reaching a double waist: change one gradient by 1% and watch the spot.

## Measuring the match

Profiles at three or more locations, or a [quadrupole scan](theory.html?s=instrumentation#from-profile-to-emittance), give $\varepsilon$, $\beta$, $\alpha$ at the DTL entrance. Comparing them with the design is how commissioning verifies the match. Reconstructing the beam parameters from downstream measurements is an [inverse problem](notes.html?s=diagnostics-vacuum).
