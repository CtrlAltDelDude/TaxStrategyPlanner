#!/usr/bin/env python3
import http.server
import socketserver
import webbrowser
import threading
import time
import json
import pathlib
import os

PORT = int(os.environ.get("PORT", "8767"))
DATA_DIR = pathlib.Path.home() / ".tax_planner"
RULE_CACHE = DATA_DIR / "tax_rules_cache.json"
# Saved inputs live outside the repository so personal data can never be committed.
SCENARIO_FILE = DATA_DIR / "scenario.json"
MAX_BODY = 1024 * 1024

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Federal + State Tax &amp; K-1 Charitable Planner</title>
<style>
  :root {
    --bg: #0f172a;
    --card: #1e293b;
    --card-alt: #263349;
    --border: #334155;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --accent-hover: #0284c7;
    --green: #34d399;
    --amber: #fbbf24;
    --red: #f87171;
  }
  * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
  body { margin: 0; background: var(--bg); color: var(--text); padding: 24px; line-height: 1.45; }
  .container { max-width: 1320px; margin: 0 auto; }
  header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 12px; }
  h1 { margin: 0; font-size: 1.45rem; color: var(--accent); }
  .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 4px; }
  .grid { display: grid; grid-template-columns: 1.18fr 0.82fr; gap: 20px; }
  @media (max-width: 1020px) { .grid { grid-template-columns: 1fr; } }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 20px; margin-bottom: 20px; }
  .card h2 { margin: 0 0 14px 0; font-size: 1.05rem; border-bottom: 1px solid var(--border); padding-bottom: 8px; display: flex; justify-content: space-between; align-items: center; }
  .form-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 13px; }
  @media (max-width: 600px) { .form-grid { grid-template-columns: 1fr; } }
  label { display: block; font-size: 0.8rem; color: var(--muted); margin-bottom: 4px; font-weight: 500; }
  input, select {
    width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--bg); color: var(--text); font-size: 0.92rem;
  }
  input::placeholder { color: #475569; }
  input:focus, select:focus { outline: none; border-color: var(--accent); }
  .btn {
    background: var(--accent); color: #0f172a; border: none; padding: 8px 14px; border-radius: 8px;
    font-weight: 600; cursor: pointer; font-size: 0.84rem; transition: 0.15s;
  }
  .btn:hover { background: var(--accent-hover); color: #fff; }
  .btn-danger { background: rgba(248, 113, 113, 0.15); color: var(--red); border: 1px solid rgba(248, 113, 113, 0.3); padding: 7px 10px; }
  .btn-danger:hover { background: var(--red); color: #fff; }
  .donation-row {
    background: var(--card-alt); border: 1px solid var(--border); border-radius: 10px;
    padding: 12px; margin-bottom: 10px; display: grid;
    grid-template-columns: 36px repeat(5, minmax(0, 1fr)); gap: 10px 8px; align-items: end;
  }
  .donation-row .row-actions { grid-column: span 2; }
  .donation-row .order-badge { grid-row: span 2; align-self: center; }
  .donation-row select, .donation-row input { min-width: 0; width: 100%; }
  @media (max-width: 560px) { .donation-row { grid-template-columns: 36px repeat(2, minmax(0, 1fr)); } }
  .order-badge {
    background: rgba(56, 189, 248, 0.15); color: var(--accent); border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 6px; font-weight: 700; font-size: 0.8rem; height: 36px;
    display: flex; align-items: center; justify-content: center;
  }
  .summary-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 18px; }
  .stat { background: var(--card-alt); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }
  .stat .label { font-size: 0.76rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  .stat .val { font-size: 1.4rem; font-weight: 700; margin-top: 4px; color: var(--text); }
  .stat .sub { font-size: 0.78rem; color: var(--green); margin-top: 2px; }
  table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
  th, td { padding: 8px 7px; text-align: right; border-bottom: 1px solid var(--border); }
  th:first-child, td:first-child { text-align: left; }
  th { color: var(--muted); font-weight: 600; font-size: 0.76rem; text-transform: uppercase; }
  tr.highlight { background: rgba(56, 189, 248, 0.08); font-weight: 700; }
  .badge { display: inline-block; padding: 2px 7px; border-radius: 6px; font-size: 0.74rem; font-weight: 600; }
  .badge-green { background: rgba(52, 211, 153, 0.15); color: var(--green); }
  .badge-amber { background: rgba(251, 191, 36, 0.15); color: var(--amber); }
  .note-box { background: rgba(56, 189, 248, 0.08); border-left: 3px solid var(--accent); padding: 10px 12px; border-radius: 6px; font-size: 0.83rem; color: #cbd5e1; margin-top: 12px; }
  .preset-bar { display: flex; gap: 8px; flex-wrap: wrap; }
  .preset-btn { background: var(--card-alt); color: var(--text); border: 1px solid var(--border); padding: 6px 11px; border-radius: 6px; font-size: 0.8rem; cursor: pointer; }
  .preset-btn:hover { border-color: var(--accent); color: var(--accent); }
  .two-col-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .order-actions { display: flex; gap: 4px; }
  .row-btn { background: var(--card-alt); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 7px 8px; cursor: pointer; }
  .row-btn:disabled { opacity: 0.35; cursor: default; }
  .empty-state { text-align: center; color: var(--muted); font-size: 0.85rem; padding: 14px; border: 1px dashed var(--border); border-radius: 8px; }
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
          <h1>Federal + State Tax &amp; K-1 Charitable Planner</h1>
      <div class="subtitle">Includes 2024-2027 planning, All 50 States + DC, kids/dependents, payroll, investment income, SALT, and ordered K-1 deductions</div>
    </div>
    <div class="preset-bar">
      <select id="taxYear" onchange="recalculate()" title="Tax year" style="width:auto">
        <option value="2024">2024</option>
        <option value="2025">2025</option>
        <option value="2026" selected>2026</option>
        <option value="2027">2027 Projected</option>
      </select>
      <button class="preset-btn" onclick="loadSample()">Fill Sample ($500k + 2 Kids)</button>
      <button class="preset-btn" onclick="clearAll()">Clear All</button>
      <button class="preset-btn" onclick="exportScenario()">Export JSON</button>
      <button class="preset-btn" onclick="document.getElementById('importFile').click()">Import JSON</button>
      <button class="preset-btn" onclick="syncRules()">Sync / Cache Rules</button>
      <input type="file" id="importFile" accept="application/json,.json" style="display:none" onchange="importScenario(this.files[0])" />
    </div>
  </header>

  <div class="grid">
    <!-- LEFT COLUMN -->
    <div>
      <div class="card">
        <h2>1. Filing Status &amp; Income</h2>
        <div class="form-grid">
          <div>
            <label>Filing Status</label>
            <select id="filingStatus" onchange="recalculate()">
              <option value="mfj" selected>Married Filing Jointly (MFJ)</option>
              <option value="single">Single</option>
              <option value="mfs">Married Filing Separately (MFS)</option>
            </select>
          </div>
          <div>
            <label>State</label>
            <select id="state" onchange="recalculate()">
              <option value="AL">Alabama</option><option value="AK">Alaska</option>
              <option value="AZ">Arizona</option><option value="AR">Arkansas</option>
              <option value="CA" selected>California (CA)</option><option value="CO">Colorado</option>
              <option value="CT">Connecticut</option><option value="DE">Delaware</option>
              <option value="DC">District of Columbia</option><option value="FL">Florida</option>
              <option value="GA">Georgia</option><option value="HI">Hawaii</option>
              <option value="ID">Idaho</option><option value="IL">Illinois</option>
              <option value="IN">Indiana</option><option value="IA">Iowa</option>
              <option value="KS">Kansas</option><option value="KY">Kentucky</option>
              <option value="LA">Louisiana</option><option value="ME">Maine</option>
              <option value="MD">Maryland</option><option value="MA">Massachusetts</option>
              <option value="MI">Michigan</option><option value="MN">Minnesota</option>
              <option value="MS">Mississippi</option><option value="MO">Missouri</option>
              <option value="MT">Montana</option><option value="NE">Nebraska</option>
              <option value="NV">Nevada</option><option value="NH">New Hampshire</option>
              <option value="NJ">New Jersey</option><option value="NM">New Mexico</option>
              <option value="NY">New York</option><option value="NC">North Carolina</option>
              <option value="ND">North Dakota</option><option value="OH">Ohio</option>
              <option value="OK">Oklahoma</option><option value="OR">Oregon</option>
              <option value="PA">Pennsylvania</option><option value="RI">Rhode Island</option>
              <option value="SC">South Carolina</option><option value="SD">South Dakota</option>
              <option value="TN">Tennessee</option><option value="TX">Texas</option>
              <option value="UT">Utah</option><option value="VT">Vermont</option>
              <option value="VA">Virginia</option><option value="WA">Washington</option>
              <option value="WV">West Virginia</option><option value="WI">Wisconsin</option>
              <option value="WY">Wyoming</option>
            </select>
          </div>
          <div>
            <label>Gross Ordinary Income (W-2 / Business / Bonus) ($)</label>
            <input type="number" id="grossIncome" placeholder="0" step="1000" oninput="recalculate()" />
          </div>
          <div>
            <label>Pre-Tax 401(k) Contribution ($)</label>
            <input type="number" id="k401" placeholder="0" step="500" oninput="recalculate()" />
          </div>
          <div>
            <label>Section 125 Pre-Tax (Health / Dental / Vision / FSA) ($)</label>
            <input type="number" id="otherPretax" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>Dependent Care FSA (Pre-Tax, up to $7,500 in 2026) ($)</label>
            <input type="number" id="depCareFSA" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>HSA Contribution (Deductible on Federal ONLY) ($)</label>
            <input type="number" id="hsa" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>Traditional IRA / Student Loan Interest (Above-the-Line) ($)</label>
            <input type="number" id="aboveLineOther" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>Net Long-Term Capital Gain / Qualified Dividends (negative = net loss) ($)</label>
            <input type="number" id="ltcg" placeholder="0" step="1000" oninput="recalculate()" />
          </div>
          <div>
            <label>RSU / Stock Distributions + Dividend Equivalents (W-2 Wages) ($)</label>
            <input type="number" id="stockComp" placeholder="0" step="1000" oninput="recalculate()" />
          </div>
          <div>
            <label>ESPP Disqualifying Disposition Income (Ordinary, No FICA) ($)</label>
            <input type="number" id="esppIncome" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>Imputed Income (Taxable Non-Cash: Group Term Life / LTD) ($)</label>
            <input type="number" id="imputedIncome" placeholder="0" step="50" oninput="recalculate()" />
          </div>
        </div>
        <div class="note-box">Payroll taxes are derived automatically: Social Security/Medicare wages = cash wages + stock comp + imputed income &minus; Section 125 &minus; Dependent Care FSA (401(k) does not reduce them).</div>
      </div>

      <div class="card">
        <h2>Taxes Paid &amp; Withholding Projection</h2>
        <div class="form-grid">
          <div>
            <label>Federal Income Tax Withheld / Paid YTD ($)</label>
            <input type="number" id="federalTaxPaid" placeholder="0" step="500" oninput="recalculate()" />
          </div>
          <div>
            <label>State Income Tax Withheld / Paid YTD ($)</label>
            <input type="number" id="stateTaxPaid" placeholder="0" step="500" oninput="recalculate()" />
          </div>
          <div>
            <label>Remaining Pay Periods This Year</label>
            <input type="number" id="remainingPeriods" placeholder="0" min="0" step="1" oninput="recalculate()" />
          </div>
          <div>
            <label>Federal Withholding Per Remaining Paycheck ($)</label>
            <input type="number" id="fedPerCheck" placeholder="0" step="50" oninput="recalculate()" />
          </div>
          <div>
            <label>State Withholding Per Remaining Paycheck ($)</label>
            <input type="number" id="statePerCheck" placeholder="0" step="50" oninput="recalculate()" />
          </div>
          <div>
            <label>CA SDI Paid (W-2 Box 14; Deductible as State Tax) ($)</label>
            <input type="number" id="caSdi" placeholder="0" step="100" oninput="recalculate()" />
          </div>
        </div>
        <div class="note-box" id="withholdNote"></div>
      </div>

      <div class="card">
        <h2>Advanced 2026 / Projected Rules</h2>
        <div class="form-grid">
          <label><input type="checkbox" id="obbbaCharityFloor" checked onchange="recalculate()" style="width:auto"> 0.5% of AGI floor on charitable deductions (2026+)</label>
          <label><input type="checkbox" id="obbbaItemizedCap" checked onchange="recalculate()" style="width:auto"> 35% cap on itemized deduction benefit for the 37% bracket (2026+)</label>
        </div>
        <div class="note-box" id="rulesNote">Use projected rules only for planning. 2024-2025 and 2027 figures should be checked against final IRS/FTB guidance.</div>
      </div>

      <div class="card">
        <h2>2. Kids, Dependents &amp; Family Credits</h2>
        <div class="form-grid">
          <div>
            <label>Kids Under Age 17 (Qualifying for Child Tax Credit)</label>
            <input type="number" id="kidsUnder17" placeholder="0" min="0" step="1" oninput="recalculate()" />
          </div>
          <div>
            <label>Other Dependents (Kids 17+, College Students, Parents)</label>
            <input type="number" id="otherDependents" placeholder="0" min="0" step="1" oninput="recalculate()" />
          </div>
          <div>
            <label>Out-of-Pocket Child Care / Daycare / Summer Camp ($)</label>
            <input type="number" id="childCareExpenses" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>CA Young Child Tax Credit (Kids Under Age 6 — Low Income)</label>
            <input type="number" id="kidsUnder6" placeholder="0" min="0" step="1" oninput="recalculate()" />
          </div>
        </div>
        <div class="note-box" id="kidsNote"></div>
      </div>

      <div class="card">
        <h2>3. Home Mortgage Interest &amp; SALT (Separate Deductions)</h2>
        <div class="form-grid">
          <div>
            <label>Home Mortgage Interest (Separate from SALT) ($)</label>
            <input type="number" id="mortgageInterest" placeholder="0" step="500" oninput="recalculate()" />
          </div>
          <div>
            <label>Annual Property Tax (Counts Toward SALT Cap) ($)</label>
            <input type="number" id="propertyTax" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>CA DMV Vehicle Registration (Value Portion -> SALT) ($)</label>
            <input type="number" id="dmvTax" placeholder="0" step="50" oninput="recalculate()" />
          </div>
          <div>
            <label>Prior-Year State Tax Paid This Year (e.g., April Balance Due) ($)</label>
            <input type="number" id="priorYearStateTax" placeholder="0" step="250" oninput="recalculate()" />
          </div>
          <div>
            <label>State Sales Tax Paid (Used Instead of Income Tax if Higher) ($)</label>
            <input type="number" id="salesTax" placeholder="0" step="100" oninput="recalculate()" />
          </div>
          <div>
            <label>Other Itemized Deductions (e.g., Investment Interest) ($)</label>
            <input type="number" id="otherItemized" placeholder="0" step="250" oninput="recalculate()" />
          </div>
        </div>
        <div class="note-box" id="saltNote"></div>
      </div>

      <div class="card">
        <h2>
          <span>4. Charitable &amp; K-1 Donations (Deducted in Listed Order)</span>
          <button class="btn" onclick="addDonationRow()">+ Add Donation / K-1</button>
        </h2>
        <div id="donationList"></div>
        <div style="margin-top:12px">
          <label>Total Charitable Budget for Combination Analysis ($) &mdash; split across each combination of the entries above in proportion to the contribution amounts you typed</label>
          <input type="number" id="totalCharity" placeholder="0" step="5000" oninput="recalculate()" />
        </div>
        <div style="margin-top:12px">
          <label>Max Entries per Combination (blank = all)</label>
          <input type="number" id="maxCombo" placeholder="all" min="1" step="1" oninput="recalculate()" />
        </div>
        <div style="margin-top:12px">
          <label>Tax Summary Uses</label>
          <select id="summaryBasis" onchange="desiredBasis = this.value; recalculate()">
            <option value="best">Best combination (auto)</option>
            <option value="entered">Entries as entered above</option>
            <option value="none">No charitable giving</option>
          </select>
        </div>
        <div class="note-box">
          <strong>Order &amp; Category Caps:</strong> Entries are deducted strictly from <strong>#1 down to #N</strong>. Federal limits apply by category: generally 60%/50% of AGI for qualifying cash or 50%-limit gifts, 30% for appreciated capital-gain property/K-1 interests, and 20% for qualifying private foundations. These are not one combined 50% allowance. Excess amounts may carry forward for up to 5 years.
        </div>
      </div>
    </div>

    <!-- RIGHT COLUMN -->
    <div>
      <div class="card">
        <h2 id="summaryTitle">Tax Summary (After Credits)</h2>
        <div class="summary-cards">
          <div class="stat">
            <div class="label">Total Tax (Fed + State + Payroll)</div>
            <div class="val" id="totalTaxDisplay">$0</div>
            <div class="sub" id="effRateDisplay">0.00% Effective Rate</div>
          </div>
          <div class="stat">
            <div class="label">Federal Net Tax</div>
            <div class="val" id="fedTaxDisplay">$0</div>
            <div class="sub" id="fedMargDisplay">Marginal: 0%</div>
          </div>
          <div class="stat">
            <div class="label" id="stateTaxLabel">California Net Tax</div>
            <div class="val" id="caTaxDisplay">$0</div>
            <div class="sub" id="caMargDisplay">Marginal: 0%</div>
          </div>
        </div>

        <table>
          <thead>
            <tr>
              <th>Tax Component</th>
              <th>Federal (IRS)</th>
              <th>California (FTB)</th>
            </tr>
          </thead>
          <tbody id="breakdownBody"></tbody>
        </table>
      </div>

      <div class="card">
        <h2>Charitable &amp; K-1 Sequential Audit</h2>
        <table>
          <thead>
            <tr>
              <th># / Entry</th>
              <th>Gross Ded.</th>
              <th>Fed Used</th>
              <th>CA Used</th>
              <th>Fed Carryfwd</th>
            </tr>
          </thead>
          <tbody id="charityOrderBody"></tbody>
        </table>
        <div class="note-box" id="strategyNote"></div>
      </div>

      <div class="card">
        <h2>Best Charitable Combination</h2>
        <table>
          <thead>
            <tr>
              <th>Combination (split)</th>
              <th>Fed Deduction</th>
              <th>Fed + State Tax</th>
              <th>Tax Saved</th>
              <th>Cash Back Later</th>
              <th>Fees</th>
              <th>Fed Carryforward</th>
              <th>Net Benefit</th>
            </tr>
          </thead>
          <tbody id="comboBody"></tbody>
        </table>
        <div class="note-box" id="comboNote"></div>
      </div>
    </div>
  </div>
</div>

<script>
const TAX_2026 = {
  federal: {
    mfj: {
      stdDed: 32200,
      saltCap: 40400,
      saltFloor: 10000,
      saltPhaseoutStart: 505000,
      saltPhaseoutRate: 0.30,
      ctcAmount: 2200,
      odcAmount: 500,
      ctcPhaseoutStart: 400000,
      brackets: [
        [24800, 0.10],
        [100800, 0.12],
        [211400, 0.22],
        [403550, 0.24],
        [512450, 0.32],
        [768700, 0.35],
        [Infinity, 0.37]
      ]
    },
    single: {
      stdDed: 16100,
      saltCap: 40400,
      saltFloor: 10000,
      saltPhaseoutStart: 505000,
      saltPhaseoutRate: 0.30,
      ctcAmount: 2200,
      odcAmount: 500,
      ctcPhaseoutStart: 200000,
      brackets: [
        [12400, 0.10],
        [50400, 0.12],
        [105700, 0.22],
        [201775, 0.24],
        [256225, 0.32],
        [640600, 0.35],
        [Infinity, 0.37]
      ]
    },
    mfs: {
      stdDed: 16100,
      saltCap: 20200,
      saltFloor: 5000,
      saltPhaseoutStart: 252500,
      saltPhaseoutRate: 0.30,
      ctcAmount: 2200,
      odcAmount: 500,
      ctcPhaseoutStart: 200000,
      brackets: [
        [12400, 0.10],
        [50400, 0.12],
        [105700, 0.22],
        [201775, 0.24],
        [256225, 0.32],
        [384350, 0.35],
        [Infinity, 0.37]
      ]
    }
  },
  ca: {
    mfj: {
      stdDed: 11800,
      exemptionCredit: 316,
      dependentCredit: 492,
      itemizedPhaseoutStart: 521561,
      brackets: [
        [22158, 0.01],
        [52528, 0.02],
        [82904, 0.04],
        [115084, 0.06],
        [145448, 0.08],
        [742958, 0.093],
        [891542, 0.103],
        [1485906, 0.113],
        [Infinity, 0.123]
      ],
      bhsaThreshold: 1000000
    },
    single: {
      stdDed: 5900,
      exemptionCredit: 158,
      dependentCredit: 492,
      itemizedPhaseoutStart: 260780,
      brackets: [
        [11079, 0.01],
        [26264, 0.02],
        [41452, 0.04],
        [57542, 0.06],
        [72724, 0.08],
        [371479, 0.093],
        [445771, 0.103],
        [742953, 0.113],
        [Infinity, 0.123]
      ],
      bhsaThreshold: 1000000
    },
    mfs: {
      stdDed: 5900,
      exemptionCredit: 158,
      dependentCredit: 492,
      itemizedPhaseoutStart: 260780,
      brackets: [
        [11079, 0.01],
        [26264, 0.02],
        [41452, 0.04],
        [57542, 0.06],
        [72724, 0.08],
        [371479, 0.093],
        [445771, 0.103],
        [742953, 0.113],
        [Infinity, 0.123]
      ],
      bhsaThreshold: 1000000
    }
  }
};

let donations = [];
let summaryLabel = "";
let desiredBasis = "best";
let nextId = 1;

function num(id) {
  const v = parseFloat(document.getElementById(id).value);
  return isNaN(v) ? 0 : v;
}

function fmt(n) {
  return (n < 0 ? "-$" : "$") + Math.round(Math.abs(n)).toLocaleString("en-US");
}

function escHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, char => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[char]);
}

function calcProgressiveTax(taxable, brackets) {
  let tax = 0;
  let prev = 0;
  let marginal = brackets[0][1];
  for (const [limit, rate] of brackets) {
    if (taxable > prev) {
      const slice = Math.min(taxable, limit) - prev;
      tax += slice * rate;
      marginal = rate;
      prev = limit;
    } else {
      break;
    }
  }
  return { tax, marginal };
}

function calcCapitalGainsTax(status, ordinaryTaxable, ltcg) {
  const zeroMax = status === "mfj" ? 98900 : 49450;
  const fifteenMax = status === "mfj" ? 614700 : (status === "single" ? 553850 : 307350);
  const ordinaryStack = Math.max(0, ordinaryTaxable);
  let remaining = Math.max(0, ltcg);
  const zeroRoom = Math.max(0, zeroMax - ordinaryStack);
  const zero = Math.min(remaining, zeroRoom);
  remaining -= zero;
  const fifteenRoom = Math.max(0, fifteenMax - Math.max(ordinaryStack, zeroMax) - zero);
  const fifteen = Math.min(remaining, fifteenRoom);
  remaining -= fifteen;
  return { tax: zero * 0 + fifteen * 0.15 + remaining * 0.20, zero, fifteen, remaining };
}

const SS_WAGE_BASE = { "2024": 168600, "2025": 176100, "2026": 184500, "2027": 184500 };

function calcPayroll(status, wages, year) {
  const wage = Math.max(0, wages);
  const socialSecurity = Math.min(wage, SS_WAGE_BASE[year] || 184500) * 0.062;
  const medicare = wage * 0.0145;
  const additionalMedicareThreshold = status === "mfj" ? 250000 : 200000;
  const additionalMedicare = Math.max(0, wage - additionalMedicareThreshold) * 0.009;
  return { socialSecurity, medicare, additionalMedicare, total: socialSecurity + medicare + additionalMedicare };
}

function calcStateTax(state, status, agi, paidTax, year) {
  if (["AK", "FL", "NV", "NH", "SD", "TN", "TX", "WA", "WY"].includes(state)) {
    return { tax: 0, marginal: 0, label: "No broad individual income tax" };
  }
  const flatRates = {
    AZ: 0.025, CO: 0.044, GA: 0.0539, IL: 0.0495, IN: 0.0305,
    KY: 0.04, MA: 0.05,     MI: 0.0425, MO: 0.047,
    MS: 0.044, NC: 0.0399, PA: 0.0307, UT: 0.0455
  };
  if (flatRates[state]) {
    const taxable = Math.max(0, agi - 5000);
    return { tax: taxable * flatRates[state], marginal: flatRates[state], label: "Flat-rate estimate" };
  }
  if (state === "CA") {
    const cfg = TAX_2026.ca[status];
    const taxable = Math.max(0, agi - cfg.stdDed);
    const result = calcProgressiveTax(taxable, cfg.brackets);
    return { tax: result.tax, marginal: result.marginal, label: "California table" };
  }
  const taxable = Math.max(0, agi - 5000);
  const brackets = status === "mfj"
    ? [[20000, 0.02], [80000, 0.04], [200000, 0.05], [Infinity, 0.06]]
    : [[10000, 0.02], [40000, 0.04], [100000, 0.05], [Infinity, 0.06]];
  const result = calcProgressiveTax(taxable, brackets);
  return { tax: result.tax, marginal: result.marginal, label: "Generic progressive estimate - verify current law" };
}

function renderDonations() {
  const container = document.getElementById("donationList");
  container.innerHTML = "";
  if (donations.length === 0) {
    container.innerHTML = '<div class="empty-state">No charitable or K-1 donations added yet. Click <strong>+ Add Donation / K-1</strong> above to add entries in deduction order.</div>';
    return;
  }
  donations.forEach((d, idx) => {
    const row = document.createElement("div");
    row.className = "donation-row";
    row.innerHTML = `
      <div class="order-badge">#${idx + 1}</div>
      <div>
        <label>Label / Vehicle</label>
        <input type="text" value="${escHtml(d.name)}" placeholder="e.g., K-1 / Charity" oninput="updateDonation(${d.id}, 'name', this.value)" />
      </div>
      <div>
        <label>Contribution ($)</label>
        <input type="number" value="${d.amount || ''}" placeholder="0" step="1000" oninput="updateDonation(${d.id}, 'amount', parseFloat(this.value)||0)" />
      </div>
      <div>
        <label>Multiplier (x)</label>
        <input type="number" value="${d.mult || ''}" placeholder="1" step="0.05" oninput="updateDonation(${d.id}, 'mult', parseFloat(this.value)||0)" />
      </div>
      <div>
        <label>Fee ($)</label>
        <input type="number" value="${d.fee || ''}" placeholder="0" step="100" title="Non-deductible fee at the contribution amount typed here; scales proportionally when a combination uses a different amount" oninput="updateDonation(${d.id}, 'fee', parseFloat(this.value)||0)" />
      </div>
      <div>
        <label>Fee (% of contribution)</label>
        <input type="number" value="${d.feePct || ''}" placeholder="0" step="0.5" title="Non-deductible fee as a percentage of the amount contributed; scales with the amount used in combinations" oninput="updateDonation(${d.id}, 'feePct', parseFloat(this.value)||0)" />
      </div>
      <div>
        <label>Cash Back Later (%)</label>
        <input type="number" value="${d.returnPct || ''}" placeholder="0" step="5" title="Share of the contribution you expect to get back later (e.g., 100 if the investment is returned)" oninput="updateDonation(${d.id}, 'returnPct', parseFloat(this.value)||0)" />
      </div>
      <div>
        <label>Fed AGI Limit</label>
        <select onchange="updateDonation(${d.id}, 'fedPct', parseFloat(this.value))">
          <option value="0.60" ${d.fedPct===0.60?'selected':''}>60% AGI (Cash)</option>
          <option value="0.50" ${d.fedPct===0.50?'selected':''}>50% AGI</option>
          <option value="0.30" ${d.fedPct===0.30?'selected':''}>30% AGI (K-1/Prop)</option>
          <option value="0.20" ${d.fedPct===0.20?'selected':''}>20% AGI</option>
        </select>
      </div>
      <div>
        <label>CA AGI Limit</label>
        <select onchange="updateDonation(${d.id}, 'caPct', parseFloat(this.value))">
          <option value="0.50" ${d.caPct===0.50?'selected':''}>50% AGI (CA Cash)</option>
          <option value="0.30" ${d.caPct===0.30?'selected':''}>30% AGI (K-1/Prop)</option>
          <option value="0.20" ${d.caPct===0.20?'selected':''}>20% AGI</option>
        </select>
      </div>
      <div class="row-actions">
        <div class="order-actions">
          <button class="row-btn" onclick="moveDonation(${d.id}, -1)" ${idx===0?'disabled':''} title="Move up">&uarr;</button>
          <button class="row-btn" onclick="moveDonation(${d.id}, 1)" ${idx===donations.length-1?'disabled':''} title="Move down">&darr;</button>
          <button class="btn btn-danger" onclick="removeDonation(${d.id})" title="Remove">X</button>
        </div>
      </div>
    `;
    container.appendChild(row);
  });
}

function addDonationRow() {
  donations.push({ id: nextId++, name: "", amount: 0, mult: 1.0, returnPct: 0, fee: 0, feePct: 0, fedPct: 0.30, caPct: 0.30 });
  renderDonations();
  recalculate();
}

function removeDonation(id) {
  donations = donations.filter(d => d.id !== id);
  renderDonations();
  recalculate();
}

function moveDonation(id, delta) {
  const index = donations.findIndex(d => d.id === id);
  const nextIndex = index + delta;
  if (index < 0 || nextIndex < 0 || nextIndex >= donations.length) return;
  [donations[index], donations[nextIndex]] = [donations[nextIndex], donations[index]];
  renderDonations();
  recalculate();
}

function updateDonation(id, field, val) {
  const item = donations.find(d => d.id === id);
  if (item) {
    if (field === "amount" || field === "mult" || field === "returnPct" || field === "fee" || field === "feePct") {
      item[field] = Math.max(0, val);
    } else {
      item[field] = val;
    }
  }
  recalculate();
}

function applyCharityOrdered(agi, items, pctKey, overallCapPct) {
  let totalGenerated = 0;
  let totalAllowed = 0;
  let usedByTier = {};
  const perItem = [];

  for (const item of items) {
    const generated = (item.amount || 0) * (item.mult || 0);
    totalGenerated += generated;
    const tierPct = item[pctKey];
    const tierCap = agi * tierPct;
    const alreadyInTier = usedByTier[tierPct] || 0;
    const tierRoom = Math.max(0, tierCap - alreadyInTier);
    const overallRoom = Math.max(0, agi * overallCapPct - totalAllowed);
    const allowed = Math.min(generated, tierRoom, overallRoom);
    usedByTier[tierPct] = alreadyInTier + allowed;
    totalAllowed += allowed;
    perItem.push({
      generated,
      allowed,
      carryforward: Math.max(0, generated - allowed)
    });
  }
  return {
    generated: totalGenerated,
    allowed: totalAllowed,
    carryforward: Math.max(0, totalGenerated - totalAllowed),
    perItem
  };
}

function calcChildCredits(status, fedAGI, caAGI, kidsUnder17, otherDeps, childCareExp, depCareFSA, kidsUnder6) {
  const fedCfg = TAX_2026.federal[status];
  const caCfg = TAX_2026.ca[status];
  const totalDeps = kidsUnder17 + otherDeps;

  // 1. Federal Child Tax Credit ($2,200/child under 17) + Other Dependent Credit ($500)
  // Phaseout: $50 reduction for each $1,000 (or fraction thereof) over $400k MFJ / $200k Single/MFS
  const grossFedCTC = (kidsUnder17 * fedCfg.ctcAmount) + (otherDeps * fedCfg.odcAmount);
  let ctcReduction = 0;
  if (fedAGI > fedCfg.ctcPhaseoutStart && grossFedCTC > 0) {
    const steps = Math.ceil((fedAGI - fedCfg.ctcPhaseoutStart) / 1000);
    ctcReduction = steps * 50;
  }
  const netFedCTC = Math.max(0, grossFedCTC - ctcReduction);

  // 2. Federal Child & Dependent Care Credit (2026 OBBBA enhanced rates)
  // Max qualifying expenses: $3,000 for 1 dependent, $6,000 for 2+ dependents, minus Dependent Care FSA
  let fedCareCredit = 0;
  if (totalDeps > 0 && childCareExp > 0) {
    const maxCareLimit = totalDeps === 1 ? 3000 : 6000;
    const netQualCare = Math.max(0, Math.min(childCareExp, maxCareLimit) - depCareFSA);
    // 2026 rate schedule: 50% under $15k, steps down to 35% ($43k-$150k MFJ / $75k Single),
    // then steps down by 1% per $2k/$4k to a 20% floor for high earners
    let rate = 0.20;
    const highThreshold = status === "mfj" ? 150000 : 75000;
    if (fedAGI <= 15000) rate = 0.50;
    else if (fedAGI <= highThreshold) rate = 0.35;
    else {
      const stepSize = status === "mfj" ? 4000 : 2000;
      const drop = Math.floor((fedAGI - highThreshold) / stepSize) * 0.01;
      rate = Math.max(0.20, 0.35 - drop);
    }
    fedCareCredit = netQualCare * rate;
  }

  // 3. California Dependent Exemption Credit (~$492 per dependent in 2026, subject to high-income phaseout)
  // CA reduces exemption credits by $6 (Single/MFS) or $12 (MFJ) per $2,500 over threshold
  const caExPhaseStart = status === "mfj" ? 521561 : 260780;
  let caDepCredit = totalDeps * caCfg.dependentCredit;
  let caPersCredit = caCfg.exemptionCredit;
  if (caAGI > caExPhaseStart) {
    const steps = Math.ceil((caAGI - caExPhaseStart) / 2500);
    const perExLoss = status === "mfj" ? 12 : 6;
    // Joint filers have 2 personal exemptions + totalDeps; Single/MFS have 1 + totalDeps
    const numPersonal = status === "mfj" ? 2 : 1;
    caPersCredit = Math.max(0, caPersCredit - (steps * perExLoss));
    caDepCredit = Math.max(0, caDepCredit - (steps * (perExLoss / 2) * totalDeps));
  }

  // 4. California Child & Dependent Care Expenses Credit (phases out completely above $100,000 CA AGI)
  let caCareCredit = 0;
  if (totalDeps > 0 && childCareExp > 0 && caAGI <= 100000) {
    const maxCareLimit = totalDeps === 1 ? 3000 : 6000;
    const netQualCare = Math.max(0, Math.min(childCareExp, maxCareLimit) - depCareFSA);
    let fedBaseRate = caAGI <= 15000 ? 0.35 : Math.max(0.20, 0.35 - Math.ceil((caAGI - 15000) / 2000) * 0.01);
    let caMultiplier = caAGI <= 40000 ? 0.50 : (caAGI <= 70000 ? 0.43 : 0.34);
    caCareCredit = netQualCare * fedBaseRate * caMultiplier;
  }

  // 5. California Young Child Tax Credit (kids under 6; phases out above ~$32,700 earned income)
  let caYCTC = 0;
  if (kidsUnder6 > 0 && caAGI <= 32700) {
    caYCTC = 1189; // flat credit if at least 1 qualifying child under 6 and eligible for CalEITC
  }

  return {
    netFedCTC,
    fedCareCredit,
    totalFedChildCredits: netFedCTC + fedCareCredit,
    caPersCredit,
    caDepCredit,
    caCareCredit,
    caYCTC,
    totalCaChildCredits: caDepCredit + caCareCredit + caYCTC
  };
}

function recalculate() {
  const combos = computeCombos();
  const hasCombos = !!(combos && combos.results.length);
  let chosen = donations;
  summaryLabel = "";
  if (desiredBasis === "none") {
    chosen = [];
    summaryLabel = "no charitable giving";
  } else if (desiredBasis !== "entered" && hasCombos) {
    const pick = combos.results.find(r => r.key === desiredBasis) || combos.results[0];
    chosen = pick.scenario;
    summaryLabel = (pick === combos.results[0] && desiredBasis === "best" ? "best combination: " : "selected combination: ") + pick.label;
  }
  calculate(chosen, false);
}

// A percent fee, when entered, replaces the flat fee; the flat fee scales with the amount used relative to the amount typed.
function feeFor(d) {
  const used = d.amount || 0;
  const typed = d.baseAmount !== undefined ? d.baseAmount : used;
  const flat = typed > 0 ? (d.fee || 0) * used / typed : (d.fee || 0);
  return d.feePct > 0 ? used * d.feePct / 100 : flat;
}

function calculate(dons, silent) {
  const status = document.getElementById("filingStatus").value;
  const year = document.getElementById("taxYear").value;
  const state = document.getElementById("state").value;
  const cashGross = Math.max(0, num("grossIncome"));
  const stockComp = Math.max(0, num("stockComp"));
  const esppIncome = Math.max(0, num("esppIncome"));
  const imputedIncome = Math.max(0, num("imputedIncome"));
  const gross = cashGross + stockComp + esppIncome + imputedIncome;
  const k401 = Math.max(0, num("k401"));
  const otherPretax = Math.max(0, num("otherPretax"));
  const depCareFSA = Math.max(0, num("depCareFSA"));
  const hsa = Math.max(0, num("hsa"));
  const aboveLineOther = Math.max(0, num("aboveLineOther"));
  const netCapital = num("ltcg");
  const ltcg = Math.max(0, netCapital);
  const capLossLimit = status === "mfs" ? 1500 : 3000;
  const capLossDeduction = netCapital < 0 ? Math.min(-netCapital, capLossLimit) : 0;
  const capLossCarryforward = netCapital < 0 ? -netCapital - capLossDeduction : 0;
  const caSdi = Math.max(0, num("caSdi"));
  const priorYearStateTax = Math.max(0, num("priorYearStateTax"));
  const salesTax = Math.max(0, num("salesTax"));
  const remainingPeriods = Math.max(0, Math.floor(num("remainingPeriods")));
  const federalTaxPaid = Math.max(0, num("federalTaxPaid"));
  const stateTaxPaid = Math.max(0, num("stateTaxPaid"));
  const projFedPaid = federalTaxPaid + remainingPeriods * Math.max(0, num("fedPerCheck"));
  const projStatePaid = stateTaxPaid + remainingPeriods * Math.max(0, num("statePerCheck"));
  document.getElementById("rulesNote").textContent =
    year === "2026"
      ? "2026 baseline: verify final IRS/FTB tables and OBBBA elections before filing."
      : `${year} is a planning estimate. Generic projection/fallback values require verification against final filing-year guidance.`;

  const kidsUnder17 = Math.max(0, Math.floor(num("kidsUnder17")));
  const otherDeps = Math.max(0, Math.floor(num("otherDependents")));
  const childCareExp = Math.max(0, num("childCareExpenses"));
  const kidsUnder6 = Math.max(0, Math.floor(num("kidsUnder6")));

  const mortgage = Math.max(0, num("mortgageInterest"));
  const propTax = Math.max(0, num("propertyTax"));
  const dmvTax = Math.max(0, num("dmvTax"));
  const otherItem = Math.max(0, num("otherItemized"));

  const fedCfgBase = TAX_2026.federal[status];
  const caCfgBase = TAX_2026.ca[status];
  const yearFactor = year === "2024" ? 0.91 : year === "2025" ? 0.97 : year === "2027" ? 1.04 : 1.00;
  // OBBBA SALT cap: $10k (2024), $40k (2025), $40,400 (2026), ~1% growth in 2027; phaseout over 30% of MAGI
  const saltByYear = {
    "2024": { cap: 10000, start: Infinity },
    "2025": { cap: 40000, start: 500000 },
    "2026": { cap: 40400, start: 505000 },
    "2027": { cap: 40804, start: 510050 }
  }[year];
  const saltScale = status === "mfs" ? 0.5 : 1;
  const fedCfg = {
    ...fedCfgBase,
    saltCap: saltByYear.cap * saltScale,
    saltFloor: 10000 * saltScale,
    saltPhaseoutStart: saltByYear.start * saltScale,
    stdDed: year === "2024" ? (status === "mfj" ? 29200 : 14600)
      : year === "2025" ? (status === "mfj" ? 31500 : 15750)
      : fedCfgBase.stdDed * (year === "2027" ? yearFactor : 1),
    brackets: fedCfgBase.brackets.map(([limit, rate]) =>
      [limit === Infinity ? Infinity : Math.round(limit * yearFactor), rate])
  };
  const caCfg = {
    ...caCfgBase,
    stdDed: caCfgBase.stdDed * yearFactor,
    brackets: caCfgBase.brackets.map(([limit, rate]) =>
      [limit === Infinity ? Infinity : Math.round(limit * yearFactor), rate])
  };

  // 1. AGI (CA conforms to 401k, Sec 125, Dep Care FSA up to $7.5k, student loan; does NOT conform to HSA)
  const fedAGI = Math.max(0, gross + ltcg - capLossDeduction - k401 - otherPretax - depCareFSA - hsa - aboveLineOther);
  const caAGI = Math.max(0, gross + ltcg - capLossDeduction - k401 - otherPretax - depCareFSA - aboveLineOther);

  // 2. Kids & Dependent Credits
  const credits = calcChildCredits(status, fedAGI, caAGI, kidsUnder17, otherDeps, childCareExp, depCareFSA, kidsUnder6);

  // 3. Charitable Deductions (Strict Sequential Order)
  const fedCharityRaw = applyCharityOrdered(fedAGI, dons, "fedPct", 0.60);
  const obbbaActive = year === "2026" || year === "2027";
  const charityFloor = obbbaActive && document.getElementById("obbbaCharityFloor").checked ? fedAGI * 0.005 : 0;
  const fedCharityAllowed = Math.max(0, fedCharityRaw.allowed - charityFloor);
  const fedCharity = {
    ...fedCharityRaw,
    allowed: fedCharityAllowed,
    carryforward: fedCharityRaw.carryforward + fedCharityRaw.allowed - fedCharityAllowed
  };
  const caCharity = applyCharityOrdered(caAGI, dons, "caPct", 0.50);

  // 4. California Tax First (so CA income tax feeds into Federal SALT)
  const caRawItemized = mortgage + propTax + dmvTax + otherItem + caCharity.allowed;
  let caPhaseoutReduction = 0;
  if (caAGI > caCfg.itemizedPhaseoutStart && caRawItemized > 0) {
    caPhaseoutReduction = Math.min(caRawItemized * 0.80, (caAGI - caCfg.itemizedPhaseoutStart) * 0.06);
  }
  const caNetItemized = Math.max(0, caRawItemized - caPhaseoutReduction);
  const caUsedItemized = caNetItemized > caCfg.stdDed;
  const caDeduction = caUsedItemized ? caNetItemized : caCfg.stdDed;
  const caTaxable = Math.max(0, caAGI - caDeduction);

  const caBracketRes = calcProgressiveTax(caTaxable, caCfg.brackets);
  const caSurcharge = caTaxable > caCfg.bhsaThreshold ? (caTaxable - caCfg.bhsaThreshold) * 0.01 : 0;
  const caTaxBeforeCredits = caBracketRes.tax + caSurcharge;
  let caTax = Math.max(0, caTaxBeforeCredits - credits.caPersCredit - credits.totalCaChildCredits);
  let stateTaxLabel = "California table";
  if (state !== "CA") {
    const stateResult = calcStateTax(state, status, caAGI, stateTaxPaid, year);
    caTax = stateResult.tax;
    stateTaxLabel = stateResult.label;
  }
  let caMarginal = caBracketRes.marginal + (caTaxable > caCfg.bhsaThreshold ? 0.01 : 0);
  if (state !== "CA") {
    caMarginal = calcStateTax(state, status, caAGI, stateTaxPaid, year).marginal;
  }

  // 5. Federal SALT Cap Auto-Detection (2026 OBBBA rules)
  // SALT is deductible when paid: use projected paid state tax if entered, else the estimated liability
  const usedPaidStateTax = projStatePaid > 0;
  const stateIncomeSALT = (usedPaidStateTax ? projStatePaid : caTax) + caSdi + priorYearStateTax;
  const usedSalesTax = salesTax > stateIncomeSALT;
  const rawSALT = Math.max(stateIncomeSALT, salesTax) + propTax + dmvTax;
  let effectiveSaltCap = fedCfg.saltCap;
  if (fedAGI > fedCfg.saltPhaseoutStart) {
    const reduction = (fedAGI - fedCfg.saltPhaseoutStart) * fedCfg.saltPhaseoutRate;
    effectiveSaltCap = Math.max(fedCfg.saltFloor, fedCfg.saltCap - reduction);
  }
  const allowedSALT = Math.min(rawSALT, effectiveSaltCap);

  // 6. Federal Taxable Income & Net Tax
  const fedItemizedTotal = mortgage + allowedSALT + otherItem + fedCharity.allowed;
  const fedUsedItemized = fedItemizedTotal > fedCfg.stdDed;
  let fedDeduction = fedUsedItemized ? fedItemizedTotal : fedCfg.stdDed;
  // OBBBA (2026+): itemized deductions are cut by 2/37 of the lesser of the itemized total or
  // taxable income above the start of the 37% bracket, capping their benefit at 35%.
  let itemizedCapReduction = 0;
  if (obbbaActive && document.getElementById("obbbaItemizedCap").checked && fedUsedItemized) {
    const top37Start = fedCfg.brackets[fedCfg.brackets.length - 2][0];
    const excess37 = Math.max(0, fedAGI - fedItemizedTotal - top37Start);
    itemizedCapReduction = (2 / 37) * Math.min(fedItemizedTotal, excess37);
    fedDeduction = Math.max(fedCfg.stdDed, fedItemizedTotal - itemizedCapReduction);
  }
  const fedTaxable = Math.max(0, fedAGI - fedDeduction);
  const fedOrdinaryTaxable = Math.max(0, fedTaxable - ltcg);
  const fedBracketRes = calcProgressiveTax(fedOrdinaryTaxable, fedCfg.brackets);
  const fedTaxBeforeCredits = fedBracketRes.tax;
  const capitalTax = calcCapitalGainsTax(status, fedOrdinaryTaxable, Math.min(ltcg, fedTaxable));
  const niitThreshold = status === "mfj" ? 250000 : 200000;
  const niit = Math.min(ltcg, Math.max(0, fedAGI - niitThreshold)) * 0.038;
  const fedTax = Math.max(0, fedTaxBeforeCredits + capitalTax.tax + niit - credits.totalFedChildCredits);
  const ficaWages = Math.max(0, cashGross + stockComp + imputedIncome - otherPretax - depCareFSA);
  const payroll = calcPayroll(status, ficaWages, year);

  const totalTax = fedTax + caTax + payroll.total;
  const effRate = gross > 0 ? (totalTax / gross) * 100 : 0;

  // Baseline comparison (same inputs & kids, but $0 charity)
  const baseFedDed = Math.max(fedCfg.stdDed, mortgage + allowedSALT + otherItem);
  const baseFedTaxable = Math.max(0, fedAGI - baseFedDed);
  const baseFedOrdinary = Math.max(0, baseFedTaxable - ltcg);
  const baseFedTax = Math.max(0, calcProgressiveTax(baseFedOrdinary, fedCfg.brackets).tax
    + calcCapitalGainsTax(status, baseFedOrdinary, Math.min(ltcg, baseFedTaxable)).tax + niit - credits.totalFedChildCredits);
  const baseCaDed = Math.max(caCfg.stdDed, Math.max(0, (mortgage + propTax + dmvTax + otherItem) - caPhaseoutReduction));
  const baseCaTax = state === "CA"
    ? Math.max(0, calcProgressiveTax(Math.max(0, caAGI - baseCaDed), caCfg.brackets).tax - credits.caPersCredit - credits.totalCaChildCredits)
    : caTax;
  // Baseline is the same full calculation with no donations, so itemized-cap and phase-out effects match.
  const charityTaxSavings = dons.length > 0 ? calculate([], true).incomeTax - (fedTax + caTax) : 0;
  const totalCashOutlay = dons.reduce((sum, d) => sum + (d.amount || 0), 0);
  const totalFees = dons.reduce((sum, d) => sum + feeFor(d), 0);

  if (silent) {
    return {
      totalTax, incomeTax: fedTax + caTax, charityTaxSavings, totalCashOutlay, totalFees,
      generated: fedCharity.generated, fedAllowed: fedCharity.allowed, caAllowed: caCharity.allowed,
      carryforward: fedCharity.carryforward
    };
  }

  // Top Cards
  document.getElementById("summaryTitle").textContent = `${year} Tax Summary (After Credits)`;
  document.getElementById("stateTaxLabel").textContent = state === "CA" ? "California Net Tax" : `${state} Net Tax Estimate`;
  document.getElementById("totalTaxDisplay").textContent = fmt(totalTax);
  document.getElementById("effRateDisplay").textContent = `${effRate.toFixed(2)}% Effective Rate on Gross (incl. ${fmt(payroll.total)} payroll tax)`;
  document.getElementById("fedTaxDisplay").textContent = fmt(fedTax);
  document.getElementById("fedMargDisplay").textContent = `Marginal Bracket: ${(fedBracketRes.marginal * 100).toFixed(1)}%`;
  document.getElementById("caTaxDisplay").textContent = fmt(caTax);
  document.getElementById("caMargDisplay").textContent = `Marginal Bracket: ${(caMarginal * 100).toFixed(1)}%`;

  // Kids Note
  document.getElementById("kidsNote").innerHTML = `
    <strong>2026 Family Credits Applied:</strong>
    Federal Child/Dependent Credit = <strong>${fmt(credits.netFedCTC)}</strong>
    ${fedAGI > fedCfg.ctcPhaseoutStart && (kidsUnder17 + otherDeps) > 0 ? `(phased down above ${fmt(fedCfg.ctcPhaseoutStart)} AGI)` : ''},
    Federal Child Care Credit = <strong>${fmt(credits.fedCareCredit)}</strong>,
    CA Dependent Exemption Credit = <strong>${fmt(credits.caDepCredit)}</strong>.
  `;

  // SALT Note
  document.getElementById("saltNote").innerHTML = `
    <strong>Separate Deductions:</strong> Home Mortgage Interest (<strong>${fmt(mortgage)}</strong>) has no SALT cap.
    Uncapped SALT = <strong>${fmt(rawSALT)}</strong> (${usedSalesTax ? `Sales Tax ${fmt(salesTax)}` : `${usedPaidStateTax ? 'State Tax Paid' : 'Estimated State Tax'} ${fmt(usedPaidStateTax ? projStatePaid : caTax)} + SDI ${fmt(caSdi)} + Prior-Year ${fmt(priorYearStateTax)}`} + Property/DMV ${fmt(propTax + dmvTax)}),
    capped at <strong>${fmt(effectiveSaltCap)}</strong> &rarr; <strong>${fmt(allowedSALT)}</strong> deducted on Federal.
  `;

  const fedDue = fedTax - projFedPaid;
  const k401Limit = { "2024": 23000, "2025": 23500, "2026": 24500, "2027": 24500 }[year];
  document.getElementById("withholdNote").innerHTML =
    `Projected federal withholding <strong>${fmt(projFedPaid)}</strong> vs. estimated tax <strong>${fmt(fedTax)}</strong> &rarr; ` +
    `<strong>${fedDue > 0 ? fmt(fedDue) + " due" : fmt(-fedDue) + " refund"}</strong>.` +
    (stockComp > 0 && fedDue > 1000 ? " RSU/stock income is often withheld at a flat supplemental rate (commonly 22%), which can under-withhold at higher brackets; consider a Form W-4 adjustment or an estimated payment." : "") +
    (fedTax > 0 && projFedPaid < fedTax * 0.9 && fedDue > 1000 ? " Underpayment penalty risk: payments are below 90% of this year's estimated tax (safe harbor is also met with 100%/110% of prior-year tax)." : "") +
    (netCapital < 0 ? ` Net capital loss: ${fmt(capLossDeduction)} offsets ordinary income this year; ${fmt(capLossCarryforward)} carries forward.` : "") +
    (k401 > k401Limit ? ` <strong>401(k) entry exceeds the ${year} employee limit of ${fmt(k401Limit)}.</strong>` : "");

  // Main Table
  document.getElementById("breakdownBody").innerHTML = `
    <tr><td>Gross Income (Wages + Stock Comp + ESPP + Imputed)</td><td>${fmt(gross)}</td><td>${fmt(gross)}</td></tr>
    <tr><td>Net Capital Gain / (Allowed Loss)</td><td>${fmt(ltcg - capLossDeduction)}</td><td>${fmt(ltcg - capLossDeduction)}</td></tr>
    <tr><td>Pre-Tax Adjustments (401k / Sec 125 / FSA / HSA)</td><td>-${fmt(k401 + otherPretax + depCareFSA + hsa + aboveLineOther)}</td><td>-${fmt(k401 + otherPretax + depCareFSA + aboveLineOther)}</td></tr>
    <tr><td><strong>Adjusted Gross Income (AGI)</strong></td><td><strong>${fmt(fedAGI)}</strong></td><td><strong>${fmt(caAGI)}</strong></td></tr>
    <tr><td>Standard Deduction</td><td>${fmt(fedCfg.stdDed)}</td><td>${fmt(caCfg.stdDed)}</td></tr>
    <tr><td>Itemized: Home Mortgage Interest</td><td>${fmt(mortgage)}</td><td>${fmt(mortgage)}</td></tr>
    <tr><td>Itemized: SALT (Fed) / Property+DMV (CA)</td><td>${fmt(allowedSALT)}</td><td>${fmt(propTax + dmvTax)}</td></tr>
    <tr><td>Itemized: Allowed Charity / K-1</td><td>${fmt(fedCharity.allowed)}</td><td>${fmt(caCharity.allowed)}</td></tr>
    <tr>
      <td><strong>Deduction Applied</strong></td>
      <td><strong>${fmt(fedDeduction)}</strong> <span class="badge ${fedUsedItemized?'badge-green':'badge-amber'}">${fedUsedItemized?'Itemized':'Standard'}</span></td>
      <td><strong>${fmt(caDeduction)}</strong> <span class="badge ${caUsedItemized?'badge-green':'badge-amber'}">${caUsedItemized?'Itemized':'Standard'}</span></td>
    </tr>
    <tr><td><strong>Taxable Income</strong></td><td><strong>${fmt(fedTaxable)}</strong></td><td><strong>${fmt(caTaxable)}</strong></td></tr>
    <tr><td>Tax Before Credits</td><td>${fmt(fedTaxBeforeCredits)}</td><td>${fmt(state === "CA" ? caTaxBeforeCredits : caTax)}</td></tr>
    <tr><td>Capital Gains / NIIT</td><td>${fmt(capitalTax.tax + niit)}</td><td>$0</td></tr>
    <tr><td>Payroll Taxes (Social Security / Medicare)</td><td>${fmt(payroll.total)}</td><td>$0</td></tr>
    <tr><td>Less: Personal, Child &amp; Care Credits</td><td>-${fmt(credits.totalFedChildCredits)}</td><td>-${fmt(credits.caPersCredit + credits.totalCaChildCredits)}</td></tr>
    <tr class="highlight"><td>Net Estimated Tax</td><td>${fmt(fedTax)}</td><td>${fmt(caTax)}</td></tr>
    <tr><td>Less: Tax Paid YTD + Projected Remaining Withholding</td><td>-${fmt(projFedPaid)}</td><td>-${fmt(projStatePaid)}</td></tr>
    <tr class="highlight"><td>Estimated Balance Due / (Refund)</td><td>${fmt(fedTax - projFedPaid)}</td><td>${fmt(caTax - projStatePaid)}</td></tr>
  `;

  // Order Table
  const orderBody = document.getElementById("charityOrderBody");
  if (dons.length === 0) {
    orderBody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);">No charitable entries added.</td></tr>';
  } else {
    orderBody.innerHTML = dons.map((d, idx) => {
      const res = fedCharity.perItem[idx];
      const caRes = caCharity.perItem[idx];
      const label = d.name.trim() ? escHtml(d.name) : `Entry #${idx + 1}`;
      return `
        <tr>
          <td><strong>#${idx + 1}</strong> ${label}</td>
          <td>${fmt(res.generated)}</td>
          <td>${fmt(res.allowed)}</td>
          <td>${fmt(caRes.allowed)}</td>
          <td>${fmt(res.carryforward)}</td>
        </tr>
      `;
    }).join("") + `
      <tr class="highlight">
        <td>Total (${fmt(totalCashOutlay)} Cash)</td>
        <td>${fmt(fedCharity.generated)}</td>
        <td>${fmt(fedCharity.allowed)}</td>
        <td>${fmt(caCharity.allowed)}</td>
        <td>${fmt(fedCharity.carryforward)}</td>
      </tr>
    `;
  }

  const netArbitrage = charityTaxSavings - totalCashOutlay - totalFees;
  document.getElementById("strategyNote").innerHTML = dons.length === 0
    ? `Add charitable or K-1 contributions above to see your sequential AGI cap usage and net tax savings.`
    : `${summaryLabel ? `<strong>Summary basis:</strong> ${summaryLabel}. ` : ''}<strong>Charitable / K-1 Impact:</strong> ${fmt(totalCashOutlay)} contributed${totalFees > 0 ? ` plus ${fmt(totalFees)} in fees` : ""} generated <strong>${fmt(fedCharity.generated)}</strong> in deductions, cutting 2026 tax by <strong>${fmt(charityTaxSavings)}</strong> (${netArbitrage >= 0 ? `<span style="color:var(--green)">+${fmt(netArbitrage)} net cash-flow gain</span>` : `${fmt(netArbitrage)} net after-tax cost`}${fedCharity.carryforward > 0 ? `, plus ${fmt(fedCharity.carryforward)} in federal 5-yr carryforward` : ""}).`;
}

function collectScenario() {
  const inputs = {};
  document.querySelectorAll("input[id], select[id]").forEach(element => {
    if (element.type === "checkbox") inputs[element.id] = element.checked;
    else if (element.type !== "file") inputs[element.id] = element.value;
  });
  return { year: document.getElementById("taxYear").value, state: document.getElementById("state").value, inputs, donations };
}

function applyScenario(scenario) {
  if (scenario.inputs) {
    Object.entries(scenario.inputs).forEach(([id, value]) => {
      const element = document.getElementById(id);
      if (!element) return;
      if (element.type === "checkbox") element.checked = Boolean(value);
      else element.value = value;
    });
    desiredBasis = (scenario.inputs.summaryBasis) || "best";
  }
  if (scenario.year) document.getElementById("taxYear").value = scenario.year;
  if (scenario.state) document.getElementById("state").value = scenario.state;
  if (Array.isArray(scenario.donations)) {
    donations = scenario.donations;
    nextId = donations.reduce((max, d) => Math.max(max, Number(d.id) || 0), 0) + 1;
  }
  renderDonations();
  recalculate();
}

let saveTimer = null;
function scheduleSave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    fetch("/api/scenario", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(collectScenario()) })
      .catch(() => {});
  }, 400);
}

