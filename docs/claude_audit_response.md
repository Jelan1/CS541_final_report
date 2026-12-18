# Response to Claude's report audit

17 December 2026. The audit exposed a real mismatch between the overlap diagnostic and the model fit. I recomputed the diagnostic, revised the report and figures, and checked the three-page PDF again. The earlier editorial-pass logs are historical records of the pre-audit draft; their correction notes point here.

| Audit finding | Resolution |
|---|---|
| Overlap diagnostic used only confident-label training compounds, while the classifier used all eligible training compounds. | `diag_leakage.py` and `check_overlap.py` now use confident-label test compounds against all eligible training compounds under the model's fold assignments. Independent runs agree on fold-mean direct overlap: **86.2% scaffold, 24.3% assigned paper, 0.0% linked paper**. The former 83.3%/21.8% values are superseded. |
| Report obscured the fitting and scoring populations. | Abstract, Introduction, Methods, table caption, figure captions, and Limitations now say that **995 eligible compounds (133 positives)** enter folds and fitting; the reported rankings score **743 confident-label compounds (57 positives)**. The other 252 can enter training. |
| Table group counts and fold-strip denominator were easy to misread. | Table caption says 421/186/128 groups count all 995 eligible compounds. Figure 1 fold strips now display all 995, explicitly for seed 0; its overlap panel still averages the 743 scored test compounds over 12 assignments. |
| Random top-20 sentence conflicted with the table. | The prose now reports **1.7** random hits from 200 rankings, consistent with displayed random P@20 = .083 (1.66 hits before rounding). |
| Negative interval used an ambiguous dash. | Results now write negative endpoints with “to”: $-0.098$ to 0.069. |
| Figure 3 included an unexplained assigned-paper estimate. | Results now report its ECFP4 minus ErG AP difference, +0.023 (95% paired interval $-0.047$ to 0.119), beside scaffold and linked-paper estimates. |
| Figure 2c omitted the assigned-paper curve without saying so. | Caption now says the panel shows scaffold and linked-paper curves. |
| Figure 2a and 2b labels rounded more coarsely than the text. | Plot annotations now show AP to three decimals and overlap ticks at 0.0, 24.3, and 86.2. |
| Linked-paper overlap of zero was presented as if it were an empirical surprise. | Abstract, Table 1 caption, Figure 1 caption, and Results state that zero follows from the linked-paper grouping rule. |
| The six-descriptor linked-paper result was visible but not discussed. | Results now note AP 0.098 within the central 95% of random-ranking AP (0.065 to 0.116). |
| Course link and scientific attribution were thin. | Introduction now names supervised learning and generalization to the held-out case. Results connect the split to model choice. Primary sources for molecular frameworks, structured cross-validation, ErG, ECFP4, and Extra Trees are cited. The chronological-validation aside was removed to keep the report within three pages. |
| Sentence-level style was clipped; layout used hard breaks and had underfull warnings. | Prose and captions were revised around the training/scoring distinction and the model-selection argument. Figure and table captions were shortened, and the top-20 paragraph now stays on page 2. The final rendered document has three pages and no overfull boxes. Two column breaks keep the Methods and Limitations paragraphs intact; some underfull spacing warnings remain, without visible collisions or cut-off text. |
| Course code and school affiliation were unverified. | The submitted slide title pages say **CS541**. The author block now matches them and omits the unverified school-affiliation line. |

Verification: `diag_leakage.py` reproduces the corrected rates; `check_overlap.py` independently obtains 0.8616766, 0.2433684, and 0.0 as fold means. The original AP, P@20, and paired-fingerprint CSV values were left intact. All three pages of the final PDF were rendered and inspected after compilation. No prospective assay has been claimed.
