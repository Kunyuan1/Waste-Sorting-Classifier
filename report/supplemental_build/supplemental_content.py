"""Content of the supplemental report, as a list of blocks, written to JSON for
the Word builder. Every number is copied from analysis/final_eval_output.txt,
the bonus report, or FINDINGS F12-F26."""
import json
from pathlib import Path

P = str(Path(__file__).resolve().parent.parent.parent)      # the project folder
S = []
h1 = lambda t: S.append({"h1": t})
h2 = lambda t: S.append({"h2": t})
p = lambda t: S.append({"p": t})
bl = lambda *items: S.append({"bullets": list(items)})
tbl = lambda rows, caption, widths=None: S.append({"table": rows, "caption": caption, "widths": widths})
img = lambda path, width, caption: S.append({"image": path, "width": width, "caption": caption})
code = lambda t: S.append({"code": t})

S.append({"title": "Which Bin? Sorting Waste Photos for the Region of Peel — Supplemental Report"})
S.append({"subtitle": "Kunyuan Hu · CSC211H5 · University of Toronto Mississauga · December 2026"})

p("This report holds the details behind the poster: how each approach was built and evaluated, the full results, "
  "and the limitations. It reuses and corrects material from the progress report (October 23) and the bonus progress "
  "report (November 24); section 0 lists what changed since then. Every test number comes from **eval.py**, run on the "
  "five submitted CSV files (full output reproduced by running `python eval.py`).")

# ---------------------------------------------------------------- 0
h1("0. What changed since the progress reports")
bl("**3-bin labels are a simplification, not disposal advice** (TA comment 1). Clothing, shoes and full aerosol cans, "
   "which Peel sends to drop-off depots, are labelled garbage. A \"garbage\" answer for a shirt is scored correct "
   "although the shirt should be donated (section 1).",
   "**Duplicate photos checked** (TA comment 2). At least 1,048 of 2,204 test photos (48%) have the same picture in "
   "training. Every approach is now also scored on the 1,156 test photos without a copy (sections 1.3 and 5).",
   "**\"Too large to be chance\" replaced by measured uncertainty** (TA comment 3). Results now carry 95% bootstrap "
   "intervals; deep learning vs the human on the 45 shared photos is reported as an observed difference, not a win (section 5.2).",
   "**Resource claims now come from measurements** (TA comment 4). The progress report said deep learning needs a GPU, "
   "the LLM is paid and remote, and deep learning gives no reason. All four approaches ran on a laptop CPU with no fees, "
   "and the time per photo of each was measured (section 6).",
   "**Two more prompt changes (v4, v5)**, added on November 26 after the LLM's test run, scored on training and "
   "validation photos only. v3 stays the tested prompt (section 4).",
   "**References** reformatted to ACM (section 8).")

# ---------------------------------------------------------------- 1
h1("1. Task, data and evaluation setup")
h2("1.1 Task and labels")
p("The input is one 256 × 256 colour photo of a single waste item; the output is one of three Region of Peel curbside "
  "streams: recycling (blue cart), organics (green cart) or garbage (grey cart). The photos come from the Recyclable "
  "and Household Waste Classification dataset [4]: 15,000 photos of 30 item types, 500 each, half studio shots and half "
  "real-world scenes. The dataset labels what an item is, not where it goes, so each item type was mapped to a stream "
  "using Peel's published rules [2, 7]: 22 mappings come from a stated rule, 5 needed a judgment call, and 2 were inferred "
  "from similar items. Tea bags were excluded after an audit found about 75% of their photos showed the wrong object or "
  "belonged in another stream. This leaves 29 item types and 14,500 photos.")
img(P + r"\report\figure1_ex011.png", 2.0, "Figure 1: Example input, foam cups (test photo ex_011). Expected output: recycling. "
    "Foam is accepted in Peel's blue cart, though many people would guess garbage.")
p("**The labels simplify Peel's system.** Peel has five destinations; clothing, shoes and full aerosol cans go to "
  "drop-off depots, not a cart. They are labelled garbage here, so the task measures sorting into three curbside bins, "
  "and no output should be read as disposal advice.")

