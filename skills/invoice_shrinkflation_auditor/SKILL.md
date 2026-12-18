---
name: invoice-shrinkflation-auditor
description: Zero-dependency Python skill + CLI for auditing B2B/vendor invoices for hidden pack-size shrinkflation (case-vs-pound math), >5% unit price creep, and delivery shortages with SHA-256 source receipts and supplier credit drafts.
---

# Invoice & Shrinkflation Math Auditor Skill (by Never86'd)

Drop-in zero-dependency skill for Fetch.ai `uAgents`, Finch, Claude Code, and Cursor. Catches the #1 silent margin killer in restaurants, retail, and SMB operations: **vendors shrinking case weights while raising case prices**, plus shorted deliveries.

## Quick Test (Zero API Keys Needed)

```bash
python skills/invoice_shrinkflation_auditor/invoice_math.py \
  --item "Whole-Milk Mozzarella" \
  --prev-price 84.00 --prev-weight 30 --unit lb \
  --curr-price 92.40 --curr-weight 28 \
  --billed-qty 3 --received-qty 2
```

## What It Returns (JSON)
- `sha256_receipt`: Cryptographic digest of the audited input so numbers are never hallucinated
- `true_unit_change_pct`: True per-pound / per-unit cost change (e.g., `+17.86%` when a `$84/30lb` case becomes `$92.40/28lb`)
- `exceeds_5pct_contract_gate`: Strict `> 5.0%` check (exact `5.00%` does not false-alarm)
- `shortage_credit_usd`: Exact dollar credit owed right now for shorted cases
- `supplier_credit_message`: Ready-to-send plain-English text for the distributor rep
