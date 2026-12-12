# Figures for the IFIGENEIA notes (assets/img/ifigeneia/). Indicative parameters, see the notes.
import os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "img", "ifigeneia") + "/"
os.makedirs(OUT, exist_ok=True)
BLUE, RED, GREEN, INK, GOLD, GREY = "#0b5d8c", "#c8102e", "#2f7d32", "#1b1209", "#d99a00", "#777"
plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "svg.fonttype": "path", "figure.facecolor": "white", "axes.facecolor": "white", "mathtext.fontset": "dejavusans"})
def save(fig, name): fig.savefig(OUT + name, bbox_inches="tight"); plt.close(fig)
MP, MD = 938.272, 1875.613
c = 299792458.0; f = 750e6; lam = c / f
def kin(T, m):
    g = 1 + T/m; b = np.sqrt(1 - 1/g**2); return g, b, b*g

# 1. velocity, cell length and rigidity along the linac
T = np.logspace(np.log10(0.035), np.log10(25), 300)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.2))
for m, lab, col, q in [(MP, "protons (H⁺)", RED, 1), (MD, "deuterons (D⁺)", BLUE, 1)]:
    g, b, bg = kin(T, m)
    a1.semilogx(T, b*lam*1e3/2, color=col, lw=2.2, ls="--", label=f"RFQ cell βλ/2, {lab}")
    a1.semilogx(T, b*lam*1e3, color=col, lw=2.2, label=f"DTL cell βλ, {lab}")
    a2.semilogx(T, bg*m*1e6/c/q, color=col, lw=2.2, label=lab)
for x, t in [(0.035, "source"), (5, "RFQ → DTL"), (20, "target")]:
    for a in (a1, a2): a.axvline(x, color=GREY, ls=":", lw=1)
    a1.text(x*1.08, 4, t, fontsize=9, color=GREY)
a1.set_xlabel("kinetic energy T [MeV]"); a1.set_ylabel("cell length [mm]  (750 MHz)"); a1.legend(frameon=False, fontsize=9)
a1.set_title("Synchronism: cells grow with β", loc="left")
a2.set_xlabel("kinetic energy T [MeV]"); a2.set_ylabel(r"$B\rho$ [T·m]"); a2.legend(frameon=False, fontsize=9)
a2.set_title(r"Magnetic rigidity $B\rho = p/q$", loc="left")
save(fig, "cells-and-rigidity.svg")

# 2. space charge vs emittance in the envelope equation
I0 = 4*np.pi*8.854e-12*(MP*1e6*1.602e-19)*c/1.602e-19        # 4πε0 m c^3 / q  [A]  (≈ 3.13e7 A for protons)
T = np.logspace(np.log10(0.035), np.log10(20), 300); g, b, bg = kin(T, MP)
epsn, R = 0.2e-6, 2e-3
fig, ax = plt.subplots(figsize=(8.5, 4.2))
for I, col in [(1e-3, BLUE), (5e-3, GREEN), (10e-3, RED)]:
    K = 2*I/(I0*bg**3); eps = epsn/bg
    ax.loglog(T, K*R**2/eps**2, color=col, lw=2.3, label=f"I = {I*1e3:.0f} mA")
ax.axhline(1, color=INK, ls="--"); ax.text(1.2, 1.3, "space charge = emittance", fontsize=10)
ax.text(0.03, 0.06, "emittance dominated", fontsize=10, color=GREY, transform=ax.transAxes); ax.text(0.03, 0.92, "space-charge dominated", fontsize=10, color=GREY, transform=ax.transAxes)
ax.set_xlabel("proton kinetic energy T [MeV]"); ax.set_ylabel(r"$K R^2/\varepsilon^2$")
ax.set_title(r"Envelope equation $R''+kR-\frac{K}{R}-\frac{\varepsilon^2}{R^3}=0$: which term wins (R = 2 mm, $\varepsilon_n$ = 0.2 mm·mrad)", loc="left", fontsize=11)
ax.legend(frameon=False)
save(fig, "space-charge.svg")

# 3. electric (RFQ) vs magnetic quadrupole focusing at low velocity
T = np.logspace(np.log10(0.035), np.log10(20), 300); g, b, bg = kin(T, MP)
p = bg*MP*1e6*1.602e-19/c; v = b*c; q = 1.602e-19
V, a = 50e3, 2e-3; Eprime = V/a**2           # vane voltage 50 kV, aperture 2 mm
k_el = q*Eprime/(p*v); k_mag = q*100/p        # magnetic quad 100 T/m
fig, ax = plt.subplots(figsize=(8, 4))
ax.loglog(T, k_el, color=GOLD, lw=2.5, label="electric quadrupole (RFQ vanes: V = 50 kV, a = 2 mm)")
ax.loglog(T, k_mag, color=BLUE, lw=2.5, label="magnetic quadrupole, G = 100 T/m")
ax.set_xlabel("proton kinetic energy T [MeV]"); ax.set_ylabel(r"focusing strength $k$ [m$^{-2}$]")
ax.set_title(r"Why the RFQ focuses electrically: $k_E\propto 1/\beta^2$, $k_B\propto 1/\beta$", loc="left")
ax.legend(frameon=False, fontsize=9)
save(fig, "electric-vs-magnetic.svg")

# 4. 177Lu by the indirect route 176Yb(d,p)177Yb -> 177Lu
lY, lL = np.log(2)/1.911, np.log(2)/(6.647*24)          # per hour
t_irr = 8.0; t = np.linspace(0, 72, 1500)
NY = np.where(t <= t_irr, (1-np.exp(-lY*t))/lY, (1-np.exp(-lY*t_irr))/lY*np.exp(-lY*(t-t_irr)))
NL = np.zeros_like(t); dt = t[1]-t[0]
for i in range(1, len(t)): NL[i] = NL[i-1] + (lY*NY[i-1] - lL*NL[i-1])*dt
AY, AL = lY*NY, lL*NL
fig, ax = plt.subplots(figsize=(8.5, 4))
ax.semilogy(t, AY/AY.max(), color=BLUE, lw=2.3, label="¹⁷⁷Yb activity (T½ 1.9 h)")
ax.semilogy(t, AL/AY.max(), color=RED, lw=2.3, label="¹⁷⁷Lu activity (T½ 6.65 d)")
ax.set_ylim(1e-3, 2)
ax.axvspan(0, t_irr, color=GOLD, alpha=.15); ax.text(0.5, 1.2, "irradiation", fontsize=10)
tm = t[np.argmax(AL)]; ax.annotate(f"¹⁷⁷Lu maximum ≈ {tm-t_irr:.0f} h after EOB", (tm, AL.max()/AY.max()), (tm+10, AL.max()/AY.max()*4), arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("time [h]"); ax.set_ylabel("activity (relative to ¹⁷⁷Yb at EOB)")
ax.set_title("Indirect route ¹⁷⁶Yb(d,p)¹⁷⁷Yb → β⁻ → ¹⁷⁷Lu (8 h irradiation)", loc="left", fontsize=12)
ax.legend(frameon=False, loc="lower right")
save(fig, "lu177-bateman.svg")
print("ok", I0)
