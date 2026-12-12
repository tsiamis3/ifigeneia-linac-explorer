"""Builds the transfer-line / linac notebooks 01–05 of the Xsuite playground."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from nblib import md, code, solution, header, setup_cell, write

OUT = os.path.join(os.path.dirname(__file__), "..", "notebooks")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- 01
name = "01_fodo_transfer_line"
write(f"{OUT}/{name}.ipynb", [
    header(name, "01 · First steps: a FODO transport line",
           ["build elements and a line in Xsuite", "compute periodic (matched) Twiss parameters",
            "compare with the thin-lens FODO formulas", "turn Twiss parameters into beam sizes"],
           [("Transverse optics: the FODO cell", "theory.html?s=transverse#the-fodo-cell"),
            ("Periodic lattices and stability", "theory.html?s=transverse#periodic-lattices-and-stability"),
            ("Beamline Lab, FODO preset", "lab.html?preset=fodo")]),
    setup_cell(),
    md("""
## 1. The reference particle

Everything in Xsuite is normalised to a **reference particle**. Here: 20 MeV protons, the end of a compact linac like IFIGENEIA.
Magnet strengths are given as normalised gradients $k_1 = G/B\\rho$ [m⁻²], so we also compute $B\\rho = p/q$.
"""),
    code("""
env = xt.Environment()
env.particle_ref = xt.Particles(kinetic_energy0=20e6, mass0=xt.PROTON_MASS_EV)

ref = env.particle_ref
beta0, gamma0, p0c = ref.beta0[0], ref.gamma0[0], ref.p0c[0]
Brho = p0c / 299792458.0          # [T m] for charge +1
print(f'beta = {beta0:.4f}, gamma = {gamma0:.5f}, p = {p0c/1e6:.1f} MeV/c, Brho = {Brho:.4f} T m')
"""),
    md("""
## 2. One FODO cell

Half focusing quad, drift, defocusing quad, drift, half focusing quad. Strengths and lengths are **variables** of the environment,
so we can change them later and every element follows.
"""),
    code("""
env['kq'] = 8.0      # normalised gradient [1/m^2]
env['lq'] = 0.10     # quadrupole length [m]
env['ld'] = 0.50     # drift between quadrupoles [m]

env.new('qf_half', 'Quadrupole', length='lq/2', k1='kq')
env.new('qd', 'Quadrupole', length='lq', k1='-kq')

def make_cell():
    # positions are evaluated when the line is built: rebuild the cell after changing lq or ld
    lq, ld = env['lq'], env['ld']
    return env.new_line(components=[
        env.place('qf_half', at=lq/4),
        env.place('qd', at=lq/2 + ld + lq/2),
        env.place('qf_half', at=3*lq/2 + 2*ld + lq/4),
    ])

cell = make_cell()
cell.get_table()
"""),
    md("""
## 3. Periodic Twiss

`twiss4d()` on a closed cell finds the **periodic** solution: the ellipse that repeats itself after one cell.
"""),
    code("""
tw = cell.twiss4d()
mu_x = tw.mux[-1] * 360       # phase advance per cell [deg]
print(f'phase advance per cell: mu_x = {mu_x:.2f} deg, mu_y = {tw.muy[-1]*360:.2f} deg')
print(f'beta_x at QF centre = {tw.betx[0]:.3f} m, beta_y = {tw.bety[0]:.3f} m')

# thin-lens FODO formulas (theory chapter)
f = 1 / (env['kq'] * env['lq'])          # focal length of the full quadrupole
L = env['lq'] + env['ld']                # distance between quadrupole centres
mu = 2 * np.arcsin(L / (2 * f))
beta_plus = 2 * L * (1 + np.sin(mu/2)) / np.sin(mu)
print(f'thin lens: mu = {np.degrees(mu):.2f} deg, beta+ = {beta_plus:.3f} m')
"""),
    md("The small difference is the thick-lens effect. Now plot four cells starting from the matched values:"),
    code("""
line = env.new_line(components=[cell] * 4)
tw4 = line.twiss(betx=tw.betx[0], alfx=tw.alfx[0], bety=tw.bety[0], alfy=tw.alfy[0])
plt.plot(tw4.s, tw4.betx, label=r'$\\beta_x$')
plt.plot(tw4.s, tw4.bety, label=r'$\\beta_y$')
plt.xlabel('s [m]'); plt.ylabel(r'$\\beta$ [m]'); plt.legend(); plt.show()
"""),
    md("""
## 4. From Twiss to beam size

