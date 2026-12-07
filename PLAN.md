# PLAN: excel-assessment-grading rebuild

Handover checklist. Anyone picking this up, human or AI, should be able to continue from here. Last updated 3 December 2026. **The skill is built and tested (Stages 0–4), and the open questions were reviewed on 2 Dec (12 left; reviewer copy in `reports/`). Next: send the questions, then packaging (Stage 5).**

## 1. What this project is

We're rebuilding the `excel-assessment-grading` Claude skill. It grades Opensignal Market Research Analyst candidates' Excel take-home (Part A, Q1–Q6).

- **Goal** (Joni Factor, 17 Nov): let the scoring crew trust the skill enough to roll it out, with fewer reviewers and less time per review.
- **Scope decision (D1, Toby):** the skill traces mistakes *and* acts as a first-pass grader. It scores each question 1–3 and gives a Yes/No recommendation; the reviewer decides.
- **Stakeholders:**
  - Toby Young: owner of this rebuild
  - Gina Muan: AI team
  - Joni Factor: owns the hiring process and the exercise
  - Lisette Labbe: coordinates reviews
  - Jeremy White: built the original skill

## 2. Working rules (read before doing anything)

1. **Never commit or push without Toby's review.** Prepare changes and leave them uncommitted. Toby reviews, and either commits or asks for a commit.
2. **Candidate data never goes into git.** The repo is pushed to a shared, private GitHub remote. Submissions (even anonymised), the ID-to-name mapping, original downloads, form exports and run reports are all git-ignored.
3. **Anonymise by replacing, never emptying.**
   - `sub-NNN` for identity fields.
   - `[CANDIDATE]` for names in text.
   - `reviewer-NN` for reviewers.
   - "the candidate" for gendered pronouns.
   - Month-only dates.
   - Details: `notes/test-set-plan.md` §2a and §3.
4. **Scripts print counts only.** No one should need to open a candidate's sheet or see a name.
5. **Place names in the exercise data are not personal data.** Never alter them.
6. **Question codes:** Q1–Q6 are the exercise's questions; P1–P27 are the open questions in `notes/open-questions.md`.
7. **Grading runs never see the answers.** Seal the statements, verdicts and earlier results, and run each grading agent in an isolated folder outside the repo (`tests/skill-evals/README.md`).
8. **Staff names in `notes/` are acceptable for now** (Toby, 26 Nov), but not in `tests/` or the skill.
9. **Slack:** read only #excelassessment and the stakeholder group DM; never post. Open questions go into `notes/open-questions.md`.
10. **AI-use concern never changes scores or the recommendation (D7).**

## 3. Where things are

| Path | What | In git? |
|---|---|---|
| `excel-assessment-grading/` | **The skill** (what ships): `SKILL.md`, `references/` (`answer-key.md`, `exercise-instructions.md`), `scripts/` (`verify.py`, `xlsx_reader.py`, `dump.py`; standard library only) | Yes |
| `notes/brief.md` | What the skill must do and why; the defaults for open questions (§6) | Yes |
| `notes/knowledge-inventory.md` | Every item needed (K), decisions (D), conflicts (C) | Yes |
| `notes/open-questions.md` | Questions for Joni, Lisette, Jeremy, Allyson and Toby (P1–P27) | Yes |
| `notes/template-defects.md` | 9 defects in the candidate template (TD-1…TD-9), to send to Joni | Yes |
| `notes/test-set-plan.md` | How the test set was chosen and anonymised, and how results are judged | Yes |
| `notes/archive/` | Frozen source material: the original review and the Slack extracts | Yes |
| `resources/old-skill/` | Unmodified copy of the original skill, for reference | Yes |
| `resources/answer-key-2021-05-31.xlsx` | 2021 answer key ("DO NOT DISTRIBUTE"; ask Joni) | **No** |
| `templates/exercise-template-2026-08-24.xlsx` | Current candidate template (Drive link in README) | **No** |
| `tests/inputs/verdicts.csv` | Reviewer scores and anonymised comments for the 29 test submissions (19 + batch 2) | Yes |
| `tests/inputs/submissions/` | Anonymised `sub-101` to `sub-120` (no `sub-104`) | **No** |
| `tests/skill-evals/` | Test cases, run lists and the run procedure (`README.md`) | Yes |
| `tests/scripts/` | `anonymise_xlsx.py`, `build_test_set.py`, `prepare_isolated_runs.sh`, `seal_eval_answers.sh`, `post_run.py`, `evaluate.py` | Yes |
| `tests/results/` | Evaluation summaries (IDs and numbers only) | Yes |
| `tests/outputs/`, `tests/skill-evals-workspace/` | Per-run results and reports; they quote candidates' answers | **No** |
| `reports/` | Report drafts for analysts, mock-ups built from skill output, and the open questions for reviewers (`open-questions-for-reviewers.md`) | **No** |
| `private/` | Originals, `manifest.tsv`, `reviewers.tsv`, `staff.txt`, form export | **No**, on Toby's machine only |

