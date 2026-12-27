"""Pick the photos a person will sort by hand, and hide their category names.

Takes an equal number of test photos from each of the three streams, copies
them to a flat folder under neutral names (ex_001.png, ex_002.png, ...), and
writes a blank spreadsheet to fill in. The renaming matters: the original file
path contains the category name, which would give the answer away.

The answers are written separately to data/labels/human_baseline_KEY.csv,
which should stay closed until the hand labelling is finished.

    python scripts/sample_baseline.py

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST = ROOT / "data" / "splits" / "test.csv"
LABELS = ROOT / "data" / "labels"
EVAL = ROOT / "eval"
IMAGES_OUT = LABELS / "baseline_images"

SEED = 211
PER_STREAM = 15

# The correct answer for these two cannot be seen in a photograph: an aerosol
# can depends on a hazard symbol, a glass bottle on whether it held alcohol.
# Forcing them into the sample means that limit gets measured, not missed.
MUST_INCLUDE = {"aerosol_cans": 2, "glass_beverage_bottles": 2}


def stop_if_already_labelled():
    """Refuse to run if eval/human.csv already has answers in it.

    Regenerating the sample would overwrite completed hand labelling.
    """
    existing = EVAL / "human.csv"
    if not existing.exists():
        return
    with open(existing, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("human_prediction", "").strip():
                raise SystemExit(
                    "eval/human.csv already contains labels.\n"
                    "Regenerating would destroy them. Move that file aside first "
                    "if you really mean to rebuild the sample."
                )


def pick_spread_across_categories(shuffler, photos_by_category, how_many, already_chosen):
    """Pick `how_many` photos, taken as evenly as possible from each category.

    Works like dealing cards. Shuffle each category's pile, then deal one photo
    from every pile, then a second from every pile, and so on. Taking the first
    `how_many` off that dealt sequence gives an even spread across categories.
    """
    piles = {category: [photo for photo in photos if photo not in already_chosen]
             for category, photos in photos_by_category.items()}
    for pile in piles.values():
        shuffler.shuffle(pile)

    category_order = sorted(piles)
    shuffler.shuffle(category_order)

    dealt = []
    for depth in range(max(len(pile) for pile in piles.values())):
        for category in category_order:
            if depth < len(piles[category]):
                dealt.append(piles[category][depth])

    still_needed = how_many - len(already_chosen)
    return list(already_chosen) + dealt[:still_needed]


def group_by(rows, key):
    """Group a list of dictionaries into {value: [rows with that value]}."""
    groups = {}
    for row in rows:
        groups.setdefault(row[key], []).append(row)
    return groups


def main():
    stop_if_already_labelled()

    if not TEST.exists():
        raise SystemExit("run scripts/build_splits.py first")

    with open(TEST, encoding="utf-8") as f:
        test_rows = list(csv.DictReader(f))

    shuffler = random.Random(SEED)
    sample = []

    for stream in sorted(group_by(test_rows, "stream")):
        photos_by_category = group_by(
            [r for r in test_rows if r["stream"] == stream], "category")

        # First take the photos we insist on including.
        forced = []
        for category, count in MUST_INCLUDE.items():
            if category in photos_by_category:
                pile = list(photos_by_category[category])
                shuffler.shuffle(pile)
                forced.extend(pile[:count])

        sample.extend(pick_spread_across_categories(
            shuffler, photos_by_category, PER_STREAM, forced))

    # Shuffle so that consecutive example IDs are not all the same stream.
    shuffler.shuffle(sample)

    if IMAGES_OUT.exists():
        shutil.rmtree(IMAGES_OUT)
    IMAGES_OUT.mkdir(parents=True, exist_ok=True)
    EVAL.mkdir(parents=True, exist_ok=True)

    blank_form = []
    answer_key = []
    for number, row in enumerate(sample, start=1):
        example_id = f"ex_{number:03d}"
        shutil.copy2(ROOT / row["path"], IMAGES_OUT / f"{example_id}.png")
        blank_form.append({"example_id": example_id,
                           "human_prediction": "", "notes": ""})
        answer_key.append({"example_id": example_id,
                           "path": row["path"],
                           "category": row["category"],
                           "subset": row["subset"],
                           "stream": row["stream"]})

    with open(EVAL / "human.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["example_id", "human_prediction", "notes"])
        writer.writeheader()
        for row in blank_form:
            writer.writerow(row)

    with open(LABELS / "human_baseline_KEY.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["example_id", "path", "category", "subset", "stream"])
        writer.writeheader()
        for row in answer_key:
            writer.writerow(row)

    counts = {}
    for row in answer_key:
        counts[row["stream"]] = counts.get(row["stream"], 0) + 1

    print(f"{len(sample)} photos sampled from the test list")
    print("  by stream:", counts)
    print(f"  images    -> {IMAGES_OUT.relative_to(ROOT)}/")
    print("  fill this -> eval/human.csv")
    print("  DO NOT OPEN data/labels/human_baseline_KEY.csv until finished")


if __name__ == "__main__":
    main()
