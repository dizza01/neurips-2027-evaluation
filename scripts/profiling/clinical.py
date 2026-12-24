"""Join separately released clinical tables conservatively. No use of answer similarity."""

from collections import defaultdict, Counter
from zipfile import ZipFile
from pathlib import Path
from scripts.common import (
    RAW,
    WORK,
    STATS,
    Fields,
    Sample,
    read,
    write,
    hist,
    table,
    export,
)


def candidate(r):
    return r["dataset"], r["encounter_id"], r["lang"], r["candidate_author_id"]


def exact(r):
    return r["dataset"], r["encounter_id"], r["lang"], r["candidate"]


def grouped(rows, key):
    d = defaultdict(list)
    for r in rows:
        d[key(r)].append(r)
    return d


def source(dataset, split):
    if dataset == "iiyi":
        f = "valid_ht_v2" if split == "valid" else "test_ht_spanishtestsetcorrected"
        return read(RAW / "derma" / (f + ".json"))
    return [r for r in read(RAW / "wound/woundcarevqa.json") if r["split"] == split]


def ratings(split):
    return table(RAW / "mediqa" / ("mediqa-eval-2026-" + split + ".csv"))


def agreement(groups):
    pairs = []
    for rs in groups.values():
        if len({r["rater_id"] for r in rs}) == len(rs) == 2:
            a, b = sorted(rs, key=lambda r: r["rater_id"])
            domain = (0, 1) if a["metric"] == "disagree_flag" else (0, 0.5, 1)
            if all(float(y["value"]) in domain for y in [a, b]):
                pairs.append((float(a["value"]), float(b["value"])))
    return dict(
        pairs=len(pairs),
        equal=sum(a == b for a, b in pairs),
        opposite=sum(abs(a - b) == 1 for a, b in pairs),
        exact_fraction=round(sum(a == b for a, b in pairs) / len(pairs), 4)
        if pairs
        else None,
    )


