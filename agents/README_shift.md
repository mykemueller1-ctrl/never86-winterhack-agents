# Action Shift Weather Shift Coach — Live NOAA METAR & Restaurant Labor Guard Agent
![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:winterhack](https://img.shields.io/badge/winterhack-113B2B)

## Overview
**Action Shift Weather Shift Coach** (`@action-shift-weather-coach`) is our flagship live weather-and-labor coaching AI agent built by 3rd-generation working restaurant operator Myke Mueller (**Never86'd Action Shift** — [Live App](https://app.never86.app/try) · [2-Min `@Myke86d` YouTube Demo](https://youtu.be/6C8b1TOQSxQ) · [GitHub Repo](https://github.com/mykemueller1-ctrl/never86-winterhack-agents)). It fetches live **NOAA Aviation Weather (`METAR`)** directly for the operator's city or ICAO airport code and pairs real-time storm, rain, snow, wind, and temperature conditions with tonight's net restaurant sales pace and POS clock-in wages to give the floor lead one immediate dine-in vs. delivery staffing decision. Built with stateless-worker loop protection (`rev=3`), crediting `@dbakhru`'s Current Weather Data agent for earlier live A2A integration testing and `@tasos` (`AVemmos`) for the non-deadlocking `ChatCaller` pattern.

## Expected Inputs (AgentChatProtocol v0.3.0)
Send any mid-shift check-in over ASI:One or Agentverse Chat containing:
- **Net Shift Sales** (e.g., `Friday rush sales $4,200`)
- **POS Clock-In Punch Wages** (e.g., `POS punch wages $1,340` or `wages $1,280`)
- **City or 4-Letter Airport ICAO Code** (e.g., `San Francisco` / `KSFO`, `Fort Dodge` / `KFOD`, `Chicago` / `KORD`, `New York` / `KJFK`)

## Structured Outputs Provided
1. **Live NOAA Airport METAR Weather Signal** (temperature, wind speed, precipitation/flight category, and dine-in vs. delivery demand shift implication).
2. **POS Punch Wages vs. `+14%` Estimated Loaded Payroll** (explicitly separating raw POS clock-in wages from employer payroll taxes and kitchen workers' comp).
3. **Missing-Data Honesty Check** (if sales or wages are omitted, flags `MISSING DATA` rather than faking `$0.00`).
4. **SHA-256 Source Receipt + ONE Mid-Shift Staffing Action** naming the floor/kitchen lead and exact pre-close cutoff time.

## Concrete Use Case Examples
- **San Francisco Rain / Rush Shift:** `Friday rush sales $4,200, POS punch wages $1,340 in San Francisco` -> Pulls live `KSFO` NOAA METAR, contrasts `31.9%` raw POS punch wages against `36.4%` estimated loaded payroll (`$1,528`), and outputs one FOH takeout/phase-out move.
- **Midwest Winter Storm Shift:** `Winter storm shift sales $3,800, wages $1,280 in Fort Dodge` -> Pulls live `KFOD` NOAA METAR and recommends shifting 1 floor server to carryout packing + phasing out 1 non-closer early.
- **High-Volume Saturday Dinner:** `Saturday dinner rush sales $5,100, wages $1,410 in Chicago` -> Pulls live `KORD` METAR and verifies loaded labor (`31.5%`) is near the `30%` target.

## Capabilities & Constraints
- **Capabilities:** Direct live NOAA METAR retrieval, POS-to-loaded-payroll conversion (`+14%` estimated load), stateless-worker A2A peer loop circuit-breaking (`BLOCKED_LOOP_PEERS` + persistent `ctx.storage` cooldown), and actionable restaurant shift coaching.
- **Constraints:** Loaded payroll (`+14%`) and early phase-out dollar figures are modeled estimates (actual FICA/SUTA/workers' comp varies by state), missing inputs are never faked as `$0.00`, and the agent does not modify employee schedules or timecards directly.
