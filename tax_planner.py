#!/usr/bin/env python3
import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8767

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>2026 Federal + California Tax &amp; K-1 Charitable Planner (v3)</title>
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
    grid-template-columns: 32px 1.35fr 0.95fr 0.8fr 1fr 1fr auto; gap: 8px; align-items: end;
  }
  @media (max-width: 820px) { .donation-row { grid-template-columns: 1fr 1fr; } }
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
  .empty-state { text-align: center; color: var(--muted); font-size: 0.85rem; padding: 14px; border: 1px dashed var(--border); border-radius: 8px; }
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>2026 Federal + California Tax &amp; K-1 Charitable Planner (v3)</h1>
      <div class="subtitle">Includes Kids/Dependents, Child Care, 529, Student Loan/Auto Interest, SALT Cap, &amp; Ordered K-1 Deductions</div>
    </div>
    <div class="preset-bar">
      <button class="preset-btn" onclick="loadSample()">Fill Sample ($500k + 2 Kids)</button>
      <button class="preset-btn" onclick="clearAll()">Clear All</button>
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
            <select id="state" disabled>
              <option value="CA" selected>California (CA)</option>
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
        </div>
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
        <div class="note-box">
          <strong>Order &amp; Caps:</strong> Entries are deducted strictly from <strong>#1 down to #N</strong> against your annual AGI percentage limits (e.g., 60% cash, 50%, 30% property/K-1, or 20%). Anything exceeding the current year's AGI limit carries forward for 5 years.
        </div>
      </div>
    </div>

    <!-- RIGHT COLUMN -->
    <div>
      <div class="card">
        <h2>2026 Tax Summary (After Credits)</h2>
        <div class="summary-cards">
          <div class="stat">
            <div class="label">Total Fed + CA Tax</div>
            <div class="val" id="totalTaxDisplay">$0</div>
            <div class="sub" id="effRateDisplay">0.00% Effective Rate</div>
          </div>
          <div class="stat">
            <div class="label">Federal Net Tax</div>
            <div class="val" id="fedTaxDisplay">$0</div>
            <div class="sub" id="fedMargDisplay">Marginal: 0%</div>
          </div>
          <div class="stat">
            <div class="label">California Net Tax</div>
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
let nextId = 1;

function num(id) {
  const v = parseFloat(document.getElementById(id).value);
  return isNaN(v) ? 0 : v;
}

