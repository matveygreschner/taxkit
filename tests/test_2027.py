"""2027 figures against Rev. Proc. 2026-35, Notice 2026-66, Notice 2027-2 and Publication 15, and one worked return."""
from datetime import date

import pytest

from taxkit.business.bparams import bparam
from taxkit.business.opportunities import CompanyProfile, check_compliance
from taxkit.form1040 import Return1040, compute_return
from taxkit.params import DEFAULT_YEAR, PARAMS, mileage_rate, param
from taxkit.payroll import fica
from taxkit.rates import ordinary_tax


def test_default_year_is_still_2026():
    assert DEFAULT_YEAR == 2026


@pytest.mark.parametrize("status, income, tax", [      # base amounts printed in the section 3.01 tables
    ("S", 109_125, 18_549), ("S", 661_375, 199_237.75),
    ("MFJ", 104_050, 11_974), ("MFJ", 218_250, 37_098), ("MFJ", 793_650, 213_290.50),
    ("MFS", 396_825, 106_645.25), ("HOH", 661_350, 197_360),
])
def test_rate_tables(status, income, tax):
    assert ordinary_tax(income, status, 2027) == pytest.approx(tax)


@pytest.mark.parametrize("key, status, value", [
    ("std_deduction", "S", 16_600), ("std_deduction", "MFJ", 33_200), ("std_deduction", "HOH", 24_925),
    ("std_additional", "S", 2_100), ("std_additional", "MFJ", 1_700), ("dep_std_min", None, 1_400),
    ("ctc_per_child", None, 2_300), ("ctc_refundable", None, 1_800),
    ("qbi_threshold", "S", 208_300), ("qbi_threshold", "MFJ", 416_600), ("qbi_threshold", "MFS", 208_325),
    ("sec179_limit", None, 2_640_000), ("sec179_phaseout", None, 4_230_000),
    ("ebl_threshold", "S", 264_000), ("ebl_threshold", "MFJ", 528_000),
    ("feie_limit", None, 137_300), ("gift_annual_exclusion", None, 20_000), ("estate_exclusion", None, 15_480_000),
    ("sli_phase_start", "S", 90_000), ("sli_phase_start", "MFJ", 180_000), ("transit_monthly", None, 350),
    ("k401_limit", None, 25_500), ("k401_catchup", None, 8_500), ("k401_catchup_60_63", None, 11_750),
    ("dc_limit", None, 75_000), ("ira_limit", None, 7_500), ("ira_catchup", None, 1_100),
    ("ira_phase_start_covered", "S", 83_000), ("ira_phase_start_covered", "MFJ", 133_000),
    ("roth_phase_start", "S", 158_000), ("roth_phase_start", "MFJ", 250_000),
    ("ss_wage_base", None, 192_300), ("salt_cap", "S", 40_804), ("salt_cap", "MFS", 20_402),
])
def test_published_parameters(key, status, value):
    assert param(key, 2027, status) == value


@pytest.mark.parametrize("key, value", [
    ("gross_receipts_test", 33_000_000), ("sec179_suv_cap", 33_100), ("qsbs_cap", 15_480_000),
    ("qsbs_assets", 77_390_000), ("nec_1099_threshold", 2_100), ("info_return_penalty", 360),
    ("contrib_credit_wage_cap", 110_000), ("childcare_credit_max", 515_943.67),
    ("childcare_credit_max_small", 619_132.40),
])
def test_published_business_parameters(key, value):
    assert bparam(key, 2027) == value


def test_mileage_rate_by_date():
    assert mileage_rate(date(2026, 6, 30)) == param("mileage_business", 2026) == 0.725
    assert mileage_rate(date(2026, 7, 1)) == 0.76
    assert mileage_rate(date(2026, 6, 30), "medical") == 0.205
    assert mileage_rate(date(2026, 7, 1), "medical") == 0.235
    assert mileage_rate(date(2025, 12, 31)) == param("mileage_business", 2025)
    assert mileage_rate(date(2027, 8, 1), "charity") == 0.14


@pytest.mark.parametrize("on", [date(2027, 1, 1), date(2027, 6, 30), date(2027, 7, 1), date(2027, 12, 31)])
@pytest.mark.parametrize("kind, rate", [("business", 0.765), ("medical", 0.225)])
def test_2027_mileage_rates_hold_all_year(on, kind, rate):
    # Notice 2027-2, section 3
    assert mileage_rate(on, kind) == rate


