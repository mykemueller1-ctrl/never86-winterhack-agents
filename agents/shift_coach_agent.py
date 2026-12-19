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
        "Single-restaurant shift check for independent operators: pairs supplied sales and POS punch wages with "
        "retrieved weather when available, labels payroll assumptions, and gives one manager verification step."
    ),
    readme_path=str(_README) if _README.exists() else None,
)

chat_proto = Protocol(spec=chat_protocol_spec)


def fetch_live_metar(icao: str) -> tuple[str | None, bool]:
    """Fetch a current NOAA METAR. Missing observations stay missing; never synthesize a fallback forecast."""
    url = f"https://aviationweather.gov/api/data/metar?ids={icao}&format=json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Never86-ActionShift-Winterhack/1.0"})
        with urllib.request.urlopen(req, timeout=4.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list) and data:
                row = data[0]
                temp_c = row.get("temp")
                wspd = row.get("wspd", 0)
                wx = row.get("wxString") or row.get("fltCat") or "Conditions not reported"
                raw_ob = row.get("rawOb", "")
                temp_f = round((temp_c * 9 / 5) + 32, 1) if isinstance(temp_c, (int, float)) else "?"
                bad_wx = any(token in (wx + " " + raw_ob).lower() for token in ["rain", "snow", "storm", "thunder", "freezing", "fog", "gust", "-ra", "+ra", "-sn", "+sn", " ts", " fg", " br"])
                if isinstance(wspd, (int, float)) and wspd >= 20:
                    bad_wx = True
                if isinstance(temp_c, (int, float)) and temp_f <= 30.0:
                    bad_wx = True
                return f"{icao} NOAA METAR: {temp_f}F, wind {wspd} kt, conditions {wx} ({raw_ob[:48]})", bad_wx
    except Exception:
        pass
    return None, False


def format_shift_coach_reply(prompt: str) -> str:
    raw_hash = hashlib.sha256(prompt.strip().encode("utf-8")).hexdigest()[:12]
    lower = prompt.lower()
    icao = None
    city_label = None
    for k, code in CITY_TO_ICAO.items():
        if re.search(r"\b" + re.escape(k) + r"\b", lower):
            icao = code
            city_label = f"{k.title()} ({code})"
            break

    weather_line, bad_wx = fetch_live_metar(icao) if icao else (None, False)
    sales_m = re.search(r"sales?\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)
    labor_m = re.search(r"(?:labor|wages?|payroll)\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)

    if not sales_m or not labor_m:
        missing = []
        if not sales_m:
            missing.append("net sales")
        if not labor_m:
            missing.append("POS punch wages")
        weather_note = f"Latest available observation: {weather_line}\n" if weather_line else ""
        location_note = "" if city_label else " Add a supported city for a weather check."
        return (
            "### Action Shift Weather & Shift Coach\n"
            f"{weather_note}"
            f"I need your actual **{', '.join(missing)}** before I calculate a labor ratio or suggest a shift check. "
            f"Send `sales $4,200, POS punch wages $1,340 in Chicago`.{location_note}\n"
            f"Source prompt SHA-256: `{raw_hash}`"
        )

    sales = float(sales_m.group(1).replace(",", ""))
    punch_wages = float(labor_m.group(1).replace(",", ""))
    if sales <= 0 or punch_wages < 0:
        return (
            "### Action Shift Weather & Shift Coach\n"
            "Enter positive net sales and non-negative POS punch wages; no ratios were calculated from this input.\n"
            f"Source prompt SHA-256: `{raw_hash}`"
        )
    loaded_payroll = round(punch_wages * 1.14, 2)
    punch_pct = round((punch_wages / sales) * 100, 1)
    loaded_pct = round((loaded_payroll / sales) * 100, 1)

    excess = max(0.0, round(loaded_payroll - (sales * 0.30), 2))

    if bad_wx:
        move = (
            f"Shift lead: verify current tickets, reservations, the weather alert, and role coverage at {city_label}. "
            "A manager should decide any reassignment only after checking demand and safe coverage; this estimate does not model savings."
        )
    elif excess > 35:
        move = (
            f"Shift lead: the modeled payroll ratio is {loaded_pct}% against an illustrative 30% reference. "
            "Check covers, live tickets, the actual schedule, and your approved target with the manager before changing coverage."
        )
    else:
        move = (
            f"Shift lead: keep the planned coverage under review and track ticket times and remaining covers. "
            f"The modeled ratio is {loaded_pct}% against an illustrative 30% reference, not a verified store target."
        )

    weather_text = weather_line or "No live weather observation was available; provide a supported city and retry."
    return (
        f"### Action Shift Weather & Shift Coach — `{city_label or 'location not supplied'}`\n"
        f"- **Weather:** `{weather_text}`\n"
        f"- **Sales Pace:** **${sales:,.2f}**\n"
        f"- **POS Punch Wages:** **${punch_wages:,.2f}** ({punch_pct}%)\n"
        f"- **Modeled Loaded Payroll:** **${loaded_payroll:,.2f}** ({loaded_pct}%; adds an assumed 14% allowance)\n"
        f"- The 14% allowance and 30% reference are planning assumptions, not verified restaurant settings.\n"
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