def profile():
    fields = Fields("clinical")
    sample = Sample()
    stats = {}
    crosswalk = []
    other = {}
    for p in sorted((RAW / "morqa").glob("*/*.json")):
        if p.parent.name in ("en", "zh"):
            rows = read(p)
            other[p.name] = dict(
                rows=len(rows),
                encounters=len({r.get("encounter_id", r.get("post_id")) for r in rows}),
                labels=hist(r.get("metric") for r in rows),
                nonblank_comments=sum(bool(r.get("comment")) for r in rows),
            )
            for r in rows:
                fields.add("comments" if "comment" in r else "morqa", r)
        if p.parent.name == "baselines":
            for r in read(p):
                fields.add("baseline", r)
    stats["morqa_files"] = other
    comments = read(RAW / "morqa/en/ratings_comments_human.json")
    for split in ["valid", "test"]:
        rows = ratings(split)
        for r in rows:
            fields.add("rating", r)
        if split == "test":
            blank = table(RAW / "mediqa/mediqa-eval-2026-test-inputonly.csv")
            stats["input_only"] = dict(
                rows=len(blank),
                values=hist(r["value"] for r in blank),
                aligned=sum(
                    all(r[k] == s[k] for k in r if k != "value")
                    for r, s in zip(rows, blank)
                ),
            )
        stats[split] = {}
        for dataset in ["iiyi", "woundcare"]:
            sub = [r for r in rows if r["dataset"] == dataset]
            key = dataset + "_" + split
            upstream = source(dataset, split)
            idx = {r["encounter_id"]: r for r in upstream}
            files = set()
            if dataset == "woundcare":
                with ZipFile(RAW / "wound" / ("images_" + split + ".zip")) as z:
                    files = {Path(f).name for f in z.namelist()}
            for r in upstream:
                fields.add(dataset, r)
                for ref in r["responses"]:
                    fields.add(dataset + "_reference", ref)
            ids = {s["encounter_id"] for s in sub}
            imgs = [i for r in upstream for i in r["image_ids"]]
            queries = {idx[i]["query_content_en"] for i in ids if i in idx}
            refcount = [len(r["responses"]) for r in upstream]
            st = stats[split][dataset] = dict(
                rows=len(sub),
                encounters=len(ids),
                source_rows=len(idx),
                unmatched=len(ids - set(idx)),
                query_texts=len(queries),
                images=len(set(imgs)),
                images_per_case=hist(len(r["image_ids"]) for r in upstream),
                wound_images_in_zip=len(set(imgs) & files) if files else None,
                refs=sum(refcount),
                refs_per_case=hist(refcount),
                comments=sum(
                    r["dataset"] == dataset
                    and r["split"] == split
                    and bool(r["comment"])
                    for r in comments
                ),
            )
            if dataset == "woundcare":
                st["wound_type"] = hist(str(r["wound_type"]) for r in upstream)
            else:
                ext = read(RAW / "derma" / (key + "_extension.json"))
                st["extension_ids"] = len(ids & {i["encounter_id"] for i in ext})
            rcu = {}
            for typ in ["systems", "gold"]:
                rc = read(RAW / "rcu" / (key + "_" + typ + ".json"))
                counts = Counter()
                labels = Counter()
                for doc in rc:
                    fields.add("rcu_document", doc)
                    for qspans in doc["annotations"].values():
                        for qs in qspans:
                            fields.add("rcu_question_span", qs)
                            fields.add("rcu_question_attributes", qs["att"])
                    for x in doc["responses"]:
                        fields.add("rcu_response", x)
                        counts["responses"] += 1
                        if typ == "systems":
                            rcu[str(doc["post_id"]), x["content_en"]] = x
                        spans = x["annotations"].get("content_en", [])
                        counts["with_span"] += bool(spans)
                        for s in spans:
                            fields.add("rcu_span", s)
                            fields.add("rcu_attributes", s["att"])
                            labels[s["label"]] += 1
                            counts["offset_mismatch"] += x["content_en"][
                                int(s["start"]) : int(s["end"])
                            ] != s["att"].get("text")
                st["rcu_" + typ] = dict(counts=counts, labels=labels, documents=len(rc))
            for lang in ["en", "zh"]:
                selected = [r for r in sub if r["lang"] == lang]
                suffix = "-zh" if lang == "zh" else ""
                base = read(
                    RAW
                    / "morqa/baselines"
                    / (key + "-multiref-baselines" + suffix + ".json")
                )
                mr = read(
                    RAW / "morqa" / lang / (key + "_ratings_human" + suffix + ".json")
                )
                mrs = grouped(mr, lambda r: (r["encounter_id"], r["system_input"]))
                author = defaultdict(set)
                for r in mr:
                    if "_##" in r["author_id"]:
                        author[(r["encounter_id"], r["system_input"])].add(
                            r["author_id"]
                        )
                base_map = grouped(base, lambda r: (str(r["post_id"]), r["candidate"]))
                candidates = grouped(selected, candidate)
                by_metric = grouped(selected, lambda r: r["metric"])
                exact_count = Counter()
                distribution = {}
                for metric, values in by_metric.items():
                    distribution[metric] = dict(
                        values=hist(r["value"] for r in values),
                        agreement=agreement(grouped(values, candidate)),
                    )
                response_refs = []
                for (_, enc, _, aid), ratingset in candidates.items():
                    r = ratingset[0]
                    z = idx.get(enc, {})
                    post = enc if dataset == "iiyi" else str(z.get("post_id"))
                    bm = base_map.get((post, r["candidate"]), [])
                    siblings = mrs.get((enc, r["candidate"]), [])
                    systems = author[enc, r["candidate"]]
                    exact_count["unique_morqa_system"] += len(systems) == 1
                    exact_count["ambiguous_system"] += len(systems) > 1
                    exact_count["any_morqa_response"] += bool(siblings)
                    exact_count["exact_baseline"] += len(bm) == 1
                    if len(bm) == 1:
                        response_refs.append(len(bm[0]["responses"]))
                    rc = rcu.get((post, r["candidate"])) if lang == "en" else None
                    exact_count["exact_rcu"] += rc is not None
                    exact_count["rcu_trimmed"] += lang == "en" and any(
                        p == post and txt.strip() == r["candidate"].strip()
                        for p, txt in rcu
                    )
                    exact_count["changed_text_within_system"] += (
                        len({a["candidate"] for a in ratingset}) != 1
                    )
                    for a in ratingset:
                        matches = [
                            b
                            for b in siblings
                            if b["author_metric"] == a["rater_id"]
                            and b["metric"] == a["metric"]
                            and b["author_id"] in systems
                        ]
                        exact_count["matched_score"] += len(matches) == 1 and float(
                            matches[0]["value"]
                        ) == float(a["value"])
                    crosswalk.append(
                        dict(
                            split=split,
                            dataset=dataset,
                            lang=lang,
                            encounter=enc,
                            system=aid,
                            matches=len(systems),
                            author=next(iter(systems)) if len(systems) == 1 else "",
                            baseline=len(bm),
                            rcu=rc is not None,
                        )
                    )
                    if lang == "en":
                        pair = [a for a in ratingset if a["metric"] == "completeness"]
                        strata = (
                            "single"
                            if len(pair) < 2
                            else (
                                "agree"
                                if pair[0]["value"] == pair[1]["value"]
                                else "disagree"
                            )
                        )
                    else:
                        strata = "single"
                    # Exclude personal metadata and post URLs from the inspection copy.
                    sample.add(
                        (dataset, split, lang, strata),
                        dataset + "_" + enc,
                        dict(
                            split=split,
                            question=z.get("query_content_" + lang),
                            image_ids=z.get("image_ids"),
                            refs=[
                                u.get("content_" + lang) for u in z.get("responses", [])
                            ],
                            response=r["candidate"],
                            system=aid,
                            ratings=[
                                [x["rater_id"], x["metric"], x["value"]]
                                for x in ratingset
                            ],
                            units=rc.get("annotations") if rc else None,
                        ),
                    )
                st[lang] = dict(
                    n=len(selected),
                    systems=len(candidates),
                    responses_per_case=hist(Counter(k[1] for k in candidates).values()),
                    duplicate_keys=len(selected)
                    - len(
                        {candidate(r) + (r["metric"], r["rater_id"]) for r in selected}
                    ),
                    raters_per_response=hist(
                        len({r["rater_id"] for r in v}) for v in candidates.values()
                    ),
                    reference_count_in_matched_baselines=hist(response_refs),
                    matches=exact_count,
                    metrics=distribution,
                )
    stats["split_encounter_overlap"] = len(
        set((r["dataset"], r["encounter_id"]) for r in ratings("test"))
        & set((r["dataset"], r["encounter_id"]) for r in ratings("valid"))
    )
    old, new = [
        read(RAW / "morqa/en" / ("iiyi_test_ratings_human" + s + ".json"))
        for s in ("", "_v2")
    ]
    stats["version_differences"] = dict(
        changed=sum(x != y for x, y in zip(old, new)),
        only_value=sum(
            x != y and all(x[k] == y[k] for k in x if k != "value")
            for x, y in zip(old, new)
        ),
        invalid_old=sum(float(r["value"]) not in [0, 0.5, 1] for r in old),
        invalid_new=sum(float(r["value"]) not in [0, 0.5, 1] for r in new),
    )
    export(WORK / "clinical_links.csv", crosswalk)
    fields.save()
    sample.save("clinical", 26)
    write(STATS / "clinical.json", stats)


if __name__ == "__main__":
    profile()
