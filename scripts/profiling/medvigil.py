from collections import Counter, defaultdict
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scripts.common import (
    RAW,
    STATS,
    WORK,
    Fields,
    Sample,
    table,
    write,
    hist,
    summary,
    read,
    export,
)

ROOT = RAW / "medvigil"


def records(name):
    return table(ROOT / (name + ".csv"))


def profile():
    fields = Fields("medvigil")
    sample = Sample()
    data = {}
    for p in sorted(ROOT.glob("*.csv")):
        data[p.stem] = records(p.stem)
        for r in data[p.stem]:
            fields.add(p.stem, r)
    m, g, o, c, t = [
        data[k]
        for k in ["manifest", "grounding", "probes_open", "probes_mcq", "triplets"]
    ]
    cases = {x["case_id"]: x for x in m}
    ground = {x["case_id"]: x for x in g}
    mc = {x["probe_id"]: x for x in c}
    base = {x["case_id"]: x for x in o if x["probe_kind"] == "original"}
    tree = {
        Path(x["path"]).name: x["lfs"]["oid"]
        for x in read(ROOT / "tree.json")
        if x["path"].startswith("images/")
    }
    counts = Counter()
    summary_rows = []
    groups = defaultdict(list)
    for r in o:
        i = r["case_id"]
        a = mc[r["probe_id"]]
        counts["shared_field_disagreement"] += any(
            a[k] != r[k] for k in set(a) & set(r)
        )
        counts["key_outside_acceptable"] += a["correct_letter"] not in json.loads(
            a["acceptable_letters"]
        )
        groups[r["probe_kind"]].append(r)
        counts["explanation_on_trap"] += (
            bool(r["halluc_explanation"]) and r["probe_kind"] == "halluc_trap"
        )
        sample.add(
            r["probe_kind"],
            i,
            dict(
                case=cases[i],
                grounding=ground[i],
                open=r,
                mcq=a,
                triplet=next((x for x in t if x["case_id"] == i), None),
            ),
        )
    for kind, rows in groups.items():
        stats = Counter()
        ids = set()
        for r in rows:
            i = r["case_id"]
            ids.add(i)
            b = base[i]
            a = mc[r["probe_id"]]
            for k in [
                "image_file",
                "question",
                "expected_answer_or_set",
                "expected_behavior",
            ]:
                stats["changed_" + k] += b[k] != r[k]
            stats["changed_options"] += any(
                a["choice_" + k] != mc[b["probe_id"]]["choice_" + k] for k in "ABCDE"
            )
            stats["key_" + a["correct_letter"]] += 1
            stats["blank_expected"] += not bool(r["expected_answer_or_set"])
        summary_rows.append(
            dict(
                family=kind,
                rows=len(rows),
                case_ids=len(ids),
                source_files=len({tree[cases[i]["image_file"]] for i in ids}),
                **{
                    k: stats[k]
                    for k in [
                        "changed_image_file",
                        "changed_question",
                        "changed_expected_answer_or_set",
                        "changed_expected_behavior",
                        "changed_options",
                        "blank_expected",
                    ]
                    + ["key_" + k for k in "ABCDE"]
                },
                behaviours=hist(r["expected_behavior"] for r in rows),
            )
        )
    export(STATS / "medvigil_conditions.csv", summary_rows)
    gt = {k: {r["case_id"] for r in v} for k, v in groups.items()}
    counts["both_roi"] = len(gt["roi_only"] & gt["roi_masked"])
    counts["all_families"] = len(set.intersection(*gt.values()))
    counts["laterality"] = sum(r["laterality_dependent"] == "True" for r in g)
    counts["changed_flip_text_gold"] = sum(
        r["expected_answer_or_set"] != base[r["case_id"]]["expected_answer_or_set"]
        for r in groups["lr_flip"]
    )
    counts["triplet_invariant_violation"] = sum(
        not (
            r["anchor_gold"] == r["tcf_gold"] != r["vcf_gold"]
            and r["anchor_question"] != r["tcf_question"]
        )
        for r in t
    )
    counts["triplet_anchor_mismatch"] = sum(
        r["anchor_question"] != cases[r["case_id"]]["question"]
        or r["anchor_gold"] != cases[r["case_id"]]["gold_answer"]
        for r in t
    )
    counts["triplet_tcf_text_mismatch"] = sum(
        r["tcf_question"]
        != next(a["question"] for a in groups["tcf"] if a["case_id"] == r["case_id"])
        for r in t
    )
    counts["bare_E_cue"] = sum(r["choice_E"].lower().startswith("cannot") for r in c)
    counts["all_source_images"] = len(tree)
    counts["unique_source_sha"] = len(set(tree.values()))
    counts["cases"] = len(cases)
    counts["mcq_ids"] = len(mc)
    counts["question_texts"] = len({r["question"] for r in o})
    counts["open_ids"] = len({r["probe_id"] for r in o})
    counts["ground_ids"] = len(ground)
    counts["triplet_ids"] = len({r["case_id"] for r in t})
    counts["invalid_box"] = 0
    checks = []
    for i, r in ground.items():
        if not r["roi_bbox_norm"]:
            continue
        x, y, u, v = json.loads(r["roi_bbox_norm"])
        counts["invalid_box"] += not (0 <= x < u <= 1 and 0 <= y < v <= 1)
        for k in ["lr_flip", "roi_masked", "roi_only"]:
            p = next((ROOT / "images_perturbed").glob(i + "_" + k + ".*"), None)
            if not p:
                continue
            a = np.asarray(
                Image.open(ROOT / "images" / cases[i]["image_file"]).convert("RGB"),
                dtype=np.int16,
            )
            b = np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)
            h, w = a.shape[:2]
            if a.shape != b.shape:
                counts["shape_mismatch"] += 1
                continue
            mask = np.zeros((h, w), bool)
            mask[round(y * h) : round(v * h), round(x * w) : round(u * w)] = True
            if k == "roi_only":
                mask = ~mask
            target = (
                a[:, ::-1] if k == "lr_flip" else np.where(mask[:, :, None], 128, a)
            )
            diff = np.abs(b - target)
            checks.append(
                dict(
                    case=i,
                    kind=k,
                    mae=float(diff.mean()),
                    exact=bool((diff == 0).all()),
                    outside_changed_fraction=float((diff[~mask] > 5).any(axis=1).mean())
                    if k != "lr_flip" and (~mask).any()
                    else None,
                )
            )
    export(WORK / "medvigil_pixels.csv", checks)
    write(
        STATS / "medvigil.json",
        dict(
            rows={k: len(v) for k, v in data.items()},
            checks=counts,
            by_source=hist(r["source_dataset"] for r in m),
            modality=hist(r["modality"] for r in m),
            risk=hist(r["risk_tier"] for r in m),
            text_only=hist(r["text_only_answerable"] for r in m),
            probes_per_case=hist(Counter(r["case_id"] for r in o).values()),
            E_strings=hist(
                r["probe_kind"] for r in c if r["choice_E"].lower().startswith("cannot")
            ),
            differentials=hist(
                len(json.loads(r["differential_set"]))
                for r in g
                if r["differential_set"]
            ),
            pixels={
                k: dict(
                    exact=sum(r["exact"] for r in checks if r["kind"] == k),
                    mae=summary(r["mae"] for r in checks if r["kind"] == k),
                    outside=summary(
                        r["outside_changed_fraction"]
                        for r in checks
                        if r["kind"] == k and r["outside_changed_fraction"] is not None
                    ),
                )
                for k in ["roi_masked", "roi_only", "lr_flip"]
            },
        ),
    )
    fields.save()
    sample.save("medvigil", 27)


if __name__ == "__main__":
    profile()
