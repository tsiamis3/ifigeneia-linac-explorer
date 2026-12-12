# Accelerator Design Reference

Educational site for the MSc *Accelerator Physics* course (Subatomic Physics, AUTh): theory chapters, a "computed vs measured" glossary, and an interactive **Beamline Lab**. Plain HTML/CSS/JS: no build step, runs on GitHub Pages.

## Preview locally

```
python -m http.server
```

Then open http://localhost:8000. Opening the HTML files directly does not work, because the pages load their content with `fetch`.

## Where the content lives

| What | File |
|---|---|
| Site title, menu, footer, **theme** | `data/site.json` |
| Chapter list (order, title, summary, references) | `data/theory.json` |
| Chapter text (Markdown + LaTeX in `$...$` / `$$...$$`) | `content/theory/<slug>.md` |
| Glossary: every parameter/concept, its definition, type (design / measured / inferred), how it is obtained, and the words that link to it from the chapters | `data/glossary.json` |
| Home / glossary / lab intro texts | `content/home.md`, `content/glossary-intro.md`, `content/lab-intro.md`, `content/lab-method.md` |
| Lab presets (beam + element list) | `data/lab-presets.json` |
| Lab output rows (label, unit, type, how measured) | `data/lab-outputs.json` |
| IFIGENEIA notes (one Markdown file per part of the machine; list and "Theory used here" links in `data/ifigeneia-notes.json`) | `content/ifigeneia/*.md` |
| IFIGENEIA linac explorer (texts and simulations inside the page; uses the site header, menu and theme) | `ifigeneia.html` |

### Add a chapter
1. Create `content/theory/my-topic.md`.
2. Add an entry to `data/theory.json`:
   ```json
   { "slug": "my-topic", "title": "My Topic", "summary": "One line.", "references": [ { "label": "CAS: ..." } ] }
   ```

### Add a glossary entry
Add to `data/glossary.json` (`kind` is `design`, `measured` or `inferred`). Every word in `terms` is linked automatically in the chapters (first occurrence per section) and shows the entry in a pop-up:
```json
{ "id": "beta-function", "chapter": "transverse", "name": "Beta function", "symbol": "\\beta(s)", "unit": "m",
  "formula": "\\beta=\\langle u^2\\rangle/\\varepsilon", "kind": "inferred",
  "desc": "Lattice function giving the local amplitude of the betatron oscillation.",
  "how": "K-modulation, quad scan...", "terms": ["beta function", "β-function"] }
```
In JSON, every LaTeX backslash is written twice.

### Add an IFIGENEIA note
1. Create `content/ifigeneia/my-note.md` (Markdown + LaTeX; link to theory sections as `theory.html?s=transverse#matching`, to Lab presets as `lab.html?preset=qadtl`).
2. Add an entry to `data/ifigeneia-notes.json` with `slug`, `title`, `summary` and `references`.
Glossary entries can point to a note with `"note": "<slug>"` instead of (or as well as) `"chapter"`.

### Xsuite playground
- Notebooks: `notebooks/*.ipynb`; list and links shown on `playground.html`: `data/playground.json`.
- The notebooks are generated from `tools/build_linear_notebooks.py` (01–05) and `tools/build_ring_notebooks.py` (06–11) with helpers in `tools/nblib.py`. Edit those and run `python tools/build_linear_notebooks.py && python tools/build_ring_notebooks.py` (needs `nbformat`).
- Tested with `xsuite==0.70.0` (xtrack 0.120). The setup cell installs that version on Colab; change `XSUITE_PIN` in `tools/nblib.py` to move to a newer one, then re-run every notebook.
- Solution cells are hidden in Colab (form view) and tagged `solution`.

### Figures
Theory figures are SVGs in `assets/img/theory/`, computed from the chapter equations by `tests/make_theory_figures.py`, `tests/make_chapter_figures.py` and (for the notes, in `assets/img/ifigeneia/`) `tests/make_ifigeneia_figures.py` (`python tests/make_chapter_figures.py` regenerates them). In a chapter: `![alt text](assets/img/theory/name.svg)` followed by an italic caption paragraph.

### Add a lab preset
Easiest way: build the line in the Lab, press **Download line (JSON)**, and paste the `beam` and `elements` into a new entry of `data/lab-presets.json` with an `id`, `name` and `description`.

## Change the look

Set `"theme"` in `data/site.json` to the name of a file in `assets/themes/`:
- `grand-voyage`: pirate-manga look (default)
- `scientific`: light and sober

Preview any theme without editing anything with `?theme=scientific` in the URL. A new theme is a new CSS file that sets the variables listed at the top of `assets/style.css`.

## Lab code structure (for changes)

| File | Role |
|---|---|
| `assets/lab/physics.js` | `Particle`, `Beam` (energy + sigma matrix + dispersion per plane), `Mat3`, `Tracker`, `periodic()`. No DOM: runs in node for tests. |
| `assets/lab/elements.js` | Element classes + registry. **New element type** = one class with `type`, `label`, `params`, `pieces(beam)`, then `Elements.register(...)`. The UI builds its editor automatically. |
| `assets/lab/plot.js` | Canvas plots (`LinePlot`, `PhasePlot`). |
| `assets/lab/ui.js` | `LabUI`: controls, tables, checks. Only uses the public classes above. |

Model (v1): linear transfer-line optics, 3×3 matrices in x and y (no coupling), thick quads, sector/rectangular dipoles with edge focusing, thin RF gaps with adiabatic damping (the absolute momentum spread is kept, so δ scales with p₀/p). Not yet included: space charge, RF defocusing, longitudinal phase space, chromatic effects, rings (closed orbit, tune).

## Credits

Course material: Y. Papaphilippou, F. Antoniou, C. Zamantzas, T. Prebibaj (CERN / AUTh). Further reading: CERN Accelerator School. Vendored libraries: KaTeX (MIT), marked (MIT), Bangers & Nunito fonts (SIL OFL).
- Physics tests: `node tests/test_physics.js`

## IFIGENEIA linac explorer

`ifigeneia.html` (formerly this repo's `index.html`, now in English and styled with the site theme; its text, data and simulations are inside the page) explaining the components of a compact linac for radioisotope production: ion source → LEBT → RFQ → MEBT → quasi-Alvarez DTL → HEBT → target, with RF, diagnostics and vacuum. Each component opens with its role, indicative specs, matching notes and a small simulation. Numbers are typical values from comparable machines, **not** IFIGENEIA specifications.
