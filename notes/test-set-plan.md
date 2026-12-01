# Test set plan: excel-assessment-grading rebuild

How the test set is chosen, anonymised and checked. Written 26 November 2026. Codes (K, C, Q) refer to `knowledge-inventory.md` and `open-questions.md`.

---

## 1. Source data: the scoring form responses (K7)

Read with counts only: no names, emails or comments were displayed. The export used for counting is now kept at `private/form-responses-2026-11-26.xlsx`: inside the project folder but git-ignored, never committed.

- **240 responses**, 13 Nov 2025 to 19 Nov 2026, from **20 reviewers**.
- **Recommendation:** 137 Yes (57%), 103 No. This doesn't fit Joni's "30% or less pass the assessment" (17 Nov); see P23.
- **141 responses date from Jul–Nov 2026.** The current template (with the AI rule) was last modified on 24 Aug 2026.
- **Reviewers use half-points:** scores of 1.5 and 2.5 appear 14 times, although the form says "1 - no, 3 - perfect" (see P12).
- **9 score cells contain text** (reviewer comments) instead of numbers, across 6 rows.
- **A "Hired" tab has 15 rows**, possibly real hiring outcomes. Not opened (see P20).

**Total score vs recommendation.** The total is the sum of the six question scores (6–18). It's our own measure; reviewers don't calculate it. Six rows with text scores are excluded:

| Total | No | Yes | Reading |
|---|---|---|---|
| 6–8 | 31 | 2 | Clear fail |
| 9–11 | 32 | 1 | Clear fail |
| 12–14 | 26 | 27 | **Borderline: an even split** |
| 15–16 | 6 | 36 | Strong |
| 17 | 5 | 25 | Near-perfect |
| 18 | 1 | 42 | Perfect |
| **All** | 101 | 133 | |

**Per-question score counts** (1 / 2 / 3; half-points omitted):

| Question | 1 | 2 | 3 |
|---|---|---|---|
| Q1 | 74 | 45 | 121 |
| Q2 | 44 | 36 | 157 |
| Q3 | 52 | 34 | 150 |
| Q4 | 52 | 69 | 113 |
| Q5 | 62 | 71 | 100 |
| Q6 | 56 | 80 | 98 |

Q1 (filtering) has the most 1s. Q4 to Q6 have the most partial scores.

**Notable cases:**

- 12 candidates scored 15 or more but got a No. The likely reasons are suspected AI use or sloppy work.
- 3 candidates scored 11 or less but got a Yes.

---

## 2. Sampling plan (about 20 submissions)

*This was the original plan. What was actually built is in §2a: 19 submissions, no AI-use or hand-graded cases yet, and no "low score but Yes" group.*

The data is unbalanced, so sampling in proportion would give mostly near-perfect submissions and miss the cases that test judgement. Sample deliberately by group:

| Group | Count | Why |
|---|---|---|
| Clear fail (6–11, No) | 4 | Pick different root causes: Sprint-only cascade, wrong win share metric, no work shown |
| Borderline (12–14) | 6, split 3 Yes / 3 No | The hardest calls, where a first-pass grader adds most value |
| Strong (15–16, Yes) | 3 | Check the skill doesn't over-penalise small slips |
| Near-perfect (17–18, Yes) | 3 | Check it doesn't invent errors |
| High score but No | 2 | Probably AI suspicion or sloppiness; tests the parts beyond correct answers |
| Low score but Yes | 1 | A reviewer overrode the scores; useful edge case |
| Flagged AI-use cases | 2 | The Aug 2026 thread (AI use spotted by a reviewer) and the Dec 2025 thread (suspected) (K11, P17) |
| Jeremy's 3 hand-graded assessments | (overlap) | Slot them into whichever groups they fit (K10, P15) |

**Rules for picking within each group:**

1. **Prefer submissions from after Aug 2026**, so they match the current template.
2. **No more than 2 per reviewer**, so no single reviewer's leniency or strictness skews the set.
3. **Cover every route a file can arrive by:** native Excel, Google Sheets export, and Excel file stored in Drive (see section 4).
4. **Keep about 6 of the 20 back** for a final check, so the skill isn't tuned to the very examples it's tested on.

**When reporting results**, measure agreement for each group and each question, not overall. Because 57% of verdicts are Yes, a skill that says Yes to everything would still look 57% accurate.

---

## 2a. Test set as built (26 Nov 2026)

