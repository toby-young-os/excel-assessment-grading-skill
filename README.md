# excel-assessment-grading

A Claude skill that grades a candidate's completed Opensignal Excel exercise (Part A, Q1–Q6). It traces where mistakes started and acts as a first-pass grader that scores and recommends. The reviewer makes the final decision.

**Start here:** `PLAN.md` has the checklist of what's done and what's next, the working rules, and a prompt to resume in a new AI session.

**Status:** rebuild in progress. The materials are gathered, the test set is built (19 submissions) and the evaluation tooling is ready; a first `SKILL.md` is drafted and about to be evaluated. See `PLAN.md` for the current state.

## Layout

| Path | What it holds |
|---|---|
| `excel-assessment-grading/` | The skill itself: `SKILL.md` (draft, under evaluation), `references/` (`exercise-instructions.md`: the verbatim candidate instructions; `answer-key.md`: expected answers and wrong-path figures), `scripts/` (`verify.py`: checks a submission; `dump.py`: text dump; `xlsx_reader.py`: shared reader; standard library only). Only this folder ships to reviewers |
| `resources/` | Source material the skill is built from: the 2021 answer key (git-ignored) and `old-skill/`, an unmodified copy of the original `excel-assessment-grading` skill (by Jeremy White) for reference during the rebuild |
| `templates/` | The candidate exercise template, dated; older versions go in `templates/archive/` |
| `tests/inputs/` | Anonymised submissions (`submissions/`, git-ignored) and reviewer verdicts (`verdicts.csv`) |
| `tests/outputs/` | The skill's structured result per submission (`<id>.json`, see `notes/output-spec.md`). Git-ignored: may quote candidates' answers |
| `tests/results/` | Evaluation summaries from `evaluate.py --save` (IDs and numbers only; committed) |
| `tests/scripts/` | `survey_xlsx.py` (where personal data sits; counts only), `anonymise_xlsx.py` (replace and verify), `select_test_set.py` (pick the test set from the form export), `build_test_set.py` (anonymise the picks and write `verdicts.csv`), `evaluate.py` (compare skill results with reviewer verdicts) and `verify_answer_key.py` (recompute every figure in the skill's answer key from the template) |
| `private/` | Git-ignored: `originals/`, `manifest.tsv` (ID ↔ candidate), `excluded.tsv`, `reviewers.tsv` (reviewer code ↔ name), `staff.txt` (coordinator names to scrub), `sources.tsv`, `selection.csv`, the form export. Never commit; move outside the repo if you prefer |
| `notes/` | **`brief.md` (the rebuild brief, start here for Stage 3)**, knowledge inventory, open questions, template defects, test-set plan, output spec; `notes/archive/` holds the original review and the Slack extracts |

## Confidential source files (not in the repo)

The exercise template and the 2021 answer key are marked "DO NOT DISTRIBUTE" and are git-ignored. The shipped skill doesn't need them; they're used to build the skill's references and by the test scripts. After cloning, put local copies at the paths below:

| Local path | Source |
|---|---|
| `templates/exercise-template-2026-08-24.xlsx` | [Opensignal Exercise - Excel Exercise - NEW.xlsx](https://docs.google.com/spreadsheets/d/12blUDiUeMe8I7Bd33Tzxb0T3BQjKnpoX/edit) (Google Drive) |
| `resources/answer-key-2021-05-31.xlsx` | `New Excel Exercise (Answer Key) - 05 31 2021.xlsx`. Not in Google Drive; ask Joni Factor for a copy |

## Candidate data rules

This repo is pushed to a shared remote:

- **Never commit candidate submissions**, even anonymised ones. `tests/inputs/submissions/` is git-ignored.
- **Never commit the ID-to-name mapping**, original downloads or raw scoring-form exports. Keep them in `private/` (git-ignored) or outside the repo.
- **Anonymise by replacing, never emptying.** Identity fields become the submission ID (`sub-NNN`), names in text become `[CANDIDATE]`, reviewers become `reviewer-NN`, gendered pronouns become "the candidate", and dates are month-only. See `notes/test-set-plan.md` §2a and §3.
- **Scripts print counts only.** No one needs to open a candidate's sheet to anonymise it.
- **The template and 2021 answer key are confidential** ("DO NOT DISTRIBUTE") and are git-ignored. See "Confidential source files" above.

## Anonymising a submission

Requires Python 3.

- `survey_xlsx.py`, `anonymise_xlsx.py` and `evaluate.py` need nothing beyond the standard library. In `anonymise_xlsx.py`, `openpyxl`, `pytesseract`/`tesseract` and `Pillow` are optional; they power the file-opens and image OCR checks.
- `select_test_set.py` and `build_test_set.py` need `pandas` and `openpyxl`.

```bash
python3 -I tests/scripts/survey_xlsx.py IN.xlsx --source-name "<original filename>" \
    --template templates/exercise-template-2026-08-24.xlsx

python3 -I tests/scripts/anonymise_xlsx.py IN.xlsx tests/inputs/submissions --id sub-001 \
    --template templates/exercise-template-2026-08-24.xlsx \
    --source-name "<original filename>" --name "<First Last>"
```

Run both on a copy that sits outside the repo. Each run should end with `RESULT: PASS`.

## Rebuilding the test set

The current test set is 19 submissions (`sub-101` to `sub-120`, with no `sub-104`, which was excluded as an outlier); see `notes/test-set-plan.md` §2a. Reviewers are coded (`reviewer-NN`) and gendered pronouns in comments are replaced with "the candidate"; the lookups stay in `private/`. Rebuilding needs `private/manifest.tsv`, `private/originals/`, the form export, and `private/staff.txt` (coordinator names; the script warns if it's missing). `private/reviewers.tsv` is reused so the reviewer codes stay stable. To rebuild the anonymised files from the private originals:

```bash
python3 -I tests/scripts/build_test_set.py private/manifest.tsv private/form-responses-2026-11-26.xlsx \
    private/originals templates/exercise-template-2026-08-24.xlsx tests/inputs/submissions tests/inputs/verdicts.csv
```

## Evaluating the skill

Save the skill's structured result for each submission as `tests/outputs/<id>.json` (format: `notes/output-spec.md`), then:

```bash
python3 -I tests/scripts/evaluate.py --set working          # the 13 working submissions, while iterating
python3 -I tests/scripts/evaluate.py --set held-back --save # final check on the 6 held back; summary to tests/results/
```
