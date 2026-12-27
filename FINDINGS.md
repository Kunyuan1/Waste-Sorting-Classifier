# Findings and decisions

Running record of everything worth saying out loud — what was found, why each
choice was made, and what went wrong along the way. This is the raw material
for the progress report, the poster, and the showcase presentation.

**How to use this file:** add to it the same day something happens. Findings
lose their detail fast, and a reconstructed explanation is never as convincing
as one written while the evidence was in front of you.

**Before the poster:** rewrite the findings in your own words. What is recorded
here is a record of the work; the argument on the poster has to be yours, and
you will be answering questions about it live.

---

## The one-sentence version

Sorting rubbish from a photograph has a ceiling that no approach can pass,
because the information that decides the answer is often not in the picture.
The interesting question is not which approach scores highest, but which ones
fail honestly.

---

## Findings

### F1. Some items cannot be classified from a photograph at all

**What:** For at least two categories the correct bin depends on information
that is not visible in the image.

- **Aerosol cans** — recyclable only if empty and free of a hazard symbol.
  Peel excludes toxic, corrosive and flammable aerosols, except cooking sprays
  and hair/skin products. Whether a can is empty is invisible; the symbol is
  usually too small to read.
- **Glass beverage bottles** — recyclable unless they held alcohol, in which
  case they are deposit-return. A wine bottle and a juice bottle can look
  identical.

**Why it matters:** this is a ceiling that the human, the rule-based approach,
the trained model and the LLM all hit *equally*. It reframes the project from
"which approach wins" to "what is the irreducible error, and which approaches
admit they cannot tell rather than guessing confidently."

**Evidence:** `data/mapping.csv` rows for `aerosol_cans` and
`glass_beverage_bottles`, with the Peel sorter verdicts recorded.

**To do:** measure how each approach behaves on these specific items. They were
deliberately forced into the 45-image evaluation sample so this gets measured
rather than missed.

---

### F2. A public dataset's labels are not automatically trustworthy

**What:** An audit of 20 images from the `tea_bags` folder found:

| Content | Count |
|---|---|
| Retail boxes of unopened tea (wrong object entirely) | 7 |
| A website advertisement graphic | 1 |
| Pyramid mesh bags — garbage under Peel's rules, not organics | 6 |
| Genuine flat paper tea bags | 5 |

About 75% was either the wrong object or the wrong bin, so no single
folder-level label was defensible. The category was excluded on TA advice.

**The control:** `styrofoam_food_containers` was audited the same way and came
back 19/20 correct, so it was kept. `tea_bags` was an outlier, not evidence
that the whole dataset is unreliable.

**Why it matters:** label noise sets a ceiling independent of any approach, in
the same way F1 does. It is also a concrete argument for looking at your data
rather than trusting a folder name.

**Evidence:** `SOURCES.md` §6b, `data/sources/` contact sheets.

---

### F3. Two official sources contradict each other

**What:** Peel's own garbage page lists coffee cups, aluminium foil and shrink
wrap as garbage. The Circular Materials list — which took over Peel's recycling
on 2026-01-01 — accepts all three as recycling.

**Resolution:** TA advice was to use the most recent source and report the
disagreement, so `paper_cups` is `recycling`.

**Why it matters:** "what is the correct answer" is not always a settled
question in a real deployment. A system can be perfectly accurate against one
official source and wrong against another.

**Evidence:** `SOURCES.md` §2, both URLs with access dates.

---

### F4. The measurement was describing backgrounds, not objects

**What:** The first feature script measured whole photographs. Sorting
categories by average hue put white plastic cutlery at the "green" end of the
scale — not because the cutlery is green, but because the photos behind it had
red, grey and brown backgrounds. Rainbow-coloured straws landed in the same
place for a different reason: many colours average to the middle of the scale.

**How it was caught:** by opening the actual photographs and checking whether
what the number claimed matched what was visible. It did not.

**First attempted fix, which failed:** cut the background away automatically
using Otsu thresholding — split the photo's pixels into a darker group and a
lighter group and keep the object side. Checking the results visually showed it
deletes white objects entirely. White eggshells, styrofoam cups and white
plastic cutlery sit in the same brightness group as a white background, so the
method cannot separate them and removes the item instead. It also fails on
cluttered real-world scenes, which have no single bright/dark split.

**Evidence:** `data/sources/cutout_check.png` — original beside cut-out for six
categories in both photo styles.

**Second fix, adopted:** crop to the middle 70% of each photo. These are mostly
product shots with the item centred, so this removes most of the background and
can never delete the object. One line, and it cannot fail catastrophically the
way the automatic method did.

**The failure is itself a result.** An automatic background-removal step that
works on dark items and silently destroys white ones is a concrete example of
how a hand-written image-processing rule breaks on cases its author did not
anticipate. The failure was only visible because the intermediate output could
be inspected.

**Why it matters:** a measurement that looks like it separates classes can be
an artefact of how the data was collected rather than a property of the items.
This was visible *because* a rule-based approach exposes exactly what it
measures. Worth thinking about whether the same flaw would have been visible in
the other three approaches — this connects directly to explainability, one of
the three chosen considerations.

---

### F5. Averages hide the spread

**What:** `food_waste` averages to a brown hue, but the images are a mix of
many colours that happen to average to brown. `eggshells` mixes white and brown
shells. In both cases the average describes no individual photograph.

**Why it matters:** a rule fires on one image at a time, not on a category
average. A feature can look discriminating in a summary table and be useless in
practice.

**Quantified, 2026-09-27.** Testing `mean_hue < 32` — a threshold placed in the
middle of the widest gap between category averages — against individual photos:

- The intended five categories do rank highest: cardboard_boxes 85%,
  coffee_grounds 75%, cardboard_packaging 70%, eggshells 65%, food_waste 65%.
- The rule fires on **447 of 1,160 photos**, catching 67% recycling, 18%
  organics, 15% garbage. The measured sample's own base rate is 69/10/21 (40
  photos per category, so not proportional to the training split), so the rule
  roughly **doubles the share of organics** — a real but modest effect.
- **No category is cleanly excluded.** Even the highest-hue category has photos
  below the threshold.
- `steel_food_cans` averages *above* the threshold yet 62% of its photos fall
  below it.

**Why:** the category averages span about four points in the region of the
threshold, while photos within a single category spread much wider than that.
The apparent gaps between averages were never separations.

**Why it matters:** this is the central difficulty of the rule-based approach on
this task, and it was invisible in the summary table. A rule that ranks the
right categories highest can still be no better than chance at concentrating a
stream. Any threshold taken from category averages has to be checked against
individual examples before it is trusted.

