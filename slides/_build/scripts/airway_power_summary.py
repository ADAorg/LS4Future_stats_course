"""Step 2. Run PyDESeq2 on all 8 samples (paired) if <out full.pkl> does not exist yet, then print per-gene power to detect a
prescribed log2 fold change (0.5, 1, 2) from lfcSE, for the full analysis and each half, by expression band.

Usage: python airway_power_summary.py <data_dir> <halves.pkl> <full.pkl>"""
import sys, os, warnings
import numpy as np, pandas as pd
from scipy.stats import norm
warnings.filterwarnings("ignore")

DATA, HALVES, FULL = sys.argv[1], sys.argv[2], sys.argv[3]


def run_full():
    from pydeseq2.dds import DeseqDataSet
    from pydeseq2.ds import DeseqStats
    counts = pd.read_csv(f"{DATA}/airway_scaledcounts.csv", index_col=0).round().astype(int)
    meta = pd.read_csv(f"{DATA}/airway_metadata.csv", index_col=0).loc[counts.columns]
    counts = counts[counts.sum(axis=1) >= 10]
    dds = DeseqDataSet(counts=counts.T, metadata=meta, design_factors=["celltype", "dex"], ref_level=["dex", "control"], quiet=True, n_cpus=4)
    dds.deseq2()
    ds = DeseqStats(dds, contrast=["dex", "treated", "control"], quiet=True, n_cpus=4); ds.summary()
    return ds.results_df


def main():
    if not os.path.exists(FULL):
        pd.to_pickle(run_full(), FULL)
    full = pd.read_pickle(FULL); halves = pd.read_pickle(HALVES)
    analyses = {"full (4 cell lines)": full}
    analyses.update({f"half {k}": v for k, v in halves.items()})
    bins = [0, 10, 30, 100, 300, 1000, np.inf]; blab = ["<10", "10-30", "30-100", "100-300", "300-1k", ">1k"]
    rows = []
    for name, r in analyses.items():
        r = r[r.lfcSE.notna() & r.pvalue.notna()]
        t = r.pvalue[r.padj < 0.05].max(); zc = norm.ppf(1 - t / 2)
        se = r.lfcSE.to_numpy(); bmb = pd.cut(r.baseMean, bins, labels=blab)
        out = dict(analysis=name, genes=len(r), BH_cut=f"{t:.1e}", z=round(zc, 2), medianSE=np.median(se))
        for b0 in [0.5, 1, 2]:
            pw = norm.cdf(b0 / se - zc) + norm.cdf(-b0 / se - zc)
            out[f"pow{b0}"] = np.mean(pw)          # average power over genes
            out[f"80%@{b0}"] = np.mean(pw >= 0.8)  # share of genes with >= 80% power
        out["medMDE80"] = np.median((zc + norm.ppf(.8)) * se)
        rows.append(out)
        if name.startswith("full") or name == "half N052611+N061011":
            pw1 = pd.Series(norm.cdf(1 / se - zc) + norm.cdf(-1 / se - zc), index=r.index)
            mde = pd.Series((zc + norm.ppf(.8)) * se, index=r.index)
            print(f"\n{name}: by mean count (baseMean)")
            print(pd.DataFrame({"genes": bmb.value_counts().reindex(blab), "median SE": r.lfcSE.groupby(bmb).median().reindex(blab),
                                "mean power at log2FC=1": pw1.groupby(bmb).mean().reindex(blab),
                                "median MDE80 (log2)": mde.groupby(bmb).median().reindex(blab),
                                "= fold": 2 ** mde.groupby(bmb).median().reindex(blab)}).round(2).to_string())
    pd.set_option("display.width", 220)
    print("\nSummary (power uses each analysis's own BH cut-off):")
    print(pd.DataFrame(rows).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
