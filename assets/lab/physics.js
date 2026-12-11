// physics.js — beam physics core of the Beamline Lab. NO DOM code here, so it can be
// tested with node and reused by any UI. Units: lengths m, angles rad, energies MeV,
// fields T, gradients T/m, current A. Emittances internally in m·rad (rms, geometric).
//
// Structure (each piece is replaceable on its own):
//   Particle  — species: rest mass, charge state
//   Beam      — the state of the beam at one point: energy, Twiss/sigma per plane, dispersion
//   Mat3      — 3×3 matrix helpers (x, x', δ)
//   Tracker   — pushes a Beam through a list of elements (see elements.js) and records it

(function (root) {
  const C_LIGHT = 299792458;          // m/s
  const E_CHARGE = 1.602176634e-19;   // C

  // ---------- Particle ----------
  class Particle {
    constructor({ name = 'proton', mass = 938.27208816, Z = 1, A = 1 } = {}) {
      this.name = name; this.mass = mass; this.Z = Z; this.A = A;
    }
    static get presets() {
      return {
        proton:   { name: 'proton',   mass: 938.27208816, Z: 1,  A: 1 },
        hminus:   { name: 'H⁻',       mass: 939.29427,    Z: -1, A: 1 },
        deuteron: { name: 'deuteron', mass: 1875.61294,   Z: 1,  A: 2 },
        alpha:    { name: 'alpha',    mass: 3727.3794,    Z: 2,  A: 4 },
        electron: { name: 'electron', mass: 0.51099895,   Z: -1, A: 0 },
      };
    }
  }

  // ---------- 3×3 matrices acting on (u, u', δ) ----------
  const Mat3 = {
    I() { return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; },
    mul(A, B) {
      const R = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++)
        for (let k = 0; k < 3; k++) R[i][j] += A[i][k] * B[k][j];
      return R;
    },
    // Pure focusing element of strength K (m⁻²) and length L, with optional curvature h=1/ρ
    // (combined-function / sector dipole). Covers drift (K=0,h=0), quad, sector bend.
    // Equation: u'' + K u = h δ.
    body(K, L, h = 0) {
      let C, S, Cp, Sp;
      if (Math.abs(K) < 1e-12) { C = 1; S = L; Cp = 0; Sp = 1; }
      else if (K > 0) { const w = Math.sqrt(K), p = w * L; C = Math.cos(p); S = Math.sin(p) / w; Cp = -w * Math.sin(p); Sp = Math.cos(p); }
      else { const w = Math.sqrt(-K), p = w * L; C = Math.cosh(p); S = Math.sinh(p) / w; Cp = w * Math.sinh(p); Sp = Math.cosh(p); }
      // dispersion column: particular solution of u'' + K u = h
      let D, Dp;
      if (h === 0) { D = 0; Dp = 0; }
      else if (Math.abs(K) < 1e-12) { D = h * L * L / 2; Dp = h * L; }
      else { D = h * (1 - C) / K; Dp = h * S; }
      return [[C, S, D], [Cp, Sp, Dp], [0, 0, 1]];
    },
    thinKick(invF) { return [[1, 0, 0], [-invF, 1, 0], [0, 0, 1]]; },
    T(A) { return A[0].map((_, j) => A.map(r => r[j])); },
    det(A) {
      return A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0]) + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]);
    },
    // Σ1 = M Σ0 Mᵀ
    sandwich(M, S) { return Mat3.mul(Mat3.mul(M, S), Mat3.T(M)); },
    // Effective matrix of an energy change p0 -> p1: x unchanged, x' and δ scale by r = p0/p1
    // (adiabatic damping; absolute momentum spread kept). det = r² < 1 when accelerating.
    accel(r) { return [[1, 0, 0], [0, r, 0], [0, 0, r]]; },
  };

  // ---------- Beam ----------
  // One transverse plane: 2×2 betatron sigma matrix [[s11,s12],[s12,s22]] plus dispersion (D, D').
  class Plane {
    constructor({ beta = 1, alpha = 0, eps = 1e-6, D = 0, Dp = 0 } = {}) {
      this.s11 = eps * beta; this.s12 = -eps * alpha; this.s22 = eps * (1 + alpha * alpha) / beta;
      this.D = D; this.Dp = Dp;
    }
    get eps() { return Math.sqrt(Math.max(this.s11 * this.s22 - this.s12 * this.s12, 0)); }
    get beta() { return this.s11 / this.eps; }
    get alpha() { return -this.s12 / this.eps; }
    get gamma() { return this.s22 / this.eps; }
    clone() { const p = Object.create(Plane.prototype); Object.assign(p, this); return p; }
    // Full beam (sigma) matrix in (u, u', δ): betatron part + dispersion part.
    sigma3(sd) {
      const v = sd * sd, D = this.D, Dp = this.Dp;
      return [
        [this.s11 + D * D * v, this.s12 + D * Dp * v, D * v],
        [this.s12 + D * Dp * v, this.s22 + Dp * Dp * v, Dp * v],
        [D * v, Dp * v, v],
      ];
    }
    // Apply a 3×3 transfer matrix: sigma -> M Σ Mᵀ (2×2 part), dispersion -> M (D, D', 1).
    transport(M) {
      const a = M[0][0], b = M[0][1], c = M[1][0], d = M[1][1];
      const { s11, s12, s22 } = this;
      this.s11 = a * a * s11 + 2 * a * b * s12 + b * b * s22;
      this.s12 = a * c * s11 + (a * d + b * c) * s12 + b * d * s22;
      this.s22 = c * c * s11 + 2 * c * d * s12 + d * d * s22;
      const D = a * this.D + b * this.Dp + M[0][2];
      const Dp = c * this.D + d * this.Dp + M[1][2];
      this.D = D; this.Dp = Dp;
    }
  }

  class Beam {
    // T: kinetic energy [MeV]; current: average current [A]; epsNx/epsNy: normalised rms emittance [m·rad]
    constructor({ particle = new Particle(), T = 10, current = 1e-3, x = {}, y = {}, epsNx = 1e-6, epsNy = 1e-6, sigmaDelta = 1e-3 } = {}) {
      this.particle = particle;
      this.T = T;
      this.current = current;
      this.sigmaDelta = sigmaDelta;
      const bg = this.betagamma;
      this.x = new Plane({ ...x, eps: epsNx / bg });
      this.y = new Plane({ ...y, eps: epsNy / bg });
    }
    clone() {
      const b = Object.create(Beam.prototype);
      Object.assign(b, this);
      b.x = this.x.clone(); b.y = this.y.clone();
      return b;
    }
    // --- derived kinematics ---
    get gamma() { return 1 + this.T / this.particle.mass; }
    get betaRel() { return Math.sqrt(1 - 1 / (this.gamma * this.gamma)); }
    get betagamma() { return this.betaRel * this.gamma; }
    get p() { return this.betagamma * this.particle.mass; }                       // MeV/c
    get Brho() { return this.p * 1e6 / C_LIGHT / Math.abs(this.particle.Z); }     // T·m (magnitude)
    get chargeSign() { return Math.sign(this.particle.Z) || 1; }
    get velocity() { return this.betaRel * C_LIGHT; }
    // --- intensity ---
    get flux() { return this.current / (Math.abs(this.particle.Z) * E_CHARGE); }   // particles/s
    get power() { return this.current * this.T * 1e6 / Math.abs(this.particle.Z); } // W
    // --- sizes ---
    epsN(plane) { return this[plane].eps * this.betagamma; }
    sigma(plane) { const P = this[plane]; return Math.sqrt(P.s11 + P.D * P.D * this.sigmaDelta * this.sigmaDelta); }
    sigmaPrime(plane) { const P = this[plane]; return Math.sqrt(P.s22 + P.Dp * P.Dp * this.sigmaDelta * this.sigmaDelta); }

    // Change of energy in an RF gap. Transverse: x unchanged, x' scaled by p0/p1 (adiabatic damping).
    // Longitudinal: absolute momentum spread kept → δ scales by p0/p1, so D scales by p1/p0
    // and the dispersive size D·σδ is unchanged.
    accelerate(dT) {
      const p0 = this.p;
      this.T = Math.max(this.T + dT, 1e-9);
      const r = p0 / this.p;
      for (const P of [this.x, this.y]) {
        P.s12 *= r; P.s22 *= r * r;
        P.D /= r;
      }
      this.sigmaDelta *= r;
    }
  }

  // ---------- Periodic (matched) solution of a one-pass 3×3 matrix ----------
  function periodic(M) {
    const cosmu = (M[0][0] + M[1][1]) / 2;
    const trace = 2 * cosmu;
    if (Math.abs(cosmu) >= 1) return { stable: false, trace };
    let mu = Math.acos(cosmu);
    if (M[0][1] < 0) mu = 2 * Math.PI - mu;                  // sign of sin μ follows M12
    const s = Math.sin(mu);
    const beta = M[0][1] / s;
    const alpha = (M[0][0] - M[1][1]) / (2 * s);
    // periodic dispersion: (I - M2) (D,D') = (M13, M23)
    const a = 1 - M[0][0], b = -M[0][1], c = -M[1][0], d = 1 - M[1][1];
    const det = a * d - b * c;
    const D = (d * M[0][2] - b * M[1][2]) / det;
    const Dp = (-c * M[0][2] + a * M[1][2]) / det;
    return { stable: true, trace, mu, tune: mu / (2 * Math.PI), beta, alpha, D, Dp };
  }

  // ---------- Tracker ----------
  // elements: array of element objects (elements.js) exposing pieces(beam) ->
  //   [{ len, mx, my, dT }]  (dT = energy change applied AFTER the matrices of that piece)
  class Tracker {
    constructor(elements) { this.elements = elements; }

    // One-pass matrices (no energy change allowed) — used for the periodic solution.
    oneTurn(beam) {
      let Mx = Mat3.I(), My = Mat3.I();
      const b = beam.clone();
      for (const el of this.elements) for (const pc of el.pieces(b)) {
        if (pc.dT) return null;                    // not a fixed-energy cell
        Mx = Mat3.mul(pc.mx, Mx); My = Mat3.mul(pc.my, My);
      }
      return { Mx, My };
    }

    // Total 3×3 matrices of ONE element for the given incoming beam, plus the beam before/after.
    // Energy changes are included as Mat3.accel(p0/p1), so Σout = M Σin Mᵀ holds exactly.
    elementMatrices(el, beamIn) {
      const b = beamIn.clone();
      let Mx = Mat3.I(), My = Mat3.I();
      for (const pc of el.pieces(b)) {
        b.x.transport(pc.mx); b.y.transport(pc.my);
        Mx = Mat3.mul(pc.mx, Mx); My = Mat3.mul(pc.my, My);
        if (pc.dT) {
          const p0 = b.p; b.accelerate(pc.dT); const A = Mat3.accel(p0 / b.p);
          Mx = Mat3.mul(A, Mx); My = Mat3.mul(A, My);
        }
      }
      return { Mx, My, beamIn: beamIn.clone(), beamOut: b };
    }

    run(beam0) {
      const beam = beam0.clone();
      const samples = [];      // fine samples for plotting
      const rows = [];         // one per element (state at its exit)
      let s = 0, psiX = 0, psiY = 0;
      const record = (el, idx) => samples.push(this.snapshot(beam, s, psiX, psiY, el, idx));
      record(null, -1);
      const entry = this.snapshot(beam, 0, 0, 0, null, -1);
      const entryBeams = [];   // beam state at the entrance of each element (for element info)
      this.elements.forEach((el, idx) => {
        entryBeams.push(beam.clone());
        const s0 = s;
        for (const pc of el.pieces(beam)) {
          psiX += phaseAdvance(beam.x, pc.mx);
          psiY += phaseAdvance(beam.y, pc.my);
          beam.x.transport(pc.mx);
          beam.y.transport(pc.my);
          if (pc.dT) beam.accelerate(pc.dT);
          s += pc.len;
          record(el, idx);
        }
        rows.push({ ...this.snapshot(beam, s, psiX, psiY, el, idx), s0 });
      });
      return { entry, exit: rows.length ? rows[rows.length - 1] : entry, rows, samples, beam, entryBeams };
    }

    snapshot(b, s, psiX, psiY, el, idx) {
      return {
        s, idx, name: el ? el.name : 'start', type: el ? el.type : 'start',
        T: b.T, gamma: b.gamma, betaRel: b.betaRel, betagamma: b.betagamma, p: b.p, Brho: b.Brho,
        current: b.current, flux: b.flux, power: b.power, sigmaDelta: b.sigmaDelta,
        betx: b.x.beta, alfx: b.x.alpha, epsx: b.x.eps, epsNx: b.epsN('x'), Dx: b.x.D, Dpx: b.x.Dp,
        bety: b.y.beta, alfy: b.y.alpha, epsy: b.y.eps, epsNy: b.epsN('y'), Dy: b.y.D, Dpy: b.y.Dp,
        sigx: b.sigma('x'), sigy: b.sigma('y'), sigpx: b.sigmaPrime('x'), sigpy: b.sigmaPrime('y'),
        mux: psiX, muy: psiY,
      };
    }
  }

  // Betatron phase advance through matrix M starting from the Twiss of plane P.
  function phaseAdvance(P, M) {
    return Math.atan2(M[0][1], P.beta * M[0][0] - P.alpha * M[0][1]);
  }

  const Physics = { C_LIGHT, E_CHARGE, Particle, Plane, Beam, Mat3, Tracker, periodic, phaseAdvance };
  if (typeof module !== 'undefined') module.exports = Physics; else root.Physics = Physics;
})(typeof window !== 'undefined' ? window : globalThis);
