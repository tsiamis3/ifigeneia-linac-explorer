"""Builds the ring notebooks 06–11 of the Xsuite playground."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from nblib import md, code, solution, header, setup_cell, write

OUT = os.path.join(os.path.dirname(__file__), "..", "notebooks")
os.makedirs(OUT, exist_ok=True)

# The same 16-cell FODO ring is used in every ring notebook (defined in a cell so each notebook stands alone).
RING = '''
def make_ring(particle_ref, n_cells=16, cell_length=10.0):
    """16-cell FODO ring, 160 m. Per cell: QF, BPM, corrector, SF | bend | QD, SD | bend.
    Knobs: kqf, kqd (quads), ksf, ksd (sextupoles), ch.i/cv.i (correctors), dk.qf.i/dk.qd.i (gradient errors), dks.i (sextupole errors)."""
    env = xt.Environment()
    env.particle_ref = particle_ref
    sc = 10.0 / cell_length                          # f = 1/(k*lq) must scale with the cell length (lq fixed)
    env['kqf'], env['kqd'], env['ksf'], env['ksd'] = 0.70*sc, -0.70*sc, 0.0, 0.0
    L, lb = cell_length, 0.3 * cell_length
    comps = []
    for i in range(n_cells):
        o = i * cell_length
        for v in (f'dk.qf.{i}', f'dk.qd.{i}', f'ch.{i}', f'cv.{i}', f'dks.{i}'):
            env[v] = 0.0
        env.new(f'qf.{i}', 'Quadrupole', length=0.4, k1=f'kqf + dk.qf.{i}')
        env.new(f'qd.{i}', 'Quadrupole', length=0.4, k1=f'kqd + dk.qd.{i}')
        env.new(f'sf.{i}', 'Sextupole', length=0.2, k2=f'ksf + dks.{i}')
        env.new(f'sd.{i}', 'Sextupole', length=0.2, k2='ksd')
        env.new(f'mb1.{i}', 'Bend', length=lb, angle=np.pi/n_cells, k0_from_h=True)
        env.new(f'mb2.{i}', 'Bend', length=lb, angle=np.pi/n_cells, k0_from_h=True)
        env.new(f'bpm.{i}', 'Marker')
        env.new(f'corr.{i}', 'Multipole', knl=[f'ch.{i}'], ksl=[f'cv.{i}'])
        comps += [env.place(f'qf.{i}', at=o+0.2), env.place(f'bpm.{i}', at=o+0.4), env.place(f'corr.{i}', at=o+0.45),
                  env.place(f'sf.{i}', at=o+0.6), env.place(f'mb1.{i}', at=o+L/4+0.2),
                  env.place(f'qd.{i}', at=o+L/2+0.2), env.place(f'sd.{i}', at=o+L/2+0.6), env.place(f'mb2.{i}', at=o+3*L/4+0.2)]
    ring = env.new_line(components=comps, length=n_cells*cell_length)
    return env, ring

def set_tunes(ring, qx, qy):
    ring.match(vary=xt.VaryList(['kqf', 'kqd'], step=1e-4), targets=xt.TargetSet(qx=qx, qy=qy, tol=1e-6), method='4d', verbose=False)
'''


def ring_cell():
    c = code("# @title The ring used in this notebook (run it; open it to read the lattice)\n" + RING.strip("\n"))
    c.metadata["cellView"] = "form"
    return c


PROTON_1GEV = "xt.Particles(kinetic_energy0=1e9, mass0=xt.PROTON_MASS_EV)"

# ---------------------------------------------------------------- 06
name = "06_fodo_ring"
write(f"{OUT}/{name}.ipynb", [
    header(name, "06 · A FODO ring: tunes, dispersion, momentum compaction",
           ["build a ring from cells and compute its periodic optics", "read tunes, chromaticities, momentum compaction and transition energy",
            "set the working point by matching the tunes", "check the smooth approximation Q ≈ R/⟨β⟩"],
           [("Periodic lattices and stability", "theory.html?s=transverse#periodic-lattices-and-stability"),
            ("Dispersion", "theory.html?s=transverse#dispersion"),
            ("Momentum compaction and transition", "theory.html?s=longitudinal#momentum-compaction-and-transition-rings")]),
    setup_cell(), ring_cell(),
    md("""
## 1. Optics of the ring

1 GeV protons in a 160 m ring of 16 FODO cells (32 bends of 3 m). `twiss4d()` finds the closed, periodic solution.
"""),
    code(f"""
