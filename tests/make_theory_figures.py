# Figures for the Transverse Linear Optics chapter, computed from the same linear-optics equations.
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import os
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "theory") + "/"
BLUE, RED, GREEN, INK, GOLD = "#0b5d8c", "#c8102e", "#2f7d32", "#1b1209", "#d99a00"
plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "path", "figure.facecolor": "white", "axes.facecolor": "white", "mathtext.fontset": "dejavusans"})

def ellipse(eps, a, b, n=400):
    t = np.linspace(0, 2*np.pi, n)
    return np.sqrt(eps*b)*np.cos(t), -np.sqrt(eps/b)*(a*np.cos(t)+np.sin(t))

def save(fig, name):
    fig.savefig(OUT+name, bbox_inches="tight"); plt.close(fig)

# 1. Geometry of the Courant–Snyder ellipse
eps, a, b = 1.0, 1.2, 2.0; g = (1+a*a)/b
u, up = ellipse(eps, a, b)
fig, ax = plt.subplots(figsize=(7.5, 5.6))
ax.fill(u, up, color=BLUE, alpha=.12); ax.plot(u, up, color=BLUE, lw=2.5)
ax.axhline(0, color="#999", lw=.8); ax.axvline(0, color="#999", lw=.8)
um, upm = np.sqrt(eps*b), np.sqrt(eps*g)
ax.plot([um], [-a*np.sqrt(eps/b)], "o", color=RED); ax.annotate(r"$u_{\max}=\sqrt{\varepsilon\beta}$" "\n" r"at $u'=-\alpha\sqrt{\varepsilon/\beta}$", (um, -a*np.sqrt(eps/b)), (0.15, -0.55), color=RED, arrowprops=dict(arrowstyle="->", color=RED))
ax.plot([-a*np.sqrt(eps/g)], [upm], "o", color=GREEN); ax.annotate(r"$u'_{\max}=\sqrt{\varepsilon\gamma}$" "\n" r"at $u=-\alpha\sqrt{\varepsilon/\gamma}$", (-a*np.sqrt(eps/g), upm), (-1.45, 0.35), color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN))
ax.plot([np.sqrt(eps/g)], [0], "s", color=INK); ax.annotate(r"$\sqrt{\varepsilon/\gamma}$", (np.sqrt(eps/g), 0), (0.9, 0.35), arrowprops=dict(arrowstyle="->"))
ax.plot([0], [np.sqrt(eps/b)], "s", color=INK); ax.annotate(r"$\sqrt{\varepsilon/\beta}$", (0, np.sqrt(eps/b)), (0.3, 0.45), arrowprops=dict(arrowstyle="->"))
ax.text(-1.35, -0.25, r"area $=\pi\varepsilon$", color=BLUE, fontsize=13)
ax.text(0.55, 0.88, r"$\gamma u^2+2\alpha uu'+\beta u'^2=\varepsilon$", transform=ax.transAxes, fontsize=13)
ax.set_xlabel("position  u"); ax.set_ylabel("angle  u'"); ax.set_title(r"Phase-space ellipse ($\alpha>0$: converging beam)", loc="left")
save(fig, "twiss-ellipse.svg")

# 2. Sign of alpha
fig, axs = plt.subplots(1, 3, figsize=(10, 3.4), sharex=True, sharey=True)
for axx, aa, tt in zip(axs, [1.5, 0, -1.5], [r"$\alpha>0$: converging", r"$\alpha=0$: waist", r"$\alpha<0$: diverging"]):
    uu, vv = ellipse(1, aa, 1.5); axx.fill(uu, vv, color=BLUE, alpha=.15); axx.plot(uu, vv, color=BLUE, lw=2)
    axx.axhline(0, color="#999", lw=.8); axx.axvline(0, color="#999", lw=.8); axx.set_title(tt); axx.set_xlabel("u")
axs[0].set_ylabel("u'")
save(fig, "alpha-sign.svg")