Toby decided on **exactly 20** submissions. The two flagged AI-use cases (one spotted, one suspected) and Jeremy's three hand-graded assessments will be added later, after consulting Jeremy and Joni. "High score but No" was raised to 3 as the best stand-in for AI-suspected cases until then.

**Amended to 19 (Toby, 26 Nov):** the one "low score but Yes" submission was removed as an outlier, and the group was dropped. The reviewer's note shows the scores were entered wrongly: the reviewer meant 3s, not 1s. The other two "low score but Yes" reviews in the form are likely data-entry errors too, so the pattern isn't treated as a genuine judgement. The exclusion is recorded in `private/excluded.tsv`. `select_test_set.py` is unchanged, so the original selection still reproduces.

| Group | Count | Held back |
|---|---|---|
| fail (total < 12, No) | 4 | 1 |
| border_yes (12–14.5, Yes) | 3 | 1 |
| border_no (12–14.5, No) | 3 | 1 |
| strong (15–16.5, Yes) | 3 | 1 |
| top (17–18, Yes) | 3 | 1 |
| high_no (≥ 15, No) | 3 | 1 |
| **Total** | **19** (9 Yes / 10 No) | **6** |

**Files:**

- **Verdicts (committed):** `tests/inputs/verdicts.csv`, one row per submission:
  - ID, group, whether it's held back, review month, reviewer, template variant (C14)
  - source and detected route, with pivot and chart counts
  - the six scores, the total and the recommendation
  - the reviewer comments, anonymised
- **Submissions (git-ignored):** `tests/inputs/submissions/sub-101.xlsx` to `sub-120.xlsx`, with no `sub-104` (excluded). IDs were assigned in shuffled order, so an ID doesn't reveal the group.
- **Private (git-ignored `private/`):** the manifest (ID ↔ form row ↔ candidate), `excluded.tsv`, `reviewers.tsv` (reviewer code ↔ name), the originals, the form export and the selection.

**How the verdict comments are anonymised (added 26 Nov):**

- **Reviewers** are coded `reviewer-01` to `reviewer-11`, assigned in submission-ID order. The lookup is kept stable across rebuilds in `private/reviewers.tsv`.
- **Staff names in comments** become the reviewer's code, or `[STAFF]` for coordinators.
- **Gendered pronouns** become "the candidate" forms:
  - he / she / him → "the candidate"
  - his / hers → "the candidate's"
  - himself / herself → "themselves"
  - "her" → possessive or object, decided by the next word, with unclear cases flagged
- **Titles** such as Mr/Ms followed by a name become `[CANDIDATE]`.
- **A scan for other identifying details** (universities, employers, emails, phone numbers, URLs) found none.

**Scripts:** `tests/scripts/select_test_set.py` made the first 20 picks, and `build_test_set.py` anonymises the final set and writes the verdicts. **`private/manifest.tsv` is what defines the test set.** The script reproduces only the first picks (seed 26), not the four manual replacements or the sub-104 exclusion. The selection rules were:

- half-point totals fall into the band below;
- the scarcest groups are filled first;
- at most 2 per reviewer;
- reviews on or after 24 Aug 2026 are preferred (16 of the first 20 picks; **14 of the final 19**).

**How each file arrived (detected from markers in the file):**

| Route | Count |
|---|---|
| Native Excel | 11 |
| Excel via Google, charts saved as pictures | 4 |
| Google Sheets export | 4 |

All three routes from §4 are covered.

**Replacements made during the build** (each kept the group and the reviewer cap):

| Original pick | Problem | Replaced with |
|---|---|---|
| A top pick | Shared only as a OneDrive link, which can't be downloaded | The next top backup |
| A borderline Yes and a borderline No | Over Google's 10 MB connector download limit, and the Slack entry was a Drive preview | A pick from the same group. The borderline No pick took over the held-back flag |
| A strong pick | The Drive file no longer exists | A pick from the same group |

**Lessons from the build:**

- **Many Slack "files" are Google Drive previews, not uploads.** Their content can't be downloaded from Slack, so the Drive link in the same message is the real source.
- **Some candidates submitted twice**, months apart. The form row's date decides which submission matches.
- **Name spellings differ** between the form and the filename (e.g. a surname with one letter changed, or a full first name instead of a short one). All variants are passed to the anonymiser.
- **Short first names and common surnames appear inside place names in the data**, e.g. a three-letter first name inside a city name. They're never altered, and both scripts now report these hits separately as "inside template text/data" instead of as names.

