"""Generate the README charts from data/tourism.db and data/clean/japan_totals.csv.

Run from the project root:  python scripts/make_charts.py
Charts are written to images/.
"""
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "tourism.db"
TOTALS = ROOT / "data" / "clean" / "japan_totals.csv"
OUT = ROOT / "images"
OUT.mkdir(exist_ok=True)

BLUE, ORANGE, MUTED = "#257de0", "#f47230", "#b8b8b8"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXT2,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.titlecolor": TEXT,
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": TEXT2,
    "ytick.color": TEXT2,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

con = sqlite3.connect(DB)
SRC = "Source: JNTO visitor arrival statistics. 2025 figures are provisional."


def footer(fig, text=SRC):
    fig.text(0.01, -0.02, text, fontsize=9, color=TEXT2, ha="left")


def millions(ax, axis="y"):
    fmt = mtick.FuncFormatter(lambda v, _: f"{v / 1e6:.0f}M")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# 1. National trend -----------------------------------------------------------
totals = pd.read_csv(TOTALS)
totals = totals[totals["year"] <= 2025]  # 2026 is a partial year

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(totals["year"], totals["total_visitors"], color=BLUE, lw=2.2)
ax.fill_between(totals["year"], totals["total_visitors"], color=BLUE, alpha=0.08)
millions(ax)
ax.set_ylim(0, 47e6)
ax.set_xlim(2000, 2025.6)
ax.grid(axis="x", visible=False)
for yr, label, xy_text, ha in [(2019, "2019: 31.9M", (2018.7, 34.5e6), "right"),
                               (2021, "2021: 0.25M\n(0.8% of 2019)", (2017.6, 6e6), "right"),
                               (2025, "2025: 42.7M\nrecord high", (2024.7, 44.5e6), "right")]:
    v = totals.loc[totals["year"] == yr, "total_visitors"].iloc[0]
    ax.scatter([yr], [v], s=45, color=BLUE, zorder=3, edgecolor="white", linewidth=1.5)
    arrow = dict(arrowstyle="-", color=TEXT2, lw=0.8) if yr == 2021 else None
    ax.annotate(label, (yr, v), xytext=xy_text, ha=ha, va="center", fontsize=10,
                color=TEXT, arrowprops=arrow)
ax.set_title("Foreign visitor arrivals to Japan, 2000–2025")
footer(fig)
fig.savefig(OUT / "national_trend.png")
plt.close(fig)


# 2. Recovery by country ------------------------------------------------------
rec = pd.read_sql("""
    WITH yearly AS (
        SELECT country, year, SUM(visitors) AS total
        FROM arrivals WHERE year IN (2019, 2025) GROUP BY country, year)
    SELECT country,
           100.0 * MAX(CASE WHEN year = 2025 THEN total END)
                 / MAX(CASE WHEN year = 2019 THEN total END) AS recovery_pct
    FROM yearly GROUP BY country ORDER BY recovery_pct
""", con)

