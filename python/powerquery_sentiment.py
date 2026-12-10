# Power Query -> Transform -> Run Python script.
# Power BI passes the current table to Python as a pandas DataFrame called `dataset`
# (load data/headlines_raw.csv first - it has the column "headline").
# Every DataFrame created here is offered back to Power Query: expand "scored".
# Needs on the computer: pip install pandas vaderSentiment
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()
scored = dataset.copy()
scored["compound"] = scored["headline"].astype(str).map(lambda t: analyzer.polarity_scores(t)["compound"])
scored["label"] = scored["compound"].map(lambda c: "Positive" if c >= 0.05 else ("Negative" if c <= -0.05 else "Neutral"))
