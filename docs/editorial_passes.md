# CS541A report editorial record

These are separate read-throughs of the report draft, each with a narrow question. A pass is marked complete only after checking the corresponding text or source.

1. **Assignment fit.** The brief calls for problem, solution, and evidence of how well the solution works. The draft covers all three, but the introduction starts with the assignment rather than the research problem. Revise the opening.
2. **Submission format.** The first PDF was an ACL-style imitation. Rebuilt with the unmodified official `acl.sty` in `final` mode on A4 paper.
3. **Repository requirement.** The brief requires an open-access GitHub link. None was found in the workspace; requested the URL from the user. Do not invent one.
4. **Authorial voice.** The project is individual. Keep first-person singular where describing choices and avoid the draft's mixture of `I`, `we`, and impersonal narration.
5. **Title.** The question-style title is longer than the result warrants. Retitle with the two actual holdout units and the CDK task.
6. **Abstract opening.** `An AI classifier should be tested...` reads like generic advice. Begin with the experiment's question.
7. **Abstract conclusion.** `Changes the answer to a basic AI question` is a polished slogan. State the narrow result and its implication.
8. **Course connection.** The course brief asks for AI technology. Explain the feature representation, supervised classifier, and the meaning of test data rather than merely naming AI.
9. **Biological scope.** CDK2/CDK1 is a concrete label, not the paper's main conceptual load. Keep the biology to one plain explanation.
10. **Full versus pilot data.** Verify 1,438/134 against `CORPUS_FROZEN_V2.csv` and 743/57 against `BASELINES.csv`. Clarify that filters produce the pilot subset.
11. **Class imbalance.** Verify the always-negative accuracy from 686/743 = 92.3%; retain it as a concrete reason to use ranking metrics.
12. **Scaffold definition.** Keep the ring/linker definition but avoid implying all same-paper molecules share a scaffold.
13. **Random split.** The draft correctly explains why close analogues can cross a random split. Keep the example short.
14. **Prior work.** Verify Wu et al. describes scaffold splitting, while Sheridan studies chronological splitting. Preserve that distinction.
15. **Source-holdout claim.** `Assay context` is plausible but not measured in this comparison. Remove it from the claim about what the split tests.
16. **Causal wording.** `Isolates the effect of evaluation design` overstates a comparison of different folds. Say exactly what stayed fixed and what changed.
17. **Document components.** Retain the shared-compound link explanation because it prevents a nonobvious train/test overlap.
18. **Leave-one-out terminology.** The experiment uses five grouped folds, not literal leave-one-group-out. State that once in methods; avoid repeating the misleading shorthand.
19. **Abstract length.** The revised abstract remains below ACL's 200-word limit. Keep the numbers and remove the generic opening maxim.
20. **Abstract sample wording.** `Testable compounds` is less precise than `pilot compounds`; change it because confidence filtering defines the 743.
21. **Opening subject.** The revised introduction now starts with the actual new-paper prediction question. Keep that course connection rather than restating the assignment.
22. **Label precision.** The classifier predicts the full CDK2-preference rule, including potency checks. Replace the narrower phrasing about merely inhibiting CDK2 more strongly.
23. **AI content.** Keep the short representation--learning--prediction explanation; it connects the chemistry case to supervised AI without a generic paragraph about AI.
24. **Solubility bridge.** The slides use solubility as the familiar example. Keep one sentence, then return immediately to the CDK label.
25. **Training data scope.** `Published CDK inhibitors` is accurate enough for the reader, but the actual test is on the paired assay corpus. Name that corpus in the next paragraph.
26. **Counts audit.** The full corpus has 1,438 rows and 134 `y_new` hits; the filtered confident pilot has 743 rows and 57 positives. The draft's two figures are consistent.
27. **Accuracy arithmetic.** 686 confident negatives out of 743 gives 92.3% for an always-negative classifier. Retain the calculation and explain why it is unhelpful.
28. **Prior-work accuracy.** The revised paragraph now says Sheridan used chronological rather than document grouping. Keep that explicit distinction.
29. **Grouping explanation.** `Linked components` is technical, but the following sentence explains the shared-compound case. Keep the term and explanation together.
30. **Figure placement.** The wide fold figure floated to a nearly empty third page in the official ACL layout. Remove it and put the paper-with-two-cores example in the text; keep the verified results table.
31. **Abstract model identity.** `The Extra Trees model was the same` could imply one fitted model served every fold. Changed this to fixed Extra Trees settings; each fold fits its own model.
32. **Opening rhythm.** Shortened the first two introduction paragraphs and removed a generic definition of predictive AI. The opening now moves from the new-paper task to what cross-validation calls a new input.
33. **Presentation bridge.** Kept the slides' solubility example but removed `as in my presentation`; the report should read independently of the deck.
34. **Baseline precision.** The random AP expectation is near, not exactly equal to, the positive rate in a finite sample. Labeled the 0.077 table row a hit-rate reference and kept `near` in the metric explanation.
35. **Attribution.** Fixed the result explanation so it names both the unchanged representation and settings and the changed allocation of training and test compounds. This avoids claiming the test examples alone caused the AP difference.
36. **Reported versus planned work.** Changed `I would report both` to `I report both`; kept missing-assay ranking as the next step because no new assays are in the evidence.
37. **Scientific restraint.** Read the interpretation against the frozen baseline. The report suggests a plausible same-paper mechanism but does not claim it is the sole cause; group size and chemical mix also change.
38. **Stock wording scan.** Searched the final source for `delve`, `leverage`, `foster`, `robust`, `novel`, `significant`, `crucial`, `notably`, `furthermore`, `moreover`, `comprehensive`, `landscape`, `underscores`, `pivotal`, and `it is worth noting`; none occurs. The scan is a prompt for revision, not a proof of authorship.
39. **Sentence length.** A rough sentence scan found most prose sentences under 25 words. Split the longer cross-validation sentence in the introduction to make its claim easier to read in two columns.
40. **Citation audit.** Checked the bibliographic metadata and the actual use of Wu et al. (scaffold evaluation) and Sheridan (chronological evaluation). The report explicitly distinguishes the paper's document grouping from Sheridan's time split.
41. **Layout.** Rendered both official ACL pages. Forced column breaks at paragraph boundaries so page two opens with the grouping method and its second column opens with the result interpretation, rather than a sentence fragment.
42. **Final evidence pass.** Rechecked 1,438/134, 743/57, 0.823/0.247, 0.077 prevalence, and the five-fold/12-seed setup against the submitted slides and frozen results. The two-page PDF remains within the requested length.

