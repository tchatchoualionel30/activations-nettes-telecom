let
    Source = Csv.Document(File.Contents(Dossier & "/exports/cohortes.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Donnees = Table.TransformColumnTypes(Entetes, {{"semaine", type date}, {"canal", type text}, {"id", type text}, {"produit", type text}, {"commande", type date}, {"mature", Int64.Type}, {"active_j7", Int64.Type}, {"delai", Int64.Type}, {"annulee", Int64.Type}}, "en-US")
in Donnees
