"""Look for near-copies of the same photo on both sides of the split.

The split guarantees that no file is in two sets, but the same picture can
exist twice under different file names (resized, recompressed, re-saved).
If a test photo has a near-copy in the training set, a trained model may
simply remember it, and its test score would be too optimistic.

Method: shrink every photo to a tiny 16 x 16 colour thumbnail. Each
thumbnail square holds three numbers (red, green, blue), each from 0 to 255.
Two copies of one picture give almost the same numbers; unrelated pictures
differ a lot. For every test (and validation) photo, the script finds the
training photo whose thumbnail is closest, measured as the average gap
between matching numbers (0 = identical thumbnails, 255 = as different as
possible).

(A first version used an 8 x 8 black-and-white thumbnail with each square
marked only lighter or darker than average. That was too crude: many
unrelated photos got identical marks. See FINDINGS.md.)

The computer only flags suspects. Whether a flagged pair really is the same
picture is decided by looking at the side-by-side sheet it writes.

    python scripts/check_duplicates.py

Writes, for test and for validation:
    analysis/duplicates_<split>_vs_train.csv   every photo, its closest
                                               training photo, and the
                                               average gap between them
    analysis/duplicates_<split>_vs_train.png   the pairs around the cut-off,
                                               side by side, to check by eye

AI assistance: drafted with Claude (Anthropic, claude-opus-5-5), November
2026, then reviewed and verified by Kunyuan Hu. Course policy requires
AI-generated material to be indicated; see SOURCES.md section 8.
"""

import csv
from pathlib import Path

import cv2                       # reads the photos and shrinks them
import matplotlib.pyplot as plt  # draws the side-by-side sheet
import numpy as np               # compares thousands of fingerprints at once

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "data" / "splits"
OUT = ROOT / "analysis"

THUMB = 16         # thumbnail is 16 x 16 squares, 3 colour numbers each
SUSPECT_AT = 2.0   # below this, pairs checked by eye were the same picture (FINDINGS F22)
SHEET_PAIRS = 30   # how many pairs to draw on the sheet


def read_split(name):
    """Return the rows of one split manifest (path, category, subset, stream)."""
    with open(SPLITS / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fingerprint(path):
    """The 16 x 16 colour thumbnail, flattened into one row of 768 numbers."""
    image = cv2.imread(str(ROOT / path))
    if image is None:
        raise SystemExit(f"could not read {path}")
    # INTER_AREA averages all the pixels that fall in each square, which is
    # the right way to shrink a picture a lot.
    small = cv2.resize(image, (THUMB, THUMB), interpolation=cv2.INTER_AREA)
    return small.flatten()


def fingerprints(rows, label):
    """One thumbnail per row, stacked into a table of shape (photos, 768).
    float32 so that subtracting two thumbnails can go below zero."""
    print(f"shrinking {len(rows)} {label} photos...")
    return np.array([fingerprint(r["path"]) for r in rows], dtype=np.float32)


def closest_matches(query_prints, train_prints):
    """For each query photo: the index of the most similar training photo,
    and the average gap between their thumbnails."""
    best_index, best_diff = [], []
    for thumb in query_prints:
        # Compare this one thumbnail with every training thumbnail at once:
        # subtract, drop the minus signs, and average the 768 gaps per photo.
        diffs = np.abs(train_prints - thumb).mean(axis=1)
        i = int(diffs.argmin())
        best_index.append(i)
        best_diff.append(round(float(diffs[i]), 2))
    return best_index, best_diff


def write_table(split, rows, train, best_index, best_diff):
    path = OUT / f"duplicates_{split}_vs_train.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([f"{split}_path", f"{split}_category", f"{split}_stream",
                    "train_path", "train_category", "train_stream",
                    "average_gap"])
        for r, i, d in zip(rows, best_index, best_diff):
            t = train[i]
            w.writerow([r["path"], r["category"], r["stream"],
                        t["path"], t["category"], t["stream"], d])
    print(f"written to {path.relative_to(ROOT)}")


def draw_sheet(split, rows, train, best_index, best_diff):
    """Pairs whose gap is just around the cut-off, one pair per row: query
    photo left, training right. These are the hardest cases to call, so they
    are the ones worth checking by eye."""
    by_gap = sorted(range(len(rows)), key=lambda k: best_diff[k])
    cut = sum(d < SUSPECT_AT for d in best_diff)   # first pair past the cut-off
    start = max(0, cut - SHEET_PAIRS // 2)
    order = by_gap[start:start + SHEET_PAIRS]
    fig, axes = plt.subplots(len(order), 2, figsize=(5, 2.4 * len(order)))
    for row_axes, k in zip(axes, order):
        pair = [(rows[k], split), (train[best_index[k]], "train")]
        for ax, (r, side) in zip(row_axes, pair):
            image = cv2.imread(str(ROOT / r["path"]))
            ax.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            ax.set_title(f"{side}: {r['category']}\n{Path(r['path']).name}",
                         fontsize=7)
            ax.axis("off")
        row_axes[0].text(-0.08, 0.5, f"gap {best_diff[k]}",
                         transform=row_axes[0].transAxes, rotation=90,
                         va="center", ha="right", fontsize=8)
    fig.tight_layout()
    path = OUT / f"duplicates_{split}_vs_train.png"
    fig.savefig(path, dpi=80)
    plt.close(fig)
    print(f"written to {path.relative_to(ROOT)}")


def report(split, rows, train, best_index, best_diff):
    print(f"\n=== {split} vs train ({len(rows)} {split} photos) ===")
    print("average gap to the closest training photo:")
    edges = [0, 1, 2, 3, 5, 8, 12, 20, 256]
    for low, high in zip(edges, edges[1:]):
        n = sum(low <= d < high for d in best_diff)
        print(f"  {low:>3} to under {high:>3}: {n:>5} photos")

    suspects = [k for k, d in enumerate(best_diff) if d < SUSPECT_AT]
    same_category = sum(rows[k]["category"] == train[best_index[k]]["category"]
                        for k in suspects)
    print(f"same picture (gap under {SUSPECT_AT}): {len(suspects)}, "
          f"of which {same_category} are the same item type")
    write_table(split, rows, train, best_index, best_diff)
    draw_sheet(split, rows, train, best_index, best_diff)


def main():
    train = read_split("train")
    train_prints = fingerprints(train, "train")
    for split in ["test", "val"]:
        rows = read_split(split)
        best_index, best_diff = closest_matches(fingerprints(rows, split),
                                                train_prints)
        report(split, rows, train, best_index, best_diff)


if __name__ == "__main__":
    main()
