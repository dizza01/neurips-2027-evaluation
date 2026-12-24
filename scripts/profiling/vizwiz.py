import json
from collections import Counter
from zipfile import ZipFile
from scripts.common import RAW, STATS, Sample, Fields, summary, write, hist


def source(split):
    with ZipFile(RAW / "vizwiz/Annotations.zip") as z:
        return json.load(z.open(split + ".json"))


def votes(row):
    return Counter(x["answer"].strip().casefold() for x in row["answers"])


def profile():
    sample = Sample()
    fields = Fields("vizwiz")
    allstats = {}
    names = {}
    texts = {}
    for split in ["val", "train", "test"]:
        rows = source(split)
        names[split] = {r["image"] for r in rows}
        texts[split] = {r["question"] for r in rows}
        st = dict(
            rows=len(rows),
            images=len(names[split]),
            questions=len(texts[split]),
            words=summary(len(r["question"].split()) for r in rows),
            repeated_pair=len(rows) - len({(r["image"], r["question"]) for r in rows}),
        )
        allstats[split] = st
        for r in rows:
            fields.add("question" if "answers" in r else "test", r)
        if split == "test":
            continue
        with ZipFile(RAW / "therapy/Annotation.zip") as z:
            therapy = json.load(z.open("Annotations/VizWiz_" + split + ".json"))
        lookup = {(i["image_id"], i["question"]): i for i in therapy}
        exact = set(lookup) & {(r["image"], r["question"]) for r in rows}
        st.update(
            therapy=len(therapy),
            therapy_same_image=len(names[split] & {r["image_id"] for r in therapy}),
            therapy_exact=len(exact),
            therapy_multiple=sum(
                lookup[k]["binary_label"] == "multiple" for k in exact
            ),
            answerability=hist(r["answerable"] for r in rows),
            types=hist(r["answer_type"] for r in rows),
            refs=hist(len(r["answers"]) for r in rows),
            confidence=hist(a["answer_confidence"] for r in rows for a in r["answers"]),
        )
        peaks, distinct, splitvotes, cross, agree = (
            Counter(),
            Counter(),
            Counter(),
            Counter(),
            [],
        )
        for r in rows:
            for a in r["answers"]:
                fields.add("answers[]", a)
            v = votes(r)
            n = sum(v.values())
            peak = max(v.values())
            agree.append(sum(j * (j - 1) for j in v.values()) / (n * (n - 1)))
            peaks[peak] += 1
            distinct[len(v)] += 1
            splitvotes[str(r["answerable"]) + "|" + str(v["unanswerable"])] += 1
            band = "weak" if peak < 4 else "strong" if peak >= 8 else "middle"
            cross[str(r["answerable"]) + "|" + band] += 1
            if split == "val":
                sample.add((r["answerable"], band, r["answer_type"]), r["image"], r)
        st.update(
            top=peaks,
            unique_votes=distinct,
            unanswerable_votes=splitvotes,
            agreement_bands=cross,
            pair_agreement=round(sum(agree) / len(agree), 5),
        )
    allstats["overlap"] = {
        a + "-" + b: [len(names[a] & names[b]), len(texts[a] & texts[b])]
        for a in names
        for b in names
        if a < b
    }
    fields.save()
    sample.save("vizwiz")
    write(STATS / "vizwiz.json", allstats)


if __name__ == "__main__":
    profile()
