"""Unit tests for NVIDIA Nemotron + Nebius Token Factory deterministic restaurant tools."""

from nemotron_kitchen_agents import audit_distributor_invoice, dispatch_tool, evaluate_shift_labor_guard


def test_all() -> None:
    inv = dispatch_tool("audit_distributor_invoice", {
        "item_name": "Whole-Milk Mozzarella",
        "prev_price": 84.0,
        "prev_pack_lb": 30.0,
        "curr_price": 92.4,
        "curr_pack_lb": 28.0,
        "billed_cases": 3,
        "delivered_cases": 2,
    })
    assert inv["unit_pct_change"] == 17.86 and inv["pack_shrink_detected"] is True
    assert inv["over_5pct_contract_gate"] is True and inv["potential_shortage_credit_usd"] == 92.4

    lab = evaluate_shift_labor_guard(4200.0, 1340.0)
    assert lab["estimated_loaded_payroll_usd"] == 1527.6 and lab["status"] == "OVER_30PCT_TARGET"

    miss = evaluate_shift_labor_guard(None, 1340.0)
    assert miss["status"] == "MISSING_DATA"
    print("NEBIUS x NVIDIA NEMOTRON AGENT TESTS: 3/3 PASSED")


if __name__ == "__main__":
    test_all()
