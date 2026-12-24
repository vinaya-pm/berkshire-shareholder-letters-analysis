#!/usr/bin/env python3
"""Stdlib-only calculator for Berkshire Hathaway shareholder letters analysis.

Requires Python 3.10+.

Subcommands:
  owner-earnings         Buffett (1986) Appendix owner earnings
  retained-dollar-test   Buffett (1984) $1 market-value test per retained dollar
  float-cost             Annualized cost of insurance or operating float
  look-through-earnings  Buffett (1990-1991) look-through earnings estimate
  buyback-hurdle         Accretion/dilution check for share repurchases vs intrinsic value
  intrinsic-value-range  Two-stage DCF owner-earnings intrinsic value & margin of safety

Run self-tests with:
  python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py --self-test
"""
from __future__ import annotations

import argparse
import io
import json
import math
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from typing import Any, Dict, Sequence


def _require_finite(**values: float | None) -> None:
    """Validate that every non-None numeric argument is a finite number."""
    for name, value in values.items():
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number")


def owner_earnings(
    reported_earnings: float,
    depreciation: float,
    other_non_cash: float,
    maintenance_capex: float,
    incremental_working_capital: float = 0.0,
) -> Dict[str, Any]:
    """Compute Buffett (1986) owner earnings.

    Note: other_non_cash should EXCLUDE stock-based compensation (SBC),
    which Buffett treats as a real economic expense rather than a non-cash add-back.
    """
    _require_finite(
        reported_earnings=reported_earnings,
        depreciation=depreciation,
        other_non_cash=other_non_cash,
        maintenance_capex=maintenance_capex,
        incremental_working_capital=incremental_working_capital,
    )
    oe = (
        reported_earnings
        + depreciation
        + other_non_cash
        - maintenance_capex
        - incremental_working_capital
    )
    _require_finite(owner_earnings=oe)
    ratio = oe / reported_earnings if reported_earnings > 0 else None
    if ratio is not None:
        _require_finite(owner_earnings_to_reported=ratio)
    return {
        "reported_earnings": round(reported_earnings, 4),
        "depreciation": round(depreciation, 4),
        "other_non_cash": round(other_non_cash, 4),
        "maintenance_capex": round(maintenance_capex, 4),
        "incremental_working_capital": round(incremental_working_capital, 4),
        "owner_earnings": round(oe, 4),
        "owner_earnings_to_reported": round(ratio, 4) if ratio is not None else None,
    }


def retained_dollar_test(
    start_market_cap: float,
    end_market_cap: float,
    cumulative_retained_earnings: float,
    net_equity_issuance: float = 0.0,
) -> Dict[str, Any]:
    """Compute Buffett (1984) retained-dollar market value creation ratio.

    Uses Buffett's pure definition:
        (end_market_cap - start_market_cap - net_equity_issuance) / cumulative_retained_earnings
    where cumulative_retained_earnings = cumulative_net_income - cumulative_dividends.

    Dividends are NOT added back to the numerator when the denominator is retained
    earnings (already net of dividends). For a total-shareholder-return ratio,
    compare (delta_market_cap + cumulative_dividends - net_equity_issuance) against
    cumulative net income instead.

    net_equity_issuance: positive for net shares issued / dilution, negative for net buybacks.
    """
    _require_finite(
        start_market_cap=start_market_cap,
        end_market_cap=end_market_cap,
        cumulative_retained_earnings=cumulative_retained_earnings,
        net_equity_issuance=net_equity_issuance,
    )
    if start_market_cap <= 0:
        raise ValueError("start_market_cap must be positive")
    if end_market_cap < 0:
        raise ValueError("end_market_cap must be non-negative")
    if cumulative_retained_earnings <= 0:
        raise ValueError("cumulative_retained_earnings must be positive")
    delta_mc = end_market_cap - start_market_cap
    adjusted_delta_mc = delta_mc - net_equity_issuance
    ratio = adjusted_delta_mc / cumulative_retained_earnings
    _require_finite(
        delta_market_cap=delta_mc,
        adjusted_delta_market_cap=adjusted_delta_mc,
        value_created_per_dollar_retained=ratio,
    )
    return {
        "start_market_cap": round(start_market_cap, 4),
        "end_market_cap": round(end_market_cap, 4),
        "delta_market_cap": round(delta_mc, 4),
        "net_equity_issuance": round(net_equity_issuance, 4),
        "adjusted_delta_market_cap": round(adjusted_delta_mc, 4),
        "cumulative_retained_earnings": round(cumulative_retained_earnings, 4),
        "value_created_per_dollar_retained": round(ratio, 4),
        "passes_one_dollar_test": ratio >= 1.0,
    }


def float_cost(
    underwriting_profit: float,
    average_float: float,
    treasury_yield: float = 0.0,
) -> Dict[str, Any]:
    """Compute annualized cost of float (negative means underwriting profit / paid to hold)."""
    _require_finite(
        underwriting_profit=underwriting_profit,
        average_float=average_float,
        treasury_yield=treasury_yield,
    )
    if average_float <= 0:
        raise ValueError("average_float must be positive")
    if not (-1.0 <= treasury_yield <= 1.0):
        raise ValueError("treasury_yield must be a decimal in [-1, 1] (e.g., 0.045 for 4.5%)")
    cost = -underwriting_profit / average_float
    spread_vs_treasury = treasury_yield - cost
    _require_finite(cost_of_float=cost, funding_advantage=spread_vs_treasury)
    return {
        "underwriting_profit": round(underwriting_profit, 4),
        "average_float": round(average_float, 4),
        "cost_of_float": round(cost, 6),
        "cost_of_float_pct": round(cost * 100.0, 4),
        "treasury_yield_pct": round(treasury_yield * 100.0, 4),
        "funding_advantage_pct": round(spread_vs_treasury * 100.0, 4),
        "is_negative_cost_float": cost < 0,
    }


