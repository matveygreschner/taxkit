# Business parameters, 2025-2027

Generated from `taxkit/business/bparams.py`.

| Key | Description | 2025 | 2026 | 2027 | Source |
|---|---|---|---|---|---|
| `gross_receipts_test` | Sec. 448(c) small business gross receipts test (3-yr average) | $31,000,000 | $32,000,000 | $33,000,000 | Rev. Proc. 2024-40 sec. 2.31; Rev. Proc. 2025-32 sec. 4.30; Rev. Proc. 2026-35 sec. 3.32 |
| `interest_limit_pct` | Sec. 163(j) limit as % of adjusted taxable income | 30.00% | 30.00% | 30.00% | IRC 163(j)(1) |
| `rd_asc_rate` | Research credit - alternative simplified credit rate | 14.00% | 14.00% | 14.00% | IRC 41(c)(4) |
| `rd_asc_startup_rate` | ASC rate if no QREs in any of the 3 prior years | 6.00% | 6.00% | 6.00% | IRC 41(c)(4)(B) |
| `rd_payroll_offset_max` | Research credit payroll tax offset - qualified small business | $500,000 | $500,000 | $500,000 | IRC 41(h); IRA 2022 sec. 13902 |
| `rd_qsb_receipts` | Qualified small business: gross receipts under (current year) | $5,000,000 | $5,000,000 | $5,000,000 | IRC 41(h)(3) |
| `qsbs_cap` | Sec. 1202 per-issuer cap (stock issued after 7/4/2025) | $15,000,000 | $15,000,000 | $15,480,000 | IRC 1202(b); OBBBA sec. 70431 |
| `qsbs_cap_old` | Sec. 1202 per-issuer cap (stock issued on/before 7/4/2025) | $10,000,000 | $10,000,000 | $10,000,000 | IRC 1202(b) |
| `qsbs_assets` | Sec. 1202 aggregate gross assets limit at issuance (post-7/4/2025) | $75,000,000 | $75,000,000 | $77,390,000 | IRC 1202(d); OBBBA sec. 70431 |
| `qsbs_assets_old` | Sec. 1202 aggregate gross assets limit (pre-7/5/2025 issuance) | $50,000,000 | $50,000,000 | $50,000,000 | IRC 1202(d) |
| `camt_threshold` | Corporate AMT applies above 3-yr average AFSI of | $1,000,000,000 | $1,000,000,000 | $1,000,000,000 | IRC 55, 59(k) |
| `childcare_credit_rate` | Sec. 45F employer childcare credit rate (non-small business) | 25.00% | 40.00% | 40.00% | IRC 45F; OBBBA sec. 70401 |
| `childcare_credit_rate_small` | Sec. 45F rate for eligible small businesses (5-yr Sec. 448(c) test) | 25.00% | 50.00% | 50.00% | OBBBA sec. 70401; IRS Employer-provided child care credit page |
| `childcare_credit_max` | Sec. 45F maximum credit | $150,000 | $500,000 | $515,944 | OBBBA sec. 70401; Rev. Proc. 2026-35 sec. 3.09 |
| `childcare_credit_max_small` | Sec. 45F maximum credit - eligible small business | $150,000 | $600,000 | $619,132 | OBBBA sec. 70401; Rev. Proc. 2026-35 sec. 3.09 |
| `startup_plan_credit_max` | Sec. 45E startup plan credit cap per year (first 3 years) | $5,000 | $5,000 | $5,000 | IRC 45E; SECURE 2.0 sec. 102 |
| `auto_enroll_credit` | Sec. 45T auto-enrollment credit per year (3 years) | $500 | $500 | $500 | IRC 45T |
| `employer_contrib_credit_per_ee` | SECURE 2.0 employer contribution credit per employee (max) | $1,000 | $1,000 | $1,000 | IRC 45E(f) |
| `de_minimis_no_afs` | De minimis safe harbor per item - no AFS | $2,500 | $2,500 | $2,500 | Reg. 1.263(a)-1(f) |
| `de_minimis_afs` | De minimis safe harbor per item - with AFS | $5,000 | $5,000 | $5,000 | Reg. 1.263(a)-1(f) |
| `bonus_pre_jan20_2025` | Bonus % for property acquired before 1/20/2025, placed in service 2025 | 40.00% | 20.00% | 0.00% | IRC 168(k)(6)(A) as in effect before P.L. 119-21 |
| `sec179_suv_cap` | Sec. 179 cap for heavy SUVs (6,001-14,000 lbs) | $31,300 | $32,000 | $33,100 | IRC 179(b)(5); Rev. Proc. 2025-32, 2026-35 |
| `plan_credit_rate_small` | Sec. 45E startup credit rate, <= 50 employees (51-100: 50%) | 100.00% | 100.00% | 100.00% | IRC 45E(e)(4) |
| `nhce_credit_per` | Sec. 45E startup credit: $ per eligible NHCE | $250 | $250 | $250 | IRC 45E(b)(1) |
| `contrib_credit_wage_cap` | Employer contribution credit: employees with FICA wages over this excluded | $105,000 | $110,000 | $110,000 | IRC 45E(f); Form 8881 instructions; Notices 2025-67, 2026-66 |
| `small_bldg_receipts` | Small taxpayer building safe harbor: average gross receipts limit | $10,000,000 | $10,000,000 | $10,000,000 | Reg. 1.263(a)-3(h) |
| `oz_basis_step_up` | Opportunity zone basis step-up after 5 years (investments after 12/31/2026) | 10.00% | 10.00% | 10.00% | IRC 1400Z-2(b)(2)(B) as amended by OBBBA sec. 70421 |
| `oz_rural_step_up` | Qualified rural opportunity fund step-up after 5 years | 30.00% | 30.00% | 30.00% | OBBBA sec. 70421 |
| `info_return_penalty` | Information return penalty per return ($340: returns due in 2026; $360: due in 2028) | $340 | $340 | $360 | IRC 6721; Rev. Proc. 2024-40, 2026-35 |
| `nec_1099_threshold` | Form 1099-NEC/MISC reporting threshold | $600 | $2,000 | $2,100 | OBBBA sec. 70433; Rev. Proc. 2026-35 |
