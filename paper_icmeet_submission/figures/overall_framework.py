from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


OUT_DIR = Path(__file__).resolve().parent


def add_box(ax, x, y, w, h, text, face="#f7f7f7", linestyle="-", fontsize=9):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.025,rounding_size=0.025",
        linewidth=1.1,
        edgecolor="black",
        facecolor=face,
        linestyle=linestyle,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def add_arrow(ax, x1, y1, x2, y2):
    arrow = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=1.0,
        color="black",
        shrinkA=4,
        shrinkB=4,
    )
    ax.add_patch(arrow)


def main():
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.965,
        "Cached-Embedding AFP-no-FiLM Inference Framework",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
    )

    w, h = 0.18, 0.15
    top_y, bottom_y = 0.67, 0.32
    xs = [0.06, 0.29, 0.52, 0.75]
    boxes = [
        (xs[0], top_y, "Text A / Text B"),
        (xs[1], top_y, "Light text\nnormalization"),
        (xs[2], top_y, "multilingual-e5-base\nencoder (frozen)"),
        (xs[3], top_y, "Cached normalized\nembeddings $e_A$, $e_B$"),
        (xs[3], bottom_y, "Projection\nlayer"),
        (xs[2], bottom_y, "Early Adapter\nAFP-no-FiLM path"),
        (xs[1], bottom_y, "Pairwise fusion\nconcat, abs diff,\nelement-wise product"),
        (xs[0], bottom_y, "MLP classifier\nprediction"),
    ]

    for i, (bx, by, label) in enumerate(boxes):
        face = "#eeeeee" if i in {3, 6} else "#fafafa"
        add_box(ax, bx, by, w, h, label, face=face, fontsize=7.8)

    for i in range(3):
        add_arrow(ax, xs[i] + w, top_y + h / 2, xs[i + 1], top_y + h / 2)
    add_arrow(ax, xs[3] + w / 2, top_y, xs[3] + w / 2, bottom_y + h)
    for i in range(3, 0, -1):
        add_arrow(ax, xs[i], bottom_y + h / 2, xs[i - 1] + w, bottom_y + h / 2)

    add_box(
        ax,
        0.50,
        0.12,
        0.17,
        0.09,
        "AFP Full\nablation:\n+ FiLM",
        face="white",
        linestyle="--",
        fontsize=8,
    )
    ax.text(
        0.585,
        0.085,
        "not central path",
        ha="center",
        va="center",
        fontsize=7.5,
        style="italic",
    )

    ax.text(
        0.5,
        0.035,
        "Embeddings can be reused across many legal provision pairs.",
        ha="center",
        va="center",
        fontsize=8.5,
    )

    fig.savefig(OUT_DIR / "overall_framework.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "overall_framework.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
