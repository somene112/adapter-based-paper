from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


OUT_DIR = Path(__file__).resolve().parent


def add_box(ax, x, y, w, h, text, face="#f7f7f7", linestyle="-", fontsize=8.0):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.018,rounding_size=0.018",
        linewidth=1.0,
        edgecolor="black",
        facecolor=face,
        linestyle=linestyle,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize)


def add_arrow(ax, x1, y1, x2, y2):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=0.95,
            color="black",
            shrinkA=3,
            shrinkB=3,
        )
    )


def main():
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.955,
        "AFP-no-FiLM Cached-Embedding Flow: Independent A/B Adapter Paths",
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
    )

    y_a, y_b = 0.67, 0.36
    h = 0.12
    w = 0.13

    # Inputs and frozen encoder.
    add_box(ax, 0.03, y_a, 0.10, h, "Text A", face="#fff8e8")
    add_box(ax, 0.03, y_b, 0.10, h, "Text B", face="#fff8e8")
    add_box(ax, 0.17, y_a, w, h, "E5 encoder A\nfrozen\n768-dim", face="#e8edf8", fontsize=7.2)
    add_box(ax, 0.17, y_b, w, h, "E5 encoder B\nfrozen\n768-dim", face="#e8edf8", fontsize=7.2)

    # Independent projection and adapter paths.
    add_box(ax, 0.34, y_a, w, h, "Projection A\n768->1024\nLN+GELU", fontsize=7.2)
    add_box(ax, 0.34, y_b, w, h, "Projection B\n768->1024\nLN+GELU", fontsize=7.2)
    add_box(
        ax,
        0.51,
        y_a,
        0.15,
        h,
        "Early Adapter A\nlength-one seq\n2 layers, 8 heads",
        fontsize=7.0,
    )
    add_box(
        ax,
        0.51,
        y_b,
        0.15,
        h,
        "Early Adapter B\nlength-one seq\n2 layers, 8 heads",
        fontsize=7.0,
    )

    # Fusion and classifier.
    add_box(
        ax,
        0.70,
        0.47,
        0.14,
        0.20,
        "Four-way fusion\n[hA; hB;\n|hA-hB|;\nhA*hB]\n4096-dim",
        face="#eeeeee",
        fontsize=7.0,
    )
    add_box(ax, 0.88, 0.47, 0.10, 0.20, "Classifier\n4096->1024\n->2 logits", fontsize=7.0)

    # Directional arrows, all left-to-right.
    add_arrow(ax, 0.13, y_a + h / 2, 0.17, y_a + h / 2)
    add_arrow(ax, 0.13, y_b + h / 2, 0.17, y_b + h / 2)
    add_arrow(ax, 0.30, y_a + h / 2, 0.34, y_a + h / 2)
    add_arrow(ax, 0.30, y_b + h / 2, 0.34, y_b + h / 2)
    add_arrow(ax, 0.47, y_a + h / 2, 0.51, y_a + h / 2)
    add_arrow(ax, 0.47, y_b + h / 2, 0.51, y_b + h / 2)
    add_arrow(ax, 0.66, y_a + h / 2, 0.70, 0.62)
    add_arrow(ax, 0.66, y_b + h / 2, 0.70, 0.52)
    add_arrow(ax, 0.84, 0.57, 0.88, 0.57)

    ax.text(
        0.42,
        0.20,
        "A and B do not attend to each other inside the adapter;\ninteraction begins only at four-way fusion.",
        ha="center",
        va="center",
        fontsize=8,
        style="italic",
        color="#555555",
    )
    add_box(
        ax,
        0.70,
        0.18,
        0.18,
        0.10,
        "AFP Full: + FiLM\ncontextual checkpoint;\nnot a ranking row",
        face="white",
        linestyle="--",
        fontsize=7.0,
    )

    ax.text(
        0.5,
        0.055,
        "Cached embeddings are reused across repeated provision-pair comparisons.",
        ha="center",
        va="center",
        fontsize=8,
    )

    fig.savefig(OUT_DIR / "overall_framework.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "overall_framework.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
