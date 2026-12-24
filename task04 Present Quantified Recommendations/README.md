# Task 04 – Present Quantified Recommendations (Retail Profitability, simulated)

All data is **synthetic** practice data supplied by SWYNEX. No real customer data, credentials or external sources.

## Deliverables
| Deliverable | Where |
|---|---|
| **Decision memo** (decision requested, findings with numbers, three ranked actions, impact with assumptions, risks, next steps) | `deliverables/decision-memo.docx` (Word), `deliverables/decision-memo.pdf` (3 pages), `deliverables/decision-memo.md` (plain text). Online editable copy: https://claude.ai/artifact/WoAgN6xSkXRRE7QTQD9QcB |
| **Presentation** (6 slides: question and scope, data preparation, validated KPIs, findings, recommendations, limitations) | `deliverables/presentation.pdf`. Online copy: https://claude.ai/artifact/QgZQxJFBfFz6cVnruCo39h (Share > Export gives a PowerPoint file if one is needed) |
| Scenario engine and outputs | `scenarios.py`, `output/` (`scenario-impacts.csv`, `sensitivity.csv`, `observed-*.csv`, `results.json`) |
| Validation | `validate.py`, `evidence/validation-results.csv` (also `validation-template-completed.csv`), `evidence/validation-run-log.txt` |
| Inputs | `input/retail-sales-raw.csv`, `input/retail-sales-clean.csv` (Task 01), `input/task02-retail-sales-analysis.xlsx` |

## Workflow (original → output)
`retail-sales-raw.csv` → Task 01 cleaning (525 → 483 rows) → `input/retail-sales-clean.csv` → `scenarios.py` → `output/*.csv` + `results.json` → figures used in the memo and slides → `validate.py` checks the numbers.

## Reproduce
1. Python 3.9+, `pip install pandas openpyxl`.
2. `python scenarios.py` (reads `input/retail-sales-clean.csv`, writes `output/`). Optional: `python scenarios.py input/retail-sales-clean.csv output my-assumptions.json` to change an assumption.
3. `python validate.py` (6 cases).

## Ranking method
Observed baseline: net sales 699,180.00, gross profit 244,662.88, margin 35.0%, return rate 8.1% (reconciles to Task 02). Each action is applied to the baseline on its own, and the actions are ranked by **gross profit uplift** in the base case. Margin change in percentage points is reported alongside.

| Rank | Action (Scenario) | Assumption | GP uplift | Margin |
|---|---|---|---|---|
| 1 | Cut unit costs 2% | prices and volumes unchanged | +9,090 | 36.3% (+1.30 pp) |
| 2 | Avoid 25% of returns in Electronics and Accessories | avoided returns become sales at original price and cost | +3,747 | 35.1% (+0.07 pp) |
| 3 | Raise South prices 2% | units fall 1% (elasticity -0.5) | +2,341 | 35.3% (+0.26 pp) |

All three together (interaction-adjusted): +15,341 gross profit, margin 36.6%. Sensitivity (`output/sensitivity.csv`): action 1 ranks first in every low/base/high case; actions 2 and 3 swap if fewer than about 16% of the targeted returns are avoided.

**Observed vs scenario:** observed values are computed from the data; scenario values are illustrative and labelled as such in the memo and slides.

## Validation (6 cases, all PASS on observed results)
| ID | Case |
|---|---|
| T01 | Normal input: baseline equals Task 02; each uplift equals an independent closed-form calculation; ranking A, B, C |
| T02 | Empty input (header only): no crash, baseline 0, every uplift 0 (this case first failed with a crash in the grouping step; fixed in `scenarios.py`, then re-run) |
| T03 | Constraint violation: price rise 25%, returns avoided 150% and negative cost cut are each rejected with "outside allowed range" and write no output |
| T04 | Hand-calculated 4-row dataset: uplifts 120, 90, 75; combined net 2,249.50 and uplift 299.75 |
| T05 | Ranking logic: cost cut set to 0.2% moves action 1 to rank 3; base case reproduces identically |
| T06 | Observed figures quoted in the memo and slides equal the Task 02 workbook (net sales, GP, 39 returns worth 55,790, monthly and category margins, return rates) |

## Assumptions and decisions
1. Returned rows are excluded from net sales and cost (Task 02 rule). An "avoided return" is treated as a completed sale at the line's original price and cost.
2. Documented assumption limits (enforced in code): cost cut 0 to 10%, returns avoided 0 to 100%, price rise 0 to 10%, elasticity -3 to 0.
3. Elasticity of -0.5 is an assumption; no price-test data exists in the file.
4. Actions are first sized individually, then combined in the order returns, price, cost.

## Limitations
- Synthetic data over five months; margin differences between groups are 2 to 4 points and return counts per group are small, so findings are indicative.
- Gross profit only: no overheads, discounts, tax, or the cost of the supplier negotiation, returns programme or price test.
- 17 orders (3.4%) were excluded in Task 01; totals cover valid records only.
