# CLAUDE.md: Practical Statistics for Biomedical Researchers (GIMM)

A 3-day workshop: interactive HTML lecture decks (`slides/`) paired with hands-on Colab notebooks (`notebooks/`).
See `README.md` for the programme and `slides/_build/README.md` for how the decks are built.

## Layout

- `slides/_build/DayN_Tk_topic.src.html`: **the deck sources. Edit these.** One deck per topic (T0 = course introduction).
- `slides/dayN/*.html`: built, self-contained decks. **Generated: never edit by hand.** Commit them together with their source.
- `slides/_build/shared/`: `gimm-deck.css` (shared styles), `deck.js` (engine and helpers), `gbsg2.js`, and `decks/<deck>.css` (per-deck styles).
- `slides/_build/decks.json`: course order and published-page ids; drives the intro index and the "next lecture" buttons.
- `notebooks/dayN/DayN_HOk_topic.ipynb`: hands-on notebooks. `DayN_*_collated.ipynb` are the one-per-day concatenations (generated from the HOs).
- `facilitator/`: private nested repo, git-ignored. Never commit it or quote expected results from it into public files.
- `archive/`: superseded material. Leave alone.

## Building the slides

```
PYTHONIOENCODING=utf8 /c/Apps/miniforge3/envs/main/python.exe slides/_build/build.py
```

Run from the repo root after any change to a `.src.html` or anything in `shared/`. It rebuilds all 15 decks. Commit the
rebuilt `slides/dayN/*.html` with the source change. A change in `shared/` (except `shared/decks/`) reaches every deck.

## CSS rules (important)

Full rules are in `slides/_build/README.md` ("CSS: keep it out of the slide sources"). In short:

- **No `<style>` blocks in `.src.html`** (only the `<style>/*CSS*/</style>` placeholder). Rules used by 2+ decks go in
  `shared/gimm-deck.css`; rules for one deck go in `shared/decks/<deck>.css` (appended after the shared CSS).
- Before adding a rule, grep `shared/` and the other sources for the class. Reuse before inventing; never define a selector twice in one file.
- The deck file loads last, so it overrides shared rules at equal specificity. Short class names (`.eq`, `.tag`, `.tri`, `.verdict`, `.ttab`)
  mean different things in different decks; do not promote one to shared without checking all decks.
- After a CSS refactor, verify with a before/after computed-style comparison over all decks (headless Edge via playwright-core; see below).

## Verifying slide changes

Playwright for Python does not work here (its driver is missing), but `playwright-core` is installed with the conda env and
Edge is at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`:
`require('C:/Apps/miniforge3/envs/main/Library/share/playwright/node_modules/playwright-core')`, launched with `executablePath` set to Edge
and run with the system `node`. All slides are laid out at once (inactive ones just have `opacity:0`), so computed styles
can be read for every slide without navigating. Charts are drawn by the hooks at load, so do not compare SVG contents between runs.

## Deck conventions

- A deck is `<section class="slide" id="...">` blocks plus `const hooks = {'<slide id>': {init(){...}}}` and `startDeck(hooks)`. Slide ids are unique within a deck; hook keys match slide ids.
- Chart helpers (`barPath`, `axisB`, `studyMeans`, `normPDF`, `mulberry32`, `qcards`, ...) are in `shared/deck.js`; use them instead of rewriting.
- Colours come from the CSS variables (`--pc1`, `--pc2`, `--sc1`, `--ink`, `--ink2`, `--muted`, `--wash`, `--line`, `--pop`) and the JS object `C`.
- Every slide has `<aside class="notes">` (speaker notes, shown with N). Keep them updated when slide content changes.
- Tokens such as `__PREV__`, `__NEXT__`, `__LOGO_POS__`, `__JSON:name__` are replaced by the build; leave them in place.
- Data: GBSG2 breast cancer trial (Day 1), airway RNA-seq (Day 2 T6), lung / GBSG2 survival (Day 3).

## Notebooks

- Run in **Google Colab**, so the kernelspec is `python3` ("Python 3"), not a local conda kernel. Keep imports and setup cells in every notebook (do not factor them out).
- The collated notebooks keep every original cell and add a `# Hands-on k: Title` header cell before each topic.

## Git and environment

- Commit and push only when asked. No Claude byline in commits (global instruction).
- Windows: CRLF/LF warnings from git are expected and harmless. Use the `main` conda env's Python by full path (see the global CLAUDE.md).
- A Vim swap file (`.*.swp`) may sit next to a source the user has open: it means the user is editing it. Re-read the file before editing and do not commit the `.swp`.
