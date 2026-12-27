# Sources

Running record of where every piece of data, rule, tool, and model in this
project came from. Update it as you go — the poster requires citing data,
software, models, and outside sources, and reconstructing this in November
is far harder than adding a line today.

**How to add an entry:** what it is, the URL, the date you accessed it, where
the local copy lives (if any), and what it is actually used for. If a source
turns out to be wrong or gets superseded, don't delete it — strike it through
and note what replaced it, so the history of a decision stays readable.

---

## 1. Data

### Kaggle: Recyclable and Household Waste Classification
- **URL:** https://www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification
- **Accessed:** 2026-09-18
- **Local copy:** `data/kaggle/images/images/` (gitignored — see `data/README.md` to refetch)
- **Contents:** 15,000 PNG images, 256x256, 30 item categories, 500 per category.
  Each category splits into `default/` (studio shots) and `real_world/` (cluttered,
  in situ), 250 each. No canonical train/test split — we build our own.
- **Licence:** data card states MIT; the description text says "educational,
  research, and non-commercial purposes". Cite in the author's requested format.
- **Citation:** Alistair King, www.kaggle.com/datasets/alistairking/recyclable-and-household-waste-classification
- **Used for:** training and validating the deep learning approach; held-out split
  is the in-distribution test set for all four approaches.
- **Note:** the data card's prose names only 27 categories. The three it omits are
  `paper_cups`, `styrofoam_cups`, `styrofoam_food_containers`. Verified by folder
  count on 2026-09-18.

### Own photographs (dropped)
- **Planned:** 60-100 photos of individual waste items, local, phone camera.
- **Purpose:** out-of-distribution evaluation set; the images the human baseline
  volunteers will sort.
- **Consent/privacy:** own property only. Exclude anything bearing personal
  identifiers — addressed mail, prescription labels, receipts, faces.
- **Status:** DROPPED, approved by a TA (by 2026-10-07). The dataset's
  `default`/`real_world` split is used as the robustness test instead.

---

## 2. Label authority (what defines a "correct" answer)

Waste collection for Mississauga is run by **Region of Peel**, not the City of
Mississauga. As of **2026-01-01**, Peel's recycling program is administered by
**Circular Materials**. Organics and garbage remain with Peel Region.

### Circular Materials — Peel Region accepted materials
- **URL:** https://www.circularmaterials.ca/resident-communities/peelregion/
- **Accessed:** 2026-09-18
- **Used for:** every `recycling` row in `data/mapping.csv`. Item-level detail
  under the Paper and fibre / Plastic and foam / Metal / Glass tabs.
- **Notable:** Peel accepts flexible plastic film AND foam packaging, which most
  Ontario programs reject. Alcoholic beverage containers are excluded
  (deposit return). Aerosols are excluded if they carry a hazard symbol, except
  cooking sprays and hair/skin products.

### Circular Materials — 2026 Recycling Guide (PDF)
- **URL:** https://www.circularmaterials.ca/wp-content/uploads/2025/12/Peel-Region-1.pdf
- **Downloaded:** 2026-09-20
- **Local copy:** not included here, because the guide belongs to Circular
  Materials; use the link above.
- **Used for:** dated, archivable citation for the poster. One-page curbside
  flyer — confirms the accepted material families but is NOT item-level. Use the
  webpage above for detail.
- **Note:** server returns 403 to scripted downloads without a Referer header.

### Peel Region — acceptable organics (green bin)
- **URL:** https://peelregion.ca/waste/organics/acceptable
- **Accessed:** 2026-09-20
- **Accepted (partial list):** food scraps, fruit and vegetable peels, bones/meat/fish,
  coffee grounds and filters, paper napkins and towels, loose shredded paper,
  cotton balls, greasy pizza boxes, microwave popcorn bags, house plants (soil removed).
- **Not accepted:** diapers, plastic grocery/retail bags.
- **Confirms:** `food_waste`, `coffee_grounds`.
- **Does NOT mention:** `eggshells`, `tea_bags` — still unresolved, use the sorter.

