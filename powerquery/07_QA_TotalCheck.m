// Query name: QA_TotalCheck   (untick "Enable load") - quality check, must return 0 rows
// Compares the sum of all markets with JNTO's own total (総数) for every month.
let
    JntoTotal  = Table.SelectRows(JntoRaw, each [RowType] = "Total"),
    OurSum     = Table.Group(FactArrivals, {"Date"}, {{"OurTotal", each List.Sum([Arrivals]), type number}}),
    Joined     = Table.NestedJoin(JntoTotal, {"Date"}, OurSum, {"Date"}, "S", JoinKind.LeftOuter),
    Expanded   = Table.ExpandTableColumn(Joined, "S", {"OurTotal"}),
    Difference = Table.SelectRows(Expanded, each [OurTotal] <> [Arrivals])
in
    Difference
