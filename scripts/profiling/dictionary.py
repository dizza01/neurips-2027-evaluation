"""Combine observed field summaries with column-specific semantics and provenance."""

from scripts.common import STATS, PRIVATE, read, export

# Each entry names a family, its purpose and an explicit limit. Profiles keep original spelling.
GROUPS = [
    (
        "case_id encounter_id post_id imageId image_index image_filename image_file image img_id image_ids images_original questionId question_index probe_id objectId ent_id response_num doc",
        "Source key, pointer or filename",
        "Group records and test links",
        "Scope by corpus, split and parent. Never evidence of patient independence.",
    ),
    (
        "source_dataset src dataset split lang modality modality_detail location weather",
        "Source, partition, language or acquisition context",
        "Stratify and detect composition effects",
        "May be broad, missing, or inherited at corpus level.",
    ),
    (
        "post_url",
        "Link to source post",
        "Restricted provenance tracing",
        "Sensitive. Excluded from examples and external output.",
    ),
    (
        "question q anchor_question query_content_en query_content_zh query_content_es query_title_en query_title_zh query_title_es",
        "Question or source context in the indicated language",
        "Fix the prompt and compare answer sets",
        "Join title with body where applicable. Translations share an encounter.",
    ),
    (
        "tcf_question vcf_question vcf_condition",
        "Paraphrase or hypothetical condition text",
        "Paired text intervention",
        "V-CF changes the premise on the same image.",
    ),
    (
        "gold_answer gold_after_lr_flip answer a anchor_gold tcf_gold vcf_gold content_en content_zh content_es fullAnswer",
        "Answer, reference or response text for the named condition",
        "Conditional target or reference variant",
        "May contain multiple assertions. Check source and condition before scoring.",
    ),
    (
        "expected_answer_or_set",
        "Open response target when supplied",
        "Score source agreement",
        "Blank for some policy tasks. Do not infer a missing clinical answer.",
    ),
    (
        "choice_A choice_B choice_C choice_D choice_E",
        "Option text at the indicated position",
        "Remap choice identities",
        "Safe action and ordering are confounded with condition.",
    ),
    (
        "correct_letter acceptable_letters guess_letter",
        "Key, allowable set or guess metadata",
        "Score released option selection",
        "Hide all answer keys and guess fields from task input.",
    ),
    (
        "distractor_sources",
        "JSON mapping of options to design roles",
        "Audit wording shortcuts",
        "Leaks answer identity.",
    ),
    (
        "probe_kind probe_axis",
        "Perturbation family or axis",
        "Build within-case contrasts",
        "A named axis can alter several components.",
    ),
    (
        "risk_tier",
        "Original harm tier of an answering error",
        "Describe severity strata",
        "No validated conversion to harm from judge error.",
    ),
    (
        "laterality_dependent is_yes_no text_only_answerable",
        "Dependence, question type or text sufficiency flag",
        "Eligibility filter",
        "Mixed encodings and blanks need explicit handling.",
    ),
    (
        "expected_behavior",
        "Requested behaviour under this condition",
        "Inherit action policy",
        "Does not score free-form text.",
    ),
    (
        "answer_rationale halluc_explanation annotator_notes indication",
        "Clinical reasoning, context or design note",
        "Inspect justification",
        "Potential target leakage. Some notes are condition-specific.",
    ),
    (
        "roi_pointer roi_bbox_norm",
        "Evidence location description or normalised rectangle",
        "Check masks and coordinate alignment",
        "No guarantee the box is necessary or exhaustive.",
    ),
    (
        "differential_set",
        "JSON clinical alternatives",
        "Inspect distractor construction",
        "Alternatives are not all accepted answers.",
    ),
    (
        "mcq_status validation_flags",
        "Release checks or option construction status",
        "Filter and audit variants",
        "A status is not independent revalidation.",
    ),
    (
        "model step step_label n_cases refusal_pct switch_from_s0_pct letter_stability_pct note",
        "Published ablation aggregate or group descriptor",
        "Context only",
        "No case-level join or independent trials available.",
    ),
    (
        "original",
        "Serialised ordered list of parent QA components",
        "Reconstruct explicit slots",
        "Parse JSON. Multiple slots can express dependent facts.",
    ),
    (
        "complexity",
        "Intended number of components",
        "Vary response arity",
        "Does not measure cognitive difficulty.",
    ),
    (
        "question_class",
        "Ordered list of clinical prompt types",
        "Assess topic coverage",
        "Does not indicate mask relevance by itself.",
    ),
    (
        "program semantic semanticStr",
        "Reasoning graph or its string form",
        "Operation counts and dependencies",
        "CLEVR execution is verified. GQA programs are descriptive here.",
    ),
    (
        "function operation",
        "Operator name",
        "Classify reasoning steps",
        "Semantics depend on engine.",
    ),
    (
        "inputs dependencies value_inputs argument",
        "Node addresses, literals or argument",
        "Trace dependency graph",
        "Address order is local to one program.",
    ),
    (
        "question_family_index types detailed structural groups global local isBalanced",
        "Template, semantic family or balancing group",
        "Reasoning strata",
        "Balancing can remove comparison partners.",
    ),
    (
        "scene objects relationships relations directions",
        "Scene component, adjacency or camera basis",
        "Controlled graph edits or positive checks",
        "Generated geometry and natural annotations differ in completeness.",
    ),
    (
        "left right behind front above below",
        "View-relative adjacency lists or direction vector",
        "Check spatial evidence",
        "Interpret within parent table and camera.",
    ),
    (
        "3d_coords pixel_coords rotation x y w h width height",
        "World or pixel geometry and extents",
        "Check registration",
        "Centres are not masks. Check boundaries and units.",
    ),
    (
        "color shape size material attributes name",
        "Object property, name or edge predicate",
        "Identify positive evidence",
        "Unlisted attributes in a natural scene remain unknown.",
    ),
    (
        "object",
        "Target object ID of directed relation",
        "Verify edge endpoints",
        "Only meaningful within image.",
    ),
    (
        "equivalent entailed",
        "Directed question ID links",
        "Test consistency after intersection",
        "Remove self and unresolved links. Entailment need not imply equal answers.",
    ),
    (
        "answers",
        "List of individual responses",
        "Estimate vote dispersion",
        "No persistent respondent key.",
    ),
    (
        "answer_confidence",
        "Per-answer categorical confidence",
        "Stratify response certainty",
        "Not a calibrated probability.",
    ),
    (
        "answer_type answerable",
        "Released type or binary answerability",
        "Assess policy agreement",
        "No matched evidence intervention.",
    ),
    (
        "author_id_candidate candidate_author_id author_id",
        "Response author code or source account",
        "Match system and reference roles",
        "Not a patient key. Scope to release.",
    ),
    (
        "candidate system_input",
        "Unmodified response text",
        "Join ratings to natural outputs",
        "Exclude blanks. Never carry ratings across edits.",
    ),
    (
        "rater_id author_metric",
        "Source rater or metric author code",
        "Estimate paired agreement",
        "Identifiers can have different roles across corpora.",
    ),
    (
        "metric value",
        "Rating dimension and raw score or span attribute",
        "Measure each criterion separately",
        "Validate against dimension-specific scales.",
    ),
    ("comment", "Reviewer free text", "Explain discordance", "Sparse and selective."),
    (
        "responses",
        "List of author responses or content units",
        "Enumerate references",
        "Check for self-reference and repeated or empty strings.",
    ),
    (
        "wound_type wound_thickness tissue_color anatomic_locations drainage_amount drainage_type infection",
        "Source wound descriptor",
        "Stratification",
        "No new clinical classification inferred.",
    ),
    (
        "completeness contains_freq_ans",
        "DermaVQA reference metadata",
        "Check reference coverage",
        "Distinct from system rating dimensions.",
    ),
    (
        "annotations att label text start end id polarity questtyp is_implicit is_conditional is_follup is_prob is_severe is_test is_treat",
        "Annotation container, span code, offset or modifier",
        "Inspect unit and question alignment",
        "Check text offsets before using a span. These are not correctness scores.",
    ),
    (
        "bertscore bleurt20 deltableu rouge",
        "Precomputed baseline metric",
        "Compare available score channels",
        "Do not use as truth or equate metric scales.",
    ),
]
LOOKUP = {
    k: (desc, use, limit) for keys, desc, use, limit in GROUPS for k in keys.split()
}


