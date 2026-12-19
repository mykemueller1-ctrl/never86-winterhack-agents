---
name: penny-accurate-plate-coster
description: >-
  Deterministic restaurant plate, prep-yield, and to-go packaging coster distilled from 180 days and
  140 live plates built at Community Tap & Pizza (Never86'd Action Shift). Prevents case-vs-ounce
  double-multiplication, accounts for smoked/prep cooking-loss yield % and hidden ramekin/box costs,
  and outputs #1 cost driver + 28%/30% target menu prices with a SHA-256 receipt.
---

# Penny-Accurate Restaurant Plate, Yield & Packaging Coster Skill

Built from **140 live costed restaurant plates** in **Never86'd Action Shift** (`https://app.never86.app/try/recipe`).

## 4 Non-Negotiable Kitchen Math Rules
1. **Unit Price vs. Extended Case Total:** A `6/3 LB` case (`18 lb` = `288 oz`) at `$99.67` is `$0.3461/oz` — never multiply by order quantity twice.
2. **Cooking Loss / Yield %:** Raw brisket or wings lose `22%–38%` in the smoker/fryer (`edible_oz_cost = as_purchased_oz_cost / yield_ratio`).
3. **Full-Plate Reality:** Include 2 oz ranch/marinara portion cups + lids + basket liners/boxes (`$0.28–$0.65` silent margin bleed) plus `+3%` kitchen waste buffer.
4. **Never Fake Unknowns as `$0.00`:** Any unpriced item is flagged `UNKNOWN_COST` rather than zeroed out.

## Zero-Dependency CLI Usage
```bash
python skills/penny_accurate_plate_coster/plate_coster_cli.py --menu-price 16.50 "Mozzarella:2.18" "Pepperoni:1.36" "Dough:0.72" "Sauce:0.44" "Hot Honey + Box:0.48"
```
