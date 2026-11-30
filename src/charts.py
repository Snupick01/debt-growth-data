"""Step 4: figures for the README (figures/*.png).

Plain report style: muted colours, thin lines, advanced economies solid and emerging
economies dashed (so the groups differ without colour too), a source note on every figure.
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
GROUPS = ["Advanced", "Emerging"]
COLORS = {"Advanced": "#3a6ea5", "Emerging": "#d4843e"}
LINES = {"Advanced": "-", "Emerging": "--"}
LABELS = {"Advanced": "Advanced economies (15)", "Emerging": "Emerging economies (15)"}
INK, MUTED, RULE, SHADE = "#222222", "#6b6b6b", "#dcdcdc", "#f0f0f0"
SOURCES = "Sources: IMF World Economic Outlook (October 2026); World Bank World Development Indicators; author's calculations."

plt.rcParams.update({
    "font.family": "Inter", "font.size": 9.5, "text.color": INK, "axes.labelcolor": INK,
    "axes.edgecolor": MUTED, "axes.linewidth": 0.8, "xtick.color": INK, "ytick.color": INK,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.titlesize": 10.5, "axes.titleweight": "semibold",
    "axes.titlelocation": "left", "axes.titlepad": 8, "legend.fontsize": 9, "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def clean(ax, grid_axis="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis=grid_axis, color=RULE, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=3, width=0.6, color=MUTED)


def note(fig, text):
    fig.text(0.01, 0.015, text, color=MUTED, fontsize=7.5, ha="left", va="bottom", wrap=True)


def trends(df):
    """Figure 1: group averages of debt and growth, side by side."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    panels = [("debt", "A. General government gross debt (% of GDP)", df.dropna(subset=["debt"])),
              ("gdp_growth", "B. Real GDP growth (%)", df)]
    for ax, (col, title, data) in zip(axes, panels):
        means = data.groupby(["year", "group"])[col].mean().unstack()
        for year in (2009, 2020):
            ax.axvspan(year - 0.5, year + 0.5, color=SHADE, zorder=0, linewidth=0)
        for g in GROUPS:
            ax.plot(means.index, means[g], LINES[g], color=COLORS[g], linewidth=1.8, label=LABELS[g])
        if col == "gdp_growth":
            ax.axhline(0, color=MUTED, linewidth=0.8)
        ax.set_title(title)
        ax.set_xlim(1999.5, 2024.5)
        ax.set_xticks(range(2000, 2025, 4))
        clean(ax)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.0))
    note(fig, "Group averages. Shaded: global financial crisis (2009) and COVID-19 (2020). The 2000 debt average for advanced "
              "economies excludes the United States (no IMF figure).\n" + SOURCES)
    fig.tight_layout(rect=(0, 0.08, 1, 0.93))
    fig.savefig(FIGURES / "trends.png", dpi=200)
    plt.close(fig)


def scatter(df):
    """Figure 2: every country-year, with a simple fitted line per group."""
    fig, ax = plt.subplots(figsize=(8, 5))
    for g in GROUPS:
        part = df[df.group == g]
        ax.scatter(part.debt, part.gdp_growth, s=14, facecolors="none" if g == "Emerging" else COLORS[g],
                   edgecolors=COLORS[g], linewidths=0.7, alpha=0.55 if g == "Advanced" else 0.8, label=LABELS[g])
        slope, intercept = np.polyfit(part.debt, part.gdp_growth, 1)
        xs = np.linspace(part.debt.min(), part.debt.max(), 50)
        ax.plot(xs, intercept + slope * xs, LINES[g], color=COLORS[g], linewidth=1.8)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.set_xlabel("General government gross debt (% of GDP)")
    ax.set_ylabel("Real GDP growth (%)")
    clean(ax, grid_axis="both")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, markerscale=1.6, bbox_to_anchor=(0.5, 1.0))
    note(fig, "Each point is one country-year, 2000–2024 (749 observations). Lines: least-squares fit per group, no controls.\n" + SOURCES)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(FIGURES / "debt_vs_growth.png", dpi=200)
    plt.close(fig)


def effects(out):
    """Figure 3: the debt coefficient by model and group, scaled to a 10 pp rise in debt, with 95% CIs."""
    pooled, fe = out["pooled"], out["robust"]["FE with interaction"]
    rows = []
    for g in GROUPS:
        lo, hi = pooled[g].conf_int().loc["debt"]
        rows.append(("Pooled OLS", g, pooled[g].params["debt"], lo, hi))
    lo, hi = fe.conf_int().loc["debt"]
    rows.append(("Country and year fixed effects", "Advanced", fe.params["debt"], lo, hi))
    combo = fe.t_test("debt + debt:emerging = 0")
    lo, hi = np.asarray(combo.conf_int()).ravel()
    rows.append(("Country and year fixed effects", "Emerging", float(np.asarray(combo.effect).ravel()[0]), lo, hi))

    fig, ax = plt.subplots(figsize=(9, 3.6))
    ys = [3, 2, 0.8, -0.2]
    for y, (model, g, est, lo, hi) in zip(ys, rows):
        ax.plot([lo * 10, hi * 10], [y, y], LINES[g], color=COLORS[g], linewidth=1.6)
        ax.plot(est * 10, y, "s", color=COLORS[g], markersize=6)
        label = f"{est * 10:+.3f}   [{lo * 10:+.3f}, {hi * 10:+.3f}]".replace("-", "\u2212")
        ax.text(1.02, y, label, transform=ax.get_yaxis_transform(), va="center", fontsize=9, color=INK, family="DejaVu Sans Mono")
    ax.text(1.02, 3.75, "Estimate   [95% CI]", transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=MUTED)
    ax.axvline(0, color=MUTED, linewidth=0.8, linestyle=":")
    ax.set_yticks(ys, [f"{m}, {g.lower()}" for m, g, *_ in rows])
    ax.set_ylim(-0.8, 3.6)
    ax.set_xlabel("Change in real GDP growth (pp) associated with a 10 pp higher debt-to-GDP ratio")
    clean(ax, grid_axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    note(fig, "Controls: inflation and population growth. Fixed-effects estimates use standard errors clustered by country; "
              "the emerging-economy estimate is debt + debt × emerging.\n" + SOURCES)
    fig.tight_layout(rect=(0, 0.1, 0.8, 1))
    fig.savefig(FIGURES / "debt_effect.png", dpi=200)
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(exist_ok=True)
    panel = pd.read_csv(PANEL)
    out = run(panel)
    trends(panel)
    scatter(out["data"])
    effects(out)
    print(f"Saved figures to {FIGURES}")


if __name__ == "__main__":
    main()
