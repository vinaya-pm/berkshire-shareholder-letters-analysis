#!/usr/bin/env python3
"""Stdlib-only calculator for Berkshire Hathaway shareholder letters analysis.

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
    """Compute Buffett (1986) owner earnings."""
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
    ratio = oe / reported_earnings if reported_earnings != 0 else None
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
) -> Dict[str, Any]:
    """Compute Buffett (1984) retained-dollar market value creation ratio."""
    _require_finite(
        start_market_cap=start_market_cap,
        end_market_cap=end_market_cap,
        cumulative_retained_earnings=cumulative_retained_earnings,
    )
    if cumulative_retained_earnings <= 0:
        raise ValueError("cumulative_retained_earnings must be positive")
    delta_mc = end_market_cap - start_market_cap
    ratio = delta_mc / cumulative_retained_earnings
    _require_finite(delta_market_cap=delta_mc, value_created_per_dollar_retained=ratio)
    return {
        "start_market_cap": round(start_market_cap, 4),
        "end_market_cap": round(end_market_cap, 4),
        "delta_market_cap": round(delta_mc, 4),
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
    return {
        "operating_earnings": round(operating_earnings, 4),
        "investee_retained_earnings": round(investee_retained_earnings, 4),
        "estimated_distribution_tax_rate": round(estimated_distribution_tax_rate, 4),
        "after_tax_retained_earnings": round(net_retained, 4),
        "look_through_earnings": round(total, 4),
    }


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
    return {
        "shares_before": round(shares_before, 4),
        "shares_repurchased": round(shares_repurchased, 4),
        "shares_after": round(shares_after, 4),
        "buyback_price": round(buyback_price, 4),
        "intrinsic_value_before": round(intrinsic_value_per_share, 4),
        "intrinsic_value_after": round(iv_after, 4),
        "per_share_iv_change_pct": round(change_pct, 4),
        "price_discount_to_iv_pct": round(discount_pct, 4),
        "is_value_accretive": iv_after > intrinsic_value_per_share,
    }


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
) -> Dict[str, Any]:
    """Two-stage discounted owner-earnings intrinsic value per share & margin of safety.

    cashflow_basis:
      - "equity" (default): Assumes post-interest owner earnings starting from net income.
        PV equals equity_operating_value; total_debt must be 0 to avoid double-counting debt.
        excess_cash represents surplus non-operating cash/investments not already capitalized.
      - "enterprise": Assumes pre-interest unlevered cash flows (FCFF / unlevered owner earnings).
        PV equals enterprise_intrinsic_value; equity value = EV + excess_cash - total_debt.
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
    )
    if cashflow_basis not in ("equity", "enterprise"):
        raise ValueError("cashflow_basis must be 'equity' or 'enterprise'")
    if discount_rate <= 0:
        raise ValueError("discount_rate must be positive")
    if discount_rate <= terminal_growth:
        raise ValueError("discount_rate must exceed terminal_growth")
    if isinstance(years, bool) or not isinstance(years, int) or years < 1:
        raise ValueError("years must be an integer >= 1")
    if shares <= 0:
        raise ValueError("shares must be positive")
    if cashflow_basis == "equity" and total_debt != 0.0:
        raise ValueError(
            "total_debt cannot be non-zero when cashflow_basis='equity': equity-level owner earnings "
            "are already post-interest, so subtracting total_debt would double-count debt. "
            "Omit --total-debt for equity-level owner earnings, or pass --cashflow-basis enterprise "
            "if discounting pre-interest FCFF/unlevered owner earnings."
        )

    pv_explicit = 0.0
    cf = owner_earnings_base
    for t in range(1, years + 1):
        cf *= 1.0 + growth_rate
        pv_explicit += cf / ((1.0 + discount_rate) ** t)
    terminal_cf = cf * (1.0 + terminal_growth)
    terminal_value = terminal_cf / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / ((1.0 + discount_rate) ** years)
    pv_total = pv_explicit + pv_terminal

    if cashflow_basis == "equity":
        equity_value = pv_total + excess_cash
    else:
        equity_value = pv_total + excess_cash - total_debt

    iv_per_share = equity_value / shares
    _require_finite(
        pv_explicit_cash_flows=pv_explicit,
        pv_terminal_value=pv_terminal,
        operating_intrinsic_value=pv_total,
        equity_intrinsic_value=equity_value,
        intrinsic_value_per_share=iv_per_share,
    )

    mos_pct = None
    warning = None
    if equity_value < 0:
        warning = "Equity intrinsic value is negative; margin of safety is not meaningful."
    elif market_price is not None and iv_per_share > 0:
        mos_pct = (1.0 - market_price / iv_per_share) * 100.0
        _require_finite(margin_of_safety_pct=mos_pct)

    result: Dict[str, Any] = {
        "cashflow_basis": cashflow_basis,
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
    if warning is not None:
        result["warning"] = warning
    return result


class TestBerkshireCalc(unittest.TestCase):
    def test_owner_earnings_happy_and_zero_reported(self):
        r = owner_earnings(1000, 220, 30, 260, 40)
        self.assertAlmostEqual(r["owner_earnings"], 950.0)
        self.assertAlmostEqual(r["owner_earnings_to_reported"], 0.95)
        z = owner_earnings(0, 100, 0, 80, 0)
        self.assertAlmostEqual(z["owner_earnings"], 20.0)
        self.assertIsNone(z["owner_earnings_to_reported"])

    def test_owner_earnings_rejects_non_finite(self):
        with self.assertRaises(ValueError):
            owner_earnings(float("nan"), 10, 0, 5)
        with self.assertRaises(ValueError):
            owner_earnings(100, float("inf"), 0, 5)

    def test_retained_dollar_test_pass_fail_and_errors(self):
        p = retained_dollar_test(1000, 2600, 1000)
        self.assertAlmostEqual(p["value_created_per_dollar_retained"], 1.6)
        self.assertTrue(p["passes_one_dollar_test"])
        f = retained_dollar_test(1000, 1500, 1000)
        self.assertFalse(f["passes_one_dollar_test"])
        with self.assertRaises(ValueError):
            retained_dollar_test(1000, 1500, 0)
        with self.assertRaises(ValueError):
            retained_dollar_test(1000, 1500, -100)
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
            float_cost(10, 1000, float("inf"))

    def test_look_through_earnings_and_errors(self):
        r = look_through_earnings(371, 250, 0.12)
        self.assertAlmostEqual(r["after_tax_retained_earnings"], 220.0)
        self.assertAlmostEqual(r["look_through_earnings"], 591.0)
        with self.assertRaises(ValueError):
            look_through_earnings(100, 50, -0.01)
        with self.assertRaises(ValueError):
            look_through_earnings(100, 50, 1.0)
        with self.assertRaises(ValueError):
            look_through_earnings(100, float("nan"), 0.1)

    def test_buyback_hurdle_accretive_dilutive_neutral(self):
        acc = buyback_hurdle(100, 150, 100, 1000)
        self.assertTrue(acc["is_value_accretive"])
        self.assertGreater(acc["intrinsic_value_after"], 150.0)
        dil = buyback_hurdle(100, 100, 150, 1500)
        self.assertFalse(dil["is_value_accretive"])
        self.assertLess(dil["intrinsic_value_after"], 100.0)
        neu = buyback_hurdle(100, 100, 100, 1000)
        self.assertAlmostEqual(neu["intrinsic_value_after"], 100.0)
        self.assertFalse(neu["is_value_accretive"])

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

    def test_intrinsic_value_range_equity_basis_default(self):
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
        self.assertIn("equity_operating_value", r)
        self.assertNotIn("enterprise_intrinsic_value", r)
        self.assertAlmostEqual(
            r["equity_intrinsic_value"],
            r["equity_operating_value"] + 200.0,
            places=3,
        )
        self.assertGreater(r["intrinsic_value_per_share"], 0)
        self.assertIsNotNone(r["margin_of_safety_pct"])
        self.assertNotIn("warning", r)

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
        )
        self.assertEqual(r["cashflow_basis"], "enterprise")
        self.assertIn("enterprise_intrinsic_value", r)
        self.assertNotIn("equity_operating_value", r)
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
        )
        self.assertLess(r["equity_intrinsic_value"], 0)
        self.assertIsNone(r["margin_of_safety_pct"])
        self.assertIn("warning", r)

    def test_intrinsic_value_range_validation_errors(self):
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, -0.02, -0.05)  # negative discount rate
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.0, -0.02)  # zero discount rate
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.08, 0.08)  # discount == terminal
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.08, 0.10)  # discount < terminal
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, years=0)
        with self.assertRaises(ValueError):
            intrinsic_value_range(100, 0.05, 0.10, 0.03, shares=0)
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
        ]
        with redirect_stdout(stdout_buf), redirect_stderr(stderr_buf):
            rc = main(argv)
        self.assertEqual(rc, 0)
        self.assertEqual(stderr_buf.getvalue(), "")
        payload = json.loads(stdout_buf.getvalue())
        self.assertEqual(payload["cashflow_basis"], "equity")
        self.assertIn("equity_operating_value", payload)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Berkshire Shareholder Letters analytical calculator")
    p.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    sub = p.add_subparsers(dest="cmd")

    s1 = sub.add_parser("owner-earnings")
    s1.add_argument("--reported-earnings", type=float, required=True)
    s1.add_argument("--depreciation", type=float, required=True)
    s1.add_argument("--other-non-cash", type=float, default=0.0)
    s1.add_argument("--maintenance-capex", type=float, required=True)
    s1.add_argument("--incremental-working-capital", type=float, default=0.0)

    s2 = sub.add_parser("retained-dollar-test")
    s2.add_argument("--start-market-cap", type=float, required=True)
    s2.add_argument("--end-market-cap", type=float, required=True)
    s2.add_argument("--cumulative-retained-earnings", type=float, required=True)

    s3 = sub.add_parser("float-cost")
    s3.add_argument("--underwriting-profit", type=float, required=True)
    s3.add_argument("--average-float", type=float, required=True)
    s3.add_argument("--treasury-yield", type=float, default=0.0)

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
    s6.add_argument("--growth-rate", type=float, required=True)
    s6.add_argument("--discount-rate", type=float, required=True)
    s6.add_argument("--terminal-growth", type=float, required=True)
    s6.add_argument("--years", type=int, default=10)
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
            )
        else:
            parser.print_help()
            return 1

        print(json.dumps(out, allow_nan=False, indent=2))
        return 0
    except (ValueError, ZeroDivisionError) as exc:
        print(json.dumps({"error": str(exc)}, allow_nan=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
