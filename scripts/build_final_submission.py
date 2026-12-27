"""Assemble the code and data files for the final submission in final_submission/.

Uses only results that already exist; nothing is predicted or labelled again.
bonus_submission/ (as submitted on 2026-11-24) is left untouched.

  copied unchanged from bonus_submission/:
      test_sample.png, symbolic.py, ml_train.py, ml_inference.py, llm_inference.py,
      head_hidden64.keras, human_eval.csv, symbolic_eval.csv, ml_eval.csv,
      llm_eval.csv, ground_truth.csv
  llm_harness.py   the project's approaches/llm/harness.py (now with prompt
                   versions v4 and v5), with the one path line changed so it
                   points at the repository from this folder, as in the bonus copy
  eval.py          NOT copied: it lives in final_submission/ and extends the
                   bonus eval.py (uncertainty section); this script never overwrites it

The PDFs (poster.pdf, script.pdf, supplemental.pdf) are exported from
PowerPoint/Word into final_submission/ by hand.

    python scripts/build_final_submission.py

AI assistance: first draft by Claude (Anthropic), November 2026; reviewed and
run by Kunyuan Hu. See SOURCES.md section 8.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BONUS = ROOT / "bonus_submission"
OUT = ROOT / "final_submission"

UNCHANGED = ["test_sample.png", "symbolic.py", "ml_train.py", "ml_inference.py",
             "llm_inference.py", "head_hidden64.keras", "human_eval.csv",
             "symbolic_eval.csv", "ml_eval.csv", "llm_eval.csv", "ground_truth.csv"]

# The harness finds the photos from its own location. In approaches/llm/ the
# project folder is three steps up; in final_submission/ it is one step up.
OLD_ROOT_LINES = ("# This file is in approaches/llm/, three .parent steps up is the project.\n"
                  "ROOT = Path(__file__).resolve().parent.parent.parent")
NEW_ROOT_LINES = ("# This file is in final_submission/; one .parent step up is the project.\n"
                  "# (In approaches/llm/ of the repository it is three steps up.)\n"
                  "ROOT = Path(__file__).resolve().parent.parent")
SUBMITTED_NOTE = '''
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
'''


def main():
    OUT.mkdir(exist_ok=True)
    for name in UNCHANGED:
        shutil.copyfile(BONUS / name, OUT / name)

    harness = (ROOT / "approaches" / "llm" / "harness.py").read_text(encoding="utf-8")
    if OLD_ROOT_LINES not in harness:
        raise SystemExit("harness.py's ROOT lines changed; update this script")
    harness = harness.replace(OLD_ROOT_LINES, NEW_ROOT_LINES)
    harness = harness.replace("python approaches/llm/harness.py", "python llm_harness.py")
    harness = harness.replace("\nThe photo is attached as an image.", SUBMITTED_NOTE + "\nThe photo is attached as an image.", 1)
    (OUT / "llm_harness.py").write_text(harness, encoding="utf-8")

    print(f"copied {len(UNCHANGED)} files from bonus_submission/ and wrote llm_harness.py")
    if not (OUT / "eval.py").exists():
        print("note: final_submission/eval.py is missing")


if __name__ == "__main__":
    main()
