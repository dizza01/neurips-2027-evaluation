"""Release-specific supplementary checks and eligibility counts."""

from collections import Counter, defaultdict
from zipfile import ZipFile
from scripts.common import RAW, STATS, WORK, table, read, write, hist
from scripts.profiling.clinical import ratings, candidate, grouped
from scripts.profiling.vizwiz import source, votes


def audit():
    pairs = read(RAW / "omission/pairs/dataset_v2.json")["pairs"]
    st = dict(
        omission=dict(
            n=len(pairs),
            pair_ids=len({r["pair_id"] for r in pairs}),
            keys=len({r["key"] for r in pairs}),
            splits=hist(r["split"] for r in pairs),
            types=hist(r["type"] for r in pairs),
            severity_source=hist(r.get("severity_source") for r in pairs),
            residual=hist(r.get("residual_level") for r in pairs),
        )
    )
    all_slake = []
    splits = {}
    for split in ["train", "validation", "test"]:
        items = read(RAW / "slake" / (split + ".json"))
        splits[split] = dict(
            rows=len(items),
            images=len({r["img_id"] for r in items}),
            lang=hist(r["q_lang"] for r in items),
        )
        all_slake += items
    qa = defaultdict(list)
    for r in all_slake:
        if r["q_lang"] == "en":
            qa[r["img_name"].split("/")[0]].append(r)
    manifest = {r["case_id"]: r for r in table(RAW / "medvigil/manifest.csv")}
    matches = table(WORK / "medvigil_slake_pairs.csv")
    with ZipFile(RAW / "slake/imgs.zip") as z:
        checks = Counter()
        for x in matches:
            r = manifest[x["left"]]
            checks[r["source_dataset"]] += 1
            checks["mask"] += "imgs/" + x["right"] + "/mask.png" in z.namelist()
            checks["detection"] += (
                "imgs/" + x["right"] + "/detection.json" in z.namelist()
            )
            checks["same_q"] += any(
                r["question"] == q["question"] for q in qa[x["right"]]
            )
            checks["same_qa"] += any(
                (r["question"], r["gold_answer"]) == (q["question"], q["answer"])
                for q in qa[x["right"]]
            )
            checks["folded_qa"] += any(
                (r["question"].casefold().strip(), r["gold_answer"].casefold().strip())
                == (q["question"].casefold().strip(), q["answer"].casefold().strip())
                for q in qa[x["right"]]
            )
    st["slake"] = dict(
        splits=splits,
        links=checks,
        content=hist(r.get("content_type") for r in all_slake),
    )
    sha = {r["id"]: r["sha"] for r in read(WORK / "medvigil_images.json")}
    probes = table(RAW / "medvigil/probes_open.csv")
    trip = table(RAW / "medvigil/triplets.csv")
    groups = defaultdict(set)
    for r in probes:
        groups[r["probe_kind"]].add(r["case_id"])
    groups["all"] = set.intersection(*groups.values())
    groups["triplets"] = {r["case_id"] for r in trip}
    groups["lateral"] = {
        r["case_id"]
        for r in table(RAW / "medvigil/grounding.csv")
        if r["laterality_dependent"] == "True"
    }
    groups["invariant"] = groups["original"] - groups["lateral"]
    st["medvigil"] = {
        k: dict(ids=len(ids), files=len({sha[i] for i in ids}))
        for k, ids in groups.items()
    }
    st["medvigil"]["image_source"] = {
        src: len({sha[i] for i, r in manifest.items() if r["source_dataset"] == src})
        for src in ["vqa-rad", "roco", "slake"]
    }
    st["clinical"] = {}
    valid = []
    for split in ["test", "valid"]:
        rs = ratings(split)
        for name in ["iiyi", "woundcare"]:
            en = [r for r in rs if r["dataset"] == name and r["lang"] == "en"]
            by = grouped(en, lambda r: candidate(r) + (r["rater_id"],))
            comparisons = Counter()
            for key, subset in by.items():
                v = {r["metric"]: float(r["value"]) for r in subset}
                if any(x not in (0, 0.5, 1) for x in v.values()):
                    comparisons["invalid_panel"] += 1
                    continue
                valid.append((key, v))
                comparisons["panels"] += 1
                comparisons["accuracy_differs_completeness"] += (
                    v["factual-accuracy"] != v["completeness"]
                )
                comparisons["full_overall_below_full_accuracy"] += (
                    v["overall"] == 1 and v["factual-accuracy"] < 1
                )
                comparisons["full_overall_below_full_completeness"] += (
                    v["overall"] == 1 and v["completeness"] < 1
                )
            st["clinical"][name + "_" + split] = comparisons
    st["vizwiz"] = {}
    for split in ["val", "train"]:
        rows = source(split)
        st["vizwiz"][split] = dict(
            unanimous_unanswerable=sum(
                votes(r)["unanswerable"] == 10 and not r["answerable"] for r in rows
            ),
            strong_substantive=sum(
                max(votes(r).values()) >= 8
                and r["answerable"]
                and votes(r)["unanswerable"] == 0
                for r in rows
            ),
            tied_plurality=sum(
                list(votes(r).values()).count(max(votes(r).values())) > 1 for r in rows
            ),
            minority_reference=sum(
                r["answerable"]
                and len(votes(r)) >= 2
                and "unanswerable" not in votes(r)
                and min(votes(r).values()) < max(votes(r).values())
                for r in rows
            ),
        )
    write(STATS / "supplements.json", st)


if __name__ == "__main__":
    audit()
