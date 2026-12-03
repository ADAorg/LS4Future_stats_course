"""Build slides/_build/airway_disp.json for the Day 2 T6 "deseq" slide: what DESeq2 does to each gene, on the full paired
airway analysis (8 samples, ~ celltype + dex, genes with >= 10 reads in total, as in the HO6 notebook).

Exports: size factors and total reads per sample; per-gene mean count with the gene-wise, fitted (trend) and final
dispersions for a random subsample of genes (the plot); the trend on a grid; and the counts behind padj
(genes tested, genes removed by independent filtering, padj < 0.05).
Values are packed as round(100 * log10(x)) to keep the deck small. Written ASCII-escaped (build.py reads with the default encoding).

Usage: python make_airway_dispersion.py <data_dir> <out airway_disp.json>"""
import sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

DATA, OUT = sys.argv[1], sys.argv[2]
N_PLOT = 5000


def main():
    counts = pd.read_csv(f"{DATA}/airway_scaledcounts.csv", index_col=0).round().astype(int)
    meta = pd.read_csv(f"{DATA}/airway_metadata.csv", index_col=0).loc[counts.columns]
    counts = counts[counts.sum(axis=1) >= 10]
    dds = DeseqDataSet(counts=counts.T, metadata=meta, design_factors=["celltype", "dex"], ref_level=["dex", "control"], quiet=True, n_cpus=4)
    dds.deseq2()
    ds = DeseqStats(dds, contrast=["dex", "treated", "control"], quiet=True, n_cpus=4); ds.summary()
    r = ds.results_df

    sf = pd.Series(dds.obs["size_factors"].to_numpy(), index=dds.obs_names)
    samples = [{"id": s, "cell": meta.loc[s, "celltype"], "dex": meta.loc[s, "dex"], "total": int(counts[s].sum()), "sf": round(float(sf[s]), 3)}
               for s in meta.sort_values(["celltype", "dex"]).index]

    bm = r.baseMean.to_numpy()
    gw = np.asarray(dds.var["genewise_dispersions"], float)
    fit = np.asarray(dds.var["fitted_dispersions"], float)
    fin = np.asarray(dds.var["dispersions"], float)
    ok = np.isfinite(gw) & np.isfinite(fin) & np.isfinite(fit) & (bm > 0) & (gw > 0) & (fin > 0)
    idx = np.random.default_rng(1).choice(np.flatnonzero(ok), size=min(N_PLOT, ok.sum()), replace=False)
    L = lambda v: [int(round(100 * np.log10(x))) for x in v]
    o = np.argsort(bm[ok]); xs, ys = np.log10(bm[ok][o]), np.log10(fit[ok][o])
    grid = np.arange(np.ceil(xs.min() * 10) / 10, xs.max(), 0.1)
    trend = np.interp(grid, xs, ys)

    tested = int(r.pvalue.notna().sum()); filtered = int((r.pvalue.notna() & r.padj.isna()).sum()); sig = int((r.padj < 0.05).sum())
    out = {"samples": samples, "bm": L(bm[idx]), "gw": L(gw[idx]), "fin": L(fin[idx]),
           "trend": {"x": [round(float(v), 2) for v in grid], "y": [round(float(v), 3) for v in trend]},
           "n_genes": int(len(r)), "tested": tested, "filtered": filtered, "sig": sig,
           "median_gw": float(np.median(gw[ok])), "n_plot": int(len(idx))}
    json.dump(out, open(OUT, "w", encoding="utf8"), ensure_ascii=True, separators=(",", ":"))
    print(json.dumps({k: v for k, v in out.items() if k not in ("bm", "gw", "fin", "trend")}, indent=1))
    # how much the final dispersions moved towards the trend, by expression
    b = pd.cut(bm[ok], [0, 10, 100, 1000, np.inf])
    print(pd.DataFrame({"genewise": np.log10(gw[ok]), "final": np.log10(fin[ok]), "trend": np.log10(fit[ok])}).groupby(b).median().round(2))


if __name__ == "__main__":
    main()
