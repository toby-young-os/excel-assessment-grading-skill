# Exercise instructions (verbatim)

The candidate-facing text of the Opensignal Excel exercise, copied word for word from the current template (`Opensignal Exercise - Excel Exercise - NEW.xlsx`, last modified 24 Aug 2026). Typos, inconsistencies and blanks are kept on purpose: this is what candidates read, so instruction following is judged against it.

- **Source:** the text boxes on the Welcome, Resources, Instructions (New) and Answers (New) tabs, plus the Answers (New) cell labels. Each block below is one text box; each line is one paragraph.
- **Extracted:** 30 Nov 2026. `notes/template-defects.md` lists the known defects. Re-extract whenever the template changes.
- **Confidential:** the template is marked "DO NOT DISTRIBUTE". Toby approved committing this text to the private repo as a reference (30 Nov).

**Read these with the known defects in mind:**

- **TD-1:** the win share and percent-change formulas on the Resources tab are missing. Candidates see "would be 25% = (100*)." and "the percent change is .". The 2021 key had: win share = 100 × carrier wins / all carriers' wins, and percent change = (28.3% − 25.7%) / 25.7% = +10.1%.
- **TD-2:** the instructions refer to a "'Part A - Answers' tab", which is now called **Answers (New)**.
- **TD-3:** "the following 5 questions"; there are 6.
- **TD-4 and TD-5:** where Q2 and Q4 work goes is inconsistent between the Instructions and Answers tabs.
- **TD-6:** Q6 "graphically show some comparisons" doesn't say how many.
- **Older template (C14):** submissions built before 24 Aug 2026 lack the "Do not use AI" paragraph (and some say "Comlinkdata" instead of "Opensignal"). Otherwise the wording is the same.


## Welcome tab

```text
Welcome!
Opensignal is the leading provider of telecom market data and consumer behavior analysis. We're looking to add new members to our talented and hardworking Client Analytics and Insights team and this exercise is the next step in the recruiting process. Thank you in advance for your interest in Opensignal!
This workbook includes data from Opensignal's proprietary database of US customer switching activity, along with some supplementary market data. Please use this data to complete the following three exercises. Good luck!
DO NOT DISTRIBUTE
This spreadsheet, presentation and the information contained herein is confidential.  By your acceptance and review of this presentation, you agree that you will not copy, reproduce or distribute this presentation or spreadsheet, in whole or in part, without the prior written consent of Comniscient Technologies LLC (d/b/a Comlinkdata), and that you will keep confidential all information contained herein which is not already in the public domain.
```

## Resources tab

```text
PART A
Helpful resources:
https://www.excel-easy.com/introduction.html
https://www.excel-easy.com/examples/vlookup.html
https://www.excel-easy.com/data-analysis/pivot-tables.html
https://www.excel-easy.com/examples/index-match.html
Important Definitions:
Win share -  the share of all industry switchers that a carrier wins in a given geographic area and time period.
E.g. 100 customers switched carriers in the New York CMA in August. Carrier A won 25 of the 100 switchers in this specific market, while carriers B, C, D won the remaining 75. Carrier A’s August win share in the New York CMA would be 25% = (100*).
Percent Change - quantifies the change from one value to another and expresses the change as an increase or decrease.
E.g. Verizon's win share was 25.7% in May 2020 then 28.3% in June 2020, the percent change is .
```

## Instructions (New) tab

### Left text box: Details and Instructions

```text
Details:
Measurement
The data provided represents the number of customers who switched in a particular time period, with detail by winning  carrier, as well as geography.
The most utilized metric for measuring performance in the wireless industry is "Win Share".
"Win Share" is defined as the number of customers that a specific carrier won in a given period (this can be nationwide or in a particular market, region or subregion) as a percent of the total customers who switched carriers in that period (in the geographic unit analyzed).
E.g. 100 customers switched carriers in the New York CMA in August. Carrier A won 25 of the 100 switchers in this specific market, while carriers B, C, D won the remaining 75. Carrier A’s August win share in the New York CMA would be 25%.
Geographic units
Four levels of geographic detail are provided: National, Region, Subregion and CMA (cellular market area).
There are two tabs of data in total for your use spanning 2014 (monthly)
     -The Monthly Data tab includes the number of customers won by each carrier by month, in each CMA. (~39k rows of data).
     -The cma_lkup tab provides more information on CMA's such as corresponding Regions and Subregions, as well as population. (716 rows).
Time units
The data is presented as an average for the following time period: monthly.
Note that:
1Q14 = January, February, March
2Q14 = April, May, June
3Q14 = July, August, September
4Q14 = October, November, December
Instructions:
Use the data set provided in THIS WORKBOOK ONLY (Gray adjacent tabs) and put your answers in the 'Part A - Answers' tab. Use the 'Workbook' tabs when manipulating the data.
Do not use AI for this exercise. The purpose of this exercise is to understand your Excel skills. To learn more about the Use of AI in our hiring, you can read our philosophy here https://www.opensignal.com/about/opensignal-careers
Please be sure to read through the resources tab to familiarize yourself with the metrics and methods we use at Opensignal.
```

