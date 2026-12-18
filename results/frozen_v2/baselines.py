"""STEP B: re-establish baselines on the frozen corpus, with the grouping leak fixed.

THE LEAK. 80 eligible compounds belong to more than one document. Previous document-grouped CV
assigned each compound ONE canonical document. A compound in documents {A, B}, assigned to A,
therefore sat in A's test fold while B's other compounds trained - which is exactly the train/test
contamination document grouping exists to prevent. Fixed here by grouping on CONNECTED COMPONENTS
of the compound-document bipartite graph: if any compound spans A and B, then A and B are one
group. Both schemes are reported so the brief's reference numbers stay traceable.

METRICS, with the screening fraction stated (the brief is right that '4.10x' with no budget is not
a reportable number). 4.10x was AP / base rate, a whole-ranking quantity, not EF at any fraction.
Reported here: AP, AP/base, and EF at 1%, 5%, 10% of the ranked eligible set, plus P@20.

UNCERTAINTY. Seed agreement is NOT evidence - 12 seeds over one fold structure measure stability.
Intervals come from a GROUP-level bootstrap whose resampling unit is the same unit as the claim.
"""
import numpy as np, pandas as pd
from pathlib import Path
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors, rdReducedGraphs, rdFingerprintGenerator
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import average_precision_score

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "frozen_v2"
NSEED, NFOLD, NBOOT = 12, 5, 400
rng = np.random.default_rng(0)

F = pd.read_csv(OUT / "CORPUS_FROZEN_V2.csv")
F = F[F.eligible_new.astype(bool) & F.fold.notna()].reset_index(drop=True)
y = F.y_new.to_numpy(int)
n = len(F)
print("frozen eligible: %d rows, %d hits" % (n, y.sum()))

# ---- grouping schemes ----
doclists = [str(d).split("|") for d in F.documents]
canon = np.array([d[0] for d in doclists])
G_doc = pd.factorize(canon)[0]

parent = {}
def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb
for i, ds in enumerate(doclists):
    union(("c", i), ("d", ds[0]))
    for d in ds[1:]:
        union(("d", ds[0]), ("d", d))
G_comp = pd.factorize([find(("c", i)) for i in range(n)])[0]
G_scaf = pd.factorize(F.scaffold.fillna("").to_numpy())[0]
print("groups: canonical-document %d, connected-component %d, Murcko scaffold %d"
      % (len(set(G_doc)), len(set(G_comp)), len(set(G_scaf))))
merged = len(set(G_doc)) - len(set(G_comp))
print("  the component scheme merges %d document groups that share compounds" % merged)
big = pd.Series(G_comp).value_counts()
print("  largest component holds %d of %d compounds (%.1f%%)"
      % (big.iloc[0], n, big.iloc[0] / n * 100))
hitgrp = pd.Series(G_comp[y == 1]).nunique()
print("  hit-bearing groups: canonical-doc %d, component %d"
      % (pd.Series(G_doc[y == 1]).nunique(), hitgrp))

# ---- features ----
gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
erg, phys, mor = [], [], []
for s in F.std_smiles:
    m = Chem.MolFromSmiles(s)
    erg.append(np.asarray(rdReducedGraphs.GetErGFingerprint(m), float))
    phys.append([Descriptors.MolWt(m), Descriptors.MolLogP(m), Descriptors.TPSA(m),
                 rdMolDescriptors.CalcNumHBD(m), rdMolDescriptors.CalcNumHBA(m),
                 rdMolDescriptors.CalcNumRotatableBonds(m)])
    mor.append(np.asarray(gen.GetFingerprint(m), np.float32))
ERG = np.nan_to_num(np.array(erg, np.float32))
PHYS = np.nan_to_num(np.array(phys, np.float32))
MOR = np.array(mor, np.float32)
BLOCKS = {"physchem6": PHYS, "ErG": ERG, "ECFP4": MOR}
print("features: physchem %s, ErG %s, ECFP4 %s" % (PHYS.shape, ERG.shape, MOR.shape))

# chemotype weight, as in the banked configuration
gw = F.group.to_numpy(int)


