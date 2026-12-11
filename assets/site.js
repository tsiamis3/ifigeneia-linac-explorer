// site.js — shared by every page.
// Loads data/site.json (title, theme, nav), injects header/footer, applies the theme,
// and renders every element declared with data-view="...".
// Content lives in data/*.json and content/**/*.md — pages are empty skeletons.

const Site = {
  lang: 'en',
  config: {},
  views: {},                       // view name -> async (el, Site) => void

  async init() {
    this.config = await this.json('data/site.json');
    this.applyTheme(this.config.theme || 'scientific');
    document.documentElement.lang = this.lang;
    this.renderChrome();
    for (const el of document.querySelectorAll('[data-view]')) {
      const view = this.views[el.dataset.view];
      try {
        if (!view) throw new Error('unknown view "' + el.dataset.view + '"');
        await view(el, this);
      } catch (err) {
        console.error(err);
        el.innerHTML = '<p class="error">Could not load this section (' + this.esc(err.message) + ').</p>';
      }
    }
  },

  // The theme is one CSS file in assets/themes/. Change "theme" in data/site.json to switch.
  // ?theme=scientific in the URL previews another theme without editing anything.
  applyTheme(name) {
    const q = new URLSearchParams(location.search).get('theme');
    const theme = q || name;
    const link = document.createElement('link');
    link.rel = 'stylesheet';
    link.href = 'assets/themes/' + theme + '.css';
    document.head.append(link);
    document.documentElement.dataset.theme = theme;
  },

  async json(path) {
    const r = await fetch(path, { cache: 'no-cache' });
    if (!r.ok) throw new Error(path + ' → ' + r.status);
    return r.json();
  },
  async text(path) {
    const r = await fetch(path, { cache: 'no-cache' });
    if (!r.ok) throw new Error(path + ' → ' + r.status);
    return r.text();
  },

  t(v) {
    if (v && typeof v === 'object') return v[this.lang] ?? v.en ?? Object.values(v)[0] ?? '';
    return v ?? '';
  },
  esc(s) {
    return String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  },

  // Markdown with LaTeX. Math ($...$, $$...$$) is lifted out before Markdown parsing
  // (so underscores and backslashes survive), then rendered with KaTeX.
  md(src) {
    const math = [];
    const keep = (tex, display) => { math.push({ tex, display }); return '@@MATH' + (math.length - 1) + '@@'; };
    let s = src
      .replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => keep(t, true))
      .replace(/(^|[^\\$])\$([^\n$]+?)\$/g, (_, pre, t) => pre + keep(t, false));
    let html = window.marked ? marked.parse(s) : '<pre>' + this.esc(s) + '</pre>';
    html = html.replace(/@@MATH(\d+)@@/g, (_, i) => {
      const m = math[+i];
      if (!window.katex) return this.esc(m.tex);
      try { return katex.renderToString(m.tex, { displayMode: m.display, throwOnError: false }); }
      catch (e) { return this.esc(m.tex); }
    });
    return html;
  },
  tex(t, display = false) {
    return window.katex ? katex.renderToString(t, { displayMode: display, throwOnError: false }) : this.esc(t);
  },

  renderChrome() {
    const here = location.pathname.split('/').pop() || 'index.html';
    const links = (this.config.nav || []).map(n =>
      '<a href="' + n.href + '"' + (n.href === here ? ' aria-current="page"' : '') + '>' + this.esc(this.t(n.label)) + '</a>'
    ).join('');
    const header = document.createElement('header');
    header.className = 'site-header';
    header.innerHTML =
      '<a class="brand" href="index.html">' + this.esc(this.t(this.config.title)) + '</a>' +
      '<button type="button" class="menu-toggle" aria-expanded="false" aria-label="Menu">☰</button>' +
      '<nav class="site-nav">' + links + '</nav>';
    document.body.prepend(header);
    const toggle = header.querySelector('.menu-toggle');
    toggle.addEventListener('click', () => {
      const open = header.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
    const footer = document.createElement('footer');
    footer.className = 'site-footer';
    footer.innerHTML = this.esc(this.t(this.config.footer || ''));
    document.body.append(footer);
  },

  // Small helper used by several views: "kind" badge for a quantity.
  kindBadge(kind) {
    const k = this.config.kinds?.[kind] || { label: kind };
    return '<span class="badge badge-' + this.esc(kind) + '" title="' + this.esc(k.hint || '') + '">' + this.esc(k.label) + '</span>';
  },
};

// ---------------- Views ----------------

// A single Markdown file: <section data-view="markdown" data-src="content/home.md">
Site.views.markdown = async (el, S) => {
  el.innerHTML = S.md(await S.text(el.dataset.src));
};

// Chapter cards on the home page, from data/theory.json
Site.views.chapters = async (el, S) => {
  const chapters = await S.json('data/theory.json');
  el.classList.add('cards');
  el.innerHTML = chapters.map((c, i) =>
    '<a class="card chapter-card" href="theory.html?s=' + S.esc(c.slug) + '">' +
      '<span class="chapter-no">Chapter ' + (i + 1) + '</span>' +
      '<h3>' + S.esc(c.title) + '</h3>' +
      '<p>' + S.esc(c.summary) + '</p>' +
    '</a>'
  ).join('');
};

// Theory reader: theory.html?s=<slug>. Sidebar = chapter list; body = Markdown with glossary
// terms linked (hover / tap shows the definition); then the chapter's references.
Site.views.theory = async (el, S) => {
  const chapters = await S.json('data/theory.json');
  const slug = new URLSearchParams(location.search).get('s') || chapters[0].slug;
  const i = Math.max(0, chapters.findIndex(c => c.slug === slug));
  const ch = chapters[i];
  document.title = ch.title + ' · ' + S.t(S.config.title);

  const [body, glossary] = await Promise.all([S.text('content/theory/' + ch.slug + '.md'), S.glossary()]);
  const toc = chapters.map((c, j) =>
    '<a href="theory.html?s=' + S.esc(c.slug) + '"' + (j === i ? ' aria-current="page"' : '') + '>' +
    '<span class="toc-no">' + (j + 1) + '</span>' + S.esc(c.title) + '</a>').join('');
  const refs = (ch.references || []).map(r =>
    '<li>' + (r.href ? '<a href="' + S.esc(r.href) + '">' + S.esc(r.label) + '</a>' : S.esc(r.label)) +
    (r.note ? ' <span class="muted">— ' + S.esc(r.note) + '</span>' : '') + '</li>').join('');
  const prev = chapters[i - 1], next = chapters[i + 1];
  const own = glossary.filter(g => g.chapter === ch.slug);
  el.innerHTML =
    '<div class="theory-layout">' +
      '<nav class="toc" aria-label="Chapters">' + toc + '</nav>' +
      '<article class="theory-body">' +
        '<p class="chapter-no">Chapter ' + (i + 1) + '</p>' +
        '<div class="md">' + S.md(body) + '</div>' +
        (own.length ? '<h2>Parameters of this chapter</h2><p class="glossary-chips">' +
          own.map(g => '<a class="gl-term" data-gl="' + g.id + '" href="glossary.html#' + g.id + '">' + S.esc(g.name) + '</a>').join('') + '</p>' : '') +
        (refs ? '<h2>Further reading</h2><ul class="refs">' + refs + '</ul>' : '') +
        '<div class="pager">' +
          (prev ? '<a href="theory.html?s=' + prev.slug + '">← ' + S.esc(prev.title) + '</a>' : '<span></span>') +
          (next ? '<a href="theory.html?s=' + next.slug + '">' + S.esc(next.title) + ' →</a>' : '<span></span>') +
        '</div>' +
      '</article>' +
    '</div>';
  S.linkTerms(el.querySelector('.md'), glossary);
  S.enablePopovers(el);
};

// ---------- Glossary ----------
Site.glossary = async function () {
  if (!this._glossary) this._glossary = await this.json('data/glossary.json');
  return this._glossary;
};

// Wrap the first occurrence of each glossary term in every section (between <h2>s) in a link.
// Text inside math, headings, links, code and tables' headers is left alone.
Site.linkTerms = function (root, glossary) {
  const byTerm = new Map();
  for (const g of glossary) for (const t of (g.terms || [g.name])) byTerm.set(t.toLowerCase(), g);
  const terms = [...byTerm.keys()].sort((a, b) => b.length - a.length)
    .map(t => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  if (!terms.length) return;
  const re = new RegExp('(?<![\\p{L}\\p{N}_-])(' + terms.join('|') + ')(?![\\p{L}\\p{N}_])', 'giu');
  const SKIP = 'a, h1, h2, h3, h4, code, pre, th, .katex, .gl-term, .chapter-no';
  let used = new Set();
  for (const block of [...root.children]) {
    if (/^H[12]$/.test(block.tagName)) { used = new Set(); continue; }
    if (block.matches(SKIP)) continue;
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT, {
      acceptNode: n => (n.parentElement.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const text = node.nodeValue; let last = 0, m, frag = null;
      re.lastIndex = 0;
      while ((m = re.exec(text))) {
        const g = byTerm.get(m[1].toLowerCase());
        // all-caps abbreviations (BPM, IBS) must match case exactly
        if (!g || used.has(g.id) || (m[1] === m[1].toUpperCase() && /[A-Z]{2}/.test(m[1]) && !(g.terms || []).includes(m[1]))) continue;
        used.add(g.id);
        frag = frag || document.createDocumentFragment();
        frag.append(text.slice(last, m.index));
        const a = document.createElement('a');
        a.className = 'gl-term'; a.dataset.gl = g.id; a.href = 'glossary.html#' + g.id; a.textContent = m[1];
        frag.append(a); last = m.index + m[1].length;
      }
      if (frag) { frag.append(text.slice(last)); node.replaceWith(frag); }
    }
  }
};

// Pop-up definitions for every .gl-term inside root: hover (mouse) or tap/click (touch, keyboard).
Site.enablePopovers = async function (root) {
  const glossary = await this.glossary(), S = this;
  const byId = Object.fromEntries(glossary.map(g => [g.id, g]));
  let pop = document.querySelector('.gl-pop');
  if (!pop) {
    pop = document.createElement('div'); pop.className = 'gl-pop'; pop.setAttribute('role', 'dialog'); pop.hidden = true;
    document.body.append(pop);
    document.addEventListener('click', e => { if (!e.target.closest('.gl-pop, .gl-term')) pop.hidden = true; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') pop.hidden = true; });
    window.addEventListener('scroll', () => { pop.hidden = true; }, { passive: true });
  }
  const show = (a, pinned) => {
    const g = byId[a.dataset.gl]; if (!g) return;
    pop.innerHTML =
      '<div class="gl-pop-head"><strong>' + S.esc(g.name) + '</strong> ' + S.tex(g.symbol) + (g.unit ? ' <span class="muted">[' + S.esc(g.unit) + ']</span>' : '') + '</div>' +
      '<p>' + S.esc(g.desc || '') + '</p>' +
      (g.formula ? '<div class="gl-pop-formula">' + S.tex(g.formula) + '</div>' : '') +
      '<p>' + S.kindBadge(g.kind) + ' <span class="muted">' + S.esc(g.how || '') + '</span></p>' +
      '<p><a href="glossary.html#' + g.id + '">Open in the glossary →</a></p>';
    pop.hidden = false; pop.dataset.pinned = pinned ? '1' : '';
    const r = a.getBoundingClientRect(), w = Math.min(360, window.innerWidth - 16);
    pop.style.width = w + 'px';
    let left = Math.min(Math.max(8, r.left), window.innerWidth - w - 8);
    let top = r.bottom + 6;
    pop.style.left = left + 'px'; pop.style.top = top + 'px';
    const h = pop.getBoundingClientRect().height;
    if (top + h > window.innerHeight - 8 && r.top - h - 6 > 8) pop.style.top = (r.top - h - 6) + 'px';
  };
  const fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  root.querySelectorAll('.gl-term').forEach(a => {
    a.addEventListener('click', e => { e.preventDefault(); show(a, true); });
    if (fine) {
      let t;
      a.addEventListener('mouseenter', () => { t = setTimeout(() => show(a, false), 150); });
      a.addEventListener('mouseleave', () => { clearTimeout(t); setTimeout(() => { if (!pop.dataset.pinned && !pop.matches(':hover')) pop.hidden = true; }, 200); });
    }
  });
  pop.addEventListener('mouseleave', () => { if (!pop.dataset.pinned) pop.hidden = true; });
};

// Glossary page: search + filter by kind; one card per entry with an anchor.
Site.views.glossary = async (el, S) => {
  const [glossary, chapters] = await Promise.all([S.glossary(), S.json('data/theory.json')]);
  const chap = Object.fromEntries(chapters.map((c, i) => [c.slug, (i + 1) + '. ' + c.title]));
  const kinds = Object.keys(S.config.kinds || {});
  el.innerHTML =
    '<input type="search" class="gl-search" placeholder="Search (e.g. emittance, tune, BPM)" aria-label="Search the glossary">' +
    '<div class="filters">' +
      '<button type="button" data-k="all" aria-pressed="true">All</button>' +
      kinds.map(k => '<button type="button" data-k="' + k + '">' + S.esc(S.config.kinds[k].label) + '</button>').join('') +
    '</div><div class="gl-list"></div>';
  const list = el.querySelector('.gl-list');
  list.innerHTML = glossary.map(g =>
    '<article class="gl-entry" id="' + g.id + '" data-kind="' + g.kind + '" data-text="' + S.esc((g.name + ' ' + (g.terms || []).join(' ') + ' ' + (g.desc || '')).toLowerCase()) + '">' +
      '<h3>' + S.esc(g.name) + ' <span class="gl-sym">' + S.tex(g.symbol) + '</span>' + (g.unit ? ' <span class="muted">[' + S.esc(g.unit) + ']</span>' : '') + ' ' + S.kindBadge(g.kind) + '</h3>' +
      '<p>' + S.esc(g.desc || '') + '</p>' +
      (g.formula ? '<div class="gl-formula">' + S.tex(g.formula, true) + '</div>' : '') +
      '<p><strong>How it is obtained:</strong> ' + S.esc(g.how || '') + '</p>' +
      '<p class="muted">Chapter: <a href="theory.html?s=' + g.chapter + '">' + S.esc(chap[g.chapter] || g.chapter) + '</a></p>' +
    '</article>').join('');
  let kind = 'all';
  const apply = () => {
    const q = el.querySelector('.gl-search').value.trim().toLowerCase();
    list.querySelectorAll('.gl-entry').forEach(e => {
      e.hidden = !((kind === 'all' || e.dataset.kind === kind) && (!q || e.dataset.text.includes(q)));
    });
  };
  el.querySelector('.gl-search').addEventListener('input', apply);
  el.querySelectorAll('[data-k]').forEach(b => b.addEventListener('click', () => {
    el.querySelectorAll('[data-k]').forEach(x => x.setAttribute('aria-pressed', x === b));
    kind = b.dataset.k; apply();
  }));
  if (location.hash) {
    const t = document.getElementById(location.hash.slice(1));
    if (t) { t.classList.add('gl-target'); t.scrollIntoView(); }
  }
};

document.addEventListener('DOMContentLoaded', () => Site.init());