### Right text box: Exercise

```text
Exercise:
Your client is a regional strategist focused on Sprint Wireless, only in the Northeast and Midwest regions, and seeks to understand if there were markets in those regions that significantly under or over-performed in 2014. The client is also only interested in markets with a population greater than 500,000.
Using the 2 tabs of data provided (gray adjacent tabs) in this excel file, please answer the following 5 questions in 'Part - A Answers' tab. Please document your work in the WORKBOOKS when analyzing the data (feel free to add well-labeled, additional workbook tabs if necessary).
1) Please append appropriate columns from the CMA lookup to the monthly data then filter the dataset to the client's specifications. Show work on the 'Monthly Data' or 'CMA_lkup' tab. Please paste the resulting dataset in 'Workbook 1'.
2) Create a monthly line chart with the client's specifications for Sprint's overall  win share from January 2014 - December 2014. Please show work in 'Workbook 2.
3) What are Sprint's top 5 underperforming markets (CMAs)  in the Northeast in terms of Sprint win share (defined earlier) for August 2014 that the client would be interested in? Please show work in 'Workbook 3'. 	3a) Please describe the steps you took to come up with the 	result.
	3b) What are some factors that would lead to underperformance in these markets (Note: Answer does not need to be based on this Data Set)
4) What is the percent change in Sprint's win share from July 2014 to August 2014 in each of Sprint's top 5 Northeast underperforming markets (CMAs)?
	4a) Briefly describe the steps you took to come up with these markets
	b) Why might a market have performed better in August than July?
5) Using the data provided, tell us what the best performing SubRegion for Sprint is in the Midwest during the entire 3Q14 time period and the percent change from 2Q14 to 3Q14 in that subregion. Please show your work in 'Workbook 5'.
	5a) Why is Sprint so successful in this subregion? What data sets would you want to bring into this analysis?
6) Please compare Sprint's win share in the New York, NY CMA to overall win share (from question 1) and graphically show some comparisons. These comparisons can look at all any time period (all of 2014, monthly, etc.) and geography (overall, specific CMAs, etc.) Feel free to show off your creativity! Please show your work in 'Workbook 6'.
```

## Answers (New) tab

### Cell labels

| Cell | Text |
|---|---|
| B1 | PART A) |
| B3 | 1) Please paste resulting dataset on 'Workbook 1'. |
| B5 | 2) Line graph of overall Sprint monthly win share. Please show work on 'Workbook 1'. |
| B28 | 3) Top 5 Underperforming Sprint Markets in the Northeast (August 2014). Please show work on 'Workbook 3'. |
| B30 | Market (CMA) |
| C30 | Win Share % |
| B57 | 4) Top 5 Underperforming Sprint Markets in Notheast in August 2014 compared to July 2014. Please show work on 'Workbook 4'. |
| B59 | Market (CMA) |
| C59 | July 2014 Win Share % |
| D59 | August 2014 Win Share % |
| E59 | % Change in Win Share |
| B86 | 5) Best performing subregion for Sprint in the Midwest during 3Q14 and the win share percent change in that subregion from 2Q14. Please show work on 'Workbook 5'. |
| B88 | SubRegion |
| C88 | 2Q14 Win Share % |
| D88 | 3Q14 Win Share % |
| E88 | % Change in Win Share from 2Q14 to 3Q14 |
| B101 | 6) Comparison between Sprint's overall win share and New York CMA. Be creative! |
| B127 | Yes |
| B128 | No |


### Written-answer text boxes (prompts and placeholders, top to bottom)

```text
3a) Please describe the steps you took to come up with the result.
Short answer here...
3b) What are some factors that would lead to  underperformance in these markets?
(Note: Answer does not  have to be from this Data Set)
4a) Please describe the steps you took to come up with the result.
Short answer here...
4b) Why might a market have performed better in August than July?
5a) Why is Sprint so successful in this area? What data sets would you want to bring into this analysis?
Written answer here...
```