$\\sigma = \\sqrt{\\varepsilon\\beta}$ with the **geometric** emittance $\\varepsilon = \\varepsilon_n/(\\beta_r\\gamma_r)$.
"""),
    code("""
eps_n = 0.2e-6                       # normalised rms emittance [m rad]
eps = eps_n / (beta0 * gamma0)
sig_x = np.sqrt(eps * tw4.betx) * 1e3
sig_y = np.sqrt(eps * tw4.bety) * 1e3
print(f'geometric emittance = {eps*1e6:.3f} mm mrad; max sigma_x = {sig_x.max():.3f} mm, max sigma_y = {sig_y.max():.3f} mm')
plt.plot(tw4.s, 3*sig_x, label='3σ x'); plt.plot(tw4.s, 3*sig_y, label='3σ y')
plt.xlabel('s [m]'); plt.ylabel('[mm]'); plt.legend(); plt.show()
"""),
    md("""
## ✏️ Exercises

1. Increase `kq` step by step. At which value does `cell.twiss4d()` fail? Compare with the stability condition $f > L/2$.
2. Double both `ld` and `lq` and halve `kq` (same $f/L$). How do $\\mu$ and $\\beta^+$ change? (Theory: optics depends only on $f/L$, $\\beta \\propto L$.)
3. Start the 4-cell line with $\\beta_x$ 50% larger than matched. Plot $\\beta_x(s)$ (beta-beating) and compute the mismatch factor
   $B_{mag} = \\tfrac12(\\beta_0\\gamma_m - 2\\alpha_0\\alpha_m + \\gamma_0\\beta_m)$.
"""),
    solution("""
# 1. stability limit
for k in [8, 12, 16, 20, 24, 28, 32, 36]:
    env['kq'] = k
    try:
        t = cell.twiss4d(); print(f'kq = {k:5.1f}: mu = {t.mux[-1]*360:6.1f} deg')
    except Exception:
        print(f'kq = {k:5.1f}: no periodic solution (unstable)')
L = env['lq'] + env['ld']
print('thin-lens limit f = L/2  ->  kq =', 2 / (L * env['lq']))
env['kq'] = 8.0
"""),
    solution("""
# 2. scaling: f/L constant
t1 = cell.twiss4d()
env['ld'], env['lq'], env['kq'] = 1.0, 0.2, 2.0      # all lengths x2; kq/4 so that f = 1/(kq*lq) doubles too
t2 = make_cell().twiss4d()
print(f'mu: {t1.mux[-1]*360:.2f} -> {t2.mux[-1]*360:.2f} deg;  beta+: {t1.betx[0]:.3f} -> {t2.betx[0]:.3f} m (ratio {t2.betx[0]/t1.betx[0]:.2f})')
env['ld'], env['lq'], env['kq'] = 0.5, 0.1, 8.0
"""),
    solution("""
# 3. mismatch and beta-beating
tw = cell.twiss4d()
b0, a0 = 1.5 * tw.betx[0], tw.alfx[0]
twm = line.twiss(betx=b0, alfx=a0, bety=tw.bety[0], alfy=tw.alfy[0])
plt.plot(tw4.s, tw4.betx, label='matched'); plt.plot(twm.s, twm.betx, label='mismatched')
plt.xlabel('s [m]'); plt.ylabel(r'$\\beta_x$ [m]'); plt.legend(); plt.show()
bm, am = tw.betx[0], tw.alfx[0]
g0, gm = (1 + a0**2) / b0, (1 + am**2) / bm
print('B_mag =', 0.5 * (b0*gm - 2*a0*am + g0*bm), ' -> emittance growth after filamentation')
"""),
])

# ---------------------------------------------------------------- 02
name = "02_matching"
write(f"{OUT}/{name}.ipynb", [
    header(name, "02 · Matching: a final focus and an MEBT",
           ["use the Xsuite optimizer (`line.match`)", "focus a beam to a double waist with a triplet",
            "match an RFQ-like beam into a DTL-like lattice with four quadrupoles", "quantify sensitivity and mismatch"],
           [("Matching", "theory.html?s=transverse#matching"),
            ("Beam waist", "theory.html?s=transverse#beam-waist"),
            ("IFIGENEIA note: MEBT", "notes.html?s=mebt")]),
    setup_cell(),
    md("""
## 1. Triplet to a double waist

A diverging 10 MeV proton beam ($\\beta = 3$ m, $\\alpha = -0.5$ in both planes) must be focused to a waist ($\\alpha_x = \\alpha_y = 0$)
on a target 1 m after a symmetric triplet. Two knobs (outer and inner gradients) for two targets.
"""),
    code("""
