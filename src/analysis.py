"""Step 3: descriptive statistics, correlations and the regression models.

Models (dependent variable: real GDP growth, %):
  1. Pooled OLS: growth ~ debt + inflation + population growth, for all countries and each group
  2. Pooled OLS with a debt x emerging interaction
  3. Robustness, with standard errors clustered by country:
     a. pooled OLS
     b. country and year fixed effects
     c. fixed effects with last year's debt
     d. fixed effects with the debt x emerging interaction
Results are written to results/ as Markdown tables and a JSON summary.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parent.parent
PANEL, RESULTS = ROOT / "data" / "processed" / "panel.csv", ROOT / "results"

LABELS = {
    "debt": "Public debt (% of GDP)", "debt_lag1": "Public debt, previous year",
    "debt:emerging": "Debt × emerging economy", "emerging": "Emerging economy (dummy)",
    "inflation": "Inflation (%)", "population_growth": "Population growth (%)", "Intercept": "Intercept",
}
CONTROLS = "inflation + population_growth"
FE = "C(iso3) + C(year)"


def stars(p: float) -> str:
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def fit(formula: str, data: pd.DataFrame, cluster: bool = False):
    model = smf.ols(formula, data=data)
    if cluster:
        return model.fit(cov_type="cluster", cov_kwds={"groups": data["iso3"]})
    return model.fit()


def descriptives(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, part in [("All countries", df), ("Advanced", df[df.group == "Advanced"]), ("Emerging", df[df.group == "Emerging"])]:
        for var in ["gdp_growth", "debt", "inflation", "population_growth"]:
            rows.append({"group": name, "variable": var, "mean": part[var].mean(), "std": part[var].std(),
                         "min": part[var].min(), "max": part[var].max(), "n": int(part[var].notna().sum())})
    return pd.DataFrame(rows)


def table(models: dict, terms: list[str]) -> str:
    """A regression table in Markdown: coefficient with stars, standard error in brackets below."""
    head = "| | " + " | ".join(models) + " |\n|---|" + "---|" * len(models) + "\n"
    body = ""
    for term in terms:
        coefs, ses = [], []
        for res in models.values():
            if term in res.params:
                coefs.append(f"{res.params[term]:.3f}{stars(res.pvalues[term])}")
                ses.append(f"({res.bse[term]:.3f})")
            else:
                coefs.append("—")
                ses.append("")
        body += f"| {LABELS[term]} | " + " | ".join(coefs) + " |\n| | " + " | ".join(ses) + " |\n"
    body += "| Observations | " + " | ".join(str(int(r.nobs)) for r in models.values()) + " |\n"
    body += "| R² | " + " | ".join(f"{r.rsquared:.3f}" for r in models.values()) + " |\n"
    return head + body


def run(df: pd.DataFrame) -> dict:
    data = df.dropna(subset=["gdp_growth", "debt", "inflation", "population_growth"]).copy()
    lagged = data.dropna(subset=["debt_lag1"]).copy()

    pooled = {
        "All countries": fit(f"gdp_growth ~ debt + {CONTROLS}", data),
        "Advanced": fit(f"gdp_growth ~ debt + {CONTROLS}", data[data.group == "Advanced"]),
        "Emerging": fit(f"gdp_growth ~ debt + {CONTROLS}", data[data.group == "Emerging"]),
    }
    interaction = {"Pooled OLS with interaction": fit(f"gdp_growth ~ debt * emerging + {CONTROLS}", data)}
    robust = {
        "Pooled OLS": fit(f"gdp_growth ~ debt + {CONTROLS}", data, cluster=True),
        "Country + year FE": fit(f"gdp_growth ~ debt + {CONTROLS} + {FE}", data, cluster=True),
        "FE, last year's debt": fit(f"gdp_growth ~ debt_lag1 + {CONTROLS} + {FE}", lagged, cluster=True),
        "FE with interaction": fit(f"gdp_growth ~ debt + debt:emerging + {CONTROLS} + {FE}", data, cluster=True),
    }
    return {"data": data, "pooled": pooled, "interaction": interaction, "robust": robust}


def summary(out: dict) -> dict:
    """The numbers the README talks about."""
    p, i, r = out["pooled"], out["interaction"]["Pooled OLS with interaction"], out["robust"]
    fe_int = r["FE with interaction"]
    pick = lambda res, term: {"coef": round(float(res.params[term]), 4), "p": round(float(res.pvalues[term]), 4)}
    return {
        "observations": int(out["data"].shape[0]),
        "correlation_debt_growth": round(float(out["data"][["debt", "gdp_growth"]].corr().iloc[0, 1]), 3),
        "pooled_debt": {k: pick(v, "debt") for k, v in p.items()},
        "pooled_interaction": pick(i, "debt:emerging"),
        "fe_debt": pick(r["Country + year FE"], "debt"),
        "fe_lagged_debt": pick(r["FE, last year's debt"], "debt_lag1"),
        "fe_interaction_debt": pick(fe_int, "debt"),
        "fe_interaction_term": pick(fe_int, "debt:emerging"),
        "fe_emerging_total": round(float(fe_int.params["debt"] + fe_int.params["debt:emerging"]), 4),
    }


def main() -> None:
    df = pd.read_csv(PANEL)
    out = run(df)
    RESULTS.mkdir(exist_ok=True)

    desc = descriptives(out["data"])
    desc.round(2).to_csv(RESULTS / "descriptive_statistics.csv", index=False)
    corr = out["data"][["gdp_growth", "debt", "inflation", "population_growth"]].corr().round(3)
    corr.to_csv(RESULTS / "correlations.csv")

    note = "\n*Dependent variable: real GDP growth (%). Standard errors in brackets. \\* p < 0.10, \\*\\* p < 0.05, \\*\\*\\* p < 0.01.*\n"
    md = "# Regression results\n\n## 1. Pooled OLS\n\n" + table(out["pooled"], ["debt", "inflation", "population_growth", "Intercept"]) + note
    md += "\n## 2. Pooled OLS with a debt × emerging interaction\n\n" + table(out["interaction"], ["debt", "emerging", "debt:emerging", "inflation", "population_growth", "Intercept"]) + note
    md += "\n## 3. Robustness checks (standard errors clustered by country)\n\n" + table(out["robust"], ["debt", "debt_lag1", "debt:emerging", "inflation", "population_growth"])
    md += note + "*FE = country and year fixed effects (not shown).*\n"
    (RESULTS / "regressions.md").write_text(md)

    s = summary(out)
    (RESULTS / "summary.json").write_text(json.dumps(s, indent=2))
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
