# Build plan: changes decided on 9 December 2026

How to build, test and ship the changes the human reviewers decided on 9 Dec (`notes/open-questions.md` §2, `notes/brief.md` §6). Written 9 Dec. Work through it in order; each workstream ends with a diff for Toby to review before anything is committed.

## Ground rules

- **Working rules in `PLAN.md` §2 apply**: no commits without Toby's review; no candidate data in git; sealed and isolated test runs.
- **Test on the working set only** (the 13). Batch 2 (`sub-121`–`130`) and the held-back 6 stay clean for one final check at the end (workstream G).
- **One branch per workstream** (e.g. `flags`, `model-answers`, `form-recording`), merged in order after review.
- **Deferred questions keep the current behaviour**: P5 (percent change not docked), P6 (single Q6 comparison not docked), P9 (grade the file given), P21 (any Workbook tab), P24 (no anonymising step).

## Order

| Step | Workstream | Depends on | Needs Toby / others |
|---|---|---|---|
| 1 | **A. Flags:** AI-use scale and the written-answers flag (P26) | – | – |
| 2 | **B. Model answers** (P11) | – (can run alongside A) | Who reviews the drafts (B4) |
| 3 | **C. Record results in the scoring form** (P27) | A (the JSON shape must be stable) | Lisette: sheet access and the marker (C1) |
| 4 | **D. AI-use test cases** (P17) | A (tests the new flags) | – |
| 5 | **E. Reviewer how-to and packaging** | A–C | – |
| 6 | **G. Re-test and final check** | A–D | – |

---

## A. Flags: AI-use scale and the written-answers flag (P26)

**Goal.** Two flags with the same shape: a level (low / medium / high) and a list of signals, each with a location and an exact quote. Medium or high appears at the top of the report. Neither flag changes the scores or the Yes/No (D7).

**A1. `SKILL.md`**

- **"Checking for AI use"**
  - Levels become low / medium / high: "none" goes.
  - Low may be worded as "no noticeable AI signature in the work".
  - Never state certainty: no percentages, no "AI was (not) used". The flag describes signals, not a verdict.
- **New section, "Written answers: attention to detail"**, using Jeremy's thresholds:
  - **Not counted:** bullets, shorthand, isolated typos.
  - **Medium/high only for:**
    - nonsensical or illogical answers;
    - answers that contradict the candidate's own numbers;
    - text pasted across questions;
    - repeated significant mistakes;
    - sub-questions left unanswered.
  - Never comment on English proficiency.
- **Evidence rule, for both flags:** every signal gives the question (e.g. 3b), the location (sheet and cell, or the text box) and an exact quote.
- **"Recommendation"**: remove writing as a tiebreaker. Typos and run-on sentences leave the attention-to-detail list there; the flag carries them instead.
- **"Report format"**:
  - one top line per flag at medium/high, for example: *"Written answers, attention to detail: MEDIUM. See the written-answers section for examples. Scores and recommendation are not affected; the reviewer decides."*;
  - a written-answers section that lists the signals.
- **JSON result:**
  - `ai_use.level` takes low / medium / high;
  - each entry in `ai_use.signals` becomes an object: `question`, `location`, `quote`, `why`;
  - new `written_answers` field: `level` plus `signals` in the same shape.

**A2. `verify.py`**

- **Fix the known minor issue:** written answers are assigned to questions by position. Assign them by the nearest question label instead, and report each answer's **location** (sheet and cell, or text-box name and anchor cell) so the skill can quote it.
- **Mechanical signals only** (the judgement stays with the model):
  - empty or placeholder answers;
  - answers pasted across questions (near-identical pairs, already detected);
  - missing sub-question parts (e.g. 5a without "data sets").
- **No spell-checking:** isolated typos don't count.

**A3. Test harness**

- `post_run.py` and `evaluate.py`: accept the new JSON fields; normalise old "none" to "low" when reading earlier runs.
- **New general statements**, checked by script where possible:
  - "every flag signal has a location and an exact quote";
  - "the report states no certainty about AI use (no percentages, no 'AI was used')";
  - "flag levels are low, medium or high".
- **Update sub-117's case statement**, which refers to the AI concern levels.

**A4. Acceptance**

- `verify.py` before/after on the 13: only the intended changes (answer locations, label-based assignment).
- `test_verify_fixes.py` still passes. Add a synthetic case where the written answers are out of position order.
- Quick sealed run on 6 working submissions:
  - every report has both flags with locations and quotes;
  - no "none" and no statements of certainty;
  - scores and Yes/No unchanged from iteration 4, apart from intended effects (writing no longer a tiebreaker).

---

## B. Model answers (P11)

**B1.** *Done 10 Dec:* the Slack file is byte-identical to the local copy (same SHA-256).  Download the 2021 key from #excelassessment (Slack file `F066XEAM62U`). Compare it with `resources/answer-key-2021-05-31.xlsx` by checksum and content. Record the result.

**B2.** Distill the written-answer content in the key: 3b, 4b (old "worse" wording), 5a and the Q6 commentary. Most of this is already summarised in `references/answer-key.md` §4; check it against the source.

**B3.** Draft the missing reference points, clearly marked **DRAFT for human review**:

- 3a and 4a: what good steps look like for this workbook;
- 4b: why a market might do *better* in August;
- 5a: which data sets to add.

