# PLAN: excel-assessment-grading rebuild

Handover checklist. Anyone picking this up, human or AI, should be able to continue from here. Last updated 1 December 2026. **Stage 2 (rebuild brief) drafted on branch `brief`, awaiting Toby's review.**

## 1. What this project is

We're rebuilding the `excel-assessment-grading` Claude skill. It grades Opensignal Market Research Analyst candidates' Excel take-home exercise (Part A, Q1–Q6).

- **Goal** (Joni Factor, 17 Nov): let the scoring crew trust the skill enough to roll it out, cutting the number of reviewers and the time per review.
- **Scope decision (D1, Toby):** the new skill traces mistakes, as the original does, *and* acts as a first-pass grader that scores each question 1–3 and gives a Yes/No recommendation. The reviewer makes the final decision.
- **Stakeholders:**
  - Toby Young: owner of this rebuild
  - Gina Muan: AI team
  - Joni Factor: owns the hiring process and the exercise
  - Lisette Labbe: coordinates reviews
  - Jeremy White: built the original skill

## 2. Working rules (read before doing anything)

1. **Never commit or push without Toby's review.** Prepare changes and leave them uncommitted; Toby reviews and commits.
2. **Candidate data never goes into git.** The repo is pushed to a shared, private GitHub remote. Submissions (even anonymised), the ID-to-name mapping, original downloads and form exports are all git-ignored.
3. **Anonymise by replacing, never emptying.**
   - Identity fields become the submission ID (`sub-NNN`).
   - Candidate names in text become `[CANDIDATE]`.
   - Reviewers become `reviewer-NN`.
   - Gendered pronouns become "the candidate".
   - Dates are month-only.
   - Details: `notes/test-set-plan.md` §2a and §3.
4. **Scripts print counts only.** No one should need to open a candidate's sheet or see a name to anonymise it.
5. **Place names in the exercise data are not personal data.** They're exercise content; never alter them.
6. **Question codes:** Q1–Q6 are the exercise's questions; P1–P25 are the open questions in `notes/open-questions.md` (renamed from Q1–Q25 on 1 Dec).
7. **Grading runs never see the answers.** For every skill test run, seal the test statements, verdicts and earlier results, and run each grading agent in an isolated folder outside the repo (procedure: `tests/skill-evals/README.md`).
8. **Staff names in `notes/` are acceptable for now** (Toby, 26 Nov). They're not acceptable in `tests/` or the skill.

## 3. Where things are

| Path | What | In git? |
|---|---|---|
| `PLAN.md` | This file | Yes |
| `README.md` | Layout, data rules, how to anonymise and rebuild the test set | Yes |
| `excel-assessment-grading/` | **The new skill** (what ships). No `SKILL.md` yet; `references/` holds `exercise-instructions.md` and `answer-key.md`; `scripts/` holds `xlsx_reader.py`, `verify.py` and `dump.py` | Yes |
| `resources/old-skill/excel-assessment-grading/` | Unmodified copy of the original skill, for reference | Yes |
| `resources/answer-key-2021-05-31.xlsx` | 2021 answer key ("DO NOT DISTRIBUTE"; ask Joni for a copy) | **No** |
| `templates/exercise-template-2026-08-24.xlsx` | Current candidate template (Drive link in README) | **No** |
| `tests/inputs/verdicts.csv` | Reviewer scores and anonymised comments for the 19 test submissions | Yes |
| `tests/inputs/submissions/` | Anonymised `sub-101` to `sub-120` (no `sub-104`) | **No** |
| `tests/scripts/` | `survey_xlsx.py`, `anonymise_xlsx.py`, `select_test_set.py`, `build_test_set.py`, `evaluate.py` | Yes |
| `tests/outputs/` | The skill's structured result per submission (`<id>.json`); may quote candidates' answers | **No** |
| `tests/results/` | Evaluation summaries from `evaluate.py --save` (IDs and numbers only) | Yes |
| `private/` | Originals, `manifest.tsv` (ID ↔ form row ↔ candidate), `excluded.tsv`, `reviewers.tsv`, `staff.txt`, form export, `selection.csv` | **No**, on Toby's machine only |
| `notes/brief.md` | **The rebuild brief: the single reference for Stage 3** | Yes |
| `notes/knowledge-inventory.md` | Every item needed (K), decisions (D), conflicts (C) | Yes |
| `notes/open-questions.md` | Questions for Joni, Lisette, Jeremy, Allyson and Toby (P1–P25) | Yes |
| `notes/output-spec.md` | Draft of the skill's report and structured result, used for evaluation | Yes |
| `notes/template-defects.md` | 9 defects in the candidate template (TD-1…TD-9), to report to Joni | Yes |
| `notes/test-set-plan.md` | Form statistics, sampling plan, anonymisation procedure, test set as built, file-route finding | Yes |
| `notes/archive/` | Toby's original review of the old skill (`excel-assessment-grading-review.md`), and the Slack extracts (stakeholder replies, #excelassessment channel history) | Yes |