h2("1.2 Metric")
p("**Primary metric: macro-F1**, the F1 score of each bin averaged with equal weight. The bins are very unequal "
  "(test set: 69% recycling, 10% organics, 21% garbage), so accuracy rewards ignoring the small bins: always answering "
  "\"recycling\" scores 0.690 accuracy but only 0.272 macro-F1, because it never finds an organics or garbage item. "
  "Macro-F1 gives each bin a third of the score. **Secondary:** accuracy, per-bin precision, recall and F1, confusion "
  "matrices, agreement counts between approaches, and 95% bootstrap intervals (section 5.2). All are computable from "
  "the prediction files for all four approaches.")

h2("1.3 Keeping the test set separate")
bl("**Split.** 70/15/15, stratified across the 58 groups formed by item type × photo style (studio or real-world), "
   "with a fixed random seed (211): 10,150 training, 2,146 validation and 2,204 test photos (76 per item type). "
   "No file is in two sets.",
   "**Development used training and validation photos only.** The rule's thresholds were set on training "
   "measurements; deep learning was trained on training photos and its hidden-layer size chosen on validation; LLM "
   "prompts were developed on 60 training photos and compared on 150 validation photos.",
   "**Each approach was run once on the test set** and not changed afterwards (rule 2026-09-29; deep learning and LLM "
   "2026-11-17). Prompt versions v4 and v5 were written later and never run on the test set.",
   "**Test photos seen early.** The 45 human-evaluation photos were viewed when labelling them, as Lab 2 required, and "
   "about seven test photos came up in early label audits. None were used to set any threshold, weight or prompt.")
p("**Duplicates (found after the test runs).** The split kept files apart but assumed every file was a different "
  "photo. Comparing every test photo with every training photo (16 × 16 colour thumbnails, closest match, pairs checked by "
  "eye; cut-off gap 2.0) found that **at least 1,048 test photos (48%) have the same picture in training**, 749 of them "
  "byte-identical files, so the copies come from the dataset itself (stock-photo watermarks suggest it was gathered by web "
  "image search). Validation is affected the same way (1,045 of 2,146), and 23 of the 45 human-evaluation photos have a copy. "
  "Only deep learning learns from training photos, so only its score can be inflated; every approach is therefore also "
  "scored on the 1,156 test photos without a copy. Re-splitting and retraining would have meant a second test run for every "
  "approach, so it was not done (section 7).")

h2("1.4 Human evaluation subset")
p("The 45 human-labelled photos were drawn from the test set only: 15 per bin, across 21 of the 29 item types, with "
  "aerosol cans and glass bottles included on purpose because their correct bin cannot always be judged from a photo. "
  "The subset is balanced on purpose: a random sample of 45 would hold only about five organics photos, too few to score "
  "that bin when macro-F1 gives it a third of the weight. Otherwise it looks comparable to the full test set:")
tbl([["", "Subset (45)", "Full test set (2,204)"],
     ["Label mix (recycling / organics / garbage)", "33% / 33% / 33%", "69% / 10% / 21%"],
     ["Studio photos", "60% (27 of 45)", "50%"],
     ["Rule macro-F1", "0.474", "0.428"],
     ["Deep learning macro-F1", "0.956", "0.939"],
     ["LLM macro-F1", "0.638", "0.612"]],
    "Table 1: Is the 45-photo subset representative? The three automated approaches score similarly on both sets.")

# ---------------------------------------------------------------- 2
h1("2. Human baseline and algorithmic approach")
h2("2.1 Human baseline")
p("I labelled the 45 subset photos myself, choosing one of the three streams for each. I saw only anonymised copies "
  "(ex_001 to ex_045) in shuffled order, because the original file names contain the item type and would reveal the "
  "answer. I worked from memory and the photo alone, without Peel's rules or my mapping open, taking about 20 seconds "
  "per photo. Because I had studied Peel's rules while building the labels, this is an **informed** baseline, most likely "
  "stronger than a typical resident, and with one labeller there is no measure of agreement between people.")
h2("2.2 Algorithmic (symbolic) approach")
p("The rule looks only at colour. It keeps the middle 70% of the photo (pixels 38 to 218 of 256) to ignore most of the "
  "background, converts it to HSV with OpenCV, and takes the average hue (which colour) and saturation (how vivid). "
  "Then: **if hue < 32 and saturation > 60 (brown and vivid) → organics; else if saturation < 30 (nearly colourless) → "
  "garbage; else → recycling**, the most common stream. Nothing is learned; the two rules cannot both fire, so their "
  "order does not matter. Implemented in symbolic.py.")
