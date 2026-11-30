# Power BI dashboard: how it's built

The dashboard uses one file: `data/processed/panel.csv` (one row per country and year).

## 1. Load the data
1. Power BI Desktop → **Get data → Text/CSV** → choose `panel.csv` → **Transform Data**.
2. Check the column types: `year` = Whole number; `gdp_growth`, `debt`, `inflation`, `population_growth`, `debt_lag1` = Decimal number; `iso3`, `country`, `group` = Text.
3. **Close & Apply**.

## 2. Measures (Modeling → New measure)
```DAX
Avg debt (% GDP)   = AVERAGE ( panel[debt] )
Avg growth (%)     = AVERAGE ( panel[gdp_growth] )
Avg inflation (%)  = AVERAGE ( panel[inflation] )
Countries          = DISTINCTCOUNT ( panel[iso3] )
Debt-growth correlation =
    VAR t = FILTER ( panel, NOT ISBLANK ( panel[debt] ) && NOT ISBLANK ( panel[gdp_growth] ) )
    VAR mx = AVERAGEX ( t, panel[debt] )
    VAR my = AVERAGEX ( t, panel[gdp_growth] )
    RETURN
        DIVIDE (
            SUMX ( t, ( panel[debt] - mx ) * ( panel[gdp_growth] - my ) ),
            SQRT ( SUMX ( t, ( panel[debt] - mx ) ^ 2 ) * SUMX ( t, ( panel[gdp_growth] - my ) ^ 2 ) )
        )
```

## 3. One page, five visuals
| Visual | Fields |
|---|---|
| Cards (top row) | `Avg debt (% GDP)`, `Avg growth (%)`, `Countries`, `Debt-growth correlation` |
| Line chart: debt over time | X: `year` · Y: `Avg debt (% GDP)` · Legend: `group` |
| Line chart: growth over time | X: `year` · Y: `Avg growth (%)` · Legend: `group` |
| Scatter: debt vs growth | X: `Avg debt (% GDP)` · Y: `Avg growth (%)` · Values: `country`, `year` · Legend: `group` · Analytics: trend line |
| Slicers | `group`, `country`, `year` (between) |

Colours: Advanced `#257DE0`, Emerging `#F47230` (same as the charts in the README).

## 4. Share it
Save as `dashboard/debt-growth.pbix`, take a screenshot of the page (`dashboard/screenshot.png`) and add it to the README.
