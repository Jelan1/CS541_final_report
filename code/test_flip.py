"""Is the ECFP4-over-ErG ordering real under each protocol?

Paired group bootstrap: the same resampled groups score both representations, so
the comparison is on the unit the protocol groups on, not on seeds (seed agreement
measures stability of one fold structure, not evidence)."""
import numpy as np, pandas as pd
from pathlib import Path
from sklearn.metrics import average_precision_score

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "output"
HERE.mkdir(exist_ok=True)
Z = np.load(HERE / "OOF_SCORES.npz")
y, conf = Z["y"], Z["conf"].astype(bool)
G = {"Murcko scaffold": Z["G_scaf"], "canonical document (previous)": Z["G_doc"],
     "document component (leak-free)": Z["G_comp"]}
rng = np.random.default_rng(11)

print("paired group bootstrap of AP(ECFP4) - AP(ErG), 1500 resamples, confident subset\n")
out = []
for scheme, g in G.items():
    A = Z["%s|ECFP4" % scheme]; B = Z["%s|ErG" % scheme]
    mm = conf & np.isfinite(A[0]) & np.isfinite(B[0])
    yy, Am, Bm, gm = y[mm], A[:, mm], B[:, mm], g[mm]
    gu = np.array(sorted(set(gm)))
    where = {q: np.flatnonzero(gm == q) for q in gu}
    d = []
    for _ in range(1500):
        idx = np.concatenate([where[q] for q in rng.choice(gu, len(gu), replace=True)])
        if yy[idx].sum() < 3: continue
        yb = yy[idx]
        d.append(np.mean([average_precision_score(yb, s[idx]) for s in Am]) -
                 np.mean([average_precision_score(yb, s[idx]) for s in Bm]))
    d = np.array(d)
    lo, hi = np.percentile(d, [2.5, 97.5])
    # also the per-seed paired spread, for reference only
    ps = [average_precision_score(y[conf], A[s][conf]) - average_precision_score(y[conf], B[s][conf])
          for s in range(12)]
    out.append(dict(scheme=scheme, mean_diff=d.mean(), lo=lo, hi=hi,
                    p_ECFP4_better=(d > 0).mean(), seed_mean=np.mean(ps), seed_sd=np.std(ps)))
    print("%-32s  diff %+.3f  95%% CI [%+.3f, %+.3f]  P(ECFP4>ErG)=%.2f   | per-seed %+.3f +- %.3f"
          % (scheme, d.mean(), lo, hi, (d > 0).mean(), np.mean(ps), np.std(ps)))
pd.DataFrame(out).to_csv(HERE / "FLIP_TEST.csv", index=False)
print("\nwrote FLIP_TEST.csv")