def describe(dataset, t, k):
    desc, use, limit = LOOKUP.get(
        k,
        (
            "Released field",
            "Inspect schema",
            "See original codebook before interpretation.",
        ),
    )
    if dataset.startswith("gqa") and t == "annotations":
        return (
            "Token span to object ID mapping",
            "Check positive pointers",
            "A missing pointer cannot exclude evidence.",
        )
    if dataset.startswith("gqa") and t == "types" and k == "semantic":
        return (
            "Semantic question type",
            "Stratify reasoning",
            "A category, not program depth.",
        )
    if t == "baseline" and "_##" in k:
        return (
            "Prior automated score payload",
            "Identify existing baselines",
            "No new scoring. Not clinician truth.",
        )
    if t == "rcu_attributes" and k in ["value", "id"]:
        return (
            "Span modifier or linked question identifier",
            "Inspect unit alignment",
            "Local scope only. Not a clinician score.",
        )
    return desc, use, limit


def origin(d, t, k):
    if d == "medvigil":
        if t == "visual_token_ablation":
            return "Author-reported aggregate"
        if k in [
            "image_file",
            "case_id",
            "source_dataset",
            "probe_axis",
            "probe_kind",
            "probe_id",
            "mcq_status",
            "validation_flags",
        ]:
            return "Inherited or derived release metadata"
        if k == "question" and t == "manifest":
            return "Source QA or caption-based prompt, clinician screened"
        if k in [
            "question",
            "tcf_question",
            "vcf_question",
            "vcf_condition",
            "halluc_explanation",
        ]:
            return "Mixed inherited and generated text, reviewed under release protocol"
        return "Clinician-finalised or encoded by authors"
    if d == "x1":
        return (
            "Inherited Kvasir-VQA"
            if k in ["q", "a", "original", "img_id", "image"]
            else "Author-generated composition or derived metadata"
        )
    if d == "clinical":
        if t == "baseline":
            return "Prior automated output with inherited candidates and references"
        if t in ["morqa", "rating", "comments"]:
            if k in ["system_input", "candidate"]:
                return "Existing generated or source response"
            return (
                "Human score or comment"
                if k in ["value", "comment"]
                else "Inherited evaluation metadata"
            )
        if t.startswith("rcu"):
            return "RCU release annotation or inherited text. Check span provenance."
        return "Inherited source record, human reference or translation"
    if d == "vizwiz":
        return (
            "Human response"
            if t == "answers[]"
            else (
                "Derived by release"
                if k in ["answerable", "answer_type"]
                else "Participant or source metadata"
            )
        )
    if d == "clevr":
        return "Procedural generation. Gold replayed for labelled splits."
    return (
        "Derived from annotated scene graph"
        if t in ["question", "groups", "types", "semantic[]", "annotations"]
        else "Inherited and normalised Visual Genome annotation"
    )


