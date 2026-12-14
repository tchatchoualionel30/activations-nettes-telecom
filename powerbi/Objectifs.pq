let
    Source = Csv.Document(File.Contents(Dossier & "/data/objectifs.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Donnees = Table.TransformColumnTypes(Entetes, {{"semaine", type date}, {"canal", type text}, {"objectif", Int64.Type}}, "en-US")
in Donnees