@pytest.mark.parametrize("on", [date(2027, 1, 1), date(2027, 7, 1)])
@pytest.mark.parametrize("kind", ["business", "medical"])
def test_unpublished_mileage_rate_raises(monkeypatch, on, kind):
    for half in ("", "_jul"):
        monkeypatch.setitem(PARAMS[f"mileage_{kind}{half}"], 2027, None)
    with pytest.raises(ValueError, match="has not published a 2027 figure"):
        mileage_rate(on, kind)


def test_social_security_stops_at_the_wage_base():
    assert fica(250_000, "S", 2027).employee_ss == pytest.approx(192_300 * 0.062)


def test_1099_threshold_text():
    assert "$2,100 for 2027" in check_compliance(CompanyProfile(year=2027)).summary


def test_worked_joint_return():
    """Couple, two children: wages 180,000, interest 2,000, qualified dividends 3,000, long-term gain 10,000."""
    r = compute_return(Return1040(year=2027, status="MFJ", wages=180_000, taxable_interest=2_000,
                                  ordinary_dividends=3_000, qualified_dividends=3_000, net_capital_gain=10_000,
                                  net_ltcg_for_rates=10_000, qualifying_children=2, withholding=20_000))
    assert r.agi == 195_000
    assert r.taxable_income == 161_800                      # less the 33,200 standard deduction
    # Ordinary 148,800: 11,974 + 22% x 44,750 = 21,819. The other 13,000 sits above 102,100: 15% = 1,950.
    assert r.income_tax == pytest.approx(23_769)
    assert r.total_tax == pytest.approx(19_169)             # less 2 x 2,300 child tax credit
    assert r.balance_due == pytest.approx(-831)


@pytest.mark.parametrize("year, cap", [(2025, 300), (2026, 350), (2027, 350)])  # one limit was fixed at $300
def test_educator_cap_follows_the_year(year, cap):
    r = compute_return(Return1040(year=year, status="S", wages=60_000, educator_expenses=500))
    assert r.agi == 60_000 - cap


@pytest.mark.parametrize("year, cap", [(2025, 300), (2026, 350), (2027, 350)])
@pytest.mark.parametrize("own, spouse", [(500, 500), (500, 0), (0, 500), (700, 100), (100, 700)])
def test_educator_cap_is_per_spouse_on_a_joint_return(year, cap, own, spouse):
    r = compute_return(Return1040(year=year, status="MFJ", wages=90_000, educator_expenses=own,
                                  educator_expenses_spouse=spouse))
    assert r.agi == 90_000 - min(own, cap) - min(spouse, cap)   # unused cap never moves to the other spouse
    assert not any("educator" in w for w in r.warnings)


@pytest.mark.parametrize("status", ["S", "MFS", "HOH", "QSS"])
def test_spouse_educator_expenses_ignored_unless_joint(status):
    r = compute_return(Return1040(year=2027, status=status, wages=60_000, educator_expenses=500,
                                  educator_expenses_spouse=500))
    assert r.agi == 60_000 - 350
    assert any("educator_expenses_spouse" in w for w in r.warnings)


def test_educator_excess_is_itemized_from_2026():
    itemized = {"mortgage_interest": 40_000, "mortgage_avg_balance": 400_000}
    r = compute_return(Return1040(year=2026, status="MFJ", wages=150_000, educator_expenses=1_200,
                                  educator_expenses_spouse=500, itemized=itemized))
    assert r.agi == 149_300                                 # 150,000 - 350 - 350
    assert r.itemized.other == 1_000                        # (1,200 - 350) + (500 - 350)
    assert r.deduction_amount == 41_000                     # beats the 32,200 standard deduction
    assert r.taxable_income == 108_300
    # 10% x 24,800 + 12% x 76,000 + 22% x 7,500 = 2,480 + 9,120 + 1,650
    assert r.income_tax == pytest.approx(13_250)
    assert r.total_tax == pytest.approx(13_250)             # nothing adds the excess back; AMT is not modeled
    assert "other" not in itemized                          # the caller's dict is left alone


