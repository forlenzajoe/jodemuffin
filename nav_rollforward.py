#!/usr/bin/env python3
"""
Fund NAV Rollforward — computes period-by-period NAV from component line items.
"""

from dataclasses import dataclass, field
from typing import List
import csv
import sys


@dataclass
class Period:
    label: str
    beginning_nav: float
    subscriptions: float = 0.0
    redemptions: float = 0.0
    realized_pnl: float = 0.0
    unrealized_pnl_change: float = 0.0
    management_fees: float = 0.0
    performance_fees: float = 0.0

    @property
    def net_capital_activity(self) -> float:
        return self.subscriptions - self.redemptions

    @property
    def total_pnl(self) -> float:
        return self.realized_pnl + self.unrealized_pnl_change

    @property
    def total_fees(self) -> float:
        return self.management_fees + self.performance_fees

    @property
    def ending_nav(self) -> float:
        return (
            self.beginning_nav
            + self.net_capital_activity
            + self.total_pnl
            - self.total_fees
        )

    @property
    def period_return_pct(self) -> float:
        """Return % based on beginning NAV + avg capital activity (simplified)."""
        base = self.beginning_nav + self.net_capital_activity / 2
        if base == 0:
            return 0.0
        return (self.total_pnl - self.total_fees) / base * 100


def build_rollforward(periods: List[Period]) -> List[Period]:
    """Chain periods so each beginning NAV equals the prior ending NAV."""
    for i in range(1, len(periods)):
        periods[i].beginning_nav = periods[i - 1].ending_nav
    return periods


def print_rollforward(periods: List[Period]) -> None:
    col_w = 18
    label_w = 28

    line_items = [
        ("Beginning NAV",        lambda p: p.beginning_nav),
        ("  + Subscriptions",    lambda p: p.subscriptions),
        ("  - Redemptions",      lambda p: -p.redemptions),
        ("  = Net Cap Activity", lambda p: p.net_capital_activity),
        ("  + Realized P&L",     lambda p: p.realized_pnl),
        ("  + Unrealized P&L",   lambda p: p.unrealized_pnl_change),
        ("  - Mgmt Fees",        lambda p: -p.management_fees),
        ("  - Perf Fees",        lambda p: -p.performance_fees),
        ("Ending NAV",           lambda p: p.ending_nav),
        ("Period Return %",      lambda p: p.period_return_pct),
    ]

    separator_rows = {"Beginning NAV", "  = Net Cap Activity", "Ending NAV"}

    # Header
    header = f"{'':>{label_w}}" + "".join(f"{p.label:>{col_w}}" for p in periods)
    print(header)
    print("-" * (label_w + col_w * len(periods)))

    for name, fn in line_items:
        if name in separator_rows:
            print("-" * (label_w + col_w * len(periods)))
        row = f"{name:<{label_w}}"
        for p in periods:
            val = fn(p)
            if name == "Period Return %":
                row += f"{val:>{col_w - 1}.2f}%"
            else:
                row += f"{val:>{col_w},.2f}"
        print(row)

    print("-" * (label_w + col_w * len(periods)))


def write_csv(periods: List[Period], path: str) -> None:
    fields = [
        "Period", "Beginning NAV", "Subscriptions", "Redemptions",
        "Net Capital Activity", "Realized P&L", "Unrealized P&L Change",
        "Management Fees", "Performance Fees", "Ending NAV", "Period Return %",
    ]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for p in periods:
            writer.writerow({
                "Period": p.label,
                "Beginning NAV": round(p.beginning_nav, 2),
                "Subscriptions": round(p.subscriptions, 2),
                "Redemptions": round(p.redemptions, 2),
                "Net Capital Activity": round(p.net_capital_activity, 2),
                "Realized P&L": round(p.realized_pnl, 2),
                "Unrealized P&L Change": round(p.unrealized_pnl_change, 2),
                "Management Fees": round(p.management_fees, 2),
                "Performance Fees": round(p.performance_fees, 2),
                "Ending NAV": round(p.ending_nav, 2),
                "Period Return %": round(p.period_return_pct, 4),
            })
    print(f"CSV written to {path}")


# ---------------------------------------------------------------------------
# Sample data — edit or replace with your own periods
# ---------------------------------------------------------------------------
SAMPLE_PERIODS = [
    Period(
        label="Q1 2025",
        beginning_nav=10_000_000,
        subscriptions=500_000,
        redemptions=0,
        realized_pnl=120_000,
        unrealized_pnl_change=280_000,
        management_fees=25_000,
        performance_fees=0,
    ),
    Period(
        label="Q2 2025",
        beginning_nav=0,          # auto-filled by build_rollforward
        subscriptions=250_000,
        redemptions=100_000,
        realized_pnl=-50_000,
        unrealized_pnl_change=400_000,
        management_fees=27_000,
        performance_fees=35_000,
    ),
    Period(
        label="Q3 2025",
        beginning_nav=0,
        subscriptions=0,
        redemptions=200_000,
        realized_pnl=310_000,
        unrealized_pnl_change=90_000,
        management_fees=28_500,
        performance_fees=60_000,
    ),
    Period(
        label="Q4 2025",
        beginning_nav=0,
        subscriptions=1_000_000,
        redemptions=0,
        realized_pnl=180_000,
        unrealized_pnl_change=-120_000,
        management_fees=30_000,
        performance_fees=0,
    ),
]


def main():
    periods = build_rollforward(SAMPLE_PERIODS)
    print_rollforward(periods)

    if len(sys.argv) > 1:
        write_csv(periods, sys.argv[1])


if __name__ == "__main__":
    main()
