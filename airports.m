// Requête Power Query : airports
let
    Chemin = "C:\Projet_Vols\data\airports.csv",
    Source = Csv.Document(File.Contents(Chemin), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"IATA_CODE", type text}, {"AIRPORT", type text}, {"CITY", type text}, {"STATE", type text},
        {"COUNTRY", type text}, {"LATITUDE", type number}, {"LONGITUDE", type number}}, "en-US")
in
    Types
