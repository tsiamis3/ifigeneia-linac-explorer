# Figures for the other theory chapters, computed from the equations in the text.
# Run: python tests/make_chapter_figures.py  (writes SVGs to assets/img/theory/)
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import kv
from scipy.integrate import quad
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "theory") + "/"
BLUE, RED, GREEN, INK, GOLD, GREY = "#0b5d8c", "#c8102e", "#2f7d32", "#1b1209", "#d99a00", "#777"
plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "path", "figure.facecolor": "white", "axes.facecolor": "white", "mathtext.fontset": "dejavusans"})
def save(fig, name):
    fig.savefig(OUT + name, bbox_inches="tight"); plt.close(fig)

# ---------- Fundamentals: velocity vs kinetic energy ----------
T = np.logspace(-3, 4, 400)
fig, ax = plt.subplots(figsize=(8, 4.2))
for m, lab, col in [(0.51099895, "electron", BLUE), (938.272, "proton", RED), (1875.613, "deuteron", GREEN)]:
    g = 1 + T/m; ax.semilogx(T, np.sqrt(1-1/g**2), color=col, lw=2.4, label=lab)
for x, t in [(0.035, "ion source\n35 keV"), (3, "RFQ\n~3 MeV"), (20, "DTL\n~20 MeV")]:
    ax.axvline(x, color=GREY, ls=":", lw=1); ax.text(x*1.1, 0.04, t, fontsize=9, color=GREY)
ax.set_xlabel("kinetic energy T [MeV]"); ax.set_ylabel(r"$\beta = v/c$"); ax.set_ylim(0, 1.05)
ax.legend(frameon=False, loc="upper left"); ax.set_title("Electrons are relativistic above a few MeV; protons only above ~1 GeV", loc="left", fontsize=12)
save(fig, "beta-vs-energy.svg")

# ---------- Magnets: ideal pole shapes and field lines ----------
fig, axs = plt.subplots(1, 3, figsize=(11, 3.9))
x = np.linspace(-1.2, 1.2, 300); X, Y = np.meshgrid(x, x); Z = X + 1j*Y
for ax, n, title in zip(axs, [1, 2, 3], ["dipole (n = 1)", "quadrupole (n = 2)", "sextupole (n = 3)"]):
    F = Z**(n-1)                             # B_y + i B_x  ∝ z^(n-1)
    By, Bx = F.real, F.imag
    pot = (Z**n).imag if n > 1 else Y        # scalar potential ∝ Im z^n : pole surfaces are its level lines
    ax.contourf(X, Y, np.hypot(Bx, By), levels=20, cmap="Blues", alpha=.55)
    ax.streamplot(X, Y, Bx, By, color=INK, density=0.8, linewidth=0.7, arrowsize=0.7)
    lev = [-0.9, 0.9] if n == 1 else [-0.45, 0.45]
    ax.contour(X, Y, pot, levels=lev, colors=RED, linewidths=3, linestyles="solid")
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title)
    for s in ax.spines.values(): s.set_visible(False)
fig.suptitle(r"Field lines (black), $|B|$ (shading) and ideal pole surfaces (red: equipotentials of $\mathrm{Im}\,z^n$)", fontsize=11, x=0.01, ha="left")
save(fig, "multipoles.svg")

# ---------- Longitudinal: RF wave and phase focusing ----------
ph = np.linspace(-200, 200, 800)
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(ph, np.cos(np.radians(ph)), color=GREY, lw=2)
phs = -30
for p, lab, col in [(phs, "synchronous", INK), (phs-25, "early: less energy", BLUE), (phs+25, "late: more energy", RED)]:
    ax.plot(p, np.cos(np.radians(p)), "o", ms=10, color=col); ax.annotate(lab, (p, np.cos(np.radians(p))), (p-75 if col == BLUE else p+8, np.cos(np.radians(p))+0.25 if col != RED else np.cos(np.radians(p))-0.45), color=col, arrowprops=dict(arrowstyle="->", color=col))
