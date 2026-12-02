# Slide build sources

Edit here, then run `python slides/_build/build.py` from the repo root. Every `DayN_*.src.html` becomes a
self-contained deck in `../dayN/` (one HTML file, works offline, safe to email or put on a USB stick).

| File | What it is | Inlined at |
|---|---|---|
| `DayN_Tk_topic.src.html` | One deck: its slides and slide-specific charts (`hooks`) | — |
| `shared/gimm-deck.css` | Shared GIMM deck styles, plus the components used by several decks (last section) | `/*CSS*/` |
| `shared/decks/DayN_Tk_topic.css` | That deck's own styles (classes used by that deck only). Appended after `gimm-deck.css`, so it overrides it | `/*CSS*/` (same placeholder) |
| `shared/deck.js` | Shared engine: navigation, speaker notes, tooltips, simulation helpers, `startDeck(hooks)` | `/*DECKJS*/` |
| `shared/gbsg2.js` | GBSG2 variables and population summaries (Day 1 decks) | `/*GBSG2*/` |
| `gbsg2.json` | `tsize`, `age`, `pnodes` from GBSG2 (lifelines) | `__DATA__` |
| `lung.json` | NCCTG lung cancer data (lifelines): pat_karno, ecog, age, sex, wt_loss, time, status | `__JSON:lung__` |
| `airway_mv.json` | Airway RNA-seq (GSE52778), control samples: per-gene mean and variance after library-size scaling, genes with mean ≥ 1 | `__JSON:airway_mv__` |
| `airway_de.json` | PyDESeq2 0.6 results on airway, built in Python: paired (~celltype + dex) and unpaired (~dex) designs (log2FC, −log10 p, padj < 0.05), plus paired runs on each pair of cell lines for the winner's-curse slide | `__JSON:airway_de__` |
| `airway_power.json` | Airway, PyDESeq2 0.5.4 paired runs (all 4 cell lines, and the 6 two-cell-line halves averaged): per-gene power Φ(log2FC / lfcSE − z) to detect a prescribed log2FC (grid 0–5), z from each run's BH cut-off, averaged within 6 baseMean bands; plus band sizes, median lfcSE and median fold change for 80% power. Day 2 T6 "gene-power" slide. Built by `scripts/` (see `scripts/README.md`) | `__JSON:airway_power__` |
| `airway_top.json` | Top 10 paired genes (index → Ensembl ID, symbol where known) | `__JSON:airway_top__` |
| `cox3.json` | Cox models (lifelines) for GBSG2, lung and the HO1 simulated dataset (crude / + age / + all covariates), plus the simulated survival data itself | `__JSON:cox3__` |
| `decks.json` | Course order of the lecture decks: day, block, title, file, published-page id (`u`), notebook. Drives the intro deck's index and every deck's "Open the next lecture" button | `__JSON:decks__` (intro), `__NEXT__` (all decks) |
| `d3.min.js` | d3 v7.9 (ISC licence) | `/*D3*/` |
| `logo_neg.png`, `logo_pos.png` | Downsized copies of the official GIMM logos | `__LOGO_NEG__`, `__LOGO_POS__` |

A change to `shared/gimm-deck.css`, `deck.js` or any other shared file (not `shared/decks/`) reaches every deck on the next build.
To add, reorder or republish a deck, edit `decks.json`: `__NEXT__` on each deck's last slide becomes a button to the
following deck (the local file when opened offline, the published page otherwise); the last deck gets none.

## CSS: keep it out of the slide sources

The `.src.html` files hold slides and chart hooks only: no `<style>` blocks (the single `<style>/*CSS*/</style>` line in
the `<head>` is the placeholder the build fills). Put styles in:

1. `shared/gimm-deck.css` when two or more decks use the rule. Promoted components live in its last section.
2. `shared/decks/<deck name>.css` when only that deck uses it. The build appends this file after the shared one.

Before adding a rule:

- **Search first.** `grep -rn "\.myclass" slides/_build/shared` (and the other decks' `.src.html`): reuse or extend an
  existing class instead of adding a near-duplicate (`.ttab`, `.tri`, `.verdict`, `.big-p` already exist in several variants).
- **Same selector in two places = silent override.** The deck file loads after the shared one, so at equal specificity
  the deck rule wins, property by property. A deck variant of a shared rule must repeat every property it wants to
  change *and* must not rely on dropping one (an absent property is inherited from the shared rule, not removed).
- **One class name, one meaning.** Several decks already reuse short names (`.eq`, `.tag`, `.verdict`, `.tri`) for
  different things. If a rule is promoted to `gimm-deck.css` it applies to every deck, so check that no other deck uses
  the same class names for something else; if it does, keep the rule in the deck's own file or rename the class.
- **Never define a selector twice in one file.** Merge it. Identical rules in two decks go to `gimm-deck.css`;
  a rule identical to one already in `gimm-deck.css` is deleted from the deck.
- **Order matters.** Within a file, a later rule overrides an earlier one at equal specificity; keep related rules together.
- Inline `style="..."` attributes on elements are not covered by this: use them only for one-off positioning.

After a CSS refactor, check that nothing changed visually: rebuild, then compare the computed style of every element in
every deck before and after (a headless browser run over `slides/day*/*.html`); the numbers must be identical.
