# Foreign tourism to Japan, 2015–2025: record growth, COVID collapse and the weak yen

**Course:** Midterm 2 — Power BI, Oriental studies, 2026–2027 · **Type:** individual project (agreed with the teacher)
**Country:** Japan · **Theme:** 2 — Tourism
**Client (scenario):** a Kazakhstani tour operator that plans to launch group and individual tours to Japan and needs a data briefing on the Japanese inbound market.

## Research question
> **How did foreign tourism to Japan change in 2015–2025 — which source markets drove the growth, how deep were the COVID collapse and the recovery, and is the growth linked to the weak yen?**

## Main findings (all checked against the source files — `docs/control_values.txt`)
1. **New record.** 19.7 M foreign visitors in 2015 → 31.9 M in 2019 → **0.25 M** in 2021 (borders closed) → **42.7 M in 2025** = **134 %** of 2019. Record month: April 2025, 3.91 M.
2. **The market mix changed.** China was 30.1 % of visitors in 2019 and 21.3 % in 2025; it is the only big market still below 2019 (95 %), together with Thailand (93 %). **South Korea is now No. 1** (9.46 M, 22.2 %). The USA grew ×1.92, North America 193 % of 2019, Europe 159 %.
3. **Asia still dominates** — 79 % of visitors in 2025 (84 % in 2019), but long-haul markets grow faster.
4. **The yen is 37 % weaker than in 2019** (109.0 → 149.6 JPY per USD). In 2023–2025 monthly arrivals and the yen rate move together (r = +0.74), but in 2015–2019 the correlation was negative (r = −0.58): **the link is not stable and is not proof of a cause** — the recovery after COVID, new flights and visa rules happened at the same time.
5. **News tone is neutral.** 545 English headlines (Dec 2025 – Dec 2026): average VADER score **+0.02**; 26 % positive, 23 % negative. Headlines about the weak yen are the most negative (−0.07); general tourism news is positive (+0.09). Frequent topics: overtourism, new fees and taxes, Japan–China tensions.

**Recommendations to the client** — slide 10 and `docs/DEFENCE_SCRIPT.md`.

## Data sources
| # | Source | What we use | Link |
|---|--------|-------------|------|
| 1 | **JNTO** (Japan National Tourism Organization) — 国籍/月別 訪日外客数 "Visitor arrivals by nationality and month, 2003–2026" (Excel) | arrivals by market and month, 2015–2025 (final figures) | https://www.jnto.go.jp/statistics/data/visitors-statistics/ |
| 2 | **FRED**, Federal Reserve Bank of St. Louis — series **EXJPUS** (Japanese yen to one U.S. dollar, monthly average; Board of Governors H.10) | yen exchange rate | https://fred.stlouisfed.org/series/EXJPUS |
| 3 | **Google News RSS** search | 545 headlines: headline, date, source, link only | https://news.google.com/rss |
| 4 | Own translation table `data/dim_market.csv` | Japanese labels → English market, region | — |

Period: **January 2015 – December 2025, 132 months.** Data downloaded on 10 Dec 2026.
Quality check: the sum of all markets equals JNTO's total (総数) in **all 132 months** (query `QA_TotalCheck`, script `scripts/prepare_data.py`).

## Repository structure
```
README.md                     this file
docs/AI_USE_LOG.md            AI-use log
docs/BUILD_GUIDE.md           step by step: Power Query, model, DAX, report pages
docs/DATA_MODEL.md            star schema + AI proposal vs final model
docs/DEFENCE_SCRIPT.md        defence plan + expected questions
docs/control_values.txt       numbers to check the dashboard by hand
powerquery/*.m                M code of every query (copy of the Advanced Editor)
dax/*.dax                     calculated table and measures
python/news_sentiment.py      headline collection + VADER sentiment
python/powerquery_sentiment.py   the same scoring for Transform -> Run Python script
python/manual_check.py        manual check of 30 headlines vs VADER
scripts/                      data preparation, control values, slide charts and slides
data/raw/                     original files from JNTO and FRED
data/*.csv                    tidy CSV files
report/                       Power BI Project (.pbip)
slides/                       presentation (PDF + PPTX)
screenshots/                  dashboard screenshots, before/after design change
```

## How to open the project
1. Windows 10/11 + current **Power BI Desktop**.
2. Clone the repository to `C:\japan-tourism\`.
3. Open `report/Japan_Tourism.pbip` → Transform data → Edit parameters → **ProjectFolder** = your folder (with `\` at the end) → Refresh.
4. New JNTO data: download the newest Excel from the JNTO page, save it as `data/raw/jnto_visitor_arrivals_2003_2026.xlsx`, Refresh.
5. New headlines: `pip install feedparser pandas vaderSentiment` → `python python/news_sentiment.py` → Refresh.

## Screenshots
| Page | |
|---|---|
| 1. Overview | ![](screenshots/page1_overview.png) |
| 2. Markets and drivers (AI visuals) | ![](screenshots/page2_drivers.png) |
| 3. News sentiment | ![](screenshots/page3_sentiment.png) |
| Model view | ![](screenshots/model_view.png) |
| Design change before / after | ![](screenshots/before.png) ![](screenshots/after.png) |

## Author
_Mukagali_, group _..._ — all parts of the project (data, Power Query, model and DAX, dashboard, Python, GitHub, presentation).

## Limitations
- JNTO counts **arrivals by nationality**, not by country of residence; one person can arrive several times.
- In 2015 JNTO did not publish "Other Asia/Europe/…" rows; we add them as the difference between the region total and the listed countries. Some markets are reported separately only from 2016 (Macao, Mongolia) or 2020 (GCC); before that they are inside "Other Asia".
- Correlation is not causation: the yen, the post-COVID recovery, flights, visas and marketing all changed at the same time.
- VADER is a general English dictionary; it misreads some tourism headlines (see `docs/AI_USE_LOG.md`). English-language media only.
