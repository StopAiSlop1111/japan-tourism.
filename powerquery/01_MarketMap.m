// Query name: MarketMap   (staging - untick "Enable load")
// Our translation table: Japanese row label in the JNTO file -> English market name, region and row type.
// RowType: Market (a country or "Other ..."), RegionTotal (e.g. アジア計 = Asia total), GroupTotal (Middle East, Nordic), Total (総数).
let
    Source          = Csv.Document(File.Contents(ProjectFolder & "data\dim_market.csv"),
                                   [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    ChangedTypes    = Table.TransformColumnTypes(PromotedHeaders,
                        {{"LabelJP", type text}, {"Market", type text}, {"Region", type text},
                         {"RowType", type text}, {"SortOrder", Int64.Type}})
in
    ChangedTypes
