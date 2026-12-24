# Four candidate designs for a new evaluation resource

These are working alternatives for discussion. No final dataset, benchmark protocol, hypotheses or splits have been adopted. Estimates use distinct image, scene or encounter groups as available. They are upper bounds before final validity checks. Multipliers describe potential records. No statistical power estimates are implied. [Detailed opportunities](experimental_opportunities.md) · [Rights](dataset_inventory.md) · [Label codes](ground_truth_assessment.md)

## A. Evidence, answer and reference disagreement

**Problem.** A judge can reward agreement with the supplied answer even after evidence changes. A useful resource would make it possible to score factual support and reference agreement independently, and identify when they require different verdicts.

**Construction.** Start with [CLEVR](datasets/clevr.md) terminal colour queries. Within each image, preserve all selector-relevant properties. Cross original and replacement worlds with original and alternative answers and original, updated and withheld reference arms. Add a hidden target observation and an unrelated edit. Store a completion witness, target object, candidate identity, admissible outputs, reference provenance and the exact criterion. Use no external case join. An optional [MedVIGIL](datasets/medvigil.md) stratum reuses genuine image transformations, with a separate source-policy endpoint.

**Truth and safety.** P for graph answers and contradiction. Under a uniqueness rule an unobserved target may require withholding judgement even when the original claim happens to be true. R1/R2/R6 test whether an evaluator preserves this distinction. Only C/D source-key claims transfer to the clinical stratum. Do not describe synthetic ambiguity as clinical insufficiency.

**Scale and cost.** 2,972 eligible validation scenes. A 12-view crossing gives at most 35,664 presentations before extra partial views. MVP of 200 scenes × four edited views = 800 records, using structured observations. The current proof uses 24 scenes. Optional paired medical test on at most 38 lateral files or 129 ROI files, reported separately. Allow 2–4 weeks for structured construction and controls. Rendering is a distinct feasibility gate.