env = xt.Environment()
env.particle_ref = xt.Particles(kinetic_energy0=10e6, mass0=xt.PROTON_MASS_EV)
env['k_out'] = 4.0      # starting guess
env['k_in'] = -4.0
env.new('q1', 'Quadrupole', length=0.1, k1='k_out')
env.new('q2', 'Quadrupole', length=0.2, k1='k_in')
env.new('q3', 'Quadrupole', length=0.1, k1='k_out')
ff = env.new_line(components=[
    env.place('q1', at=0.55), env.place('q2', at=0.80), env.place('q3', at=1.05),
    env.new('target', 'Marker', at=2.10)])
init = dict(betx=3.0, alfx=-0.5, bety=3.0, alfy=-0.5)

opt = ff.match(vary=xt.VaryList(['k_out', 'k_in'], step=1e-3),
               targets=xt.TargetSet(alfx=0, alfy=0, at='target'), **init)
opt.target_status()
print('k_out =', env['k_out'], ' k_in =', env['k_in'])
"""),
    code("""
tw = ff.twiss(**init)
print(f"at the target: beta_x* = {tw['betx','target']:.3f} m, beta_y* = {tw['bety','target']:.3f} m")
plt.plot(tw.s, tw.betx, label=r'$\\beta_x$'); plt.plot(tw.s, tw.bety, label=r'$\\beta_y$')
plt.xlabel('s [m]'); plt.ylabel(r'$\\beta$ [m]'); plt.legend(); plt.show()
"""),
    md("""
The optimizer converges to *one* solution; others exist (try different starting values).

## 2. MEBT: matching an RFQ beam into a DTL

The DTL is periodic, so its entrance has matched Twiss parameters. We compute them from one DTL-like focusing period at 5 MeV,
then use **four** quadrupoles to transform the RFQ output ($\\alpha_x \\approx -\\alpha_y$) into them.
"""),
    code("""
env2 = xt.Environment()
env2.particle_ref = xt.Particles(kinetic_energy0=5e6, mass0=xt.PROTON_MASS_EV)

# one DTL-like focusing period: PMQ, gap region, PMQ (-), gap region
env2['k_dtl'] = 90.0
env2.new('pmq_f', 'Quadrupole', length=0.025, k1='k_dtl')
env2.new('pmq_d', 'Quadrupole', length=0.05, k1='-k_dtl')
period = env2.new_line(components=[
    env2.place('pmq_f', at=0.0125), env2.place('pmq_d', at=0.17), env2.place('pmq_f', at=0.3275)])
tp = period.twiss4d()
target = dict(betx=tp.betx[0], alfx=tp.alfx[0], bety=tp.bety[0], alfy=tp.alfy[0])
print('DTL matched Twiss:', {k: round(v, 4) for k, v in target.items()}, f' (mu = {tp.mux[-1]*360:.1f} deg/period)')
"""),
    code("""
rfq_out = dict(betx=0.15, alfx=1.2, bety=0.15, alfy=-1.2)     # converging in x, diverging in y
for i, k0 in enumerate([80, -40, 40, -80]):                   # starting guess
    env2[f'kq{i}'] = k0
    env2.new(f'q{i}', 'Quadrupole', length=0.05, k1=f'kq{i}')
mebt = env2.new_line(components=[
    env2.place('q0', at=0.08), env2.place('q1', at=0.20), env2.place('q2', at=0.45), env2.place('q3', at=0.57),
    env2.new('dtl_entrance', 'Marker', at=0.70)])
opt = mebt.match(vary=xt.VaryList([f'kq{i}' for i in range(4)], step=1e-3, limits=(-300, 300)),
                 targets=xt.TargetSet(**target, at='dtl_entrance'), **rfq_out)
opt.target_status()
Brho = env2.particle_ref.p0c[0] / 299792458.0
for i in range(4):
    print(f'q{i}: k1 = {env2[f"kq{i}"]:8.2f} 1/m^2  ->  G = {env2[f"kq{i}"]*Brho:7.1f} T/m')
"""),
    code("""
tw = mebt.twiss(**rfq_out)
plt.plot(tw.s, tw.betx, label=r'$\\beta_x$'); plt.plot(tw.s, tw.bety, label=r'$\\beta_y$')
plt.xlabel('s [m]'); plt.ylabel(r'$\\beta$ [m]'); plt.legend(); plt.title('MEBT optics'); plt.show()
"""),
    md("""
## ✏️ Exercises

