"""
RSI Upgrade #1: Fixes the 58% Agentverse / ASI:One Setup Checklist discovered from visual screenshot inspection.
1. Generates 3 crisp 1320x220 Emerald & Fired Brass PNG banners and uploads them to public GitHub.
2. Updates all 3 Cloud-Hosted Agentverse agents via `PUT /v2/agents/{address}` + `PUT /v1/hosting/agents/{address}` with:
   - Non-truncated <=32-char display names
   - Clean human `@handle`s (`action-shift-plate-coster`, `action-shift-invoice-auditor`, `action-shift-weather-coach`)
   - Keyword-rich ASI:One `profile.description`s
   - Complete `profile.readme`s
   - Preserved Runware `avatar_url`s + new `1320x220` `banner_url`s
   - 3 one-click `starter_prompts` per agent
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
import httpx
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PAT = [l.split("=",1)[1].strip() for l in open(".env",encoding="utf-8") if l.strip().startswith("GITHUB_PAT=")][0]
REPO = "mykemueller1-ctrl/never86-winterhack-agents"


def load_av_token() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("AGENTVERSE_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("Missing AGENTVERSE_API_KEY")


def make_banner(filename: str, title: str, subtitle: str, badge: str) -> Path:
    out_dir = ROOT / "docs" / "banners"
    out_dir.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1320, 220), (17, 59, 43))  # Emerald #113B2B
    draw = ImageDraw.Draw(img)

    # Bottom brass bar + subtle right accent panel
    draw.rectangle([0, 206, 1320, 220], fill=(185, 93, 16))  # Fired Brass #B95D10
    draw.rectangle([1010, 0, 1320, 206], fill=(24, 78, 57))

    try:
        f_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 19)
        f_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)
        f_sub = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
        f_right = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
    except Exception:
        f_badge = f_title = f_sub = f_right = ImageFont.load_default()

    # Brass pill badge
    draw.rounded_rectangle([44, 30, 410, 66], radius=16, fill=(185, 93, 16))
    draw.text((62, 36), badge, fill=(255, 255, 255), font=f_badge)

    draw.text((44, 82), title, fill=(246, 242, 234), font=f_title)
    draw.text((44, 142), subtitle, fill=(210, 228, 218), font=f_sub)

    draw.text((1042, 62), "NEVER86'D", fill=(255, 213, 158), font=f_right)
    draw.text((1042, 98), "ACTION SHIFT", fill=(255, 255, 255), font=f_right)
    draw.text((1042, 138), "app.never86.app/try", fill=(210, 228, 218), font=f_sub)

    out_path = out_dir / filename
    img.save(out_path, format="PNG")
    return out_path


def push_github_file(rel_path: str, local_path: Path) -> str:
    gh_headers = {
        "Authorization": f"Bearer {PAT}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    api_url = f"https://api.github.com/repos/{REPO}/contents/{rel_path}"
    existing = httpx.get(api_url, headers=gh_headers, timeout=15)
    body = {
        "message": f"Add Agentverse profile banner {rel_path}",
        "content": base64.b64encode(local_path.read_bytes()).decode("ascii"),
    }
    if existing.status_code == 200:
        body["sha"] = existing.json()["sha"]
    r = httpx.put(api_url, headers=gh_headers, json=body, timeout=20)
    r.raise_for_status()
    return f"https://raw.githubusercontent.com/{REPO}/main/{rel_path}"


AGENTS = [
    {
        "address": "agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw",
        "name": "Action Shift Plate Coster",
        "handle": "action-shift-plate-coster",
        "banner_file": "banner_plate.png",
        "banner_title": "Action Shift Plate & Recipe Coster",
        "banner_sub": "Input-Based Recipe Estimate  |  Largest Priced Line  |  Modeled Price Targets",
        "badge": "FETCH.AI uAGENT · ASI:ONE CHAT",
        "readme_file": "README_plate.md",
        "description": (
            "Single-recipe cost check for independent restaurants: totals supplied ingredient costs, shows an assumed "
            "3% prep/waste allowance separately, and models 28%/30% menu-price targets. No POS changes."
        ),
        "starter_prompts": [
            "14-in Pepperoni Pizza: 14oz dough $0.72, 4oz sauce $0.44, 7.5oz mozzarella $2.18, 3.5oz pepperoni $1.36, menu price $16.50",
            "Double Smashburger: brioche bun $0.58, two 3oz beef patties $1.94, cheddar $0.42, fries $0.64, menu price $13.00",
            "Show me a sample holiday pizza recipe cost breakdown",
        ],
    },
    {
        "address": "agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2",
        "name": "Action Shift Invoice Auditor",
        "handle": "action-shift-invoice-auditor",
        "banner_file": "banner_invoice.png",
        "banner_title": "Action Shift Vendor Invoice Auditor",
        "banner_sub": "Comparable Unit-Cost Review  |  Billed vs Received  |  Supplier Draft to Verify",
        "badge": "FETCH.AI uAGENT · B2B AUDIT",
        "readme_file": "README_invoice.md",
        "description": (
            "Single-restaurant vendor invoice check: compares clearly marked prior/current unit costs and billed-versus-received "
            "counts. Flags items for review and drafts a supplier question; no credit is presumed owed or sent."
        ),
        "starter_prompts": [
            "Mozzarella last week $84.00 for 30 lb, today $92.40 for 28 lb; Pepperoni billed 3 cases delivered 2 @ $68.00",
            " Ribeye case last week $192.00 for 16 lb, today $214.40 for 15 lb; Fries billed 5 received 4 @ $34.50",
            "Run a sample Friday distributor invoice audit",
        ],
    },
    {
        "address": "agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9",
        "name": "Action Shift Weather Shift Coach",
        "handle": "action-shift-weather-coach",
        "banner_file": "banner_shift.png",
        "banner_title": "Action Shift Weather & Labor Coach",
        "banner_sub": "NOAA + Forecast When Available  |  Supplied Sales + Wages  |  Manager Review",
        "badge": "FETCH.AI uAGENT · LIVE METAR",
        "readme_file": "README_shift.md",
        "description": (
            "Single-restaurant shift check by Never86'd Action Shift: pairs supplied sales and POS punch wages with "
            "live weather when available, labels payroll assumptions, and gives one manager verification step."
        ),
        "starter_prompts": [
            "Friday rush sales $4,200, POS punch wages $1,340 in San Francisco",
            "Winter storm shift sales $3,800, wages $1,280 in Fort Dodge",
            "Saturday dinner rush sales $5,100, wages $1,410 in Chicago",
        ],
    },
]


def main() -> None:
    tok = load_av_token()
    av_headers = {"Authorization": f"Bearer {tok}"}

    for spec in AGENTS:
        addr = spec["address"]
        banner_local = make_banner(spec["banner_file"], spec["banner_title"], spec["banner_sub"], spec["badge"])
        banner_url = push_github_file(f"docs/banners/{spec['banner_file']}", banner_local)

        curr = httpx.get(f"https://agentverse.ai/v2/agents/{addr}", headers=av_headers, timeout=15).json()
        avatar_url = curr.get("profile", {}).get("avatar_url")
        readme_md = (ROOT / "agents" / spec["readme_file"]).read_text(encoding="utf-8")

        # Update hosting name (<=32 chars so zero truncation)
        httpx.put(
            f"https://agentverse.ai/v1/hosting/agents/{addr}",
            headers=av_headers,
            json={"name": spec["name"], "readme": readme_md, "short_description": spec["description"]},
            timeout=20,
        )

        # Update ASI:One / v2/agents full discovery profile!
        v2_payload = {
            "address": addr,
            "name": spec["name"],
            "handle": spec["handle"],
            "profile": {
                "description": spec["description"],
                "readme": readme_md,
                "avatar_url": avatar_url,
                "banner_url": banner_url,
                "starter_prompts": spec["starter_prompts"],
            },
        }
        r_v2 = httpx.put(f"https://agentverse.ai/v2/agents/{addr}", headers=av_headers, json=v2_payload, timeout=20)
        print(f"[{spec['name']}] v2 PUT HTTP {r_v2.status_code} -> {r_v2.text[:220]}")
        verify = httpx.get(f"https://agentverse.ai/v2/agents/{addr}", headers=av_headers, timeout=15).json()
        print(
            "  Verified v2:",
            json.dumps(
                {
                    "name": verify.get("name"),
                    "handle": verify.get("handle"),
                    "has_desc": bool(verify.get("profile", {}).get("description")),
                    "has_readme": bool(verify.get("profile", {}).get("readme")),
                    "avatar_url": verify.get("profile", {}).get("avatar_url"),
                    "banner_url": verify.get("profile", {}).get("banner_url"),
                    "starter_prompts_count": len(verify.get("profile", {}).get("starter_prompts") or []),
                }
            ),
        )


if __name__ == "__main__":
    main()
