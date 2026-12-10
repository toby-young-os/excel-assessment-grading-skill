# Test set plan: excel-assessment-grading rebuild

How the test set was chosen, anonymised and checked, and how results are judged. Written 26 November 2026 and condensed on 1 Dec, once the set was built. The full original sampling plan and per-question score counts are in git history (commit `5979010`). Codes (K, C, P) refer to `knowledge-inventory.md` and `open-questions.md`.

---

## 1. Source data: the scoring form responses (K7)

This was read with counts only. The export is at `private/form-responses-2026-11-26.xlsx` (git-ignored).

- **Size:** 240 responses (13 Nov 2025 – 19 Nov 2026) from 20 reviewers. 141 date from Jul–Nov 2026.
- **Recommendations:** 137 Yes (57%), 103 No. This doesn't fit Joni's "30% or less pass", but that no longer matters: each submission is judged on its own merit (P23 dropped).
- **Scores:** reviewers use half-points (1.5 and 2.5, 14 times) although the form says "1 - no, 3 - perfect" (P12). Q1 has the most 1s; Q4–Q6 have the most partial scores.
- **Not opened:** a "Hired" tab with 15 rows (P20 dropped: not relevant).

**Total score (our own sum, 6–18) vs recommendation:**

| Total | No | Yes | Reading |
|---|---|---|---|
| 6–11 | 63 | 3 | Clear fail |
| 12–14 | 26 | 27 | **Borderline: an even split** |
| 15–16 | 6 | 36 | Strong |
| 17–18 | 6 | 67 | Near-perfect |

12 candidates scored 15+ but got a No (likely AI suspicion or sloppy work); 3 scored 11 or less but got a Yes.

---

## 2. Sampling approach

The data is unbalanced, so the set was sampled deliberately by group rather than in proportion: fail, borderline Yes and No, strong, top, and high-score-but-No.

The rules:

- prefer submissions after Aug 2026;
- at most 2 per reviewer;
- cover every route a file can arrive by;
- hold about 6 back for a final check.

The planned "low score but Yes" group was dropped as a score-entry error (§2a). The AI-use cases and Jeremy's hand-graded assessments are still to be added (K10, K11).

**When reporting results**, measure agreement per group and per question. Because 57% of verdicts are Yes, a skill that always says Yes would look 57% accurate.

---

## 2a. Test set as built (26 Nov 2026)

Toby decided on **exactly 20** submissions. The two flagged AI-use cases (one spotted, one suspected) and Jeremy's three hand-graded assessments will be added later, after consulting Jeremy and Joni. "High score but No" was raised to 3 as the best stand-in for AI-suspected cases until then.

**Amended to 19 (Toby, 26 Nov):** the one "low score but Yes" submission was removed as an outlier, and the group was dropped. The reviewer's note shows the scores were entered wrongly: the reviewer meant 3s, not 1s. The other two "low score but Yes" reviews in the form are likely data-entry errors too, so the pattern isn't treated as a genuine judgement. The exclusion was recorded in `private/excluded.tsv` (deleted 1 Dec; this note is the record).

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
- **Private (git-ignored `private/`):** the manifest (ID ↔ form row ↔ candidate), `reviewers.tsv` (reviewer code ↔ name), `staff.txt`, the originals and the form export.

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

**Scripts:** `select_test_set.py` (removed 1 Dec; in git history at commit `5979010`) made the first 20 picks with seed 26. `build_test_set.py` anonymises the final set and writes the verdicts. **`private/manifest.tsv` is what defines the test set**, including the four manual replacements and the sub-104 exclusion. The selection rules were:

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

## 2c. Batch 2 (added 3 Dec 2026)

Ten more submissions, `sub-121` to `sub-130`, added to check that the results on the first 19 still hold on 29. None was used to develop the skill, so they also form a second held-back set (`held_back` = `batch2` in `verdicts.csv`; `evaluate.py --set batch2`). Graded once, sealed and isolated, on 3 Dec.

| Group | Count |
|---|---|
| fail | 2 |
| border_yes | 2 |
| border_no | 2 |
| strong | 1 |
| top | 1 |
| high_no | 2 |
| **Total** | **10** (4 Yes / 6 No) |

