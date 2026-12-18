# Scaffold and Source-Paper Cross-Validation for CDK2 Selectivity Prediction

Code and data for a CS541 project comparing three cross-validation splits for a
CDK2-over-CDK1 selectivity ranker.

How you split the data matters more than which model you use. Compounds arrive
in papers, and a paper usually contributes a whole chemical series. Split by
molecular scaffold and most held-out compounds still have a sibling from the
same paper in training. Keep papers whole and that overlap disappears.

## Result

ECFP4 fingerprints, mean over 12 grouped five-fold runs:

| Split | AP | P@20 | Held-out compounds sharing a paper with training |
|---|---|---|---|
| Murcko scaffold | 0.823 | 1.00 | 86.2% |
| Assigned source paper | 0.293 | 0.271 | 24.3% |
| Linked papers (leak-free) | 0.247 | 0.175 | 0.0% |
| Random ranking | 0.084 | 0.083 | — |

Random ranking scores 0.084 under every split, so the drop is lost signal, not
a metric artifact. The ordering holds for all three feature sets.

It also flips a model choice: ECFP4 beats the ErG fingerprint by 0.055 AP under
scaffold CV (95% paired interval 0.012 to 0.105), but by −0.020 (−0.098 to
0.069) under leak-free paper CV, which is no evidence either way.

Group sizes and fold chemistry also differ between splits, so the gap cannot be
attributed to paper overlap alone.

## Layout

```
code/     the six scripts
data/     frozen input corpus and baseline grid
output/   derived results and the figures
```

## Running it

```bash
pip install -r requirements.txt
cd code
python run_cv_detailed.py   # fits models -> OOF_SCORES.npz, PER_SEED_AP.csv
python make_curves.py       # AP intervals, precision-at-k
python test_flip.py         # paired ECFP4-vs-ErG bootstrap
python diag_leakage.py      # counts paper overlap; fits nothing
python make_figures.py      # redraws the figures
```

Everything reads and writes relative to the repository, so it can live
anywhere. `run_cv_detailed.py` self-checks against `data/BASELINES.csv` and is
the slow one: 3 splits x 4 feature blocks x 12 seeds x 5 folds.
`check_overlap.py` recomputes the overlap rates a second, independent way.

## Data notes

`data/CORPUS_FROZEN_V2.csv` is a frozen paired CDK1/CDK2 assay corpus built
from ChEMBL and PubChem: 1,438 compounds, 134 positives. 995 are eligible for
fold assignment and training; metrics are reported on the 743 with confident
labels (57 positives). The other 252 can enter training but are never scored.

Two things worth knowing if you build on this:

- Models train on all 995. The 743 is a *scoring* view, not the training set.
  An earlier version of the overlap diagnostic measured against the 743 and so
  understated overlap (83.3%/21.8% instead of 86.2%/24.3%); it now uses the
  fitted model's real training population.
- `BASELINES.csv` reports `AP` as a 12-seed mean but bootstraps its
  `AP_boot_lo/hi` columns from **seed 0 only**. For canonical-document/ECFP4
  seed 0 gives 0.182 against a 12-seed mean of 0.293, so that row's stored
  interval is centred on the wrong value. `make_curves.py` resamples the
  seed-averaged AP instead. Point estimates are unaffected.

`data/baselines.py` is the original frozen generator, kept for provenance.
