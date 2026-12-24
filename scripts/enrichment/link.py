"""Separate byte, pixel, encoder and approximate matches. Retain all ties, never resolve by row order."""

from collections import defaultdict, Counter
from zipfile import ZipFile
import numpy as np
from scripts.common import RAW, WORK, STATS, write, table, export, hist, summary
from scripts.enrichment.images import index
from scripts.profiling.x1 import rows


def invert(rows, key):
    ans = defaultdict(list)
    for r in rows:
        ans[r[key]].append(r)
    return ans


def lookup(left, right, name):
    # phash and dhash both 64 bits. Distances are descriptive, never probabilities.
    lut = (
        np.unpackbits(np.arange(256, dtype=np.uint8)[:, None], axis=1)
        .sum(1)
        .astype("uint8")
    )
    signatures = np.array([int(r["ph"], 16) for r in right], dtype=np.uint64)
    files, pixels = invert(right, "sha"), invert(right, "pixels")
    exact = Counter()
    links = []
    pairs = []
    target = Counter()
    for r in left:
        candidates = files.get(r["sha"]) or pixels.get(r["pixels"])
        how = "file" if files.get(r["sha"]) else "pixels"
        if not candidates:
            how = "approx"
            distance = lut[
                (signatures ^ np.uint64(int(r["ph"], 16))).view(np.uint8).reshape(-1, 8)
            ].sum(1)
            candidates = [
                right[i]
                for i in np.where(distance <= 6)[0]
                if abs(r["w"] * right[i]["h"] / (r["h"] * right[i]["w"]) - 1) < 0.01
                and bin(int(r["dh"], 16) ^ int(right[i]["dh"], 16)).count("1") <= 6
            ]
        n = len(candidates)
        for c in candidates:
            pd = bin(int(c["ph"], 16) ^ int(r["ph"], 16)).count("1")
            dd = bin(int(c["dh"], 16) ^ int(r["dh"], 16)).count("1")
            pairs.append(
                dict(
                    left=r["id"],
                    right=c["id"],
                    method=how,
                    multiplicity=n,
                    phash=pd,
                    dhash=dd,
                    similarity=1 - (pd + dd) / 128,
                    dimensions_equal=(r["w"], r["h"]) == (c["w"], c["h"]),
                )
            )
            target[c["id"]] += 1
        outcome = "unmatched" if not n else how + ("_multi" if n > 1 else "_one")
        exact[outcome] += 1
        links.append(dict(id=r["id"], source=r.get("source"), outcome=outcome))
    export(WORK / (name + "_pairs.csv"), pairs)
    by_source = Counter((r["source"], r["outcome"]) for r in links)
    return dict(
        left=len(left),
        right=len(right),
        results=exact,
        by_source={str(k): v for k, v in by_source.items()},
        hit_target=len(target),
        multi_target=sum(n > 1 for n in target.values()),
        filename_overlap=len({r["id"] for r in left} & {r["id"] for r in right}),
        one_to_one=sum(p["multiplicity"] == target[p["right"]] == 1 for p in pairs),
        dimension_mismatch=sum(not r["dimensions_equal"] for r in pairs),
        edges=len(pairs),
        matched_unique_pixel_hashes=len(
            {
                r["pixels"]
                for r, link in zip(left, links)
                if link["outcome"] != "unmatched"
            }
        ),
    )


