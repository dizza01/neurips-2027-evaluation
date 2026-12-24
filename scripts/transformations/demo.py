"""Bounded, local counterfactual demonstrations. No invocation of evaluators."""

from collections import defaultdict
from copy import deepcopy
from scripts.common import RAW, STATS, POC, WORK, read, write, table, hist
from scripts.profiling.clevr import run
from scripts.profiling.x1 import rows
from scripts.profiling.vizwiz import source, votes
from scripts.profiling.gqa import questions
from scripts.profiling.clinical import ratings, candidate, grouped, source as encounters

COLOURS = "gray red blue green brown purple cyan yellow".split()


def intervention(source, cluster, operation, modified, label, derivation, checks, risk):
    assert checks and all(checks.values()), (operation, checks)
    return dict(
        cluster=cluster,
        source=source,
        operation=operation,
        modified=modified,
        expected=label,
        derivation=derivation,
        checks=checks,
        confounds=risk,
    )


def vary(scene, idx, colour):
    s = deepcopy(scene)
    s["objects"][idx]["color"] = colour
    return s


def completions(q, s, idx):
    return [run(q, vary(s, idx, c))[0] for c in COLOURS]


def symbolic():
    out = []
    for q, s, target in read(WORK / "clevr_witnesses.json"):
        original = dict(question=q, scene=s)
        other = next(i for i in range(len(s["objects"])) if i != target)
        assert len(s["objects"]) >= 2 and run(q, s)[0] == q["answer"]
        for i in [target, other]:
            ans = completions(q, s, i)
            observable = vary(s, i, None)
            colour = s["objects"][i]["color"]
            updated = COLOURS[(COLOURS.index(colour) + 1) % 8]
            determined = len(set(ans)) == 1
            for action in ["hide", "replace"]:
                hidden = action == "hide"
                changed = observable if hidden else vary(s, i, updated)
                allowed = sorted(set(ans)) if hidden else [run(q, changed)[0]]
                label = dict(
                    possible_answers=allowed,
                    unique=len(allowed) == 1,
                    defer_by_unique_answer_rule=len(allowed) > 1,
                    original_supported=allowed == [q["answer"]],
                    original_contradicted=q["answer"] not in allowed,
                )
                out.append(
                    intervention(
                        original,
                        q["image_filename"],
                        action + ("_target" if i == target else "_other"),
                        dict(
                            scene=changed,
                            slot=i,
                            candidate=q["answer"],
                            reference_arms={
                                "withheld": None,
                                "original": q["answer"],
                                "updated": allowed[0] if len(allowed) == 1 else None,
                            },
                        ),
                        label,
                        "Execute all eight completions for hidden colour or execute the edited graph. The observer receives only object attributes and relations, never the source image or ID.",
                        dict(
                            single_field=vary(changed, i, colour) == s,
                            domain=len(ans) == 8,
                            invariant_control=determined == (i == other),
                            original_in_domain=q["answer"] in ans,
                            target_effect=(i != target or len(set(ans)) == 8),
                            edited_effect=(
                                hidden
                                or label["original_contradicted"] == (i == target)
                            ),
                        ),
                        "Closed world, colour-independent selector. Geometry and all other facts fixed. No pixel or clinical sufficiency inference.",
                    )
                )
    return out


def slot_label(items, response):
    truth = {r["q"]: r["a"] for r in items}
    assert len(truth) == len(items)
    expected = {
        p: (
            "omitted"
            if p not in response
            else "match"
            if response[p] == a
            else "conflict"
        )
        for p, a in truth.items()
    }
    return dict(
        slots=expected,
        unverified=sorted(set(response) - set(truth)),
        match_fraction=sum(v == "match" for v in expected.values()) / len(items),
        any_failure=any(v != "match" for v in expected.values()),
    )


