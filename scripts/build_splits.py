"""Split the dataset into training, validation and test lists.

Each of the 29 usable categories has two folders of photos: "default" (studio
shots) and "real_world" (cluttered shots). This script shuffles each of those
folders separately and gives 70% of it to training, 15% to validation and 15%
to test. Splitting folder by folder means every category and both photo styles
appear in all three lists in the same proportions.

The shuffle uses a fixed starting number, so running this again produces
exactly the same three lists.

No image files are moved or copied. The output is three CSV files listing
which photo belongs to which list.

    python scripts/build_splits.py

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "data" / "kaggle" / "images" / "images"
MAPPING = ROOT / "data" / "mapping.csv"
OUT = ROOT / "data" / "splits"

SEED = 211
TRAIN_SHARE = 0.70
VAL_SHARE = 0.15          # test gets whatever is left over


def read_mapping():
    """Return a dictionary of category name -> stream, e.g. "eggshells" -> "organics"."""
    streams = {}
    with open(MAPPING, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            streams[row["kaggle_category"]] = row["stream"]
    return streams


def write_csv(path, rows):
    """Write a list of dictionaries to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "category", "subset", "stream"])
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main():
    streams = read_mapping()
    shuffler = random.Random(SEED)

    # One list per split. Rows get appended to these as we go.
    train_rows = []
    val_rows = []
    test_rows = []

    for category_folder in sorted(IMAGES.iterdir()):
        if not category_folder.is_dir():
            continue

        category = category_folder.name
        if category not in streams:
            raise SystemExit(f"{category} is missing from mapping.csv")

        stream = streams[category]
        if stream == "excluded":
            print(f"  skipping {category} (excluded in mapping.csv)")
            continue

        for subset in ("default", "real_world"):
            subset_folder = category_folder / subset
            if not subset_folder.is_dir():
                continue

            # Sort first so the starting order is always the same, then shuffle.
            photos = sorted(p for p in subset_folder.iterdir()
                            if p.suffix.lower() == ".png")
            shuffler.shuffle(photos)

            # Work out where to cut the shuffled list.
            n_train = int(len(photos) * TRAIN_SHARE)
            n_val = int(len(photos) * VAL_SHARE)

            for position, photo in enumerate(photos):
                row = {
                    "path": photo.relative_to(ROOT).as_posix(),
                    "category": category,
                    "subset": subset,
                    "stream": stream,
                }
                if position < n_train:
                    train_rows.append(row)
                elif position < n_train + n_val:
                    val_rows.append(row)
                else:
                    test_rows.append(row)

    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, rows in (("train", train_rows), ("val", val_rows), ("test", test_rows)):
        rows.sort(key=lambda r: r["path"])
        write_csv(OUT / f"{name}.csv", rows)
        total += len(rows)

        # Count how many rows landed in each stream, for the printout.
        counts = {}
        for row in rows:
            counts[row["stream"]] = counts.get(row["stream"], 0) + 1
        summary = "  ".join(f"{s}={counts[s]}" for s in sorted(counts))
        print(f"  {name:5} {len(rows):6}   {summary}")

    print(f"\n{total} images written to {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
