"""Build the workbook and recalculate it with an independent formula engine,
comparing against the Python engine (a small fuzz run; CI uses more)."""
import re
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

from taxkit.excel.builder import build_workbook
from taxkit.excel.core import FILL_INPUT

ROOT = Path(__file__).resolve().parents[1]
BANNED = ("XLOOKUP", "XMATCH", "LET(", "LAMBDA(", "FILTER(", "SORT(", "UNIQUE(", "SEQUENCE(", "_xlfn", "[@", "INDIRECT(")


@pytest.fixture(scope="module")
def workbook(tmp_path_factory):
    out = tmp_path_factory.mktemp("wb") / "TaxKit.xlsx"
    build_workbook(out, out.with_suffix(".cells.json"))
    return out


def test_formulas_are_portable(workbook):
    """Only functions that behave identically in Excel and Google Sheets."""
    wb = openpyxl.load_workbook(workbook)
    found = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    assert "{" not in c.value, f"unresolved placeholder in {ws.title}!{c.coordinate}"
                    found += [(ws.title, c.coordinate, b) for b in BANNED if b in c.value.upper()]
    assert not found


def _args(formula):
    """Each argument of each MIN, MAX and AVERAGE call in a formula."""
    for m in re.finditer(r"\b(?:MIN|MAX|AVERAGE)\(", formula):
        depth, start = 0, m.end()
        for i in range(start, len(formula)):
            ch = formula[i]
            if depth == 0 and ch in ",)":
                yield formula[start:i].strip()
                start = i + 1
                if ch == ")":
                    break
            depth += {"(": 1, ")": -1}.get(ch, 0)


def test_cleared_inputs_read_as_zero(workbook):
    """MIN, MAX and AVERAGE skip a blank cell, so a numeric input must not be a bare argument.
    scripts/verify_workbook.py --blanks is the full (slow) check."""
    wb = openpyxl.load_workbook(workbook)
    numbers = {(ws.title, c.coordinate) for ws in wb.worksheets for row in ws.iter_rows() for c in row
               if c.fill.fgColor.rgb == FILL_INPUT.fgColor.rgb and isinstance(c.value, (int, float))}
    found = []
    for ws in wb.worksheets:
        for c in (c for row in ws.iter_rows() for c in row):
            for arg in _args(c.value) if isinstance(c.value, str) and c.value.startswith("=") else ():
                sheet, _, cell = arg.rpartition("!")
                if (sheet.strip("'") or ws.title, cell.replace("$", "")) in numbers:
                    found.append((ws.title, c.coordinate, arg))
    assert numbers and not found


def test_workbook_matches_engine(workbook):
    pytest.importorskip("formulas")
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verify_workbook.py"), str(workbook), "--fuzz", "3"],
                       capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