### Peel Region — acceptable garbage
- **URL:** https://peelregion.ca/waste/garbage/acceptable
- **Accessed:** 2026-09-20
- **Accepted (partial list):** aluminum foil, bread and milk tags, chewing gum,
  **coffee cups**, diapers, feminine hygiene products, pet waste, plastic cereal
  and cracker box liners, shrink wrap.
- **Does NOT mention:** straws, plastic cutlery, clothing, shoes, garbage bags.

### ⚠ Conflict between official sources
Peel's garbage page lists **coffee cups**, **aluminum foil** and **shrink wrap** as
garbage, while the Circular Materials list accepts hot and cold beverage cups
(paper laminate containers), aluminum foil, and flexible plastics as recycling.

Most likely explanation: the Peel garbage page predates the 2026-01-01 transition
to Circular Materials and has not been updated. Not yet confirmed.

- **Affects:** `paper_cups` directly.
- **Resolve with:** the Peel waste sorter (below), and raise it with a TA.
- **Worth keeping:** two official sources disagreeing is a genuine, citable example
  of label ambiguity in a real deployment setting — useful for the poster.

### Peel Region — waste sorter (complete per-stream item indexes)
- **URLs, accessed 2026-09-20:**
  - https://peelregion.ca/waste/sorter/organics (74 items)
  - https://peelregion.ca/waste/sorter/garbage (126 items)
  - https://peelregion.ca/waste/sorter/special (29 items)
  - https://peelregion.ca/waste/sorter/crc (284 items)
  - There is **no** `/waste/sorter/recycling` page — recycling is Circular Materials'.
- **Status:** the most specific Peel source available. Item-level, complete.

#### Confirmed against the sorter
| Row | Sorter entry | Verdict |
|---|---|---|
| `plastic_straws` | "Plastic straw" → garbage | draft CORRECT |
| `eggshells` | "Eggs and eggshells" → organics | draft CORRECT |
| `food_waste` | "Food scraps", "Food and leftovers" → organics | draft CORRECT |
| `coffee_grounds` | "Coffee grounds and filters" → organics | draft CORRECT |
| `glass_beverage_bottles` | "Deposit return beer, cans, wine or spirits bottles" → **special** | confirms the alcohol exception |

#### Contradicted or complicated by the sorter — DECISIONS NEEDED
| Row | Draft said | Sorter says | Note |
|---|---|---|---|
| `clothing` | garbage | "Clothing and footwear" → **CRC** | neither bin |
| `shoes` | garbage | "Clothing and footwear" → **CRC** | neither bin |
| `tea_bags` | organics | "Tea bag" → organics, BUT "Pyramid-shaped tea bags or coffee discs" → **garbage** | depends on bag type; pyramid shape IS visible in a photo |
| `plastic_cup_lids` | recycling | "Coffee cup lids" → **garbage** | Circular Materials accepts "plastic tubs and lids" — but a disposable beverage lid is not a tub lid. Check what the images show |
| `aerosol_cans` | recycling | "Aerosol can (empty)" and "(full or partially full)" → **CRC** | directly contradicts Circular Materials, which accepts empty aerosols |
| `styrofoam_*` | recycling | "Black foam packaging and trays" → **garbage** | Circular Materials accepts foam generally; Peel excludes *black* foam. Colour is visible in a photo |
| `paper_cups` | recycling (conflict) | garbage list has "Coffee cup **lids**" and "Paper takeout or instant food containers and lids" but no plain "coffee cup" | weakly favours recycling for the cup itself |

#### Resolved by inference (2026-09-20) — no verbatim sorter entry exists
Both kept rather than dropped, marked `inferred` in `mapping.csv`, and to be
confirmed with a TA. Evidence:

- **`disposable_plastic_cutlery` → garbage.** Not packaging or a container, so
  outside Circular Materials' accepted list. Peel routes every close analogue to
  garbage: "Plastic straw", "Plastic lollipop or coffee stir stick". "Wooden
  cutlery" is organics, which shows the material decides the stream — and plastic
  is not compostable. Images homogeneous.
