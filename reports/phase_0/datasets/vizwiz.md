# VizWiz VQA · votes, ambiguity and abstention

**Best supported use.** Measure sensitivity to which human answer is shown and evaluate agreement with a published answerability policy. Human disagreement can reflect a vague request, variable granularity, different words for the same answer, or unreadable evidence.

[Gurari et al., CVPR 2018](https://arxiv.org/abs/1802.08218) · [official release and evaluation rules](https://vizwiz.org/tasks-and-datasets/vqa/) · [AnswerTherapy](https://vizwiz.org/tasks-and-datasets/vqa-answer-therapy/) · [observations](../../../outputs/statistics/vizwiz.json) · [field summary](../../../outputs/statistics/vizwiz_fields.csv)

```text
Annotations.zip / {split}.json [list index, image]
  image ──→ split JPEG
  question, answerable, answer_type ──→ answers[position] {answer, answer_confidence}
  image + literal question ──→ AnswerTherapy image_id + question → answers and polygons
```

Each main row names one distinct image. There is no separate persistent question, participant or annotator key. The test partition in this ZIP lacks gold fields. The separately distributed test answers were not used. Human confidence belongs to an individual answer and is categorical.

| Observed | Train | Validation | Test |
|---|---:|---:|---:|
| Rows and image IDs | 20,523 | 4,319 | 8,000 |
| Distinct questions | 10,571 | 2,798 | 4,508 |
| Median words | 5 | 5 | 5 |
| Answerable / unanswerable | 14,991 / 5,532 | 2,934 / 1,385 | — |
| Number / yes-no / other | 301 / 957 / 13,733 | 48 / 195 / 2,691 | — |
| Confidence yes / maybe / no | 157,909 / 31,838 / 15,483 | 32,332 / 7,175 / 3,683 | — |

Both annotated splits have exactly ten responses per row. Two training answer strings are blank. No image filename or exact image/question pair repeats across splits. Filenames encode split, so this says little about visual duplicates. There are 669 shared training/validation question strings. No source-linked original and corrupted views were found.

## Agreement and reference sensitivity

After only case folding and trimming, the mean probability that two different answer positions have identical text is 0.385 train and 0.393 validation. For counts `nᵢ` among ten answers the per-question expression is `Σ nᵢ(nᵢ−1)/90`. These are literal, prevalence-sensitive summaries. Blank responses are retained in this descriptive pass. They are not a semantic agreement coefficient or the official VQA score.

Validation includes 453 tied pluralities. On 599 answerable questions “unanswerable” is tied for or holds the most votes. Both binary labels occur at five such votes. Inferring answerability solely from a literal threshold would change the source construct. Among the answerable validation rows, 967 have fewer than four matching answers at the peak and 503 have at least eight. The [stratum counts](../../../outputs/statistics/supplements.json) give a stricter comparison of 424 answerable cases with at least eight matching answers and zero abstention votes against 182 unanimously unanswerable cases. These are different images and questions. Matching on question type, length and image quality may reduce imbalance but cannot create a paired causal intervention.

Of the validation questions, 1,391 are answerable with different-frequency alternatives and no “unanswerable” votes. In 24 examples, switching from a high- to low-frequency reference changed literal agreement while holding candidate and votes fixed. This proves a scoring sensitivity and says nothing about which text a person would accept.

**Inspection.** In `outputs/sample_records/vizwiz.md`, examples 3, 15 and 17 show currency formatting, plural variation and an answer with units. Example 16 contains a close yes/no split. Example 4 is marked answerable despite four abstention votes. The 24 inspected validation image files include screens and document-like targets. Questions can be deictic or depend on previous attempts. Keep potentially identifying images private.

**Enrichment.** AnswerTherapy has 2,146/407 VizWiz train/validation entries. The filenames all intersect, but only 2,134/405 literal image-and-question pairs match. Of the latter, 431/98 carry the multiple-grounding label. Inspect the 14 text mismatches separately. A polygon grounds an answer under that resource's definition. It cannot establish all evidence needed for a new deferral label. [Original grounding paper](https://openaccess.thecvf.com/content/ICCV2023/papers/Chen_VQA_Therapy_Exploring_Answer_Differences_by_Visually_Grounding_Answers_ICCV_2023_paper.pdf)
