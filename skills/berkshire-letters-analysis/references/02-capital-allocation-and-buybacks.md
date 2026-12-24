# 02. Capital Allocation and Buybacks

Primary sources: [Buffett, 1982](https://www.berkshirehathaway.com/letters/1982.html), [Buffett, 1984](https://www.berkshirehathaway.com/letters/1984.html), [Buffett, 1999](https://www.berkshirehathaway.com/letters/final1999pdf.pdf), [Buffett, 2011](https://www.berkshirehathaway.com/letters/2011ltr.pdf), [Buffett, 2012](https://www.berkshirehathaway.com/letters/2012ltr.pdf), [Buffett, 2018](https://www.berkshirehathaway.com/letters/2018ltr.pdf), [Buffett, 2022](https://www.berkshirehathaway.com/letters/2022ltr.pdf), [Abel, 2025](https://www.berkshirehathaway.com/letters/2025ltr.pdf).

## Priority Order of Capital Deployment
Both Buffett and Abel evaluate every incremental dollar across five competing uses, judged strictly by expected long-term increase in **per-share intrinsic value**:
1. Strengthening and expanding existing operating businesses with high incremental returns.
2. Acquiring whole businesses meeting strict economic, management, and price criteria.
3. Purchasing marketable equity stakes when public prices offer wide margins of safety.
4. Repurchasing own shares when trading below conservatively estimated intrinsic value.
5. Distributing cash dividends only when retained earnings cannot reasonably generate at least one dollar of market value per dollar retained.

## The Retained-Dollar Test (Buffett, 1984)
A company earns the right to retain shareholder earnings only if:

\[
\frac{\Delta \text{Market Value (5-year rolling or multi-year)}}{\sum \text{Retained Earnings}} \ge 1.0
\]

Test this across at least one full business cycle (5–10 years) to smooth short-term valuation swings. Use `scripts/berkshire_calc.py retained-dollar-test` to audit historical retention efficiency.

**Adjustments for buybacks, issuance, dividends, and inflation:** Over 5-year rolling windows, raw market-cap change can mislead when new equity is issued or shares are repurchased. Keep the numerator and denominator matched—never mix them:
- **Pure retained-earnings test (Buffett, 1984):** Use **(\(\Delta\) market cap - net equity issuance) / cumulative retained earnings**, where cumulative retained earnings = cumulative net income - cumulative dividends. Do **not** add dividends back to the numerator when dividing by retained earnings, because dividends have already been removed from the denominator (adding them back double-counts dividends).
- **Total-shareholder-return variant:** If you prefer to include dividends, use **(\(\Delta\) market cap + cumulative dividends - net equity issuance) / cumulative net income**.

In `scripts/berkshire_calc.py retained-dollar-test`, pass `--net-equity-issuance` as positive for net shares issued/dilution and negative for net buybacks. In high-inflation periods, also evaluate whether retained earnings merely kept pace with purchasing-power erosion rather than creating real economic value.

## Dividends and the Sell-Off Alternative (Buffett, 2012)
In the 2012 letter, Buffett demonstrated why a shareholder who needs cash from a high-ROIC compounder is often better served by selling a small fraction of shares annually than by forcing a taxable corporate dividend—provided the company reinvests profitably or buys back stock below intrinsic value. Abel (2025) reaffirmed this identical policy, subject to annual Board review.

## Evolution of Share Repurchase Rules
Track which era of Berkshire's buyback policy you are referencing:
- **1999 dual test (Buffett, 1999):** Surplus cash beyond near-term needs AND market price below conservatively calculated intrinsic value.
- **2011 book-value cap (Buffett, 2011):** Authorized up to 110% of book value while holding at least $20 billion cash.
- **2012 raised cap (Buffett, 2012):** Raised to 120% of book value after a large block purchase.
- **2018 intrinsic-value rule (Buffett, 2018):** Dropped the 120% book-value ceiling entirely, recognizing that repurchases above book value but below intrinsic value raise per-share intrinsic value even while mechanically lowering per-share book value.
- **2025 continuity (Abel, 2025):** Reaffirmed repurchases strictly when shares trade below conservatively determined intrinsic value.

## Value-Destructive Uses of Shares and Cash
- **Issuing undervalued equity (Buffett, 1982, 2009):** Using cheap stock to buy a fairly priced business silently dilutes continuing owners. Buffett cited the BNSF partial-share issuance (2009) and earlier Dexter Shoe stock deal (1993/2014) as costly reminders.
- **Buybacks to offset SBC or prop up EPS:** Repurchases executed above intrinsic value transfer wealth from continuing shareholders to exiting sellers, even when near-term EPS rises.
- **Empire-building M&A:** Evaluate acquisitions on unlevered return on total invested price (including assumed debt and goodwill), never on Year-1 EPS accretion alone.