# FODO lattice helper (thin-lens-free thick quads), periodic Twiss
def quadM(k, L):
    if abs(k) < 1e-12: return np.array([[1, L], [0, 1]])
    w = np.sqrt(abs(k)); p = w*L
    return np.array([[np.cos(p), np.sin(p)/w], [-w*np.sin(p), np.cos(p)]]) if k > 0 else np.array([[np.cosh(p), np.sinh(p)/w], [w*np.sinh(p), np.cosh(p)]])
Lq, Ld, kq = 0.2, 1.0, 6.2
cell = [("QF", kq, Lq/2), ("D", 0, Ld), ("QD", -kq, Lq), ("D", 0, Ld), ("QF", kq, Lq/2)]
def sliced(cell, sign=1, n=40):
    out = []
    for nm, k, L in cell:
        for _ in range(n): out.append((nm, sign*k, L/n))
    return out
def periodic(M):
    c = (M[0,0]+M[1,1])/2; mu = np.arccos(c); mu = mu if M[0,1] > 0 else 2*np.pi-mu
    return M[0,1]/np.sin(mu), (M[0,0]-M[1,1])/(2*np.sin(mu)), mu
def track(cell, sign, ncell):
    sl = sliced(cell, sign); Mc = np.eye(2)
    for _, k, L in sl: Mc = quadM(k, L) @ Mc
    b0, a0, mu = periodic(Mc); g0 = (1+a0*a0)/b0
    S = np.array([[b0, -a0], [-a0, g0]]); s = 0; ss, bb, aa, psi, ps = [0], [b0], [a0], [0], 0
    for _ in range(ncell):
        for _, k, L in sl:
            M = quadM(k, L); ps += np.arctan2(M[0,1], S[0,0]*M[0,0]+S[0,1]*M[0,1])
            S = M @ S @ M.T; s += L; ss.append(s); bb.append(S[0,0]); aa.append(-S[0,1]); psi.append(ps)
    return np.array(ss), np.array(bb), np.array(aa), np.array(psi), mu
sx, bx, ax_, px, mux = track(cell, 1, 6); sy, by, ay, py, muy = track(cell, -1, 6)
Lc = Lq+2*Ld
def lattice_strip(ax, ncell, y0):
    for c in range(ncell):
        o = c*Lc
        for s0, w, up in [(o, Lq/2, 1), (o+Lq/2+Ld, Lq, -1), (o+Lq/2+2*Ld+Lq, Lq/2, 1)]:
            ax.add_patch(Rectangle((s0, y0 if up > 0 else y0-0.06*(ax.get_ylim()[1])), w, 0.06*ax.get_ylim()[1], color=RED))

# 3. Particle trajectories in a FODO line and the envelope
eps3 = 1.0
fig, ax = plt.subplots(figsize=(10, 4.2))
env = np.sqrt(eps3*bx)
ax.fill_between(sx, -env, env, color=BLUE, alpha=.10)
ax.plot(sx, env, color=BLUE, lw=2.2, label=r"envelope $\pm\sqrt{\varepsilon\beta(s)}$"); ax.plot(sx, -env, color=BLUE, lw=2.2)
rng = np.random.default_rng(3)
for i, ph in enumerate(rng.uniform(0, 2*np.pi, 6)):
    amp = rng.uniform(0.4, 1.0)
    ax.plot(sx, amp*np.sqrt(eps3*bx)*np.cos(px+ph), color=["#444", GOLD, GREEN, RED, "#7a4", "#a5a"][i], lw=1.2, alpha=.9)
ym = env.max()*1.25; ax.set_xlabel("s [m]"); ax.set_ylabel("x  [a.u.]"); ax.set_ylim(-ym, ym)
ax.set_title(r"Betatron oscillations $x(s)=\sqrt{\varepsilon_i\beta(s)}\cos(\psi(s)+\psi_i)$ in a FODO line", loc="left")
for c in range(6):
    o = c*Lc
    for s0, w, up in [(o, Lq/2, 1), (o+Lq/2+Ld, Lq, -1), (o+Lq/2+2*Ld+Lq, Lq/2, 1)]:
        ax.add_patch(Rectangle((s0, -ym if up < 0 else -ym+0.08*ym), w, 0.08*ym, color=RED))