1. Write a function `bmag(b0, a0, bm, am)` for the mismatch factor. Change `kq1` by +1 % and compute $B_{mag}$ in both planes at the DTL entrance.
   Which quadrupole is the most sensitive?
2. The RFQ output is not known exactly. Change `rfq_out['alfx']` by ±10 % (without re-matching) and compute the mismatch.
3. Add a limit on the maximum $\\beta$ along the MEBT (e.g. $\\beta < 0.8$ m) with `xt.TargetInequality` or by checking several solutions.
"""),
    solution("""
def bmag(b0, a0, bm, am):
    g0, gm = (1 + a0**2) / b0, (1 + am**2) / bm
    return 0.5 * (b0*gm - 2*a0*am + g0*bm)

k_matched = [env2[f'kq{i}'] for i in range(4)]
for i in range(4):
    env2[f'kq{i}'] = k_matched[i] * 1.01
    t = mebt.twiss(**rfq_out)
    print(f"q{i} +1%:  Bmag_x = {bmag(t['betx','dtl_entrance'], t['alfx','dtl_entrance'], target['betx'], target['alfx']):.4f}, "
          f"Bmag_y = {bmag(t['bety','dtl_entrance'], t['alfy','dtl_entrance'], target['bety'], target['alfy']):.4f}")
    env2[f'kq{i}'] = k_matched[i]
"""),
    solution("""
for f in [0.9, 1.1]:
    init = dict(rfq_out, alfx=rfq_out['alfx'] * f)
    t = mebt.twiss(**init)
    print(f"alfx x{f}: Bmag_x = {bmag(t['betx','dtl_entrance'], t['alfx','dtl_entrance'], target['betx'], target['alfx']):.4f}")
"""),
    solution("""
# Several solutions exist: scan starting guesses and keep the one with the smallest maximum beta
import itertools
best = None
for guess in itertools.product([40, 80, 120], [-40, -80, -120], [40, 80, 120], [-40, -80, -120]):
    for i in range(4): env2[f'kq{i}'] = guess[i]
    try:
        mebt.match(vary=xt.VaryList([f'kq{i}' for i in range(4)], step=1e-3, limits=(-300, 300)),
                   targets=xt.TargetSet(**target, at='dtl_entrance'), verbose=False, **rfq_out)
    except RuntimeError:
        continue
    t = mebt.twiss(**rfq_out); bmax = max(t.betx.max(), t.bety.max())
    if best is None or bmax < best[0]:
        best = (bmax, [env2[f'kq{i}'] for i in range(4)])
print(f'best solution: max beta = {best[0]:.3f} m, k1 =', np.round(best[1], 1))
print('a solution with max beta < 0.8 m exists' if best[0] < 0.8 else 'no solution below 0.8 m with this layout: move the quads')
for i in range(4): env2[f'kq{i}'] = best[1][i]
"""),
])

# ---------------------------------------------------------------- 03
name = "03_hebt_achromat"
write(f"{OUT}/{name}.ipynb", [
    header(name, "03 · HEBT: switching dipoles, dispersion and an achromat",
           ["compute dispersion created by bends", "design an achromat (D = D' = 0 at the exit)",
            "see the effect of momentum spread on the spot by tracking particles", "relate bending angle, field and rigidity"],
           [("Dispersion", "theory.html?s=transverse#dispersion"),
            ("IFIGENEIA note: HEBT & target", "notes.html?s=hebt-target"),
            ("Beamline Lab, achromat preset", "lab.html?preset=achromat")]),
    setup_cell(),
    md("""
## 1. Two bends and a quadrupole

20 MeV protons are deflected by 2 × 22.5° toward a second target station. With one focusing quadrupole between the bends,
chosen so that $D' = 0$ in the middle, the symmetric line is an **achromat**.
"""),
    code("""
env = xt.Environment()
env.particle_ref = xt.Particles(kinetic_energy0=20e6, mass0=xt.PROTON_MASS_EV)
Brho = env.particle_ref.p0c[0] / 299792458.0

env['ang'] = np.radians(22.5); env['lb'] = 0.6; env['kq'] = 3.0
env.new('bend', 'Bend', length='lb', angle='ang', k0_from_h=True)
env.new('qf', 'Quadrupole', length=0.1, k1='kq')
hebt = env.new_line(components=[
    env.place('bend', at=0.3), env.place('qf', at=1.05), env.place('bend', at=1.8),
    env.new('target', 'Marker', at=2.6)])

