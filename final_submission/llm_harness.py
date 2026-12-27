"""LLM approach: a test harness for prompting gemma4:e4b with each waste photo.

Adapted from the course's Lab 8 example (llm_harness.py).

    python llm_harness.py              score every prompt in PROMPTS on the training subset
    python llm_harness.py val v0 v2    compare your best few prompts on the validation subset
    python llm_harness.py test v2      run ONCE on the test set (writes eval/llm.csv)

This is the harness used for the project (approaches/llm/harness.py in the
repository). Not run by graders: it reads the photos and the split lists from
the project repository, which are not submitted. The only change from the copy
that was run is the ROOT line below, so the paths still point at the repository
from this folder.

What was run: every version on 60 training photos (20 per bin); v0, v2 and v3
on 150 validation photos (50 per bin), then v3 chosen and run once on the test
set (2026-11-17). v4 and v5 were added afterwards (2026-11-26) and run on the
same training and validation photos only; v3 stays the tested version. Every
response is saved in approaches/llm/runs/.

The photo is attached as an image. Its file path is never put in the prompt,
because the path contains the item type (e.g. styrofoam_cups/...) and would
give the answer away.

AI assistance: first draft by Claude (Anthropic), November 2026, adapted from
the course's llm_harness.py; reviewed and run by Kunyuan Hu. See SOURCES.md section 8.
"""

import csv
import json
import random
import sys
import time
from pathlib import Path

import ollama

# This file is in final_submission/; one .parent step up is the project.
# (In approaches/llm/ of the repository it is three steps up.)
ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "data" / "splits"
RUNS = ROOT / "approaches" / "llm" / "runs"
BASELINE_IMAGES = ROOT / "data" / "labels" / "baseline_images"
OUT_45 = ROOT / "eval" / "llm.csv"
OUT_FULL = ROOT / "eval" / "llm_full_test.csv"

MODEL = "gemma4:e4b"
OPTIONS = {
    "temperature": 0,  # always pick the most likely token, so runs are repeatable
    "seed": 0,
    "num_ctx": 8192,   # context window, in tokens
}
# gemma4 "thinks" before answering by default: about 90 s per photo instead of about 5 s.
# Off for now; turning it on is a change to test later.
THINK = False
BINS = ["recycling", "organics", "garbage"]

# The model must answer in this JSON structure: exactly one of the three bins.
SCHEMA = {
    "type": "object",
    "properties": {"answer": {"type": "string", "enum": BINS}},
    "required": ["answer"],
}

# Versions in this set must write a short reason BEFORE the answer. The reason
# comes first in the schema, so the model writes it before it commits to a bin
# (the chain-of-thought idea from Lab 8). The saved reason also shows why the
# model chose its bin (explainability).
REASON_FIRST = {"v4"}
SCHEMA_WITH_REASON = {
    "type": "object",
    "properties": {"reason": {"type": "string"},
                   "answer": {"type": "string", "enum": BINS}},
    "required": ["reason", "answer"],
}


def schema_for(version):
    return SCHEMA_WITH_REASON if version in REASON_FIRST else SCHEMA


N_PER_BIN_TRAIN = 20  # 60 training photos for developing prompts
N_PER_BIN_VAL = 50    # 150 validation photos for comparing the best few
FEWSHOT_PATHS = []    # every training photo used inside any prompt (none yet)

# Versions in this set are run WITHOUT the photo (the "mirage" test, Q2e).
NO_IMAGE = {"v0_noimage"}

V0 = """You are helping a resident of the Region of Peel (Ontario, Canada) sort their waste.
Look at the photo of a single waste item and decide which curbside stream it belongs in:
recycling (blue cart), organics (green cart), or garbage (grey cart)."""

# v3 (the version run on the test set). Kept as a name so v4 and v5 can build on it;
# the text is exactly what was run on 2026-11-17.
V3 = V0 + """

Region of Peel sorting rules:
- Recycling (blue cart): paper, newspapers, magazines, cardboard, paper cups, plastic containers and tubs, foam cups and foam food containers, metal cans (including empty aerosol cans), glass bottles and jars.
- Organics (green cart): food scraps, including fruit and vegetable peels, eggshells, and coffee grounds.
- Garbage (grey cart): plastic cutlery, plastic straws, and coffee-cup lids. For this task, clothing and shoes also count as garbage."""

