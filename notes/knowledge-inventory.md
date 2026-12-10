# Knowledge inventory: excel-assessment-grading rebuild

Working file. Lists everything the rebuild needs, where it is, and who owns it. It feeds `brief.md` and the stakeholder sync agenda. Started 26 November 2026; condensed 1 December after the skill was built and tested.

**Status key:** Have = readable now · Linked = location known, not yet pulled · Missing = location unknown or not yet provided · Decision = needs a team call, not a document

**Gap and question codes:** G1 to G9 are the gaps in `notes/archive/excel-assessment-grading-review.md` section 2. P1 to P27 are the open questions in `notes/open-questions.md`; Q1 to Q6 always mean the exercise's questions. OQ1 to OQ6 are the open questions in `notes/archive/excelassessment-channel-extract.md` Part 4.

---

## 1. Inventory

### Exercise and answer materials

| # | Item | Status | Location | Owner | Covers | PII |
|---|---|---|---|---|---|---|
| K1 | Exercise template, all tabs (Welcome, Resources, Instructions (New), Answers (New), cma_lkup, Monthly Data, Workbook 1 to 6) | **Have** | `templates/exercise-template-2026-08-24.xlsx`, from [Google Drive](https://docs.google.com/spreadsheets/d/12blUDiUeMe8I7Bd33Tzxb0T3BQjKnpoX/edit?gid=684559432#gid=684559432) (last modified by Joni 24 Aug 2026). Instruction text is in text boxes, not cells | Joni | G1, G7, G8 · OQ1, OQ2, OQ5 | No |
| K2 | 2021 answer key workbook (`New Excel Exercise (Answer Key) - 05 31 2021 (11).xlsx`) | **Have** | `resources/answer-key-2021-05-31.xlsx` (from Slack file `F066XEAM62U`, pinned in #excelassessment ([message](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1700227496156819)); not found in Drive). Raw data identical to K1; all answers recompute correctly. Contains model answers (see K4) and Q2/Q6 reference charts | Joni | OQ4 · checks the skill's `answer-key.md` | No |
| K3 | Original skill (SKILL.md, answer-key.md, scripts) | Have | `resources/old-skill/excel-assessment-grading/` (unmodified copy, committed); [claude.ai skill link](https://claude.ai/customize/skills/id/plugin_01ERPJJXbMf5o1nmGbB5hTLk) | Jeremy | Salvage list (review §6) | No |
| K4 | Model answers for written questions 3a, 3b, 4a, 4b, 5a | **Decided (9 Dec, P11)**: distill from K2 and draft the missing ones | K2 has one-line answers for 3b, 4b and 5a, plus Q6 commentary. Gaps: none for 3a or 4a; 4b answers the old "worse" wording; 5a doesn't cover extra data sets; Q6 commentary has the % direction wrong. Joni said "Pulling this now" (25 Nov) | Joni | G4 | No |
| K5 | Part B of the exercise | Probably dropped | The current template has no Part B tab. The 2021 key labels its tabs "Part A - …", so Part B likely existed once. Confirm | Joni | G8 | No |

### Scoring and calibration

| # | Item | Status | Location | Owner | Covers | PII |
|---|---|---|---|---|---|---|
| K6 | Current scoring form (questions and scale) | **Mostly have** (via the K7 header row): each of Q1–Q6 scored "1 - no, 3 - perfect" with a comment prompt (Q1 filter, Q2 win share chart, Q3 win share calculation, Q4 percent change calculation, Q5 and Q6 general); then a Yes/No on moving to a phone screen plus free comments. What a 2 means is not defined. The form itself wasn't found in Drive | [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSd5QQHrIgKPrviZmGeDkhH3uW5dLM2bTVTd3XPNmEQeXhmDXg/viewform) (shared form since Nov 2025) | Lisette | G2 · OQ3 | No |
| K7 | Scoring form responses (240 evaluations, "Form Responses 1") | **Have (private)**. The export is at `private/form-responses-2026-11-26.xlsx` (git-ignored). It has only been read through scripts that print counts, IDs and anonymised comments: used for the statistics and the test-set selection. Tabs: Form Responses 1 (24 cols × 341 rows), Pivot Table 2, **Hired** (possibly hiring outcomes; not opened) | [Excel Eval Form Template (Responses)](https://docs.google.com/spreadsheets/d/1am5Qh_fJK1nR0wHhAiWCmp94jPQhqYwKYY05Yv0s1Rs/edit?gid=1987702786#gid=1987702786) | Joni | G3, G5 | **Yes** |
| K8 | Older per-candidate form responses (2023 to about Oct 2025) | Missing | Separate response sheets, not located | Joni | G3 | **Yes** |
| K9 | Past submissions | Linked; **19 used** | Linked or attached in each #excelassessment request; no shared folder confirmed. 19 downloaded, anonymised and in the test set (K22); originals in `private/originals/` | Lisette | G3, G9 | **Yes** |
| K10 | Jeremy's 4 screenshots (output format and 3 hand-graded comparisons) | Missing; deferred (9 Dec): Toby to ask Jeremy again (P15) | Forwarded into the group DM on 17 Nov; images can't be read | Jeremy | G3 · baseline for the current skill | Possibly |
| K11 | Confirmed or suspected AI-use submissions | Linked | [Aug 2026 thread](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1786453594888009), [Dec 2025 thread](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1765980543812219) | Lisette | G5 | **Yes** |

### Context

| # | Item | Status | Location | Owner | Covers | PII |
|---|---|---|---|---|---|---|
| K12 | How reviewers weigh the competencies | Have | Joni, group DM 25 Nov (`notes/archive/excel-assessment-slack-responses.md` §8) | Joni | G2 | No |
| K13 | Project goal and success measure | Have (partly) | Joni, group DM 17 Nov: under 30% pass, aim for fewer reviewers and less time, and confidence to roll out to scorers | Joni | Scope | No |
| K14 | How often the exercise changes | Have | Group DM 24 Nov: questions unchanged for 10+ years, instructions slightly reworded since the 2021 key, no changes in at least a year | Joni, Jeremy, Lisette | G7 | No |
| K15 | Role context: seniority, time allowed | Missing | No time limit found in the K1 instruction text | Joni | G2 | No |
| K16 | AI-use confirmation for grading applicants | **Confirmed (Toby, 9 Dec)** | Using AI to score and recommend is OK, with the human reviewer always following through on the AI response. Link: *to be added by Toby* | Toby | Scope | No |
| K17 | Reviewer training material (Allyson's demo, Aug 2026) | **None recorded** | Live Google Meet screen shares on 17 Aug (Allyson) and 18 Aug (Nizar), not recorded; no written guide. Training is by pairing. The submission likely graded on 18 Aug is now test case `sub-131` (working set, 10 Dec) | Allyson | G3 | Submission: yes |
| K18 | Gina's request sheet (AI Training Workshop Requests) | Linked | [Google Sheet](https://docs.google.com/spreadsheets/d/1dh7KH5LvTy7oXUUmx0VFAPd24eeI6nwLpR_0X247RbM/edit?gid=458942398#gid=458942398) | Gina | Scope (low priority) | No |
| K19 | Template defects list | Have | `template-defects.md` (9 defects; to report to Joni) | Toby | G1, G7 | No |
| K20 | Form response statistics, sampling plan, anonymisation procedure and trial results | Have | `test-set-plan.md` | Toby | G3, G5, G9 | No |
| K21 | Anonymisation script | Have | `tests/scripts/anonymise_xlsx.py` (the survey script was removed 1 Dec; in git history) | Toby | G9 | No |
| K22 | Test set (30 submissions: 19 + batch 2 of 10, added 3 Dec, + sub-131, added 10 Dec) and verdicts | **Have** | `tests/inputs/verdicts.csv` (reviewers coded, pronouns replaced); anonymised files in `tests/inputs/submissions/` (git-ignored); built 26 Nov, all 19 PASS. The one "low score but Yes" case was removed as an outlier (score-entry error) (`test-set-plan.md` §2a). AI-use cases (K11) and Jeremy's three (K10) to be added after consulting Jeremy and Joni | Toby | G3, G9 | Submissions: anonymised |
| K23 | Verbatim exercise instructions | **Have** | `excel-assessment-grading/references/exercise-instructions.md` (extracted 30 Nov from K1; committed with Toby's approval) | Toby | G1 | No |
| K24 | Skill output format | **Have** | The report sections and JSON block in `excel-assessment-grading/SKILL.md` (the draft spec was folded in and removed 1 Dec) | Toby | Stage 3, 4 | No |
| K25 | Evaluation scripts | **Have** | `tests/scripts/post_run.py`, `tests/scripts/evaluate.py`; summaries in `tests/results/` | Toby | G9 | No |
| K26 | Rebuild brief | **Have** | `notes/brief.md`: what the skill must do and the defaults for open questions | Toby | All gaps | No |

### Decisions (not documents)

| # | Decision | Depends on | Who decides |
|---|---|---|---|
| D1 | **Decided (Toby, 26 Nov):** the new skill traces mistakes as now *and* acts as a first-pass grader that scores and recommends. | — | Done |
| D2 | Fetch instructions at run time (step 0) or bundle them in the skill? **Decided (Toby, 9 Dec): bundle them** (keep our own copy, P18) | K1, K14 | Done |
| D3 | Which version counts when Excel and Google Sheets differ? **Deferred (9 Dec, P9):** grade the file given; list possible losses under "not verified" | OQ6 | Joni, Lisette |
| D4 | Is Part B in scope? | **Decided (Toby, 2 Dec): out of scope** | K5 | Done |
| D5 | **Decided (Toby, 26 Nov); done 1 Dec:** once the brief is written, `excel-assessment-grading-review.md` moves to `notes/archive/` unchanged, alongside the two Slack files | — | Done |
| D6 | **Deferred (9 Dec, P24): keep the current behaviour.** **Design option (Toby's idea, 26 Nov; assessed as viable): anonymise before grading.** The skill downloads the submission, runs `anonymise_xlsx.py` as step 0, grades only the anonymised `sub-NNN` copy, and returns results under the ID, never reading the candidate's name. **Why it works:** the trial showed grading content stays byte-identical, and replacing identity fields (not emptying them) keeps the file-origin evidence. **Adjustments:** (1) return results under the ID (a block to paste into the scoring form, or a separate results sheet) rather than writing into the candidate's sheet, which reviewers can only view and which would alter the evidence; the reviewer links the result back to the candidate. (2) Claim it *minimises* exposure: the name still arrives in the filename, Slack message or Drive title before the script runs, so the design must make sure Claude never opens the original or repeats the name. **If adopted,** a slimmed-down anonymiser becomes part of the skill | P24 | Toby, human reviewers |
| D7 | **Decided (Toby, 1 Dec): AI-use concern never changes the scores or the recommendation.** The skill scores and recommends on the work alone. A medium or high concern is highlighted at the very top of the report, with evidence, for the human reviewer to decide | — | Done |

---

## 2. Privacy rule for downloads (point 4)

- **Download now** (no candidate data): K1, K2, K3, K4, K5, K6 (form questions only), K16, K17, K18.
- **Do not download in bulk:** K7, K8, K9, K11. Pull these only when choosing the test set, one file at a time, and anonymise as they come in:
  - Rename files to a neutral ID (e.g. `sub-101.xlsx`) and keep the ID-to-candidate map in `private/` (git-ignored; move it outside the repo if preferred).
  - **Replace, never empty (option C, decided 26 Nov):** identity fields, including `creator`, become the submission ID. Names in free text become `[CANDIDATE]`. Full procedure in `test-set-plan.md` §3, run with `tests/scripts/anonymise_xlsx.py`.
  - From K7, keep only the verdict, scores and reviewer comments, plus a submission ID. Reviewer comments may name the candidate, so apply the same name replacement.
  - Neither Claude nor Toby views sheet contents: scripts print counts only.
- Reviewer names are replaced with stable codes (`reviewer-01`…), so calibration by reviewer stays possible without names (decided 26 Nov; lookup in `private/reviewers.tsv`). Coordinator names in comments become `[STAFF]`. Dates are month-only.
- Downloads go to `templates/` (exercise template) and `resources/` (other source material). Anonymised submissions go to `tests/inputs/submissions/` (git-ignored).

---

## 3. Conflicts log

When sources disagree, the review file outranks the Slack responses, which outrank the channel extract. Condensed 1 Dec: resolved conflicts are in the second table, with where the resolution lives. Their full original wording is in git history (commit `5979010`).

### Open

| # | Conflict | Source A | Source B | Needed to resolve |
|---|---|---|---|---|
| C2 | **Percent change.** Heavily penalised (some reviewers treat it as an automatic No), but one reviewer gave full marks for simple difference because the Resources-tab formula didn't display. **Confirmed 26 Nov:** the equation is missing from the current template, so candidates never see the formula (`template-defects.md` TD-1) | Joni, 25 Nov | Ethan MacRae, Jul 2025; K1 | Joni's ruling on grading until the template is fixed |
| C3 | **Q6 needs two or more comparisons.** Treated as an instruction that's docked when missed, but reviewers say the wording is unclear, and every early submission gave one chart. **Confirmed 26 Nov:** wording unchanged since 2021 ("graphically show some comparisons") | Joni, 25 Nov; Allyson's demo | Jeremy and Allyson, Aug 2026; K1 | Joni's ruling (TD-6) |
| C7 | **A correct answer with no work shown.** Some reviewers give 3 plus a flag, while a missing workbook can be read as a single slip. Joni treats hardcoded values as a consistent red flag. The scale is now known (1–3 per question), but what a 2 means is not | Allyson, Nizar, Aug 2026 | Joni, 25 Nov | Joni's ruling |
| C10 | **Where Q2 and Q4 work belongs.** For Q2, the Instructions say Workbook 2 and the Answers tab says Workbook 1. For Q4, the Instructions no longer name Workbook 4 but the Answers tab does. Reviewers mark down missing work | K1 Instructions | K1 Answers tab | Joni's ruling. Suggestion: don't penalise placement until the template is fixed (TD-4, TD-5) |
| C13 | **Test files may not be what candidates sent.** 12 of 19 came from Lisette's Drive copies, which may have been rewritten if opened in Google Sheets (a likely cause of the chart pictures); 3 came from Slack attachments; 4 are Google exports | Test set (`verdicts.csv` `source` column) | Assumption that test files equal the candidates' originals | Record as a test-set caveat; prefer original attachments when adding test files (P9) |

### Resolved or built into the skill

| # | Conflict | Resolution | Where |
|---|---|---|---|
| C1 | Tracer or scorer | D1: it traces and scores; the reviewer decides | `SKILL.md` |
| C4 | Is the answer key current? | Yes; every figure recomputes from the template, with the 4b and Q6 corrections | `references/answer-key.md` |
| C6 | Do the questions change often? | Rarely (K14); affects D2 only | brief §6 (D2 default) |
| C5 | The Sprint-only filter trap | Wording softened (comma added); grading follows Joni's 25 Nov description of practice (P7 resolved, 2 Dec) | `SKILL.md` |
| C8 | The 2021 key's Q6 figure has the direction wrong | NY is 13.2% below overall; the original skill's key and the new one both use the corrected figure (P22 dropped, 2 Dec) | `references/answer-key.md` |
| C9 | Review gap 6 misframed (Q2 has no answer cells) | Check the chart series plus the Workbook 2 values | `verify.py`, `SKILL.md` |
| C11 | What a file contains decides which checks can run | Checks are decided per file; missing pivots are never read as hardcoding; unchecked items are listed | `verify.py`, `SKILL.md`, `test-set-plan.md` §4 |
| C14 | 5 test files use an older template with no AI rule | The variant is detected from the file; AI use isn't an instruction breach when there's no rule | `verify.py`, `SKILL.md` |
| C12 | Pass rate: Joni's "30% or less" vs 57% Yes in the form | Not relevant: each submission is judged on its own merit; no calibration (P23 dropped, 2 Dec) | `open-questions.md` |
| C15 | The old key repeats the Sprint-only wording | Reworded: client = Sprint; data = all carriers in NE + MW CMAs over 500,000 | `references/answer-key.md` |
