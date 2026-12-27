# Bonus progress report: outline

Due **Tue 2026-11-24** on MarkUs. `progress.pdf`, at most 3 pages of content
(references, GenAI statement and partner statement do not count), 11pt or
larger, 1-inch margins. Only the first 3 pages are graded. Graded out of 4:
**soundness 3**, **clarity 1** (scaled to up to +1%).

This is a map, not the report: section by section, what the spec asks, a page
budget, the evidence, and where each TA comment from the October report is
answered. Every number must come from `bonus_submission/eval.py` (test) or
from FINDINGS F20 to F22 (training and validation).

## TA comments from the October report, and where each is answered

| # | Comment, in short | Where it is answered |
|---|---|---|
| 1 | "Peel's rules" vs drop-off items relabelled garbage | Section 1: call it a simplified three-class scheme, not disposal advice; name the collapsed items and the consequence |
| 2 | Same picture can cross the split under a different file name | Section 1 (the finding), section 4 (scores without copies). FINDINGS F22 |
| 3 | Don't rule out chance from the size of a gap | Section 4: "observed", with the counts of photos only one approach got right |
| 4 | Unqualified resource and explainability claims | Not a required section here. Avoid repeating the claims; fix on the poster |

## Page budget

| Section | Pages |
|---|---|
| 1. Task, data and evaluation | ~0.5 |
| 2. Machine learning | ~0.9 (diagram + curve + table) |
| 3. LLM prompting | ~0.9 (prompt + table) |
| 4. Preliminary results | ~0.6 (table + short text) |
| (optional) Discussion | only if space is left; not graded |
| References, GenAI statement | do not count |

Tight. Write lean; the October text for section 1 can be cut hard because the
grader already knows the project.

---

## 1. Task, data and evaluation · ~0.5 page

Spec: input, output, dataset (size, features, labels, difficulty), one example
input and expected output, metric; justify any change since October.

- Input: one 256 × 256 colour photo of one waste item. Output: recycling,
  organics or garbage.
- Dataset: Kaggle, 15,000 photos, 30 item types, half studio and half
  real-world; `tea_bags` excluded, 14,500 used; split 10,150 / 2,146 / 2,204;
  about 69 / 10 / 21% recycling / organics / garbage.
- **Comment 1:** the labels are a simplified three-class scheme *based on*
  Peel's rules, not disposal advice. Clothing and shoes (Peel: reuse /
  drop-off) and full aerosol cans (drop-off) are labelled garbage. So a
  model answering "garbage" for a shirt is scored correct, though the real
  advice is to donate it. (`data/mapping.csv`, decisions table.)
- **Comment 2:** at least 1,048 of 2,204 test photos (48%) have a copy of the
  same picture in training; 749 are byte-identical files. Found with a
  thumbnail comparison and checked by eye and by file hash. Only the deep
  learning approach trained on these photos, so results are also given for
  the 1,156 test photos with no copy. (F22.)
- Metric unchanged: macro-F1, plus accuracy and per-bin F1. One sentence why.
- Example: keep Figure 1 (foam cups, ex_011, expected recycling). It has no
  copy in training. Deep learning said recycling, the LLM garbage (even
  though "foam cups" is in its prompt). Could be reused in section 3 or 4.

## 2. Machine learning · ~0.9 page

Spec: final architecture with a diagram, justified; which weights are from
scratch / fine-tuned / frozen; training curve and interpretation; at least one
tuned hyperparameter with a table (Hyperparameter | Training metric |
Validation metric | Observations); **no test metrics**.

- **Diagram:** `report/figure_ml_architecture.png` (grey = frozen, green =
  trained from scratch). Made by `scripts/make_architecture_figure.py`.
- **Weights:** MobileNetV2 (ImageNet) frozen, 2,257,984 weights; two new
  layers trained from scratch, 81,984 + 195 = 82,179 weights. Nothing
  fine-tuned.
- **Why this architecture:** a photo-classification task with only 10,150
  training photos; a network pretrained on millions of photos already
  describes shapes, textures and materials; freezing it means only 82,179
  weights are learned from our data, and its outputs can be computed once, so
  training takes seconds on a laptop CPU. Same approach as Lab 4.
- **Training curve:** `approaches/deep_learning/curve_hidden64.png`. What it
  shows: training accuracy climbs to 0.997; validation accuracy levels off at
  about 0.94 to 0.965 by epoch 4 and only wobbles after; validation loss is
  lowest around epoch 3 and then rises with spikes. So the model overfits
  after the first few epochs. Epochs (20) were not tuned; state it, and that
  validation accuracy stays in the same band, so stopping earlier would likely
  change little.
