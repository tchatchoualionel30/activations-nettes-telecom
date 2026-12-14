let
    Source = Csv.Document(File.Contents(Dossier & "/exports/retards.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Donnees = Table.TransformColumnTypes(Entetes, {{"semaine", type date}, {"canal", type text}, {"event_id", type text}, {"date_action", type date}, {"recu", type date}}, "en-US")
in Donnees