**Selection:** same rules as the first set (scarcest groups first; reviews on or after 24 Aug 2026 preferred: 9 of 10), excluding every row and candidate already used and the two AI-use cases (kept for a separate test). The reviewer cap was raised from 2 to **3 across all 29**: with a cap of 2 the recent reviewers were used up, every pick fell before 24 Aug and one group came up short. The selection (with names) is in `private/selection-batch2.csv`; the manifest rows have `held_back` = 2.

**Replacements:** the top pick was shared only by OneDrive (can't be downloaded); the first backup's Slack post had no file; the second backup was used.

**Files:** 6 Drive-stored Excel files and 4 Google Sheets exports (no "charts as pictures" route this time). 9 use the current template and 1 the older one. (One Google export stores its instructions as cells rather than text boxes; it was first labelled `unknown` and relabelled after the fix on 3 Dec.) 6 have pivot definitions, none has pivot data, 4 have no pivots.

**Anonymisation:** 10/10 PASS; no new reviewer codes were needed; pronouns replaced; a scan of the new rows found no candidate or reviewer names.

---

## 2d. sub-131 (added 10 Dec 2026)

One more submission, added to the **working set** (not held back, because it was examined before being added). Toby supplied the file; it is most likely the submission graded in the 18 Aug reviewer demo session (P16). Review: `reviewer-03`, Aug 2026, scores 3, 3, 3, 2, 3, 3, Yes (strong group). Older template (no AI rule), native Excel, two pivot definitions without data.

What makes it useful: the client scope was applied by hiding rows, so the later sum formulas still count every row and the Q2 chart and Q6 baseline are nationwide, while Q3–Q5 (via pivots) are correct. And 3b, 4b and 5a are near-identical pasted text: the first real case for the written-answers flag. Three case statements in `tests/skill-evals/grade-sub-131/graders/`. Anonymised 10 Dec: PASS, no names in the verdict row, no new reviewer codes.

---

## 2e. AI-use cases (added 10 Dec 2026)

Two submissions flagged for AI use by human reviewers (permission P17): `sub-151` (Aug 2026, spotted by a reviewer and shared by the coordinator as an example; older template) and `sub-152` (Dec 2025, suspected, with no work shown and answers not on the Answers tab; template version not detected). Group `ai_use` (`held_back` = `ai_use`; `evaluate.py --set ai_use`); neither is in the working set or batch 2. Downloaded from Google Drive (the Slack attachments were a Drive preview and a 0-byte file); both contain the full raw data. Reviews: `reviewer-03`, 3,2,3,2,2,3, No; `reviewer-02`, 3,2,2,2,2,1, No. Anonymised: PASS, no names in the verdict rows. Case statements were written from the reviewers' Slack comments, without opening the files.

---

## 2b. How results will be judged (added 30 Nov)

**Reviewer scores are noisy ground truth:**

- one test case was dropped because its scores were entered wrongly (sub-104);
- about 20 reviewers, trained by pairing, aren't calibrated against each other;
- the form's "2" isn't defined (P12).

So the skill isn't expected to match every score exactly.

- **The tool:** `tests/scripts/evaluate.py` compares the skill's structured results (`tests/outputs/<id>.json`, the JSON block defined in `SKILL.md`, written by `post_run.py`) with `verdicts.csv`.
- **What it reports:**
  - Yes/No agreement, overall and per group;
  - per-question agreement at three tolerances (exact, within 0.5, within 1), plus the mean difference;
  - a list for human review: every score more than 1 point off, and every recommendation mismatch.
- **Working vs held back:** run on the 13 working submissions while iterating (`--set working`). The 6 held-back ones (`--set held-back`) were used for the final check on 1 Dec, and shouldn't be tuned on.
- **What gets committed:** skill outputs stay local (git-ignored, because they may quote candidates' written answers). Summaries saved with `--save` go to `tests/results/`, which is committed; they contain IDs and numbers only.
- **Reviewer scores are taken as given** (P25 dropped, 2 Dec): they are the reviewers' decisions, so the skill is measured against them as they stand.

---

## 3. Anonymisation procedure

**Scripts** (in `tests/scripts/`):

- **`survey_xlsx.py`** (removed 1 Dec; in git history at commit `5979010`): reported where personal data could sit in a submission. Counts only.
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
