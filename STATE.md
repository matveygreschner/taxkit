# TaxKit overnight pass (branch matvey/taxkit-overnight, base origin/main 83897e9)

Baseline: 176 passed. Current: 188 passed. Workbook verify: 1015 comparisons, 0 mismatches.

## Commits
- Limit the 2026 QBI minimum deduction to taxable income (engine bug).
- QSS now uses single/other amounts where the source says "joint returns" only
  (senior, overtime, tips phase-out, car loan, QBI threshold/range, EBL, 2026 charity).
  Sources: Rev. Proc. 2025-32 (QBI, EBL), Rev. Proc. 2024-40 (2025 EBL 313,000),
  2026 Schedule 1-A text. Workbook regenerated.

## Verified against primary text (match)
2025/2026 brackets, std deduction, CTC, QBI, SALT worksheet, Sch 1-A deductions,
EBL, 179, FEIE, 2026 retirement (Notice 2025-67), mileage 2026 (Notice 2026-10),
SS wage base (Fed. Reg.). IRA QSS = joint per Notice 2025-67 (correct as is).

## Unverified (memory only, no primary text checked)
2025 retirement limits (n-24-80 not checked), OBBBA statutory items (tips cap, SALT 2026
40,400/505,000, 2026 charity 1,000/2,000, 0.5% floor, 1% corp floor, 90% gambling,
CTC 200k/400k, NIIT/Addl Medicare), 2025 mileage, 2026 estate exclusion.
bparams.py not audited. No verified_on field exists in params.py.

## Open question for Matvey
section_68_reduction uses pre-QBI taxable income; statute is ambiguous/circular.