fig, ax = plt.subplots(figsize=(10, 4.8))
colors = [ORANGE if c == "China" else BLUE for c in rec["country"]]
ax.barh(rec["country"], rec["recovery_pct"], color=colors, height=0.6)
ax.axvline(100, color=TEXT, lw=1, ls=(0, (4, 3)))
ax.text(101, 5.45, "2019 level", fontsize=9, color=TEXT2, va="center")
for i, v in enumerate(rec["recovery_pct"]):
    ax.text(v + 2, i, f"{v:.0f}%", va="center", fontsize=10, color=TEXT,
            bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_xlim(0, 215)
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", length=0)
ax.set_title("2025 arrivals as a share of 2019, by market")
footer(fig)
fig.savefig(OUT / "recovery_by_country.png")
plt.close(fig)


# 3. Recovery by purpose ------------------------------------------------------
pur = pd.read_sql("""
    WITH yearly AS (
        SELECT purpose, year, SUM(visitors) AS total
        FROM arrivals WHERE year IN (2019, 2025) GROUP BY purpose, year)
    SELECT purpose,
           100.0 * MAX(CASE WHEN year = 2025 THEN total END)
                 / MAX(CASE WHEN year = 2019 THEN total END) AS recovery_pct
    FROM yearly GROUP BY purpose ORDER BY recovery_pct
""", con)

fig, ax = plt.subplots(figsize=(10, 3.4))
colors = [ORANGE if p == "Business" else BLUE for p in pur["purpose"]]
ax.barh(pur["purpose"], pur["recovery_pct"], color=colors, height=0.55)
ax.axvline(100, color=TEXT, lw=1, ls=(0, (4, 3)))
ax.text(101, -0.5, "2019 level", fontsize=9, color=TEXT2, va="center")
for i, v in enumerate(pur["recovery_pct"]):
    ax.text(v + 1.5, i, f"{v:.0f}%", va="center", fontsize=10, color=TEXT)
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_xlim(0, 150)
ax.set_ylim(-0.7, 2.5)
ax.grid(axis="y", visible=False)
ax.tick_params(axis="y", length=0)
ax.set_title("2025 arrivals as a share of 2019, by purpose of visit (six markets)")
footer(fig)
fig.savefig(OUT / "recovery_by_purpose.png")
plt.close(fig)


# 4. Deep dive: recovery curves indexed to 2019 -------------------------------
curve = pd.read_sql("""
    WITH yearly AS (
        SELECT country, year, SUM(visitors) AS total FROM arrivals GROUP BY country, year),
    base AS (SELECT country, total AS total_2019 FROM yearly WHERE year = 2019)
    SELECT y.country, y.year, 100.0 * y.total / b.total_2019 AS idx
    FROM yearly y JOIN base b USING (country)
    WHERE y.year >= 2019
""", con).pivot(index="year", columns="country", values="idx")

fig, ax = plt.subplots(figsize=(10, 5.5))
order = curve.loc[2025].sort_values().index
for c in order:
    is_china = c == "China"
    ax.plot(curve.index, curve[c], color=ORANGE if is_china else MUTED,
            lw=2.6 if is_china else 1.6, zorder=3 if is_china else 2,
            marker="o", ms=5 if is_china else 3.5,
            markeredgecolor="white", markeredgewidth=1)
# direct labels at the right edge, nudged apart where they would collide
ends = curve.loc[2025].sort_values()
placed = []
for c, v in ends.items():
    y = v
    while any(abs(y - p) < 8 for p in placed):
        y += 8
    placed.append(y)
    ax.text(2025.12, y, f"{c}  {v:.0f}", va="center", fontsize=10,
            color=TEXT, fontweight="bold" if c == "China" else "normal")
ax.axhline(100, color=TEXT, lw=1, ls=(0, (4, 3)))
ax.text(2019.05, 103, "2019 level = 100", fontsize=9, color=TEXT2)
ax.set_xlim(2019, 2026.6)
ax.set_ylim(0, 205)
ax.set_xticks(range(2019, 2026))
ax.grid(axis="x", visible=False)
ax.set_title("China came back two years late: arrivals indexed to 2019 = 100")
footer(fig)
fig.savefig(OUT / "china_recovery_curve.png")
plt.close(fig)


# 5. Deep dive: China vs the other five, by purpose ---------------------------
mix = pd.read_sql("""
    WITH yearly AS (
        SELECT CASE WHEN country = 'China' THEN 'China' ELSE 'Other five' END AS market,
               purpose, year, SUM(visitors) AS total
        FROM arrivals WHERE year IN (2019, 2025) GROUP BY market, purpose, year)
    SELECT market, purpose,
           100.0 * MAX(CASE WHEN year = 2025 THEN total END)
                 / MAX(CASE WHEN year = 2019 THEN total END) AS recovery_pct
    FROM yearly GROUP BY market, purpose
""", con).pivot(index="purpose", columns="market", values="recovery_pct")
mix = mix.loc[["Tourism", "Business", "Others"]]

fig, ax = plt.subplots(figsize=(10, 4.2))
w = 0.36
xs = range(len(mix))
for off, col, color in [(-w / 2, "China", ORANGE), (w / 2, "Other five", MUTED)]:
    bars = ax.bar([x + off for x in xs], mix[col], width=w - 0.03, color=color, label=col)
    for b, v in zip(bars, mix[col]):
        ax.text(b.get_x() + b.get_width() / 2, v + 3, f"{v:.0f}%",
                ha="center", fontsize=10, color=TEXT,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.axhline(100, color=TEXT, lw=1, ls=(0, (4, 3)))
ax.set_xticks(list(xs), mix.index)
ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
ax.set_ylim(0, 185)
ax.grid(axis="x", visible=False)
ax.tick_params(axis="x", length=0)
ax.legend(frameon=False, loc="upper right")
ax.set_title("China's gap is a leisure gap: 2025 as a share of 2019, by purpose")
footer(fig)
fig.savefig(OUT / "china_purpose_mix.png")
plt.close(fig)

print("Charts written to", OUT)