function exportScenario() {
  const scenario = collectScenario();
  const blob = new Blob([JSON.stringify(scenario, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `tax-plan-${scenario.year}-${scenario.state}.json`;
  anchor.click();
  URL.revokeObjectURL(url);
}

async function importScenario(file) {
  if (!file) return;
  try {
    applyScenario(JSON.parse(await file.text()));
  } catch (error) {
    alert(`Could not import scenario: ${error.message}`);
  }
}

async function syncRules() {
  try {
    const response = await fetch("/api/sync-rules");
    const result = await response.json();
    document.getElementById("rulesNote").textContent = result.message || "Tax rules cache updated.";
  } catch (error) {
    document.getElementById("rulesNote").textContent = "Could not update the local rules cache.";
  }
}

function computeCombos() {
  const total = Math.max(0, num("totalCharity"));
  const entries = donations.filter(d => (d.mult || 0) > 0);
  if (total <= 0 || entries.length === 0) return null;
  const userMax = Math.floor(num("maxCombo"));
  const maxSize = userMax >= 1 ? Math.min(userMax, entries.length) : (entries.length > 10 ? 3 : entries.length);
  const results = [];
  for (let mask = 1; mask < (1 << entries.length); mask++) {
    const picked = entries.filter((_, i) => mask & (1 << i));
    if (picked.length > maxSize) continue;
    // Split the budget in proportion to each entry's typed contribution (equal if none typed).
    const weightSum = picked.reduce((sum, d) => sum + Math.max(0, d.amount || 0), 0);
    const shares = picked.map(d => weightSum > 0 ? total * Math.max(0, d.amount || 0) / weightSum : total / picked.length);
    const scenario = picked.map((d, i) => ({ ...d, baseAmount: d.amount, amount: shares[i] }));
    const r = calculate(scenario, true);
    const back = picked.reduce((sum, d, i) => sum + shares[i] * Math.max(0, d.returnPct || 0) / 100, 0);
    results.push({
      label: picked.map(d => escHtml(d.name.trim() || "Entry")).join(" + "),
      split: picked.length === 1 ? fmt(total) : shares.map(fmt).join(" + "),
      back,
      scenario,
      key: picked.map(d => d.id).join(","),
      net: r.charityTaxSavings + back - r.totalCashOutlay - r.totalFees,
      ...r
    });
  }
  results.sort((a, b) => b.net - a.net);
  return { results, entries, total, maxSize };
}

function renderCombos() {
  const body = document.getElementById("comboBody");
  const note = document.getElementById("comboNote");
  const combos = computeCombos();
  if (!combos) {
    body.innerHTML = '<tr><td colspan="8" style="text-align:center;color:var(--muted);">Enter a total charitable budget and at least one entry with a multiplier.</td></tr>';
    note.innerHTML = "Enter a total budget (for example 50000) to compare every combination of your entries, ranked by net after-tax benefit.";
    return;
  }
  const { results, entries, total, maxSize } = combos;
  const sel = document.getElementById("summaryBasis");
  sel.innerHTML = '<option value="best">Best combination (auto)</option><option value="entered">Entries as entered above</option><option value="none">No charitable giving</option>' +
    results.map(r => `<option value="${r.key}">${r.label} (${r.split})</option>`).join("");
  sel.value = [...results.map(r => r.key), "best", "entered", "none"].includes(desiredBasis) ? desiredBasis : "best";
  const base = calculate([], true);
  const baseRow = `
    <tr>
      <td>No charitable giving (baseline)</td>
      <td>${fmt(0)}</td>
      <td>${fmt(base.incomeTax)}</td>
      <td>${fmt(0)}</td>
      <td>${fmt(0)}</td>
      <td>${fmt(0)}</td>
      <td>${fmt(0)}</td>
      <td>${fmt(0)}</td>
    </tr>`;
  body.innerHTML = baseRow + results.map((r, i) => `
    <tr class="${i === 0 ? "highlight" : ""}">
      <td>${i === 0 ? "&#9733; " : ""}${r.label}<br><span style="color:var(--muted);font-size:0.76rem">${r.split}</span></td>
      <td>${fmt(r.fedAllowed)}</td>
      <td>${fmt(r.incomeTax)}</td>
      <td>${fmt(r.charityTaxSavings)}</td>
      <td>${fmt(r.back)}</td>
      <td>${fmt(r.totalFees)}</td>
      <td>${fmt(r.carryforward)}</td>
      <td style="color:${r.net >= 0 ? "var(--green)" : "var(--red)"}">${fmt(r.net)}</td>
    </tr>`).join("");
  const best = results[0];
  const baseNote = ` Without any charitable giving your Fed + State tax would be <strong>${fmt(base.incomeTax)}</strong> (${fmt(base.totalTax)} including payroll tax).`;
  note.innerHTML = `<strong>Best:</strong> ${best.label} (${best.split}) &rarr; net benefit <strong>${fmt(best.net)}</strong> (tax saved ${fmt(best.charityTaxSavings)} + cash back ${fmt(best.back)} &minus; ${fmt(total)} contributed &minus; ${fmt(best.totalFees)} fees).` +
    ` ${baseNote} Net benefit excludes the value of carryforwards${best.carryforward > 0 ? ` (this combination leaves ${fmt(best.carryforward)} federal carryforward)` : ""}.` +
    (maxSize < entries.length ? ` Only combinations of up to ${maxSize} entries are shown.` : "");
}

function clearAll() {
  ["grossIncome", "k401", "otherPretax", "depCareFSA", "hsa", "aboveLineOther",
   "kidsUnder17", "otherDependents", "childCareExpenses", "kidsUnder6",
   "mortgageInterest", "propertyTax", "dmvTax", "otherItemized", "ltcg", "stockComp", "esppIncome", "imputedIncome",
   "federalTaxPaid", "stateTaxPaid", "remainingPeriods", "fedPerCheck", "statePerCheck",
   "caSdi", "priorYearStateTax", "salesTax", "totalCharity", "maxCombo"].forEach(id => {
    document.getElementById(id).value = "";
  });
  desiredBasis = "best";
  document.getElementById("obbbaCharityFloor").checked = true;
  document.getElementById("obbbaItemizedCap").checked = true;
  document.getElementById("taxYear").value = "2026";
  document.getElementById("state").value = "CA";
  donations = [];
  nextId = 1;
  renderDonations();
  recalculate();
}

function loadSample() {
  document.getElementById("filingStatus").value = "mfj";
  document.getElementById("grossIncome").value = 500000;
  document.getElementById("k401").value = 24000;
  document.getElementById("otherPretax").value = 6000;
  document.getElementById("depCareFSA").value = 7500;
  document.getElementById("hsa").value = 0;
  document.getElementById("aboveLineOther").value = 0;
  document.getElementById("kidsUnder17").value = 2;
  document.getElementById("otherDependents").value = 0;
  document.getElementById("childCareExpenses").value = 18000;
  document.getElementById("kidsUnder6").value = 1;
  document.getElementById("mortgageInterest").value = 35000;
  document.getElementById("propertyTax").value = 10000;
  document.getElementById("dmvTax").value = 500;
  document.getElementById("otherItemized").value = 0;
  ["ltcg", "stockComp", "esppIncome", "imputedIncome", "caSdi", "priorYearStateTax", "salesTax",
   "remainingPeriods", "fedPerCheck", "statePerCheck"].forEach(id => { document.getElementById(id).value = 0; });
  document.getElementById("federalTaxPaid").value = 0;
  document.getElementById("stateTaxPaid").value = 0;
  donations = [
    { id: 1, name: "K-1 Strategy #1", amount: 25000, mult: 5.0, fedPct: 0.30, caPct: 0.30 },
    { id: 2, name: "K-1 Strategy #2", amount: 25000, mult: 2.49, fedPct: 0.50, caPct: 0.50 }
  ];
  nextId = 3;
  renderDonations();
  recalculate();
}

const baseRecalculate = recalculate;
let autosaveEnabled = false;
recalculate = function () {
  baseRecalculate();
  renderCombos();
  if (autosaveEnabled) scheduleSave();
};

renderDonations();
recalculate();
fetch("/api/scenario")
  .then(r => r.json())
  .then(saved => { if (saved && saved.inputs) applyScenario(saved); })
  .catch(() => {})
  .finally(() => { autosaveEnabled = true; });
</script>
</body>
</html>
"""
HTML_PAGE = HTML_TEMPLATE


class TaxUIHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _is_local_request(self):
        allowed_hosts = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
        if self.headers.get("Host") not in allowed_hosts:
            return False
        origin = self.headers.get("Origin")
        return origin is None or origin in {f"http://{h}" for h in allowed_hosts}

    def do_POST(self):
        if self.path != "/api/scenario" or not self._is_local_request():
            self.send_error(403 if self.path == "/api/scenario" else 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_BODY:
                raise ValueError("bad length")
            scenario = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(scenario, dict):
                raise ValueError("not an object")
        except (ValueError, UnicodeDecodeError):
            self._send_json({"status": "error"}, 400)
            return
        DATA_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        tmp = SCENARIO_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(scenario), encoding="utf-8")
        tmp.chmod(0o600)
        tmp.replace(SCENARIO_FILE)
        self._send_json({"status": "saved"})

    def do_GET(self):
        if self.path == "/api/scenario":
            if not self._is_local_request():
                self.send_error(403)
                return
            try:
                self._send_json(json.loads(SCENARIO_FILE.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                self._send_json({})
            return
        if self.path == "/api/sync-rules":
            payload = {
                "status": "offline",
                "message": "Rules cached locally for offline fallback; no external rule feed was configured.",
                "cachePath": str(RULE_CACHE),
            }
            RULE_CACHE.parent.mkdir(parents=True, exist_ok=True)
            RULE_CACHE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_HEAD(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.end_headers()

    def log_message(self, format, *args):
        pass


def open_browser():
    time.sleep(0.5)
    webbrowser.open(f"http://127.0.0.1:{PORT}")


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), TaxUIHandler) as httpd:
        print(f"Tax Strategy Planner running at http://127.0.0.1:{PORT}")
        print("Press Ctrl+C to stop the server.")
        threading.Thread(target=open_browser, daemon=True).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
