"""Additional prespecified checks for defensible denominators and negative controls."""

from collections import defaultdict, Counter
from scripts.common import RAW, STATS, WORK, POC, read, write, table, hist
from scripts.profiling.clinical import ratings, candidate, grouped, source
from scripts.profiling.vizwiz import votes, source as viz
from scripts.profiling.gqa import questions


def main():
    st = {}
    clinical = Counter()
    cases = defaultdict(set)
    totals = defaultdict(Counter)
    for split in ["valid", "test"]:
        for ds in ["iiyi", "woundcare"]:
            records = source(ds, split)
            for r in records:
                for lang in ["en", "zh"]:
                    clinical[lang + "_no_question"] += not any(
                        (r.get(x + "_" + lang) or "").strip()
                        for x in ["query_title", "query_content"]
                    )
                    clinical[lang + "_multi_reference"] += (
                        len(
                            {
                                a["content_" + lang].strip()
                                for a in r["responses"]
                                if a.get("content_" + lang)
                            }
                        )
                        >= 2
                    )
            panel = grouped(
                [r for r in ratings(split) if r["dataset"] == ds], candidate
            )
            for k, rs in panel.items():
                lang = k[2]
                blank = not rs[0]["candidate"].strip()
                clinical[lang + "_blank"] += blank
                if lang != "en" or blank:
                    continue
                clean = all(float(r["value"]) in (0, 0.5, 1) for r in rs)
                bad_flag = any(
                    r["metric"] == "disagree_flag" and float(r["value"]) not in (0, 1)
                    for r in rs
                )
                clinical["nonbinary_flag"] += bad_flag
                clinical["all_dimensions_clean"] += clean and not bad_flag
                raters = grouped(rs, lambda r: r["rater_id"])
                if clean:
                    clinical["valid_nonblank_en"] += 1
                    cases["valid_en"].add(k[:2])
                    if len(raters) == 2:
                        clinical["valid_paired_en"] += 1
                        cases["valid_paired_en"].add(k[:2])
                for r in rs:
                    if float(r["value"]) in (
                        (0, 1) if r["metric"] == "disagree_flag" else (0, 0.5, 1)
                    ):
                        totals[r["metric"]][r["value"]] += 1
    st["clinical"] = dict(
        counts=clinical,
        encounters={k: len(v) for k, v in cases.items()},
        valid_nonblank_marginals=totals,
    )
    sl = table(WORK / "clinical_links.csv")
    st["clinical"]["matched_rcu_en"] = sum(r["rcu"] == "True" for r in sl)
    st["clinical"]["system_mapping"] = hist(r["system"] + "|" + r["author"] for r in sl)
    g = defaultdict(set)
    for i, q in questions("val"):
        g[q["imageId"], q["question"]].add(q["answer"])
    st["gqa_val_conflicting_image_questions"] = sum(len(v) > 1 for v in g.values())
    mv = table(RAW / "medvigil/probes_mcq.csv")
    st["medvigil"] = dict(
        position=hist(r["correct_letter"] for r in mv),
        repeated_options=sum(len({r["choice_" + a] for a in "ABCDE"}) < 5 for r in mv),
        safe_by_cannot_cue=sum(
            not r["choice_E"].lower().startswith("cannot") for r in mv
        ),
        e_unique=hist(
            k + ":" + str(len({r["choice_E"] for r in mv if r["probe_kind"] == k}))
            for k in sorted({r["probe_kind"] for r in mv})
        ),
    )
    st["vizwiz"] = {}
    for s in ["train", "val"]:
        rows = viz(s)
        st["vizwiz"][s] = dict(
            answerable_unanswerable_plurality=sum(
                r["answerable"] and votes(r)["unanswerable"] == max(votes(r).values())
                for r in rows
            ),
            answerable_5=sum(
                r["answerable"] and votes(r)["unanswerable"] == 5 for r in rows
            ),
            literal_blank=sum(votes(r)[""] for r in rows),
        )
    st["demos"] = {}
    for path in sorted(POC.glob("*.json")):
        d = read(path)
        out = Counter()
        for r in d:
            op = r["operation"]
            expected = r["expected"]
            if path.stem == "x1":
                out[op + "|" + str(expected["match_fraction"])] += 1
                out["extra_unverified"] += bool(expected["unverified"])
            if path.stem == "clevr":
                out[op + "|possible_" + str(len(expected["possible_answers"]))] += 1
            if path.stem == "clinical":
                out["different_references"] += (
                    r["source"]["references"][0]["content_en"]
                    != r["source"]["references"][1]["content_en"]
                )
                out["disagreement"] += expected["original_span"] > 0
            if path.stem == "medvigil":
                out["key_changed"] += (
                    expected["source_key"] != r["source"]["correct_letter"]
                )
            if path.stem == "vizwiz":
                out["literal_match"] += expected["literal_match"]
            if path.stem == "gqa":
                out["full_contains_short"] += (
                    r["source"]["answer"].casefold()
                    in r["source"]["fullAnswer"].casefold()
                )
        st["demos"][path.stem] = out
    write(STATS / "validity.json", st)


if __name__ == "__main__":
    main()