init = dict(betx=3.0, alfx=0, bety=3.0, alfy=0, dx=0, dpx=0)
print(f"dipole field B = Brho * angle / L = {Brho*env['ang']/env['lb']:.3f} T")
tw = hebt.twiss(**init)
print(f"before matching: D = {tw['dx','target']:.4f} m, D' = {tw['dpx','target']:.4f}")
"""),
    code("""
opt = hebt.match(vary=xt.Vary('kq', step=1e-4), targets=xt.TargetSet(dx=0, at='target'), **init)
tw = hebt.twiss(**init)
print(f"kq = {env['kq']:.4f} 1/m^2 (G = {env['kq']*Brho:.2f} T/m)")
print(f"after matching: D = {tw['dx','target']:.2e} m, D' = {tw['dpx','target']:.2e}")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.4))
ax[0].plot(tw.s, tw.dx); ax[0].set_ylabel('D [m]'); ax[0].set_xlabel('s [m]')
ax[1].plot(tw.s, tw.betx, label='x'); ax[1].plot(tw.s, tw.bety, label='y'); ax[1].set_ylabel(r'$\\beta$ [m]'); ax[1].set_xlabel('s [m]'); ax[1].legend()
plt.show()
"""),
    md("""
## 2. Particles with a momentum spread

Generate a Gaussian beam with $\\varepsilon_n = 0.2$ mm·mrad and $\\sigma_\\delta = 0.5\\%$, track it to the target, and compare
the matched achromat with a detuned quadrupole.
"""),
    code("""
def gaussian_beam(line, n, eps_n, beta, alpha, sigma_delta, seed=0):
    rng = np.random.default_rng(seed)
    ref = line.particle_ref
    eps = eps_n / (ref.beta0[0] * ref.gamma0[0])
    u1, u2, u3, u4 = rng.normal(size=(4, n))
    x = np.sqrt(eps*beta) * u1;  px = -np.sqrt(eps/beta) * (alpha*u1 + u2)
    y = np.sqrt(eps*beta) * u3;  py = -np.sqrt(eps/beta) * (alpha*u3 + u4)
    delta = sigma_delta * rng.normal(size=n)
    return line.build_particles(x=x, px=px, y=y, py=py, delta=delta, zeta=0*x)

def spot(kq):
    env['kq'] = kq
    p = gaussian_beam(hebt, 5000, 0.2e-6, 3.0, 0.0, 5e-3)
    hebt.track(p)
    return p.x*1e3, p.y*1e3

k_ach = env['kq']
fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True)
for a, k, t in zip(ax, [k_ach, 0.8*k_ach], ['achromat', 'quad -20 %']):
    x, y = spot(k)
    a.plot(x, y, ',', alpha=.5); a.set_title(f'{t}: σx = {x.std():.2f} mm'); a.set_xlabel('x [mm]')
ax[0].set_ylabel('y [mm]'); plt.show()
env['kq'] = k_ach
"""),
    md("""
## ✏️ Exercises

1. Compute $\\sigma_x$ at the target from Twiss, $\\sqrt{\\varepsilon\\beta + D^2\\sigma_\\delta^2}$, for the detuned case and compare with the tracking.
2. What is the largest $D$ along the line? Where would a momentum slit (energy selection) be most effective?
3. Halve the bending angle. How must `kq` change to keep the achromat?
"""),
    solution("""
env['kq'] = 0.8 * k_ach
t = hebt.twiss(**init)
eps = 0.2e-6 / (env.particle_ref.beta0[0] * env.particle_ref.gamma0[0])
sig = np.sqrt(eps * t['betx','target'] + (t['dx','target'] * 5e-3)**2)
x, _ = spot(0.8 * k_ach)
print(f'Twiss: {sig*1e3:.3f} mm,  tracking: {x.std():.3f} mm')
env['kq'] = k_ach
"""),
    solution("""
t = hebt.twiss(**init)
i = np.argmax(np.abs(t.dx))
print(f'max |D| = {abs(t.dx[i]):.3f} m at s = {t.s[i]:.2f} m ({t.name[i]}): a slit there separates momenta best')
"""),
    solution("""
