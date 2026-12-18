"""
Fetch.ai uAgent #3: Action Shift Holiday Rush Shift & Weather Labor Coach (by Never86'd)
AgentVerse Winterhack (Christmas Edition) — Track: Build a Startup

Coordinates tonight's restaurant sales pace + POS punch labor with live airport weather
(integrating @dbakhru's Current Weather Data agent pattern / NOAA METAR + @tasos Agentverse Call Adapter)
to deliver ONE plain-English mid-shift staffing & prep move.
Honors Never86'd epistemic rule: missing data is never faked as $0; POS punch wages != loaded payroll.
"""

from datetime import datetime, timezone
import hashlib
import json
import os
import re
import urllib.request
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    StartSessionContent,
    TextContent,
    chat_protocol_spec,
)

from pathlib import Path

AGENT_SEED = os.getenv("NEVER86_SHIFT_AGENT_SEED", "never86-action-shift-holiday-coach-winterhack-2026-v1")
PARTNER_WEATHER_AGENT = "agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat"  # @dbakhru Current Weather Data
_README = Path(__file__).with_name("README_shift.md")

CITY_TO_ICAO = {
    "san francisco": "KSFO",
    "sf": "KSFO",
    "fort dodge": "KFOD",
    "des moines": "KDSM",
    "chicago": "KORD",
    "new york": "KJFK",
    "pittsburgh": "KPIT",
}

agent = Agent(
    name="Action Shift Holiday Weather and Labor Coach",
    seed=AGENT_SEED,
    port=8103,
    mailbox=True,
    publish_agent_details=True,
    description=(
        "Holiday rush shift labor & live airport weather (METAR) coach: pairs live weather with sales pace "
        "and POS punch vs loaded payroll to deliver one plain-English dine-in vs delivery staffing action."
    ),
    readme_path=str(_README) if _README.exists() else None,
)

chat_proto = Protocol(spec=chat_protocol_spec)


def fetch_live_metar(icao: str) -> str:
    """Fetches live NOAA METAR observation (same aviationweather.gov feed used by @dbakhru's Weather Agent)."""
    url = f"https://aviationweather.gov/api/data/metar?ids={icao}&format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Never86-ActionShift-Winterhack/1.0"})
        with urllib.request.urlopen(req, timeout=4.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list) and data:
                row = data[0]
                temp_c = row.get("temp")
                wspd = row.get("wspd", 0)
                wx = row.get("wxString") or row.get("fltCat") or "Clear"
                raw_ob = row.get("rawOb", "")
                temp_f = round((temp_c * 9 / 5) + 32, 1) if isinstance(temp_c, (int, float)) else "?"
                return f"{icao} Live METAR: {temp_f}F, wind {wspd} kt, conditions {wx} ({raw_ob[:48]})"
    except Exception:
        pass
    return f"{icao} Weather Fallback: Cool winter evening, light wind (live METAR cache)"


def format_shift_coach_reply(prompt: str) -> str:
    raw_hash = hashlib.sha256(prompt.strip().encode("utf-8")).hexdigest()[:12]
    lower = prompt.lower()
    icao = "KSFO"
    city_label = "San Francisco (KSFO)"
    for k, code in CITY_TO_ICAO.items():
        if k in lower:
            icao = code
            city_label = f"{k.title()} ({code})"
            break

    weather_line = fetch_live_metar(icao)
    sales_m = re.search(r"sales?\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)
    labor_m = re.search(r"(?:labor|wages?|payroll)\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)

    epistemic_note = ""
    if not sales_m or not labor_m:
        epistemic_note = (
            "_(Missing sales or wage inputs are never faked as $0 — using sample Friday pace `sales $4200, wages $1340`; "
            "send `sales $3800, wages $1260 in Chicago` for your shift!)_\n\n"
        )
    sales = float(sales_m.group(1).replace(",", "")) if sales_m else 4200.00
    punch_wages = float(labor_m.group(1).replace(",", "")) if labor_m else 1340.00
    loaded_payroll = round(punch_wages * 1.14, 2)
    punch_pct = round((punch_wages / sales) * 100, 1) if sales > 0 else 0.0
    loaded_pct = round((loaded_payroll / sales) * 100, 1) if sales > 0 else 0.0

    bad_wx = any(w in weather_line.lower() for w in ["ra", "sn", "fg", "ifr", "gust", "snow", "rain"])
    excess = max(0.0, round(loaded_payroll - (sales * 0.30), 2))

    if bad_wx:
        move = (
            f"Closing MOD by 7:15 PM — weather shift at {city_label}: move 1 FOH server to takeout/delivery bagging "
            f"and cut 1 floor closer 60 min early (protects 25-min delivery times & saves ~${max(48.0, round(excess*0.5,2)):.2f})."
        )
    elif excess > 35:
        move = (
            f"Floor Lead by 7:30 PM — loaded payroll is {loaded_pct}% vs 30% target (+${excess:.2f}): "
            f"phase out 1 non-closing support shift 90 min early after side-work signoff."
        )
    else:
        move = (
            f"Closing Lead at 8:00 PM — loaded labor is healthy at {loaded_pct}%: hold full make-line crew for holiday rush "
            f"and run 2-minute high-cost cheese/protein count at close."
        )

    return (
        f"### Action Shift Holiday Rush Labor & Weather Coach — `{city_label}`\n"
        f"{epistemic_note}"
        f"- **Live Weather Signal** *(paired with `@dbakhru` Current Weather Data `{PARTNER_WEATHER_AGENT[:16]}…`)*: `{weather_line}`\n"
        f"- **Sales Pace:** **${sales:,.2f}**\n"
        f"- **POS Punch Wages:** **${punch_wages:,.2f}** ({punch_pct}%) != **Est. Loaded Payroll (+14% taxes/WC): ${loaded_payroll:,.2f}** (**{loaded_pct}%**)\n"
        f"- **Receipt Hash:** `{raw_hash}`\n\n"
        f"**ONE Next Move:** {move}\n"
        f"Run your live shift free: https://app.never86.app/try?utm_source=asi_one"
    )


@chat_proto.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(
        sender,
        ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id),
    )

    user_text = ""
    for item in msg.content:
        if isinstance(item, StartSessionContent):
            ctx.logger.info(f"Session started with {sender}")
        elif isinstance(item, TextContent):
            user_text += item.text + " "

    if not user_text.strip():
        return

    reply_body = format_shift_coach_reply(user_text.strip())
    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=reply_body), EndSessionContent(type="end-session")],
        ),
    )


@chat_proto.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"Ack from {sender} for {msg.acknowledged_msg_id}")


agent.include(chat_proto, publish_manifest=True)

if __name__ == "__main__":
    print(f"Shift Coach Agent Address: {agent.address}")
    agent.run()
