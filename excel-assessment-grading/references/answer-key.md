# Answer key and diagnostics

Expected answers for the Opensignal Excel exercise (Part A, Q1–Q6), plus reference figures for recognising the common wrong paths.

- **Use as a reference, not a copy-check.** The scripts recompute the answers from each candidate's own raw data, which catches altered or mis-pasted data. Use these figures to interpret what the candidate did, and to work out *which* mistake a wrong number comes from.
- **Verified:** 1 Dec 2026 by recomputing every figure from the current template's raw data (`tests/scripts/verify_answer_key.py` in the development repo, removed after use; recover it from commit `5979010`). The figures match the 2021 answer key, apart from the corrections listed in §7.
- **Exact candidate wording:** see `exercise-instructions.md`.

## 1. Setup

**Data:**

- **`Monthly Data`:** 39,339 rows. Columns: `Month_Year`, `cma_id`, `cma_name`, `Winner`, `Wins`. Covers 2014, monthly.
- **`cma_lkup`:** 716 rows. Columns: `cma_id`, `region`, `Subregion`, `pops`.
- **Winners (5):** AT&T Wireless, Sprint Wireless, T-Mobile Wireless, Verizon Wireless, All Other Carriers.
- **Regions:** MidWest, Northeast, South, West. Note the spelling "MidWest".
- **Wins aren't whole numbers.** The data is a sample, cleaned by Opensignal's algorithms. That's expected, not an error.

**Client and scope:**

- **Client:** a regional strategist focused on Sprint Wireless.
- **Scope:** markets (CMAs) in the **Northeast and MidWest** regions with **population > 500,000**, and **all carriers' wins** in those markets. The client cares about Sprint, but win share needs every carrier's wins in the denominator.
- **The most common Q1 error:** filtering the data to Sprint's rows only. It leaves about 540 rows and makes win share impossible to compute.

**Definitions:**

- **Win share** = carrier's wins ÷ all carriers' wins, for the same geography and period.
- **Quarterly win share** = summed wins over the quarter's months, not an average of the monthly shares.
- **Percent change** = (new − old) ÷ old. For example, 25.7% → 28.3% is **+10.1%**. A percentage-point difference (+2.6 pp) is a different measure.
- **Quarters:** 1Q = Jan–Mar, 2Q = Apr–Jun, 3Q = Jul–Sep, 4Q = Oct–Dec.

**Read with the template's known problems in mind** (`exercise-instructions.md`):

- the formula examples on the Resources tab are missing (TD-1);
- the instructions name a "Part A - Answers" tab that's now called "Answers (New)" (TD-2);
- the Q2 and Q4 workbook instructions conflict (TD-4, TD-5);
- Q6 doesn't say how many comparisons (TD-6).

Submissions built on the older template have no "Do not use AI" paragraph.

## 2. Expected answers

### Q1: filtered dataset in Workbook 1

- **2,656 data rows** (2,657 with the header): Northeast 1,362, MidWest 1,294.
- **CMAs in scope:** 23 in the Northeast, 22 in the MidWest.
- **Smallest population in scope:** 510,541. No CMA sits at exactly 500,000, so `>` vs `>=` makes no difference.
- **Appended columns:** Region, SubRegion and Population. **SubRegion is needed for Q5**: a dataset without it can't answer Q5 at the right level.

### Q2: monthly Sprint win share, client-filtered

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 13.1% | 12.7% | 14.4% | 17.9% | 22.8% | 23.1% | 13.3% | 23.2% | 29.3% | 30.6% | 26.0% | 28.8% |

- **The July dip** (13.3%) between June and August is real; a good candidate may comment on it.
- **There are no Q2 answer cells.** The answer is a line chart on the Answers tab, plus the workings (a pivot or formulas) in Workbook 2. The Answers tab says Workbook 1 (TD-4), so accept either.

### Q3: five lowest Sprint win shares, Northeast CMAs in scope, August 2014

| # | CMA | Aug 2014 |
|---|---|---|
| 1 | Northeast Pennsylvania, PA | 10.26% |
| 2 | New Jersey 2 - Ocean | 12.89% |
| 3 | Boston-Lowell-Brockton-Lawrence-Haverhill, MA-NH | 14.42% |
| 4 | Long Branch-Asbury Park, NJ | 16.11% |
| 5 | Pittsburgh, PA | 16.20% |