**Someone without Toby's machine** won't have the git-ignored files. They need:

- the template, from the Drive link in the README;
- the 2021 key, from Joni;
- the test submissions and `private/`, from Toby (never via git).

## 4. Checklist

### Stage 0: Review and setup ✅

- [x] Review the original skill (now `notes/archive/excel-assessment-grading-review.md`)
- [x] Gather stakeholder input from Slack (`notes/archive/`)
- [x] Build the knowledge inventory, conflicts log and open questions
- [x] Download and compare the template and the 2021 key. Every number recomputes; nine template defects were found, including a **missing percent-change formula**
- [x] Read the scoring-form header: each question is scored 1–3, plus a Yes/No recommendation
- [x] Set up the repo layout, `.gitignore` and README; private GitHub remote `toby-young-os/excel-assessment-grading-skill`

### Stage 1: Test set ✅ (branch `test-set`)

- [x] Agree the sampling plan (unequal by group, max 2 per reviewer, about 6 held back)
- [x] Write and test the survey and anonymiser scripts (trial on 6 files, all PASS)
- [x] Select, download, anonymise and verify the test set: **19 submissions** (9 Yes / 10 No, 6 held back), covering every file route
- [x] Code the reviewers, replace pronouns, use month-only dates; full rescan of `tests/` clean
- [x] Copy the original skill to `resources/old-skill/`
- [x] Toby: push `test-set` and merge it into `main` (PR #1, 30 Nov); branch deleted
- [ ] *Later, after consulting Jeremy and Joni:* add the 2 flagged AI-use cases (one spotted, one suspected; K11, P17) and Jeremy's 3 hand-graded assessments (K10, P15). Prefer the candidates' original attachments (C13)

### Pre-skill audit ✅ (30 Nov, merged in PR #2)

- [x] Audit the whole repo for inconsistencies and omissions
- [x] Correct the file-route finding: decide check by check from what the file contains (C11); record file provenance (C13), the older template (C14, new `template_variant` column in `verdicts.csv`) and the Sprint-only wording in the old key (C15)
- [x] Extract the verbatim instructions to `excel-assessment-grading/references/exercise-instructions.md`
- [x] Draft the output spec (`notes/output-spec.md`); write `tests/scripts/evaluate.py`; git-ignore `tests/outputs/`; add `tests/results/`
- [x] Record how results will be judged given noisy reviewer scores (`test-set-plan.md` §2b, P25)
- [x] Fix stale and contradictory statements; rename the template defects TD-1…TD-9; put the codes in order
- [x] Toby: review, commit, push and merge `audit-fixes` (PR #2, 30 Nov); branch deleted
- [x] Recheck after merge: `main` matches GitHub, no candidate data tracked, scripts compile, local-only inputs present

### Stage 2: Rebuild brief (drafted 1 Dec, awaiting review)

- [x] Create a branch (`brief`)
- [x] Write `notes/brief.md`, one document:
  - your review as the structure;
  - the Slack material and the reference findings;
  - links to the conflicts (C1–C15) and decisions (D1–D6);
  - Joni's weighting of the competencies (`notes/archive/excel-assessment-slack-responses.md` §8);
  - the file-check requirement (C11, as corrected 30 Nov), file provenance (C13), the older template (C14) and the Sprint-only wording (C15);
  - the output spec (`notes/output-spec.md`)
- [x] Don't inherit statements from the review that are now superseded (brief §8): "the skill gives no score" (D1); "a Part B exists" (K5); gap 6 (C9); the installed path `/mnt/skills/plugins/...`; its §8 prompt (use PLAN §7 instead)
- [x] Reframe the review's gap 6: Q2 has no answer cells; check the Workbook 2 values (C9; brief §6.2)
- [x] Move `notes/excel-assessment-grading-review.md` to `notes/archive/` (decision D5), unchanged
- [x] Set a default for each open question until it's answered (brief §9)
- [ ] Toby reviews, commits, pushes and merges `brief`

### Stage 3: Rebuild the skill

Follow `notes/brief.md` §11 (build sequence).

- [ ] Use the `skill-creator` skill; keep the name `excel-assessment-grading`
- [ ] `references/`:
  - [x] a rebuilt `answer-key.md` (1 Dec, branch `stage3`): every figure recomputed from the template by `tests/scripts/verify_answer_key.py`, with the C8, C15 and 4b corrections; awaiting review
  - [x] the exact exercise instructions (`references/exercise-instructions.md`, done 30 Nov). D2 can still decide to also fetch the live template at run time
  - reword the client scope (C15): client = Sprint; data = all carriers
- [x] `scripts/` (1 Dec, branch `stage3`; standard library only, tested on the 13 working submissions; awaiting review):
  - `xlsx_reader.py`: reads the file with a real XML parser, never re-saves it (cells, hidden rows, filters, text boxes, charts with cached values, chart pictures, pivots and their caches, Excel tables, properties, Google markers)
  - `verify.py`: recomputes every answer from the candidate's own data and checks Q1–Q6, charts (with cell fallback when a chart stores no values), Q2/Q6 workings, pivots, formulas, written answers, file checks and template variant (C11, C14); lists what couldn't be checked. Diagnoses common mistakes (Sprint-only filter, missing population filter, wrong unit, wrong share definitions, values belonging to another market, the formula used on the candidate's own values)
  - `dump.py`: a readable text dump (answers tab in full; large tabs summarised)
- [x] `SKILL.md` (1 Dec, branch `stage3`; 262 lines; passes skill-creator validation; awaiting review): workflow, file-content rules (C11, C14), template-defect defaults (brief §9), error rules, scoring guide per question, written answers, Q6, AI-use flags, recommendation, report format and the structured JSON result from `notes/output-spec.md`
- [ ] Decide D2 (fetch the instructions at run time, or build them in) and D6 (anonymise before grading)

### Stage 4: Evaluate

- [x] Quick run, iteration 1 (1 Dec; 6 submissions, with and without the skill): test statements 36/36 with vs 18/36 without; Yes/No agreement with reviewers 4/6 vs 3/6; scores within 1 point 36/36 vs 35/36. Toby reviewed with no comments. Changes since: AI-use concern never affects scores or recommendation (D7); `verify.py` reads written answers typed into cells and no longer matches sentences as market names
- [x] Full run, iteration 2 (1 Dec; 13 submissions; answers sealed and runs isolated): test statements 78/79 with vs 43/79 without; Yes/No agreement 8/13 vs 6/13; scores within 1 point 76/78 vs 74/78 (summary in `tests/results/`). Fixes since: `verify.py` (strict wrong-definition and other-market matching, hidden-row hint, misspelled headers, Jul/Aug swap, softer Sprint-only wording, flat-20% scope, tighter tolerance), Q6 scoring softened (judge the comparison, not inherited numbers; NY SubRegion = 2), sub-101 test statement corrected
- [ ] Run `tests/scripts/evaluate.py --set working`: agreement per group and per question at three tolerances, plus a list for human review (`test-set-plan.md` §2b)
- [ ] Decide P25 (re-check reviewer scores before the final run)
- [x] Quick run, iteration 3 (1 Dec; 6 submissions, sealed and isolated): Q6 6/6 exact; summary in `tests/results/`
- [x] Held-back check, once (1 Dec; 6 unseen submissions, sealed and isolated): test statements 18/18 with vs 6/18 without; Yes/No agreement 5/6 for both (the miss, sub-118, has all six scores matching the reviewer; the reviewer's No rests on writing quality, see P26); scores within 1 point 35/36 vs 35/36, exact 21/36 vs 21/36. Not tuned on (summary `tests/results/20261201-1251-held-back.md`)

### Stage 5: Package and hand over

- [ ] Package `excel-assessment-grading.skill`; update the README
- [ ] Send `notes/template-defects.md` to Joni (P19)
- [ ] Confirm the AI policy allows a skill that scores and recommends (P1)

## 5. Waiting on people (see `notes/open-questions.md`)

| Who | What | Questions |
|---|---|---|
| Toby | Internal AI policy for applicant assessment | P1 |
| Joni | Grading rulings: percent change (formula missing), Q6 "comparisons", Sprint-only cascade, no work shown, Excel vs Google Sheets, work placement | P5–P9, P21, P22 |
| Joni | Model answers for 3a, 4a, an updated 4b and 5a; what a score of 2 means; success measures; the 57% vs "30% pass" question | P2, P11, P12, P23 |
| Jeremy | His 4 screenshots and 3 hand-graded assessments | P15 |
| Lisette / Nizar | Permission to use the AI-use cases; a shared folder of submissions; keeping original emailed files | P9, P14, P17 |
| Joni | Use of the "Hired" tab; older form responses | P13, P20 |
| Toby / Joni | Re-check the reviewer scores on the 19 test submissions? | P25 |

**Stakeholder sync:** planned for Monday 30 Nov, **now delayed** (no new date yet). It's the best chance to clear the grading rulings and get the missing materials. Jeremy is free from midday only.

## 6. Things that will trip you up

- **Pushing to GitHub is blocked in Cowork.** Commits work; push from a terminal on your own machine.
- **Many Slack "files" are Drive previews, not uploads.** `file_content_unavailable` means: use the Drive link in the same Slack message.
- **The Drive connector can't download files over 10 MB.** OneDrive links can't be downloaded at all.
- **What a file contains decides which checks can run** (C11). Routes don't have fixed profiles: Google exports can contain pivot definitions, native Excel files often lack pivot data (only 3 of 19 test files have it), and some charts exist only as pictures. The skill must decide check by check, report what it couldn't check, and never read missing pivots as hardcoding.
- **Test files may differ from what candidates sent** (C13): 12 of 19 came from Drive copies.
- **5 test submissions used an older template with no AI rule** (C14, `template_variant` column). Don't count AI use as an instruction breach for them.
- **The scoring-form export contains candidate names and emails.** Only ever read it by column, or inside a script that prints counts.
- **Short names collide with exercise data** (e.g. a three-letter first name inside a city name). Use whole-word matching and ignore template text.

## 7. Prompt to resume in a new AI session

> I'm continuing the rebuild of the `excel-assessment-grading` Claude skill in this repository. Read `PLAN.md` first (§4 shows the current stage), then `notes/brief.md` (the single reference for building the skill), `README.md`, `notes/knowledge-inventory.md` and `notes/open-questions.md`. Follow the working rules in PLAN.md §2: in particular, never commit or push without my review, and never put candidate data in git. Ask me before making any decisions listed as open; until they're answered, use the defaults in brief §9.
