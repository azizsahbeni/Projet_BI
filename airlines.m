// Requête Power Query : airlines
let
    Chemin = "C:\Projet_Vols\data\airlines.csv",
    Source = Csv.Document(File.Contents(Chemin), [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Entetes, {{"IATA_CODE", type text}, {"AIRLINE", type text}})
in
    Types