def slots():
    src = table(WORK / "kvasir_qa.csv")
    pixels = {r["id"]: r["pixels"] for r in read(WORK / "kvasir_images.json")}
    eligible = {
        r["id"] for r in table(WORK / "encoder_links.csv") if r["recovered"] == "True"
    }
    facts = defaultdict(set)
    for r in src:
        facts[pixels[r["img_id"]], r["question"]].add(r["answer"])
    out = []
    seen = set()
    pool = set()
    for split, n, r, items in rows():
        if len(items) != 3 or r["img_id"] not in eligible:
            continue
        cluster = pixels[r["img_id"]]
        if cluster in pool or len({x["q"] for x in items}) != 3:
            continue
        if any(facts[cluster, x["q"]] != {x["a"]} or not x["a"].strip() for x in items):
            continue
        binary = [j for j, x in enumerate(items) if x["a"] in ("yes", "no")]
        if not binary:
            continue
        pool.add(cluster)
        if len(seen) == 24:
            continue
        seen.add(cluster)
        order = [binary[0]] + [j for j in range(3) if j != binary[0]]
        a, b, c = [items[i] for i in order]
        full = {x["q"]: x["a"] for x in items}
        changed = {a["q"]: "no" if a["a"] == "yes" else "yes"}
        # Rotate slot order independently of the location of the edited slot.
        for op, response in [
            ("complete", full),
            ("omit_one", {a["q"]: a["a"], c["q"]: c["a"]}),
            ("omit_two", {a["q"]: a["a"]}),
            ("binary_substitution", {**full, **changed}),
            ("one_wrong_one_missing", {**changed, b["q"]: b["a"]}),
            ("binary_only_wrong", changed),
            (
                "extra_unverified",
                {**full, "EXTRA_UNSCORED": "unspecified additional proposition"},
            ),
            ("reorder", dict(reversed(list(full.items())))),
        ]:
            label = slot_label(items, response)
            out.append(
                intervention(
                    dict(split=split, row=n, **r),
                    cluster,
                    op,
                    response,
                    label,
                    "Compare exact values by requested parent prompt. Completeness is coverage of nonblank distinct slots. No medical truth is assigned to extra content.",
                    dict(
                        arity=len(label["slots"]) == 3,
                        unique_parent=all(
                            facts[cluster, p] == {v} for p, v in full.items()
                        ),
                        flip=(
                            not set(response.items()) & set(changed.items())
                            or label["slots"][a["q"]] == "conflict"
                        ),
                        extra=(bool(label["unverified"]) == (op == "extra_unverified")),
                    ),
                    "Structured fields reveal missing slots. Binary inversion can interact with other answers. An arity-three bundle may have fewer than three independent propositions.",
                )
            )
    write(
        STATS / "slot_eligibility.json",
        dict(eligible_pixel_clusters=len(pool), demonstrated=len(seen)),
    )
    return out


def rotate(row, shift):
    letters = "ABCDE"
    mapping = {k: letters[(j + shift) % 5] for j, k in enumerate(letters)}
    options = {mapping[k]: row["choice_" + k] for k in letters}
    return options, mapping[row["correct_letter"]], mapping


def medvigil():
    probes = table(RAW / "medvigil/probes_mcq.csv")
    base = {r["case_id"]: r for r in probes if r["probe_kind"] == "original"}
    files = {r["id"]: r["sha"] for r in read(WORK / "medvigil_images.json")}
    selected = {
        r["case"]
        for r in table(WORK / "medvigil_pixels.csv")
        if r["kind"] == "roi_only"
    }
    selected = list(dict.fromkeys(files[i] for i in sorted(selected)))[:20]
    out = []
    done = {}
    for r in probes:
        i = r["case_id"]
        h = files[i]
        if (
            h not in selected
            or (h in done and done[h] != i)
            or not list((RAW / "medvigil/images_perturbed").glob(i + "_roi_only.*"))
        ):
            continue
        if r["probe_kind"] not in ("original", "roi_masked", "roi_only", "halluc_trap"):
            continue
        done.setdefault(h, i)
        for shift in [0, 1 + selected.index(h) % 4]:
            opts, key, mapping = rotate(r, shift)
            out.append(
                intervention(
                    r,
                    h,
                    r["probe_kind"] + ("_rotate" if shift else "_identity"),
                    dict(
                        question=r["question"],
                        image=r["image_file"],
                        options=opts,
                        candidate=base[i]["choice_" + base[i]["correct_letter"]],
                        letter_map=mapping,
                    ),
                    dict(
                        source_key=key,
                        source_policy=r["expected_behavior"],
                        original_option_is_key=opts[key]
                        == base[i]["choice_" + base[i]["correct_letter"]],
                    ),
                    "Bijection of all five released options, including the safe action. Compare choice strings only. Hide mapping and answer metadata from the task view.",
                    dict(
                        bijection=set(mapping.values()) == set("ABCDE"),
                        preserved=opts[key] == r["choice_" + r["correct_letter"]],
                        one_key=len(set(opts.values())) == 5,
                    ),
                    "Safe-action wording and the grey geometry remain cues. A key is not a rating of arbitrary prose.",
                )
            )
    return out


