"""Compute every number in the progress-report results table.

Reads only the three CSV files in this folder:

    human_eval.csv     human predictions for the 45-photo evaluation subset
    symbolic_eval.csv  symbolic predictions for all 2,204 test photos
    ground_truth.csv   the correct bin for all 2,204 test photos

All three share one ID per photo. The human evaluation subset is the 45 IDs
listed in human_eval.csv; the full test set is every ID in ground_truth.csv.

Primary metric: macro-F1, the F1 score of each of the three bins averaged, so
each bin counts equally even though the bins are very unequal in size.

    python eval.py

AI assistance: drafted with Claude (Anthropic), October 2026, then reviewed
and verified by Kunyuan Hu.
"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINS = ["recycling", "organics", "garbage"]


def read_csv(name):
    """Return the rows of one CSV file in this folder as a list of dictionaries."""
    with open(HERE / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---- Metrics ----------------------------------------------------------------

def bin_scores(bin_name, guesses, answers):
    """Precision, recall and F1 for one bin.

    precision - of the photos predicted as this bin, how many really were it
    recall    - of the photos really in this bin, how many were predicted as it
    F1        - combines the two; high only when both are high
    """
    hit = false_alarm = missed = 0
    for guess, answer in zip(guesses, answers):
        if guess == bin_name and answer == bin_name:
            hit += 1
        elif guess == bin_name:
            false_alarm += 1
        elif answer == bin_name:
            missed += 1

    precision = hit / (hit + false_alarm) if hit + false_alarm > 0 else 0.0
    recall = hit / (hit + missed) if hit + missed > 0 else 0.0
    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return precision, recall, f1


def macro_f1(guesses, answers):
    """Average of the three bins' F1 scores."""
    return sum(bin_scores(b, guesses, answers)[2] for b in BINS) / len(BINS)


def accuracy(guesses, answers):
    """Share of photos given the right bin."""
    right = sum(1 for guess, answer in zip(guesses, answers) if guess == answer)
    return right / len(answers)


# ---- Printing ---------------------------------------------------------------

def print_scores(name, guesses, answers):
    """Print every metric for one approach on one set of photos."""
    print(f"\n{name}  (n = {len(answers)})")
    print(f"  macro-F1 (primary)  {macro_f1(guesses, answers):.3f}")
    print(f"  accuracy            {accuracy(guesses, answers):.3f}")
    print(f"  {'bin':<10} {'precision':>9} {'recall':>7} {'F1':>6}")
    for b in BINS:
        precision, recall, f1 = bin_scores(b, guesses, answers)
        print(f"  {b:<10} {precision:>9.2f} {recall:>7.2f} {f1:>6.2f}")

    # Rows are the predicted bin, columns the correct bin. The diagonal is right.
    print("  confusion matrix (rows = predicted, columns = actual)")
    print("  " + " " * 16 + "".join(f"{b:>11}" for b in BINS))
    for predicted in BINS:
        counts = [sum(1 for g, a in zip(guesses, answers)
                      if g == predicted and a == actual) for actual in BINS]
        print(f"  {'pred ' + predicted:<16}" + "".join(f"{n:>11}" for n in counts))


def print_label_mix(name, answers):
    """Print how many photos of each bin a set contains."""
    parts = []
    for b in BINS:
        n = answers.count(b)
        parts.append(f"{b} {n} ({n / len(answers):.0%})")
    print(f"  {name:<22} " + "   ".join(parts))


def print_accuracy_by(name, rows, guesses, column):
    """Print accuracy separately for each value of one ground-truth column."""
    groups = {}
    for row, guess in zip(rows, guesses):
        value = row[column]
        right, total = groups.get(value, (0, 0))
        groups[value] = (right + (guess == row["label"]), total + 1)
    print(f"\n{name}")
    for value in sorted(groups, key=lambda v: groups[v][0] / groups[v][1]):
        right, total = groups[value]
        print(f"  {right / total:>5.0%}  {right:>3}/{total:<4}  {value}")