- **Close behind:** 6. Bridgeport-Stamford-Norwalk-Danbury, CT at 16.37%, and 7. Allentown-Bethlehem-Easton, PA-NJ at 16.38%. A slightly wrong filter can swap the 5th market.
- **Order** within the five doesn't matter.
- **"Underperforming" means lowest win share.** There's no benchmark, so it's judged on the observed data (reviewer ruling, Nov 2026).

### Q4: July → August 2014, the same five markets

| CMA | Jul | Aug | % change |
|---|---|---|---|
| Northeast Pennsylvania, PA | 9.02% | 10.26% | **+13.8%** |
| New Jersey 2 - Ocean | 10.41% | 12.89% | **+23.9%** |
| Boston-Lowell-Brockton-Lawrence-Haverhill, MA-NH | 12.91% | 14.42% | **+11.7%** |
| Long Branch-Asbury Park, NJ | 12.37% | 16.11% | **+30.2%** |
| Pittsburgh, PA | 12.47% | 16.20% | **+29.9%** |

- **All five improved.** That's why 4b asks why a market might have done **better** in August.
- **The August figures must match Q3.** Mismatches from rounding or pasting are a sanity-check slip.
- **The percent-change formula is missing from the template (TD-1),** in every template version candidates have received since at least Dec 2025. Until Joni rules (P5), note a percentage-point answer but don't dock for the definition (see §3).

### Q5: best MidWest SubRegion in 3Q14, change from 2Q14

**Illinois/Wisconsin: 3Q14 30.07%, 2Q14 28.59%, change +5.15%.**

| SubRegion (MidWest, pop > 500k) | 2Q14 | 3Q14 | % change |
|---|---|---|---|
| **Illinois/Wisconsin** | 28.59% | 30.07% | +5.15% |
| Michigan/Indiana/KY | 24.92% | 28.79% | +15.53% |
| Kansas/Missouri | 23.52% | 23.52% | +0.00% |
| Pennsylvania/WV/Ohio | 18.65% | 23.37% | +25.29% |
| Great Plains | 18.44% | 20.15% | +9.27% |

- **"Best performing in 3Q14" means the highest 3Q14 win share**, not the biggest change. Picking Pennsylvania/WV/Ohio (+25%) misreads the question.
- **The answer must be a SubRegion.** Naming a single CMA (e.g. Grand Rapids, MI) is the wrong unit.
- **A both-regions pivot is acceptable** as long as the winner and the Illinois/Wisconsin figures are right.

### Q6: New York, NY CMA vs overall (open-ended)

- **The CMA:** `cma_id` 1, "New York, NY-NJ/Nassau-Suffolk, NY/Newark, Jersey City and Paterson-Clifton-Passaic, NJ". It's not the "New York Metro" SubRegion.
- **"Overall"** means the Q1 client-filtered dataset.
- **2014 Sprint win share:** overall **22.28%**, New York **19.34%**. New York is **13.2% below** overall; overall is 15.2% above New York; the gap is 2.9 pp. Judge captions by the maths: "15.2% lower" has the direction wrong (C8).

New York, monthly:

| Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10.5% | 11.3% | 13.4% | 16.4% | 20.3% | 20.3% | 11.3% | 20.0% | 23.5% | 25.7% | 23.2% | 25.8% |

New York follows the same seasonal pattern as overall, but sits lower every month.

Full-year carrier shares, New York vs overall:

| Carrier | New York | Overall |
|---|---|---|
| AT&T Wireless | 21.1% | 22.5% |
| Verizon Wireless | 19.7% | 26.2% |
| Sprint Wireless | 19.3% | 22.3% |
| T-Mobile Wireless | 34.9% | 24.3% |
| All Other Carriers | 4.9% | 4.7% |

**Number of comparisons:** reviewers expect two or more, but the wording doesn't say so (TD-6, P6). Note a single comparison; don't dock for it.

## 3. Wrong-path reference figures

Use these to identify which mistake produced a wrong number.

### Q1 scope slips

| Mistake | Rows |
|---|---|
| Sprint rows only | 540 |
| Regions only, no population filter | 16,004 |
| Client scope (correct) | 2,656 |

### Q2 series that use the wrong scope (%, Jan–Dec)

