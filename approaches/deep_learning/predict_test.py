"""Deep learning approach, step 3: the ONE run on the test set.

Uses the model chosen on the validation set (hidden layer of 64 units, see
the Lab 5 worksheet Q4): frozen MobileNetV2 followed by the trained layers
saved by train.py. Nothing is trained or changed here.

Writes, in the same format as the symbolic approach's files:
    eval/deep_learning.csv            the 45 hand-labelled photos (ex_001...)
    eval/deep_learning_full_test.csv  all 2,204 test photos

Run it ONCE. It refuses to run if the output files already exist, so the
test results cannot be overwritten by a later, changed model.

    python approaches/deep_learning/predict_test.py

AI assistance: drafted with Claude (Anthropic), October 2026, based on the
author's rule_based.py test run, then reviewed by Kunyuan Hu.
See SOURCES.md section 8.
"""

import csv
import os
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import numpy as np

# Same photo loading and bin order as extract_features.py, so test photos
# are prepared exactly like the training photos were.
from extract_features import BINS, IMAGE_SIZE, load_batch

ROOT = Path(__file__).resolve().parent.parent.parent
HERE = ROOT / "approaches" / "deep_learning"
TEST_LIST = ROOT / "data" / "splits" / "test.csv"
BASELINE_IMAGES = ROOT / "data" / "labels" / "baseline_images"
OUT_45 = ROOT / "eval" / "deep_learning.csv"
OUT_FULL = ROOT / "eval" / "deep_learning_full_test.csv"

CHOSEN_HEAD = HERE / "head_hidden64.keras"   # chosen on validation macro-F1
BATCH = 64


def predict_bins(base, head, paths):
    """The predicted bin name for each photo path."""
    names = []
    for start in range(0, len(paths), BATCH):
        batch = load_batch(paths[start:start + BATCH])
        features = base.predict(batch, verbose=0)        # 1,280 numbers per photo
        probabilities = head.predict(features, verbose=0)  # 3 per photo
        names += [BINS[i] for i in np.argmax(probabilities, axis=1)]
        print(f"  {min(start + BATCH, len(paths))}/{len(paths)}", end="\r")
    print()
    return names


def write_csv(path, id_column, ids, predictions):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([id_column, "deep_learning_prediction"])
        for example_id, prediction in zip(ids, predictions):
            writer.writerow([example_id, prediction])


def main():
    if OUT_45.exists() or OUT_FULL.exists():
        raise SystemExit("Test predictions already exist. The test set is run once only.")

    base = keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False, weights="imagenet", pooling="avg")
    base.trainable = False
    head = keras.models.load_model(CHOSEN_HEAD)

    # The 45 hand-labelled photos, as the anonymised copies ex_001.png ...
    # .stem turns "ex_001.png" into "ex_001", the ID used in eval/human.csv.
    images_45 = sorted(BASELINE_IMAGES.glob("ex_*.png"))
    print("human evaluation subset")
    predictions_45 = predict_bins(base, head, images_45)
    write_csv(OUT_45, "example_id", [p.stem for p in images_45], predictions_45)

    # Every test photo. Only the "path" column is read; the "stream" column
    # holds the correct answers and is deliberately ignored.
    with open(TEST_LIST, encoding="utf-8") as f:
        test_paths = [row["path"] for row in csv.DictReader(f)]
    print("full test set")
    predictions_full = predict_bins(base, head, test_paths)
    write_csv(OUT_FULL, "path", test_paths, predictions_full)

    print(f"wrote {OUT_45.relative_to(ROOT)} and {OUT_FULL.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