# One entry per prompt version. The photo is attached separately.
# Write the change and the hypothesis BEFORE running a new version.
PROMPTS = {
    # baseline (signed off in Lab 8, Q2c)
    "v0": V0,

    # change: control - the same prompt with the three bins listed in a different order
    # hypothesis: this should not matter; any difference from v0 is our noise floor
    "v1": """You are helping a resident of the Region of Peel (Ontario, Canada) sort their waste.
Look at the photo of a single waste item and decide which curbside stream it belongs in:
garbage (grey cart), organics (green cart), or recycling (blue cart).""",

    # change: v0 with NO photo attached (mirage test for Q2e)
    # hypothesis: without the photo the model can only guess, so macro-F1 falls to
    #             about the level of always answering one bin (0.27 or lower)
    "v0_noimage": V0,
    # change: v0 plus a short summary of Peel's sorting rules (from SOURCES.md section 2)
    # hypothesis: most v0 mistakes are rule mistakes (coffee grounds called garbage,
    #             cup lids/cutlery/straws called recycling), so stating the rules fixes
    #             those groups and raises macro-F1 by well over the ~0.05 noise floor
    "v2": V0 + """

Region of Peel sorting rules:
- Recycling (blue cart): paper, newspapers, magazines, cardboard, paper cups, plastic containers and tubs, foam cups and foam food containers, metal cans (including empty aerosol cans), glass bottles and jars.
- Organics (green cart): food scraps, including fruit and vegetable peels, eggshells, and coffee grounds.
- Garbage (grey cart): plastic cutlery, plastic straws, coffee-cup lids, and anything not accepted in recycling or organics. For this task, clothing and shoes also count as garbage.""",
    
    # change: v2 without "and anything not accepted in recycling or organics" in the garbage rule
    # hypothesis: that catch-all pushed unsure recycling photos into garbage (7 -> 13);
    #             removing it fixes newspaper/paper cups/foam without undoing v2's plastic fixes
    "v3": V3,

    # Written 2026-11-26, after the test run of v3 (which stays the tested version).
    # change: v3, but the model must first write a short reason naming the item and
    #         its material, then the bin (reason field before answer, see REASON_FIRST)
    # hypothesis: v3's remaining errors are mostly recyclables called garbage (paper
    #             cups, foam, cardboard) even though the rules list them; naming the
    #             item and material first should make the model apply the listed rule,
    #             fixing some of those. Slower, because it writes more.
    "v4": V3 + """

First give a short reason: name the item and the material it is made of. Then choose its stream.""",

    # change: v3 plus one sentence saying that Peel's rules differ from many other places
    # hypothesis: the model's general knowledge ("paper cups and foam are garbage", true
    #             in many cities) overrides the rules it is given; saying so directly
    #             fixes paper cups, foam and cardboard without breaking the garbage items
    "v5": V3 + """

Note: Peel's rules differ from many other places. In Peel, paper cups, foam cups, foam food containers and cardboard go in recycling, even if they would be garbage elsewhere.""",
}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def balanced_subset(split, n_per_bin):
    """The same n_per_bin photos of each bin every time (seeded), as rows with
    an id, the image file, and the correct bin. Few-shot photos are left out."""
    rows = [r for r in read_csv(SPLITS / f"{split}.csv") if r["path"] not in FEWSHOT_PATHS]
    rng = random.Random(0)
    chosen = []
    for b in BINS:
        in_bin = [r for r in rows if r["stream"] == b]
        chosen += rng.sample(in_bin, n_per_bin)
    return [{"id": r["path"], "image": ROOT / r["path"], "label": r["stream"]} for r in chosen]


def predict(prompt, image, attach_image, schema):
    """Ask the model about one photo. Returns (prediction, response, seconds).
    The prediction is None if the output is not one of the bins."""
    message = {"role": "user", "content": prompt}
    if attach_image:
        message["images"] = [str(image)]
    start = time.perf_counter()
    response = ollama.chat(model=MODEL, messages=[message], format=schema,
                        options=OPTIONS, think=THINK)
    seconds = time.perf_counter() - start
    try:
        answer = json.loads(response.message.content)["answer"]
    except (json.JSONDecodeError, KeyError, TypeError):
        answer = None
    return (answer if answer in BINS else None), response, seconds