def look_through_earnings(
    operating_earnings: float,
    investee_retained_earnings: float,
    estimated_distribution_tax_rate: float = 0.0,
) -> Dict[str, Any]:
    """Compute Buffett (1990-1991) look-through earnings."""
    _require_finite(
        operating_earnings=operating_earnings,
        investee_retained_earnings=investee_retained_earnings,
        estimated_distribution_tax_rate=estimated_distribution_tax_rate,
    )
    if not (0.0 <= estimated_distribution_tax_rate < 1.0):
        raise ValueError("estimated_distribution_tax_rate must be in [0, 1)")
    net_retained = investee_retained_earnings * (1.0 - estimated_distribution_tax_rate)
    total = operating_earnings + net_retained
    _require_finite(after_tax_retained_earnings=net_retained, look_through_earnings=total)
    result: Dict[str, Any] = {
        "operating_earnings": round(operating_earnings, 4),
        "investee_retained_earnings": round(investee_retained_earnings, 4),
        "estimated_distribution_tax_rate": round(estimated_distribution_tax_rate, 4),
        "after_tax_retained_earnings": round(net_retained, 4),
        "look_through_earnings": round(total, 4),
    }
    if estimated_distribution_tax_rate == 0.0:
        result["note"] = (
            "estimated_distribution_tax_rate is 0.0; supply the applicable future distribution "
            "tax rate (e.g., effective US corporate DRD rate or local equivalent) if retained "
            "investee earnings will be taxed on distribution."
        )
    return result


def buyback_hurdle(
    shares_before: float,
    intrinsic_value_per_share: float,
    buyback_price: float,
    buyback_spend: float,
) -> Dict[str, Any]:
    """Test whether a share repurchase increases or decreases per-share intrinsic value."""
    _require_finite(
        shares_before=shares_before,
        intrinsic_value_per_share=intrinsic_value_per_share,
        buyback_price=buyback_price,
        buyback_spend=buyback_spend,
    )
    if shares_before <= 0 or buyback_price <= 0 or buyback_spend < 0:
        raise ValueError("shares_before and buyback_price must be positive; buyback_spend must be non-negative")
    if intrinsic_value_per_share <= 0:
        raise ValueError("intrinsic_value_per_share must be positive")
    if buyback_spend >= shares_before * buyback_price:
        raise ValueError("buyback_spend must be strictly less than shares_before * buyback_price")
    shares_repurchased = buyback_spend / buyback_price
    shares_after = shares_before - shares_repurchased
    if shares_after <= 0:
        raise ValueError("shares_after must be positive")
    total_iv_before = shares_before * intrinsic_value_per_share
    total_iv_after = total_iv_before - buyback_spend
    iv_after = total_iv_after / shares_after
    change_pct = (iv_after / intrinsic_value_per_share - 1.0) * 100.0
    discount_pct = (1.0 - buyback_price / intrinsic_value_per_share) * 100.0
    _require_finite(
        shares_repurchased=shares_repurchased,
        shares_after=shares_after,
        intrinsic_value_after=iv_after,
        per_share_iv_change_pct=change_pct,
        price_discount_to_iv_pct=discount_pct,
    )
    warnings: list[str] = []
    if buyback_spend >= 0.5 * shares_before * buyback_price:
        warnings.append(
            "Buyback retires 50% or more of shares outstanding; verify liquidity and leverage impact."
        )
    if iv_after <= 0:
        warnings.append(
            "Post-buyback intrinsic value per share is zero or negative due to extreme overpaying."
        )
    result: Dict[str, Any] = {
        "shares_before": round(shares_before, 4),
        "shares_repurchased": round(shares_repurchased, 4),
        "shares_after": round(shares_after, 4),
        "buyback_price": round(buyback_price, 4),
        "intrinsic_value_before": round(intrinsic_value_per_share, 4),
        "intrinsic_value_after": round(iv_after, 4),
        "per_share_iv_change_pct": round(change_pct, 4),
        "price_discount_to_iv_pct": round(discount_pct, 4),
        "is_value_accretive": (buyback_spend > 0) and (buyback_price < intrinsic_value_per_share),
    }
    if warnings:
        result["warning"] = " ".join(warnings)
    return result