def cv_scores(G, X, seed):
    r = np.random.default_rng(1000 + seed)
    uq = np.array(sorted(set(G))); r.shuffle(uq)
    asg = {v: k % NFOLD for k, v in enumerate(uq)}
    fold = np.array([asg[v] for v in G])
    s = np.full(n, np.nan)
    for f in range(NFOLD):
        te = np.flatnonzero(fold == f); tr = np.flatnonzero(fold != f)
        if len(tr) < 50 or len(te) < 5 or y[tr].sum() < 2:
            continue
        w = 1 / np.bincount(gw[tr], minlength=gw.max() + 1)[gw[tr]]
        m = ExtraTreesClassifier(n_estimators=150, class_weight="balanced", random_state=seed,
                                 n_jobs=1, max_features="sqrt", min_samples_leaf=1)
        m.fit(X[tr], y[tr], sample_weight=w)
        s[te] = m.predict_proba(X[te])[:, list(m.classes_).index(1)]
        del m
    return s


def ef(yy, ss, frac):
    k = max(1, int(round(frac * len(ss))))
    top = np.argsort(-(ss + 1e-9 * rng.random(len(ss))))[:k]
    base = yy.mean()
    return (yy[top].mean() / base) if base > 0 else np.nan


def evaluate(yy, ss):
    o = {"AP": average_precision_score(yy, ss), "base": yy.mean()}
    o["AP_over_base"] = o["AP"] / o["base"]
    for fr in (0.01, 0.05, 0.10):
        o["EF@%d%%" % int(fr * 100)] = ef(yy, ss, fr)
    k = min(20, len(ss))
    top = np.argsort(-(ss + 1e-9 * rng.random(len(ss))))[:k]
    o["P@20"] = yy[top].mean()
    return o


conf = F.confidence.to_numpy()
VIEWS = {"all eligible": np.ones(n, bool),
         "confident only": np.isin(conf, ["confident_positive", "confident_negative"])}
SCHEMES = {"canonical document (previous)": G_doc, "document component (leak-free)": G_comp,
           "Murcko scaffold": G_scaf}

rows = []
for sname, G in SCHEMES.items():
    for bname, X in BLOCKS.items():
        S = np.vstack([cv_scores(G, X, sd) for sd in range(NSEED)])
        for vname, vm in VIEWS.items():
            per = []
            for sd in range(NSEED):
                mm = vm & np.isfinite(S[sd])
                if y[mm].sum() < 3:
                    continue
                per.append(evaluate(y[mm], S[sd][mm]))
            if not per:
                continue
            r = {k: float(np.mean([p[k] for p in per])) for k in per[0]}
            r.update(scheme=sname, block=bname, view=vname, n=int(vm.sum()),
                     hits=int(y[vm].sum()))
            rows.append(r)
        # group bootstrap on AP, resampling the SAME unit as the grouping
        mm = VIEWS["confident only"] & np.isfinite(S[0])
        gu = np.array(sorted(set(G[mm])))
        aps = []
        for _ in range(NBOOT):
            pick = rng.choice(gu, len(gu), replace=True)
            sel = np.isin(G, pick) & mm
            if y[sel].sum() < 3:
                continue
            aps.append(average_precision_score(y[sel], S[0][sel]))
        rows[-1]["AP_boot_lo"] = float(np.percentile(aps, 2.5))
        rows[-1]["AP_boot_hi"] = float(np.percentile(aps, 97.5))
        print("  done %-32s %-10s" % (sname, bname), flush=True)
    # random baseline per scheme
    for vname, vm in VIEWS.items():
        per = [evaluate(y[vm], rng.random(int(vm.sum()))) for _ in range(NSEED)]
        r = {k: float(np.mean([p[k] for p in per])) for k in per[0]}
        r.update(scheme=sname, block="random", view=vname, n=int(vm.sum()),
                 hits=int(y[vm].sum()))
        rows.append(r)

T = pd.DataFrame(rows)
cols = ["scheme", "block", "view", "n", "hits", "base", "AP", "AP_over_base",
        "EF@1%", "EF@5%", "EF@10%", "P@20", "AP_boot_lo", "AP_boot_hi"]
T = T[cols]
T.to_csv(OUT / "BASELINES.csv", index=False)
pd.set_option("display.width", 230)
print()
print("=" * 150)
print("FROZEN BASELINES — screening fractions stated; intervals are GROUP bootstraps matching each scheme")
print("=" * 150)
for sname in SCHEMES:
    print()
    print("### %s" % sname)
    print(T[T.scheme == sname].drop(columns=["scheme"])
          .to_string(index=False, float_format=lambda v: "%.4f" % v))