- **`plastic_trash_bags` → garbage.** Circular Materials' flexible plastics
  category covers packaging film and requires items be clean, dry and empty; a
  bin liner is neither packaging nor clean. Peel analogues all garbage:
  "Bio-degradable or Oxo-degradable bags", "Reusable shopping, seed, feed or rice
  bags", "Garbage can and lid". Images show filled tied bags and unused liner
  rolls — both resolve to garbage, so the folder is internally consistent.
- **Evidence:** `data/sources/unresolved_categories_contact_sheet.png`

### Image inspection of contested categories
- **Evidence:** `data/sources/contested_categories_contact_sheet.png`
  (3 `real_world` + 3 `default` images from each of four categories, 2026-09-20)
- **`styrofoam_cups`, `styrofoam_food_containers`:** all white/off-white foam. No
  black foam observed, so the Peel "black foam = garbage" rule does not bite.
  Both stay `recycling`.
- **`plastic_cup_lids`:** clear disposable cold-drink lids (flat and domed).
  Matches the sorter's "Coffee cup lids = garbage". **Changed to `garbage`.**
- **`tea_bags`: the folder is not homogeneous.** It contains flat paper tea bags
  (organics), at least one pyramid mesh bag (garbage per the sorter), and two
  photos of unopened retail tea boxes — a different item altogether. A single
  folder-level label is wrong for part of this folder.
- **`styrofoam_food_containers`:** at least one image shows a retail box of
  compostable containers rather than the item itself.

**This is a real, reportable finding:** the dataset's labels are noisy in ways
that set a ceiling on achievable accuracy, independent of any approach. Worth a
line on the poster and worth raising with the TA.

### ⚠ Structural finding: three classes cannot represent Peel's system
Peel actually operates **five** destinations: recycling (blue), organics (green),
garbage (grey), Community Recycling Centre drop-off (CRC), and special
collection. Clothing, shoes and aerosol cans all fall outside the three curbside
bins entirely.

This is a project-design decision, not a data-cleaning detail. Options:
1. Keep three classes and document that CRC/special items were collapsed into
   garbage, stating it as a limitation of the task framing.
2. Add a fourth class (e.g. `other`) and accept a smaller, more imbalanced class.
3. Exclude the affected categories and say so.

**DECISION (2026-09-20): option 1.** Keep three classes; CRC reuse and special
collection items are mapped to `garbage`, and the collapse is stated explicitly
on the poster as a limitation of the task framing rather than hidden. Affects
`clothing` and `shoes`. Confirm with the TA on Tuesday.

---

## 3. Derived artifacts

### `data/mapping.csv`
- 30 Kaggle categories mapped to `recycling` / `organics` / `garbage`.
- Each row carries a `confidence` flag (`clear` / `judgment`), the rule it rests
  on, and a note. 20 clear, 10 judgment as of 2026-09-20.
- ~~**Verification status:** UNVERIFIED — drafted with AI assistance, not yet
  independently re-derived.~~ Superseded: every row was then checked against
  Peel's item-level sorter by the author (section 8 log); 16 rows carry a
  recorded verdict. The blank worksheet and `compare_mapping.py` were not used
  and are no longer in the repository.
- **Final counts:** 22 `clear`, 5 `judgment`, 2 `inferred`, 1 `excluded`.

---

## 4. Course materials

- **Project handout:** https://www.cs.toronto.edu/~lczhang/ai/csc211/projects/project.html (accessed 2026-09-17)
- **Lab 2 handout:** https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab02/lab02_handout.html (accessed 2026-09-20)
- **Lab 2 slides:** https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab02/lab02_slides.html (accessed 2026-09-20)
- **Lab 2 worksheet:** https://www.cs.toronto.edu/~lczhang/ai/csc211/labs/lab02/lab02_worksheet.pdf (accessed 2026-09-20)
- **Chapter 3, Symbolic AI — Image Processing with OpenCV:**
  https://www.cs.toronto.edu/~lczhang/ai/02symbolic/symbolic.html#image-processing-with-opencv
  (accessed 2026-09-18). Informs the algorithmic approach: Canny edge detection,
  Hough transform for lines and circles, colour-space conversion, Haar cascades.

