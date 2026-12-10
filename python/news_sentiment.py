"""
Python part (requirement 2.7): sentiment of news headlines about tourism to Japan, last 12 months.

1. Collects headlines from Google News RSS search - only headline, date, source and link (no article text).
   Every query is asked month by month (operators after:/before:) so the headlines cover the whole year.
2. Removes duplicates and headlines outside the period.
3. Scores each headline with VADER (lexicon-based sentiment for short English texts):
   compound from -1 (very negative) to +1 (very positive);
   label = Positive if compound >= 0.05, Negative if compound <= -0.05, else Neutral (VADER authors' thresholds).
4. Saves data/headlines_raw.csv and data/headlines_sentiment.csv for Power BI.

Run (Google Colab, Jupyter or terminal):
    pip install feedparser pandas vaderSentiment
    python python/news_sentiment.py
"""
import argparse
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote_plus

import feedparser
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

QUERIES = [
    "Japan tourism",
    "Japan foreign visitors record",
    "Japan overtourism",
    "Japan tourists weak yen",
    "Kazakhstan Japan tourism",
    "Air Astana Tokyo",
]
# Relevance filter (added after review - see AI-use log): a headline must mention Japan or a Japanese place/currency.
RELEVANT = r"Japan|Japanese|Tokyo|Osaka|Kyoto|Hokkaido|Okinawa|Fuji|Narita|Haneda|Nara|Hiroshima|Sapporo|Fukuoka|Kansai|\byen\b"
RSS_URL = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
OUT_DIR = Path(__file__).resolve().parents[1] / "data"


def month_windows(end: date, months: int):
    """(start, end) pairs of 30-day windows going back from `end`."""
    for i in range(months):
        w_end = end - timedelta(days=30 * i)
        yield w_end - timedelta(days=30), w_end


def clean_title(title: str, source: str) -> str:
    """Google News adds ' - Source name' at the end of the title; remove it."""
    suffix = f" - {source}"
    return title[: -len(suffix)].strip() if source and title.endswith(suffix) else title.strip()


def fetch(query: str, start: date, end: date):
    q = f"{query} after:{start.isoformat()} before:{end.isoformat()}"
    feed = feedparser.parse(RSS_URL.format(q=quote_plus(q)))
    rows = []
    for e in feed.entries:
        src = e.get("source")
        source = src.get("title", "") if isinstance(src, dict) else ""
        published = e.get("published_parsed")
        if not published:
            continue
        rows.append({"date": datetime(*published[:6], tzinfo=timezone.utc).date(), "source": source,
                     "headline": clean_title(e.get("title", ""), source), "link": e.get("link", ""), "query": query})
    return rows


def score(df: pd.DataFrame) -> pd.DataFrame:
    analyzer = SentimentIntensityAnalyzer()
    df = df.copy()
    df["compound"] = df["headline"].map(lambda t: analyzer.polarity_scores(t)["compound"])
    df["label"] = df["compound"].map(lambda c: "Positive" if c >= 0.05 else ("Negative" if c <= -0.05 else "Neutral"))
    return df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--months", type=int, default=12, help="how many months back (6-12)")
    p.add_argument("--per-window", type=int, default=15, help="max headlines per query and month")
    args = p.parse_args()

    end = date.today()
    start = end - timedelta(days=30 * args.months)
    rows = []
    for query in QUERIES:
        for w_start, w_end in month_windows(end, args.months):
            got = fetch(query, w_start, w_end)[: args.per_window]
            print(f"{query!r:40} {w_start} .. {w_end}: {len(got)}")
            rows += got
            time.sleep(1)  # be polite to the server

    df = pd.DataFrame(rows, columns=["date", "source", "headline", "link", "query"])
    df = df[(df["date"] >= start) & (df["date"] <= end) & (df["headline"] != "")]
    df = df.drop_duplicates(subset="headline")
    before = len(df)
    df = df[df["headline"].str.contains(RELEVANT, case=False, regex=True)]
    print(f"Relevance filter removed {before - len(df)} headlines that do not mention Japan")
    df = df.sort_values("date").reset_index(drop=True)
    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_DIR / "headlines_raw.csv", index=False, encoding="utf-8")
    scored = score(df)
    scored.to_csv(OUT_DIR / "headlines_sentiment.csv", index=False, encoding="utf-8")

    print(f"\nSaved {len(scored)} unique headlines ({start} .. {end})")
    print(scored["label"].value_counts().to_string())
    print("Average compound:", round(scored["compound"].mean(), 3))
    if len(scored) < 100:
        print("WARNING: fewer than 100 headlines - add queries or increase --per-window")


if __name__ == "__main__":
    main()
