"""Check a candidate threshold against individual photos, not category averages.

A category average can sit below a threshold while most of that category's
photos sit above it. This reports, for each category, what share of its
training photos actually falls below the threshold.

Edit FEATURE and THRESHOLD below, then run:

    python scripts/check_threshold.py

Reads analysis/measurements_per_photo.csv, written by measure_features.py.

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "analysis" / "measurements_per_photo.csv"

# The rule being tested. DIRECTION is "below" or "above".
FEATURE = "mean_hue"
THRESHOLD = 26.0
DIRECTION = "below"

TAG = {"garbage": "GAR", "organics": "ORG", "recycling": "REC"}


def caught_by_rule(value):
    """True if this photo's measurement is on the side the rule is looking at."""
    if DIRECTION == "below":
        return value < THRESHOLD
    return value > THRESHOLD


def main():
    with open(TABLE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # For each category, count how many of its photos fall below the threshold.
    caught = {}
    total = {}
    stream_of = {}
    for row in rows:
        category = row["category"]
        stream_of[category] = row["stream"]
        total[category] = total.get(category, 0) + 1
        if caught_by_rule(float(row[FEATURE])):
            caught[category] = caught.get(category, 0) + 1

    # The base rate: the mix you would get by picking photos at random.
    # Comparing against this is the only way to tell if a rule does anything.
    base = {}
    for row in rows:
        base[row["stream"]] = base.get(row["stream"], 0) + 1
    base_line = "   ".join(f"{s} {base[s] / len(rows):.0%}" for s in sorted(base))

    print(f"Rule: {FEATURE} {DIRECTION} {THRESHOLD}")
    print(f"Base rate over all {len(rows)} photos:   {base_line}\n")
    print(f"  {'share caught':>13}  {'photos':>7}  category")
    print("  " + "-" * 52)

    # Show the categories the rule catches most often first.
    def share(category):
        return caught.get(category, 0) / total[category]

    for category in sorted(total, key=share, reverse=True):
        got = caught.get(category, 0)
        if got == 0:
            continue
        bar = "#" * int(share(category) * 20)
        print(f"  {share(category):>12.0%}  {got:>3}/{total[category]:<3}  "
              f"{TAG[stream_of[category]]}  {category:<28}{bar}")

    untouched = [c for c in sorted(total) if caught.get(c, 0) == 0]
    print(f"\n  {len(untouched)} categories never caught:")
    for category in untouched:
        print(f"      {TAG[stream_of[category]]}  {category}")

    # How many photos the rule fires on overall, and which streams they are.
    fired = [r for r in rows if caught_by_rule(float(r[FEATURE]))]
    print(f"\n  fires on {len(fired)} of {len(rows)} photos")
    by_stream = {}
    for row in fired:
        by_stream[row["stream"]] = by_stream.get(row["stream"], 0) + 1
    for stream in sorted(by_stream):
        print(f"      {stream:<10} {by_stream[stream]:>4}  "
              f"({by_stream[stream] / len(fired):.0%} of what it catches)")


if __name__ == "__main__":
    main()