ax.axhline(np.cos(np.radians(phs)), color=INK, ls=":", lw=1)
ax.set_xlabel(r"RF phase $\phi$ [deg]  (0 = crest)"); ax.set_ylabel(r"$\Delta W / qV_0T$")
ax.set_title(r"Phase focusing (linac, below transition): $\phi_s<0$ on the rising slope", loc="left")
ax.set_xlim(-200, 200); ax.set_ylim(-1.3, 1.5)
save(fig, "rf-phase-focusing.svg")

# ---------- Longitudinal: phase-space trajectories and the bucket ----------
def H(phi, dp, phis):     # pendulum Hamiltonian (synchrotron convention: V sin φ, below-transition sign absorbed)
    return 0.5*dp**2 - (np.cos(phi) - np.cos(phis) + (phi - phis)*np.sin(phis))
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for ax, phis_deg, title in zip(axs, [0, -30], ["stationary bucket ($\\phi_s = 0$)", "accelerating bucket ($\\phi_s = -30°$, linac convention)"]):
    phis = np.radians(phis_deg)
    phi = np.linspace(-np.pi*1.5, np.pi*1.5, 600); dp = np.linspace(-2.6, 2.6, 400); P, D = np.meshgrid(phi, dp)
    HH = H(P, D, phis)
    u = np.pi - phis if phis >= 0 else -np.pi - phis     # unstable fixed point
    Hsep = H(u, 0, phis)
    HB = np.where((P < u) if phis >= 0 else (P > u), HH, np.nan)   # closed orbits are on the stable side of u
    ax.contour(np.degrees(P), D, HB, levels=np.linspace(0, Hsep, 8)[1:-1], colors=BLUE, linewidths=1)
    ax.contour(np.degrees(P), D, HH, levels=[Hsep], colors=RED, linewidths=2.5)
    ax.contour(np.degrees(P), D, HH, levels=np.linspace(Hsep, Hsep+2.5, 5)[1:], colors=GREY, linewidths=.8)
    ax.plot([phis_deg], [0], "o", color=INK); ax.set_title(title, loc="left"); ax.set_xlabel(r"$\phi$ [deg]")
axs[0].set_ylabel(r"$\Delta E$  (scaled)")
fig.text(0.01, -0.02, "Blue: captured particles oscillate (synchrotron oscillations). Red: separatrix = edge of the RF bucket. Grey: particles outside are not captured.", fontsize=10)
save(fig, "rf-bucket.svg")

# ---------- Longitudinal: slip factor and transition ----------
g = np.linspace(1, 12, 400); gt = 6.0
fig, ax = plt.subplots(figsize=(7.5, 3.6))
eta = 1/gt**2 - 1/g**2
ax.plot(g, eta, color=BLUE, lw=2.5); ax.axhline(0, color=GREY, lw=.8); ax.axvline(gt, color=RED, ls="--")
ax.text(gt+0.2, -0.5, r"$\gamma_t$ = transition", color=RED)
ax.text(1.6, -0.25, "below: faster particles\ncome round sooner", fontsize=10); ax.text(8, 0.012, "above: longer path wins", fontsize=10)
ax.set_xlabel(r"$\gamma$"); ax.set_ylabel(r"$\eta = \alpha_c - 1/\gamma^2$"); ax.set_ylim(-1.05, 0.08)
save(fig, "slip-factor.svg")

# ---------- Imperfections: closed orbit from one kick ----------
def ring_orbit(Q, n=400):
    s = np.linspace(0, 1, n)           # one turn, smooth approximation with constant beta
    mu = 2*np.pi*Q
    return s, np.cos(np.abs(2*np.pi*Q*s) - np.pi*Q) / (2*np.sin(np.pi*Q))
