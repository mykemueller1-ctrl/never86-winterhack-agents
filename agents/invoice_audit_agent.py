"""
Fetch.ai uAgent #2: Action Shift Invoice Creep & Shortage Auditor (by Never86'd)
AgentVerse Winterhack (Christmas Edition) — Track: Build a Startup

Catches hidden vendor pack-size shrinkflation (case-vs-pound math), >5% unit price creep,
and delivery shortages, preserving a SHA-256 source hash and drafting the supplier credit text.
Self-contained for both local `uv run` and Agentverse Cloud Hosted Agents (agentverse.ai).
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

AGENT_SEED = os.getenv("NEVER86_INVOICE_AGENT_SEED", "never86-action-shift-invoice-auditor-winterhack-2026-v1")
_README = Path(__file__).with_name("README_invoice.md")

agent = Agent(
    name="Action Shift Vendor Invoice Auditor",
    seed=AGENT_SEED,
    port=8102,
    mailbox=True,
    publish_agent_details=True,
    description=(
        "Single-restaurant vendor invoice check: compares clearly marked prior/current unit costs and billed-versus-received "
        "counts. Flags items for review and drafts a supplier question; no credit is presumed owed or sent."
    ),
    readme_path=str(_README) if _README.exists() else None,
)

chat_proto = Protocol(spec=chat_protocol_spec)


def format_invoice_audit_reply(prompt: str) -> str:
    raw_hash = hashlib.sha256(prompt.strip().encode("utf-8")).hexdigest()[:12]

    pairs = re.findall(
        r"\$\s*(\d+(?:\.\d{1,2})?)\s*(?:for|/|per)?\s*(\d+(?:\.\d+)?)?\s*(lb|lbs|oz|kg|ct|case)?",
        prompt,
        re.IGNORECASE,
    )
    shortage = re.search(
        r"(?:billed|ordered|invoiced)\s*(\d+)\b.*?(?:received|delivered|got)\s*(\d+)\b.*?\$\s*(\d+(?:\.\d{1,2})?)"
        r"|(\d+)\s*billed\s*/\s*(\d+)\s*received.*?\$\s*(\d+(?:\.\d{1,2})?)",
        prompt,
        re.IGNORECASE,
    )

    bullets: list[str] = []
    potential_credit = 0.0
    drift_over_gate = False
    drift_pct: float | None = None
    sample_note = ""

    if not pairs and not shortage:
        sample_note = (
            "_(Illustrative example only; these are not your invoice or recovered savings. "
            "Paste two prices with comparable pack sizes and, for a shortage, billed/received counts.)_\n\n"
        )
        p1, w1, p2, w2 = 84.0, 30.0, 92.4, 28.0
        c1, c2 = p1 / w1, p2 / w2
        pct = ((c2 - c1) / c1) * 100.0
        bullets.append(
            f"- **Sample unit-cost check:** `$84.00 / 30 lb` (**${c1:.2f}/lb**) → "
            f"`$92.40 / 28 lb` (**${c2:.2f}/lb**) = **{pct:+.2f}%**. "
            "This example is above a 5% review threshold; confirm the same SKU, pack, and contract before acting."
        )
        bullets.append(
            "- **Sample shortage math:** 3 billed − 2 received × `$68.00` per case = `$68.00` potential credit to verify."
        )
    else:
        if len(pairs) >= 2:
            p1 = float(pairs[0][0])
            q1 = float(pairs[0][1] or 1.0)
            u1 = (pairs[0][2] or "unit").lower()
            p2 = float(pairs[1][0])
            q2 = float(pairs[1][1] or q1)
            u2 = (pairs[1][2] or u1).lower()
            normalize = {"lbs": "lb", "pounds": "lb", "oz": "oz", "ounces": "oz", "cases": "case", "ct": "count"}
            u1_key, u2_key = normalize.get(u1, u1), normalize.get(u2, u2)
            has_previous_marker = bool(re.search(r"\b(last\s+week|previous|prior|before|old|from)\b", prompt, re.IGNORECASE))
            has_current_marker = bool(re.search(r"\b(today|current|now|this\s+week|latest|new)\b", prompt, re.IGNORECASE))
            if has_previous_marker and has_current_marker and u1_key == u2_key and q1 > 0 and q2 > 0 and p1 > 0:
                c1, c2 = p1 / q1, p2 / q2
                drift_pct = ((c2 - c1) / c1) * 100.0
                drift_over_gate = drift_pct > 5.0 + 1e-9
                tag = "review against contract (>5% threshold)" if drift_over_gate else "at or below 5% review threshold"
                shrink = "; pack quantity decreased" if q2 < q1 else ""
                bullets.append(
                    f"- **Unit-cost comparison:** `${p1:.2f} / {q1:g} {u1_key}` (**${c1:.4f}/{u1_key}**) → "
                    f"`${p2:.2f} / {q2:g} {u2_key}` (**${c2:.4f}/{u2_key}**) = **{drift_pct:+.2f}%**{shrink}; {tag}. "
                    "Confirm this is the same SKU and compare with the agreed price."
                )
            else:
                reason = "the two entries do not have comparable positive quantities and units" if u1_key != u2_key or q1 <= 0 or q2 <= 0 or p1 <= 0 else "the text does not clearly identify previous and current prices"
                bullets.append(
                    f"- **Unit-cost comparison not calculated:** {reason}. Send the same SKU’s previous and current price with matching units "
                    "(for example, `last week $84 for 30 lb; today $92.40 for 28 lb`)."
                )
        elif not shortage:
            bullets.append(
                "- **More invoice detail needed:** send both previous and current prices plus comparable pack quantities and units. "
                "No price change or credit is assumed from the incomplete input."
            )

        if shortage:
            g = shortage.groups()
            billed = int(g[0] or g[3])
            received = int(g[1] or g[4])
            unit_price = float(g[2] or g[5])
            if billed > received and unit_price > 0:
                potential_credit = round((billed - received) * unit_price, 2)
                bullets.append(
                    f"- **Potential shortage credit to verify:** {billed} billed − {received} received × "
                    f"`${unit_price:.2f}` per billed unit = **${potential_credit:.2f}**. Match the invoice to the dock count before requesting it."
                )
            else:
                bullets.append("- **No shortage amount calculated:** the counts do not show a positive shortfall at a positive unit price.")

    draft_parts = []
    if potential_credit > 0:
        draft_parts.append(f"please confirm the billed-versus-received difference and whether a ${potential_credit:.2f} credit applies")
    if drift_pct is not None:
        if drift_over_gate:
            draft_parts.append(f"please confirm the {drift_pct:+.2f}% unit-cost change against our agreed price")
        else:
            draft_parts.append(f"please confirm the {drift_pct:+.2f}% unit-cost change for the same SKU and pack")
    if draft_parts:
        rep_msg = f"Hi — can you help verify this invoice? " + "; and ".join(draft_parts) + f" (reference {raw_hash})."
        draft_block = f"\n\n**Draft for your review (verify the invoice and delivery count before sending):**\n> {rep_msg}"
        next_move = "Receiving lead: match the invoice, purchase order, and dock count; request an adjustment only for a confirmed discrepancy."
    else:
        draft_block = ""
        next_move = "Receiving lead: send the same SKU’s prior/current prices and pack sizes, or billed/received counts with unit price, to run a grounded check."

    return (
        f"### Action Shift Vendor Invoice Check\n"
        f"{sample_note}"
        + "\n".join(bullets)
        + f"{draft_block}\n\n**ONE Next Move:** {next_move}\n"
        f"Potential credits are estimates to verify; no credit is confirmed or sent.\n"
        f"Audit an invoice: https://app.never86.app/try?utm_source=asi_one"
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

    reply_body = format_invoice_audit_reply(user_text.strip())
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
    print(f"Invoice Auditor Agent Address: {agent.address}")
    agent.run()
