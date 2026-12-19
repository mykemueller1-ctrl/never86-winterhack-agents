# Action Shift Plate & Recipe Coster

**A quick, free recipe-cost check for independent restaurant operators.** Paste one dish and the ingredient costs you know. The agent shows the arithmetic and points to the largest priced line so you can verify the portion or recipe.

## Try it

`14-in Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, hot honey $0.48, menu price $16.50`

## What it returns

- The ingredient costs you supplied and their sum.
- A **modeled 3% prep/waste allowance** shown separately from the ingredients.
- Modeled menu prices at 28% and 30% food-cost targets, based on those inputs.
- The largest priced ingredient line and a SHA-256 reference to the prompt.

## Use the result carefully

This is a quick estimate for one recipe. It does not look up live supplier prices or verify portion weights, yields, or waste. The 3% allowance is a placeholder, and the menu-price targets exclude labor, occupancy, tax, payment fees, and delivery fees. Confirm your recipe and own targets before changing a menu price. It does not change a POS or menu.

An empty or unpriced prompt returns a clearly labeled illustrative sample, not a reading of your restaurant’s recipe.

**Continue with Action Shift:** https://app.never86.app/try/recipe?utm_source=asi_one