env['ang'] = np.radians(11.25)
hebt.match(vary=xt.Vary('kq', step=1e-4), targets=xt.TargetSet(dx=0, at='target'), **init)
print('new kq =', env['kq'], ' (was', k_ach, ')')
env['ang'] = np.radians(22.5); env['kq'] = k_ach
"""),
])

# ---------------------------------------------------------------- 04
name = "04_quad_scan"
write(f"{OUT}/{name}.ipynb", [
    header(name, "04 · A virtual quadrupole scan: measuring the emittance",
           ["simulate a measurement with tracked particles and noise", "fit the parabola σ²(k) and invert it",
            "reconstruct ε, β, α without trusting the upstream model", "see how the scan range and noise limit the result"],
           [("Instrumentation: from profile to emittance", "theory.html?s=instrumentation#from-profile-to-emittance"),
            ("Glossary: quadrupole scan", "glossary.html#quad-scan"),
            ("IFIGENEIA note: diagnostics", "notes.html?s=diagnostics-vacuum")]),
    setup_cell(),
    md("""
## 1. The setup

A 5 MeV proton beam with **unknown** Twiss parameters goes through one quadrupole and a 3 m drift to a screen.
We pretend we do not know the beam, scan the quadrupole and look only at the rms size on the screen.
"""),
    code("""
env = xt.Environment()
env.particle_ref = xt.Particles(kinetic_energy0=5e6, mass0=xt.PROTON_MASS_EV)
env['kq'] = 0.0
env.new('qscan', 'Quadrupole', length=0.05, k1='kq')
line = env.new_line(components=[env.place('qscan', at=0.025), env.new('screen', 'Marker', at=3.05)])

# the 'true' beam (hidden from the analysis)
true = dict(eps=2e-6, beta=8.0, alpha=-1.5)
rng = np.random.default_rng(7)
N = 20000
u1, u2 = rng.normal(size=(2, N))
x0 = np.sqrt(true['eps']*true['beta']) * u1
px0 = -np.sqrt(true['eps']/true['beta']) * (true['alpha']*u1 + u2)
"""),
    code("""
kL = np.linspace(-0.2, 1.2, 15)                  # integrated strength k*L [1/m]
sig2 = []
for q in kL:
    env['kq'] = q / 0.05
    p = line.build_particles(x=x0, px=px0, y=0*x0, py=0*x0, zeta=0*x0, delta=0*x0)
    line.track(p)
    sig2.append(np.var(p.x))
sig2 = np.array(sig2) * (1 + 0.03 * rng.normal(size=kL.size))   # 3 % measurement noise
plt.plot(kL, sig2*1e6, 'o'); plt.xlabel('kL [1/m]'); plt.ylabel(r'$\\sigma^2$ [mm$^2$]'); plt.show()
"""),
    md("""
## 2. Fit and inversion

With a thin lens $q = kL$ and drift $L_d$: $\\sigma^2(q) = L_d^2\\Sigma_{11}q^2 - 2L_d(\\Sigma_{11} + L_d\\Sigma_{12})q + (\\Sigma_{11} + 2L_d\\Sigma_{12} + L_d^2\\Sigma_{22})$.
"""),
    code("""
Ld = 3.0 + 0.025          # from the quad centre to the screen
c2, c1, c0 = np.polyfit(kL, sig2, 2)
S11 = c2 / Ld**2
S12 = (-c1 - 2*Ld*S11) / (2*Ld**2)
S22 = (c0 - S11 - 2*Ld*S12) / Ld**2
eps = np.sqrt(S11*S22 - S12**2)
print(f'fitted:  eps = {eps*1e6:.3f} mm mrad, beta = {S11/eps:.2f} m, alpha = {-S12/eps:.2f}')
print(f"true:    eps = {true['eps']*1e6:.3f} mm mrad, beta = {true['beta']:.2f} m, alpha = {true['alpha']:.2f}")
qq = np.linspace(kL.min(), kL.max(), 200)
plt.plot(kL, sig2*1e6, 'o', label='measured'); plt.plot(qq, np.polyval([c2, c1, c0], qq)*1e6, label='fit')
plt.xlabel('kL [1/m]'); plt.ylabel(r'$\\sigma^2$ [mm$^2$]'); plt.legend(); plt.show()
"""),
    md("""
## ✏️ Exercises

1. Repeat the analysis 200 times with different noise (Monte Carlo) and give the spread of the fitted emittance for 3 % and 10 % noise.
2. Scan only $kL \\in [0.6, 1.2]$ (the minimum is not inside). What happens to the precision?
3. The thin-lens formula ignores the quadrupole length. Redo the fit using the exact transfer matrices from `line.twiss` (hint: `tw.get_R_matrix`) or simply compare to a longer quadrupole.
"""),
    solution("""
def analyse(kL, sig2):
    c2, c1, c0 = np.polyfit(kL, sig2, 2)
    S11 = c2/Ld**2; S12 = (-c1 - 2*Ld*S11)/(2*Ld**2); S22 = (c0 - S11 - 2*Ld*S12)/Ld**2
    return np.sqrt(max(S11*S22 - S12**2, 0))

