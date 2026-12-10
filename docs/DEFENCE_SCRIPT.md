# Defence script (8–10 min + 5 min questions) — one speaker

Slide numbers refer to `slides/Midterm2_Japan_Tourism.pdf`. Rehearse twice with a timer.

| # | Time | Slide | What to say (short) |
|---|---|---|---|
| 1 | 1:00 | 1–2 | "I am the analyst of a consulting company. My client is a Kazakhstani tour operator that plans tours to Japan. Question: how did foreign tourism to Japan change in 2015–2025, which markets drove it, how deep were the COVID collapse and recovery, and is the growth linked to the weak yen?" |
| 2 | 1:30 | 3 | "Two open sources: JNTO — the official Japanese statistics of visitor arrivals by nationality and month — and FRED, the monthly yen–dollar rate. 132 months, 46 markets, 5,988 rows. The JNTO Excel has one sheet per year, Japanese labels and a different layout since 2020, so I wrote — with AI help — a Power Query function that finds the header row, keeps the 12 month columns, takes the label from column 1 or 2, removes full-width spaces and unpivots. Then I translate labels with my own table, add 'Other region' rows for 2015 and check that the sum equals the JNTO total in every month." *(Advanced Editor screenshot)* |
| 3 | 2:00 | 4–5 | "Star schema: FactArrivals (market × month) and FactFX (month) share a daily DimDate made with CALENDAR and marked as a date table; DimMarket. All relationships one-to-many, single direction. Measures: *Arrivals YoY %* with SAMEPERIODLASTYEAR; *Recovery vs 2019 %* — CALCULATE removes the date filter, keeps the same month numbers and sets the year to 2019; *Market share %* with DIVIDE and REMOVEFILTERS; *Market rank* with RANKX over ALLSELECTED. The AI error: … *(log entry 10)*." |
| 4 | 2:30 | 6–7 + live | Live: year slicer, drill-down Year → Month, anomaly detection — it flags no month even at 95 % sensitivity, because the model adapts to the 3-year COVID gap (I checked the tooltip: March 2020 = 193,658 is inside the expected range) — this is why an AI visual must be checked; April 2025 = record month. Page 2: table — Korea No. 1, China 95 % of 2019. Decomposition Tree 42.7 M → Asia → Korea. Key Influencers (2025): a market-month is about 2× more likely to stay below 2019 if the market is in Asia (China, Thailand, Macao, Hong Kong) and in autumn; association, not cause. Yen (card): 37 % weaker than in 2019; correlation with arrivals +0.74 in 2023–25 but −0.58 in 2015–19 → not a stable link. Before/after design change. |
| 5 | 1:00 | 8 | "545 English headlines from Google News, Dec 2025 – Dec 2026 — only headline, date, source, link. VADER: average +0.02, 26 % positive, 23 % negative. Weak-yen news is the most negative, general tourism news the most positive; topics: overtourism, new fees, Japan–China tensions. VADER does not know tourism context, so I compare averages between topics, not single headlines. My first query was too broad — sport news appeared — so I added a relevance filter." |
| 6 | 1:00 | 9 | GitHub: .pbip, README with sources and screenshots, M/DAX/Python as text, commit history step by step, cache.abf excluded. AI log: 14 entries; where AI helped and where it was wrong (seasonality calculation, too broad news query, VADER labels, DAX measure in the wrong table — 17 of 18 measures, anomaly-chart title not confirmed by the visual, sentiment share measure that ignored the slicer — 116 %). |
| 7 | 1:00 | 10 | Conclusions and recommendations. |

## Conclusions
1. Japan's inbound tourism fully recovered and set a record: 42.7 M in 2025, 134 % of 2019, after 0.25 M in 2021.
2. The market mix is more diverse: Korea overtook China; the USA, Europe and Australia grew 60–90 % vs 2019.
3. The weak yen coincides with the boom, but the data do not prove it is the cause.

## Recommendations to the client (Kazakhstani tour operator)
1. **Demand for Japan is strong and broad-based** — it is a good moment to launch Japan products; the weak yen makes Japan relatively affordable, but **price in a currency risk** (the yen can strengthen).
2. **Avoid the peaks**: October, December and April are the busiest months (2024–25 average) and overtourism is a frequent news topic — offer off-peak dates and less-visited regions.
3. **Price in new costs**: headlines report higher visa fees and tourist taxes in 2026.
4. **Watch the air link**: headlines report plans for direct Kazakhstan–Tokyo flights; a direct route would be the strongest driver for Kazakhstani demand.
5. **Refresh the dashboard monthly** with the new JNTO file.

## Expected questions — short answers
- **"Explain Recovery vs 2019 % line by line."** `[Arrivals same period 2019]`: CALCULATE evaluates `[Arrivals]` after (1) REMOVEFILTERS(DimDate) removes the selected dates, (2) `DimDate[Year] = 2019` sets the year, (3) `VALUES(DimDate[MonthNo])` — evaluated in the original context — keeps the months that were selected. Then DIVIDE(current, 2019) gives 133.9 % for 2025.
- **"Why one-to-many / single direction? What if Both?"** One market and one date appear once in their dimensions and many times in facts. With Both, FactArrivals would filter DimDate and through it FactFX — market selections would wrongly filter the exchange rate; also ambiguity risk.
- **"Which step removes empty rows? Show it in M."** `RemovedNoLabel = Table.SelectRows(AddedLabel, each [LabelJP] <> null and [LabelJP] <> "")` in `fnParseJntoSheet`; `OnlyNumbers` removes notes; `RemovedMissing` in FactFX.
- **"What does Key Influencers show; why not a cause?"** It compares how often `Vs2019 = Below 2019` happens for different values of the factors. It is observational: in 2025 only 45 of 540 market-months are below 2019; China's market had travel restrictions and political tensions not in the data.
- **"Why is the yen correlation not proof?"** Both series have a trend after 2022 (recovery + weakening yen); in 2015–2019 the yen got stronger while visitors still grew (visa easing, LCC flights). A third factor can drive both.
- **"Why DIVIDE not /?"** DIVIDE returns BLANK instead of an error when the denominator is 0 or blank.
- **"Why a daily DimDate if the data is monthly?"** Time-intelligence functions need a continuous date table marked as such.
- **Live change requests to practise:** add slicer `DimDate[Season]`; add `DimDate[Quarter]` to the Decomposition Tree; change the anomaly sensitivity; change `Market rank` to rank by `Recovery vs 2019 %`.