fig, ax = plt.subplots(figsize=(9, 3.8))
for Q, col in [(6.25, BLUE), (6.10, GREEN), (6.03, RED)]:
    s, x = ring_orbit(Q); ax.plot(s, x, color=col, lw=2, label=f"Q = {Q}")
ax.axvline(0, color=INK, lw=3); ax.text(0.01, ax.get_ylim()[1]*0.85, " kick θ at s = 0", fontsize=10)
ax.set_xlabel("position around the ring  s / C"); ax.set_ylabel(r"$\Delta x / (\theta\sqrt{\beta\beta_0})$")
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1.0, 1.0)); ax.set_title(r"Closed orbit from one kick: amplitude $\propto 1/\sin\pi Q$, diverges at integer tune", loc="left", fontsize=12)
save(fig, "closed-orbit-kick.svg")

# ---------- Imperfections: tune shift from a gradient error (exact vs perturbative) ----------
mu0 = 2*np.pi*0.28; beta0 = 10.0
dkl = np.linspace(-0.02, 0.02, 100)
exact = [np.arccos(np.cos(mu0) - 0.5*beta0*d*np.sin(mu0))/(2*np.pi) - 0.28 for d in dkl]
fig, ax = plt.subplots(figsize=(7, 3.6))
ax.plot(dkl*1e3, np.array(exact)*1e3, color=BLUE, lw=2.5, label="exact (one-turn matrix)")
ax.plot(dkl*1e3, beta0*dkl/(4*np.pi)*1e3, "--", color=RED, lw=2, label=r"$\Delta Q=\beta\,\Delta kL/4\pi$")
ax.set_xlabel(r"$\Delta k L$ [$10^{-3}$ m$^{-1}$]"); ax.set_ylabel(r"$\Delta Q$ [$10^{-3}$]"); ax.legend(frameon=False)
ax.set_title(r"Tune shift from one gradient error ($\beta$ = 10 m, Q = 0.28)", loc="left", fontsize=12)
save(fig, "tune-shift.svg")

# ---------- Synchrotron radiation: spectrum ----------
xs = np.logspace(-3, 1.2, 200)
S = [x*quad(lambda t: kv(5/3, t), x, 60, limit=200)[0] for x in xs]
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.loglog(xs, S, color=BLUE, lw=2.5); ax.axvline(1, color=RED, ls="--"); ax.text(1.1, 1e-3, r"$\omega_c$: half the power below, half above", color=RED, fontsize=10)
ax.set_xlabel(r"$\omega/\omega_c$"); ax.set_ylabel(r"$S(\omega/\omega_c)$")
ax.set_title(r"Universal spectrum $S(\xi)=\xi\int_\xi^\infty K_{5/3}(x)\,dx$", loc="left"); ax.set_ylim(1e-4, 2)
save(fig, "sr-spectrum.svg")

# ---------- Synchrotron radiation: damping vs quantum excitation ----------
rng = np.random.default_rng(4); turns = 6000; tau = 800.0; eps_eq = 1.0
fig, ax = plt.subplots(figsize=(8.5, 3.9))
for e0, col, lab in [(6.0, RED, "injected large"), (0.05, BLUE, "injected small")]:
    N = 2000; x = rng.normal(size=N)*np.sqrt(e0); xp = rng.normal(size=N)*np.sqrt(e0)
    em = []
    d = np.exp(-1/tau); kick = np.sqrt(2*eps_eq*(1-d*d))     # damping + random kicks with the right equilibrium
    c, s_ = np.cos(2*np.pi*0.27), np.sin(2*np.pi*0.27)
    for t in range(turns):
        x, xp = c*x + s_*xp, -s_*x + c*xp
        xp = d*xp + kick*rng.normal(size=N); x = d*x
        if t % 30 == 0: em.append(np.sqrt(np.mean(x*x)*np.mean(xp*xp) - np.mean(x*xp)**2))
    ax.plot(np.arange(0, turns, 30), em, color=col, lw=2, label=lab)
