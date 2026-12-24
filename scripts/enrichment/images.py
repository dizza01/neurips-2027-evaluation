"""Stream exact and 64-bit perceptual signatures. No resaving of source data outside ignored work files."""

from io import BytesIO
import hashlib
from pathlib import Path
import tarfile
import sys
from zipfile import ZipFile
import numpy as np
from PIL import Image
import pyarrow.parquet as pq
from scripts.common import RAW, WORK, export, read, write

BASIS = np.cos(np.pi / 32 * (np.arange(32) + 0.5) * np.arange(8)[:, None])
BASIS[0] /= np.sqrt(2)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def signature(blob):
    im = Image.open(BytesIO(blob)).convert("RGB")
    w, h = im.size
    grey = im.convert("L")
    coeff = BASIS @ np.array(grey.resize((32, 32), Image.Resampling.LANCZOS)) @ BASIS.T
    a = np.asarray(grey.resize((9, 8), Image.Resampling.LANCZOS))
    return dict(
        sha=digest(blob),
        pixels=digest(f"{w}x{h}:".encode() + im.tobytes()),
        w=w,
        h=h,
        ph=np.packbits(coeff > np.median(coeff)).tobytes().hex(),
        dh=np.packbits(a[:, 1:] > a[:, :-1]).tobytes().hex(),
    )


def archive(name, part="images"):
    if name == "instrument":
        with (
            ZipFile(RAW / name / "data.zip") as z,
            z.open("kvasir-instrument/" + part + ".tar.gz") as f,
        ):
            with tarfile.open(fileobj=f, mode="r|gz") as tar:
                for t in tar:
                    if t.isfile() and not Path(t.name).name.startswith("."):
                        yield t.name, tar.extractfile(t).read()
        return
    if name in ("slake", "seg", "hyper"):
        archive_name = {"slake": "imgs.zip", "seg": "data.zip", "hyper": "labeled.zip"}[
            name
        ]
        with ZipFile(RAW / name / archive_name) as z:
            for path in z.namelist():
                if "__MACOSX" in path or not path.lower().endswith(
                    (".jpg", ".png", ".jpeg")
                ):
                    continue
                if name == "slake" and not path.endswith("/source.jpg"):
                    continue
                if name == "seg" and "/" + part + "/" not in path:
                    continue
                yield path, z.read(path)
        return
    for path in sorted((RAW / name / "images").glob("*")):
        yield path.name, path.read_bytes()


def kvasir():
    byid = {}
    qa = []
    for p in sorted((RAW / "kvasir_vqa/data").glob("*.parquet")):
        for batch in pq.ParquetFile(p).iter_batches(48):
            for r in batch.to_pylist():
                b = r.pop("image")["bytes"]
                i = r["img_id"]
                if i not in byid:
                    byid[i] = dict(
                        id=i, source=r["source"], filename=i + ".jpg", **signature(b)
                    )
                    (WORK / "kvasir" / i).write_bytes(b)
                if digest(b) != byid[i]["sha"] or r["source"] != byid[i]["source"]:
                    raise ValueError("many files or sources for one ID")
                qa.append(r)
    export(WORK / "kvasir_qa.csv", qa)
    return list(byid.values())


def index(name, refresh=False):
    path = WORK / (name + "_images.json")
    if path.exists() and not refresh:
        return read(path)
    rows = []
    if name == "kvasir":
        (WORK / "kvasir").mkdir(exist_ok=True)
        rows = kvasir()
    else:
        masks = {}
        if name in ("seg", "instrument"):
            for k, b in archive(name, "masks"):
                m = Image.open(BytesIO(b)).convert("L")
                masks[Path(k).stem] = (m.size, float((np.asarray(m) > 127).mean()))
        for k, b in archive(name):
            i = Path(k).parent.name if name == "slake" else Path(k).stem
            r = dict(id=i, filename=k, **signature(b))
            if name in ("seg", "instrument"):
                mask = masks.get(i)
                r.update(
                    mask=bool(mask),
                    aligned=bool(mask and mask[0] == (r["w"], r["h"])),
                    foreground=mask[1] if mask else None,
                )
            rows.append(r)
    assert rows, name
    write(path, rows)
    return rows


def build(names):
    for n in names:
        rows = index(n, refresh="--refresh" in sys.argv)
        print(
            n,
            len(rows),
            len({r["sha"] for r in rows}),
            len({r["pixels"] for r in rows}),
            flush=True,
        )


if __name__ == "__main__":
    build(
        [arg for arg in sys.argv[1:] if arg != "--refresh"]
        or ["x1", "kvasir", "seg", "instrument", "slake", "medvigil", "hyper"]
    )
