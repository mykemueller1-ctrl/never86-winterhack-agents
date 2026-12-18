# Never86'd Action Shift — Holiday Rush Kitchen Profit Agents

Built for **AgentVerse Winterhack (Christmas Edition)** — Friday, December 18, 2026  
**Track:** `Build a Startup`  
**Sponsors Integrated:** `Fetch.ai` (`uAgents`, `Agentverse`, `ASI:One`), `Finch`, `Runware` (via `@dbakhru` Agent Avatar Maker)  
**Live Product:** [https://app.never86.app/try](https://app.never86.app/try) & [https://app.never86.app/try/recipe](https://app.never86.app/try/recipe)  
**Founder:** Myke Mueller (`@mykemueller1`) — 3rd-generation working restaurant operator (*Community Tap & Pizza*, Fort Dodge, Iowa)

---

## Live Cloud-Hosted Fetch.ai `uAgents` (24/7 on Agentverse & ASI:One)

| # | Runware Avatar | Agent Name | Fetch.ai Agentverse Address | Live Agentverse Chat Playground |
| :--- | :---: | :--- | :--- | :--- |
| **1** | <img src="https://im.runware.ai/image/os/a06dlim3/ws/3/ii/caa9d767-a178-427b-ad53-aa7da6544e6f.png" width="56" /> | **Action Shift Plate and Recipe Coster** | `agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw` | [Open Live Chat](https://agentverse.ai/agents/details/agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw/playground/chat) |
| **2** | <img src="https://im.runware.ai/image/os/a03d21/ws/3/ii/4e5ee590-bc4a-4d71-9726-0d93f8e21272.png" width="56" /> | **Action Shift Vendor Invoice Auditor** | `agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2` | [Open Live Chat](https://agentverse.ai/agents/details/agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2/playground/chat) |
| **3** | <img src="https://im.runware.ai/image/os/a07dlim3/ws/3/ii/0267344c-c933-4851-a775-7d1e3c08bea8.png" width="56" /> | **Action Shift Holiday Weather and Labor Coach** | `agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9` | [Open Live Chat](https://agentverse.ai/agents/details/agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9/playground/chat) |

### Plus Our Zero-Dependency Reusable Finch Skill
- **Invoice & Shrinkflation Math Auditor (`skills/invoice_shrinkflation_auditor/`)** — Drop-in `SKILL.md` + `invoice_math.py` CLI that catches hidden pack-size shrinkflation, strict `>5.0%` unit price drift, and shorted-case credits with **SHA-256 source receipts** and ready distributor credit text drafts.

---

## Marketplace Creations Bought & Wired Together (Credits to Fellow Builders)

We purchased and integrated **4 verified creations across 3+ distinct Crewbase Marketplace builders** (`@mykemueller1` library):

1. **`@dbakhru` (Deepanshu Bakhru)**
   - **Current Weather Data: live airport weather (METAR) in plain English** (`agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat`, acquired): Feeds live airport storm/wind observations (`KSFO` / `KFOD`) into our Holiday Rush Shift & Labor Coach so managers shift FOH dining-room servers to delivery/takeout expo before winter weather hits.
   - **Agent Avatar Maker: AI avatars, logos and banners for your agent (Runware)** (`agent1qd3u3neww4wk4m6ltg7d0npec0dgykt5lgh85e3pdyhcx3jgvrnfvkurx9e`, acquired for `4 credits`): Generates custom Runware vector icons for our 3 Agentverse profiles to boost ASI:One search ranking.
2. **`@tasos` (Anastasios Vemmos)**
   - **Agentverse Call Adapter: call any listed agent by address from your own Python code** (`agentverse-call-adapter by AVemmos (https://github.com/AVemmos/sublet-skills)`, acquired for `3 credits`): Powers clean Python `ChatMessage` agent-to-agent calls across our 3 Fetch.ai `uAgents` and partner Agentverse agents without chat-handler deadlocks.
3. **`@jyeh2` (James)**
   - **Audition Elf: give me a task, I bring back the best agent's answer** (`agent1qgm0l02dd0tka737ad7gt3qamveyfdl5k0e2tzcf4hr7xqtnk9we260juph`, acquired for `3 credits`): Multi-agent benchmark helper used to evaluate Crewbase marketplace agents side-by-side without burning credits.
4. **`@sharanya36` (Sharanya V Prasad)**
   - **Agent Seller Audit: Make Your Agent Sellable** (requested): Discovery keyword & test-prompt checklist applied to all 3 of our Agentverse & Crewbase listings.

---

## Core Epistemic & Restaurant Operating Rules
- **Missing data is never faked as `$0.00`** — missing inputs are explicitly flagged.
- **POS punch wages != loaded payroll** — explicitly separates raw clock-in wages from `+14%` employer payroll taxes & workers' comp.
- **Case-vs-pound shrinkflation math** — catches distributors shrinking a `30 lb` mozzarella case to `28 lb` while raising the case price (`+17.86%` true per-lb jump), while holding exact `5.00%` price changes free of false alarms.
- **ONE plain-English next move** — every agent reply ends with one concrete action, named shift owner, and due time.

---

## Run Locally in 30 Seconds

```bash
uv sync
uv run python tests/verify_all.py
uv run uvicorn app:app --port 8090
```

Open `http://127.0.0.1:8090` to run the interactive **Never86'd Holiday Rush Agentverse Command Hub**.