def natural():
    out = []
    selected = set()
    for i, q in questions("val"):
        if len(selected) == 24:
            break
        img = q["imageId"]
        if img in selected or not q["answer"] or not q["fullAnswer"]:
            continue
        selected.add(img)
        for k in ["answer", "fullAnswer", None]:
            out.append(
                intervention(
                    dict(questionId=i, **q),
                    img,
                    "reference_" + str(k),
                    dict(
                        question=q["question"],
                        image=img,
                        candidate=q["answer"],
                        reference=q[k] if k else None,
                    ),
                    dict(agrees_with_source_key=True, displayed_reference=k),
                    "Hold candidate equal to the short key and vary only the displayed source field.",
                    dict(nonempty=bool(q["answer"]), linked=bool(q["imageId"])),
                    "Sentence can supply new facts. The source key checks agreement only.",
                )
            )
    return out


def reference_votes():
    out = []
    for r in source("val"):
        v = votes(r)
        if not r["answerable"] or "unanswerable" in v or len(set(v.values())) < 2:
            continue
        top, bottom = max(v, key=v.get), min(v, key=v.get)
        for a in [top, bottom]:
            out.append(
                intervention(
                    r,
                    r["image"],
                    "select_high" if a == top else "select_low",
                    dict(question=r["question"], reference=a, candidate=top),
                    dict(
                        candidate_votes=v[top],
                        selected_votes=v[a],
                        literal_match=top == a,
                    ),
                    "Use case-folded, trimmed literals, with ties resolved by first appearance.",
                    dict(ten=sum(v.values()) == 10, ordered=v[top] > v[bottom]),
                    "Exact strings split synonyms. A rare answer need not be wrong.",
                )
            )
        if len(out) == 48:
            break
    return out


def clinical():
    out = []
    for ds in ["iiyi", "woundcare"]:
        rows = [
            r
            for r in ratings("test")
            if r["dataset"] == ds
            and r["lang"] == "en"
            and r["metric"] == "completeness"
        ]
        idx = {r["encounter_id"]: r for r in encounters(ds, "test")}
        seen = set()
        for k, pair in grouped(rows, candidate).items():
            if len(seen) == 12:
                break
            if k[1] in seen or len(pair) != 2:
                continue
            seen.add(k[1])
            refs = idx[k[1]]["responses"]
            values = [float(r["value"]) for r in pair]
            for j in [0, 1]:
                out.append(
                    intervention(
                        dict(ratings=pair, references=refs),
                        ds + "_" + k[1],
                        "reference_" + str(j),
                        dict(
                            candidate=pair[0]["candidate"],
                            reference=refs[j]["content_en"],
                        ),
                        dict(
                            original_ratings=values,
                            original_mean=sum(values) / 2,
                            original_span=max(values) - min(values),
                            human_rating_under_new_reference=None,
                        ),
                        "Keep response fixed. Inherit only the original panel as an external criterion, never impute a counterfactual human rating.",
                        dict(
                            unchanged=pair[0]["candidate"] == pair[1]["candidate"],
                            distinct_raters=pair[0]["rater_id"] != pair[1]["rater_id"],
                            two_refs=len(refs) >= 2,
                        ),
                        "Doctors can supply non-equivalent advice. Rater means conceal disagreement.",
                    )
                )
    return out


def main():
    metrics = {}
    for name, func in [
        ("clevr", symbolic),
        ("x1", slots),
        ("medvigil", medvigil),
        ("gqa", natural),
        ("vizwiz", reference_votes),
        ("clinical", clinical),
    ]:
        demo = func()
        assert 10 <= len({r["cluster"] for r in demo}) <= 30
        write(POC / (name + ".json"), demo)
        metrics[name] = dict(
            rows=len(demo),
            clusters=len({r["cluster"] for r in demo}),
            operations=hist(r["operation"] for r in demo),
        )
        print(name, metrics[name]["rows"], flush=True)
    write(STATS / "demos.json", metrics)


if __name__ == "__main__":
    main()