env, ring = make_ring({PROTON_1GEV})
tw = ring.twiss4d()
print(f'tunes:            Qx = {{tw.qx:.4f}}, Qy = {{tw.qy:.4f}}')
print(f'chromaticities:   Q\\'x = {{tw.dqx:.3f}}, Q\\'y = {{tw.dqy:.3f}}')
print(f'momentum compaction alpha_c = {{tw.momentum_compaction_factor:.5f}}, slip factor eta = {{tw.slip_factor:.5f}}')
gamma = env.particle_ref.gamma0[0]
print(f'gamma = {{gamma:.4f}}, gamma_t = 1/sqrt(alpha_c) = {{1/np.sqrt(tw.momentum_compaction_factor):.4f}}  ->  below transition: {{gamma < 1/np.sqrt(tw.momentum_compaction_factor)}}')
"""),
    code("""
fig, ax = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True)
ax[0].plot(tw.s, tw.betx, label=r'$\\beta_x$'); ax[0].plot(tw.s, tw.bety, label=r'$\\beta_y$'); ax[0].set_ylabel(r'$\\beta$ [m]'); ax[0].legend()
ax[1].plot(tw.s, tw.dx, color='g'); ax[1].set_ylabel(r'$D_x$ [m]'); ax[1].set_xlabel('s [m]')
plt.show()
"""),
    md("""
## 2. The working point

$Q_x = 4.07$ sits too close to the integer resonance (closed-orbit errors blow up there, see notebook 07). Move it to $(4.23, 3.81)$
with the two quadrupole families.
"""),
    code("""
set_tunes(ring, 4.23, 3.81)
tw = ring.twiss4d()
print(f"kqf = {env['kqf']:.5f}, kqd = {env['kqd']:.5f}  ->  Qx = {tw.qx:.4f}, Qy = {tw.qy:.4f}")
"""),
    md("""
## ✏️ Exercises

1. Smooth approximation: compare $Q_x$ with $R/\\langle\\beta_x\\rangle$ (average over $s$). Why is the agreement only rough for a FODO ring?
2. Check $\\alpha_c = \\frac{1}{C}\\oint \\frac{D_x}{\\rho}ds$ numerically from the twiss table (only the bends contribute).
3. Change the energy to 4 GeV (build a new ring with that reference particle). Is the beam now above transition? What is the sign of $\\eta$?
"""),
    solution("""
C = ring.get_length(); R = C / (2*np.pi)
beta_avg = np.trapezoid(tw.betx, tw.s) / C
print(f'R/<beta_x> = {R/beta_avg:.3f}  vs  Qx = {tw.qx:.3f}  (beta varies strongly in a FODO; the formula assumes constant focusing)')
"""),
    solution("""
rho = 3.0 / (np.pi/16)
tt = ring.get_table()
in_bend = np.zeros_like(tw.s, dtype=bool)
for nm in tt.rows['mb.*'].name:
    s0 = tt['s', nm]; in_bend |= (tw.s >= s0) & (tw.s < s0 + 3.0)
# integrate D/rho over the bends with a fine twiss
tws = ring.twiss4d(at_s=np.linspace(0, C, 20001))
mask = np.zeros(len(tws.s), dtype=bool)
for nm in tt.rows['mb.*'].name:
    s0 = tt['s', nm]; mask |= (tws.s >= s0) & (tws.s < s0 + 3.0)
alpha_c = np.trapezoid(np.where(mask, tws.dx / rho, 0), tws.s) / C
print(f'integral: alpha_c = {alpha_c:.5f}   twiss: {tw.momentum_compaction_factor:.5f}')
"""),
    solution("""
env4, ring4 = make_ring(xt.Particles(kinetic_energy0=4e9, mass0=xt.PROTON_MASS_EV))
set_tunes(ring4, 4.23, 3.81)
t4 = ring4.twiss4d()
g = env4.particle_ref.gamma0[0]; gt = 1/np.sqrt(t4.momentum_compaction_factor)
print(f'gamma = {g:.3f}, gamma_t = {gt:.3f}, eta = {t4.slip_factor:+.5f} -> above transition' if g > gt else 'below transition')
"""),
])

# ---------------------------------------------------------------- 07
name = "07_closed_orbit_correction"
write(f"{OUT}/{name}.ipynb", [
    header(name, "07 · Closed orbit: one kick, random misalignments and SVD correction",
           ["compute the closed orbit created by a dipole kick and compare with the formula",
            "simulate random quadrupole misalignments", "measure an orbit response matrix", "correct the orbit with SVD"],
           [("Dipole errors and orbit distortion", "theory.html?s=imperfections#dipole-errors-orbit-distortion"),
            ("Glossary: response matrix", "glossary.html#response-matrix")]),
    setup_cell(), ring_cell(),
    code(f"""
env, ring = make_ring({PROTON_1GEV})
set_tunes(ring, 4.23, 3.81)
tw0 = ring.twiss4d()
bpms = [f'bpm.{{i}}' for i in range(16)]
"""),
    md("""
## 1. One kick

