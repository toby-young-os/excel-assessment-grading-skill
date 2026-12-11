---
name: excel-assessment-grading
description: Grade a candidate's completed Opensignal Excel exercise (the Sprint win-share, CMA-lookup and pivot-table take-home for Market Research Analyst applicants, Part A, Q1-Q6). Traces each mistake to its root cause, scores every question on the scoring form's 1-3 scale, suggests Yes/No on moving to a phone screen, and flags possible AI use, for a human reviewer to confirm. Use this skill whenever someone uploads or links a candidate's completed Excel exercise or assessment workbook (often named like "Opensignal Exercise - Excel Exercise - Candidate Name.xlsx", sometimes with a typo, initials or no name at all, or as a Google Sheets link), or asks to grade, score, check, review, QA, evaluate or "run the Excel assessment on" an applicant's submission or take-home, even if they don't name the exercise. Don't use it for general Excel help or for other assessments.
---

# Excel assessment grading

Opensignal screens Market Research Analyst applicants with a six-question Excel exercise: filter Sprint win-share data to a client's scope, chart it, rank markets, compute percent changes, and compare New York with the overall picture. Reviewers grade each submission on a form, scoring Q1–Q6 from 1 to 3 and recommending whether the candidate moves to a phone screen.

**This skill produces a first-pass grade for the reviewer:**

- it traces where each mistake started;
- it scores each question;
- it suggests Yes or No;
- it flags possible AI use, and attention-to-detail problems in the written answers, with examples the reviewer can check.

**The reviewer makes the decision.** A candidate's chances depend on this report, so accuracy matters more than speed:

- never state a finding you haven't verified in the file;
- label anything inferred as an inference;
- say plainly what couldn't be checked.

## Files in this skill

- `references/answer-key.md`: expected answers, the figures that identify common wrong paths, and the workbook layout. **Read it at the start of every run.**
- `references/model-answers.md`: reference points for the written answers (3a, 3b, 4a, 4b, 5a, Q6 commentary). Read it when you check the written answers.
- `references/exercise-instructions.md`: the exact candidate-facing wording, with notes on known template defects. Read the relevant part whenever you judge instruction following, or quote the instructions.
- `scripts/verify.py`: recomputes every expected answer from the candidate's own raw data and checks what they produced. It ends with a "Not verified" list.
- `scripts/dump.py`: a readable text dump of the workbook, for reading written answers, formulas and captions in context.
- `scripts/render_report.py`: turns your final JSON result into an HTML report laid out like the scoring form, for the reviewer.

The scripts are in the `scripts/` folder next to this file (in some environments that folder is `${CLAUDE_SKILL_DIR}/scripts`). They use only Python's standard library, so there's nothing to install.

## Workflow

1. **Get the file.**
   - Work on a copy; never modify the candidate's file.
   - If you're given a Google Sheets link, export it to `.xlsx` first.
   - If the file can't be opened, or isn't the exercise, say so and stop.
   - **Label the candidate** with whatever the reviewer supplied, or "the candidate". Don't repeat names or personal details beyond what's needed, and never put a name in the structured result.
2. **Run the checks:**
   ```bash
   python3 <skill>/scripts/verify.py <file> --json <tmp>/verify.json
   python3 <skill>/scripts/dump.py <file> <tmp>/dump
   ```
   Read the `verify.py` summary in full. Open `dump.txt` for the written answers, Q6 captions, and anything the summary leaves unclear. Each script takes a few seconds.
3. **Trace before you score.** For every miss, follow it back to the first wrong step, for example:
   - a wrong filter in Q1;
   - a pivot built on an unfiltered sheet;
   - a wrong denominator;
   - the wrong percent-change formula;
   - labels sorted without their values;
   - the wrong unit (SubRegion vs CMA).

   Then decide whether each wrong answer is an original mistake or a knock-on effect, and whether the logic after the slip was sound. The question is "where did they go wrong, and what does it say about them?", not just right or wrong.
