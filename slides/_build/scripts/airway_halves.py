"""Step 1. Rerun PyDESeq2 (paired ~celltype + dex) on each of the 6 pairs of airway cell lines and keep the full results
(log2FoldChange, lfcSE, pvalue, padj, baseMean) plus a shrunk lfc (lfc_shrunk). Genes: total count >= 10 over all 8 samples,
as in the HO6 notebook (19,271 genes, the same set as airway_de.json).

Usage: python airway_halves.py <data_dir> <airway_de.json> <out halves.pkl>
  data_dir holds airway_scaledcounts.csv and airway_metadata.csv (see README.md in this folder)."""
import sys, json, itertools, warnings
import numpy as np, pandas as pd
from scipy.stats import norm
warnings.filterwarnings("ignore")
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

DATA = sys.argv[1]; DE_JSON = sys.argv[2]; OUT = sys.argv[3]
LINES = ['N052611', 'N061011', 'N080611', 'N61311']
SPLITS = [['N052611', 'N061011'], ['N052611', 'N080611'], ['N052611', 'N61311']]


def run(counts, meta, shrink):
    dds = DeseqDataSet(counts=counts.T, metadata=meta, design_factors=["celltype", "dex"],
                       ref_level=["dex", "control"], quiet=True, n_cpus=4)
    dds.deseq2()
    ds = DeseqStats(dds, contrast=["dex", "treated", "control"], quiet=True, n_cpus=4)
    ds.summary()
    r = ds.results_df.copy()
    if shrink:
        coeff = [c for c in dds.varm["LFC"].columns if c.startswith("dex")][0]
        ds.lfc_shrink(coeff=coeff)
        r["lfc_shrunk"] = ds.results_df["log2FoldChange"]
    return r


def main():
    counts = pd.read_csv(f"{DATA}/airway_scaledcounts.csv", index_col=0).round().astype(int)
    meta = pd.read_csv(f"{DATA}/airway_metadata.csv", index_col=0).loc[counts.columns]
    keep = counts.sum(axis=1) >= 10
    counts = counts[keep]
    print("genes kept:", len(counts))
    DE = json.load(open(DE_JSON))
    print("deck n:", DE["n"])
    res = {}
    for pair in itertools.combinations(LINES, 2):
        s = meta.index[meta.celltype.isin(pair)]
        res["+".join(sorted(pair))] = run(counts[s], meta.loc[s], shrink=True)
        print("ran", pair, flush=True)
    pd.to_pickle(res, OUT)


if __name__ == "__main__":
    main()