**Verification (all 19, rerun after removing sub-104):**

- the anonymiser reports `RESULT: PASS`;
- an independent re-survey finds 0 name hits outside template data;
- every grading part (worksheets, charts, pivots, pivot records, tables, text boxes) is byte-identical to the original;
- path usernames and OneDrive user segments are replaced by the ID;
- no surname appears hidden inside a longer word;
- OCR found no names or emails in any image;
- `verdicts.csv` contains 0 candidate-name hits, 0 reviewer names and 0 gendered pronouns.

## 2b. How results will be judged (added 30 Nov)

**Reviewer scores are noisy ground truth:**

- one test case was dropped because its scores were entered wrongly (sub-104);
- about 20 reviewers, trained by pairing, aren't calibrated against each other;
- the form's "2" isn't defined (P12).

So the skill isn't expected to match every score exactly.

- **The tool:** `tests/scripts/evaluate.py` compares the skill's structured results (`tests/outputs/<id>.json`, format in `notes/output-spec.md`) with `verdicts.csv`.
- **What it reports:**
  - Yes/No agreement, overall and per group;
  - per-question agreement at three tolerances (exact, within 0.5, within 1), plus the mean difference;
  - a list for human review: every score more than 1 point off, and every recommendation mismatch.
- **Working vs held back:** run on the 13 working submissions while iterating (`--set working`). Use the 6 held-back ones (`--set held-back`) only for the final check.
- **What gets committed:** skill outputs stay local (git-ignored, because they may quote candidates' written answers). Summaries saved with `--save` go to `tests/results/`, which is committed; they contain IDs and numbers only.
- **A possible check pass (P25):** you or Joni re-check the reviewer scores on the 19 before the final run, so the skill is measured against confirmed scores.

---

## 3. Anonymisation procedure

**Scripts** (in `tests/scripts/`):

- **`survey_xlsx.py`:** reports where personal data could sit in a submission. Counts only.
- **`anonymise_xlsx.py`:** replaces identity data and verifies the result. Counts only.

**Policy (option C, agreed 26 Nov):** replace identity data, never empty it. Several identity fields are also evidence of how the candidate worked (desktop Excel vs Google Sheets, pivots refreshed locally, OS and folder), so they must keep their shape.

| Location | Replaced with |
|---|---|
| Filename | `sub-NNN.xlsx` |
| `core.xml` `creator` and `lastModifiedBy` | `sub-NNN`. `creator` is replaced too, even when it is only the template author |
| `app.xml` `Company`, `Manager` | `sub-NNN` |
| Pivot cache `refreshedBy` | `sub-NNN` |
| Comment authors, threaded-comment persons (name and user ID) | `sub-NNN` |
| File path (`absPath`) | Only the username segment, e.g. `/Users/sub-NNN/Downloads/` |
| OneDrive/SharePoint personal URL segment | `sub-NNN` |
| Email addresses | `[EMAIL]` |
| Names in free text (cells, text boxes, chart titles, comments) | `[CANDIDATE]` |

**Safeguards:**

- **No re-saving.** The file's internal parts are edited directly and every other byte is copied unchanged. Re-saving through Excel or a spreadsheet library can drop charts, pivots and text boxes, which are the grading evidence.
- **Names come from several sources:** the Slack request message, the filename, the author fields, `refreshedBy` and comment authors. They're never printed.
- **Whole-word matching only.** Candidates' surnames can appear inside place names in the data. Two-letter names (e.g. a surname like "Fu") only match as part of the full name.
- **Text from the blank template is never altered**, and the template author's name is excluded from the name list.
- **Images are OCR-checked** for names and emails. Any hit is flagged for manual redaction.
- **Sheet names containing a name are flagged, not renamed**, because renaming would break formulas.
- **The ID-to-name mapping is never committed.** It lives in `private/manifest.tsv`, which is git-ignored (move `private/` outside the project folder if preferred).

**Checks run on every output:**

1. Every internal part still parses, and the file opens.
2. No whole-word name hits remain, and no file-path usernames remain.
3. Worksheets, charts, pivot tables, pivot data, tables and text boxes are byte-identical to the original, unless a logged replacement touched them.
4. An independent re-survey of the output comes back clean.

### Trial on 6 varied submissions (26 Nov)

The samples were chosen to test the procedure; they are not the test set.

| ID | How it arrived | Where the name appeared | Result |
|---|---|---|---|
| sub-001 | Slack attachment | author fields, pivot `refreshedBy`, file path | PASS |
| sub-002 | Slack attachment, `.xlsb.xlsx` | author fields, 2 pivot caches, file path | PASS |
| sub-003 | Slack attachment, no name in filename | author fields, file path, **name typed in a cell (2)** | PASS |
| sub-004 | Slack attachment, initials only in filename | author fields, 6 pivot caches, file path | PASS |
| sub-005 | Google Sheets export (via Drive) | nowhere (Google strips the file properties) | PASS |
| sub-006 | Excel file stored in Drive | `creator` only; 4 images, which OCR showed contain no names | PASS |

**Lessons from the trial:**

- **Personal data is mostly in metadata.** Grading content had no names except sub-003, where the candidate typed their name into a cell.
- **The filename isn't a reliable name source.** Two of six filenames had no full name. The Slack request message and the file's metadata covered both.
- **Simple find-and-replace would corrupt the data.** Name fragments occur inside place names (9 partial hits in sub-006 alone); whole-word matching correctly left them alone.
- **No comments, hyperlinks, emails or cloud URLs were found** in any of the six.

---

## 4. Important: what a file contains decides what can be graded

**Corrected 30 Nov.** The first version of this section was based on the 6-file trial, and it overstated things. It implied each route has a fixed profile: "Google exports have no pivots" and "Drive-stored Excel has no pivot data and saves charts as pictures". The 19 test files show that isn't true.

| Detected route | Files | With pivot tables | With pivot data (records) | With chart objects | With chart pictures |
|---|---|---|---|---|---|
| Native Excel | 11 | 7 | **3** | 11 | 0 |
| Excel via Google | 4 | 4 | 0 | 4 | 4 (alongside chart objects) |
| Google Sheets export | 4 | **2** | 0 | 4 | 1 |
| **All** | **19** | 13 | **3** | 19 | 5 |

**Findings:**

- **Google Sheets exports can contain pivot tables**, as definitions without the data behind them (2 of 4).
- **Native Excel files often have no pivot data either.** 4 of the 7 native files with pivots have no stored records, probably because of Excel's "save source data with file" setting. Missing pivot data isn't a sign of Google.
- **Only 3 of 19 files have pivot data at all**, so the old skill's hidden-row pivot check could run on very few submissions.
- **Every file has readable chart objects.** Five also contain chart pictures, so chart checks can usually run, but some charts may only exist as pictures.
- **6 files have no pivot tables at all.** From the file alone, "the candidate didn't use pivots" can't be told apart from "the pivots were lost on export".

**What this means for the skill:**

- **Decide check by check from what the file contains**, not from a single route label: pivot definitions, pivot records, chart objects, chart pictures, author metadata and Google markers.
- **Report every check it couldn't run, and why**, in the "not verified" section.
- **Never treat missing pivots or missing pivot data as hardcoding** unless the cells themselves show hardcoded values with no formulas.
- This is the same Excel-vs-Google-Sheets problem reviewers have reported (D3, OQ6, P9).

**Where the files came from (C13):** 12 of the 19 were downloaded from Lisette's Drive copies, 3 from Slack attachments and 4 as Google Sheets exports. A Drive copy may have been rewritten if it was opened in Google Sheets, which would explain the chart pictures. So the test files may differ from what the candidate emailed. Treat route effects as properties of the copy reviewers actually see, and prefer original attachments when adding test files (P9).

**Template version (C14):** 5 of the 19 (sub-101, 102, 112, 116, 120) were built on an older template. Compared with the current template, their instructions differ only in the missing **"Do not use AI" rule**, plus the old "Comlinkdata" brand name in some files. The Sprint comma, Q4 and 4b wording already match. The skill must not count AI use as an instruction breach for those candidates. **Checked 1 Dec:** the older files also show the blank percent-change formula (TD-1), so the missing formula affects all 19 test candidates, not just recent ones. Older template versions before Dec 2025 (2021-era wording: "worse" in 4b, "Part A - …" tab names, the Workbook 4 sentence in Q4) don't occur in the test set. `verdicts.csv` records this in the `template_variant` column, detected from the file. Drive keeps only the current revision of the template, so older versions can't be recovered.
