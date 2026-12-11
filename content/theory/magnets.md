# Magnetic Elements

A beamline is a sequence of magnets with gaps between them. To design one you need to know **what field each magnet type makes**, **what it does to the beam**, and **what current and aperture it takes to build it**.

## The main family

| Element | Field near axis | Job |
|---|---|---|
| Dipole | $B_y = B_0$ (uniform) | bend the reference orbit |
| Quadrupole | $B_y = Gx,\; B_x = Gy$ | focus in one plane, defocus in the other |
| Sextupole | $B_y = \tfrac12 G'(x^2 - y^2)$ | correct chromaticity |
| Octupole and higher | $\propto r^{3}, r^{4},\dots$ | correction, Landau damping |
| Solenoid | $B_s$ along the beam | round focusing (low energy) |
| Kicker / septum | pulsed or thin-wall dipoles | injection, extraction |
| RF cavity | longitudinal $E_s$ | acceleration |

## Multipole expansion

In the beam pipe there are no currents, so $\nabla\times\vec B = 0$ and $\nabla\cdot\vec B = 0$. For a 2D transverse field, $B_y + iB_x$ is then an **analytic function** of $x + iy$ (Cauchy–Riemann), and can be expanded as a power series:

$$
B_y + iB_x = B_{\text{ref}} \sum_{n=1}^{\infty} \left(b_n + i a_n\right)\left(\frac{x+iy}{r_0}\right)^{n-1}
$$

- $b_n$: **normal** coefficients; $a_n$: **skew** coefficients (the same magnet rotated by $\pi/2n$).
- $n = 1$ dipole, $n = 2$ quadrupole, $n = 3$ sextupole, ... (European convention; in the US $n' = n-1$).
- $r_0$ is a reference radius (about 2/3 of the aperture). Field quality is quoted in **units** of $10^{-4}$ of the main field at $r_0$.

Skew components couple the horizontal and vertical motion; that is why they matter even when small.

**Allowed harmonics.** The symmetry of an ideal magnet only permits certain errors: a dipole only $b_1, b_3, b_5,\dots$; a quadrupole only $b_2, b_6, b_{10},\dots$; a sextupole only $b_3, b_9, b_{15},\dots$. Anything else comes from construction errors.

## What a quadrupole does

**From field to kick.** Inside a quadrupole $B_y = Gx$, $B_x = Gy$. A particle moving along $s$ with speed $v$ feels $F_x = -qvB_y = -qvGx$ and $F_y = +qvB_x = qvGy$. With $s = vt$ and $p = \gamma m_0 v$ constant,

$$
x'' = \frac{F_x}{pv} = -\frac{qG}{p}x = -k\,x, \qquad y'' = +k\,y, \qquad k = \frac{G}{B\rho}
$$

So the quadrupole is a harmonic restoring force in $x$ and an anti-restoring one in $y$: Hill's equation with $K = \pm k$. For a short magnet ($\sqrt{|k|}L \ll 1$) the position barely changes inside, and integrating once gives the angle kick

$$
\Delta x' = -kL\,x \equiv -\frac{x}{f}
$$

proportional to the offset: a thin lens with focal length $f = 1/(kL)$.

A quadrupole with gradient $G = \partial B_y/\partial x$ gives a kick proportional to the offset: a lens. Its **normalised strength** is

$$
k = \frac{G}{B\rho}\;[\mathrm m^{-2}], \qquad
k\,[\mathrm m^{-2}] \approx 0.2998\,\frac{G\,[\mathrm{T/m}]}{p\,[\mathrm{GeV}/c]}
$$

and for a short quadrupole of length $L$ the focal length is $1/f = kL$.

Maxwell forbids focusing in both planes with one element: a quadrupole that focuses in $x$ defocuses in $y$. The way out is **alternating-gradient (strong) focusing** (Christofilos 1950; Courant, Livingston, Snyder 1952): alternate focusing and defocusing lenses. Two thin lenses $f_1$, $f_2$ at distance $d$ give

$$
\frac{1}{f} = \frac{1}{f_1} + \frac{1}{f_2} - \frac{d}{f_1 f_2}
\qquad\xrightarrow{f_1 = -f_2 = f_0}\qquad
\frac1f = \frac{d}{f_0^2} > 0
$$

so the pair focuses in **both** planes.

> **Worked example (lecture I).** LHC at 7 TeV, quadrupoles with $G = 220$ T/m: $k = 220/23\,350 = 9.4\times10^{-3}$ m⁻². The "weak focusing" from the dipole curvature, $1/\rho^2 = 1.3\times10^{-7}$ m⁻², is five orders of magnitude smaller, so in large rings it can be ignored.

## Building the field

With iron poles ($\mu_r \gg 1$), the pole surfaces are equipotentials of the scalar potential, so the **pole shape defines the multipole**: flat parallel poles for a dipole, hyperbolae $xy = R^2/2$ for a quadrupole.

![Field lines and ideal pole shapes of a dipole, quadrupole and sextupole](assets/img/theory/multipoles.svg)

*The field of a pure $2n$-pole is $B_y + iB_x \propto (x+iy)^{n-1}$. Its magnitude grows as $r^{n-1}$: constant in a dipole, linear in a quadrupole, quadratic in a sextupole. Iron poles shaped along the equipotentials (red) produce exactly that field: flat poles for the dipole, hyperbolae $2xy = R^2$ for the quadrupole.*

Ampère's law around the magnet gives the excitation current:

$$
\text{dipole:}\quad NI = \frac{B_0\, h}{\mu_0}
\qquad\qquad
\text{quadrupole (per pole):}\quad NI = \frac{G\,R^2}{2\mu_0}
$$

with $h$ the gap height and $R$ the aperture radius. Consequences a designer feels immediately:

- the current, and the power ($\propto I^2$), grow with the **square of the quadrupole aperture**, so you want the beam small;
- iron saturates near **2 T**, which limits warm dipoles and the pole-tip field $GR$ of warm quadrupoles;
- finite pole width, saturated corners and the magnet ends add unwanted harmonics: shims and chamfers fix them, sized with field codes (e.g. Opera);
- ramped magnets need laminated yokes to limit eddy currents.

## Practical numbers

| | Warm (iron) | Superconducting |
|---|---|---|
| Dipole field | up to ~1.8 T | 4–8 T (LHC 8.3 T), R&D 11–16 T |
| Quad gradient | ~10–30 T/m (aperture-dependent) | ~200+ T/m |
| Typical use | linacs, transfer lines, small rings | high-energy rings |
