# Action Shift Plate & Recipe Coster (by Never86'd)
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

Instant dish, menu, cocktail, and holiday catering recipe costing agent built by 3rd-generation working restaurant operator Myke Mueller (**Never86'd Action Shift** — [Live App](https://app.never86.app/try/recipe) · [2-Min YouTube Demo](https://youtu.be/gLuKjkwtVaU) · [GitHub Repo](https://github.com/mykemueller1-ctrl/never86-winterhack-agents)).

## What It Does
- Parses ingredient lines with weights/portions and costs
- Computes raw food cost + 3% kitchen prep/waste buffer = loaded plate cost
- Identifies the **#1 Cost Driver** and its % share of the plate
- Calculates exact **28%** and **30%** food-cost menu prices + SHA-256 source receipt
- Delivers **ONE plain-English next move** for the kitchen crew

## Example Prompts
- `14-in Holiday Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, 1oz hot honey $0.48, menu price $16.50`
- `Smashburger Plate: brioche bun $0.58, two 3oz beef patties $1.94, American cheese $0.42, fries $0.64, menu price $13.00`
