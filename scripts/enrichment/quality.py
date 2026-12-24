"""Test actual use of linked annotations. Never convert disagreement to clinical error."""

from collections import Counter, defaultdict
from io import BytesIO
from zipfile import ZipFile
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scripts.common import RAW, STATS, WORK, read, table, write
from scripts.enrichment.images import index, archive, digest
from scripts.profiling.clinical import ratings, grouped, candidate, source


def sector(mask):
    y, x = np.where(mask)
    col = min(2, int(x.mean() / mask.shape[1] * 3))
    row = min(2, int(y.mean() / mask.shape[0] * 3))
    return [
        ["upper-left", "upper-center", "upper-right"],
        ["center-left", "center", "center-right"],
        ["lower-left", "lower-center", "lower-right"],
    ][row][col]


def masks(name, qa):
    with ZipFile(RAW / name / "data.zip") as z:
        boxes = json.loads(
            z.read(
                "Kvasir-SEG/kavsir_bboxes.json"
                if name == "seg"
                else "kvasir-instrument/bboxes.json"
            )
        )
    meta = {r["id"]: r for r in index(name)}
    cnt = Counter(files=len(meta), boxes_table=len(boxes))
    by_hash = defaultdict(set)
    grid = {}
    for path, b in archive(name, "masks"):
        i = Path(path).stem
        r = meta[i]
        arr = np.asarray(Image.open(BytesIO(b)).convert("L")) > 127
        by_hash[r["pixels"]].add(digest(arr.tobytes()))
        grid[i] = sector(arr)
        if i in boxes:
            box = boxes[i]
            cnt["box_id_join"] += 1
            cnt["box_dimension_match"] += (r["w"], r["h"]) == (
                box["width"],
                box["height"],
            )
    cnt["different_mask_same_pixels"] = sum(len(v) > 1 for v in by_hash.values())
    parent = {r["id"]: r for r in index("kvasir")}
    linked = defaultdict(set)
    data = defaultdict(set)
    for r in table(WORK / (name + "_pairs.csv")):
        if r["method"] in ("file", "pixels"):
            linked[parent[r["left"]]["pixels"]].add(r["right"])
    for r in qa:
        h = parent[r["img_id"]]["pixels"]
        if h in linked:
            data[h, r["question"]].add(r["answer"])
    qcount = (
        "How many polyps are in the image?"
        if name == "seg"
        else "How many instrumnets are in the image?"
    )
    qloc = "Where in the image is the instrument?"
    for h, targets in linked.items():
        if len(targets) > 1:
            cnt["skip_multiple_targets"] += 1
            continue
        t = next(iter(targets))
        if t not in boxes:
            continue
        a = data[h, qcount]
        if len(a) == 1 and next(iter(a)).isdigit():
            n = int(next(iter(a)))
            cnt["count_checked"] += 1
            cnt["equal_box_count"] += n == len(boxes[t]["bbox"])
            cnt["zero_count_positive_mask"] += n == 0
        if name == "instrument":
            b = data[h, qloc]
            if len(b) == 1:
                labels = {x.strip() for x in next(iter(b)).split(";")}
                cnt["location_checked"] += 1
                cnt["centroid_in_labels"] += grid[t] in labels
                cnt["none_reported"] += "none" in labels
    return cnt


def clinical():
    out = {}
    for split in ["valid", "test"]:
        for ds in ["iiyi", "woundcare"]:
            blocks = grouped(
                [r for r in ratings(split) if r["lang"] == "en" and r["dataset"] == ds],
                candidate,
            )
            base = read(
                RAW
                / "morqa/baselines"
                / (ds + "_" + split + "-multiref-baselines.json")
            )
            docs = read(RAW / "rcu" / (ds + "_" + split + "_systems.json"))
            q = source(ds, split)
            key = {r["encounter_id"]: r for r in q}
            refs = {(str(r["post_id"]), r["candidate"]): r["responses"] for r in base}
            spans = {
                (str(doc["post_id"]), r["content_en"]): r
                for doc in docs
                for r in doc["responses"]
            }
            tally = Counter()
            eligible = set()
            for k, rs in blocks.items():
                a = rs[0]["candidate"]
                i = k[1]
                post = str(key[i]["post_id"]) if ds == "woundcare" else i
                ref = refs[post, a]
                person = {r["rater_id"] for r in rs}
                tally["rater_code_in_reference"] += bool(
                    person & {x["author_id"] for x in ref}
                )
                tally["response_literal_in_reference"] += any(
                    a == x["content_en"] for x in ref
                )
                r = spans.get((post, a))
                if r is None or not a.strip():
                    continue
                ents = r["annotations"]["content_en"]
                tally["exact_nonblank"] += 1
                if ents and all(
                    a[int(e["start"]) : int(e["end"])] == e["att"].get("text")
                    for e in ents
                ):
                    tally["valid_spans"] += 1
                    if all(
                        float(x["value"]) in (0, 0.5, 1)
                        for x in rs
                        if x["metric"] != "disagree_flag"
                    ):
                        tally["usable_full_panel"] += 1
                        eligible.add(i)
            tally["usable_encounters"] = len(eligible)
            out[ds + "_" + split] = tally
    return out


def main():
    qa = table(WORK / "kvasir_qa.csv")
    results = {n: masks(n, qa) for n in ("seg", "instrument")}
    results["clinical"] = clinical()
    slake = {
        s: {r["img_name"] for r in read(RAW / "slake" / (s + ".json"))}
        for s in ["train", "validation", "test"]
    }
    results["slake_split_overlap"] = {
        i + "-" + j: len(slake[i] & slake[j]) for i in slake for j in slake if i < j
    }
    write(STATS / "linked_quality.json", results)


if __name__ == "__main__":
    main()
