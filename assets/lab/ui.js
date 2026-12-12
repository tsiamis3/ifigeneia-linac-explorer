// ui.js — the Lab's user interface. Talks to physics.js (Beam, Tracker) and elements.js
// (element registry) only through their public classes, so either side can change freely.
// Registered as the site view "lab": <section data-view="lab"></section>.

(function () {
  const { Beam, Particle, Tracker, periodic } = window.Physics;
  const { LinePlot, PhasePlot } = window.LabPlot;

  // Beam input fields: key, label, unit, step. Values in these display units are
  // converted in LabUI.makeBeam().
  const BEAM_FIELDS = [
    { key: 'T', label: 'Kinetic energy T', unit: 'MeV', step: 0.5, min: 1e-6 },
    { key: 'current', label: 'Average current I', unit: 'mA', step: 0.1, min: 0 },
    { key: 'epsNx', label: 'Norm. rms emittance εn,x', unit: 'mm·mrad', step: 0.05, min: 1e-9 },
    { key: 'epsNy', label: 'Norm. rms emittance εn,y', unit: 'mm·mrad', step: 0.05, min: 1e-9 },
    { key: 'sigmaDelta', label: 'Momentum spread σδ', unit: '‰', step: 0.1, min: 0 },
  ];
  const TWISS_FIELDS = [
    { key: 'betx', label: 'βx', unit: 'm', step: 0.1, min: 1e-6 },
    { key: 'alfx', label: 'αx', unit: '', step: 0.1 },
    { key: 'bety', label: 'βy', unit: 'm', step: 0.1, min: 1e-6 },
    { key: 'alfy', label: 'αy', unit: '', step: 0.1 },
    { key: 'Dx', label: 'Dx', unit: 'm', step: 0.01 },
    { key: 'Dpx', label: 'D′x', unit: '', step: 0.01 },
  ];
  const TABLE_COLS = [
    ['name', 'Element', null], ['s', 's [m]', 1], ['T', 'T [MeV]', 1], ['betx', 'βx [m]', 1], ['alfx', 'αx', 1],
    ['bety', 'βy [m]', 1], ['alfy', 'αy', 1], ['Dx', 'Dx [m]', 1], ['sigx', 'σx [mm]', 1e3], ['sigy', 'σy [mm]', 1e3],
    ['mux', 'μx [°]', 180 / Math.PI], ['muy', 'μy [°]', 180 / Math.PI],
  ];

  const fmt = (v, d = 4, exp = false) => {
    if (v === Infinity || v === -Infinity) return '∞';
    if (!isFinite(v)) return '—';
    if (exp) return v.toExponential(3);
    if (v !== 0 && (Math.abs(v) < 1e-3 || Math.abs(v) >= 1e6)) return v.toExponential(3);
    return (+v.toPrecision(d)).toString();
  };

  class LabUI {
    constructor(root, S, presets, outputs) {
      this.root = root; this.S = S; this.presets = presets; this.outputs = outputs;
      this.selected = 0;
    }

    // ---------- state ----------
    load(preset) {
      this.preset = preset;
      this.spec = { particle: 'proton', mass: 938.272, Z: 1, nsigma: 3, pipeR: 20, ...structuredClone(preset.beam) };
      this.elements = preset.elements.map(e => window.Elements.create(e));
      this.selected = Math.min(this.selected, this.elements.length - 1);
      this.renderControls();
      this.update();
    }
    particle() {
      if (this.spec.particle === 'custom') return new Particle({ name: 'custom', mass: +this.spec.mass, Z: +this.spec.Z });
      return new Particle(Particle.presets[this.spec.particle]);
    }
    makeBeam(tw = this.spec) {
      return new Beam({
        particle: this.particle(), T: +this.spec.T, current: this.spec.current * 1e-3,
        epsNx: this.spec.epsNx * 1e-6, epsNy: this.spec.epsNy * 1e-6, sigmaDelta: this.spec.sigmaDelta * 1e-3,
        x: { beta: +tw.betx, alpha: +tw.alfx, D: +tw.Dx, Dp: +tw.Dpx },
        y: { beta: +tw.bety, alpha: +tw.alfy, D: 0, Dp: 0 },
      });
    }
    exportJSON() {
      return { beam: this.spec, elements: this.elements.map(e => e.toJSON()) };
    }

    // ---------- layout ----------
    mount() {
      const opts = this.presets.map((p, i) => '<option value="' + i + '">' + this.S.esc(p.name) + '</option>').join('');
      this.root.innerHTML =
        '<div class="lab">' +
          '<div class="panel">' +
            '<div class="field wide"><label>Preset <select class="preset">' + opts + '</select></label></div>' +
            '<p class="preset-desc"></p>' +
            '<div class="row"><button class="btn act-export" type="button">Download line (JSON)</button>' +
            '<label class="btn">Load line (JSON)<input class="act-import" type="file" accept=".json" hidden></label>' +
            '<button class="btn act-reset" type="button">Reset preset</button></div>' +
          '</div>' +
          '<div class="lab-grid">' +
            '<div class="controls"></div>' +
            '<div class="results"></div>' +
          '</div>' +
        '</div>';
      const sel = this.root.querySelector('.preset');
      sel.addEventListener('change', () => { this.selected = 0; this.load(this.presets[+sel.value]); });
      this.root.querySelector('.act-reset').addEventListener('click', () => this.load(this.preset));
      this.root.querySelector('.act-export').addEventListener('click', () => {
        const blob = new Blob([JSON.stringify(this.exportJSON(), null, 1)], { type: 'application/json' });
        const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'beamline.json'; a.click();
      });
      this.root.querySelector('.act-import').addEventListener('change', async ev => {
        const f = ev.target.files[0]; if (!f) return;
        try {
          const j = JSON.parse(await f.text());
          this.load({ name: f.name, description: 'Loaded from ' + f.name, beam: j.beam, elements: j.elements });
        } catch (e) { alert('Could not read this file: ' + e.message); }
      });
      this.dialog = document.createElement('dialog');
      this.dialog.className = 'mat-dialog';
      this.dialog.innerHTML = '<form method="dialog" class="mat-close"><button class="btn" aria-label="Close">✕ Close</button></form><div class="mat-body"></div>';
      this.dialog.addEventListener('click', e => { if (e.target === this.dialog) this.dialog.close(); });   // click outside closes
      document.body.append(this.dialog);
      this.renderResultsSkeleton();
      // lab.html?preset=<id> opens a given preset (used by the IFIGENEIA notes)
      const want = new URLSearchParams(location.search).get('preset');
      const k = Math.max(0, this.presets.findIndex(p => p.id === want));
      sel.value = String(k);
      this.load(this.presets[k]);
    }

    field(f, value, cls = 'beam-in', extra = '') {
      return '<label class="field"><span>' + this.S.esc(f.label) + (f.unit ? ' <span class="muted">[' + f.unit + ']</span>' : '') + '</span>' +
        '<input type="number" class="' + cls + '" data-key="' + f.key + '" value="' + value + '"' +
        (f.step ? ' step="' + f.step + '"' : '') + (f.min !== undefined ? ' min="' + f.min + '"' : '') + (f.max !== undefined ? ' max="' + f.max + '"' : '') + extra + '></label>';
    }

    renderControls() {
      const S = this.S, sp = this.spec;
      this.root.querySelector('.preset-desc').textContent = this.preset.description || '';
      const pOpts = Object.entries(Particle.presets).map(([k, p]) => '<option value="' + k + '"' + (sp.particle === k ? ' selected' : '') + '>' + p.name + '</option>').join('') +
        '<option value="custom"' + (sp.particle === 'custom' ? ' selected' : '') + '>custom ion</option>';
      const addButtons = Object.values(window.Elements.types).map(c => '<button type="button" class="btn act-add" data-type="' + c.type + '">+ ' + S.esc(c.label) + '</button>').join('');
      const ctl = this.root.querySelector('.controls');
      ctl.innerHTML =
        '<div class="panel">' +
          '<fieldset><legend>Particle & beam</legend>' +
            '<label class="field"><span>Particle</span><select class="beam-particle">' + pOpts + '</select></label>' +
            '<div class="custom-ion"' + (sp.particle === 'custom' ? '' : ' hidden') + '>' +
              this.field({ key: 'mass', label: 'Rest mass m₀c²', unit: 'MeV', step: 1 }, sp.mass) +
              this.field({ key: 'Z', label: 'Charge state Z', unit: '', step: 1 }, sp.Z) +
            '</div>' +
            BEAM_FIELDS.map(f => this.field(f, sp[f.key])).join('') +
          '</fieldset>' +
          '<fieldset><legend>Initial optics</legend>' +
            '<label class="field"><span>Use periodic (matched) solution of the line</span><input type="checkbox" class="beam-periodic"' + (sp.periodic ? ' checked' : '') + '></label>' +
            this.field({ key: 'period', label: 'One period = first N elements (0 = whole line)', unit: 'N', step: 1, min: 0 }, sp.period ?? 0) +
            '<p class="periodic-status muted"></p>' +
            TWISS_FIELDS.map(f => this.field(f, sp[f.key], 'beam-in twiss-in')).join('') +
          '</fieldset>' +
          '<fieldset><legend>Envelope & aperture</legend>' +
            this.field({ key: 'nsigma', label: 'Envelope plotted at n·σ', unit: 'n', step: 0.5, min: 0.5 }, sp.nsigma) +
            this.field({ key: 'pipeR', label: 'Beam-pipe radius (outside quads)', unit: 'mm', step: 1, min: 1 }, sp.pipeR) +
          '</fieldset>' +
          '<fieldset><legend>Beamline</legend>' +
            '<p class="muted">New elements go after the selected one. Click an element to select it and see its phase space.</p>' +
            '<div class="row">' + addButtons + '</div>' +
            '<ol class="element-list"></ol>' +
          '</fieldset>' +
        '</div>';

      ctl.querySelector('.beam-particle').addEventListener('change', e => {
        sp.particle = e.target.value;
        ctl.querySelector('.custom-ion').hidden = sp.particle !== 'custom';
        this.update();
      });
      ctl.querySelector('.beam-periodic').addEventListener('change', e => { sp.periodic = e.target.checked; this.update(); });
      ctl.querySelectorAll('.beam-in').forEach(inp => inp.addEventListener('input', () => {
        if (inp.value === '' || !isFinite(+inp.value)) return;
        sp[inp.dataset.key] = +inp.value; this.update();
      }));
      ctl.querySelectorAll('.act-add').forEach(b => b.addEventListener('click', () => {
        const el = window.Elements.create({ type: b.dataset.type });
        this.elements.splice(this.selected + 1, 0, el);
        this.selected = Math.min(this.selected + 1, this.elements.length - 1);
        this.renderElements(); this.update();
      }));
      this.renderElements();
    }

    renderElements() {
      const S = this.S, list = this.root.querySelector('.element-list');
      list.innerHTML = this.elements.map((el, i) => {
        const cls = el.constructor;
        return '<li class="element' + (i === this.selected ? ' selected' : '') + '" data-i="' + i + '" style="border-left:8px solid ' + cls.color + '">' +
          '<header><span><span class="tag">' + (i + 1) + '. ' + S.esc(cls.label) + '</span> ' +
            '<input class="el-name" value="' + S.esc(el.name) + '" aria-label="Element name" style="width:7rem"></span>' +
            '<span><button type="button" data-act="up" title="Move up">↑</button><button type="button" data-act="down" title="Move down">↓</button>' +
            '<button type="button" data-act="dup" title="Duplicate">⧉</button><button type="button" data-act="del" title="Delete">✕</button>' +
            '<button type="button" class="mat-btn" data-act="mat" title="Transfer matrices and beam matrix">M</button></span></header>' +
          '<div class="el-sum muted">' + cls.params.map(p => S.esc(p.label.split(' (')[0]) + ' ' + fmt(el[p.key]) + (p.unit ? ' ' + p.unit : '')).join(' · ') + '</div>' +
          '<div class="el-edit">' + cls.params.map(p => this.field(p, el[p.key], 'el-in')).join('') + '</div>' +
          '<div class="el-info muted"></div>' +
        '</li>';
      }).join('');
      list.querySelectorAll('.element').forEach(li => {
        const i = +li.dataset.i, el = this.elements[i], cls = el.constructor;
        li.addEventListener('click', ev => {
          if (ev.target.closest('input,button')) return;
          if (this.selected === i) return;
          this.selected = i;
          this.renderElements(); this.update();
        });
        li.querySelector('.el-name').addEventListener('input', e => { el.name = e.target.value; this.update(); });
        li.querySelectorAll('.el-in').forEach(inp => inp.addEventListener('input', () => {
          if (inp.value === '' || !isFinite(+inp.value)) return;
          el[inp.dataset.key] = +inp.value; this.update();
          li.querySelector('.el-sum').textContent = cls.params.map(p => p.label.split(' (')[0] + ' ' + fmt(el[p.key]) + (p.unit ? ' ' + p.unit : '')).join(' · ');
        }));
        li.querySelectorAll('[data-act]').forEach(b => b.addEventListener('click', () => {
          const a = b.dataset.act, E = this.elements;
          if (a === 'up' && i > 0) { [E[i - 1], E[i]] = [E[i], E[i - 1]]; this.selected = i - 1; }
          if (a === 'down' && i < E.length - 1) { [E[i + 1], E[i]] = [E[i], E[i + 1]]; this.selected = i + 1; }
          if (a === 'dup') { E.splice(i + 1, 0, window.Elements.create(el.toJSON())); this.selected = i + 1; }
          if (a === 'mat') { this.showMatrices(i); return; }
          if (a === 'del' && E.length > 1) { E.splice(i, 1); this.selected = Math.max(0, i - 1); }
          this.renderElements(); this.update();
        }));
      });
    }

    renderResultsSkeleton() {
      const box = (cls, title, legend) =>
        '<div class="plot-box"><h3>' + title + '</h3>' + (legend || '') + '<canvas class="' + cls + '"></canvas></div>';
      const lg = items => '<div class="legend">' + items.map(([t, v]) => '<span style="color:var(' + v + ')">' + t + '</span>').join('') + '</div>';
      this.root.querySelector('.results').innerHTML =
        '<div class="panel">' +
          '<div class="checks"></div>' +
          box('cv-beta', 'Beta functions', lg([['βx', '--plot-x'], ['βy', '--plot-y']])) +
          box('cv-env', 'Beam envelope (n·σ) and aperture', lg([['x', '--plot-x'], ['y', '--plot-y']])) +
          box('cv-disp', 'Horizontal dispersion', lg([['Dx', '--plot-d']])) +
          box('cv-energy', 'Kinetic energy', lg([['T', '--plot-d']])) +
          '<h3 class="phase-title">Phase space</h3>' + lg([['x–x′', '--plot-x'], ['y–y′', '--plot-y']]) +
          '<div class="plot-box"><canvas class="cv-phase" style="height:300px"></canvas></div>' +
          '<h3>Entrance → exit</h3><p class="muted">Each quantity is tagged as a design value, a direct measurement, or inferred from measurements + model, with the method you would use on a real machine.</p>' +
          '<div class="table-wrap"><table class="qtable results summary"></table></div>' +
          '<h3>Element by element (values at each exit)</h3>' +
          '<div class="table-wrap"><table class="qtable results per-element"></table></div>' +
        '</div>';
      const R = this.root.querySelector('.results');
      this.plots = {
        beta: new LinePlot(R.querySelector('.cv-beta')), env: new LinePlot(R.querySelector('.cv-env')),
        disp: new LinePlot(R.querySelector('.cv-disp')), energy: new LinePlot(R.querySelector('.cv-energy')),
        phase: new PhasePlot(R.querySelector('.cv-phase')),
      };
      let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => this.update(), 150); });
    }

    // ---------- pop-up: transfer matrices + beam matrix of one element ----------
    showMatrices(i) {
      const S = this.S, el = this.elements[i], cls = el.constructor;
      const bin = this.res.entryBeams[i];
      const { Mx, My, beamIn, beamOut } = new Tracker([el]).elementMatrices(el, bin);
      const Mat3 = window.Physics.Mat3;
      const num = v => {
        if (Math.abs(v) < 1e-14) return '0';
        const a = Math.abs(v);
        if (a >= 1e-3 && a < 1e5) return (+v.toPrecision(5)).toString();
        const [m, e] = v.toExponential(3).split('e');
        return m + '\\times10^{' + (+e) + '}';
      };
      const pm = (A, f = 1) => '\\begin{pmatrix}' + A.map(r => r.map(v => num(v * f)).join(' & ')).join('\\\\') + '\\end{pmatrix}';
      const sig = (b, pl) => b[pl].sigma3(b.sigmaDelta);
      const plane = (pl, M) => {
        const s0 = sig(beamIn, pl), s1 = sig(beamOut, pl), pred = Mat3.sandwich(M, s0);
        let err = 0; for (let a = 0; a < 3; a++) for (let c = 0; c < 3; c++) err = Math.max(err, Math.abs(pred[a][c] - s1[a][c]) / (Math.abs(s1[a][c]) + 1e-30));
        const P0 = beamIn[pl], P1 = beamOut[pl];
        const tw = P => [P.beta, P.alpha, P.gamma, P.eps * 1e6, P.D, P.Dp];
        const t0 = tw(P0), t1 = tw(P1);
        const names = ['β [m]', 'α', 'γ [1/m]', 'ε [mm·mrad]', 'D [m]', 'D′'];
        return '<h3>' + pl + ' plane</h3>' +
          '<p class="muted">Transfer matrix of the whole element, acting on (' + pl + ' [m], ' + pl + '′ [rad], δ); det M = ' + fmt(Mat3.det(M), 6) + '</p>' +
          '<div class="mat-tex">' + S.tex('M_' + pl + ' = ' + pm(M), true) + '</div>' +
          '<p class="muted">Beam matrix Σ = ⟨vvᵀ⟩, v = (' + pl + ', ' + pl + '′, δ), in mm, mrad and ‰ (entrance → exit):</p>' +
          '<div class="mat-tex">' + S.tex('\\Sigma_{\\text{in}} = ' + pm(s0, 1e6) + ',\\quad \\Sigma_{\\text{out}} = M\\,\\Sigma_{\\text{in}}M^{T} = ' + pm(s1, 1e6), true) + '</div>' +
          '<p class="' + (err < 1e-9 ? 'ok-box' : 'warn-box') + '">' + (err < 1e-9 ? '✓' : '⚠') + ' Check: M Σ<sub>in</sub> Mᵀ reproduces the tracked Σ<sub>out</sub> (max relative difference ' + err.toExponential(1) + ').</p>' +
          '<div class="table-wrap"><table class="qtable results"><thead><tr><th></th>' + names.map(n => '<th>' + n + '</th>').join('') + '</tr></thead><tbody>' +
          '<tr><td>entrance</td>' + t0.map(v => '<td class="num">' + fmt(v) + '</td>').join('') + '</tr>' +
          '<tr><td>exit</td>' + t1.map(v => '<td class="num">' + fmt(v) + '</td>').join('') + '</tr></tbody></table></div>' +
          '<p class="muted">Twiss from Σ: ε = √det Σ<sub>β</sub>, β = Σ<sub>11</sub>/ε, α = −Σ<sub>12</sub>/ε, γ = Σ<sub>22</sub>/ε (betatron part, i.e. with the dispersion D, D′ removed).</p>';
      };
      const params = cls.params.map(p => S.esc(p.label) + ' = ' + fmt(el[p.key]) + (p.unit ? ' ' + p.unit : '')).join(' · ');
      const info = el.info(bin).map(x => S.esc(x.label) + ' = ' + fmt(x.value) + ' ' + S.esc(x.unit)).join(' · ');
      this.dialog.querySelector('.mat-body').innerHTML =
        '<h2>' + (i + 1) + '. ' + S.esc(cls.label) + ' “' + S.esc(el.name) + '”</h2>' +
        '<p>' + (params || 'No parameters.') + (info ? '<br>' + info : '') + '</p>' +
        '<p>T: ' + fmt(beamIn.T) + ' → ' + fmt(beamOut.T) + ' MeV · Bρ: ' + fmt(beamIn.Brho) + ' → ' + fmt(beamOut.Brho) + ' T·m · σδ: ' + fmt(beamIn.sigmaDelta * 1e3) + ' → ' + fmt(beamOut.sigmaDelta * 1e3) + ' ‰</p>' +
        '<h3>Model</h3><div class="mat-tex">' + S.tex(cls.matrixTeX || 'M = I', true) + '</div>' +
        '<p>' + S.esc(cls.explain || '') + '</p>' +
        plane('x', Mx) + plane('y', My);
      this.dialog.showModal();
    }

    // ---------- compute + draw ----------
    update() {
      const S = this.S, sp = this.spec, checks = [];
      let beam0 = this.makeBeam();
      const tracker = new Tracker(this.elements);

      // periodic initial conditions
      const status = this.root.querySelector('.periodic-status');
      this.root.querySelectorAll('.twiss-in').forEach(i => { i.disabled = !!sp.periodic; });
      if (sp.periodic) {
        const N = Math.round(+sp.period || 0);
        const cell = N > 0 ? this.elements.slice(0, N) : this.elements;
        const one = new Tracker(cell).oneTurn(beam0);
        if (!one) { status.textContent = 'Not possible: the line contains RF gaps (energy changes), so it is not a fixed-energy period.'; checks.push(['bad', 'Periodic solution needs a line without RF gaps.']); }
        else {
          const px = periodic(one.Mx), py = periodic(one.My);
          if (!px.stable || !py.stable) {
            status.textContent = 'Unstable: |Tr M| = ' + fmt(Math.abs(px.trace)) + ' (x), ' + fmt(Math.abs(py.trace)) + ' (y); stability needs < 2.';
            checks.push(['bad', 'No periodic solution: the line as a period is unstable (|Tr M| ≥ 2). Weaken or rebalance the quadrupoles.']);
          } else {
            status.textContent = 'Matched to a period of ' + cell.length + ' elements: |Tr M| = ' + fmt(Math.abs(px.trace)) + ' (x) / ' + fmt(Math.abs(py.trace)) + ' (y) < 2, phase advance μ = ' + fmt(px.mu * 180 / Math.PI) + '° / ' + fmt(py.mu * 180 / Math.PI) + '° per period.';
            if (Math.abs(Math.abs(px.trace) - 2) < 1e-6 || Math.abs(Math.abs(py.trace) - 2) < 1e-6) checks.push(['warn', 'The period has |Tr M| ≈ 2 (phase advance a multiple of 180°): the periodic solution is ill-defined. Choose one cell as the period.']);
            const tw = { betx: px.beta, alfx: px.alpha, bety: py.beta, alfy: py.alpha, Dx: px.D, Dpx: px.Dp };
            this.root.querySelectorAll('.twiss-in').forEach(i => { i.value = fmt(tw[i.dataset.key], 5); });
            beam0 = this.makeBeam(tw);
          }
        }
      } else status.textContent = '';

      const res = tracker.run(beam0);
      this.res = res;

      // element info lines (computed at each element's entrance energy)
      this.root.querySelectorAll('.element').forEach((li, i) => {
        const el = this.elements[i], b = res.entryBeams[i];
        if (!el || !b) return;
        li.querySelector('.el-info').innerHTML = el.info(b).map(x =>
          '<span' + (x.warn ? ' class="error" title="' + S.esc(x.warn) + '"' : '') + '>' + S.esc(x.label) + ' = ' + fmt(x.value) + ' ' + S.esc(x.unit) + (x.warn ? ' ⚠' : '') + '</span>').join(' · ');
        el.info(b).filter(x => x.warn).forEach(x => checks.push(['warn', el.name + ': ' + x.warn + '.']));
      });

      // aperture check: n·σ against the quad aperture inside quads, the pipe radius elsewhere
      const n = +sp.nsigma, lattice = [];
      res.rows.forEach(r => {
        const el = this.elements[r.idx];
        lattice.push({ s0: r.s0, s1: r.s, type: el.type, sign: el.G ?? 0, color: el.constructor.color });
      });
      let hit = null;
      for (const smp of res.samples) {
        const el = this.elements[smp.idx];
        const R = (el && el.type === 'quad' ? el.R : sp.pipeR) * 1e-3;
        if (n * Math.max(smp.sigx, smp.sigy) > R) { hit = smp; break; }
      }
      if (hit) checks.push(['bad', 'The ' + n + 'σ envelope exceeds the aperture at s = ' + fmt(hit.s, 3) + ' m (' + hit.name + '). Expect losses there.']);
      if (res.rows.some(r => r.T <= 1e-6)) checks.push(['bad', 'The beam is decelerated to zero energy: check RF phases/voltages.']);
      const dEn = Math.abs(res.exit.epsNx / res.entry.epsNx - 1);
      if (dEn < 1e-9) checks.push(['ok', 'Normalised emittance conserved (linear optics + adiabatic damping): εn,x = ' + fmt(res.exit.epsNx * 1e6) + ' mm·mrad at entrance and exit.']);
      if (Math.abs(res.exit.Dx) < 1e-4 && Math.abs(res.exit.Dpx) < 1e-4 && res.rows.some(r => Math.abs(r.Dx) > 1e-3)) checks.push(['ok', 'Achromatic: D and D′ vanish at the exit.']);

      this.root.querySelector('.checks').innerHTML = checks.map(([k, t]) =>
        '<p class="' + (k === 'ok' ? 'ok-box' : 'warn-box') + '">' + (k === 'ok' ? '✓ ' : '⚠ ') + S.esc(t) + '</p>').join('');

      // plots
      const sel = res.rows[this.selected];
      const marker = sel ? { s0: sel.s0, s1: Math.max(sel.s, sel.s0) } : null;
      const pts = (k, f = 1) => res.samples.map(x => [x.s, x[k] * f]);
      const col = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
      this.plots.beta.draw({ series: [{ points: pts('betx'), color: col('--plot-x') }, { points: pts('bety'), color: col('--plot-y') }], yLabel: 'β [m]', lattice, marker, yMin: 0 });
      const quadR = Math.max(...this.elements.filter(e => e.type === 'quad').map(e => e.R), 0);
      this.plots.env.draw({
        series: [{ points: pts('sigx', 1e3 * n), color: col('--plot-x') }, { points: pts('sigy', 1e3 * n), color: col('--plot-y') }],
        yLabel: n + 'σ [mm]', lattice, marker, yMin: 0,
        hlines: [{ v: +sp.pipeR, label: 'pipe' }].concat(quadR ? [{ v: quadR, label: 'largest quad R', color: '#7a5' }] : []),
      });
      this.plots.disp.draw({ series: [{ points: pts('Dx'), color: col('--plot-d') }], yLabel: 'Dx [m]', lattice, marker });
      this.plots.energy.draw({ series: [{ points: pts('T'), color: col('--plot-d') }], yLabel: 'T [MeV]', lattice, marker });
      if (sel) {
        this.root.querySelector('.phase-title').textContent = 'Phase space at the exit of ' + (this.selected + 1) + '. ' + sel.name;
        this.plots.phase.draw([
          { color: col('--plot-x'), eps: sel.epsx, alpha: sel.alfx, beta: sel.betx },
          { color: col('--plot-y'), eps: sel.epsy, alpha: sel.alfy, beta: sel.bety },
        ]);
      }

      // tables
      this.root.querySelector('.summary').innerHTML =
        '<thead><tr><th>Quantity</th><th>Entrance</th><th>Exit</th><th>Type</th><th>How it is checked</th></tr></thead><tbody>' +
        this.outputs.map(o => '<tr><td>' + S.esc(o.label) + (o.unit ? ' <span class="muted">[' + S.esc(o.unit) + ']</span>' : '') + '</td>' +
          '<td class="num">' + fmt(res.entry[o.id] * o.scale, o.digits, o.exp) + '</td>' +
          '<td class="num">' + fmt(res.exit[o.id] * o.scale, o.digits, o.exp) + '</td>' +
          '<td>' + S.kindBadge(o.kind) + '</td><td>' + S.esc(o.how) + '</td></tr>').join('') + '</tbody>';
      this.root.querySelector('.per-element').innerHTML =
        '<thead><tr>' + TABLE_COLS.map(c => '<th>' + c[1] + '</th>').join('') + '</tr></thead><tbody>' +
        res.rows.map((r, i) => '<tr' + (i === this.selected ? ' style="background:rgba(242,183,5,.25)"' : '') + '>' +
          TABLE_COLS.map(([k, , f]) => f === null ? '<td>' + (i + 1) + '. ' + S.esc(r[k]) + '</td>' : '<td class="num">' + fmt(r[k] * f) + '</td>').join('') + '</tr>').join('') +
        '</tbody>';
    }
  }

  Site.views.lab = async (el, S) => {
    const [presets, outputs] = await Promise.all([S.json('data/lab-presets.json'), S.json('data/lab-outputs.json')]);
    const ui = new LabUI(el, S, presets, outputs);
    ui.mount();
    window.lab = ui;      // handy for debugging from the console
  };
})();
