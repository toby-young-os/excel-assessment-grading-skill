# Skill test cases (local only)

Test cases for `excel-assessment-grading`, in the case-folder layout skill-creator uses (`prompt.md`, `case.yaml`, `graders/`). They live outside the skill on purpose: they point at the anonymised submissions in `tests/inputs/submissions/`, which are git-ignored, so they only run on a machine that has those files.

- **Quick run** (`quick.txt`): 6 working submissions, one per group.
- **Full run** (`full.txt`): all 13 working submissions.
- The 6 held-back submissions have no cases here; they're kept for the final check.

Run results go to `tests/skill-evals-workspace/` (git-ignored). Each run saves `report.md` and `result.json`. Copy each `result.json` to `tests/outputs/<id>.json` and run `tests/scripts/evaluate.py` to compare with reviewer scores.
