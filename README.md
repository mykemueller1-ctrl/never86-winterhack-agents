# Never86'd Action Shift & Community Tap: Open Agentic Web, Voice AI & Nemotron Suite

Built by **Myke Mueller** (3rd-generation restaurant operator at **Community Tap & Pizza** in Fort Dodge, Iowa, and Founder of **Never86'd Action Shift** — [Try Action Shift Free](https://app.never86.app/try)).

Licensed under the **MIT License** (see [`LICENSE`](./LICENSE)).

---

## 1. Open Agentic Web Challenge (`community-tap/` + `action-shift/`)
Two interconnected, browser-native **Open Agentic Websites** (`open-agentic-web-mvp-0.1`, Neuro SAN `.hocon` -> `.network.json`, CRUSE UI, Otari BYOK, and cross-origin `bridge/action-bridge.html` Consent Card delegation):
- **Site 1 — Community Tap & Pizza (`community-tap/`):** Fort Dodge pizza & taproom storefront with lactose-free, vegan, and gluten-free allergen filtering, live cart (`add_to_cart`, `set_cart_quantities`), version-checked `irreversible` simulated order confirmation (`place_demo_order`), and cross-origin partner delegation.
- **Site 2 — Never86'd Action Shift Kitchen Ops (`action-shift/`):** 6 benchmark plate recipes (`+3%` prep waste buffer, `#1` cost driver, `28%/30%` target pricing), `>5.0%` distributor pack-shrinkflation & delivery-shortage credit calculator, version-checked supplier credit memo staging, and brick-deck oven catering prep lead-time estimator shared cross-origin (`callerOrigins: ["*"]`).
- **Stage-1 Judge Conformance Verified:** `Result: PASS. The files and the page meet the Stage 1 criteria` (`S1, M1-M5, L1, N1-N12, F1, R1, P1-P6`).

---

## 2. Twilio Voice AI Hackathon (`twilio-voice-hotline/`)
Hands-free **Twilio ConversationRelay** kitchen loading-dock speakerphone hotline (`interruptible="true"` barge-in) for 6:30 AM foodservice receiving and shift close:
- Catches `>5.0%` pack-size shrinkflation (e.g., 30 lb to 28 lb mozzarella cases) and shorted delivery drops on the spot.
- Models `+14%` loaded shift payroll from spoken POS clock-in wages without faking missing inputs as `$0`.
- Run tests: `python twilio-voice-hotline/test_hotline.py` (`4/4 PASSED`).

---

## 3. Nebius x NVIDIA AI Builder Hackathon (`nebius-nvidia-nemotron/`)
Multi-agent restaurant margin, pack-shrinkflation, and penny plate-costing engine calling **Nebius Token Factory** directly (`https://api.studio.nebius.com/v1/chat/completions`) with **NVIDIA `Llama-3_3-Nemotron-Super-49B-v1`**:
- Deterministic Python financial/unit tools paired with Nemotron Super 49B tool routing.
- Run tests: `python nebius-nvidia-nemotron/test_nemotron_agents.py` (`3/3 PASSED`).