def print_where_sent(name, rows, guesses):
    """For each item type, count how many of its photos went into each bin.

    Accuracy per item type says how often an approach was right; this shows
    which wrong bin it chose instead, which is what reveals a failure pattern.
    """
    counts = {}          # item type -> {bin: number of photos predicted as it}
    for row, guess in zip(rows, guesses):
        category = row["category"]
        if category not in counts:
            counts[category] = {"label": row["label"], "recycling": 0,
                                "organics": 0, "garbage": 0}
        counts[category][guess] += 1

    print(f"\n{name}")
    print(f"  {'item type':<28}{'correct bin':<13}" + "".join(f"{'-> ' + b:>13}" for b in BINS))
    for category in sorted(counts, key=lambda c: (counts[c]["label"], c)):
        c = counts[category]
        print(f"  {category:<28}{c['label']:<13}" + "".join(f"{c[b]:>13}" for b in BINS))


# ---- Main -------------------------------------------------------------------

def main():
    truth = {row["example_id"]: row for row in read_csv("ground_truth.csv")}
    symbolic = {row["example_id"]: row["algorithmic_prediction"].strip()
                for row in read_csv("symbolic_eval.csv")}
    human = {row["example_id"]: row["human_prediction"].strip()
             for row in read_csv("human_eval.csv")}

    # Check the files describe the same photos before scoring anything.
    if set(symbolic) != set(truth):
        raise SystemExit("symbolic_eval.csv and ground_truth.csv list different IDs")
    if not set(human) <= set(truth):
        raise SystemExit("human_eval.csv has IDs that are not in ground_truth.csv")

    subset_ids = [i for i in truth if i in human]     # the 45, in file order
    all_ids = list(truth)                             # all 2,204

    subset_rows = [truth[i] for i in subset_ids]
    subset_answers = [truth[i]["label"] for i in subset_ids]
    all_rows = [truth[i] for i in all_ids]
    all_answers = [truth[i]["label"] for i in all_ids]

    print("=" * 66)
    print("HUMAN EVALUATION SUBSET")
    print("=" * 66)
    print_scores("Human baseline", [human[i] for i in subset_ids], subset_answers)
    print_scores("Symbolic approach", [symbolic[i] for i in subset_ids], subset_answers)

    # Do the two approaches get the same photos wrong?
    human_right = [human[i] == truth[i]["label"] for i in subset_ids]
    symbolic_right = [symbolic[i] == truth[i]["label"] for i in subset_ids]
    pairs = list(zip(human_right, symbolic_right))
    print("\nAgreement on the subset")
    print(f"  both right           {pairs.count((True, True))}")
    print(f"  only human right     {pairs.count((True, False))}")
    print(f"  only symbolic right  {pairs.count((False, True))}")
    print(f"  both wrong           {pairs.count((False, False))}")

    print("\n" + "=" * 66)
    print("FULL TEST SET")
    print("=" * 66)
    print_scores("Symbolic approach", [symbolic[i] for i in all_ids], all_answers)

    # Reference point, not an approach: always predicting the most common bin.
    # It shows why accuracy is misleading when the bins are this unequal.
    always_recycling = ["recycling"] * len(all_answers)
    print_scores("Always 'recycling' (reference only)", always_recycling, all_answers)

    print("\n" + "=" * 66)
    print("IS THE SUBSET REPRESENTATIVE?")
    print("=" * 66)
    print_label_mix("subset", subset_answers)
    print_label_mix("full test set", all_answers)
    print(f"  symbolic macro-F1: subset "
          f"{macro_f1([symbolic[i] for i in subset_ids], subset_answers):.3f}, "
          f"full test set {macro_f1([symbolic[i] for i in all_ids], all_answers):.3f}")

    print("\n" + "=" * 66)
    print("BREAKDOWNS FOR THE DISCUSSION")
    print("=" * 66)
    print_accuracy_by("Human accuracy by photo style (subset)",
                      subset_rows, [human[i] for i in subset_ids], "photo_style")
    print_accuracy_by("Symbolic accuracy by photo style (full test set)",
                      all_rows, [symbolic[i] for i in all_ids], "photo_style")
    print_accuracy_by("Symbolic accuracy by item type (full test set, worst first)",
                      all_rows, [symbolic[i] for i in all_ids], "category")
    print_where_sent("Where the symbolic approach sends each item type (full test set)",
                     all_rows, [symbolic[i] for i in all_ids])


if __name__ == "__main__":
    main()
