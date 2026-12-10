# Rebuild brief: excel-assessment-grading

The reference for what the skill must do and why. It brings together Toby's review of the original skill, the stakeholder replies and channel history (`notes/archive/`), the reference comparison, the test-set work, and the codes in `notes/knowledge-inventory.md` (K, D, C) and `notes/open-questions.md` (P).

Written 1 December 2026 and condensed the same day, once the skill was built and tested. The salvage list, the superseded statements and the build sequence were dropped; they're in git history at commit `5979010`. Where this brief and an older note disagree, this brief wins. Where it and `SKILL.md` disagree on how to grade, `SKILL.md` wins.

---

## 1. Purpose and scope

- **What it is:** a Claude skill that grades a candidate's completed Opensignal Excel exercise for Market Research Analyst roles (Part A, Q1–Q6).
- **Why:** reviewers grade by hand. The goal is a skill the scoring crew can trust enough to roll out, needing fewer reviewers and less time per review (Joni, 17 Nov).
- **What it does (D1):**
  - it **traces** each mistake to its first wrong step;
  - it acts as a **first-pass grader**, scoring each question 1–3 and suggesting Yes/No on a phone screen.

  The reviewer always decides.
- **Who uses it:** reviewers, who already know which candidate they're grading.
- **What ships:** only `excel-assessment-grading/`. Keep that name so the new version installs as an update.
- **Out of scope:**
  - Part B (the current template has none; out of scope, P3 resolved 2 Dec);
  - hiring decisions;
  - deciding whether a candidate used AI (it only flags);
  - other exercises.


---

## 2. The exercise

**The exact candidate-facing text is in `excel-assessment-grading/references/exercise-instructions.md`.** Judge instruction following against that wording.

**Client and data scope:**

- **Client:** a regional strategist focused on Sprint Wireless, interested only in the Northeast and Midwest regions and in markets with a population over 500,000.
- **Data scope:** **all carriers** in those regions and markets, because win share needs every carrier's wins in the denominator.

The old key's "Client scope: Sprint Wireless only" repeated the ambiguity behind the most common Q1 error; the rebuilt key fixes it (C15).

| Q | Task | Written parts | Where the work goes |
|---|---|---|---|
| 1 | Append Region, SubRegion and Population from the CMA lookup; filter to the client's specification; paste into Workbook 1 | – | Monthly Data or cma_lkup; result in Workbook 1 |
| 2 | Monthly line chart of Sprint's overall win share, Jan–Dec 2014, on the client-filtered data | – | Workbook 2 or Workbook 1: conflicting (TD-4) |
| 3 | Sprint's 5 lowest win-share CMAs in the Northeast, Aug 2014, within the client's scope | 3a steps; 3b factors | Workbook 3 |
| 4 | % change in Sprint's win share from Jul to Aug 2014 for those 5 CMAs | 4a steps; 4b why a market might do **better** in August | Not named on the Instructions tab; Answers tab says Workbook 4 (TD-5) |
| 5 | Best-performing Midwest SubRegion over 3Q14, and its % change from 2Q14 | 5a why; what data to add | Workbook 5 |
| 6 | Compare Sprint's win share in the New York, NY CMA with the overall (Q1) win share, graphically, with "some comparisons" | Optional commentary | Workbook 6 |

**How reviewers have ruled on the wording** (channel, Nov 2026):

- "Underperforming" means lowest win share, and "best performing" means highest.
- Q4 uses Q3's five markets.
- "Defined earlier" means win share.
- Win counts aren't whole numbers because the data is sampled.

**Template defects that affect grading** (`notes/template-defects.md`; not yet sent to Joni, P19):

- **TD-1:** no percent-change or win share formula on the Resources tab.
- **TD-2:** an outdated answers-tab name.
- **TD-3:** "5 questions" for 6.
- **TD-4 and TD-5:** conflicting instructions on where Q2 and Q4 work goes.
- **TD-6:** no number of Q6 comparisons.

**Template versions (C14):** submissions built before 24 Aug 2026 lack the "Do not use AI" paragraph. That's the only wording difference found.

---

## 3. How reviewers grade today

**The scoring form:** each of Q1–Q6 is scored "1 - no, 3 - perfect", with a comment prompt:

