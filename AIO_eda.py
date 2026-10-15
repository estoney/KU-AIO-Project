"""
AIO Project - Step 5: Exploratory charts
========================================
Input:  AIO_final_dataset.csv (same folder)
Output: AIO_figures/AIO_Fig01 ... AIO_Fig05 (.png, ready for slides)
        AIO_eda_summary.txt (the numbers behind each chart)

Install (in the terminal):
    /usr/local/bin/python3 -m pip install pandas matplotlib numpy
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(HERE, "AIO_figures")

# Fixed colors: each tier keeps its color in every chart
TIER_ORDER = ["Power", "Group of 5", "FCS", "No Football"]
TIER_COLORS = {"Power": "#2a78d6", "Group of 5": "#eb6834", "FCS": "#1baf7a", "No Football": "#eda100"}
PERIOD_COLORS = {"Pre-NIL (FY2005-21)": "#2a78d6", "Post-NIL (FY2022-25)": "#eb6834"}
INK, INK_2, GRID = "#0b0b0b", "#52514e", "#e6e5e0"

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": INK_2, "axes.labelcolor": INK_2,
    "xtick.color": INK_2, "ytick.color": INK_2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "figure.facecolor": "white",
})

summary_lines = []


def note(msg=""):
    print(msg)
    summary_lines.append(str(msg))


def mark_eras(ax):
    """Shade the COVID years and draw the NIL start line."""
    ax.axvspan(2019.5, 2021.5, color="#efeee9", zorder=0)
    ax.axvline(2021.5, color=INK_2, linestyle="--", linewidth=1.2, zorder=1)
    tr = ax.get_xaxis_transform()       # x in data units, y as a fraction of the plot
    ax.text(2020.5, 0.98, "COVID", ha="center", va="top", fontsize=9, color=INK_2, transform=tr)
    ax.text(2021.65, 0.98, "NIL begins", ha="left", va="top", fontsize=9, color=INK_2, transform=tr)


def tier_lines(ax, table, fmt):
    """One line per tier, labeled at its right end (plus a legend)."""
    ends = []
    for tier in TIER_ORDER:
        if tier not in table:
            continue
        s = table[tier].dropna()
        ax.plot(s.index, s.values, color=TIER_COLORS[tier], linewidth=2, label=tier)
        ends.append((s.values[-1], tier, s.index[-1]))
    # Spread end labels apart so they never overlap
    ends.sort()
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.06
    placed = []
    for y, tier, x in ends:
        if placed and y - placed[-1] < gap:
            y = placed[-1] + gap
        placed.append(y)
        ax.text(x + 0.3, y, f"{tier}  {fmt(table[tier].dropna().values[-1])}",
                va="center", fontsize=9.5, color=INK)
    ax.set_xlim(table.index.min() - 0.5, table.index.max() + 4.2)
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)


def save(fig, name):
    os.makedirs(FIG_DIR, exist_ok=True)
    fig.savefig(os.path.join(FIG_DIR, name), dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    d = pd.read_csv(os.path.join(HERE, "AIO_final_dataset.csv"))
    d["period"] = np.where(d["post_nil"] == 1, "Post-NIL (FY2022-25)", "Pre-NIL (FY2005-21)")

    # ---- Fig 1: athletic spending by tier ------------------------------------------
    spend = d.groupby(["fy", "conf_tier"])["total_expenses_real"].median().unstack() / 1e6
    fig, ax = plt.subplots(figsize=(10, 5.5))
    tier_lines(ax, spend, lambda v: f"${v:,.0f}M")
    ax.set_ylim(0, spend.max().max() * 1.12)
    mark_eras(ax)
    ax.set_title("Median athletic spending by conference tier (FY2025 dollars)", loc="left", color=INK)
    ax.set_ylabel("Total athletic expenses ($ millions)")
    ax.set_xlabel("Fiscal year")
    save(fig, "AIO_Fig01_spending_by_tier.png")
    note("Fig 1 - median real spending ($M):")
    note(spend.loc[[2005, 2019, 2021, 2022, 2025]].round(1).to_string())
    gap = spend["Power"] - spend["Group of 5"]
    note(f"Power minus Group of 5 gap: FY2005 ${gap[2005]:.0f}M, FY2021 ${gap[2021]:.0f}M, FY2025 ${gap[2025]:.0f}M\n")

    # ---- Fig 2: reliance on subsidies ------------------------------------------------
    sub = d.groupby(["fy", "conf_tier"])["subsidy_ratio"].median().unstack() * 100
    fig, ax = plt.subplots(figsize=(10, 5.5))
    tier_lines(ax, sub, lambda v: f"{v:.0f}%")
    ax.set_ylim(0, 100)
    mark_eras(ax)
    ax.set_title("Share of athletic revenue from student fees and university support (median)",
                 loc="left", color=INK)
    ax.set_ylabel("Subsidies as % of athletic revenue")
    ax.set_xlabel("Fiscal year")
    save(fig, "AIO_Fig02_subsidy_reliance.png")
    note("Fig 2 - median subsidy share (%):")
    note(sub.loc[[2005, 2019, 2021, 2022, 2025]].round(1).to_string() + "\n")

    # ---- Fig 3: debt relative to revenue (schools reporting debt) -------------------
    debt = (d[d["athletics_debt"] > 0]
            .groupby(["fy", "conf_tier"])["debt_to_revenue"].median().unstack())
    fig, ax = plt.subplots(figsize=(10, 5.5))
    tier_lines(ax, debt, lambda v: f"{v:.2f}x")
    ax.set_ylim(0, debt.max().max() * 1.15)
    mark_eras(ax)
    ax.set_title("Athletics debt relative to annual athletic revenue (median, schools reporting debt)",
                 loc="left", color=INK)
    ax.set_ylabel("Debt ÷ annual revenue")
    ax.set_xlabel("Fiscal year")
    save(fig, "AIO_Fig03_debt_to_revenue.png")
    note("Fig 3 - median debt-to-revenue (schools with debt > 0):")
    note(debt.loc[[2008, 2019, 2021, 2022, 2025]].round(2).to_string() + "\n")

    # ---- Fig 4: spending vs football winning, before and after NIL (FBS) -----------
    fb = d.dropna(subset=["fb_win_pct", "total_expenses_real"]).copy()
    fb = fb[fb["flag_short_fb_season"] == 0]           # leave out COVID-shortened seasons
    fb["spend_m"] = fb["total_expenses_real"] / 1e6
    edges = np.quantile(fb["spend_m"], np.linspace(0, 1, 6))     # 5 equal-sized spending bands
    fb["bin"] = pd.cut(fb["spend_m"], edges, include_lowest=True, labels=False)
    binned = fb.groupby(["period", "bin"]).agg(spend=("spend_m", "median"),
                                               win=("fb_win_pct", "mean"),
                                               n=("fb_win_pct", "size")).reset_index()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for period, color in PERIOD_COLORS.items():
        b = binned[(binned["period"] == period) & (binned["n"] >= 10)]
        ax.plot(b["spend"], b["win"] * 100, color=color, linewidth=2, marker="o",
                markersize=7, markeredgecolor="white", markeredgewidth=1.5, label=period)
        ax.text(b["spend"].iloc[-1] * 1.04, b["win"].iloc[-1] * 100, period.split(" (")[0],
                va="center", fontsize=9.5, color=INK)
    ax.set_xscale("log")
    ax.set_xticks([25, 50, 100, 200])
    ax.set_xticklabels(["$25M", "$50M", "$100M", "$200M"])
    ax.minorticks_off()
    ax.set_xlim(20, 320)
    ax.axhline(50, color=INK_2, linewidth=1, linestyle=":")
    ax.set_title("FBS football: average win % by athletic spending level, before vs. after NIL",
                 loc="left", color=INK)
    ax.set_ylabel("Average football win %")
    ax.set_xlabel("Total athletic spending (FY2025 dollars, log scale) - grouped into 5 equal-sized bands")
    ax.legend(loc="upper left", frameon=False, fontsize=9.5)
    save(fig, "AIO_Fig04_spending_vs_football_wins.png")
    note("Fig 4 - average FBS football win % by spending band:")
    note(binned.pivot(index="bin", columns="period", values="win").mul(100).round(1).to_string())
    for period in PERIOD_COLORS:
        s = fb[fb["period"] == period]
        note(f"  {period}: correlation of log spending with win % = "
             f"{np.corrcoef(np.log(s['spend_m']), s['fb_win_pct'])[0, 1]:.2f} (n = {len(s)})")
    note("")

    # ---- Fig 5: applications, indexed to FY2019 = 100 -------------------------------
    apps = d.dropna(subset=["ipeds_applications"]).copy()
    base = apps[apps["fy"] == 2019].set_index("unitid")["ipeds_applications"]
    apps = apps[apps["unitid"].isin(base.index)]
    apps["app_index"] = apps["ipeds_applications"] / apps["unitid"].map(base) * 100
    idx = apps.groupby(["fy", "conf_tier"])["app_index"].median().unstack()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.axhline(100, color=INK_2, linewidth=1, linestyle=":")
    tier_lines(ax, idx, lambda v: f"{v:.0f}")
    mark_eras(ax)
    ax.set_title("Applications by conference tier, indexed to each school's FY2019 level (median)",
                 loc="left", color=INK)
    ax.set_ylabel("Applications (FY2019 = 100)")
    ax.set_xlabel("Fiscal year (applications for the fall that follows)")
    save(fig, "AIO_Fig05_applications_index.png")
    note("Fig 5 - median application index (FY2019 = 100):")
    note(idx.loc[[2005, 2015, 2019, 2021, 2022, 2024]].round(0).to_string())

    with open(os.path.join(HERE, "AIO_eda_summary.txt"), "w") as f:
        f.write("\n".join(summary_lines))
    print("\nSaved 5 charts to AIO_figures/ and the numbers to AIO_eda_summary.txt")


if __name__ == "__main__":
    main()
