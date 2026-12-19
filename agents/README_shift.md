# Action Shift Holiday Rush Weather & Labor Coach (by Never86'd)
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

Loop-safe (`rev=3`) restaurant & retail shift labor coach fetching live NOAA airport weather (`METAR`) directly and pairing it with tonight's sales pace and POS punch wages ([Live App](https://app.never86.app/try) · [2-Min YouTube Demo](https://youtu.be/gLuKjkwtVaU) · [GitHub Repo](https://github.com/mykemueller1-ctrl/never86-winterhack-agents)). Credits `@dbakhru`'s Current Weather Data agent for earlier live A2A integration testing and `@tasos` (`AVemmos`) for the non-deadlocking `ChatCaller` adapter.

## Epistemic Guarantees
- Missing inputs are **never faked as $0**
- Explicitly separates **POS punch wages** from **+14% estimated loaded payroll** (payroll taxes & workers' comp)
- Hardened stateless-worker peer loop guard (`BLOCKED_LOOP_PEERS` + `ctx.storage` rate limit)
- Outputs **ONE plain-English mid-shift action** with a named manager and due time

## Example Prompts
- `Friday rush sales $4,200, POS punch wages $1,340 in San Francisco`
- `Holiday snow shift sales $3,600, wages $1,240 in Fort Dodge`
