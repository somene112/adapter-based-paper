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
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.965,
        "AFP-no-FiLM: Cached-Embedding Inference Framework (Independent Paths)",
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
    )

    # Layout: shared encoder block on the right, then two parallel paths (A top, B bottom),
    # merging at pairwise fusion, then classifier.
    #
    # Columns (x-centres): encoder=0.82, projection/adapter=0.58, fusion=0.36, classifier=0.14
    # Rows: A path at y=0.70, B path at y=0.38, fusion centred at y=0.54

    bw, bh = 0.16, 0.13  # box width/height

    # --- Shared encoder (right side) ---
    enc_x, enc_y = 0.76, 0.46
    enc_h = 0.25
    add_box(ax, enc_x, enc_y, bw, enc_h,
            "multilingual-e5-base\n(frozen)\n768-dim per sentence",
            face="#e8e8f0", fontsize=7.8)

    # Sentence A / B input
    inp_x = 0.93
    ax.text(inp_x, 0.74, "Sentence A", ha="center", va="center", fontsize=7.5)
    ax.text(inp_x, 0.55, "Sentence B", ha="center", va="center", fontsize=7.5)
    add_arrow(ax, inp_x - 0.005, 0.72, enc_x + bw, 0.65)
    add_arrow(ax, inp_x - 0.005, 0.57, enc_x + bw, 0.56)

    # --- Path A (top) ---
    # Projection A
    prj_a_x, prj_a_y = 0.56, 0.70
    add_box(ax, prj_a_x, prj_a_y, bw, bh,
            "Projection A\n768→1024\n(LayerNorm+GELU)",
            face="#fafafa", fontsize=7.2)

    # Adapter A
    adp_a_x, adp_a_y = 0.36, 0.70
    add_box(ax, adp_a_x, adp_a_y, bw, bh,
            "Early Adapter A\n2-layer Transformer\nd=1024 → h_A",
            face="#fafafa", fontsize=7.2)

    # --- Path B (bottom) ---
    prj_b_x, prj_b_y = 0.56, 0.38
    add_box(ax, prj_b_x, prj_b_y, bw, bh,
            "Projection B\n768→1024\n(LayerNorm+GELU)",
            face="#fafafa", fontsize=7.2)

    adp_b_x, adp_b_y = 0.36, 0.38
    add_box(ax, adp_b_x, adp_b_y, bw, bh,
            "Early Adapter B\n2-layer Transformer\nd=1024 → h_B",
            face="#fafafa", fontsize=7.2)

    # --- Pairwise fusion (centre-left) ---
    fus_x, fus_y = 0.165, 0.50
    fus_h = 0.21
    add_box(ax, fus_x, fus_y, bw, fus_h,
            "[h_A; h_B;\n|h_A−h_B|;\nh_A⊙h_B]\n4096-dim",
            face="#eeeeee", fontsize=7.2)

    # --- Classifier (far left) ---
    cls_x, cls_y = 0.01, 0.50
    cls_h = 0.21
    add_box(ax, cls_x, cls_y, 0.13, cls_h,
            "Classifier\n4096→1024\n→2 logits",
            face="#fafafa", fontsize=7.2)

    # --- Arrows ---
    # encoder → projection A
    add_arrow(ax, enc_x, enc_y + enc_h * 0.78, prj_a_x + bw, prj_a_y + bh / 2)
    # encoder → projection B
    add_arrow(ax, enc_x, enc_y + enc_h * 0.22, prj_b_x + bw, prj_b_y + bh / 2)
    # projection A → adapter A
    add_arrow(ax, prj_a_x, prj_a_y + bh / 2, adp_a_x + bw, adp_a_y + bh / 2)
    # projection B → adapter B
    add_arrow(ax, prj_b_x, prj_b_y + bh / 2, adp_b_x + bw, adp_b_y + bh / 2)
    # adapter A → fusion
    add_arrow(ax, adp_a_x, adp_a_y + bh / 2, fus_x + bw, fus_y + fus_h * 0.78)
    # adapter B → fusion
    add_arrow(ax, adp_b_x, adp_b_y + bh / 2, fus_x + bw, fus_y + fus_h * 0.22)
    # fusion → classifier
    add_arrow(ax, fus_x, fus_y + fus_h / 2, cls_x + 0.13, cls_y + cls_h / 2)

    # "Cache" label on encoder output
    ax.text(0.74, enc_y + enc_h + 0.025, "embeddings cached", ha="center", va="bottom",
            fontsize=6.5, color="#555555", style="italic")

    # "No cross-attention" annotation between paths
    ax.annotate(
        "no cross-sentence\ninteraction here",
        xy=(0.44, 0.60),
        fontsize=6.5,
        ha="center",
        va="center",
        color="#888888",
        style="italic",
    )

    # AFP Full contextual note
    add_box(
        ax,
        0.56,
        0.16,
        0.19,
        0.10,
        "AFP Full: + FiLM\n(contextual checkpoint;\nnot primary model)",
        face="white",
        linestyle="--",
        fontsize=7.2,
    )

    ax.text(
        0.5,
        0.04,
        "Embeddings pre-computed once and reused across many provision pairs.",
        ha="center",
        va="center",
        fontsize=8,
    )

    fig.savefig(OUT_DIR / "overall_framework.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "overall_framework.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
