# Kvasir-VQA-x1 · atomic supervision and duplication

**Best supported use.** Track coverage of requested slots and conflicts with inherited answers under controlled response edits. Evaluate whether a score preserves which slots failed. Clinical truth of an arbitrary new sentence and the medical importance of a missing slot remain open.

[Publication](https://doi.org/10.1007/978-3-032-08009-7_6) · [composition method](https://arxiv.org/abs/2506.09958) · [Simula](https://datasets.simula.no/kvasir-vqa-x1/) · [HF release](https://huggingface.co/datasets/SimulaMet/Kvasir-VQA-x1) · [parent dataset](https://datasets.simula.no/kvasir-vqa/) · [profile](../../../outputs/statistics/x1.json) · [fields](../../../outputs/statistics/x1_fields.csv)

## Observed release

```text
data/{train,test}-*.parquet [split, zero-based row]
  img_id ─→ image URL ─→ images/<img_id>.jpg ─→ release SHA-256
  complexity, question_class[]    question, answer (single composed target)
  original (JSON string) ─→ ordered [{q,a}] ─→ parent [img_id, question, answer]
parent Parquet raw shards ─→ image.bytes, source, img_id ─→ mask archives by hash
```

There is no persistent question, response, clinician or patient key. Use the pinned shard and row or a content key plus occurrence. The seven columns have no nulls or blank scalar values. The observed sum is **159,549**, whereas the Simula project description reports 159,484. Use the acquired revision and its row counts for all calculations.

| Measured | Train | Test |
|---|---:|---:|
| Rows | 143,594 | 15,955 |
| IDs used | 6,212 | 4,058 |
| Distinct question texts | 35,786 | 7,089 |
| Distinct image/prompt | 143,316 | 15,952 |
| Exact duplicate excess | 5 | 0 |
| Median rows per ID (range) | 26 (1–50) | 4 (1–12) |
| Complexity 1 / 2 / 3 | 49,360 / 47,098 / 47,136 | 5,496 / 5,251 / 5,208 |
| Atomic occurrences | 284,964 | 31,622 |

The 6,500 image files include 51 unused IDs. QA rows use 6,449 IDs and 6,324 distinct image hashes. Across the release there are 38,405 distinct prompt texts, 80,103 composed answer strings, 18 parent prompts and 501 atomic answer strings. Source rows range from 2,500 normal to 47,670 ulcerative colitis. Normal supplies 2,500 IDs and 2,500 rows. Disease and complexity are therefore potentially confounded. See [class, split, source and complexity coverage](../../../outputs/statistics/coverage.csv).

**Leakage.** The overlap includes 3,821 IDs, 3,822 distinct file digests, 4,470 prompt texts, 61 image/prompt combinations, 24,010 distinct atomic triples, 30 unordered image/slot bundles and four complete records. Reusing the source train/test split cannot support an unseen-image claim. Keep duplicate clusters, parent QA and all variants in one partition. Patient independence remains unknown. Do not tune on the public test split and present it later as untouched.

## What the atoms establish

Every `original` string parsed, all components had both keys and all lengths matched complexity and the class list. There are 316,586 slot occurrences, including 56,570 binary occurrences and 46,909 semicolon-bearing values. The latter may cover several findings. There are 250 rows with a repeated parent question. The unit is a **slot**. Two slots may express dependent facts.

Every component reproduced a parent image/question/answer triple, including inherited spelling variants. Of 54,484 distinct image/prompt keys, 238 have multiple raw answers. The parent has the same count of ambiguous keys. Only 313,724 occurrences have a unique exact answer at the parent ID level. Differences may be ordering or wording, so conflict means string conflict pending review. The paper describes medical input and generated compositions. The files do not provide individual raters or a clinical verification trail per composed sentence.

The [encoder check](../../../outputs/statistics/encoder.json) links all 6,500 parent images to the published x1 bytes. Parent images also yield exact mask links. [Cross-dataset analysis](../cross_dataset_enrichment.md) distinguishes one-to-many masks, topic overlap and evidence relevance.

## Inspection and feasible transformations

The 24 stratified records in `outputs/sample_records/x1.md` include both splits and all three arities. The image appendix identifies the downloaded x1 example and the 23 original parent images linked by verified re-encoding. Example 4 combines size and count while the answer expresses absence. Example 18 combines type, tool location and count, with redundant absence statements. Dropping one fragment from prose may leave the same meaning elsewhere. Another inspected row, the last row of the test shard, pairs a populated abnormality-colour slot with prose denying abnormal coloration. This apparent inconsistency warrants review. The source spelling of the instrument-count prompt is preserved for joins.

Filtering distinct three-slot prompts, a yes/no target, no empty values, verified encoder links and one parent answer per **pixel cluster and prompt** yields 3,921 clusters. The [bounded proof](../transformation_feasibility.md) kept 24. A one-slot omission and one binary replacement both score two of three under slot accuracy. Their failure vectors differ. Additional assertions stay unverified. Different numbers of correct and incorrect clauses, unordered answers and partial coverage can be constructed deterministically at this level. For prose, test semantic equivalence, answer leakage, shared facts, negative scope and clinical plausibility. A text-only construction cannot certify whether a segmentation box suffices to answer the question.
