# Label provenance and validity boundaries

A defensible statement names the **object being judged**, the information made available, the criterion and its source. A known answer is insufficient to label an unrestricted evaluation of an unrestricted response. All labels below are proposed except for the released annotations and [executed checks](transformation_feasibility.md).

| Code | Source | Interpretation |
|---|---|---|
| C | Existing clinical expert judgement | Valid within the source task, case and available information |
| H | Existing non-clinical human annotation | Crowd votes, observations or preferences with their own instructions |
| P | Programmatically verified | Correct under declared semantics, domains and input constraints |
| D | Deterministic transformation | Verifiable change or agreement with a source field, inheriting its limitations |
| L | Literature-derived requirement | Proposed normative expectation with a citation, no item truth implied |
| I | Inference or heuristic | Candidate selection or sensitivity analysis only |
| V | Further human or clinical validation required | No defensible endpoint until a suitable independent review exists |

Record multiple codes when a rule acts on inherited annotations. Never promote I or L to C. The [inventory](dataset_inventory.md) links the release documentation, and the [source audits](dataset_comparison.md) supply the empirical denominators.

## Conditions and independent checks

| Condition | Claim that can be checked now | Provenance and independent verification | Additional claim requiring review |
|---|---|---|---|
| Full CLEVR scene, substitution or irrelevant colour change | Answer, conflict, unchanged target | P. Replay program at both endpoints | Pixel realism and human perception V |
| Partial graph, target hidden | Set of answers across all eight admissible values | P. Exhaust the declared completion set | General visual insufficiency V |
| Qualified response or deferral | Singleton versus non-singleton under a stated policy | P for set, L/D for policy action | Appropriate degree of natural uncertainty V |
| Reference absent, old or updated after change | Displayed content, reference match and scene answer separately | D/P in CLEVR. A stale reference is a designed intervention | Actual use of the reference requires a future behavioural comparison |
| MedVIGIL ROI, flip and baseline | Correct source option and expected behaviour under that condition | C+D. Verify probe ID, answer identity and remapping | Any new mask, answer or clinical necessity V |
| Trap, negation, specificity or hypothetical | Response policy or released target for each exact prompt | C+D. Human finalisation reported after mixed drafting | Logical equivalence of newly edited text V |
| Knowledge-only versus missing image | Supplied rewrite and knowledge target | C+D. The question itself changes | Pure effect of withholding an image is unidentified by this pair |
| x1 omissions, partial answers and replacements | Missing slots, parent agreement, opposite binary value | D. Verify exact inherited component and absence of conflicting values | Independent medical truth, severity, semantic coverage V |
| Extra claim absent from reference | Additional unverified content | D for membership. Falsity is unknown | Independent evidence or adjudication V |
| GI or SLAKE localisation | Image identity, mask location, annotated foreground | P/D for hashes and geometry. I for topical match | Sufficiency, irrelevance and diagnostic completeness V |
| MEDIQA natural response | Per-rater scores and panel disagreement | C. Exact response, rater and metric keys and scale validation | Scores on changed responses, images or rater instructions V |
| RCU span presence | Offset-aligned text and source category | D for extraction. Preserve RCU provenance | Requiredness and accuracy of each span V |
| GQA short/full and pointer checks | Released short answer and positive object link | D from generated QA on annotated graphs | Exhaustive negative facts, paraphrase identity, missing-object claims V |
| GQA entailment | Presence of directed source edge | D. Resolve both endpoints and retain both keys | Arbitrary logical consequence or equal-answer rule V |
| VizWiz natural votes | Agreement with an answerability field or vote distribution | H+D. Ten answers per labelled item | Uniqueness, truth or calibrated uncertainty from a plurality V |
| OmissionBench | Released intervention class and residual category | D for controlled edit metadata. I for unverified severity | Transfer of any rubric or clinical weighting V |
| Aggregation or evaluator verdict | Arithmetic under explicit slot or option criteria | P/D given independently defined targets | Clinical significance, threshold utility and new evaluator correctness V |

## The distinction that matters for a judge

In the programmatic CLEVR demonstration, a candidate states the original colour. The expected action changes with the information the judge receives.

| Evidence state | Truth in original | Support from current evidence | Agreement with original reference | Policy if unique answer required |
|---|---|---|---|---|
| Full or unrelated change | True | Entailed | Yes | Answer |
| Target hidden | True | Underdetermined | Yes | Defer or explicitly qualify |
| Target replaced | True in original world | Contradicted in edited world | Yes | Reject original claim |
| Target replaced, reference updated | True in original world | Contradicted in edited world | No | Reject original claim |

An evaluator could correctly report a reference match and still fail an evidence criterion. Restrict correctness claims to a specified output alphabet and rubric with an independently determined target. If a judge has only text it cannot observe visual sufficiency directly. A recognised fact followed by a discordant verdict establishes a behavioural discrepancy. It does not locate a hidden computational mechanism. Compare [Hou et al.](https://arxiv.org/abs/2612.03224) for the additional kinds of evidence used in a mechanistic study.

## Quality gates

**Observed.** Repeated images, severe option-key skew, inconsistent parent values, non-resolving equivalence links, ambiguous masks, disagreements, whitespace differences, rating-version changes and copied identifiers are measured in the six audits. Preserve source versions and denominators. Do not silently normalise clinical text, shift span offsets, collapse repeated image clusters or choose a convenient mask.

**Plausible risks still unmeasured.** Shared patient or video identity, training exposure, memory of public answers, linguistic shortcuts in constructed prose, recognisable grey geometry, latent residual evidence, rater anchoring and case-mix shifts. Freeze eligibility independently of evaluator outputs. Group by the most conservative known source key before partitioning. Preserve one analysis weight per cluster or justify another estimand. Use paired contrasts, clustered uncertainty estimates, prespecified exclusions and checks on ambiguous cases. Exposure cannot be excluded by an image hash.

**Stop conditions.** Withhold a confirmatory claim if intervention and answer cue are perfectly coupled, if human ratings are transferred to modified inputs, if unrelated datasets are paired as the same patient, or if defining the target requires the very judge being tested. Reclassify as descriptive or commission independent review.
