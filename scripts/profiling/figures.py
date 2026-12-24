"""Aggregate-only audit figures. Counts describe release coverage, not instrument performance."""

import os

os.environ.setdefault("MPLCONFIGDIR", "tmp/mpl")
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scripts.common import STATS, read

OUT = Path("outputs/figures")
INK = "#172b3a"
TEAL = "#00786c"
BLUE = "#38599a"
GOLD = "#aa510f"
plt.rcParams.update(
    {
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "font.family": "DejaVu Sans",
    }
)


def framing(ax, title, subtitle):
    ax.text(
        0, 1.23, title, transform=ax.transAxes, fontsize=16, weight="bold", va="top"
    )
    ax.text(0, 1.115, subtitle, transform=ax.transAxes, fontsize=10, va="top")
    ax.tick_params(length=0, pad=7)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#e1e9eb")


def agreement():
    d = read(STATS / "clinical.json")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    fig.subplots_adjust(top=0.78, bottom=0.24, left=0.2, right=0.94)
    metrics = [
        "completeness",
        "factual-accuracy",
        "relevance",
        "writing-style",
        "overall",
    ]
    framing(
        ax,
        "Clinician agreement depends on the criterion",
        "English test responses only. Points show identical scores from two raters.",
    )
    for i, m in enumerate(metrics):
        for j, (ds, c) in enumerate([("iiyi", BLUE), ("woundcare", TEAL)]):
            v = d["test"][ds]["en"]["metrics"][m]["agreement"]
            y = 4 - i + (0.15 if j == 0 else -0.15)
            x = v["equal"] / v["pairs"]
            ax.scatter(
                [x],
                [y],
                color=c,
                s=65,
                zorder=3,
                marker="o" if j == 0 else "D",
                label=("Dermatology" if j == 0 else "Wound care") if i == 0 else None,
            )
            ax.text(
                x + 0.023, y, f"{v['equal']}/{v['pairs']}", color=c, va="center", size=9
            )
    ax.set_yticks(
        range(5),
        ["Overall", "Writing style", "Relevance", "Factual accuracy", "Completeness"],
    )
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xlim(0, 1.14)
    ax.set_ylim(-0.5, 4.5)
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, -0.36), frameon=False)
    fig.text(
        0.04,
        0.028,
        "MEDIQA-EVAL 2026  /  Each denominator counts responses. Two invalid scores excluded by dimension.",
        size=9,
    )
    fig.savefig(OUT / "agreement.png", dpi=160)
    plt.close(fig)


def clusters():
    a = read(STATS / "supplements.json")["medvigil"]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fig.subplots_adjust(top=0.79, bottom=0.21, left=0.23, right=0.95)
    framing(
        ax,
        "How many original images support each contrast?",
        "MedVIGIL public release. A single file may support several cases and conditions.",
    )
    entries = [
        ("original", "Original"),
        ("knowledge_only", "Knowledge rewrite"),
        ("triplets", "Triplet"),
        ("negation", "Negation"),
        ("roi_masked", "Paired ROI views"),
        ("specificity_drop", "Specificity drop"),
        ("all", "All nine families"),
        ("lateral", "Laterality-sensitive"),
    ]
    for i, (k, label) in enumerate(entries):
        x = a[k]
        y = len(entries) - i - 1
        ax.barh(
            y,
            x["ids"],
            color="#cedce5",
            height=0.62,
            label="Case IDs" if i == 0 else None,
        )
        ax.barh(
            y,
            x["files"],
            color=TEAL,
            height=0.62,
            label="File hashes" if i == 0 else None,
        )
        ax.text(
            x["files"] - 3,
            y,
            str(x["files"]),
            va="center",
            ha="right",
            color="white",
            weight="bold",
        )
        ax.text(x["ids"] + 3, y, str(x["ids"]), va="center")
    ax.set_yticks(range(len(entries)), [lab for k, lab in entries][::-1])
    ax.set_xlim(0, 265)
    ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, -0.3), frameon=False)
    fig.text(
        0.04,
        0.02,
        "Counts use original-image SHA-256. Distinct files may still come from the same patient.",
        size=9,
    )
    fig.savefig(OUT / "case_support.png", dpi=160)
    plt.close(fig)


def ranking():
    """Compare reduction rules within encounter, preserving the four source groups."""
    d = read(STATS / "stability.json")
    rows = [
        ("iiyi_valid", "Dermatology · validation"),
        ("iiyi_test", "Dermatology · test"),
        ("woundcare_valid", "Wound care · validation"),
        ("woundcare_test", "Wound care · test"),
        (None, "All complete encounters"),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8))
    fig.subplots_adjust(top=0.71, bottom=0.2, left=0.265, right=0.98, wspace=0.08)
    fig.text(
        0.035,
        0.9,
        "Which response ranks first depends on how references are combined",
        size=14,
        weight="bold",
    )
    fig.text(
        0.035,
        0.823,
        "Share of encounters where the top response changed when the maximum replaced the mean.",
        size=10,
    )
    for j, (ax, metric, title, colour) in enumerate(
        [
            (axes[0], "bertscore", "BERTScore F1", BLUE),
            (axes[1], "bleurt20", "BLEURT-20", TEAL),
        ]
    ):
        ax.set_title(title, loc="left", size=11, weight="bold", color=colour, pad=9)
        for i, (k, label) in enumerate(rows):
            subset = [d[k]] if k is not None else list(d.values())
            count = sum(x[metric + "_strict_flip"] for x in subset)
            n = sum(x[metric + "_n"] for x in subset)
            y = 4 - i
            ax.barh(y, count / n, height=0.53, color=colour, alpha=0.68 if k else 1)
            ax.text(
                count / n + 0.015,
                y,
                f"{count}/{n}",
                va="center",
                size=9,
                weight="normal" if k else "bold",
            )
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#e1e9eb")
        ax.set_yticks(
            range(5), [label for _, label in reversed(rows)] if j == 0 else [""] * 5
        )
        ax.set_ylim(-0.55, 4.55)
        ax.set_xlim(0, 0.53)
        ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5])
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.tick_params(length=0, pad=6, labelsize=9)
    fig.text(
        0.035,
        0.035,
        "MORQA archived English scores  /  Each encounter has three nonblank responses and a shared reference list.",
        size=9,
    )
    fig.savefig(OUT / "ranking.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    agreement()
    clusters()
    ranking()
