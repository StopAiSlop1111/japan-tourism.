// Query name: FactArrivals   (loaded - main fact table, 1 row per market per month)
let
    Leaves        = Table.SelectRows(JntoRaw, each [RowType] = "Market"),
    RegionTotals  = Table.SelectRows(JntoRaw, each [RowType] = "RegionTotal"),

    // ---------- STEP 1 WRITTEN WITH AI HELP: residual "Other <Region>" ----------
    // In 2015 JNTO did not publish "Other Asia", "Other Europe", ... rows, so the listed countries
    // do not add up to the region total. We add the difference as "Other <Region>".
    // From 2016 the difference is 0, so no rows are added.
    LeafSums      = Table.Group(Leaves, {"Region", "Date"}, {{"ListedSum", each List.Sum([Arrivals]), type number}}),
    JoinedSums    = Table.NestedJoin(RegionTotals, {"Region", "Date"}, LeafSums, {"Region", "Date"}, "L", JoinKind.LeftOuter),
    ExpandedSums  = Table.ExpandTableColumn(JoinedSums, "L", {"ListedSum"}),
    AddedResidual = Table.AddColumn(ExpandedSums, "Residual",
                      each [Arrivals] - (if [ListedSum] = null then 0 else [ListedSum]), type number),
    NonZero       = Table.SelectRows(AddedResidual, each [Residual] <> 0),
    AddedOther    = Table.AddColumn(NonZero, "OtherMarket", each "Other " & [Region], type text),
    ResidualRows  = Table.RenameColumns(Table.SelectColumns(AddedOther, {"OtherMarket", "Date", "Residual"}),
                      {{"OtherMarket", "Market"}, {"Residual", "Arrivals"}}),
    LeafRows      = Table.SelectColumns(Leaves, {"Market", "Date", "Arrivals"}),
    Appended      = Table.Combine({LeafRows, ResidualRows}),
    Grouped       = Table.Group(Appended, {"Market", "Date"}, {{"Arrivals", each List.Sum([Arrivals]), type number}}),
    // ---------------------------------------------------------------------------

    // ---------- STEP 2 WRITTEN WITH AI HELP: same month of 2019 (for the Key Influencers visual) ----------
    AddedMonthNo  = Table.AddColumn(Grouped, "MonthNo", each Date.Month([Date]), Int64.Type),
    Rows2019      = Table.SelectRows(AddedMonthNo, each Date.Year([Date]) = 2019),
    Joined2019    = Table.NestedJoin(AddedMonthNo, {"Market", "MonthNo"}, Rows2019, {"Market", "MonthNo"}, "Y2019", JoinKind.LeftOuter),
    Expanded2019  = Table.ExpandTableColumn(Joined2019, "Y2019", {"Arrivals"}, {"Arrivals_2019_same_month"}),
    AddedStatus   = Table.AddColumn(Expanded2019, "Vs2019", each
                      if Date.Year([Date]) < 2023 or [Arrivals_2019_same_month] = null or [Arrivals_2019_same_month] = 0 then null
                      else if [Arrivals] >= [Arrivals_2019_same_month] then "Above 2019" else "Below 2019", type text),
    // --------------------------------------------------------------------------------------------------------

    // yen rate of the month as a column, so that AI visuals can use it as an explanatory factor
    JoinedFX      = Table.NestedJoin(AddedStatus, {"Date"}, FactFX, {"Date"}, "FX", JoinKind.LeftOuter),
    ExpandedFX    = Table.ExpandTableColumn(JoinedFX, "FX", {"JPY_per_USD"}),
    RemovedHelper = Table.RemoveColumns(ExpandedFX, {"MonthNo"}),
    SortedRows    = Table.Sort(RemovedHelper, {{"Date", Order.Ascending}, {"Market", Order.Ascending}}),
    ChangedTypes  = Table.TransformColumnTypes(SortedRows,
                      {{"Market", type text}, {"Date", type date}, {"Arrivals", Int64.Type},
                       {"Arrivals_2019_same_month", Int64.Type}, {"JPY_per_USD", type number}})
in
    ChangedTypes
