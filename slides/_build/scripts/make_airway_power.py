"""Build slides/_build/airway_power.json: per-gene power to detect a prescribed log2 fold change, from PyDESeq2 lfcSE,
averaged within expression bins, for the full paired airway analysis (4 cell lines) and for 2-cell-line halves (mean over the 6 halves).
power_g(b) = Phi(b/SE_g - z) + Phi(-b/SE_g - z), z from the BH cut-off each analysis actually reached (largest p with padj < 0.05).
Written ASCII-escaped, because build.py reads the JSON files with the system default encoding.

Step 3. Usage: python make_airway_power.py <halves.pkl> <full.pkl> <out airway_power.json>"""
import sys, json
import numpy as np, pandas as pd
from scipy.stats import norm

HALVES, FULL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
bins = [0, 10, 30, 100, 300, 1000, np.inf]; labels = ["< 10", "10–30", "30–100", "100–300", "300–1,000", "> 1,000"]
grid = np.round(np.arange(0, 5.0001, 0.05), 2)


def summarise(r):
    r = r[r.lfcSE.notna() & r.pvalue.notna()]
    t = r.pvalue[r.padj < 0.05].max(); z = norm.ppf(1 - t / 2)
    b = pd.cut(r.baseMean, bins, labels=labels)
    out = {"z": z, "cut": t, "bins": []}
    for lab in labels:
        se = r.lfcSE[b == lab].to_numpy()
        curve = [float(np.mean(norm.cdf(g / se - z) + norm.cdf(-g / se - z))) for g in grid]
        out["bins"].append({"n": len(se), "se": float(np.median(se)), "mde": float(np.median((z + norm.ppf(.8)) * se)), "curve": curve})
    return out


full = summarise(pd.read_pickle(FULL))
hs = [summarise(v) for v in pd.read_pickle(HALVES).values()]
half = {"z": float(np.mean([h["z"] for h in hs])), "cut": float(np.mean([h["cut"] for h in hs])), "bins": []}
for i in range(len(labels)):
    half["bins"].append({k: float(np.mean([h["bins"][i][k] for h in hs])) for k in ["n", "se", "mde"]})
    half["bins"][-1]["curve"] = list(np.mean([h["bins"][i]["curve"] for h in hs], axis=0))

r3 = lambda v: round(float(v), 3)
pack = lambda s: {"z": r3(s["z"]), "cut": float(f"{s['cut']:.2g}"),
                  "bins": [{"n": int(round(b["n"])), "se": r3(b["se"]), "mde": r3(b["mde"]), "curve": [r3(c) for c in b["curve"]]} for b in s["bins"]]}
json.dump({"labels": labels, "grid": [float(g) for g in grid], "full": pack(full), "half": pack(half)},
          open(OUT, "w", encoding="utf8"), ensure_ascii=True, separators=(",", ":"))
print("full z", full["z"], [(b["n"], round(b["se"], 2), round(2 ** b["mde"], 1)) for b in full["bins"]])
print("half z", half["z"], [(round(b["n"]), round(b["se"], 2), round(2 ** b["mde"], 1)) for b in half["bins"]])
