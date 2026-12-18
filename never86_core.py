"""
Never86'd Action Shift — Deterministic Restaurant Profit & Audit Core
Built for AgentVerse Winterhack (Christmas Edition) — Dec 18, 2026.

Epistemic invariants:
- Missing data is NEVER faked as $0.00.
- POS punch wages != loaded payroll (flags payroll tax/tip/benefit load explicitly).
- Every invoice audit preserves a SHA-256 hash of the original raw input text.
- Every finding ends in ONE plain-English next move with a named owner & due time.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, asdict
from typing import Any


def sha256_receipt(raw_text: str) -> str:
    return hashlib.sha256(raw_text.strip().encode("utf-8")).hexdigest()


@dataclass
class IngredientLine:
    name: str
    qty_text: str
    cost: float


def parse_and_cost_plate(prompt: str) -> dict[str, Any]:
    """
    Parses natural-language or structured dish ingredient lines and computes:
    - Exact plate cost + 3% kitchen prep/waste buffer
    - #1 Cost Driver
    - Suggested menu prices at 28% and 30% food-cost targets
    - Margin gap if current menu price is given
    """
    raw_hash = sha256_receipt(prompt)

    # Detect optional current menu price (e.g., "menu price $18" or "sells for $16.50")
    menu_match = re.search(
        r"(?:menu\s*price|sells?\s*for|priced?\s*at|current\s*price)\s*[:=]?\s*\$?\s*(\d+(?:\.\d{1,2})?)",
        prompt,
        re.IGNORECASE,
    )
    current_menu_price = float(menu_match.group(1)) if menu_match else None

    # Clean menu price phrase before scanning ingredient costs
    scan_text = prompt
    if menu_match:
        scan_text = prompt[: menu_match.start()] + " " + prompt[menu_match.end() :]

    # Extract dish title if before a colon
    dish_name = "Holiday Rush House Special"
    if ":" in scan_text:
        prefix, rest = scan_text.split(":", 1)
        if len(prefix.strip()) <= 60 and "$" not in prefix:
            dish_name = prefix.strip()
            scan_text = rest

    # Parse segments separated by commas, semicolons, or newlines
    segments = [s.strip() for s in re.split(r"[,;\n]+", scan_text) if s.strip()]
    ingredients: list[IngredientLine] = []

    for seg in segments:
        m = re.search(r"\$\s*(\d+(?:\.\d{1,4})?)|(\d+\.\d{2})\s*(?:usd|dollars?)?$", seg, re.IGNORECASE)
        if not m:
            continue
        cost_val = float(m.group(1) or m.group(2))
        label = (seg[: m.start()] + seg[m.end() :]).strip(" -:=@()")
        qty_match = re.match(r"^(\d+(?:\.\d+)?\s*(?:oz|lb|lbs|g|kg|cup|cups|tbsp|tsp|slice|slices|pc|pcs|each|ct)?)\b\s*(.*)$", label, re.IGNORECASE)
        if qty_match and qty_match.group(2):
            qty_text = qty_match.group(1).strip()
            item_name = qty_match.group(2).strip()
        else:
            qty_text = "1 portion"
            item_name = label or f"Ingredient {len(ingredients) + 1}"
        ingredients.append(IngredientLine(name=item_name, qty_text=qty_text, cost=round(cost_val, 4)))

    # Fallback demo dish if user sends a high-level prompt with no dollar figures
    used_sample = False
    if not ingredients:
        used_sample = True
        dish_name = "Community Tap 14-in Holiday Pepperoni & Hot Honey Pizza (Sample)"
        ingredients = [
            IngredientLine("House pizza dough ball", "14 oz", 0.72),
            IngredientLine("Crushed San Marzano sauce", "4 oz", 0.44),
            IngredientLine("Whole-milk low-moisture mozzarella", "7.5 oz", 2.18),
            IngredientLine("Cup-and-char pepperoni", "3.5 oz", 1.36),
            IngredientLine("Mike's Hot Honey + pecorino finish", "1 oz", 0.48),
        ]
        if current_menu_price is None:
            current_menu_price = 17.00

    raw_food_cost = round(sum(i.cost for i in ingredients), 2)
    prep_buffer = round(raw_food_cost * 0.03, 2)
    loaded_plate_cost = round(raw_food_cost + prep_buffer, 2)
    top_driver = max(ingredients, key=lambda x: x.cost)
    top_driver_share = round((top_driver.cost / raw_food_cost) * 100, 1) if raw_food_cost > 0 else 0.0

    price_28 = round(loaded_plate_cost / 0.28, 2)
    price_30 = round(loaded_plate_cost / 0.30, 2)

    current_fc_pct = (
        round((loaded_plate_cost / current_menu_price) * 100, 1)
        if current_menu_price and current_menu_price > 0
        else None
    )

    if current_fc_pct and current_fc_pct > 30.0:
        dollar_leak_per_plate = round(loaded_plate_cost - (current_menu_price * 0.30), 2)
        next_move = (
            f"Kitchen Manager before 4:00 PM pre-shift: portion-check {top_driver.name} "
            f"({top_driver_share}% of plate cost) with a weighed scoop or bump menu price from "
            f"${current_menu_price:.2f} to ${price_30:.2f} to recover ${dollar_leak_per_plate:.2f}/plate."
        )
    else:
        next_move = (
            f"Kitchen Lead before 4:00 PM line check: lock a weighed portion spec on {top_driver.name} "
            f"(${top_driver.cost:.2f}, #1 cost driver) so weekend rush cooks hold <=30% food cost."
        )

    return {
        "dish_name": dish_name,
        "used_sample_because_prices_missing": used_sample,
        "sha256_source": raw_hash,
        "ingredients": [asdict(i) for i in ingredients],
        "raw_ingredient_cost": raw_food_cost,
        "prep_waste_buffer_3pct": prep_buffer,
        "loaded_plate_cost": loaded_plate_cost,
        "top_cost_driver": {
            "name": top_driver.name,
            "cost": round(top_driver.cost, 2),
            "share_pct": top_driver_share,
        },
        "target_menu_price_28pct": price_28,
        "target_menu_price_30pct": price_30,
        "current_menu_price": current_menu_price,
        "current_food_cost_pct": current_fc_pct,
        "one_next_move": next_move,
        "try_live_url": "https://app.never86.app/try/recipe?utm_source=agentverse_winterhack",
    }


def audit_vendor_invoice(prompt: str) -> dict[str, Any]:
    """
    Audits vendor invoice lines for:
    1. Case-vs-pound pack-size shrinkflation (e.g. $84/30lb -> $92.40/28lb)
    2. Strict >5.0% unit price creep (exact 5.0% is held below alert threshold)
    3. Delivery shortages (billed X cases vs received Y cases) + supplier credit text draft
    """
    raw_hash = sha256_receipt(prompt)
    findings: list[dict[str, Any]] = []
    total_recoverable = 0.0
    annualized_drift = 0.0

    # Pattern A: Price + optional weight comparison ("last week $84 for 30 lb, today $92.40 for 28 lb")
    price_weight_pairs = re.findall(
        r"\$\s*(\d+(?:\.\d{1,2})?)\s*(?:for|/|per)?\s*(\d+(?:\.\d+)?)?\s*(lb|lbs|oz|kg|ct|case)?",
        prompt,
        re.IGNORECASE,
    )

    # Pattern B: Shortage ("billed 3 cases @ $68, delivered 2" or "3 billed / 2 received at $25")
    shortage_match = re.search(
        r"(?:billed|ordered|invoiced)\s*(\d+)\b.*?(?:received|delivered|got)\s*(\d+)\b.*?\$\s*(\d+(?:\.\d{1,2})?)"
        r"|(\d+)\s*billed\s*/\s*(\d+)\s*received.*?\$\s*(\d+(?:\.\d{1,2})?)",
        prompt,
        re.IGNORECASE,
    )

    used_sample = False
    if len(price_weight_pairs) < 2 and not shortage_match:
        used_sample = True
        # Realistic Friday holiday distributor audit sample
        prev_price, prev_wt, unit = 84.00, 30.0, "lb"
        curr_price, curr_wt = 92.40, 28.0
        prev_unit_cost = prev_price / prev_wt
        curr_unit_cost = curr_price / curr_wt
        pct_jump = ((curr_unit_cost - prev_unit_cost) / prev_unit_cost) * 100.0
        weekly_cases = 6
        weekly_extra = round((curr_unit_cost - prev_unit_cost) * curr_wt * weekly_cases, 2)
        annualized_drift += round(weekly_extra * 52, 2)
        findings.append(
            {
                "type": "PACK_SHRINKFLATION_AND_CREEP",
                "item": "Whole-Milk Mozzarella Case (Sample Audit)",
                "previous": f"${prev_price:.2f} / {prev_wt:.0f} {unit} (${prev_unit_cost:.2f}/{unit})",
                "current": f"${curr_price:.2f} / {curr_wt:.0f} {unit} (${curr_unit_cost:.2f}/{unit})",
                "true_unit_change_pct": round(pct_jump, 2),
                "exceeds_5pct_gate": pct_jump > 5.0001,
                "estimated_weekly_impact_6_cases": weekly_extra,
            }
        )
        short_qty = 1
        case_price = 68.00
        credit_due = round(short_qty * case_price, 2)
        total_recoverable += credit_due
        findings.append(
            {
                "type": "DELIVERY_SHORTAGE_CREDIT",
                "item": "Cup-and-Char Pepperoni Case",
                "billed_qty": 3,
                "received_qty": 2,
                "unit_price": case_price,
                "credit_owed_now": credit_due,
            }
        )
    else:
        if len(price_weight_pairs) >= 2:
            p1_str, w1_str, u1 = price_weight_pairs[0]
            p2_str, w2_str, u2 = price_weight_pairs[1]
            p1, p2 = float(p1_str), float(p2_str)
            w1 = float(w1_str) if w1_str else 1.0
            w2 = float(w2_str) if w2_str else w1
            unit_label = (u2 or u1 or "unit").lower()
            u_cost_1 = p1 / w1 if w1 > 0 else p1
            u_cost_2 = p2 / w2 if w2 > 0 else p2
            pct_change = ((u_cost_2 - u_cost_1) / u_cost_1) * 100.0 if u_cost_1 > 0 else 0.0
            # Note strict > 5.0% check (exact 5.00% is NOT flagged over 5%)
            flagged = pct_change > 5.0001
            per_case_delta = round((u_cost_2 - u_cost_1) * w2, 2)
            if flagged and per_case_delta > 0:
                annualized_drift += round(per_case_delta * 4 * 52, 2)
            findings.append(
                {
                    "type": "PACK_SHRINKFLATION_AND_CREEP" if w2 < w1 else "UNIT_PRICE_COMPARISON",
                    "item": "Audited Vendor Line",
                    "previous": f"${p1:.2f} / {w1:g} {unit_label} (${u_cost_1:.2f}/{unit_label})",
                    "current": f"${p2:.2f} / {w2:g} {unit_label} (${u_cost_2:.2f}/{unit_label})",
                    "true_unit_change_pct": round(pct_change, 2),
                    "exceeds_5pct_gate": flagged,
                    "dollar_delta_per_pack": per_case_delta,
                }
            )

        if shortage_match:
            g = shortage_match.groups()
            billed = int(g[0] or g[3])
            received = int(g[1] or g[4])
            c_price = float(g[2] or g[5])
            if billed > received:
                short_cnt = billed - received
                credit = round(short_cnt * c_price, 2)
                total_recoverable += credit
                findings.append(
                    {
                        "type": "DELIVERY_SHORTAGE_CREDIT",
                        "item": "Shorted Delivery Line",
                        "billed_qty": billed,
                        "received_qty": received,
                        "unit_price": c_price,
                        "credit_owed_now": credit,
                    }
                )

    rep_draft = (
        f"Hey rep - quick check on today's drop (ref {raw_hash[:8]}): "
        + (
            f"we were billed vs. delivered short for ${total_recoverable:.2f} in credit, "
            if total_recoverable > 0
            else ""
        )
        + "and our per-pound cost jumped past our 5% contract check. Can you send the credit memo / contract price check before 4:00 PM cutoff?"
    )

    next_move = (
        f"Receiving Manager before 4:00 PM vendor cutoff: text distributor rep the ready credit note "
        f"to recover ${total_recoverable:.2f} today"
        + (f" and lock price protection on ${annualized_drift:,.2f}/yr annualized drift." if annualized_drift > 0 else ".")
    )

    return {
        "used_sample_because_numbers_missing": used_sample,
        "sha256_source": raw_hash,
        "findings": findings,
        "immediate_credit_recoverable_usd": round(total_recoverable, 2),
        "estimated_annualized_drift_usd": round(annualized_drift, 2),
        "supplier_text_draft": rep_draft,
        "one_next_move": next_move,
        "try_live_url": "https://app.never86.app/try?utm_source=agentverse_winterhack",
    }


def coach_holiday_shift(
    prompt: str,
    weather_summary: str | None = None,
    weather_source_credit: str = "Current Weather Data (@dbakhru on Crewbase / NOAA METAR)",
) -> dict[str, Any]:
    """
    Combines tonight's sales pace + scheduled POS punch labor + live weather signal
    into ONE plain-English closing/mid-shift action.
    Honors Never86'd epistemic invariant:
    - Missing data is NEVER faked as $0.
    - POS punch wages != loaded payroll (applies ~14% employer payroll tax/workers-comp estimate separately).
    """
    raw_hash = sha256_receipt(prompt + "|" + (weather_summary or ""))

    sales_m = re.search(r"sales?\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)
    labor_m = re.search(r"(?:labor|wages?|payroll)\s*[:=]?\s*\$?\s*(\d+(?:,\d{3})*(?:\.\d{1,2})?)", prompt, re.IGNORECASE)
    city_m = re.search(r"(?:in|at|city|airport)\s+([A-Z][a-zA-Z\s]{2,24})", prompt)

    sales = float(sales_m.group(1).replace(",", "")) if sales_m else None
    pos_punch_wages = float(labor_m.group(1).replace(",", "")) if labor_m else None
    city = city_m.group(1).strip() if city_m else "Fort Dodge / San Francisco"

    missing_fields: list[str] = []
    if sales is None:
        missing_fields.append("net_sales (not faked as $0; showing sample $4,200 Friday pace)")
        sales = 4200.00
    if pos_punch_wages is None:
        missing_fields.append("pos_punch_wages (not faked as $0; showing sample $1,340 POS punch wages)")
        pos_punch_wages = 1340.00

    # Epistemic distinction: POS punch wages vs loaded payroll (+14% FICA/FUTA/SUTA/WC estimate)
    estimated_loaded_payroll = round(pos_punch_wages * 1.14, 2)
    pos_labor_pct = round((pos_punch_wages / sales) * 100, 1) if sales > 0 else None
    loaded_labor_pct = round((estimated_loaded_payroll / sales) * 100, 1) if sales > 0 else None

    w_text = (weather_summary or "Clear cool evening, normal dine-in / delivery mix").strip()
    storm_signal = any(k in w_text.lower() for k in ["snow", "rain", "storm", "gust", "freezing", "fog", "ifr", "ice"])

    target_loaded_pct = 30.0
    excess_loaded_dollars = max(0.0, round(estimated_loaded_payroll - (sales * (target_loaded_pct / 100.0)), 2))

    if storm_signal:
        channel_shift = "Weather alert active: expect -20% dine-in walk-ins and +30% third-party pizza/hot-food delivery."
        next_move = (
            f"Closing MOD by 7:15 PM: shift 1 FOH floor server to takeout/delivery expo & cut 1 late dining-room "
            f"closer early (recovers ~${max(54.0, round(excess_loaded_dollars * 0.45, 2)):.2f} loaded payroll while protecting 25-min ticket times)."
        )
    elif excess_loaded_dollars > 40:
        channel_shift = "Normal weather walk-in curve; loaded payroll is pacing above the 30% rush guardrail."
        next_move = (
            f"Floor Manager by 7:30 PM pre-close check: phase out 1 non-closing support shift 90 mins early "
            f"after side-work check to save ~${min(excess_loaded_dollars, 72.0):.2f} toward tonight's 30% loaded target."
        )
    else:
        channel_shift = "Labor pace is healthy inside the 30% loaded guardrail — protect ticket speed during holiday rush."
        next_move = (
            "Closing Manager at 8:00 PM: keep current make-line crew intact for holiday rush and run the 2-minute "
            "high-cost cheese/protein weigh-out at close."
        )

    return {
        "city_context": city,
        "sha256_source": raw_hash,
        "epistemic_notes": missing_fields or ["Live numbers supplied directly — zero missing fields."],
        "net_sales_pace_usd": sales,
        "pos_punch_wages_usd": pos_punch_wages,
        "pos_punch_labor_pct": pos_labor_pct,
        "estimated_loaded_payroll_usd": estimated_loaded_payroll,
        "estimated_loaded_labor_pct": loaded_labor_pct,
        "weather_signal": w_text,
        "weather_partner_credit": weather_source_credit,
        "channel_mix_forecast": channel_shift,
        "excess_loaded_payroll_vs_30pct_usd": excess_loaded_dollars,
        "one_next_move": next_move,
        "try_live_url": "https://app.never86.app/try?utm_source=agentverse_winterhack",
    }