The corrector `corr.3` gives a horizontal kick $\\theta = -k_0L$ (Xsuite sign convention). Compare with
$\\Delta x(s) = \\dfrac{\\theta\\sqrt{\\beta\\beta_0}}{2\\sin\\pi Q}\\cos(|\\psi - \\psi_0| - \\pi Q)$.
"""),
    code("""
knl = 1e-4
env['ch.3'] = knl
tw = ring.twiss4d()
env['ch.3'] = 0.0
theta = -knl
b0, mu0, Q = tw0['betx', 'corr.3'], tw0['mux', 'corr.3'], tw0.qx
x_formula = theta * np.sqrt(tw0.rows[bpms].betx * b0) / (2*np.sin(np.pi*Q)) * np.cos(np.abs(2*np.pi*(tw0.rows[bpms].mux - mu0)) - np.pi*Q)
plt.plot(tw.s, tw.x*1e3, label='Xsuite closed orbit'); plt.plot(tw0.rows[bpms].s, x_formula*1e3, 'o', label='formula at BPMs')
plt.xlabel('s [m]'); plt.ylabel('x [mm]'); plt.legend(); plt.show()
"""),
    md("## 2. Random misalignments of the quadrupoles (σ = 0.1 mm)"),
    code("""
rng = np.random.default_rng(2)
for i in range(16):
    env[f'qf.{i}'].shift_x = 1e-4 * rng.normal()
    env[f'qd.{i}'].shift_x = 1e-4 * rng.normal()
tw = ring.twiss4d()
x_bpm = tw.rows[bpms].x
print(f'rms orbit at the BPMs: {x_bpm.std()*1e3:.3f} mm,  max |x| in the ring: {np.abs(tw.x).max()*1e3:.3f} mm')
"""),
    md("""
## 3. Response matrix and SVD correction

$R_{ij} = \\partial x_i/\\partial\\theta_j$: kick each corrector by a small amount and record the BPMs. The correction is the least-squares
solution $\\vec\\theta = -R^{+}\\vec x$, computed with the pseudo-inverse (SVD).
"""),
    code("""
R = np.zeros((16, 16)); d = 1e-5
for j in range(16):
    env[f'ch.{j}'] = d
    R[:, j] = (ring.twiss4d().rows[bpms].x - x_bpm) / d
    env[f'ch.{j}'] = 0.0
U, S, Vt = np.linalg.svd(R)
print('singular values:', np.round(S, 2))
"""),
    code("""
corr = -np.linalg.pinv(R, rcond=1e-3) @ x_bpm
for j in range(16):
    env[f'ch.{j}'] = corr[j]
twc = ring.twiss4d()
plt.plot(tw.s, tw.x*1e3, label='before'); plt.plot(twc.s, twc.x*1e3, label='after correction')
plt.xlabel('s [m]'); plt.ylabel('x [mm]'); plt.legend(); plt.show()
print(f'rms at BPMs: {x_bpm.std()*1e3:.3f} -> {twc.rows[bpms].x.std()*1e3:.5f} mm; max in the ring: {np.abs(twc.x).max()*1e3:.3f} mm')
print(f'strongest corrector: {np.abs(corr).max()*1e6:.1f} urad')
"""),
    md("""
## ✏️ Exercises

1. Move the horizontal tune to 4.05 and repeat part 1. By how much does the orbit grow? Compare with the ratio of $1/\\sin\\pi Q$.
2. Use only every second corrector (8 correctors, 16 BPMs). How well can the orbit be corrected now, and what happens between BPMs?
3. Keep only the 3 largest singular values in the pseudo-inverse. What is the residual orbit? (Fewer singular values = weaker, more robust correction.)
"""),
    solution("""
for j in range(16): env[f'ch.{j}'] = 0.0
for i in range(16): env[f'qf.{i}'].shift_x = 0; env[f'qd.{i}'].shift_x = 0
amp = {}
for Qx in (4.23, 4.05):
    set_tunes(ring, Qx, 3.81)
    env['ch.3'] = 1e-4; amp[Qx] = np.abs(ring.twiss4d().x).max(); env['ch.3'] = 0
print(f'orbit ratio = {amp[4.05]/amp[4.23]:.2f},  1/sin ratio = {np.sin(np.pi*4.23)/np.sin(np.pi*4.05):.2f} (beta also changes a bit)')
set_tunes(ring, 4.23, 3.81)
"""),
    solution("""
rng = np.random.default_rng(2)
for i in range(16):
    env[f'qf.{i}'].shift_x = 1e-4*rng.normal(); env[f'qd.{i}'].shift_x = 1e-4*rng.normal()
