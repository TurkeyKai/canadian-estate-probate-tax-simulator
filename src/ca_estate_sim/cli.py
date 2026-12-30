"""CLI entrypoint for Canadian Estate Probate & Terminal Tax Simulator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import EstateAssets, simulate_canadian_estate
from .report import render_estate_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ca-estate-sim", description="Ontario Probate & CRA Deemed-Disposition Simulator.")
    parser.add_argument("--rrsp", type=float, default=650_000.0)
    parser.add_argument("--report", type=str, default=None)
    args = parser.parse_args(argv)

    rep = simulate_canadian_estate(EstateAssets(rrsp_rrif_balance=args.rrsp))
    u = rep.unplanned_no_beneficiary
    print(
        f"Ontario Estate: Gross=C${u.gross_estate:,.0f}, TerminalTax=C${u.terminal_income_tax:,.0f}, "
        f"ProbateSaved=C${rep.probate_saved_by_designations:,.0f}"
    )
    if args.report:
        render_estate_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
