"""
Builds Never86-Winterhack-DirectorCut-v2.mp4 (1920x1080, 30fps, H.264 + AAC 48kHz stereo, ~2:05):
Combines Myke's BEST finished, great-font, real-voice audit videos into ONE cohesive championship entry:
  1. [0:00-0:16] Green Peppers VIRAL V4 (left 608x1080) + Live Agentverse Scorecard panel (right 1312x1080)
  2. [0:16-0:28] Canliner 23700 Audit V3 ($52.20 -> $60.80, +16.48%) + Invoice Auditor & Skill panel
  3. [0:28-0:41] Check the Trash Bags (FINAL) + Crewbase Partner Ecosystem panel (@dbakhru, @tasos, @jyeh2, @sharanya36)
  4. [0:41-1:57] Full-screen 1920x1080 YPO Iowa Founder Pitch (Myke Mueller, emerald badges & crisp captions)
  5. [1:57-2:05] 8s 1920x1080 Closing Hero Scorecard (hero_winterhack_v2.png) w/ subtle audio fade
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
GP_V4 = Path(r"C:\Users\Owner\Documents\Codex\2026-12-02\up-to-speed-get-my-google\outputs\Google-Action-Shift-Green-Peppers-VIRAL-V4.mp4")
CANLINER = Path(r"C:\Users\Owner\.gemini\antigravity\brain\7b2e9e53-3672-4275-9a32-d5c87eeca7e1\scratch\dec3_canliner_preview\v3_ev_mux.mp4")
TRASH = Path(r"C:\Users\Owner\Documents\Codex\2026-10-02\referenced-chatgpt-conversation-this-is-an-2\outputs\personal-trash-bags-2026-10-26\myke-check-the-trash-bags-FINAL.mp4")
YPO = Path(r"C:\Users\Owner\Desktop\YPO-IOWA-PITCH-2026-12-11\Never86d-Action-Shift-YPO-Iowa-Pitch-2026-12-11.mp4")


def font(bold: bool, sz: int):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def mono(sz: int):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", sz)
    except Exception:
        return ImageFont.load_default()


def load_avatars() -> list[Image.Image]:
    out = []
    for i in (1, 2, 3):
        p = ROOT / "docs" / "avatars" / f"avatar_{i}.png"
        out.append(Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (64, 64), (17, 59, 43)))
    return out


def make_companion_panel(
    name: str,
    badge: str,
    headline: str,
    sub: str,
    bullets: list[str],
    proof_img_path: Path | None,
    footer: str,
    avatars: list[Image.Image],
) -> Path:
    W, H = 1312, 1080
    img = Image.new("RGB", (W, H), (246, 242, 234))
    d = ImageDraw.Draw(img)

    # Top emerald + brass header
    d.rectangle([0, 0, W, 156], fill=(17, 59, 43))
    d.rectangle([0, 150, W, 160], fill=(185, 93, 16))
    d.rounded_rectangle([38, 22, 680, 56], radius=14, fill=(185, 93, 16))
    d.text((54, 27), badge, fill=(255, 255, 255), font=font(True, 17))
    d.text((38, 68), headline, fill=(255, 255, 255), font=font(True, 33))
    d.text((38, 114), sub, fill=(214, 232, 222), font=font(False, 19))

    for i, av in enumerate(avatars):
        t = av.resize((52, 52), Image.Resampling.LANCZOS)
        ax = W - 210 + i * 62
        d.rounded_rectangle([ax - 2, 26, ax + 54, 82], radius=8, fill=(255, 213, 158))
        img.paste(t, (ax, 28))
    d.text((W - 212, 88), "Runware Icons (@dbakhru)", fill=(255, 213, 158), font=font(True, 13))

    # Bullets box
    d.rounded_rectangle([38, 184, W - 38, 424], radius=16, fill=(255, 255, 255), outline=(223, 216, 202), width=2)
    y = 204
    for b in bullets:
        d.ellipse([60, y + 10, 72, y + 22], fill=(185, 93, 16))
        d.text((86, y + 2), b, fill=(26, 36, 32), font=font(False, 21))
        y += 42

    # Proof graphic box
    if proof_img_path and proof_img_path.exists():
        bx1, by1, bx2, by2 = 38, 446, W - 38, 962
        src = Image.open(proof_img_path).convert("RGB")
        sc = min((bx2 - bx1) / src.width, (by2 - by1) / src.height)
        nw, nh = int(src.width * sc), int(src.height * sc)
        rs = src.resize((nw, nh), Image.Resampling.LANCZOS)
        ox = bx1 + ((bx2 - bx1) - nw) // 2
        oy = by1 + ((by2 - by1) - nh) // 2
        d.rounded_rectangle([ox - 4, oy - 4, ox + nw + 4, oy + nh + 4], radius=10, fill=(223, 216, 202))
        img.paste(rs, (ox, oy))

    # Footer bar
    d.rounded_rectangle([38, 984, W - 38, 1054], radius=14, fill=(17, 59, 43))
    d.text((62, 1004), footer, fill=(255, 213, 158), font=font(True, 22))

    out_dir = ROOT / "docs" / "v2_panels"
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / name
    img.save(p, format="PNG")
    return p


def encode_split(ff: str, left_mp4: Path, right_png: Path, out_mp4: Path) -> None:
    cmd = [
        ff, "-y",
        "-i", str(left_mp4),
        "-loop", "1", "-i", str(right_png),
        "-filter_complex",
        (
            "[0:v]scale=608:1080:force_original_aspect_ratio=increase,crop=608:1080,fps=30,setsar=1[left];"
            "[1:v]scale=1312:1080,fps=30,setsar=1[right];"
            "[left][right]hstack=inputs=2[v]"
        ),
        "-map", "[v]", "-map", "0:a",
        "-shortest",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Split encode failed ({out_mp4.name}): {res.stderr[-700:]}")


def encode_fullscreen(ff: str, in_mp4: Path, out_mp4: Path) -> None:
    cmd = [
        ff, "-y",
        "-i", str(in_mp4),
        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#113B2B,fps=30,setsar=1",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Fullscreen encode failed ({out_mp4.name}): {res.stderr[-700:]}")


def encode_outro_card(ff: str, hero_png: Path, out_mp4: Path, secs: float = 8.0) -> None:
    cmd = [
        ff, "-y",
        "-loop", "1", "-t", f"{secs:.1f}", "-i", str(hero_png),
        "-f", "lavfi", "-t", f"{secs:.1f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#113B2B,fps=30,setsar=1",
        "-shortest",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Outro encode failed: {res.stderr[-700:]}")


def main() -> None:
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    avatars = load_avatars()
    hero_png = ROOT / "docs" / "banners" / "hero_winterhack_v2.png"
    plates_png = ROOT / "docs" / "screenshots" / "proof_140_plates.png"
    mkt_png = ROOT / "docs" / "screenshots" / "rec_74.png"

    p1 = make_companion_panel(
        "v2_p1_gp.png",
        "1 / 4 · REAL OPERATOR PROBLEM · BUILD A STARTUP",
        "Green Peppers Jumped With Zero Warning",
        "Now live as 3 24/7 Cloud-Hosted Fetch.ai uAgents on Agentverse & ASI:One",
        [
            "#1 Agentverse Search: 'restaurant recipe cost', 'pizza food cost', 'action shift'",
            "#1 Agentverse Search: 'vendor invoice shrinkflation' & 'holiday weather labor coach'",
            "Built by Myke Mueller — 3rd-gen owner, Community Tap & Pizza (Fort Dodge, IA)",
            "Real production startup: https://app.never86.app/try (140 live plates built)",
            "3 Cloud uAgents + Reusable Finch Skill + 4 Bought Marketplace Creations",
        ],
        hero_png,
        "CREWBASE PROJECT #243 (@mykemueller1)  ·  3 LIVE FETCH.AI uAGENTS  ·  FREE OWNER SEAT",
        avatars,
    )

    p2 = make_companion_panel(
        "v2_p2_canliner.png",
        "2 / 4 · LIVE INVOICE AUDIT PROOF · @action-shift-invoice-auditor",
        "Canliner 23700: $52.20 -> $60.80 (+16.48%)",
        "Real restaurant invoice math — printed difference only, never fake savings",
        [
            "Fetch.ai Address: agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2",
            "Catches pack-size shrinkflation ($84/30 lb -> $92.40/28 lb = +17.86% true /lb jump)",
            "Strict >5.0% contract gate — exact 5.00% never triggers a false alarm",
            "Catches shorted drops ($68.00 owed today) + SHA-256 source receipt hash",
            "Auto-drafts plain-English distributor rep text before 4:00 PM vendor cutoff",
        ],
        plates_png,
        "LIVE PROOF: 140 COSTED MENU ITEMS + SHA-256 VERIFIED SHRINKFLATION SKILL",
        avatars,
    )

    p3 = make_companion_panel(
        "v2_p3_trash.png",
        "3 / 4 · MARKETPLACE ECOSYSTEM · 4 ACQUIRED / 3 BUILDERS",
        "Check the Trash Bags — Built With Other Builders",
        "Every single creation credited inside GitHub README, code, and SUBLET #243",
        [
            "@dbakhru — Current Weather Data (NOAA METAR) + Runware Avatar Maker (3 icons)",
            "@tasos (AVemmos) — Agentverse Call Adapter (non-deadlocking A2A ChatCaller)",
            "@jyeh2 — Audition Elf (parallel multi-agent benchmarker for Market Rush)",
            "@sharanya36 — Agent Seller Audit (ASI:One handles, banners, 9 starter prompts)",
            "Hardened @action-shift-weather-coach w/ loop-safe guard (ctx.storage + blocklist)",
        ],
        mkt_png,
        "5 APPROVED MARKETPLACE SALES (11 PTS)  ·  GITHUB.COM/MYKEMUELLER1-CTRL",
        avatars,
    )

    seg_dir = ROOT / "docs" / "v2_segs"
    seg_dir.mkdir(parents=True, exist_ok=True)
    segs = [
        seg_dir / "s1_gp.mp4",
        seg_dir / "s2_canliner.mp4",
        seg_dir / "s3_trash.mp4",
        seg_dir / "s4_ypo.mp4",
        seg_dir / "s5_outro.mp4",
    ]

    print("1/5 Encoding Green Peppers V4 + Hero Scorecard...")
    encode_split(ff, GP_V4, p1, segs[0])
    print("2/5 Encoding Canliner 23700 + 140-Plate Proof...")
    encode_split(ff, CANLINER, p2, segs[1])
    print("3/5 Encoding Trash Bags + Marketplace Credits...")
    encode_split(ff, TRASH, p3, segs[2])
    print("4/5 Encoding YPO Iowa 16:9 Founder Pitch (76s)...")
    encode_fullscreen(ff, YPO, segs[3])
    print("5/5 Encoding 8s Hero Scorecard Outro...")
    encode_outro_card(ff, hero_png, segs[4], secs=8.0)

    concat_txt = seg_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{s.as_posix()}'" for s in segs), encoding="utf-8")

    out_mp4 = ROOT / "docs" / "Never86-Winterhack-DirectorCut-v2.mp4"
    res = subprocess.run(
        [ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(out_mp4)],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Concat failed: {res.stderr[-700:]}")

    pr = subprocess.run([ff, "-i", str(out_mp4)], capture_output=True, text=True)
    dur = [l.strip() for l in pr.stderr.splitlines() if "Duration:" in l]
    print(f"DONE: {out_mp4} ({round(out_mp4.stat().st_size / 1048576, 2)} MB) | {dur[0] if dur else ''}")


if __name__ == "__main__":
    main()
