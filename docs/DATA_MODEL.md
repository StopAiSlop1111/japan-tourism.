# Data model (requirement 2.4)

## Final model — star schema with two fact tables sharing one date dimension
```
      DimMarket (46)                        DimDate (4,018 days, calculated, marked as date table)
      Market (key)                          Date (key) · Year · MonthNo · Month · YearMonth
      Region · SortOrder · MarketType       Quarter · Period · Season
            │ 1                                 │ 1                    │ 1
            ▼ *                                 ▼ *                    ▼ *
      ┌──────────── FactArrivals (5,988) ─────────────┐         FactFX (132)
      │ Market · Date · Arrivals                       │         Date · JPY_per_USD
      │ Arrivals_2019_same_month · Vs2019 · JPY_per_USD│
      └────────────────────────────────────────────────┘

      Headlines (545) — separate table, no relationship          _Measures — measure folder
```
| Relationship | Cardinality | Cross filter |
|---|---|---|
| DimMarket[Market] → FactArrivals[Market] | 1 : * | Single |
| DimDate[Date] → FactArrivals[Date] | 1 : * | Single |
| DimDate[Date] → FactFX[Date] | 1 : * | Single |

**Grain:** FactArrivals = one market × one month (date = the 1st day of the month); FactFX = one month.
**Why DimDate is daily although data is monthly:** a continuous daily calendar marked as a date table is what DAX time-intelligence (`SAMEPERIODLASTYEAR`, `TOTALYTD`) needs. Facts use the 1st of the month, so every fact row finds its date.
**Why single direction:** filters go from dimensions to facts. With *Both*, FactArrivals would filter DimDate, and through DimDate it would also filter FactFX — an unwanted path (e.g. choosing a market would "filter" the exchange rate). Single keeps the two facts independent; they meet only through DimDate.
**Why JPY_per_USD is also a column in FactArrivals:** the AI visuals (Key Influencers) can only use columns of the analysed table or tables on the "one" side; FactFX is on the "many" side, so we copy the month's rate into each arrivals row in Power Query. For charts of the rate we use FactFX.
**Why Headlines is not related:** different period (Dec 2025 – Dec 2026, outside DimDate) and grain (one headline per day).

## AI proposal vs our final model (required comparison)
Prompt to Claude (10 Dec 2026): *"I have JNTO arrivals by market and month (2015–2025), a monthly JPY/USD rate from FRED and news headlines. Propose a Power BI data model."*

| AI proposed (first draft) | Our decision | Why |
|---|---|---|
| FactArrivals (Market, Date, Arrivals) + DimMarket + **daily DimDate** with CALENDAR, marked as date table | ✅ Accepted | Allows `SAMEPERIODLASTYEAR` and `TOTALYTD`. |
| FactFX as a second fact table linked to DimDate | ✅ Accepted | Rate is per month, not per market. |
| Keep only the leaf rows of the JNTO table (countries), drop totals | ✅ Accepted, **but extended** | We found that in 2015 countries do not add up to region totals → added "Other <Region>" residual rows; added QA_TotalCheck. |
| Exchange rate only in FactFX | ❌ Changed — also a column in FactArrivals | Needed as an explanatory factor in Key Influencers (see above). |
| Headlines unrelated | ✅ Accepted | Different period and grain. |

> **To do:** ask a second assistant (e.g. ChatGPT) the same prompt and add a short comparison here — a typical defence question.
