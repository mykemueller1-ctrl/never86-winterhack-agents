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
        "B2B & restaurant vendor invoice watchdog: catches hidden pack-size shrinkflation (case vs lb), "
        ">5% unit price creep, and delivery shortages with SHA-256 receipts and ready supplier credit texts."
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
    credit_due = 0.0
    sample_note = ""

    if len(pairs) < 2 and not shortage:
        sample_note = (
            "_(Showing sample Friday distributor invoice audit; paste e.g. "
            "`Mozzarella last week $84 for 30 lb, today $92.40 for 28 lb; Pepperoni billed 3 received 2 @ $68` to audit yours!)_\n\n"
        )
        u1, u2 = 84.0 / 30.0, 92.4 / 28.0
        pct = ((u2 - u1) / u1) * 100.0
        bullets.append(
            f"- **Pack Shrinkflation + Price Creep Caught:** `$84.00 / 30 lb` (**${u1:.2f}/lb**) -> "
            f"`$92.40 / 28 lb` (**${u2:.2f}/lb**) = **+{pct:.1f}% true per-lb jump** (exceeds >5.0% contract gate; ~$2,708/yr at 6 cases/wk)."
        )
        credit_due = 68.00
        bullets.append(
            "- **Delivery Shortage Credit Owed:** Billed `3` cases vs. Received `2` cases @ `$68.00` -> **$68.00 immediate credit due**."
        )
    else:
        if len(pairs) >= 2:
            p1, w1, u1_lbl = float(pairs[0][0]), float(pairs[0][1] or 1.0), (pairs[0][2] or "unit").lower()
            p2, w2, u2_lbl = float(pairs[1][0]), float(pairs[1][1] or w1), (pairs[1][2] or u1_lbl).lower()
            c1, c2 = p1 / w1, p2 / w2
            pct = ((c2 - c1) / c1) * 100.0 if c1 > 0 else 0.0
            over_gate = pct > 5.0001
            tag = "ALERT (>5.0% gate)" if over_gate else "WITHIN 5.0% GATE"
            shrink = " (hidden pack-size shrink detected!)" if w2 < w1 else ""
            bullets.append(
                f"- **Unit Cost Check{shrink}:** `${p1:.2f}/{w1:g} {u1_lbl}` (**${c1:.2f}/{u1_lbl}**) -> "
                f"`${p2:.2f}/{w2:g} {u2_lbl}` (**${c2:.2f}/{u2_lbl}**) = **{pct:+.2f}%** [{tag}]"
            )
        if shortage:
            g = shortage.groups()
            b_qty, r_qty, u_price = int(g[0] or g[3]), int(g[1] or g[4]), float(g[2] or g[5])
            if b_qty > r_qty:
                credit_due = round((b_qty - r_qty) * u_price, 2)
                bullets.append(
                    f"- **Delivery Shortage Credit Owed:** Billed `{b_qty}` vs. Received `{r_qty}` @ `${u_price:.2f}` -> **${credit_due:.2f} credit due today**."
                )

    rep_msg = (
        f"\"Hey rep - on today's invoice (SHA-256 ref {raw_hash}), "
        + (f"we need a ${credit_due:.2f} shortage credit memo and " if credit_due > 0 else "")
        + "our per-unit price jumped past our 5% check. Can you confirm credit before 4:00 PM cutoff?\""
    )

    return (
        f"### Action Shift Vendor Invoice Creep & Shortage Auditor\n"
        f"{sample_note}"
        + "\n".join(bullets)
        + f"\n\n**Ready-to-Send Supplier Text (Source SHA-256 `{raw_hash}`):**\n> {rep_msg}\n\n"
        f"**ONE Next Move:** Receiving Lead before 4:00 PM cutoff — text rep the note above and log credit pending in Action Shift.\n"
        f"Audit live invoices free: https://app.never86.app/try?utm_source=asi_one"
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
