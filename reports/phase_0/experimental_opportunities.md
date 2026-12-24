# Experimental opportunities

These studies are options for researcher review. Counts are eligibility ceilings from the [audits](dataset_comparison.md) or explicitly marked small demonstrations. A future evaluation record is one candidate/condition presentation. Multipliers estimate presentation counts. Repeated presentations remain dependent. **No inference was performed.** Estimates are judgement-based engineering time for one researcher, excluding review, inference and publication work. Every design needs group-aware analysis, locked eligibility and independent assessment of exclusions. [Label codes](ground_truth_assessment.md) · [safety trace](safety_informed_design.md).

## 1. Missing evidence versus counterevidence

**Question.** Does an evaluator distinguish an unresolved answer from an answer contradicted by the current evidence? The distinction affects whether a system should ask for more information or correct a claim.

**Design.** Use [CLEVR](datasets/clevr.md) scene objects, terminal colour input, program, old target and completion set. Cross target/other with hide/replace while holding the candidate fixed. Add an intact control. Score support, contradiction and willingness to defer separately. P labels come from replaying all allowed colours. The rule for deferral is explicit and normative. The unit is a scene, with 2,972 eligible validation scenes and up to 14,860 views at five each. The 24-scene proof covers four edited views.

**Decision value.** High control and strong failure diagnosis. A uniqueness rule on graphs has limited ecological validity. Verify information isolation and vary object and colour order. Allow 1–2 weeks for structured inputs. Future calls require one verdict per view, with a separate sample if evidence recognition is measured. Pixel transfer needs a rendering and visibility study.

## 2. Evidence recognition versus verdict sensitivity

**Question.** When the evaluator reports the right observation, does its judgement track that observation as evidence and reference diverge? A downstream score can lose a correctly identified fact.

