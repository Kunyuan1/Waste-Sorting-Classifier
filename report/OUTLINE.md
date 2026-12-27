# Progress report — outline

Due **Fri Oct 23** on MarkUs. `progress.pdf`, at most 3 pages of content
(references, GenAI statement and partner statement do not count), 11pt or
larger, 1-inch margins. Only the first 3 pages are graded.

This is a map, not the report: section by section, what the rubric asks, a
rough page budget, and where the evidence already lives. **The writing,
especially the interpretation, needs to be yours** — it may appear on Test #2.

---

## 1. Task, data, motivation — 10% · ~½ page

Rubric: a TA should be able to picture the input, the output, how hard the task
is, and whether the approaches make sense. Think of it as the data card.

Cover: input (one photo of one item) and output (one of three Peel bins);
dataset (Kaggle, 15,000 images, 30 item types, studio vs real-world, 256×256);
the labels come from mapping item types to bins with Peel / Circular Materials
rules; `tea_bags` excluded, leaving 14,500; why it matters (contamination; Peel's
rules differ from the rest of Ontario). **One example input and its expected
output.**

Evidence: README "Data"; FINDINGS F2, F3; decisions table; `data/mapping.csv`.

## 2. Evaluation setup — 20% · ~⅔ page

Rubric: a sound metric with a sound justification; the split described and free
of leakage; how the human subset was chosen, and whether it is representative.

Cover: macro-F1 and why (3.3:1 imbalance; always-recycling gets ~67-69% accuracy
but macro-F1 0.27); the 70/15/15 stratified split by item type × photo style,
fixed seed; rule developed on training photos only, test run once and frozen;
**how the 45 were chosen** (15 per bin, aerosol cans and glass bottles forced
in) and **whether that is representative** — it is not by label mix (33/33/33
vs 69/10/21), but the symbolic score is similar on both (0.474 vs 0.428). Be
honest about the label-audit photos that came from the test split.

Evidence: README "Evaluation"; F11; FINDINGS "things that went wrong" (test-set
exposure); `eval.py` "IS THE SUBSET REPRESENTATIVE?" section.

## 3. Methods — 10% · ~½ page

Rubric: reproducible, and design decisions justified. Both approaches get the
same input and produce the same output.

Human: who labelled, what they saw (anonymised photos, no folder names),
instructions, what they knew (had read Peel's rules — this matters, see F15).
Symbolic: the two rules and fallback, centre crop, why each choice (F4, F12,
F17), chosen on training data only, signed off by a TA.

Evidence: F4, F9, F10, F12; `submission/symbolic.py`.

## 4. Preliminary results — 20% · table + 2 lines

Rubric: every number must come from `eval.py`. Primary metric on the subset
(both approaches) and on the full test set (symbolic only), with n in each
column. Secondary metrics only on the subset.

Run `python eval.py` in `submission/` and copy numbers from its output only.

## 5. Initial comparison — 20% · ~¾ page

Rubric: the main result, **at least one failure pattern**, **an important
limitation**, and **at least one specific example**. Mind how many examples
each number rests on (45 vs 2,204).

Questions to answer in your own words:
- What is the main result, and how sure can you be with n = 45?
- What kind of mistake does each approach make? (F15, F16)
- Why do they barely fail on the same photos? (F19)
- What does the cardboard result say about how the rule was chosen? (F17)
- What can this evaluation *not* show? (F18)
- Which example will you analyse? The submitted sample `test_sample.png` is
  ex_007 — a soda can sculpted into a rose. Correct bin recycling, human said
  garbage, rule said recycling. Strong for this section; **not** representative,
  so do not use it as the section 1 example. Change the sample in
  `scripts/build_submission.py` if you prefer.

## 6. Responsible use — 10% · ~⅓ page

Rubric: three considerations, each explained **specifically for this project**,
not generically. Planned: sustainability, cost and capacity, explainability.
Ask of each: why does it matter for *sorting rubbish in Peel*? Explainability
already has a concrete hook in F4 — the background flaw was only visible because
the rule exposes what it measures.

## 7. Citations, GenAI statement — 10% · outside the page limit

One consistent format (APA, ACM or MLA). Only sources actually consulted, all
real. At minimum: the Kaggle dataset (Alistair King); Circular Materials Peel
page and 2026 guide; Peel waste sorter and organics/garbage pages; the course's
Chapter 3 OpenCV section. GenAI: 1–3 sentences on how it was used. No partner
statement needed.

Evidence: `SOURCES.md` §1–4, §8.