def coverage(k, masksets):
    verified = {
        r["id"] for r in table(WORK / "encoder_links.csv") if r["recovered"] == "True"
    }
    labels = {r["id"]: r for r in k}
    byset = {key: invert(data, "pixels") for key, data in masksets.items()}
    links = {}
    for i, r in labels.items():
        links[i] = {
            key: targets.get(r["pixels"], []) if i in verified else []
            for key, targets in byset.items()
        }
    counts = defaultdict(Counter)
    unique = defaultdict(set)
    qa = table(WORK / "kvasir_qa.csv")
    original = {(r["img_id"], r["question"], r["answer"]) for r in qa}
    facts = defaultdict(set)
    for i, q, a in original:
        facts[i, q].add(a)
    atomic = Counter()
    splits = defaultdict(set)
    for split, _, r, a in rows():
        i = r["img_id"]
        c = labels[i]["source"]
        splits[split].add(i)
        keys = [
            ("all", "all"),
            ("source", c),
            ("complexity", str(len(a))),
            ("split", split),
        ]
        keys += [("class", v) for v in sorted(set(r["question_class"]))]
        for x in a:
            atomic["components"] += 1
            atomic["parent_exact"] += (i, x["q"], x["a"]) in original
            atomic["no_parent_prompt"] += (i, x["q"]) not in facts
            atomic["parent_unique_exact"] += facts.get((i, x["q"])) == {x["a"]}
        for group in keys:
            t = counts[group]
            t["rows"] += 1
            unique[group].add(i)
            for key, vals in links[i].items():
                t[key + "_exact"] += bool(vals)
                t[key + "_single"] += len(vals) == 1
                t[key + "_multi"] += len(vals) > 1
                topic = {
                    "seg": {"polyp_type", "polyp_count", "polyp_size"},
                    "instrument": {
                        "instrument_count",
                        "instrument_location",
                        "instrument_presence",
                    },
                }.get(key, set())
                if topic:
                    t[key + "_topic"] += bool(
                        vals and topic.intersection(r["question_class"])
                    )
    out = []
    for g, t in sorted(counts.items()):
        ids = unique[g]
        out.append(
            dict(
                group=g[0],
                level=g[1],
                ids=len(ids),
                pixels=len({labels[i]["pixels"] for i in ids}),
                **{
                    key + "_ids": sum(bool(links[i][key]) for i in ids) for key in byset
                },
                **{
                    key + "_pixels": len(
                        {labels[i]["pixels"] for i in ids if links[i][key]}
                    )
                    for key in byset
                },
                **t,
            )
        )
    export(STATS / "coverage.csv", out)
    leak = {}
    with ZipFile(RAW / "instrument/data.zip") as z:
        source_split = {
            s: set(z.read("kvasir-instrument/" + s + ".txt").decode().splitlines())
            for s in ["train", "test"]
        }
    for a, ids in splits.items():
        for b, s in source_split.items():
            leak[a + " x instrument " + b] = sum(
                any(x["id"] in s for x in links[i]["instrument"]) for i in ids
            )
    write(
        STATS / "parent.json",
        dict(
            rows=len(qa),
            unique_triples=len(original),
            unique_image_prompts=len(facts),
            conflicting=sum(len(v) > 1 for v in facts.values()),
            atomic=atomic,
            by_source=hist(r["source"] for r in qa),
            mask_split=leak,
            source_split_intersection=len(set.intersection(*source_split.values())),
        ),
    )


def main(hyper=True):
    k = index("kvasir")
    masks = {n: index(n) for n in ["seg", "instrument"] + (["hyper"] if hyper else [])}
    findings = {}
    for n, data in masks.items():
        findings[n] = lookup(k, data, n)
        if n != "hyper":
            findings[n].update(
                mask=sum(o["mask"] for o in data),
                aligned=sum(o["aligned"] for o in data),
                empty=sum(o["foreground"] == 0 for o in data),
                area=summary(o["foreground"] for o in data if o["mask"]),
            )
    findings["x1_sample"] = lookup(index("x1"), k, "x1_sample")
    same = {r["id"]: r for r in k}
    cmp = Counter()
    for a in index("x1"):
        b = same[a["id"]]
        cmp["equal_size"] += (a["w"], a["h"]) == (b["w"], b["h"])
        cmp["within_threshold"] += all(
            bin(int(a[f], 16) ^ int(b[f], 16)).count("1") <= 6 for f in ["ph", "dh"]
        )
    findings["x1_sample"]["same_id"] = cmp
    findings["medvigil_slake"] = lookup(
        index("medvigil"), index("slake"), "medvigil_slake"
    )
    write(STATS / "joins.json", findings)
    coverage(k, masks)


if __name__ == "__main__":
    import sys

    main("--partial" not in sys.argv)
