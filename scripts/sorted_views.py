"""Print the per-category feature table sorted by each feature in turn.

Pure presentation: the same rows as analysis/features_object_only.csv, shown
once per feature in ascending order, so it is easy to see whether the three
streams stay clumped or scatter when sorted by that feature.

    python scripts/sorted_views.py

Writes analysis/sorted_views.txt (and prints the same thing).

AI assistance: drafted with Claude (Anthropic, claude-opus-5), September 2026,
then reviewed and verified by Kunyuan Hu. Course policy requires AI-generated
material to be indicated; see SOURCES.md section 8.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Change this line to look at the whole-image table instead.
TABLE = ROOT / "analysis" / "features_object_only.csv"
OUT = ROOT / "analysis" / "sorted_views.txt"

# Short tag per stream, so a column of them is readable at a glance.
TAG = {"garbage": "GAR", "organics": "ORG", "recycling": "REC"}


def main():
    with open(TABLE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    features = [c for c in rows[0]
                if c not in {"category", "stream", "n_measured"}]

    lines = []
    for feature in features:
        ordered = sorted(rows, key=lambda r: float(r[feature]))
        lines.append("")
        lines.append("=" * 58)
        lines.append(f"sorted by {feature}  (low to high)")
        lines.append("=" * 58)
        for r in ordered:
            lines.append(f"  {TAG[r['stream']]}  {float(r[feature]):>9.2f}   {r['category']}")

        # A crude readability aid: how many times the stream changes as you
        # read down the column. 2 means perfectly clumped into three blocks;
        # 28 means completely interleaved.
        switches = sum(1 for a, b in zip(ordered, ordered[1:])
                       if a["stream"] != b["stream"])
        lines.append(f"  -> stream changes {switches} times reading down "
                     f"(2 = perfectly grouped, 28 = fully mixed)")

    text = "\n".join(lines)
    OUT.write_text(text, encoding="utf-8")
    print(text)
    print(f"\nwritten to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