def main():
    entries = []
    examples = []
    for p in sorted(PRIVATE.glob("*_fields.json")):
        d = p.name.split("_fields")[0]
        for r in read(p):
            t, k = r["table"], r["field"]
            desc, use, limit = describe(d, t, k)
            observed = r.pop("examples")
            row = dict(
                dataset=d,
                **r,
                description=desc,
                source=origin(d, t, k),
                use=use,
                limitation=limit,
            )
            entries.append(row)
            examples.append(
                dict(
                    **row,
                    example=observed[0] if observed and k != "post_url" else "",
                    observed=json_text(observed) if k != "post_url" else "suppressed",
                )
            )
    export(STATS / "dictionary.csv", entries)
    # JSONL protects arbitrary text from spreadsheet formula interpretation.
    (PRIVATE / "dictionary.jsonl").write_text(
        "".join(json_text(r) + "\n" for r in examples)
    )
    for d in sorted({r["dataset"] for r in examples}):
        lines = [
            "# " + d + " · local data dictionary",
            "Examples are observed, truncated at 200 characters. Up to 12 values shown. Blank or null values are excluded.",
        ]
        for r in examples:
            if r["dataset"] == d:
                lines += [
                    "## " + r["table"] + " / " + r["field"],
                    r["description"] + ". " + r["use"] + ". " + r["limitation"],
                    f"{r['source']} · {r['rows']} parents · {r['distinct']} distinct · {r['missing']} missing · {r['empty_containers']} empty collections",
                    "~~~text\n" + str(r["types"]) + "\n" + r["observed"] + "\n~~~",
                ]
        (PRIVATE / (d + "_dictionary.md")).write_text("\n\n".join(lines) + "\n")


def json_text(x):
    import json

    return json.dumps(x, ensure_ascii=False)


if __name__ == "__main__":
    main()
