"""Count document overlap against the training compounds used by the fitted model.

The direct measure asks whether a test compound shares any source document with
a training compound. A second measure tracks its linked document component.
"""
import numpy as np, pandas as pd
from pathlib import Path
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "frozen_v2"

F = pd.read_csv(OUT / "CORPUS_FROZEN_V2.csv")
F = F[F.eligible_new.astype(bool) & F.fold.notna()].reset_index(drop=True)
y = F.y_new.to_numpy(int)
n = len(F)
conf = np.isin(F.confidence, ["confident_positive", "confident_negative"])
print("eligible %d rows, %d hits | confident %d rows, %d hits" % (n, y.sum(), conf.sum(), y[conf].sum()))

doclists = [str(d).split("|") for d in F.documents]
docsets = [set(d) for d in doclists]
canon = np.array([d[0] for d in doclists])
G_doc = pd.factorize(canon)[0]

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
G_comp = pd.factorize([find(("c", i)) for i in range(n)])[0]
G_scaf = pd.factorize(F.scaffold.fillna("").to_numpy())[0]

print("\n--- structure of the corpus ---")
print("documents (canonical)        %d" % len(set(G_doc)))
print("document components          %d  (merges %d doc groups that share a compound)"
      % (len(set(G_comp)), len(set(G_doc)) - len(set(G_comp))))
print("Murcko scaffolds             %d" % len(set(G_scaf)))
print("compounds in >1 document     %d" % sum(len(set(d)) > 1 for d in doclists))

# how many scaffolds per document, how many documents per scaffold
d2s = pd.DataFrame({"doc": canon, "scaf": G_scaf}).drop_duplicates()
scaf_per_doc = d2s.groupby("doc").scaf.nunique()
doc_per_scaf = d2s.groupby("scaf").doc.nunique()
print("\nscaffolds per document: median %.0f, mean %.2f, max %d; %.1f%% of documents report >1 scaffold"
      % (scaf_per_doc.median(), scaf_per_doc.mean(), scaf_per_doc.max(), (scaf_per_doc > 1).mean()*100))
print("documents per scaffold: median %.0f, mean %.2f, max %d; %.1f%% of scaffolds appear in >1 document"
      % (doc_per_scaf.median(), doc_per_scaf.mean(), doc_per_scaf.max(), (doc_per_scaf > 1).mean()*100))

# Direct shared-document overlap and broader linked-component overlap.
print("\n--- document overlap in held-out folds ---")
print("For each test compound: does a training compound share an actual document ID?")
print("A second rate counts overlap in the broader linked-document component.")
print("Unweighted fold means over 12 seeds x 5 folds: confident test compounds, all eligible training compounds.\n")

rows = []
for scheme, G in [("Murcko scaffold", G_scaf), ("canonical document", G_doc),
                  ("document component", G_comp)]:
    direct_frac, component_frac = [], []
    for seed in range(12):
        r = np.random.default_rng(1000 + seed)
        uq = np.array(sorted(set(G))); r.shuffle(uq)
        asg = {v: k % 5 for k, v in enumerate(uq)}
        fold = np.array([asg[v] for v in G])
        for f in range(5):
            te = np.flatnonzero((fold == f) & conf); tr = np.flatnonzero(fold != f)
            if len(te) < 5 or len(tr) < 50 or y[tr].sum() < 2: continue
            training_docs = set().union(*(docsets[i] for i in tr))
            direct_hit = np.array([bool(docsets[i] & training_docs) for i in te])
            component_hit = np.isin(G_comp[te], list(set(G_comp[tr])))
            direct_frac.append(direct_hit.mean())
            component_frac.append(component_hit.mean())
    rows.append(dict(scheme=scheme, groups=len(set(G)),
                     pct_test_with_shared_document_in_train=100*np.mean(direct_frac),
                     pct_test_with_linked_component_in_train=100*np.mean(component_frac)))
    print("%-22s %5d groups | direct paper overlap %5.1f%% | component overlap %5.1f%%"
          % (scheme, len(set(G)), 100*np.mean(direct_frac), 100*np.mean(component_frac)))

pd.DataFrame(rows).to_csv(Path(__file__).with_name("LEAKAGE_DIAGNOSTIC.csv"), index=False)
print("\nwrote LEAKAGE_DIAGNOSTIC.csv")
