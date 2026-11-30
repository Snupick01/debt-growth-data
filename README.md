# Public Debt and Economic Growth, 2000–2024

[![tests](https://github.com/Snupick01/debt-growth-data/actions/workflows/tests.yml/badge.svg)](https://github.com/Snupick01/debt-growth-data/actions/workflows/tests.yml)

**Does higher government debt go together with slower economic growth, and is it different for emerging economies?**
A reproducible analysis of 30 countries over 25 years, built from public IMF and World Bank data: one command downloads the data, builds the dataset, runs the models and draws the charts.

## Key findings

- **Across all 30 countries**, years with higher public debt tend to have slightly lower growth: debt 10 percentage points (pp) of GDP higher goes with growth about **0.16 pp lower**.
- **The link looks stronger in emerging economies** (about −0.20 pp per +10 pp of debt) than in advanced ones (about −0.07 pp), although in this simple model the difference between the groups isn't statistically significant.
- **Comparing each country with itself over time** (country and year fixed effects), the link disappears for advanced economies but becomes clearer for emerging ones: about **−0.65 pp per +10 pp** of debt.
- **It's an association, not proof of cause:** last year's debt doesn't predict this year's growth, and slow growth can itself push debt up.

![Debt coefficient by model and country group](figures/debt_effect.png)
*Figure 1. Change in real GDP growth associated with a 10 pp higher debt-to-GDP ratio, by model and country group, with 95% confidence intervals.*

## The data

| | |
|---|---|
| **Countries** | 15 advanced (US, UK, Germany, France, Japan, Canada, Australia, Italy, Spain, Netherlands, Sweden, Switzerland, Austria, Belgium, Denmark) and 15 emerging (Brazil, India, Mexico, South Africa, Indonesia, Poland, Thailand, Malaysia, Philippines, Chile, Peru, Hungary, Romania, Morocco, Colombia), IMF classification |
| **Years** | 2000–2024: 750 country-years, 749 complete (IMF has no US debt figure for 2000) |
| **Debt** | General government gross debt, % of GDP: IMF World Economic Outlook, October 2026 |
| **Growth and controls** | Real GDP growth, CPI inflation, population growth: World Bank World Development Indicators |

The final dataset is in [`data/processed/panel.csv`](data/processed/panel.csv), and every gap is listed in [`missing_values.csv`](data/processed/missing_values.csv).

![Debt and growth by country group, 2000–2024](figures/trends.png)
*Figure 2. Group averages of public debt and real GDP growth, 2000–2024.*

## Method

1. **Describe:** averages, spread and correlations for each group ([`results/descriptive_statistics.csv`](results/descriptive_statistics.csv)).
2. **Simple model (pooled OLS):** growth explained by debt, inflation and population growth, for all countries and for each group.
3. **Interaction model:** one regression in which debt is allowed to matter differently for emerging economies.
4. **Robustness checks**, with standard errors clustered by country: country and year fixed effects (each country compared with itself, common shocks such as 2009 and 2020 removed), last year's debt instead of this year's, and fixed effects with the interaction.

| Debt coefficient (growth change per +1 pp of debt) | All | Advanced | Emerging |
|---|---|---|---|
| Simple model | −0.016*** | −0.007** | −0.020** |
| Fixed effects | −0.013* | +0.005 (n.s.) | −0.065*** (total) |

\* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01. Fixed-effects row: "All" from the model with country and year effects; "Advanced" and "Emerging" from the same model with the debt × emerging interaction (emerging = debt coefficient + interaction). Full tables: [`results/regressions.md`](results/regressions.md).

![Debt and growth, all country-years](figures/debt_vs_growth.png)
*Figure 3. Public debt and real GDP growth for every country-year, with a simple fitted line per group.*

## Limitations

- **Association, not causation:** debt and growth affect each other, and fixed effects don't fully solve that.
- **Debt-to-GDP is a broad measure:** it ignores currency, maturity, interest cost and who holds the debt.
- **Data vintages change:** the IMF revises past figures, so a fresh download can shift the numbers slightly.
- The 2000 average for advanced economies has 14 countries (no US figure).

## Background

This project rebuilds the analysis of my bachelor's thesis at the Prague University of Economics and Business (VŠE, 2026) from scratch, as reproducible code with an updated IMF release. The results come out almost the same as in the thesis, which used the April 2025 data.

## Run it yourself

```bash
pip install -r requirements.txt
python run_all.py --download   # fresh data from the IMF and World Bank (or leave out --download to use the saved copy)
python -m pytest               # tests on made-up data, no internet needed
```

```
src/download.py      1. download raw data (IMF DataMapper API, World Bank API)  → data/raw/
src/build_panel.py   2. merge into one country-year table, list gaps            → data/processed/
src/analysis.py      3. statistics and regressions                              → results/
src/charts.py        4. charts                                                  → figures/
docs/power-bi.md     how the Power BI dashboard is built from the same table
```

## How it was built

The research question, country sample, variables and models come from my thesis. For this repository I used **Claude Code** as a coding agent to turn the analysis into a reproducible pipeline: it wrote most of the Python, and the results were checked against the tables in my thesis. GitHub Actions runs the tests and the whole analysis on every change.

## Data and license

- **Source: International Monetary Fund, World Economic Outlook database (October 2026), https://www.imf.org/external/datamapper/GGXWDG_NGDP** (general government gross debt), downloaded through the IMF's public DataMapper API.
- **Source: World Bank, World Development Indicators, https://databank.worldbank.org/source/world-development-indicators** (real GDP growth, CPI inflation, population growth), licensed CC BY 4.0.
- The raw files in `data/raw/` are unchanged extracts. Averages, regressions and charts are my own calculations from them; the IMF and the World Bank are not responsible for them.
- Code: MIT license.
