"""Precision-at-k and group-bootstrap intervals from the saved out-of-fold scores.

The interval is bootstrapped around the SAME quantity the tables and figures
report: the mean AP over the 12 fold assignments. The frozen baselines.py
resampled seed 0 only, which leaves the interval centred on one fold structure
rather than on the reported mean (visible as an off-centre bar in a plot).
Resampling unit is the group the scheme holds out, so the interval matches the
claim."""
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
rng = np.random.default_rng(7)
KMAX, NBOOT = 50, 1500

def pk_curve(yy, S):
    out = np.zeros(KMAX)
    for s in S:
        order = np.argsort(-(s + 1e-9 * rng.random(len(s))))
        out += np.cumsum(yy[order])[:KMAX] / np.arange(1, KMAX + 1)
    return out / len(S)

rows, curves = [], {}
for scheme in G:
    for block in ["physchem6", "ErG", "ECFP4"]:
        S = Z["%s|%s" % (scheme, block)]
        mm = conf & np.isfinite(S[0])
        yy, Sm, gm = y[mm], S[:, mm], G[scheme][mm]
        curves[(scheme, block)] = pk_curve(yy, Sm)
        per_seed = np.array([average_precision_score(yy, s) for s in Sm])
        gu = np.array(sorted(set(gm)))
        where = {g: np.flatnonzero(gm == g) for g in gu}
        boot = []
        for _ in range(NBOOT):
            idx = np.concatenate([where[g] for g in rng.choice(gu, len(gu), replace=True)])
            if yy[idx].sum() < 3: continue
            yb = yy[idx]
            boot.append(np.mean([average_precision_score(yb, s[idx]) for s in Sm]))
        rows.append(dict(scheme=scheme, block=block, AP=float(per_seed.mean()),
                         AP_sd=float(per_seed.std()),
                         boot_lo=float(np.percentile(boot, 2.5)),
                         boot_hi=float(np.percentile(boot, 97.5)),
                         P_at_10=float(curves[(scheme, block)][9]),
                         P_at_20=float(curves[(scheme, block)][19])))
        print("  %-32s %-10s AP %.3f [%.3f, %.3f]" % (scheme, block, rows[-1]["AP"],
              rows[-1]["boot_lo"], rows[-1]["boot_hi"]), flush=True)

rand = [average_precision_score(y[conf], np.random.default_rng(5000+s).random(conf.sum()))
        for s in range(200)]
print("\nbase rate %.4f | random AP %.4f [%.4f, %.4f]"
      % (y[conf].mean(), np.mean(rand), np.percentile(rand, 2.5), np.percentile(rand, 97.5)))
rc = np.zeros(KMAX)
for s in range(200):
    order = np.argsort(-np.random.default_rng(5000+s).random(conf.sum()))
    rc += np.cumsum(y[conf][order])[:KMAX] / np.arange(1, KMAX+1)
curves[("random", "random")] = rc / 200

pd.DataFrame(rows).to_csv(HERE / "AP_WITH_INTERVALS.csv", index=False)
C = pd.DataFrame({("%s|%s" % k): v for k, v in curves.items()}, index=np.arange(1, KMAX+1))
C.index.name = "k"; C.to_csv(HERE / "PRECISION_AT_K.csv")
np.save(HERE / "random_ap.npy", np.array(rand))
T = pd.DataFrame(rows)
print("\n--- AP by representation and holdout rule (confident only) ---")
print(T.pivot(index="block", columns="scheme", values="AP").round(3).to_string())
print("\n--- P@20 ---")
print(T.pivot(index="block", columns="scheme", values="P_at_20").round(3).to_string())
