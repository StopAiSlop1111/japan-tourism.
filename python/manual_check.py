"""
Checks the automatic sentiment (VADER) against a human.
1) python python/manual_check.py sample  -> data/manual_check_sample.csv (30 random headlines)
2) fill the column manual_label yourself: Positive / Neutral / Negative
3) python python/manual_check.py score   -> agreement % and the disagreements
"""
import sys
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
SAMPLE = DATA / "manual_check_sample.csv"
if sys.argv[1:] == ["sample"]:
    s = pd.read_csv(DATA / "headlines_sentiment.csv").sample(30, random_state=42)[["date", "headline", "compound", "label"]]
    s["manual_label"] = ""
    s.to_csv(SAMPLE, index=False)
    print("written", SAMPLE)
elif sys.argv[1:] == ["score"]:
    s = pd.read_csv(SAMPLE).dropna(subset=["manual_label"])
    print(f"Checked {len(s)} headlines, agreement with VADER: {(s['label'] == s['manual_label']).mean():.0%}")
    print(s[s["label"] != s["manual_label"]][["headline", "label", "manual_label"]].to_string(index=False))
else:
    print(__doc__)
