"""Step 4: charts for the README (figures/*.png).

Colours: advanced economies blue, emerging economies orange (validated for colour-blind
readers); every chart also has a legend and direct labels, and the numbers are in results/.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.analysis import PANEL, run

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "figures"
COLORS = {"Advanced": "#257de0", "Emerging": "#f47230"}
MARKERS = {"Advanced": "o", "Emerging": "^"}
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
SOURCE = "Source: IMF World Economic Outlook (Oct 2026), World Bank WDI. 15 advanced and 15 emerging economies."

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXT, "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 14,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "figure.facecolor": "white",
})


def style(ax, ylabel):
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_ylabel(ylabel)


def finish(fig, ax, name, subtitle):
    ax.text(0, 1.02, subtitle, transform=ax.transAxes, color=MUTED, fontsize=10.5, va="bottom")
    fig.text(0.01, 0.01, SOURCE, color=MUTED, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    fig.savefig(FIGURES / name, dpi=160)
    plt.close(fig)


def trend(df, column, name, title, subtitle, ylabel, zero_line=False, legend_loc="upper left"):
    means = df.groupby(["year", "group"])[column].mean().unstack()
    fig, ax = plt.subplots(figsize=(9, 5))
    for group in ["Advanced", "Emerging"]:
        ax.plot(means.index, means[group], color=COLORS[group], linewidth=2, marker=MARKERS[group], markersize=5, label=group)
        ax.annotate(f"{group}  {means[group].iloc[-1]:.1f}", (means.index[-1], means[group].iloc[-1]),
                    xytext=(8, 0), textcoords="offset points", va="center", color=TEXT, fontsize=10)
    if zero_line:
        ax.axhline(0, color=MUTED, linewidth=1)
    for year, label in [(2009, "Financial crisis"), (2020, "COVID-19")]:
        ax.axvspan(year - 0.5, year + 0.5, color="#f2f2f2", zorder=0)
        ax.text(year, ax.get_ylim()[1], label, ha="center", va="top", color=MUTED, fontsize=9)
    style(ax, ylabel)
    ax.set_xlim(means.index.min() - 0.5, means.index.max() + 4)
    ax.set_title(title, pad=26)
    if legend_loc == "upper left":
        ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.93))
    else:
        ax.legend(frameon=False, loc=legend_loc)
    finish(fig, ax, name, subtitle)


def scatter(df):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    slopes = {}
    for group in ["Advanced", "Emerging"]:
        part = df[df.group == group]
        ax.scatter(part.debt, part.gdp_growth, s=28, marker=MARKERS[group], color=COLORS[group], alpha=0.55,
                   edgecolors="white", linewidths=0.6, label=group)
        slope, intercept = np.polyfit(part.debt, part.gdp_growth, 1)
        slopes[group] = slope
        xs = np.linspace(part.debt.min(), part.debt.max(), 50)
        ax.plot(xs, intercept + slope * xs, color=COLORS[group], linewidth=2.2)
    ax.axhline(0, color=MUTED, linewidth=1)
    note = "Trend: growth change per +10 pp of debt\n" + "\n".join(f"{g}: {slopes[g] * 10:+.2f} pp" for g in ["Advanced", "Emerging"])
    ax.text(0.98, 0.97, note, transform=ax.transAxes, ha="right", va="top", fontsize=10, color=TEXT,
            bbox={"boxstyle": "round,pad=0.5", "facecolor": "white", "edgecolor": GRID})
    style(ax, "Real GDP growth (%)")
    ax.set_xlabel("General government gross debt (% of GDP)")
    ax.set_title("Higher debt, lower growth?", pad=26)
    ax.legend(frameon=True, facecolor="white", edgecolor=GRID, loc="lower right")
    finish(fig, ax, "debt_vs_growth.png", "Each dot is one country in one year, 2000–2024. Lines: simple trend per group (no controls).")


def effects(out):
    pooled, fe = out["pooled"], out["robust"]["FE with interaction"]
    rows = []
    for group in ["Advanced", "Emerging"]:
        res = pooled[group]
        lo, hi = res.conf_int().loc["debt"]
        rows.append(("Simple model", group, res.params["debt"], lo, hi))
    lo, hi = fe.conf_int().loc["debt"]
    rows.append(("With country and year effects", "Advanced", fe.params["debt"], lo, hi))
    combo = fe.t_test("debt + debt:emerging = 0")
    lo, hi = np.asarray(combo.conf_int()).ravel()
    rows.append(("With country and year effects", "Emerging", float(np.asarray(combo.effect).ravel()[0]), lo, hi))

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ys = [3.2, 2.6, 1.0, 0.4]
    for y, (model, group, est, lo, hi) in zip(ys, rows):
        ax.plot([lo * 10, hi * 10], [y, y], color=COLORS[group], linewidth=2.5, solid_capstyle="round")
        ax.scatter(est * 10, y, s=90, marker=MARKERS[group], color=COLORS[group], edgecolors="white", linewidths=1.5, zorder=3)
        ax.text(hi * 10 + 0.04, y, f"{group}: {est * 10:+.2f}", va="center", color=TEXT, fontsize=10)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks([2.9, 0.7], ["Simple model\n(pooled OLS)", "Country and year\nfixed effects"])
    ax.set_ylim(-0.2, 3.8)
    ax.set_xlim(min(r[3] for r in rows) * 10 - 0.15, max(r[4] for r in rows) * 10 + 0.45)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_xlabel("Change in GDP growth (percentage points) when debt is 10 pp of GDP higher")
    ax.set_title("Where debt matters: emerging economies", pad=26)
    finish(fig, ax, "debt_effect.png", "Estimated effect with 95% confidence interval. Lines crossing zero = no clear effect.")


def main() -> None:
    FIGURES.mkdir(exist_ok=True)
    out = run(pd.read_csv(PANEL))
    data = out["data"]
    trend(pd.read_csv(PANEL).dropna(subset=["debt"]), "debt", "debt_by_group.png", "Public debt by country group",
          "Average general government gross debt, % of GDP", "% of GDP")
    trend(data, "gdp_growth", "growth_by_group.png", "Real GDP growth by country group",
          "Average annual real GDP growth, %", "%", zero_line=True, legend_loc="lower left")
    scatter(data)
    effects(out)
    print(f"Saved charts to {FIGURES}")


if __name__ == "__main__":
    main()
