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
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fontsize, zorder=3,
    )


def add_arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>",
        mutation_scale=11,
        linewidth=0.95,
        color="black",
        shrinkA=4,
        shrinkB=4,
        zorder=1,
    ))


def add_zone(ax, x, y, w, h, label, color="#f4f4f4"):
    ax.add_patch(Rectangle(
        (x, y), w, h,
        linewidth=0.8, edgecolor="#777777", facecolor=color, zorder=0,
    ))
    ax.text(x + 0.01, y + h - 0.025, label,
            ha="left", va="top", fontsize=8.5, fontweight="bold")


def main():
    # Two-column layout: left col = synthetic + real-source; right col = eval.
    # Zones are mutually exclusive in x so boxes can never overlap across panels.

    fig, ax = plt.subplots(figsize=(9.0, 5.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.970,
            "Controlled Data Generation and Reliability Evaluation Pipeline",
            ha="center", va="center", fontsize=11, fontweight="bold")

    # ── Column boundaries (gap at x = 0.63–0.66) ───────────────────────────
    LEFT_X0 = 0.01;  LEFT_W  = 0.62   # left col: 0.01–0.63
    RIGHT_X0 = 0.66; RIGHT_W = 0.33   # right col: 0.66–0.99

    # ── Row boundaries for left column ──────────────────────────────────────
    SYNTH_Y0 = 0.51; SYNTH_H = 0.42   # synthetic zone: 0.51–0.93
    REAL_Y0  = 0.03; REAL_H  = 0.42   # real-source zone: 0.03–0.45

    # ── Right column (reliability evaluation) ───────────────────────────────
    EVAL_Y0  = 0.03; EVAL_H  = 0.90   # eval zone: 0.03–0.93

    # ── Synthetic branch zone ───────────────────────────────────────────────
    add_zone(ax, LEFT_X0, SYNTH_Y0, LEFT_W, SYNTH_H,
             "Synthetic branch", color="#eef4f8")

    bw, bh = 0.108, 0.118
    inner_pad = 0.015
    avail_w = LEFT_W - 2 * inner_pad
    gap_syn = (avail_w - 5 * bw) / 4
    syn_xs = [LEFT_X0 + inner_pad + i * (bw + gap_syn) for i in range(5)]
    usable_h_syn = SYNTH_H - 0.07
    syn_y = SYNTH_Y0 + 0.03 + (usable_h_syn - bh) / 2

    syn_labels = [
        "Legal topics +\nexact generator\ncontradiction type",
        "Local LLM\ngeneration",
        "Schema /\nlength /\nleak-term\nfilter",
        "Dedup. +\nleakage\nscan",
        "Train / val /\ntest splits\n(7020/780/2200)",
    ]
    for i, (sx, lbl) in enumerate(zip(syn_xs, syn_labels)):
        add_box(ax, sx, syn_y, bw, bh, lbl, face="#fbfbfb", fontsize=6.9)
        if i < len(syn_xs) - 1:
            add_arrow(ax, sx + bw, syn_y + bh / 2,
                      syn_xs[i + 1], syn_y + bh / 2)

    # ── Real-source branch zone ─────────────────────────────────────────────
    add_zone(ax, LEFT_X0, REAL_Y0, LEFT_W, REAL_H,
             "Real-source branch", color="#f5f0e8")

    rs_bw, rs_bh = 0.134, 0.118
    gap_rs = (avail_w - 4 * rs_bw) / 3
    rs_xs = [LEFT_X0 + inner_pad + i * (rs_bw + gap_rs) for i in range(4)]
    usable_h_rs = REAL_H - 0.07
    rs_y = REAL_Y0 + 0.03 + (usable_h_rs - rs_bh) / 2

    rs_labels = [
        "Legal-source\ncandidates\n(60 pairs)",
        "Document /\narticle /\neffective-date\n/ source check",
        "24 final-ready\nlabel-0 pairs\n(36 non-ready)",
        "Neg.-case FP\ndiagnostic\n(n=24)",
    ]
    for i, (rx, lbl) in enumerate(zip(rs_xs, rs_labels)):
        face = "#fffbf0" if i in {0, 2, 3} else "#fbfbfb"
        add_box(ax, rx, rs_y, rs_bw, rs_bh, lbl, face=face, fontsize=6.9)
        if i < len(rs_xs) - 1:
            add_arrow(ax, rx + rs_bw, rs_y + rs_bh / 2,
                      rs_xs[i + 1], rs_y + rs_bh / 2)

    # ── Reliability evaluation zone (right column, full height) ────────────
    add_zone(ax, RIGHT_X0, EVAL_Y0, RIGHT_W, EVAL_H,
             "Reliability evaluation", color="#f0f4f0")

    ev_x  = RIGHT_X0 + 0.027
    ev_bw = RIGHT_W  - 0.054
    ev_bh = 0.105

    inner_y0 = EVAL_Y0 + 0.04
    inner_h  = EVAL_H  - 0.07
    n_eval   = 4
    ev_gap   = (inner_h - n_eval * ev_bh) / (n_eval + 1)
    eval_ys  = [inner_y0 + inner_h - (i + 1) * (ev_bh + ev_gap)
                for i in range(n_eval)]

    eval_labels = [
        "Random\nevaluation",
        "Topic / type\nholdouts",
        "Manual\nvalidation\n(N=300)",
        "Balanced\nhard eval\n(N=300)",
    ]
    for ey, elbl in zip(eval_ys, eval_labels):
        add_box(ax, ev_x, ey, ev_bw, ev_bh, elbl, face="#f8fff8", fontsize=7.2)

    # ── Arrows: synthetic splits → reliability evaluation ───────────────────
    # Use a trunk at the gap centre so no arrow crosses any box label.
    trunk_x  = 0.645
    syn_end_x = syn_xs[-1] + bw
    syn_mid_y = syn_y + bh / 2

    # Horizontal lead from last synthetic box to trunk
    add_arrow(ax, syn_end_x, syn_mid_y, trunk_x, syn_mid_y)

    # Vertical trunk from syn level down to lowest eval box midpoint
    lowest_mid = eval_ys[-1] + ev_bh / 2
    ax.plot([trunk_x, trunk_x], [lowest_mid, syn_mid_y],
            color="black", linewidth=0.95, zorder=1, solid_capstyle="round")

    # Horizontal arrows: trunk → each evaluation box (no diagonal, no crossing)
    for ey in eval_ys:
        ev_mid_y = ey + ev_bh / 2
        add_arrow(ax, trunk_x, ev_mid_y, ev_x, ev_mid_y)

    fig.savefig(OUT_DIR / "data_generation_pipeline.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "data_generation_pipeline.svg", bbox_inches="tight")


if __name__ == "__main__":
    main()