def intrinsic_value_range(
    owner_earnings_base: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float,
    years: int = 10,
    shares: float = 1.0,
    market_price: float | None = None,
    excess_cash: float = 0.0,
    total_debt: float = 0.0,
    cashflow_basis: str = "equity",
    reinvestment_rate: float | None = None,
    incremental_roiic: float | None = None,
) -> Dict[str, Any]:
    """Two-stage discounted owner-earnings intrinsic value per share & margin of safety.

    cashflow_basis:
      - "equity" (default): Assumes post-interest owner earnings starting from net income.
        PV equals equity_operating_value; total_debt must be 0 to avoid double-counting debt.
        excess_cash represents surplus non-operating cash/investments not already capitalized.
      - "enterprise": Assumes pre-interest unlevered cash flows (FCFF / unlevered owner earnings).
        PV equals enterprise_intrinsic_value; equity value = EV + excess_cash - total_debt.

    Growth funding (prevents "free growth" from maintenance-only owner earnings):
      - If incremental_roiic is provided (> 0):
          explicit reinvestment_rate = max(0, growth_rate / incremental_roiic)
          terminal reinvestment_rate = max(0, terminal_growth / incremental_roiic)
        (If growth_rate / incremental_roiic >= 1, distributable cash flow becomes negative or
        zero and a warning is emitted. If incremental_roiic > 1.0, a warning reminds users to
        verify a decimal was supplied rather than a percentage.)
      - Else if reinvestment_rate is provided ([0, 1)):
          both explicit and terminal distributable cash flows multiply owner earnings by
          (1 - reinvestment_rate).
      - Else if both growth_rate and terminal_growth are 0:
          emits growth_funding_mode="zero_growth_no_reinvestment_required" with no warning.
      - Else (neither provided and growth is non-zero):
          assumes owner_earnings_base is already net of growth investment (FCFE/FCFF),
          emits growth_funding_mode="unfunded_assumption_check_owner_earnings" and a warning.
    """
    _require_finite(
        owner_earnings_base=owner_earnings_base,
        growth_rate=growth_rate,
        discount_rate=discount_rate,
        terminal_growth=terminal_growth,
        shares=shares,
        market_price=market_price,
        excess_cash=excess_cash,
        total_debt=total_debt,
        reinvestment_rate=reinvestment_rate,
        incremental_roiic=incremental_roiic,
    )
    if cashflow_basis not in ("equity", "enterprise"):
        raise ValueError("cashflow_basis must be 'equity' or 'enterprise'")
    if not (-1.0 < growth_rate <= 1.0):
        raise ValueError("growth_rate must be a decimal in (-1, 1] (e.g., 0.06 for 6%)")
    if not (0.0 < discount_rate <= 1.0):
        raise ValueError("discount_rate must be a decimal in (0, 1] (e.g., 0.10 for 10%)")
    if not (-0.99 < terminal_growth < discount_rate):
        raise ValueError("terminal_growth must be a decimal in (-0.99, discount_rate)")
    if isinstance(years, bool) or not isinstance(years, int) or not (1 <= years <= 200):
        raise ValueError("years must be an integer between 1 and 200")
    if shares <= 0:
        raise ValueError("shares must be positive")
    if market_price is not None and market_price <= 0:
        raise ValueError("market_price must be positive when provided")
    if excess_cash < 0:
        raise ValueError("excess_cash must be non-negative")
    if total_debt < 0:
        raise ValueError("total_debt must be non-negative")
    if cashflow_basis == "equity" and total_debt != 0.0:
        raise ValueError(
            "total_debt cannot be non-zero when cashflow_basis='equity': equity-level owner earnings "
            "are already post-interest, so subtracting total_debt would double-count debt. "
            "Omit --total-debt for equity-level owner earnings, or pass --cashflow-basis enterprise "
            "if discounting pre-interest FCFF/unlevered owner earnings."
        )
    if reinvestment_rate is not None and not (0.0 <= reinvestment_rate < 1.0):
        raise ValueError("reinvestment_rate must be a decimal in [0, 1)")
    if incremental_roiic is not None and incremental_roiic <= 0.0:
        raise ValueError("incremental_roiic must be positive")

    warnings: list[str] = []
    if incremental_roiic is not None:
        growth_funding_mode = "incremental_roiic"
        if incremental_roiic > 1.0:
            warnings.append(
                f"incremental_roiic ({incremental_roiic:.2f}) exceeds 1.0 (100%); verify you passed "
                "a decimal (e.g., 0.15 for 15%, not 15) rather than a percentage."
            )
        explicit_rr = max(0.0, growth_rate / incremental_roiic)
        terminal_rr = max(0.0, terminal_growth / incremental_roiic)
        if explicit_rr >= 1.0:
            warnings.append(
                f"growth_rate / incremental_roiic ({explicit_rr:.2f}) >= 1.0; explicit-period "
                "distributable cash flow is zero or negative."
            )
        if terminal_rr >= 1.0:
            warnings.append(
                f"terminal_growth / incremental_roiic ({terminal_rr:.2f}) >= 1.0; terminal "
                "distributable cash flow is zero or negative."
            )
    elif reinvestment_rate is not None:
        growth_funding_mode = "reinvestment_rate"
        explicit_rr = reinvestment_rate
        terminal_rr = reinvestment_rate
    elif growth_rate == 0.0 and terminal_growth == 0.0:
        growth_funding_mode = "zero_growth_no_reinvestment_required"
        explicit_rr = 0.0
        terminal_rr = 0.0
    else:
        growth_funding_mode = "unfunded_assumption_check_owner_earnings"
        explicit_rr = 0.0
        terminal_rr = 0.0
        warnings.append(
            "No --reinvestment-rate or --incremental-roiic supplied: assuming owner_earnings is "
            "already net of growth investment (FCFE/FCFF). Buffett's 1986 maintenance-only owner "
            "earnings must have growth capex/WC deducted unless growth is truly capital-free."
        )

    def _compute_dcf(dr: float) -> tuple[float, float, float, float, float]:
        pv_exp = 0.0
        oe = owner_earnings_base
        for t in range(1, years + 1):
            oe *= 1.0 + growth_rate
            distributable_cf = oe * (1.0 - explicit_rr)
            pv_exp += distributable_cf / ((1.0 + dr) ** t)
        terminal_oe = oe * (1.0 + terminal_growth)
        terminal_cf = terminal_oe * (1.0 - terminal_rr)
        terminal_value = terminal_cf / (dr - terminal_growth)
        pv_term = terminal_value / ((1.0 + dr) ** years)
        pv_tot = pv_exp + pv_term
        eq_val = pv_tot + excess_cash if cashflow_basis == "equity" else pv_tot + excess_cash - total_debt
        iv_ps = eq_val / shares
        _require_finite(
            pv_explicit_cash_flows=pv_exp,
            pv_terminal_value=pv_term,
            operating_intrinsic_value=pv_tot,
            equity_intrinsic_value=eq_val,
            intrinsic_value_per_share=iv_ps,
        )
        return pv_exp, pv_term, pv_tot, eq_val, iv_ps

    pv_explicit, pv_terminal, pv_total, equity_value, iv_per_share = _compute_dcf(discount_rate)

    mos_pct = None
    if equity_value < 0:
        warnings.append("Equity intrinsic value is negative; margin of safety is not meaningful.")
    elif market_price is not None and iv_per_share > 0:
        mos_pct = (1.0 - market_price / iv_per_share) * 100.0
        _require_finite(margin_of_safety_pct=mos_pct)

    result: Dict[str, Any] = {
        "cashflow_basis": cashflow_basis,
        "growth_funding_mode": growth_funding_mode,
        "explicit_reinvestment_rate": round(explicit_rr, 6),
        "terminal_reinvestment_rate": round(terminal_rr, 6),
        "pv_explicit_cash_flows": round(pv_explicit, 4),
        "pv_terminal_value": round(pv_terminal, 4),
        "excess_cash": round(excess_cash, 4),
        "total_debt": round(total_debt, 4),
        "equity_intrinsic_value": round(equity_value, 4),
        "intrinsic_value_per_share": round(iv_per_share, 4),
        "market_price": round(market_price, 4) if market_price is not None else None,
        "margin_of_safety_pct": round(mos_pct, 4) if mos_pct is not None else None,
    }
    if cashflow_basis == "equity":
        result["equity_operating_value"] = round(pv_total, 4)
    else:
        result["enterprise_intrinsic_value"] = round(pv_total, 4)

    dr_high = round(discount_rate + 0.01, 10)
    dr_low = round(discount_rate - 0.01, 10)
    if discount_rate > 0.02 and (dr_low - terminal_growth) > 1e-9 and dr_high <= 1.0:
        high_res = _compute_dcf(dr_high)
        base_res = (pv_explicit, pv_terminal, pv_total, equity_value, iv_per_share)
        low_res = _compute_dcf(dr_low)
        inverted = high_res[4] > low_res[4]
        labels = (
            (
                ("dr_plus_1pct", dr_high, high_res),
                ("base", discount_rate, base_res),
                ("dr_minus_1pct", dr_low, low_res),
            )
            if inverted
            else (
                ("conservative", dr_high, high_res),
                ("base", discount_rate, base_res),
                ("optimistic", dr_low, low_res),
            )
        )
        scenarios: Dict[str, Any] = {}
        for label, dr, (_, _, _, s_eq, s_iv) in labels:
            s_mos = None
            if s_eq >= 0 and market_price is not None and s_iv > 0:
                s_mos = round((1.0 - market_price / s_iv) * 100.0, 4)
            scenarios[label] = {
                "discount_rate": round(dr, 4),
                "equity_intrinsic_value": round(s_eq, 4),
                "intrinsic_value_per_share": round(s_iv, 4),
                "margin_of_safety_pct": s_mos,
            }
        result["scenarios"] = scenarios
        if inverted:
            warnings.append(
                "Discount-rate sensitivity is inverted because cash flows are negative "
                "(a higher discount rate yields a less negative value); scenario keys use "
                "rate-based labels (dr_plus_1pct, base, dr_minus_1pct)."
            )

    if cashflow_basis == "equity" and excess_cash > 0:
        result["note"] = (
            "On equity basis with excess_cash > 0, ensure passive interest earned on excess cash "
            "is excluded from owner_earnings so it is not double-counted."
        )
    if warnings:
        result["warning"] = " ".join(warnings)
    return result


