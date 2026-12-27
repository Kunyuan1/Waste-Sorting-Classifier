"""Compute every number in the final results table (poster and supplemental report).

Reads only the five CSV files in this folder:

    human_eval.csv     human predictions for the 45-photo evaluation subset
    symbolic_eval.csv  symbolic (rule-based) predictions, all 2,204 test photos
    ml_eval.csv        deep learning predictions, all 2,204 test photos
    llm_eval.csv       LLM predictions, all 2,204 test photos
    ground_truth.csv   the correct bin for all 2,204 test photos, and whether
                       the same picture also appears in the training set

All five share one ID per photo. The human evaluation subset is the 45 IDs
listed in human_eval.csv; the full test set is every ID in ground_truth.csv.

Primary metric: macro-F1, the F1 score of each of the three bins averaged, so
each bin counts equally even though the bins are very unequal in size.

Copies in training: the dataset holds many copies of the same picture under
different file names, so 1,048 test photos also appear in the training set
(copy_in_training = "yes"). Only the deep learning approach studied the
training photos, so only it can gain from this. Every approach is therefore
also scored separately on the photos with and without a copy.

Uncertainty (new for the final submission): every score comes from a fixed
set of photos, so a slightly different set would give a slightly different
score. The last section shows how much, by "bootstrapping": draw a new set of
the same size from the photos at random, with replacement (some photos twice,
some not at all), score every approach on it, and repeat 1,000 times. The
middle 95% of those scores is the 95% interval. Seeded, so it always prints
the same numbers.

    python eval.py

AI assistance: drafted with Claude (Anthropic), October 2026, extended for
the bonus report and the final submission November 2026 (claude-opus-5-5),
then reviewed and verified by Kunyuan Hu.
"""

import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINS = ["recycling", "organics", "garbage"]

# The approaches scored on the full test set:
# (name used in the printout, file, prediction column)
FULL_TEST_APPROACHES = [
    ("Symbolic approach", "symbolic_eval.csv", "algorithmic_prediction"),
    ("Deep learning", "ml_eval.csv", "ml_prediction"),
    ("LLM prompting", "llm_eval.csv", "llm_prediction"),
]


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


def print_agreement(name_a, name_b, ids, guesses_a, guesses_b, truth):
    """Count the photos each approach got right that the other got wrong.

    Two scores can differ by chance; these counts show how many photos the
    difference actually rests on.
    """
    pairs = [(guesses_a[i] == truth[i]["label"], guesses_b[i] == truth[i]["label"])
             for i in ids]
    print(f"\n{name_a} vs {name_b}  (n = {len(ids)})")
    print(f"  both right             {pairs.count((True, True)):>5}")
    print(f"  only {name_a:<17} right {pairs.count((True, False)):>5}")
    print(f"  only {name_b:<17} right {pairs.count((False, True)):>5}")
    print(f"  both wrong             {pairs.count((False, False)):>5}")


def scores_on(ids, guesses, truth):
    """Macro-F1 and accuracy of one approach on a list of photo IDs."""
    g = [guesses[i] for i in ids]
    a = [truth[i]["label"] for i in ids]
    return macro_f1(g, a), accuracy(g, a)


def cell(ids, guesses, truth):
    """One results-table cell: macro-F1 with accuracy in brackets."""
    f1, acc = scores_on(ids, guesses, truth)
    return f"{f1:.3f} ({acc:.3f})"


# ---- Uncertainty (bootstrap) ------------------------------------------------

RESAMPLES = 1000
SEED = 211     # the same seed as the train/validation/test split


def bootstrap(ids, approaches, truth):
    """Score every approach on RESAMPLES random redraws of the same photos.

    approaches is {name: {photo ID: predicted bin}}. Every approach is scored
    on the SAME redraw each time, so differences between them can be compared.
    Returns {name: list of RESAMPLES macro-F1 scores}.
    """
    rng = random.Random(SEED)
    scores = {name: [] for name in approaches}
    for _ in range(RESAMPLES):
        redraw = rng.choices(ids, k=len(ids))   # same size, with replacement
        answers = [truth[i]["label"] for i in redraw]
        for name, guesses in approaches.items():
            scores[name].append(macro_f1([guesses[i] for i in redraw], answers))
    return scores


