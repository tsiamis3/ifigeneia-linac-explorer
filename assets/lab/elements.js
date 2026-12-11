// elements.js — the beamline elements of the Lab.
//
// To ADD AN ELEMENT TYPE: write a class extending Element with
//   static type, static label, static params (the editable fields), and pieces(beam),
// then register it with Elements.register(MyClass). Nothing else needs to change:
// the UI builds its editor from `params`, the tracker only calls pieces().
//
// pieces(beam) returns the element cut into slices, each { len, mx, my, dT },
// where mx/my are 3×3 matrices (u, u', δ) evaluated at the beam's CURRENT energy.

(function (root) {
  const { Mat3 } = (typeof module !== 'undefined') ? require('./physics.js') : root.Physics;
  const SLICE = 0.02;   // max slice length for smooth plots [m]
  const deg = Math.PI / 180;

  class Element {
    static type = 'element';
    static label = 'Element';
    static params = [];                 // [{ key, label, unit, default, step, min, max }]
    static color = '#888';
    constructor(values = {}) {
      this.type = this.constructor.type;
      this.name = values.name || this.constructor.label;
      for (const p of this.constructor.params) this[p.key] = values[p.key] ?? p.default;
    }
    get length() { return this.L || 0; }
    toJSON() {
      const o = { type: this.type, name: this.name };
      for (const p of this.constructor.params) o[p.key] = this[p.key];
      return o;
    }
    nSlices() { return Math.max(1, Math.ceil(this.length / SLICE)); }
    // Derived numbers shown under the element in the editor: [{ label, value, unit }]
    info(beam) { return []; }
  }

  class Drift extends Element {
    static type = 'drift';
    static matrixTeX = String.raw`M_x = M_y = \begin{pmatrix}1 & L & 0\\ 0 & 1 & 0\\ 0 & 0 & 1\end{pmatrix}`;
    static explain = 'Free flight: the position changes by L·u′, the angle does not change.';
    static label = 'Drift';
    static color = '#9aa5b1';
    static params = [{ key: 'L', label: 'Length', unit: 'm', default: 0.5, step: 0.05, min: 0 }];
    pieces() {
      const n = this.nSlices(), l = this.L / n, M = Mat3.body(0, l);
      return Array.from({ length: n }, () => ({ len: l, mx: M, my: M, dT: 0 }));
    }
  }

  class Quadrupole extends Element {
    static type = 'quad';
    static matrixTeX = String.raw`k = \frac{q\,G}{p},\ \phi = \sqrt{|k|}L:\quad M_{\text{foc}} = \begin{pmatrix}\cos\phi & \frac{\sin\phi}{\sqrt{|k|}} & 0\\ -\sqrt{|k|}\sin\phi & \cos\phi & 0\\ 0&0&1\end{pmatrix},\ \ M_{\text{defoc}} = \begin{pmatrix}\cosh\phi & \frac{\sinh\phi}{\sqrt{|k|}} & 0\\ \sqrt{|k|}\sinh\phi & \cosh\phi & 0\\ 0&0&1\end{pmatrix}`;
    static explain = 'Thick quadrupole. k > 0 focuses in x and defocuses in y (and vice versa). k = G/Bρ is evaluated at the beam energy at this element, so the same gradient focuses less at higher energy.';
    static label = 'Quadrupole';
    static color = '#c8102e';
    static params = [
      { key: 'L', label: 'Length', unit: 'm', default: 0.1, step: 0.01, min: 0.001 },
      { key: 'G', label: 'Gradient (+ focuses x)', unit: 'T/m', default: 10, step: 0.5 },
      { key: 'R', label: 'Aperture radius', unit: 'mm', default: 15, step: 1, min: 1 },
    ];
    k(beam) { return beam.chargeSign * this.G / beam.Brho; }     // normalised strength [m⁻²]
    pieces(beam) {
      const k = this.k(beam), n = this.nSlices(), l = this.L / n;
      const mx = Mat3.body(k, l), my = Mat3.body(-k, l);
      return Array.from({ length: n }, () => ({ len: l, mx, my, dT: 0 }));
    }
    info(beam) {
      const k = this.k(beam);
      return [
        { label: 'k', value: k, unit: 'm⁻²' },
        { label: 'f (thin)', value: 1 / (k * this.L), unit: 'm' },
        { label: 'pole-tip field', value: Math.abs(this.G) * this.R * 1e-3, unit: 'T', warn: Math.abs(this.G) * this.R * 1e-3 > 1.0 ? 'above ~1 T: warm iron quads saturate' : '' },
      ];
    }
  }

  class Dipole extends Element {
    static type = 'dipole';
    static matrixTeX = String.raw`\theta = L/\rho:\ \ M_x = E(e_2)\begin{pmatrix}\cos\theta & \rho\sin\theta & \rho(1-\cos\theta)\\ -\frac{\sin\theta}{\rho} & \cos\theta & \sin\theta\\ 0&0&1\end{pmatrix}E(e_1),\quad E(e) = \begin{pmatrix}1&0&0\\ \frac{\tan e}{\rho}&1&0\\0&0&1\end{pmatrix}`;
    static explain = 'Sector dipole with optional edge angles (rectangular dipole: e₁ = e₂ = θ/2). The third column creates dispersion. In y the body is a drift and each edge gives the opposite kick, −tan(e)/ρ (vertical focusing).';
    static label = 'Dipole';
    static color = '#0b5d8c';
    static params = [
      { key: 'L', label: 'Arc length', unit: 'm', default: 0.5, step: 0.05, min: 0.001 },
      { key: 'angle', label: 'Bending angle', unit: 'deg', default: 15, step: 1 },
      { key: 'e1', label: 'Entrance edge angle', unit: 'deg', default: 0, step: 1 },
      { key: 'e2', label: 'Exit edge angle', unit: 'deg', default: 0, step: 1 },
    ];
    h() { return (this.angle * deg) / this.L; }                  // curvature 1/ρ
    pieces() {
      const h = this.h(), n = this.nSlices(), l = this.L / n;
      const mx = Mat3.body(h * h, l, h), my = Mat3.body(0, l);
      const edge = e => ({ len: 0, mx: Mat3.thinKick(-h * Math.tan(e * deg)), my: Mat3.thinKick(h * Math.tan(e * deg)), dT: 0 });
      const body = Array.from({ length: n }, () => ({ len: l, mx, my, dT: 0 }));
      return [edge(this.e1), ...body, edge(this.e2)];
    }
    info(beam) {
      const h = this.h(), B = h * beam.Brho;
      return [
        { label: 'ρ', value: h ? 1 / h : Infinity, unit: 'm' },
        { label: 'field B', value: B, unit: 'T', warn: Math.abs(B) > 1.8 ? 'above ~1.8 T: needs superconducting magnet' : '' },
      ];
    }
  }

  class RFGap extends Element {
    static type = 'rfgap';
    static matrixTeX = String.raw`\Delta W = |Z|\,V_0\,T\cos\phi,\quad r = \frac{p_0}{p_1}:\quad M_x = M_y = \begin{pmatrix}1&0&0\\0&r&0\\0&0&r\end{pmatrix},\quad \det M = r^2`;
    static explain = 'Thin accelerating gap. The position does not change, but the angle u′ = p_u/p shrinks because p grows (adiabatic damping). The absolute momentum spread is kept, so δ also scales with r. det M = r² < 1: the geometric emittance shrinks, the normalised one (βγε) stays constant. RF defocusing is not modelled.';
    static label = 'RF gap';
    static color = '#f2b705';
    static params = [
      { key: 'V', label: 'Gap voltage V₀', unit: 'MV', default: 0.5, step: 0.05 },
      { key: 'phase', label: 'Phase φ (0 = crest)', unit: 'deg', default: -30, step: 5 },
      { key: 'TTF', label: 'Transit-time factor T', unit: '', default: 0.8, step: 0.05, min: 0, max: 1 },
    ];
    dT(beam) { return Math.abs(beam.particle.Z) * this.V * this.TTF * Math.cos(this.phase * deg); }
    pieces(beam) {
      const I = Mat3.I();
      return [{ len: 0, mx: I, my: I, dT: this.dT(beam) }];
    }
    info(beam) {
      return [{ label: 'ΔW', value: this.dT(beam), unit: 'MeV' }];
    }
  }

  class Screen extends Element {
    static type = 'screen';
    static matrixTeX = String.raw`M_x = M_y = I`;
    static explain = 'A monitor does not change the beam. It marks where a profile monitor would measure σx, σy.';
    static label = 'Screen / monitor';
    static color = '#2f7d32';
    static params = [];
    pieces() { const I = Mat3.I(); return [{ len: 0, mx: I, my: I, dT: 0 }]; }
    info(beam) {
      return [
        { label: 'σx (what a screen shows)', value: beam.sigma('x') * 1e3, unit: 'mm' },
        { label: 'σy', value: beam.sigma('y') * 1e3, unit: 'mm' },
      ];
    }
  }

  const Elements = {
    types: {},
    register(cls) { Elements.types[cls.type] = cls; },
    create(json) {
      const cls = Elements.types[json.type];
      if (!cls) throw new Error('Unknown element type "' + json.type + '"');
      return new cls(json);
    },
    Element,
  };
  [Drift, Quadrupole, Dipole, RFGap, Screen].forEach(c => Elements.register(c));

  if (typeof module !== 'undefined') module.exports = Elements; else root.Elements = Elements;
})(typeof window !== 'undefined' ? window : globalThis);
