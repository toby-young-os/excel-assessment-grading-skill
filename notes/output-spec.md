# Skill output spec (draft)

What the rebuilt skill produces for each submission. Written 30 Nov 2026, before the skill exists, so the output can be compared with reviewer verdicts (`tests/inputs/verdicts.csv`) using `tests/scripts/evaluate.py`.

**Status: draft.** The points marked **OPEN** depend on open questions or decisions.

## 1. Two outputs per run

1. **A report for the reviewer**, in chat. Sections, in this order:
   1. Bottom line
   2. Scores (mirroring the scoring form)
   3. Root causes and cascades
   4. Written answers
   5. AI-use concern
   6. Not verified
2. **A structured result** (JSON), printed as the last block of the report, with the fields below. The evaluation runner saves it as `tests/outputs/<id>.json`.

## 2. Structured result fields

| Field | Type | Meaning |
|---|---|---|
| `id` | string | Submission label. In tests, the `sub-NNN` ID; in real use, whatever the reviewer supplied (see D6) |
| `scores` | object `q1`…`q6` → number | One score per question on the form's scale: **1 = no, 3 = perfect**. **OPEN (P12):** whole points only, or halves too (reviewers used 1.5 and 2.5 fourteen times) |
| `comments` | object `q1`…`q6` → string | One short comment per question, answering the form's prompt (Q1: filtering; Q2: the win share chart; Q3: the win share calculation; Q4: the percent-change calculation; Q5, Q6: general) |
| `recommendation` | `"Yes"` / `"No"` | Move to a phone screen? This is a first-pass suggestion; the reviewer decides (D1) |
| `recommendation_reason` | string | One or two sentences, using Joni's weighting: conceptual understanding > instruction following > attention to detail and storytelling > Excel skills |
| `root_causes` | list of objects | For each miss: `question`, `first_wrong_step`, `cascades_to` (list of questions), `kind` (`conceptual` / `instruction` / `detail` / `excel`) |
| `ai_use` | object | `level` (`none` / `low` / `medium` / `high`) and `signals` (list). Set `instruction_applies: false` when the file's instructions have no AI rule (C14) |
| `file_checks` | object | What the file allowed: `pivot_definitions`, `pivot_records`, `chart_objects`, `chart_pictures` (counts), `google_markers` (bool), `template_variant` (`current` / `older` / `unknown`) |
| `not_verified` | list of objects | Each check that couldn't run: `check`, `reason` (e.g. "no pivot records", "chart only as a picture") |

**Example** (shape only; the values are illustrative):

```json
{
  "id": "sub-000",
  "scores": {"q1": 3, "q2": 3, "q3": 2, "q4": 1, "q5": 3, "q6": 2},
  "comments": {"q1": "Filtered correctly (2,656 rows).", "q2": "...", "q3": "...", "q4": "Used a percentage-point difference.", "q5": "...", "q6": "One comparison only."},
  "recommendation": "No",
  "recommendation_reason": "Percent change misunderstood (conceptual); otherwise solid.",
  "root_causes": [{"question": "q4", "first_wrong_step": "new - old instead of (new - old)/old", "cascades_to": [], "kind": "conceptual"}],
  "ai_use": {"level": "none", "signals": [], "instruction_applies": true},
  "file_checks": {"pivot_definitions": 5, "pivot_records": 0, "chart_objects": 4, "chart_pictures": 0, "google_markers": false, "template_variant": "current"},
  "not_verified": [{"check": "hidden-row pivot scope", "reason": "no pivot records in file"}]
}
```

## 3. Rules the output must follow

- **Never state an unverified finding as fact.** Anything inferred is labelled as inference; anything that couldn't be checked goes in `not_verified`.
- **Missing pivots or missing pivot data are not hardcoding** (C11). Only cells that hold typed values where formulas or pivots were expected count as hardcoding.
- **Don't penalise defects in the template** while they're unfixed, pending Joni's rulings:
  - the missing percent-change formula (TD-1, P5);
  - where Q2 and Q4 work goes (TD-4, TD-5, P21);
  - the number of Q6 comparisons (TD-6, P6).

  The report notes the issue without docking points. **OPEN:** replace this rule with Joni's rulings when they arrive.
- **AI use is flagged, never decided, and never changes the scores or the recommendation (D7).** A medium or high concern opens the report with a marked line. It's not an instruction breach when the file's template has no AI rule (C14).
- **No candidate names in the structured result.** Use the supplied label.

## 4. Open points

| Point | Depends on |
|---|---|
| Whole or half scores | P12 |
| How the "not penalised" template defects are scored (e.g. full marks, or the score with a note) | P5, P6, P21 |
| Where the result goes in real use (pasted into the scoring form, a results sheet, or chat only) | P24, D6 |
| Whether the Yes/No should be calibrated to a target pass rate | P23 |
