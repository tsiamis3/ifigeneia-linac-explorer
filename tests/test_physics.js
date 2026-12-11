const P = require(__dirname + '/../assets/lab/physics.js');
const E = require(__dirname + '/../assets/lab/elements.js');
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
const close = (a, b, tol = 1e-6) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));

// kinematics: LHC
const lhc = new P.Beam({ T: 7000e3 - 938.272 });
ok(close(lhc.Brho, 23349.5, 1e-4), 'LHC Brho ' + lhc.Brho.toFixed(1));
const b10 = new P.Beam({ T: 10, current: 1e-3 });
ok(close(b10.power, 1e4), 'power 10 MeV 1 mA = ' + b10.power);
ok(close(b10.flux, 6.2415e15, 1e-4), 'flux ' + b10.flux.toExponential(4));

// drift: beta parabola from waist
const beam = new P.Beam({ T: 10, x: { beta: 2, alpha: 0 }, y: { beta: 2, alpha: 0 } });
const tr = new P.Tracker([E.create({ type: 'drift', L: 2 })]);
const r = tr.run(beam);
ok(close(r.exit.betx, 2 + 4 / 2), 'drift beta = beta*+s^2/beta* -> ' + r.exit.betx);
ok(close(r.exit.mux, Math.atan(1)), 'drift phase advance atan(L/beta*) ' + r.exit.mux);
ok(close(r.exit.epsx, beam.x.eps), 'emittance conserved in drift');

// FODO thick vs periodic, compare thin-lens formula with short quads
const brho = b10.Brho, f = 1.0, Lq = 0.01, Ld = 1.0;
const G = 1 / (f * Lq) * brho;
const cell = [
  { type: 'quad', L: Lq / 2, G }, { type: 'drift', L: Ld - Lq / 2 - Lq / 2 },
  { type: 'quad', L: Lq, G: -G }, { type: 'drift', L: Ld - Lq / 2 - Lq / 2 },
  { type: 'quad', L: Lq / 2, G }].map(E.create);
const t2 = new P.Tracker(cell);
const one = t2.oneTurn(b10);
const per = P.periodic(one.Mx);
const mu = 2 * Math.asin(Ld / (2 * f));
const bplus = 2 * Ld * (1 + Math.sin(mu / 2)) / Math.sin(mu);
ok(close(per.mu, mu, 5e-3), 'FODO mu ' + (per.mu*180/Math.PI).toFixed(3) + ' vs ' + (mu*180/Math.PI).toFixed(3));
ok(close(per.beta, bplus, 5e-3), 'FODO beta+ ' + per.beta.toFixed(4) + ' vs ' + bplus.toFixed(4));
// matched beam stays matched
const mb = new P.Beam({ T: 10, x: { beta: per.beta, alpha: per.alpha }, y: (()=>{const q=P.periodic(one.My);return {beta:q.beta,alpha:q.alpha};})() });
const rr = t2.run(mb);
ok(close(rr.exit.betx, per.beta, 1e-6) && close(rr.exit.alfx + 1, per.alpha + 1, 1e-6), 'matched beta periodic');
ok(close(rr.exit.mux, per.mu, 1e-6), 'accumulated phase = periodic mu');

// sector dipole dispersion
const th = 20 * Math.PI / 180, L = 1, rho = L / th;
const d = new P.Tracker([E.create({ type: 'dipole', L, angle: 20 })]).run(new P.Beam({ T: 10 }));
ok(close(d.exit.Dx, rho * (1 - Math.cos(th))) && close(d.exit.Dpx, Math.sin(th)), 'sector bend D,Dp ' + d.exit.Dx.toFixed(5));
// det = 1
const M = P.Mat3.body(3.2, 0.4, 0.1);
ok(close(M[0][0]*M[1][1]-M[0][1]*M[1][0], 1), 'det quad matrix = 1');

// RF: adiabatic damping, eps_n conserved, sigma unchanged at gap
const bb = new P.Beam({ T: 3, epsNx: 1e-6, x: { beta: 1, alpha: 0 } });
const rf = new P.Tracker([E.create({ type: 'rfgap', V: 2, phase: 0, TTF: 1 })]).run(bb);
ok(close(rf.exit.T, 5), 'RF energy gain');
ok(close(rf.exit.epsNx, 1e-6), 'eps_n conserved through RF: ' + rf.exit.epsNx);
ok(rf.exit.epsx < bb.x.eps, 'geometric eps damped ' + (rf.exit.epsx/bb.x.eps).toFixed(4) + ' = p0/p1 ' + (bb.p/rf.beam.p).toFixed(4));
ok(close(rf.exit.sigx, bb.sigma('x')), 'size unchanged at thin gap');

// element matrix reproduces the tracked beam matrix: Σout = M Σin Mᵀ (also through RF and dispersion)
for (const spec of [{ type: 'quad', L: 0.2, G: 12 }, { type: 'dipole', L: 0.6, angle: 22.5, e1: 11.25, e2: 11.25 }, { type: 'rfgap', V: 1.5, phase: -20, TTF: 0.8 }]) {
  const bin = new P.Beam({ T: 5, sigmaDelta: 2e-3, x: { beta: 2, alpha: 0.3, D: 0.1, Dp: 0.05 }, y: { beta: 1, alpha: -0.2 } });
  const el = E.create(spec), tr = new P.Tracker([el]);
  const { Mx, My, beamOut } = tr.elementMatrices(el, bin);
  let err = 0;
  for (const [M, pl] of [[Mx, 'x'], [My, 'y']]) {
    const pred = P.Mat3.sandwich(M, bin[pl].sigma3(bin.sigmaDelta)), got = beamOut[pl].sigma3(beamOut.sigmaDelta);
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) err = Math.max(err, Math.abs(pred[i][j] - got[i][j]) / (Math.abs(got[i][j]) + 1e-12));
  }
  ok(err < 1e-9, spec.type + ': Σout = M Σin Mᵀ (rel. err ' + err.toExponential(1) + ')');
}