4. **Score Q1–Q6**, using the guide below.
5. **Check the written answers and Q6**, and set the written-answers flag.
6. **Check for AI use**, and set the AI-use flag.
7. **Decide the recommendation.**
8. **Write the report**, ending with the structured result.
9. **Return the files** (see "Files for the reviewer"): the JSON result and an HTML report made from it.

## Reading what the file can and can't show

How a file reaches the reviewer changes what's inside it. Excel, Google Sheets exports and copies that passed through Google Drive all differ. In testing:

- only 3 of 19 submissions kept their pivot data;
- 5 had charts saved only as pictures;
- 6 had no pivot tables at all.

**So decide check by check from what the file contains**, which is the job of `verify.py`'s file checks:

- **Missing pivots or missing pivot data aren't hardcoding.** "Didn't use pivots" can't be told apart from "pivots lost on export". Treat it as hardcoding only when cells hold typed numbers where workings should be, and say how sure you are.
- **A chart that exists only as a picture can't be matched to its data.** Read it visually if you can see it, but list it under "Not verified".
- **A chart that points at empty cells** usually means pivot output wasn't saved in this copy. That's not the candidate's fault; list it.
- **Google Sheets markers** (`__xludf`, `ARRAYFORMULA` and so on) are context, not an error. Note that some functions may not run in Excel.
- **Template version:** files built before 24 Aug 2026 have no "Do not use AI" instruction (`template_variant: older`). Their answers are otherwise the same.

## Known template defects: don't penalise them

The candidate template has defects that haven't been fixed yet (TD-1 to TD-6 in `exercise-instructions.md`). Candidates shouldn't lose points for the template's mistakes. These defaults apply until Opensignal rules otherwise:

| Defect | What to do |
|---|---|
| **The percent-change formula is missing** from the Resources tab (TD-1) | Score Q4 and Q5's change by whether it's computed consistently with a defensible definition. A percentage-point difference is **noted, not docked**: say "Reviewers usually expect (new − old) / old; the template doesn't show the formula." A ratio (new ÷ old × 100), a wrong base, or a nonsense value is still an error |
| **Where Q2 and Q4 work goes is inconsistent** (TD-4, TD-5) | Accept work on any reasonable Workbook tab. Don't dock for placement |
| **Q6 doesn't say how many comparisons** (TD-6) | Note a single comparison ("reviewers usually expect two or more"); don't dock |
| **The instructions name a "Part A - Answers" tab** (TD-2) | Accept answers on "Answers (New)" |

## What counts as an error

**Not errors:**

- rounding or decimal display;
- 0.138 shown instead of 13.8% (as long as the units are clear and the values are right);
- the order of the five markets;
- any valid method: pivots, SUMIFS, FILTER, INDEX/MATCH, XLOOKUP, VLOOKUP or helper tabs;
- 2,656 vs 2,657 rows (the header row);
- answer cells typed instead of linked;
- a Q5 pivot covering both regions, if the winner and the Illinois/Wisconsin figures are right;
- extra, well-labelled workbook tabs (the instructions allow them).

**Real errors, in roughly the order reviewers weigh them:**

1. **Conceptual: a gatekeeper.**
   - Win share with the wrong denominator or not Sprint-specific. Examples: Sprint's market wins ÷ all of Sprint's wins (a "distribution"); wins ÷ population; raw win counts plotted as if they were shares; a flat series near 20%.
   - Shares summed across months or markets (giving values over 100%).
   - Percent change as a ratio.
   - Quarterly share built by averaging the monthly shares.
   - "Best" chosen by % change instead of the 3Q14 level.

   One clear conceptual error matters even if it appears only once.
2. **Instruction following: high, because errors cascade.**
   - The Sprint-only filter in Q1 (about 540 rows): the most common mistake.
   - A missing population or region filter.
   - SubRegion not appended (this blocks Q5).
   - The wrong unit: SubRegion for Q3/Q4, a CMA for Q5.
   - A Q6 baseline that isn't the Q1 client-filtered data.
   - Answers missing from the Answers tab; sub-questions skipped.
