"""Quick check outside Power BI: average sentiment by month, source and query."""
from pathlib import Path
import pandas as pd

df = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "headlines_sentiment.csv", parse_dates=["date"])
df["month"] = df["date"].dt.to_period("M")
print("Headlines:", len(df), "| labels:", df["label"].value_counts().to_dict(), "| mean:", round(df.compound.mean(), 3))
print("\nBy month:\n", df.groupby("month")["compound"].agg(["count", "mean"]).round(3))
print("\nTop 10 sources:\n", df.groupby("source")["compound"].agg(["count", "mean"]).sort_values("count", ascending=False).head(10).round(3))
print("\nBy query:\n", df.groupby("query")["compound"].agg(["count", "mean"]).round(3))
print("\nMost negative:\n", df.nsmallest(6, "compound")[["date", "headline", "compound"]].to_string(index=False))
print("\nMost positive:\n", df.nlargest(6, "compound")[["date", "headline", "compound"]].to_string(index=False))