tw = ring.twiss4d(); x_bpm = tw.rows[bpms].x
use = list(range(0, 16, 2))
corr = -np.linalg.pinv(R[:, use], rcond=1e-3) @ x_bpm
for j in range(16): env[f'ch.{j}'] = 0.0
for k, j in enumerate(use): env[f'ch.{j}'] = corr[k]
t = ring.twiss4d()
print(f'8 correctors: rms at BPMs {t.rows[bpms].x.std()*1e3:.4f} mm, max in ring {np.abs(t.x).max()*1e3:.3f} mm')
"""),
    solution("""
for j in range(16): env[f'ch.{j}'] = 0.0
U, S, Vt = np.linalg.svd(R)
k = 3
Rinv = Vt[:k].T @ np.diag(1/S[:k]) @ U[:, :k].T
corr = -Rinv @ x_bpm
for j in range(16): env[f'ch.{j}'] = corr[j]
t = ring.twiss4d()
print(f'{k} singular values: rms at BPMs {t.rows[bpms].x.std()*1e3:.4f} mm (from {x_bpm.std()*1e3:.3f} mm)')
"""),
])

# ---------------------------------------------------------------- 08
name = "08_gradient_errors"
write(f"{OUT}/{name}.ipynb", [
    header(name, "08 · Gradient errors: tune shift, beta-beating and K-modulation",
           ["check ΔQ = βΔkL/4π against Xsuite", "see beta-beating and its half-integer resonance",
            "use K-modulation to 'measure' β at a quadrupole"],
           [("Gradient errors, tune shift and beta-beating", "theory.html?s=imperfections#gradient-errors-tune-shift-and-beta-beating"),
            ("Glossary: K-modulation", "glossary.html#k-modulation")]),
    setup_cell(), ring_cell(),
    code(f"""
env, ring = make_ring({PROTON_1GEV})
set_tunes(ring, 4.23, 3.81)
tw0 = ring.twiss4d()
bpms = [f'bpm.{{i}}' for i in range(16)]
"""),
    md("## 1. One gradient error"),
    code("""
dk, L = 0.01, 0.4
env['dk.qf.5'] = dk
tw1 = ring.twiss4d()
env['dk.qf.5'] = 0.0
beta_q = tw0['betx', 'qf.5']
print(f'dQx: Xsuite {tw1.qx - tw0.qx:.5f},  formula {beta_q*dk*L/(4*np.pi):.5f}')
bb = (tw1.betx - tw0.betx) / tw0.betx
plt.plot(tw0.s, bb*100); plt.xlabel('s [m]'); plt.ylabel(r'$\\Delta\\beta_x/\\beta_x$ [%]'); plt.title('beta-beating from one error'); plt.show()
"""),
    md("## 2. Beta-beating near the half-integer"),
    code("""
for Qx in (4.23, 4.35, 4.45, 4.48):
    set_tunes(ring, Qx, 3.81); t0 = ring.twiss4d()
    env['dk.qf.5'] = dk; t1 = ring.twiss4d(); env['dk.qf.5'] = 0
    print(f'Qx = {Qx}: max beta-beat = {100*np.abs((t1.betx - t0.betx)/t0.betx).max():6.1f} %   (1/|sin 2piQ| = {1/abs(np.sin(2*np.pi*Qx)):.1f})')
set_tunes(ring, 4.23, 3.81)
"""),
    md("""
## 3. K-modulation

In the control room you cannot read $\\beta$; you can read the tune. Change one quadrupole by small $\\pm\\Delta k$, measure $\\Delta Q$, and invert:
$\\beta = 4\\pi\\Delta Q/(\\Delta k L)$.
"""),
    code("""
def k_mod(quad_var, dk=2e-3, L=0.4):
    env[quad_var] = +dk; qp = ring.twiss4d().qx
    env[quad_var] = -dk; qm = ring.twiss4d().qx
    env[quad_var] = 0.0
    return 4*np.pi*(qp - qm) / (2*dk*L)

tw0 = ring.twiss4d()
for i in (0, 5, 11):
    # beta averaged over the quadrupole length is what K-modulation measures
    s0 = tw0['s', f'qf.{i}']; tq = ring.twiss4d(at_s=np.linspace(s0, s0+0.4, 41))
    print(f'qf.{i}: K-modulation beta = {k_mod(f"dk.qf.{i}"):.3f} m, model <beta> over the quad = {tq.betx.mean():.3f} m')
"""),
    md("""
## ✏️ Exercises

1. Add random gradient errors with $\\sigma(\\Delta k/k) = 10^{-3}$ to all quadrupoles. Compute the rms beta-beat. Repeat for 20 seeds.
2. Correct the tune back to (4.23, 3.81) with the two families. Does the beta-beat go away? Why not?
"""),
    solution("""
rng = np.random.default_rng(1); tw0 = ring.twiss4d(); res = []
for seed in range(20):
    for i in range(16):
        env[f'dk.qf.{i}'] = 1e-3*env['kqf']*rng.normal(); env[f'dk.qd.{i}'] = 1e-3*env['kqd']*rng.normal()
    t = ring.twiss4d(); res.append(np.std((t.betx - tw0.betx)/tw0.betx))
