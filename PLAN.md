# PLAN: excel-assessment-grading rebuild

Handover checklist. Anyone picking this up, human or AI, should be able to continue from here. Last updated 10 December 2026. **The skill is built and tested on 30 submissions (Stages 0–4), packaged once for Gina (`dist/`), and the human reviewers answered the open questions on 9 Dec. Workstreams A (the two flags) and B (model answers) are built and tested (merged via `flags` and `model-answers`). Workstream C (HTML report plus JSON) is built and tested on branch `html-report`. D (AI-use cases) merged; G (final check on all 32, skill-only) done 10 Dec on branch `final-run`. Next: Jeremy's feedback on the model answers, a fresh hold-out set, then E (how-to and packaging) (`notes/build-plan.md`).**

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
6. **Question codes:** Q1–Q6 are the exercise's questions; P1–P28 are the open questions in `notes/open-questions.md`.
7. **Grading runs never see the answers.** Seal the statements, verdicts and earlier results, and run each grading agent in an isolated folder outside the repo (`tests/skill-evals/README.md`).
8. **Staff names in `notes/` are acceptable for now** (Toby, 26 Nov), but not in `tests/` or the skill.
9. **Slack:** read only #excelassessment and the stakeholder group DM; never post. Open questions go into `notes/open-questions.md`.
10. **AI-use concern never changes scores or the recommendation (D7).**

## 3. Where things are

| Path | What | In git? |
|---|---|---|
| `excel-assessment-grading/` | **The skill** (what ships): `SKILL.md`, `references/` (`answer-key.md`, `exercise-instructions.md`), `scripts/` (`verify.py`, `xlsx_reader.py`, `dump.py`; standard library only) | Yes |
| `notes/brief.md` | What the skill must do and why; the rules it follows now and the decided changes (§6) | Yes |
| `notes/knowledge-inventory.md` | Every item needed (K), decisions (D), conflicts (C) | Yes |
| `notes/build-plan.md` | How to build and test the changes decided on 9 Dec (workstreams A–G) | Yes |
| `notes/open-questions.md` | Open, deferred and decided questions (P1–P28) and their consequences | Yes |
| `notes/template-defects.md` | 9 defects in the candidate template (TD-1…TD-9), to send to Joni | Yes |
| `notes/test-set-plan.md` | How the test set was chosen and anonymised, and how results are judged | Yes |
| `notes/archive/` | Frozen source material: the original review and the Slack extracts | Yes |
| `resources/old-skill/` | Unmodified copy of the original skill, for reference | Yes |
| `resources/answer-key-2021-05-31.xlsx` | 2021 answer key ("DO NOT DISTRIBUTE"; ask Joni) | **No** |
| `templates/exercise-template-2026-08-24.xlsx` | Current candidate template (Drive link in README) | **No** |
| `tests/inputs/verdicts.csv` | Reviewer scores and anonymised comments for the 30 test submissions (19 + batch 2 + sub-131) | Yes |
| `tests/inputs/submissions/` | Anonymised `sub-101` to `sub-131` (no `sub-104`) | **No** |
| `tests/skill-evals/` | Test cases, run lists and the run procedure (`README.md`) | Yes |
| `tests/scripts/` | `anonymise_xlsx.py`, `build_test_set.py`, `prepare_isolated_runs.sh`, `seal_eval_answers.sh`, `post_run.py`, `evaluate.py` | Yes |
| `tests/results/` | Evaluation summaries (IDs and numbers only) | Yes |
| `tests/outputs/`, `tests/skill-evals-workspace/` | Per-run results and reports; they quote candidates' answers | **No** |
| `reports/` | Report drafts for analysts, mock-ups built from skill output, and the open questions for reviewers (`open-questions-for-reviewers.md`) | **No** |
| `private/` | Originals, `manifest.tsv`, `reviewers.tsv`, `staff.txt`, form export | **No**, on Toby's machine only |
| `dist/` | Packaged skill builds (`excel-assessment-grading.skill`); contain the answer key, so internal only | **No** |

