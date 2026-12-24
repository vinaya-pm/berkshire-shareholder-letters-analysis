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
import json
import sys
import unittest
from typing import Dict, Any


def owner_earnings(
    reported_earnings: float,
    depreciation: float,
    other_non_cash: float,
    maintenance_capex: float,
    incremental_working_capital: float = 0.0,
) -> Dict[str, Any]:
    """Compute Buffett (1986) owner earnings."""
    oe = (
        reported_earnings
        + depreciation
        + other_non_cash
        - maintenance_capex
        - incremental_working_capital
    )
    ratio = oe / reported_earnings if reported_earnings != 0 else None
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
    if cumulative_retained_earnings <= 0:
        raise ValueError("cumulative_retained_earnings must be positive")
    delta_mc = end_market_cap - start_market_cap
    ratio = delta_mc / cumulative_retained_earnings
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
    if average_float <= 0:
        raise ValueError("average_float must be positive")
    cost = -underwriting_profit / average_float
    spread_vs_treasury = treasury_yield - cost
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
    if not (0.0 <= estimated_distribution_tax_rate < 1.0):
        raise ValueError("estimated_distribution_tax_rate must be in [0, 1)")
    net_retained = investee_retained_earnings * (1.0 - estimated_distribution_tax_rate)
    total = operating_earnings + net_retained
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
    if shares_before <= 0 or buyback_price <= 0 or buyback_spend < 0:
        raise ValueError("shares_before and buyback_price must be positive; buyback_spend non-negative")
    shares_repurchased = buyback_spend / buyback_price
    if shares_repurchased >= shares_before:
        raise ValueError("buyback_spend cannot retire 100% or more of shares")
    total_iv_before = shares_before * intrinsic_value_per_share
    total_iv_after = total_iv_before - buyback_spend
    shares_after = shares_before - shares_repurchased
    iv_after = total_iv_after / shares_after
    change_pct = (iv_after / intrinsic_value_per_share - 1.0) * 100.0
    discount_pct = (1.0 - buyback_price / intrinsic_value_per_share) * 100.0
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
) -> Dict[str, Any]:
    """Two-stage discounted owner-earnings intrinsic value per share & margin of safety."""
    if discount_rate <= terminal_growth:
        raise ValueError("discount_rate must exceed terminal_growth")
    if years < 1 or shares <= 0:
        raise ValueError("years must be >= 1 and shares must be > 0")
    pv_explicit = 0.0
    cf = owner_earnings_base
    for t in range(1, years + 1):
        cf *= 1.0 + growth_rate
        pv_explicit += cf / ((1.0 + discount_rate) ** t)
    terminal_cf = cf * (1.0 + terminal_growth)
    terminal_value = terminal_cf / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / ((1.0 + discount_rate) ** years)
    ev = pv_explicit + pv_terminal
    equity_value = ev + excess_cash - total_debt
    iv_per_share = equity_value / shares
    mos_pct = None
    if market_price is not None and iv_per_share > 0:
        mos_pct = (1.0 - market_price / iv_per_share) * 100.0
    return {
        "pv_explicit_cash_flows": round(pv_explicit, 4),
        "pv_terminal_value": round(pv_terminal, 4),
        "operating_intrinsic_value": round(ev, 4),
        "equity_intrinsic_value": round(equity_value, 4),
        "intrinsic_value_per_share": round(iv_per_share, 4),
        "market_price": round(market_price, 4) if market_price is not None else None,
        "margin_of_safety_pct": round(mos_pct, 4) if mos_pct is not None else None,
    }


class TestBerkshireCalc(unittest.TestCase):
    def test_owner_earnings(self):
        r = owner_earnings(1000, 220, 30, 260, 40)
        self.assertAlmostEqual(r["owner_earnings"], 950.0)
        self.assertAlmostEqual(r["owner_earnings_to_reported"], 0.95)

    def test_retained_dollar_test_pass_and_fail(self):
        p = retained_dollar_test(1000, 2600, 1000)
        self.assertAlmostEqual(p["value_created_per_dollar_retained"], 1.6)
        self.assertTrue(p["passes_one_dollar_test"])
        f = retained_dollar_test(1000, 1500, 1000)
        self.assertFalse(f["passes_one_dollar_test"])

    def test_float_cost_negative_and_positive(self):
        neg = float_cost(20, 1000, 0.04)
        self.assertAlmostEqual(neg["cost_of_float_pct"], -2.0)
        self.assertTrue(neg["is_negative_cost_float"])
        self.assertAlmostEqual(neg["funding_advantage_pct"], 6.0)
        pos = float_cost(-30, 1000, 0.04)
        self.assertAlmostEqual(pos["cost_of_float_pct"], 3.0)
        self.assertFalse(pos["is_negative_cost_float"])

    def test_look_through_earnings(self):
        r = look_through_earnings(371, 250, 0.12)
        self.assertAlmostEqual(r["after_tax_retained_earnings"], 220.0)
        self.assertAlmostEqual(r["look_through_earnings"], 591.0)

    def test_buyback_hurdle_accretive_and_dilutive(self):
        acc = buyback_hurdle(100, 150, 100, 1000)
        self.assertTrue(acc["is_value_accretive"])
        self.assertGreater(acc["intrinsic_value_after"], 150.0)
        dil = buyback_hurdle(100, 100, 150, 1500)
        self.assertFalse(dil["is_value_accretive"])
        self.assertLess(dil["intrinsic_value_after"], 100.0)

    def test_intrinsic_value_range(self):
        r = intrinsic_value_range(
            owner_earnings_base=100,
            growth_rate=0.06,
            discount_rate=0.10,
            terminal_growth=0.03,
            years=10,
            shares=10,
            market_price=120,
            excess_cash=200,
            total_debt=100,
        )
        self.assertGreater(r["intrinsic_value_per_share"], 0)
        self.assertIsNotNone(r["margin_of_safety_pct"])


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
    s6.add_argument("--excess-cash", type=float, default=0.0)
    s6.add_argument("--total-debt", type=float, default=0.0)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestBerkshireCalc)
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if res.wasSuccessful() else 1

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
        )
    else:
        parser.print_help()
        return 1

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
