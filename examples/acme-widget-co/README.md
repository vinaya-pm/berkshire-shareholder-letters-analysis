# Worked Example: Acme Widget Co. (Fictional)

All company details, financials, and valuation assumptions below are **100% fictional and invented** to illustrate the exact command syntax and JSON output shape of `skills/berkshire-letters-analysis/scripts/berkshire_calc.py` (`v1.2.0`). Do not treat this as a real company analysis or investment recommendation.

Units: USD millions (except per-share figures in USD and rates in decimals). Hypothetical date: FY2025.

## 1. Owner Earnings (`owner-earnings`)

Acme reports net income of 120, depreciation of 28, other non-cash charges of 6 (excluding stock-based compensation, which Buffett treats as a real economic expense), average annual maintenance capex of 30, and incremental working capital of 4.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py owner-earnings \
  --reported-earnings 120 --depreciation 28 --other-non-cash 6 \
  --maintenance-capex 30 --incremental-working-capital 4
```

```json
{
  "reported_earnings": 120.0,
  "depreciation": 28.0,
  "other_non_cash": 6.0,
  "maintenance_capex": 30.0,
  "incremental_working_capital": 4.0,
  "owner_earnings": 120.0,
  "owner_earnings_to_reported": 1.0
}
```

## 2. Look-Through Earnings (`look-through-earnings`)

Acme holds minority stakes with 25 in undistributed investee earnings and an assumed 15% future distribution tax rate.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py look-through-earnings \
  --operating-earnings 120 --investee-retained-earnings 25 --tax-rate 0.15
```

```json
{
  "operating_earnings": 120.0,
  "investee_retained_earnings": 25.0,
  "estimated_distribution_tax_rate": 0.15,
  "after_tax_retained_earnings": 21.25,
  "look_through_earnings": 141.25
}
```

## 3. Cost of Float (`float-cost`)

A small specialty warranty/insurance arm generates an underwriting profit of 8 on average float of 400, compared against a 4.5% Treasury yield.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py float-cost \
  --underwriting-profit 8 --average-float 400 --treasury-yield 0.045
```

```json
{
  "underwriting_profit": 8.0,
  "average_float": 400.0,
  "cost_of_float": -0.02,
  "cost_of_float_pct": -2.0,
  "treasury_yield_pct": 4.5,
  "funding_advantage_pct": 6.5,
  "is_negative_cost_float": true
}
```

## 4. Retained-Dollar Test (`retained-dollar-test`)

Over a 5-year window, Acme retained 500 of cumulative earnings (net of any dividends; do **not** add dividends back to the numerator) and had zero net equity issuance while market cap grew from 1,500 to 2,400.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py retained-dollar-test \
  --start-market-cap 1500 --end-market-cap 2400 --cumulative-retained-earnings 500
```

```json
{
  "start_market_cap": 1500.0,
  "end_market_cap": 2400.0,
  "delta_market_cap": 900.0,
  "net_equity_issuance": 0.0,
  "adjusted_delta_market_cap": 900.0,
  "cumulative_retained_earnings": 500.0,
  "value_created_per_dollar_retained": 1.8,
  "passes_one_dollar_test": true
}
```

## 5. Intrinsic Value Range (`intrinsic-value-range`): Why Growth Funding Matters

A common valuation mistake is taking Buffett's 1986 **maintenance-only** owner earnings and growing them at 6% per year **for free**. Below we compare the unfunded run against a properly funded run assuming Acme earns a solid 15% incremental return on invested capital (`--incremental-roiic 0.15`).

### Equity basis — Unfunded (illustrative warning only)
Omitting `--incremental-roiic` and `--reinvestment-rate` assumes 0% reinvestment is required for 6% growth—a realistic trap only if growth is genuinely capital-free. Notice the `warning` emitted by `v1.2.0`, and the `note` reminding you to exclude passive interest earned on `excess_cash` from `owner_earnings`.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py intrinsic-value-range \
  --owner-earnings 120 --growth-rate 0.06 --discount-rate 0.10 \
  --terminal-growth 0.03 --years 10 --shares 100 --market-price 20 \
  --excess-cash 150 --cashflow-basis equity
```

```json
{
  "cashflow_basis": "equity",
  "growth_funding_mode": "unfunded_assumption_check_owner_earnings",
  "explicit_reinvestment_rate": 0.0,
  "terminal_reinvestment_rate": 0.0,
  "pv_explicit_cash_flows": 984.3712,
  "pv_terminal_value": 1219.1362,
  "excess_cash": 150.0,
  "total_debt": 0.0,
  "equity_intrinsic_value": 2353.5074,
  "intrinsic_value_per_share": 23.5351,
  "market_price": 20.0,
  "margin_of_safety_pct": 15.0204,
  "equity_operating_value": 2203.5074,
  "scenarios": {
    "conservative": {
      "discount_rate": 0.11,
      "equity_intrinsic_value": 2063.9219,
      "intrinsic_value_per_share": 20.6392,
      "margin_of_safety_pct": 3.0971
    },
    "base": {
      "discount_rate": 0.1,
      "equity_intrinsic_value": 2353.5074,
      "intrinsic_value_per_share": 23.5351,
      "margin_of_safety_pct": 15.0204
    },
    "optimistic": {
      "discount_rate": 0.09,
      "equity_intrinsic_value": 2740.8879,
      "intrinsic_value_per_share": 27.4089,
      "margin_of_safety_pct": 27.0309
    }
  },
  "note": "On equity basis with excess_cash > 0, ensure passive interest earned on excess cash is excluded from owner_earnings so it is not double-counted.",
  "warning": "No --reinvestment-rate or --incremental-roiic supplied: assuming owner_earnings is already net of growth investment (FCFE/FCFF). Buffett's 1986 maintenance-only owner earnings must have growth capex/WC deducted unless growth is truly capital-free."
}
```

### Equity basis — Funded with `--incremental-roiic 0.15` (correct Berkshire lesson)
Funding 6% growth at 15% incremental ROIIC consumes **40%** of owner earnings during the explicit period (`0.06 / 0.15`) and **20%** in perpetuity (`0.03 / 0.15`). That single realistic adjustment **reverses** Acme's apparent +15.0% margin of safety into **-16.6%**, turning a seemingly cheap $20 stock into a slight overvaluation relative to base intrinsic value of $17.16!

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py intrinsic-value-range \
  --owner-earnings 120 --growth-rate 0.06 --discount-rate 0.10 \
  --terminal-growth 0.03 --years 10 --shares 100 --market-price 20 \
  --excess-cash 150 --cashflow-basis equity --incremental-roiic 0.15
```

