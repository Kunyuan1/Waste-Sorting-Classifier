"""Measure how long each approach takes to sort one photo (cost and capacity,
sustainability). Answers TA comment 4 on the progress report: resource claims
should come from the implementations actually used, not general statements.

    python scripts/time_approaches.py > analysis/timing.txt

What is timed, all on this laptop (CPU only, no GPU):
  - Symbolic: the rule from bonus_submission/symbolic.py on N validation photos.
  - Deep learning: MobileNetV2 + the trained 64-unit layers on the same photos,
    one photo at a time (as a user would send them), after one warm-up photo.
    Model loading is timed separately, because it happens once.
  - LLM: not re-run. The seconds per photo were saved for every answer in the
    harness runs (approaches/llm/runs/), so they are summarised from there.
  - Human: about 20 s per photo, timed by the author during labelling (Lab 2).

Validation photos are used, not test photos: timing needs no labels, but this
keeps the test set out of everything except the one recorded test run.

AI assistance: first draft by Claude (Anthropic), November 2026; reviewed and
run by Kunyuan Hu. See SOURCES.md section 8.
"""

import json
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

os.environ.setdefault("KERAS_BACKEND", "torch")  # as in Lab 4

import keras
import numpy as np
import pandas as pd
from keras.applications.mobilenet_v2 import preprocess_input

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bonus_submission"))
import symbolic  # the submitted rule: measure(path) and predict(hue, saturation)

N = 100            # photos to time
IMAGE_SIZE = 224   # the size MobileNetV2 expects


def summary(seconds):
    """Mean and median seconds per photo, and photos per minute."""
    mean = statistics.mean(seconds)
    return (f"mean {mean:.3f} s, median {statistics.median(seconds):.3f} s per photo "
            f"(about {60 / mean:,.0f} photos per minute)")


def time_symbolic(paths):
    seconds = []
    for path in paths:
        start = time.perf_counter()
        hue, saturation = symbolic.measure(path)
        symbolic.predict(hue, saturation)
        seconds.append(time.perf_counter() - start)
    return seconds


def time_deep_learning(paths):
    start = time.perf_counter()
    base = keras.applications.MobileNetV2(input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
                                          include_top=False, weights="imagenet", pooling="avg")
    head = keras.models.load_model(ROOT / "bonus_submission" / "head_hidden64.keras")
    load_seconds = time.perf_counter() - start

    def predict_one(path):
        img = keras.utils.load_img(path, target_size=(IMAGE_SIZE, IMAGE_SIZE))
        batch = preprocess_input(np.array([keras.utils.img_to_array(img)]))
        return np.argmax(head.predict(base.predict(batch, verbose=0), verbose=0))

    predict_one(paths[0])  # warm-up: the first call is slower
    seconds = []
    for path in paths:
        start = time.perf_counter()
        predict_one(path)
        seconds.append(time.perf_counter() - start)
    return load_seconds, seconds


def llm_seconds(run_file):
    """Seconds per answer, as saved by the harness for every photo."""
    with open(run_file, encoding="utf-8") as f:
        lines = [json.loads(line) for line in f if line.strip()]
    return [r["seconds"] for r in lines[1:]]


def main():
    val = pd.read_csv(ROOT / "data" / "splits" / "val.csv")
    paths = [ROOT / p for p in random.Random(0).sample(list(val["path"]), N)]

    print(f"Machine: {platform.processor() or platform.machine()}, {os.cpu_count()} CPU threads, "
          f"{platform.system()} {platform.release()}; no GPU used")
    print(f"Timed on {N} validation photos (seeded sample)\n")

    print("Human baseline:   about 20 s per photo (self-timed during Lab 2 labelling)")
    print(f"Symbolic (rule):  {summary(time_symbolic(paths))}")
    load_seconds, dl = time_deep_learning(paths)
    print(f"Deep learning:    {summary(dl)}; loading the model once: {load_seconds:.1f} s")
    runs = ROOT / "approaches" / "llm" / "runs"
    for name in ["v3_test.jsonl", "v3_val.jsonl"]:
        print(f"LLM ({name}): {summary(llm_seconds(runs / name))} [saved harness timings]")


if __name__ == "__main__":
    main()
