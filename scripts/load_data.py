"""Lab 3, Part 1: load the data and visualise one example.

Confirms that the split manifests load with pandas and that an individual
image loads with OpenCV. Writes one figure showing a single training example
in colour, in grayscale, and as Canny edges.

    python scripts/load_data.py

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

from pathlib import Path

import cv2                       # reads image files and does the edge detection
import matplotlib.pyplot as plt  # saves the figure
import pandas as pd              # reads the split manifests (CSV tables)

# Path(__file__) is this file; .parent is scripts/; .parent.parent is the
# project root. Building paths from here means the script works no matter
# which directory it is run from.
ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "data" / "splits"
OUT = ROOT / "analysis" / "one_example.png"


def main():
    # --- Part 1a: load the metadata tables ------------------------------
    # Each manifest has one row per image: path, category, subset, stream.
    train = pd.read_csv(SPLITS / "train.csv")
    test = pd.read_csv(SPLITS / "test.csv")

    print("train.csv")
    print(train.head())          # the first five rows, to eyeball the columns
    print(train.dtypes)          # the type pandas inferred for each column
    print(f"rows: {len(train)}")
    print(f"test rows: {len(test)}\n")

    # value_counts() counts how many rows have each distinct value.
    print("training images per stream:")
    print(train["stream"].value_counts(), "\n")

    # --- Part 1b: load a single image -----------------------------------
    # Take the first training row. .iloc[0] selects by position, not by label.
    row = train.iloc[0]
    path = ROOT / row["path"]

    # imread returns a NumPy array of shape (height, width, 3). OpenCV orders
    # the three colour channels blue, green, red - not the usual RGB.
    image = cv2.imread(str(path))
    if image is None:
        raise SystemExit(f"could not read {path}")

    # cvtColor converts between colour spaces. Dropping colour leaves a single
    # brightness value per pixel, so the shape loses its third dimension.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # GaussianBlur smooths the image so that fine texture does not register as
    # an edge. (7, 7) is the size of the averaging window; 0 tells OpenCV to
    # pick the spread of the blur from that size.
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)

    # Canny keeps pixels where brightness changes sharply. 50 and 140 are the
    # two thresholds: above 140 is definitely an edge, below 50 is definitely
    # not, and in between counts only if it connects to a definite edge.
    edges = cv2.Canny(blurred, 50, 140)

    print(f"example:  {row['path']}")
    print(f"category: {row['category']}  ({row['subset']})")
    print(f"stream:   {row['stream']}")
    print(f"colour shape: {image.shape}   (height, width, channels)")
    print(f"gray shape:   {gray.shape}   (height, width)")
    print(f"edge pixels:  {int((edges > 0).sum())} of {edges.size}")

    # --- Part 1c: visualise it ------------------------------------------
    # One row of three panels, so the same item can be seen three ways.
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.4))

    # Matplotlib expects red-green-blue order, so the channels are reversed.
    axes[0].imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    axes[0].set_title("colour")
    axes[1].imshow(gray, cmap="gray")
    axes[1].set_title("grayscale")
    axes[2].imshow(edges, cmap="gray")
    axes[2].set_title("Canny edges")

    for ax in axes:
        ax.axis("off")           # hide the pixel-coordinate axes

    fig.suptitle(f"{row['category']} -> {row['stream']}")
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=120)
    print(f"\nfigure written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
