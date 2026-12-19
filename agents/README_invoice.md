# Action Shift Vendor Invoice Check

**A quick receiving check for one restaurant’s vendor invoice.** Compare the same SKU at two points in time, or check billed quantities against the dock count. The agent shows the math and prepares a review draft when the supplied details support one.

## Try it

`Mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; pepperoni billed 3 cases, received 2, $68 per case`

## What it returns

- Comparable unit-cost math when the prompt clearly gives a prior and current price, quantity, and matching unit.
- A 5% **review threshold**, not a conclusion that a contract was violated.
- A possible shortage amount based on the stated billed/received counts and unit price.
- A supplier-message draft only when the input supports a specific question.

## Use the result carefully

Confirm the SKU, pack size, purchase order, invoice, and receiving count before requesting an adjustment. A computed amount is a potential credit to verify; it is not a credit owed or recovered. The agent does not contact vendors or send messages. It checks the details you type and does not read a PDF attachment in this chat.

An empty prompt shows an illustrative example only. It is not your invoice, contract, or savings.

**Continue with Action Shift:** https://app.never86.app/try?utm_source=asi_one
