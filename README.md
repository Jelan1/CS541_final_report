# Scaffold and Source-Paper Cross-Validation for CDK2 Selectivity Prediction

Code, data and report for a CS541 project comparing three cross-validation
splits for a CDK2-over-CDK1 selectivity ranker.

The question is how you split the data, not which model you use. Compounds in a
medicinal-chemistry corpus arrive in papers, and a paper usually contributes a
whole chemical series at once. Split by molecular scaffold and most held-out
compounds still have a sibling from the same paper sitting in the training set.
Split so that papers stay whole and that overlap disappears. The two protocols
score the same model very differently.

## Result

With ECFP4 fingerprints, mean average precision over 12 grouped five-fold runs:

| Split | AP | P@20 | Test compounds sharing a paper with training |
|---|---|---|---|
| Murcko scaffold | 0.823 | 1.00 | 86.2% |
| Assigned source paper | 0.293 | 0.271 | 24.3% |
| Linked papers (leak-free) | 0.247 | 0.175 | 0.0% |
| Random ranking | 0.084 | 0.083 | — |

Random ranking scores 0.084 under *every* split, so the drop is lost signal
rather than a metric artifact. The ordering holds for all three feature sets,
so it is the protocol and not the fingerprint.

It also changes a model-selection decision. ECFP4 beats the ErG reduced-graph
fingerprint by 0.055 AP under scaffold CV (95% paired interval 0.012 to 0.105,
clear of zero); under leak-free paper CV the difference is −0.020 (−0.098 to
0.069), which is no evidence either way.

Group sizes and fold chemistry also change between splits, so the AP gap cannot
be attributed to paper overlap alone. The report says so.

## Layout

```
report/      the paper (LaTeX source, built PDF, figures, ACL style files)
analysis/    the scripts, their derived outputs, and the generated figures
results/     the frozen input corpus and the frozen baseline grid
docs/        editorial and audit logs kept during the revisions
```

## Reproducing it

```bash
pip install -r requirements.txt
cd analysis
python run_cv_detailed.py    # fits the models, writes OOF_SCORES.npz + PER_SEED_AP.csv
python make_curves.py        # AP intervals and precision-at-k curves
python test_flip.py          # paired ECFP4-vs-ErG bootstrap
python diag_leakage.py       # counts paper overlap; fits nothing
python make_figures.py       # redraws the three report figures
```

`run_cv_detailed.py` ends with an automatic check against the frozen
`results/frozen_v2/BASELINES.csv`; all nine fitted cells should match to four
decimal places. `check_overlap.py` recomputes the overlap rates a second,
independent way.

Scripts resolve their own paths relative to this repository, so it can live
anywhere. Expect `run_cv_detailed.py` to take a while: 3 grouping rules x 4
feature blocks x 12 seeds x 5 folds.

The report is built with [Tectonic](https://tectonic-typesetting.github.io/):

```bash
cd report
tectonic -X compile CS541_ACL_Cross_Validation_Report.tex
```

## What each script answers

| Script | Question |
|---|---|
| `run_cv_detailed.py` | What does each split score, per seed and per fold? |
| `diag_leakage.py` | How often does a held-out compound keep a same-paper compound in training? |
| `check_overlap.py` | Independent recomputation of that overlap. |
| `make_curves.py` | Group-bootstrap intervals and precision at k. |
| `test_flip.py` | Does the split change which fingerprint wins? |
| `make_figures.py` | The three figures in the report. |

## Notes on the data

`results/frozen_v2/CORPUS_FROZEN_V2.csv` is a frozen snapshot of a paired
CDK1/CDK2 assay corpus assembled from ChEMBL and PubChem: 1,438 compounds, 134
meeting the positive-label rule. 995 are eligible for fold assignment and
training; metrics are reported on the 743 with confident labels (57 positives).
Those 252 lower-confidence compounds can enter training but are never scored.

Two measurement details worth knowing if you build on this:

- Models train on all 995 eligible compounds. The 743 is a *scoring* view, not
  the training set. An earlier version of the overlap diagnostic measured
  against the 743 and so understated the overlap (83.3%/21.8% rather than
  86.2%/24.3%); it now uses the fitted model's actual training population.
- `BASELINES.csv` reports `AP` as a 12-seed mean but its `AP_boot_lo/hi`
  columns bootstrap **seed 0 only**. For canonical-document/ECFP4 seed 0 gives
  0.182 against the 12-seed mean of 0.293, so that row's stored interval is
  centred on the wrong value. `make_curves.py` resamples the seed-averaged AP
  instead, and that is what the report plots. Point estimates are unaffected.

`baselines.py` is the original frozen generator, included for provenance with
only its root path made relative.
