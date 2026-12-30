"""Ontario Estate Administration Tax (Probate) & CRA Terminal Return Deemed-Disposition Engine."""

from __future__ import annotations

from dataclasses import dataclass

FED_BRACKETS = [(57_375.0, 0.15), (114_750.0, 0.205), (177_882.0, 0.26), (253_414.0, 0.29), (float("inf"), 0.33)]
ON_BRACKETS = [(52_886.0, 0.0505), (105_775.0, 0.0915), (150_000.0, 0.1116), (220_000.0, 0.1216), (float("inf"), 0.1316)]


@dataclass(frozen=True)
class EstateAssets:
    """Household estate assets at death (CAD)."""

    primary_residence_fmv: float = 1_100_000.0
    rrsp_rrif_balance: float = 650_000.0
    tfsa_balance: float = 160_000.0
    non_reg_fmv: float = 500_000.0
    non_reg_acb: float = 220_000.0
    other_terminal_year_income: float = 45_000.0


@dataclass(frozen=True)
class EstateOutcome:
    """Terminal tax, probate fee, and net inheritance breakdown."""

    label: str
    gross_estate: float
    probate_fee: float
    terminal_income_tax: float
    total_shrinkage: float
    net_to_heirs: float
    effective_erosion_pct: float


@dataclass(frozen=True)
class EstateComparisonReport:
    """Comparison of Unplanned Estate vs. Beneficiary-Designated vs. Spousal Rollover."""

    assets: EstateAssets
    unplanned_no_beneficiary: EstateOutcome
    named_beneficiaries_no_spouse: EstateOutcome
    spousal_rollover_joint: EstateOutcome
    probate_saved_by_designations: float
    tax_deferred_by_spousal_rollover: float


def ontario_probate_fee(probated_estate_value: float) -> float:
    """Ontario Estate Administration Tax: $0 on first $50,000, 1.5% ($15 per $1,000) above $50,000."""
    if probated_estate_value < 0:
        raise ValueError("Probated estate value must be non-negative.")
    return round(max(0.0, probated_estate_value - 50_000.0) * 0.015, 2)


def _ontario_terminal_tax(taxable_income: float) -> float:
    def _p(inc: float, br: list[tuple[float, float]]) -> float:
        tot, prev = 0.0, 0.0
        for cap, r in br:
            if inc <= prev:
                break
            tot += (min(inc, cap) - prev) * r
            prev = cap
        return tot

    fed = max(0.0, _p(taxable_income, FED_BRACKETS) - 16_129.0 * 0.15)
    on_b = max(0.0, _p(taxable_income, ON_BRACKETS) - 12_747.0 * 0.0505)
    surtax = max(0.0, on_b - 5_710.0) * 0.20 + max(0.0, on_b - 7_307.0) * 0.36
    return fed + on_b + surtax


def simulate_canadian_estate(a: EstateAssets) -> EstateComparisonReport:
    """Compare estate erosion across Unplanned, Named Beneficiaries, and Spousal Rollover/JTWROS."""
    if a.primary_residence_fmv < 0 or a.rrsp_rrif_balance < 0 or a.non_reg_fmv < 0:
        raise ValueError("Asset balances must be non-negative.")

    gross = a.primary_residence_fmv + a.rrsp_rrif_balance + a.tfsa_balance + a.non_reg_fmv
    non_reg_gain = max(0.0, a.non_reg_fmv - a.non_reg_acb)
    taxable_cg = non_reg_gain * 0.50

    # 1. Unplanned (no named beneficiaries on RRSP/TFSA -> everything flows through probate!)
    prob_unplanned = ontario_probate_fee(gross)
    tax_full = _ontario_terminal_tax(a.other_terminal_year_income + a.rrsp_rrif_balance + taxable_cg) - _ontario_terminal_tax(a.other_terminal_year_income)
    out_unplanned = EstateOutcome(
        label="Unplanned Estate (No Beneficiaries)",
        gross_estate=round(gross, 2),
        probate_fee=round(prob_unplanned, 2),
        terminal_income_tax=round(tax_full, 2),
        total_shrinkage=round(prob_unplanned + tax_full, 2),
        net_to_heirs=round(gross - prob_unplanned - tax_full, 2),
        effective_erosion_pct=round((prob_unplanned + tax_full) / max(gross, 1.0), 4),
    )

    # 2. Named Beneficiaries on RRSP/TFSA (bypasses Ontario probate, but RRSP/non-reg still taxed on last-survivor terminal return)
    prob_named = ontario_probate_fee(a.primary_residence_fmv + a.non_reg_fmv)
    out_named = EstateOutcome(
        label="Named Beneficiaries (RRSP/TFSA Bypass Probate)",
        gross_estate=round(gross, 2),
        probate_fee=round(prob_named, 2),
        terminal_income_tax=round(tax_full, 2),
        total_shrinkage=round(prob_named + tax_full, 2),
        net_to_heirs=round(gross - prob_named - tax_full, 2),
        effective_erosion_pct=round((prob_named + tax_full) / max(gross, 1.0), 4),
    )

    # 3. Spousal Rollover + Joint Tenancy (JTWROS) -> $0 immediate terminal tax & $0 probate on first death!
    out_spouse = EstateOutcome(
        label="Spousal Rollover + Joint Ownership (1st Death)",
        gross_estate=round(gross, 2),
        probate_fee=0.0,
        terminal_income_tax=0.0,
        total_shrinkage=0.0,
        net_to_heirs=round(gross, 2),
        effective_erosion_pct=0.0,
    )

    return EstateComparisonReport(
        assets=a,
        unplanned_no_beneficiary=out_unplanned,
        named_beneficiaries_no_spouse=out_named,
        spousal_rollover_joint=out_spouse,
        probate_saved_by_designations=round(prob_unplanned - prob_named, 2),
        tax_deferred_by_spousal_rollover=round(tax_full, 2),
    )
