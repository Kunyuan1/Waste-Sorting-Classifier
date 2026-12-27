# Showcase Q&A practice (not submitted)

After the 2:30 talk, the facilitator asks **one question per presenter**, answered
alone in up to **1 minute**, graded individually (2 points). The first six are the
sample questions from the project page; the rest are likely for this project.
Short answers, in my own numbers — say them in your own words.

Drafted with Claude (Anthropic), 2026-12-02, from FINDINGS F12–F26.

---

**1. Why did you choose macro-F1? What would change with a different metric?**
The bins are very unequal: 69% of test photos are recycling. Accuracy rewards ignoring
the small bins — always answering "recycling" gets 69% accuracy but only 0.27
macro-F1. Macro-F1 averages the three bins' F1 equally, so organics (10%) counts as
much as recycling. With accuracy, the rule would look better than it is (0.49
accuracy vs 0.43 macro-F1) and the ranking of approaches stays the same, but the
gaps would hide how badly an approach does on the small bins.

**2. Can you define macro-F1, since the course didn't use it?**
For each bin, F1 combines precision (of the photos I called organics, how many were)
and recall (of the real organics, how many I found). Macro-F1 is the plain average
of the three bins' F1 scores.

**3. What is the most common error of each approach, and why?**
- *Rule:* sends colourless recycling to garbage (52 of 76 foam cups) — it measures
  colour, not material.
- *LLM:* sends recyclables to garbage (67 of 76 foam cups, 65 of 76 paper cups) —
  it recognises them but follows habits from places where they are garbage, even
  with Peel's rules in the prompt.
- *Deep learning:* rare; recycling vs garbage confusions like office paper or a
  magazine called garbage.
- *Human (me):* rule mistakes — plastic cup lids and cutlery put in recycling.

**4. How confident are you that deep learning beats the others, given your sample sizes?**
Against the LLM and the rule: very — on 1,156 test photos with no copy in training,
the 95% bootstrap interval for deep learning minus the LLM is +0.23 to +0.32. Against
the human: not at all — on the 45 photos, the difference is +0.045 with an interval
of −0.06 to +0.15, which includes 0, and it rests on 4 vs 2 photos. That's an
observed difference, not a win.

**5. What was your most important prompt change, and how did it affect validation?**
Adding Peel's sorting rules (v2) fixed most rule errors (validation 0.557 → 0.627);
removing the catch-all "anything else is garbage" (v3) helped more (0.678). After the
test run, asking for a short reason before the answer (v4) jumped to 0.841 on
validation, but I kept v3 as the tested version because the test set is run once.

**6. What hyperparameter did you tune, and how did you choose its value?**
The size of the hidden layer: 0, 64 or 256 units. I chose by validation macro-F1
with a rule set in advance — a bigger model must win by more than 0.01. 0 → 64
helped (0.927 → 0.946); 64 → 256 only added 0.002, so I kept 64. I re-checked on
the validation photos without a copy in training, and 64 still won.

---

**7. You found duplicates — why not re-split?**
Re-splitting means retraining and re-running every approach on a new test set, a
second test run. Instead I scored everything on the 1,156 test photos with no copy;
the rule and the LLM can't benefit from copies and score the same on both groups,
so deep learning's drop (0.995 → 0.889) is memory, and 0.889 is its fair score.

**8. Is the human baseline fair?**
It's an informed baseline: I built the labels, so I knew Peel's rules — likely
better than a typical resident. It's one person on 45 photos, so there's no
agreement measure. That's why I don't claim deep learning beats a human.

**9. Clothing isn't garbage in Peel. Why label it garbage?**
Peel has five destinations; clothing and shoes go to drop-off depots. I simplified
to the three curbside bins and labelled drop-off items garbage, so the task is
sorting into carts, not disposal advice. That's a stated limitation.

**10. Does the LLM see the same input as the others?**
Yes: the same 256 × 256 photo, attached as an image. The file name is never in the
prompt because it contains the item type. A no-photo test called all 60 photos
garbage, so it really uses the image.

**11. Which would you deploy, and what's its biggest risk?**
Deep learning: most accurate on unseen photos (0.89), 0.17 s per photo on a laptop
CPU, free to run. Risk: it was trained and tested on web stock photos with many
duplicates, so real kitchen photos may do worse, and it can't see hazard symbols.

**12. Why does the rule score so low?**
It only uses average hue and saturation of the photo's centre. Material isn't
colour: white foam (recycling) and white plastic lids (garbage) look the same to it.
It still beats always-recycling (0.43 vs 0.27 macro-F1).
