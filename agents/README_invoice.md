# Action Shift Vendor Invoice & Shrinkflation Auditor (by Never86'd)
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

Deterministic B2B & restaurant vendor invoice auditor on the Fetch.ai Agent Chat Protocol (`https://app.never86.app/try`).

## What It Does
- Catches hidden **pack-size shrinkflation** (case-vs-pound math, e.g. `$84.00 / 30 lb` -> `$92.40 / 28 lb` = `+17.86%` true per-lb jump)
- Enforces strict `> 5.0%` price-drift gates (exact `5.00%` never false-alarms)
- Calculates immediate dollar credit owed on shorted deliveries (`billed` vs. `received`)
- Preserves a **SHA-256 cryptographic receipt** of the raw input and drafts a ready-to-send supplier credit message

## Example Prompt
- `Whole-milk mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; Pepperoni billed 3 cases delivered 2 @ $68.00`
