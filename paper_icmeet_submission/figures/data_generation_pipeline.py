from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle


OUT_DIR = Path(__file__).resolve().parent


def add_box(ax, x, y, w, h, text, face="#fafafa", fontsize=8.2):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.02",
        linewidth=1.0,
        edgecolor="black",
        facecolor=face,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def add_arrow(ax, x1, y1, x2, y2):
    arrow = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>",
        mutation_scale=11,
        linewidth=0.95,
        color="black",
        shrinkA=4,
        shrinkB=4,
    )
    ax.add_patch(arrow)


def add_zone(ax, y0, y1, label):
    ax.add_patch(
        Rectangle(
            (0.05, y0),
            0.90,
            y1 - y0,
            linewidth=0.8,
            edgecolor="#777777",
            facecolor="#f4f4f4",
            zorder=0,
        )
    )
    ax.text(0.07, y1 - 0.025, label, ha="left", va="top", fontsize=9, fontweight="bold")


def main():
    fig, ax = plt.subplots(figsize=(7.6, 4.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.965,
        "Controlled Data Generation and Reliability Evaluation Pipeline",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold",
    )

    zone_specs = [
        (0.04, 0.14, 0.20, 0.74, "Design"),
        (0.27, 0.14, 0.20, 0.74, "Generation"),
        (0.50, 0.14, 0.22, 0.74, "Filtering"),
        (0.75, 0.14, 0.21, 0.74, "Validation & Evaluation"),
    ]
    for zx, zy, zw, zh, label in zone_specs:
        ax.add_patch(
            Rectangle(
                (zx, zy),
                zw,
                zh,
                linewidth=0.8,
                edgecolor="#777777",
                facecolor="#f4f4f4",
                zorder=0,
            )
        )
        ax.text(zx + 0.01, zy + zh - 0.025, label, ha="left", va="top", fontsize=9, fontweight="bold")

    w, h = 0.16, 0.115
    steps = [
        (0.06, 0.45, "Legal topics\n+ relation types:\ndirect conflict,\nvalid exception,\ntemporal update,\nscope narrowing,\nimplicit conflict,\nnear duplicate,\nreal clause"),
        (0.29, 0.61, "Structured\nprompts"),
        (0.29, 0.35, "Local LLM\ngeneration"),
        (0.52, 0.68, "JSON / schema\nvalidation"),
        (0.52, 0.49, "Length +\nleak-term checks"),
        (0.52, 0.30, "Deduplication +\nleakage scan"),
        (0.775, 0.68, "Train / validation /\ntest split"),
        (0.775, 0.49, "Manual validation\n300"),
        (0.775, 0.30, "Hard evaluation\nset"),
        (0.775, 0.15, "Reliability analysis:\nlabel noise; exceptions;\ntemporal updates;\nnear duplicates"),
    ]

    heights = {0: 0.28, 9: 0.13}
    for i, (bx, by, label) in enumerate(steps):
        add_box(ax, bx, by, w if i < 6 else 0.16, heights.get(i, h), label, face="white" if i in {0, 9} else "#fbfbfb", fontsize=7.2)

    add_arrow(ax, 0.22, 0.59, 0.29, 0.665)
    add_arrow(ax, 0.37, 0.61, 0.37, 0.465)
    add_arrow(ax, 0.45, 0.405, 0.52, 0.735)
    add_arrow(ax, 0.60, 0.68, 0.60, 0.605)
    add_arrow(ax, 0.60, 0.49, 0.60, 0.415)
    add_arrow(ax, 0.68, 0.355, 0.775, 0.735)
    add_arrow(ax, 0.855, 0.68, 0.855, 0.605)
    add_arrow(ax, 0.855, 0.49, 0.855, 0.415)
    add_arrow(ax, 0.855, 0.30, 0.855, 0.28)

    fig.savefig(OUT_DIR / "data_generation_pipeline.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "data_generation_pipeline.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
