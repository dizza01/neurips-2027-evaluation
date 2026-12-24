"""Stream split files. Check grounded word pointers and actual availability of linked questions."""

from collections import Counter, defaultdict
from zipfile import ZipFile
import ijson
from scripts.common import RAW, WORK, STATS, Sample, Fields, summary, write, read

ROOT = RAW / "gqa"


def questions(split):
    with (ROOT / (split + "_balanced_questions.json")).open("rb") as f:
        yield from ijson.kvitems(f, "", use_float=True)


def profile(split):
    fields = Fields("gqa_" + split)
    sample = Sample()
    scenes = {}
    c = Counter()
    attr = Counter()
    rel = Counter()
    with (
        ZipFile(ROOT / "sceneGraphs.zip") as z,
        z.open(split + "_sceneGraphs.json") as f,
    ):
        for i, s in ijson.kvitems(f, "", use_float=True):
            fields.add("scene", dict(imageId=i, **s))
            objects = s["objects"]
            scenes[i] = set(objects)
            for k, r in objects.items():
                fields.add("object", dict(objectId=k, **r))
                c["objects"] += 1
                c["no_attributes"] += not r["attributes"]
                attr.update(r["attributes"])
                c["bad_box"] += (
                    min(r["w"], r["h"]) <= 0
                    or min(r["x"], r["y"]) < 0
                    or r["x"] + r["w"] > s["width"]
                    or r["y"] + r["h"] > s["height"]
                )
                for e in r["relations"]:
                    rel[e["name"]] += 1
                    fields.add("relations[]", e)
                    c["dangling_relation"] += e["object"] not in objects
    print(split, len(scenes), c, flush=True)
    lengths, images, struct, sem, detail, ops, answers = [Counter() for _ in range(7)]
    texts, pairs = set(), set()
    edges = defaultdict(list)
    refs = {}
    for key, q in questions(split):
        c["questions"] += 1
        i = q["imageId"]
        refs[key] = (i, q["answer"])
        images[i] += 1
        texts.add(hash(q["question"]))
        pairs.add(hash((i, q["question"])))
        struct[q["types"]["structural"]] += 1
        sem[q["types"]["semantic"]] += 1
        detail[q["types"]["detailed"]] += 1
        answers[q["answer"]] += 1
        lengths[len(q["semantic"])] += 1
        if split == "val":
            sample.add(
                (q["types"]["structural"], len(q["semantic"]) > 3), i, dict(id=key, **q)
            )
            fields.add("question", dict(questionId=key, **q))
            for sub in ["types", "groups", "annotations"]:
                fields.add(sub, q[sub])
        c["missing_scene"] += i not in scenes
        c["empty_short"] += not q["answer"]
        c["empty_full"] += not q["fullAnswer"]
        c["same_reference"] += q["answer"] == q["fullAnswer"]
        c["short_substring"] += q["answer"].casefold() in q["fullAnswer"].casefold()
        for j, step in enumerate(q["semantic"]):
            if split == "val":
                fields.add("semantic[]", step)
            ops[step["operation"]] += 1
            c["invalid_dependency"] += any(
                u >= j or u < 0 for u in step["dependencies"]
            )
        for part, spans in q["annotations"].items():
            c[part + "_with_pointer"] += bool(spans)
            c["pointers"] += len(spans)
            c["unresolved_pointer"] += sum(
                k not in scenes.get(i, ()) for k in spans.values()
            )
        for kind in ["equivalent", "entailed"]:
            c[kind + "_self"] += key in q[kind]
            c[kind + "_nonself"] += sum(k != key for k in q[kind])
            if split == "val":
                edges[kind].extend((key, k) for k in q[kind] if k != key)
    edge_stats = {}
    for kind, v in edges.items():
        ok = [(a, b) for a, b in v if b in refs]
        edge_stats[kind] = dict(
            resolved=len(ok),
            sources=len({a for a, b in ok}),
            images=len({refs[a][0] for a, b in ok}),
            same_image=sum(refs[a][0] == refs[b][0] for a, b in ok),
            same_answer=sum(refs[a][1] == refs[b][1] for a, b in ok),
            unique_unordered=len({tuple(sorted(x)) for x in ok}),
        )
    write(
        STATS / ("gqa_" + split + ".json"),
        dict(
            counts=c,
            scenes=len(scenes),
            images=len(images),
            per_image=summary(images.values()),
            per_scene=summary(len(o) for o in scenes.values()),
            unique_question_id=len(refs),
            question_texts=len(texts),
            repeated_image_question=c["questions"] - len(pairs),
            operations=ops,
            lengths=lengths,
            structural=struct,
            semantic=sem,
            detailed=detail,
            answer_vocabulary=len(answers),
            frequent_answers=answers.most_common(15),
            attributes=sum(attr.values()),
            relations=sum(rel.values()),
            edge_stats=edge_stats,
        ),
    )
    write(WORK / ("gqa_" + split + "_images.json"), sorted(images))
    fields.save()
    if split == "val":
        sample.save("gqa")
    print(split, c, flush=True)


if __name__ == "__main__":
    import sys

    for split in sys.argv[1:] or ["val", "train"]:
        profile(split)
    if (WORK / "gqa_train_images.json").exists():
        write(
            STATS / "gqa_split.json",
            dict(
                shared_image_ids=len(
                    set(read(WORK / "gqa_train_images.json"))
                    & set(read(WORK / "gqa_val_images.json"))
                )
            ),
        )
