"""Execute released questions with the upstream CPU engine, bypassing its mutation caches."""

import importlib.util
import sys
from scripts.acquisition.fetch import valid
from scripts.common import read
from collections import Counter
from zipfile import ZipFile
import ijson
from scripts.common import RAW, STATS, WORK, Fields, Sample, summary, write

ROOT = RAW / "clevr"
ENGINE = ROOT / "gen/question_generation/question_engine.py"


def run(q, scene):
    if not hasattr(run, "engine"):
        valid(ENGINE, read("configs/files.json")[str(ENGINE.relative_to(RAW))])
        spec = importlib.util.spec_from_file_location("clevr_question_engine", ENGINE)
        mod = importlib.util.module_from_spec(spec)
        before = sys.dont_write_bytecode
        try:
            sys.dont_write_bytecode = True
            spec.loader.exec_module(mod)
        finally:
            sys.dont_write_bytecode = before
        run.engine = mod
    nodes = [
        dict(type=x["function"], inputs=x["inputs"], side_inputs=x["value_inputs"])
        for x in q["program"]
    ]
    # The same-attribute handlers cache on the input scene. Use a fresh top-level mapping.
    res = run.engine.answer_question(
        {"nodes": nodes},
        None,
        {"objects": scene["objects"], "relationships": scene["relationships"]},
        all_outputs=True,
        cache_outputs=False,
    )
    v = res[-1]
    return ("yes" if v else "no") if isinstance(v, bool) else str(v), res


def items(split, part):
    with (
        ZipFile(ROOT / "no_images.zip") as z,
        z.open(f"CLEVR_v1.0/{part}/CLEVR_{split}_{part}.json") as f,
    ):
        yield from ijson.items(f, part + ".item", use_float=True)


def profile():
    fields = Fields("clevr")
    sample = Sample()
    stats = {}
    names = {}
    witnesses = {}
    for split in ["val", "train", "test"]:
        scenes = {}
        sizes = Counter()
        if split != "test":
            for s in items(split, "scenes"):
                scenes[s["image_index"]] = s
                fields.add("scene", s)
                fields.add("directions", s["directions"])
                fields.add("relationships", s["relationships"])
                sizes[len(s["objects"])] += 1
                for obj in s["objects"]:
                    fields.add("objects[]", obj)
        counts, lens, functions, answer, types, per_image, fams = [
            Counter() for _ in range(7)
        ]
        questions, ids, pairs = set(), set(), set()
        for q in items(split, "questions"):
            fields.add("questions" if split != "test" else "test", q)
            i = q["image_index"]
            per_image[q["image_filename"]] += 1
            counts["rows"] += 1
            questions.add(q["question"])
            pairs.add((i, q["question"]))
            ids.add(q["question_index"])
            if "program" not in q:
                continue
            program = q["program"]
            lens[len(program)] += 1
            types[program[-1]["function"]] += 1
            fams[q["question_family_index"]] += 1
            for x in program:
                functions[x["function"]] += 1
                fields.add("program[]", x)
            answer[q["answer"]] += 1
            if i not in scenes:
                counts["missing_scene"] += 1
                continue
            s = scenes[i]
            counts["image_mismatch"] += s["image_filename"] != q["image_filename"]
            val, trace = run(q, s)
            counts["executed"] += 1
            counts["wrong"] += val != q["answer"]
            if split == "val":
                group = (
                    program[-1]["function"].split("_")[0],
                    "short" if len(program) < 8 else "long",
                )
                sample.add(
                    group,
                    q["image_filename"],
                    dict(question=q, scene=s, computed_trace=trace),
                )
                if program[-1]["function"] == "query_color" and not any(
                    "color" in x["function"] for x in program[:-1]
                ):
                    counts["colour_eligible_questions"] += 1
                    if i not in witnesses:
                        witnesses[i] = (q, s, trace[program[-1]["inputs"][0]])
        names[split] = set(per_image)
        stats[split] = dict(
            counts=counts,
            images=len(per_image),
            unique_ids=len(ids),
            unique_texts=len(questions),
            repeated_image_question=counts["rows"] - len(pairs),
            per_image=summary(per_image.values()),
            scenes=len(scenes),
            objects_per_scene=sizes,
            lengths=lens,
            operations=functions,
            answers=answer,
            final_operation=types,
            families=fams,
        )
        if split == "val":
            stats[split]["colour_eligible_images"] = len(witnesses)
            write(
                WORK / "clevr_witnesses.json",
                [witnesses[i] for i in sorted(witnesses)[:24]],
            )
        print(split, counts, flush=True)
        del scenes
    stats["shared_filename"] = {
        a + "-" + b: len(names[a] & names[b]) for a in names for b in names if a < b
    }
    write(STATS / "clevr.json", stats)
    fields.save()
    sample.save("clevr")


if __name__ == "__main__":
    profile()
