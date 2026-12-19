"""
Fetch.ai uAgent #1: Action Shift Plate & Recipe Coster (by Never86'd)
AgentVerse Winterhack (Christmas Edition) — Track: Build a Startup

Self-contained file: works both locally (`uv run python agents/plate_cost_agent.py`)
AND copied directly into Agentverse Cloud Hosted Agents (agentverse.ai) for 24/7 ASI:One discovery.
"""

from datetime import datetime, timezone
import hashlib
import os
import re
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

AGENT_SEED = os.getenv("NEVER86_PLATE_AGENT_SEED", "never86-action-shift-plate-coster-winterhack-2026-v1")
_README = Path(__file__).with_name("README_plate.md")

agent = Agent(
    name="Action Shift Plate and Recipe Coster",
    seed=AGENT_SEED,
    port=8101,
    mailbox=True,
    publish_agent_details=True,
    description=(
        "Single-recipe cost check for independent restaurants: totals supplied ingredient costs, shows an assumed "
        "3% prep/waste allowance separately, and models 28%/30% menu-price targets. No POS changes."
    ),
    readme_path=str(_README) if _README.exists() else None,
)

chat_proto = Protocol(spec=chat_protocol_spec)


def format_plate_cost_reply(prompt: str) -> str:
    raw_hash = hashlib.sha256(prompt.strip().encode("utf-8")).hexdigest()[:12]
    menu_match = re.search(
        r"(?:menu\s*price|sells?\s*for|priced?\s*at|current\s*price)\s*[:=]?\s*\$?\s*(\d+(?:\.\d{1,2})?)",
        prompt,
        re.IGNORECASE,
    )
    current_menu = float(menu_match.group(1)) if menu_match else None
    scan = prompt[: menu_match.start()] + " " + prompt[menu_match.end() :] if menu_match else prompt

    dish_name = "Holiday Rush House Special"
    if ":" in scan:
        prefix, rest = scan.split(":", 1)
        if len(prefix.strip()) <= 60 and "$" not in prefix:
            dish_name = prefix.strip()
            scan = rest

    items: list[tuple[str, float]] = []
    for seg in [s.strip() for s in re.split(r"[,;\n]+", scan) if s.strip()]:
        m = re.search(r"\$\s*(\d+(?:\.\d{1,4})?)|(\d+\.\d{2})\s*(?:usd|dollars?)?$", seg, re.IGNORECASE)
        if not m:
            continue
        cost_val = float(m.group(1) or m.group(2))
        label = (seg[: m.start()] + seg[m.end() :]).strip(" -:=@()") or f"Ingredient {len(items) + 1}"
        items.append((label, round(cost_val, 2)))

    sample_note = ""
    if not items:
        dish_name = "Community Tap 14-in Holiday Pepperoni & Hot Honey Pizza"
        items = [
            ("14 oz House dough ball", 0.72),
            ("4 oz Crushed tomato sauce", 0.44),
            ("7.5 oz Whole-milk mozzarella", 2.18),
            ("3.5 oz Cup-and-char pepperoni", 1.36),
            ("1 oz Hot honey + pecorino finish", 0.48),
        ]
        current_menu = current_menu or 17.00
        sample_note = "_(Illustrative Community Tap sample only — these are not your recipe costs. Send `Dish: item $1.20, item $0.85, menu price $16` to cost your inputs.)_\n\n"

    raw_cost = round(sum(c for _, c in items), 2)
    waste_buf = round(raw_cost * 0.03, 2)
    loaded_cost = round(raw_cost + waste_buf, 2)
    top_name, top_cost = max(items, key=lambda x: x[1])
    top_share = round((top_cost / raw_cost) * 100, 1) if raw_cost > 0 else 0.0
    p28 = round(loaded_cost / 0.28, 2)
    p30 = round(loaded_cost / 0.30, 2)

    lines = "\n".join(f"- {name}: **${cost:.2f}**" for name, cost in items)
    menu_line = ""
    if current_menu and current_menu > 0:
        fc_pct = round((loaded_cost / current_menu) * 100, 1)
        status = "OVER 30% TARGET" if fc_pct > 30.0 else "ON TARGET"
        menu_line = f"- Current Menu Price: **${current_menu:.2f}** -> **{fc_pct}% food cost** ({status})\n"

    return (
        f"### Action Shift Recipe Cost Check — `{dish_name}`\n"
        f"{sample_note}"
        f"{lines}\n\n"
        f"**Estimated Plate Cost (Source Receipt `{raw_hash}`)**\n"
        f"- Priced lines supplied: **${raw_cost:.2f}** (+ assumed 3% prep/waste allowance **${waste_buf:.2f}** = **${loaded_cost:.2f} estimate**)\n"
        f"- Largest priced line: **{top_name}** (**${top_cost:.2f}**, {top_share}% of the priced-line total)\n"
        f"{menu_line}"
        f"- Modeled menu-price targets: **${p30:.2f}** (30% food-cost target) | **${p28:.2f}** (28% target). These exclude labor, fees, and taxes.\n\n"
        f"**ONE Next Move:** Kitchen lead: weigh the portion for **{top_name}**, confirm the recipe yield and waste allowance, then review the modeled price with the owner. No menu price is changed.\n"
        f"Try interactive recipe cards free: https://app.never86.app/try/recipe?utm_source=asi_one"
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

    reply_body = format_plate_cost_reply(user_text.strip())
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
    print(f"Plate Coster Agent Address: {agent.address}")
    agent.run()
