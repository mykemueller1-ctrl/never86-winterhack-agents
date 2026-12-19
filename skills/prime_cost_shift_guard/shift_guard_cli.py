"""Zero-dependency CLI for POS-vs-Loaded Payroll & Live NOAA METAR Shift Guard."""
from __future__ import annotations
import argparse, hashlib, json, urllib.request

def audit_shift(sales_usd: float | None, punch_wages_usd: float | None, icao: str = "KSFO", load_mult: float = 1.14) -> dict:
    if sales_usd is None or punch_wages_usd is None or sales_usd <= 0:
        return {"status": "MISSING_DATA_NEVER_FAKED_AS_ZERO", "next_move": "Export actual POS net sales and clock-in wages first."}
    loaded_est = round(punch_wages_usd * load_mult, 2)
    punch_pct = round((punch_wages_usd / sales_usd) * 100.0, 2)
    loaded_pct = round((loaded_est / sales_usd) * 100.0, 2)
    metar_raw = "METAR_OFFLINE_FALLBACK"
    try:
        url = f"https://aviationweather.gov/api/data/metar?ids={icao.upper()}&format=raw"
        req = urllib.request.Request(url, headers={"User-Agent": "never86-shift-guard/1.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            txt = r.read().decode("utf-8").strip()
            if txt:
                metar_raw = txt.splitlines()[0]
    except Exception:
        pass
    modeled_trim = round(max(0.0, (loaded_est - sales_usd * 0.30) * 0.45), 2)
    digest = hashlib.sha256(f"{sales_usd}|{punch_wages_usd}|{icao}|{metar_raw}".encode()).hexdigest()[:12]
    return {
        "sales_usd": sales_usd,
        "pos_punch_wages_usd": punch_wages_usd,
        "pos_punch_pct": punch_pct,
        "estimated_loaded_payroll_usd": loaded_est,
        "estimated_loaded_pct": loaded_pct,
        "live_noaa_metar": metar_raw,
        "modeled_early_phaseout_example_usd": modeled_trim,
        "sha256_receipt": digest,
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sales", type=float, required=True)
    ap.add_argument("--punch-wages", type=float, required=True)
    ap.add_argument("--icao", type=str, default="KSFO")
    ns = ap.parse_args()
    print(json.dumps(audit_shift(ns.sales, ns.punch_wages, ns.icao), indent=2))
