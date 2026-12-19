"""Zero-dependency CLI for Penny-Accurate Plate, Yield & Packaging Costing."""
from __future__ import annotations
import argparse, hashlib, json

def cost_plate(items: list[tuple[str, float, float]], menu_price: float, waste_pct: float = 0.03) -> dict:
    lines = []
    for name, ap_cost, yield_ratio in items:
        if ap_cost < 0 or yield_ratio <= 0 or yield_ratio > 1.0:
            raise ValueError(f"Invalid cost/yield on {name}")
        eff = round(ap_cost / yield_ratio, 4)
        lines.append({"ingredient": name, "as_purchased_usd": ap_cost, "yield_ratio": yield_ratio, "effective_usd": eff})
    raw_sum = sum(x["effective_usd"] for x in lines)
    loaded = round(raw_sum * (1.0 + waste_pct), 2)
    top = max(lines, key=lambda x: x["effective_usd"])
    fc_pct = round((loaded / menu_price) * 100.0, 2) if menu_price > 0 else None
    digest = hashlib.sha256(json.dumps({"lines": lines, "menu": menu_price}, sort_keys=True).encode()).hexdigest()[:12]
    return {
        "loaded_plate_cost_usd": loaded,
        "food_cost_pct_at_menu": fc_pct,
        "gross_margin_usd": round(menu_price - loaded, 2) if menu_price > 0 else None,
        "target_price_30pct_usd": round(loaded / 0.30, 2),
        "target_price_28pct_usd": round(loaded / 0.28, 2),
        "top_cost_driver": top["ingredient"],
        "top_driver_share_pct": round((top["effective_usd"] / raw_sum) * 100.0, 1) if raw_sum else 0.0,
        "sha256_receipt": digest,
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--menu-price", type=float, default=16.50)
    ap.add_argument("ingredients", nargs="+", help="Name:Cost[:YieldRatio]")
    ns = ap.parse_args()
    parsed = []
    for tok in ns.ingredients:
        parts = tok.split(":")
        nm, c = parts[0], float(parts[1])
        yr = float(parts[2]) if len(parts) > 2 else 1.0
        parsed.append((nm, c, yr))
    print(json.dumps(cost_plate(parsed, ns.menu_price), indent=2))
