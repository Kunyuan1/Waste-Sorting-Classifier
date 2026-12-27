# Waste Stream Classification — CSC 211H5 Course Project

Given a photograph of a single waste item, predict which of Peel Region's three
curbside streams it belongs in: **recycling**, **organics**, or **garbage**.

The same task is solved four ways and compared: a human baseline, a rule-based
computer vision approach, a trained deep learning model, and an LLM prompted
with the image. The goal is not to find a single winner but to characterise the
tradeoffs — where each approach fails, how it fails, and what that costs.

**Author:** Kunyuan Hu · **Term:** Fall 2026

---

**Final report:** [`final_submission/supplemental.pdf`](final_submission/supplemental.pdf) ·
**Poster:** [`final_submission/poster.pdf`](final_submission/poster.pdf)

---

## Results

Macro-F1 on the test photos (accuracy in brackets). Every number is printed by
`python final_submission/eval.py`, which also gives 95% bootstrap intervals.

| Approach | 45 shared photos | Full test set (2,204) | Test photos with no copy in training (1,156) |
|---|---|---|---|
| Human baseline | 0.911 (0.911) | – | – |
| Colour rule (OpenCV) | 0.474 (0.467) | 0.428 (0.487) | 0.414 (0.469) |
| **Deep learning** (frozen MobileNetV2 + 64-unit layer) | 0.956 (0.956) | 0.939 (0.953) | **0.889 (0.913)** |
| LLM (`gemma4:e4b`, prompt v3) | 0.638 (0.622) | 0.612 (0.583) | 0.615 (0.590) |
| Always answering "recycling" | – | 0.272 (0.690) | – |

![Macro-F1 of every approach with 95% intervals](poster/figures/results.png)

- **About half the test photos also appear in training** (at least 1,048 of
  2,204). Deep learning scores 0.995 on those and 0.889 on the rest, so 0.889 is
  its fair score. The rule and the LLM never trained on the photos and score
  about the same on both groups.
- **Deep learning clearly beats the LLM and the rule.** Against the human, the
  45-photo gap is +0.045 with a 95% interval of −0.063 to +0.154, so these photos
  do not show which of the two is better.
- **Each approach fails differently.** The human makes rule mistakes, the rule
  sees colour and not material, and the LLM recognises items but follows sorting
  habits from elsewhere even with Peel's rules in the prompt.
- **Asking the LLM for a short reason first (prompt v4) raised validation
  macro-F1 from 0.678 to 0.841.** It was tried after the test run, so it is
  reported on validation only.

All three machine approaches ran on a laptop CPU. The reasoning behind each
result is in [`FINDINGS.md`](FINDINGS.md).

---

## Data

**Source:** [Recyclable and Household Waste Classification](https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification)
(alistairking, MIT). 15,000 PNGs at 256×256, 30 item categories, 500 each.

Every category splits into `default/` (clean studio shots) and `real_world/`
(cluttered, in-bin, on-the-ground), 250 apiece. That split is used as a built-in
robustness test: train on the easy images, measure the drop on the hard ones.

A planned set of own photographs was dropped, with a TA's approval;
the `default`/`real_world` split is the robustness test instead.

### Splits

Stratified across all 60 *(category × subset)* pools, seed 211, reproducible.

| Split | Images | recycling | organics | garbage |
|---|---|---|---|---|
| train | 10,150 | 7,000 | 1,050 | 2,100 |
| val | 2,146 | 1,480 | 222 | 444 |
| test | 2,204 | 1,520 | 228 | 456 |

One category (`tea_bags`, 500 images) is excluded — see Findings below — so
14,500 of the 15,000 images are in use.

Written as CSV manifests in `data/splits/` — no files are moved or duplicated.

### Labels

The dataset labels items by **type**, not by bin, so `data/mapping.csv` maps the
30 categories onto the three streams using Peel Region's published rules.

- **Streams:** 20 recycling · 6 garbage · 3 organics · 1 excluded
- **Confidence:** 22 `clear` · 5 `judgment` · 2 `inferred` · 1 `excluded`
- **16 rows** confirmed against Peel's item-level waste sorter

