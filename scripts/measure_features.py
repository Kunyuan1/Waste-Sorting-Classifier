"""Measure simple properties of the training photos, averaged per category.

A measuring instrument, not a classifier. It reports numbers a person can look
at to decide which properties tell one kind of rubbish from another. Choosing
the rule from these numbers is a human job.

Only the middle of each photo is measured. Measuring the whole photo described
the backgrounds as much as the items: white plastic cutlery came out "green"
because the tablecloth behind it was. These are mostly product shots with the
item in the centre, so cropping to the middle removes most of the background
without ever removing the item.

Only data/splits/train.csv is read. The test list is never opened.

    python scripts/measure_features.py

Writes analysis/features_object_only.csv - one row per category.

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ROOT / "data" / "splits" / "train.csv"
OUT = ROOT / "analysis" / "features_object_only.csv"
OUT_PER_PHOTO = ROOT / "analysis" / "measurements_per_photo.csv"

PER_SUBSET = 20        # photos per category from each of "default" and "real_world"

# Photos are 256x256. Keeping pixels 38 to 218 leaves the middle 70%.
CROP_FROM, CROP_TO = 38, 218

# Settings for Canny, which marks pixels where brightness changes sharply.
# A change stronger than EDGE_HIGH is always an edge; weaker than EDGE_LOW is
# never one; in between counts only if it touches a definite edge.
EDGE_LOW, EDGE_HIGH = 50, 140

# Settings for HoughCircles, which has every edge pixel vote for the circles it
# could lie on. MIN_VOTES is how many votes a circle needs to be reported;
# MIN_RADIUS and MAX_RADIUS bound the sizes we look for, in pixels.
MIN_VOTES, MIN_RADIUS, MAX_RADIUS = 30, 8, 90

# Settings for HoughLinesP, the same idea for straight lines. A line needs
# LINE_VOTES votes and must be at least MIN_LINE_LENGTH pixels long.
LINE_VOTES, MIN_LINE_LENGTH = 60, 40

COLUMNS = ["mean_hue", "hue_spread", "mean_saturation", "mean_brightness",
           "brightness_spread", "edge_density", "hough_circles", "hough_lines"]


def measure(path):
    """Measure one photo. Returns a dictionary, or None if it will not open."""
    image = cv2.imread(str(path))
    if image is None:
        return None

    # Keep the middle of the photo and throw the border away.
    image = image[CROP_FROM:CROP_TO, CROP_FROM:CROP_TO]

    # HSV splits colour into which colour (hue), how vivid (saturation) and how
    # bright (value). meanStdDev gives the average and the spread of all three
    # in one call.
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    means, spreads = cv2.meanStdDev(hsv)

    # Blur first so that fine texture does not register as an edge.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)
    edges = cv2.Canny(blurred, EDGE_LOW, EDGE_HIGH)

    circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=30,
                               param1=EDGE_HIGH, param2=MIN_VOTES,
                               minRadius=MIN_RADIUS, maxRadius=MAX_RADIUS)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=LINE_VOTES,
                            minLineLength=MIN_LINE_LENGTH, maxLineGap=8)

    return {
        "mean_hue": means[0][0],              # 0-179: low is orange/brown, mid green
        "hue_spread": spreads[0][0],          # large means many different colours
        "mean_saturation": means[1][0],       # 0 is grey or white, 255 is vivid
        "mean_brightness": means[2][0],
        "brightness_spread": spreads[2][0],   # large means patchy or textured
        "edge_density": cv2.countNonZero(edges) / edges.size,
        "hough_circles": 0 if circles is None else len(circles[0]),
        "hough_lines": 0 if lines is None else len(lines),
    }


def read_photo_lists():
    """Return {category: {"stream": s, "photos": [paths]}} from the training list."""
    categories = {}
    with open(TRAIN, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            category = row["category"]
            if category not in categories:
                categories[category] = {"stream": row["stream"], "photos": [],
                                        "default": 0, "real_world": 0}
            info = categories[category]
            # Take the first PER_SUBSET of each photo style, so studio and
            # real-world shots are represented equally.
            if info[row["subset"]] < PER_SUBSET:
                info[row["subset"]] += 1
                info["photos"].append(row["path"])
    return categories


def main():
    categories = read_photo_lists()
    results = []
    per_photo = []        # every photo's own numbers, not just the averages

    for category in sorted(categories):
        info = categories[category]

        measurements = []
        for path in info["photos"]:
            result = measure(ROOT / path)
            if result is not None:
                measurements.append(result)
                per_photo.append(dict(result, path=path, category=category,
                                      stream=info["stream"]))
        if not measurements:
            continue

        # Average each column over the photos we measured.
        row = {"category": category, "stream": info["stream"],
               "n_measured": len(measurements)}
        for column in COLUMNS:
            values = [result[column] for result in measurements]
            row[column] = round(sum(values) / len(values), 4)
        results.append(row)
        print(f"  {category:<28} {info['stream']:<10} {len(measurements)} photos")

    results.sort(key=lambda row: (row["stream"], row["category"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["category", "stream", "n_measured"] + COLUMNS)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    # Also save every photo's own numbers, so a threshold can be checked
    # against individual photos rather than only category averages.
    with open(OUT_PER_PHOTO, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["path", "category", "stream"] + COLUMNS)
        writer.writeheader()
        for row in per_photo:
            writer.writerow({key: row[key] for key in writer.fieldnames})

    print(f"\nwrote {OUT.relative_to(ROOT)}")
    print(f"wrote {OUT_PER_PHOTO.relative_to(ROOT)}  ({len(per_photo)} photos)")


if __name__ == "__main__":
    main()
