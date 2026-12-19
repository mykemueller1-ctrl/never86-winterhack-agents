"""
Never86'd Action Shift — NVIDIA Nemotron Multi-Agent Kitchen Profit & Invoice Engine
Built for the Nebius x NVIDIA AI Builder Hackathon ($50,000 Pool · Best Apps and Agents Track).

Runs on Nebius Token Factory's OpenAI-compatible endpoint (`https://api.studio.nebius.com/v1`)
using NVIDIA's open-weight `nvidia/Llama-3_3-Nemotron-Super-49B-v1` reasoning model with
deterministic Action Shift tool execution (zero hallucinated dollar totals; missing data != $0).
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Any
import httpx


NEBIUS_BASE_URL = "https://api.studio.nebius.com/v1"
NEMOTRON_MODEL = "nvidia/Llama-3_3-Nemotron-Super-49B-v1"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "audit_distributor_invoice",
            "description": "Compute exact per-pound unit drift, hidden pack-size shrinkflation, strict >5.0% contract gate status, and potential shorted-case credit.",
            "parameters": {
                "type": "object",
                "required": ["item_name", "prev_price", "prev_pack_lb", "curr_price", "curr_pack_lb", "billed_cases", "delivered_cases"],
                "properties": {
                    "item_name": {"type": "string"},
                    "prev_price": {"type": "number"},
                    "prev_pack_lb": {"type": "number"},
                    "curr_price": {"type": "number"},
                    "curr_pack_lb": {"type": "number"},
                    "billed_cases": {"type": "integer"},
                    "delivered_cases": {"type": "integer"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "evaluate_shift_labor_guard",
            "description": "Compare raw POS clock-in wages against +14% estimated employer payroll load and 30% net-sales target without faking missing inputs as $0.",
            "parameters": {
                "type": "object",
                "required": ["net_sales", "pos_punch_wages"],
                "properties": {
                    "net_sales": {"type": "number"},
                    "pos_punch_wages": {"type": "number"},
                },
            },
        },
    },
]


def audit_distributor_invoice(
    item_name: str,
    prev_price: float,
    prev_pack_lb: float,
    curr_price: float,
    curr_pack_lb: float,
    billed_cases: int,
    delivered_cases: int,
) -> dict[str, Any]:
    prev_unit = prev_price / prev_pack_lb
    curr_unit = curr_price / curr_pack_lb
    pct_jump = round(((curr_unit - prev_unit) / prev_unit) * 100.0, 2)
    shorted = max(0, billed_cases - delivered_cases)
    potential_credit = round(shorted * curr_price, 2)
    payload = f"{item_name}:{prev_price}/{prev_pack_lb}->{curr_price}/{curr_pack_lb}:{billed_cases}/{delivered_cases}"
    return {
        "item_name": item_name,
        "prev_unit_per_lb": round(prev_unit, 2),
        "curr_unit_per_lb": round(curr_unit, 2),
        "unit_pct_change": pct_jump,
        "pack_shrink_detected": curr_pack_lb < prev_pack_lb,
        "over_5pct_contract_gate": pct_jump > 5.0001,
        "shorted_cases": shorted,
        "potential_shortage_credit_usd": potential_credit,
        "sha256_receipt": hashlib.sha256(payload.encode("utf-8")).hexdigest()[:12],
    }


def evaluate_shift_labor_guard(net_sales: float | None, pos_punch_wages: float | None) -> dict[str, Any]:
    if net_sales is None or pos_punch_wages is None or net_sales <= 0:
        return {"status": "MISSING_DATA", "note": "Missing sales or wages are never faked as $0.00."}
    loaded = round(pos_punch_wages * 1.14, 2)
    raw_pct = round((pos_punch_wages / net_sales) * 100.0, 1)
    loaded_pct = round((loaded / net_sales) * 100.0, 1)
    variance = round(loaded - (net_sales * 0.30), 2)
    return {
        "net_sales_usd": round(net_sales, 2),
        "pos_punch_wages_usd": round(pos_punch_wages, 2),
        "raw_pos_labor_pct": raw_pct,
        "estimated_loaded_payroll_usd": loaded,
        "estimated_loaded_labor_pct": loaded_pct,
        "variance_vs_30pct_target_usd": variance,
        "status": "OVER_30PCT_TARGET" if loaded_pct > 30.0 else "ON_TARGET",
    }


def dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "audit_distributor_invoice":
        return audit_distributor_invoice(**arguments)
    if name == "evaluate_shift_labor_guard":
        return evaluate_shift_labor_guard(**arguments)
    raise ValueError(f"Unknown tool: {name}")


def run_nemotron_closing_brief(operator_prompt: str, api_key: str | None = None) -> dict[str, Any]:
    key = api_key or os.environ.get("NEBIUS_API_KEY")
    if not key:
        raise RuntimeError("Set NEBIUS_API_KEY from Nebius Token Factory to invoke live NVIDIA Nemotron.")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are Never86'd Action Shift's closing-shift operations agent running on NVIDIA Nemotron via Nebius Token Factory. "
                "Always call the deterministic invoice and labor tools for all dollar math, never fake missing data as $0, "
                "and output one concrete next move with a named kitchen/floor owner and cutoff time."
            ),
        },
        {"role": "user", "content": operator_prompt},
    ]
    with httpx.Client(timeout=30.0) as client:
        r1 = client.post(
            f"{NEBIUS_BASE_URL}/chat/completions",
            headers=headers,
            json={"model": NEMOTRON_MODEL, "messages": messages, "tools": TOOLS, "tool_choice": "auto"},
        )
        r1.raise_for_status()
        choice = r1.json()["choices"][0]["message"]
        messages.append(choice)
        tool_outputs = []
        for tc in choice.get("tool_calls") or []:
            fn_name = tc["function"]["name"]
            fn_args = json.loads(tc["function"]["arguments"])
            res = dispatch_tool(fn_name, fn_args)
            tool_outputs.append({"tool": fn_name, "result": res})
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": json.dumps(res),
            })
        if tool_outputs:
            r2 = client.post(
                f"{NEBIUS_BASE_URL}/chat/completions",
                headers=headers,
                json={"model": NEMOTRON_MODEL, "messages": messages},
            )
            r2.raise_for_status()
            final_text = r2.json()["choices"][0]["message"]["content"]
        else:
            final_text = choice.get("content") or ""
        return {"model": NEMOTRON_MODEL, "provider": "Nebius Token Factory", "tools": tool_outputs, "brief": final_text}
