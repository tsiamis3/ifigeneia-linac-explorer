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

// Theory reader: theory.html?s=<slug>. Sidebar = chapter list; body = Markdown;
// then the chapter's quantities (computed vs measured) and its references.
Site.views.theory = async (el, S) => {
  const chapters = await S.json('data/theory.json');
  const slug = new URLSearchParams(location.search).get('s') || chapters[0].slug;
  const i = Math.max(0, chapters.findIndex(c => c.slug === slug));
  const ch = chapters[i];
  document.title = ch.title + ' · ' + S.t(S.config.title);

  const [body, quantities] = await Promise.all([
    S.text('content/theory/' + ch.slug + '.md'),
    S.json('data/quantities.json'),
  ]);
  const qs = quantities.filter(q => q.chapter === ch.slug);

  const toc = chapters.map((c, j) =>
    '<a href="theory.html?s=' + S.esc(c.slug) + '"' + (j === i ? ' aria-current="page"' : '') + '>' +
    '<span class="toc-no">' + (j + 1) + '</span>' + S.esc(c.title) + '</a>').join('');

  const refs = (ch.references || []).map(r =>
    '<li>' + (r.href ? '<a href="' + S.esc(r.href) + '">' + S.esc(r.label) + '</a>' : S.esc(r.label)) +
    (r.note ? ' <span class="muted">— ' + S.esc(r.note) + '</span>' : '') + '</li>').join('');

  const prev = chapters[i - 1], next = chapters[i + 1];
  el.innerHTML =
    '<div class="theory-layout">' +
      '<nav class="toc" aria-label="Chapters">' + toc + '</nav>' +
      '<article class="theory-body">' +
        '<p class="chapter-no">Chapter ' + (i + 1) + '</p>' +
        S.md(body) +
        (qs.length ? '<h2>Computed vs measured</h2><p class="muted">What in this chapter is a design (computed) quantity, and what can be measured on a real machine — and with what.</p>' + quantityTable(qs, S) : '') +
        (refs ? '<h2>Further reading</h2><ul class="refs">' + refs + '</ul>' : '') +
        '<div class="pager">' +
          (prev ? '<a href="theory.html?s=' + prev.slug + '">← ' + S.esc(prev.title) + '</a>' : '<span></span>') +
          (next ? '<a href="theory.html?s=' + next.slug + '">' + S.esc(next.title) + ' →</a>' : '<span></span>') +
        '</div>' +
      '</article>' +
    '</div>';
};

// Full quantities glossary with a filter: <section data-view="quantities">
Site.views.quantities = async (el, S) => {
  const [quantities, chapters] = await Promise.all([S.json('data/quantities.json'), S.json('data/theory.json')]);
  const kinds = Object.keys(S.config.kinds || {});
  el.innerHTML =
    '<div class="filters">' +
      '<button type="button" data-k="all" aria-pressed="true">All</button>' +
      kinds.map(k => '<button type="button" data-k="' + k + '">' + S.esc(S.config.kinds[k].label) + '</button>').join('') +
    '</div><div class="q-out"></div>';
  const out = el.querySelector('.q-out');
  const show = k => {
    out.innerHTML = chapters.map(c => {
      const qs = quantities.filter(q => q.chapter === c.slug && (k === 'all' || q.kind === k));
      return qs.length ? '<h2><a href="theory.html?s=' + c.slug + '">' + S.esc(c.title) + '</a></h2>' + quantityTable(qs, S) : '';
    }).join('');
  };
  el.querySelectorAll('[data-k]').forEach(b => b.addEventListener('click', () => {
    el.querySelectorAll('[data-k]').forEach(x => x.setAttribute('aria-pressed', x === b));
    show(b.dataset.k);
  }));
  show('all');
};

function quantityTable(qs, S) {
  return '<div class="table-wrap"><table class="qtable"><thead><tr>' +
    '<th>Quantity</th><th>Relation</th><th>Type</th><th>How it is obtained</th></tr></thead><tbody>' +
    qs.map(q => '<tr>' +
      '<td><strong>' + S.esc(q.name) + '</strong><br>' + S.tex(q.symbol) + (q.unit ? ' <span class="muted">[' + S.esc(q.unit) + ']</span>' : '') + '</td>' +
      '<td>' + (q.formula ? S.tex(q.formula) : '') + '</td>' +
      '<td>' + S.kindBadge(q.kind) + '</td>' +
      '<td>' + S.esc(q.how) + '</td>' +
    '</tr>').join('') +
    '</tbody></table></div>';
}

document.addEventListener('DOMContentLoaded', () => Site.init());