p("**Design choices (training photos only).** I measured eight simple properties of 1,160 training photos (colour, "
  "brightness, number of edges and circles, and others); only hue and saturation separated the bins usefully. Candidate "
  "rule sets were compared by macro-F1 on those photos, and the chosen one scored 0.47. (1) The photo is cropped because "
  "the whole image mostly measured the background; automatic background removal was tried but erased white objects such "
  "as foam cups. (2) Organics must be brown **and** vivid, because brown alone also caught many pale items (steel cans, "
  "foam, glass); this raised organics F1 on training photos from 0.29 to 0.48. (3) The weak garbage rule was kept "
  "because without it the garbage bin would score zero.")

# ---------------------------------------------------------------- 3
h1("3. Machine learning details")
img(P + r"\report\figure_ml_architecture.png", 6.5, "Figure 2: Deep learning architecture. Grey: pretrained weights, frozen. "
    "Green: trained from scratch on the 10,150 training photos.")
bl("**Transfer learning, frozen.** MobileNetV2 [6] with ImageNet weights [3], loaded from keras.applications, without its "
   "1,000-class output layer (average pooling). It turns each photo, resized to 224 × 224 and scaled to −1..1, into "
   "1,280 numbers. All 2,257,984 of its weights stay frozen; **none were fine-tuned**.",
   "**Trained from scratch:** a 64-unit hidden layer (ReLU, 81,984 weights) and a 3-unit softmax output layer "
   "(195 weights): 82,179 trained weights in total.",
   "**Why this architecture:** 10,150 photos are too few to teach a network to see from scratch, but MobileNetV2 already "
   "recognises shapes, textures and materials. Because it is frozen, its 1,280 numbers were computed once (about 12 "
   "minutes on a laptop CPU) and reused, so each training run took seconds.",
   "**Training:** Adam (learning rate 0.001), sparse categorical cross-entropy, 20 epochs, batch size 32, seed 211, in "
   "Keras [1] with the PyTorch backend [5]. Code: ml_train.py; weights: head_hidden64.keras; inference: ml_inference.py.")
img(P + r"\approaches\deep_learning\curve_hidden64.png", 6.0, "Figure 3: Training curve, 64 hidden units: loss (left) and "
    "accuracy (right) per epoch on 10,150 training and 2,146 validation photos.")
p("**Interpretation.** Training accuracy keeps rising to 0.997, but validation accuracy stops improving after about 4 "
  "epochs and moves between 0.94 and 0.965, and validation loss is lowest around epoch 3 and then rises. The model "
  "starts to overfit: it keeps fitting the training photos without getting better on new ones. The number of epochs was "
  "not tuned; since validation accuracy stays in the same range, stopping earlier would probably change little.")
p("**Hyperparameter: size of the hidden layer.** Each setting was trained for 20 epochs and judged by validation "
  "macro-F1, with a rule set in advance: a bigger model had to win by more than 0.01 to be chosen. Because about half "
  "the validation photos also have a copy in training (section 1.3), the choice was re-checked on the 1,101 validation "
  "photos without a copy, and it holds. No test numbers were used.")
tbl([["Hidden units", "Trained weights", "Training macro-F1 (10,150)", "Validation macro-F1 (2,146)", "Validation, no copy (1,101)", "Observations"],
     ["0", "3,843", "0.970", "0.927", "0.890", "Garbage weakest (validation F1 0.86)"],
     ["64 (chosen)", "82,179", "0.997", "0.946", "0.907", "+0.019; garbage F1 up to 0.91"],
     ["256", "328,707", "0.995", "0.948", "0.913", "+0.002: inside the 0.01 margin, keep 64"]],
    "Table 2: Hyperparameter tuning. Every setting overfits (training near 1.0).")

