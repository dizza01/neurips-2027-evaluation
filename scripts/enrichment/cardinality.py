"""Exact edges only. Preserve source aliases, graph degree and mask intersections."""

from collections import Counter
from scripts.common import STATS, RAW, WORK, write, table, export
from scripts.enrichment.images import index


def main():
    parents = {r["id"]: r for r in index("kvasir")}
    categories = table(RAW / "hyper/image-labels.csv")
    byid = {row["Video file"]: row for row in categories}
    summary = {}
    sets = {}
    cross = Counter()
    for k in ["seg", "instrument", "hyper", "medvigil_slake"]:
        rows = table(WORK / (k + "_pairs.csv"))
        strict = [r for r in rows if r["method"] in ("file", "pixels")]
        left = Counter(r["left"] for r in strict)
        right = Counter(r["right"] for r in strict)
        summary[k] = dict(
            edges=len(strict),
            source_ids=len(left),
            target_ids=len(right),
            source_many=sum(v > 1 for v in left.values()),
            target_many=sum(v > 1 for v in right.values()),
            bijective_edges=sum(
                left[r["left"]] == right[r["right"]] == 1 for r in strict
            ),
        )
        if k == "medvigil_slake":
            continue
        sets[k] = {parents[r["left"]]["pixels"] for r in strict}
        if k == "hyper":
            for r in strict:
                if r["right"] in byid:
                    cross[
                        parents[r["left"]]["source"], byid[r["right"]]["Finding"]
                    ] += 1
            summary["hyper"].update(
                labels=len(categories),
                labelled_ids=len(byid),
                join_to_catalogue=len(set(byid) & {r["id"] for r in index("hyper")}),
                edges_labelled=sum(cross.values()),
            )
    export(
        STATS / "hyper_classes.csv",
        [dict(parent=a, hyper=b, links=v) for (a, b), v in sorted(cross.items())],
    )
    summary["shared_exact_pixel_hashes"] = {
        a + "-" + b: len(sets[a] & sets[b]) for a in sets for b in sets if a < b
    }
    summary["exact_pixel_counts"] = {k: len(v) for k, v in sets.items()}
    # Audit the official split at the pixel level.
    import zipfile

    with zipfile.ZipFile(RAW / "instrument/data.zip") as z:
        ids = {
            g: set(z.read("kvasir-instrument/" + g + ".txt").decode().splitlines())
            for g in ["train", "test"]
        }
    pixels = {
        g: {r["pixels"] for r in index("instrument") if r["id"] in names}
        for g, names in ids.items()
    }
    summary["instrument_split"] = dict(
        ids={k: len(v) for k, v in ids.items()},
        pixel_overlap=len(pixels["train"] & pixels["test"]),
    )
    write(STATS / "exact_links.json", summary)


if __name__ == "__main__":
    main()
