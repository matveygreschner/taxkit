"""MACRS depreciation, Sec. 179, bonus, amortization, depletion.

Personal-property percentages are the IRS tables from Publication 946
(Table A-1 half-year; Tables A-2 to A-5 mid-quarter, all six recovery classes),
which include the IRS's own rounding so each column sums to exactly 100%.
:func:`macrs_rates` generates percentages by the same method for anything not
in the printed tables, such as ADS lives.

The Alternative Depreciation System (ADS) is available as straight line (or
150% declining balance) over the ADS life, and for real property as a longer
straight-line life (``ads_life``).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from .params import DEFAULT_YEAR, param

CLASSES = (3, 5, 7, 10, 15, 20)
CONVENTIONS = ("HY", "Q1", "Q2", "Q3", "Q4")

PUB946: Dict[Tuple[str, int], Tuple[float, ...]] = {
    ("HY", 3): (33.33, 44.45, 14.81, 7.41),
    ("HY", 5): (20.00, 32.00, 19.20, 11.52, 11.52, 5.76),
    ("HY", 7): (14.29, 24.49, 17.49, 12.49, 8.93, 8.92, 8.93, 4.46),
    ("HY", 10): (10.00, 18.00, 14.40, 11.52, 9.22, 7.37, 6.55, 6.55, 6.56, 6.55, 3.28),
    ("HY", 15): (5.00, 9.50, 8.55, 7.70, 6.93, 6.23, 5.90, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 2.95),
    ("HY", 20): (3.750, 7.219, 6.677, 6.177, 5.713, 5.285, 4.888, 4.522, 4.462, 4.461, 4.462,
                 4.461, 4.462, 4.461, 4.462, 4.461, 4.462, 4.461, 4.462, 4.461, 2.231),
    ("Q1", 3): (58.33, 27.78, 12.35, 1.54),
    ("Q2", 3): (41.67, 38.89, 14.14, 5.30),
    ("Q3", 3): (25.00, 50.00, 16.67, 8.33),
    ("Q4", 3): (8.33, 61.11, 20.37, 10.19),
    ("Q1", 5): (35.00, 26.00, 15.60, 11.01, 11.01, 1.38),
    ("Q2", 5): (25.00, 30.00, 18.00, 11.37, 11.37, 4.26),
    ("Q3", 5): (15.00, 34.00, 20.40, 12.24, 11.30, 7.06),
    ("Q4", 5): (5.00, 38.00, 22.80, 13.68, 10.94, 9.58),
    ("Q1", 7): (25.00, 21.43, 15.31, 10.93, 8.75, 8.74, 8.75, 1.09),
    ("Q2", 7): (17.85, 23.47, 16.76, 11.97, 8.87, 8.87, 8.87, 3.34),
    ("Q3", 7): (10.71, 25.51, 18.22, 13.02, 9.30, 8.85, 8.86, 5.53),
    ("Q4", 7): (3.57, 27.55, 19.68, 14.06, 10.04, 8.73, 8.73, 7.64),
    ("Q1", 10): (17.50, 16.50, 13.20, 10.56, 8.45, 6.76, 6.55, 6.55, 6.56, 6.55, 0.82),
    ("Q2", 10): (12.50, 17.50, 14.00, 11.20, 8.96, 7.17, 6.55, 6.55, 6.56, 6.55, 2.46),
    ("Q3", 10): (7.50, 18.50, 14.80, 11.84, 9.47, 7.58, 6.55, 6.55, 6.56, 6.55, 4.10),
    ("Q4", 10): (2.50, 19.50, 15.60, 12.48, 9.98, 7.99, 6.55, 6.55, 6.56, 6.55, 5.74),
    ("Q1", 15): (8.75, 9.13, 8.21, 7.39, 6.65, 5.99, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 0.74),
    ("Q2", 15): (6.25, 9.38, 8.44, 7.59, 6.83, 6.15, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 2.21),
    ("Q3", 15): (3.75, 9.63, 8.66, 7.80, 7.02, 6.31, 5.90, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 3.69),
    ("Q4", 15): (1.25, 9.88, 8.89, 8.00, 7.20, 6.48, 5.90, 5.90, 5.90, 5.91, 5.90, 5.91, 5.90, 5.91, 5.90, 5.17),
    ("Q1", 20): (6.563, 7.000, 6.482, 5.996, 5.546, 5.130, 4.746, 4.459, 4.459, 4.459, 4.459,
                 4.460, 4.459, 4.460, 4.459, 4.460, 4.459, 4.460, 4.459, 4.460, 0.565),
    ("Q2", 20): (4.688, 7.148, 6.612, 6.116, 5.658, 5.233, 4.841, 4.478, 4.463, 4.463, 4.463,
                 4.463, 4.463, 4.463, 4.462, 4.463, 4.462, 4.463, 4.462, 4.463, 1.673),
    ("Q3", 20): (2.813, 7.289, 6.742, 6.237, 5.769, 5.336, 4.936, 4.566, 4.460, 4.460, 4.460,
                 4.460, 4.461, 4.460, 4.461, 4.460, 4.461, 4.460, 4.461, 4.460, 2.788),
    ("Q4", 20): (0.938, 7.430, 6.872, 6.357, 5.880, 5.439, 5.031, 4.654, 4.458, 4.458, 4.458,
                 4.458, 4.458, 4.458, 4.458, 4.458, 4.458, 4.459, 4.458, 4.459, 3.901),
}

_FIRST_YEAR_FRACTION = {"HY": 0.5, "Q1": 10.5 / 12, "Q2": 7.5 / 12, "Q3": 4.5 / 12, "Q4": 1.5 / 12}


def _need(ok: bool, msg: str) -> None:
    if not ok:
        raise ValueError(msg)


def macrs_rates(recovery_class: int, convention: str = "HY", decimals: int = 2,
                factor: float | None = None) -> Tuple[float, ...]:
    """Generate depreciation percentages: 200% DB (150% DB for 15/20-year) switching to
    straight line, with the given first-year convention. ``factor`` overrides the
    declining-balance factor (1.0 = straight line, 1.5 = 150% DB)."""
    _need(convention in _FIRST_YEAR_FRACTION, f"convention must be one of {CONVENTIONS}")
    if factor is None:
        factor = 1.5 if recovery_class >= 15 else 2.0
    life = float(recovery_class)
    f1 = _FIRST_YEAR_FRACTION[convention]
    remaining = 100.0
    elapsed = 0.0
    out = []
    year = 0
    while remaining > 1e-9:
        frac = f1 if year == 0 else 1.0
        left = life - elapsed
        if left <= 0:
            break
        db = remaining * factor / life * frac
        sl = remaining / left * frac if left >= frac else remaining
        dep = remaining if left <= frac else max(db, sl)
        dep = min(dep, remaining)
        out.append(dep)
        remaining -= dep
        elapsed += frac
        year += 1
    rounded = [round(x, decimals) for x in out]
    rounded[-1] = round(100.0 - sum(rounded[:-1]), decimals)
    return tuple(rounded)


def macrs_table(recovery_class: int, convention: str = "HY") -> Tuple[float, ...]:
    """Percentages (e.g. 20.0 means 20%) for each recovery year."""
    key = (convention, recovery_class)
    if key in PUB946:
        return PUB946[key]
    return macrs_rates(recovery_class, convention, 3 if recovery_class == 20 else 2)


def ads_table(ads_life: float, convention: str = "HY", method: str = "SL") -> Tuple[float, ...]:
    """ADS percentages by recovery year: straight line ('SL') or 150% declining balance
    switching to straight line ('150DB') over the ADS life, with the half-year or
    mid-quarter first-year convention."""
    m = str(method).upper().replace(" ", "").replace("%", "").replace("_", "").replace("-", "")
    _need(m in ("SL", "STRAIGHTLINE", "150DB"), "ADS method must be 'SL' (straight line) or '150DB'")
    _need(bool(ads_life) and ads_life > 0, "ads_life must be positive")
    return macrs_rates(ads_life, convention, 3 if ads_life >= 20 else 2, factor=1.5 if m == "150DB" else 1.0)


def needs_mid_quarter(q4_cost: float, total_cost: float) -> bool:
    """Mid-quarter applies if > 40% of the year's personal property (excluding
    real property and Sec. 179 amounts) is placed in service in Q4."""
    return total_cost > 0 and q4_cost / total_cost > 0.40


def sec179_allowed(cost_placed_in_service: float, total_179_property_year: float, elected: float,
                   business_taxable_income: float | None = None, year: int = DEFAULT_YEAR) -> Tuple[float, float]:
    """Sec. 179: limit reduced $-for-$ above the phase-out threshold and limited to
    business taxable income (excess carries forward). Returns (deduction, carryforward)."""
    _need(cost_placed_in_service >= 0 and elected >= 0, "cost and elected amount cannot be negative")
    limit = max(0.0, param("sec179_limit", year) - max(0.0, total_179_property_year - param("sec179_phaseout", year)))
    amt = min(elected, cost_placed_in_service, limit)
    if business_taxable_income is None:
        return round(amt, 2), 0.0
    allowed = min(amt, max(0.0, business_taxable_income))
    return round(allowed, 2), round(amt - allowed, 2)


@dataclass
class ScheduleRow:
    year: int
    rate_pct: float
    depreciation: float
    accumulated: float
    ending_basis: float


@dataclass
class AssetDepreciation:
    cost: float
    sec179: float
    bonus: float
    macrs_basis: float
    first_year_total: float
    schedule: List[ScheduleRow]


def personal_property_schedule(cost: float, recovery_class: int, convention: str = "HY",
                               sec179: float = 0.0, bonus_pct: float = 0.0,
                               business_use_pct: float = 1.0, disposed_in_year: int | None = None,
                               disposal_quarter: int | None = None, ads_method: str | None = None,
                               ads_life: float | None = None) -> AssetDepreciation:
    """Full schedule: cost x business-use -> Sec. 179 -> bonus on remainder -> MACRS on the rest.
    If disposed, the disposal year gets half (HY) or the mid-quarter fraction.
    ``ads_method``: None (regular MACRS), 'SL' (ADS straight line) or '150DB' (ADS 150% declining
    balance); ``ads_life`` is the ADS recovery period (defaults to ``recovery_class``).
    ``bonus_pct`` and ``business_use_pct`` are fractions (0-1) and ``sec179`` cannot exceed the
    business-use basis; anything else raises ``ValueError``."""
    _need(0 <= bonus_pct <= 1 and 0 <= business_use_pct <= 1, "bonus_pct and business_use_pct must be between 0 and 1")
    # Half a cent of slack: cost x business-use can land a hair under the amount actually elected.
    _need(0 <= sec179 <= cost * business_use_pct + 0.005, "sec179 must be between 0 and the business-use basis")
    basis = cost * business_use_pct
    after179 = max(0.0, basis - sec179)
    bonus = after179 * bonus_pct
    macrs_basis = after179 - bonus
    if ads_method:
        rates = ads_table(ads_life or recovery_class, convention, ads_method)
    else:
        rates = macrs_table(recovery_class, convention)
    rows, acc = [], sec179 + bonus
    for i, pct in enumerate(rates, start=1):
        dep = macrs_basis * pct / 100.0
        if disposed_in_year is not None and i > disposed_in_year:
            break
        if disposed_in_year is not None and i == disposed_in_year and i < len(rates):
            if convention == "HY":
                dep *= 0.5
            else:
                q = disposal_quarter or 4
                dep *= (q * 3 - 1.5) / 12
        acc += dep
        rows.append(ScheduleRow(i, pct, round(dep, 2), round(acc, 2), round(basis - acc, 2)))
    first = sec179 + bonus + (rows[0].depreciation if rows else 0.0)
    return AssetDepreciation(cost, sec179, round(bonus, 2), round(macrs_basis, 2), round(first, 2), rows)


def real_property_depreciation(cost_of_building: float, month_placed: int, residential: bool = True,
                               years: int = 3, month_disposed: int | None = None,
                               disposal_year: int | None = None, ads_life: float | None = None) -> List[ScheduleRow]:
    """Straight-line, mid-month convention: 27.5 years (330 months) residential,
    39 years (468 months) nonresidential. Land is never depreciated.
    ``ads_life``: ADS recovery period in years (30 for residential rental placed in service after
    2017, 40 for nonresidential or older residential, 20 for qualified improvement property);
    it replaces the 27.5 / 39 years with the same mid-month straight line."""
    _need(1 <= month_placed <= 12, "month_placed must be 1-12")
    if month_disposed is not None:
        _need(1 <= month_disposed <= 12, "month_disposed must be 1-12")
        if disposal_year == 1:
            _need(month_disposed >= month_placed, "month_disposed cannot be before month_placed")
    _need(not ads_life or ads_life > 0, "ads_life must be positive")
    months = ads_life * 12 if ads_life else (330 if residential else 468)
    monthly = cost_of_building / months
    rows, acc = [], 0.0
    for y in range(1, years + 1):
        if y == 1:
            m = 12 - month_placed + 0.5
        else:
            m = 12.0
        if disposal_year is not None and y == disposal_year and month_disposed:
            m = month_disposed - 0.5 if y > 1 else month_disposed - month_placed
        dep = min(monthly * m, cost_of_building - acc)
        acc += dep
        rows.append(ScheduleRow(y, round(dep / cost_of_building * 100, 3), round(dep, 2), round(acc, 2),
                                round(cost_of_building - acc, 2)))
        if disposal_year is not None and y == disposal_year:
            break
    return rows


def startup_costs(total: float, months_in_first_year: int, year: int = DEFAULT_YEAR) -> Tuple[float, float]:
    """Deduct up to $5,000 (reduced $-for-$ over $50,000), amortize the rest over
    180 months. Returns (first-year deduction, annual amortization thereafter)."""
    _need(0 <= months_in_first_year <= 12, "months_in_first_year must be 0-12")
    _need(total >= 0, "total cannot be negative")
    immediate = max(0.0, min(total, param("startup_deduction", year) -
                             max(0.0, total - param("startup_phaseout", year))))
    rest = total - immediate
    monthly = rest / 180
    return round(immediate + monthly * months_in_first_year, 2), round(monthly * 12, 2)


def sec197_amortization(cost: float, months_in_first_year: int) -> Tuple[float, float]:
    """Sec. 197 intangibles (goodwill, covenants, etc.): 15 years straight-line."""
    _need(0 <= months_in_first_year <= 12, "months_in_first_year must be 0-12")
    _need(cost >= 0, "cost cannot be negative")
    monthly = cost / 180
    return round(monthly * months_in_first_year, 2), round(monthly * 12, 2)


def cost_depletion(adjusted_basis: float, units_sold: float, estimated_remaining_units: float) -> float:
    """Basis / remaining recoverable units x units sold."""
    return round(adjusted_basis / estimated_remaining_units * units_sold, 2) if estimated_remaining_units else 0.0


def percentage_depletion(gross_income: float, rate: float, taxable_income_before_depletion: float) -> float:
    """Statutory % of gross income, limited to 50% of taxable income before depletion."""
    return round(min(gross_income * rate, 0.5 * max(0.0, taxable_income_before_depletion)), 2)