print(f'rms beta-beat: {100*np.mean(res):.3f} % (spread {100*np.std(res):.3f} % over 20 seeds)')
"""),
    solution("""
set_tunes(ring, 4.23, 3.81)
t = ring.twiss4d()
print(f'tunes restored: {t.qx:.4f}, {t.qy:.4f}; rms beta-beat still {100*np.std((t.betx - tw0.betx)/tw0.betx):.3f} %')
print('Families change all quads equally: they fix the average focusing (tune), not the local errors that drive the beat.')
for i in range(16): env[f'dk.qf.{i}'] = 0; env[f'dk.qd.{i}'] = 0
set_tunes(ring, 4.23, 3.81)
"""),
])

# ---------------------------------------------------------------- 09
name = "09_chromaticity_dynamic_aperture"
write(f"{OUT}/{name}.ipynb", [
    header(name, "09 · Chromaticity, sextupoles, resonances and dynamic aperture",
           ["compare the natural chromaticity with −(1/4π)∮βk ds", "correct the chromaticity with two sextupole families",
            "track particles to find the dynamic aperture", "see a third-order resonance destroy it"],
           [("Chromaticity", "theory.html?s=imperfections#chromaticity"),
            ("Resonances and the working point", "theory.html?s=imperfections#resonances-and-the-working-point"),
            ("Magnets: sextupoles", "theory.html?s=magnets#the-main-family")]),
    setup_cell(), ring_cell(),
    code(f"""
env, ring = make_ring({PROTON_1GEV})
set_tunes(ring, 4.23, 3.81)
tw = ring.twiss4d()
print(f'natural chromaticity: Q\\'x = {{tw.dqx:.3f}}, Q\\'y = {{tw.dqy:.3f}}')
"""),
    md("## 1. Natural chromaticity from the formula"),
    code("""
C = ring.get_length()
tws = ring.twiss4d(at_s=np.linspace(0, C, 40001))
k = np.zeros_like(tws.s)
tt = ring.get_table()
for i in range(16):
    for q, kk in ((f'qf.{i}', env['kqf']), (f'qd.{i}', env['kqd'])):
        s0 = tt['s', q]; k[(tws.s >= s0) & (tws.s < s0 + 0.4)] = kk
print(f"formula: xi_x = {-np.trapezoid(tws.betx*k, tws.s)/(4*np.pi):.3f}, xi_y = {np.trapezoid(tws.bety*k, tws.s)/(4*np.pi):.3f}")
print('(the small difference is the weak focusing of the bends, not in the formula)')
"""),
    md("## 2. Correct it to +1 with sextupoles placed where D ≠ 0"),
    code("""
print(f"D at SF = {tw['dx','sf.0']:.2f} m, D at SD = {tw['dx','sd.0']:.2f} m, beta_x at SF = {tw['betx','sf.0']:.1f} m, beta_y at SD = {tw['bety','sd.0']:.1f} m")
ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=1, dqy=1, tol=1e-4), method='4d', verbose=False)
tw = ring.twiss4d()
print(f"ksf = {env['ksf']:.3f}, ksd = {env['ksd']:.3f}  ->  Q'x = {tw.dqx:.3f}, Q'y = {tw.dqy:.3f}")
"""),
    md("""
## 3. Dynamic aperture by tracking

Launch particles on rays in the $x$–$y$ plane, track 300 turns, and find for each ray the first amplitude that is lost
(Xsuite removes particles beyond 1 m).
"""),
    code("""
ring.build_tracker()
def dynamic_aperture(n_turns=300, a_max=150e-3, n_amp=38, n_ang=5):
    amps = np.linspace(2e-3, a_max, n_amp); angs = np.linspace(0.1, np.pi/2 - 0.1, n_ang)
    A, G = np.meshgrid(amps, angs)
    p = ring.build_particles(x=(A*np.cos(G)).ravel(), y=(A*np.sin(G)).ravel(), px=0*A.ravel(), py=0*A.ravel(), method='4d')
    ring.track(p, num_turns=n_turns)
    p.sort(interleave_lost_particles=True)
    alive = (p.state > 0).reshape(A.shape)
    da = [amps[np.argmax(~row)] if (~row).any() else a_max for row in alive]
    return angs, np.array(da)

angs, da = dynamic_aperture()
plt.plot(da*np.cos(angs)*1e3, da*np.sin(angs)*1e3, 'o-'); plt.xlabel('x [mm]'); plt.ylabel('y [mm]')
plt.title(f'Dynamic aperture at the start of the ring (Qx = {tw.qx:.2f})'); plt.gca().set_aspect('equal'); plt.show()
"""),
    md("""