**Tool:** `scripts/check_threshold.py`, reading per-photo measurements from
`analysis/measurements_per_photo.csv`.

---

### F6. No single measurement separates the three bins

**What:** Sorting the 29 categories by each of nine measurements in turn, the
stream label changes 11–16 times reading down the list. Perfect grouping would
be 2; complete randomness about 28.

**What it implies:** the rule cannot be a single threshold on a single number.
Because the bins are defined by item *type*, a workable rule likely has to
recognise item types first and then look the bin up.

**Nuance:** a measurement can be useless for the overall split while still
being an excellent first test. The low end of the hue column holds all three
organics categories plus both cardboards — that is a usable rule even though
the column as a whole is mixed.

**Evidence:** `analysis/sorted_views.txt`.

---

### F7. "Many colours" to a person is not "many colours" to the measurement

**What:** `food_waste` looks obviously multicoloured — green peel, red skins, purple
cabbage — yet it measures a *low* hue spread, lower than cardboard's neighbours
and far below magazines.

**Why:** counting only pixels with real colour in them, 81% of food waste's
pixels fall in one narrow band (red, orange/brown, yellow). Green is 13% and
blue about 2%. Magazines, by contrast, spread across the whole wheel: 31%
orange, 25% blue, 17% pink. Printing uses colours that food does not.

| Category | red | orange/brown | yellow | green | blue | pink |
|---|---|---|---|---|---|---|
| food_waste | 14% | 58% | 10% | 13% | 2% | 3% |
| magazines | 20% | 31% | 5% | 2% | 25% | 17% |
| coffee_grounds | 49% | 45% | 0% | 3% | 1% | 2% |

**Why it matters:** perceived variety and measured variety are different things.
A human notices the exceptional colours; the measurement averages over the
common ones. Any rule written from intuition about what a photo "looks like"
risks this mismatch.

**Evidence:** hue-band counts over 20 training photos per category, near-grey
pixels excluded because hue is undefined where there is no colour.

---

### F8. `coffee_grounds` mixes beans with ground powder

**What:** the folder contains both whole roasted beans — glossy, bright,
textured — and ground powder, which is darker and flat. Noticed while checking
signatures against photographs.

**Why it matters:** may explain the category's high `brightness_spread`. Much
milder than the `tea_bags` problem (F2), since both are still coffee and both
belong in organics, so the label stays correct. Recorded rather than acted on.

---


### F9. Six categories carry a distinctive signature; five carry none

**What:** Taking the top four and bottom four categories from each of the eight
measurements gives 64 entries. Counting how often each category appears:

| Times at an end | Category | Signature |
|---|---|---|
| 6 | magazines (REC) | hue_spread HI, saturation HI, brightness LO, edges HI, circles HI, lines HI |
| 5 | food_waste (ORG) | hue_spread LO, saturation HI, edges HI, circles HI, lines HI |
| 5 | styrofoam_food_containers (REC) | saturation LO, brightness_spread LO, edges LO, circles LO, lines LO |
| 4 | cardboard_boxes (REC) | hue LO, hue_spread LO, edges LO, circles LO |
| 4 | coffee_grounds (ORG) | hue LO, saturation HI, brightness LO, brightness_spread HI |
| 4 | plastic_detergent_bottles (REC) | brightness HI, brightness_spread LO, edges LO, lines LO |

**Never at an end (5 of 29), all recycling:** `aluminum_food_cans`,
`office_paper`, `paper_cups`, `plastic_food_containers`, `plastic_soda_bottles`.
These sit mid-range on every measurement, so no threshold rule will catch them.
An honest limitation - and conveniently they all belong to the fallback class.

**Verified against photographs.** All six signatures describe what the images
actually show. `food_waste` appeared to contradict the photos and turned out not
to; see F7.

**Evidence:** `analysis/sorted_views.txt`, `data/sources/top6_signatures.png`.

---

### F10. Individual measurements shift the mix, but none is decisive

**What:** Each candidate rule tested against all 1,160 measured training photos.
The measured sample is 40 photos per category, so its base rate is 69%
recycling / 10% organics / 21% garbage - not the training split's proportions.

| Rule | Fires on | rec | org | gar | Effect |
|---|---|---|---|---|---|
| *(base rate)* | 1160 | 69% | 10% | 21% | - |
| `mean_hue < 32` | 447 | 67% | 18% | 15% | organics x1.8 |
| `mean_hue < 24` | 315 | 69% | 17% | 14% | organics x1.7 |
| `mean_saturation < 30` | 368 | 73% | 1% | 26% | organics x0.1 |
| `mean_saturation > 95` | 246 | 58% | 20% | 22% | organics x2.0 |
| `edge_density > 0.1` | 288 | 63% | 16% | 20% | organics x1.6 |
| `mean_brightness > 200` | 454 | 78% | 5% | 18% | recycling x1.13 |
| `hough_circles < 1` | 466 | 78% | 3% | 19% | recycling x1.13 |

**The most useful result is an exclusion, not an identification.**
`mean_saturation < 30` takes organics from 10% to 1%. It cannot say what
something is, but it says reliably what it is not - useful early in an ordered
rule set.

**Nothing concentrates recycling meaningfully.** The best rules reach 78%
against a 69% baseline. Recycling is the fallback, so it does not need a rule.

**Tightening a threshold does not purify the catch.** Moving the hue threshold
from 32 to 24 caught 132 fewer photos and left the mixture essentially unchanged.

**Tool:** `scripts/check_threshold.py`.

---

### F11. A result is meaningless without the right baseline

**What:** The threshold results were first compared against 70/18/12, the class
proportions of the full training split. Wrong comparison. The measurements
sample 40 photos per category regardless of category size, so the measured
sample is 69/10/21. Against the wrong baseline `mean_hue < 32` looked like it
did nothing; against the correct one it nearly doubles organics.

**Why it matters:** the same numbers supported opposite conclusions depending on
what they were compared against. `scripts/check_threshold.py` now prints the
base rate on every run so the comparison cannot be forgotten.

**Process note:** the error came from analysis assistance and was caught by
recomputing the baseline from the data rather than recalling it.

---


### F12. Two conditions beat one; a weak garbage rule is still worth having

**What:** Candidate rule sets scored on the 1,160 measured training photos
(macro-F1, the three bins weighted equally):

