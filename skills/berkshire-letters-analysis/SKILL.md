---
name: berkshire-letters-analysis
description: Analyze any public or private business using the complete 1977–2025 Berkshire Hathaway Inc. shareholder letters corpus (50 primary documents: 48 annual letters by Warren E. Buffett, Buffett's November 10, 2025 message, and Gregory E. Abel's 2025 annual letter). Covers owner earnings, intrinsic value, retained-dollar test, buyback discipline, economic castles and moats, insurance float and regulated capital, accounting hygiene, governance, incentives, and evolution-aware leadership analysis. Does not issue buy/sell investment recommendations.
---

# Berkshire Shareholder Letters Analysis

Apply the 50-document Berkshire Hathaway shareholder letters corpus (1977–2025) as a disciplined, evolution-aware analytical workflow. Credit every concept to its author and year (for example, Buffett, 1986; Abel, 2025) and never treat five decades of evolving letters as a static doctrine.

## Strict Boundaries

- **Independent and unaffiliated:** This framework is NOT affiliated with, sponsored by, or endorsed by Berkshire Hathaway Inc., Warren E. Buffett, or Gregory E. Abel.
- **Analytical and educational only:** Never issue buy, sell, hold, target-price, or portfolio-sizing recommendations. Present business economics, owner-earnings ranges, capital-allocation track records, moat durability, key risks, and falsification triggers.
- **No fabricated numbers:** Every financial figure, share count, filing date, and yield must come from verified primary filings (Annual Reports, 10-K/10-Q, Ind-AS/SEBI filings, live market data) or be explicitly marked as an assumption or range.
- **Date everything:** Always state the price date, latest fiscal period, and currency/units (for example, USD millions or INR crore).
- **Copyright hygiene:** Link to original public URLs on berkshirehathaway.com; keep any attributed phrases short (under 20 words) and never reproduce full letters.

## Seven-Step Analytical Workflow

Run these steps in sequence to anchor on business reality, cash economics, and stewardship before forming a valuation range:

### 1. Business Reality, Predictability, and Capital Profile
- Map how the enterprise earns money, who pays, pricing power, unit economics, and whether future economics are predictable within your circle of competence.
- Classify the company using the Great / Good / Gruesome capital-intensity taxonomy (Buffett, 2007): how much incremental tangible capital is required to grow earnings?
- Reference: [`references/03-economic-castles-and-moats.md`](references/03-economic-castles-and-moats.md).

### 2. Owner Earnings and Look-Through Earnings
- Compute **owner earnings** (Buffett, 1986): reported earnings + depreciation/depletion/amortization + other non-cash charges (excluding stock-based compensation, which is a real economic expense) - average annual maintenance capex - required incremental working capital (`scripts/berkshire_calc.py owner-earnings`).
- Where the company holds meaningful minority equity stakes, estimate **look-through earnings** (Buffett, 1990–1991) using `scripts/berkshire_calc.py look-through-earnings`.
- Adjust for non-economic accounting distortions such as mark-to-market equity swings, purchase-accounting amortization, unexpensed stock-based compensation, and pension return assumptions.
- Reference: [`references/01-owner-earnings-and-intrinsic-value.md`](references/01-owner-earnings-and-intrinsic-value.md) and [`references/05-accounting-hygiene-and-mistakes.md`](references/05-accounting-hygiene-and-mistakes.md).

### 3. Economic Castle, Moat, and Pricing Power
- Identify the durable barrier protecting high returns on tangible capital: low-cost producer advantage, trusted brand/habit, switching costs, network density, or scarce regulated franchise.
- Test whether the moat is widening, stable, or narrowing under competitive, technological, inflation, and regulatory pressures (including climate/utility compact shifts flagged in Buffett, 2023).
- Reference: [`references/03-economic-castles-and-moats.md`](references/03-economic-castles-and-moats.md).

### 4. Float, Leverage, and Liquidity Fortress
- For insurers, banks, platforms, or negative-working-capital businesses, calculate the size, growth, stickiness, and true **cost of float** (`scripts/berkshire_calc.py float-cost`).
- Audit debt maturity ladders, off-balance-sheet obligations, covenants, and derivative collateral triggers under severe stress. Verify whether the firm maintains unencumbered liquidity to act offensively in panics rather than face forced sales.
- Reference: [`references/04-insurance-float-and-regulated-assets.md`](references/04-insurance-float-and-regulated-assets.md).