def test_educator_excess_stays_nondeductible_in_2025():
    r = compute_return(Return1040(year=2025, status="MFJ", wages=150_000, educator_expenses=1_200,
                                  educator_expenses_spouse=500,
                                  itemized={"mortgage_interest": 40_000, "mortgage_avg_balance": 400_000}))
    assert r.agi == 149_400                                 # 150,000 - 300 - 300
    assert r.deduction_amount == 40_000


def test_educator_excess_does_not_beat_a_larger_standard_deduction():
    r = compute_return(Return1040(year=2026, status="MFJ", wages=150_000, educator_expenses=1_200,
                                  educator_expenses_spouse=500))
    assert r.itemized.total == 1_000
    assert r.deduction_amount == 32_200
    assert r.taxable_income == 117_100                      # 149,300 - 32,200


def test_educator_excess_alone_can_itemize_and_takes_the_2_37_limit():
    # AGI 677,600 is 37,000 above the 640,600 start of the 37% bracket, so all 18,500 is cut by 2/37 = 1,000.
    r = compute_return(Return1040(year=2026, status="S", wages=677_950, educator_expenses=18_850))
    assert r.agi == 677_600
    assert r.itemized.total == 18_500
    assert r.deduction_amount == pytest.approx(17_500)      # still above the 16,100 standard deduction


def test_educator_excess_adds_to_other_and_skips_the_spouse_unless_joint():
    r = compute_return(Return1040(year=2027, status="MFS", wages=90_000, educator_expenses=1_200,
                                  educator_expenses_spouse=500, itemized={"other": 2_000}))
    assert r.itemized.other == 2_850                        # 2,000 + (1,200 - 350)


def test_educator_excess_does_not_cost_the_non_itemizer_charity_deduction():
    # AGI 99,650. Itemized: 14,000 + (2,000 - 0.5% x 99,650 = 1,501.75) + 650 = 16,151.75.
    # That beats 16,100 alone, but not 16,100 + 1,000 of non-itemizer charity.
    r = compute_return(Return1040(year=2026, status="S", wages=100_000, educator_expenses=1_000,
                                  itemized={"state_local_taxes": 14_000, "charity_cash_public": 2_000}))
    assert r.itemized.total == pytest.approx(16_151.75)
    assert r.deduction_amount == 16_100
    assert r.taxable_income == 82_550                       # 99,650 - 16,100 - 1,000
    assert r.total_tax == pytest.approx(12_873)             # 1,240 + 4,560 + 22% x 32,150


@pytest.mark.parametrize("salt, deduction, taxable", [
    (15_000, 16_100, 82_900),    # itemized 15,000 + (2,000 - 500) = 16,500, under 17,100: standard + 1,000
    (15_600, 16_100, 82_900),    # itemized 17,100, a tie: standard + 1,000
    (15_700, 17_200, 82_800),    # itemized 17,200 wins, with no non-itemizer charity on top
])
def test_itemizing_must_beat_standard_plus_non_itemizer_charity(salt, deduction, taxable):
    r = compute_return(Return1040(year=2026, status="S", wages=100_000,
                                  itemized={"state_local_taxes": salt, "charity_cash_public": 2_000}))
    assert r.deduction_amount == pytest.approx(deduction)
    assert r.taxable_income == pytest.approx(taxable)


@pytest.mark.parametrize("year, taxable, tax", [
    (2026, 66_800, 7_520),       # 100,000 - 32,200 - 1,000; 10% x 24,800 + 12% x 42,000
    (2027, 65_800, 7_384),       # 100,000 - 33,200 - 1,000; 10% x 25,600 + 12% x 40,200
])
def test_surviving_spouse_gets_the_single_non_itemizer_charity_amount(year, taxable, tax):
    # IRC 170(p): 1,000, or 2,000 "in the case of a joint return". A surviving spouse files no joint return.
    assert param("nonitemizer_charity", year, "QSS") == 1_000
    r = compute_return(Return1040(year=year, status="QSS", wages=100_000, itemized={"charity_cash_public": 2_000}))
    assert r.deduction_amount == param("std_deduction", year, "MFJ")    # still the joint-size standard deduction
    assert r.taxable_income == taxable
    assert r.total_tax == pytest.approx(tax)
