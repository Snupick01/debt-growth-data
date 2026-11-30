"""Step 2: merge the raw files into one tidy country-year panel (data/processed/panel.csv).

One row per country and year, 2000-2024: debt, growth, inflation, population growth,
the country group and an `emerging` dummy. Missing values are kept as empty cells and
reported, not filled in.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.countries import COUNTRIES, FIRST_YEAR, LAST_YEAR, group_of

ROOT = Path(__file__).resolve().parent.parent
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"
VARIABLES = ["gdp_growth", "debt", "inflation", "population_growth"]


def build_panel(debt: pd.DataFrame, others: list[pd.DataFrame]) -> pd.DataFrame:
    """Full 30 x 25 grid, so a missing observation shows up as an empty cell instead of a missing row."""
    grid = pd.MultiIndex.from_product(
        [sorted(COUNTRIES), range(FIRST_YEAR, LAST_YEAR + 1)], names=["iso3", "year"]
    ).to_frame(index=False)
    panel = grid.merge(debt, on=["iso3", "year"], how="left")
    for frame in others:
        panel = panel.merge(frame, on=["iso3", "year"], how="left")
    panel.insert(1, "country", panel["iso3"].map(COUNTRIES))
    panel.insert(2, "group", panel["iso3"].map(group_of))
    panel["emerging"] = (panel["group"] == "Emerging").astype(int)
    panel = panel.sort_values(["iso3", "year"]).reset_index(drop=True)
    panel["debt_lag1"] = panel.groupby("iso3")["debt"].shift(1)
    return panel[["iso3", "country", "group", "emerging", "year", *VARIABLES, "debt_lag1"]]


def missing_report(panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for var in VARIABLES:
        gaps = panel[panel[var].isna()]
        rows.append({"variable": var, "missing": len(gaps),
                     "where": ", ".join(f"{r.country} {r.year}" for r in gaps.itertuples()) or "none"})
    return pd.DataFrame(rows)


def main() -> None:
    debt = pd.read_csv(RAW / "imf_weo_debt.csv")
    others = [pd.read_csv(RAW / f"worldbank_{name}.csv") for name in ["gdp_growth", "inflation", "population_growth"]]
    panel = build_panel(debt, others)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    panel.to_csv(PROCESSED / "panel.csv", index=False)
    report = missing_report(panel)
    report.to_csv(PROCESSED / "missing_values.csv", index=False)
    print(f"Panel: {len(panel)} rows, {panel[VARIABLES].dropna().shape[0]} complete")
    print(report.to_string(index=False))


if __name__ == "__main__":
    main()
