# Dataset inventory

Research snapshot reviewed 24 December 2026. [Machine registry](../../research/dataset_registry.json) · [per-file receipt](../../outputs/statistics/receipts.csv) · [pinned sources](../../configs/files.json) · [remote ZIP selections](../../configs/members.json).

The release notes below summarise published descriptions and terms. Local sizes and statuses come from the receipt. MB are decimal, rounded only for display. Payload counts completed file bytes or the compressed size of selected ZIP members. Network retries, directory requests and headers are excluded. Local bytes include indexes. Expansion describes the first ZIP layer if unpacked. Parquet, TAR and in-memory objects are streamed and excluded from extracted-file totals. Blank sizes mean unmeasured. No rights to redistribute source material are assumed.

| Release | Status | Payload MB | Local MB | Scope |
|---|---|---:|---:|---|
| [MedVIGIL](#medvigil) | partial | 76.79 | 77.05 | All public tables and originals, 75 variant images and full image index |
| [CLEVR](#clevr) | partial | 91.64 | 99.53 | All annotations, generator excerpts, image ZIP index, 12 validation PNGs |
| [Kvasir-VQA-x1](#x1) | partial | 28.58 | 30.73 | Both Parquets, complete image digest listing and 200 JPEG files |
| [MEDIQA-EVAL 2026](#mediqa) | full primary data | 5.01 | 5.01 | Complete public rating folder |
| [Medical Open Response Question Answering Evaluation](#morqa) | partial | 32.73 | 32.73 | All public v1 rating JSONs, comments, included source samples and baseline JSONs |
| [GQA](#gqa) | partial | 170.60 | 980.81 | Both scene graphs, balanced train and validation questions, image index and eight validation JPEGs |
| [VizWiz Visual Question Answering](#vizwiz) | partial | 13.36 | 13.85 | Main questions and votes, validation index and 24 images |
| [Kvasir-VQA](#kvasir_vqa) | full primary data | 1,547.86 | 1,547.86 | All 31 raw data shards |
| [Kvasir-SEG](#seg) | full primary data | 46.23 | 46.23 | Complete main ZIP, excludes optional sessile set |
| [Kvasir-Instrument](#instrument) | full primary data | 169.49 | 169.49 | Complete ZIP including nested TARs |
| [HyperKvasir](#hyper) | partial | 3,929.06 | 3,931.20 | Labelled image collection only |
| [SLAKE](#slake) | full primary data | 216.67 | 216.67 | Full HF data including KG and image ZIP |
| [CrossExam](#crossexam) | documentation only | — | — | Documentation only |
| [OmissionBench](#omission) | partial | 9.01 | 9.01 | Three public pair files only |
| [Kvasir-Capsule](#capsule) | documentation only | — | — | Documentation only |
| [VinDr-CXR](#vindr) | documentation only | — | — | Documentation only |
| [VinDr-CXR-VQA](#vindrvqa) | documentation only | — | — | Documentation only |
| [RadGraph](#radgraph) | documentation only | — | — | Documentation only |
| [NaturalBench](#naturalbench) | documentation only | — | — | Documentation only |
| [HealthBench](#healthbench) | documentation only | — | — | Documentation only |
| [First, do NOHARM](#noharm) | documentation only | — | — | Documentation only |
| [VQA-AnswerTherapy](#therapy) | partial | 6.03 | 6.03 | Annotation and metadata ZIPs. Only VizWiz train and val links analysed |
| [Response Content Units](#rcu) | partial | 8.00 | 8.00 | Eight English valid and test files |
| [DermaVQA](#derma) | partial | 1.20 | 1.20 | iiyi valid and test annotations and ID extensions only |
| [WoundcareVQA](#wound) | partial | 33.12 | 33.12 | Full metadata JSON and valid and test image ZIPs |

<a id="medvigil"></a>

## MedVIGIL

[Jiang et al. Evaluating Trustworthy Medical VLMs Under Broken Visual Evidence](https://arxiv.org/abs/2605.07919) · NeurIPS Evaluations and Datasets 2026 · [Repository or project](https://github.com/hq0709/MedVIGIL) · [Download or terms](https://huggingface.co/datasets/jhq0709/MedVIGIL)

**Role** · Direct matched policies, rationales and design method. **Partitions** · evaluation only. **Revision** · 5373ecdc8e20c467f1933b314b3a3164d2cba6d5.

**Access** · Public subset only. Credentialed radiographs excluded. **Terms** · CC BY-NC-SA 4.0 for new annotations. Attribute and apply noncommercial share-alike terms. Card lists VQA-RAD CC0, SLAKE BY-SA and ROCO BY-NC-SA. Resolve SLAKE card discrepancy before reuse.

**Receipt** · 327 files in `data/raw/medvigil`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="clevr"></a>

## CLEVR

[Johnson et al. A Diagnostic Dataset for Compositional Language and Elementary Visual Reasoning](https://arxiv.org/abs/1612.06890) · CVPR 2017 · [Repository or project](https://github.com/facebookresearch/clevr-dataset-gen) · [Download or terms](https://cs.stanford.edu/people/jcjohns/clevr/)

**Role** · Direct executable scene oracle. **Partitions** · train, val, test. **Revision** · 1.0 2017-02-14, generator f0ce2c81750bfae09b5bf94d009f42e055f2cb3a.

**Access** · Public. **Terms** · CC BY 4.0 with attribution and change notice. Generator BSD terms separately. Check assets before rendering.

**Receipt** · 20 files in `data/raw/clevr`, 2026-12-24. Stored extracted members 2.20 MB. ZIP first-layer size 1,090.36 MB.

<a id="x1"></a>

## Kvasir-VQA-x1

[Gautam et al. A Multimodal Dataset for Medical Reasoning and Robust MedVQA in Gastrointestinal Endoscopy](https://doi.org/10.1007/978-3-032-08009-7_6) · Data Engineering in Medical Imaging 2025 · [Repository or project](https://github.com/simula/Kvasir-VQA-x1) · [Download or terms](https://huggingface.co/datasets/SimulaMet/Kvasir-VQA-x1)

**Role** · Direct atomic restructuring with parent checks. **Partitions** · train, test. **Revision** · 61e41148c3214bc5140ad0ab4c28520a512e2a73.

**Access** · Public. **Terms** · CC BY-NC 4.0. Attribute and retain noncommercial scope. Kvasir-VQA, HyperKvasir and Instrument conditions remain material.

**Receipt** · 203 files in `data/raw/x1`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="mediqa"></a>

## MEDIQA-EVAL 2026

[Overview of the MEDIQA-EVAL 2026 Shared Task on Evaluation Metrics in Medical Multimodal Question Answering](https://aclanthology.org/2026.clinicalnlp-1.1/) · ClinicalNLP at LREC 2026 · [Repository or project](https://github.com/wyim/MEDIQA-EVAL-2026) · [Download or terms](https://osf.io/kcv2n/)

**Role** · Direct expert criteria and unchanged responses. **Partitions** · valid, test, test-inputonly. **Revision** · mediqa-eval-2026 OSF file hashes.

**Access** · Public OSF release. Codabench registration not used. **Terms** · OSF root includes CDLA-Permissive-2.0. Include agreement if sharing covered data. DermaVQA and WoundcareVQA terms are separate.

**Receipt** · 4 files in `data/raw/mediqa`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="morqa"></a>

## Medical Open Response Question Answering Evaluation

[Yim et al. MORQA Benchmarking Evaluation Metrics for Medical Open-Ended Question Answering](https://aclanthology.org/2026.lrec-1.396/) · LREC 2026 · [Repository or project](https://github.com/wyim/morqa-eval) · [Download or terms](https://osf.io/kcv2n/)

**Role** · Direct crosswalk and extra references. **Partitions** · valid and test by corpus. **Revision** · morqa-v1 and e42dbc20600fc40b1957f075ef8cc9686530bb50.

**Access** · Public. **Terms** · OSF CDLA-Permissive-2.0. Preserve agreement. No blanket licence inferred for GitHub files. Source corpora retain terms. LiveQA and MedDialog outside multimodal join.

**Receipt** · 28 files in `data/raw/morqa`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="gqa"></a>

## GQA

[Hudson and Manning. A New Dataset for Real-World Visual Reasoning and Compositional Question Answering](https://arxiv.org/abs/1902.09506) · CVPR 2019 · [Repository or project](https://cs.stanford.edu/people/dorarad/gqa/) · [Download or terms](https://cs.stanford.edu/people/dorarad/gqa/download.html)

**Role** · Direct positive pointers and answer forms. **Partitions** · train, val, testdev, test, challenge. **Revision** · questions 1.2, scene ZIP January 2019.

**Access** · Public archives. Test and challenge gold withheld. **Terms** · No explicit redistribution grant verified on the download page. Withhold data. Visual Genome and individual image rights require separate review.

**Receipt** · 14 files in `data/raw/gqa`, `data/raw/gqa_images`, 2026-12-24. Stored extracted members 928.37 MB. ZIP first-layer size 362.23 MB.

<a id="vizwiz"></a>

## VizWiz Visual Question Answering

[Gurari et al. VizWiz Grand Challenge Answering Visual Questions from Blind People](https://arxiv.org/abs/1802.08218) · CVPR 2018 · [Repository or project](https://vizwiz.org/tasks-and-datasets/vqa/) · [Download or terms](https://vizwiz.cs.colorado.edu/VizWiz_final/vqa_data/Annotations.zip)

**Role** · Direct vote dispersion and answerability. **Partitions** · train, val, test. **Revision** · Main annotation ZIP dated 2023-01-10.

**Access** · Public. **Terms** · Task page CC BY 4.0. Attribute creators and changes. Sensitive participant imagery. Do not use separately published test labels for benchmarking.

**Receipt** · 26 files in `data/raw/vizwiz`, 2026-12-24. Stored extracted members 11.67 MB. ZIP first-layer size 26.40 MB.

<a id="kvasir_vqa"></a>

## Kvasir-VQA

[Gautam et al. A Text-Image Pair GI Tract Dataset](https://doi.org/10.1145/3689096.3689458) · VLM4Bio 2024 · [Repository or project](https://datasets.simula.no/kvasir-vqa/) · [Download or terms](https://huggingface.co/datasets/SimulaMet-HOST/Kvasir-VQA)

**Role** · Parent QA, class and pixel linkage. **Partitions** · raw. **Revision** · 26df9125b98cbad664e5b1801aac1f70a02689e2.

**Access** · Public. **Terms** · CC BY-NC 4.0 with attribution. Check HyperKvasir and Kvasir-Instrument restrictions.

**Receipt** · 31 files in `data/raw/kvasir_vqa`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="seg"></a>

## Kvasir-SEG

[Jha et al. A Segmented Polyp Dataset](https://doi.org/10.1007/978-3-030-37734-2_37) · MMM 2020 · [Repository or project](https://datasets.simula.no/kvasir-seg/) · [Download or terms](https://datasets.simula.no/downloads/kvasir-seg.zip)

**Role** · Mask and box enrichment. **Partitions** · single collection. **Revision** · 2019 archive, local SHA-256.

**Access** · Public. **Terms** · Research and education, cite paper. Commercial use needs written permission. No redistribution grant assumed. Original GI image conditions apply.

**Receipt** · 1 file in `data/raw/seg`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size 52.55 MB.

<a id="instrument"></a>

## Kvasir-Instrument

[Jha et al. Kvasir-Instrument Diagnostic and Therapeutic Tool Segmentation Dataset](https://doi.org/10.1007/978-3-030-67835-7_19) · MMM 2021 · [Repository or project](https://datasets.simula.no/kvasir-instrument/) · [Download or terms](https://datasets.simula.no/downloads/kvasir-instrument.zip)

**Role** · Tool mask and split enrichment. **Partitions** · train, test. **Revision** · 2020 archive, local SHA-256.

**Access** · Public. **Terms** · Research and education, cite paper. Prior written commercial permission. Do not assume redistribution. Clinical image use subject to source terms.

**Receipt** · 1 file in `data/raw/instrument`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size 169.52 MB.

<a id="hyper"></a>

## HyperKvasir

[Borgli et al. A comprehensive multi-class image and video dataset for gastrointestinal endoscopy](https://doi.org/10.1038/s41597-020-00622-y) · Scientific Data 2020 · [Repository or project](https://datasets.simula.no/hyper-kvasir/) · [Download or terms](https://datasets.simula.no/downloads/hyper-kvasir/hyper-kvasir-labeled-images.zip)

**Role** · Class and image linkage. **Partitions** · labelled, segmented, unlabelled, videos. **Revision** · Labelled ZIP, manifest hash.

**Access** · Public. **Terms** · Simula requires citation. Confirm asset-specific permission before redistribution. Do not extend paper licensing to every clinical file by assumption.

**Receipt** · 3 files in `data/raw/hyper`, 2026-12-24. Stored extracted members 0.89 MB. ZIP first-layer size 3,935.26 MB.

<a id="slake"></a>

## SLAKE

[Liu et al. A Semantically-Labeled Knowledge-Enhanced Dataset for Medical Visual Question Answering](https://www.med-vqa.com/slake/) · ISBI 2021 · [Repository or project](https://www.med-vqa.com/slake/) · [Download or terms](https://huggingface.co/datasets/BoKelvin/SLAKE)

**Role** · Bilingual QA, masks and detection enrichment. **Partitions** · train, validation, test. **Revision** · 1.0 cleaned, a9083ce6c34ac3ffb17671a605962924d8a8f9e9.

**Access** · Public. **Terms** · Hugging Face card CC BY 4.0. Resolve BY-SA conflict before combined release. Check individual source collections and MedVIGIL chain separately.

**Receipt** · 7 files in `data/raw/slake`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size 268.67 MB.

<a id="crossexam"></a>

## CrossExam

[Hou et al. Seen but Overruled Why Multimodal LLM Judges Miss Visual Errors and What Repairs Them](https://arxiv.org/abs/2612.03224) · arXiv preprint 2026 · [Repository or project](https://arxiv.org/abs/2612.03224) · Release location unverified

**Role** · Method for crossed image and response comparisons. **Partitions** · train, dev, test reported. **Revision** · v1 2026-12-02.

**Access** · No attributable downloadable release identified in paper or repository searches. **Terms** · No release terms verified. No redistribution. VisMin and NaturalBench are separate sources.

<a id="omission"></a>

## OmissionBench

[Fox et al. LLM Judges Verify Presence, Not Absence](https://arxiv.org/abs/2608.31016) · arXiv preprint 2026 · [Repository or project](https://github.com/composo-ai/omission-bench) · [Download or terms](https://huggingface.co/datasets/ComposoAI/OmissionBench)

**Role** · Comparator for omission, residual cues and severity provenance. **Partitions** · eval, gepa_dev in pair file. **Revision** · factorial-v1 d49793ee333db3c879377741c992db489c75acd2.

**Access** · Public. **Terms** · CC BY 4.0, preserve bundle attribution and changes. Harness MIT. Follow embedded upstream notices including PriMock57 and ACI-Bench. No clinical use.

**Receipt** · 3 files in `data/raw/omission`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="capsule"></a>

## Kvasir-Capsule

[Smedsrud et al. A video capsule endoscopy dataset](https://doi.org/10.1038/s41597-021-00920-z) · Scientific Data 2021 · [Repository or project](https://datasets.simula.no/kvasir-capsule/) · [Download or terms](https://datasets.simula.no/kvasir-capsule/)

**Role** · Temporal dependence and longitudinal sampling method. **Partitions** · labelled, unlabelled, videos. **Revision** · 2021 paper, live page reviewed.

**Access** · Public research files. **Terms** · Research and education with citation. Competitions and commercial use require permission. Video and frame terms apply. No redistribution assumed.

<a id="vindr"></a>

## VinDr-CXR

[Nguyen et al. An open dataset of chest X-rays with radiologist annotations](https://doi.org/10.1038/s41597-022-01498-w) · Scientific Data 2022 · [Repository or project](https://physionet.org/content/vindr-cxr/1.0.0/) · [Download or terms](https://physionet.org/content/vindr-cxr/1.0.0/)

**Role** · Positive localisation and reader disagreement design. **Partitions** · train, test. **Revision** · 1.0.0.

**Access** · Credentialing, training and signed agreement required. **Terms** · PhysioNet Credentialed Health Data License and DUA 1.5.0. No onward sharing assumed. Hospital DICOMs and radiologist boxes.

<a id="vindrvqa"></a>

## VinDr-CXR-VQA

[Nguyen et al. A Visual Question Answering Dataset for Explainable Chest X-Ray Analysis with Multi-Task Learning](https://arxiv.org/abs/2511.00504) · arXiv preprint 2025 · [Repository or project](https://huggingface.co/datasets/faizan711/VinDR-CXR-VQA) · [Download or terms](https://huggingface.co/datasets/faizan711/VinDR-CXR-VQA)

**Role** · Review potential QA-to-box provenance, no assumed join. **Partitions** · data_v1.json listed, split unverified. **Revision** · 142f64e5a8e8084301562f81034698f21a325004.

**Access** · Card public, no record or image access attempted. **Terms** · Card declares CC BY 4.0. Applicability and author provenance need confirmation. Credentialed VinDr-CXR terms are not overridden.

<a id="radgraph"></a>

## RadGraph

[Jain et al. Extracting Clinical Entities and Relations from Radiology Reports](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/c8ffe9a587b126f152ed3d89a146b445-Abstract-round1.html) · NeurIPS Datasets and Benchmarks 2021 · [Repository or project](https://physionet.org/content/radgraph/1.0.0/) · [Download or terms](https://physionet.org/content/radgraph/1.0.0/)

**Role** · Entity, uncertainty and relation guidelines. **Partitions** · train, dev, test, separate inference files. **Revision** · 1.0.0.

**Access** · Credentialing, training and signed agreement required. **Terms** · PhysioNet Credentialed Health Data License and DUA 1.5.0. Do not redistribute. MIMIC-CXR and CheXpert report lineage.

<a id="naturalbench"></a>

## NaturalBench

[Li et al. Evaluating Vision-Language Models on Natural Adversarial Samples](https://arxiv.org/abs/2410.14669) · NeurIPS 2024 · [Repository or project](https://github.com/Baiqi-Li/NaturalBench) · [Download or terms](https://huggingface.co/datasets/BaiqiL/NaturalBench)

**Role** · Paired natural control design. Potential CrossExam overlap. **Partitions** · HF train packaging, benchmark pairs. **Revision** · ba41a7d564877a9b64c094b08015ca493cc3e54b.

**Access** · Public. **Terms** · Card Apache-2.0. Retain notices for covered material. Flickr30k, DOCCI and XM3600 image terms need separate checks.

<a id="healthbench"></a>

## HealthBench

[OpenAI. Evaluating Large Language Models Towards Improved Human Health](https://openai.com/index/healthbench/) · Technical report 2025 · [Repository or project](https://github.com/openai/simple-evals) · [Download or terms](https://huggingface.co/datasets/openai/healthbench)

**Role** · Weighted rubric and meta-evaluation method. **Partitions** · main, hard, consensus, meta-evaluation files. **Revision** · 40ee1968852fc57f625934251ac22be47077a8fb.

**Access** · Public. **Terms** · HF MIT, retain licence and notice where applicable. Check source notices independently of grader code.

<a id="noharm"></a>

## First, do NOHARM

[Wu et al. Towards clinically safe large language models](https://arxiv.org/abs/2512.01241) · arXiv preprint 2025 · [Repository or project](https://github.com/ARISENetwork/mast/tree/main/benchmarks/donoharm) · [Download or terms](https://github.com/ARISENetwork/mast/blob/main/benchmarks/donoharm/LICENSE-DATA)

**Role** · Harm rubric and omission design. **Partitions** · open subset, separate full evaluation. **Revision** · 0a1c1452acfd731e0ed260ce54f8eeca36057b9c.

**Access** · 30-case kit public. Scoring costs money and was excluded. **Terms** · Open subset data CC BY 4.0, attribute changes. MIT code separately. No grant inferred for full evaluation cases.

<a id="therapy"></a>

## VQA-AnswerTherapy

[Chen et al. VQA Therapy Exploring Answer Differences by Visually Grounding Answers](https://openaccess.thecvf.com/content/ICCV2023/papers/Chen_VQA_Therapy_Exploring_Answer_Differences_by_Visually_Grounding_Answers_ICCV_2023_paper.pdf) · ICCV 2023 · [Repository or project](https://vizwiz.org/tasks-and-datasets/vqa-answer-therapy/) · [Download or terms](https://vizwiz.cs.colorado.edu/VizWiz_AnswerTherapy/Annotation.zip)

**Role** · Multiple grounded answer enrichment. **Partitions** · train, val, test. **Revision** · 2024 main ZIP release.

**Access** · Public. **Terms** · Task CC BY 4.0 with attribution. VizWiz and VQA image terms are distinct.

**Receipt** · 2 files in `data/raw/therapy`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size 38.94 MB.

<a id="rcu"></a>

## Response Content Units

[Park et al. Evaluating Completeness and Proactiveness in Medical Open-Response Question Answering](https://aclanthology.org/2026.gem-main.25/) · GEM at ACL 2026 · [Repository or project](https://osf.io/kcv2n/) · [Download or terms](https://osf.io/kcv2n/)

**Role** · Question and answer span enrichment. **Partitions** · train gold, valid and test gold and systems. **Revision** · rcu-annotations-gem2026, hashed OSF files.

**Access** · Public. **Terms** · OSF CDLA-Permissive-2.0 at root. Preserve agreement. DermaVQA and WoundcareVQA terms remain relevant.

**Receipt** · 8 files in `data/raw/rcu`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="derma"></a>

## DermaVQA

[Yim et al. A Multilingual Visual Question Answering Dataset for Dermatology](https://papers.miccai.org/miccai-2024/paper/2444_paper.pdf) · MICCAI 2024 · [Repository or project](https://osf.io/72rp3/) · [Download or terms](https://osf.io/72rp3/)

**Role** · Query, image identifiers and doctor references. **Partitions** · train, valid, test for iiyi, Reddit separate. **Revision** · iiyi valid_ht_v2, corrected Spanish test per MORQA, extension files.

**Access** · Public. **Terms** · OSF LICENSE CC BY 4.0. Attribute and mark changes. Sensitive patient posts and image rights merit additional privacy review.

**Receipt** · 6 files in `data/raw/derma`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size not applicable.

<a id="wound"></a>

## WoundcareVQA

[Yim et al. A multilingual visual question answering benchmark dataset for wound care](https://www.sciencedirect.com/science/article/pii/S1532046425001170) · Journal of Biomedical Informatics 2025 · [Repository or project](https://osf.io/xsj5u/) · [Download or terms](https://osf.io/xsj5u/)

**Role** · Wound descriptors, references and actual image linkage. **Partitions** · train, valid, test. **Revision** · full-original release, OSF hashes.

**Access** · Public. **Terms** · OSF licence CC BY-NC 4.0 with attribution. Retain patient privacy and source restrictions.

**Receipt** · 5 files in `data/raw/wound`, 2026-12-24. Stored extracted members 0.00 MB. ZIP first-layer size 32.78 MB.
