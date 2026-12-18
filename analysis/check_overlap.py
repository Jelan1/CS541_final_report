"""Audit overlap measurements under the report's existing fold assignments."""
from pathlib import Path

import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
data = pd.read_csv(root / "results/frozen_v2/CORPUS_FROZEN_V2.csv")
data = data[data.eligible_new.astype(bool) & data.fold.notna()].reset_index(drop=True)
docs = [set(str(item).split("|")) for item in data.documents]
conf = np.isin(data.confidence, ["confident_positive", "confident_negative"])
z = np.load(root / "analysis/OOF_SCORES.npz")

for name, groups in [("scaffold", z["G_scaf"]), ("canonical", z["G_doc"]), ("component", z["G_comp"])]:
    fold_component_rates = []
    fold_direct_rates = []
    total_comp = total_direct = total_test = 0
    for seed in range(12):
        rng = np.random.default_rng(1000 + seed)
        unique = np.array(sorted(set(groups)))
        rng.shuffle(unique)
        assignment = {v: k % 5 for k, v in enumerate(unique)}
        fold = np.array([assignment[v] for v in groups])
        for f in range(5):
            te = np.flatnonzero((fold == f) & conf)
            tr = np.flatnonzero(fold != f)
            if len(te) < 5 or len(tr) < 50 or data.y_new.to_numpy(int)[tr].sum() < 2:
                continue
            train_components = set(z["G_comp"][tr])
            train_documents = set().union(*(docs[i] for i in tr))
            comp = np.isin(z["G_comp"][te], list(train_components))
            direct = np.array([bool(docs[i] & train_documents) for i in te])
            fold_component_rates.append(comp.mean())
            fold_direct_rates.append(direct.mean())
            total_comp += comp.sum()
            total_direct += direct.sum()
            total_test += len(te)
    print(name, "fold-mean component", np.mean(fold_component_rates),
          "pooled component", total_comp / total_test,
          "fold-mean shared-document", np.mean(fold_direct_rates),
          "pooled shared-document", total_direct / total_test,
          "tested", total_test)
