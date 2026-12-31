"""Text or a list for a yes/no input ("no", ["no"]) is truthy in Python, so the JSON interface must refuse it."""
import inspect
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

from taxkit import api
from taxkit.business import Asset, CompanyProfile
from taxkit.form1040 import Return1040

api._load_optional_modules()
SRC = Path(__file__).resolve().parents[1] / "src"
REFUSED = "must be true or false"
ASSET = {"description": "press", "cost": 100_000, "recovery_class": 7}


def yes_no(fn):
    return [p.name for p in inspect.signature(fn).parameters.values()
            if "bool" in str(p.annotation) or isinstance(p.default, bool)]


def refused(out, field):
    return field in out.get("error", "") and REFUSED in out["error"]


TOP = [(c, f, {f: "no"}) for c in sorted(api.COMMANDS) for f in yes_no(api.COMMANDS[c])]
NESTED = (
    [("business_scan", f, {"profile": {f: "no"}}) for f in yes_no(CompanyProfile)]
    + [("business_scan", f, {"profile": {"assets": [ASSET, {**ASSET, f: "no"}]}}) for f in yes_no(Asset)]
    + [("year_end_projection", f, {"return_inputs": {"wages": 90_000, f: "no"}}) for f in yes_no(Return1040)]
    + [("compare_entities", f, {"profit_before_owner_pay": 200_000, "extra_1040": {f: "no"}})
       for f in yes_no(Return1040)]
    + [("form_1040", "mortgage_grandfathered", {"itemized": {"mortgage_grandfathered": "no"}}),
       ("reasonable_comp_sweep", "sstb", {"profit_before_owner_pay": 200_000, "sstb": "no"}),   # passed on by **kw
       ("safe_harbor", "full_12_months", {"current_tax": 20_000, "withholding": 0, "status": "S",
                                          "prior_year": {"tax": 0, "full_12_months": "no"}})]
)


@pytest.mark.parametrize("command,field,args", TOP + NESTED)
def test_every_yes_no_input_refuses_text(command, field, args):
    assert refused(api.run(command, args), field)


@pytest.mark.parametrize("command,field,args", TOP)
def test_other_values_are_not_refused(command, field, args):
    for value in (True, False, None, 0, 1):
        assert REFUSED not in api.run(command, {field: value}).get("error", "")


def test_sweep_covers_the_known_shapes():
    assert {("home_sale_exclusion", "partial_reason"), ("form_1040", "qbi_sstb"), ("sep_deduction", "use_shortcut"),
            ("basis_rollforward", "whole_dollars")} <= {t[:2] for t in TOP}


def test_no_yes_no_name_is_also_another_kind_of_input():
    """Inputs are matched by name at any depth, so a yes/no name must never be a legal text input elsewhere."""
    for fn in [*api.COMMANDS.values(), CompanyProfile, Asset]:
        assert not (set(inspect.signature(fn).parameters) - set(yes_no(fn))) & api.YES_NO


def test_yes_no_keys_read_from_plain_dicts_are_listed():
    keys = {k for f in SRC.rglob("*.py") for k in re.findall(r'\.get\("(\w+)", (?:True|False)\)', f.read_text())}
    assert "full_12_months" in keys and keys <= api.YES_NO


@pytest.mark.parametrize("text", ["no", "false", "true", "yes", "n", ""])
def test_text_is_never_guessed(text):
    out = api.run("home_sale_exclusion", {"status": "S", "months_used": 18, "partial_reason": text})
    assert refused(out, "partial_reason") and "result" not in out


@pytest.mark.parametrize("value", [["no"], [False], [], {"value": False}, {}])
def test_lists_and_objects_are_refused(value):
    assert refused(api.run("home_sale_exclusion", {"status": "S", "months_used": 18, "partial_reason": value}),
                   "partial_reason")
    assert refused(api.run("business_scan", {"profile": {"sstb": value}}), "sstb")


def test_error_names_the_nested_path():
    out = api.run("business_scan", {"profile": {"assets": [{**ASSET, "acquired_after_jan19_2025": "no"}]}})
    assert "args.profile.assets[0].acquired_after_jan19_2025" in out["error"]


@pytest.mark.parametrize("value,expected", [(True, 187_500), (False, 0), (None, 0), (1, 187_500), (0, 0)])
def test_home_sale_answers_unchanged(value, expected):
    out = api.run("home_sale_exclusion", {"status": "S", "months_used": 18, "partial_reason": value})
    assert out["result"] == expected


def test_nested_answers_unchanged():
    args = {"year": 2025, "status": "S", "wages": 300_000, "other_qbi": 100_000, "qbi_w2_wages": 80_000}
    assert [api.run("form_1040", {**args, "qbi_sstb": v})["result"]["qbi_deduction"] for v in (True, False)] == [0, 20_000]
    profile = {"net_income_before_owner_pay": 300_000, "state_income_tax_rate": 0.05}
    ptet = [next(o["applies"] for o in api.run("business_scan", {"profile": {**profile, "state_has_ptet": v}})["result"]
                 if "ptet" in o["id"]) for v in (True, False)]
    assert ptet == [True, False]


@pytest.mark.parametrize("command,args", [
    ("home_sale_exclusion", {"status": "S", "months_used": 18, "partial_reason": "no"}),
    ("business_scan", {"profile": {"sstb": "no"}}),
])
def test_command_line_refuses_text(command, args):
    r = subprocess.run([sys.executable, "-m", "taxkit.api", command, json.dumps(args)], capture_output=True, text=True,
                       env={"PYTHONPATH": str(SRC)})
    assert r.returncode == 1 and REFUSED in json.loads(r.stdout)["error"]
