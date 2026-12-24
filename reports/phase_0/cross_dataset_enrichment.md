# Cross-dataset enrichment

**Result.** A reproducible GI bridge exists through Kvasir-VQA. It retrieves real segmentation targets despite zero matching filename stems in the mask archives. Independent medical evidence sufficiency does not follow from this bridge. Two other useful joins are exact clinical response text to content units, and MedVIGIL images to SLAKE pixels.

[Strict links](../../outputs/statistics/exact_links.json) · [all match outcomes](../../outputs/statistics/joins.json) · [QA coverage by source, class, split and complexity](../../outputs/statistics/coverage.csv) · [quality checks](../../outputs/statistics/linked_quality.json) · [scripts](../../scripts/enrichment/)

## GI lineage

```text
x1 QA → img_id → x1 image tree digest
                   ↑ reproduced by re-encoding
       Kvasir-VQA raw shards [img_id, embedded bytes, source, q, a]
            ├─ SHA-256 → SEG image → same-stem mask and JSON boxes
            ├─ SHA-256 → Instrument image → TAR mask, boxes and split files
            └─ SHA-256 → HyperKvasir labelled image → CSV stem → finding
```

1. The [parent shards](https://huggingface.co/datasets/SimulaMet-HOST/Kvasir-VQA) contain 58,849 QA rows, 58,714 distinct triples and 6,500 IDs. Every occurrence of an ID resolves to the same class and bytes. The [x1 tree](https://huggingface.co/datasets/SimulaMet/Kvasir-VQA-x1/tree/main) contains all those IDs. Original byte-hash intersection is zero. All 316,586 x1 atomic occurrences match parent triples. Of those, 313,724 have a unique answer for that ID and prompt. [Parent checks](../../outputs/statistics/parent.json)
2. A stratified sample of 40 per parent source class gave 200 matching dimensions, zero matching raw or RGB hashes and 200 near matches at the same ID. The JPEG quantisation tables motivated testing quality 75. Encoding each original with Pillow 11.3.0 and libjpeg-turbo 3.1.1 at that setting reproduced **6,500/6,500** advertised SHA-256 values, representing 6,375 distinct files. Quality 70 and 80 gave zero of 200 each. This verifies a reproducible transformation, without assuming the authors used this software. All x1 associations below require successful recovery. [Encoder evidence](../../outputs/statistics/encoder.json)
3. For other datasets, match original file hashes, then RGB byte hashes prefixed by dimensions. Only unresolved sources enter a perceptual search. A 32×32 luminance DCT with an 8×8 median threshold and a 9×8 difference hash give two 64-bit signatures. Keep all candidates within six bits on **each** and under 1% aspect-ratio difference. The retained similarity is one minus the summed distances divided by 128. Use it for ranking. It has no probability calibration. No approximate link contributes to strict annotation coverage.

### Link audit, all 6,500 parent IDs

| Target | IDs with one exact target | IDs with multiple exact targets | Approximate only | No candidate | Unique target IDs reached exactly | Strict one-to-one edges |
|---|---:|---:|---:|---:|---:|---:|
| [Kvasir-SEG](https://datasets.simula.no/kvasir-seg/) | 1,001 | 0 | 1 | 5,498 | 1,000 | 999 |
| [Kvasir-Instrument](https://datasets.simula.no/kvasir-instrument/) | 575 | 16 | 1 | 5,908 | 590 | 573 |
| [HyperKvasir labelled](https://datasets.simula.no/hyper-kvasir/) | 3,317 | 0 | 15 | 3,168 | 3,316 | 3,315 |

The 16 ambiguous instrument sources each have two exact targets. Seventeen Instrument targets have multiple sources, compared with one each for SEG and HyperKvasir. By distinct pixel content the intersections are 1,000, 582 and 3,316. The exact polyp and instrument sets share one image. HyperKvasir includes all 1,000 SEG images and only one of the linked Instrument pixel clusters. Never add these denominators.

The [class crosswalk](../../outputs/statistics/hyper_classes.csv) is a warning about label transfer. Of the parent Instrument IDs, 391 match the HyperKvasir retroflex-rectum class and one matches polyps. Most of the 1,925 matched Normal IDs carry bowel preparation labels. These classifications describe different things. No exact match for Esophagitis or Ulcerative Colitis was found in the labelled archive. This says nothing about the unlabelled archive or video provenance. Every one of 10,662 HyperKvasir labels matched an image stem, despite the CSV heading `Video file`.

**Visual inspection.** The local `outputs/sample_records/*_check.jpg` panels and companion CSVs preserve reviewed examples and scores. The two cross-mask near matches show the same tool-like and rounded structures in differing image dimensions. The two released masks select different regions. Three high-similarity HyperKvasir pairs have similar folds and field of view but unequal dimensions. In the x1 sample, 34 of 200 perceptual searches gave multiple candidates. One non-identical candidate has similar geometry but different image details. The 166 unique perceptual candidates alone would understate the linkage ambiguity. Prefer the verified encoder. Hold visual near matches for independent registration review.

### Coverage for the 6,449 IDs actually used by x1

| Source link | IDs | Distinct pixels | All question rows | Complexity 1 / 2 / 3 | Rows with a related question class |
|---|---:|---:|---:|---:|---:|
| SEG | 993 | 992 | 37,661 | 12,560 / 12,553 / 12,548 | 17,238 |
| Instrument | 567 | 558 | 15,306 | 5,102 / 5,102 / 5,102 | 8,329 |
| HyperKvasir | 3,309 | 3,308 | 48,472 | 17,447 / 15,515 / 15,510 | No mask assumed |

The topic screen asks for any polyp count, size or type slot, or instrument count, location or presence slot. A multi-slot row enters each requested class once. Topic is a heuristic ceiling. All 1,000 polyp and 590 instrument files have aligned, nonempty masks and same-size bounding-box records. Eight instrument pixel groups have distinct binary masks for the same pixels. This affects 654 linked x1 rows with multiple targets. Quarantine these before using localisation.

**Question relevance test.** Collapse to parent pixel clusters, exclude multiple targets, then require one numeric answer to the corresponding count prompt. Box count agrees in 917/976 polyp and 486/533 instrument checks. None of the checked questions with positive masks had a zero count. The instrument foreground centroid lies inside one of the stated thirds-grid sectors in 540/547 cases with unique location answers. Component fragmentation, occlusion, multi-object labelling and grid conventions could all explain mismatch. A centroid is particularly weak for disjoint masks. Segmentation cannot supply clinical size in millimetres without scale, histology, removal status, absence elsewhere, or the truth of all other slots.

**Leakage.** Instrument's 472 train and 118 test filenames are distinct, yet three pixel groups span those splits. 425 x1 test IDs have an exact match to an Instrument training target, 108 to a test target, with possible intersection. The x1 source split itself shares 3,822 digests. Allocate all connected records together, including parent aliases and reused targets. Do not attach a learned segmentation result as an independent label if training provenance is unknown.

## Other verified relationships

- [MedVIGIL](datasets/medvigil.md) to [SLAKE](https://www.med-vqa.com/slake/). Sixty matches by exact decoded RGB and dimensions, no original byte matches. All 60 were SLAKE-attributed and resolve to 26 image names. Fourteen target names receive multiple cases. All have a mask and detection file. Exact English question and answer strings also agree for 58. Use only image-level links for the other two. SLAKE has 9,835/2,099/2,094 QA rows in train/validation/test. Image names overlap by 130 train–validation, 142 train–test and 26 validation–test. A whole-organ mask need not identify a finding.
- [MEDIQA → MORQA → RCU](datasets/mediqa_morqa.md). The response crosswalk has 2,124 exact system links across both languages. Only 1,036 English candidates pass the full span, nonblank and ordinal-score checks. Use corpus-qualified encounter keys and a verbatim candidate hash, preserve ordinal labels and keep gold and system spans distinct. A shared author and rater could bias the criterion. Verify the meaning of overlapping codes first.
- [VizWiz → AnswerTherapy](datasets/vizwiz.md). Exact image plus question recovers 2,539 train and validation pairs. Group answer polygons by answer identity, retain the vote vector and exclude unresolved wording. No corresponding automatic evaluation scores are inherited.
- CLEVR and GQA share concepts such as program step and object ID. There is no case-level identity. OmissionBench, NOHARM, HealthBench and RadGraph inform construction, with no clinical-case bridge demonstrated.

## Harmonisation without semantic loss

The [schema sketch](../../configs/evaluation_schema.json) represents one assertion under a condition, with a source key, rights, cluster, parent pointers, available inputs, criterion and provenance. Keep source-native fields in a separate object. Derived records need a transformation version and the original record key. Materialise evaluator inputs with an allowlist to avoid leaking keys.

| Common field | Compatible representation | Preserve separately |
|---|---|---|
| Unit and media | Dataset, version, split, ID array, hash and cluster | Multi-image encounter, repeated visual case, synthetic scene |
| Prompt and reference | Text pointers with language, role and availability | Crowd vote, physician answer, slot, distractor, explanatory sentence |
| Response and assessment | Candidate ID, exact content, rater, criterion, raw value | Accuracy, consistency with gold, completeness, relevance, style, uncertainty policy |
| Evidence | Box, polygon, mask or node pointer with coordinate convention | Positive annotation, procedural dependency, expert ROI, observed input |
| Change | Parent, intervened component, before/after fields and validation | Synthetic edit, clinician-finalised probe or hypothetical text |
| Risk | Source role, scale, provenance and context, nullable | Clinical error harm cannot automatically weight an evaluator verdict |

Use scripts and aggregate evidence for dissemination. Keep all examples, masks, per-item crosswalks and clinical text local. Mixed attribution, noncommercial, share-alike, research-only and credentialed terms require per-source review before any data release. A common schema does not confer common rights. [Inventory and source links](dataset_inventory.md)
