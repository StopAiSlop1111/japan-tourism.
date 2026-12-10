// Query name: Headlines  (result of python/news_sentiment.py) - separate table, no relationship
let
    Source          = Csv.Document(File.Contents(ProjectFolder & "data\headlines_sentiment.csv"),
                                   [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    ChangedTypes    = Table.TransformColumnTypes(PromotedHeaders,
                        {{"date", type date}, {"source", type text}, {"headline", type text}, {"link", type text},
                         {"query", type text}, {"compound", type number}, {"label", type text}}, "en-US"),
    RemovedErrors   = Table.RemoveRowsWithErrors(ChangedTypes, {"date", "compound"}),
    AddedMonth      = Table.AddColumn(RemovedErrors, "Month", each Date.StartOfMonth([date]), type date)
in
    AddedMonth
// Option B (scoring inside Power Query): load data\headlines_raw.csv, then Transform -> Run Python script
// and paste python/powerquery_sentiment.py (needs: pip install pandas vaderSentiment).