| Rule set | macro-F1 | rec | org | gar |
|---|---|---|---|---|
| Always recycling (the floor) | 0.27 | 0.82 | 0.00 | 0.00 |
| Organics: `saturation > 95` | 0.35 | 0.77 | 0.27 | 0.00 |
| Organics: `hue < 32` | 0.32 | 0.66 | 0.29 | 0.00 |
| Organics: `hue < 32 and saturation > 60` | 0.43 | 0.79 | 0.48 | 0.00 |
| **…plus garbage: `saturation < 30`** | **0.47** | 0.62 | 0.48 | 0.32 |

**Findings:**

- **Two conditions together beat either alone** for organics (F1 0.48 vs 0.27
  and 0.29). Adding "vivid" drops pale brownish recycling and garbage while
  keeping nearly all organics; it does **not** drop cardboard (see F17).
- **A weak garbage rule still raises macro-F1** (0.43 to 0.47), even though it
  drags recycling F1 down from 0.79 to 0.62 by calling styrofoam garbage.
  Rescuing a bin from zero outweighs weakening the majority bin, because
  macro-F1 weights the three equally.
- **Rule order made no difference.** The organics rule needs saturation above
  60 and the garbage rule below 30, so no photo can trigger both.
- **Saturation 60 and 70 scored the same** (0.474 vs 0.477). Differences in the
  third decimal on training data are not worth tuning for.

**Caveat:** these scores are optimistic, because the rules were chosen and
scored on the same photos. The sealed test set is the honest estimate.

**Reproduce with:** `python scripts/compare_rules.py`.

**Script attribution:** `compare_rules.py` carries its own AI-assistance header.

---

### F13. The "colourless means garbage" rule catches bare metal

**What:** In the train-mode spot check, a plain unlabelled silver aluminium soda
can (`aluminum_soda_cans/real_world/Image_42.png`) measured saturation **3.8** —
almost no colour — so the rule called it garbage. The correct bin is recycling.

**Why it matters:** the garbage rule is really a "grey or white" detector.
Unpainted metal is grey, so bare cans, foil trays and silver lids will all be
called garbage even though Peel recycles them. The rule reads the colour of a
surface, and colour does not reveal material. The same limitation runs the
other way: a printed aerosol can was called organics because its red, orange
and yellow labels averaged to a brownish hue (hue 30.1, two points under the
threshold).

**Also noticed:** this photo sits in the `real_world` folder but is a clean
product shot on a white background — another small instance of the dataset's
folder labels not matching their contents (compare F2).

**Used for:** Lab 3 worksheet Q6.

---

### F14. Results: the human scores 0.91, the rule 0.47

Scored 2026-10-11 with `scripts/score.py`. Full report: `analysis/results.txt`;
one row per hand-labelled photo: `analysis/mistakes_45.csv`.

**The 45 hand-labelled photos (15 per bin) — both approaches:**

| | accuracy | macro-F1 | recycling F1 | organics F1 | garbage F1 |
|---|---|---|---|---|---|
| Human | 0.911 (41/45) | **0.911** | 0.87 | 1.00 | 0.86 |
| Rule-based | 0.467 (21/45) | **0.474** | 0.43 | 0.52 | 0.47 |

**All 2,204 test photos (natural mix, 69/10/21) — rule only:** accuracy 0.487,
macro-F1 **0.428** (recycling 0.59, organics 0.40, garbage 0.29).

**Training estimate vs honest test score.** On the training sample, which has the
same 69/10/21 mix as the full test set, the rule scored 0.474; on the test set
0.428. The drop is the optimism F12 warned about: the rule was chosen on the
photos it was scored on. (The 45-photo set's 0.474 is a different, balanced mix,
so its matching the training figure is a coincidence, not a comparison.)

---

### F15. Every human mistake is about the rules, not about seeing

All four of the human's errors are items whose correct bin depends on Peel's
specific rules, not on recognising the object:

| Photo | Item | Correct | Human said |
|---|---|---|---|
| ex_016 | disposable plastic cutlery | garbage | recycling |
| ex_032 | plastic cup lids | garbage | recycling |
| ex_040 | plastic cup lids | garbage | recycling |
| ex_007 | aluminium can sculpted into a rose (`aluminum_soda_cans`) | recycling | garbage |

