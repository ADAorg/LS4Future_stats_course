"""Build slides/_build/airway_extras.json for two Day 2 T6 slides, from the full paired airway analysis (8 samples,
~ celltype + dex, genes with >= 10 reads in total, the same 19,271 genes and order as airway_de.json):

- "pca": PCA of the 8 samples on variance-stabilised counts (VST, blind to the design), top 500 most variable genes.
- "lfc-test": genes called by a proper test of |log2FC| > 1 (Wald test against lfc_null = 1, alt_hypothesis = "greaterAbs",
  DESeq2's lfcThreshold = 1), as a '0'/'1' string in airway_de.json's gene order.
Written ASCII-escaped (build.py reads with the default encoding).

Usage: python make_airway_extras.py <data_dir> <airway_de.json> <out airway_extras.json>"""
import sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

DATA, DE_JSON, OUT = sys.argv[1], sys.argv[2], sys.argv[3]


def main():
    counts = pd.read_csv(f"{DATA}/airway_scaledcounts.csv", index_col=0).round().astype(int)
    meta = pd.read_csv(f"{DATA}/airway_metadata.csv", index_col=0).loc[counts.columns]
    counts = counts[counts.sum(axis=1) >= 10]
    DE = json.load(open(DE_JSON))
    assert len(counts) == DE["n"], (len(counts), DE["n"])

    dds = DeseqDataSet(counts=counts.T, metadata=meta, design_factors=["celltype", "dex"], ref_level=["dex", "control"], quiet=True, n_cpus=4)
    dds.deseq2()
    ds0 = DeseqStats(dds, contrast=["dex", "treated", "control"], quiet=True, n_cpus=4); ds0.summary()
    r0 = ds0.results_df
    ref = np.array([np.nan if v is None else v / 100 for v in DE["paired"]["lfc"]])
    ok = np.isfinite(ref) & r0.log2FoldChange.notna().to_numpy()
    print("lfc correlation with airway_de.json:", np.corrcoef(ref[ok], r0.log2FoldChange.to_numpy()[ok])[0, 1].round(5))

    ds1 = DeseqStats(dds, contrast=["dex", "treated", "control"], lfc_null=1.0, alt_hypothesis="greaterAbs", quiet=True, n_cpus=4); ds1.summary()
    r1 = ds1.results_df
    sig1 = (r1.padj < 0.05).to_numpy()
    naive = ((r0.padj < 0.05) & (r0.log2FoldChange.abs() > 1)).to_numpy()
    print(f"padj<0.05: {(r0.padj < 0.05).sum()}  naive filter |LFC|>1: {naive.sum()}  lfcThreshold=1 test: {sig1.sum()}  both: {(naive & sig1).sum()}")

    # PCA on VST (blind), top 500 variable genes
    dds.vst(use_design=False)
    v = pd.DataFrame(dds.layers["vst_counts"], index=dds.obs_names, columns=dds.var_names)
    top = v.var(axis=0).sort_values(ascending=False).index[:500]
    X = v[top] - v[top].mean(axis=0)
    U, S, Vt = np.linalg.svd(X.to_numpy(), full_matrices=False)
    pcs = U * S; ve = S ** 2 / np.sum(S ** 2)
    pca = [{"id": s, "cell": meta.loc[s, "celltype"], "dex": meta.loc[s, "dex"], "pc1": round(float(pcs[i, 0]), 2), "pc2": round(float(pcs[i, 1]), 2), "pc3": round(float(pcs[i, 2]), 2)}
           for i, s in enumerate(v.index)]
    out = {"pca": pca, "ve": [round(float(x), 4) for x in ve[:3]],
           "lfc1": "".join("1" if s else "0" for s in sig1), "n_lfc1": int(sig1.sum())}
    json.dump(out, open(OUT, "w", encoding="utf8"), ensure_ascii=True, separators=(",", ":"))
    print("variance explained:", out["ve"])
    print(pd.DataFrame(pca).to_string(index=False))


if __name__ == "__main__":
    main()
