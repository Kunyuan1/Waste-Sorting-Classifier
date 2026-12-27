"""Assemble the progress-report data files in submission/.

Uses only results that already exist; nothing is predicted or labelled again.

  human_eval.csv     a copy of eval/human.csv, unchanged
  symbolic_eval.csv  the rule's predictions for all 2,204 test photos
  ground_truth.csv   the correct bin for all 2,204 test photos
  test_sample.png    one test photo, opened by symbolic.py

Every test photo gets one ID shared by all three CSVs. The 45 hand-labelled
photos keep their IDs ex_001 to ex_045; the other 2,159 are numbered
test_0001 onwards, in the order they appear in data/splits/test.csv.

    python scripts/build_submission.py

AI assistance: drafted with Claude (Anthropic), October 2026, then reviewed
and verified by Kunyuan Hu. See SOURCES.md section 8.
"""

import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "submission"
SAMPLE_ID = "ex_007"        # which test photo to submit as the sample


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    test_rows = read_csv(ROOT / "data" / "splits" / "test.csv")
    key = read_csv(ROOT / "data" / "labels" / "human_baseline_KEY.csv")
    rule = {row["path"]: row["algorithmic_prediction"]
            for row in read_csv(ROOT / "eval" / "algorithmic_full_test.csv")}

    # The 45 hand-labelled photos already have IDs; look them up by path.
    id_of_path = {row["path"]: row["example_id"] for row in key}

    OUT.mkdir(exist_ok=True)
    truth_rows, rule_rows = [], []
    counter = 0
    for row in test_rows:
        path = row["path"]
        if path in id_of_path:
            example_id = id_of_path[path]
        else:
            counter += 1
            example_id = f"test_{counter:04d}"
        truth_rows.append([example_id, row["stream"], row["category"],
                           row["subset"], path])
        rule_rows.append([example_id, rule[path]])

    with open(OUT / "ground_truth.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["example_id", "label", "category", "photo_style", "path"])
        writer.writerows(truth_rows)

    with open(OUT / "symbolic_eval.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["example_id", "algorithmic_prediction"])
        writer.writerows(rule_rows)

    shutil.copyfile(ROOT / "eval" / "human.csv", OUT / "human_eval.csv")
    shutil.copyfile(ROOT / "data" / "labels" / "baseline_images" / f"{SAMPLE_ID}.png",
                    OUT / "test_sample.png")

    print(f"wrote {len(truth_rows)} rows to ground_truth.csv and symbolic_eval.csv")
    print(f"copied human_eval.csv and test_sample.png ({SAMPLE_ID})")


if __name__ == "__main__":
    main()