def interval(values):
    """The middle 95% of a list of numbers: from the 2.5th to the 97.5th percentile."""
    ordered = sorted(values)
    return ordered[int(0.025 * len(ordered))], ordered[int(0.975 * len(ordered)) - 1]


def print_uncertainty(title, ids, approaches, truth, pairs):
    """95% intervals for each approach, then for the differences in `pairs`."""
    scores = bootstrap(ids, approaches, truth)
    print(f"\n{title}  (n = {len(ids)})")
    print(f"  {'':<18}{'macro-F1':>10}   95% interval")
    for name, guesses in approaches.items():
        low, high = interval(scores[name])
        print(f"  {name:<18}{scores_on(ids, guesses, truth)[0]:>10.3f}   [{low:.3f}, {high:.3f}]")
    for a, b in pairs:
        differences = [x - y for x, y in zip(scores[a], scores[b])]
        low, high = interval(differences)
        observed = scores_on(ids, approaches[a], truth)[0] - scores_on(ids, approaches[b], truth)[0]
        ahead = sum(d > 0 for d in differences) / len(differences)
        print(f"  {a} minus {b}: {observed:+.3f}, 95% interval [{low:+.3f}, {high:+.3f}]; "
              f"{a} ahead in {ahead:.0%} of redraws")


# ---- Main -------------------------------------------------------------------

