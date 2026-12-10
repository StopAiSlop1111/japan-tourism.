// Query name: DimMarket   (loaded - dimension table, 1 row per market)
let
    Source       = MarketMap,
    OnlyMarkets  = Table.SelectRows(Source, each [RowType] = "Market"),
    KeptColumns  = Table.SelectColumns(OnlyMarkets, {"Market", "Region", "SortOrder"}),
    RemovedDupes = Table.Distinct(KeptColumns, {"Market"}),
    // "Other ..." markets are residuals, a separate group helps to hide them in rankings
    AddedType    = Table.AddColumn(RemovedDupes, "MarketType", each
                     if Text.StartsWith([Market], "Other") or [Market] = "Stateless / other" or [Market] = "GCC 6 countries"
                     then "Group of countries" else "Country / territory", type text)
in
    AddedType
