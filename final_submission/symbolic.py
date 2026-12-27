"""Symbolic (rule-based) approach: sort a photo of rubbish into a bin by colour.

The rule:
    brown and vivid  ->  organics   (hue below 32 and saturation above 60)
    colourless       ->  garbage    (saturation below 30)
    anything else    ->  recycling

Hue and saturation are averaged over the middle 70% of the photo, so the
background affects the result as little as possible. The thresholds were
chosen on training photos only, and were not changed after the test run.

Run from this folder to predict the bin of test_sample.png:

    python symbolic.py

AI assistance: drafted with Claude (Anthropic), September-October 2026, then
reviewed and verified by Kunyuan Hu.
"""

from pathlib import Path

import cv2

SAMPLE = Path(__file__).resolve().parent / "test_sample.png"


def measure(path):
    """Return the average hue and saturation of the middle of one photo."""
    image = cv2.imread(str(path))
    if image is None:
        raise SystemExit(f"could not open {path}")

    image = image[38:218, 38:218]                   # keep the middle 70%
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)    # colour as hue, saturation, brightness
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


if __name__ == "__main__":
    hue, saturation = measure(SAMPLE)
    print(f"{SAMPLE.name}: hue {hue:.1f}, saturation {saturation:.1f}")
    print(f"prediction: {predict(hue, saturation)}")