## 4. A sextupole error and the third-order resonance

The 16-fold symmetric sextupoles only drive resonances $3Q_x = 16k$. One sextupole with an error breaks the symmetry and drives
$3Q_x = 13$, i.e. $Q_x = 4.333$.
"""),
    code("""
env['dks.0'] = 8.0
for Qx in (4.23, 4.30, 4.33):
    set_tunes(ring, Qx, 3.81)
    ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=1, dqy=1, tol=1e-4), method='4d', verbose=False)
    angs, da = dynamic_aperture()
    print(f'Qx = {Qx}: DA along the rays = {np.round(da*1e3)} mm')
"""),
    code("""
# Phase-space portrait near the resonance: a few particles, many turns, x-px at one point
set_tunes(ring, 4.32, 3.81)
ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=1, dqy=1, tol=1e-4), method='4d', verbose=False)
p = ring.build_particles(x=np.linspace(1e-3, 9e-3, 9), px=0, y=0, py=0, method='4d')
ring.track(p, num_turns=600, turn_by_turn_monitor=True)
mon = ring.record_last_track
plt.figure(figsize=(5.5, 5)); plt.plot(mon.x.T*1e3, mon.px.T*1e3, '.', ms=1.5)
plt.xlabel('x [mm]'); plt.ylabel("px [mrad]"); plt.title('Qx = 4.32 with one sextupole error'); plt.show()
"""),
    md("""
## ✏️ Exercises

1. Without the sextupole error (`env['dks.0'] = 0`), repeat part 4. Why does the DA not shrink at $Q_x = 4.33$?
2. Correct the chromaticity to +5 instead of +1. How does the DA change? (Stronger sextupoles = stronger nonlinearity.)
3. Track an off-momentum particle (`delta=1e-3`) and measure its tune from the turn-by-turn data with an FFT. Compare with $Q + Q'\\delta$.
"""),
    solution("""
env['dks.0'] = 0.0
for Qx in (4.23, 4.33):
    set_tunes(ring, Qx, 3.81)
    ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=1, dqy=1, tol=1e-4), method='4d', verbose=False)
    print(Qx, np.round(dynamic_aperture()[1]*1e3), 'mm  (symmetry: 3Qx = 13 is not driven by 16 identical sextupoles)')
"""),
    solution("""
set_tunes(ring, 4.23, 3.81)
for xi in (1, 5):
    ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=xi, dqy=xi, tol=1e-4), method='4d', verbose=False)
    print(f"Q' = {xi}: ksf = {env['ksf']:.2f}, DA = {np.round(dynamic_aperture()[1]*1e3)} mm")
"""),
    solution("""
ring.match(vary=xt.VaryList(['ksf', 'ksd'], step=1e-3), targets=xt.TargetSet(dqx=1, dqy=1, tol=1e-4), method='4d', verbose=False)
t = ring.twiss4d()
p = ring.build_particles(x=1e-4, px=0, y=0, py=0, delta=1e-3, method='4d')
ring.track(p, num_turns=1024, turn_by_turn_monitor=True)
x = ring.record_last_track.x[0]; x = x - x.mean()
spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x))
q_frac = f[np.argmax(spec)]
print(f'FFT fractional tune = {q_frac:.4f};  expected {(t.qx + t.dqx*1e-3) % 1:.4f}')
"""),
])

# ---------------------------------------------------------------- 10
name = "10_longitudinal_rf_bucket"
write(f"{OUT}/{name}.ipynb", [
    header(name, "10 · Longitudinal dynamics: RF bucket and synchrotron tune",
           ["add an RF cavity to the ring and compute the synchrotron tune", "compare Q_s with the formula",
            "track particles in (ζ, δ) and see the bucket", "find the stable phase above transition"],
           [("Synchrotron oscillations", "theory.html?s=longitudinal#synchrotron-oscillations-deriving-the-equations"),
            ("The RF bucket", "theory.html?s=longitudinal#the-rf-bucket")]),
    setup_cell(), ring_cell(),
    code("""
env, ring = make_ring(PROTON_PLACEHOLDER)
set_tunes(ring, 4.23, 3.81)
tw4 = ring.twiss4d()
h, V = 16, 50e3
f_rf = h / tw4.t_rev0
env.new('cav', 'Cavity', voltage=V, frequency=f_rf, phase=0.0)     # phase 0: stationary bucket below transition
ring_rf = env.new_line(components=[ring, env.place('cav')])
tw = ring_rf.twiss()                                                  # full 6D twiss
eta, ref = tw4.slip_factor, env.particle_ref
E, beta = ref.energy0[0], ref.beta0[0]
Qs_formula = np.sqrt(h*abs(eta)*V / (2*np.pi*beta**2*E))
print(f'f_rf = {f_rf/1e6:.3f} MHz, eta = {eta:.4f}')
print(f'Qs: Xsuite {tw.qs:.6f},  formula {Qs_formula:.6f}  ->  one synchrotron oscillation every {1/tw.qs:.0f} turns')
""".replace("PROTON_PLACEHOLDER", PROTON_1GEV)),
    md("## 1. Phase-space trajectories"),
    code("""