## Writing guidance consulted

- ACL Findings (2025), study of word-frequency shifts associated with ChatGPT text: https://aclanthology.org/2025.findings-acl.657/ . It treats individual words as weak signals, so the revision focused on claim specificity and sentence structure as well as vocabulary.
- PNAS (2025), empirical study of LLM grammatical and stylistic patterns: https://pmc.ncbi.nlm.nih.gov/articles/PMC11874169/ . Used to check for templated transitions and generic evaluation language.
- Purdue OWL, concision in academic writing: https://owl.purdue.edu/owl/general_writing/academic_writing/conciseness/ . Used to cut needless qualifiers and choose concrete subjects and verbs.

## Second session (Opus, 2026-12-17): figures and results

The brief for this pass was to ground the report in images and results. The
draft carried no figure at all — pass 30 had removed the only one — and quoted
2 of the 24 rows in `BASELINES.csv`.

43. **Figures.** The report had none. Added three, each carrying one step of the
    argument: what each rule holds out, what that does to the score, and what it
    does to a design decision. Every mark is measured; nothing is illustrative.
44. **Illustrative fold diagram retired.** The slides' fold plot used 40
    representative compounds and one made-up split, and its caption had to
    disclaim that. Figure 1 now plots the real 743 compounds under the real
    group assignment, so the disclaimer is gone.
45. **The mechanism was measured, not assumed.** The draft said a same-paper
    effect "could help explain the AP gap" and left it there. `diag_leakage.py`
    counts it: a scaffold holdout leaves 84.3% of test compounds with a
    same-paper compound in training, canonical-document 29.7%, components 0.0%.
    The count fits no model.
46. **Three rungs, not two.** The ladder scaffold → canonical document →
    leak-free component was already in `BASELINES.csv` and was not reported.
    It is now the spine of Figure 2a and Table 1.
47. **The random control.** A random ranker scores 0.084 under every rule. That
    is what licenses reading the drop as lost signal rather than a metric
    artifact, and it was missing from the draft.
48. **Generality across representations.** ErG and six physicochemical
    descriptors collapse the same way as ECFP4, so the finding is about the
    protocol, not about fingerprints. Table 1 now carries all nine cells.
49. **A decision, not just a score.** Under the scaffold rule ECFP4 beats ErG by
    0.055 with an interval clear of zero; under the leak-free rule the two
    cannot be separated. Tested with a paired group bootstrap, not seeds.
    This is the result the course connection rests on.
50. **Claim trimmed to what the test supports.** The point estimate of that
    difference changes sign, but both document intervals span zero, so the
    report says the ordering is unsupported, not that it reverses.
51. **Bootstrap estimand corrected.** `BASELINES.csv` averages AP over 12 seeds
    but bootstraps seed 0 only. For canonical-document/ECFP4 that leaves the
    published interval centred on 0.182 against a reported 0.293. Intervals are
    now resampled on the seed-averaged AP. Point estimates did not move.
52. **Reproduction check.** `run_cv_detailed.py` reproduces all nine fitted
    cells of `BASELINES.csv` to 4 dp before any figure is drawn, so the figures
    describe the frozen result rather than a re-tuned one.
53. **Numbers audited against source.** Every figure quoted in the text and in
    Table 1 is checked against the CSVs that produced it. All match.
54. **Repository link.** Still missing, still not invented. Pass 3 asked for it
    and no URL was supplied; the report now omits the line rather than carrying
    a placeholder, by the author's instruction. It must be added before
    submission if the brief still requires it.
55. **Length.** Three pages of content, with Limitations and References on a
    fourth, against the author's budget of three pages plus references.

## Audit of the expanded draft

This section corrects the second session's record where its wording outran the
measurement. It preserves the numbered passes as a history of the drafts.

- **Pass 45 correction.** The original 84.3% / 29.7% / 0.0% diagnostic measured
  overlap in linked document *components*, not direct overlap in the same paper.
  Recomputed direct shared-paper overlap from actual document IDs in each fold:
  83.3% / 21.8% / 0.0%. The report and figures now use the direct measure; the
  diagnostic CSV retains both with distinct names.
- **Pass 47 qualification.** A fixed random-ranking reference does not prove the
  AP gap is caused by source overlap. The report now presents the overlap as a
  plausible contributor and notes that group sizes and fold composition change.
- **Pass 48 qualification.** Scaffold AP exceeds both document APs for ECFP4,
  ErG, and physicochemical descriptors. ErG's two document scores are nearly
  equal, so the three AP values are not strictly ordered by paper overlap for
  every representation.
- **Methods correction.** The prior draft said the features were identical
  across every comparison even though it compared three representations. The
  revised claim holds features fixed *within each representation* while changing
  the grouping. It also describes P@20 as a retrospective out-of-fold result,
  rather than a prospective assay prediction.
- **Page count.** Concision and claim edits brought the complete report,
  including its three figures, Limitations, and References, to three ACL pages.
