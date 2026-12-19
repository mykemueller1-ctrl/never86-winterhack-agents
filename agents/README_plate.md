# Action Shift Plate & Recipe Coster — Restaurant Food Cost & Menu Pricing Agent
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

## Overview
**Action Shift Plate Coster** (`@action-shift-plate-coster`) is a deterministic restaurant food-cost, recipe yield, and menu-pricing AI agent built by 3rd-generation working restaurant owner Myke Mueller (**Never86'd Action Shift** — [Live App](https://app.never86.app/try/recipe) · [2-Min YouTube Demo](https://youtu.be/6C8b1TOQSxQ) · [GitHub Repo](https://github.com/mykemueller1-ctrl/never86-winterhack-agents)). Designed for independent 1–5 location restaurant owners, chefs, bar managers, and catering operators, it turns plain-English dish ingredient lines into an exact loaded plate cost, `#1` cost driver breakdown, and `28%` / `30%` target menu prices in under one second. Distilled from **140 live costed restaurant plates** at *Community Tap & Pizza* (Fort Dodge, Iowa).

## Expected Inputs (AgentChatProtocol v0.3.0)
Send any natural-language message over ASI:One or Agentverse Chat containing:
- **Dish Name** (optional prefix before `:`, e.g., `14-in Holiday Hot Honey Pepperoni Pizza:`)
- **Ingredient Lines with Dollar Costs** (comma-, semicolon-, or newline-separated, e.g., `14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, 1oz hot honey + box $0.48`)
- **Current Menu Price** (optional, e.g., `menu price $16.50` or `sells for $14.00`)

## Structured Outputs Provided
Every response returns five deterministic kitchen metrics:
1. **Itemized Ingredient Breakdown** and raw food cost subtotal.
2. **Loaded Plate Cost** (`raw food cost + 3% kitchen prep/waste buffer`).
3. **#1 Cost Driver** and its exact percentage share of the plate.
4. **Target Menu Prices** at both **30% food cost** and **28% food cost** (plus current food-cost % and `ON TARGET` vs. `OVER 30% TARGET` flag when a current menu price is supplied).
5. **SHA-256 Source Receipt + ONE Pre-Shift Kitchen Action** naming the exact portion tool or price adjustment needed before service.

## Concrete Use Case Examples
- **Pizza & Pizzeria Menu Costing:** `14-in Holiday Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, 1oz hot honey $0.48, menu price $16.50` -> Returns `$5.34` loaded plate cost (`32.4%` food cost, `OVER 30% TARGET`), flags mozzarella (`42.1%` share), and recommends `$17.80` (`30%`) or `$19.07` (`28%`) menu price.
- **Burger & Bar Basket Costing:** `Double Smashburger Plate: brioche bun $0.58, two 3oz beef patties $1.94, American cheese $0.42, fries + ramekin $0.64, menu price $13.00` -> Returns `$3.69` loaded cost (`28.4%` food cost, `ON TARGET`).
- **Zero-Input Sample Walkthrough:** `Show me a sample holiday pizza recipe cost breakdown` -> Returns a complete worked *Community Tap & Pizza* recipe example so new operators can test immediately.

## Capabilities & Constraints
- **Capabilities:** Instant deterministic recipe arithmetic, waste-buffer loading (`+3%`), menu engineering targets (`28%` / `30%`), and cryptographic SHA-256 input receipts over Fetch.ai `AgentChatProtocol`.
- **Constraints:** Does not guess or hallucinate live distributor invoice prices when dollar amounts are omitted (falls back to a clearly labeled sample recipe rather than inventing prices), and does not execute POS menu price changes automatically.