Organics were perfect (15/15). Every error is between recycling and garbage.
Both cup-lid errors fall on the one category whose label was *corrected* during
verification (recycling to garbage, after Peel's item-level sorter), and the
cutlery error falls on a category resolved by *inference* because no Peel rule
names it. The person labelling had read the rules and still followed intuition
— "plastic goes in recycling".

ex_007 is the exception that is about seeing: the photo shows a soda can folded
into a decorative rose with green leaves. It belongs to the soda-can category and
so to recycling, but it does not look like rubbish at all — another dataset item
whose folder label does not match a typical example of the category (compare F2).

**Why it matters:** the hard part of this task for a person is mostly knowing the
local rules, not identifying the item. All four errors were on studio photos (23/27
studio vs 18/18 real-world), so the clutter of real-world photos was not the
difficulty either.

---

### F16. The rule fails in three systematic ways

Where the rule sends each item type, across all 2,204 test photos (76 per type):

1. **"Colourless means garbage" catches colourless recycling** — the largest single
   error (534 recycling photos called garbage). Styrofoam cups 52/76 and
   containers 53/76, glass food jars 49/76, aluminium food cans 44/76, newspaper
   36/76, steel cans 34/76, glass bottles 30/76. White foam, clear glass, bare
   metal and grey newsprint all measure as colourless. F13 found this in one
   photo; the test set shows it is the rule's main failure.
2. **"Brown and vivid means food" catches cardboard** — cardboard boxes 50/76 and
   cardboard packaging 44/76 called organics. See F17.
3. **Garbage with colour, and food without it, fall through to the fallback.**
   Plastic straws 63/76, clothing 55/76 and shoes 50/76 were called recycling;
   so were eggshells 44/76, because white shells are not brown.

**And most of its "correct" recycling is the fallback.** The rule never tests
for recycling; anything neither brown-and-vivid nor colourless lands there by
default. Magazines score 86% because they are colourful and not brown — the
rule does not recognise them as paper.

**By photo style:** no difference (studio 47%, real-world 50%). The rule is
equally weak on both, so the robustness comparison planned for the
`default`/`real_world` split shows nothing for this approach.

---

### F17. "Brown and vivid" never shed the cardboard — the reason given was wrong

F12 explained the two-condition organics rule as shedding cardboard, which is
brown but dull. **That reason was wrong.** The figure behind it (cardboard
boxes average saturation 51) came from whole-image measurements, not the
centre crop the final rule uses. Measured on the crop, cardboard is vivid:

| Item type (cropped, training) | hue | saturation |
|---|---|---|
| cardboard_boxes | 22.6 | 80.2 |
| cardboard_packaging | 26.7 | 63.7 |
| coffee_grounds | 25.9 | 95.8 |
| eggshells | 28.4 | 80.4 |
| food_waste | 29.8 | 105.4 |

26 of 40 training cardboard-box photos pass "brown and vivid". What adding
"vivid" actually removed, among the 447 training photos with `hue < 32`:

| Group | photos | recycling | garbage | organics |
|---|---|---|---|---|
| Caught by brown alone | 447 | 300 | 65 | 82 |
| Removed by adding `saturation > 60` | 257 | 202 | 48 | 7 |
| Still caught by brown and vivid | 190 | 98 | 17 | 75 |

The removed photos were pale items whose hue happens to read as brown:
steel cans 20, foam containers 17, newspaper 15, glass jars 14, cup lids 14,
plastic food containers 14, foam cups 14, glass bottles 13. So the F1 gain
(0.29 to 0.48) is real, but it came from dropping **pale brownish items while
keeping 75 of 82 organics**, not from dropping cardboard. The test result
(50 of 76 cardboard boxes called organics) is what the cropped training
measurements predict, not a surprise.

**Why it matters:** the averages-trap lesson from F5, plus a mix-up between
two measurement methods (whole image vs crop). The report's section 3 had
repeated the wrong reason; corrected 2026-10-19. Reproduce from
`analysis/features_object_only.csv` (crop averages).

---

### F18. The "impossible from a photo" items did not show up as errors

F1 argued aerosol cans and glass bottles cannot be classified from a photograph.
All five in the 45-photo set (3 aerosol, 2 glass) are labelled **recycling**,
and the human got all five right. The rule got the glass right and all three
aerosols wrong — but by calling them garbage (colourless metal, F16), not
because of anything to do with hazard symbols or alcohol.

**Why:** the labels resolve the ambiguity in advance. The mapping assigns each
category the common case — an empty, non-hazardous can; a non-alcoholic bottle —
and a person guessing also defaults to the common case. So the ceiling F1
describes is real in the world but invisible in these scores: it is a
limitation of the labels, not something this evaluation can measure.

---

### F19. The human and the rule fail on almost entirely different photos

Of the 45: both right 18, only human right 23, only rule right 3, **both wrong 1**
(ex_040, plastic cup lids). The rule caught three of the human's four mistakes,
because it judges colour and has no intuitions about plastic. The two
approaches' errors barely overlap: the human fails on rules, the rule fails on
appearance.

---

### F20. Deep learning: a bigger hidden layer helped once, then stopped helping

**What:** frozen MobileNetV2 (ImageNet weights) plus newly trained layers, 20
epochs each, scored on the 2,146 validation photos (Lab 5, 2026-10-20). The
setting tuned was the size of one extra hidden layer before the output:

| Hidden units | Trainable weights | Val macro-F1 | Val accuracy | F1 rec / org / garb | Final training accuracy |
|---|---|---|---|---|---|
| 0 | 3,843 | 0.927 | 0.939 | 0.96 / 0.97 / 0.86 | 0.973 |
| **64 (chosen)** | 82,179 | **0.946** | 0.956 | 0.97 / 0.96 / 0.91 | 0.997 |
| 256 | 328,707 | 0.948 | 0.959 | 0.97 / 0.96 / 0.91 | 0.994 |

**Findings:**

- **0 to 64 helped clearly** (+0.019), mostly in garbage, the weakest bin
  (0.86 to 0.91). **64 to 256 did not** (+0.002), inside the 0.01 margin set in
  advance, so the simpler 64-unit model was chosen.
- **Every setting overfits.** Training accuracy kept climbing (0.97 to 0.997)
  while validation levelled off at about 0.94 to 0.96 within the first few
  epochs, and validation loss rose again after about epoch 5 to 10. With 64 and
  256 units, validation accuracy also swung by about ±0.01 between epochs, so
  the epoch-20 value is partly luck.
- Even the smallest model is far above the symbolic approach (0.428 on the full
  test set), on validation photos it had never trained on.

**Test set:** run once on 2026-11-17 with the 64-unit model;
`eval/deep_learning.csv` (45) and `eval/deep_learning_full_test.csv` (2,204).
Not yet scored at the time of writing.

**Reproduce with:** `approaches/deep_learning/extract_features.py`, then
`train.py` with `HIDDEN_UNITS` set to 0, 64 and 256.

---

### F21. LLM: the model knows the items but not Peel's rules

**What:** `gemma4:e4b` via Ollama, given the photo and a prompt, answering in a
fixed JSON format (one of the three bins), temperature 0, thinking off (Lab 8,
2026-11-17). Prompts were developed on 60 training photos (20 per bin, seeded),
then the best few compared on 150 validation photos (50 per bin).

| Version | Change | Train macro-F1 (60) | Val macro-F1 (150) | s per photo |
|---|---|---|---|---|
| v0 | baseline: the three bins, nothing else | 0.472 | 0.557 | 5.4 |
| v1 | control: bins listed in a different order | 0.469 | — | 5.0 |
| v0_noimage | v0 with no photo attached | 0.167 | — | 1.5 |
| v2 | v0 plus a summary of Peel's sorting rules | 0.540 | 0.627 | 7.0 |
| **v3 (chosen)** | v2 without "anything not accepted… goes to garbage" | 0.552 | **0.678** | 6.8 |

No version produced an invalid answer.

**Findings:**

- **A harmless change moved 9 of 60 photos.** The control (v1) changed macro-F1
  by only 0.003, but 5 photos were fixed and 4 broken. The noise floor is
  bigger than the headline score suggests, so a change was treated as real only
  if macro-F1 moved by more than about 0.05 and fixes clearly outnumbered breaks.
- **The model uses the photo.** Without it, it answered "garbage" for all 60
  (0.167, the always-one-bin level): no sign of "mirage reasoning".
- **Most v0 mistakes were rule mistakes, like the human's.** 22 of 32: coffee
  grounds and eggshells called garbage, and cup lids, cutlery and straws called
  recycling. Adding Peel's rules (v2) fixed most of the plastics.
- **Some rules were ignored even when stated.** Paper cups, foam and cardboard
  were still called garbage, which is what many other cities do. General
  knowledge seems to override the rules given in the prompt.
- **Coffee grounds stayed wrong (7 of 8) even when named in the prompt.** The
  photos show fresh coffee in scoops and pots, not used grounds: the label
  noise from F8 again, a data problem rather than a prompt problem.
- **Training and validation disagreed.** On 60 photos, v3 looked no better than
  v2 (+0.012; 4 fixes, 4 breaks). On 150, v3 was clearly best (+0.051 over v2;
  15 fixes, 8 breaks; +0.121 over v0, 28 fixes, 9 breaks). A 60-photo
  comparison was too small to separate them.
- **Thinking mode costs about 19× the time.** With gemma4's default "thinking"
  on, one photo took about 90 s instead of about 5 s, with the same answer in
  the one photo tested. Relevant to cost and sustainability.

**Caveat:** the rules in v2 and v3 name many of the dataset's item types, so
from v2 on the task is "apply rules you are given", not "know Peel's rules".
The human baseline had also studied the rules, so the comparison stays fair,
but this is stated as a limitation.

**Test set:** v3 run once on 2026-11-17 (4.8 s per photo, 0 invalid);
`eval/llm.csv` (45) and `eval/llm_full_test.csv` (2,204). Not yet scored at
the time of writing.

**Reproduce with:** `python approaches/llm/harness.py` (training subset) and
`python approaches/llm/harness.py val v0 v2 v3`. Every response is saved in
`approaches/llm/runs/`.

---

### F22. Almost half the test photos are also in the training set

**The issue, in one sentence:** the Kaggle dataset contains many copies of
the same picture under different file names, and because the split was made
file by file, at least 1,048 of the 2,204 test photos (48%) have an identical
twin in the training set.

**Why it matters:** a model that trained on a picture can get the test copy
right by remembering it, without judging the material. Like an exam where half
the questions were copied word for word from the practice sheet: a high score
no longer proves understanding. Of the four approaches, **only deep learning
studied the training photos**, so only its score can be inflated. The human,
the rule (thresholds set on training measurements, but it learns nothing per
photo) and the LLM never saw them, so a twin in training cannot help them.

**How it was found:** TA feedback on the progress report (comment 2, read
2026-11-21) noted that different files can still be the same photo. The
split guaranteed only that no *file* is in two sets (see the "Split stored as
lists" decision below); nothing had checked for the same *picture*.

**How it was checked:**

1. **Shrink every photo** to a tiny 16 × 16 colour thumbnail (768 numbers,
   each 0 to 255). Copies of one picture give almost the same numbers, even
   after resizing or re-saving; different pictures do not.
2. **Compare** each test (and validation) thumbnail with all 10,150 training
   thumbnails and keep the closest, measured as the average gap between the
   matching numbers (0 = identical).
3. **Look at the pairs by eye** to set the cut-off. Below a gap of about 2,
   every pair checked was the same picture. Between 2 and 6 the pairs are a
   mix: some edited copies (new watermark, recoloured) and some different
   photos of similar items on white backgrounds. **2.0 was chosen**, so the
   counts below are a **minimum**.
4. **Confirm with file hashes.** A file hash fingerprints a file's exact
   bytes. 749 of the 1,048 pairs have identical hashes: the same file, byte
   for byte, with no judgment needed. The other 299 are the same picture
   saved again (different bytes, same image).
5. **Spot-checked by the author** (2026-11-21): opened
   `aerosol_cans/real_world/Image_1.png` (test) and
   `aerosol_cans/default/Image_35.png` (train), and
   `clothing/real_world/Image_156.png` (test) and
   `clothing/real_world/Image_31.png` (train). Both pairs are the same image.
   To repeat on any pair:
   `Get-FileHash <test file>, <train file> | Format-Table Hash, Path`.

A first version used an 8 × 8 black-and-white fingerprint (each square only
lighter or darker than average). It flagged 1,822 test photos, many of them
unrelated pale objects on white backgrounds. Too crude; replaced by step 1.

**What it found:**

| | Test (2,204) | Validation (2,146) |
|---|---|---|
| Same picture in training (gap under 2) | **1,048 (48%)** | **1,045 (49%)** |
| of which byte-identical files | 749 | — |
| of which the same item type | 956 | 945 |
| Human-evaluation subset (45) | 23 of 45 | — |

- **The dataset itself has the duplicates;** the split did not create them
  (it copies nothing). Stock-photo watermarks (Shutterstock, Alamy,
  Dreamstime) on many pairs suggest the photos were gathered by web image
  search, which returns the same picture for related searches.
- **Spread across everything:** studio 527, real-world 521; every item type
  has some (from 7 for shoes up to 50 of 76 for cardboard packaging and foam
  containers).
- **The studio / real-world folders are mixed up too.** For 723 of the 1,048,
  the twin is in the *other* folder: the same picture is filed as a studio
  shot in one place and a real-world photo in the other. So the `default` vs
  `real_world` split, planned as the robustness test, does not cleanly
  separate the two kinds of photo.
- **Some copies sit under two item types.** 92 test copies are filed under a
  different item type, mostly look-alikes in the same bin (aluminium vs steel
  food cans 37, cardboard boxes vs packaging 31). In 5, the same photo is
  `paper_cups` (recycling) in one place and `plastic_cup_lids` (garbage) in
  the other: the dataset contradicts itself. Label noise again (F2, F8).
- **Validation has the same problem,** so the choice of 64 hidden units (F20)
  was made on partly leaked photos. A bigger hidden layer can memorise more,
  so part of the gain from 0 to 64 units may be memorisation. **Checked
  2026-11-21, and the choice holds.** Splitting the validation photos the
  same way (1,101 with no copy, 1,045 with one), and scoring the three saved
  models again:

  | Hidden units | Train macro-F1 | Val macro-F1, all (2,146) | Val, no copy (1,101) | Val, copy (1,045) |
  |---|---|---|---|---|
  | 0 | 0.970 | 0.927 | 0.890 | 0.968 |
  | **64** | 0.997 | 0.946 | **0.907** | 0.989 |
  | 256 | 0.995 | 0.948 | 0.913 | 0.986 |

  On the photos with no copy, 0 to 64 still helps (+0.017) and 64 to 256
  stays inside the 0.01 margin (+0.006), so the same model would have been
  chosen. Validation only; the test set played no part.

**Not caught:** mirrored copies, heavily cropped copies, and the same object
photographed again. 48% is the minimum.

**Plan (for the bonus report and the poster):**

1. **Split the test set into two piles** using the check's output: "seen
   before" (about 1,048 photos with a twin in training) and "never seen"
   (about 1,156 without).
2. **Score every approach on both piles** in the bonus `eval.py`, from the
   predictions already saved on 2026-11-17. Nothing is retrained or rerun, so
   the one-test-run rule still holds.
3. **Read the result against the fair yardstick.** The rule and the LLM
   cannot benefit from twins, so if they score about the same on both piles,
   the piles are equally hard. Then any extra deep learning score on "seen
   before" is memorisation, and its size is measured, not guessed.
4. **Report deep learning's "never seen" score as its honest headline,**
   with the full-test-set score next to it and this explanation.
5. **Keep the 45-photo table as it is,** with a note: only 22 of the 45 are
   "never seen", too few for a separate four-way comparison.
6. **State as limitations:** the studio / real-world comparison is blurred by
   shared copies. (The 64-unit choice was also made on leaked validation
   photos, but it holds on the clean ones; see the table above.)
7. **Not done, and why:** removing duplicates and re-splitting, then
   retraining, is the textbook fix, but it would mean redoing the deep
   learning model and the LLM test run and breaking the one-test-run rule,
   and it does not fit before the bonus deadline (2026-11-24). Reported as
   "next time: remove duplicates before splitting".

**Reproduce with:** `python scripts/check_duplicates.py` (about 90 s). Writes
`analysis/duplicates_test_vs_train.csv` and `_val_vs_train.csv` (every photo,
its closest training photo and the gap) and a sheet of the pairs around the
cut-off (`.png`, same names).

### F23. Test results: deep learning leads, but scores about 0.1 higher on photos it has a copy of

**What:** all four approaches scored on the test set for the bonus report
(2026-11-21), from the predictions saved on 2026-09-29 (rule) and 2026-11-17
(deep learning, LLM). Nothing was re-run. Every number comes from
`bonus_submission/eval.py`; full output in `analysis/bonus_eval_output.txt`.

Macro-F1 (accuracy in brackets):

| | Subset (45) | Full test (2,204) | No copy in training (1,156) | Copy in training (1,048) |
|---|---|---|---|---|
| Human baseline | 0.911 (0.911) | n/a | n/a | n/a |
| Symbolic (rule) | 0.474 (0.467) | 0.428 (0.487) | 0.414 (0.469) | 0.445 (0.507) |
| Deep learning | 0.956 (0.956) | 0.939 (0.953) | **0.889 (0.913)** | 0.995 (0.996) |
| LLM (prompt v3) | 0.638 (0.622) | 0.612 (0.583) | 0.615 (0.590) | 0.593 (0.574) |
| Always "recycling" | — | 0.272 (0.690) | — | — |

**Findings:**

- **The copies helped deep learning, and only deep learning.** On test photos
  with a copy in training it scores 0.995, almost perfect; on photos without
  one, 0.889. The rule (+0.031) and the LLM (−0.022) score about the same on
  both groups, so the groups are about equally hard and the deep learning gap
  of +0.106 is remembering, as planned in F22. **0.889 is its honest score.**
- **Even its honest score is far ahead of the LLM (0.615) and the rule
  (0.414).** On the full test set it got 888 photos right that the LLM got
  wrong, and the LLM 72 that it got wrong.
- **Deep learning vs the human cannot be separated on the 45.** 0.956 vs
  0.911, but the gap rests on 4 photos only it got right against 2 only the
  human got right, and 23 of the 45 have a copy in training. Report it as an
  observed difference, not a win (TA comment 3).
- **The LLM's weak bin is garbage** (full test F1 0.41: precision 0.30,
  recall 0.66). It sends a lot of recycling to garbage, as on validation
  (F21: paper cups, foam, cardboard).
- **The LLM held up on new photos:** 0.678 on 150 validation photos, 0.612
  on the full test set. Prompt choice on 150 photos did not overfit badly.
- **Deep learning's validation score (0.946) sits between its two test
  groups**, as expected now that validation is also about half copies (F22).
- **Studio vs real-world barely matters for any approach** (deep learning
  97% / 94% accuracy, LLM 58% / 59%, rule 47% / 50%). But the two folders
  share many copies (F22), so this comparison is blurred.

---

### F24. Asking the LLM for a reason first was the biggest prompt gain, but came after the test run

**What:** two more prompt changes, written 2026-11-26 to complete the prompt
log (the final submission needs at least three prompt changes; v2 and v3 were
the only true ones). Each is one change from v3, with the change and
hypothesis written in `harness.py` before running. Scored on the same 60
training and 150 validation photos as v0 to v3. **The test set was not used:
v3 had already been run on it (2026-11-17) and stays the tested version
(decision below).**

| Version | Change from v3 | Train (60) | Val (150) | vs v3 on val | s per photo (val) |
|---|---|---|---|---|---|
| v3 (tested) | — | 0.552 | 0.678 | — | 2.9 |
| **v4** | write a short reason (name the item and its material) before the answer; `reason` field before `answer` in the schema | **0.818** | **0.841** | +0.163; 34 fixes, 9 breaks | 8.8 |
| v5 | add "Peel's rules differ from many other places…" for paper cups, foam and cardboard | 0.564 | 0.668 | −0.010; 21 fixes, 20 breaks | 7.3 |

No invalid answers in either.

**Findings:**

- **v4's hypothesis held, and more strongly than expected.** Naming the item
  and material first improved every bin on validation (F1 recycling 0.58 to
  0.79, organics 0.83 to 0.93, garbage 0.62 to 0.81), fixing paper cups,
  foam, cans, coffee grounds, eggshells, straws and cutlery. Far above the
  ~0.05 noise floor (F21), on both training and validation photos.
- **It costs about 3× the time** (8.8 s vs 2.9 s per photo), because the model
  writes a sentence before its answer: the cost and sustainability trade-off
  in one number.
- **v5's hypothesis did not hold.** Telling the model that Peel differs from
  other places fixed recyclables (paper cups, cardboard, foam) but broke as
  many garbage items (trash bags, cutlery, clothing): it moved mistakes
  between bins rather than removing them.
- **The reasons make the LLM's mistakes readable.** Some wrong answers come
  with a wrong description of the photo, e.g. an office-paper photo described
  as "a plastic straw" and a plastic food container as "a tomato", so the
  error is in recognising the item, not in applying the rule. Evidence for
  the explainability discussion: the reason shows *why*, though a stated
  reason is not guaranteed to be how the model actually decided (Lab 9).

**Decision (2026-11-26):** keep v3 as the LLM's test result. The test set is
run once (Lab 8); v4 is reported as a validation-only improvement found after
the test run, not test-evaluated. Consequence for the poster: the LLM's test
score (0.612) understates what the approach can do with a reasoning step.

**Reproduce with:** `python approaches/llm/harness.py` (training) and
`python approaches/llm/harness.py val v3 v4 v5` (validation); responses in
`approaches/llm/runs/v4_*.jsonl` and `v5_*.jsonl`.

---

### F25. Measured cost: the rule is 4,000× faster than a person, the LLM slowest of the machines

**What:** time to sort one photo, measured on the author's laptop (AMD CPU,
16 threads, Windows 11, **no GPU**) for every approach as actually used
(`scripts/time_approaches.py`, 100 seeded validation photos, 2026-11-26;
output in `analysis/timing.txt`). Answers TA comment 4: resource claims come
from the implementations, not from general statements.

