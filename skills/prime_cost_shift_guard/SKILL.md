---
name: prime-cost-shift-guard
description: >-
  Restaurant shift labor & NOAA weather guard from Never86'd Action Shift. Separates raw POS clock-in
  punch wages from +14% estimated employer payroll load, never fakes missing inputs as $0, applies
  stateless-worker A2A loop circuit-breaking, and outputs one mid-shift staffing action.
---

# Prime-Cost & Live NOAA Weather Shift Guard Skill

Distilled from 180 days of operating **Never86'd Action Shift** (`https://app.never86.app/try`) at *Community Tap & Pizza* (Fort Dodge, IA).

## Epistemic & Multi-Agent Production Guardrails
1. **POS Punch Wages `!=` Loaded Payroll:** Adds `+14%` estimated employer payroll taxes & kitchen workers' comp so a `"31.9% POS labor"` shift isn't hiding a `36.4%` true labor bleed.
2. **Missing Data `!=` `$0.00`:** Refuses to report a fake `0%` labor ratio when sales or wages are missing.
3. **Stateless Cloud A2A Loop Guard:** Hard-drops self/blocked peer bounces and rate-limits peer `ChatMessage` frames via persistent `ctx.storage`.

## Zero-Dependency CLI Usage
```bash
python skills/prime_cost_shift_guard/shift_guard_cli.py --sales 4200 --punch-wages 1340 --icao KSFO
```