ax.legend(loc="upper right", frameon=False)
save(fig, "betatron-trajectories.svg")

# 4. FODO beta functions + ellipses at QF and QD
fig = plt.figure(figsize=(10, 6.2)); gs = fig.add_gridspec(2, 3, height_ratios=[1.3, 1])
ax = fig.add_subplot(gs[0, :])
ax.plot(sx, bx, color=BLUE, lw=2.2, label=r"$\beta_x$"); ax.plot(sy, by, color=RED, lw=2.2, label=r"$\beta_y$")
ax.set_xlabel("s [m]"); ax.set_ylabel(r"$\beta$ [m]"); ax.legend(frameon=False, ncol=2, loc="upper center")
top = max(bx.max(), by.max())*1.15; ax.set_ylim(0, top)
for c in range(6):
    o = c*Lc
    for s0, w, up in [(o, Lq/2, 1), (o+Lq/2+Ld, Lq, -1), (o+Lq/2+2*Ld+Lq, Lq/2, 1)]:
        ax.add_patch(Rectangle((s0, 0), w, top*0.05 if up > 0 else top*0.025, color=RED))
ax.set_title(r"FODO: $\mu = %.0f°$ per cell, $\beta$ max at QF (x) and QD (y)" % (mux*180/np.pi), loc="left")
idx = {"centre of QF": 0, "middle of drift": np.argmin(abs(sx-(Lq/2+Ld/2))), "centre of QD": np.argmin(abs(sx-(Lq/2+Ld+Lq/2)))}
for j, (lab, i) in enumerate(idx.items()):
    a2 = fig.add_subplot(gs[1, j])
    for (B, A, col) in [(bx[i], ax_[i], BLUE), (by[i], ay[i], RED)]:
        uu, vv = ellipse(1, A, B); a2.plot(uu, vv, color=col, lw=2)
    a2.axhline(0, color="#bbb", lw=.7); a2.axvline(0, color="#bbb", lw=.7); a2.set_title(lab, fontsize=11)
    U = np.sqrt(max(bx.max(), by.max()))*1.1; G = np.sqrt(max(((1+ax_**2)/bx).max(), ((1+ay**2)/by).max()))*1.1
    a2.set_xlim(-U, U); a2.set_ylim(-G, G); a2.set_xticks([]); a2.set_yticks([]); a2.set_xlabel("u"); a2.set_ylabel("u'")
    ax.axvline(sx[i], color=GOLD, ls="--", lw=1)
fig.tight_layout(); save(fig, "fodo-beta-ellipses.svg")

# 5. Drift: ellipse shearing and the beta parabola
bs = 1.0; s = np.linspace(-2, 2, 200)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9))
a1.plot(s, bs+s**2/bs, color=BLUE, lw=2.5); a1.axvline(0, color="#999", lw=.8)
a1.set_xlabel("distance from waist  s [m]"); a1.set_ylabel(r"$\beta$ [m]"); a1.set_title(r"$\beta(s)=\beta^*+s^2/\beta^*$", loc="left")
a1.annotate(r"waist: $\alpha=0,\ \beta=\beta^*$", (0, bs), (0.3, 3.2), arrowprops=dict(arrowstyle="->"))
for L, col, lab in [(-1.5, GREEN, "s = −1.5 m (converging)"), (0, BLUE, "s = 0 (waist)"), (1.5, RED, "s = +1.5 m (diverging)")]:
    b_ = bs+L*L/bs; al = -L/bs; uu, vv = ellipse(1, al, b_); a2.plot(uu, vv, color=col, lw=2, label=lab)
a2.axhline(0, color="#bbb", lw=.7); a2.axvline(0, color="#bbb", lw=.7); a2.set_xlabel("u"); a2.set_ylabel("u'")
a2.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=1); a2.set_title("same ellipse, sheared by the drift", loc="left")
fig.tight_layout(); save(fig, "drift-waist.svg")

