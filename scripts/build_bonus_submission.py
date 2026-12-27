"""Assemble the data files for the bonus progress report in bonus_submission/.

Uses only results that already exist; nothing is predicted or labelled again.
The October progress report folder (submission/) is left untouched.

  symbolic.py, human_eval.csv, symbolic_eval.csv, test_sample.png
                     copied unchanged from submission/
  ground_truth.csv   submission/ground_truth.csv plus one new column,
                     copy_in_training: "yes" if the photo also appears in the
                     training set (FINDINGS F22), otherwise "no"
  ml_eval.csv        deep learning predictions for all 2,204 test photos
  llm_eval.csv       LLM predictions for all 2,204 test photos
  head_hidden64.keras  the trained layers that ml_inference.py loads

Every CSV uses the same photo IDs as ground_truth.csv (ex_001 ... for the 45
hand-labelled photos, test_0001 ... for the rest).

    python scripts/build_bonus_submission.py

AI assistance: drafted with Claude (Anthropic, claude-opus-5-5), November
2026, then reviewed and verified by Kunyuan Hu. See SOURCES.md section 8.
"""

import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "submission"
OUT = ROOT / "bonus_submission"
COPY_GAP = 2.0   # same cut-off as scripts/check_duplicates.py (FINDINGS F22)


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    truth = read_csv(OLD / "ground_truth.csv")   # has example_id and path

    # 1. Files carried over unchanged from the progress report.
    for name in ["symbolic.py", "human_eval.csv", "symbolic_eval.csv", "test_sample.png"]:
        shutil.copyfile(OLD / name, OUT / name)

    # 2. ground_truth.csv with the copy_in_training column.
    gap = {row["test_path"]: float(row["average_gap"])
           for row in read_csv(ROOT / "analysis" / "duplicates_test_vs_train.csv")}
    rows = []
    for row in truth:
        copy = "yes" if gap[row["path"]] < COPY_GAP else "no"
        rows.append([row["example_id"], row["label"], row["category"],
                     row["photo_style"], copy, row["path"]])
    write_csv(OUT / "ground_truth.csv",
              ["example_id", "label", "category", "photo_style",
               "copy_in_training", "path"], rows)

    # 3. The two new prediction files, keyed by the same IDs.
    #    The saved test runs (2026-11-17) list photos by path, so look each
    #    photo's prediction up by its path.
    for source, column, out_name, out_column in [
            ("deep_learning_full_test.csv", "deep_learning_prediction", "ml_eval.csv", "ml_prediction"),
            ("llm_full_test.csv", "llm_prediction", "llm_eval.csv", "llm_prediction")]:
        prediction = {row["path"]: row[column] for row in read_csv(ROOT / "eval" / source)}
        write_csv(OUT / out_name, ["example_id", out_column],
                  [[row["example_id"], prediction[row["path"]]] for row in truth])

    # 4. The trained layers chosen on validation (64 hidden units, F20).
    shutil.copyfile(ROOT / "approaches" / "deep_learning" / "head_hidden64.keras",
                    OUT / "head_hidden64.keras")

    copies = sum(r[4] == "yes" for r in rows)
    print(f"wrote {len(rows)} rows to ground_truth.csv ({copies} with a copy in training),")
    print("ml_eval.csv and llm_eval.csv; copied symbolic.py, human_eval.csv,")
    print("symbolic_eval.csv, test_sample.png and head_hidden64.keras")


if __name__ == "__main__":
    main()