| Series | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Nationwide (unfiltered) | 11.7 | 11.8 | 13.1 | 15.8 | 19.4 | 19.4 | 11.7 | 19.7 | 25.5 | 27.2 | 23.2 | 24.7 |
| Regions only, no population filter | 12.9 | 12.6 | 13.9 | 16.8 | 20.8 | 20.7 | 12.5 | 21.0 | 27.7 | 29.0 | 24.0 | 26.2 |
| Northeast only (pop filter) | 11.6 | 12.2 | 13.6 | 16.2 | 20.2 | 19.6 | 11.8 | 19.1 | 24.6 | 26.8 | 22.9 | 25.4 |
| MidWest only (pop filter) | 14.5 | 13.1 | 15.2 | 19.4 | 25.2 | 26.3 | 14.8 | 26.5 | 33.3 | 34.0 | 28.8 | 32.1 |

- **A flat series around 20% every month** isn't Sprint's share. 20% is 1 in 5 carriers: the numerator isn't Sprint-specific, or a per-row total has been summed into the denominator.
- **Win shares that sum past 100%**, or values like 0% or 400%, mean the shares were added across months or markets.

### Q3/Q4: wrong unit (SubRegion instead of CMA)

The Northeast has only five SubRegions, so a "top 5" made of every Northeast SubRegion is the wrong unit.

| Northeast SubRegion (pop filter) | Jul 2014 | Aug 2014 |
|---|---|---|
| Pennsylvania/WV/Ohio | 12.5% | 16.2% |
| New England | 12.8% | 17.8% |
| Philadelphia Tri-State | 11.5% | 18.1% |
| New York Metro | 11.3% | 19.7% |
| Upstate New York | 11.8% | 22.7% |

### Q4: percent change done wrong (the five correct markets)

| CMA | Ratio × 100 (wrong) | Percentage-point difference (different measure) | Correct % change |
|---|---|---|---|
| Northeast Pennsylvania | 113.78 | +1.2 pp | +13.8% |
| New Jersey 2 - Ocean | 123.91 | +2.5 pp | +23.9% |
| Boston | 111.73 | +1.5 pp | +11.7% |
| Long Branch | 130.17 | +3.7 pp | +30.2% |
| Pittsburgh | 129.87 | +3.7 pp | +29.9% |

**Ratio × 100** (new ÷ old × 100) is a conceptual error. A percentage-point difference is heavily penalised by reviewers today, but the template doesn't show the formula (TD-1). Until Joni rules (P5), note it as a different measure rather than docking for the definition.

### Q5

**Averaged monthly shares instead of summed wins (wrong):**

| SubRegion | 2Q14 → 3Q14 (averaged) | Change |
|---|---|---|
| Illinois/Wisconsin | 28.46 → 28.44 | −0.09% |
| Michigan/Indiana/KY | 24.87 → 27.58 | +10.93% |
| Kansas/Missouri | 23.49 → 22.69 | −3.42% |
| Pennsylvania/WV/Ohio | 18.45 → 22.16 | +20.08% |
| Great Plains | 18.44 → 19.53 | +5.90% |

**Regions only, no population filter** (MidWest SubRegions, 2Q14 → 3Q14):

| SubRegion | 2Q14 → 3Q14 | Change |
|---|---|---|
| Great Plains | 14.2 → 15.4 | +8.3% |
| Illinois/Wisconsin | 25.0 → 26.5 | +5.7% |
| Kansas/Missouri | 18.7 → 19.1 | +2.0% |
| Michigan/Indiana/KY | 23.0 → 26.7 | +16.3% |
| Pennsylvania/WV/Ohio | 19.3 → 23.8 | +23.2% |

**Pennsylvania/WV/Ohio exists in both regions** (Pittsburgh is in the Northeast). Without the MidWest filter it reads 18.2% → 22.8% (+25.3%). The winner and the Illinois/Wisconsin figures are unaffected, so only mention this if it changes the candidate's winner.

### Q6 baselines

| Baseline | Notes |
|---|---|
| **Client-filtered overall** (correct) | 22.28% for 2014; monthly figures as in Q2 |
| Nationwide, Northeast-only or MidWest-only | A different, weaker comparison: call it out as such (monthly figures in the Q2 wrong-scope table) |
| Mixed scope (NE + MidWest Sprint wins ÷ Northeast-only total wins) | A bogus 46.6% |

