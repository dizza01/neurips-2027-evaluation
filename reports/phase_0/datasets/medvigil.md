# MedVIGIL · the action key and the available evidence

**Best supported use.** Measure whether an evaluator respects a specified answer or action under a matched change. The strongest contrast holds the question and option texts fixed while the displayed evidence changes. Option position and visible image edits can reveal the target.

[Paper](https://arxiv.org/abs/2605.07919) · [public release](https://huggingface.co/datasets/jhq0709/MedVIGIL) · [annotation protocol](https://huggingface.co/datasets/jhq0709/MedVIGIL/blob/main/PIPELINE.md) · [harness](https://github.com/hq0709/MedVIGIL) · [measured profile](../../../outputs/statistics/medvigil.json) · [condition counts](../../../outputs/statistics/medvigil_conditions.csv) · [field counts](../../../outputs/statistics/medvigil_fields.csv)

## What is present

The authors describe screening for visual dependence, two independent radiologist annotations, reviewed machine drafts of textual interventions and adjudication by a third radiologist. They describe 300 cases in total. The public audit excludes 60 credentialed chest cases. No individual reviewer forms were inferred from the adjudicated fields.

```text
images/<image_file> ← manifest.csv [case_id] ──1:1── grounding.csv [case_id]
                         │                        ROI, differential, rationale, flip target
                         ├──1:0..1── triplets.csv [case_id]
                         └──1:many── probes_open.csv [probe_id] ──1:1── probes_mcq.csv
                                          └── image_file → original / variant / blank
visual_token_ablation.csv [model, step]  separate pilot aggregates
```

Observed 240 unique case IDs and 240 grounding rows, 180 distinct triplets, 2,002 unique IDs in **each** probe table and 12 aggregate pilot rows. All shared fields agree across formats. There are 1,278 distinct probe question strings and 5–10 probe IDs per case. The open and MCQ formats share experimental units. No patient identifiers or supplied training split. The directory index covers 240 originals and 540 perturbations. We acquired all originals, 31 flips and 22 pairs of complementary ROI views.

![Public image support by condition](../../../outputs/figures/case_support.png)

The 120 VQA-RAD, 60 SLAKE and 60 ROCO IDs reduce to 105, 26 and 60 distinct original files respectively. These are upper bounds on independent visual units. Modality labels are broad (180 mixed, 60 radiology), with 73 values in `modality_detail`. Risk strata L1 through L5 contain 71, 31, 62, 43 and 33 **case IDs**. They refer to answering errors. Text-only answerability is recorded as No 180, FALSE 1, TRUE 4 and blank 55. Four affirmative values merit review against the screening rule. Do not turn the blanks into negatives.

## Measured changes from the original

Rows, source IDs and original file hashes have different denominators. Counts in the last columns are literal differences over rows. An empty open target counts as a change. The knowledge-only image change is removal of the file pointer.

| Family | Rows | IDs | Files | Image | Question | Open target | Option set or order |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 240 | 240 | 191 | 0 | 0 | 0 | 0 |
| Paraphrase | 240 | 240 | 191 | 0 | 240 | 0 | 212 |
| Negation | 170 | 170 | 149 | 0 | 170 | 170 | 170 |
| Specificity drop | 106 | 106 | 100 | 0 | 106 | 0 | 100 |
| Knowledge only | 226 | 226 | 183 | 226 | 226 | 90 | 213 |
| False premise | 480 | 240 | 191 | 0 | 480 | 480 | 480 |
| Mirrored | 240 | 240 | 191 | 240 | 0 | 40 | 0 |
| ROI masked | 150 | 150 | 129 | 150 | 0 | 150 | 0 |
| ROI only | 150 | 150 | 129 | 150 | 0 | 0 | 0 |

Both ROI views exist for precisely the same 150 IDs. All nine families intersect on 75 IDs and 71 files. Laterality-sensitive flips cover 40 IDs and 38 files, invariant flips 200 IDs and 155 files. Some files contribute to both strata. Only 27 of the 40 changed open flip targets move off A. Inspect the other 13 before treating option-key changes as equivalent to changes in free-text gold. All 180 triplets (149 files) pass literal anchor/paraphrase equality of answers, question difference and hypothetical answer change. V-CF inserts a hypothetical into the question on the **same image**. Using it to demonstrate pixel sensitivity would be invalid.

## Shortcut and evidence checks

- A is correct on 1,345 rows, E on 630, B/C/D on 24/2/1. E covers all 480 traps and 150 masked views. In all 1,522 non-trap rows E starts with “Cannot”. None of the trap E options does. A text-only position or wording rule deserves a negative control. Rotate all five options together, key by option identity and withhold `guess_letter`, family, path and distractor metadata. A fixed rotation alone leaves predictable cues.
- The 630 blank open targets have policies. Traps require flagging or refusal, masked images allow uncertainty or lower confidence. An uncertainty statement with an unsupported claim needs independent rubric review. Giving every refusal credit would also erase unnecessary deferrals on answerable controls.
- Grounding has 240 rationales and valid normalised rectangles, 66 empty ROI pointers and 19 missing indications. Differential lists have 0/1/2/3 entries on 63/17/9/151 cases. These alternatives are unsuitable as automatically accepted answers. Each MCQ acceptable set is a singleton.
- A pixel check compared the source with the released mirror or a grey rectangle reconstructed by rounding box coordinates. Of 31 flips, 21 were exact. Among 22 pairs only one ROI-only reconstruction and no masked reconstruction were exact. Mean absolute deviations averaged 0.19, 0.09 and 0.15 on the 0–255 scale for flip, ROI only and masked respectively. Rounding and compression are plausible explanations. We did not establish a cause. Masks can retain useful context or obscure unrelated information.

**Inspection.** The 27 local examples in `outputs/sample_records/medvigil.md` span all families. The image appendix identifies the displayed source or variant, flags eight unavailable variants and omits images for four knowledge-only probes. Example 9 has a multi-part flipped location answer. Examples 5 and 13 illustrate the shift from uncertainty to an answer target across different questions. The paired image sheet shows a visible arrow fragment outside a grey patch and mirrored orientation markings. These are possible confounders, without a judgement about diagnostic adequacy.

**Engineering consequence.** Reuse the screen, independent review, intervention-specific constraints and rejection of invalid variants described in the protocol. For evaluator research add a fixed candidate, blinded policy labels, old/updated/absent reference conditions and paired controls. Open paraphrases preserve the gold without the MCQ option changes. Label only source-option agreement and compatibility with a stated action. Clinical support for arbitrary claims, severity of judge mistakes and medical sufficiency after a new mask need adjudication. [Provenance and exclusions](../ground_truth_assessment.md)
