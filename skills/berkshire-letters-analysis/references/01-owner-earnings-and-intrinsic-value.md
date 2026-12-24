# 01. Owner Earnings and Intrinsic Value

Primary sources: [Buffett, 1983](https://www.berkshirehathaway.com/letters/1983.html), [Buffett, 1986](https://www.berkshirehathaway.com/letters/1986.html), [Buffett, 1990](https://www.berkshirehathaway.com/letters/1990.html), [Buffett, 1992](https://www.berkshirehathaway.com/letters/1992.html), [Buffett, 2000](https://www.berkshirehathaway.com/letters/2000pdf.pdf), [Buffett, 2018](https://www.berkshirehathaway.com/letters/2018ltr.pdf), [Abel, 2025](https://www.berkshirehathaway.com/letters/2025ltr.pdf).

## Owner Earnings Formula (Buffett, 1986 Appendix)
In the 1986 Appendix, Buffett argued that accounting cash flow often overstates true distributable cash for capital-intensive firms. Owner earnings equal:

- **(a)** Reported earnings
- **+ (b)** Depreciation, depletion, amortization, and certain other non-cash charges (excluding stock-based compensation, which Buffett treats as a real economic expense)
- **- (c)** Average annual capitalized expenditures required to fully maintain long-term competitive position and unit volume (maintenance capex)
- **- (d)** Any additional working capital required to maintain competitive position and unit volume

Notice that owner earnings is an estimate, not a GAAP line item. The hardest input is separating maintenance capex from true growth capex. When inflation rises, historical depreciation systematically understates replacement cost (Buffett, 1986).

Use `scripts/berkshire_calc.py owner-earnings` to compute and test sensitivity to maintenance capex assumptions.

## Look-Through Earnings (Buffett, 1990–1991)
GAAP records dividends received from minority equity stakes (typically below 20% ownership) while ignoring retained earnings reinvested inside those businesses. Look-through earnings fix this blind spot:

\[
\text{Look-Through Earnings} = \text{Operating Earnings} + \text{Share of Investee Retained Earnings} - \text{Estimated Tax on Future Distribution}
\]

Apply this lens to holding companies, conglomerates, and firms holding large marketable equity portfolios ([Buffett, 1990](https://www.berkshirehathaway.com/letters/1990.html); [Buffett, 1991](https://www.berkshirehathaway.com/letters/1991.html)).

## Economic Goodwill vs. Accounting Goodwill (Buffett, 1983 Appendix)
- **Accounting Goodwill** is a historical purchase-price residual recorded on the balance sheet.
- **Economic Goodwill** is the capitalized value of excess returns on tangible assets driven by durable pricing power, customer habit, or cost advantage.
- Under inflation, firms with high economic Goodwill require less incremental dollar capital to sustain unit volume than capital-intensive peers.

## Intrinsic Value and Aesop's Formula (Buffett, 1992, 2000)
Intrinsic value is the discounted value of all cash that can be taken out of a business during its remaining life. Using Aesop's fable of birds in the hand versus birds in the bush, Buffett (2000) reduced all investing across stocks, bonds, farms, and real estate to three questions:
1. How certain is it that cash flows are in the bush?
2. When will they emerge?
3. What is the prevailing risk-free yardstick (U.S. Treasury yield) to discount them?

Because intrinsic value cannot be calculated to the decimal, always express valuation as a **range** (Bear / Base / Bull) rather than a single precise number, and demand a meaningful **margin of safety** between price and conservative intrinsic value.

### Cash-Flow Basis Hygiene (`intrinsic-value-range`)
Match the bridge from present value to equity value strictly to the cash-flow basis you discount:
- **`--cashflow-basis equity` (default):** Buffett (1986) owner earnings start from reported net income, which is already after interest expense. Discounted present value therefore represents `equity_operating_value`; do **not** subtract `--total-debt` (the script rejects non-zero debt on this basis to prevent double-counting). You may add `--excess-cash` only for surplus non-operating cash/investments not already capitalized in owner earnings.
- **`--cashflow-basis enterprise`:** Use this when discounting pre-interest, unlevered cash flows (FCFF or unlevered owner earnings). Discounted present value represents `enterprise_intrinsic_value`, and `equity_intrinsic_value = EV + excess_cash - total_debt`.

## Operating Earnings vs. GAAP Net Income (Buffett, 2017–2018; Abel, 2025)
After 2017 accounting changes pulled unrealized equity price fluctuations into GAAP net income, Berkshire explicitly shifted shareholders toward **operating earnings** while warning against short-term mark-to-market noise. In 2018, Buffett formally retired per-share book value change as the opening scorecard; in 2025, Abel continued centering reporting on operating earnings ($44.5 billion vs. $47.4 billion in 2024).

## Common Analytical Pitfalls
- Treating unadjusted EBITDA as owner earnings while ignoring real maintenance capex and cash taxes.
- Confusing growth with value creation: growth creates value only when incremental returns exceed cost of capital ([Buffett, 1992](https://www.berkshirehathaway.com/letters/1992.html)).
- Using single-point DCF outputs without testing discount-rate and maintenance-capex sensitivity.
