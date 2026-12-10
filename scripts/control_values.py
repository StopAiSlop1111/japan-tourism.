"""Re-computes the main DAX measures with pandas so that the dashboard can be checked by hand.
Run: python scripts/control_values.py > docs/control_values.txt"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
f = pd.read_csv(ROOT / "data/jnto_arrivals_monthly.csv", parse_dates=["Date"])
dim = pd.read_csv(ROOT / "data/dim_market.csv")[["Market", "Region"]].drop_duplicates()
f = f.merge(dim, on="Market", how="left")
fx = pd.read_csv(ROOT / "data/fred_jpy_usd_monthly.csv", parse_dates=["Date"])
f["Year"] = f.Date.dt.year

print("CONTROL VALUES (expected results of the DAX measures)\n")
y = f.groupby("Year").Arrivals.sum()
print("Total arrivals by year (measure [Arrivals]) and YoY %:")
for yr, v in y.items():
    prev = y.get(yr - 1)
    yoy = f"{(v - prev) / prev:+.1%}" if prev else "   n/a"
    print(f"  {yr}: {v:>12,}  YoY {yoy}  | vs 2019: {v / y[2019]:.1%}")
print()
fxy = fx.groupby(fx.Date.dt.year).JPY_per_USD.mean()
print("Average JPY per USD (measure [Avg JPY per USD]):", ", ".join(f"{k}: {v:.1f}" for k, v in fxy.items()))
print(f"Yen weaker vs 2019 in 2025: {fxy[2025] / fxy[2019] - 1:+.1%} more yen per dollar")
print()
m = f.pivot_table(index="Market", columns="Year", values="Arrivals", aggfunc="sum")
top = m[2025].sort_values(ascending=False).head(12)
print("Top markets 2025 (rank, arrivals, share, vs 2019):")
for i, (mk, v) in enumerate(top.items(), 1):
    print(f"  {i:>2}. {mk:16s} {v:>11,.0f}  share {v / y[2025]:5.1%}  vs 2019 {v / m.loc[mk, 2019]:6.1%}")
print()
for mk in ["China", "South Korea", "Taiwan", "United States"]:
    print(f"Share of {mk}: 2019 {m.loc[mk, 2019] / y[2019]:.1%} -> 2025 {m.loc[mk, 2025] / y[2025]:.1%}")
print()
r = f.groupby(["Region", "Year"]).Arrivals.sum().unstack()
print("By region (2019, 2025, 2025 vs 2019):")
for reg, row in r.iterrows():
    print(f"  {reg:14s} {row[2019]:>11,.0f} {row[2025]:>11,.0f}  {row[2025] / row[2019]:6.1%}")
print()
big = m[m[2019] >= 100000].copy()
big["growth"] = big[2025] / big[2019]
print("Fastest growing markets 2019->2025 (markets with >=100k visitors in 2019):")
print(big.sort_values("growth", ascending=False).head(8)["growth"].map(lambda v: f"x{v:.2f}").to_string())
print("Markets below 2019 level in 2025:", ", ".join(big[big.growth < 1].index))
print()
mon = f.groupby("Date").Arrivals.sum()
print("Lowest month:", mon.idxmin().strftime("%Y-%m"), f"{mon.min():,}")
print("Highest month:", mon.idxmax().strftime("%Y-%m"), f"{mon.max():,}")
print()
d = mon.reset_index().merge(fx, on="Date")
for label, mask in [("2015-2019", d.Date.dt.year <= 2019), ("2023-2025", d.Date.dt.year >= 2023),
                    ("2015-2025 all", d.Date.dt.year > 0)]:
    print(f"Correlation monthly arrivals vs JPY per USD, {label}: r = {d[mask].Arrivals.corr(d[mask].JPY_per_USD):+.2f}")
mt = mon[mon.index.year.isin([2024, 2025])]  # 2023 excluded: reopening ramp-up distorts the pattern
season = mt.groupby(mt.index.month).mean()
print("Average total arrivals per calendar month 2024-2025 (seasonality) - top 3:", ", ".join(f"{k}: {v:,.0f}" for k, v in season.nlargest(3).items()))
print()
b = f[f.Year == 2019][["Market", "Date", "Arrivals"]].assign(m=lambda d: d.Date.dt.month)[["Market", "m", "Arrivals"]]
x = f.assign(m=f.Date.dt.month).merge(b.rename(columns={"Arrivals": "a19"}), on=["Market", "m"], how="left")
x = x[(x.Year >= 2023) & x.a19.notna() & (x.a19 > 0)]
x["Vs2019"] = (x.Arrivals >= x.a19).map({True: "Above 2019", False: "Below 2019"})
print("Column Vs2019 (Key Influencers target), market-months 2023-2025:", x.Vs2019.value_counts().to_dict())
print("Share of market-months above 2019 level by year:",
      x.groupby("Year").Vs2019.apply(lambda s: f"{(s == 'Above 2019').mean():.0%}").to_dict())
