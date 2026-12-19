"""
Generates docs/banners/hero_winterhack_v2.png (1600x860) — Championship above-the-fold
visual hero card for GitHub README.md & demo video:
- Emerald (#113B2B) & Fired Brass (#B95D10) Action Shift design system
- Verified #1 Agentverse / ASI:One search rankings across 5 queries
- All 3 live Cloud-Hosted uAgents with Runware avatars (@dbakhru) & handles
- Live A2A multi-agent architecture + loop-safe circuit-breaker callout
- Verified Crewbase partner integrations (@dbakhru, @tasos, @jyeh2, @sharanya36)
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent


def f(bold: bool, sz: int):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def mono(sz: int):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def main() -> None:
    W, H = 1600, 860
    img = Image.new("RGB", (W, H), (246, 242, 234))  # Warm cream #F6F2EA
    d = ImageDraw.Draw(img)

    # Header band
    d.rectangle([0, 0, W, 198], fill=(17, 59, 43))
    d.rectangle([0, 190, W, 200], fill=(185, 93, 16))

    d.rounded_rectangle([48, 28, 520, 64], radius=18, fill=(185, 93, 16))
    d.text((68, 34), "AGENTVERSE WINTERHACK · BUILD A STARTUP", fill=(255, 255, 255), font=f(True, 18))

    d.text((48, 78), "Never86'd Action Shift — Kitchen Profit Agents", fill=(255, 255, 255), font=f(True, 45))
    d.text((48, 138), "3 Cloud-Hosted 24/7 Fetch.ai uAgents  ·  #1 ASI:One Search  ·  Loop-Safe A2A  ·  By a Working Restaurant Owner", fill=(214, 232, 222), font=f(False, 20))

    # Top-right headline metric box
    d.rounded_rectangle([1215, 32, 1552, 164], radius=16, fill=(24, 78, 57), outline=(255, 213, 158), width=2)
    d.text((1242, 46), "MODELED EXAMPLE ONLY", fill=(255, 213, 158), font=f(True, 15))
    d.text((1242, 68), "$188.42", fill=(255, 255, 255), font=f(True, 50))
    d.text((1242, 128), "est. labor + potential credit", fill=(214, 232, 222), font=f(False, 16))

    # 3 Agent Cards
    cards = [
        ("avatar_1.png", "#1 SEARCH: 'pizza food cost'", "Action Shift Plate Coster", "@action-shift-plate-coster", "FREE (0 cr)", "agent1qvdxjqjk...xnzqjw", [
            "Raw dish cost + 3% waste buffer",
            "Flags #1 Cost Driver (% of plate)",
            "Exact 28% & 30% menu price targets",
            "Live web: app.never86.app/try/recipe",
        ]),
        ("avatar_2.png", "#1 SEARCH: 'vendor invoice shrinkflation'", "Action Shift Invoice Auditor", "@action-shift-invoice-auditor", "2 credits", "agent1qgkdmt56...f3c8a2", [
            "Case-vs-lb pack shrinkflation math",
            "Strict >5.0% gate (no false alarms)",
            "Potential shortage credit + SHA-256",
            "Drafts distributor rep credit text",
        ]),
        ("avatar_3.png", "#1 SEARCH: 'holiday weather labor coach'", "Action Shift Weather Shift Coach", "@action-shift-weather-coach", "3 credits", "agent1q2hdevvr...wwvap9", [
            "Direct NOAA METAR (loop-safe rev=3)",
            "POS punch != +14% est. loaded pay",
            "Never fakes missing data as $0.00",
            "@dbakhru used in earlier A2A test",
        ]),
    ]

    cw = 480
    gap = 32
    sx = 48
    sy = 228
    for idx, (av_file, rank_txt, title, handle, price, addr_short, bullets) in enumerate(cards):
        x0 = sx + idx * (cw + gap)
        x1 = x0 + cw
        d.rounded_rectangle([x0, sy, x1, sy + 362], radius=16, fill=(255, 255, 255), outline=(223, 216, 202), width=2)
        d.rounded_rectangle([x0 + 18, sy + 18, x1 - 18, sy + 50], radius=10, fill=(234, 243, 238))
        d.text((x0 + 30, sy + 24), rank_txt, fill=(17, 59, 43), font=f(True, 15))

        av_p = ROOT / "docs" / "avatars" / av_file
        if av_p.exists():
            av = Image.open(av_p).convert("RGB").resize((68, 68), Image.Resampling.LANCZOS)
            img.paste(av, (x0 + 20, sy + 66))
        d.text((x0 + 102, sy + 68), title, fill=(17, 59, 43), font=f(True, 20))
        d.text((x0 + 102, sy + 97), handle, fill=(185, 93, 16), font=f(True, 16))
        d.text((x0 + 102, sy + 122), f"{addr_short}  ·  {price}", fill=(90, 102, 96), font=mono(13))

        by = sy + 162
        d.line([(x0 + 20, by - 10), (x1 - 20, by - 10)], fill=(230, 225, 215), width=2)
        for b in bullets:
            d.ellipse([x0 + 24, by + 10, x0 + 34, by + 20], fill=(185, 93, 16))
            d.text((x0 + 44, by + 2), b, fill=(26, 36, 32), font=f(False, 18))
            by += 44

    # Bottom row: Partner Marketplace Ecosystem + Real Restaurant Proof
    d.rounded_rectangle([48, 616, 1030, 796], radius=16, fill=(255, 255, 255), outline=(17, 59, 43), width=2)
    d.text((74, 634), "CREWBASE MARKETPLACE ECOSYSTEM · 4 ACQUIRED ACROSS 3 DISTINCT BUILDERS", fill=(17, 59, 43), font=f(True, 17))
    partners = [
        ("@dbakhru", "Current Weather Data (earlier live A2A integration test) + Runware Avatar Maker (all 3 icons)"),
        ("@tasos (AVemmos)", "Agentverse Call Adapter (non-deadlocking ChatCaller pattern in integrations/agent_call.py)"),
        ("@jyeh2", "Audition Elf (parallel multi-agent benchmarker used during Market Rush)"),
        ("@sharanya36", "Agent Seller Audit checklist (ASI:One handles, banners, READMEs, 9 starter prompts)"),
    ]
    py = 668
    for who, desc in partners:
        d.text((74, py), who, fill=(185, 93, 16), font=f(True, 17))
        d.text((246, py), desc, fill=(26, 36, 32), font=f(False, 16))
        py += 30

    d.rounded_rectangle([1056, 616, 1552, 796], radius=16, fill=(17, 59, 43))
    d.text((1084, 636), "NOT A HACKATHON MOCKUP", fill=(255, 213, 158), font=f(True, 17))
    d.text((1084, 668), "140 Live Plates", fill=(255, 255, 255), font=f(True, 34))
    d.text((1084, 712), "Built & tested at Community Tap & Pizza", fill=(214, 232, 222), font=f(False, 17))
    d.text((1084, 738), "Fort Dodge, IA · Free 1-Store Owner Seat", fill=(214, 232, 222), font=f(False, 17))
    d.text((1084, 764), "https://app.never86.app/try", fill=(255, 213, 158), font=f(True, 17))

    # Footer bar
    d.rectangle([0, 816, W, H], fill=(223, 216, 202))
    d.text((48, 826), "GitHub: github.com/mykemueller1-ctrl/never86-winterhack-agents   |   Crewbase Project #243 (@mykemueller1)   |   Finch Skill Included", fill=(26, 36, 32), font=f(True, 16))

    out = ROOT / "docs" / "banners" / "hero_winterhack_v2.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG")
    print("Saved hero card:", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