Write them as reference points (what a strong answer covers), not text to match.

**B4. Review gate.** *Done 10 Dec:* approved by Toby (provisional); Jeremy reviewing.  A human reviewer (Joni or someone she names) approves or edits the drafts. Nothing unapproved goes into the skill.

**B5.** *Done 10 Dec:* the approved points are in their own file, `references/model-answers.md` (one section per written question), linked from `SKILL.md`; `answer-key.md` §4 now points to it. `SKILL.md` keeps treating them as "a sanity bar, not a model answer".

**B6. Test:** a quick run on the working set. Check that written-answer comments get sharper without new marking-down, and that scores are unchanged. *Done 10 Dec (iteration 6):* 64/64 vs 28/64; scores and Yes/No unchanged from iteration 5b; no new marking-down.

---

## C. Record results in the scoring form (P27)

**Goal.** By default the skill writes its result as a new row in the scoring form's responses sheet (*Excel Eval Form Template (Responses)*, owned by Lisette), clearly marked as the AI's first pass. The human reviewer confirms or edits the row. Later, optionally, an HTML view of the result.

**C1. Design (with Lisette)**

- Map the JSON result to the form's 18 columns:

| Form column | Value |
|---|---|
| Timestamp | time of writing |
| Email Address | the reviewer's email (or blank; to agree) |
| Reviewer Name | the reviewer's name |
| Candidate Name | as given by the reviewer in the request |
| Q1–Q6 score | `scores.q1`–`q6` |
| Q1–Q6 comment | `comments.q1`–`q6` |
| Recommendation | `recommendation` (Yes/No) |
| Other thoughts | `recommendation_reason`, the flag levels with a pointer to the report, and "AI first pass – to be confirmed by the reviewer" |

- **The marker.** Proposal: a new column after the form's columns, **"Entry type"**: `AI first pass`, which the reviewer changes to `Confirmed` (or `Edited`). The "Other thoughts" note is the fallback if a new column isn't allowed.
- **Access.** Does every reviewer who runs the skill have edit access to the responses sheet? Is the Google Sheets connector available to them?
- **Risk.** Rows written into a sheet linked to a Google Form are not form submissions: no notifications, and they don't appear in the form's own summary. Lisette should confirm that's acceptable.

**C2. `SKILL.md`**, a new final workflow step, "Record the result":

1. Confirm the candidate name and the reviewer's name with the reviewer.
2. Append **one** row; never overwrite or delete existing rows.
3. Read the row back and report where it was written.
4. If the connector isn't available or the write fails, say so and give the JSON block and a ready-to-paste row instead.

The sheet ID lives in a small config reference (e.g. `references/scoring-form.md`), not hard-coded in the instructions.

**C3. Testing**

- On a **copy** of the responses sheet, never the live one: run on 2–3 working submissions, then check the rows, the marker and the read-back.
- Then a supervised pilot on the live sheet with Lisette, on one real submission.

**C4. Later: HTML view.** An optional step that renders the JSON result as a page, like `reports/report-mockups.html`. Planned separately once C is in use.

---

## D. AI-use test cases (P17)

**D1.** Download both cases into `private/originals/`:

- the Aug 2026 case: the Slack attachment `F0BNZRDE85V` (123 KB, unusually small; check it has the raw data) and the Drive link;
- the Dec 2025 case: Drive link only.

**D2.** Anonymise them as `sub-151` and `sub-152` in a new group, `ai_use`, with verdict rows from the scoring form if the reviews are there. Neither goes into the working or batch-2 sets.

**D3. Case statements:**

- the AI-use flag is medium or high, with locations and quotes;
- the scores and Yes/No are unaffected;
- no statement of certainty.

**D4.** One sealed, isolated run, with and without the skill.

**Done 10 Dec:** the demo submission was added to the working set as `sub-131` (not as standby), with three case statements.

---

## E. Reviewer how-to and packaging (Stage 5)

**E1.** A one-page how-to for reviewers:

- installing the skill and turning on code execution;
- what to ask;
- what the report contains and how to read the two flags;
- the form row and how to confirm it;
- what the skill doesn't do;
- the name clash with the old `excel-assessment-grading` skill.

**E2.** Rebuild `dist/excel-assessment-grading.skill`: validate it, unpack it and smoke-test it. Add a version line (date and commit) to `SKILL.md` or the package name.

**E3.** Update the README and do a final handover check of PLAN.

---

## G. Re-test and final check

**G1.** A full sealed run on the 14 working submissions, with and without the skill. Compare with iteration 4 on report checks, scores and Yes/No, and check the new flags.

**G2.** One final check on the held-back 6 and batch 2, once only: are the 19/10/29 figures still in line?

**G3.** Optional: a repeat-run test (5 working submissions × 3 runs each, with and without the skill) to measure run-to-run consistency.

**G4.** Update `tests/results/`, PLAN and, if useful, an amendment to the analysts' report.

---

## Decisions needed before or during the build

1. **C1, with Lisette:** the marker (a new "Entry type" column, or a note in "Other thoughts"), what goes in the Email column, edit access for reviewers, and whether non-form rows in the responses sheet are acceptable.
2. **B4:** who reviews and approves the drafted model answers.
3. ~~Whether the demo submission joins the test set~~: added to the working set as `sub-131` (10 Dec).
