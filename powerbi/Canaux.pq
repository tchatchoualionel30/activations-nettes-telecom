let
    Source = Csv.Document(File.Contents(Dossier & "/data/canaux.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Donnees = Table.TransformColumnTypes(Entetes, {{"canal", type text}}, "en-US")
in Donnees