# 6. Turn-by-turn points in a ring + normalised coordinates
Q = 0.31; a6, b6, e6 = 0.9, 1.6, 1.0; J = [[a6, b6], [-(1+a6*a6)/b6, -a6]]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))
uu, vv = ellipse(e6, a6, b6); a1.plot(uu, vv, color="#bbb", lw=1)
x0 = np.array([np.sqrt(e6*b6), -a6*np.sqrt(e6/b6)])
M1 = np.cos(2*np.pi*Q)*np.eye(2)+np.sin(2*np.pi*Q)*np.array(J)
pts = [x0]
for n in range(12): pts.append(M1 @ pts[-1])
pts = np.array(pts)
a1.plot(pts[:, 0], pts[:, 1], "o", color=RED)
for n, p in enumerate(pts[:8]): a1.annotate(str(n), p, (p[0]*1.12+0.03, p[1]*1.12+0.03), fontsize=10)
a1.set_title(f"One particle, turn by turn (Q = {Q})", loc="left"); a1.set_xlabel("x"); a1.set_ylabel("x'")
a1.axhline(0, color="#ddd", lw=.7); a1.axvline(0, color="#ddd", lw=.7)
# normalised
X = pts[:, 0]/np.sqrt(b6); Xp = (a6*pts[:, 0]+b6*pts[:, 1])/np.sqrt(b6)
t = np.linspace(0, 2*np.pi, 300); a2.plot(np.sqrt(e6)*np.cos(t), np.sqrt(e6)*np.sin(t), color="#bbb", lw=1)
a2.plot(X, Xp, "o", color=RED)
for n in range(8): a2.annotate(str(n), (X[n], Xp[n]), (X[n]*1.15, Xp[n]*1.15), fontsize=10)
a2.annotate("", (X[1], Xp[1]), (0, 0), arrowprops=dict(arrowstyle="-", color=GOLD)); a2.annotate("", (X[0], Xp[0]), (0, 0), arrowprops=dict(arrowstyle="-", color=GOLD))
a2.text(0.15, -0.28, r"$2\pi Q$", color=GOLD, fontsize=13)
a2.set_aspect("equal"); a2.set_title(r"Normalised: $X=u/\sqrt{\beta},\ X'=(\alpha u+\beta u')/\sqrt{\beta}$", loc="left", fontsize=11)
a2.set_xlabel("X"); a2.set_ylabel("X'"); a2.axhline(0, color="#ddd", lw=.7); a2.axvline(0, color="#ddd", lw=.7)
fig.tight_layout(); save(fig, "turn-by-turn.svg")

# 7. Beam = many particles; rms ellipse
rng = np.random.default_rng(1); N = 3000; a7, b7, e7 = -0.8, 2.0, 1.0
z = rng.normal(size=(2, N)); A = np.array([[np.sqrt(b7), 0], [-a7/np.sqrt(b7), 1/np.sqrt(b7)]])*np.sqrt(e7)
P = A @ z
fig, ax = plt.subplots(figsize=(6.5, 5))
ax.plot(P[0], P[1], ".", ms=2, color="#555", alpha=.5)
for n, col in [(1, BLUE), (2, GREEN), (3, RED)]:
    uu, vv = ellipse(n*n*e7, a7, b7); frac = 1-np.exp(-n*n/2)
    ax.plot(uu, vv, color=col, lw=2, label=rf"{n}σ ellipse ($\varepsilon={n*n}\varepsilon_{{rms}}$): {100*frac:.0f}% of particles")
C = np.cov(P); er = np.sqrt(np.linalg.det(C))
ax.set_title(rf"Gaussian beam: $\varepsilon_{{rms}}=\sqrt{{\det\Sigma}}$ = {er:.3f} (input 1)", loc="left", fontsize=12)
ax.legend(frameon=False, fontsize=9, loc="upper right"); ax.set_xlabel("u"); ax.set_ylabel("u'")
save(fig, "beam-rms-ellipse.svg")
print("ok")