---

## 5. Software

Record exact versions at submission time (`pip freeze > requirements.txt`).

| Tool | Version | Used for |
|---|---|---|
| kaggle CLI | 2.2.4 | dataset download |
| Python | 3.14 | everything |
| opencv-python | 5.0.0.93 | algorithmic approach |
| numpy / pandas | 2.5.3 / 3.0.6 | data handling, evaluation |
| scikit-learn | not used | metrics are computed by hand in `submission/eval.py` (no kappa: one labeller) |
| Keras, PyTorch backend | Keras 3.15.1, PyTorch 2.14.1 (CPU) | deep learning approach |
| matplotlib | 3.11.2 | training curves, poster figures |
| Ollama / `ollama` Python package | 0.40.16 / 0.6.3 | LLM approach (runs the model locally) |

Versions checked 2026-11-17.

---

## 6. Models

- **Pretrained CNN backbone:** MobileNetV2 (Sandler et al., 2018), ImageNet
  weights, loaded through `keras.applications.MobileNetV2` (downloaded
  2026-10-20). Used frozen, without its 1,000-class output layer
  (`include_top=False`, `pooling="avg"`), on 224×224 inputs; it turns each photo
  into 1,280 numbers. The same backbone as the Lab 4 gesture classifier. It
  inherits ImageNet's biases, which is relevant to the fairness discussion.
- **LLM:** `gemma4:e4b` (Google Gemma 4, 7.5B parameters, Q4_K_M quantisation)
  via Ollama 0.40.16, pulled 2026-11-17. The course's recommended starting model
  for Lab 8; accepts images. Its "thinking" mode is on by default; the harness
  turns it off (`think=False`). Settings: temperature 0, seed 0, `num_ctx` 8192,
  JSON answer restricted to the three bins (v4 adds a `reason` field before the
  answer). Every prompt version (v0–v5) is kept in `PROMPTS` in
  `approaches/llm/harness.py`, and every response is saved under
  `approaches/llm/runs/`. **Tested prompt: v3**, chosen on the validation
  subset and run once on the test set on 2026-11-17 (FINDINGS F21). v4 and v5
  were added on 2026-11-26 and scored on training and validation photos only;
  v4 is better on validation but was not test-evaluated (FINDINGS F24). The Peel
  rules in v2 and v3 summarise the Circular Materials and Region of Peel pages
  cited in section 2. The project handout requires
  prompts and model information at submission.

---

## 6b. Label decisions, 2026-09-22

1. **Items outside the three curbside bins** (clothing, shoes → CRC donation) are
   counted as garbage, and this is documented.
2. **The evaluation set is balanced by bin** (15/15/15 rather than the natural
   3.3:1).
3. **Conflicting official sources** (`paper_cups`): the most recent source is used
   and the disagreement is reported. Circular Materials (2026) supersedes Peel's
   older garbage page, so `paper_cups` stays `recycling`.
4. **Dataset labels wrong for many images** (`tea_bags`): the category is dropped.
   The audit found about 75% wrong, see below.
5. **Categories with no published rule** (plastic cutlery, trash bags) use a
   documented inference from analogous items.

### `tea_bags` excluded, 2026-09-22
Audit of 20 images (10 `real_world`, 10 `default`):

| Content | Count |
|---|---|
| Retail boxes of unopened tea (wrong object) | 7 |
| Website advertisement graphic (not a product photo) | 1 |
| Pyramid mesh bags (garbage under Peel, not organics) | 6 |
| Genuine flat paper tea bags (organics) | 5 |

Roughly 75% is either the wrong object or the wrong stream, so no folder-level
label is defensible. The row is kept in `mapping.csv` with `stream = excluded`
rather than deleted, so the reasoning stays on record; `build_splits.py` skips
excluded categories.