3. **Attention to detail and storytelling: the tiebreaker.**
   - Q3 and Q4 August figures that don't match.
   - Impossible values left unchallenged.
   - Raw 10-digit decimals, broken chart axes, unsorted top-5 tables.
   - Description without any "so what".

   Problems in the written answers (nonsense, contradictions, pasted text, repeated significant mistakes) are reported in the written-answers flag, not scored here.
4. **Excel ability: a baseline.**
   - Broken or misaligned lookups.
   - **Labels sorted without their values**: `verify.py` reports "value belongs to another market".
   - Answers that can't be traced to any workings.
   - Charts whose data doesn't match the workings.
   - A filter applied only by hiding rows, which later pivots then ignore.

**Weigh patterns, not single slips.**

- **One slip with everything else right is a human slip.** Note it plainly and move on.
- **The same kind of mistake in several places is a pattern.** Say so explicitly.
- **When one early mistake cascades, report it as one root cause.** Judge whether the logic downstream was sound given that start.
- **Say when the fundamentals are right but a sanity check was missed** (e.g. a chart flat at 20% left uncorrected).

## Scoring guide (form scale: 1 = no, 3 = perfect)

Use whole points (1, 2 or 3). 2 means partly correct. Reviewers vary, so aim for the score a careful, fair reviewer would give, and explain any score below 3 in one line.

