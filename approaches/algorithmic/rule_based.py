"""Rule-based approach: sort a photo of rubbish into a bin by its colour.

The rule, in plain English:
    brown and vivid  ->  organics   (hue below 32 and saturation above 60)
    colourless       ->  garbage    (saturation below 30)
    anything else    ->  recycling

Hue and saturation are measured on the middle of the photo only, so the
background affects the result as little as possible.

How to use:
    1. Leave MODE = "train" and run it. It prints the rule's guesses for ten
       training photos so the rule can be checked. The test set is not opened.
    2. When the rule is final, set MODE = "test" and run it ONCE. It writes
       eval/algorithmic.csv (the 45 hand-labelled photos) and
       eval/algorithmic_full_test.csv (all 2,204 test photos).
       Do not change the rule after that.

    python approaches/algorithmic/rule_based.py

AI assistance: drafted with Claude (Anthropic), September 2026, then reviewed
and verified by Kunyuan Hu. See SOURCES.md section 8.
"""

import csv
from pathlib import Path

import cv2

# This file is in approaches/algorithmic/. The first .parent is algorithmic/,
# the second is approaches/, and the third is the project folder.
ROOT = Path(__file__).resolve().parent.parent.parent

TRAIN_LIST = ROOT / "data" / "splits" / "train.csv"
TEST_LIST = ROOT / "data" / "splits" / "test.csv"
BASELINE_IMAGES = ROOT / "data" / "labels" / "baseline_images"
OUT_45 = ROOT / "eval" / "algorithmic.csv"
OUT_FULL = ROOT / "eval" / "algorithmic_full_test.csv"

MODE = "test"      # "train" to check the rule, "test" for the one final run


def measure(path):
    """Return the average hue and saturation of the middle of one photo."""
    image = cv2.imread(str(path))
    if image is None:
        raise SystemExit(f"could not open {path}")

    image = image[38:218, 38:218]                   # keep the middle 70%
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)    # split colour into hue,
                                                    # saturation and brightness
    averages = cv2.mean(hsv)                        # one average per channel
    hue = averages[0]
    saturation = averages[1]
    return hue, saturation


def predict(hue, saturation):
    """Apply the rule. The first test that matches decides the bin."""
    if hue < 32 and saturation > 60:    # brown and vivid
        return "organics"
    if saturation < 30:                 # colourless
        return "garbage"
    return "recycling"                  # everything else


def check_on_training(how_many):
    """Print the rule's guess beside the correct bin for some training photos."""
    with open(TRAIN_LIST, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # The list is sorted by category, so taking the first few rows would give
    # ten photos of the same thing. Instead take rows spread evenly through it.
    gap = len(rows) // how_many
    for i in range(how_many):
        row = rows[i * gap]
        hue, saturation = measure(ROOT / row["path"])
        guess = predict(hue, saturation)
        if guess == row["stream"]:
            result = "right"
        else:
            result = "WRONG"
        print(f"{result:5}  guess {guess:<9}  true {row['stream']:<9}  "
              f"hue {hue:5.1f}  sat {saturation:5.1f}  {row['category']}")


def run_on_test():
    """Predict every test photo and write the two output files. Run ONCE."""
    # The 45 hand-labelled photos. These are the anonymised copies named
    # ex_001.png to ex_045.png, so the answer key is never opened. .stem turns
    # "ex_001.png" into "ex_001", matching the IDs in eval/human.csv.
    with open(OUT_45, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["example_id", "algorithmic_prediction"])
        for image_path in sorted(BASELINE_IMAGES.glob("ex_*.png")):
            hue, saturation = measure(image_path)
            writer.writerow([image_path.stem, predict(hue, saturation)])

    # Every photo in the test list. Only the "path" column is used. The
    # "stream" column holds the correct answers and is deliberately ignored.
    with open(TEST_LIST, encoding="utf-8") as f:
        test_rows = list(csv.DictReader(f))

    with open(OUT_FULL, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "algorithmic_prediction"])
        for row in test_rows:
            hue, saturation = measure(ROOT / row["path"])
            writer.writerow([row["path"], predict(hue, saturation)])

    print(f"wrote {OUT_45.relative_to(ROOT)} and {OUT_FULL.relative_to(ROOT)}")


if __name__ == "__main__":
    if MODE == "train":
        check_on_training(10)
    elif MODE == "test":
        run_on_test()