**Effect:** 30 categories → 29 usable; 15,000 images → 14,500; organics drops
from 4 categories to 3.

**Still worth reporting:** this is a genuine finding about label noise in a
public dataset, and the exclusion itself belongs on the poster.

### `styrofoam_food_containers` audited and KEPT, 2026-09-22
Same 20-image audit applied. 19 of 20 are genuine white foam containers. The one
exception is a product listing for "100% Compostable" moulded-fibre containers,
which are neither styrofoam nor recycling. One further image includes foam cups
alongside containers — a different category, but the same stream, so harmless.

~5% contamination versus ~75% for `tea_bags`, so the folder label holds and the
category stays. Also confirms no black foam is present, so Peel's "black foam =
garbage" exception does not apply here.

**Evidence:** `data/sources/audit_styrofoam_food_containers.png`

**Conclusion:** `tea_bags` was an outlier, not evidence of systemic contamination.
A full 30-folder audit is worth doing before the progress report, but is not
urgent.

---

## 8. AI assistance

### The policy (Quercus course syllabus, read 2026-09-23)

> Students are encouraged to make use of technology, including generative
> artificial intelligence tools, to contribute to their understanding of course
> materials. Students may use artificial intelligence tools in this course as
> learning aids or to help produce assignments. However, any material generated
> by an AI **should be indicated as such**, with credit provided via a footnote,
> prominently positioned comment, or formal citation.
>
> However, students are ultimately accountable for the work they submit. […]
> submitting material that matches an original source without appropriate
> citation will be considered plagiarism, and submitting work with hallucinated
> sources (as LLMs are known to do) will be considered fabrication. Both are
> academic offenses.

The **Lab 3 handout** restates this for code specifically: repurposed code —
"from a paper, a tutorial, or from a GenAI agent" — must be cited with a comment
at the top of the file, and *"you should know the purpose of every line of code,
and the input/intended output of every function call."* Tests may include an
individualised question asking you to annotate your own submitted code.

### What this requires of this project

1. **Every AI-assisted file carries a header comment.** Applied to
   `scripts/build_splits.py` and `scripts/sample_baseline.py`.
2. **Every source cited here must be one that was actually opened and checked.**
   Fabricated citations are an academic offence, which is the reason this file
   records URLs and access dates rather than recollections.
3. **Code must be explainable line by line**, so anything written for this
   project is kept deliberately simple rather than clever.
4. **The poster and progress report need a citation**, not just this file.

### Log

