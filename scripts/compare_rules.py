"""Score candidate rule sets on the TRAINING photos, to choose between them.

Each rule set is a small function: given one photo's measurements, it returns
a bin. Every rule set is run on the same 1,160 training photos and scored
with macro-F1, so they can be compared fairly.

These scores are optimistic: the rules were chosen by looking at these same
photos. The sealed test set gives the honest number.

    python scripts/compare_rules.py

Reads analysis/measurements_per_photo.csv, written by measure_features.py.
Produces the table recorded as F12 in FINDINGS.md.

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "analysis" / "measurements_per_photo.csv"
BINS = ["recycling", "organics", "garbage"]


# ---- The candidate rule sets ------------------------------------------------
# Each takes one photo's hue and saturation and returns a bin.

def always_recycling(hue, sat):
    return "recycling"


def vivid_is_organics(hue, sat):
    if sat > 95:
        return "organics"
    return "recycling"


def brown_is_organics(hue, sat):
    if hue < 32:
        return "organics"
    return "recycling"


def brown_and_vivid_is_organics(hue, sat):
    if hue < 32 and sat > 60:
        return "organics"
    return "recycling"


def chosen_rule(hue, sat):
    """Brown and vivid is organics; colourless is garbage; otherwise recycling."""
    if hue < 32 and sat > 60:
        return "organics"
    if sat < 30:
        return "garbage"
    return "recycling"


def chosen_rule_threshold_70(hue, sat):
    """Same as chosen_rule, with 70 instead of 60, to check the choice matters."""
    if hue < 32 and sat > 70:
        return "organics"
    if sat < 30:
        return "garbage"
    return "recycling"


def chosen_rule_garbage_first(hue, sat):
    """Same as chosen_rule with the two tests swapped, to check order matters."""
    if sat < 30:
        return "garbage"
    if hue < 32 and sat > 60:
        return "organics"
    return "recycling"


RULE_SETS = [always_recycling, vivid_is_organics, brown_is_organics,
             brown_and_vivid_is_organics, chosen_rule,
             chosen_rule_threshold_70, chosen_rule_garbage_first]


# ---- Scoring ----------------------------------------------------------------

def f1_for_bin(bin_name, predictions, answers):
    """F1 for one bin: a balance of precision and recall.

    precision - of the photos we called this bin, how many really were it
    recall    - of the photos really in this bin, how many we called it
    """
    hit = false_alarm = missed = 0
    for guess, truth in zip(predictions, answers):
        if guess == bin_name and truth == bin_name:
            hit += 1
        elif guess == bin_name:
            false_alarm += 1
        elif truth == bin_name:
            missed += 1

    if hit == 0:
        return 0.0
    precision = hit / (hit + false_alarm)
    recall = hit / (hit + missed)
    return 2 * precision * recall / (precision + recall)


def main():
    with open(TABLE, encoding="utf-8") as f:
        photos = list(csv.DictReader(f))

    answers = [photo["stream"] for photo in photos]

    print(f"{len(photos)} training photos\n")
    print(f"  {'macro-F1':>8}   {'rec':>4} {'org':>4} {'gar':>4}   rule set")
    print("  " + "-" * 58)

    for rule in RULE_SETS:
        predictions = [rule(float(p["mean_hue"]), float(p["mean_saturation"]))
                       for p in photos]
        scores = [f1_for_bin(b, predictions, answers) for b in BINS]
        macro = sum(scores) / len(scores)     # every bin counts equally
        print(f"  {macro:>8.3f}   {scores[0]:>4.2f} {scores[1]:>4.2f} "
              f"{scores[2]:>4.2f}   {rule.__name__}")


if __name__ == "__main__":
    main()