**Someone without Toby's machine** won't have the git-ignored files. They need the template (Drive link in README), the 2021 key (from Joni), and the test submissions plus `private/` (from Toby, never via git).

## 4. Checklist

### Done (Stages 0–4, 26 Nov – 1 Dec)

- [x] **Stage 0, review and setup:**
  - reviewed the original skill;
  - gathered stakeholder input;
  - built the inventory and open questions;
  - verified the template and 2021 key (every number recomputes; 9 template defects found);
  - set up the repo.
- [x] **Stage 1, test set:** 19 anonymised submissions (9 Yes / 10 No; 13 working, 6 held back), covering every file route. `sub-104` was excluded as a score-entry error.
- [x] **Pre-skill audit:**
  - decide checks by file content (C11);
  - file provenance (C13);
  - older template (C14);
  - Sprint-only wording (C15);
  - verbatim instructions extracted.
- [x] **Stage 2, brief:** `notes/brief.md`.
- [x] **Stage 3, skill built:** answer key recomputed and corrected (C8, C15, 4b); scripts; `SKILL.md`, which passes skill-creator validation.
- [x] **Stage 4, evaluation** (summaries in `tests/results/`; every run after the first sealed and isolated):
  - Iteration 1 (quick, 6): AI use made score-neutral (D7); written answers in cells read.
  - Iteration 2 (full, 13): test statements 78/79 with the skill vs 43/79 without; Yes/No agreement 8/13 vs 6/13. Fixes to `verify.py` followed, and Q6 scoring was softened.
  - Iteration 3 (quick, 6): Q6 6/6 exact.
  - **Held-back check, once** (6 unseen):
    - Test statements 18/18 vs 6/18.
    - Yes/No 5/6 for both. The miss, sub-118, matched all six reviewer scores; the reviewer's No rests on writing quality (P26).
    - Scores within 1 point 35/36 for both. Not tuned on.
  - **Iteration 4, full run on the current skill** (13 working, 2 Dec): the reference numbers. Test statements 79/79 with the skill vs 39/79 without; Yes/No 7/13 for both; scores within 1 point 78/78 vs 76/78, exact 60/78 vs 58/78 (`tests/results/20261202-0857-working.md`).
  - **Current skill, all 19 submissions** (iteration 4 plus the held-back check): test statements 97/97 vs 45/97; Yes/No 12/19 for both; scores within 1 point 113/114 vs 111/114.
  - **Batch 2, 10 new submissions** (3 Dec; never used to develop the skill; `tests/results/20261203-1028-batch2.md`): test statements 30/30 vs 10/30; Yes/No 5/10 vs 6/10; scores within 1 point 59/60 vs 59/60, exact 39/60 vs 42/60. **All 29:** test statements 127/127 vs 55/127; Yes/No 17/29 vs 18/29; within 1 point 172/174 vs 170/174; exact 120/174 vs 121/174 (`tests/results/20261203-1028-all.md`). Of the skill's 12 Yes/No disagreements, 9 follow the rules awaiting answers (AI use 2, writing 4, percent change 3) and in 3 the skill was stricter