function fmt(n) {
  return (n < 0 ? "-$" : "$") + Math.round(Math.abs(n)).toLocaleString("en-US");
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
        <input type="text" value="${d.name}" placeholder="e.g., K-1 / Charity" oninput="updateDonation(${d.id}, 'name', this.value)" />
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
      <div>
        <button class="btn btn-danger" onclick="removeDonation(${d.id})" title="Remove">X</button>
      </div>
    `;
    container.appendChild(row);
  });
}

function addDonationRow() {
  donations.push({ id: nextId++, name: "", amount: 0, mult: 1.0, fedPct: 0.30, caPct: 0.30 });
  renderDonations();
  recalculate();
}

function removeDonation(id) {
  donations = donations.filter(d => d.id !== id);
  renderDonations();
  recalculate();
}

function updateDonation(id, field, val) {
  const item = donations.find(d => d.id === id);
  if (item) item[field] = val;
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
  const status = document.getElementById("filingStatus").value;
  const gross = num("grossIncome");
  const k401 = num("k401");
  const otherPretax = num("otherPretax");
  const depCareFSA = num("depCareFSA");
  const hsa = num("hsa");
  const aboveLineOther = num("aboveLineOther");

  const kidsUnder17 = Math.max(0, Math.floor(num("kidsUnder17")));
  const otherDeps = Math.max(0, Math.floor(num("otherDependents")));
  const childCareExp = num("childCareExpenses");
  const kidsUnder6 = Math.max(0, Math.floor(num("kidsUnder6")));

  const mortgage = num("mortgageInterest");
  const propTax = num("propertyTax");
  const dmvTax = num("dmvTax");
  const otherItem = num("otherItemized");

  const fedCfg = TAX_2026.federal[status];
  const caCfg = TAX_2026.ca[status];

  // 1. AGI (CA conforms to 401k, Sec 125, Dep Care FSA up to $7.5k, student loan; does NOT conform to HSA)
  const fedAGI = Math.max(0, gross - k401 - otherPretax - depCareFSA - hsa - aboveLineOther);
  const caAGI = Math.max(0, gross - k401 - otherPretax - depCareFSA - aboveLineOther);

  // 2. Kids & Dependent Credits
  const credits = calcChildCredits(status, fedAGI, caAGI, kidsUnder17, otherDeps, childCareExp, depCareFSA, kidsUnder6);

  // 3. Charitable Deductions (Strict Sequential Order)
  const fedCharity = applyCharityOrdered(fedAGI, donations, "fedPct", 0.60);
  const caCharity = applyCharityOrdered(caAGI, donations, "caPct", 0.50);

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
  const caTax = Math.max(0, caTaxBeforeCredits - credits.caPersCredit - credits.totalCaChildCredits);
  const caMarginal = caBracketRes.marginal + (caTaxable > caCfg.bhsaThreshold ? 0.01 : 0);

  // 5. Federal SALT Cap Auto-Detection (2026 OBBBA rules)
  const rawSALT = caTax + propTax + dmvTax;
  let effectiveSaltCap = fedCfg.saltCap;
  if (fedAGI > fedCfg.saltPhaseoutStart) {
    const reduction = (fedAGI - fedCfg.saltPhaseoutStart) * fedCfg.saltPhaseoutRate;
    effectiveSaltCap = Math.max(fedCfg.saltFloor, fedCfg.saltCap - reduction);
  }
  const allowedSALT = Math.min(rawSALT, effectiveSaltCap);

  // 6. Federal Taxable Income & Net Tax
  const fedItemizedTotal = mortgage + allowedSALT + otherItem + fedCharity.allowed;
  const fedUsedItemized = fedItemizedTotal > fedCfg.stdDed;
  const fedDeduction = fedUsedItemized ? fedItemizedTotal : fedCfg.stdDed;
  const fedTaxable = Math.max(0, fedAGI - fedDeduction);
  const fedBracketRes = calcProgressiveTax(fedTaxable, fedCfg.brackets);
  const fedTaxBeforeCredits = fedBracketRes.tax;
  const fedTax = Math.max(0, fedTaxBeforeCredits - credits.totalFedChildCredits);

  const totalTax = fedTax + caTax;
  const effRate = gross > 0 ? (totalTax / gross) * 100 : 0;

  // Baseline comparison (same inputs & kids, but $0 charity)
  const baseFedDed = Math.max(fedCfg.stdDed, mortgage + allowedSALT + otherItem);
  const baseFedTax = Math.max(0, calcProgressiveTax(Math.max(0, fedAGI - baseFedDed), fedCfg.brackets).tax - credits.totalFedChildCredits);
  const baseCaDed = Math.max(caCfg.stdDed, Math.max(0, (mortgage + propTax + dmvTax + otherItem) - caPhaseoutReduction));
  const baseCaTax = Math.max(0, calcProgressiveTax(Math.max(0, caAGI - baseCaDed), caCfg.brackets).tax - credits.caPersCredit - credits.totalCaChildCredits);
  const charityTaxSavings = (baseFedTax + baseCaTax) - totalTax;
  const totalCashOutlay = donations.reduce((s, d) => s + (d.amount || 0), 0);

  // Top Cards
  document.getElementById("totalTaxDisplay").textContent = fmt(totalTax);
  document.getElementById("effRateDisplay").textContent = `${effRate.toFixed(2)}% Effective Rate on Gross`;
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
    Uncapped SALT = <strong>${fmt(rawSALT)}</strong> (CA Tax ${fmt(caTax)} + Property/DMV ${fmt(propTax + dmvTax)}),
    capped at <strong>${fmt(effectiveSaltCap)}</strong> &rarr; <strong>${fmt(allowedSALT)}</strong> deducted on Federal.
  `;

  // Main Table
  document.getElementById("breakdownBody").innerHTML = `
    <tr><td>Gross Income</td><td>${fmt(gross)}</td><td>${fmt(gross)}</td></tr>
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
    <tr><td>Tax Before Credits</td><td>${fmt(fedTaxBeforeCredits)}</td><td>${fmt(caTaxBeforeCredits)}</td></tr>
    <tr><td>Less: Personal, Child &amp; Care Credits</td><td>-${fmt(credits.totalFedChildCredits)}</td><td>-${fmt(credits.caPersCredit + credits.totalCaChildCredits)}</td></tr>
    <tr class="highlight"><td>Net Estimated Income Tax</td><td>${fmt(fedTax)}</td><td>${fmt(caTax)}</td></tr>
  `;

  // Order Table
  const orderBody = document.getElementById("charityOrderBody");
  if (donations.length === 0) {
    orderBody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);">No charitable entries added.</td></tr>';
  } else {
    orderBody.innerHTML = donations.map((d, idx) => {
      const res = fedCharity.perItem[idx];
      const caRes = caCharity.perItem[idx];
      const label = d.name.trim() ? d.name : `Entry #${idx + 1}`;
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

  const netArbitrage = charityTaxSavings - totalCashOutlay;
  document.getElementById("strategyNote").innerHTML = donations.length === 0
    ? `Add charitable or K-1 contributions above to see your sequential AGI cap usage and net tax savings.`
    : `<strong>Charitable / K-1 Impact:</strong> ${fmt(totalCashOutlay)} contributed generated <strong>${fmt(fedCharity.generated)}</strong> in deductions, cutting 2026 tax by <strong>${fmt(charityTaxSavings)}</strong> (${netArbitrage >= 0 ? `<span style="color:var(--green)">+${fmt(netArbitrage)} net cash-flow gain</span>` : `${fmt(netArbitrage)} net after-tax cost`}${fedCharity.carryforward > 0 ? `, plus ${fmt(fedCharity.carryforward)} in federal 5-yr carryforward` : ""}).`;
}

function clearAll() {
  ["grossIncome", "k401", "otherPretax", "depCareFSA", "hsa", "aboveLineOther",
   "kidsUnder17", "otherDependents", "childCareExpenses", "kidsUnder6",
   "mortgageInterest", "propertyTax", "dmvTax", "otherItemized"].forEach(id => {
    document.getElementById(id).value = "";
  });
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
  donations = [
    { id: 1, name: "K-1 Strategy #1", amount: 25000, mult: 5.0, fedPct: 0.30, caPct: 0.30 },
    { id: 2, name: "K-1 Strategy #2", amount: 25000, mult: 2.49, fedPct: 0.50, caPct: 0.50 }
  ];
  nextId = 3;
  renderDonations();
  recalculate();
}

renderDonations();
recalculate();
</" + "script>
</body>
</html>
"""

HTML_PAGE = HTML_TEMPLATE.replace('</" + "script>', '</script>')


class TaxUIHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def log_message(self, format, *args):
        pass


def open_browser():
    time.sleep(0.5)
    webbrowser.open(f"http://127.0.0.1:{PORT}")


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), TaxUIHandler) as httpd:
        print(f"2026 Tax & K-1 Planner (v3) running at http://127.0.0.1:{PORT}")
        print("Press Ctrl+C to stop the server.")
        threading.Thread(target=open_browser, daemon=True).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
