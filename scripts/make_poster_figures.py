"""Draw the two poster figures from the final submission's CSV files.

  poster/figures/results.png   macro-F1 of every approach on the 45 shared photos,
                               the full test set and the test photos with no copy
                               in training, with 95% bootstrap intervals
  poster/figures/examples.png  six photos from the 45, the expected bin, and what
                               each of the four approaches answered

Every number is computed by final_submission/eval.py's own functions (imported
below), so the figure and eval.py's printout always agree.

    python scripts/make_poster_figures.py

AI assistance: first draft by Claude (Anthropic), November 2026; reviewed and
run by Kunyuan Hu. See SOURCES.md section 8.
"""

import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")            # draw to files, no window
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

ROOT = Path(__file__).resolve().parent.parent
FINAL = ROOT / "final_submission"
OUT = ROOT / "poster" / "figures"
PHOTOS = ROOT / "data" / "labels" / "baseline_images"   # the anonymised 45, ex_001.png ...

# Load final_submission/eval.py as a module, to reuse its scoring functions.
spec = importlib.util.spec_from_file_location("final_eval", FINAL / "eval.py")
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)

# One fixed colour and texture per approach, in the same order everywhere.
# Colour-blind checked (dataviz validator); the texture and the labels mean the
# figure never relies on colour alone.
APPROACHES = [  # (name in eval.py, label on the poster, colour, hatch)
    ("Human baseline", "Human", "#2a78d6", ""),
    ("Symbolic approach", "Rule (OpenCV)", "#eb6834", "//"),
    ("Deep learning", "Deep learning", "#1baf7a", ".."),
    ("LLM prompting", "LLM (Gemma 4)", "#eda100", "xx"),
]
INK, MUTED = "#0b0b0b", "#52514e"

EXAMPLES = [  # (photo ID, short description of the item)
    ("ex_011", "foam cups"),
    ("ex_007", "can shaped into a rose"),
    ("ex_040", "plastic cup lids"),
    ("ex_025", "coffee grounds"),
    ("ex_027", "magazines"),
    ("ex_026", "clothing"),
]


def load():
    """Ground truth and {approach name: {photo ID: predicted bin}}, via eval.py's reader."""
    truth = {r["example_id"]: r for r in ev.read_csv("ground_truth.csv")}
    preds = {"Human baseline": {r["example_id"]: r["human_prediction"].strip()
                                for r in ev.read_csv("human_eval.csv")}}
    for name, file, column in ev.FULL_TEST_APPROACHES:
        preds[name] = {r["example_id"]: r[column].strip() for r in ev.read_csv(file)}
    return truth, preds


def results_figure(truth, preds):
    subset = [i for i in truth if i in preds["Human baseline"]]
    full = list(truth)
    no_copy = [i for i in full if truth[i]["copy_in_training"] == "no"]
    groups = [(f"45 shared photos\n(human-labelled)", subset, True),
              (f"Full test set\n({len(full):,} photos)", full, False),
              (f"Test photos with no\ncopy in training ({len(no_copy):,})", no_copy, False)]

    fig, ax = plt.subplots(figsize=(16, 8.5))
    width = 0.2
    for g, (title, ids, with_human) in enumerate(groups):
        names = [a for a in APPROACHES if with_human or a[0] != "Human baseline"]
        approaches = {name: preds[name] for name, *_ in names}
        boot = ev.bootstrap(ids, approaches, truth)   # same redraws as eval.py
        start = g - width * (len(names) - 1) / 2
        for k, (name, label, colour, hatch) in enumerate(names):
            x = start + k * width
            score = ev.scores_on(ids, preds[name], truth)[0]
            low, high = ev.interval(boot[name])
            ax.bar(x, score, width - 0.02, color=colour, hatch=hatch,
                   edgecolor="white", linewidth=0, label=label if g == 0 else None)
            ax.errorbar(x, score, yerr=[[score - low], [high - score]],
                        color=INK, capsize=6, linewidth=1.5)
            ax.text(x, high + 0.02, f"{score:.2f}", ha="center", va="bottom",
                    fontsize=17, color=INK)

    # Reference: always answering "recycling" on the full test set.
    ax.plot([1 - 0.35, 1 + 0.35], [0.272, 0.272], linestyle="--", color=MUTED, linewidth=2)
    ax.text(1 + 0.37, 0.272, 'always\n"recycling"\n0.27', va="center", fontsize=14, color=MUTED)

    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([t for t, *_ in groups], fontsize=18, color=INK)
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.tick_params(axis="y", labelsize=16, colors=MUTED)
    ax.set_ylabel("Macro-F1 (higher is better)", fontsize=18, color=INK)
    ax.grid(axis="y", color="#e6e5e0", linewidth=1)
    ax.set_axisbelow(True)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=4, fontsize=17,
              frameon=False, handlelength=2.5, handleheight=1.2)
    fig.text(0.01, 0.01, "Error bars: 95% bootstrap intervals (1,000 redraws, seed 211). "
             "The human labelled only the 45 shared photos.", fontsize=13, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "results.png", dpi=300)
    plt.close(fig)


# Short names for the examples figure, so each answer fits under its photo.
SHORT = {"Human baseline": "Human", "Symbolic approach": "Rule",
         "Deep learning": "DL", "LLM prompting": "LLM"}


def examples_figure(truth, preds):
    # One row of six photos, each with its answers underneath. Drawn at the
    # size it is placed on the poster (22 in wide), so the text stays >= 20 pt.
    fig, axes = plt.subplots(2, 6, figsize=(22, 7.6),
                             gridspec_kw={"height_ratios": [3.6, 2.2]})
    for k, (photo_id, description) in enumerate(EXAMPLES):
        photo_ax, text_ax = axes[0, k], axes[1, k]
        expected = truth[photo_id]["label"]

        photo_ax.imshow(mpimg.imread(PHOTOS / f"{photo_id}.png"))
        photo_ax.set_xticks([]), photo_ax.set_yticks([])
        photo_ax.set_title(f"{description}\nexpected: {expected.upper()}",
                           fontsize=21, color=INK, pad=8)
        for side in photo_ax.spines.values():
            side.set_edgecolor("#e6e5e0")

        text_ax.axis("off")
        for row, (name, *_) in enumerate(APPROACHES):
            answer = preds[name][photo_id]
            right = answer == expected
            text_ax.text(0.02, 0.95 - row * 0.25,
                         f"{'✓' if right else '✗'} {SHORT[name]}: {answer}",
                         fontsize=21, color=INK if right else "#b3261e",
                         fontweight="normal" if right else "bold",
                         transform=text_ax.transAxes, va="top")
    fig.tight_layout(h_pad=0.4, w_pad=0.8)
    # bbox_inches="tight" keeps titles that reach past the figure edge
    fig.savefig(OUT / "examples.png", dpi=300, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    truth, preds = load()
    results_figure(truth, preds)
    examples_figure(truth, preds)
    print(f"wrote {OUT / 'results.png'} and {OUT / 'examples.png'}")


if __name__ == "__main__":
    main()
