# Decision Memo: Three Margin Improvements

**To:** Retail management  |  **From:** Gbolahan Fapohunda, Data Analyst Intern, SWYNEX Technologies  |  **Date:** 23 December 2026

*Simulated retail profitability project. All data is synthetic practice data. Figures marked **Observed** come from the validated dashboard (Task 03) and reconcile to Task 02; figures marked **Scenario** are illustrative estimates driven by stated assumptions, not guarantees.*

## 1. Decision requested

Approve a three-part margin programme, in this order: (1) open a supplier cost review, (2) pilot a returns-reduction programme in Electronics and Accessories, (3) test a small price rise in the South region. Together the scenarios add roughly **15,341** of gross profit (about 6.3% of the current 244,663).

## 2. Key findings (Observed, 1 Jan to 30 May 2026, 483 valid transactions)

- **Overall:** net sales 699,180.00, gross profit 244,662.88, gross margin 35.0%, return rate 8.1% (39 of 483 transactions).
- **Cost pressure:** margin fell from 37.1% in February to 33.1% in March, so cost rose from 62.9% to 66.9% of net sales while March was the biggest sales month (150,400). April recovered only to 34.1%.
- **Returns:** the 39 returned lines are worth 55,790, or 7.4% of the 754,970 sold before returns. Electronics (10.1%) and Accessories (9.7%) have the highest return rates; Office is lowest (6.0%). Those two categories hold 37,540 of the returned value.
- **South region:** lowest net sales (142,400) and lowest margin (33.6% vs 35.0% overall), with a 9.7% return rate.

## 3. Three proposed actions, ranked by estimated gross profit uplift

| Rank | Action | Decision it supports | Key assumption (Scenario) | Gross profit uplift | Margin |
| --- | --- | --- | --- | --- | --- |
| 1 | Cut unit costs 2% through supplier terms | Open a supplier cost review | 2% lower unit cost on all non-returned sales, prices and volumes unchanged | +9,090 | 35.0% to 36.3% (+1.30 pp) |
| 2 | Avoid 25% of returns in Electronics and Accessories | Fund a returns-reduction pilot | 25% of those 24 returned lines become completed sales at their original price and cost | +3,747 (net sales +9,385) | 35.0% to 35.1% (+0.07 pp) |
| 3 | Raise South prices 2% | Test pricing in the lowest-margin region | Units fall 1% (assumed price elasticity of -0.5) | +2,341 (net sales +1,396) | 35.0% to 35.3% (+0.26 pp) |

**All three together (interaction-adjusted): gross profit +15,341, margin 36.6%.** The individual uplifts add up to slightly less than the combined figure only because the actions touch some of the same rows.

## 4. Estimated impact: assumptions and sensitivity (Scenario)

The ranking is by gross profit uplift in the base case. Margin points are shown because action 2 raises profit without moving the percentage much.

| Action | Low case | Base case | High case |
| --- | --- | --- | --- |
| 1. Cost cut | 1%: +4,545 | 2%: +9,090 | 3%: +13,636 |
| 2. Returns avoided | 10%: +1,499 | 25%: +3,747 | 50%: +7,495 |
| 3. South price rise | 1%: +1,178 | 2%: +2,341 | 3%: +3,491 |

Action 1 ranks first in every case. Actions 2 and 3 swap places when fewer than about 16% of the targeted returns are avoided, so their order depends on how well the returns programme works.

## 5. Risks and limitations

- **Synthetic, short history:** five months of practice data; margin gaps between groups are only 2 to 4 points and return counts per group are small, so rankings are indicative.
- **Gross profit only:** no overheads, discounts, tax or implementation costs are modelled. The returns programme and supplier negotiation have costs not included here.
- **Assumed elasticity:** the price effect rests on an assumed elasticity of -0.5 with no price-test data.
- **Feasibility:** a 2% supplier cost cut depends on supplier willingness and may affect quality or returns.
- **Exclusions:** 17 orders (3.4%) with invalid dates or missing prices were excluded in Task 01.

## 6. Next steps

1. Ask the top suppliers for a cost review and replace the 2% assumption with quotes.
2. Run an 8-week returns pilot in Electronics and Accessories; track return rate monthly on the dashboard.
3. Test a 2% South price change in a few stores or products and measure the unit response.
4. Add implementation costs and refresh the scenarios with real transaction data.

*Workings: scenarios.py and output/scenario-impacts.csv in the submission folder; 6 validation cases, all passed (evidence/validation-results.csv).*