**Someone without Toby's machine** won't have the git-ignored files. They need the template (Drive link in README), the 2021 key (from Joni), and the test submissions plus `private/` (from Toby, never via git).

## 4. Checklist

### Done (Stages 0–4, 26 Nov – 9 Dec)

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

**Decided on 9 Dec, to build.** The full build plan, with order, tests and acceptance criteria, is in `notes/build-plan.md`; details in `notes/open-questions.md` §2 and `notes/brief.md` §6:

- [x] **Workstream A, written-answers flag and AI scale (P26), done 10 Dec:** an "attention to detail in written answers" flag (low / medium / high, with where and why), at the top of the report when medium or high; the Yes/No stays on the work; writing no longer a tiebreaker. Per Jeremy's note: bullets, shorthand and isolated typos don't count; flag nonsensical or illogical answers, contradictions with the candidate's own numbers, pasted answers and repeated significant mistakes; never judge English proficiency. Move the AI-use flag to the same low / medium / high scale; never state certainty. For both flags, every signal gives its location (question; sheet and cell or text box) and an exact quote, so the reviewer can check the examples. **Built 10 Dec (branch `flags`); quick sealed run, iteration 5** (6 working submissions): test statements 55/55 with the skill vs 25/55 without; both flags present in every report with locations and quotes; no statements of certainty; Yes/No unchanged on all 6; two scores moved by one point (sub-103 Q4 2→1, now matching the reviewer; sub-107 Q6 2→1). The written-answers flag came out medium on 5 of 6, mostly for a single slip in 5a, so the levels were tightened (low = nothing or one isolated slip; medium = two or more clear problems or one serious one; high = across most answers). **Re-check, iteration 5b** (same 6, with the skill only): medium on 3 of 6 (sub-105, 107, 110, each with two or more clear problems); sub-103 and sub-120 now low with the slip noted; all shared checks pass; Yes/No unchanged. The two one-point score moves seen in iteration 5 went back to their iteration 4 values, so they were run-to-run variation, not an effect of the change
- [x] **Workstream B, model answers (P11), done 10 Dec:** download the 2021 key from #excelassessment and confirm it matches the local copy; distill its model answers and draft the missing ones (3a, 4a, updated 4b, 5a data sets) for human review; add the approved ones to `references/answer-key.md`. **10 Dec:** key confirmed identical to the Slack copy; model answers drafted, approved by Toby (provisional, Jeremy reviewing) and added as `references/model-answers.md`. **B6 done (iteration 6, 7 working submissions incl. sub-131):** test statements 64/64 with the skill vs 28/64 without; scores and Yes/No identical to iteration 5b on all 6 repeat submissions, so the model answers caused no new marking-down; sub-131 graded for the first time (hidden-row cause of the nationwide Q2/Q6 found; Q3–Q5 correct; 3b/4b/5a pasted text flagged medium with locations; Yes, as the reviewer). The written-answers flag changed level on 2 of 6 between runs (sub-103 low→medium, sub-107 medium→low), more evidence for the repeat-run test
- [x] **Workstream C, return the result as files (P27, revised 10 Dec):** an HTML report laid out like the scoring form ("For the scoring form" first, then the flags and details) plus the JSON result, via a new `scripts/render_report.py`; the reviewer fills in the form. Nothing is written to the responses sheet (the earlier plan and the questions for Lisette are retired). Details in `notes/build-plan.md` §C. **10 Dec:** C1–C3 built (`scripts/render_report.py`; `SKILL.md` step 9 and a "Files for the reviewer" section); C4 tests next. **Done 10 Dec:** renderer tests 15/15; skill-only runs (iterations 7 and 7b): both files every time, HTML well formed, no candidate names; both concern lines ("AI-use concern", "Written answers, attention-to-detail concern") always open the report and the HTML, coloured by level, each with a one-sentence summary; the full JSON block is always last.
- [x] **Re-test, workstream G (10 Dec, iteration 9):** one sealed, skill-only run on all 32 submissions (Toby: "Do not run without the skill"). Report checks 242/244 (shared 192/192; case statements 50/52: sub-131 gives no 5a location in the written-answers flag, and sub-152 again lists missing workings as an AI signal, P28). Scores: 128/192 exact (67%), 189/192 within one point (98%); Yes/No 19/32 (59%). On the 29 earlier submissions: 121 vs 120/174 exact, 171 vs 172 within one point, 18 vs 17/29 Yes/No, so in line with the previous version. Of the 13 Yes/No differences, 7 are left to the reviewer by design (AI use 4, writing quality 2, percentage-point change TD-1 1) and 6 are borderline judgement calls (3 each way). All 15 clear-cut submissions (Fail, Strong, Top) match. The AI-use concern was medium on all 4 submissions where reviewers suspected AI (7 medium overall, none high). One-page report for the analysts: `reports/report-excel-skill-final-check.md` / `.docx` (git-ignored). The no-skill comparison was not repeated.
- [ ] **Two failed checks from G (iteration 9), to come back to before the new hold-out run.** Fixes made 11 Dec on branch `check-fixes`; **tested 11 Dec (iteration 10, sealed, skill-only: sub-131, 152, 151, 117, 121, 128):** shared checks 36/36, case statements 13/13; sub-152 now No (the reviewer's verdict), the other five keep their Yes/No and scores; sub-121's AI-use concern came out high (medium in G), run-to-run variation. Fixes: (1) `SKILL.md` now asks for the location of every copy of pasted text, with each flag complete on its own; (2) P28 kept as it is and sub-152's case statement reworded; and, Toby's decision, "no workings anywhere" is now a "usually No" (scores unchanged; of the 32 test submissions only sub-152 has no workings). Original notes:
  1. **sub-131:** the written-answers flag gives cell locations for 3b and 4b but not 5a; the 5a location appears only in the AI-use section. Proposed fix: one line in `SKILL.md` saying every signal in each flag carries its own location, even if the other flag already gives it.
  2. **sub-152:** missing workings (no formulas, pivots or calculations) are listed as an AI-use signal; the case statement expects them treated only as an instruction-following problem. Needs Toby's decision on P28 (should missing workings ever count towards the AI-use concern?); then either change the skill or the case statement.
  Neither changed a score or a Yes/No.
- [ ] **Next test set:** after Jeremy's feedback on the model answers, consolidate the 32 into one suite and download about 24 fresh hold-out submissions across groups, ideally from a fresh scoring-form export.

**Other open items:**

- [x] **Workstream D, AI-use cases (10 Dec):** `sub-151` (Aug 2026, spotted) and `sub-152` (Dec 2025, suspected) added as group `ai_use` (`tests/skill-evals/ai-use.txt`; Drive copies, since the Slack files were a preview and 0 bytes). **Run 10 Dec (iteration 8, skill-only):** both reports rate the AI-use concern MEDIUM with located, quoted examples and no statements of certainty; scores and Yes/No rest on the work alone (sub-151: 3,3,3,3,3,3 Yes; sub-152: 3,3,3,3,3,1 Yes; the human reviewers said No for both). Statements 17/18: sub-152 lists its missing workings among the AI signals (together with other signs the file was generated by a script), where the case statement expected them treated only as an instruction-following problem. Also seen: `verify.py` missed sub-152's written answers, typed into plain cells on a rebuilt Answers tab with no question labels; the run read them by hand. Open: should missing workings ever count as an AI signal (P28)?
- [ ] **Stage 5, hand over:** write a short how-to for reviewers; update the README; final handover check. (The package itself was built once, 4 Dec, in `dist/`; rebuild it after the changes.)
- [ ] Send `notes/template-defects.md` to Joni (P19, Toby's action).
- [ ] Toby: add a link to the AI-policy confirmation in K16.
- [ ] Deferred until human reviewers have tried the skill: P5, P6, P9, P21, P24 (keep the current behaviour). Jeremy's 3 hand-graded assessments (P15): Toby to ask again.
- [x] **Test runs (10 Dec):** routine runs are now skill-only (`prepare_isolated_runs.sh --skill-only`), compared with the human reviewers and the previous skill version. Runs without the skill only at milestones: the final check in workstream G, or a change of Claude model.
- [ ] Optional: a repeat-run test (the same submissions graded several times) to measure run-to-run consistency. Iterations 5 and 5b showed some variation already (about one point on a borderline question, or one flag level), so this is worth doing in workstream G.
- [x] Added `sub-131` to the working set (10 Dec): the submission most likely graded in the 18 Aug reviewer demo (reviewer 3, 3, 3, 2, 3, 3, Yes). A filter applied by hiding rows made Q2 and Q6's baseline nationwide; 3b, 4b and 5a are pasted text, the first real case for the written-answers flag. The working set is now 14 (`full.txt`); the iteration 4 reference numbers cover the first 13.
- [ ] When human reviewers try the skill, show `sub-105` as an example of a judgement difference: the concepts are right, but an unrefreshed pivot cache kept the client scope out of Q2–Q6 unnoticed. The reviewer said Yes ("trainable"); the skill says borderline No (missed sanity checks). It's a useful case for agreeing how much sanity checking should weigh.
- [x] Minor: `verify.py` assigned written answers to questions by position. **Fixed 10 Dec (workstream A):** each answer goes to the nearest prompt (same column preferred when prompts sit side by side; an answer up to 3 rows above its prompt counts), with its location.
- [x] `verify.py` issues seen in batch 2: fixed 3 Dec (template variant from cells; Sprint-only judged on all rows with a "filter left on" note; another market's value only for markets in the candidate's own table). Checked on the 13 working submissions and by `tests/scripts/test_verify_fixes.py`.
- [x] Test-run isolation: fixed 3 Dec (run prompt; `post_run.py --must-be-empty`).
- [ ] Parked: sub-112 strictness.

## 5. Waiting on people (see `notes/open-questions.md`)

| Who | What | Questions |
|---|---|---|
| Toby | Send the template defects to Joni; add the AI-policy link to K16 | P19, K16 |
| Jeremy | His 4 screenshots and 3 hand-graded assessments (Toby to ask again) | P15 |
| Human reviewers | Try the skill; then revisit the deferred questions | P5, P6, P9, P21, P24 |

**Stakeholder sync:** held (answers recorded on 9 Dec).

## 6. Things that will trip you up

- **Pushing to GitHub is blocked in Cowork.** Commits work; push from your own machine.
- **Many Slack "files" are Drive previews.** `file_content_unavailable` means: use the Drive link in the same message. The Drive connector can't download files over 10 MB, or from OneDrive.
- **What a file contains decides which checks can run** (C11). Never read missing pivots as hardcoding.
- **Test files may differ from what candidates sent** (C13): 12 of 19 came from Drive copies.
- **5 test submissions use an older template with no AI rule** (C14, `template_variant` column).
- **The scoring-form export contains candidate names and emails.** Read it only by column, or in a script that prints counts.
- **Short names collide with exercise data** (e.g. a three-letter name inside a city name). Use whole-word matching and ignore template text.
- **The subagent limit is 20 at a time.** A full run (14 × 2) needs two batches.

## 7. Prompt to resume in a new AI session

> I'm continuing the rebuild of the `excel-assessment-grading` Claude skill in this repository. Read `PLAN.md` first (§4 shows what's done and open), then `notes/brief.md`, `README.md`, `notes/open-questions.md` and, before any test run, `tests/skill-evals/README.md`. Follow the working rules in PLAN.md §2: in particular, never commit or push without my review, and never put candidate data in git. Ask me before making any decisions listed as open; the rules the skill follows now, and the decided changes, are in brief §6.
