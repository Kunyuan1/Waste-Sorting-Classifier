"""Draw the deep learning architecture diagram for the bonus report (Figure 2).

One low row of boxes, left to right, from the photo to the bin. Each box has
a bold title and a short plain explanation. Grey = frozen (pretrained, never
changed); green = trained from scratch on our 10,150 training photos;
white = what goes in and comes out. The 1,280 numbers MobileNetV2 produces
are written on the arrow between the two halves. Brackets above group the
frozen part and the trained part.

Weight counts are from keras (MobileNetV2 without its top: 2,257,984; our
two layers: 81,984 and 195).

The figure is drawn at its printed size (6.5 inches wide), so the font
sizes here are the sizes on the page.

    python scripts/make_architecture_figure.py

Writes report/figure_ml_architecture.png.

AI assistance: drafted with Claude (Anthropic, claude-opus-5-5), November
2026, then reviewed by Kunyuan Hu. See SOURCES.md section 8.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "figure_ml_architecture.png"

FROZEN = "#d9d9d9"    # grey: pretrained weights, never changed
TRAINED = "#b7e1b0"   # green: trained from scratch
PLAIN = "white"       # not a layer: what goes in and comes out

# (title, explanation, colour, box width in inches). Left to right.
BOXES = [
    ("Photo", "256 × 256 photo,\nshrunk to\n224 × 224", PLAIN, 0.9),
    ("MobileNetV2", "pretrained on ImageNet;\nspots edges and textures\nFROZEN · 2,257,984 weights", FROZEN, 1.4),
    ("Hidden layer", "64 units, ReLU;\nlearns patterns per bin\nTRAINED · 81,984 weights", TRAINED, 1.3),
    ("Output layer", "3 units, softmax;\none probability per bin\nTRAINED · 195 weights", TRAINED, 1.15),
    ("Bin", "the most likely of\nrecycling, organics\nor garbage", PLAIN, 1.0),
]
# Space between box k and box k+1, and the label written above that arrow.
GAPS = [(0.1, ""), (0.45, "1,280\nnumbers"), (0.1, ""), (0.1, "")]

BOX_H = 0.72        # inches
TOP = 0.32          # room above the boxes for the brackets


def bracket(ax, x0, x1, y, text):
    """A line with short end ticks over x0..x1, and a label above it."""
    ax.plot([x0, x0, x1, x1], [y - 0.05, y, y, y - 0.05], color="black", linewidth=0.8)
    ax.text((x0 + x1) / 2, y + 0.03, text, ha="center", va="bottom", fontsize=7)


def main():
    # Left edge of each box.
    lefts, x = [], 0.0
    for k, box in enumerate(BOXES):
        lefts.append(x)
        x += box[3] + (GAPS[k][0] if k < len(GAPS) else 0)
    width = x

    fig = plt.figure(figsize=(width, BOX_H + TOP))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(0, BOX_H + TOP)
    ax.axis("off")

    for k, (title, text, colour, w) in enumerate(BOXES):
        x = lefts[k]
        ax.add_patch(FancyBboxPatch((x + 0.01, 0.01), w - 0.02, BOX_H - 0.02,
                                    boxstyle="round,pad=0,rounding_size=0.05",
                                    facecolor=colour, edgecolor="black", linewidth=0.8))
        ax.text(x + w / 2, BOX_H - 0.07, title, ha="center", va="top",
                fontsize=7.5, fontweight="bold")
        ax.text(x + w / 2, BOX_H - 0.24, text, ha="center", va="top",
                fontsize=6.5, linespacing=1.3)
        if k < len(GAPS):                            # arrow to the next box
            gap, label = GAPS[k]
            ax.annotate("", xy=(x + w + gap + 0.005, BOX_H / 2), xytext=(x + w - 0.005, BOX_H / 2),
                        arrowprops=dict(arrowstyle="-|>", linewidth=0.8, color="black",
                                        mutation_scale=7))
            if label:
                ax.text(x + w + gap / 2, BOX_H / 2 + 0.05, label, ha="center", va="bottom",
                        fontsize=6.5, linespacing=1.15)

    # Brackets: the frozen part (photo to the 1,280 numbers), the trained part.
    frozen_end = lefts[2] - 0.03
    bracket(ax, 0.03, frozen_end, BOX_H + 0.1, "Pretrained part (frozen): run once per photo")
    bracket(ax, lefts[2] + 0.03, lefts[3] + BOXES[3][3] - 0.03, BOX_H + 0.1,
            "New part: trained on our 10,150 training photos")

    fig.savefig(OUT, dpi=300)
    print(f"written to {OUT.relative_to(ROOT)} ({width:.2f} x {BOX_H + TOP:.2f} in)")


if __name__ == "__main__":
    main()
