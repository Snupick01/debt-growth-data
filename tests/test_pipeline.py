"""Tests on small made-up data, so they run without internet."""
import numpy as np
import pandas as pd

from src.analysis import descriptives, run, summary
from src.build_panel import build_panel, missing_report
from src.countries import ADVANCED, COUNTRIES, EMERGING, group_of


def fake_raw(seed=1):
    rng = np.random.default_rng(seed)
    rows = [(c, y) for c in COUNTRIES for y in range(2000, 2025)]
    base = pd.DataFrame(rows, columns=["iso3", "year"])
    debt = base.assign(debt=rng.uniform(20, 120, len(base)))
    debt = debt[~((debt.iso3 == "USA") & (debt.year == 2000))]       # one gap, like the real data
    growth = base.assign(gdp_growth=rng.normal(2.5, 3, len(base)))
    infl = base.assign(inflation=rng.normal(3, 2, len(base)))
    pop = base.assign(population_growth=rng.normal(0.7, 0.5, len(base)))
    return debt, [growth, infl, pop]


def test_sample_is_15_advanced_and_15_emerging():
    assert len(ADVANCED) == 15 and len(EMERGING) == 15 and len(COUNTRIES) == 30
    assert group_of("DEU") == "Advanced" and group_of("BRA") == "Emerging"


def test_panel_has_every_country_year_and_keeps_gaps_visible():
    panel = build_panel(*fake_raw())
    assert len(panel) == 30 * 25
    assert panel["debt"].isna().sum() == 1
    gap = panel[panel.debt.isna()].iloc[0]
    assert (gap.country, gap.year) == ("United States", 2000)
    report = missing_report(panel).set_index("variable")
    assert report.loc["debt", "where"] == "United States 2000"
    assert report.loc["gdp_growth", "missing"] == 0


def test_lagged_debt_never_crosses_countries():
    panel = build_panel(*fake_raw())
    first_years = panel[panel.year == 2000]
    assert first_years["debt_lag1"].isna().all()
    aus = panel[panel.iso3 == "AUS"].reset_index(drop=True)
    assert aus.loc[5, "debt_lag1"] == aus.loc[4, "debt"]


def test_emerging_dummy_matches_group():
    panel = build_panel(*fake_raw())
    assert (panel.emerging == (panel.group == "Emerging").astype(int)).all()


def test_models_run_and_use_the_right_samples():
    out = run(build_panel(*fake_raw()))
    assert int(out["pooled"]["All countries"].nobs) == 749
    assert int(out["pooled"]["Advanced"].nobs) == 374
    assert int(out["robust"]["FE, last year's debt"].nobs) == 719
    s = summary(out)
    assert set(s["pooled_debt"]) == {"All countries", "Advanced", "Emerging"}
    assert abs(s["fe_emerging_total"] - (s["fe_interaction_debt"]["coef"] + s["fe_interaction_term"]["coef"])) < 1e-3


def test_descriptives_cover_three_groups_and_four_variables():
    desc = descriptives(run(build_panel(*fake_raw()))["data"])
    assert len(desc) == 12
    assert set(desc.group) == {"All countries", "Advanced", "Emerging"}
