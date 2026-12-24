import json
from collections import Counter, defaultdict
import pyarrow.parquet as pq
from scripts.common import (
    RAW,
    STATS,
    WORK,
    Fields,
    Sample,
    read,
    write,
    summary,
    export,
)


def rows():
    for p in sorted((RAW / "x1/data").glob("*.parquet")):
        split = p.stem.split("-")[0]
        idx = 0
        for batch in pq.ParquetFile(p).iter_batches(2048):
            for r in batch.to_pylist():
                yield split, idx, r, json.loads(r["original"])
                idx += 1


def profile():
    stats, qs, qa, atoms, images, whole, combos = {}, {}, {}, {}, {}, {}, {}
    fields = Fields("x1")
    sample = Sample()
    facts = defaultdict(set)
    cats = defaultdict(set)
    counts = Counter()
    possible = defaultdict(set)
    cls = Counter()
    classmap = defaultdict(Counter)
    for split, idx, r, a in rows():
        if split not in stats:
            stats[split] = Counter()
            (
                qs[split],
                qa[split],
                atoms[split],
                images[split],
                whole[split],
                combos[split],
            ) = set(), set(), set(), Counter(), set(), set()
        f = stats[split]
        i = r["img_id"]
        images[split][i] += 1
        fields.add("qa", r)
        qs[split].add(r["question"])
        qa[split].add((i, r["question"]))
        whole[split].add(hash(str(r)))
        k = len(a)
        f["rows"] += 1
        f["arity_" + str(k)] += 1
        f["arity_mismatch"] += k != r["complexity"]
        f["class_length_mismatch"] += k != len(r["question_class"])
        f["image_url_mismatch"] += not r["image"].endswith("/" + i + ".jpg")
        f["repeated_prompt_within_row"] += len({x["q"] for x in a}) < k
        f["blank_component"] += any(not x["a"].strip() or not x["q"].strip() for x in a)
        f["yes_no_components"] += sum(x["a"].lower() in ("yes", "no") for x in a)
        f["multi_value_components"] += sum(";" in x["a"] for x in a)
        f["atomic_occurrences"] += k
        cls.update(r["question_class"])
        combos[split].add((i, tuple(sorted((x["q"], x["a"]) for x in a))))
        counts[i] += 1
        for x, c in zip(a, r["question_class"]):
            fields.add("original[]", x)
            facts[i, x["q"]].add(x["a"])
            cats[i].add(c)
            classmap[x["q"]][c] += 1
            atoms[split].add((i, x["q"], x["a"]))
        sample.add(
            (
                split,
                k,
                "binary"
                if any(x["a"].lower() in ("yes", "no") for x in a)
                else "other",
            ),
            i,
            dict(row_index=idx, **r),
        )
    for s, f in stats.items():
        f.update(
            images=len(images[s]),
            unique_questions=len(qs[s]),
            unique_image_prompts=len(qa[s]),
            exact_duplicate_excess=f["rows"] - len(whole[s]),
            unique_components=len(atoms[s]),
            unordered_bundles=len(combos[s]),
        )
        f["per_image"] = summary(images[s].values())
    tree = read(RAW / "x1/tree.json")
    byname = {x["path"].split("/")[-1].split(".")[0]: x["lfs"]["oid"] for x in tree}

    def shas(s):
        return {byname[i] for i in images[s] if i in byname}

    overlap = {
        k: len(set(data["train"]) & set(data["test"]))
        for k, data in [
            ("images", images),
            ("prompts", qs),
            ("image_prompt", qa),
            ("atoms", atoms),
            ("rows", whole),
            ("bundles", combos),
        ]
    }
    overlap["file_sha256"] = len(shas("train") & shas("test"))
    for s, _, r, a in rows():
        i = r["img_id"]
        if len(set(x["q"] for x in a)) == len(a) and all(
            x["a"].strip() and len(facts[i, x["q"]]) == 1 for x in a
        ):
            possible[str(len(a))].add(i)
            if len(a) == 3 and any(x["a"].lower() in ("yes", "no") for x in a):
                possible["triple_with_binary"].add(i)
    export(
        WORK / "x1_class_map.csv",
        [dict(prompt=q, classes=dict(v)) for q, v in classmap.items()],
    )
    write(
        STATS / "x1.json",
        dict(
            splits=stats,
            overlap=overlap,
            images=len(counts),
            per_image=summary(counts.values()),
            image_files=len(tree),
            file_hashes=len(set(byname.values())),
            orphan_images=len(set(byname) - set(counts)),
            missing_files=len(set(counts) - set(byname)),
            atomic_prompts=len(classmap),
            atomic_image_prompts=len(facts),
            conflicting=len([1 for v in facts.values() if len(v) > 1]),
            distinct_classes=cls,
            unique_filled_unconflicted_prompts_by_arity_images={
                k: len(v) for k, v in possible.items()
            },
        ),
    )
    fields.save()
    sample.save("x1")


if __name__ == "__main__":
    profile()
