// Requête Power Query : flights
// Remplacer le chemin ci-dessous par le dossier où se trouve flights.csv
let
    Chemin = "C:\Projet_Vols\data\flights.csv",
    Source = Csv.Document(File.Contents(Chemin), [Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),

    // 1. On garde seulement les colonnes utiles (allège le modèle)
    Colonnes = Table.SelectColumns(Entetes, {
        "YEAR","MONTH","DAY","DAY_OF_WEEK","AIRLINE","ORIGIN_AIRPORT","DESTINATION_AIRPORT",
        "SCHEDULED_DEPARTURE","DEPARTURE_DELAY","SCHEDULED_TIME","DISTANCE","ARRIVAL_DELAY",
        "DIVERTED","CANCELLED","CANCELLATION_REASON",
        "AIR_SYSTEM_DELAY","SECURITY_DELAY","AIRLINE_DELAY","LATE_AIRCRAFT_DELAY","WEATHER_DELAY"}),

    // 2. Types de colonnes
    Types = Table.TransformColumnTypes(Colonnes, {
        {"YEAR", Int64.Type}, {"MONTH", Int64.Type}, {"DAY", Int64.Type}, {"DAY_OF_WEEK", Int64.Type},
        {"AIRLINE", type text}, {"ORIGIN_AIRPORT", type text}, {"DESTINATION_AIRPORT", type text},
        {"SCHEDULED_DEPARTURE", Int64.Type}, {"DEPARTURE_DELAY", Int64.Type}, {"SCHEDULED_TIME", Int64.Type},
        {"DISTANCE", Int64.Type}, {"ARRIVAL_DELAY", Int64.Type}, {"DIVERTED", Int64.Type}, {"CANCELLED", Int64.Type},
        {"CANCELLATION_REASON", type text}, {"AIR_SYSTEM_DELAY", Int64.Type}, {"SECURITY_DELAY", Int64.Type},
        {"AIRLINE_DELAY", Int64.Type}, {"LATE_AIRCRAFT_DELAY", Int64.Type}, {"WEATHER_DELAY", Int64.Type}}),

    // 3. On enlève les vols dont l'aéroport est un code numérique (pas de ville ni de coordonnées)
    CodesIATA = Table.SelectRows(Types, each Text.Length([ORIGIN_AIRPORT]) = 3 and Text.Length([DESTINATION_AIRPORT]) = 3),

    // 4. Causes de retard : vide = 0
    Causes = Table.ReplaceValue(CodesIATA, null, 0, Replacer.ReplaceValue,
        {"AIR_SYSTEM_DELAY","SECURITY_DELAY","AIRLINE_DELAY","LATE_AIRCRAFT_DELAY","WEATHER_DELAY"}),

    // 5. Nouvelles colonnes
    FlightDate = Table.AddColumn(Causes, "FlightDate", each #date([YEAR],[MONTH],[DAY]), type date),
    DepHour = Table.AddColumn(FlightDate, "DepHour", each Number.IntegerDivide([SCHEDULED_DEPARTURE], 100), Int64.Type),
    IsDelayed = Table.AddColumn(DepHour, "IsDelayed",
        each if [ARRIVAL_DELAY] = null then null else if [ARRIVAL_DELAY] > 15 then 1 else 0, Int64.Type)
in
    IsDelayed
