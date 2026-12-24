# 04. Insurance Float and Regulated Assets

Primary sources: [Buffett, 1977](https://www.berkshirehathaway.com/letters/1977.html), [Buffett, 1998](https://www.berkshirehathaway.com/letters/1998pdf.pdf), [Buffett, 2001](https://www.berkshirehathaway.com/letters/2001pdf.pdf), [Buffett, 2004](https://www.berkshirehathaway.com/letters/2004ltr.pdf), [Buffett, 2009](https://www.berkshirehathaway.com/letters/2009ltr.pdf), [Buffett, 2023](https://www.berkshirehathaway.com/letters/2023ltr.pdf), [Abel, 2025](https://www.berkshirehathaway.com/letters/2025ltr.pdf).

## Economics of Insurance Float
Float is money held by a business that does not belong to it—primarily collected premiums awaiting future claim payouts—which can be invested for the company's benefit in the meantime. In 2025, Berkshire's year-end insurance float stood at **$176 billion** (Abel, 2025).

Calculate the **annualized cost of float** using `scripts/berkshire_calc.py float-cost`:

\[
\text{Cost of Float} = \frac{-\text{Underwriting Profit (or +Underwriting Loss)}}{\text{Average Float}}
\]

- **Negative cost of float** (underwriting profit): You are paid to hold other people's money.
- **Positive cost below Treasury yields:** Cheap, sticky financing—provided reserves are conservative and catastrophe tail risk is capped.
- **Persistent underwriting loss above Treasury yields:** Expensive, destructive leverage disguised as revenue growth.

## Three Principles of Underwriting Discipline (Buffett, 2001)
In the [2001 shareholder letter](https://www.berkshirehathaway.com/letters/2001pdf.pdf), Buffett outlined three core rules:
1. Accept only risks you can realistically evaluate (avoiding "blind" risks).
2. Limit the business accepted in a manner that guarantees no single event or series of events threatens solvency.
3. Avoid **moral risk**—do not write business for policyholders whose character or integrity raises doubts.

**Broader Berkshire underwriting culture:** Alongside those three 2001 principles, Berkshire emphasizes refusing to write business at inadequate prices even when market share falls temporarily and keeping fixed overhead flexible (as highlighted in the [2004 letter's](https://www.berkshirehathaway.com/letters/2004ltr.pdf) National Indemnity discussion) so employees are never pressured to chase bad volume to cover payroll.

## Non-Insurance Float Analogies
Apply the float lens carefully to non-insurance businesses:
- **Customer prepayments and deferred revenue** (software subscriptions, gift cards, airline miles, maintenance contracts).
- **Negative working capital** (retailers and distributors paid immediately by customers before paying suppliers).
- **Exchange clearing margins and settlement deposits** (regulated platforms holding participant cash, noting strict segregation rules on who owns interest income).

Verify two critical questions for any float analogy: Is the balance **sticky or growing** through downturns, and are there **regulatory/legal restrictions** preventing shareholders from freely deploying it?

## Capital-Intensive Regulated Assets: Railroads and Utilities
Beginning with BNSF (2009) and Berkshire Hathaway Energy, Berkshire demonstrated a willingness to deploy enormous capital into essential, long-lived regulated infrastructure—accepting lower ceiling returns in exchange for durability and regulatory cost recovery.

However, Buffett (2023) introduced an important **risk update**: climate-driven wildfire liabilities and shifting political/regulatory compacts can impair expected utility returns. Never assume a historical regulated return on equity is guaranteed permanently without reviewing state-level liability law, capital-recovery lags, and decarbonization capex requirements.
