# Worked Example: Acme Widget Co. (Fictional)

All company details, financials, and valuation assumptions below are **100% fictional and invented** to illustrate the exact command syntax and JSON output shape of `skills/berkshire-letters-analysis/scripts/berkshire_calc.py`. Do not treat this as a real company analysis or investment recommendation.

Units: USD millions (except per-share figures in USD and rates in decimals). Hypothetical date: FY2025.

## 1. Owner Earnings (`owner-earnings`)

Acme reports net income of 120, depreciation of 28, other non-cash charges of 6, average annual maintenance capex of 30, and incremental working capital of 4.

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

Over a 5-year window, Acme retained 500 of cumulative earnings (no dividends or net equity issuance in this simplified illustration) while market cap grew from 1,500 to 2,400.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py retained-dollar-test \
  --start-market-cap 1500 --end-market-cap 2400 --cumulative-retained-earnings 500
```

```json
{
  "start_market_cap": 1500.0,
  "end_market_cap": 2400.0,
  "delta_market_cap": 900.0,
  "cumulative_retained_earnings": 500.0,
  "value_created_per_dollar_retained": 1.8,
  "passes_one_dollar_test": true
}
```

## 5. Intrinsic Value Range (`intrinsic-value-range`)

### Equity basis (default for post-interest owner earnings)
Because owner earnings start from net income (already after interest expense), `--total-debt` is omitted to avoid double-counting debt. Only surplus non-operating cash (`--excess-cash 150`) is added.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py intrinsic-value-range \
  --owner-earnings 120 --growth-rate 0.06 --discount-rate 0.10 \
  --terminal-growth 0.03 --years 10 --shares 100 --market-price 20 \
  --excess-cash 150 --cashflow-basis equity
```

```json
{
  "cashflow_basis": "equity",
  "pv_explicit_cash_flows": 984.3712,
  "pv_terminal_value": 1219.1362,
  "excess_cash": 150.0,
  "total_debt": 0.0,
  "equity_intrinsic_value": 2353.5074,
  "intrinsic_value_per_share": 23.5351,
  "market_price": 20.0,
  "margin_of_safety_pct": 15.0204,
  "equity_operating_value": 2203.5074
}
```

### Enterprise basis (pre-interest unlevered cash flows)
When discounting unlevered cash flows (here an illustrative 132 pre-interest base), pass `--cashflow-basis enterprise` so `--total-debt 250` is subtracted cleanly from `enterprise_intrinsic_value`.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py intrinsic-value-range \
  --owner-earnings 132 --growth-rate 0.06 --discount-rate 0.10 \
  --terminal-growth 0.03 --years 10 --shares 100 --market-price 20 \
  --excess-cash 150 --total-debt 250 --cashflow-basis enterprise
```

```json
{
  "cashflow_basis": "enterprise",
  "pv_explicit_cash_flows": 1082.8083,
  "pv_terminal_value": 1341.0498,
  "excess_cash": 150.0,
  "total_debt": 250.0,
  "equity_intrinsic_value": 2323.8581,
  "intrinsic_value_per_share": 23.2386,
  "market_price": 20.0,
  "margin_of_safety_pct": 13.9362,
  "enterprise_intrinsic_value": 2423.8581
}
```

## 6. Buyback Hurdle (`buyback-hurdle`)

Using the equity-basis intrinsic value estimate of 23.5351 per share, Acme tests spending 100 to repurchase shares at 20.00.

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py buyback-hurdle \
  --shares-before 100 --intrinsic-value-per-share 23.5351 \
  --buyback-price 20 --buyback-spend 100
```

```json
{
  "shares_before": 100.0,
  "shares_repurchased": 5.0,
  "shares_after": 95.0,
  "buyback_price": 20.0,
  "intrinsic_value_before": 23.5351,
  "intrinsic_value_after": 23.7212,
  "per_share_iv_change_pct": 0.7906,
  "price_discount_to_iv_pct": 15.0205,
  "is_value_accretive": true
}
```
