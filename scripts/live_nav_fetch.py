"""
Day 1: Live NAV Fetcher (mfapi.in)
Bluestock Fintech - Mutual Fund Analytics Capstone

Fetches historical & latest NAV data from the public mfapi.in REST API for:
- HDFC Top 100 Direct (125497)
- SBI Bluechip Direct (119551)
- ICICI Pru Bluechip Direct (120503)
- Nippon India Large Cap Direct (118632)
- Axis Bluechip Direct (119092)
- Kotak Bluechip Direct (120841)

Saves each scheme's NAV history as a raw CSV inside data/raw/.
"""

from pathlib import Path
import pandas as pd
import requests


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
API_URL_TEMPLATE = "https://api.mfapi.in/mf/{code}"

SCHEMES = {
    "125497": "hdfc_top_100",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip",
}


def fetch_scheme_nav(amfi_code: str, slug: str, timeout: int = 20) -> Path | None:
    """Fetch NAV JSON from mfapi.in for a single AMFI scheme code and save as CSV."""
    url = API_URL_TEMPLATE.format(code=amfi_code)
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
    except requests.RequestException as exc:
        print(f"[ERROR] Failed to fetch {amfi_code} ({slug}): {exc}")
        return None

    meta = payload.get("meta", {})
    records = payload.get("data", [])
    if not records:
        print(f"[WARN] No NAV records returned for {amfi_code} ({slug})")
        return None

    df = pd.DataFrame(records)
    df["amfi_code"] = str(amfi_code)
    df["scheme_name"] = meta.get("scheme_name", "")
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RAW_DIR / f"live_nav_{amfi_code}_{slug}.csv"
    df.to_csv(out_path, index=False)

    latest_row = df.iloc[-1]
    print(
        f"[OK] {amfi_code} | {meta.get('scheme_name', slug)} | "
        f"{len(df)} rows | {df['date'].min().date()} -> {df['date'].max().date()} | "
        f"Latest NAV: {latest_row['nav']:.4f} -> {out_path.name}"
    )
    return out_path


def main() -> None:
    print(f"Fetching live NAV data from mfapi.in into {RAW_DIR}...\n")
    saved = 0
    for code, slug in SCHEMES.items():
        if fetch_scheme_nav(code, slug) is not None:
            saved += 1
    print(f"\nCompleted: {saved}/{len(SCHEMES)} live NAV CSV files saved.")


if __name__ == "__main__":
    main()
