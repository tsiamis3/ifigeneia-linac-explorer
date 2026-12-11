// plot.js — small canvas plotting classes for the Lab (no libraries).
// LinePlot: curves vs s with a lattice strip underneath. PhasePlot: Twiss ellipses.

(function (root) {
  const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#333';

  class CanvasPlot {
    constructor(canvas) {
      this.canvas = canvas;
      this.ctx = canvas.getContext('2d');
    }
    // Match the bitmap to the displayed size (sharp on HiDPI screens).
    resize() {
      const r = this.canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
      this.w = Math.max(r.width, 200); this.h = Math.max(r.height, 150);
      this.canvas.width = Math.round(this.w * dpr); this.canvas.height = Math.round(this.h * dpr);
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      this.ctx.clearRect(0, 0, this.w, this.h);
    }
    static nice(span) {       // pleasant tick step
      const e = Math.pow(10, Math.floor(Math.log10(span / 5 || 1)));
      for (const m of [1, 2, 2.5, 5, 10]) if (span / (m * e) <= 6) return m * e;
      return 10 * e;
    }
    text(t, x, y, align = 'left', color = '#333', font = '12px system-ui, sans-serif') {
      const c = this.ctx; c.fillStyle = color; c.font = font; c.textAlign = align; c.fillText(t, x, y);
    }
  }

  class LinePlot extends CanvasPlot {
    // series: [{ label, color, points: [[s, v], ...] }]; lattice: [{ s0, s1, type, sign, color }]
    draw({ series, yLabel, lattice = [], hlines = [], marker = null, yMin = null }) {
      this.resize();
      const c = this.ctx, pad = { l: 52, r: 12, t: 12, b: 46 };
      const W = this.w - pad.l - pad.r, H = this.h - pad.t - pad.b;
      const all = series.flatMap(s => s.points);
      if (!all.length) return;
      const sMax = Math.max(...all.map(p => p[0]), 1e-9);
      let lo = yMin ?? Math.min(0, ...all.map(p => p[1]), ...hlines.map(h => h.v));
      let hi = Math.max(...all.map(p => p[1]), ...hlines.map(h => h.v));
      if (!isFinite(hi) || hi === lo) hi = lo + 1;
      hi += (hi - lo) * 0.05;
      const X = s => pad.l + (s / sMax) * W, Y = v => pad.t + H - ((v - lo) / (hi - lo)) * H;
      // grid
      c.strokeStyle = css('--plot-grid'); c.lineWidth = 1;
      const ys = CanvasPlot.nice(hi - lo);
      for (let v = Math.ceil(lo / ys) * ys; v <= hi; v += ys) {
        c.beginPath(); c.moveTo(pad.l, Y(v)); c.lineTo(pad.l + W, Y(v)); c.stroke();
        this.text(+v.toPrecision(4) + '', pad.l - 6, Y(v) + 4, 'right');
      }
      const xs = CanvasPlot.nice(sMax);
      for (let s = 0; s <= sMax + 1e-9; s += xs) {
        c.beginPath(); c.moveTo(X(s), pad.t); c.lineTo(X(s), pad.t + H); c.stroke();
        this.text(+s.toPrecision(4) + '', X(s), pad.t + H + 14, 'center');
      }
      this.text('s [m]', pad.l + W, this.h - 4, 'right');
      c.save(); c.translate(12, pad.t + H / 2); c.rotate(-Math.PI / 2); this.text(yLabel, 0, 0, 'center'); c.restore();
      // zero line
      if (lo < 0 && hi > 0) { c.strokeStyle = '#999'; c.beginPath(); c.moveTo(pad.l, Y(0)); c.lineTo(pad.l + W, Y(0)); c.stroke(); }
      // horizontal reference lines (e.g. aperture)
      for (const h of hlines) {
        c.strokeStyle = h.color || '#b3261e'; c.setLineDash([6, 4]); c.beginPath(); c.moveTo(pad.l, Y(h.v)); c.lineTo(pad.l + W, Y(h.v)); c.stroke(); c.setLineDash([]);
        this.text(h.label || '', pad.l + W - 4, Y(h.v) - 4, 'right', h.color || '#b3261e');
      }
      // curves
      for (const sr of series) {
        c.strokeStyle = sr.color; c.lineWidth = 2; c.beginPath();
        sr.points.forEach((p, i) => (i ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))));
        c.stroke();
      }
      // selected element marker
      if (marker) {
        c.fillStyle = 'rgba(242,183,5,.25)';
        c.fillRect(X(marker.s0), pad.t, Math.max(2, X(marker.s1) - X(marker.s0)), H);
      }
      // lattice strip
      const yb = this.h - 22;
      c.strokeStyle = '#555'; c.lineWidth = 1; c.beginPath(); c.moveTo(pad.l, yb); c.lineTo(pad.l + W, yb); c.stroke();
      for (const e of lattice) {
        const x0 = X(e.s0), w = Math.max(3, X(e.s1) - X(e.s0));
        c.fillStyle = e.color;
        if (e.type === 'quad') c.fillRect(x0, e.sign > 0 ? yb - 9 : yb, w, 9);
        else if (e.type === 'dipole') c.fillRect(x0, yb - 5, w, 10);
        else if (e.type === 'rfgap') { c.beginPath(); c.arc(x0, yb, 5, 0, 2 * Math.PI); c.fill(); }
        else if (e.type === 'screen') c.fillRect(x0 - 1, yb - 9, 3, 18);
      }
    }
  }

  class PhasePlot extends CanvasPlot {
    // planes: [{ label, color, eps, alpha, beta }] — eps in m·rad; drawn in mm / mrad
    draw(planes) {
      this.resize();
      const c = this.ctx, pad = 40, W = this.w - 2 * pad, H = this.h - 2 * pad;
      let umax = 0, upmax = 0;
      for (const p of planes) {
        const g = (1 + p.alpha * p.alpha) / p.beta;
        umax = Math.max(umax, Math.sqrt(p.eps * p.beta) * 1e3);
        upmax = Math.max(upmax, Math.sqrt(p.eps * g) * 1e3);
      }
      umax *= 1.15; upmax *= 1.15;
      const X = u => pad + W / 2 + (u / umax) * W / 2, Y = v => pad + H / 2 - (v / upmax) * H / 2;
      c.strokeStyle = css('--plot-grid'); c.lineWidth = 1;
      c.beginPath(); c.moveTo(pad, Y(0)); c.lineTo(pad + W, Y(0)); c.moveTo(X(0), pad); c.lineTo(X(0), pad + H); c.stroke();
      this.text('u [mm]', pad + W, Y(0) - 6, 'right');
      this.text("u' [mrad]", X(0) + 6, pad - 6);
      this.text('±' + umax.toPrecision(3), pad + W, Y(0) + 16, 'right', '#666');
      this.text('±' + upmax.toPrecision(3), X(0) - 6, pad + 10, 'right', '#666');
      for (const p of planes) {
        // ellipse γu² + 2αuu' + βu'² = ε, parametrised: u = √(εβ) cos t, u' = −√(ε/β)(α cos t + sin t)
        c.strokeStyle = p.color; c.lineWidth = 2; c.beginPath();
        for (let i = 0; i <= 120; i++) {
          const t = (i / 120) * 2 * Math.PI;
          const u = Math.sqrt(p.eps * p.beta) * Math.cos(t) * 1e3;
          const up = -Math.sqrt(p.eps / p.beta) * (p.alpha * Math.cos(t) + Math.sin(t)) * 1e3;
          i ? c.lineTo(X(u), Y(up)) : c.moveTo(X(u), Y(up));
        }
        c.stroke();
      }
    }
  }

  root.LabPlot = { LinePlot, PhasePlot };
})(window);
