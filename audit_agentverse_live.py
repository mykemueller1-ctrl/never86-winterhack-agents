import json
import httpx

tok = [l.split("=", 1)[1].strip() for l in open(".env", encoding="utf-8") if l.startswith("AGENTVERSE_API_KEY=")][0]
h = {"Authorization": f"Bearer {tok}"}
addrs = [
    "agent1qvdxjqjkxwlv0w7eewpsz6h3lexdjvnx8tgr0kflw6vuk9020nzykxnzqjw",
    "agent1qgkdmt56ntynngahkpsvlyr0r2zr90jam4sg0pm622n2r34gukqxqf3c8a2",
    "agent1q2hdevvrrmcghqqyw8dpmma9uukaxyj689z3f5pt8a2fmp2huvrxvwwvap9",
    "agent1qtlvx3jd524mzj6lc4pn0puk5sth5lam0kcwyj7zxv9mvngf6682gfj5hat",  # @dbakhru Weather benchmark
    "agent1qd3u3neww4wk4m6ltg7d0npec0dgykt5lgh85e3pdyhcx3jgvrnfvkurx9e",  # @dbakhru Avatar benchmark
]

print("=== AGENTVERSE SEARCH INDEX TELEMETRY ===")
for a in addrs:
    s = httpx.get(f"https://agentverse.ai/v1/search/agents/{a}", headers=h, timeout=15)
    d = s.json() if s.status_code == 200 else {"err": s.status_code}
    print(json.dumps({
        "name": d.get("name"),
        "addr": a[:16] + "...",
        "status": d.get("status"),
        "rating": d.get("rating"),
        "interactions": d.get("total_interactions"),
        "recent": d.get("recent_interactions"),
        "category": d.get("category"),
        "handle": d.get("handle"),
        "avatar": bool(d.get("avatar_href")),
        "banner": bool(d.get("banner_url")),
        "readme_len": len(d.get("readme") or ""),
        "tags": d.get("tags"),
    }))

print("\n=== ASI:ONE / AGENTVERSE SEARCH RANKINGS ===")
for q in [
    "restaurant recipe cost",
    "vendor invoice shrinkflation",
    "action shift",
    "holiday weather labor coach",
    "pizza food cost",
]:
    sr = httpx.post("https://agentverse.ai/v1/search/agents", headers=h, json={"search_text": q, "limit": 5}, timeout=15)
    if sr.status_code == 200:
        hits = [(x.get("name"), x.get("rating"), x.get("total_interactions")) for x in sr.json().get("agents", [])]
    else:
        hits = [sr.status_code, sr.text[:120]]
    print(f"QUERY {q!r}: {hits}")
