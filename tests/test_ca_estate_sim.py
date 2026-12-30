"""Unit tests for Canadian Estate Probate & Terminal Tax Simulator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ca_estate_sim import EstateAssets, ontario_probate_fee, render_estate_report_html, simulate_canadian_estate


class TestCAEstateSim(unittest.TestCase):
    def test_ontario_probate_zero_up_to_50k_and_1_5pct_above(self) -> None:
        self.assertEqual(ontario_probate_fee(50_000.0), 0.0)
        self.assertAlmostEqual(ontario_probate_fee(1_050_000.0), 15_000.0, places=2)

    def test_named_beneficiaries_save_exact_probate_on_rrsp_and_tfsa(self) -> None:
        a = EstateAssets(primary_residence_fmv=800_000.0, rrsp_rrif_balance=400_000.0, tfsa_balance=100_000.0, non_reg_fmv=200_000.0)
        rep = simulate_canadian_estate(a)
        self.assertAlmostEqual(rep.probate_saved_by_designations, (400_000.0 + 100_000.0) * 0.015, places=2)

    def test_spousal_rollover_defers_100pct_of_first_death_tax(self) -> None:
        rep = simulate_canadian_estate(EstateAssets())
        self.assertEqual(rep.spousal_rollover_joint.terminal_income_tax, 0.0)
        self.assertEqual(rep.spousal_rollover_joint.probate_fee, 0.0)
        self.assertGreater(rep.tax_deferred_by_spousal_rollover, 200_000.0)

    def test_primary_residence_only_has_zero_terminal_capital_gains_tax(self) -> None:
        a = EstateAssets(primary_residence_fmv=1_500_000.0, rrsp_rrif_balance=0.0, tfsa_balance=100_000.0, non_reg_fmv=0.0, non_reg_acb=0.0)
        rep = simulate_canadian_estate(a)
        self.assertEqual(rep.unplanned_no_beneficiary.terminal_income_tax, 0.0)

    def test_tfsa_generates_zero_terminal_income_tax(self) -> None:
        a1 = EstateAssets(rrsp_rrif_balance=0.0, tfsa_balance=0.0, non_reg_fmv=0.0, non_reg_acb=0.0)
        a2 = EstateAssets(rrsp_rrif_balance=0.0, tfsa_balance=300_000.0, non_reg_fmv=0.0, non_reg_acb=0.0)
        self.assertEqual(
            simulate_canadian_estate(a1).named_beneficiaries_no_spouse.terminal_income_tax,
            simulate_canadian_estate(a2).named_beneficiaries_no_spouse.terminal_income_tax,
        )

    def test_negative_probate_value_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ontario_probate_fee(-100.0)

    def test_negative_asset_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            simulate_canadian_estate(EstateAssets(rrsp_rrif_balance=-10.0))

    def test_warm_svg_report_renders(self) -> None:
        rep = simulate_canadian_estate(EstateAssets())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "estate.html"
            html = render_estate_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)


if __name__ == "__main__":
    unittest.main()
