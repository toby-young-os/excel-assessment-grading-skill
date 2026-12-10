# excel-assessment-grading

A Claude skill that grades a candidate's completed Opensignal Excel exercise (Part A, Q1–Q6). It traces where mistakes started and acts as a first-pass grader: it scores each question 1–3, suggests Yes/No on a phone screen, and flags possible AI use. The reviewer makes the final decision.

**Start here:** `PLAN.md` has what's done and what's open, the working rules, and a prompt to resume in a new AI session.

**Status:** built and tested on 29 real submissions: 19 in the first set (including a one-time check on 6 held back) and a second batch of 10 added on 3 Dec. A 30th (`sub-131`) joined the working set on 10 Dec, and two AI-use cases (`sub-151`, `sub-152`) were added as a separate group. Open decisions and packaging remain; see `PLAN.md`.

## Layout

| Path | What it holds |
|---|---|
| `excel-assessment-grading/` | **The skill (only this folder ships):** `SKILL.md`, `references/` (`exercise-instructions.md`: the verbatim candidate instructions; `answer-key.md`: expected answers and wrong-path figures), `scripts/` (`verify.py`: checks a submission; `dump.py`: text dump; `xlsx_reader.py`: shared reader; standard library only) |
| `notes/` | `brief.md` (what the skill must do, and the defaults for open questions), knowledge inventory, open questions, template defects, test-set plan; `archive/` holds frozen source material |
| `resources/` | The 2021 answer key (git-ignored) and `old-skill/`, an unmodified copy of the original skill (by Jeremy White), for reference |
| `templates/` | The candidate exercise template, dated (git-ignored) |
| `tests/inputs/` | Anonymised submissions (`submissions/`, git-ignored) and reviewer verdicts (`verdicts.csv`) |
| `tests/skill-evals/` | Test cases, run lists and **the procedure for test runs** (`README.md`) |
| `tests/scripts/` | `anonymise_xlsx.py` (replace and verify), `build_test_set.py` (rebuild the test set and `verdicts.csv`), `prepare_isolated_runs.sh` and `seal_eval_answers.sh` (keep answers away from grading runs), `post_run.py` (metadata, normalised results, scripted checks), `evaluate.py` (compare with reviewer verdicts) |
| `tests/results/` | Evaluation summaries (IDs and numbers only; committed) |
| `tests/outputs/`, `tests/skill-evals-workspace/` | Per-run results and reports (git-ignored; they quote candidates' answers) |
| `reports/` | Report drafts, mock-ups built from skill output and the reviewer copy of the open questions (git-ignored) |
| `private/` | Git-ignored: `originals/`, `manifest.tsv` (ID ↔ candidate), `reviewers.tsv` (reviewer code ↔ name), `staff.txt` (coordinator names to scrub), the form export. Never commit |

## Confidential source files (not in the repo)

The exercise template and the 2021 answer key are marked "DO NOT DISTRIBUTE" and are git-ignored. The shipped skill doesn't need them. After cloning, put local copies at:

| Local path | Source |
|---|---|
| `templates/exercise-template-2026-08-24.xlsx` | [Opensignal Exercise - Excel Exercise - NEW.xlsx](https://docs.google.com/spreadsheets/d/12blUDiUeMe8I7Bd33Tzxb0T3BQjKnpoX/edit) (Google Drive) |
| `resources/answer-key-2021-05-31.xlsx` | `New Excel Exercise (Answer Key) - 05 31 2021.xlsx`. Not in Google Drive; ask Joni Factor |

## Candidate data rules

This repo is pushed to a shared remote:

- **Never commit candidate submissions**, even anonymised ones, or run reports that quote them.
- **Never commit the ID-to-name mapping**, original downloads or raw scoring-form exports. Keep them in `private/` (git-ignored) or outside the repo.
- **Anonymise by replacing, never emptying:**
  - identity fields become the submission ID (`sub-NNN`);
  - names in text become `[CANDIDATE]`;
  - reviewers become `reviewer-NN`;
  - gendered pronouns become "the candidate";
  - dates are month-only.

  See `notes/test-set-plan.md` §2a and §3.
- **Scripts print counts only.** No one needs to open a candidate's sheet to anonymise it.

## Anonymising a submission

Requires Python 3. `anonymise_xlsx.py`, `post_run.py` and `evaluate.py` use only the standard library. In `anonymise_xlsx.py`, `openpyxl`, `pytesseract`/`tesseract` and `Pillow` are optional; they power the file-opens and image OCR checks. `build_test_set.py` needs `pandas` and `openpyxl`.

```bash
python3 -I tests/scripts/anonymise_xlsx.py IN.xlsx tests/inputs/submissions --id sub-001 \
    --template templates/exercise-template-2026-08-24.xlsx \
    --source-name "<original filename>" --name "<First Last>"
```

Run it on a copy that sits outside the repo. It should end with `RESULT: PASS`.

## Rebuilding the test set

The test set is 30 submissions: `sub-101` to `sub-120` (no `sub-104`, excluded as a score-entry error; `notes/test-set-plan.md` §2a), batch 2, `sub-121` to `sub-130` (§2c), and `sub-131`, added to the working set on 10 Dec (§2d).

Rebuilding needs `private/manifest.tsv`, `private/originals/`, the form export and `private/staff.txt` (the script warns if it's missing). `private/reviewers.tsv` is reused so the reviewer codes stay stable.

```bash
python3 -I tests/scripts/build_test_set.py private/manifest.tsv private/form-responses-2026-11-26.xlsx \
    private/originals templates/exercise-template-2026-08-24.xlsx tests/inputs/submissions tests/inputs/verdicts.csv
```

## Testing the skill

Follow `tests/skill-evals/README.md`. In short:

1. seal the answers;
2. run each grading agent (with and without the skill) in an isolated folder;
3. unseal;
4. run `post_run.py`, grader agents for the case statements, and `evaluate.py`.

The 6 held-back submissions have been used once (1 Dec); iterate on the 14 working ones.
