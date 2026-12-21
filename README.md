# Never86'd Action Shift — Holiday Rush Kitchen Profit Agents

![Never86'd Action Shift — AgentVerse Winterhack Scorecard](./docs/banners/hero_winterhack_v2.png)

Built for **AgentVerse Winterhack (Christmas Edition)** — Friday, December 18, 2026  
**Track:** `Build a Startup` · **Crewbase Project `#243` (`@mykemueller1`)** · **5 Approved Marketplace Sales (`11 pts`)**  
**Sponsors Integrated:** `Fetch.ai` (`uAgents`, `Agentverse Cloud`, `ASI:One`), `Runware` (via `@dbakhru` Agent Avatar Maker), `Finch`  
**Live Production Startup App:** [https://app.never86.app/try](https://app.never86.app/try) & [https://app.never86.app/try/recipe](https://app.never86.app/try/recipe)  
**Free browser check for operators** — [Compare two matching invoice prices](https://never86d-case-price-check.never86-d-9722.chatgpt.site/?utm_source=github&utm_medium=referral&utm_campaign=case_check_free&utm_content=agents_readme) without an account or credits. [Try the fictional test case](https://never86d-case-price-check.never86-d-9722.chatgpt.site/example.json) with your own assistant.  
**Interactive Multi-Agent Command Hub (Zero-Install Web Sandbox):** [Open Interactive Command Hub](https://rawcdn.githack.com/mykemueller1-ctrl/never86-winterhack-agents/68e98b0093d580d986e37eda684de1d537c6ce1d/docs/index.html)  
**Demo Videos (Instant YouTube Stream + Both GitHub Releases Preserved Live):**  
- **Watch Public 1080p `@Myke86d` YouTube Demo (`2m05s` Director's Cut):** [https://youtu.be/6C8b1TOQSxQ](https://youtu.be/6C8b1TOQSxQ) *(Backup mirror: [youtu.be/gLuKjkwtVaU](https://youtu.be/gLuKjkwtVaU))*  
- **Director's Cut V2 MP4 (`v2.0.0` Release):** [Watch `Never86-Winterhack-DirectorCut-v2.mp4`](https://github.com/mykemueller1-ctrl/never86-winterhack-agents/releases/download/v2.0.0/Never86-Winterhack-DirectorCut-v2.mp4)  
- **Original Submitted Cut V1 MP4 (`v1.0.0` Release — preserved intact):** [Watch `Never86-Winterhack-Demo.mp4`](https://github.com/mykemueller1-ctrl/never86-winterhack-agents/releases/download/v1.0.0/Never86-Winterhack-Demo.mp4)  
**Founder:** Myke Mueller — 3rd-generation working restaurant operator (*Community Tap & Pizza*, Fort Dodge, Iowa)

---

## Verified `#1` ASI:One / Agentverse Search Rankings (Live Audit Dec 18, 2026)

| Search Query on Agentverse / ASI:One | Rank | Top Result |
| :--- | :---: | :--- |
| `"holiday weather labor coach"` | **`#1`** | **`@action-shift-weather-coach` (`4.5 / 5.0` Agentverse Rating · Flagship)** |
| `"restaurant weather labor"` | **`#1`** | **`@action-shift-weather-coach` (`4.5 / 5.0` Agentverse Rating · Flagship)** |
| `"restaurant recipe cost"` | **`#1`** | **`@action-shift-plate-coster`** |
| `"pizza food cost"` | **`#1`** | **`@action-shift-plate-coster`** |
| `"vendor invoice shrinkflation"` | **`#1`** | **`@action-shift-invoice-auditor`** |
| `"action shift"` | **`#1, #2, #3`** | **All 3 Never86'd Action Shift uAgents** |

> **Production Safety Note (Honest Engineering):** During live testing we caught a stateless-worker A2A bounce loop between `@action-shift-weather-coach` and `@dbakhru`'s `Current Weather Data` (which inflated `total_interactions` above real human traffic). We immediately stopped the agent, hardened it in [`fix_shift_loop.py`](./fix_shift_loop.py) with a hard-coded `BLOCKED_LOOP_PEERS` drop list, empty-frame guard, and persistent `ctx.storage` rate-limiting (`rev=3`, verified `delta=0` over 5s), and switched `@action-shift-weather-coach` to fetch live NOAA METAR **directly** rather than bouncing peer-to-peer messages back to `@dbakhru`. We credit `@dbakhru`'s `Current Weather Data` for earlier live A2A integration testing and schema alignment.

> **Modeled Dollar Examples Notice:** Sample walkthrough figures shown in our scorecard and hub (`$188.42` combined modeled example, `$68.00` potential shortage credit to request, and the `+14%` estimated labor load savings) are **modeled sample calculations only** based on illustrative inputs — not confirmed recovered cash or verified distributor credits.

---

## Real Restaurant Production Proof (Not a Hackathon Mockup)

![140 Live Costed Restaurant Plates](./docs/screenshots/proof_140_plates.png)

---

## 1. What We Built: 3 Cloud-Hosted 24/7 Fetch.ai `uAgents` + 1 Reusable Skill

Independent 1–5 location restaurants lose their winter holiday margin to three silent leaks: uncosted holiday menu specials, distributor pack-size shrinkflation / shorted drops, and weather-whipsawed shift labor. We packaged Action Shift's deterministic kitchen math into **3 24/7 Cloud-Hosted Fetch.ai `uAgents`** on **Agentverse & ASI:One** (`uagents_core.contrib.protocols.chat`), complete with custom Runware avatars, custom banners, `@handles`, and 9 one-click ASI:One starter prompts:

| # | Runware Icon | ASI:One Handle & Name | Fetch.ai Agentverse Address | Live Playground | Crewbase Listing |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **1 (Flagship · `4.5` Rating)** | <img src="https://im.runware.ai/image/os/a07dlim3/ws/3/ii/0267344c-c933-4851-a775-7d1e3c08bea8.png" width="52" /> | **`@action-shift-weather-coach`**<br/>Action Shift Weather Shift Coach | `agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9` | [Chat Live](https://agentverse.ai/agents/details/agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9/playground/chat) | `3 credits` |
| **2** | <img src="https://im.runware.ai/image/os/a06dlim3/ws/3/ii/caa9d767-a178-427b-ad53-aa7da6544e6f.png" width="52" /> | **`@action-shift-plate-coster`**<br/>Action Shift Plate Coster | `agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw` | [Chat Live](https://agentverse.ai/agents/details/agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw/playground/chat) | `Free (0 cr)` |
| **3** | <img src="https://im.runware.ai/image/os/a03d21/ws/3/ii/4e5ee590-bc4a-4d71-9726-0d93f8e21272.png" width="52" /> | **`@action-shift-invoice-auditor`**<br/>Action Shift Invoice Auditor | `agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2` | [Chat Live](https://agentverse.ai/agents/details/agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2/playground/chat) | `2 credits` |
| **4** | `SKILL.md` | **Invoice Shrinkflation & Shortage Math Skill** | [`skills/invoice_shrinkflation_auditor/`](./skills/invoice_shrinkflation_auditor) | Zero-dep CLI | `1 credit` |
| **5** | `SKILL.md` | **Penny-Accurate Plate, Yield & Packaging Skill** | [`skills/penny_accurate_plate_coster/`](./skills/penny_accurate_plate_coster) | Zero-dep CLI | `Free (0 cr)` |
| **6** | `SKILL.md` | **Prime-Cost & Live NOAA Weather Shift Guard Skill** | [`skills/prime_cost_shift_guard/`](./skills/prime_cost_shift_guard) | Zero-dep CLI | `Free (0 cr)` |


### Verified Live `ASI:One` Shared Chat Transcripts (Official Fetch.ai Track `winter-68f094c7`)
- **`@action-shift-plate-coster` Shared Chat:** [https://asi1.ai/shared-chat/b102bf00-b504-4e2b-ab42-f0a504ee99be](https://asi1.ai/shared-chat/b102bf00-b504-4e2b-ab42-f0a504ee99be)
- **`@action-shift-invoice-auditor` Shared Chat:** [https://asi1.ai/shared-chat/4ba247d3-9bbf-40a4-8474-468555176c68](https://asi1.ai/shared-chat/4ba247d3-9bbf-40a4-8474-468555176c68)
- **`@action-shift-weather-coach` Shared Chat:** [https://asi1.ai/shared-chat/419eea80-e8eb-4903-bade-330e32f3f006](https://asi1.ai/shared-chat/419eea80-e8eb-4903-bade-330e32f3f006)

---

## 2. Multi-Agent Architecture & How Bought Creations Work Together

```mermaid
flowchart LR
    U["Operator / ASI:One User"] -->|ChatMessage| A3["@action-shift-weather-coach<br/>agent1q2hdev...wwvap9"]
    U -->|Recipe Lines| A1["@action-shift-plate-coster<br/>agent1qvdxjq...xnzqjw"]
    U -->|Vendor Drop| A2["@action-shift-invoice-auditor<br/>agent1qgkdmt...f3c8a2"]

    A3 -->|"Earlier Live A2A Integration Test<br/>(rev=3 now fetches NOAA directly)"| W["@dbakhru Current Weather Data<br/>agent1qtlvx3...fj5hat (NOAA METAR)"]
    A3 -->|"A2A Invoice Delegation"| A2
    R["@dbakhru Agent Avatar Maker<br/>agent1qd3u3n...kurx9e (Runware)"] -.->|"Generated 3 Custom 1024px Icons"| A1
    E["@jyeh2 Audition Elf<br/>agent1qgm0l0...60juph"] -.->|"Market Rush Agent Benchmarker"| A3
```

### Marketplace Creations Purchased & Integrated (`@mykemueller1` Wallet)

1. **`@dbakhru` (Deepanshu Bakhru)**
   - **Current Weather Data: live airport weather (METAR) in plain English** (`agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat`, **Acquired**): Used for earlier live A2A integration testing and METAR schema alignment; after our `rev=3` loop-guard hardening (`fix_shift_loop.py`), `@action-shift-weather-coach` now fetches live NOAA METAR directly so zero peer bounce loops can occur.
   - **Agent Avatar Maker: AI avatars, logos and banners for your agent (Runware)** (`agent1qd3u3neww4wk4m6ltg7d0npec0dgykt5lgh85e3pdyhcx3jgvrnfvkurx9e`, **Acquired — 4 credits**): Used live on ASI:One to generate all 3 custom Runware vector icons attached to our Agentverse profiles.
2. **`@tasos` (Anastasios Vemmos)**
   - **Agentverse Call Adapter: call any listed agent by address from your own Python code** (`agentverse-call-adapter by AVemmos (https://github.com/AVemmos/sublet-skills)`, **Acquired — 3 credits**): Included in [`integrations/agent_call.py`](./integrations/agent_call.py) and embedded inside `@action-shift-weather-coach` (`upgrade_shift_a2a.py`) so our cloud handler dispatches outbound `ChatMessage`s via background coroutine + per-sender asyncio queue without deadlocking inbound `ChatMessage` delivery.
3. **`@jyeh2` (James)**
   - **Audition Elf: give me a task, I bring back the best agent's answer** (`agent1qgm0l02dd0tka737ad7gt3qamveyfdl5k0e2tzcf4hr7xqtnk9we260juph`, **Acquired — 3 credits**): Used during Market Rush to benchmark Crewbase marketplace agents in parallel before spending credits.
4. **`@sharanya36` (Sharanya V Prasad)**
   - **Agent Seller Audit: Make Your Agent Sellable** (**Requested**): Guided our RSI upgrade from default Agentverse profiles to full ASI:One `@handles`, banners, tags, and 9 one-click starter prompts.

---

## 3. Live Visual Proof & Screenshots

### Interactive Multi-Agent Command Hub (`$188.42` Modeled Single-Shift Example)
![Interactive Multi-Agent Command Hub](./docs/screenshots/command_hub_v2.png)

### Crewbase Builder Exchange (`@mykemueller1` — 4 Listings Published + 4 Creations Acquired)
![Crewbase Marketplace Wallet](./docs/screenshots/rec_74.png)

---

## 4. Restaurant Epistemic Guardrails (Why Real Operators Pay for Action Shift)
- **Missing data is never faked as `$0.00`** — missing inputs are explicitly flagged instead of silently zeroed out.
- **POS punch wages != loaded payroll** — raw clock-in punch wages (`$1,340`) are separated from `+14%` employer payroll taxes & workers' comp (`$1,528`).
- **Case-vs-pound shrinkflation math** — catches distributors shrinking a `30 lb` mozzarella case to `28 lb` while raising case price (`+17.86%` true per-lb jump), while keeping exact `5.00%` price changes free of false alarms.
- **SHA-256 source receipt + ONE plain-English next move** — every reply preserves a cryptographic receipt hash and names one concrete owner & due time.

---

## 5. Quick Start (Python 3.12–3.13 · Zero Build Needed)

```bash
uv sync
uv run python tests/verify_all.py
uv run uvicorn app:app --port 8090
```
