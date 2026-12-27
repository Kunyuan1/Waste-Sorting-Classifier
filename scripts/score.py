"""Score the human and rule-based approaches against the correct answers.

Two evaluation sets:

  * The 45 hand-labelled photos. Both approaches predicted these, so they can
    be compared directly. Answers: data/labels/human_baseline_KEY.csv
  * All 2,204 test photos. Only the rule-based approach predicted these.
    Answers: the "stream" column of data/splits/test.csv

For each approach it reports accuracy, precision / recall / F1 for each bin,
macro-F1 (the three F1 scores averaged, so every bin counts equally), and a
confusion matrix. It also breaks results down by photo style and item type,
and lists every one of the 45 photos with both approaches' guesses, so the
mistakes can be studied one by one.

    python scripts/score.py

Prints the report and also writes:
    analysis/results.txt       the same report
    analysis/mistakes_45.csv   one row per hand-labelled photo

AI assistance: drafted with Claude (Anthropic), October 2026, then reviewed
and verified by Kunyuan Hu. See SOURCES.md section 8.
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_45 = ROOT / "data" / "labels" / "human_baseline_KEY.csv"
HUMAN_45 = ROOT / "eval" / "human.csv"
RULE_45 = ROOT / "eval" / "algorithmic.csv"
TEST_LIST = ROOT / "data" / "splits" / "test.csv"
RULE_FULL = ROOT / "eval" / "algorithmic_full_test.csv"
REPORT = ROOT / "analysis" / "results.txt"
MISTAKES = ROOT / "analysis" / "mistakes_45.csv"

BINS = ["recycling", "organics", "garbage"]
SHORT = {"recycling": "rec", "organics": "org", "garbage": "gar"}

lines = []          # every line of the report, so it can be printed and saved


def say(text=""):
    """Add one line to the report."""
    lines.append(text)


def read_csv(path):
    """Return the rows of a CSV file as a list of dictionaries."""
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---- Scoring ----------------------------------------------------------------

def bin_scores(bin_name, guesses, answers):
    """Precision, recall and F1 for one bin.

    precision - of the photos we called this bin, how many really were it
    recall    - of the photos really in this bin, how many we called it
    F1        - a balance of the two; high only when both are high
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
    """The F1 of each bin, averaged, so every bin counts equally."""
    total = 0.0
    for bin_name in BINS:
        total += bin_scores(bin_name, guesses, answers)[2]
    return total / len(BINS)


def accuracy(guesses, answers):
    """Share of photos given the right bin."""
    right = sum(1 for guess, answer in zip(guesses, answers) if guess == answer)
    return right / len(answers)


def report(title, guesses, answers):
    """Add the full score report for one approach on one set of photos."""
    say(f"--- {title} ({len(answers)} photos) ---")
    say(f"  accuracy {accuracy(guesses, answers):.3f}    "
        f"macro-F1 {macro_f1(guesses, answers):.3f}")
    say()
    say(f"  {'bin':<10} {'precision':>9} {'recall':>7} {'F1':>6}")
    for bin_name in BINS:
        precision, recall, f1 = bin_scores(bin_name, guesses, answers)
        say(f"  {bin_name:<10} {precision:>9.2f} {recall:>7.2f} {f1:>6.2f}")

    # Confusion matrix: rows are what was predicted, columns what was correct,
    # the same layout as Lab 4. The diagonal is the photos it got right.
    say()
    say("  confusion matrix (rows = predicted, columns = actual)")
    say("  " + " " * 15 + "".join(f"{'act ' + SHORT[b]:>9}" for b in BINS))
    for predicted in BINS:
        counts = []
        for actual in BINS:
            n = sum(1 for g, a in zip(guesses, answers)
                    if g == predicted and a == actual)
            counts.append(n)
        say(f"  {'pred ' + predicted:<15}" + "".join(f"{n:>9}" for n in counts))
    say()


def breakdown(title, rows, guesses, group_column):
    """Accuracy separately for each value of one column, e.g. photo style."""
    groups = {}
    for row, guess in zip(rows, guesses):
        value = row[group_column]
        if value not in groups:
            groups[value] = [0, 0]                    # [right, total]
        groups[value][1] += 1
        if guess == row["stream"]:
            groups[value][0] += 1

    say(f"  {title}")
    for value in sorted(groups, key=lambda v: groups[v][0] / groups[v][1]):
        right, total = groups[value]
        say(f"    {right / total:>5.0%}  {right:>3}/{total:<4} {value}")
    say()


# ---- The two evaluation sets -----------------------------------------------

def score_45():
    """Both approaches on the 45 hand-labelled photos."""
    key = read_csv(KEY_45)
    human = {row["example_id"]: row["human_prediction"].strip()
             for row in read_csv(HUMAN_45)}
    rule = {row["example_id"]: row["algorithmic_prediction"].strip()
            for row in read_csv(RULE_45)}

    # All three files must describe exactly the same 45 photos.
    ids = [row["example_id"] for row in key]
    if set(ids) != set(human) or set(ids) != set(rule):
        raise SystemExit("the three files do not list the same example IDs")

    answers = [row["stream"] for row in key]
    human_guesses = [human[i] for i in ids]
    rule_guesses = [rule[i] for i in ids]

    say("=" * 64)
    say("THE 45 HAND-LABELLED PHOTOS  (15 per bin)")
    say("=" * 64)
    say()
    report("HUMAN", human_guesses, answers)
    report("RULE-BASED", rule_guesses, answers)

    say("--- by photo style ---")
    breakdown("human", key, human_guesses, "subset")
    breakdown("rule-based", key, rule_guesses, "subset")

    # Do the two approaches fail on the same photos, or different ones?
    both_right = both_wrong = only_human = only_rule = 0
    for h, r, a in zip(human_guesses, rule_guesses, answers):
        if h == a and r == a:
            both_right += 1
        elif h != a and r != a:
            both_wrong += 1
        elif h == a:
            only_human += 1
        else:
            only_rule += 1
    say("--- do they get the same photos wrong? ---")
    say(f"  both right        {both_right:>3}")
    say(f"  only human right  {only_human:>3}")
    say(f"  only rule right   {only_rule:>3}")
    say(f"  both wrong        {both_wrong:>3}")
    say()

    # One row per photo, for studying the mistakes individually.
    with open(MISTAKES, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["example_id", "category", "subset", "answer",
                         "human", "human_right", "rule", "rule_right"])
        for row, h, r in zip(key, human_guesses, rule_guesses):
            writer.writerow([row["example_id"], row["category"], row["subset"],
                             row["stream"], h, h == row["stream"],
                             r, r == row["stream"]])


def score_full():
    """The rule-based approach on all 2,204 test photos."""
    test_rows = read_csv(TEST_LIST)
    rule = {row["path"]: row["algorithmic_prediction"].strip()
            for row in read_csv(RULE_FULL)}
    if set(rule) != {row["path"] for row in test_rows}:
        raise SystemExit("the prediction file does not match the test list")

    answers = [row["stream"] for row in test_rows]
    guesses = [rule[row["path"]] for row in test_rows]

    say("=" * 64)
    say("ALL 2,204 TEST PHOTOS  (natural mix of bins; rule-based only)")
    say("=" * 64)
    say()
    report("RULE-BASED", guesses, answers)
    say("--- by photo style ---")
    breakdown("rule-based", test_rows, guesses, "subset")
    say("--- by item type (worst first) ---")
    breakdown("rule-based", test_rows, guesses, "category")


def main():
    score_45()
    score_full()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"wrote {REPORT.relative_to(ROOT)} and {MISTAKES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