- **Hyperparameter table** (F20, F22). Hidden layer size:

  | Hidden units | Train macro-F1 | Val macro-F1 (2,146) | Val, no copy in train (1,101) | Observations |
  |---|---|---|---|---|
  | 0 | 0.970 | 0.927 | 0.890 | garbage weakest (val F1 0.86) |
  | **64 (chosen)** | 0.997 | 0.946 | 0.907 | +0.019; garbage 0.91 |
  | 256 | 0.995 | 0.948 | 0.913 | +0.002, inside the 0.01 margin, so the simpler model |

  Point to make: the choice holds on the validation photos with no copy too.
- Fixed settings: Adam, learning rate 0.001, batch 32, 20 epochs, seed 211.

## 3. LLM prompting · ~0.9 page

Spec: final prompt structure and decisions, including how the LLM gets the
same input; the actual prompt if feasible; model name; data used for prompt
development and choice, with sizes; a prompt log (baseline, control, at least
three changes) with training and validation metrics; **no test metrics**;
unparseable output reported or counted wrong.

- Model: `gemma4:e4b` (Gemma 4, Q4_K_M) run locally through Ollama;
  temperature 0, seed 0, thinking off (about 19 times slower, F21).
- Same input: the photo is attached as an image, the same 256 × 256 file the
  other approaches see. The file path is never in the prompt (it contains
  the item type).
- Output: the model must answer in a JSON structure limited to the three
  bins. 0 invalid answers in every run; an invalid one would count as wrong.
- **The v3 prompt** is 8 lines, so it can go in full (from
  `bonus_submission/llm_inference.py`).
- Data: 60 training photos (20 per bin, seeded) to develop prompts; the best
  few compared on 150 validation photos (50 per bin).
- **Prompt log** (F21):

  | Version | Change | Train macro-F1 (60) | Val macro-F1 (150) | Observations |
  |---|---|---|---|---|
  | v0 | baseline: the three bins only | 0.472 | 0.557 | most errors are rule errors |
  | v1 | control: bins in another order | 0.469 | — | 9 of 60 changed: the noise floor |
  | v0_noimage | v0 without the photo | 0.167 | — | all "garbage": it does use the photo |
  | v2 | v0 + Peel's rules | 0.540 | 0.627 | fixes cutlery, lids, straws, food |
  | **v3 (chosen)** | v2 minus "anything else is garbage" | 0.552 | **0.678** | 28 fixes, 9 breaks vs v0 on val |

- Points to make: the control shows a ±0.05 noise floor on 60 photos, so a
  change counted only above that; 60 photos could not separate v2 from v3,
  150 could; the rules in v2 and v3 name many item types, so from v2 the task
  is "apply given rules" (like the human, who had studied them).

## 4. Preliminary results · ~0.6 page

Spec: extend the October table with the best ML and best LLM; apply October
corrections; if full-test inference was not possible, explain (it was
possible for all three automatic approaches).

- **Table** (from `eval.py`, macro-F1 with accuracy):

  | | Subset (45) | Full test (2,204) | No copy in train (1,156) | Copy in train (1,048) |
  |---|---|---|---|---|
  | Human | 0.911 | n/a | n/a | n/a |
  | Symbolic | 0.474 | 0.428 | 0.414 | 0.445 |
  | Deep learning | 0.956 | 0.939 | **0.889** | 0.995 |
  | LLM (v3) | 0.638 | 0.612 | 0.615 | 0.593 |

- Points to make (F23):
  - The rule and the LLM score about the same with and without copies, so
    the two groups are about equally hard; deep learning's +0.106 is
    remembering. 0.889 is its honest score, still far above the LLM.
  - **Comment 3:** deep learning vs the human on the 45 is an observed
    difference only: 4 photos only it got right, 2 only the human got right,
    and 23 of the 45 have copies.
  - The LLM's weak bin is garbage (F1 0.41): it sends much recycling there.
  - Full-test inference was done for all three automatic approaches.

## Optional discussion

Not graded. Only if space allows: the LLM ignores some rules it is given
(foam, paper cups); studio vs real-world barely matters for anyone, but the
folders share copies. Otherwise save for the poster.

## References and statements

- Add: MobileNetV2 (Sandler et al., 2018); Keras; Gemma 4 model card; Ollama.
  Keep [1] to [3] from October. Cite only what you opened; one style (the
  October report used ACM).
- GenAI statement: update to cover the bonus work, checked against SOURCES
  §8 (duplicate check, bonus scripts, eval.py, this outline, any drafting).
- No partner statement (working alone).