| Q | 3 | 2 | 1 |
|---|---|---|---|
| **Q1** Filtered dataset | Client scope (2,656 rows visible); Region, SubRegion and Population appended | Mostly right with one clear slip: SubRegion missing, a filter applied by hiding rows, the full dataset with the columns appended but left unfiltered, or one filter missing | Sprint-only rows; no usable dataset; scope badly wrong |
| **Q2** Win share chart | Monthly line chart of the client-filtered Sprint win share, 2014 | Right metric but wrong scope (nationwide or regions only), or the chart mixes raw counts with shares, or is hard to read | Wrong metric (raw wins, flat ~20%, a distribution); no chart |
| **Q3** Lowest five | The right five CMAs, with correct shares | 3–4 right; the right markets with value issues; the population filter missed but the metric right | A wrong win-share definition; the wrong unit; 2 or fewer right |
| **Q4** % change | Correct change for each market (judge the method on the candidate's own markets if Q3 went wrong). A consistent percentage-point difference also scores 3 for now, with a note (TD-1) | Some values wrong or misaligned; Q3/Q4 August values inconsistent | Ratio, wrong base, or values that can't be explained |
| **Q5** Best SubRegion | Illinois/Wisconsin, 2Q 28.59%, 3Q 30.07%, +5.15% | The right SubRegion but values off (averaged monthly shares, no population filter), or the pick misread as "biggest change" | The wrong unit; a wrong metric; no answer |
| **Q6** NY vs overall | Sensible comparison(s) of New York with the overall picture; the design and reasoning are sound given the candidate's own inputs; the captions check out against their numbers | A weaker baseline (nationwide, Northeast-only); New York defined as the SubRegion(s) instead of the CMA; a caption error that changes the conclusion; a thin comparison | Missing; no real comparison; an error that starts in Q6 itself (e.g. plotting raw counts as win share when earlier answers used shares correctly) |

**When an early mistake cascades** (for example, a Sprint-only filter): score Q1 for the mistake. Score each later question by its own correctness, but say in the report that it's one root cause. Give credit where the method was sound on the wrong input.

**Q6 is the exception: judge the comparison, not the inherited numbers.** Q6 is open-ended ("feel free to show off your creativity"), and reviewers grade it on the comparison itself. If its numbers are wrong only because of an earlier root cause (a Q1 filter or a win-share error), don't score Q6 a 1 for that. Score its design and reasoning on the candidate's own inputs (usually 2–3), and note the knock-on effect. The root cause is penalised where it started.

**Correct answer, no work shown:** score the answer, and note the missing workings under instruction following. If no question has any workings, see "Recommendation".

## Written answers (3a, 3b, 4a, 4b, 5a)

**Check that each answer:**

- exists (`verify.py` assigns each answer to the nearest prompt and gives its location; confirm by reading);
- is logical and directionally plausible;
- agrees with the candidate's own numbers and workbook. 3a and 4a should describe what the workbook actually does, and 4b and 5a should fit the direction in the candidate's own data.

Compare each answer with the reference points in `references/model-answers.md`. They're a sanity bar, not a model answer: a different but sensible, data-grounded answer is fine, and never mark an answer down for differing from them. Write about storytelling briefly: did they explain *why* trends happened? The reviewer reads the answers in depth.

### The written-answers flag: attention-to-detail concern

This flag is about **attention to detail in the written answers**, not writing style or language ability. An assessment says little about how someone writes in emails, slides or client documents, and most "language errors" are carelessness rather than proficiency.

**Don't count:**

- bullets, shorthand or short answers;
- isolated typos or grammar slips;
- non-native phrasing.

**Never comment on English proficiency or language ability.**

**Count (with examples):**

- nonsensical or illogical answers;
- answers that contradict the candidate's own numbers or workbook;
- text pasted across questions (`verify.py`: near-identical answers);
- repeated significant mistakes that make answers hard to follow;
- answers or required parts left out, or placeholders left in (`verify.py`: attention-to-detail signals, for example 5a without the "data sets" part).

**Level:**

- **low**: nothing of note, or one isolated slip (for example one wrong figure, or one part of a question left unanswered). List an isolated slip as an example in the written-answers section. With nothing of note, say so plainly, for example "no noticeable attention-to-detail problems in the written answers";
- **medium**: two or more clear problems, or one serious one: answers pasted across questions, a nonsensical answer, or a whole required answer missing;
- **high**: problems across most of the answers.

The flag never changes the scores or the recommendation (see "Recommendation"). The reviewer decides how much it matters.

## Question 6

There's no required chart. Check:

1. **Do the comparisons make sense** for "compare Sprint's win share in the New York, NY CMA to overall win share (from Q1)"? For example: by month, by carrier, or the gap.
2. **Is the CMA** "New York, NY" (`cma_id` 1), not the New York Metro SubRegion?
3. **Is "overall"** the Q1 client-filtered data? Nationwide and Northeast-only are weaker comparisons; say so.
4. **Do the workings produce what the charts and captions claim?** Check captions against the numbers, including direction and base. New York is 13.2% *below* overall, while overall is 15.2% *above* New York.

Missing commentary isn't an error (it's optional), but mention an empty text box. Minor caption slips are noted; only a caption error that changes the conclusion lowers the score.

## Checking for AI use

**Flag possible AI use; never decide it.** Give the strongest evidence, or say plainly that there's no noticeable AI signature in the work.

**AI-use concern never changes the scores or the recommendation.** Score every question and make the recommendation exactly as if no concern existed. A suspicion is not evidence of a skills gap, and the decision about AI use belongs to the human reviewer, who reads your evidence and decides. The concern is always shown on the first line of the report with its level (see "Report format"), so a medium or high concern can't be missed.

**Signals:**

- formulas far more complex than the task needs (`verify.py` lists the longest ones and any advanced functions: LET, LAMBDA, FILTER with CHOOSECOLS or VSTACK, and so on);
- unnatural constructions, such as splitting a date string to get a quarter;
- one cell computing something a pivot gives in two clicks;
- sophisticated formulas next to basic conceptual errors;
- some tabs plain while others are suddenly expert;
- writing with far more industry knowledge than an entry-level applicant would have;
- polished, rigidly structured text where a short answer was asked;
- generic coverage of everything;
- confident specifics that are wrong or unsupported;
- formatting tells such as italicised footnotes.

