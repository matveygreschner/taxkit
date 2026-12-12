"""Pins parameter values checked against primary sources (2026-12-10).

Sources: IRS Notice 2024-80 (2025 retirement), Notice 2025-5 (2025 mileage),
Rev. Proc. 2024-40 and 2025-32 (estate/gift), P.L. 119-21 text (OBBBA),
IRC 24, 1411, 3101(b)(2). If a value here must change, re-check the source first.
"""
import pytest

from taxkit.business.bparams import bparam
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


# Second pass (2026-12-10): per-year amounts in taxkit.params and taxkit.business.bparams
PARAM_CASES = [
    # Rev. Proc. 2024-40 sec. 2.05 (2025) and Rev. Proc. 2025-32 sec. 4.05(2) (2026): refundable CTC, IRC 24(d)(1)(A)
    ("ctc_refundable", 2025, None, 1_700), ("ctc_refundable", 2026, None, 1_700),
    # IRC 24(h)(4)(A): other dependents, $500 (not indexed)
    ("odc_per_dependent", 2025, None, 500), ("odc_per_dependent", 2026, None, 500),
    # IRC 7702B(d)(4) per diem: Rev. Proc. 2024-40 sec. 2.62 (2025), Rev. Proc. 2025-32 sec. 4.62 (2026)
    ("ltc_per_diem", 2025, None, 420), ("ltc_per_diem", 2026, None, 430),
]


@pytest.mark.parametrize("key,year,status,expected", PARAM_CASES)
def test_param_second_pass_matches_primary_source(key, year, status, expected):
    assert param(key, year, status) == pytest.approx(expected)


BPARAM_CASES = [
    # IRC 448(c): Rev. Proc. 2024-40 sec. 2.31 ($31,000,000, 2025); Rev. Proc. 2025-32 sec. 4.30 ($32,000,000, 2026)
    ("gross_receipts_test", 2025, 31_000_000), ("gross_receipts_test", 2026, 32_000_000),
    # IRC 163(j)(1)(B): 30 percent of adjusted taxable income
    ("interest_limit_pct", 2026, 0.30),
    # IRC 41(c)(4)(A)/(B): 14 percent, 6 percent when no QREs in the 3 prior years
    ("rd_asc_rate", 2026, 0.14), ("rd_asc_startup_rate", 2026, 0.06),
    # IRC 41(h)(3)(A)(i)(I): receipts under $5,000,000; 41(h)(4)(B)(i): $250,000 + $250,000 after 2022
    ("rd_qsb_receipts", 2026, 5_000_000), ("rd_payroll_offset_max", 2026, 500_000),
    # P.L. 119-21 sec. 70431, IRC 1202(b)(4) and (d)(1): $15,000,000 / $10,000,000 caps, $75,000,000 / $50,000,000 assets
    ("qsbs_cap", 2026, 15_000_000), ("qsbs_cap_old", 2026, 10_000_000),
    ("qsbs_assets", 2026, 75_000_000), ("qsbs_assets_old", 2026, 50_000_000),
    # IRC 59(k)(1)(B)(i): average annual AFSI over $1,000,000,000
    ("camt_threshold", 2026, 1_000_000_000),
    # P.L. 119-21 sec. 70401, IRC 45F as amended (2026); 2025 values from 45F as in the 2024 U.S. Code
    ("childcare_credit_rate", 2025, 0.25), ("childcare_credit_rate", 2026, 0.40),
    ("childcare_credit_rate_small", 2026, 0.50),
    ("childcare_credit_max", 2025, 150_000), ("childcare_credit_max", 2026, 500_000),
    ("childcare_credit_max_small", 2026, 600_000),
    # IRC 45E(b)(1), (e)(4), (f)(2)(A); IRC 45T; Notice 2025-67 ($105,000 to $110,000 FICA wage limit)
    ("startup_plan_credit_max", 2026, 5_000), ("nhce_credit_per", 2026, 250),
    ("plan_credit_rate_small", 2026, 1.00), ("employer_contrib_credit_per_ee", 2026, 1_000),
    ("auto_enroll_credit", 2026, 500),
    ("contrib_credit_wage_cap", 2025, 105_000), ("contrib_credit_wage_cap", 2026, 110_000),
    # Reg. 1.263(a)-1(f)(1)(i): $5,000 with an AFS; Notice 2015-82 sec. 3: $2,500 without
    ("de_minimis_afs", 2026, 5_000), ("de_minimis_no_afs", 2026, 2_500),
    # IRC 168(k)(6)(A)(iv)-(v) as in the 2024 U.S. Code, for property acquired before 1/20/2025; Form 4562 instr. (2025)
    ("bonus_pre_jan20_2025", 2025, 0.40), ("bonus_pre_jan20_2025", 2026, 0.20),
    # IRC 179(b)(5)(A): Rev. Proc. 2024-40 sec. 2.25 ($31,300; Rev. Proc. 2025-32 sec. 3.02 removes 2.25 to restate
    # only the 179(b)(1)/(2) amounts and gives no new 2025 SUV figure) and Rev. Proc. 2025-32 sec. 4.24 ($32,000)
    ("sec179_suv_cap", 2025, 31_300), ("sec179_suv_cap", 2026, 32_000),
    # Reg. 1.263(a)-3(h)(3)(i): average gross receipts of $10,000,000 or less
    ("small_bldg_receipts", 2026, 10_000_000),
    # P.L. 119-21 sec. 70421: 10 percent (30 percent rural QOF) for investments after 12/31/2026
    ("oz_basis_step_up", 2026, 0.10), ("oz_rural_step_up", 2026, 0.30),
    # IRC 6721 amounts: Rev. Proc. 2024-40 sec. 2.58 (returns due 2026), Rev. Proc. 2025-32 sec. 4.57 (due 2027)
    ("info_return_penalty", 2025, 340), ("info_return_penalty", 2026, 340),
    # P.L. 119-21 sec. 70433 (payments after 12/31/2025: $600 becomes $2,000)
    ("nec_1099_threshold", 2025, 600), ("nec_1099_threshold", 2026, 2_000),
]


@pytest.mark.parametrize("key,year,expected", BPARAM_CASES)
def test_bparam_matches_primary_source(key, year, expected):
    assert bparam(key, year) == pytest.approx(expected)