| Approach | Seconds per photo | Photos per minute | One-off cost |
|---|---|---|---|
| Human baseline | about 20 (self-timed, Lab 2) | about 3 | studying Peel's rules |
| Symbolic (rule) | 0.005 | about 11,600 | none |
| Deep learning | 0.17 (one photo at a time) | about 350 | 1.2 s to load; about 12 min of feature extraction plus seconds of training (F20) |
| LLM, prompt v3 | 2.9 to 4.8 (validation and test runs) | about 12 to 21 | none (model download, 6.6 GB) |
| LLM, prompt v4 | about 9 | about 7 | none |

**Findings:**

- **Everything ran on a laptop CPU.** Deep learning did not need a GPU,
  because only the small new layers were trained on saved MobileNetV2 outputs,
  and the LLM ran locally through Ollama, with no fees and no photo leaving
  the machine. This corrects the progress report's general claims ("DL needs
  a GPU", "LLM is paid and remote"; TA comment 4).
- **The LLM is about 17 to 28× slower than deep learning per photo** (2.9 to
  4.8 s vs 0.17 s) and about 600 to 1,000× slower than the rule; the reasoning
  step (v4) doubles to triples that again. Thinking mode would multiply it by
  about 19 (F21). (Corrected 2026-11-28: first written as "30 to 50×".)