### Open

- [ ] **Decisions:** P26 (writing quality and Yes/No), D2 (fetch the instructions at run time), D6/P24 (anonymise before grading; where results go). The other P-questions wait on Joni (§5).
- [ ] **Stage 5, package and hand over:** build `excel-assessment-grading.skill`, update the README, do a final handover check.
- [ ] Send `notes/template-defects.md` to Joni (P19).
- [ ] Confirm the AI policy allows a skill that scores and recommends (P1). Don't roll out before this.
- [ ] *After consulting Jeremy and Joni:* add the 2 flagged AI-use cases (K11; permission granted, P17 resolved 2 Dec) and Jeremy's 3 hand-graded assessments (K10, P15), preferably from the candidates' original attachments (C13). Iterate on the working set only.
- [ ] Minor: `verify.py` assigns written answers to questions by position.
- [x] `verify.py` issues seen in batch 2 (fix on the working set, not on batch 2): template variant not detected when the instructions are in cells, not text boxes (sub-121); "Sprint rows only" reported when a Sprint filter was merely left switched on (sub-122); a Q4 value wrongly attributed to another market by coincidence (sub-129). The grading runs caught and corrected all three. **Fixed 3 Dec:** instructions read from cells too (also in `build_test_set.py`); Sprint-only judged on all rows, with a separate "filter left on" note; another market's value claimed only for markets in the candidate's own table. Checked on the 13 working submissions (no regressions; two more correct catches in sub-107) and by `tests/scripts/test_verify_fixes.py` (4 synthetic cases)
- [x] Two baseline runs in batch 2 briefly copied an image outside their folder (then deleted it). Tighten the run prompt in `tests/skill-evals/README.md`. **Fixed 3 Dec:** the run prompt now says extracted files go in `scratch/` and nothing goes anywhere else; `post_run.py --must-be-empty` flags any stray files
- [ ] Parked: sub-112 strictness.

## 5. Waiting on people (see `notes/open-questions.md`)

| Who | What | Questions |
|---|---|---|
| Toby | Internal AI policy for applicant assessment | P1 |
| Joni | Grading rulings: percent change (formula missing), Q6 "comparisons", Excel vs Google Sheets, work placement | P5, P6, P9, P21 |
| Joni | Model answers for 3a, 4a, an updated 4b and 5a; the 2023 answer guide | P11 |
| Jeremy | His 4 screenshots and 3 hand-graded assessments | P15 |
| Lisette | Keeping original emailed files | P9 |
| Toby / Joni | Does writing quality affect Yes/No? | P26 |

**Stakeholder sync:** planned for 30 Nov, delayed (no new date). It's the best chance to clear the grading rulings.

## 6. Things that will trip you up

- **Pushing to GitHub is blocked in Cowork.** Commits work; push from your own machine.
- **Many Slack "files" are Drive previews.** `file_content_unavailable` means: use the Drive link in the same message. The Drive connector can't download files over 10 MB, or from OneDrive.
- **What a file contains decides which checks can run** (C11). Never read missing pivots as hardcoding.
- **Test files may differ from what candidates sent** (C13): 12 of 19 came from Drive copies.
- **5 test submissions use an older template with no AI rule** (C14, `template_variant` column).
- **The scoring-form export contains candidate names and emails.** Read it only by column, or in a script that prints counts.
- **Short names collide with exercise data** (e.g. a three-letter name inside a city name). Use whole-word matching and ignore template text.
- **The subagent limit is 20 at a time.** A full run (13 × 2) needs two batches.

## 7. Prompt to resume in a new AI session

> I'm continuing the rebuild of the `excel-assessment-grading` Claude skill in this repository. Read `PLAN.md` first (§4 shows what's done and open), then `notes/brief.md`, `README.md`, `notes/open-questions.md` and, before any test run, `tests/skill-evals/README.md`. Follow the working rules in PLAN.md §2: in particular, never commit or push without my review, and never put candidate data in git. Ask me before making any decisions listed as open; until they're answered, use the defaults in brief §6.