# ---------------------------------------------------------------- 4
h1("4. LLM prompting details")
bl("**Model:** Google's Gemma 4, gemma4:e4b (7.5B parameters, 4-bit quantised), run locally through Ollama 0.40.16 [8]; "
   "no API fees, and no photo leaves the laptop.",
   "**Same input as the other approaches:** the 256 × 256 photo is attached as an image. The file name is never in the "
   "prompt, because it contains the item type.",
   "**Settings:** temperature 0 and seed 0 (the same photo always gets the same answer), context window 8,192 tokens, "
   "and the model's \"thinking\" mode off: with it on, one photo took about 90 s instead of about 5 s.",
   "**Answer format:** a JSON schema allows only {\"answer\": \"recycling\" | \"organics\" | \"garbage\"} (v4 adds a "
   "\"reason\" field before the answer). Any other reply is stored as INVALID and counted as wrong by eval.py. "
   "**No invalid answer occurred** in any run (training, validation or test).",
   "**Data for developing and choosing the prompt:** 60 training photos (20 per bin, seeded) for every version; the best "
   "few then compared on 150 validation photos (50 per bin, seeded). v3 was chosen and run once on the test set. "
   "The harness (llm_harness.py, adapted from the Lab 8 starter [10]) saves every response with its setup.")
h2("4.1 Final (tested) prompt: v3")
code("You are helping a resident of the Region of Peel (Ontario, Canada) sort their waste.\n"
     "Look at the photo of a single waste item and decide which curbside stream it belongs in:\n"
     "recycling (blue cart), organics (green cart), or garbage (grey cart).\n\n"
     "Region of Peel sorting rules:\n"
     "- Recycling (blue cart): paper, newspapers, magazines, cardboard, paper cups, plastic containers and tubs, foam cups "
     "and foam food containers, metal cans (including empty aerosol cans), glass bottles and jars.\n"
     "- Organics (green cart): food scraps, including fruit and vegetable peels, eggshells, and coffee grounds.\n"
     "- Garbage (grey cart): plastic cutlery, plastic straws, and coffee-cup lids. For this task, clothing and shoes also count as garbage.")
h2("4.2 Prompt log")
p("Each version changes one thing; the change and hypothesis were written in the harness before each run. A control "
  "(v1) that only reordered the bins changed 9 of the 60 answers (5 fixes, 4 breaks) but moved macro-F1 by only 0.003, "
  "so a change was trusted only if it moved macro-F1 by more than about 0.05 **and** fixes clearly outnumbered breaks.")
tbl([["Version", "Change", "Hypothesis", "Train (60)", "Val (150)", "Observations"],
     ["v0", "Baseline: the three bins only", "—", "0.472", "0.557", "22 of 32 errors are rule errors (coffee grounds → garbage; lids, cutlery → recycling)"],
     ["v1", "Control: bins listed in another order", "Should not matter", "0.469", "—", "9 of 60 answers flipped: the noise floor"],
     ["v0, no photo", "v0 with no photo attached", "Drops to the always-one-bin level", "0.167", "—", "All 60 called garbage: the model uses the photo"],
     ["v2", "v0 + Peel's sorting rules", "Fixes rule errors", "0.540", "0.627", "Fixed lids, cutlery, eggshells; broke newspaper, paper cups"],
     ["v3 (tested)", "v2 minus \"and anything not accepted … goes to garbage\"", "The catch-all pushed recyclables to garbage", "0.552", "0.678", "Equal to v2 on 60 photos, clearly better on 150 (15 fixes, 8 breaks)"],
     ["v4", "v3 + write a short reason (item and material) first", "Naming the item first lets the rules apply", "0.818", "0.841", "Added after the test run; +0.163 on validation (34 fixes, 9 breaks) at 3× the time"],
     ["v5", "v3 + \"Peel's rules differ from elsewhere\"", "General knowledge overrides the given rules", "0.564", "0.668", "Moved errors between bins (21 fixes, 20 breaks)"]],
    "Table 3: Prompt log, macro-F1 on training and validation photos. No invalid answers. No test numbers.")
p("**Why v3, not v4, is the tested prompt.** v4 was written on November 26, after v3's single test run (November 17), "
  "to complete the prompt log. It is clearly better on validation (0.841 vs 0.678) but was not run on the test set, to "
  "keep the one-test-run rule. The LLM's test score (0.612) therefore understates what this approach can do with a "
  "reasoning step. v4's reasons also make errors readable: some wrong answers describe the wrong object (an office-paper "
  "photo called \"a plastic straw\"), so the error is in recognising the item, not in applying the rule.")
p("**Caveat.** From v2 on, the rules in the prompt name many of the dataset's item types, so the LLM is applying rules it "
  "is given rather than showing it knows Peel's rules, like the human baseline, who had studied them.")

