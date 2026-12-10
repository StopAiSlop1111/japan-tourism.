// Query name: FactFX   (loaded - second fact table, 1 row per month)
// Source 2: FRED, Federal Reserve Bank of St. Louis - series EXJPUS
//   "Japanese Yen to U.S. Dollar Spot Exchange Rate", monthly average (Board of Governors, H.10 release).
//   Higher value = weaker yen = Japan is cheaper for foreign tourists.
// Offline alternative: Source = Csv.Document(File.Contents(ProjectFolder & "data\raw\fred_EXJPUS.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
let
    Source         = Csv.Document(Web.Contents("https://fred.stlouisfed.org/graph/fredgraph.csv?id=EXJPUS"),
                                  [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders= Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    RenamedColumns = Table.RenameColumns(PromotedHeaders, {{"observation_date", "Date"}, {"EXJPUS", "JPY_per_USD"}}),
    // FRED marks missing values with "." or an empty cell
    RemovedMissing = Table.SelectRows(RenamedColumns, each [JPY_per_USD] <> "" and [JPY_per_USD] <> "."),
    ChangedTypes   = Table.TransformColumnTypes(RemovedMissing, {{"Date", type date}, {"JPY_per_USD", type number}}, "en-US"),
    FilteredYears  = Table.SelectRows(ChangedTypes, each Date.Year([Date]) >= FirstYear and Date.Year([Date]) <= LastYear)
in
    FilteredYears
