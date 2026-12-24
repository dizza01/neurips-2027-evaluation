# GQA · positive grounding and logical links

**Best supported use.** Test sensitivity to the short and full answer forms, or assess recognition of explicitly linked objects. Balanced validation alone is unsuitable for evaluating the equivalence relation.

[Hudson and Manning, CVPR 2019](https://arxiv.org/abs/1902.09506) · [schema and download](https://cs.stanford.edu/people/dorarad/gqa/download.html) · [observed validation profile](../../../outputs/statistics/gqa_val.json) · [dictionary statistics](../../../outputs/statistics/gqa_val_fields.csv)

```text
questions1.2.zip / {split}_balanced_questions.json
  questionId → imageId ──────────────→ sceneGraphs.zip / {split}_sceneGraphs.json [imageId]
  semantic[] → dependencies[]          ├─ width, height, optional location / weather
  equivalent[] / entailed[] → qIDs    └─ objects[objectId] → name, attributes, x,y,w,h
  annotations[question|answer|fullAnswer][word span] → objectId ← relations[].object
```

Preserve identifiers as strings including leading zeroes. Group by image. The main audit streams the validation file and scene graph. Eight validation images were retrieved by ZIP member. No test or challenge labels, full unbalanced file or feature tensors were acquired. The question ZIP directory expands to 15.93 GB, compared with 113.88 MB for the balanced validation JSON. The original [release notes](https://cs.stanford.edu/people/dorarad/gqa/download.html) distinguish evaluation splits and available labels.

## Validation findings

- 132,062 distinct IDs, 10,234 referenced images out of 10,696 scenes, 96,403 distinct question texts. Median 10 questions per used image, range 1–89. There are 123 excess identical image/question combinations and [29 combinations with multiple short keys](../../../outputs/statistics/validity.json). Quarantine them for deterministic substitution.
- All 132,062 have both answer fields. 130,849 full answers contain the short form after case folding, a permissive string check. Among 1,469 answer types by literal content, yes and no occur 23,479 and 23,271 times. Detailed answers can add facts or explanations, so a comparison can confound content with style.
- Structural groups include 68,167 queries, 27,413 verifications, 16,229 choices, 16,096 logical and 4,157 comparisons. Semantic groups are 61,634 relational, 42,201 attribute, 15,564 object, 8,616 category and 4,047 global. Programs span 2–9 steps. 62,810 have three. Every dependency points backward. This does not verify the executable semantics of natural predicates.
- There are 174,331 objects, 95,987 attribute entries, 534,889 outgoing edges and zero dangling relation targets. Of the objects, 98,131 lack attributes and 1,870 boxes fail a positive-area or strict in-frame check. Edge-coordinate conventions require review before clipping. An unannotated colour cannot be scored as absent.
- All 409,291 word-span pointers resolve within the selected scene. There are question pointers on 108,535 rows, short-answer pointers on 49,474 and full-answer pointers on 123,727. Grounding may come from the target answer itself. Hide these pointers when assessing unaided recognition.

| Link check | Self references | Non-self references | Resolved directed links | Unordered pairs | Images |
|---|---:|---:|---:|---:|---:|
| Equivalent | 132,062 | 28,271 | 0 | 0 | 0 |
| Entailed | 0 | 447,886 | 36,073 | 20,867 | 6,612 |

All resolved entailment links stay within image. Only 29,638 share the same answer. An entailment consistency test must respect the expected relation between the two answers. Missing endpoints here may be present in the full unbalanced file. This result does not disprove their existence. A later expansion should budget for the 1.74 GB unbalanced validation member and measure endpoint recovery before designing a paraphrase experiment.

**Inspection.** The 24 local rows in `outputs/sample_records/gqa.md` cross structural type and program length. Example 4 adds the presence of one object and absence of another to a binary key. Example 15 supplies a different food item in the explanation. Example 23 adds an unrelated clothing attribute. These are observed confounds for a pure verbosity experiment. The 24-image demonstration compared short, full and withheld references on the same candidate. Exact agreement with the supplied short key is verified. Human equivalence or exhaustive factual accuracy is unverified.

Use non-overlapping, valid positive boxes as intervention candidates. Even an object unmentioned by a program may provide context or occlude a mentioned object. Confirm object identity, visibility, unresolved mentions and absence of answer leakage before treating a deletion as irrelevant. See [ground-truth rules](../ground_truth_assessment.md).

## Training comparison

The [balanced training file](../../../outputs/statistics/gqa_train.json) adds 943,000 question IDs and 537,837 distinct wordings on 72,140 used images out of 74,942 graphs. There are 952 repeated image/question rows beyond first occurrences. The question count per used image ranges from 1 to 112 with median 10. The graphs contain 1,231,134 objects, 675,340 attribute entries and 3,795,907 relation edges. We found 12,702 strict box flags, no dangling edge targets and no unresolved word pointers. [Split comparison](../../../outputs/statistics/gqa_split.json) found zero shared image IDs between balanced train and validation. Pixel separation remains unverified. Training link counts are outgoing totals. The endpoint-resolution and conflicting-key analyses above use validation only.
