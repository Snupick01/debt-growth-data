"""Step 1: download the raw data from the IMF and the World Bank and save it to data/raw/.

- IMF World Economic Outlook (DataMapper API): general government gross debt, % of GDP (GGXWDG_NGDP)
- World Bank World Development Indicators (API): real GDP growth, CPI inflation, population growth
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import requests

from src.countries import COUNTRIES, FIRST_YEAR, LAST_YEAR

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

WORLD_BANK = {
    "NY.GDP.MKTP.KD.ZG": "gdp_growth",
    "FP.CPI.TOTL.ZG": "inflation",
    "SP.POP.GROW": "population_growth",
}


def fetch_imf_debt() -> pd.DataFrame:
    resp = requests.get("https://www.imf.org/external/datamapper/api/v1/GGXWDG_NGDP", timeout=60)
    resp.raise_for_status()
    values = resp.json()["values"]["GGXWDG_NGDP"]
    rows = [
        {"iso3": iso3, "year": int(year), "debt": value}
        for iso3, series in values.items() if iso3 in COUNTRIES
        for year, value in series.items() if FIRST_YEAR <= int(year) <= LAST_YEAR
    ]
    return pd.DataFrame(rows)


def fetch_world_bank(indicator: str, name: str) -> pd.DataFrame:
    codes = ";".join(COUNTRIES)
    url = f"https://api.worldbank.org/v2/country/{codes}/indicator/{indicator}"
    params = {"format": "json", "date": f"{FIRST_YEAR}:{LAST_YEAR}", "per_page": 2000}
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    meta, records = resp.json()
    if meta.get("pages", 1) != 1:
        raise RuntimeError("World Bank answer has more than one page; raise per_page")
    return pd.DataFrame(
        {"iso3": r["countryiso3code"], "year": int(r["date"]), name: r["value"]} for r in records
    )


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    fetch_imf_debt().to_csv(RAW / "imf_weo_debt.csv", index=False)
    for indicator, name in WORLD_BANK.items():
        fetch_world_bank(indicator, name).to_csv(RAW / f"worldbank_{name}.csv", index=False)
    (RAW / "DOWNLOADED.txt").write_text(f"Downloaded on {date.today().isoformat()}\n")
    print(f"Saved raw data to {RAW}")


if __name__ == "__main__":
    main()