# ---------------------------------------------------------------- 5
h1("5. Full results")
h2("5.1 Results table")
tbl([["Approach", "Subset (n = 45)", "Full test set (n = 2,204)", "No copy in training (n = 1,156)", "Copy in training (n = 1,048)"],
     ["Human baseline", "0.911 (0.911)", "n/a", "n/a", "n/a"],
     ["Symbolic (rule)", "0.474 (0.467)", "0.428 (0.487)", "0.414 (0.469)", "0.445 (0.507)"],
     ["Deep learning", "0.956 (0.956)", "0.939 (0.953)", "0.889 (0.913)", "0.995 (0.996)"],
     ["LLM (prompt v3)", "0.638 (0.622)", "0.612 (0.583)", "0.615 (0.590)", "0.593 (0.574)"],
     ["Always \"recycling\" (reference)", "—", "0.272 (0.690)", "—", "—"]],
    "Table 4: Macro-F1, with accuracy in brackets. Every number is produced by eval.py. The human labelled only the 45 "
    "subset photos (labelling 2,204 by hand was not feasible), so the human has no full-test-set score.")
tbl([["Per-bin F1 (recycling / organics / garbage)", "Subset (45)", "Full test set (2,204)"],
     ["Human baseline", "0.87 / 1.00 / 0.86", "n/a"],
     ["Symbolic (rule)", "0.43 / 0.52 / 0.47", "0.59 / 0.40 / 0.29"],
     ["Deep learning", "0.93 / 0.97 / 0.97", "0.97 / 0.95 / 0.90"],
     ["LLM (prompt v3)", "0.60 / 0.80 / 0.51", "0.65 / 0.78 / 0.41"]],
    "Table 5: Secondary results, per-bin F1 (from eval.py).")
img(P + r"\poster\figures\results.png", 6.5, "Figure 4: Macro-F1 of every approach on the three sets of test photos, with "
    "95% bootstrap intervals (the poster's main figure).")
h2("5.2 How certain are the differences?")
p("eval.py redraws the same photos 1,000 times with replacement (seed 211), scores every approach on each redraw, and "
  "reports the middle 95% of the scores. If the interval for a difference includes 0, the photos do not show which "
  "approach is better.")
tbl([["Comparison (macro-F1)", "Observed difference", "95% interval", "Ahead in"],
     ["Deep learning − human (45)", "+0.045", "−0.063 to +0.154", "80% of redraws"],
     ["Human − LLM (45)", "+0.273", "+0.099 to +0.431", "100%"],
     ["LLM − rule (45)", "+0.164", "−0.021 to +0.359", "96%"],
     ["Deep learning − LLM (full test, 2,204)", "+0.327", "+0.303 to +0.352", "100%"],
     ["LLM − rule (full test)", "+0.184", "+0.151 to +0.213", "100%"],
     ["Deep learning − LLM (no copy, 1,156)", "+0.274", "+0.234 to +0.315", "100%"]],
    "Table 6: Uncertainty of the main comparisons (from eval.py).")
h2("5.3 Interpretation and failure patterns")
bl("**Deep learning leads, but about 0.1 of its full-test score is memory.** It scores 0.995 on test photos with a copy in "
   "training and 0.889 on the rest. The rule (+0.031) and the LLM (−0.022) score about the same on both groups, so the "
   "groups are about equally hard and the gap is remembering. **0.889 is its fair score**, still far ahead of the LLM "
   "and the rule on the same photos.",
   "**Deep learning vs the human cannot be separated** on the 45 photos: the difference rests on 4 photos only deep "
   "learning got right against 2 only the human got right, and its interval includes 0.",
   "**The human's mistakes are rule mistakes:** all four were recycling vs garbage, mostly plastics whose Peel rule differs "
   "from intuition (coffee-cup lids, cutlery).",
   "**The rule judges colour, not material:** colourless recycling is sent to garbage (52 of 76 foam cups), vivid brown "
   "cardboard to organics (50 of 76 boxes), and colourful garbage to recycling (63 of 76 straws).",
   "**The LLM's weak bin is garbage** (full-test F1 0.41; precision 0.30): it sends recyclables there despite its rules "
   "(67 of 76 foam cups, 65 of 76 paper cups). Its coffee-grounds errors are partly the dataset's: many of those photos "
   "show fresh coffee in scoops and pots, not used grounds.",
   "**Studio vs real-world photos barely matter** for any approach (deep learning 97% vs 94% accuracy, LLM 58% vs 59%, "
   "rule 47% vs 50%), but the two folders share many copies, so this comparison is blurred.")
