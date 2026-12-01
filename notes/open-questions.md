# Open questions: excel-assessment-grading rebuild

For Toby to review. Nothing here has been posted to Slack. Open questions are numbered **P1–P27** (renamed from Q1–Q25 on 1 Dec, so they don't clash with the exercise's questions Q1–Q6). Codes (K, C, D, OQ) refer to `knowledge-inventory.md`, and TD-1 to TD-9 refer to `template-defects.md`. Last updated 1 December 2026. Questions are grouped by topic, then numbered.

**Status:** Open · Toby sourcing · Toby to send · Deferred

---

## 1. Scope and context

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P1 | Get a copy of the internal AI policy for applicant assessment. The template's instructions already say "Do not use AI for this exercise" and link to the public [careers page](https://www.opensignal.com/about/opensignal-careers). Does the policy limit a skill that scores and recommends? | — | Toby sourcing | K16, D1 |
| P2 | What does success look like in numbers? For example, a target time per review, a number of reviewers, or a required level of agreement with human verdicts | Joni | Open | K13 |
| P3 | Is Part B out of scope? The current template has no Part B tab, though "PART A" labels and "three exercises" remain (TD-7, TD-8) | Joni | Open (likely out of scope) | K5, D4 |
| P4 | What seniority is the role, and how long do candidates get for the exercise? No time limit appears in the template instructions | Joni | Open (probably irrelevant) | K15 |
| P19 | Report the template defects in `template-defects.md` to Joni so they can be fixed. TD-1 (missing percent-change formula) is the priority | Joni | Toby to send | K19 |
| P20 | Can the "Hired" tab (15 rows) in the form responses sheet be used? It may link verdicts to real hiring outcomes, which would make a strong test set. It contains candidate data, so it hasn't been opened | Joni | Open | K7 |
| P23 | Joni said "30% or less pass the assessment", but 57% of the 240 form recommendations are Yes. Does 30% refer to the whole hiring process, an earlier period, or something else? It affects what pass rate the skill should be calibrated to | Joni | Open | C12 |

## 2. Grading rulings

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P5 | **Not fixed (confirmed):** the percent-change formula is missing from the current template (TD-1). Until it's fixed, should the skill accept a percentage-point difference, or penalise it as reviewers do now? | Joni | Open | C2 |
| P6 | **Wording confirmed unchanged:** "graphically show some comparisons". Are two or more comparisons a firm requirement? | Joni | Open | C3, TD-6 |
| P7 | **The wording was softened:** a comma now follows "Sprint Wireless". How should the skill grade candidates who still filter to Sprint only, docking Q1 only or letting it cascade? Joni's 25 Nov summary describes the current practice; confirm it | Joni | Open (narrowed) | C5 |
| P8 | How should the skill treat a correct answer with no work shown, in one workbook or in all of them? | Joni | Open | C7 |
| P9 | When Excel and Google Sheets show a submission differently, which version counts? **Now more pressing:** the trial showed Google exports lose pivots and Drive-stored files turn charts into pictures (C11). Can Lisette keep the candidate's original emailed file for every submission? | Joni, Lisette | Open | D3, OQ6, C11 |
| P21 | Should placement of Q2 and Q4 work be penalised while the template gives conflicting workbook instructions? | Joni | Open | C10, TD-4, TD-5 |
| P22 | Reviewers who grade against the 2021 key's Q6 commentary may mark correct captions wrong ("15.2% lower" has the wrong direction). Should reviewers be told? | Joni | Open | C8 |

