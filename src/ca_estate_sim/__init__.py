"""Canadian Ontario Estate Probate & CRA Deemed-Disposition Terminal Tax Simulator."""

from .engine import (
    EstateAssets,
    EstateComparisonReport,
    EstateOutcome,
    ontario_probate_fee,
    simulate_canadian_estate,
)
from .report import render_estate_report_html

__all__ = [
    "EstateAssets",
    "EstateOutcome",
    "EstateComparisonReport",
    "ontario_probate_fee",
    "simulate_canadian_estate",
    "render_estate_report_html",
]