ax.axhline(eps_eq, color=INK, ls="--"); ax.text(turns*0.72, eps_eq*1.15, "equilibrium emittance", fontsize=10)
ax.set_yscale("log"); ax.set_xlabel("turns"); ax.set_ylabel(r"$\varepsilon / \varepsilon_{eq}$")
ax.legend(frameon=False); ax.set_title("Radiation damping + quantum excitation: the emittance forgets where it started", loc="left", fontsize=12)
save(fig, "sr-equilibrium.svg")

# ---------- Instrumentation: quadrupole scan ----------
rng = np.random.default_rng(7)
eps, b0, a0 = 2e-6, 8.0, -1.5; g0 = (1+a0*a0)/b0
S0 = eps*np.array([[b0, -a0], [-a0, g0]]); Ld = 3.0
kl = np.linspace(-0.2, 1.2, 15)
def sig2(KL):
    M = np.array([[1, Ld], [0, 1]]) @ np.array([[1, 0], [-KL, 1]]); return (M @ S0 @ M.T)[0, 0]
meas = np.array([sig2(k) for k in kl])*(1 + 0.04*rng.normal(size=kl.size))
A = np.vstack([kl**2, kl, np.ones_like(kl)]).T; c2, c1, c0 = np.linalg.lstsq(A, meas, rcond=None)[0]
# sigma^2(q) = L^2 S11 q^2 - 2L (S11 + L S12) q + (S11 + 2 L S12 + L^2 S22),  q = kL
S11 = c2/Ld**2; S12 = (-c1 - 2*Ld*S11)/(2*Ld**2); S22 = (c0 - S11 - 2*Ld*S12)/Ld**2
e_fit = np.sqrt(S11*S22 - S12**2)
kk = np.linspace(-0.25, 1.25, 200)
fig, ax = plt.subplots(figsize=(7.5, 4))
ax.plot(kl, meas*1e6, "o", color=RED, label="measured $\\sigma^2$ (4% noise)")
ax.plot(kk, (c2*kk**2+c1*kk+c0)*1e6, color=BLUE, lw=2, label="parabola fit")
ax.set_xlabel(r"quadrupole strength $kL$ [m$^{-1}$]"); ax.set_ylabel(r"$\sigma^2$ on the screen [mm$^2$]")
ax.set_title(rf"Quad scan: fitted $\varepsilon$ = {e_fit*1e6:.2f} mm·mrad (true 2.00), $\beta$ = {S11/e_fit:.1f} m (true 8.0)", loc="left", fontsize=11)
ax.legend(frameon=False)
save(fig, "quad-scan.svg")

# ---------- Luminosity: crossing angle and hourglass reduction ----------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.9))
phi = np.linspace(0, 3, 200); a1.plot(phi, 1/np.sqrt(1+phi**2), color=BLUE, lw=2.5)
a1.set_xlabel(r"Piwinski angle $\phi=\theta_c\sigma_s/2\sigma_x^*$"); a1.set_ylabel(r"$F_{\rm cross}$"); a1.set_title("Crossing angle", loc="left")
a1.plot([0.65], [1/np.sqrt(1+0.65**2)], "o", color=RED); a1.annotate("LHC design ≈ 0.84", (0.65, 0.84), (1.0, 0.9), arrowprops=dict(arrowstyle="->"))
r = np.linspace(0.05, 3, 200)
def hourglass(rr):     # rr = beta*/sigma_s, head-on round beams
    f = lambda u: np.exp(-u*u)/(1 + (u/rr)**2)
    return quad(f, -12, 12)[0]/np.sqrt(np.pi)
a2.plot(r, [hourglass(x) for x in r], color=BLUE, lw=2.5)
a2.set_xlabel(r"$\beta^*/\sigma_s$"); a2.set_ylabel(r"$F_{\rm hourglass}$"); a2.set_title(r"Hourglass effect: $\beta$ grows within the bunch length", loc="left")
save(fig, "luminosity-reduction.svg")
print("ok")