- **The two LLM timings differ** (2.9 s on validation, 4.8 s on the test run)
  on the same machine and settings, so its speed also depends on what else the
  laptop is doing. Reported as a range.

---

### F26. How sure are the comparisons? Clear on the full test set, not on the 45

**What:** 95% bootstrap intervals (1,000 seeded redraws of the same photos,
all approaches scored on the same redraw) added to `final_submission/eval.py`
(2026-11-26); output in `analysis/final_eval_output.txt`. Everything printed
before this new section is identical to the bonus report's output.

| Comparison (macro-F1) | Observed difference | 95% interval | Ahead in |
|---|---|---|---|
| Deep learning − human (45) | +0.045 | −0.063 to +0.154 | 80% of redraws |
| Human − LLM (45) | +0.273 | +0.099 to +0.431 | 100% |
| LLM − rule (45) | +0.164 | −0.021 to +0.359 | 96% |
| Deep learning − LLM (full test, 2,204) | +0.327 | +0.303 to +0.352 | 100% |
| LLM − rule (full test) | +0.184 | +0.151 to +0.213 | 100% |
| Deep learning − LLM (no copy, 1,156) | +0.274 | +0.234 to +0.315 | 100% |

Single-approach intervals on the 45 are wide (human 0.81 to 0.98, deep
learning 0.88 to 1.00, LLM 0.49 to 0.76, rule 0.30 to 0.62); on the full test
set they are about ±0.02.