```json
{
  "cashflow_basis": "equity",
  "growth_funding_mode": "incremental_roiic",
  "explicit_reinvestment_rate": 0.4,
  "terminal_reinvestment_rate": 0.2,
  "pv_explicit_cash_flows": 590.6227,
  "pv_terminal_value": 975.309,
  "excess_cash": 150.0,
  "total_debt": 0.0,
  "equity_intrinsic_value": 1715.9317,
  "intrinsic_value_per_share": 17.1593,
  "market_price": 20.0,
  "margin_of_safety_pct": -16.5548,
  "equity_operating_value": 1565.9317,
  "scenarios": {
    "conservative": {
      "discount_rate": 0.11,
      "equity_intrinsic_value": 1493.2422,
      "intrinsic_value_per_share": 14.9324,
      "margin_of_safety_pct": -33.9367
    },
    "base": {
      "discount_rate": 0.1,
      "equity_intrinsic_value": 1715.9317,
      "intrinsic_value_per_share": 17.1593,
      "margin_of_safety_pct": -16.5548
    },
    "optimistic": {
      "discount_rate": 0.09,
      "equity_intrinsic_value": 2016.1998,
      "intrinsic_value_per_share": 20.162,
      "margin_of_safety_pct": 0.8035
    }
  },
  "note": "On equity basis with excess_cash > 0, ensure passive interest earned on excess cash is excluded from owner_earnings so it is not double-counted."
}
```

### Enterprise basis — Funded with `--incremental-roiic 0.15`
When discounting pre-interest unlevered cash flows (here an illustrative 132 pre-interest base), pass `--cashflow-basis enterprise` so `--total-debt 250` is subtracted cleanly from `enterprise_intrinsic_value`.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py intrinsic-value-range \
  --owner-earnings 132 --growth-rate 0.06 --discount-rate 0.10 \
  --terminal-growth 0.03 --years 10 --shares 100 --market-price 20 \
  --excess-cash 150 --total-debt 250 --cashflow-basis enterprise --incremental-roiic 0.15
```

```json
{
  "cashflow_basis": "enterprise",
  "growth_funding_mode": "incremental_roiic",
  "explicit_reinvestment_rate": 0.4,
  "terminal_reinvestment_rate": 0.2,
  "pv_explicit_cash_flows": 649.685,
  "pv_terminal_value": 1072.8399,
  "excess_cash": 150.0,
  "total_debt": 250.0,
  "equity_intrinsic_value": 1622.5249,
  "intrinsic_value_per_share": 16.2252,
  "market_price": 20.0,
  "margin_of_safety_pct": -23.2647,
  "enterprise_intrinsic_value": 1722.5249,
  "scenarios": {
    "conservative": {
      "discount_rate": 0.11,
      "equity_intrinsic_value": 1377.5664,
      "intrinsic_value_per_share": 13.7757,
      "margin_of_safety_pct": -45.1836
    },
    "base": {
      "discount_rate": 0.1,
      "equity_intrinsic_value": 1622.5249,
      "intrinsic_value_per_share": 16.2252,
      "margin_of_safety_pct": -23.2647
    },
    "optimistic": {
      "discount_rate": 0.09,
      "equity_intrinsic_value": 1952.8198,
      "intrinsic_value_per_share": 19.5282,
      "margin_of_safety_pct": -2.416
    }
  }
}
```

## 6. Buyback Hurdle (`buyback-hurdle`)

Using the properly **funded** equity-basis intrinsic value estimate of **17.1593** per share, spending 100 to repurchase shares at 20.00 actually **destroys** per-share intrinsic value (`is_value_accretive: false`)—demonstrating why getting growth funding right before authorizing buybacks is essential.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py buyback-hurdle \
  --shares-before 100 --intrinsic-value-per-share 17.1593 \
  --buyback-price 20 --buyback-spend 100
```

```json
{
  "shares_before": 100.0,
  "shares_repurchased": 5.0,
  "shares_after": 95.0,
  "buyback_price": 20.0,
  "intrinsic_value_before": 17.1593,
  "intrinsic_value_after": 17.0098,
  "per_share_iv_change_pct": -0.8713,
  "price_discount_to_iv_pct": -16.5549,
  "is_value_accretive": false
}
```
