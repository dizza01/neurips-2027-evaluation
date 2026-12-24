"""Local-only review aids. No case text, pairs or contact sheets in tracked output."""

import os
import shutil

os.environ.setdefault("MPLCONFIGDIR", "tmp/mpl")
from pathlib import Path
from io import BytesIO
from PIL import Image
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scripts.common import RAW, WORK, SAMPLES, read, table, export
from scripts.enrichment.images import archive
from scripts.profiling.vizwiz import votes


def previews():
    parents = {
        r["id"] for r in table(WORK / "encoder_links.csv") if r["recovered"] == "True"
    }
    for name in ["medvigil", "x1", "clinical", "vizwiz", "clevr", "gqa"]:
        records = read(SAMPLES / (name + ".json"))
        lines = []
        links = []
        for pos, r in enumerate(records):
            s = r["source"]
            key = r["key"]
            image = None
            caption = f"Record {pos + 1} · released image"
            if name == "medvigil":
                q = s["open"]
                title = q["probe_kind"]
                body = q["question"]
                value = q["expected_answer_or_set"] or q["expected_behavior"]
                filename = q["image_file"]
                if not filename:
                    links.append(f"Record {pos + 1} · knowledge probe with no image.")
                elif filename.startswith("images_perturbed/"):
                    image = RAW / name / filename
                    caption = f"Record {pos + 1} · {title} probe image"
                    if not image.exists():
                        links.append(
                            f"Record {pos + 1} · {title} image outside the acquired sample. "
                            "Only the original case image is shown below."
                        )
                        image = RAW / name / "images" / s["case"]["image_file"]
                        caption = (
                            f"Record {pos + 1} · original case before intervention"
                        )
                else:
                    image = RAW / name / "images" / filename
            elif name == "clinical":
                title = s["split"] + " " + s["system"]
                body = s["response"][:100]
                value = " ".join(
                    str(y[2])
                    for y in s["ratings"]
                    if y[1]
                    in ["factual-accuracy", "completeness", "factual-consistency-wgold"]
                )
            elif name == "vizwiz":
                title = str(s["answerable"])
                body = s["question"]
                value = str(votes(s).most_common(2))
                image = RAW / name / key
            elif name == "clevr":
                q = s["question"]
                title = str(len(q["program"]))
                body = q["question"]
                value = q["answer"]
                image = RAW / name / key
            elif name == "x1":
                title = str(s["complexity"])
                body = s["question"]
                value = s["answer"]
                image = RAW / name / "images" / (key + ".jpg")
                if not image.exists() and key in parents:
                    # Keep the exact parent bytes. The x1 release has different compression.
                    image = SAMPLES / "parent_images" / (key + ".jpg")
                    image.parent.mkdir(exist_ok=True)
                    shutil.copyfile(WORK / "kvasir" / key, image)
                    caption = (
                        f"Record {pos + 1} · Kvasir-VQA parent before x1 compression"
                    )
            else:
                title = s["types"]["structural"]
                body = s["question"]
                value = s["fullAnswer"]
                image = RAW / "gqa_images" / (key + ".jpg")
            if image and image.exists():
                links.append(f"**{caption}**\n\n![{caption}](../../{image})")
            lines.append(
                f"{pos + 1} {title} {body[:90]} → {value[:75]}".replace("\n", " ")
            )
        (SAMPLES / (name + ".txt")).write_text("\n".join(lines))
        p = SAMPLES / (name + ".md")
        base = p.read_text().split("\n## Source images")[0]
        if name == "clevr":
            links.append(
                "These are additional original validation scenes from the colour demonstration. "
                "They illustrate the pre-intervention question and answer. "
                "The 24 stratified records above were selected independently."
            )
            for q, _, _ in read(WORK / "clevr_witnesses.json"):
                image = RAW / name / q["image_filename"]
                if image.exists():
                    links.append(
                        f"**{q['question']}** {q['answer']}\n\n![{image.name}](../../{image})"
                    )
        if links:
            p.write_text(
                base.rstrip() + "\n\n## Source images\n\n" + "\n\n".join(links) + "\n"
            )


def show(ax, image, title):
    ax.imshow(image)
    ax.set_title(title, fontsize=8)
    ax.axis("off")


def pairs(name):
    sample = table(WORK / (name + "_pairs.csv"))
    src = "x1" if name == "x1_sample" else "kvasir"
    if name == "x1_sample":
        subset = [
            next(
                r
                for r in sample
                if r["left"] == r["right"] and r["multiplicity"] == "1"
            ),
            next(
                r
                for r in sample
                if r["left"] != r["right"] and r["dimensions_equal"] == "False"
            ),
        ]
    else:
        subset = [r for r in sample if r["method"] == "approx"][:3]
        subset += [next(r for r in sample if r["method"] != "approx")]
    names = {r["right"] for r in subset}
    if name != "x1_sample":
        imgs = {Path(f).stem: b for f, b in archive(name) if Path(f).stem in names}
        if name in ["seg", "instrument"]:
            masks = {
                Path(f).stem: b
                for f, b in archive(name, "masks")
                if Path(f).stem in names
            }
    fig, axes = plt.subplots(
        len(subset),
        3 if name in ["seg", "instrument"] else 2,
        figsize=(8, 2.2 * len(subset)),
        squeeze=False,
    )
    for j, r in enumerate(subset):
        left = (
            Image.open(WORK / "kvasir" / r["left"])
            if src == "kvasir"
            else Image.open(RAW / "x1/images" / (r["left"] + ".jpg"))
        )
        right = (
            Image.open(WORK / "kvasir" / r["right"])
            if name == "x1_sample"
            else Image.open(BytesIO(imgs[r["right"]]))
        )
        show(axes[j, 0], left, f"{src} · {r['left'][-9:]}")
        show(
            axes[j, 1],
            right,
            f"{r['method']} · p {r['phash']} d {r['dhash']} · {r['right'][-9:]}",
        )
        if name in ["seg", "instrument"]:
            show(
                axes[j, 2],
                Image.open(BytesIO(masks[r["right"]])).convert("RGB"),
                "Released mask",
            )
    fig.tight_layout()
    fig.savefig(SAMPLES / (name + "_check.jpg"), dpi=95)
    plt.close(fig)
    export(SAMPLES / (name + "_check.csv"), subset)


def gallery():
    fig, axes = plt.subplots(4, 4, figsize=(9, 7))
    mv = table(WORK / "medvigil_pixels.csv")
    ids = [r["case"] for r in mv if r["kind"] == "roi_only"]
    for j, i in enumerate([ids[0], ids[-1]]):
        for k, suffix in enumerate(["", "_roi_masked", "_roi_only", "_lr_flip"]):
            path = next(
                (RAW / "medvigil" / ("images_perturbed" if suffix else "images")).glob(
                    i + suffix + ".*"
                )
            )
            show(axes[j, k], Image.open(path), i + suffix)
    for j, folder in enumerate(["clevr", "vizwiz"]):
        for k, p in enumerate(sorted((RAW / folder).glob("*.*"))):
            if p.suffix not in (".jpg", ".png"):
                continue
            col = len([a for a in axes[j + 2] if a.images])
            if col < 4:
                show(axes[j + 2, col], Image.open(p), p.stem)
    fig.tight_layout()
    fig.savefig(SAMPLES / "visual_checks.jpg", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    previews()
    gallery()
    for name in ["seg", "instrument", "x1_sample", "hyper"]:
        if (WORK / (name + "_pairs.csv")).exists():
            pairs(name)
