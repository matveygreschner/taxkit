"""Form 1040 inputs that can't be below zero are refused; those that can be a loss or an adjustment still work."""
import dataclasses

import pytest

from taxkit import api
from taxkit.form1040 import NEVER_NEGATIVE, Return1040, compute_return

BASE = {"year": 2026, "status": "MFJ", "wages": 90_000}


def with_input(name, value):
    if name.startswith("itemized."):
        return {**BASE, "itemized": {name.split(".")[1]: value}}
    return {**BASE, name: value}


# Written out, not taken from NEVER_NEGATIVE, so dropping a name from that list fails here.
@pytest.mark.parametrize("name", """wages ordinary_dividends qualified_dividends se_person_wages taxable_social_security
    se_health_insurance se_retirement ira_deduction student_loan_interest educator_expenses educator_expenses_spouse
    alimony_paid age65_or_blind_boxes num_seniors qualified_tips qualified_overtime car_loan_interest qbi_override
    qbi_w2_wages qbi_ubia qualifying_children other_dependents other_credits eitc withholding estimated_payments
    itemized.medical_expenses itemized.state_local_taxes itemized.mortgage_interest itemized.mortgage_avg_balance
    itemized.investment_interest itemized.charity_cash_public itemized.charity_property_public
    itemized.charity_cash_private itemized.charity_property_private itemized.casualty_loss_allowed
    itemized.gambling_losses itemized.gambling_winnings""".split())
def test_negative_is_refused(name):
    assert f"ValueError: {name} can't be negative" in api.run("form_1040", with_input(name, -1)).get("error", "")
    assert "result" in api.run("form_1040", with_input(name, 0))


def test_every_listed_name_is_a_real_input():
    fields = {f.name for f in dataclasses.fields(Return1040)} | {
        f"itemized.{a}" for a in api.describe("itemized_deductions")["args"]}
    assert set(NEVER_NEGATIVE) <= fields


@pytest.mark.parametrize("name,value,agi", [
    ("net_capital_gain", -3_000, 87_000), ("schedule_c_profit", -10_000, 80_000), ("other_income", -5_000, 85_000),
    ("taxable_interest", -50, 89_950), ("other_adjustments", -500, 90_500), ("other_qbi", -4_000, 90_000),
    ("net_ltcg_for_rates", -3_000, 90_000), ("net_investment_income", -3_000, 90_000), ("itemized.other", -100, 90_000),
    ("itemized.net_investment_income", -100, 90_000), ("itemized.magi", -100, 90_000),
])
def test_legitimate_negative_still_works(name, value, agi):
    assert api.run("form_1040", with_input(name, value))["result"]["agi"] == agi


def test_python_and_projection_callers_are_checked_too():
    with pytest.raises(ValueError, match="withholding can't be negative"):
        compute_return(Return1040(wages=90_000, withholding=-1))
    out = api.run("year_end_projection", {"return_inputs": {**BASE, "withholding": -5_000}, "as_of": "2026-10-01"})
    assert "withholding can't be negative" in out.get("error", "")
