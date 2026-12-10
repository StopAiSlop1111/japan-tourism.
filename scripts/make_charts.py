"""Static preview charts for the slides (the dashboard itself is built in Power BI)."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "slides" / "img"; OUT.mkdir(parents=True, exist_ok=True)
f = pd.read_csv(ROOT / "data/jnto_arrivals_monthly.csv", parse_dates=["Date"])
f = f.merge(pd.read_csv(ROOT / "data/dim_market.csv")[["Market", "Region"]].drop_duplicates(), on="Market", how="left")
fx = pd.read_csv(ROOT / "data/fred_jpy_usd_monthly.csv", parse_dates=["Date"])
BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})
SRC = "Source: JNTO, visitor arrivals by nationality and month"

def style(ax, title, sub):
    ax.set_title(title, loc="left", fontsize=14, color=TXT, fontweight="bold", pad=24)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=10, color=TXT2)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)

def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name); plt.close(fig)

# 1 annual totals
y = f.groupby(f.Date.dt.year).Arrivals.sum() / 1e6
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
cols = [RED if yr in (2020, 2021, 2022) else BLUE for yr in y.index]
ax.bar(y.index, y.values, color=cols, width=0.7)
for yr, v in y.items():
    ax.text(yr, v + 0.6, f"{v:.1f}", ha="center", fontsize=9, color=TXT)
ax.set_xticks(y.index); ax.set_ylim(0, 47)
style(ax, "Foreign visitors to Japan, million per year", f"red = COVID border closures 2020–2022 · {SRC}")
save(fig, "annual_arrivals.png")

# 2 monthly total line
mon = f.groupby("Date").Arrivals.sum() / 1e6
fig, ax = plt.subplots(figsize=(8, 4.0), dpi=200)
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2022-10-01"), color="#f3f3f3")
ax.text(pd.Timestamp("2020-04-15"), 3.6, "borders closed\nMar 2020 – Oct 2022", fontsize=9, color=TXT2)
ax.plot(mon.index, mon.values, color=BLUE, lw=2)
pk = mon.idxmax(); ax.scatter(pk, mon[pk], color=BLUE, s=30, zorder=3)
ax.annotate(f"record {mon[pk]:.2f} M\n{pk:%b %Y}", (pk, mon[pk]), xytext=(-80, -8), textcoords="offset points", fontsize=9, color=TXT)
ax.set_ylim(0, 4.3)
style(ax, "Foreign visitors to Japan per month, million", SRC)
save(fig, "monthly_arrivals.png")

# 3 top markets 2019 vs 2025 (dumbbell)
m = f.pivot_table(index="Market", columns=f.Date.dt.year, values="Arrivals", aggfunc="sum")
top = m[2025].sort_values(ascending=False).head(10).index[::-1]
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
for i, mk in enumerate(top):
    a, b = m.loc[mk, 2019] / 1e6, m.loc[mk, 2025] / 1e6
    ax.plot([a, b], [i, i], color=GRID, lw=3, zorder=1)
    ax.scatter(a, i, color="#a8a8a8", s=40, zorder=2); ax.scatter(b, i, color=BLUE, s=40, zorder=3)
    ax.text(max(a, b) + 0.25, i, f"{b / a:.0%}", va="center", fontsize=9, color=RED if b < a else TXT)
ax.set_yticks(range(len(top))); ax.set_yticklabels(top)
ax.scatter([], [], color="#a8a8a8", label="2019"); ax.scatter([], [], color=BLUE, label="2025")
ax.legend(frameon=False, loc="lower right"); ax.grid(axis="x", color=GRID); ax.set_xlim(0, 11)
style(ax, "Top 10 markets: 2019 vs 2025, million visitors", "label = 2025 as % of 2019, red = below 2019 · Source: JNTO")
ax.grid(axis="y", visible=False)
save(fig, "top_markets.png")

# 4 yen and arrivals: two panels, one x-axis (no dual axis)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 4.8), dpi=200, sharex=True, gridspec_kw={"height_ratios": [1, 1]})
a1.plot(mon.index, mon.values, color=BLUE, lw=2); a1.set_ylabel("visitors, M")
a1.set_title("Visitors per month (million) and the yen rate (JPY per 1 USD)", loc="left", fontsize=13, fontweight="bold", color=TXT)
a2.plot(fx.Date, fx.JPY_per_USD, color=ORANGE, lw=2); a2.set_ylabel("JPY per USD")
a2.text(0, -0.32, "Sources: JNTO; FRED series EXJPUS (Federal Reserve H.10). Higher yen rate = weaker yen.", transform=a2.transAxes, fontsize=9, color=TXT2)
for a in (a1, a2): a.grid(axis="y", color=GRID)
save(fig, "yen_vs_arrivals.png")

# 5 region recovery
r = f.groupby(["Region", f.Date.dt.year]).Arrivals.sum().unstack()
rr = (r[2025] / r[2019]).drop("Other").sort_values()
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200)
ax.barh(rr.index, rr.values * 100, color=BLUE, height=0.6)
ax.axvline(100, color=TXT2, lw=1, ls="--"); ax.text(101, len(rr) - 0.45, "2019 level", fontsize=9, color=TXT2)
for i, v in enumerate(rr.values): ax.text(v * 100 + 2, i, f"{v:.0%}", va="center", fontsize=9, color=TXT)
ax.set_xlim(0, 215); ax.grid(axis="x", color=GRID); ax.grid(axis="y", visible=False)
style(ax, "2025 visitors as % of 2019, by region", SRC)
save(fig, "region_recovery.png")

# 6 sentiment by month
h = pd.read_csv(ROOT / "data/headlines_sentiment.csv", parse_dates=["date"])
s = h.groupby(h.date.dt.to_period("M")).compound.mean()
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200)
ax.bar(s.index.strftime("%b\n%y"), s.values, color=[BLUE if v >= 0 else RED for v in s.values], width=0.65)
ax.axhline(0, color=TXT2, lw=0.8)
style(ax, f"Average sentiment of {len(h)} headlines by month",
      "VADER compound −1…+1 · Google News RSS, 15 Dec 2025 – 10 Dec 2026 (Dec 2026 partial)")
save(fig, "sentiment_by_month.png")
print("charts ->", OUT)