Every row records the rule it rests on, the sorter's verdict where one exists,
and a note explaining any judgment call. Full provenance is in
[`SOURCES.md`](SOURCES.md).

> **Label authority:** Mississauga's waste collection is run by **Region of
> Peel**, and Peel's recycling program moved to **Circular Materials** on
> 2026-01-01. Organics and garbage remain with Peel. Both sources are cited.

---

## Findings about the task and data

Three structural results, established before any model was built. Each of them
constrains what *any* approach can achieve, which reframes the comparison.

**1. Some items cannot be classified from a photograph at all.** Whether an
aerosol can is recyclable depends on a hazard symbol; whether a glass bottle is
depends on whether it held alcohol. Neither is visible. This is a hard ceiling
that the human, the rules, the model and the LLM all hit equally — so the
interesting question becomes which approaches *admit* uncertainty rather than
confidently guessing.

**2. The dataset's labels are noisy — one category badly enough to drop.** An
audit of 20 `tea_bags` images found 7 retail boxes of unopened tea, 1 website
advertisement, 6 pyramid mesh bags (garbage under Peel's rules, not organics),
and only 5 genuine flat paper bags. About 75% is either the wrong object or the
wrong stream, so the category was **excluded on TA advice (2026-09-22)**.
`styrofoam_food_containers` shows the same failure mode more mildly. A public
dataset's folder labels are not automatically trustworthy, and the exclusion is
itself a reportable result. Evidence in `data/sources/`.

**3. Two official sources disagree.** Peel's garbage page and the Circular
Materials accepted-materials list conflict on several items, most likely because
the Peel page predates the January 2026 transition. Real-world ambiguity about
what "correct" even means is part of the problem, not a distraction from it.

### Known limitation: three classes cannot represent Peel's system

Peel actually operates five destinations — recycling, organics, garbage,
Community Recycling Centre drop-off, and special collection. Clothing, shoes and
full aerosol cans fall outside the three curbside bins entirely.

**Decision (2026-09-20), confirmed by a TA on 2026-09-22:** keep three classes
and map CRC/special items to `garbage`, stating the collapse explicitly as a
limitation of the task framing rather than hiding it.

Four other decisions were made at the same time: the
stream-balanced evaluation set is acceptable; where two official sources
conflict, use the most recent and report the disagreement; a badly mislabelled
category should be dropped; and documented inference is acceptable where no
published rule exists. Full record in [`SOURCES.md`](SOURCES.md) §6b.

---

## Evaluation

**Primary metric: macro-F1**, with a confusion matrix.

Accuracy is misleading here — the streams are imbalanced roughly 3.3:1, so a
model that predicted "recycling" for everything would score 69% accuracy on the
test set (but a macro-F1 of only 0.272) while being useless. Macro-F1 weights the
three classes equally. Error costs are also asymmetric: putting garbage into
recycling contaminates a whole batch, which is worse than the reverse.

**Two tiers**, because the human baseline caps how many examples all four
approaches can share:

- **Tier 1 — four-way comparison** on the same 45 photos for every approach.
- **Tier 2 — full test set (2,204)** for the rule, deep learning and the LLM,
  also split into photos with and without a copy in training. Reported
  separately and labelled as such.

**Three additional considerations** (the project requires choosing three):
sustainability, cost and capacity, explainability.

### Human baseline design

Ground truth and the human baseline are deliberately **separate roles**, so the
baseline is not circular:

|  | Ground truth | Human baseline |
|---|---|---|
| Who | Me, plus the published rules | Me, from memory (planned as naive volunteers; see below) |
| Conditions | Unlimited time, guide open | About 20 s per photo, no lookups |
| Purpose | Defines correctness | An approach being measured |

Volunteers were the original plan; in Lab 2 the author labelled the 45 photos
instead. Because the author had studied Peel's rules while building the labels,
this is an **informed** baseline, likely stronger than a typical resident, and
with one labeller there is no inter-annotator agreement. Both are stated as
limitations in the reports.

The 45 sampled images are copied out under anonymised names (`ex_001.png` …)
because the original Kaggle path contains the category name, which would give
the answer away.

---

## Repository layout

```
├── README.md                    this file
├── FINDINGS.md                  findings (F1–F26), decisions and their reasoning
├── SOURCES.md                   provenance for every source, rule, tool and model; AI-use log
├── requirements.txt             Python packages and versions
├── final_submission/            FINAL VERSION: poster, script, supplemental report, code, CSVs
├── bonus_submission/            bonus progress report (deep learning and LLM), as of Nov 24
├── submission/                  progress report (human and colour rule), as of Oct 23
├── approaches/
│   ├── algorithmic/             the OpenCV colour rule and its design notes
│   ├── deep_learning/           feature extraction, training, the one test run, weights
│   └── llm/                     prompt harness (v0–v5) and every saved response
├── eval/                        test predictions, one file per approach
├── analysis/                    eval.py output, duplicate check, timings, measurements
├── data/
│   ├── mapping.csv              30 item types → 3 bins, with evidence
│   ├── splits/                  train, validation and test lists
│   ├── labels/                  answer key for the 45 human-labelled photos
│   ├── sources/                 contact sheets from checking the photo labels
│   └── kaggle/                  the photos (gitignored; download below)
├── scripts/                     data split, measurements, scoring, figures, timing
├── poster/                      poster source and figures
└── report/                      report and script sources, outlines, Q&A notes
```

---

## Running it

```powershell
python -m pip install -r requirements.txt
```

**Without downloading the photos**, from the repository folder:

```powershell
python final_submission/eval.py            # every score in the report, from the CSVs
python final_submission/symbolic.py        # each of these sorts test_sample.png
python final_submission/ml_inference.py
python final_submission/llm_inference.py   # needs Ollama running, with gemma4:e4b pulled
```

**From scratch**, with the photos (the Kaggle CLI needs an API token,
kaggle.com → Settings → API):

```powershell
kaggle datasets download -d alistairking/recyclable-and-household-waste-classification -p data\kaggle --unzip
python scripts/build_splits.py
python scripts/sample_baseline.py
python approaches/deep_learning/extract_features.py
python approaches/deep_learning/train.py
python approaches/llm/harness.py
```

`build_splits.py` and `sample_baseline.py` both read `data/mapping.csv`. If any bin
assignment changes, re-run both in order, or the splits and the answer key will
disagree with the rules.

---

## Timeline

| Date (2026) | Milestone |
|---|---|
| Sep 22 | Human baseline: 45 photos labelled |
| Sep 29 | Colour rule finished and run once on the test set |
| Oct 23 | Progress report (human and colour rule) |
| Nov 17 | Deep learning and LLM each run once on the test set |
| Nov 24 | Bonus progress report (deep learning and LLM) |
| Dec 4 | Final submission: poster, script, supplemental report, code |
| Dec 7–8 | Project showcase |

---

## Limitations

- **Three bins, not Peel's five destinations.** Clothing, shoes and full aerosols
  are labelled garbage here but belong at a drop-off depot. This is a sorting
  exercise, not disposal advice.
- **The human baseline is one informed person on 45 photos**, so there is no
  agreement measure.
- **Web photos, many duplicated.** How well any approach works on real kitchen
  photos is untested.
- **Labels are per item type.** Only some of the 29 item folders were audited for
  mislabelled photos.

## Acknowledgements

Built for CSC211H5 at the University of Toronto Mississauga. Photos: Alistair
King's Kaggle dataset. Sorting rules: Region of Peel and Circular Materials
([2026 recycling guide](https://www.circularmaterials.ca/wp-content/uploads/2025/12/Peel-Region-1.pdf)). The
LLM harness is adapted from the course's Lab 8 starter code. Code and drafts were
written with help from Claude (Anthropic); the log is in
[`SOURCES.md`](SOURCES.md) §8.
