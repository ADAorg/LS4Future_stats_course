"""Optional check. (1) Compare the reruns in halves.pkl with the stored halves in airway_de.json. (2) For each discovery /
replication split used on the T6 winner's-curse slide, predict the share of discovery hits that are significant again (same sign)
from power Phi(|beta| / SE_replication - z), with beta = raw or shrunk discovery lfc and z from the replication half's BH cut-off,
and compare with the observed share.

Usage: python airway_replication_check.py <halves.pkl> <airway_de.json>"""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import norm
res = pd.read_pickle(sys.argv[1]); DE = json.load(open(sys.argv[2]))
LINES = ['N052611', 'N061011', 'N080611', 'N61311']
SPLITS = [['N052611', 'N061011'], ['N052611', 'N080611'], ['N052611', 'N61311']]

# 1. do the reruns match the deck's stored halves?
for k, r in res.items():
    d = DE["subs"][k]; lfc = np.array([v / 100 if v is not None else np.nan for v in d["lfc"]])
    sig = np.array([c == '1' for c in d["sig"]])
    ok = ~np.isnan(lfc) & r.log2FoldChange.notna().to_numpy()
    mysig = (r.padj < 0.05).to_numpy()
    print(f"{k}: lfc corr {np.corrcoef(lfc[ok], r.log2FoldChange.to_numpy()[ok])[0,1]:.4f}, "
          f"max |diff| {np.nanmax(np.abs(lfc[ok]-r.log2FoldChange.to_numpy()[ok])):.3f}, sig deck {sig.sum()} mine {mysig.sum()}, agree {np.mean(sig==mysig):.4f}")

def power(beta, se, zc):   # P(significant AND same sign as beta)
    return norm.cdf(np.abs(beta) / se - zc)

print()
rows = []
for disc in SPLITS:
    rep = [l for l in LINES if l not in disc]
    D, R = res["+".join(sorted(disc))], res["+".join(sorted(rep))]
    ok = D.pvalue.notna() & R.pvalue.notna() & D.log2FoldChange.notna() & R.lfcSE.notna()
    # BH cut-off actually used in the replication half: largest raw p with padj < 0.05
    t = R.pvalue[R.padj < 0.05].max(); zc = norm.ppf(1 - t / 2)
    hits = D.index[ok & (D.padj < 0.05)]
    sets = {"significant": hits,
            "top 50": D.loc[hits].log2FoldChange.abs().sort_values(ascending=False).index[:50],
            "low expr (<30)": hits[D.loc[hits].baseMean < 30]}
    print(f"discovery {'+'.join(disc)}: replication BH cut-off p <= {t:.2e} (|z| >= {zc:.2f})")
    for name, g in sets.items():
        se = R.loc[g, "lfcSE"]; b_raw = D.loc[g, "log2FoldChange"]; b_shr = D.loc[g, "lfc_shrunk"]
        obs = np.mean((R.loc[g, "padj"] < 0.05) & (np.sign(R.loc[g, "log2FoldChange"]) == np.sign(b_raw)))
        p_raw = power(b_raw, se, zc).mean(); p_shr = power(b_shr, se, zc).mean()
        p_raw05 = power(b_raw, se, 1.96).mean()
        rows.append(dict(split='+'.join(disc), genes=name, n=len(g), pred_raw=p_raw, pred_raw_alpha05=p_raw05, pred_shrunk=p_shr, observed=obs,
                         mean_abs_raw=b_raw.abs().mean(), mean_abs_shrunk=b_shr.abs().mean(),
                         rep_same_dir=(np.sign(b_raw) * R.loc[g, "log2FoldChange"]).mean()))
pd.set_option("display.width", 200)
print(pd.DataFrame(rows).round(2).to_string(index=False))