**Value beyond the sources.** The contribution would be independently checkable, mutually separable outcome labels across world, observation and reference. [CrossExam](https://arxiv.org/abs/2612.03224) already crosses answers and images. The additional claim needs a demonstration that partial observation and reference status reveal a failure missed by existing crossed accuracy.

**Risks and release.** Artificial selectors, source memorisation, stale identifiers, order cues and overgeneralisation from symbolic to visual judgement. Freeze the permitted observation, run program tests, retain seeds and implement blind input export. CLEVR data carry attribution terms. Release transformations separately from the more restrictive clinical extension. No clinician is needed for the initial formal result. Independent review is needed for any new medical judgement.

## B. Clinical evaluator criteria and reference dependence

**Problem.** A high overall agreement score can coexist with poor coverage of a specific human criterion. The measurement target is criterion-specific agreement and its sensitivity to rater and reference selection.

**Construction.** Link [MEDIQA-EVAL, MORQA, upstream encounters and RCU](datasets/mediqa_morqa.md) using the [verified keys](cross_dataset_enrichment.md). Preserve the original candidate, individual score vectors, rating revision, official split, distinct references and verified span coordinates. Add rater/reference code overlap, response blankness, span quality, alternative aggregation summaries and explicit context masks. Compare author-supplied references, disjoint-author sets and absence of a reference. Include a stress test of score-version and inclusion choices.

**Truth and safety.** C for the original response and context, D for spans and source links, P for aggregation. R4/R8 concern loss of individual failure information. The criterion is agreement with existing experts. The original answer's clinical validity and the ratings that would result from a changed context are separate questions. Do not replace unknown counterfactual ratings with the originals.

**Scale and cost.** 354 encounters, 1,060 usable English responses for five ordinal dimensions, 746 on 249 encounters with two raters. A stricter span-linked pool contains 1,036 across all 354. Three reference conditions give at most 3,108 presentations before screening. These populations intersect. The MVP examines completeness and accuracy on the 249 two-rater encounters using the existing panels with no new inference. A future multimodal pilot can start from the 93 wound test encounters with verified image availability. Budget 2–4 weeks for extraction, dependence checks and analysis.

**Value beyond the sources.** A useful resource would make change in the *estimated reliability of an evaluator* under alternative legitimate annotations and analysis rules its central output. [MORQA](https://aclanthology.org/2026.lrec-1.396/) already compares metrics, and [RCU](https://aclanthology.org/2026.gem-main.25/) analyses completeness. A joined copy would add little. Show that triangulation changes the interpretation of a metric or identifies unstable conclusions.

**Risks and release.** Two rater panels are confounded with speciality, reference authors may overlap raters, assessment history is incomplete and scores have been inspected. An untouched external sample would strengthen later validation. Freeze all five source versions, record exclusion decisions, restrict text and photos to local storage and publish re-linking code and aggregates. Clinical review is unnecessary for describing recorded disagreement but necessary to call one panel correct or recommend a clinical threshold.

## C. Preserving failure type under multi-part scoring

**Problem.** A score can treat missing information and contradictory content identically. The target is the sensitivity of scoring rules to error composition, length and dilution by correct material.

**Construction.** Use [x1](datasets/kvasir_vqa_x1.md) and the Kvasir-VQA parent. Link image digests through the verified encoder, collapse repeated content, exclude conflicting prompts and store ordered slots plus dependence flags. Introduce a single omission, two omissions, binary inversion, partial conflict and benign reordering. Keep additions in an unresolved channel. Optional masks support an eligibility study, never automatic evidence labels. Use OmissionBench as a method comparator without a case join.

**Truth and safety.** D for exact source slot status and P for scalar/vector aggregation. R3/R4 test retention of required information. For semantic omission, clinical error or harm claims, reviewers must establish requiredness, logical dependencies and plausibility. Retain a record of proposals that fail that review.

**Scale and cost.** 3,921 unique pixel groups pass the strict three-slot screen. Eight structured variants give at most 31,368, including one intentionally artificial unknown-content control. MVP of 150 groups × four variants = 600. The current proof uses 24 groups. Allow 2–3 weeks for structured construction, with clinical review and natural-language realisation outside this estimate.

**Value beyond the sources.** Matched omissions and conflicts with equal totals permit direct tests of information loss. A useful extension would manipulate both residual evidence and correct-claim count at fixed error identity. [OmissionBench](https://arxiv.org/abs/2608.31016) already addresses omission detection and residual cues. Novelty needs evidence of an additional measurement capability.

**Risks and release.** Repeated frames, split leakage, telltale response length and implicit absence statements. A template that reveals the intervention could reward shortcut detection. Test neutralised formatting, order and length controls. Reproduce with the pinned Pillow encoder and a per-source split manifest. Respect noncommercial and research-only terms. Prefer recipe and aggregate release.

## D. Reference ambiguity in real photographs

**Problem.** A rare human answer can be correct. A judge's apparent sensitivity to evidence can instead reflect which reference is presented. This resource would separate observed agreement, reference choice and location of the evidence.

**Construction.** Join [VizWiz](datasets/vizwiz.md) with AnswerTherapy by literal question and filename. Retain all votes, confidence and answer-specific polygons. Mark independent strata for alternative strings, potentially different visual targets and strong abstention consensus. In [GQA](datasets/gqa.md), use a separate arm with short/full references, selected positive pointers and directed entailments. Harmonise presentation fields only. Add screeners for synonymy, scope and whether references share a referent.

**Truth and safety.** H/D for vote and policy agreement. D for graph pointers and known key. R5/R8 concern unjustified certainty and loss of disagreement. Require human review for semantic interchangeability, grounding exhaustiveness and whether deferral was warranted. A clinical analogue could use distinct physician replies from B, retaining its own endpoint.

**Scale and cost.** 1,391 validation items support two literal-frequency conditions, up to 2,782 records. Separately 405 validation items link exactly to polygons, including 98 labelled multiple. Intersection with the 1,391 has not been assumed. MVP of 100 questions × two conditions = 200. Up to 10,234 GQA validation images × three reference views for an optional replication. Budget 2–4 weeks for baseline construction and additional reviewer time for semantic labels.

**Value beyond the sources.** A crossed design could identify how much reference selection changes the measured result while stimulus and candidate stay fixed. The original voting and grounding tasks already measure ambiguity. New value depends on isolating the evaluator component.

**Risks and release.** Accessibility context, disagreement between answer strings and concepts, extra facts in long references, unlike distributions across strata and private visual details. Reproduce using explicit normalisation, vote rounding and join checks. Release selection recipes under source terms. Withhold photographs and GQA derivatives until rights are clear.

## Common decision before expansion

For each design compare its strongest existing alternative under the same scientific criterion, document which required contrast the original cannot supply, and show that a simple shortcut fails. If the new layer changes only format or combines existing files, favour a methodological paper with reproducible scripts over a dataset claim. None of these designs establishes novelty, fitness for deployment or a final protocol.