img(P + r"\poster\figures\examples.png", 6.5, "Figure 5: Six of the 45 shared photos with each approach's answer "
    "(✗ = wrong). Each approach fails at least once. Clothing is \"garbage\" only under the 3-bin scheme.")

# ---------------------------------------------------------------- 6
h1("6. Cost, sustainability and explainability (measured)")
p("Time to sort one photo, measured on my laptop (AMD CPU, 16 threads, Windows 11, **no GPU**) for every approach as "
  "used: scripts/time_approaches.py on 100 seeded validation photos; the LLM's times are the per-answer times its harness "
  "saved.")
tbl([["Approach", "Seconds per photo", "Photos per minute", "One-off cost"],
     ["Human", "about 20 (self-timed)", "about 3", "studying Peel's rules"],
     ["Symbolic (rule)", "0.005", "about 11,600", "none"],
     ["Deep learning", "0.17", "about 350", "1.2 s to load; about 12 min feature extraction + seconds of training"],
     ["LLM, prompt v3", "2.9 to 4.8", "about 12 to 21", "6.6 GB model download"],
     ["LLM, prompt v4", "about 9", "about 7", "same"]],
    "Table 7: Measured time per photo. The LLM's speed varied between runs on the same machine, so it is a range.")
bl("**Cost and capacity:** all four ran on a laptop CPU, with no GPU and no fees. Deep learning is about 17 to 28× faster "
   "per photo than the LLM; the rule is about 4,000× faster than a person.",
   "**Sustainability:** on the same laptop, the LLM takes about 17 to 28× longer per photo than deep learning, so it uses "
   "that much more computing; v4's reasoning step about triples it again, and thinking mode would multiply it by about 19. "
   "Energy was not measured directly; time on the same machine is used as the proxy.",
   "**Explainability:** the rule exposes its two numbers (ex_007, a can shaped into a rose, was right only because it "
   "matched neither rule and fell to the default). The LLM can be asked for a reason (v4), which also raised validation "
   "macro-F1, though a stated reason is not guaranteed to be how it decided. Deep learning gives no reason by itself; "
   "explanation methods exist but were not applied here.")

# ---------------------------------------------------------------- 7
h1("7. Limitations")
bl("**Duplicate photos across the split.** At least 48% of test photos (and 49% of validation photos) have a copy in "
   "training, and mirrored or cropped copies were not detected, so 48% is a minimum. Effect: the full-test deep learning "
   "score (0.939) overstates it, so the poster's headline uses 0.889 on photos without a copy; the hidden-layer choice was "
   "re-checked on clean validation photos and holds; and the studio vs real-world comparison is blurred. Next time: remove "
   "duplicates before splitting.",
   "**One informed human on 45 photos.** I had studied Peel's rules, so 0.911 likely overstates a typical resident, and "
   "there is no agreement between labellers. Effect: the poster calls deep learning vs human undecided (interval −0.06 to "
   "+0.15), not a win.",
   "**Simplified 3-bin labels from item types.** \"Correct\" means my mapping of 29 item types (5 judgment calls, 2 "
   "inferred) and treats drop-off items as garbage. Effect: the recommendation is for sorting into three curbside bins, "
   "not for disposal advice.",
   "**Label noise in the dataset.** Coffee-grounds photos often show fresh coffee; 5 identical photos are labelled paper cups "
   "in one place and cup lids in another; tea bags were dropped. Effect: some errors (notably the LLM's coffee grounds) are "
   "partly the data's, and every score is capped by label noise.",
   "**Web stock photos, not phone photos of real waste.** No photo shows a hazard symbol or whether a bottle held alcohol, "
   "both of which change the bin. Effect: the recommended model's accuracy on a resident's own photos is unknown.",
   "**The tested LLM prompt is not the best one found.** v4 (0.841 on validation) came after the single test run, and the "
   "rules in v2 to v5 name many item types. Effect: the LLM's test score (0.612) understates the approach, and it measures "
   "applying given rules rather than knowing them.",
   "**Small prompt-development set.** On 60 training photos v3 and v2 looked equal (4 fixes, 4 breaks), but on 150 "
   "validation photos v3 was clearly better. Effect: prompt choices made on 60 photos alone would have been unreliable.",
   "**Timing on one laptop.** The LLM's time per photo varied (2.9 to 4.8 s) between runs, and energy was not measured. "
   "Effect: the resource comparison is in ratios on one machine, not absolute energy.")