class TestBerkshireCalc(unittest.TestCase):
    def test_owner_earnings_happy_zero_and_negative_reported(self):
        r = owner_earnings(1000, 220, 30, 260, 40)
        self.assertAlmostEqual(r["owner_earnings"], 950.0)
        self.assertAlmostEqual(r["owner_earnings_to_reported"], 0.95)
        z = owner_earnings(0, 100, 0, 80, 0)
        self.assertAlmostEqual(z["owner_earnings"], 20.0)
        self.assertIsNone(z["owner_earnings_to_reported"])
        neg = owner_earnings(-100, 150, 0, 50, 0)
        self.assertAlmostEqual(neg["owner_earnings"], 0.0)
        self.assertIsNone(neg["owner_earnings_to_reported"])
        neg2 = owner_earnings(-100, 100, 0, 130, 0)
        self.assertAlmostEqual(neg2["owner_earnings"], -130.0)
        self.assertIsNone(neg2["owner_earnings_to_reported"])

    def test_owner_earnings_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            owner_earnings(float("nan"), 10, 0, 5)
        with self.assertRaises(ValueError):
            owner_earnings(100, float("inf"), 0, 5)

    def test_retained_dollar_test_pass_fail_issuance_and_errors(self):
        p = retained_dollar_test(1000, 2600, 1000)
        self.assertAlmostEqual(p["value_created_per_dollar_retained"], 1.6)
        self.assertTrue(p["passes_one_dollar_test"])
        f = retained_dollar_test(1000, 1500, 1000)
        self.assertFalse(f["passes_one_dollar_test"])
        # Positive net equity issuance (dilution) lowers adjusted delta market cap
        dil = retained_dollar_test(1000, 2200, 1000, net_equity_issuance=500)
        self.assertAlmostEqual(dil["adjusted_delta_market_cap"], 700.0)
        self.assertAlmostEqual(dil["value_created_per_dollar_retained"], 0.7)
        self.assertFalse(dil["passes_one_dollar_test"])
        # Negative net equity issuance (buybacks) increases adjusted delta market cap
        bb = retained_dollar_test(1000, 1800, 1000, net_equity_issuance=-300)
        self.assertAlmostEqual(bb["adjusted_delta_market_cap"], 1100.0)
        self.assertTrue(bb["passes_one_dollar_test"])
        with self.assertRaises(ValueError):
            retained_dollar_test(1000, 1500, 0)
        with self.assertRaises(ValueError):
            retained_dollar_test(1000, 1500, -100)
        with self.assertRaises(ValueError):
            retained_dollar_test(0, 1500, 100)
        with self.assertRaises(ValueError):
            retained_dollar_test(-500, 1500, 100)
        with self.assertRaises(ValueError):
            retained_dollar_test(1000, -100, 100)
        with self.assertRaises(ValueError):
            retained_dollar_test(float("nan"), 1500, 100)

    def test_float_cost_negative_positive_and_errors(self):
        neg = float_cost(20, 1000, 0.04)
        self.assertAlmostEqual(neg["cost_of_float_pct"], -2.0)
        self.assertTrue(neg["is_negative_cost_float"])
        self.assertAlmostEqual(neg["funding_advantage_pct"], 6.0)
        pos = float_cost(-30, 1000, 0.04)
        self.assertAlmostEqual(pos["cost_of_float_pct"], 3.0)
        self.assertFalse(pos["is_negative_cost_float"])
        with self.assertRaises(ValueError):
            float_cost(10, 0)
        with self.assertRaises(ValueError):
            float_cost(10, -500)
        with self.assertRaises(ValueError):
            float_cost(10, 1000, 4.5)  # percentage passed instead of decimal
        with self.assertRaises(ValueError):
            float_cost(10, 1000, float("inf"))

    def test_look_through_earnings_note_and_errors(self):
        r = look_through_earnings(371, 250, 0.12)
        self.assertAlmostEqual(r["after_tax_retained_earnings"], 220.0)
        self.assertAlmostEqual(r["look_through_earnings"], 591.0)
        self.assertNotIn("note", r)
        r0 = look_through_earnings(371, 250, 0.0)
        self.assertIn("note", r0)
        with self.assertRaises(ValueError):
            look_through_earnings(100, 50, -0.01)
        with self.assertRaises(ValueError):
            look_through_earnings(100, 50, 1.0)
        with self.assertRaises(ValueError):
            look_through_earnings(100, float("nan"), 0.1)

    def test_buyback_hurdle_accretive_dilutive_neutral_and_warnings(self):
        acc = buyback_hurdle(100, 150, 100, 1000)
        self.assertTrue(acc["is_value_accretive"])
        self.assertGreater(acc["intrinsic_value_after"], 150.0)
        dil = buyback_hurdle(100, 100, 150, 1500)
        self.assertFalse(dil["is_value_accretive"])
        self.assertLess(dil["intrinsic_value_after"], 100.0)
        # Exact price == IV, including float-tricky values that could round upward in iv_after
        neu = buyback_hurdle(100, 100, 100, 1000)
        self.assertAlmostEqual(neu["intrinsic_value_after"], 100.0)
        self.assertFalse(neu["is_value_accretive"])
        neu_float = buyback_hurdle(3, 0.3, 0.3, 0.1)
        self.assertFalse(neu_float["is_value_accretive"])
        # Zero spend is not accretive
        zero_spend = buyback_hurdle(100, 150, 100, 0)
        self.assertFalse(zero_spend["is_value_accretive"])
        # Extreme retirement warning (>= 50% of shares)
        big = buyback_hurdle(100, 100, 100, 5000)
        self.assertIn("warning", big)
        # Negative post-buyback IV warning
        neg_iv = buyback_hurdle(100, 100, 300, 15000)
        self.assertLess(neg_iv["intrinsic_value_after"], 0)
        self.assertIn("warning", neg_iv)

    def test_buyback_hurdle_edge_rejections(self):
        with self.assertRaises(ValueError):
            buyback_hurdle(100, 0, 100, 500)
        with self.assertRaises(ValueError):
            buyback_hurdle(100, -50, 100, 500)
        with self.assertRaises(ValueError):
            buyback_hurdle(100, 150, 100, 10000)  # retires 100% of shares
        with self.assertRaises(ValueError):
            buyback_hurdle(100, 150, 100, 12000)  # retires >100% of shares
        with self.assertRaises(ValueError):
            buyback_hurdle(0, 150, 100, 500)
        with self.assertRaises(ValueError):
            buyback_hurdle(100, 150, 0, 500)
        with self.assertRaises(ValueError):
            buyback_hurdle(100, 150, 100, -100)
        with self.assertRaises(ValueError):
            buyback_hurdle(100, float("nan"), 100, 500)

    def test_intrinsic_value_range_equity_basis_default_and_unfunded_warning(self):
        r = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=10,
            market_price=120,
            excess_cash=200,
        )
        self.assertEqual(r["cashflow_basis"], "equity")
        self.assertEqual(r["growth_funding_mode"], "unfunded_assumption_check_owner_earnings")
        self.assertIn("warning", r)
        self.assertIn("note", r)
        self.assertIn("equity_operating_value", r)
        self.assertNotIn("enterprise_intrinsic_value", r)
        self.assertAlmostEqual(
            r["equity_intrinsic_value"],
            r["equity_operating_value"] + 200.0,
            places=3,
        )
        self.assertIn("scenarios", r)
        self.assertEqual(set(r["scenarios"].keys()), {"conservative", "base", "optimistic"})
        self.assertLess(
            r["scenarios"]["conservative"]["intrinsic_value_per_share"],
            r["scenarios"]["base"]["intrinsic_value_per_share"],
        )
        self.assertLess(
            r["scenarios"]["base"]["intrinsic_value_per_share"],
            r["scenarios"]["optimistic"]["intrinsic_value_per_share"],
        )

    def test_intrinsic_value_range_incremental_roiic_and_reinvestment_rate(self):
        # Acme example: unfunded vs incremental_roiic=0.15 reverses margin of safety cushion!
        unfunded = intrinsic_value_range(
            owner_earnings_base=120,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=100,
            market_price=20,
            excess_cash=150,
            cashflow_basis="equity",
        )
        funded = intrinsic_value_range(
            owner_earnings_base=120,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=100,
            market_price=20,
            excess_cash=150,
            cashflow_basis="equity",
            incremental_roiic=0.15,
        )
        self.assertEqual(funded["growth_funding_mode"], "incremental_roiic")
        self.assertAlmostEqual(funded["explicit_reinvestment_rate"], 0.4, places=6)
        self.assertAlmostEqual(funded["terminal_reinvestment_rate"], 0.2, places=6)
        self.assertNotIn("warning", funded)
        self.assertGreater(unfunded["intrinsic_value_per_share"], 20.0)
        self.assertLess(funded["intrinsic_value_per_share"], 20.0)
        self.assertLess(funded["margin_of_safety_pct"], 0.0)

        # Fixed reinvestment rate mode
        rr = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=10,
            reinvestment_rate=0.25,
        )
        self.assertEqual(rr["growth_funding_mode"], "reinvestment_rate")
        self.assertAlmostEqual(rr["explicit_reinvestment_rate"], 0.25)
        self.assertAlmostEqual(rr["terminal_reinvestment_rate"], 0.25)
        self.assertNotIn("warning", rr)

        # Value-destroying growth (g > ROIIC) emits warning instead of crashing
        vd = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.12,
            discount_rate=0.10,
            terminal_growth=0.03,
            incremental_roiic=0.10,
        )
        self.assertIn("warning", vd)
        self.assertLess(vd["pv_explicit_cash_flows"], 0)

    def test_intrinsic_value_range_scenario_float_drift_guard(self):
        # In IEEE 754 float, 0.10 - 0.01 == 0.09000000000000001 > 0.09.
        # Scenarios must be omitted cleanly instead of dividing by ~1e-17.
        r = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.09,
            years=10,
            shares=10,
            reinvestment_rate=0.2,
        )
        self.assertNotIn("scenarios", r)

    def test_intrinsic_value_range_negative_cf_no_inverted_labels(self):
        r = intrinsic_value_range(
            owner_earnings_base=-100,
            growth_rate=0.03,
            discount_rate=0.10,
            terminal_growth=0.02,
            years=5,
            shares=10,
            reinvestment_rate=0.0,
        )
        self.assertIn("scenarios", r)
        self.assertEqual(set(r["scenarios"].keys()), {"dr_plus_1pct", "base", "dr_minus_1pct"})
        self.assertGreater(
            r["scenarios"]["dr_plus_1pct"]["intrinsic_value_per_share"],
            r["scenarios"]["dr_minus_1pct"]["intrinsic_value_per_share"],
        )
        self.assertIn("warning", r)
        self.assertIn("inverted", r["warning"])

    def test_intrinsic_value_range_high_incremental_roiic_warning(self):
        # Percentage-style input (15 instead of 0.15) warns without blocking legitimate high ROIIC.
        pct_style = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            incremental_roiic=15.0,
        )
        self.assertIn("warning", pct_style)
        self.assertIn("exceeds 1.0", pct_style["warning"])
        asset_light = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            incremental_roiic=1.5,
        )
        self.assertIn("warning", asset_light)
        self.assertIn("exceeds 1.0", asset_light["warning"])
        boundary = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            incremental_roiic=1.0,
        )
        self.assertNotIn("warning", boundary)

    def test_intrinsic_value_range_zero_growth_suppresses_unfunded_warning(self):
        z = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.0,
            discount_rate=0.10,
            terminal_growth=0.0,
            years=5,
            shares=10,
        )
        self.assertEqual(z["growth_funding_mode"], "zero_growth_no_reinvestment_required")
        self.assertNotIn("warning", z)
        # Non-zero terminal growth still triggers unfunded growth warning
        tz = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.0,
            discount_rate=0.10,
            terminal_growth=0.02,
            years=5,
            shares=10,
        )
        self.assertEqual(tz["growth_funding_mode"], "unfunded_assumption_check_owner_earnings")
        self.assertIn("warning", tz)

    def test_intrinsic_value_range_equity_rejects_nonzero_debt(self):
        with self.assertRaisesRegex(ValueError, "double-count"):
            intrinsic_value_range(
                owner_earnings_base=100,
                growth_rate=0.06,
                discount_rate=0.10,
                terminal_growth=0.03,
                total_debt=100,
            )

    def test_intrinsic_value_range_enterprise_basis_subtracts_debt(self):
        r = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=10,
            market_price=120,
            excess_cash=200,
            total_debt=350,
            cashflow_basis="enterprise",
            incremental_roiic=0.15,
        )
        self.assertEqual(r["cashflow_basis"], "enterprise")
        self.assertIn("enterprise_intrinsic_value", r)
        self.assertNotIn("equity_operating_value", r)
        self.assertNotIn("note", r)
        self.assertAlmostEqual(
            r["equity_intrinsic_value"],
            r["enterprise_intrinsic_value"] + 200.0 - 350.0,
            places=3,
        )

    def test_intrinsic_value_range_negative_equity_warning(self):
        r = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.02,
            discount_rate=0.10,
            terminal_growth=0.02,
            years=5,
            shares=10,
            market_price=50,
            excess_cash=0,
            total_debt=5000,
            cashflow_basis="enterprise",
            reinvestment_rate=0.1,
        )
        self.assertLess(r["equity_intrinsic_value"], 0)
        self.assertIsNone(r["margin_of_safety_pct"])
        self.assertIn("warning", r)

    def test_intrinsic_value_range_validation_errors(self):
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 6.0, 0.10, 0.03)  # percentage passed instead of decimal
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, -1.5, 0.10, 0.03)  # growth <= -100%
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, -0.02, -0.05)  # negative discount rate
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.0, -0.02)  # zero discount rate
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 1.5, 0.03)  # discount > 100%
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.08, 0.08)  # discount == terminal
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.08, 0.10)  # discount < terminal
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, years=0)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, years=100000)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, shares=0)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, market_price=-10)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, excess_cash=-100)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, total_debt=-500, cashflow_basis="enterprise")
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, reinvestment_rate=1.0)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, incremental_roiic=0.0)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, cashflow_basis="invalid")
        with self.assertRaises(ValueError):
            intrinsic_value_range(float("nan"), 0.05, 0.10, 0.03)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, float("inf"), 0.10, 0.03)

    def test_cli_json_error_exit_code_2(self):
        cases = [
            [
                "buyback-hurdle",
                "--shares-before", "100",
                "--intrinsic-value-per-share", "0",
                "--buyback-price", "50",
                "--buyback-spend", "500",
            ],
            [
                "intrinsic-value-range",
                "--owner-earnings", "100",
                "--growth-rate", "0.05",
                "--discount-rate", "0.10",
                "--terminal-growth", "0.03",
                "--total-debt", "250",
            ],
            [
                "intrinsic-value-range",
                "--owner-earnings", "nan",
                "--growth-rate", "0.05",
                "--discount-rate", "0.10",
                "--terminal-growth", "0.03",
            ],
            [
                "intrinsic-value-range",
                "--owner-earnings", "100",
                "--growth-rate", "0.05",
                "--discount-rate", "0.10",
                "--terminal-growth", "0.03",
                "--years", "100000",
            ],
            [
                "float-cost",
                "--underwriting-profit", "10",
                "--average-float", "1000",
                "--treasury-yield", "4.5",
            ],
        ]
        for argv in cases:
            stderr_buf = io.StringIO()
            stdout_buf = io.StringIO()
            with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
                rc = main(argv)
            self.assertEqual(rc, 2)
            self.assertEqual(stdout_buf.getvalue(), "")
            payload = json.loads(stderr_buf.getvalue())
            self.assertIn("error", payload)
            self.assertIsInstance(payload["error"], str)
            self.assertTrue(payload["error"])

    def test_cli_happy_path_stdout_json(self):
        stderr_buf = io.StringIO()
        stdout_buf = io.StringIO()
        argv = [
            "intrinsic-value-range",
            "--owner-earnings", "100",
            "--growth-rate", "0.06",
            "--discount-rate", "0.10",
            "--terminal-growth", "0.03",
            "--years", "10",
            "--shares", "10",
            "--excess-cash", "200",
            "--cashflow-basis", "equity",
            "--incremental-roiic", "0.15",
        ]
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            rc = main(argv)
        self.assertEqual(rc, 0)
        self.assertEqual(stderr_buf.getvalue(), "")
        payload = json.loads(stdout_buf.getvalue())
        self.assertEqual(payload["cashflow_basis"], "equity")
        self.assertEqual(payload["growth_funding_mode"], "incremental_roiic")
        self.assertIn("equity_operating_value", payload)
        self.assertIn("scenarios", payload)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Berkshire Shareholder Letters analytical calculator")
    p.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    sub = p.add_subparsers(dest="cmd")

    s1 = sub.add_parser("owner-earnings")
    s1.add_argument("--reported-earnings", type=float, required=True)
    s1.add_argument("--depreciation", type=float, required=True)
    s1.add_argument(
        "--other-non-cash",
        type=float,
        default=0.0,
        help="Non-cash charges EXCLUDING stock-based compensation (SBC)",
    )
    s1.add_argument("--maintenance-capex", type=float, required=True)
    s1.add_argument("--incremental-working-capital", type=float, default=0.0)

    s2 = sub.add_parser("retained-dollar-test")
    s2.add_argument("--start-market-cap", type=float, required=True)
    s2.add_argument("--end-market-cap", type=float, required=True)
    s2.add_argument(
        "--cumulative-retained-earnings",
        type=float,
        required=True,
        help="Cumulative net income minus dividends (do not add dividends back to numerator)",
    )
    s2.add_argument(
        "--net-equity-issuance",
        type=float,
        default=0.0,
        help="Positive for net shares issued/dilution, negative for net buybacks",
    )

    s3 = sub.add_parser("float-cost")
    s3.add_argument("--underwriting-profit", type=float, required=True)
    s3.add_argument("--average-float", type=float, required=True)
    s3.add_argument(
        "--treasury-yield",
        type=float,
        default=0.0,
        help="Decimal in [-1, 1], e.g., 0.045 for 4.5%%",
    )

    s4 = sub.add_parser("look-through-earnings")
    s4.add_argument("--operating-earnings", type=float, required=True)
    s4.add_argument("--investee-retained-earnings", type=float, required=True)
    s4.add_argument("--tax-rate", type=float, default=0.0)

    s5 = sub.add_parser("buyback-hurdle")
    s5.add_argument("--shares-before", type=float, required=True)
    s5.add_argument("--intrinsic-value-per-share", type=float, required=True)
    s5.add_argument("--buyback-price", type=float, required=True)
    s5.add_argument("--buyback-spend", type=float, required=True)

    s6 = sub.add_parser("intrinsic-value-range")
    s6.add_argument("--owner-earnings", type=float, required=True)
    s6.add_argument("--growth-rate", type=float, required=True, help="Decimal in (-1, 1]")
    s6.add_argument("--discount-rate", type=float, required=True, help="Decimal in (0, 1]")
    s6.add_argument("--terminal-growth", type=float, required=True, help="Decimal in (-0.99, discount_rate)")
    s6.add_argument("--years", type=int, default=10, help="Explicit forecast years (1..200)")
    s6.add_argument("--shares", type=float, default=1.0)
    s6.add_argument("--market-price", type=float, default=None)
    s6.add_argument(
        "--cashflow-basis",
        choices=["equity", "enterprise"],
        default="equity",
        help="equity (default, post-interest owner earnings) or enterprise (pre-interest FCFF/unlevered)",
    )
    s6.add_argument(
        "--excess-cash",
        type=float,
        default=0.0,
        help="Surplus non-operating cash/investments not already capitalized in owner earnings",
    )
    s6.add_argument(
        "--total-debt",
        type=float,
        default=0.0,
        help="Total debt (allowed only with --cashflow-basis enterprise to avoid double-counting)",
    )
    s6.add_argument(
        "--reinvestment-rate",
        type=float,
        default=None,
        help="Optional fraction of owner earnings reinvested for growth, in [0, 1)",
    )
    s6.add_argument(
        "--incremental-roiic",
        type=float,
        default=None,
        help="Optional incremental ROIIC as a decimal (> 0, e.g., 0.15 for 15%%); takes precedence over --reinvestment-rate",
    )
    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestBerkshireCalc)
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if res.wasSuccessful() else 1

    try:
        if args.cmd == "owner-earnings":
            out = owner_earnings(
                args.reported_earnings,
                args.depreciation,
                args.other_non_cash,
                args.maintenance_capex,
                args.incremental_working_capital,
            )
        elif args.cmd == "retained-dollar-test":
            out = retained_dollar_test(
                args.start_market_cap,
                args.end_market_cap,
                args.cumulative_retained_earnings,
                args.net_equity_issuance,
            )
        elif args.cmd == "float-cost":
            out = float_cost(
                args.underwriting_profit,
                args.average_float,
                args.treasury_yield,
            )
        elif args.cmd == "look-through-earnings":
            out = look_through_earnings(
                args.operating_earnings,
                args.investee_retained_earnings,
                args.tax_rate,
            )
        elif args.cmd == "buyback-hurdle":
            out = buyback_hurdle(
                args.shares_before,
                args.intrinsic_value_per_share,
                args.buyback_price,
                args.buyback_spend,
            )
        elif args.cmd == "intrinsic-value-range":
            out = intrinsic_value_range(
                args.owner_earnings,
                args.growth_rate,
                args.discount_rate,
                args.terminal_growth,
                args.years,
                args.shares,
                args.market_price,
                args.excess_cash,
                args.total_debt,
                args.cashflow_basis,
                args.reinvestment_rate,
                args.incremental_roiic,
            )
        else:
            parser.print_help()
            return 1

        print(json.dumps(out, allow_nan=False, indent=2))
        return 0
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}, allow_nan=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
