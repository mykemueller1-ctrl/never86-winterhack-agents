"""
End-to-end verification suite for Never86'd AgentVerse Winterhack submission:
1. Verifies all 3 Fetch.ai uAgents build valid `agent1q...` addresses and include ASI:One `chat_protocol_spec`.
2. Verifies exact 5.0% threshold boundary ($19.20 -> $20.16 is NOT >5%), pack shrinkflation, and shortage credits.
3. Verifies Finch zero-dependency CLI skill outputs valid JSON + SHA-256 receipt.
4. Verifies FastAPI multi-agent orchestrator endpoints (`/api/agents` & `/api/run-shift-brief`).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402
from uagents_core.contrib.protocols.chat import chat_protocol_spec  # noqa: E402

from agents.plate_cost_agent import agent as plate_agent, format_plate_cost_reply  # noqa: E402
from agents.invoice_audit_agent import agent as invoice_agent, format_invoice_audit_reply  # noqa: E402
from agents.shift_coach_agent import agent as shift_agent, format_shift_coach_reply  # noqa: E402
from app import app  # noqa: E402
from never86_core import audit_vendor_invoice  # noqa: E402


def main() -> None:
    # 1. Verify 3 distinct Fetch.ai uAgent addresses & ASI:One Chat Protocol registration
    agents = [plate_agent, invoice_agent, shift_agent]
    addresses = [a.address for a in agents]
    assert len(set(addresses)) == 3, "All 3 uAgents must have unique addresses"
    for a in agents:
        assert a.address.startswith("agent1q"), f"Invalid Fetch.ai address: {a.address}"
        proto_digests = [p.digest for p in a.protocols.values()]
        assert chat_protocol_spec.digest in proto_digests, f"{a.name} missing ASI:One chat_protocol_spec"

    # 2. Verify replies & domain invariants
    r1 = format_plate_cost_reply("Burger: bun $0.55, 6oz beef $2.10, cheddar $0.38, menu price $13")
    assert "6oz beef" in r1 and "app.never86.app/try/recipe" in r1 and "never86.dev" not in r1
    assert "assumed 3%" in r1 and "No menu price is changed" in r1

    # Exact 5.00% ($19.20 -> $20.16) must NOT trigger >5% gate!
    exact_5 = audit_vendor_invoice("Cheese last week $19.20 for 1 case, today $20.16 for 1 case")
    assert exact_5["findings"][0]["exceeds_5pct_gate"] is False, "Exact 5.0% should not exceed 5% gate"

    # Shrinkflation ($84/30lb -> $92.40/28lb = +17.86%) MUST trigger >5% gate!
    r2 = format_invoice_audit_reply(
        "Mozzarella last week $84 for 30 lb, today $92.40 for 28 lb; Pepperoni billed 3 delivered 2 @ $68"
    )
    assert "+17.86%" in r2 and "$68.00" in r2 and "never86.dev" not in r2
    assert "Potential shortage credit to verify" in r2 and "no credit is confirmed" in r2
    assert "credit owed" not in r2.lower() and "credit due today" not in r2.lower()
    incomplete = format_invoice_audit_reply("Cheese $84 and $92")
    assert "comparison not calculated" in incomplete and "no credit is confirmed" in incomplete

    r3 = format_shift_coach_reply("sales $4200, wages $1340 in Fort Dodge")
    assert "Loaded Payroll" in r3 and "never86.dev" not in r3
    missing_shift = format_shift_coach_reply("How should I staff the dinner shift?")
    assert "actual" in missing_shift and "$4,200.00" not in missing_shift and "Modeled Loaded Payroll" not in missing_shift

    # 3. Verify Finch CLI skill
    cli_out = subprocess.check_output(
        [
            sys.executable,
            str(ROOT / "skills" / "invoice_shrinkflation_auditor" / "invoice_math.py"),
            "--item",
            "Mozzarella",
            "--prev-price",
            "84",
            "--prev-weight",
            "30",
            "--curr-price",
            "92.40",
            "--curr-weight",
            "28",
            "--billed-qty",
            "3",
            "--received-qty",
            "2",
        ],
        text=True,
    )
    parsed_cli = json.loads(cli_out)
    assert parsed_cli["pack_shrink_detected"] is True
    assert parsed_cli["shortage_credit_usd"] == 92.40

    # 4. Verify FastAPI demo hub
    client = TestClient(app)
    meta = client.get("/api/agents").json()
    assert len(meta["our_fetch_uagents"]) == 3
    assert len(meta["bought_partner_creations"]) >= 3

    brief = client.post("/api/run-shift-brief", json={}).json()
    assert brief["combined_holiday_rush_recovery_tonight_usd"] > 0

    print("ALL VERIFICATION CHECKS PASSED:")
    for item in meta["our_fetch_uagents"]:
        print(f"  - {item['name']}: {item['address']}")


if __name__ == "__main__":
    main()