# ---------------------------------------------------------------- 8
h1("8. References")
for ref in [
    "[1] François Chollet and others. 2015. Keras. Retrieved November 21, 2026 from https://keras.io",
    "[2] Circular Materials. 2025. Peel Region. Retrieved September 18, 2026 from https://www.circularmaterials.ca/resident-communities/peelregion/",
    "[3] Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li, and Li Fei-Fei. 2009. ImageNet: A large-scale hierarchical image database. In 2009 IEEE Conference on Computer Vision and Pattern Recognition (CVPR). 248–255. https://doi.org/10.1109/CVPR.2009.5206848",
    "[4] Alistair King. 2024. Recyclable and Household Waste Classification. Dataset. Kaggle. Retrieved September 18, 2026 from https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification",
    "[5] Adam Paszke, Sam Gross, Francisco Massa, Adam Lerer, James Bradbury, Gregory Chanan, Trevor Killeen, Zeming Lin, Natalia Gimelshein, Luca Antiga, Alban Desmaison, Andreas Köpf, Edward Yang, Zachary DeVito, Martin Raison, Alykhan Tejani, Sasank Chilamkurthy, Benoit Steiner, Lu Fang, Junjie Bai, and Soumith Chintala. 2019. PyTorch: An Imperative Style, High-Performance Deep Learning Library. In Advances in Neural Information Processing Systems 32 (NeurIPS 2019). 8024–8035.",
    "[6] Mark Sandler, Andrew Howard, Menglong Zhu, Andrey Zhmoginov, and Liang-Chieh Chen. 2018. MobileNetV2: Inverted Residuals and Linear Bottlenecks. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR). 4510–4520. https://doi.org/10.1109/CVPR.2018.00474",
    "[7] Region of Peel. 2026. Waste Sorter. Retrieved September 20, 2026 from https://peelregion.ca/waste/sorter",
    "[8] Ollama. 2026. gemma4. Model library page. Retrieved November 21, 2026 from https://ollama.com/library/gemma4",
    "[9] Lisa Zhang. 2026. Lab 4: Evaluating the Role of Data in a Gesture Classifier. CSC 211H5: Slides, Project & Practice. University of Toronto Mississauga. Retrieved November 21, 2026 from https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab04/lab04_handout.html",
    "[10] Lisa Zhang. 2026. Lab 8: Prompting an LLM. CSC 211H5: Slides, Project & Practice. University of Toronto Mississauga. Retrieved November 21, 2026 from https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab08/lab08_handout.html"]:
    S.append({"ref": ref})

h1("Generative AI use")
p("I used Claude (Anthropic) as an assistant throughout this project. It wrote first drafts of most of the code (the "
  "split, duplicate check, training, inference, LLM harness, timing, figure scripts and eval.py) and first drafts of the "
  "reports, the poster layout and this supplemental report, which I reviewed and revised. I chose the task, built and "
  "checked the labels, did the human labelling, ran every experiment and test run, decided which options to keep, "
  "spot-checked the duplicate pairs, and checked that every number comes from eval.py.")

h1("Appendix: submitted files and how to reproduce")
bl("**eval.py** reads human_eval.csv, symbolic_eval.csv, ml_eval.csv, llm_eval.csv and ground_truth.csv and prints every "
   "number in Tables 4 to 6 (`python eval.py`, about 10 s). ground_truth.csv also records whether each test photo has a "
   "copy in training.",
   "**symbolic.py, ml_inference.py, llm_inference.py** each predict the bin of test_sample.png in their "
   "`if __name__ == \"__main__\"` block (all three answer recycling; llm_inference.py needs Ollama with gemma4:e4b).",
   "**ml_train.py** (training, writes head_hidden64.keras and the training curve) and **llm_harness.py** (every prompt "
   "version v0 to v5, the models and settings, and how the prompt-log metrics were computed) need the dataset and split "
   "lists from the project repository, which are not submitted.")

json.dump(S, open(Path(__file__).resolve().parent / "supp_spec.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(S), "blocks")