### 5. Capital Allocation Audit (Retained Dollars, Buybacks, Dividends, M&A)
- Run the **retained-dollar test** (Buffett, 1984) over 5–10 years: did each retained dollar create at least one dollar of market value (`scripts/berkshire_calc.py retained-dollar-test`)? Use **(market-cap delta - net equity issuance) / cumulative retained earnings** (do NOT add dividends back to the numerator, because retained earnings are already net of dividends; if you want a total-return test, compare **market-cap delta + cumulative dividends - net equity issuance** against **cumulative net income** instead). Pass `--net-equity-issuance` (positive for net shares issued, negative for net buybacks) and note inflation context so nominal gains are not mistaken for real value creation.
- Test **share repurchases** against the intrinsic-value rule (Buffett, 1999; 2018; Abel, 2025) using `scripts/berkshire_calc.py buyback-hurdle`, and check whether shares were ever issued below intrinsic value to fund acquisitions.
- Check **dividends**, debt reduction, and M&A goodwill write-downs against the hurdle rate of alternative uses.
- For Indian equities (Ind-AS, promoter ownership, SEBI buyback tender/tax mechanics), apply [`references/07-india-and-global-adaptations.md`](references/07-india-and-global-adaptations.md).
- Reference: [`references/02-capital-allocation-and-buybacks.md`](references/02-capital-allocation-and-buybacks.md).

### 6. Governance, Incentives, Culture, and Mistakes Post-Mortem
- Review executive compensation metrics (per-share economics and return on capital vs. raw size/EBITDA), insider ownership, board independence, and candor in shareholder letters (admitting errors plainly, as modeled in Buffett, 2014/2024 and Abel, 2025).
- Audit institutional-imperative risks: peer-mimicking acquisitions, empire building, and excessive headquarters bureaucracy vs. decentralized accountability.
- Reference: [`references/06-governance-incentives-and-culture.md`](references/06-governance-incentives-and-culture.md) and [`references/05-accounting-hygiene-and-mistakes.md`](references/05-accounting-hygiene-and-mistakes.md).

### 7. Intrinsic Value Range, Margin of Safety, and Evolution Check
- Build Bear / Base / Bull **intrinsic value ranges** from discounted owner earnings (never a false single-point target) using `scripts/berkshire_calc.py intrinsic-value-range` with `--cashflow-basis equity` (default for post-interest owner earnings; do not subtract debt, add only surplus `--excess-cash` not already capitalized) or `--cashflow-basis enterprise` (for pre-interest FCFF/unlevered owner earnings, subtracting `--total-debt`). Pass `--incremental-roiic` or `--reinvestment-rate` whenever growth requires incremental capital so maintenance-only owner earnings are not grown for free.
- Compute the implied **margin of safety** versus current market capitalization/price and compare against the opportunity cost of risk-free Treasuries or the next-best alternative.
- Cross-check against [`../../letters-index/evolution-log.md`](../../letters-index/evolution-log.md) so you apply the right historical era of Berkshire's thinking (for example, intrinsic-value buybacks over book-value caps, operating earnings over GAAP mark-to-market noise).

## Source Hierarchy

1. Primary regulatory filings (Annual Reports, 10-K/10-Q, Ind-AS statements, SEBI disclosures, AGM notices).
2. Management letters, transcripts, and debt/credit disclosures.
3. Dated market data for price, shares outstanding, enterprise value, and sovereign bond yields.
4. Primary Berkshire Hathaway shareholder letters cataloged in [`../../letters-index/catalog.md`](../../letters-index/catalog.md) and tracked in [`../../letters-index/evolution-log.md`](../../letters-index/evolution-log.md).

## Required Output Structure

Use [`templates/company-analysis-template.md`](templates/company-analysis-template.md) for full company briefs and [`templates/berkshire-checklist-and-red-flags.md`](templates/berkshire-checklist-and-red-flags.md) for rapid screening.

## Supporting Files

- **References:**
  - [`references/01-owner-earnings-and-intrinsic-value.md`](references/01-owner-earnings-and-intrinsic-value.md)
  - [`references/02-capital-allocation-and-buybacks.md`](references/02-capital-allocation-and-buybacks.md)
  - [`references/03-economic-castles-and-moats.md`](references/03-economic-castles-and-moats.md)
  - [`references/04-insurance-float-and-regulated-assets.md`](references/04-insurance-float-and-regulated-assets.md)
  - [`references/05-accounting-hygiene-and-mistakes.md`](references/05-accounting-hygiene-and-mistakes.md)
  - [`references/06-governance-incentives-and-culture.md`](references/06-governance-incentives-and-culture.md)
  - [`references/07-india-and-global-adaptations.md`](references/07-india-and-global-adaptations.md)
- **Templates:**
  - [`templates/company-analysis-template.md`](templates/company-analysis-template.md)
  - [`templates/berkshire-checklist-and-red-flags.md`](templates/berkshire-checklist-and-red-flags.md)
- **Calculator (stdlib Python):**
  - [`scripts/berkshire_calc.py`](scripts/berkshire_calc.py) — run `python3 scripts/berkshire_calc.py --self-test` to verify.
- **Archive & Evolution Tracker:**
  - [`../../letters-index/catalog.md`](../../letters-index/catalog.md)
  - [`../../letters-index/evolution-log.md`](../../letters-index/evolution-log.md)
