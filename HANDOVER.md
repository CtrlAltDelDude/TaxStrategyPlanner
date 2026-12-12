# TaxStrategyPlanner Handover

## Current baseline

- Active file: `tax_planner.py`
- Run: `python3 tax_planner.py`
- Launcher: `./run.sh start|stop|restart|status`
- URL: `http://127.0.0.1:8767`
- Stack: Python standard library plus a self-contained HTML/CSS/JavaScript UI
- Persistence: local JSON scenario files; optional cache at `~/.tax_planner/tax_rules_cache.json`

## Implemented

- 2024, 2025, 2026, and projected 2027 selector
- All 50 states plus DC selector
- California-backed state calculation plus no-income-tax and flat-tax handling
- Single, MFJ, and MFS federal filing logic
- Federal and California standard deductions and 2026 brackets
- Federal 2026 Child Tax Credit and Other Dependent Credit
- Federal and California child/dependent care estimates
- California dependent exemption and young-child credit estimates
- Separate mortgage interest and SALT inputs
- 2026-style SALT cap and MAGI phaseout
- Federal withholding/estimated payments and state-tax-paid inputs
- LTCG/qualified-dividend estimate with 0%/15%/20% tiers
- 3.8% Net Investment Income Tax estimate
- Paystub inputs: RSU/stock comp + DEU, ESPP disqualifying disposition, imputed income, CA SDI
- Payroll taxes derived from inputs (cash wages + stock comp + imputed - Section 125 - Dependent Care FSA); no separate W-2 wages field
- Withholding projection (YTD + remaining paychecks), RSU under-withholding warning, 401(k) limit warning
- SALT: CA SDI, prior-year state tax paid, and sales-tax-vs-income-tax comparison
- LTCG is included in AGI; ordinary brackets apply to taxable income minus LTCG
- Optional 0.5% AGI charitable floor toggle
- Optional 35% itemized-deduction-value toggle
- Sequential charitable/K-1 entry calculation
- Up/down entry reordering
- JSON scenario export/import
- Auto-save/restore of inputs to `~/.tax_planner/scenario.json` via `GET/POST /api/scenario` (localhost Host/Origin checked, 1 MB limit, 0600 file); lives outside the repo
- Federal SALT uses state tax actually paid (YTD + projected remaining withholding) when entered, otherwise the estimated liability
- Offline/local rules-cache endpoint

## Charitable deduction behavior

Charitable entries remain strictly ordered. Each entry uses the selected federal and California category limits; federal cash/public-charity entries, 50%-limit entities, appreciated-property/K-1 entries, and 20%-limit entities are not incorrectly collapsed into one 50% total. Excess federal/California deductions are shown as carryforward estimates. Category carryforward periods and eligibility remain subject to final tax guidance.

## Tax-paid behavior

Federal and state tax-paid/withheld fields default to `$0` when blank or negative. They are subtracted from the corresponding estimated liability to show balance due or refund. They do not replace withholding forms or estimated-payment calculations.

## State estimation status

California uses its dedicated table. Alaska, Florida, Nevada, New Hampshire, South Dakota, Tennessee, Texas, Washington, and Wyoming use a no-broad-individual-income-tax assumption. Several states use documented flat rates; remaining states use a clearly labeled generic progressive estimate. These generic estimates are planning tools only and are not a substitute for state-specific tables.

## Next verification work

- Replace generic progressive state estimates with authoritative 2024-2027 state tables
- Confirm 2027 projected federal and state thresholds
- Non-CA state disability (SDI/PFL) inputs; Additional Medicare uses the $250k MFJ liability threshold while employers withhold from $200k
- Persist saved scenarios by default
- Add official tax-rule feed and version-signature verification
- Add automated browser and calculation tests

## Charitable Combination Analysis

Enter a **Total Charitable Budget** in section 4. The planner splits it across every combination of your donation entries in proportion to the contribution amounts typed on each entry (equal if none typed) (2^N-1; capped at 3 entries per combination when you have more than 10) and ranks them by net benefit (tax saved minus amount contributed). Carryforward value is not counted.

Each entry has **Cash Back Later (%)** (share of the contribution you expect to recover, undiscounted) which is added to net benefit, and **Max Entries per Combination** limits combination size (blank = all).

Each entry also has a **Fee ($)** (non-deductible, subtracted from net benefit, charged once per entry used in a combination).
The combination table also shows each combination's federal charitable carryforward.

When a Total Charitable Budget is entered, the main Tax Summary shows the **best combination** (not every entry as typed). Clear the budget to use the entries as entered.

The **Tax Summary Uses** dropdown (section 4) chooses what drives the main summary: the best combination (default), any specific combination from the table, the entries as entered, or no charitable giving.

Fees scale with the amount used: **Fee ($)** is the fee at the contribution typed on that entry (so $2,500 on $25,000 is 10% and becomes $5,000 if a combination uses $50,000); **Fee (%)** is a percentage of whatever amount is used and, when entered, replaces Fee ($).
