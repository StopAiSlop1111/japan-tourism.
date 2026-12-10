// Query name: JntoRaw   (staging - untick "Enable load")
// Source 1: JNTO (Japan National Tourism Organization), "Visitor arrivals by nationality and month".
//   Page: https://www.jnto.go.jp/statistics/data/visitors-statistics/  (file 国籍/月別 訪日外客数（2003年～2026年）.xlsx)
//   JNTO changes the file name every month, so we save the downloaded file in data\raw\ under a fixed name.
let
    Source       = Excel.Workbook(File.Contents(ProjectFolder & "data\raw\jnto_visitor_arrivals_2003_2026.xlsx"), null, true),
    // 1. keep only the sheets named 2015 ... 2025
    YearNames    = List.Transform({Number.From(FirstYear)..Number.From(LastYear)}, Text.From),
    YearSheets   = Table.SelectRows(Source, each [Kind] = "Sheet" and List.Contains(YearNames, [Name])),
    AddedYear    = Table.AddColumn(YearSheets, "Year", each Number.From([Name]), Int64.Type),
    // 2. parse every sheet with our function and append the results
    Parsed       = Table.AddColumn(AddedYear, "Rows", each fnParseJntoSheet([Data], [Year])),
    Combined     = Table.Combine(Parsed[Rows]),
    // 3. translate the Japanese labels; inner join drops anything that is not in our map
    Mapped       = Table.NestedJoin(Combined, {"LabelJP"}, MarketMap, {"LabelJP"}, "Map", JoinKind.Inner),
    Expanded     = Table.ExpandTableColumn(Mapped, "Map", {"Market", "Region", "RowType"}),
    ChangedTypes = Table.TransformColumnTypes(Expanded, {{"Arrivals", Int64.Type}, {"Date", type date}})
in
    ChangedTypes
