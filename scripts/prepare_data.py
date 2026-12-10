"""
Turns the original source files into tidy CSV files (data/*.csv) - the same logic as Power Query,
so that every number in the dashboard can be checked by hand.

Sources (download them yourself from the original websites into data/raw/):
  1. JNTO "Visitor arrivals by nationality and month (2003-2026)", Excel:
     https://www.jnto.go.jp/statistics/data/visitors-statistics/  (file 国籍/月別 訪日外客数)
  2. FRED series EXJPUS (Japanese yen to one U.S. dollar, monthly average, Federal Reserve H.10):
     https://fred.stlouisfed.org/series/EXJPUS  -> Download CSV
Run:  python scripts/prepare_data.py
"""
from pathlib import Path
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FIRST, LAST = 2015, 2025


def parse_jnto(path: Path) -> pd.DataFrame:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    recs = []
    for year in range(FIRST, LAST + 1):
        rows = list(wb[str(year)].iter_rows(values_only=True))
        hi = next(i for i, r in enumerate(rows) if "1月" in r)          # header row = the row with "1月"
        months = [(j, int(h[:-1])) for j, h in enumerate(rows[hi]) if isinstance(h, str) and h.endswith("月")]
        for r in rows[hi + 1:]:
            label = r[0] if r[0] is not None else r[1]                  # 2020+ sheets have a 2nd label column
            if label is None:
                continue
            label = str(label).replace("　", "").strip()           # remove full-width spaces
            for j, m in months:
                if isinstance(r[j], (int, float)):
                    recs.append((label, year, m, int(r[j])))
    return pd.DataFrame(recs, columns=["LabelJP", "Year", "Month", "Arrivals"])


def main():
    dim = pd.read_csv(ROOT / "data" / "dim_market.csv")
    raw = parse_jnto(RAW / "jnto_visitor_arrivals_2003_2026.xlsx").merge(dim, on="LabelJP", how="left")
    assert raw.Market.notna().all(), raw[raw.Market.isna()].LabelJP.unique()

    leaves = raw[raw.RowType == "Market"]
    # residual = region total - sum of listed markets (only 2015, when JNTO had no "Other ..." rows)
    reg = raw[raw.RowType == "RegionTotal"].groupby(["Region", "Year", "Month"]).Arrivals.sum()
    lsum = leaves.groupby(["Region", "Year", "Month"]).Arrivals.sum().reindex(reg.index).fillna(0)
    res = (reg - lsum).reset_index()
    res = res[res.Arrivals != 0].assign(Market=lambda d: "Other " + d.Region)
    fact = pd.concat([leaves[["Market", "Year", "Month", "Arrivals"]], res[["Market", "Year", "Month", "Arrivals"]]])
    fact = fact.groupby(["Market", "Year", "Month"], as_index=False).Arrivals.sum()
    fact["Date"] = pd.to_datetime(dict(year=fact.Year, month=fact.Month, day=1)).dt.date

    total = raw[raw.RowType == "Total"].set_index(["Year", "Month"]).Arrivals
    check = fact.groupby(["Year", "Month"]).Arrivals.sum()
    assert (check - total).abs().max() == 0, "fact does not add up to JNTO total"
    fact[["Date", "Market", "Arrivals"]].sort_values(["Date", "Market"]).to_csv(ROOT / "data" / "jnto_arrivals_monthly.csv", index=False)
    print("jnto_arrivals_monthly.csv", fact.shape, "- sums match JNTO total in all", len(total), "months")

    fx = pd.read_csv(RAW / "fred_EXJPUS.csv", parse_dates=["observation_date"])
    fx = fx[fx.observation_date.dt.year.between(FIRST, LAST)].rename(columns={"observation_date": "Date", "EXJPUS": "JPY_per_USD"})
    fx["Date"] = fx.Date.dt.date
    fx.to_csv(ROOT / "data" / "fred_jpy_usd_monthly.csv", index=False)
    print("fred_jpy_usd_monthly.csv", fx.shape)


if __name__ == "__main__":
    main()
