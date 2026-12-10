# Build guide — from empty Power BI Desktop to the finished .pbip (≈3–4 hours)

All code is in `powerquery/` and `dax/` — copy it, do not retype. Commit to GitHub after each big step (section 6).

## 0. Preparation
1. Clone/copy the repository to `C:\japan-tourism\`.
2. Power BI Desktop → File → Options → Preview features → **Power BI Project (.pbip) save option** on (default in new versions).
3. File → Options → Current file → Regional settings → **English (United States)** (dot as decimal separator).

## 1. Power Query (requirement 2.2) — 45 min
Home → **Transform data**. Create the queries in this order (Home → New Source → **Blank Query** → Advanced Editor → paste → rename the query exactly):

| # | Query | File | Load? |
|---|-------|------|-------|
| 1 | `ProjectFolder`, `FirstYear`, `LastYear` | Home → Manage Parameters → New (`00_Parameters.m`) | — |
| 2 | `MarketMap` | `01_MarketMap.m` | ❌ untick *Enable load* |
| 3 | `DimMarket` | `02_DimMarket.m` | ✅ |
| 4 | `fnParseJntoSheet` | `03_fnParseJntoSheet.m` (it becomes a function, icon *fx*) | — |
| 5 | `JntoRaw` | `04_JntoRaw.m` | ❌ |
| 6 | `FactFX` | `05_FactFX.m` | ✅ |
| 7 | `FactArrivals` | `06_FactArrivals.m` | ✅ |
| 8 | `QA_TotalCheck` | `07_QA_TotalCheck.m` — must show **0 rows** | ❌ |
| 9 | `Headlines` | `08_Headlines.m` | ✅ |

Privacy levels prompt → set File and Web sources to **Public**. If `Web.Contents` (FRED) fails → use the offline line in the comment of `05_FactFX.m`.
Expected rows after **Close & Apply**: FactArrivals **5,988**, FactFX **132**, DimMarket **46**, Headlines **545**.

**Cleaning steps to show (Applied Steps):**
| Step | What it does | Query |
|---|---|---|
| HeaderIndex / Skipped / Promoted | finds the header row "1月" and promotes it | fnParseJntoSheet |
| MonthCols / KeptColumns | keeps the 12 month columns, drops 伸率 (growth %) and 累計 (total) | fnParseJntoSheet |
| AddedLabel | label from column 1 or 2, **removes full-width spaces** | fnParseJntoSheet |
| RemovedNoLabel | **removes empty rows** | fnParseJntoSheet |
| Unpivoted | 12 month columns → rows | fnParseJntoSheet |
| OnlyNumbers | removes the notes under the table | fnParseJntoSheet |
| YearSheets | keeps sheets 2015–2025 | JntoRaw |
| Combined | **appends** 11 year tables | JntoRaw |
| Mapped / Expanded | **merge** with the translation table (Japanese → English) | JntoRaw |
| ChangedTypes | data types | all |
| RemovedMissing | removes FRED missing values "." | FactFX |
| LeafSums … Grouped | **M written with AI**: residual "Other <Region>" | FactArrivals |
| Joined2019 … AddedStatus | **M written with AI**: same month of 2019, column Vs2019 | FactArrivals |
Take a screenshot of the **Advanced Editor** of `fnParseJntoSheet` and of `FactArrivals` (slides + README).

## 2. Data model (requirement 2.4) — 15 min
1. Modeling → **New table** → paste `dax/01_DimDate_calculated_table.dax`.
2. Table tools → **Mark as date table** → column `Date`. Column `Month` → Sort by column → `MonthNo`.
3. Model view → relationships (all **one-to-many, Single**):
   `DimMarket[Market]` → `FactArrivals[Market]` · `DimDate[Date]` → `FactArrivals[Date]` · `DimDate[Date]` → `FactFX[Date]`.
   Delete any other relationship Power BI created automatically. `Headlines` stays unrelated.
4. Hide `FactArrivals[Market]`, `FactArrivals[Date]`, `FactFX[Date]` in report view (slice by dimensions).
5. Screenshot of **Model view** → `screenshots/model_view.png`.

## 3. DAX measures (requirement 2.3) — 30 min
1. Home → Enter data → table `_Measures` → Load.
2. Paste each measure from `dax/02_measures.dax` (New measure), set the format from its comment.
3. Check in a table visual against `docs/control_values.txt`:
   - Year 2025: Arrivals **42,683,301**, YoY **+15.8 %**, Recovery vs 2019 **133.9 %**, Avg JPY per USD **149.6**, Yen weaker vs 2019 **+37.2 %**
   - 2025 by market: South Korea rank **1** (22.2 %), China rank **2** (21.3 %, 94.8 % of 2019), Taiwan **3**
   - Year 2021: Arrivals **245,862**

**Required "AI formula with an error" — do it for real and log it (AI log entry 10):** ask ChatGPT/Gemini
*"Write a DAX measure: arrivals in 2025 as % of the same months of 2019. Tables: FactArrivals[Date], FactArrivals[Arrivals], DimDate[Date], DimDate[Year]."*
Paste its answer as a test measure and compare with `Recovery vs 2019 %` for **April 2025** (correct = 3,909,128 / 2,926,685 = 133.6 %) and for the full year 2025 (133.9 %).
Typical AI errors: `DATEADD(DimDate[Date], -6, YEAR)` (works for 2025 only, wrong for other years), `SAMEPERIODLASTYEAR` (gives 2024, not 2019), or `ALL(FactArrivals)` that also removes the market filter. Screenshot what you really get, explain and fix.

## 4. Report pages (requirement 2.5) — 90 min
Canvas 16:9, light theme. Colors: Asia **#257DE0**, Europe **#00B894**, North America **#F47230**, others grey — same on every page. **Titles state the finding.**

### Page 1 — "Japan broke its record: 42.7 M visitors in 2025"
Slicers in one row at the top: `DimDate[Year]` (between), `DimMarket[Region]`, `DimMarket[Market]` (dropdown).
| # | Visual | Fields | Title (finding) |
|---|---|---|---|
| 1 | Cards | `Arrivals`, `Arrivals YoY %`, `Recovery vs 2019 %`, `Avg JPY per USD` | dynamic: measure `Title arrivals` |
| 2 | Column chart | X `DimDate[Year]` → drill to `DimDate[Month]`, Y `Arrivals` | "From 31.9 M (2019) to 0.25 M (2021) to a record 42.7 M (2025)" |
| 3 | Line chart + **Anomaly detection** | X `DimDate[Date]` (continuous, monthly), Y `Arrivals`; Analytics → Find anomalies | "AI anomaly detection adapts to the 3-year COVID gap and flags no month; April 2025 is the record (3.9 M)" — checked by hovering: March 2020 is inside the expected range (AI log 10a) |
| 4 | Stacked area / 100 % stacked column | X Year, Y `Arrivals`, Legend `DimMarket[Region]` | "Asia gives 79 % of visitors, but its share fell from 84 %" |
**Drill-down:** visual 2 has Year → Quarter → Month hierarchy; show the drill arrows in the demo.

### Page 2 — "Who comes and why: markets, the yen and AI visuals"
| # | Visual | Setup | What to say |
|---|---|---|---|
| 5 | Table | Market, `Arrivals`, `Market share %`, `Market rank`, `Recovery vs 2019 %` (Year = 2025, conditional colours: red < 100 %) | "Korea is now No. 1; China is still below 2019" |
| 6 | **Decomposition Tree** | Analyze `Arrivals`; Explain by `DimMarket[Region]`, `DimMarket[Market]`, `DimDate[Season]`, `DimDate[Month]`. Year = 2025 | 42.7 M → Asia 33.8 M → South Korea 9.5 M → … Use the AI split "High value". |
| 7 | **Key Influencers** | Analyze `FactArrivals[Vs2019]` = **Below 2019**; Explain by `DimMarket[Region]`, `DimDate[Year]`, `DimDate[Season]`, `FactArrivals[JPY_per_USD]` | Filtered by the Year slicer = 2025: 540 market-months, 45 below 2019 (8.3%). Result (checked in pandas): Region = Asia → 12.5% below vs 6.0% for other regions (×1.95; China 8, Thailand 7, Macao 4, Hong Kong 3 months); autumn → 13.3% (×2.0); Region = Other (stateless) → ×11 but only 12 rows. The yen rate is not shown as a factor in 2025 (it varies little within one year). Association, not cause. (All years 2023–2025: 1,620 rows, 1,132 above, 488 below.) |
| 8 | Two line charts, one above the other (not a dual axis!) | `Arrivals` by month; `Avg JPY per USD` by month | "The yen weakened 37 % since 2019 — visitors rose at the same time" + text: correlation 2023–25 +0.74, but 2015–19 −0.58 → not a stable link, not a cause |
| 9 | Scatter | X `Avg JPY per USD`, Y `Arrivals`, Details `DimDate[YearMonth]`, Legend `DimDate[Period]` | shows the three periods separately |

### Page 3 — "How the media talk about tourism to Japan (Python)"
| # | Visual | Fields | Title |
|---|---|---|---|
| 10 | Cards | `Headlines count`, `Average sentiment`, `Share of positive headlines %`, `Share of negative headlines %` | "545 headlines: mostly neutral" |
| 11 | Column chart | X `Headlines[Month]`, Y `Average sentiment` | "Tone dipped in April and July 2026" |
| 12 | Bar chart | Y `Headlines[query]`, X `Average sentiment` | "Weak-yen news is the most negative, general tourism news the most positive" |
| 13 | Bar chart | Y `Headlines[source]` (Top N 10 by count), X `Average sentiment` | which media are more critical |
| 14 | Table + slicer `Headlines[label]` | date, source, headline, compound | examples |
Write a short interpretation text box next to every AI visual.

## 5. Design change after AI feedback (before / after)
Screenshot page 1 → `screenshots/before.png` → ask an AI: *"Review this Power BI page for a tour-operator client; give 5 concrete readability improvements."* → apply 1–3 → `screenshots/after.png` → AI log entry 11 (what you accepted / rejected and why).

## 6. Save, GitHub, exports
1. File → Save as → **Power BI project (*.pbip)** → `report\Japan_Tourism.pbip`. Check that `cache.abf` is not in `git status`.
2. File → Save as → `.pbix` (Moodle); File → Export → **Export to PDF** (Moodle).
3. Commit step by step (you work alone, the history shows the process):
   1 `data/` + `scripts/` · 2 `powerquery/` · 3 `python/` + headlines · 4 `dax/` + `DATA_MODEL.md` · 5 `report/` · 6 `screenshots/` · 7 `AI_USE_LOG.md` · 8 `README.md` + `slides/`

## 7. Demo video 3–5 min (MP4)
Win + G or OBS. Show: slicers → drill-down → anomaly → Decomposition Tree (add a level) → Key Influencers → sentiment page.
