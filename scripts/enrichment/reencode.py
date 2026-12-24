"""Does a prespecified encoder setting recover the published x1 bytes? Retain digests only."""

from scripts.enrichment.images import index, BytesIO, Image, digest
from scripts.common import RAW, WORK, STATS, read, write, export
from PIL import features


def encoded(path, q=75):
    target = BytesIO()
    with Image.open(path) as im:
        im.save(target, format="JPEG", quality=q)
    return digest(target.getvalue())


def verify():
    x = {
        r["path"].split("/")[-1].split(".")[0]: r["lfs"]["oid"]
        for r in read(RAW / "x1/tree.json")
    }
    rows = []
    for r in index("kvasir"):
        i = r["id"]
        h = encoded(WORK / "kvasir" / i)
        rows.append(dict(id=i, parent=r["sha"], x1=x[i], q75=h, recovered=h == x[i]))
    export(WORK / "encoder_links.csv", rows)
    result = dict(
        jpeg=features.version("jpg"),
        turbo=features.version_feature("libjpeg_turbo"),
        evaluated=len(rows),
        matched=sum(r["recovered"] for r in rows),
        unchanged=sum(r["parent"] == r["x1"] for r in rows),
        all_hash_intersection=len(set(x.values()) & {r["parent"] for r in rows}),
        unique_target=len(set(x.values())),
        control_sample={
            str(q): sum(
                encoded(WORK / "kvasir" / r["id"], q) == r["sha"] for r in index("x1")
            )
            for q in [70, 75, 80]
        },
    )
    write(STATS / "encoder.json", result)
    print(result)


if __name__ == "__main__":
    verify()