def main():
    truth = {row["example_id"]: row for row in read_csv("ground_truth.csv")}
    human = {row["example_id"]: row["human_prediction"].strip()
             for row in read_csv("human_eval.csv")}
    predictions = {}         # approach name -> {photo ID: predicted bin}
    for name, file, column in FULL_TEST_APPROACHES:
        predictions[name] = {row["example_id"]: row[column].strip()
                             for row in read_csv(file)}

    # Check the files describe the same photos before scoring anything.
    for name, file, column in FULL_TEST_APPROACHES:
        if set(predictions[name]) != set(truth):
            raise SystemExit(f"{file} and ground_truth.csv list different IDs")
    if not set(human) <= set(truth):
        raise SystemExit("human_eval.csv has IDs that are not in ground_truth.csv")

    subset_ids = [i for i in truth if i in human]     # the 45, in file order
    all_ids = list(truth)                             # all 2,204
    no_copy_ids = [i for i in all_ids if truth[i]["copy_in_training"] == "no"]
    copy_ids = [i for i in all_ids if truth[i]["copy_in_training"] == "yes"]

    subset_answers = [truth[i]["label"] for i in subset_ids]
    all_rows = [truth[i] for i in all_ids]
    all_answers = [truth[i]["label"] for i in all_ids]

    print("=" * 78)
    print("RESULTS TABLE: macro-F1 (accuracy in brackets)")
    print("=" * 78)
    columns = [("subset", subset_ids), ("full test set", all_ids),
               ("no copy in train", no_copy_ids), ("copy in train", copy_ids)]
    print(f"  {'':<18}" + "".join(f"{title:>17}" for title, ids in columns))
    print(f"  {'':<18}" + "".join(f"{'n = ' + str(len(ids)):>17}" for title, ids in columns))
    print(f"  {'Human baseline':<18}{cell(subset_ids, human, truth):>17}"
          + "".join(f"{'n/a':>17}" for _ in range(3)))
    for name, guesses in predictions.items():
        print(f"  {name:<18}" + "".join(f"{cell(ids, guesses, truth):>17}"
                                        for title, ids in columns))

    print("\n" + "=" * 78)
    print("HUMAN EVALUATION SUBSET")
    print("=" * 78)
    print_scores("Human baseline", [human[i] for i in subset_ids], subset_answers)
    for name, guesses in predictions.items():
        print_scores(name, [guesses[i] for i in subset_ids], subset_answers)

    # Do the approaches get the same photos wrong?
    for name, guesses in predictions.items():
        print_agreement("Human", name, subset_ids, human, guesses, truth)

    print("\n" + "=" * 78)
    print("FULL TEST SET")
    print("=" * 78)
    for name, guesses in predictions.items():
        print_scores(name, [guesses[i] for i in all_ids], all_answers)

    # Reference point, not an approach: always predicting the most common bin.
    # It shows why accuracy is misleading when the bins are this unequal.
    always_recycling = ["recycling"] * len(all_answers)
    print_scores("Always 'recycling' (reference only)", always_recycling, all_answers)

    print_agreement("Deep learning", "LLM prompting", all_ids,
                    predictions["Deep learning"], predictions["LLM prompting"], truth)

    print("\n" + "=" * 78)
    print("COPIES IN TRAINING (FINDINGS F22)")
    print("=" * 78)
    print("Only deep learning studied the training photos. If the symbolic and LLM")
    print("approaches score about the same on both groups, the groups are equally")
    print("hard, and a deep learning gap between them comes from remembering.")
    print_label_mix("no copy in training", [truth[i]["label"] for i in no_copy_ids])
    print_label_mix("copy in training", [truth[i]["label"] for i in copy_ids])
    print(f"\n  {'macro-F1':<18}{'no copy':>10}{'copy':>10}{'difference':>12}")
    for name, guesses in predictions.items():
        f1_no = scores_on(no_copy_ids, guesses, truth)[0]
        f1_yes = scores_on(copy_ids, guesses, truth)[0]
        print(f"  {name:<18}{f1_no:>10.3f}{f1_yes:>10.3f}{f1_yes - f1_no:>+12.3f}")
    subset_no_copy = [i for i in subset_ids if i in set(no_copy_ids)]
    print(f"\n  human evaluation subset: {len(subset_no_copy)} of {len(subset_ids)} "
          f"photos have no copy in training")

    print("\n" + "=" * 78)
    print("IS THE SUBSET REPRESENTATIVE?")
    print("=" * 78)
    print_label_mix("subset", subset_answers)
    print_label_mix("full test set", all_answers)
    for name, guesses in predictions.items():
        print(f"  {name} macro-F1: subset "
              f"{macro_f1([guesses[i] for i in subset_ids], subset_answers):.3f}, "
              f"full test set {macro_f1([guesses[i] for i in all_ids], all_answers):.3f}")

    print("\n" + "=" * 78)
    print("BREAKDOWNS FOR THE DISCUSSION")
    print("=" * 78)
    print_accuracy_by("Human accuracy by photo style (subset)",
                      [truth[i] for i in subset_ids], [human[i] for i in subset_ids],
                      "photo_style")
    for name, guesses in predictions.items():
        print_accuracy_by(f"{name} accuracy by photo style (full test set)",
                          all_rows, [guesses[i] for i in all_ids], "photo_style")
    for name, guesses in predictions.items():
        print_where_sent(f"Where {name} sends each item type (full test set)",
                         all_rows, [guesses[i] for i in all_ids])

    print("\n" + "=" * 78)
    print(f"UNCERTAINTY: 95% bootstrap intervals ({RESAMPLES} redraws, seed {SEED})")
    print("=" * 78)
    print("If an interval for a difference includes 0, the photos do not show")
    print("which approach is better.")
    subset_approaches = {"Human baseline": human, **predictions}
    print_uncertainty("Human evaluation subset", subset_ids, subset_approaches, truth,
                      [("Deep learning", "Human baseline"),
                       ("Human baseline", "LLM prompting"),
                       ("LLM prompting", "Symbolic approach")])
    print_uncertainty("Full test set", all_ids, predictions, truth,
                      [("Deep learning", "LLM prompting"),
                       ("LLM prompting", "Symbolic approach")])
    print_uncertainty("Test photos with no copy in training", no_copy_ids, predictions, truth,
                      [("Deep learning", "LLM prompting")])


if __name__ == "__main__":
    main()
