from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle


OUT_DIR = Path(__file__).resolve().parent


def add_box(ax, x, y, w, h, text, face="#fafafa", fontsize=8.0, linestyle="-"):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.02",
        linewidth=1.0,
        edgecolor="black",
        facecolor=face,
        linestyle=linestyle,
        zorder=2,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize, zorder=3)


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
        zorder=1,
    )
    ax.add_patch(arrow)


def add_zone(ax, x, y, w, h, label, color="#f4f4f4"):
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            linewidth=0.8,
            edgecolor="#777777",
            facecolor=color,
            zorder=0,
        )
    )
    ax.text(x + 0.01, y + h - 0.025, label, ha="left", va="top",
            fontsize=8.5, fontweight="bold")


def main():
    fig, ax = plt.subplots(figsize=(8.0, 5.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.965,
        "Controlled Data Generation and Reliability Evaluation Pipeline",
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
    )

    # ── Synthetic branch (top) ──────────────────────────────────────────────
    add_zone(ax, 0.03, 0.52, 0.94, 0.38, "Synthetic branch", color="#eef4f8")

    bw, bh = 0.14, 0.11
    syn_y = 0.62
    syn_xs = [0.06, 0.23, 0.40, 0.57, 0.74]

    syn_labels = [
        "Legal topic +\nexact generator\ncontradiction type\n(5 values)",
        "Structured\nprompts +\nlocal LLM",
        "Schema /\nlength /\nleak-term\nfilter",
        "Dedup. +\nleakage\nscan",
        "Train / val /\ntest splits\n(7020/780/2200)",
    ]
    for i, (sx, lbl) in enumerate(zip(syn_xs, syn_labels)):
        add_box(ax, sx, syn_y, bw, bh, lbl, face="#fbfbfb", fontsize=7.0)
        if i < len(syn_xs) - 1:
            add_arrow(ax, sx + bw, syn_y + bh / 2, syn_xs[i + 1], syn_y + bh / 2)

    # ── Real-source branch (bottom) ─────────────────────────────────────────
    add_zone(ax, 0.03, 0.08, 0.50, 0.38, "Real-source branch", color="#f5f0e8")

    rs_y = 0.18
    rs_xs = [0.06, 0.23, 0.40]
    rs_labels = [
        "60 candidate\npairs from\nreal legal\nclauses",
        "Document /\narticle /\neffective-date /\nsource check",
        "24 verified\nlabel-0 pairs\n(36 non-ready)",
    ]
    for i, (rx, lbl) in enumerate(zip(rs_xs, rs_labels)):
        face = "#fffbf0" if i in {0, 2} else "#fbfbfb"
        add_box(ax, rx, rs_y, bw, bh, lbl, face=face, fontsize=7.0)
        if i < len(rs_xs) - 1:
            add_arrow(ax, rx + bw, rs_y + bh / 2, rs_xs[i + 1], rs_y + bh / 2)

    # ── Evaluation column (right, shared) ───────────────────────────────────
    add_zone(ax, 0.57, 0.08, 0.40, 0.82, "Reliability evaluation", color="#f0f4f0")

    ev_x = 0.62
    ev_bw = 0.33
    eval_steps = [
        (0.73, "Manual validation\n(N=300, balanced)"),
        (0.57, "Hard eval set\n(N=300, balanced)"),
        (0.41, "Significance tests\n(McNemar + bootstrap)"),
        (0.14, "Negative-case\nfalse-positive\ndiagnostic (n=24)"),
    ]
    for ey, elbl in eval_steps:
        add_box(ax, ev_x, ey, ev_bw, 0.10, elbl, face="#f8fff8", fontsize=7.2)

    # Arrows: synthetic train/val/test → evaluation boxes
    syn_end_x = syn_xs[-1] + bw
    add_arrow(ax, syn_end_x, syn_y + bh * 0.8, ev_x, 0.73 + 0.05)
    add_arrow(ax, syn_end_x, syn_y + bh * 0.5, ev_x, 0.57 + 0.05)
    add_arrow(ax, syn_end_x, syn_y + bh * 0.2, ev_x, 0.41 + 0.05)

    # Real-source → real-clause diagnostic
    add_arrow(ax, rs_xs[-1] + bw, rs_y + bh / 2, ev_x, 0.14 + 0.05)

    fig.savefig(OUT_DIR / "data_generation_pipeline.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "data_generation_pipeline.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