**Findings:**

- **Deep learning vs the human is not settled.** The interval for the
  difference includes 0, so the 45 photos cannot say which is better: an
  observed difference, not a win (TA comment 3, now with a number).
- **The human clearly beats the LLM** even on 45 photos; LLM vs rule on the 45
  is suggestive but its interval just touches 0.
- **On the full test set every ordering is clear:** deep learning > LLM > rule,
  including on the photos with no copy in training, where deep learning
  cannot be helped by memory.

---

## Decisions, and why

| Decision | Reasoning | Confirmed by |
|---|---|---|
| Three bins, not five | Peel actually has five destinations (recycling, organics, garbage, CRC drop-off, special collection). Clothing, shoes and full aerosols fall outside all three curbside bins. Collapsed to garbage and stated as a limitation rather than hidden | TA, 2026-09-22 |
| Macro-F1 as the primary metric | Streams are imbalanced about 3.3:1. Predicting "recycling" for everything would score roughly 67% accuracy while being useless. Macro-F1 weights the three classes equally | — |
| Evaluation sample balanced 15/15/15 | The natural ratio would give only about five organics examples in 45 — too few to measure. A balanced sample matches macro-F1, which is class-balanced anyway | TA, 2026-09-22 |
| Ground truth and human baseline kept separate | If the same person defines the answers and takes the test, the score is 100% by construction. Ground truth = the published rules applied carefully; human baseline = naive volunteers working fast. **Later changed:** Lab 2 had the author label the 45 photos, from memory and without the rules open (about 20 s each), so the baseline is an informed one; the single labeller is stated as a limitation in the progress report | 2026-09-18 |
| Two categories resolved by inference | Plastic cutlery and plastic bin liners appear on no Peel list. Assigned to garbage from close analogues ("plastic straw", "plastic lollipop or coffee stir stick", "bio-degradable bags") and marked `inferred` | TA, 2026-09-22 |
| `tea_bags` excluded | See F2 | TA, 2026-09-22 |
| Rule-based approach: brown-and-vivid is organics, colourless is garbage, otherwise recycling | Best of the candidate rule sets compared on training data (F12); two rules, and the order does not matter because they cannot both fire | TA, 2026-09-29 |
| Deep learning: frozen MobileNetV2 + one 64-unit hidden layer | Transfer learning as in Lab 4, so only the new layers are trained. 64 units chosen over 0 and 256 on validation macro-F1 (F20); 256 was within the 0.01 margin, so the simpler model won. The frozen network's outputs are computed once and saved, so training takes seconds on a laptop CPU | TA, 2026-10-20 |
| LLM: `gemma4:e4b`, photo attached, JSON answer, temperature 0, thinking off | The course's recommended model; the photo is attached rather than named, because file paths contain the item type. Thinking off because it was about 19× slower (F21) | TA, 2026-11-17 (Q1–Q3) |
| LLM prompt v3 chosen for the test run | Best on 150 validation photos (0.678; 28 fixes and 9 breaks against v0), and shorter than v2 (F21) | — |
| LLM test result stays prompt v3, although v4 is better on validation | The test set is run once (Lab 8). v4 (reason before answer, 0.841 on validation vs 0.678) was written after the v3 test run, so it is reported as a validation-only finding, not test-evaluated (F24) | Author, 2026-11-26 |
| Duplicate leak handled by scoring two piles, not by re-splitting | About half the test photos have a twin in training (F22). Every approach is scored separately on "seen before" and "never seen" test photos, from the predictions already saved; deep learning's "never seen" score is its headline. Re-splitting and retraining would break the one-test-run rule and does not fit before the bonus deadline; reported as "next time" | — |
| No own-photo evaluation set | Collecting 60–100 local photos was dropped for time. The dataset's own `default` (studio) vs `real_world` (cluttered) split serves as the robustness test instead. Stated limitation: all evaluation uses someone else's photographs, so results may not transfer to a phone camera at home | TA, by 2026-10-07 |
| Split stored as lists, not folders | **Departs from the Lab 3 handout's suggested layout**, which copies photos into separate `train/` and `test/` folders. Instead the photos stay in their Kaggle folders and three CSV files (`data/splits/train.csv`, `val.csv`, `test.csv`) record which photo belongs where. Separation is just as strict — no photo appears in two lists, and code only opens photos named in the list it is given. Copying would duplicate ~900 MB, and the split has already been rebuilt twice (once when `tea_bags` was dropped), which took seconds rather than moving thousands of files. Analogy: a library tracks loans in a list rather than moving books between rooms. **Later found:** this keeps each *file* in one set, but the dataset holds many copies of the same picture under different names, so about half the test photos have a twin in training (F22) | — |
| Code kept deliberately simple | Course policy makes the student accountable for every line, and tests may ask for line-by-line annotation. Simplicity was chosen over performance | — |

