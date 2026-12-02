# Open questions: excel-assessment-grading rebuild

For Toby to review. Nothing here has been posted to Slack. Open questions are numbered **P1–P27** (renamed from Q1–Q25 on 1 Dec, so they don't clash with the exercise's questions Q1–Q6). Codes (K, C, D, OQ) refer to `knowledge-inventory.md`, and TD-1 to TD-9 refer to `template-defects.md`. Last updated 2 December 2026 (reviewed with Toby, all four rounds; reviewer copy in `reports/`). Questions are grouped by topic, then numbered.

**Status:** Open · Toby sourcing · Toby to send · Deferred

---

## 1. Scope and context

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P1 | Get a copy of the internal AI policy for applicant assessment. The template's instructions already say "Do not use AI for this exercise" and link to the public [careers page](https://www.opensignal.com/about/opensignal-careers). Does the policy limit a skill that scores and recommends? | — | Toby sourcing | K16, D1 |
| P19 | **Action, not a question.** Report the template defects in `template-defects.md` to Joni so they can be fixed. TD-1 (missing percent-change formula) is the priority | Joni | Toby to send | K19 |

## 2. Grading rulings

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P5 | Reviewers currently penalise a percentage-point difference heavily (some treat it as an automatic No; Joni, 25 Nov), but the percent-change formula is missing from the template (TD-1), so candidates never see it. Until it's fixed, should the skill follow the practice or keep accepting it (current default: noted, not docked)? | Joni | Open | C2 |
| P6 | Reviewers currently dock a point for a single Q6 comparison (Allyson's demo; Joni, 25 Nov), but the wording ("graphically show some comparisons") doesn't require two. Should the skill follow the practice or the wording (current default: note one, don't dock)? | Joni | Open | C3, TD-6 |
| P9 | Excel and Google Sheets can show a submission differently, and Google copies can lose charts or pivot data (C11). Current guidance: check both versions (Tony Yu, Dec 2025, pinned by Lisette). Can reviewers always give the skill the candidate's original emailed .xlsx rather than the Google Sheets copy? Until decided, the skill grades the file it's given and lists possible losses under "not verified" | Joni, Lisette | Open | D3, OQ6, C11 |
| P21 | Should placement of Q2 and Q4 work be penalised while the template gives conflicting workbook instructions? | Joni | Open | C10, TD-4, TD-5 |

## 3. Materials to get

| # | Question | Ask | Status | Ref |
|---|---|---|---|---|
| P11 | The answer key pinned to #excelassessment on 17 Nov 2023 ([file](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1700227496156819), [pin note](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1700227530610139)) is the 2021 key we already have, marked "DO NOT DISTRIBUTE". It has one-line model answers for 3b, 4b (old wording), 5a and Q6. Can Claude be used to read it and distill model answers, and draft the missing ones (3a, 4a, an updated 4b, the 5a data-set part) for review? Claude already read it once (Stage 0) to check the skill's answer key | Joni | Open (narrowed) | K4 |
| P15 | Can Jeremy share his 4 screenshots and the 3 hand-graded assessments he compared with the skill? | Jeremy | Open | K10 |
| P26 | Reviewers sometimes give a No to candidates with every calculation correct because of poor writing (Joni, 25 Nov). Should the skill do the same, i.e. can poor writing turn a Yes into a No on its own? In the held-back check (sub-118) the skill matched the reviewer's six scores exactly but said Yes; the reviewer said No because of poor writing (run-on sentences, errors not re-read). The scoring form has no writing criterion. Today the skill uses typos and run-on sentences only as a *tiebreaker* in the Yes/No (attention to detail), never as a deciding factor. Also open: how the skill would judge "poor writing" consistently. **Notes (2 Dec):** to be consistent, the skill would judge writing by a checklist across 3a, 3b, 4a, 4b, 5a and the Q6 caption (typos; run-on or unfinished sentences; unanswered sub-questions; text pasted across answers; answers contradicting the candidate's own numbers) and give a level (none / minor / major) with quotes. Options for what it does: **(1)** tiebreaker only, as now; **(2)** a deciding factor, where major problems mean No whatever the scores; **(3)** flag it at the top of the report like AI use, keep the Yes/No on the work, reviewer decides. Claude suggested (3). **Toby's proposal (2 Dec): option (3)**; the reviewer copy asks about (3) only | Toby, Joni | Open | K22, D7 |

## 4. Deferred

| # | Question | Status | Ref |
|---|---|---|---|
| P18 | Should the skill fetch the candidate instructions when it runs, or have them built in? Today it has a word-for-word copy (`references/exercise-instructions.md`) and also recognises the older template; fetching from Drive would need a connector and access on every reviewer's machine. The wording must be re-copied whenever the template changes (e.g. after the P19 fixes) | Open (kept 2 Dec) | D2 |
| P24 | Adopt the "anonymise before grading" design (D6)? Depends on whether the AI policy (P1) requires it, and on where reviewers want the results: pasted into the scoring form, or a separate results sheet | **Waiting on P1 (AI policy)**: only the policy can say whether it's needed | D6, P1 |
| P27 | Should the skill fill in the scoring form (a Google Form) itself, rather than only giving a chat report plus a JSON block to copy? Options: **(a)** the skill builds a pre-filled form link from its scores and comments, and the reviewer checks it and presses submit (a human stays in the loop; no extra access needed); **(b)** the skill writes directly to the form's responses sheet through the Google Sheets connector (fully automatic, but the AI records the verdict, which the AI policy may not allow). Raised by Toby, 1 Dec | Open; waiting on P1 (AI policy), and goes with P24 | D6, P24 |

---

## Resolved

| Question | Answer | Date |
|---|---|---|
| P17: Can the two flagged AI-use cases be used, anonymised, for testing? | Yes, permission granted. Aug 2026 ([thread](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1786453594888009); attachment and Drive link; spotted by a reviewer, endorsed by the coordinator) and Dec 2025 ([thread](https://comlinkdata.slack.com/archives/C066X0ACWAU/p1765980543812219); Slack file is 0 bytes, Drive link only; suspected). Check the Aug file (123 KB, unusually small) before relying on it | 2 Dec (Toby) |
| P8: Correct answer, no work shown? | Resolved: reviewers' practice is on record (Nizar and Allyson, channel): a 3 plus a note; no work anywhere earns a note on not following instructions. The skill already scores the answer and flags the missing work | 2 Dec (Toby) |
| P12: What does a 2 mean; half-points? | Dropped from the questions: the transcript of Allyson's grading demo should cover the scale. Skill default stays whole points, 2 = partly correct | 2 Dec (Toby) |
| P7: How to grade the Sprint-only filter (dock Q1 only, or cascade)? | Resolved: the skill follows reviewers' current practice as described by Joni on 25 Nov (dock Q1; score each later question on its own correctness; name one root cause). No earlier rule exists | 2 Dec (Toby) |
| P22: Should reviewers be told the 2021 key's Q6 figure ("15.2% lower") has the wrong direction? | Dropped: not relevant to the skill. The original skill's key (Jeremy) and the new one both already use the correct 13.2% | 2 Dec (Toby) |
| P13: Older form responses (2023 – Oct 2025)? | Dropped: not needed; each submission is judged on its own merit | 2 Dec (Toby) |
| P14: A shared folder of past submissions? | Dropped: not needed | 2 Dec (Toby) |
| P16: Allyson's grading demo or a written guide? | Dropped: a transcript of the demo exists | 2 Dec (Toby) |
| P25: Re-check the reviewer scores on the test set? | Dropped: the reviewer scores are the reviewers' decisions and are taken as given | 2 Dec (Toby) |
| P2: What does success look like in numbers? | Dropped: already understood from the communications with Gina | 2 Dec (Toby) |
| P3: Is Part B out of scope? | Yes, out of scope. The leftover "PART A" and "three exercises" wording stays on the defect list (TD-7, TD-8) | 2 Dec (Toby) |
| P4: Role seniority and time limit? | Dropped: not used in grading | 2 Dec (Toby) |
| P20: Can the "Hired" tab be used? | Dropped: not relevant. Each submission is judged on its own merit, not against hiring outcomes or wider statistics | 2 Dec (Toby) |
| P23: The 30% vs 57% pass rate | Dropped for the same reason: each submission is judged on its own merit; the skill is never calibrated to a pass rate | 2 Dec (Toby) |
| Does AI-use concern affect scores or the recommendation? | No (D7). Scores and Yes/No are based on the work alone; a medium or high concern is highlighted at the top of the report for the reviewer to decide | 1 Dec (Toby) |
| Tracer or scorer? | Both: trace mistakes as now, and act as a first-pass grader that scores and recommends | 26 Nov (Toby) |
| Archive the review file? | Yes, once the brief is written | 26 Nov (Toby) |
| Post questions in Slack? | No. Open questions go in this file | 26 Nov (Toby) |
| Can Drive and Slack files be downloaded? | Yes. The template came from Drive and the answer key from Slack, both saved to `templates/` and `resources/` | 26 Nov |
| P10: Does the 2021 key still match the template? | Yes for every number: the raw data is identical and all answers recompute. Exceptions: the 4b model answer (old wording) and the Q6 commentary (direction wrong), both already corrected in the skill | 26 Nov (comparison) |
| Was the Sprint-only wording changed? | Yes, a comma was added after "Sprint Wireless". Grading of the mistake is still open (P7) | 26 Nov (comparison) |
| How should identity data be anonymised? | Replace with the submission ID (option C), including `creator`; never empty. Procedure tested on 6 submissions, all PASS (`test-set-plan.md`) | 26 Nov (Toby) |
| Was the percent-change formula fixed? | No. It's missing from the current template (TD-1). The grading ruling is still open (P5) | 26 Nov (comparison) |