| Date | What | Status |
|---|---|---|
| 2026-09-17/18 | Project scoping, email drafts, folder structure, environment setup | Process, not a deliverable |
| 2026-09-18/20 | First draft of `data/mapping.csv` | Superseded — every row subsequently checked against Peel's item-level sorter by the author; 16 rows carry a recorded verdict |
| 2026-09-20 | `scripts/build_splits.py`, `scripts/sample_baseline.py` | AI-drafted, header comment added, author-reviewed |
| 2026-09-20 | `scripts/compare_mapping.py` | Deleted 2026-09-22, unused |
| 2026-09-20/23 | `README.md`, `SOURCES.md`, `lab02_prep.md` drafting | AI-drafted from the author's decisions and verified sources |
| 2026-09-23 | `scripts/load_data.py` | AI-drafted, header comment added, author-reviewed |
| 2026-09-24/27 | `scripts/measure_features.py`, `sorted_views.py`, `check_threshold.py` | AI-drafted measurement and viewing tools, header comment added; simplified on the author's request for line-by-line explainability |
| 2026-09-29 | `scripts/compare_rules.py` | AI-drafted comparison of candidate rule sets on training data; produces FINDINGS.md F12 |
| 2026-09-29 | `approaches/algorithmic/rule_based.py` | AI-drafted at the author's request, added to the project by the author, under line-by-line review; header comment in the file |
| 2026-10-11 | `scripts/score.py` | AI-drafted scoring script (accuracy, per-bin precision/recall/F1, macro-F1, confusion matrices, breakdowns); verified against a hand-worked example and against `compare_rules.py` on training data before use |
| 2026-10-15 | `submission/symbolic.py`, `submission/eval.py`, `scripts/build_submission.py`, `report/OUTLINE.md` | AI-drafted while the author was unavailable, on a separate branch for review. Verified: `eval.py` reproduces every earlier score; `symbolic.py` reproduces all 2,204 submitted predictions. The outline maps rubric to evidence and contains no report prose |
| 2026-10-18 | `report/progress.docx` template; draft text of report section 1 | Template formatting and results table generated from `eval.py`. Section 1 drafted by AI at the author's request, from verified facts and sources the author opened; to be revised by the author. Must be declared in the report's GenAI statement |
| 2026-10-18 | Draft text of report section 2; always-recycling reference line in `submission/eval.py` | Section 2 drafted by AI at the author's request directly into the open document, from verified figures (every number traceable to `eval.py` or `build_splits.py`); for the author to review and revise. Declare in the GenAI statement |
| 2026-10-19 | Draft text of report section 3 | Drafted by AI at the author's request directly into the open document. Facts about how the human baseline was done (worked from memory, about 20 seconds per photo) supplied by the author; all other figures from verified project records. Declare in the GenAI statement |
| 2026-10-19 | Draft text of report section 5; correction to one sentence of section 3 | Section 5 drafted by AI at the author's request directly into the open document; every number from `eval.py` or `symbolic.py`. The section 3 reason for the "vivid" condition was replaced after the AI found it contradicted the crop measurements (FINDINGS F17). Declare in the GenAI statement |
| 2026-10-19 | Draft text of report section 6 | Drafted by AI at the author's request directly into the open document, on the three considerations the author chose (sustainability, cost and capacity, explainability). Draws only on facts already in the report (20 seconds per photo, ex_007, the background finding, the "oops" sticker [2]). Declare in the GenAI statement |
| 2026-10-19 | Draft GenAI statement in the report | Drafted for the author to check against this log |
| 2026-10-20 | `approaches/deep_learning/extract_features.py`, `train.py`, `predict_test.py` | First draft by AI at the author's request, after TA sign-off on the model (frozen MobileNetV2 + new output layer); header comment in each file. Training runs, hyperparameter choice (64 hidden units, by validation macro-F1) and the single test run (2026-11-17) done by the author |
| 2026-11-17 | `approaches/llm/harness.py` | First draft by AI at the author's request, adapted from the course's Lab 8 `llm_harness.py`, after TA sign-off on Q1–Q3; header comment in the file. Pasted into the project, prompt versions, runs and decisions by the author |
| 2026-11-21 | `scripts/check_duplicates.py`; FINDINGS F22 | First draft by AI at the author's request, prompted by TA feedback on the progress report; header comment in the file. The AI also chose the 2.0 cut-off after looking at the flagged pairs; the author to review the pairs and the cut-off |
| 2026-11-21 | `scripts/build_bonus_submission.py`; in `bonus_submission/`: `eval.py` (extended from the October one to five CSVs and the copy / no-copy split), `ml_train.py` (extract_features.py and train.py combined, 64 units), `ml_inference.py`, `llm_harness.py` (the project harness, ROOT line changed), `llm_inference.py`; FINDINGS F23 | Drafted by AI at the author's request; header comment in each file. Verified: `eval.py` reproduces the October numbers; `ml_train.py` retrained into a scratch folder gives validation macro-F1 0.946 and the same prediction as the submitted weights on all 2,146 validation photos; `ml_inference.py` reproduces all 45 saved predictions; `llm_harness.py` reproduces every F21 number from the saved runs; `llm_inference.py` uses the v3 prompt and settings word for word. To be reviewed line by line by the author |
| 2026-11-21 | `scripts/make_architecture_figure.py` and `report/figure_ml_architecture.png`; `report/BONUS_OUTLINE.md`; training and clean-validation scores for the hidden-layer table (FINDINGS F22) | Drafted by AI at the author's request. The figure's weight counts come from keras. The outline maps the bonus spec and the TA's four comments to evidence and contains no report prose. The extra scores use training and validation photos only |
| 2026-11-21 | `report/bonus_progress.docx`: first draft of the whole bonus report (sections 1 to 4, captions, tables, references [4] to [7], GenAI statement) | First draft by AI at the author's request, in the October report's formatting, from verified figures only (eval.py, FINDINGS F20 to F23, the harness logs). Cut to 3 pages of content by shortening text, not by changing font or margins. References [4] to [7] are highlighted for the author to open and complete. To be revised by the author; declare in the GenAI statement |
| 2026-11-21 | Bonus report revision help: simpler rewordings of paragraphs in sections 1 to 4 and of the Table 2 caption, suggested on request and pasted or edited by the author; Figure 2 redrawn twice (wider, plain explanations); bibliography table spacing fixed (layout only, text unchanged); reference format and lab citations advised | Done at the author's request while the author revised the draft. The author chose what to keep and edited the document; the references were found, opened and entered by the author with a citation tool. Declare the rewording help in the GenAI statement |
| 2026-11-26 | `approaches/llm/harness.py`: prompt versions v4 (reason before answer) and v5 (Peel-differs note), per-version schema; `scripts/time_approaches.py` | First draft by AI at the author's request, for the final submission (at least three prompt changes; measured resource use, TA comment 4). Written after the v3 test run; v4 and v5 are scored on training and validation photos only, and v3 stays the tested version. Runs and decisions by the author |
| 2026-11-26 | `report/REFERENCES.md` (ACM reference list draft); `scripts/build_final_submission.py`; `final_submission/eval.py` uncertainty section (seeded bootstrap intervals); FINDINGS F26 | First draft by AI at the author's request. References compiled from SOURCES.md and the bonus report, links checked to resolve; each to be opened and checked by the author before use. eval.py's earlier output is unchanged (checked against `analysis/bonus_eval_output.txt`) |
| 2026-11-26 | `scripts/make_poster_figures.py`; `poster/figures/results.png`, `poster/figures/examples.png` | First draft by AI at the author's request. Every number comes from `final_submission/eval.py`'s own functions (same bootstrap redraws). Colours checked with a colour-blind palette validator; textures and ✓/✗ marks so no figure relies on colour alone. Example photos chosen so each approach fails at least once |
| 2026-11-28 | `poster/poster.pptx` first draft (layout, all section text, tables), built by `poster/build_poster_draft.ps1`; examples figure redrawn as one row; FINDINGS F25 speed ratios corrected | First draft by AI at the author's request: the whole poster layout and wording, from FINDINGS F20–F26 and the figures. For the author to check every number against eval.py/FINDINGS, reword in their own voice and adjust the layout. Declare in the poster/supplemental GenAI statement |
| 2026-12-02 | `report/supplemental.docx` first draft (all sections, tables, figures, references, GenAI statement), built by `report/supplemental_build/` | First draft by AI at the author's request, reusing the progress and bonus reports' text and numbers from `analysis/final_eval_output.txt` and FINDINGS F20–F26. For the author to check every number, reword in their own voice and confirm the GenAI statement is accurate. Declare in the GenAI statement |
| 2026-12-02 | `report/script.docx` (presentation script draft, built by `report/supplemental_build/build_script_docx.py` from the bonus report's styles); `report/QA_PREP.md` (Q&A practice answers, not submitted); supplemental and poster citations aligned with the bonus report's reference list | First draft by AI at the author's request; script timed at 359 words (about 2:20). The author rehearses, rewords and times it; Q&A answers are practice notes from FINDINGS F12–F26 |
| 2026-12-27 | `README.md` rewritten to the final state of the project (results table, layout, how to run); `requirements.txt` completed; hard-coded folder paths removed from the poster and supplemental build scripts; a public copy of the repository prepared without the student number | Drafted by AI at the author's request. Results are copied from `final_submission/eval.py`, whose output was re-checked against `analysis/final_eval_output.txt`. No result, prediction or submitted file changed |