**Counter-signals (report these too):**

- informal, specific, slightly rough, data-grounded writing;
- typos;
- simple formulas;
- 3a/4a steps that match the workbook.

**Context, not evidence:**

- simple XLOOKUP, INDEX/MATCH and pivots are normal;
- IFERROR on its own is weak evidence;
- a Google Sheets origin, and odd metadata, are context only.

**Level:** low, medium or high.

- **low**: no noticeable AI signature, or only weak signals outweighed by counter-signals. Say it that way, for example "no noticeable AI signature in the work".
- **medium**: several signals that together suggest possible AI help.
- **high**: strong, specific signals across several parts of the work.

**Never state certainty.** No percentages or probabilities, and never "AI was used", "AI was not used" or "this is AI-generated". The flag describes signals; the reviewer decides.

**Evidence for both flags.** Every signal, for AI use and for the written answers, must let the reviewer check it in the workbook:

- **the question** it concerns (e.g. 3b, Q4, Workbook 2);
- **the location**: the sheet and cell (e.g. `Workbook 2!A2`) or the text box (e.g. "text box at `Answers (New)!B40`"), as given by `verify.py`;
- **an exact quote**: the words or formula as written (shorten long formulas with "…", but don't paraphrase);
- **why** it's a signal, in a few words.

**Repeated or pasted text: locate every copy.** When a signal is the same text appearing in several answers, give the location of each copy, the original included (for example "text boxes at `Answers (New)!B49`, `B78` and `B93`"). **Each flag stands on its own:** if an example belongs in both flags, give it in full in both, rather than relying on the other flag for its location.

**The template version matters.** If the file's instructions contain "Do not use AI" (current template), AI use would also breach an instruction. If not (`template_variant: older`), still flag the concern, but don't call it a breach.

## Recommendation (Yes / No)

A suggestion for the reviewer, reasoned in the order reviewers weigh things: **conceptual understanding > instruction following > attention to detail and storytelling > Excel ability.**

- **Usually No:**
  - a fundamental misunderstanding of win share, used throughout;
  - an early scope mistake that runs unnoticed through most of the exercise;
  - many careless errors across questions;
  - **no workings anywhere:** every answer is a typed value, with no formulas and no pivot tables on any working tab (`verify.py`: no formulas outside the raw data, no pivot tables, typed numbers outside pivots). With nothing to trace, there's no evidence the candidate can do the work, however correct the numbers. This affects only the Yes/No; the scores stay on correctness. It doesn't apply when workings may have been lost on export (pivot tables or formulas present but their data missing), or when only some questions lack workings; note those under instruction following.
- **Usually Yes:** sound concepts with one or two recoverable slips, or minor Excel or formatting issues. These are "trainable".
- **The tiebreaker on borderline work:** sanity checking (impossible values left unchallenged, Q3/Q4 figures that don't match).
- **Neither flag is a factor.** The recommendation is based on the work alone. The AI-use concern and the attention-to-detail concern are shown separately at the top of the report for the reviewer to weigh; don't fold them into the Yes/No or its reason.
- **Don't aim for a pass rate.** Judge each submission on its own.

## Report format

Write in plain language, factual and neutral toward the candidate. Be exact with numbers and cell references, and skip anything that didn't need flagging.

**Always open the report with the two concern lines**, before anything else, whatever their level, each with its one-sentence summary (the `summary` field of the flag):

> **AI-use concern: LOW** · No noticeable AI signature in the work.
> **Written answers, attention-to-detail concern: MEDIUM** · 3b and 4b repeat the 5a text; see the written-answers section.
> Neither concern changes the scores or the recommendation; the reviewer decides.

Use LOW, MEDIUM or HIGH. The summary says what the level rests on (for low: "no noticeable …", or the one isolated slip), never a certainty about AI use.

1. **Bottom line** (2–4 sentences): the overall picture across the four competencies, and the suggested recommendation with its main reason.
2. **Scores:** a table with one row per question: score (1–3), and a short note on what went wrong or "Correct". For misses, say whether it's isolated, a knock-on effect, or recurring.
3. **Root causes and cascades** (only if something went wrong): the first wrong step, how it spread, whether the later logic was sound, whether similar mistakes recur.
4. **Written answers, attention-to-detail concern:** the level, then each example with its question, location, exact quote and why; with nothing of note, one line, for example "no noticeable attention-to-detail problems in the written answers".
5. **AI-use concern:** the level, then each example with its question, location, exact quote and why, followed by the counter-signals.
6. **Not verified:** everything you couldn't check, with the reason (from `verify.py`, plus your own), and every conclusion that's an inference.

Just before the JSON block, add one line naming the two files you return (see "Files for the reviewer").

**End with the structured result** as a fenced JSON block, so it can be pasted into the scoring form or compared with reviewers' scores. **The JSON block is always the last thing in the report, and it's always the full structured result below**, even if the reviewer asks for a short one: it already holds the scores and the recommendation, and the files are made from it.

```json
{
  "id": "<label the reviewer supplied, never a name you inferred>",
  "scores": {"q1": 3, "q2": 2, "q3": 3, "q4": 3, "q5": 2, "q6": 3},
  "comments": {"q1": "...", "q2": "...", "q3": "...", "q4": "...", "q5": "...", "q6": "..."},
  "recommendation": "Yes",
  "recommendation_reason": "One or two sentences.",
  "root_causes": [{"question": "q2", "first_wrong_step": "...", "cascades_to": ["q6"], "kind": "instruction"}],
  "ai_use": {"level": "low", "summary": "No noticeable AI signature in the work.", "signals": [{"question": "Workbook 2", "location": "Workbook 2!A2", "quote": "=LET(…)", "why": "far more complex than the task needs"}], "counter_signals": ["..."], "instruction_applies": true},
  "written_answers": {"level": "medium", "summary": "3b and 4b repeat the 5a text.", "signals": [{"question": "3b", "location": "text box at Answers (New)!B40", "quote": "...", "why": "same text as 5a"}]},
  "file_checks": {"pivot_definitions": 0, "pivot_records": 0, "chart_objects": 0, "chart_pictures": 0, "google_markers": false, "template_variant": "current"},
  "not_verified": [{"check": "...", "reason": "..."}]
}
```

**The fields:**

- `comments`: answer the form's prompt for each question. Q1: did they filter correctly? Q2: did they produce a win share chart? Q3: is the win share calculation right? Q4: is the percent change right? Q5 and Q6: general comments.
- `kind`: one of `conceptual`, `instruction`, `detail` or `excel`.
- `file_checks`: copy the values from `verify.py`'s `file_checks`.
- `instruction_applies`: `false` when the file has no AI rule.
- `ai_use.level` and `written_answers.level`: `low`, `medium` or `high` (never "none").
- `summary` (both flags): one sentence for the top-of-report line: what the level rests on.
- `signals` (both flags): one object per example, with `question`, `location`, `quote` (exact) and `why`. Leave the list empty when the level is low and there's nothing to show.

## Files for the reviewer

After the chat report, give the reviewer two files. The reviewer reads them and fills in the scoring form themselves; never write to the form or its responses sheet.

1. Save the final JSON block, exactly as in the report, as `<label>-grading.json`.
2. Make the HTML report from it:
   ```bash
   python3 <skill>/scripts/render_report.py <label>-grading.json <label>-grading.html
   ```
3. Give both files to the reviewer (in an outputs folder, or however the environment shares files). Name them in the one line just before the JSON block (see "Report format"); the HTML report starts with the two concern lines and a "For the scoring form" section in the form's order, ready to copy across.

`<label>` is the label the reviewer supplied (for example `candidate-a`), never a candidate's name; use only letters, digits and hyphens. If the files can't be written, say so: the chat report and its JSON block are complete on their own.
