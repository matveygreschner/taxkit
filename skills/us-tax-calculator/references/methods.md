# Methods, conventions and limits

## Law vs. simplified method

| Topic | `method: "law"` | `method: "simplified"` |
|---|---|---|
| Capital gains / qualified dividends (`income_tax`, `form_1040`) | Schedule D Tax Worksheet: ordinary income first, then 25% / 28% gain, then the adjusted net capital gain at 0/15/20% **by its position in the stack**; final tax = smaller of that or regular tax | Each slice of preferential income is taxed at **min(ordinary rate, capital-gain rate)** at that income level |
| Dividends received deduction (`c_corp_tax`) | 50% / 65% / 100% (IRC 243, post-2017) | 70% / 80% / 100% |
| SEP (`sep_deduction`) | 20% of (net SE income − ½ SE tax) | 20% of net SE income |

The two capital-gain methods differ only when preferential income sits where the ordinary rate is
*below* the capital-gain rate. For example, the 12% band above the 0% threshold. Example: single 2026,
$400K all LTCG → law $52,582.50, simplified $52,554.00.

## Conventions
- Tax uses the **rate schedule**, not the IRS tax table. Under $100K of taxable income the IRS table
  rounds to $50 brackets, so a table result can differ by a few dollars.
- Phase-outs "per $1,000 or fraction" round up (CTC $50; tips/overtime $100; car loan interest $200).
- The IRA phase-out rounds up to the next $10 with a $200 minimum, per the Pub. 590-A worksheet.
- MACRS percentages come from IRS Pub. 946 Tables A-1 to A-5 (half-year and mid-quarter, all six recovery
  classes). `ads_table` generates ADS percentages (straight line or 150% declining balance over the ADS
  life) with the same declining-balance-to-straight-line method; `personal_property_schedule` takes
  `ads_method` / `ads_life` to use them.
- Real property uses straight line with the mid-month convention: 27.5 years (330 months) residential,
  39 years (468 months) nonresidential. `ads_life` swaps in the ADS period (30 or 40 years, 20 for
  qualified improvement property).
- Depreciation and amortization commands reject impossible inputs with an error instead of a number:
  a month outside 1-12, a sale before the property was placed in service, bonus or business use outside
  0-1, or Sec. 179 above the business-use basis.
- `form_1040` takes `other_credits` before the child tax credit (Schedule 8812 Credit Limit Worksheet A),
  so child credit they displace can come back as refundable ACTC.
- From 2026 the 2/37 limit on itemized deductions is measured on taxable income after the QBI deduction,
  and the QBI deduction itself is figured without the limit (IRC 68(a)(2), 199A(e)(1)).
- `kiddie_tax` returns the larger of the Form 8615 figure and the tax on all of the child's taxable income
  at the child's own rates (Form 8615 line 18).
- Capital-loss netting keeps carryforwards' character (ST vs. LT) and uses short-term loss first
  against the $3,000 ($1,500 MFS) limit.

## Simplifications (say so when they matter)
- `qbi_deduction` and `form_1040` use the at-or-below-threshold QBI formula. Above the threshold,
  use `qbi_deduction_full` (business optimizer), which applies the W-2 wage / UBIA and SSTB rules,
  or pass `qbi_override` to `form_1040`.
- Charitable limits: each bucket is capped at its % of AGI and the total at 60%; full IRC 170(b) ordering
  is not modeled.
- `kiddie_tax`: one child, ordinary income only, standard deduction.
- Married filing separately: `taxable_social_security` and `traditional_ira_deduction` assume the spouses
  lived together at some point in the year. For spouses who lived apart all year pass
  `lived_apart_all_year: true` (Social Security) or `status: "S"` (IRA, IRC 219(g)(4)).
- `itemized_deductions` uses the $750,000 mortgage limit unless `mortgage_grandfathered: true` (debt from
  before December 16, 2017: $1,000,000, or $500,000 MFS).
- `owner_reporting` with `has_basis: false` treats basis as zero at the start of the year: the loss is
  suspended and a distribution beyond the year's income is gain. Use `basis_rollforward` when basis is
  positive but limited (`whole_dollars: true` rounds each year's share to a whole dollar).
- `double_tax_burden` pays out all after-tax profit unless `dividend_paid` is given; a corporate loss
  gives zeros (it is an NOL carryforward).
- Not modeled: AMT, EITC, education credits, premium tax credit, state taxes, passive activity limits,
  at-risk rules, estimated-tax penalties.
- The 2026 long-term-care per-diem limit ($430) should be confirmed against final guidance.