ring_rf.build_tracker()
z0 = np.linspace(0.05, 0.98, 12) * (ring_rf.get_length()/h/2)      # up to almost half an RF wavelength
p = ring_rf.build_particles(zeta=z0, delta=0, x=0, px=0, y=0, py=0)
ring_rf.track(p, num_turns=int(2/tw.qs), turn_by_turn_monitor=True)
mon = ring_rf.record_last_track
plt.figure(figsize=(8, 4.5)); plt.plot(mon.zeta.T, mon.delta.T*1e3, '.', ms=1)
plt.xlabel(r'$\\zeta$ [m]'); plt.ylabel(r'$\\delta$ [$10^{-3}$]'); plt.title('Stationary bucket'); plt.show()

bucket = beta * np.sqrt(2*V / (np.pi*h*abs(eta)*E))          # (Delta E/E)_max
print(f'bucket half-height: formula dE/E = {bucket*1e3:.3f}e-3  ->  delta = {bucket/beta**2*1e3:.3f}e-3;  tracked max delta = {np.nanmax(np.abs(mon.delta))*1e3:.3f}e-3')
"""),
    md("""
## ✏️ Exercises

1. Double the voltage. How do $Q_s$ and the bucket height scale? (Formulas: $\\propto\\sqrt V$.)
2. Build the ring at 4 GeV (above transition). Try `phase=0` and `phase=np.pi`: which one gives a stable 6D twiss, and why?
3. Accelerate: set `phase=np.radians(30)` (energy gain $V\\sin\\phi_s$ per turn) with `ring_rf.twiss(...)` replaced by tracking — what happens to the
   bucket shape? (Hint: Xsuite needs the reference energy to follow; for a quick look, track a few turns and plot.)
"""),
    solution("""
for VV in (50e3, 100e3):
    env['cav'].voltage = VV
    print(f'V = {VV/1e3:.0f} kV: Qs = {ring_rf.twiss().qs:.6f},  bucket dE/E = {beta*np.sqrt(2*VV/(np.pi*h*abs(eta)*E))*1e3:.3f}e-3')
env['cav'].voltage = V
"""),
    solution("""
env4, ring4 = make_ring(xt.Particles(kinetic_energy0=4e9, mass0=xt.PROTON_MASS_EV))
set_tunes(ring4, 4.23, 3.81)
t4 = ring4.twiss4d()
env4.new('cav', 'Cavity', voltage=V, frequency=h/t4.t_rev0, phase=0.0)
r4 = env4.new_line(components=[ring4, env4.place('cav')])
for ph in (0.0, np.pi):
    env4['cav'].phase = ph
    try:
        print(f'phase = {ph:.2f}: Qs = {r4.twiss().qs:.6f}  (stable)')
    except Exception:
        print(f'phase = {ph:.2f}: unstable (eta = {t4.slip_factor:+.4f} > 0: the stable phase moves to pi - phi_s)')
"""),
    solution("""
print('Acceleration needs the reference momentum to follow (ramp). The stationary bucket becomes the fish-shaped')
print('accelerating bucket of the theory chapter; see the RF-bucket figure on the site for the shape.')
"""),
])

# ---------------------------------------------------------------- 11
name = "11_electron_ring_radiation_ibs"
write(f"{OUT}/{name}.ipynb", [
    header(name, "11 · Electron ring: synchrotron radiation, equilibrium emittance and IBS",
           ["switch on synchrotron radiation and compute U₀, damping times and equilibrium emittance",
            "compare with C_γE⁴/ρ and τ = 2ET₀/(J U₀)", "estimate intra-beam scattering growth rates and the emittance with IBS"],
           [("Synchrotron radiation", "theory.html?s=synchrotron-radiation"),
            ("IBS & Touschek", "theory.html?s=ibs-touschek")]),
    setup_cell(), ring_cell(),
    md("The same 160 m lattice, now with **3 GeV electrons** and a 500 MHz-class RF system."),
    code("""
env, ring = make_ring(xt.Particles(energy0=3e9, mass0=xt.ELECTRON_MASS_EV))
set_tunes(ring, 4.23, 3.81)
tw4 = ring.twiss4d()
env.new('cav', 'Cavity', voltage=6e6, frequency=400/tw4.t_rev0, phase=np.pi)
ring_e = env.new_line(components=[ring, env.place('cav')])
ring_e.particle_ref = env.particle_ref.copy()
ring_e.configure_radiation(model='mean')
ring_e.compensate_radiation_energy_loss()
tw = ring_e.twiss(radiation_analysis=True)
"""),
    code("""
