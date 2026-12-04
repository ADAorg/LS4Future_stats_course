# Data scripts

Scripts that produce data files in `slides/_build/` (not run by `build.py`). Run them with the `main` conda env
(PyDESeq2 0.5.4) by full path, with the env's DLL folders on `PATH` (see the global CLAUDE.md), from any working folder.
Intermediate files (`*.pkl`, downloaded CSVs) go in a scratch folder, not the repo.

## Airway power (`airway_power.json`, Day 2 T6 "gene-power" slide)

Input: the airway counts the HO6 notebook loads, saved in one folder (`<data_dir>`):

- https://raw.githubusercontent.com/bioboot/bggn213_W19/master/class-material/airway_scaledcounts.csv
- https://raw.githubusercontent.com/bioboot/bggn213_W19/master/class-material/airway_metadata.csv

| Step | Script | Output |
|---|---|---|
| 1 | `airway_halves.py <data_dir> ../airway_de.json halves.pkl` | PyDESeq2 results for the 6 pairs of cell lines (about 5 min) |
| 2 | `airway_power_summary.py <data_dir> halves.pkl full.pkl` | runs all 8 samples once (`full.pkl`), prints power by expression band |
| 3 | `make_airway_power.py halves.pkl full.pkl ../airway_power.json` | the deck's data file |
| – | `airway_replication_check.py halves.pkl ../airway_de.json` | optional: reruns vs `airway_de.json`, predicted vs observed replication of discovery hits |

The reruns reproduce the stored halves in `airway_de.json` (PyDESeq2 0.6): fold-change correlation ≥ 0.999 and over 99.9% of
genes with the same padj < 0.05 call. The script that produced `airway_de.json` itself is not in the repo.

## Airway dispersions (`airway_disp.json`, Day 2 T6 "deseq" slide)

`make_airway_dispersion.py <data_dir> ../airway_disp.json` (same input as above, about 1 min) runs the paired model on all
8 samples and writes the size factors and reads per sample, the gene-wise and final dispersions of 5,000 random genes,
the fitted trend, and the counts behind padj (19,271 tested, 3,737 removed by independent filtering). With PyDESeq2 0.5.4 it
calls 3,077 genes at padj < 0.05, against 3,075 in `airway_de.json`; the slide shows the latter, as the volcano slide does.

## Airway PCA and fold-change test (`airway_extras.json`, Day 2 T6 "pca" and "lfc-test" slides)

`make_airway_extras.py <data_dir> ../airway_de.json ../airway_extras.json` (same input, about 1 min) runs the paired model
on all 8 samples and writes the PCA of the samples (VST blind to the design, 500 most variable genes; PC1–PC3 explain
27%, 26% and 22%) and the genes called by a test of |log2FC| > 1 (`lfc_null = 1`, `alt_hypothesis = "greaterAbs"`: 198
genes), in `airway_de.json`'s gene order (the script checks the fold changes match: r = 0.99999). The slide's filter count
(padj < 0.05 and |log2FC| > 1) is computed in the page from `airway_de.json` (808; 815 with PyDESeq2 0.5.4).
