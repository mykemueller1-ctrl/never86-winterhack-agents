#!/usr/bin/env python3
"""
Zero-dependency Invoice Shrinkflation & Shortage Math CLI / Module (Finch & Crewbase Skill)
Built by Never86'd (https://app.never86.app/try) for AgentVerse Winterhack.
"""

from __future__ import annotations

import argparse
import hashlib
import json


def audit_line(
    item: str,
    prev_price: float,
    prev_weight: float,
    curr_price: float,
    curr_weight: float,
    unit: str = "lb",
    billed_qty: int = 1,
    received_qty: int = 1,
) -> dict:
    canonical = f"{item}|{prev_price}|{prev_weight}|{curr_price}|{curr_weight}|{unit}|{billed_qty}|{received_qty}"
    receipt = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    prev_unit = prev_price / prev_weight if prev_weight > 0 else prev_price
    curr_unit = curr_price / curr_weight if curr_weight > 0 else curr_price
    pct_change = ((curr_unit - prev_unit) / prev_unit) * 100.0 if prev_unit > 0 else 0.0
    shrink_detected = curr_weight < prev_weight
    exceeds_5pct = pct_change > 5.0001
    short_cases = max(0, billed_qty - received_qty)
    shortage_credit = round(short_cases * curr_price, 2)

    msg = (
        f"Hi rep - checking today's {item} line (ref {receipt[:8]}): "
        + (f"billed {billed_qty} vs received {received_qty} (${shortage_credit:.2f} credit owed), and " if shortage_credit > 0 else "")
        + f"unit cost moved from ${prev_unit:.2f}/{unit} to ${curr_unit:.2f}/{unit} ({pct_change:+.2f}%). "
        "Please send credit memo before cutoff."
    )

    return {
        "item": item,
        "sha256_receipt": receipt,
        "previous_unit_cost": round(prev_unit, 4),
        "current_unit_cost": round(curr_unit, 4),
        "unit": unit,
        "pack_shrink_detected": shrink_detected,
        "true_unit_change_pct": round(pct_change, 2),
        "exceeds_5pct_contract_gate": exceeds_5pct,
        "shortage_credit_usd": shortage_credit,
        "supplier_credit_message": msg,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit vendor invoice lines for shrinkflation & shortages.")
    parser.add_argument("--item", default="Whole-Milk Mozzarella")
    parser.add_argument("--prev-price", type=float, required=True)
    parser.add_argument("--prev-weight", type=float, default=1.0)
    parser.add_argument("--curr-price", type=float, required=True)
    parser.add_argument("--curr-weight", type=float, default=1.0)
    parser.add_argument("--unit", default="lb")
    parser.add_argument("--billed-qty", type=int, default=1)
    parser.add_argument("--received-qty", type=int, default=1)
    args = parser.parse_args()

    result = audit_line(
        item=args.item,
        prev_price=args.prev_price,
        prev_weight=args.prev_weight,
        curr_price=args.curr_price,
        curr_weight=args.curr_weight,
        unit=args.unit,
        billed_qty=args.billed_qty,
        received_qty=args.received_qty,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