- Q1: did they filter correctly?
- Q2: a win share chart?
- Q3: is the win share calculation right?
- Q4: is the percent-change calculation right?
- Q5 and Q6: general comments.

It ends with "Would you recommend moving this candidate onto the next round (phone screen)?" (Yes/No) and free comments. What a 2 means isn't defined, and reviewers use half-points (P12).

**What reviewers weigh, most to least decisive** (Joni's analysis of 240 evaluations, 25 Nov):

1. **Conceptual understanding is a gatekeeper.**
   - Getting win share wrong almost always means a No: raw wins, Sprint's own total as the denominator, population, or percentages summing past 100%.
   - Percent change confused with a percentage-point difference is heavily penalised (but see TD-1).
2. **Instruction following matters a lot, because errors cascade.**
   - The Sprint-only Q1 filter is the most common mistake (about 541 rows instead of 2,657). It's docked once if the candidate recovers, and is usually a No if it runs through everything.
   - Also docked: CMA vs SubRegion, ignoring the Resources definitions, answers not on the Answers tab, a single Q6 comparison.
3. **Attention to detail and analytical storytelling are the tiebreaker.**
   - Sanity checks: Q3/Q4 August figures match, impossible values are caught.
   - Formatting: sorted tables, no 10-digit decimals.
   - Writing: typos, run-ons, text pasted across 3b/4b/5a. These can turn a perfect score into a No (see P26).
   - Explaining *why* a trend happened.
4. **Excel skills are a baseline, valued for clarity.**
   - Pivots plus simple lookups are preferred; helper columns and SUMIFS are fine if visible.
   - Hardcoding is a red flag.
   - Over-engineered formulas raise suspicion of AI use.
5. **Authenticity (a 2026 trend):** suspected AI use is now a standalone reason for rejection. The skill flags it but never lets it change scores or the recommendation (D7).

**Reviewer practice from the channel:**

- A correct answer with no work shown gets a 3 plus a flag; the skill does the same (P8, resolved 2 Dec).
- IFERROR in simple formulas looks odd.
- Some reviewers check both the Excel and the Google Sheets version (D3, P9).
- **Sprint-only filter (P7, resolved 2 Dec):** dock Q1; score each later question on its own correctness; name one root cause (Joni's 25 Nov description of practice).
- **Each submission is judged on its own merit** (Toby, 2 Dec): never calibrated to a pass rate or to hiring outcomes.
- **Ground truth is noisy:** about 20 reviewers, trained by pairing, aren't calibrated against each other. Their scores are taken as given (P25 dropped, 2 Dec).

---

## 4. Expected answers

`excel-assessment-grading/references/answer-key.md` holds the expected answers and the "wrong path" figures. Every figure was recomputed from the template's raw data on 1 Dec and matches the 2021 key, apart from these corrections:

- **C8:** New York is 13.2% below overall; the 2021 key had the direction wrong.
- **4b:** now asks about *better*, not worse.
- **C15:** the client scope is reworded (§2).

Model answers for the written questions are partial (K4, P11). Until Joni supplies better ones, the bar is: logical, directionally plausible, consistent with the candidate's own numbers.

---

## 5. What the file can and can't tell you

From the 19-file test set (`notes/test-set-plan.md` §4):

- **Decide check by check from what's in the file (C11).** Routes don't have fixed profiles. Of 19 files: 3 have pivot data, 13 have pivot definitions, 19 have chart objects, 5 also have chart pictures, and 6 have no pivots at all.
- **Never read missing pivots or missing pivot data as hardcoding.** "Didn't use pivots" can't be told apart from "pivots lost on export".
- **Provenance (C13):** the file may have passed through Google Drive or Sheets. Report what it shows; list possible losses under "not verified".
- **Template variant (C14):** with no AI rule in the file, AI use isn't an instruction breach, but it's still flagged.
- **Formats seen:** `.xlsx`, `.xlsb.xlsx` (an xlsx despite the name), and Google Sheets exported to xlsx. Fail clearly on anything else.

---

## 6. Rules the skill follows, and what changes next

Updated 9 Dec after the human reviewers' answers. `SKILL.md` follows the "Now" column; the "Next" column is decided work not yet built.

| Q | Topic | Now | Next |
|---|---|---|---|
| P5 | Percentage-point difference vs percent change, while the formula is missing (TD-1) | Score the calculation as done, without docking for the definition; note it | Deferred until human reviewers have tried the skill |
| P6 | Are 2+ Q6 comparisons required? | Note a single comparison; don't dock. Judge Q6 on the comparison, not on numbers inherited from earlier mistakes | Deferred |
| P7 | Sprint-only filter | Dock Q1; score each later question on its own correctness; name one root cause | Resolved 2 Dec |
| P8 | Correct answer, no work shown | Score the answer; flag the missing work | Resolved 2 Dec |
| P9 / D3 | Excel vs Google Sheets version | Grade the file given; list route losses under "not verified" | Deferred |
| P12 | Whole or half points; what a 2 means | Whole points; 2 = partly correct | Accepted as the working definition (no demo transcript exists) |
| P21 | Where Q2/Q4 work goes | Accept any Workbook tab | Deferred |
| P26 | Written answers | A tiebreaker in the Yes/No only | **Decided 9 Dec:** an "attention to detail in written answers" flag (low / medium / high, with where and why), at the top of the report when medium or high; the Yes/No stays on the work. Bullets, shorthand and isolated typos don't count; medium/high only for nonsensical or illogical answers, contradictions with the candidate's own numbers, pasted answers, or repeated significant mistakes. Never judge English proficiency (Jeremy, 9 Dec) Every signal, for this flag and AI use, gives the location (question; sheet and cell or text box) and an exact quote, so the reviewer can check it |
| D7, P26 | AI-use flag | Level none / low / medium / high; never changes scores or the Yes/No | **Decided 9 Dec:** low / medium / high only ("low" may read "no noticeable AI signature"); never state certainty |
| P11 | Model answers for the written questions | Logical, plausible, consistent with the candidate's own numbers; the 2021 key's one-liners as reference points | **Decided 9 Dec:** distill model answers from the 2021 key and draft the missing ones (3a, 4a, updated 4b, 5a data sets) for human review |
| P24 / D6 | Anonymise first? | No: the reviewer gives the file and an optional label; the skill doesn't repeat names | Deferred |
| P27 | Where results go | Chat report plus JSON block | **Revised 10 Dec:** also return an HTML report laid out like the scoring form, plus the JSON file; the reviewer fills in the form. Nothing is written to the responses sheet |
| P18 / D2 | Fetch the live template at run time? | Use `references/exercise-instructions.md`; re-extract when the template changes | Resolved 9 Dec: keep our own copy |

---

## 7. Testing

- **Test set:** 30 anonymised submissions: 14 working (including `sub-131`, added 10 Dec), 6 held back, and batch 2 of 10 (added 3 Dec, held back) with reviewer scores in `tests/inputs/verdicts.csv`. Groups: fail, border_yes, border_no, strong, top, high_no. All file routes are covered, and 5 use the older template.
- **How runs work:** `tests/skill-evals/README.md`. Answers are sealed, runs are isolated, and `post_run.py` then `evaluate.py` produce the summaries in `tests/results/`.
- **The held-back set has been used** (1 Dec). Further iteration should use the working set only.
- **To add later:** the 2 flagged AI-use cases and Jeremy's 3 hand-graded assessments (K10, K11), from the candidates' original attachments where possible (C13).

---

## 8. Sources

| Topic | File |
|---|---|
| Original review | `notes/archive/excel-assessment-grading-review.md` |
| Stakeholder replies, including Joni's weighting (§8) | `notes/archive/excel-assessment-slack-responses.md` |
| Channel history | `notes/archive/excelassessment-channel-extract.md` |
| Inventory (K), decisions (D), conflicts (C) | `notes/knowledge-inventory.md` |
| Open questions (P) | `notes/open-questions.md` |
| Template defects (TD) | `notes/template-defects.md` |
| Test set and file checks | `notes/test-set-plan.md` |
| Verbatim exercise text | `excel-assessment-grading/references/exercise-instructions.md` |
| Original skill (reference copy) | `resources/old-skill/excel-assessment-grading/` |
