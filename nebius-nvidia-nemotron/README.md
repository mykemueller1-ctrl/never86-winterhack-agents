# Action Shift Nemotron Kitchen Margin Agents (Nebius Token Factory x NVIDIA)

Tool-calling restaurant operations and margin-protection agents calling **Nebius Token Factory** directly (`https://api.studio.nebius.com/v1/chat/completions`) with **NVIDIA `nvidia/Llama-3_3-Nemotron-Super-49B-v1`**.

## Capabilities
1. **`audit_pack_shrinkflation`**: Flags unit-cost increases strictly above `5.0%` when distributors shrink case weights at flat invoice prices.
2. **`cost_plate_with_waste_buffer`**: Computes penny-accurate plate costs with a `+3%` kitchen trim/spill buffer, `#1 Cost Driver`, and `28%` / `30%` menu price targets.
3. **`audit_loaded_shift_labor`**: Translates raw POS punch wages into modeled `+14%` loaded labor against net sales.

## Quickstart & Verification
```bash
export NEBIUS_API_KEY="your_nebius_token_factory_key"
python test_nemotron_agents.py
python nemotron_kitchen_agents.py
```

Licensed under the [MIT License](../LICENSE).
