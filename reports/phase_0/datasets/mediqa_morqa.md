# MEDIQA-EVAL and MORQA · natural answers and individual judgements

**Best supported use.** Compare a proposed instrument with independent human ratings on unchanged natural answers, separating its intended dimensions. The joined files also permit a low-compute study of sensitivity to the choice of reference, rating version and aggregation. Their evidence stops short of certifying a model's clinical safety.

[MEDIQA-EVAL overview](https://aclanthology.org/2026.clinicalnlp-1.1/) · [MORQA](https://aclanthology.org/2026.lrec-1.396/) · [release](https://osf.io/kcv2n/) · [baseline repository](https://github.com/wyim/morqa-eval) · [RCU paper](https://aclanthology.org/2026.gem-main.25/) · [observed counts](../../../outputs/statistics/clinical.json) · [fields](../../../outputs/statistics/clinical_fields.csv) · [link quality](../../../outputs/statistics/linked_quality.json)

## Which data can be connected

The [competition site](https://sites.google.com/view/mediqa2026/mediqa-eval) describes registration. The authors also published the post-challenge OSF files. We used the latter, including test ratings, solely for exploratory analysis. These test labels are now exposed for design purposes.

```text
DermaVQA iiyi / WoundcareVQA [dataset, encounter_id] → image_ids[], context, responses[]
           │
           └─ MEDIQA [dataset, encounter_id, lang, candidate_author_id]
                ├─ metric × rater_id → value                  (long CSV)
                └─ exact candidate text and encounter → MORQA system_input + author_id
                     ├─ post_id, author_id, author_metric → optional comment
                     └─ corpus-specific key + exact candidate → baseline responses[]
                                                           → RCU annotations (English)
```

Keep split, language and corpus in every join. DermaVQA baselines and RCU use the encounter string in `post_id` while the MORQA ratings can carry a numeric forum ID. Wound care uses the original post string in those auxiliary tables. Derma extension files connect encounter and post IDs. Do not join on bare post ID or text alone. Candidate codes map one-to-one to the three generated systems in these files. Other MORQA rows include human answers. The MEDIQA input-only CSV repeats all 8,106 test rows with –1 values, so it contributes no extra observations.

| Partition | Encounters | Unique referenced images | Source replies | Systems per language | English raters | Rating rows, both languages |
|---|---:|---:|---:|---:|---:|---:|
| iiyi validation | 56 | 157 | 417 | 168 | 2 | 2,352 |
| Wound validation | 105 | 147 | 210 | 315 | 1 | 2,520 |
| iiyi test | 100 | 314 | 926 | 300 | 2 | 4,200 |
| Wound test | 93 | 152 | 279 | 279 | 2 | 3,906 |

All 354 encounters link. None repeat across validation and test by corpus-qualified ID. A patient may still make multiple posts. All 299 wound image identifiers were found in the corresponding ZIPs. Dermatology image IDs were profiled from annotations only. [DermaVQA](https://osf.io/72rp3/) includes English, Chinese and Spanish context. [WoundcareVQA](https://osf.io/xsj5u/) includes English and Chinese, anatomy, wound type, thickness, drainage, tissue and infection fields. Traumatic cases account for 89/105 validation and 77/93 test encounters. Use title and body together. Some bodies are empty, but both fields were never simultaneously blank in English or Chinese. There are at least two distinct nonblank source reply strings in 351 English and 353 Chinese encounters. Their legitimacy as interchangeable scoring references is unverified.

## Integrity and agreement

- Across 4,872 validation and 8,106 test rows, all 2,124 response keys matched one MORQA system and one baseline by exact content within context. This includes a blank output in each language for one wound-validation system, repeated over eight rows. Treat the blanks as response failures or exclude explicitly. All 12,978 rating values match the original MORQA system rows. No repeated full rating keys were observed.
- The English scores separate factual accuracy, completeness, relevance, writing style, overall and a disagreement flag. The Chinese files here have factual consistency **with gold** and writing style from one rater. Do not pool those scales. English expert codes are individual. The source protocol describes practising physicians for the English multimodal evaluations and a medically trained Chinese expert. No new clinical judgements were obtained.
- Two iiyi test values are 5.0 on a 0/0.5/1 scale, one accuracy and one relevance on the same candidate and rater. The alternate MORQA v2 file differs at only those two values, now 0.5. Three other responses have 0.5 disagreement flags despite the binary definition. Preserve original files and compare versioned analyses separately.
- [Eligibility audit](../../../outputs/statistics/validity.json) gives 1,060 nonblank English candidates within the five ordinal scales across all 354 encounters. Requiring a valid binary flag leaves 1,057. Requiring two raters and valid ordinal scores leaves 746 candidates from 249 encounters. The 1,809 comment entries include 972 nonblank comments. They are conditional notes, unsuitable as a random sample of reasons.
- English baseline reference sets include codes also used by the raters on 468/468 dermatology outputs, and 0/594 wound outputs. Code co-occurrence alone does not establish individual identity. Separate the upstream response lists from the enriched baseline sets. Check the author mapping and repeat analysis excluding overlapping codes.

![Agreement by clinical dimension](../../../outputs/figures/agreement.png)

Agreement is the proportion of exact equality over two distinct raters within a valid response and dimension. In validation, iiyi completeness agrees for 84/168, accuracy for 123/168. Wound validation has only one rater. Case mix and rater panels change together. Raw agreement is prevalence sensitive. Report ordinal distance, rating distributions, rater-specific estimates and encounter-cluster intervals in future analysis. The observed differences cannot identify the effect of speciality.

## Additional engineering opportunity

Among 1,062 English keys, 1,061 match the RCU system text exactly, including one blank. Trimming recovers the remaining match but violates the strict offset convention. After excluding blanks, missing spans, literal offset failures and invalid ordinal ratings, **1,036** candidates across **354** encounters remain. Records include direct answer spans, additional medical content and sometimes prognosis. Exact offsets verify extraction. Adequacy requires separate judgement. The [supplement audit](../../../outputs/statistics/supplements.json) also finds that accuracy and completeness differ in 575 of 1,808 individual English panels with five valid ordinal scores. This descriptive count includes the blank candidate. A scalar agreement objective can hide these distinctions.

The MORQA branch also contains LiveQA and MedDialog ratings and references. Their different languages, text-only scope and reviewer conventions are recorded separately in the profile. Do not count those as additional rated image cases. Nor are the precomputed automated scores new independent observations.

**Inspection.** The 26 observed examples in `outputs/sample_records/clinical.md` span both domains, splits, languages and discordant panels. Example 2 has two strongly different assessments on the same answer. Examples 17 and 22 include explicit uncertainty, with no direct warranted-deferral variable. The 24-case reference swap retained the candidate and both original scores. Of 24 reference pairs, one is textually identical. Filter such pairs before claiming an intervention. No score was inherited for the hypothetical rating context.

## Unanticipated opportunity · sensitivity to reference aggregation

The [archived baseline JSONs](https://github.com/wyim/morqa-eval/tree/e42dbc20600fc40b1957f075ef8cc9686530bb50/morqa-experiments-20250928) contain vectors of stored per-reference scores. The [diagnostic](../../../scripts/profiling/stability.py) aligns each English response verbatim, removes the one encounter missing a nonblank candidate, checks reference lists across all three systems and checks score-vector length. The two rules use the maximum or arithmetic mean across each response's archived vector. We then ask whether the top-ranked response within the encounter changes. No metric was rerun.

| Corpus and split | Complete triples | BERTScore F1 winner switches | BLEURT-20 winner switches |
|---|---:|---:|---:|
| Dermatology validation | 56 | 22 | 19 |
| Dermatology test | 100 | 23 | 22 |
| Wound validation | 104 | 21 | 24 |
| Wound test | 93 | 26 | 26 |
| Total | 353 | 92 | 91 |

Both reductions had unique maxima in these checks. There is no assumption that the same encounters switched for both metrics. On the 249 paired-rater encounters, the raters' highest-completeness response **sets** differed 135 times but were disjoint only ten times. Ties thus materially affect the definition of disagreement. See the [split results](../../../outputs/statistics/stability.json).

This descriptive result leaves the choice of rule open. The two summaries answer different questions about support from one or several replies. The stored scores and their reference ordering were not independently recalculated. Version, scope and original scoring conventions need a separate audit before any claim about a metric implementation. A future design should control reference count, candidate length, rater overlap and margins, retain ties and separate case-level from aggregate system rankings.
