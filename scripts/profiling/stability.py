"""Observed sensitivity of archived score vectors to reduction. No scoring model is loaded."""

from collections import Counter, defaultdict
from statistics import mean
from scripts.common import RAW, STATS, read, write
from scripts.profiling.clinical import candidate, grouped, ratings, source


def winners(v):
    return {k for k, x in v.items() if x == max(v.values())}


def reductions(vectors):
    bymean = winners({k: mean(a) for k, a in vectors.items()})
    bymax = winners({k: max(a) for k, a in vectors.items()})
    return dict(
        set_changed=bymean != bymax,
        strict_flip=(len(bymean) == len(bymax) == 1 and bymean != bymax),
        tied=bool(len(bymean) > 1 or len(bymax) > 1),
    )


def main():
    out = {}
    for split in ["valid", "test"]:
        panel = grouped([r for r in ratings(split) if r["lang"] == "en"], candidate)
        for ds in ["iiyi", "woundcare"]:
            key = ds + "_" + split
            refs = grouped(
                read(RAW / "morqa/baselines" / (key + "-multiref-baselines.json")),
                lambda r: (str(r["post_id"]), r["candidate"]),
            )
            counts = Counter()
            for z in source(ds, split):
                enc = z["encounter_id"]
                post = enc if ds == "iiyi" else z["post_id"]
                trials = {k[-1]: p for k, p in panel.items() if k[:2] == (ds, enc)}
                counts["encounters"] += 1
                if len(trials) != 3 or not all(
                    p[0]["candidate"].strip() for p in trials.values()
                ):
                    counts["incomplete"] += 1
                    continue
                base = {}
                for i, rs in trials.items():
                    found = refs[str(post), rs[0]["candidate"]]
                    assert len(found) == 1
                    base[i] = found[0]
                counts["identical_reference_lists"] += (
                    len({str(r["responses"]) for r in base.values()}) == 1
                )
                for metric in ["bertscore", "bleurt20"]:
                    vectors = {
                        i: [v["f1"] if metric == "bertscore" else v for v in r[metric]]
                        for i, r in base.items()
                    }
                    if any(
                        len(vectors[i]) != len(base[i]["responses"])
                        or len(vectors[i]) < 2
                        for i in base
                    ):
                        counts[metric + "_unaligned"] += 1
                        continue
                    counts[metric + "_n"] += 1
                    for k, v in reductions(vectors).items():
                        counts[metric + "_" + k] += v
                for m in ["completeness", "factual-accuracy", "overall"]:
                    raters = defaultdict(dict)
                    for i, rs in trials.items():
                        for r in rs:
                            if r["metric"] == m and float(r["value"]) in (0, 0.5, 1):
                                raters[r["rater_id"]][i] = float(r["value"])
                    if len(raters) == 2 and all(len(x) == 3 for x in raters.values()):
                        a, b = [winners(x) for x in raters.values()]
                        counts[m + "_paired"] += 1
                        counts[m + "_disjoint"] += a.isdisjoint(b)
                        counts[m + "_different_top_set"] += a != b
            out[key] = counts
    write(STATS / "stability.json", out)


if __name__ == "__main__":
    main()