---

## Things that went wrong, and were caught

Worth telling — process honesty reads well, and each of these is a real lesson.

- **Wrong label authority at first.** The initial assumption was that the City
  of Mississauga sets the rules. It is the Region of Peel, and recycling moved
  to Circular Materials in January 2026. Catching this late would have
  invalidated every label.
- **Peel's rules are unusual.** Flexible plastic film and foam packaging are
  both accepted here; most Ontario programs reject them. Using general
  knowledge instead of the local source would have produced wrong labels.
- **A mis-read source.** The Community Recycling Centre index appeared to say
  aerosol cans were CRC-only. The item's own page says recyclable. Corrected.
- **`plastic_cup_lids` was initially wrong**, mapped to recycling on the basis
  that Circular Materials accepts "plastic tubs and lids". Peel's sorter names
  coffee cup lids as garbage specifically, and the images confirmed these are
  disposable drink lids.
- **Backgrounds were being measured.** See F4.
- **The wrong baseline was used to judge the threshold results.** Comparing
  against the training split's class proportions rather than the measured
  sample's made a working rule look useless. See F11.
- **About seven test photos were viewed during early label audits.** The
  contact sheets used to check category contents (2026-09-20 to 09-22) sampled
  photos straight from the dataset folders rather than from the training list,
  and some of those photos are in the test split: `plastic_cup_lids/default/
  Image_100`, `plastic_trash_bags/default/Image_1` and `Image_10`, and
  `styrofoam_food_containers/real_world/Image_10`, `103`, `104`, `107`. Those
  audits decided labels and the `tea_bags` exclusion, before any rule existed;
  the rule's thresholds were set from training measurements only. Every later
  sheet draws from `data/splits/train.csv`. Declared in Lab 3 worksheet Q7(b).
- **The 45 human-baseline photos come from the test set**, and were viewed when
  hand-labelling them in Lab 2 — as that lab required. They were not used to
  build the rule.
- **A wrong reason for the organics rule.** F12 and the report draft said
  "vivid" was added to exclude cardboard. Cropped measurements show cardboard
  is vivid too; the condition actually excluded pale steel, foam and glass.
  Caught while drafting report section 5. See F17.
- **Duplicates were not checked before splitting.** The split kept each file
  in one set but never checked whether two files were the same picture. The
  dataset turned out to hold many such copies, so about half the test photos
  have a twin in training. Caught after the test runs, prompted by TA feedback
  on the progress report. See F22.
- **A script would have destroyed the hand labelling.** `sample_baseline.py`
  overwrote `eval/human.csv` unconditionally; re-running it at any point would
  have wiped 45 completed labels. A guard now refuses.

---

## Numbers worth quoting

| | |
|---|---|
| Images in use | 14,500 of 15,000 (one category excluded) |
| Categories | 29 usable: 20 recycling, 6 garbage, 3 organics |
| Split | 10,150 train / 2,146 validation / 2,204 test |
| Class imbalance | about 3.3 : 1 |
| Always guessing "recycling", full test set | accuracy 0.690, macro-F1 0.272 |
| Human baseline (45) | macro-F1 0.911 |
| Symbolic approach | macro-F1 0.474 (45), 0.428 (full test set) |
| Deep learning, validation | macro-F1 0.946 (64 hidden units) |
| LLM (prompt v3), validation | macro-F1 0.678 (150 photos) |
| Test photos with a copy in training | at least 1,048 of 2,204 (48%); 23 of the 45 (F22) |
| Deep learning, test | macro-F1 0.939 (full), **0.889 on photos with no copy in training** (F23) |
| LLM (prompt v3), test | macro-F1 0.612 (full), 0.638 (45) (F23) |
| LLM (prompt v4), validation only | macro-F1 0.841 (150 photos), about 9 s per photo (F24) |
| Seconds per photo, laptop CPU | human about 20, rule 0.005, deep learning 0.17, LLM 2.9 to 4.8 (v3), about 9 (v4) (F25) |
| Label confidence | 22 `clear`, 5 `judgment`, 2 `inferred` |
| Rows confirmed against Peel's item-level sorter | 16 |
| Human baseline sample | 45 images, 15 per bin |

---

## Open questions

- How does each approach behave on the items from F1 — does it guess or admit
  uncertainty?
- How much does performance drop from studio photos to real-world photos?
- Do the five never-distinctive categories (F9) all end up on the fallback, and
  what does that cost?
- Do volunteers agree with the author's labels? (Inter-annotator agreement,
  not yet measured.)

---

## For the showcase

A poster reader has about 30 seconds, and the live presentation is 1–2 minutes.
The strongest version of this project is probably not "here are four accuracy
numbers" but "here is why the ceiling exists and which approaches respect it."

Things to be ready to answer:

- Why three bins when Peel has five?
- Why macro-F1 rather than accuracy?
- Why was a whole category thrown away?
- What does any line of this code do?
