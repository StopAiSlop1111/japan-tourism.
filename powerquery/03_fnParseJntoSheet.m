// Query name: fnParseJntoSheet   (a FUNCTION - written with AI help, see docs/AI_USE_LOG.md)
// Input : one year sheet of the JNTO Excel file + the year.
// Output: table LabelJP | Date | Arrivals  (one row per market and month).
// Why a function: the 11 year sheets have the same idea but a different layout:
//   - the header row ("1月", "伸率", "2月", ...) is not always on the same row,
//   - since 2020 sub-items (Israel, Turkey, GCC, Nordic countries) are in the 2nd column,
//   - "伸率" columns (growth %) and "累計" (year total) must be dropped.
(Sheet as table, Year as number) as table =>
let
    Rows           = Table.ToRows(Sheet),
    // 1. find the header row = the first row that contains the text "1月" (January)
    HeaderIndex    = List.PositionOf(List.Transform(Rows, each List.Contains(_, "1月")), true),
    Skipped        = Table.Skip(Sheet, HeaderIndex),
    Promoted       = Table.PromoteHeaders(Skipped, [PromoteAllScalars = true]),
    ColNames       = Table.ColumnNames(Promoted),
    // 2. month columns are the ones that end with "月" ("1月" ... "12月"); this drops "伸率" and "累計"
    MonthCols      = List.Select(ColNames, each Text.EndsWith(_, "月")),
    // 3. label: 1st column, or the 2nd column for sub-items; remove full-width spaces (U+3000)
    AddedLabel     = Table.AddColumn(Promoted, "LabelJP", each
                       let a   = Record.Field(_, ColNames{0}),
                           b   = Record.Field(_, ColNames{1}),
                           raw = if a <> null then a else if b is text then b else null
                       in  if raw = null then null else Text.Trim(Text.Replace(Text.From(raw), "#(3000)", "")),
                       type text),
    RemovedNoLabel = Table.SelectRows(AddedLabel, each [LabelJP] <> null and [LabelJP] <> ""),
    KeptColumns    = Table.SelectColumns(RemovedNoLabel, {"LabelJP"} & MonthCols),
    // 4. unpivot the 12 month columns into rows (also removes empty cells)
    Unpivoted      = Table.UnpivotOtherColumns(KeptColumns, {"LabelJP"}, "MonthJP", "Arrivals"),
    // 5. keep numbers only (notes at the bottom of the sheet are text)
    OnlyNumbers    = Table.SelectRows(Unpivoted, each [Arrivals] is number),
    AddedDate      = Table.AddColumn(OnlyNumbers, "Date",
                       each #date(Year, Number.From(Text.BeforeDelimiter([MonthJP], "月")), 1), type date),
    Result         = Table.SelectColumns(AddedDate, {"LabelJP", "Date", "Arrivals"})
in
    Result