def run(version, rows, out_file):
    """Run one prompt on every row and save every response to out_file.
    The first line records the setup. If out_file already holds outputs for
    exactly this setup and these rows, they are loaded instead of re-run."""
    prompt = PROMPTS[version]
    attach = version not in NO_IMAGE
    schema = schema_for(version)
    setup = {"model": MODEL, "options": OPTIONS, "schema": schema, "think": THINK,
            "prompt": prompt, "image_attached": attach}
    if out_file.exists():
        with open(out_file, encoding="utf-8") as f:
            lines = [json.loads(line) for line in f if line.strip()]
        if lines and lines[0] == setup and [r["id"] for r in lines[1:]] == [row["id"] for row in rows]:
            print(f"\n{version}: nothing changed, so using the saved outputs in {out_file.name}")
            return lines[1:]

    print(f"\n===== {version}: the exact prompt (photo attached: {attach}) =====")
    print(prompt)
    print("=====")
    results = []
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(json.dumps(setup) + "\n")
        for i, row in enumerate(rows, 1):
            prediction, response, seconds = predict(prompt, row["image"], attach, schema)
            result = {"id": row["id"], "prediction": prediction,
                      "raw": response.message.content, "seconds": round(seconds, 2),
                      "prompt_tokens": response.prompt_eval_count}
            f.write(json.dumps(result) + "\n")
            results.append(result)
            print(f"  {i}/{len(rows)} {prediction or 'INVALID'}  "
                  f"({seconds:.1f} s, {response.prompt_eval_count} prompt tokens)")
    return results


def f1_per_bin(guesses, answers):
    """F1 for each bin, worked out the same way as submission/eval.py.
    An invalid answer (None) never matches a bin, so it counts as wrong."""
    scores = []
    for b in BINS:
        hit = sum(g == b and a == b for g, a in zip(guesses, answers))
        false_alarm = sum(g == b and a != b for g, a in zip(guesses, answers))
        missed = sum(g != b and a == b for g, a in zip(guesses, answers))
        precision = hit / (hit + false_alarm) if hit + false_alarm else 0.0
        recall = hit / (hit + missed) if hit + missed else 0.0
        scores.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    return scores


def compare(versions, rows, split):
    """Score each version on the same rows; list fixes and breaks vs. the first."""
    unknown = [v for v in versions if v not in PROMPTS]
    if unknown:
        sys.exit(f"No such prompt(s) in PROMPTS: {unknown}")
    RUNS.mkdir(exist_ok=True)
    answers = [row["label"] for row in rows]
    correct = {}
    for version in versions:
        results = run(version, rows, RUNS / f"{version}_{split}.jsonl")
        guesses = [r["prediction"] for r in results]
        correct[version] = [g == a for g, a in zip(guesses, answers)]
        f1s = f1_per_bin(guesses, answers)
        invalid = guesses.count(None)
        seconds = sum(r["seconds"] for r in results) / len(results)
        print(f"{version}: macro-F1 {sum(f1s) / 3:.3f}, accuracy {sum(correct[version]) / len(rows):.3f} "
              f"on {len(rows)} {split} photos | F1 " +
              ", ".join(f"{b} {f:.2f}" for b, f in zip(BINS, f1s)) +
              f" | {invalid} invalid, {seconds:.1f} s per photo")

    print()
    base = versions[0]
    for version in versions[1:]:
        pairs = list(zip(rows, correct[base], correct[version]))
        fixes = [Path(row["id"]).parent.parent.name for row, old, new in pairs if new and not old]
        breaks = [Path(row["id"]).parent.parent.name for row, old, new in pairs if old and not new]
        print(f"{version} vs. {base}: {len(fixes)} fixes {fixes}, {len(breaks)} breaks {breaks}")


def test(version):
    """Run ONCE with the version chosen on validation. Test labels are never read."""
    if OUT_45.exists() or OUT_FULL.exists():
        sys.exit("Test predictions already exist. The test set is run once only.")
    RUNS.mkdir(exist_ok=True)

    # The 45 hand-labelled photos, as the anonymised copies ex_001.png ...
    rows_45 = [{"id": p.stem, "image": p} for p in sorted(BASELINE_IMAGES.glob("ex_*.png"))]
    # Every test photo. Only the "path" column is used; "stream" is never read.
    rows_full = [{"id": r["path"], "image": ROOT / r["path"]} for r in read_csv(SPLITS / "test.csv")]

    for rows, out_csv, id_column, name in [(rows_45, OUT_45, "example_id", "test45"),
                                           (rows_full, OUT_FULL, "path", "test")]:
        results = run(version, rows, RUNS / f"{version}_{name}.jsonl")
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([id_column, "llm_prediction"])
            for r in results:
                writer.writerow([r["id"], r["prediction"] or "INVALID"])
        print(f"Wrote {len(results)} predictions to {out_csv.relative_to(ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        compare(list(PROMPTS), balanced_subset("train", N_PER_BIN_TRAIN), "train")
    elif len(sys.argv) >= 3 and sys.argv[1] == "val":
        compare(sys.argv[2:], balanced_subset("val", N_PER_BIN_VAL), "val")
    elif len(sys.argv) == 3 and sys.argv[1] == "test":
        test(sys.argv[2])
    else:
        sys.exit(__doc__)