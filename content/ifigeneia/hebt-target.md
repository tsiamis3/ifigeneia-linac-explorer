# HEBT & target

**Physics question:** how do we bring the beam to one of several targets with the right spot, without dispersion or losses, and how much isotope do we get?

## Switching dipole and dispersion

A dipole that sends the beam to different lines also creates [dispersion](theory.html?s=transverse#dispersion): a particle with momentum error $\delta$ is displaced by $D\delta$. The linac beam has a momentum spread of order 0.1–1%, so on a target with $D = 1$ m this would smear the spot by up to centimetres, and it would move with every small energy drift. The line after the dipole is therefore designed as an [achromat](theory.html?s=transverse#dispersion) ($D = D' = 0$ at the target), or the dispersion is made small where the spot matters.

**Try it:** the [achromat preset](lab.html?preset=achromat) in the Lab: two bends with a quadrupole tuned so that $D = D' = 0$ at the exit.

At 20 MeV, $B\rho = 0.65$ T·m: a 30° bend on a 1 m radius needs only 0.65 T. Compact switching magnets are enough.

## Spot size and power density

The beam size on the target is $\sigma = \sqrt{\varepsilon\beta + D^2\sigma_\delta^2}$. For a Gaussian spot the peak power density is

$$
p_{\max} = \frac{P}{2\pi\sigma_x\sigma_y}
$$

At 20 MeV and 200 µA ($P = 4$ kW) with $\sigma = 3$ mm, $p_{\max} \approx 7$ kW/cm², far above what water cooling removes from a thin target (of order 1 kW/cm²). The options are a larger $\beta$ at the target (a [waist](theory.html?s=transverse#beam-waist) is the wrong choice here), raster scanning, or non-linear optics that flatten the profile. A final focus usually aims for the smallest spot; a target line aims for the flattest.

## Yield: fixed-target luminosity

The production rate of an isotope is the fixed-target analogue of [luminosity](theory.html?s=luminosity-emittance#luminosity):

$$
R = \frac{I}{Ze}\int_{E_{\text{out}}}^{E_{\text{in}}}\frac{n\,\sigma(E)}{S(E)}\,dE
$$

with $n$ the target nuclei per volume and $S = -dE/dx$ the stopping power. The beam loses energy as it goes in, so the target thickness decides which part of the excitation function $\sigma(E)$ is used, and which impurity channels open. The activity then builds up as $A(t) = R\,(1 - e^{-\lambda t})$, with saturation after a few half-lives.

## ¹⁷⁷Lu: the indirect route with deuterons

¹⁷⁷Lu (T½ 6.65 d) is made by ¹⁷⁶Yb(d,p)¹⁷⁷Yb, then ¹⁷⁷Yb (T½ 1.9 h) → β⁻ → ¹⁷⁷Lu. Lu is then separated chemically from Yb, so the product is carrier-free and free of the long-lived ¹⁷⁷ᵐLu. The parent–daughter chain follows the Bateman equations:

![Activity of 177Yb and 177Lu during and after irradiation](assets/img/ifigeneia/lu177-bateman.svg)

*During irradiation ¹⁷⁷Yb saturates within hours. ¹⁷⁷Lu keeps growing after the end of bombardment (EOB) as the ¹⁷⁷Yb decays, and peaks about 9 h later. Its activity is much smaller than the parent's at EOB simply because its half-life is ~80× longer.*

This is why a deuteron option matters for IFIGENEIA, with the machine-wide consequences discussed in the [overview](notes.html?s=overview).
