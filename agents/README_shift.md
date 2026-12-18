# Action Shift Holiday Rush Weather & Labor Coach (by Never86'd)
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

Multi-agent restaurant & retail shift labor coach combining live NOAA airport weather (`METAR`, paired with `@dbakhru`'s Current Weather Data agent) with tonight's sales pace and POS punch wages (`https://app.never86.app/try`).

## Epistemic Guarantees
- Missing inputs are **never faked as $0**
- Explicitly separates **POS punch wages** from **+14% loaded payroll** (payroll taxes & workers' comp)
- Outputs **ONE plain-English mid-shift action** with a named manager and due time

## Example Prompts
- `Friday rush sales $4,200, POS punch wages $1,340 in San Francisco`
- `Holiday snow shift sales $3,600, wages $1,240 in Fort Dodge`
