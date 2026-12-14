let
    Source = Csv.Document(File.Contents(Dossier & "/exports/rejets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Donnees = Table.TransformColumnTypes(Entetes, {{"semaine", type date}, {"event_id", type text}, {"id", type text}, {"canal", type text}, {"offre", type text}, {"motif", type text}}, "en-US")
in Donnees
