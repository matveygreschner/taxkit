"""Pins parameter values checked against primary sources (2026-12-10).

Sources: IRS Notice 2024-80 (2025 retirement), Notice 2025-5 (2025 mileage),
Rev. Proc. 2024-40 and 2025-32 (estate/gift), P.L. 119-21 text (OBBBA),
IRC 24, 1411, 3101(b)(2). If a value here must change, re-check the source first.
"""
import pytest

from taxkit.params import param

CASES = [
    # Notice 2024-80, 2025
    ("k401_limit", 2025, None, 23_500), ("k401_catchup", 2025, None, 7_500),
    ("k401_catchup_60_63", 2025, None, 11_250), ("dc_limit", 2025, None, 70_000),
    ("ira_limit", 2025, None, 7_000), ("ira_catchup", 2025, None, 1_000),
    ("ira_phase_start_covered", 2025, "S", 79_000), ("ira_phase_start_covered", 2025, "MFJ", 126_000),
    ("ira_phase_start_covered", 2025, "QSS", 126_000), ("ira_phase_start_covered", 2025, "MFS", 0),
    ("ira_phase_range_covered", 2025, "S", 10_000), ("ira_phase_range_covered", 2025, "MFJ", 20_000),
    ("ira_phase_range_covered", 2025, "MFS", 10_000),
    ("ira_phase_start_spouse", 2025, None, 236_000),
    ("roth_phase_start", 2025, "S", 150_000), ("roth_phase_start", 2025, "MFJ", 236_000),
    ("roth_phase_start", 2025, "MFS", 0),
    ("roth_phase_range", 2025, "S", 15_000), ("roth_phase_range", 2025, "MFJ", 10_000),
    ("roth_phase_range", 2025, "MFS", 10_000),
    # Notice 2025-5
    ("mileage_business", 2025, None, 0.70), ("mileage_medical", 2025, None, 0.21),
    ("mileage_charity", 2025, None, 0.14),
    # P.L. 119-21: 70201 tips, 70202 overtime, 70103 senior, 70120 SALT, 70424 to 70426 charity,
    # 70114 wagering, 70104 child tax credit
    ("tips_max", 2026, None, 25_000), ("overtime_max", 2026, "S", 12_500), ("overtime_max", 2026, "MFJ", 25_000),
    ("tips_ot_phaseout_start", 2026, "S", 150_000), ("tips_ot_phaseout_start", 2026, "MFJ", 300_000),
    ("tips_ot_phaseout_per_1000", 2026, None, 100),
    ("senior_deduction", 2026, None, 6_000), ("senior_phaseout_start", 2026, "S", 75_000),
    ("senior_phaseout_start", 2026, "MFJ", 150_000), ("senior_phaseout_rate", 2026, None, 0.06),
    ("salt_cap", 2025, "S", 40_000), ("salt_cap", 2026, "S", 40_400),
    ("salt_phase_start", 2025, "S", 500_000), ("salt_phase_start", 2026, "S", 505_000),
    ("salt_phase_rate", 2026, None, 0.30), ("salt_floor", 2026, "S", 10_000),
    # Married filing separately: half, per IRC 164(b)(6)(B) and the 2025 Schedule A instructions
    ("salt_cap", 2026, "MFS", 20_200), ("salt_phase_start", 2026, "MFS", 252_500),
    ("salt_floor", 2026, "MFS", 5_000),
    ("nonitemizer_charity", 2026, "S", 1_000), ("nonitemizer_charity", 2026, "MFJ", 2_000),
    ("charity_floor_pct", 2026, None, 0.005), ("corp_charity_floor", 2026, None, 0.01),
    ("gambling_loss_pct", 2026, None, 0.9), ("gambling_loss_pct", 2025, None, 1.0),
    ("ctc_per_child", 2025, None, 2_200), ("ctc_per_child", 2026, None, 2_200),
    ("ctc_phaseout_start", 2026, "S", 200_000), ("ctc_phaseout_start", 2026, "MFJ", 400_000),
    # IRC 1411(b) and 3101(b)(2)
    ("niit_threshold", 2026, "S", 200_000), ("niit_threshold", 2026, "MFJ", 250_000),
    ("niit_threshold", 2026, "QSS", 250_000), ("niit_threshold", 2026, "MFS", 125_000),
    ("niit_rate", 2026, None, 0.038),
    ("addl_medicare_threshold", 2026, "S", 200_000), ("addl_medicare_threshold", 2026, "MFJ", 250_000),
    ("addl_medicare_threshold", 2026, "MFS", 125_000), ("addl_medicare_rate", 2026, None, 0.009),
    # Rev. Proc. 2024-40 (2025) and 2025-32 sec. 2.14 and sec. 4.42 / OBBBA 70106 (2026)
    ("estate_exclusion", 2025, None, 13_990_000), ("estate_exclusion", 2026, None, 15_000_000),
    ("gift_annual_exclusion", 2025, None, 19_000), ("gift_annual_exclusion", 2026, None, 19_000),
]


@pytest.mark.parametrize("key,year,status,expected", CASES)
def test_param_matches_primary_source(key, year, status, expected):
    assert param(key, year, status) == pytest.approx(expected)
