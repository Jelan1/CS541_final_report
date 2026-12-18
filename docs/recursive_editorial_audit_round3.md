# Third literary audit: CS541 ACL report

17 December 2026. Scope: title, section headings, body prose, captions, table notes, plot titles, axes, annotations, and legends. This audit changed wording and layout, not the model outputs, intervals, sample definitions, or scientific conclusions. The reviewed artifact is `CS541_ACL_Cross_Validation_Report.pdf`.

## Research used to set the checks

- [Reinhart et al. (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11874169/) report a noun-heavy, informationally dense tendency in instruction-tuned model prose. I checked noun stacks and restored concrete actors and verbs where they helped.
- [Bagdasarov and Alves (2025)](https://aclanthology.org/2025.lm4dh-1.4/) find differences in lexical and syntactic patterns in scientific text. I checked repeated sentence shapes and stock evaluative verbs, while retaining normal technical terms.
- [Geng and Trotta (2025)](https://aclanthology.org/2025.findings-acl.657/) show that lists of conspicuous AI-associated words shift over time. Word screening was a prompt for close reading, not a substitute for it.
- [Schmalz and Tack (2025)](https://aclanthology.org/2025.bea-1.71/) find limited transfer for a fixed AI-vocabulary list across models and student writing. I did not treat any detector or keyword count as proof of authorship.

## Recursive review protocol

Each numbered pass examined one literary feature. **Audit A** read the current wording adversarially for templated phrasing, repeated syntax, nominalized abstractions, and unnecessary polish. **Audit B** read the same text as a CS541 student with biochemistry background would: scientific convention, digestible explanations, and exact relation to the graph or method. A pass was closed only when both audits passed on the same revision. A failure returned that pass to its beginning, increased its inner-loop index, and reran *both* audits. `0 → 1` below means the first reading failed and the revised text passed both checks on the next reading; `0 → 2` means another revision was needed. `0` means both checks passed on the first reading. Earlier round logs describe earlier drafts and are superseded where they differ from this one.

| Pass | Literary feature | Inner loop | Audit A: adversarial style reading | Audit B: adversarial student/science reading |
|---:|---|:---:|---|---|
| 1 | Paper title | 0 → 1 | Replaced the heavy “Source-Document ... in” construction with a shorter source-paper title; final title has no slogan or inflated claim. | Final title names the two split families, target, and prediction task in conventional paper style. |
| 2 | Main section names | 0 → 1 | “Cross-Validation Groups” sounded like a methods inventory; “Validation Splits” is plainer. | Introduction, Validation Splits, Data and Methods, Results, Discussion, and Limitations follow a familiar scientific order. |
| 3 | Results subheadings | 0 | No rhetorical or conclusion-bearing subheadings remain. | “Average precision by split,” “Shared-paper overlap,” “Fingerprint comparison,” and “Precision at 20” describe the measurements. |
| 4 | Abstract opening | 0 → 2 | Removed a dense opening that packed fitting, scoring, and the comparison into one sentence; a later edit restored the noun after “743.” | The opening distinguishes fold assignment from scored held-out predictions without implying each fold trained on all 995. |
| 5 | Abstract numbers | 0 → 1 | Repeated “grouping” gave way to parallel but readable fold names. | The three AP values and random reference remain in the same order as Table 1. |
| 6 | Abstract overlap statement | 0 → 1 | Removed the clipped sentence “The last rate is zero by construction.” | Linked-paper zero is described as a consequence of the rule, while the two measured nonzero rates keep their scored-test denominator. |
| 7 | Abstract inference | 0 → 1 | Cut a generic, overconfident takeaway. | The text names group size and chemistry as additional differences and does not assign the AP gap wholly to overlap. |
| 8 | Abstract ending | 0 → 1 | The closing sentence now states the intended ranking task without a promotional flourish. | The conclusion stays retrospective and specific to new-paper screening. |
| 9 | Introduction aim | 0 → 1 | Replaced “This project ranks ...” with a direct account of the goal. | CDK2/CDK1 preference and follow-up assays are explained before the validation rules. |
| 10 | Biochemical notation | 0 → 2 | Removed a textbook-like “Within an assay” preface and checked the clipped result. | IC$_{50}$ now has standard subscript notation and its lower-is-stronger meaning remains explicit. |
| 11 | Positive-label sentence | 0 → 1 | Made the subject “A positive label” instead of a procedural abstraction. | The 30-fold threshold and potency checks remain; no unverified assay cutoff was invented. |
| 12 | Supervised-learning bridge | 0 → 1 | Replaced a noun-heavy explanation of a “score estimating generalization” with a classifier action and a held-out question. | Fingerprints, paired-assay labels, and what each split tests connect the work directly to the course. |
| 13 | Speech-recognition analogy | 0 → 2 | Shortened a formulaic “A similar split choice arises” transition. | The final analogy specifically says linked-paper folds, since the assigned-paper rule can leave source overlap. |
| 14 | Corpus paragraph | 0 → 2 | Removed short, repeated count sentences and restored “compounds” after 743. | The 1,438/995/743/252/57 populations and the 92.3% all-negative example remain legible and consistent. |
| 15 | Scaffold rule | 0 → 1 | Reduced mechanical repetition of “split” and “paper.” | Ring-and-linker grouping is explained at the level needed to understand why a paper can cross folds. |
| 16 | Assigned-paper rule | 0 → 1 | “The first paper split” became a name with a clear grammatical subject. | The 80 compounds appearing in multiple papers explain the residual overlap. |
| 17 | Linked-paper rule | 0 → 1 | Removed an unnecessary “stricter split” judgment and a meta sentence about what the report shows. | Connected papers stay together; the 186-to-128 group change is tied to that rule. |
| 18 | Feature description | 0 → 1 | Replaced an inventory opening with a sentence about each molecule's representation. | Descriptors, ErG, ECFP4, and local atom environments keep their technical names and citations. |
| 19 | Classifier description | 0 → 2 | Joined a clipped “Only the grouping rule changed” sentence to the model specification. | Tree count, weights, and fixed settings across rules remain explicit. |
| 20 | CV protocol name | 0 → 1 | Shortened procedural narration without dropping the agent of the action. | Twelve runs of grouped five-fold CV are distinguished from leave-one-group-out. |
| 21 | Ranking-metric rationale | 0 → 1 | The AP explanation now follows the rare-positive count instead of sounding like a glossary entry. | AP and precision at $k$ each receive a short definition suited to this screen. |
| 22 | Interval and random-reference prose | 0 | No “robust” or “significant” language substitutes for the actual resampling description. | Group resampling, saved out-of-fold rankings, 12 seeds, 200 random rankings, and the 0.065–0.116 interval remain stated. |
| 23 | AP result paragraph | 0 → 1 | Replaced a three-item recital with one readable direction of change. | AP values, the 0.576 difference, nonoverlapping intervals, and the random mean remain exact. |
| 24 | Overlap result paragraph | 0 → 1 | Removed the vague phrase “not a strict predictor” and gave a concrete counterexample. | The 86.2/24.3/0.0 rates, ErG's rounded 0.276 under both paper rules, and six-descriptor 0.098 are preserved. |
| 25 | Fingerprint comparison | 0 → 1 | Broke an overpacked interval sentence into scaffold, assigned-paper, and linked-paper statements. | Both paper-split intervals include zero; only the scaffold result supports a clear ECFP4 advantage. |
| 26 | Top-20 paragraph | 0 → 1 | “CV found hits” incorrectly personified the procedure; the final sentence describes held-out predictions. | Mean counts of 20, 3.5, and 1.7 are retrospective, with no claim of assayed discoveries. |
| 27 | Discussion | 0 → 2 | Removed repeated definitions of the splits and an abstract model-selection slogan; the final paragraph has one causal thread. | It separates possible publication effects from fold-size and chemistry changes, then connects split choice to model selection. |
| 28 | Limitations | 0 → 2 | Cut repetitive endings and moved the whole paragraph into one column. | The one-corpus scope, reused compounds across seeds, bootstrap interpretation, 252 training-only compounds, 57 positives, and absent prospective assays remain. |
| 29 | Captions and table note | 0 → 2 | Removed long procedural captions and checked that short versions did not turn telegraphic. | Each caption still identifies denominator, grouping, interval, marker meaning, or training population needed to read its figure/table. |
| 30 | Plot titles, axes, annotations, and legends | 0 → 2 | Removed code-like or ambiguous labels, including “Random 95%”; final labels are concise scientific phrases. | The overlap axis names the scored-test denominator and percent unit; plot annotations distinguish a random mean, its 95% range, and a random-ranking curve. |

## Final cross-read and render

After the 30 passes, I read the report in page order and then read only the title, headings, captions, axes, annotations, and legends. That second reading found no remaining promotional verbs, stock transitions, rhetorical section names, or graph labels without units where units are needed. The compiled ACL PDF has three pages. All three were rendered and inspected; no paragraph is cut between columns, no plot label is clipped, and the TeX log reports no overfull boxes. The surviving underfull-spacing warnings do not create visible collisions. This is a prose and presentation audit, not an authorship detector.