## 3. Materials to get

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P11 | **Partly answered:** the 2021 key has one-line model answers for 3b, 4b, 5a and Q6. Still needed: answers for 3a and 4a, an updated 4b (the question now asks "better", not "worse"), and the 5a data-set part. Joni said "Pulling this now" on 25 Nov | Joni | Open (narrowed) | K4 |
| P12 | **Mostly answered:** each question is scored 1 to 3 (1 = no, 3 = perfect), plus a Yes/No recommendation. What does a 2 mean? Is there any written guidance for reviewers on the scale? Reviewers also give half-points (1.5, 2.5; 14 times), so should the skill score in halves too? | Joni, Lisette | Open (narrowed) | K6, C7 |
| P13 | Where are the older form responses from 2023 to about Oct 2025? | Joni | Open | K8 |
| P14 | Is there a shared folder of past submissions, or do we take them one at a time from the channel? | Lisette | Open | K9 |
| P15 | Can Jeremy share his 4 screenshots and the 3 hand-graded assessments he compared with the skill? | Jeremy | Open | K10 |
| P16 | Was Allyson's grading demo (Aug 2026) recorded, or is there any written training guide? | Allyson | Open | K17 |
| P17 | Can the two flagged AI-use cases (Aug 2026, Dec 2025) be used, anonymised, for calibration? | Lisette, Nizar | Open | K11 |
| P25 | Should you or Joni re-check the reviewer scores on the 19 test submissions before the final evaluation? One case already turned out to be a score-entry error (sub-104), and reviewers aren't calibrated against each other (`test-set-plan.md` §2b) | Toby, Joni | Open | K22 |
| P26 | Should writing quality affect the phone-screen recommendation? In the held-back check (sub-118) the skill matched the reviewer's six scores exactly but said Yes; the reviewer said No because of poor writing (run-on sentences, errors not re-read). The scoring form has no writing criterion, so the skill currently doesn't weigh it | Toby, Joni | Open | K22, D7 |

## 4. Deferred

| # | Question | Status | Ref |
|---|---|---|---|
| P18 | Should the skill fetch the candidate instructions when it runs, or have them built in? | Deferred until the skill is written | D2 |
| P24 | Adopt the "anonymise before grading" design (D6)? Depends on whether the AI policy (P1) requires it, and on where reviewers want the results: pasted into the scoring form, or a separate results sheet | Deferred until P1 is answered and the skill is written | D6 |
| P27 | Should the skill fill in the scoring form (a Google Form) itself, rather than only giving a chat report plus a JSON block to copy? Options: **(a)** the skill builds a pre-filled form link from its scores and comments, and the reviewer checks it and presses submit (a human stays in the loop; no extra access needed); **(b)** the skill writes directly to the form's responses sheet through the Google Sheets connector (fully automatic, but the AI records the verdict, which the AI policy may not allow). Raised by Toby, 1 Dec | Open; depends on P1, and goes with P24 | D6, P24 |

---

## Resolved

| Question | Answer | Date |
|---|---|---|
| Does AI-use concern affect scores or the recommendation? | No (D7). Scores and Yes/No are based on the work alone; a medium or high concern is highlighted at the top of the report for the reviewer to decide | 1 Dec (Toby) |
| Tracer or scorer? | Both: trace mistakes as now, and act as a first-pass grader that scores and recommends | 26 Nov (Toby) |
| Archive the review file? | Yes, once the brief is written | 26 Nov (Toby) |
| Post questions in Slack? | No. Open questions go in this file | 26 Nov (Toby) |
| Can Drive and Slack files be downloaded? | Yes. The template came from Drive and the answer key from Slack, both saved to `templates/` and `resources/` | 26 Nov |
| P10: Does the 2021 key still match the template? | Yes for every number: the raw data is identical and all answers recompute. Exceptions: the 4b model answer (old wording) and the Q6 commentary (direction wrong), both already corrected in the skill | 26 Nov (comparison) |
| Was the Sprint-only wording changed? | Yes, a comma was added after "Sprint Wireless". Grading of the mistake is still open (P7) | 26 Nov (comparison) |
| How should identity data be anonymised? | Replace with the submission ID (option C), including `creator`; never empty. Procedure tested on 6 submissions, all PASS (`test-set-plan.md`) | 26 Nov (Toby) |
| Was the percent-change formula fixed? | No. It's missing from the current template (TD-1). The grading ruling is still open (P5) | 26 Nov (comparison) |
