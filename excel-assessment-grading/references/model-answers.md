# Model answers for the written questions

Reference points for judging the written answers (3a, 3b, 4a, 4b, 5a and the optional Q6 commentary). Q1, Q2 and the numeric parts of Q3–Q6 have no written part; their expected results are in `answer-key.md`.

**Status:** approved by Toby on 10 Dec 2026 (provisional; Jeremy White reviewing). Each section stands alone, so edit the one you need.

**How the skill uses this file:**

- **Reference points, not text to match.** They describe what a strong answer *covers*. A different but sensible, data-grounded answer is fine and is never marked down for differing from these points.
- **They inform the written-answers flag and the report's comments**, not the Q1–Q6 scores. The written-answers flag (attention to detail) never changes the scores or the Yes/No.
- **Don't count against a candidate:** bullets, shorthand, short answers, isolated typos, non-native phrasing (see the written-answers flag in `SKILL.md`).

**Sources:** the 2021 answer key (one-line answers for 3b, 4b and 5a, and the Q6 commentary), checked identical to the copy pinned in #excelassessment on 10 Dec; figures from `answer-key.md`. Items marked *(new)* were drafted on 10 Dec, not taken from the 2021 key.

---

## 3a. Steps for Q3

**Question (Answers tab):** "Please describe the steps you took to come up with the result." It refers to Q3: "What are Sprint's top 5 underperforming markets (CMAs) in the Northeast in terms of Sprint win share (defined earlier) for August 2014 that the client would be interested in?"

**A strong answer covers** *(new)*:

- starting from the client-filtered data (Workbook 1, or the same filter applied again), Northeast only;
- August 2014 only;
- win share per CMA as Sprint's wins ÷ all carriers' wins in that CMA;
- ranking the CMAs from lowest to highest and taking the bottom five;
- **and, most important, matching what the workbook actually does** (pivot, SUMIFS, helper columns: any method is fine).

**Watch for:** steps that describe something the workbook doesn't do; a description of SubRegions instead of CMAs; "lowest wins" rather than lowest win share.

**Source:** *(new)*; the 2021 key has no answer for 3a.

## 3b. Factors behind underperformance

**Question:** "What are some factors that would lead to underperformance in these markets?" (Note: the answer doesn't have to be based on this data set.)

**A strong answer covers** some of:

- poor network performance or coverage in those markets;
- promotions or prices weaker than competitors';
- a local population unlike Sprint's typical customer base;
- strong competitor presence (for example a regional carrier or a dominant incumbent);
- *(new)* weaker retail or brand presence (fewer stores, less marketing).

**Better answers** tie at least one factor to these markets, or say what data would confirm it. Generic lists are acceptable, but are worth less than specific reasoning.

**Source:** 2021 key ("Poor network performance, bad promotions/prices compared to competitors, demographic composition different than typical Sprint base, etc."), plus one *(new)* point.

## 4a. Steps for Q4

**Question:** two wordings exist in the current template. The Instructions tab has "Briefly describe the steps you took to come up with these markets"; the Answers tab has "Please describe the steps you took to come up with the result." Accept an answer to either.

**A strong answer covers** *(new)*:

- using the **same five markets as Q3** (reviewers' ruling: Q4 uses Q3's markets);
- Sprint's win share for July 2014 and August 2014 in each, from the client-filtered data;
- percent change as (August − July) ÷ July;
- and, again, **matching what the workbook actually does**.

**Watch for:** different markets from Q3 without a reason; a description of a percentage-point difference (August − July) where the answer claims a percent change. A percentage-point difference isn't marked down while the template lacks the formula (TD-1); just note it.

**Source:** *(new)*; the 2021 key has no answer for 4a.

## 4b. Why a market might do better in August

**Question:** "Why might a market have performed better in August than July?" The 2021 key answered the old "worse" wording; this section is **rewritten** for "better".

**A strong answer covers** some of *(new)*:

- a promotion starting, or returning, in August;
- seasonality, such as back-to-school demand and end-of-summer switching;
- a competitor's problem (network outage, price increase, end of a rival promotion);
- a network improvement or new coverage in the market;
- recovery from a July dip (Sprint's overall win share fell to 13.3% in July, between June and August);
- new device launches or handset deals.

**Fits the data:** all five Q3/Q4 markets *improved* from July to August (+11.7% to +30.2%), so a good answer explains an improvement, not a decline.

**Watch for:** an answer that gives reasons for doing *worse* (it answers the old question; a sign of not reading the prompt); reasons that contradict the candidate's own Q4 numbers.

**Source:** *(new)*, replacing the 2021 key's "worse" answer ("Ended a promotion, new competitor, natural disaster disrupted network, seasonality, etc.").

## 5a. Why Sprint does well here, and what data to add

**Question:** "Why is Sprint so successful in this subregion? What data sets would you want to bring into this analysis?" There are **two parts**; both should be answered.

**Why so successful.** A strong answer covers some of:

- demographics attracted to Sprint (for example price-sensitive customers);
- strong network performance in the subregion;
- less competition;
- *(new)* a strong retail or dealer presence, or effective local promotions.

**Data sets to add** *(new)*. A strong answer names some of:

- network coverage, speed or reliability data by market;
- pricing and promotion history (Sprint's and competitors');
- store or dealer locations;
- demographics (income, age, urban or rural mix);
- churn or porting data (where switchers come from and go to);
- market share or subscriber base (not just switching activity).

**Fits the data:** the answer is about Illinois/Wisconsin (28.59% → 30.07% win share, +5.15%) if the candidate found it; otherwise judge it against their own pick.

**Watch for:** the "data sets" part missing (`verify.py` signals this); facts that contradict the candidate's own workbook (for example a population figure that doesn't match the lookup tab).

**Source:** 2021 key ("Demographic makeup is most attracted to Sprint, best network performance here, less competitors, etc."); the data-sets list is *(new)*.

## Q6 commentary (optional)

**Question:** "Please compare Sprint's win share in the New York, NY CMA to overall win share (from question 1) and graphically show some comparisons… Feel free to show off your creativity!" Commentary is optional.

**If there is commentary, a strong answer covers** some of:

- New York follows the same seasonal pattern as overall, but sits lower all year: **19.34% vs 22.28% for 2014**, i.e. New York is **13.2% below** overall (overall is 15.2% above New York; "15.2% lower" has the direction wrong);
- the gap varies by month; naming where it's narrowest or widest is a plus;
- a plausible reason: more competition in New York (for example T-Mobile's 34.9% share there, against 24.3% overall) and differences in network quality.

**Watch for:** captions that contradict the candidate's own numbers, or get the direction of the gap wrong.

**Source:** 2021 key commentary, with the direction corrected (C8) and figures from `answer-key.md`.
