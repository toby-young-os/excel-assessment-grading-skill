# Rebuild brief: excel-assessment-grading

The single reference for building the new skill (Stage 3). It brings together:

- Toby's review of the original skill (now `notes/archive/excel-assessment-grading-review.md`);
- the stakeholder replies and channel history (`notes/archive/`);
- the reference comparison and the test-set work;
- the conflicts (C), decisions (D) and open questions (P) in `notes/knowledge-inventory.md` and `notes/open-questions.md`.

Written 1 December 2026. Where this brief and an older note disagree, this brief wins.

---

## 1. Purpose and scope

- **What it is:** a Claude skill that grades a candidate's completed Opensignal Excel exercise for Market Research Analyst roles. That's Part A, questions 1–6.
- **Why:** reviewers grade by hand. The goal is a skill the scoring crew can trust enough to roll out, needing fewer reviewers and less time per review (Joni, 17 Nov).
- **What it does (D1):**
  - **traces** each mistake to its first wrong step, as the original skill did;
  - acts as a **first-pass grader**, scoring each question on the form's 1–3 scale and suggesting Yes/No on moving to a phone screen.

  The reviewer always makes the final decision.
- **Who uses it:** reviewers, who already know which candidate they're grading.
- **What ships:** only `excel-assessment-grading/` (`SKILL.md`, `references/`, `scripts/`). Everything else in the repo is scaffolding.
- **Name:** keep `excel-assessment-grading`, so the new version installs as an update.
- **Out of scope:**
  - Part B: the current template has none; P3 asks Joni to confirm;
  - making hiring decisions;
  - deciding whether a candidate used AI (it only flags);
  - grading any other exercise.

**Policy constraint (open, P1):** the internal AI policy for applicant assessment hasn't been seen yet. It may limit how scores and recommendations are worded or rolled out. It may also make the "anonymise before grading" design (D6) mandatory. Build so that both can be accommodated (see §6.6).

---

## 2. The exercise

**The exact candidate-facing text is in `excel-assessment-grading/references/exercise-instructions.md`.** Judge instruction following against that wording, not a paraphrase.

**Client and data scope:**

- **Client:** a regional strategist focused on Sprint Wireless, interested only in the Northeast and Midwest regions and in markets with a population over 500,000.
- **Data scope:** **all carriers** in those regions and markets. Win share needs every carrier's wins in the denominator.

Reword this when rebuilding the answer key (C15). The old key's "Client scope: Sprint Wireless only" repeats the ambiguity that leads candidates into the most common Q1 error.

| Q | Task | Written parts | Where the work goes |
|---|---|---|---|
| 1 | Append Region, SubRegion and Population from the CMA lookup; filter to the client's specification; paste the result into Workbook 1 | – | Monthly Data or cma_lkup; result in Workbook 1 |
| 2 | Monthly line chart of Sprint's overall win share, Jan–Dec 2014, on the client-filtered data | – | Workbook 2 (Instructions) or Workbook 1 (Answers tab): conflicting (TD-4) |
| 3 | Sprint's 5 lowest win-share CMAs in the Northeast, Aug 2014, within the client's scope | 3a steps; 3b factors behind underperformance | Workbook 3 |
| 4 | % change in Sprint's win share from Jul to Aug 2014 for those 5 CMAs | 4a steps; 4b why a market might do **better** in August | Not named on the Instructions tab; Answers tab says Workbook 4 (TD-5) |
| 5 | Best-performing Midwest SubRegion over 3Q14, and its % change from 2Q14 | 5a why so successful; what data sets to add | Workbook 5 |
| 6 | Compare Sprint's win share in the New York, NY CMA with the overall (Q1) win share, graphically, with "some comparisons" | Optional commentary | Workbook 6 |

**How reviewers have ruled on the wording** (channel, Nov 2026):

- "Underperforming" means lowest win share, and "best performing" means highest. There's no benchmark, so judge on the observed data.
- Q4 uses the same five markets as Q3.
- "Defined earlier" refers to win share.
- Win counts aren't whole numbers because the data is sampled.

**Template defects that affect grading** (`notes/template-defects.md`; not yet reported, P19):

- **TD-1:** the percent-change and win share formulas are missing from the Resources tab.
- **TD-2:** the instructions name a "'Part A - Answers' tab", which is now called Answers (New).
- **TD-3:** "5 questions", but there are 6.
- **TD-4 and TD-5:** conflicting instructions on where Q2 and Q4 work goes.
- **TD-6:** Q6 doesn't say how many comparisons.