clean = sig2 / (1 + 0.0)   # reuse the scan shape; regenerate noise below
clean = []
for q in kL:
    env['kq'] = q/0.05; p = line.build_particles(x=x0, px=px0, y=0*x0, py=0*x0, zeta=0*x0, delta=0*x0); line.track(p); clean.append(np.var(p.x))
clean = np.array(clean)
for noise in [0.03, 0.10]:
    e = [analyse(kL, clean*(1 + noise*rng.normal(size=kL.size))) for _ in range(200)]
    print(f'noise {noise*100:.0f} %: eps = {np.mean(e)*1e6:.3f} ± {np.std(e)*1e6:.3f} mm mrad')
"""),
    solution("""
sel = kL >= 0.6
e = [analyse(kL[sel], clean[sel]*(1 + 0.03*rng.normal(size=sel.sum()))) for _ in range(200)]
print(f'scan without the minimum: eps = {np.mean(e)*1e6:.3f} ± {np.std(e)*1e6:.3f} mm mrad  (much worse)')
"""),
    solution("""
# exact treatment: sigma^2 = (R Sigma0 R^T)_11 with R the 2x2 transfer matrix for each setting -> linear least squares in S11, S12, S22
A = []
for q in kL:
    env['kq'] = q/0.05
    R = line.twiss(betx=1, bety=1).get_R_matrix(start=line.element_names[0], end='screen')
    r11, r12 = R[0, 0], R[0, 1]
    A.append([r11**2, 2*r11*r12, r12**2])
S11, S12, S22 = np.linalg.lstsq(np.array(A), sig2, rcond=None)[0]
eps = np.sqrt(S11*S22 - S12**2)
print(f'exact matrices: eps = {eps*1e6:.3f} mm mrad, beta = {S11/eps:.2f} m, alpha = {-S12/eps:.2f}')
"""),
])

# ---------------------------------------------------------------- 05
name = "05_acceleration_dtl"
write(f"{OUT}/{name}.ipynb", [
    header(name, "05 · Acceleration in a DTL-like line: adiabatic damping",
           ["model RF gaps with `Cavity` + `ReferenceEnergyIncrease`", "track a beam from 5 to ~12 MeV",
            "show that the normalised emittance is conserved while the geometric one shrinks",
            "see how fixed gradients focus less as the energy grows"],
           [("Normalised emittance and adiabatic damping", "theory.html?s=transverse#normalised-emittance-and-adiabatic-damping"),
            ("Energy gain in an RF gap", "theory.html?s=longitudinal#energy-gain-in-an-rf-gap"),
            ("IFIGENEIA note: quasi-Alvarez DTL", "notes.html?s=dtl"),
            ("Beamline Lab, same line", "lab.html?preset=qadtl")]),
    setup_cell(),
    md("""
## 1. The line

The same toy quasi-Alvarez section as the Lab preset: one PMQ (±68.8 T/m) every three gaps, 0.149 MeV per gap ($\\phi_s = -25°$),
from 5 MeV. In Xsuite a gap is a `Cavity` followed by a `ReferenceEnergyIncrease`, which moves the reference particle to the new energy.

Quadrupole strengths in Xsuite are normalised ($k_1 = G/B\\rho$). To keep the **gradient** fixed, we compute $k_1$ from the local $B\\rho$.
"""),
    code("""
m = xt.PROTON_MASS_EV; c = 299792458.0
def p0c_of(T):                       # T, p0c in eV
    return np.sqrt((T + m)**2 - m**2)

T0, dW, G = 5e6, 0.149e6, 68.8
phase = np.radians(90 - 25)          # Xsuite: energy gain = V sin(phase)  ->  phi_s = -25 deg from crest
n_periods = 8

elements, T = [], T0
for i in range(n_periods):
    for sign in (+1, -1):
        elements += [xt.Quadrupole(length=0.03, k1=sign * G / (p0c_of(T)/c)), xt.Drift(length=0.0275)]
        for g in range(3):
            elements += [xt.Cavity(voltage=dW/np.sin(phase), frequency=750e6, phase=phase),
                         xt.ReferenceEnergyIncrease(Delta_p0c=p0c_of(T + dW) - p0c_of(T)),
                         xt.Drift(length=0.041 if g < 2 else 0.0275)]
            T += dW