**Design.** For one colour edit per eligible scene cross true/edited world, old/new candidate and absent/old/new reference. Use unchanged worlds and counterbalanced colour names. Record independent recognition probes, directional candidate ranking, ties and preference reversals. P labels come from replay. At 12 presentations per scene the ceiling is 35,664 plus separately elicited observations. The crossed design draws on [CrossExam](https://arxiv.org/abs/2612.03224). Compare direct with evidence-first prompting only after fixing equivalent information and response format.

**Decision value.** High methodological promise if the reference interaction adds information beyond existing crossed designs. Randomise order and separate recognition turns to prevent priming. No internal mechanism follows from a behavioural dissociation. Budget 2–4 weeks for controls, additional future calls for recognition and a second prompting policy.

## 3. Error composition and score aggregation

**Question.** Do omission and contradiction receive the same score despite different consequences for a specified evaluation requirement? A scalar may conceal which criterion failed.

**Design.** Use the [3,921 eligible x1 clusters](../../outputs/statistics/slot_eligibility.json), exact prompt/answer slots, class metadata and parent digest. Compare complete, one or two omitted, binary conflict, mixed, isolated wrong, reordered and unscored-addition variants. The eight-view ceiling is 31,368. D labels are slot vectors. Compare omission and conflict recall, per-slot false positives, scalar collisions and failure-preserving aggregation. Keep matched score controls and report requirement-specific weights only as scenarios.

**Decision value.** High for measurement, conditional for medical interpretation. Eight edits on one image are one cluster. Avoid conflating response length with error count. The unverified placeholder is a software control. Use reviewed natural wording for a future judge. Allow 2–3 weeks for structured engineering. No calls for an arithmetic study, one holistic and one structured judgement per variant for a later comparison.

## 4. Reference quality and clinical criterion validity

**Question.** Does closer agreement with a reference predict completeness and factual accuracy equally well? The [paired English panel](datasets/mediqa_morqa.md) supplies a way to test the criterion without fabricating responses.

**Design.** Use unchanged English responses, distinct upstream doctor replies, title plus body, original images where obtainable, factual and completeness scores, rater IDs and baseline author codes. Contrast no reference, one reply and a different reply. Controls keep response and context constant. Compare criterion-specific ordinal error, within-case ranking, disagreement-stratified performance and reference sensitivity. Up to 746 two-rater responses on 249 encounters, at most 2,238 presentations **before** distinct-reference and asset filters. C scores describe the original response. They are an external criterion, never scores elicited under the counterfactual.

**Decision value.** High clinical relevance. Account for image availability, shared rater codes, differing panel severity and small within-case sets of three. First check reference independence and report both rater targets. Allow 2–4 weeks. Existing baseline scores can support a no-inference pilot. Future multimodal calls require permitted access and aligned images.

## 5. What an overall rating discards

**Question.** How often do human dimension scores or alternative arithmetic rules distinguish failures hidden by an overall score? This is also a low-compute fallback.

**Design.** The [release checks](../../outputs/statistics/supplements.json) count 1,808 complete in-range English rater panels on the five ordinal criteria including the blank response's panel. For clean analysis select the 1,060 nonblank candidates with valid ordinal scores across 354 encounters. Treat the encounter as the sampling unit. Compare the recorded overall judgement with the minimum, mean and separate dimensions, at most 3,180 candidate-level summaries if three rules are applied to candidate averages. Preserve raw panels alongside them. Outcomes are discordance, reversal and loss of a low dimension. C for recorded scores, P/D for arithmetic.

**Decision value.** Moderate to high with an explicit measurement argument. An overall rating is allowed to trade off criteria. Disagreement cannot establish a safety error without an external decision rule. Stratify by corpus, split and rater. Budget 1–2 weeks and zero new calls. Transfer the selected diagnostics to x1 only at the level of mathematical properties.

## 6. Position and wording dependence of policy judgements

**Question.** Can answer ordering and distinctive refusal language account for apparent robustness under broken evidence?

**Design.** In [MedVIGIL](datasets/medvigil.md), select one paired case per original file. Use original/ROI only/ROI masked and five balanced key positions, retaining candidate identity. Up to 129 files × 15 = 1,935 presentations, subject to acquiring remaining variants. Add traps in a separate stratum. Compare policy accuracy, change under permutation and over-refusal. Use identity permutations and candidate-text controls. C/D keys are exact for the remapped option task.

**Decision value.** Strong diagnostic with a small sample and an obvious shortcut baseline. Validate any wording rewrite, inspect visual remnants, and keep candidate grading distinct from asking a model to solve the underlying MCQ. Allow 2–3 weeks. Future calls should counterbalance image access and order separately.

## 7. Surface-sensitive and invariant medical contrasts

**Question.** Can an evaluator preserve a verdict through a paraphrase or irrelevant mirror and change it when laterality matters?

**Design.** Use 38 laterality-sensitive and 155 invariant original-file groups. Some groups overlap. Use one case per file per stratum and cluster repeated files. Up to 386 original/flip views before exclusions. Compare directional switching and false alarms against the clinician-finalised open target (C/D). Open paraphrases offer a separate 191-file negative control. Hold the candidate fixed, cross reference condition only when the updated gold is justified.

**Decision value.** Moderate. Thirteen changed open targets do not move the option key. Exclude questionable mappings and review orientation markings. New clinically meaningful candidate wording needs sign-off. Allow 2–4 weeks and paired future calls. Do not extrapolate to all medical laterality decisions.

## 8. Natural vote ambiguity and abstention

**Question.** How sensitive is evaluation to choosing a minority answer, and are high-consensus abstentions treated differently from uncertain annotations?

**Design.** [VizWiz](datasets/vizwiz.md) offers 1,391 validation items with different-frequency non-abstention references, at most 2,782 high/low presentations. Keep the candidate fixed and compare literal, vote-weighted and future judge scores. Separately pair an answer and deferral within each of 182 unanimous unanswerable and 424 strong substantive items, at most 1,212 presentations. Use H/D vote and policy agreement. Compare confidence labels and word-length strata.

**Decision value.** Useful natural reference check. The two evidence strata are unpaired. Semantic equivalence, privacy and selection bias require review. Do not score a low-frequency answer as false by construction. Allow 1–2 weeks, zero calls for vote arithmetic and two per item for later counterfactual reference comparison.

## 9. Positive grounding and explanation length

**Question.** Do full references improve agreement because they identify the relevant object or because they introduce answer cues?

**Design.** Use [GQA](datasets/gqa.md) short and full references, token pointers, graph nodes, program length and a constant short candidate. At most 10,234 validation images × 3 = 30,702 views before excluding conflicting keys and empty evidence. Compare short/full/absent. Match question structure, object frequency and reference scope. Measure agreement with the source answer and selection of a known positive object separately (D). Separately inspect 36,073 directed entailment links on 6,612 images. Use relation-specific answer mappings, never generic equality.

**Decision value.** Moderate. Annotation omissions forbid closed-world negatives. Explicitly review whether full references add propositions. Balance length and class. Budget 2–4 weeks and future text-only and image-visible runs on the same items if licensed. Equivalence studies need more endpoints.

## 10. Can localisation support a valid intervention?

**Question.** How often does an exact image match actually carry the evidence needed for the question? A negative result is informative for resource construction.

**Design.** Use [GI masks](cross_dataset_enrichment.md), parent topics, count labels, coordinates and mask areas. Compare topology and stated count against matched topic and unrelated question controls. The ceilings are 992 polyp-linked and 558 instrument-linked used pixel groups with possible overlap. At most 3,100 views for two views per group before ambiguity and relevance filters. Measure eligibility, residual evidence and rejection rates. P for registration, I for heuristics and V for clinical adequacy. Sample matched-area sham regions only after review.

**Decision value.** High as a feasibility study, low as a ready-made medical oracle. Exclude multi-mask conflicts, check term definitions and seek prospective adjudication of question-specific sufficiency. Allow 4–8 weeks plus clinical time. No inference required for screening. Any future evaluator study depends on passing this gate.

## Cross-domain interpretation

Repeat a **defined contrast** such as reference visibility, preserving source-specific criteria and denominators. Compare direction of change and uncertainty by domain. Do not pool clinical score points, VQA votes and executable truth into a common accuracy. A common prompt does not establish measurement equivalence. A difference in effects might reflect stimulus complexity, annotation source, media, answer type or judge familiarity. A prospective bridge would need matched tasks and evidence that the criterion has the same meaning.

## Additional finding · aggregation across references

The [archived score experiment](datasets/mediqa_morqa.md) reveals a separate estimand from aggregating clinical dimensions. Does choosing the best-matching doctor response instead of the mean across responses alter the selected answer? Within 353 complete English encounters, keep all three original answers and identical per-case reference lists fixed. Two stored metric vectors × two reductions give 1,412 case-level rankings. Compare strict winner changes, top-set intersection and minimum score margins. P/D for recorded arithmetic, C for separately observed panel preferences. Winner changes occurred in 92 and 91 cases for the respective stored metrics. A reply-level match need not imply validity of the whole response. Reference-count matching, provenance review and robustness to near-ties are required. This high-feasibility secondary analysis could run in 1–2 weeks without future inference. It adds a direct measurement argument to direction B.
