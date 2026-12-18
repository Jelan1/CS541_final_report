"""Re-run the frozen BASELINES experiment, keeping everything the figures need.

Identical pipeline to results/frozen_v2/baselines.py (same seeds, same fold rule,
same ExtraTrees settings, same chemotype sample weights) but it also saves the
out-of-fold score matrices and the per-seed metrics, which BASELINES.csv averages
away. The printed headline AP must reproduce BASELINES.csv or the figures are
not describing the frozen result."""
import numpy as np, pandas as pd, json
from pathlib import Path
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors, rdReducedGraphs, rdFingerprintGenerator
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import average_precision_score

RDLogger.DisableLog("rdApp.*")
ROOT = Path(__file__).resolve().parents[1]
FRZ = ROOT / "results" / "frozen_v2"
HERE = Path(__file__).parent
NSEED, NFOLD = 12, 5
rng = np.random.default_rng(0)

F = pd.read_csv(FRZ / "CORPUS_FROZEN_V2.csv")
F = F[F.eligible_new.astype(bool) & F.fold.notna()].reset_index(drop=True)
y = F.y_new.to_numpy(int)
n = len(F)

doclists = [str(d).split("|") for d in F.documents]
canon = np.array([d[0] for d in doclists])
G_doc = pd.factorize(pd.Index(canon))[0]
parent = {}
def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[ra] = rb
for i, ds in enumerate(doclists):
    union(("c", i), ("d", ds[0]))
    for d in ds[1:]: union(("d", ds[0]), ("d", d))
G_comp = pd.factorize(pd.Index([str(find(("c", i))) for i in range(n)]))[0]
G_scaf = pd.factorize(pd.Index(F.scaffold.fillna("").to_numpy()))[0]

gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
erg, phys, mor = [], [], []
for s in F.std_smiles:
    m = Chem.MolFromSmiles(s)
    erg.append(np.asarray(rdReducedGraphs.GetErGFingerprint(m), float))
    phys.append([Descriptors.MolWt(m), Descriptors.MolLogP(m), Descriptors.TPSA(m),
                 rdMolDescriptors.CalcNumHBD(m), rdMolDescriptors.CalcNumHBA(m),
                 rdMolDescriptors.CalcNumRotatableBonds(m)])
    mor.append(np.asarray(gen.GetFingerprint(m), np.float32))
BLOCKS = {"physchem6": np.nan_to_num(np.array(phys, np.float32)),
          "ErG": np.nan_to_num(np.array(erg, np.float32)),
          "ECFP4": np.array(mor, np.float32)}
gw = F.group.to_numpy(int)

def cv_scores(G, X, seed):
    r = np.random.default_rng(1000 + seed)
    uq = np.array(sorted(set(G))); r.shuffle(uq)
    asg = {v: k % NFOLD for k, v in enumerate(uq)}
    fold = np.array([asg[v] for v in G])
    s = np.full(n, np.nan)
    for f in range(NFOLD):
        te = np.flatnonzero(fold == f); tr = np.flatnonzero(fold != f)
        if len(tr) < 50 or len(te) < 5 or y[tr].sum() < 2: continue
        w = 1 / np.bincount(gw[tr], minlength=gw.max() + 1)[gw[tr]]
        m = ExtraTreesClassifier(n_estimators=150, class_weight="balanced", random_state=seed,
                                 n_jobs=-1, max_features="sqrt", min_samples_leaf=1)
        m.fit(X[tr], y[tr], sample_weight=w)
        s[te] = m.predict_proba(X[te])[:, list(m.classes_).index(1)]
        del m
    return s

conf = F.confidence.to_numpy()
VIEWS = {"all eligible": np.ones(n, bool),
         "confident only": np.isin(conf, ["confident_positive", "confident_negative"])}
SCHEMES = {"canonical document (previous)": G_doc,
           "document component (leak-free)": G_comp,
           "Murcko scaffold": G_scaf}

store, per_seed = {}, []
for sname, G in SCHEMES.items():
    for bname, X in BLOCKS.items():
        S = np.vstack([cv_scores(G, X, sd) for sd in range(NSEED)])
        store["%s|%s" % (sname, bname)] = S
        for vname, vm in VIEWS.items():
            for sd in range(NSEED):
                mm = vm & np.isfinite(S[sd])
                if y[mm].sum() < 3: continue
                per_seed.append(dict(scheme=sname, block=bname, view=vname, seed=sd,
                                     AP=average_precision_score(y[mm], S[sd][mm])))
        print("done %-32s %-10s" % (sname, bname), flush=True)
    # random control, same seeds, scored on the same masks
    for vname, vm in VIEWS.items():
        for sd in range(NSEED):
            rr = np.random.default_rng(5000 + sd).random(int(vm.sum()))
            per_seed.append(dict(scheme=sname, block="random", view=vname, seed=sd,
                                 AP=average_precision_score(y[vm], rr)))

np.savez_compressed(HERE / "OOF_SCORES.npz", y=y, conf=VIEWS["confident only"],
                    G_doc=G_doc, G_comp=G_comp, G_scaf=G_scaf, **store)
P = pd.DataFrame(per_seed)
P.to_csv(HERE / "PER_SEED_AP.csv", index=False)

chk = (P[P.view == "confident only"].groupby(["scheme", "block"]).AP.mean().round(4))
print("\n--- reproduction check against BASELINES.csv (confident only) ---")
B = pd.read_csv(FRZ / "BASELINES.csv")
B = B[B.view == "confident only"].set_index(["scheme", "block"]).AP.round(4)
cmp = pd.DataFrame({"rerun": chk, "frozen": B}).dropna()
cmp["delta"] = (cmp.rerun - cmp.frozen).round(4)
print(cmp.to_string())
print("\nmax |delta| = %.4f" % cmp.delta.abs().max())