- **Annual and quarterly figures must use the same numerator and denominator scope.**
- **New York must be the CMA** (`cma_id` 1), not the New York Metro SubRegion.

## 4. Written answers: reference points

There are no full model answers yet (P11). Until there are, the bar is:

- logical and directionally plausible;
- consistent with the candidate's own numbers;
- for 3a and 4a, matching what the workbook actually does.

Flag incoherent or self-contradictory reasoning, or text pasted identically across 3b, 4b and 5a.

| Part | Reference points (2021 key, expanded) |
|---|---|
| 3a, 4a | The steps should match the workbook. Typical: filter or pivot to Northeast CMAs in scope; compute Sprint ÷ all wins; sort; then repeat for July and compute (Aug − Jul) ÷ Jul |
| 3b | Poor network performance; promotions or prices weaker than competitors'; demographics unlike Sprint's typical base; strong competitor presence |
| 4b (*better* in August) | A promotion started or returned after the July dip; seasonality (back to school, end of summer); a competitor's weakness or price change; network improvements |
| 5a | Demographics attracted to Sprint; strong network performance; less competition. Data to add: coverage or network-quality data, pricing and promotion history, store counts, demographics, churn or porting data |
| Q6 commentary (optional) | New York follows the overall seasonal pattern but sits lower all year (13.2% below for 2014); a plausible cause is more competition, e.g. T-Mobile's 34.9% share in New York |

The 2021 key's 4b answer was written for the old "worse in August" wording; the current wording is "better".

## 5. Candidate workbook layout

Find tabs and tables by content where possible. Layouts drift, and candidates rename, add or move things.

- **Tabs in the current template:** Welcome, Resources, Instructions (New), Answers (New), cma_lkup, Monthly Data, Workbook 1–6.
  - The 2021-era template named them "Part A - Instructions (New)" and "Part A - Answers (New)". Accept either, as a precaution: no current submission uses the old names.
  - Candidates may add well-labelled extra workbook tabs; the instructions allow it.
- **Answer tables on the Answers tab:**

  | Question | Header row | Answer cells |
  |---|---|---|
  | Q3 | 30 ("Market (CMA)", "Win Share %") | B31:C35 |
  | Q4 | 59 (Market, Jul, Aug, % Change) | B60:E64 |
  | Q5 | 88 (SubRegion, 2Q14, 3Q14, % Change) | B89:E89 |

- **Charts and written answers:** the Q2 chart sits near row 8. The Q6 charts sit from about row 103. The written answers are text boxes, with placeholders such as "Short answer here...".
- **Where candidates usually work:** lookup columns added to Monthly Data (columns F:H), the filtered result pasted into Workbook 1 (often as an Excel table), and pivots in Workbooks 2–6.
- **Pivot output is stored as constants.** That's normal and not hardcoding.
- **Not all files keep pivot data or chart objects.** Only some files keep pivot records (in testing, 3 of 19), and some charts survive only as pictures. Decide each check from what the file contains, and list what couldn't be checked.

## 6. Pivot behaviour worth knowing

Pivots built from a range with hidden (filtered-out) rows can still include those rows. Take a candidate who applies the population filter as an AutoFilter on one sheet, then builds pivots from that sheet: they can end up with region-only results. Pivots built from a truly filtered sheet are correct.

When the file has pivot records, compare each pivot's output with the recomputed scopes to see which scope was used. When it doesn't, say this couldn't be checked.

## 7. Where this key differs from the reviewers' 2021 key

Reviewers still grade with the 2021 key, so these are the places where the skill may deliberately disagree with them.

| 2021 key | Now |
|---|---|
| "Client scope: Sprint Wireless only" | Client = Sprint; data = all carriers in scope (C15) |
| Q6: New York "15.2% lower" than overall | 13.2% lower; overall is 15.2% *higher* (C8) |
| 4b model answer for "worse in August" | The question now asks "better" |
| Q6 mixed-scope baseline "~49%" | 46.6% (recomputed with the stated definition) |
| Illinois/Wisconsin region-only 2Q "25.1" | 25.0 (rounding) |
| Northeast-only baseline given for Jan–Mar only | Full year in §3 |
