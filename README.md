# TaxStrategyPlanner

A local, zero-dependency federal and state tax strategy planner.

The application is a single-file Python server with a self-contained HTML/CSS/JavaScript UI:

- 2024, 2025, 2026, and projected 2027 tax-year selector
- All 50 states plus DC selection
- Federal and California brackets for Single, MFJ, and MFS
- Federal/California standard deduction, SALT, child tax credit, and charitable deduction estimates
- California standard deduction and dependent credits
- Federal withholding and estimated/state-tax-paid inputs
- LTCG/qualified-dividend estimate and 3.8% NIIT estimate
- Paystub-driven inputs: RSU/stock comp + dividend equivalents, ESPP disqualifying disposition, imputed income, CA SDI
- Payroll taxes derived automatically (Section 125 and Dependent Care FSA reduce FICA wages; 401(k) does not), with year-specific Social Security wage base
- Withholding projection (YTD paid + remaining paychecks) with RSU under-withholding and 401(k)-limit warnings
- SALT inputs for CA SDI, prior-year state tax paid, and sales tax (used instead of income tax when higher)
- 0.5% charitable floor and 35% itemized-deduction-value toggles
- Ordered charitable/K-1 deductions with AGI caps
- Up/down reordering for charitable/K-1 entries
- Mortgage, property tax, DMV tax, and other itemized deductions
- Local JSON scenario export/import
- Automatic local save/restore of your inputs at `~/.tax_planner/scenario.json` (outside the repo, owner-only permissions, never committed)
- Optional local tax-rule cache at `~/.tax_planner/tax_rules_cache.json`

## Run

```bash
python3 tax_planner.py
```

Then open [http://127.0.0.1:8767](http://127.0.0.1:8767).

The app opens a browser automatically. It uses only the Python standard library and makes no external network requests. Your entries are saved only to your home directory (`~/.tax_planner/`), so personal tax data is never part of the Git repository. Use **Clear All** to wipe the saved copy, or delete that folder.

### Start, stop, and restart

Use the included launcher:

```bash
./run.sh start
./run.sh stop
./run.sh restart
./run.sh status
```

## Disclaimer

This is a planning estimate, not tax advice or a substitute for a qualified preparer. State coverage outside California uses a mixture of no-income-tax, flat-tax, and clearly labeled generic progressive estimates. Verify every final estimate against the applicable filing-year IRS, FTB, and state revenue guidance.
## Charitable Combination Analysis

Enter a **Total Charitable Budget** in section 4. The planner splits it across every combination of your donation entries in proportion to the contribution amounts typed on each entry (equal if none typed) (2^N-1; capped at 3 entries per combination when you have more than 10) and ranks them by net benefit (tax saved minus amount contributed). Carryforward value is not counted.

Each entry has **Cash Back Later (%)** (share of the contribution you expect to recover, undiscounted) which is added to net benefit, and **Max Entries per Combination** limits combination size (blank = all).

Each entry also has a **Fee ($)** (non-deductible, subtracted from net benefit, charged once per entry used in a combination).
The combination table also shows each combination's federal charitable carryforward.

When a Total Charitable Budget is entered, the main Tax Summary shows the **best combination** (not every entry as typed). Clear the budget to use the entries as entered.

The **Tax Summary Uses** dropdown (section 4) chooses what drives the main summary: the best combination (default), any specific combination from the table, the entries as entered, or no charitable giving.

Fees scale with the amount used: **Fee ($)** is the fee at the contribution typed on that entry (so $2,500 on $25,000 is 10% and becomes $5,000 if a combination uses $50,000); **Fee (%)** is a percentage of whatever amount is used and, when entered, replaces Fee ($).
