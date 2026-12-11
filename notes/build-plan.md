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
| 3 | **C. Return the result as files: HTML report plus JSON** (P27, revised 10 Dec) | A (the JSON shape must be stable) | Toby: review the look of the report |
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

## C. Return the result as files: HTML report plus JSON (P27, revised 10 Dec)

**Goal.** The reviewer uploads a candidate's workbook to Claude and gets back, next to the chat report, two files: a readable **HTML report** laid out like the scoring form, and the **JSON result**. The reviewer reads the report and fills in the scoring form themselves. Nothing is written to the form or its responses sheet.

**Why (Toby, 10 Dec):** at the stakeholder sync the reviewers said they don't mind much what comes back from the AI, because the reviewer checks it and fills in the form anyway. Files avoid sheet permissions, reviews and connector set-up, are easy to change later, and are simple to build. The earlier plan (writing rows into the responses sheet) and its open points for Lisette are retired; it can be revisited later, building on the same JSON.

**C1. Design: the HTML report** (based on the report mock-ups, `reports/report-mockups.html`):

1. **Header:** the candidate label, the date, the template version, and the line "AI first pass: the human reviewer checks this and fills in the scoring form".
2. **Flag lines** at the top when a flag is medium or high, exactly as in the chat report.
3. **"For the scoring form"**, in the form's order (`Form Responses 1`) so the reviewer can copy across:

| Form field | From the JSON |
|---|---|
| Q1 score / comment ("Did the candidate correctly filter the dataset?") | `scores.q1` / `comments.q1` |
| Q2 score / comment ("Did the candidate correctly produce a win share chart?") | `scores.q2` / `comments.q2` |
| Q3 score / comment ("Did they calculate win share correctly?") | `scores.q3` / `comments.q3` |
| Q4 score / comment ("Did they calculate percent change correctly?") | `scores.q4` / `comments.q4` |
| Q5 score / comment | `scores.q5` / `comments.q5` |
| Q6 score / comment | `scores.q6` / `comments.q6` |
| Recommendation (phone screen) | `recommendation` |
| Other thoughts | `recommendation_reason` plus the flag levels |

4. **The two flags in full:** level, then each signal with question, location, exact quote and why; counter-signals for AI use.
5. **Root causes and cascades**, then **not verified**.
6. Self-contained: inline CSS, no external files or scripts, readable on screen and printed (A4), light colours that work in dark mode too.

**C2. `scripts/render_report.py`** (standard library only, like the other scripts): reads the JSON result and writes the HTML. It escapes all text (candidate quotes can contain anything) and fails clearly on a malformed JSON. A missing optional field leaves its section out rather than breaking the page.

**C3. `SKILL.md`**, a new final workflow step, "Return the files":

1. Save the JSON result as `<label>-grading.json` and run `render_report.py` to make `<label>-grading.html`, using the reviewer's label, never a candidate name.
2. Give both files to the reviewer alongside the chat report (the chat report stays unchanged).
3. If the files can't be written, say so; the chat report and its JSON block are the fallback.

*C1–C3 built 10 Dec on branch `html-report` (not yet tested).*

**C4. Tests**

- **Unit:** render the JSON results from the latest runs (iteration 6) and a few synthetic cases (empty signals, missing optional fields, quotes containing HTML characters); check the HTML is well formed and every form field is present.
- **Look:** screenshot two rendered reports (one Yes, one No with medium flags) for Toby to review.
- **Skill run:** a quick skill-only sealed run on the 7 working submissions used in iteration 6; check both files are produced, match the chat report's JSON, and contain no candidate name. (When copying results back from the run folders, copy the `*-grading.json` and `*-grading.html` files too.)

*C4 run 10 Dec (iteration 7, skill-only, 7 working submissions):* `tests/scripts/test_render_report.py` 14/14 (7 real results plus edge cases); one narrow-screen layout fix after the look check; every run produced both files, the HTML was well formed, and no candidate name appeared in any output. Two instruction gaps in `SKILL.md` found: (1) 2 of 7 runs put the "files" line after the JSON block, so the report no longer ended with it; (2) 1 of 7 (sub-107) wrote a short custom JSON block in the report because the request said "short JSON block", keeping the full result only in the grading file. Scores and Yes/No otherwise in line with iteration 6 (two one-point Q moves, run-to-run). Fix proposed: keep the JSON block last and mention the files before it; the final block is always the full result. *Fixed 10 Dec, plus Toby's change:* both concern lines ("AI-use concern: LEVEL" and "Written answers, attention-to-detail concern: LEVEL") now always open the chat report and the HTML (under the "AI first pass" box, coloured by level), each with a one-sentence `summary` (new JSON field). **Re-check done (iteration 7b, skill-only, sub-105, 107, 120):** all 3 reports open with both concern lines and summaries, end with the full JSON block, and their files match it; the HTML shows both coloured lines; all shared checks pass. Workstream C done.

**C5. Later (not now):** a spreadsheet version of the form section, or writing to the responses sheet, if reviewers ask for it. Both can be built from the same JSON.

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

**D4.** One sealed, isolated run (skill-only, per the 10 Dec rule). **Run 10 Dec (iteration 8, skill-only):** both reports rate the AI-use concern MEDIUM with located, quoted examples and no statements of certainty; scores and Yes/No rest on the work alone (sub-151: 3,3,3,3,3,3 Yes; sub-152: 3,3,3,3,3,1 Yes; the human reviewers said No for both). Statements 17/18: sub-152 lists its missing workings among the AI signals (together with other signs the file was generated by a script), where the case statement expected them treated only as an instruction-following problem. Also seen: `verify.py` missed sub-152's written answers, typed into plain cells on a rebuilt Answers tab with no question labels; the run read them by hand.

**Done 10 Dec:** the demo submission was added to the working set as `sub-131` (not as standby), with three case statements.

---

## E. Reviewer how-to and packaging (Stage 5)

**E1.** A one-page how-to for reviewers:

- installing the skill and turning on code execution;
- what to ask;
- what the report contains and how to read the two flags;
- the HTML report and JSON file it returns, and how to copy the "For the scoring form" section into the form;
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

**Done 10 Dec (iteration 9), replacing G1 and G2:** one sealed, skill-only run on all 32 submissions (working 14, held back 6, batch 2 10, AI cases 2); Toby asked for no run without the skill. Report checks 242/244; scores 128/192 exact and 189/192 within one point; Yes/No 19/32. On the 29 earlier submissions, the results are in line with the previous version (121 vs 120 exact, 18 vs 17 Yes/No). The one-page report is in `reports/report-excel-skill-final-check.md`. G3 (repeat-run test) is still optional. The held-back and batch 2 sets have now been used for a final check, so the next unseen test needs fresh submissions.

---

## Decisions needed before or during the build

1. ~~C1, with Lisette: marker column, Email column, access, non-form rows~~: retired 10 Dec. The result is returned as files (HTML plus JSON) instead of written to the responses sheet.
2. **B4:** who reviews and approves the drafted model answers.
3. ~~Whether the demo submission joins the test set~~: added to the working set as `sub-131` (10 Dec).
