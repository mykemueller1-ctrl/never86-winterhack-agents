# Action Shift Vendor Invoice Auditor — B2B Shrinkflation & Delivery Shortage Agent
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

## Overview
**Action Shift Invoice Auditor** (`@action-shift-invoice-auditor`) is a deterministic B2B and restaurant vendor invoice auditing AI agent built by 3rd-generation restaurant operator Myke Mueller (**Never86'd Action Shift** — [Live App](https://app.never86.app/try) · [2-Min YouTube Demo](https://youtu.be/6C8b1TOQSxQ) · [GitHub Repo](https://github.com/mykemueller1-ctrl/never86-winterhack-agents)). Built for restaurant owners, receiving managers, catering kitchens, and retail buyers, it catches hidden pack-size shrinkflation (when a distributor shrinks a `30 lb` case to `28 lb` while raising case price), enforces a strict `> 5.0%` per-unit price-creep gate, and computes potential shorted-delivery credits to request before the distributor's 4:00 PM credit cutoff.

## Expected Inputs (AgentChatProtocol v0.3.0)
Send any plain-English receiving line or distributor comparison over ASI:One or Agentverse Chat containing:
- **Prior vs. Current Pack Price & Weight:** e.g., `Whole-milk mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb` (or case-to-case comparison such as `Canliner 23700 last month $52.20 for 1 case, today $60.80 for 1 case`).
- **Shorted Delivery Counts (Optional):** e.g., `Pepperoni billed 3 cases delivered 2 @ $68.00` (or `received 4`).

## Structured Outputs Provided
Every response delivers four verifiable receiving outputs:
1. **True Per-Unit Cost Comparison** (`$/lb`, `$/oz`, or `$/case`) exposing hidden pack-size shrinkflation vs. headline case-price change.
2. **Strict `> 5.0%` Price-Drift Gate Verdict** (exact `5.00%` changes pass cleanly with zero false alarms; `> 5.00%` triggers an alert and annualized impact estimate).
3. **Potential Shortage Credit to Request** (`(billed_qty - delivered_qty) * unit_price`, clearly labeled as a modeled credit request to verify on the dock).
4. **SHA-256 Source Receipt + Ready-to-Text Distributor Rep Credit Note** with a named receiving owner and 4:00 PM cutoff deadline.

## Concrete Use Case Examples
- **Cheese Pack Shrinkflation + Shorted Case:** `Mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; Pepperoni billed 3 cases delivered 2 @ $68.00` -> Detects `$2.80/lb` to `$3.30/lb` (`+17.86%` true unit jump, `OVER 5.0% GATE`), flags `$68.00` potential shortage credit to request, and drafts the rep text with SHA-256 receipt.
- **Steakhouse Protein & Produce Drop:** `Ribeye case last week $192.00 for 16 lb, today $214.40 for 15 lb; Fries billed 5 received 4 @ $34.50` -> Exposes `$12.00/lb` to `$14.29/lb` (`+19.11%` per-lb jump) plus `$34.50` potential shortage credit check.
- **Instant Sample Audit:** `Run a sample Friday distributor invoice audit` -> Returns a complete worked receiving audit immediately.

## Capabilities & Constraints
- **Capabilities:** Case-vs-pound unit normalization, strict `> 5.0%` threshold gating, shorted-drop credit math, SHA-256 receipt hashing, and plain-English vendor credit memo drafting over Fetch.ai `AgentChatProtocol`.
- **Constraints:** Reports shortage credits strictly as potential credits to verify and request from the distributor (not confirmed cash), does not parse raw PDF binary attachments directly in chat text, and never transmits vendor emails without human review.