line = xt.Line(elements=elements)
line.particle_ref = xt.Particles(kinetic_energy0=T0, mass0=m)
print(f'length = {line.get_length():.3f} m, final energy = {T/1e6:.3f} MeV')
"""),
    md("## 2. Matched beam and tracking element by element"),
    code("""
init = dict(betx=0.5433, alfx=-1.7354, bety=0.2064, alfy=0.7238)    # matched to the first period at 5 MeV
eps_n = 0.25e-6
bg0 = line.particle_ref.beta0[0] * line.particle_ref.gamma0[0]
eps0 = eps_n / bg0
rng = np.random.default_rng(0); N = 4000
u = rng.normal(size=(4, N))
x  = np.sqrt(eps0*init['betx']) * u[0]; px = -np.sqrt(eps0/init['betx']) * (init['alfx']*u[0] + u[1])
y  = np.sqrt(eps0*init['bety']) * u[2]; py = -np.sqrt(eps0/init['bety']) * (init['alfy']*u[2] + u[3])
p = line.build_particles(x=x, px=px, y=y, py=py, zeta=0*x, delta=0*x)
line.track(p, turn_by_turn_monitor='ONE_TURN_EBE')
mon = line.record_last_track
"""),
    code("""
def rms_emit(X, P):
    X = X - X.mean(0); P = P - P.mean(0)
    return np.sqrt(np.mean(X*X, 0) * np.mean(P*P, 0) - np.mean(X*P, 0)**2)

s = mon.s[0]
p0c = mon.p0c[0]
bg = p0c / m
eps_x = rms_emit(mon.x, mon.px)
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
ax[0].plot(s, eps_x*1e6, label='geometric'); ax[0].plot(s, eps_x*bg*1e6, label='normalised')
ax[0].set_xlabel('s [m]'); ax[0].set_ylabel('[mm mrad]'); ax[0].legend()
ax[1].plot(s, (np.sqrt(p0c**2 + m**2) - m)/1e6); ax[1].set_xlabel('s [m]'); ax[1].set_ylabel('T [MeV]')
plt.show()
print(f'geometric: {eps_x[0]*1e6:.4f} -> {eps_x[-1]*1e6:.4f} mm mrad (ratio {eps_x[-1]/eps_x[0]:.4f}); p0/p1 = {bg[0]/bg[-1]:.4f}')
print(f'normalised: {eps_x[0]*bg[0]*1e6:.5f} -> {eps_x[-1]*bg[-1]*1e6:.5f} mm mrad')
"""),
    md("## 3. Twiss through the accelerating line"),
    code("""
tw = line.twiss(**init)
plt.plot(tw.s, tw.betx, label=r'$\\beta_x$'); plt.plot(tw.s, tw.bety, label=r'$\\beta_y$')
plt.xlabel('s [m]'); plt.ylabel(r'$\\beta$ [m]'); plt.legend(); plt.show()
"""),
    md("""
## ✏️ Exercises

1. Compute the phase advance per focusing period at the start and at the end (from `tw.mux`). Why does it fall?
2. Scale every quadrupole so that $k_1$ (not $G$) stays constant. What happens to the phase advance now?
3. Compare the final $\\beta_x$ with the Beamline Lab preset *IFIGENEIA-like quasi-Alvarez DTL* (same line). They should agree closely.
"""),
    solution("""
nq = [i for i, e in enumerate(line.elements) if isinstance(e, xt.Quadrupole)]
starts = [line.element_names[i] for i in nq[::2]]            # every focusing quad starts a period
mux = [tw['mux', n] for n in starts] + [tw.mux[-1]]
dmu = np.diff(mux) * 360
print('phase advance per period [deg]:', np.round(dmu, 1))
print('falls because k1 = G/Brho decreases as Brho grows (focal length grows with momentum)')
"""),
    solution("""
for i in nq:
    e = line.elements[i]
    e.k1 = np.sign(e.k1) * G / (p0c_of(T0)/c)      # same k1 everywhere = gradients scaled with energy
tw2 = line.twiss(**init)
mux2 = [tw2['mux', n] for n in starts] + [tw2.mux[-1]]
print('with constant k1:', np.round(np.diff(mux2)*360, 1))
print('now roughly constant: the small oscillation is a beta-beat, because adiabatic damping slowly mismatches the beam to the lattice')
"""),
    solution("""
print(f'Xsuite: beta_x at the end = {tw.betx[-1]:.4f} m, max beta = {max(tw.betx.max(), tw.bety.max()):.4f} m')
print('Open the Lab preset and compare the last row of the element table.')
"""),
])
print("linear notebooks written")
