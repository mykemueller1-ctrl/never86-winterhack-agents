"""
Never86'd Action Shift — Holiday Rush Agentverse Command Hub (Demo & Orchestrator)
AgentVerse Winterhack (Christmas Edition) — Track: Build a Startup

Combines our 3 Fetch.ai uAgents + 1 Finch Skill with 3+ Marketplace Partner Creations:
1. @dbakhru — Current Weather Data (agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat) & Runware Avatar Maker
2. @tasos — Agentverse Call Adapter (Fetch.ai ChatMessage orchestration bridge)
3. @sharanya36 — Roamie Local Event/Diner Flow & Agent Seller Audit (ASI:One keyword optimization)
4. @jyeh2 — Audition Elf (agent1qgm0l02dd0tka737ad7gt3qamveyfdl5k0e2tzcf4hr7xqtnk9we260juph)
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from agents.plate_cost_agent import format_plate_cost_reply
from agents.invoice_audit_agent import format_invoice_audit_reply
from agents.shift_coach_agent import fetch_live_metar, format_shift_coach_reply
from never86_core import audit_vendor_invoice, coach_holiday_shift, parse_and_cost_plate

CLOUD_PLATE_ADDRESS = "agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw"
CLOUD_INVOICE_ADDRESS = "agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2"
CLOUD_SHIFT_ADDRESS = "agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9"

app = FastAPI(title="Never86'd Action Shift — AgentVerse Winterhack Suite", version="1.0.0")


class RunAllRequest(BaseModel):
    dish_prompt: str = (
        "14-in Holiday Hot Honey Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, "
        "7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, 1oz hot honey $0.48, menu price $16.50"
    )
    invoice_prompt: str = (
        "Whole-milk mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; "
        "Cup-and-char pepperoni billed 3 cases delivered 2 @ $68.00"
    )
    shift_prompt: str = "Friday rush sales $4,200, POS punch wages $1,340 in Fort Dodge"
    airport_icao: str = "KFOD"


@app.get("/api/agents")
def list_agents() -> dict:
    return {
        "project": "Never86'd Action Shift — Holiday Rush Kitchen Profit Agents",
        "track": "Build a Startup",
        "live_product_url": "https://app.never86.app/try",
        "our_fetch_uagents": [
            {
                "name": "Action Shift Plate and Recipe Coster",
                "address": CLOUD_PLATE_ADDRESS,
                "playground_url": f"https://agentverse.ai/agents/details/{CLOUD_PLATE_ADDRESS}/playground/chat",
                "protocol": "Fetch.ai Agent Chat Protocol (ASI:One)",
                "marketplace_price_credits": 0,
            },
            {
                "name": "Action Shift Vendor Invoice Auditor",
                "address": CLOUD_INVOICE_ADDRESS,
                "playground_url": f"https://agentverse.ai/agents/details/{CLOUD_INVOICE_ADDRESS}/playground/chat",
                "protocol": "Fetch.ai Agent Chat Protocol (ASI:One)",
                "marketplace_price_credits": 2,
            },
            {
                "name": "Action Shift Holiday Weather and Labor Coach",
                "address": CLOUD_SHIFT_ADDRESS,
                "playground_url": f"https://agentverse.ai/agents/details/{CLOUD_SHIFT_ADDRESS}/playground/chat",
                "protocol": "Fetch.ai Agent Chat Protocol (ASI:One)",
                "marketplace_price_credits": 3,
            },
        ],
        "our_finch_skill": {
            "name": "Invoice & Shrinkflation Math Auditor Skill",
            "path": "skills/invoice_shrinkflation_auditor/SKILL.md",
            "marketplace_price_credits": 1,
        },
        "bought_partner_creations": [
            {
                "seller": "@dbakhru",
                "listing": "Current Weather Data (NOAA METAR) + Runware Agent Avatar Maker",
                "address": "agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat",
                "role": "Feeds live airport storm/wind conditions into tonight's dine-in vs. delivery staffing cut & creates Runware agent avatars.",
            },
            {
                "seller": "@tasos",
                "listing": "Agentverse Call Adapter + Final Project Composer",
                "role": "Provides non-deadlocking Python ChatMessage dispatch across our 3 uAgents and partner Agentverse addresses.",
            },
            {
                "seller": "@sharanya36",
                "listing": "Agent Seller Audit + Roamie Local Itinerary Flow",
                "role": "Audits ASI:One discovery keywords across all 3 listings and models holiday group dining traffic.",
            },
            {
                "seller": "@jyeh2",
                "listing": "Audition Elf Multi-Agent Benchmark",
                "address": "agent1qgm0l02dd0tka737ad7gt3qamveyfdl5k0e2tzcf4hr7xqtnk9we260juph",
                "role": "Benchmarks Crewbase marketplace agent responses in parallel without wasting credits.",
            },
        ],
    }


@app.post("/api/run-shift-brief")
def run_shift_brief(req: RunAllRequest) -> dict:
    plate = parse_and_cost_plate(req.dish_prompt)
    invoice = audit_vendor_invoice(req.invoice_prompt)
    live_wx, _ = fetch_live_metar(req.airport_icao.strip().upper() or "KSFO")
    live_wx = live_wx or "No live weather observation was available for this airport."
    shift = coach_holiday_shift(
        req.shift_prompt,
        weather_summary=live_wx,
        weather_source_credit="Current Weather Data by @dbakhru (agent1qtlvx3jd524m... / NOAA METAR)",
    )
    total_tonight_impact = round(
        invoice["immediate_credit_recoverable_usd"]
        + max(48.0, round(shift["excess_loaded_payroll_vs_30pct_usd"] * 0.45, 2)),
        2,
    )
    return {
        "agents": {
            "plate_coster_address": CLOUD_PLATE_ADDRESS,
            "invoice_auditor_address": CLOUD_INVOICE_ADDRESS,
            "shift_coach_address": CLOUD_SHIFT_ADDRESS,
        },
        "plate_result": plate,
        "plate_chat_markdown": format_plate_cost_reply(req.dish_prompt),
        "invoice_result": invoice,
        "invoice_chat_markdown": format_invoice_audit_reply(req.invoice_prompt),
        "shift_result": shift,
        "shift_chat_markdown": format_shift_coach_reply(req.shift_prompt),
        "combined_holiday_rush_recovery_tonight_usd": total_tonight_impact,
    }


@app.get("/submit-helper", response_class=HTMLResponse)
def submit_helper() -> str:
    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><title>1-Click Winterhack Final Submit Helper</title>
<style>
body{font-family:system-ui,sans-serif;background:#F6F2EA;color:#1A2420;max-width:900px;margin:20px auto;padding:0 18px}
.box{background:#fff;border:1px solid #DFD8CA;border-radius:10px;padding:12px 14px;margin-bottom:10px}
.lbl{font-weight:800;color:#113B2B;font-size:13px;margin-bottom:4px}
.val{font-family:monospace;font-size:12.5px;background:#F0ECE3;padding:7px;border-radius:6px;word-break:break-all}
button{background:#B95D10;color:#fff;border:0;border-radius:6px;padding:6px 12px;font-weight:700;cursor:pointer;margin-top:6px}
a.big{display:inline-block;background:#113B2B;color:#fff;padding:10px 16px;border-radius:8px;text-decoration:none;font-weight:800;margin-right:10px;margin-bottom:12px}
</style></head><body>
<h2 style="color:#113B2B;margin-bottom:8px">Winterhack Final Submit Card (Cutoff: 8:00 PM Central)</h2>
<a class="big" href="https://hackathons.crewbasecollective.com/h/14/submit" target="_blank">1. Open /h/14/submit &rarr;</a>
<a class="big" style="background:#B95D10" href="https://hackathons.crewbasecollective.com/marketplace" target="_blank">2. Approve Buyers on Marketplace &rarr;</a>
<div class="box"><div class="lbl">Project name</div><div class="val" id="f1">Never86'd Action Shift — Holiday Rush Kitchen Profit Agents</div><button onclick="navigator.clipboard.writeText(document.getElementById('f1').textContent)">Copy</button></div>
<div class="box"><div class="lbl">Short description (includes all 3 Fetch.ai uAgent addresses)</div><div class="val" id="f2">3 24/7 Cloud-Hosted Fetch.ai uAgents + reusable Shrinkflation Skill built by a 3rd-gen restaurant owner (app.never86.app/try): @action-shift-plate-coster (agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw), @action-shift-invoice-auditor (agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2), and @action-shift-weather-coach (agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9) calling @dbakhru's Weather & Runware agents via @tasos's A2A Call Adapter + @jyeh2's Audition Elf.</div><button onclick="navigator.clipboard.writeText(document.getElementById('f2').textContent)">Copy</button></div>
<div class="box"><div class="lbl">Demo video link (2m12s 1080p Real-Voice Split-Screen MP4)</div><div class="val" id="f3">https://github.com/mykemueller1-ctrl/never86-winterhack-agents/releases/download/v1.0.0/Never86-Winterhack-Demo.mp4</div><button onclick="navigator.clipboard.writeText(document.getElementById('f3').textContent)">Copy</button></div>
<div class="box"><div class="lbl">Git repository link</div><div class="val" id="f4">https://github.com/mykemueller1-ctrl/never86-winterhack-agents</div><button onclick="navigator.clipboard.writeText(document.getElementById('f4').textContent)">Copy</button></div>
<div class="box"><div class="lbl">Live app URL</div><div class="val" id="f5">https://app.never86.app/try</div><button onclick="navigator.clipboard.writeText(document.getElementById('f5').textContent)">Copy</button></div>
<div class="box"><div class="lbl">Track &amp; Sponsors</div><div class="val">Track: Build a Startup  |  Sponsors: Fetch AI, Runware, Finch  |  Check all 4 Bought items (@dbakhru x2, @tasos, @jyeh2) + all 4 of our Action Shift listings</div></div>
</body></html>"""


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Never86'd Action Shift — AgentVerse Winterhack Command Hub</title>
  <style>
    :root {{
      --bg: #F6F2EA;
      --card: #FFFFFF;
      --emerald: #113B2B;
      --emerald-soft: #1B5640;
      --brass: #B95D10;
      --ink: #1A2420;
      --muted: #5A6660;
      --border: #DFD8CA;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg); color: var(--ink); line-height: 1.45;
    }}
    header {{
      background: var(--emerald); color: #fff; padding: 22px 28px;
      border-bottom: 4px solid var(--brass);
    }}
    .wrap {{ max-width: 1180px; margin: 0 auto; }}
    .badge-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }}
    .pill {{
      background: rgba(255,255,255,0.14); padding: 4px 10px; border-radius: 999px;
      font-size: 12px; font-weight: 600; letter-spacing: 0.02em;
    }}
    .pill.brass {{ background: var(--brass); color: #fff; }}
    h1 {{ margin: 4px 0 6px; font-size: 26px; }}
    .sub {{ margin: 0; color: #D7E5DE; font-size: 14px; }}
    main {{ padding: 22px 28px 44px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; margin-top: 16px; }}
    .card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 12px;
      padding: 16px 18px; box-shadow: 0 2px 6px rgba(17,59,43,0.05);
    }}
    .card h3 {{ margin: 0 0 6px; color: var(--emerald); font-size: 17px; }}
    .addr {{
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 11px;
      background: #F0ECE3; padding: 4px 7px; border-radius: 6px; word-break: break-all; color: #2E3D36;
    }}
    label {{ display: block; font-size: 12px; font-weight: 700; color: var(--emerald); margin: 10px 0 4px; }}
    textarea, input {{
      width: 100%; border: 1px solid var(--border); border-radius: 8px; padding: 9px 10px;
      font-size: 13px; font-family: inherit; background: #FFFEFC;
    }}
    textarea {{ min-height: 68px; resize: vertical; }}
    .btn-bar {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin-top: 16px; }}
    button {{
      background: var(--brass); color: #fff; border: none; border-radius: 9px;
      padding: 12px 20px; font-size: 15px; font-weight: 700; cursor: pointer;
    }}
    button:hover {{ filter: brightness(1.06); }}
    .cta-link {{
      color: var(--emerald); font-weight: 700; text-decoration: none; font-size: 14px;
    }}
    .banner-impact {{
      margin-top: 18px; background: #EAF3EE; border-left: 5px solid var(--emerald);
      padding: 14px 18px; border-radius: 10px; display: flex; justify-content: space-between;
      align-items: center; flex-wrap: wrap; gap: 10px;
    }}
    .big-num {{ font-size: 26px; font-weight: 800; color: var(--emerald); }}
    .move-box {{
      margin-top: 10px; background: #FFF7EE; border-left: 4px solid var(--brass);
      padding: 9px 11px; border-radius: 6px; font-size: 13px; font-weight: 600;
    }}
    .partners {{ margin-top: 22px; }}
    .partner-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; margin-top: 10px; }}
    .p-card {{ background: #fff; border: 1px dashed var(--emerald-soft); border-radius: 10px; padding: 12px; font-size: 13px; }}
    .kv {{ font-size: 13px; margin: 5px 0; }}
  </style>
</head>
<body>
  <header>
    <div class="wrap">
      <div class="badge-row">
        <span class="pill brass">AgentVerse Winterhack · Christmas Edition</span>
        <span class="pill">Track: Build a Startup</span>
        <span class="pill">3 Fetch.ai uAgents + ASI:One Chat Protocol</span>
        <span class="pill">1 Finch Skill</span>
        <span class="pill">3+ Partner Marketplace Integrations</span>
      </div>
      <h1>Never86'd Action Shift — Holiday Rush Kitchen Profit Agents</h1>
      <p class="sub">Built by a 3rd-generation working restaurant owner (Community Tap &amp; Pizza, Fort Dodge, IA) · Live product: <a style="color:#FFD59E" href="https://app.never86.app/try" target="_blank">app.never86.app/try</a></p>
    </div>
  </header>
  <main class="wrap">
    <div class="grid-3">
      <div class="card">
        <h3>1. Plate &amp; Recipe Coster uAgent</h3>
        <div class="addr"><a href="https://agentverse.ai/agents/details/{CLOUD_PLATE_ADDRESS}/playground/chat" target="_blank">{CLOUD_PLATE_ADDRESS}</a></div>
        <label>Dish Ingredients &amp; Menu Price</label>
        <textarea id="dishInput">14-in Holiday Hot Honey Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, 1oz hot honey $0.48, menu price $16.50</textarea>
        <div id="plateOut" class="kv"></div>
      </div>

      <div class="card">
        <h3>2. Vendor Invoice &amp; Shrinkflation uAgent</h3>
        <div class="addr"><a href="https://agentverse.ai/agents/details/{CLOUD_INVOICE_ADDRESS}/playground/chat" target="_blank">{CLOUD_INVOICE_ADDRESS}</a></div>
        <label>Distributor Delivery Lines (Case vs. Lb &amp; Shortages)</label>
        <textarea id="invInput">Whole-milk mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; Cup-and-char pepperoni billed 3 cases delivered 2 @ $68.00</textarea>
        <div id="invOut" class="kv"></div>
      </div>

      <div class="card">
        <h3>3. Holiday Rush Weather &amp; Labor Coach uAgent</h3>
        <div class="addr"><a href="https://agentverse.ai/agents/details/{CLOUD_SHIFT_ADDRESS}/playground/chat" target="_blank">{CLOUD_SHIFT_ADDRESS}</a></div>
        <label>Shift Pace + Airport Weather Code (KFOD / KSFO / KORD)</label>
        <textarea id="shiftInput">Friday rush sales $4,200, POS punch wages $1,340 in Fort Dodge</textarea>
        <input id="icaoInput" value="KFOD" placeholder="Airport ICAO (e.g. KSFO or KFOD)" style="margin-top:6px" />
        <div id="shiftOut" class="kv"></div>
      </div>
    </div>

    <div class="btn-bar">
      <button onclick="runBrief()">Run Multi-Agent Holiday Shift Audit</button>
      <a class="cta-link" href="https://app.never86.app/try/recipe" target="_blank">Open Live Action Shift Recipe Cards &rarr;</a>
      <a class="cta-link" href="/api/agents" target="_blank">View JSON Manifest &amp; Agent Addresses &rarr;</a>
    </div>

    <div id="summaryBanner" class="banner-impact" style="display:none">
      <div>
        <div style="font-size:12px;font-weight:700;color:var(--emerald);text-transform:uppercase">Modeled Example Only (Potential Credit + Est. Labor)</div>
        <div id="totalUsd" class="big-num">$0.00</div>
        <div style="font-size:12px;color:var(--muted)">Not confirmed cash savings · Potential shortage credit to request · Labor portion estimated (+14% load)</div>
      </div>
      <div id="supplierDraft" style="max-width:560px;font-size:12.5px;background:#fff;padding:10px 12px;border-radius:8px;border:1px solid var(--border)"></div>
    </div>

    <section class="partners">
      <h3 style="color:var(--emerald);margin-bottom:4px">Crewbase Marketplace Creations Bought &amp; Wired Together</h3>
      <div class="partner-grid">
        <div class="p-card"><strong>@dbakhru</strong> · <em>Current Weather Data (NOAA METAR) &amp; Runware Avatar Maker</em><br/>Feeds live airport storm/wind conditions into our Closing-Shift Labor Coach to rebalance dine-in vs. delivery staffing, plus Runware icons for ASI:One.</div>
        <div class="p-card"><strong>@tasos</strong> · <em>Agentverse Call Adapter &amp; Final Project Composer</em><br/>Powers clean Python <code>ChatMessage</code> agent-to-agent calls without handler deadlocks and verifies multi-seller compliance.</div>
        <div class="p-card"><strong>@sharanya36</strong> · <em>Agent Seller Audit &amp; Roamie Itinerary Flow</em><br/>Optimizes ASI:One discovery keywords on our 3 published uAgents and models local holiday dining group demand.</div>
        <div class="p-card"><strong>@jyeh2</strong> · <em>Audition Elf Multi-Agent Benchmark</em><br/>Benchmarks marketplace agents in parallel before spending team credits.</div>
      </div>
    </section>
  </main>

  <script>
    async function runBrief() {{
      const res = await fetch('/api/run-shift-brief', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{
          dish_prompt: document.getElementById('dishInput').value,
          invoice_prompt: document.getElementById('invInput').value,
          shift_prompt: document.getElementById('shiftInput').value,
          airport_icao: document.getElementById('icaoInput').value
        }})
      }});
      const data = await res.json();
      const p = data.plate_result;
      const inv = data.invoice_result;
      const s = data.shift_result;

      document.getElementById('plateOut').innerHTML = `
        <hr style="border:0;border-top:1px solid #eee;margin:10px 0"/>
        <div><strong>Loaded Plate Cost:</strong> $${{p.loaded_plate_cost.toFixed(2)}} (#1 driver: ${{p.top_cost_driver.name}} @ $${{p.top_cost_driver.cost.toFixed(2)}})</div>
        <div><strong>30% / 28% Menu Price:</strong> $${{p.target_menu_price_30pct.toFixed(2)}} / $${{p.target_menu_price_28pct.toFixed(2)}}</div>
        <div class="move-box">${{p.one_next_move}}</div>
      `;

      const f0 = inv.findings[0] || {{}};
      document.getElementById('invOut').innerHTML = `
        <hr style="border:0;border-top:1px solid #eee;margin:10px 0"/>
        <div><strong>Potential Shortage Credit to Request:</strong> $${{inv.immediate_credit_recoverable_usd.toFixed(2)}}</div>
        <div><strong>Unit Price Drift:</strong> ${{f0.true_unit_change_pct !== undefined ? f0.true_unit_change_pct + '% (' + (f0.exceeds_5pct_gate ? 'OVER 5% GATE' : 'OK') + ')' : 'Checked'}}</div>
        <div class="move-box">${{inv.one_next_move}}</div>
      `;

      document.getElementById('shiftOut').innerHTML = `
        <hr style="border:0;border-top:1px solid #eee;margin:10px 0"/>
        <div><strong>Weather (@dbakhru / METAR):</strong> ${{s.weather_signal}}</div>
        <div><strong>POS Punch vs. Loaded (+14%):</strong> $${{s.pos_punch_wages_usd.toFixed(0)}} (${{s.pos_punch_labor_pct}}%) != $${{s.estimated_loaded_payroll_usd.toFixed(0)}} (${{s.estimated_loaded_labor_pct}}%)</div>
        <div class="move-box">${{s.one_next_move}}</div>
      `;

      document.getElementById('summaryBanner').style.display = 'flex';
      document.getElementById('totalUsd').textContent = '$' + data.combined_holiday_rush_recovery_tonight_usd.toFixed(2) + ' Modeled Example';
      document.getElementById('supplierDraft').innerHTML = '<strong>Ready Supplier Credit Text (SHA-256 ' + inv.sha256_source.slice(0,8) + '):</strong><br/>' + inv.supplier_text_draft;
    }}
    runBrief();
  </script>
</body>
</html>"""