**Template versions (C14):** submissions built before 24 Aug 2026 lack the "Do not use AI" paragraph, and some say "Comlinkdata". That's the only wording difference found. Older template files can't be recovered.

---

## 3. How reviewers grade today

**The scoring form** (`notes/output-spec.md` mirrors it):

- each of Q1–Q6 is scored "1 - no, 3 - perfect", with a comment prompt:
  - Q1: did they filter correctly?
  - Q2: did they produce a win share chart?
  - Q3: is the win share calculation right?
  - Q4: is the percent-change calculation right?
  - Q5 and Q6: general comments;
- then "Would you recommend moving this candidate onto the next round (phone screen)?" (Yes/No), plus free comments.

What a 2 means isn't defined, and reviewers use half-points (P12).

**What reviewers weigh, most to least decisive** (Joni's analysis of 240 evaluations, 25 Nov):

1. **Conceptual understanding: a gatekeeper.**
   - Getting win share wrong almost always means a No. Examples: graphing raw wins, using Sprint's own total as the denominator, dividing by population, or summing percentages past 100%.
   - Confusing percent change with a percentage-point difference is heavily penalised; some reviewers treat it as an automatic No. But see TD-1.
2. **Instruction following: high, because errors cascade.**
   - The Sprint-only filter in Q1 is the most common mistake (about 541 rows instead of 2,657).
   - Docked once if the candidate recovers for Q2–Q6; usually a No if it runs through everything.
   - Also docked: CMA vs SubRegion confusion, ignoring the Resources definitions, answers not on the Answers tab, and a single Q6 comparison.
3. **Attention to detail and analytical storytelling: the tiebreaker.**
   - Sanity checks: Q3/Q4 August figures should match; impossible values like 0% or 400% should be caught.
   - Formatting: no 10-digit decimals or "Dec-99" axes; sorted top-5 tables.
   - Writing: typos, run-ons, or the same text pasted across 3b, 4b and 5a can turn a perfect score into a No.
   - The "so what": explaining *why* a trend happened.
4. **Excel skills: a baseline, valued for clarity, not complexity.**
   - Pivot tables plus simple lookups are preferred; helper columns and SUMIFS are fine if the work is visible.
   - Hardcoded values are a red flag.
   - Over-engineered SUMIFS/IFERROR chains raise suspicion of AI use.
5. **Authenticity (a 2026 trend):** suspected AI use is now a standalone reason for rejection, even with every number correct.

**Reviewer practice from the channel:**

- A correct answer with no work shown gets a 3 plus a flag (Allyson). A missing workbook may be treated as one slip; no work anywhere counts against instruction following (Nizar). Still open: P8.
- IFERROR in simple formulas looks odd; use judgement.
- Some reviewers check both the Excel and the Google Sheets version, because charts render differently (D3, P9).
- **Ground truth is noisy:** about 20 reviewers, trained by pairing, aren't calibrated against each other. One test case was a score-entry error (sub-104).

**Two places where the original skill and reviewers disagree.** The rebuild must choose, pending Joni:

| Topic | Original skill | Reviewers | Until Joni rules |
|---|---|---|---|
| P6 | "No required chart… do not penalise missing commentary" | Expect 2+ comparisons and dock a point for one (C3) | Note a single comparison; don't dock (TD-6) |
| No pivots at all | "Note it; it is not by itself an error" | Hardcoding is a red flag | Penalise only cells that hold typed values with no formulas behind them; never infer hardcoding from missing pivots (C11) |

---

## 4. Expected answers and diagnostics

**Source:** `resources/old-skill/excel-assessment-grading/references/answer-key.md`. Every number was recomputed from the template's raw data on 26 Nov and matches the 2021 key (C4). Rebuild it as `excel-assessment-grading/references/answer-key.md`, keeping:

- the expected answers:
  - Q1: 2,656 data rows;
  - Q2: the monthly series;
  - Q3: the five CMAs;
  - Q4: the five changes, all increases;
  - Q5: Illinois/Wisconsin, +5.15%;
  - Q6: 22.28% overall vs 19.34% NY.
- **the "wrong path" figures**, the most valuable diagnostic content: nationwide scope, region-only, SubRegion instead of CMA, averaged quarterly shares, percent change as a ratio, a flat ~20% series, the alternative Q6 baselines, and the Pennsylvania/WV/Ohio SubRegion trap.

**Corrections to carry forward:**

- **C8:** New York is **13.2% below** overall (overall is 15.2% above NY). The 2021 key's "15.2% lower" has the direction wrong. Judge captions by the maths.
- **4b now asks why a market did *better*** in August. The 2021 key's model answer was written for "worse".
- **C15:** reword the client scope, as in §2.

**Model answers for the written questions** (partial, K4/P11): the 2021 key has one-liners for 3b, 4b (old wording) and 5a. There are none for 3a or 4a. Until Joni supplies better ones, the bar is the original skill's: logical, directionally plausible, consistent with the candidate's own numbers and workbook.

---

## 5. What the file can and can't tell you

These findings come from the 19-file test set (`notes/test-set-plan.md` §4).

- **Decide check by check from what's in the file (C11).** Routes don't have fixed profiles:

  | File content | Files with it (of 19) |
  |---|---|
  | Pivot data (records) | 3 |
  | Pivot definitions | 13 |
  | Chart objects | 19 |
  | Chart pictures (as well) | 5 |
  | No pivots at all | 6 |

  Google exports can contain pivot definitions; native Excel files often lack pivot data.
- **Never read missing pivots or missing pivot data as hardcoding.** From the file alone, "the candidate didn't use pivots" can't be told apart from "the pivots were lost on export".
- **Provenance (C13):** the file a reviewer opens may have passed through Google Drive or Sheets. Report what the file shows, and list in "not verified" anything that may have been lost.
- **Template variant (C14):** detect it from the file (does the Instructions text contain "Do not use AI"?). With no AI rule, AI use isn't an instruction breach; it's still flagged as a concern.
- **Formats seen:** `.xlsx`; `.xlsb.xlsx` (an xlsx despite the name); Google Sheets exported to xlsx. Fail clearly on anything unrecognised (`.xls`, `.xlsm`, CSV, a link the skill can't open).

---

## 6. Requirements for the new skill

### 6.1 Inputs and environment

- **Inputs:** one submission at a time, as an uploaded file, a path, or a Google Sheets/Drive file the session can export to xlsx.
- **Environment:**
  - no hard-coded paths: the original's `/sessions/*/mnt/uploads/` and `${CLAUDE_SKILL_DIR}` assumptions broke on claude.ai;
  - work on a copy, never modify the candidate's file;
  - don't show file paths in the report.
- **Dependencies:** Python 3 with `pandas` and `openpyxl`. Parse XML with a real parser, not regex.

### 6.2 Checks (scripts)

Recompute every expected answer **from the candidate's own raw data**, not only from fixed numbers. This catches altered or mis-pasted data. Then:

| Check | Notes |
|---|---|
| Q1: Workbook 1 contents | Row count, appended columns (SubRegion present?), scope (regions, population threshold), hidden-row filters. Detect a Sprint-only filter (about 540 rows) |
| Q2: chart **and** workings | Match the chart series against the reference series. **Also** check the Workbook 2 pivot or formula values (C9: there are no Q2 answer cells). Accept work in Workbook 1 or 2 (TD-4) |
| Q3/Q4: answer tables | Locate them robustly, not by fixed cells or exact header text. Check the entity type (CMA, not SubRegion). Detect percent change computed as a ratio |
| P5 | Detect a quarterly share averaged from monthly shares; SubRegion vs CMA; "best" by level, not by % change |
| P6 | Match series to reference baselines; confirm NY = the New York, NY CMA (cma_id 1), not the NY Metro SubRegion; check captions against the numbers. Count the comparisons (TD-6) |
| Pivot scope (hidden rows) | **Only when pivot records exist.** Otherwise list it under "not verified" |
| Formula vs hardcode audit | Cells with typed numbers where formulas or pivots were expected |
| Formula-complexity signals | For AI-use flags (§6.4) |
| File checks | Pivot definitions and records, chart objects and pictures, Google markers, author metadata, template variant |
| Written answers | Present? Consistent with the candidate's own numbers and steps? Pasted identically across 3b/4b/5a? |

**Hardening (from the review's §3):**

- find sheets and columns by content, not by name or position: tabs may be renamed, columns reordered, or headers shifted;
- don't use fixed scan windows;
- don't assume the header is in row 1;
- make the NY CMA match explicit (by ID);
- handle Google Sheets markers anywhere in the file;
- fail with a clear message when the template isn't recognised.

### 6.3 Scoring and recommendation

- **Scores per question** on the form's scale. Base them on the checks above, using §3's weighting to judge severity:
  - trace each miss to its first wrong step;
  - score cascaded errors once, at their root;
  - weigh patterns over single slips;
  - treat conceptual errors as serious even when they appear once.
- **Recommendation:** Yes/No with a one- or two-sentence reason in §3's order: conceptual > instruction > detail/storytelling > Excel.
- **Template defects aren't penalised while they're unfixed.** That covers TD-1 (percent-change formula, P5), TD-4/TD-5 (where work goes, P21) and TD-6 (number of Q6 comparisons). Note the issue instead. Replace this rule with Joni's rulings when they arrive.
- **Never state an unverified finding as fact.** Label inferences, and list everything unchecked under "not verified".

### 6.4 AI-use flags

Carry over the original skill's guidance, which is good, with these changes:

- **Signals:**
  - formulas far more complex than needed;
  - sophisticated formulas alongside basic conceptual errors;
  - unusually polished or expert writing;
  - formatting tells (e.g. italicised footnotes);
  - generic or overly specific LLM-style phrasing.
- **Counter-signals:** report them for balance.
- **Output:** a concern level (none / low / medium / high) with exact quotes or cell references. **Flag, never decide.**
- **No effect on grading (D7, 1 Dec):** the concern never changes the scores or the recommendation. A medium or high concern is highlighted at the top of the report for the reviewer.
- **The template variant changes how it's framed (C14):** with no AI rule in the file, it isn't an instruction breach.
- **No baseline yet (gap 5):** the two flagged AI-use cases (K11, P17) will be added to the test set later. Until then, keep the flags cautious.

### 6.5 Output

As specified in `notes/output-spec.md`:

- **a report in chat:**
  1. bottom line
  2. scores
  3. root causes and cascades
  4. written answers
  5. AI-use concern
  6. not verified
- **a structured JSON result** as the last block of the report (scores, comments, recommendation and reason, root causes, AI use, file checks, not verified).

`tests/scripts/evaluate.py` reads the JSON. Open points: whole or half scores (P12); where the result goes in real use (P24).

### 6.6 Privacy

- **No candidate names in the structured result.** Use the label the reviewer supplies.
- **Option D6, anonymise before grading:** keep it possible. The skill could run a slimmed-down anonymiser as step 0, grade the `sub-NNN` copy and return results under that ID. Decide after P1. If adopted, reuse `tests/scripts/anonymise_xlsx.py` (replace, never empty, so the evidence survives).

---

## 7. What to salvage from the original skill

Source: `resources/old-skill/excel-assessment-grading/`.

- **The answer key's numbers and wrong-path figures** (§4).
- **Recomputing from the candidate's own raw data.**
- **The hidden-row pivot check**, restricted to files with pivot records (§5).
- **Specific detectors:** percent change as a ratio; the flat ~20% series; entity type; chart series matching against reference baselines.
- **The "what counts as an error" list.** Not errors: rounding, display units, market order, any valid method, either answer-tab name, 2,656 vs 2,657 rows, typed answer cells. Real errors are grouped as conceptual, Excel, scope and instruction. Update it with §3 and §6.3.
- **The grading principles:**
  - trace to the first wrong step;
  - separate root causes from cascades;
  - weigh patterns over single slips;
  - never state unverified findings;
  - keep a "not verified" section;
  - flag AI use, never decide it.
- **The guidance on written answers and Q6**, adjusted for §3's Q6 disagreement.

**Rewrite rather than reuse:** the scripts' regex XML parsing, hard-coded sheet names and positional columns, and the environment paths.

---

## 8. Superseded statements: don't carry them forward

| Old statement (review or original skill) | Now |
|---|---|
| "The skill gives no score and no hire recommendation" | It scores and recommends (D1) |
| "Suggests a Part B exists" | No Part B in the current template (K5, P3) |
| Gap 6: "Q2 not checked through the answer cells" | Q2 has no answer cells; check the chart and the Workbook 2 values (C9) |
| Installed at `/mnt/skills/plugins/excel-assessment-grading/` | Reference copy in `resources/old-skill/`; the path depends on the environment |
| The review's §8 "prompt for a new session" | Use `PLAN.md` §7 |
| "Google exports have no pivots; Drive copies have no pivot data and charts as pictures" | Decide check by check (C11, corrected) |
| "Client scope: Sprint Wireless only" | Client = Sprint; data = all carriers (C15) |
| 2021 key: NY "15.2% lower"; 4b "worse" | 13.2% lower (C8); 4b "better" |
| "Do not penalise missing commentary / no required chart" for Q6 | Pending Joni (C3, TD-6); note a single comparison, don't dock |

---

## 9. Open questions and what the skill does until they're answered

| Q | Question | Default until answered |
|---|---|---|
| P1 | AI policy | Build as specified; keep D6 possible; don't roll out before it's seen |
| P5 | Percentage-point difference vs percent change, while the formula is missing (TD-1) | Score the calculation as the candidate did it, without docking for the definition; note the issue |
| P6 | Are 2+ Q6 comparisons required? | Note a single comparison; don't dock |
| P7 | Sprint-only filter: dock Q1 only, or cascade? | Joni's 25 Nov practice: dock Q1; if the filter runs through Q2–Q6, score each question by its own correctness and say it's one root cause |
| P8 | Correct answer, no work shown | Score the answer; flag the missing work under instruction following |
| P9 / D3 | Excel vs Google Sheets version | Grade the file given; list route-related losses under "not verified" |
| P12 | Whole or half points; what a 2 means | Whole points (1, 2, 3); 2 = partly correct |
| P21 | Where Q2/Q4 work goes | Accept any Workbook tab; don't dock |
| P23 | Calibrate Yes/No to a pass rate? | No calibration; judge each submission on its own |
| P24 / D6 | Where results go; anonymise first? | Chat report plus JSON block |
| D2 | Fetch the live template at run time? | Use `references/exercise-instructions.md`; re-extract when the template changes |

---

## 10. Testing and evaluation

- **Test set:** 19 anonymised submissions (`tests/inputs/submissions/`, git-ignored), with reviewer scores and comments in `tests/inputs/verdicts.csv`.
  - 13 are **working** and 6 **held back**.
  - Groups: fail, border_yes, border_no, strong, top, high_no.
  - All file routes are covered, and 5 use the older template.
- **Evaluate:** save each JSON result as `tests/outputs/<id>.json`, then run `tests/scripts/evaluate.py --set working`. It reports Yes/No agreement per group and per-question agreement at three tolerances (exact, within 0.5, within 1), and lists disagreements for human review.
- **Final check:** `--set held-back --save`, run once, at the end. Summaries go to `tests/results/`, which is committed.
- **Before the final check:** decide P25, whether you or Joni re-check the reviewer scores on the 19.
- **To add later:** the 2 flagged AI-use cases and Jeremy's 3 hand-graded assessments (K10, K11), using the candidates' original attachments where possible (C13).

---

## 11. Build sequence for Stage 3

1. **Answer key:** rebuild `references/answer-key.md` from the old one with the corrections in §4 (C8, C15, 4b), and the template defects and variants (§2).
2. **Scripts:** in `excel-assessment-grading/scripts/`:
   - shared helpers (a real XML parser; find sheets and columns by content);
   - file checks (§5);
   - verification (§6.2);
   - a text dump for manual reading.
   Test each script against the 13 working submissions as it's built.
3. **`SKILL.md`:**
   - workflow;
   - error rules (§7, updated);
   - weighting and scoring (§3, §6.3);
   - written answers and Q6;
   - AI-use flags (§6.4);
   - output format (§6.5);
   - the defaults in §9.
   Write the trigger description so it fires on submissions named in many ways.
4. **Run on the working set:** save JSON results, run `evaluate.py`, review the flagged disagreements, and iterate.
5. **Final check** on the held-back set, then package `excel-assessment-grading.skill` (Stage 5).

Use the `skill-creator` skill for the draft, test and iterate loop. Cowork or Claude Code suit this better than claude.ai, because there's a real test set to run.

---

## 12. Sources

| Topic | File |
|---|---|
| Original review | `notes/archive/excel-assessment-grading-review.md` |
| Stakeholder replies, including Joni's weighting (§8) | `notes/archive/excel-assessment-slack-responses.md` |
| Channel history: rulings, practice, verdicts | `notes/archive/excelassessment-channel-extract.md` |
| Inventory (K), decisions (D), conflicts (C) | `notes/knowledge-inventory.md` |
| Open questions (P) | `notes/open-questions.md` |
| Template defects (TD) | `notes/template-defects.md` |
| Test set, file checks, evaluation approach | `notes/test-set-plan.md` |
| Output format | `notes/output-spec.md` |
| Verbatim exercise text | `excel-assessment-grading/references/exercise-instructions.md` |
| Original skill (reference copy) | `resources/old-skill/excel-assessment-grading/` |