E = 3.0; rho = 3.0/(np.pi/16)
U0 = tw.energy_loss
print(f'U0: Xsuite {U0/1e3:.2f} keV,  C_gamma E^4/rho = {8.846e-5*E**4/rho*1e9/1e3:.2f} keV')
T0 = tw4.t_rev0
for plane, J, rate in zip('x y z'.split(), tw.partition_numbers, tw.damping_constants_s):
    print(f'{plane}: J = {J:.3f}, tau = {1e3/rate:.2f} ms,  formula 2 E T0/(J U0) = {1e3*2*E*1e9*T0/(J*U0):.2f} ms')
print(f'equilibrium emittance: eps_x = {tw.eq_gemitt_x*1e9:.1f} nm,  eps_zeta = {tw.eq_gemitt_zeta*1e6:.3f} um')
"""),
    md("""
## Intra-beam scattering

Growth rates for a bunch of $N_b$ electrons at the equilibrium emittances (vertical emittance set to 1 % of horizontal by coupling).
"""),
    code("""
sigma_delta = np.sqrt(tw.eq_gemitt_zeta / tw.bets0)
sigma_z = np.sqrt(tw.eq_gemitt_zeta * tw.bets0)
print(f'sigma_delta = {sigma_delta:.2e}, sigma_z = {sigma_z*1e3:.2f} mm')
for Nb in (1e9, 1e10, 1e11):
    r = tw.get_ibs_growth_rates(formalism='nagaitsev', total_beam_intensity=int(Nb),
                                gemitt_x=tw.eq_gemitt_x, gemitt_y=0.01*tw.eq_gemitt_x,
                                sigma_delta=sigma_delta, bunch_length=sigma_z)
    print(f'Nb = {Nb:.0e}: IBS amplitude growth rates Kx = {r.Kx:.3e} 1/s, Kz = {r.Kz:.3e} 1/s  (radiation damping rate x: {tw.damping_constants_s[0]:.1f} 1/s)')
"""),
    md("""
Here IBS is weak: radiation damping is ~10⁴ times faster. IBS matters for low-emittance rings, low energies and dense bunches.

## ✏️ Exercises

1. Double the number of cells (32 cells, 64 bends, same circumference by halving the cell length). How does the equilibrium emittance scale? (Theory: $\\varepsilon \\propto \\gamma^2\\theta^3$.)
2. Lower the energy to 1.5 GeV. How do $U_0$, the damping times and $\\varepsilon_x$ change? Recompute the IBS rates.
"""),
    solution("""
def eq_emit(n_cells, energy=3e9):
    # same circumference, shorter cells, quads scaled to keep ~the same phase advance per cell (inside make_ring)
    e, r = make_ring(xt.Particles(energy0=energy, mass0=xt.ELECTRON_MASS_EV), n_cells=n_cells, cell_length=160.0/n_cells)
    f = n_cells / 16                                # same phase advance per cell as the 16-cell ring at (4.23, 3.81)
    set_tunes(r, 4.23*f, 3.81*f)
    t = r.twiss4d()
    e.new('cav', 'Cavity', voltage=6e6, frequency=400/t.t_rev0, phase=np.pi)
    re = e.new_line(components=[r, e.place('cav')]); re.particle_ref = e.particle_ref.copy()
    re.configure_radiation(model='mean'); re.compensate_radiation_energy_loss()
    return re.twiss(radiation_analysis=True).eq_gemitt_x
e16, e32 = eq_emit(16), eq_emit(32)
print(f'16 cells: {e16*1e9:.1f} nm, 32 cells: {e32*1e9:.1f} nm, ratio {e16/e32:.1f} (theta^3 scaling predicts 8; the cells are not identical in shape, so expect roughly that)')
"""),
    solution("""
e15, r15 = make_ring(xt.Particles(energy0=1.5e9, mass0=xt.ELECTRON_MASS_EV))
set_tunes(r15, 4.23, 3.81); t15 = r15.twiss4d()
e15.new('cav', 'Cavity', voltage=1e6, frequency=400/t15.t_rev0, phase=np.pi)
re = e15.new_line(components=[r15, e15.place('cav')]); re.particle_ref = e15.particle_ref.copy()
re.configure_radiation(model='mean'); re.compensate_radiation_energy_loss()
t = re.twiss(radiation_analysis=True)
print(f'1.5 GeV: U0 = {t.energy_loss/1e3:.2f} keV (x1/16), eps_x = {t.eq_gemitt_x*1e9:.2f} nm (x1/4), tau_x = {1e3/t.damping_constants_s[0]:.1f} ms (x8)')
"""),
])
print("ring notebooks written")
