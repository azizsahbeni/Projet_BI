# Guide Power BI (étapes dans l'ordre)

## 1. Importer les données
Power BI Desktop > Obtenir les données > Requête vide > Éditeur avancé, puis coller le contenu de :
- `powerquery/airlines.m`, `powerquery/airports.m`, `powerquery/flights.m`

Dans chaque fichier, modifier la ligne `Chemin = "C:\Projet_Vols\data\..."` selon l'emplacement réel.
Nommer les requêtes exactement `airlines`, `airports`, `flights`, puis Fermer et appliquer.
(Le chargement de `flights` prend quelques minutes.)

## 2. Table Calendar
Modélisation > Nouvelle table : coller `dax/calendar.dax`.
Trier la colonne `Mois` par `MoisNum` et `Jour` par `JourNum`.

## 3. Relations (vue Modèle)
| De (un) | Vers (plusieurs) | État |
|---|---|---|
| airlines[IATA_CODE] | flights[AIRLINE] | active |
| airports[IATA_CODE] | flights[ORIGIN_AIRPORT] | active |
| airports[IATA_CODE] | flights[DESTINATION_AIRPORT] | inactive |
| Calendar[Date] | flights[FlightDate] | active |

## 4. Mesures
Sélectionner la table `flights` > Nouvelle mesure : coller les mesures de `dax/mesures.dax` une par une.

## 5. Pages du rapport
- **Vue d'ensemble** : cartes (Total Vols, Taux de Retard, Retard Moyen Arrivée, Taux d'Annulation), courbe du Taux de Retard par mois, segment Calendar[Mois].
- **Compagnies** : histogramme Taux de Retard par airlines[AIRLINE], tableau avec Total Vols et Retard Moyen Arrivée.
- **Aéroports** : carte (airports[LATITUDE], airports[LONGITUDE], taille = Total Vols, couleur = Taux de Retard), top 10 des aéroports.
- **Causes de retard** : histogramme des 5 mesures `Min Retard ...`, graphique en anneau de leur répartition.
- **Prédiction** : importer `prediction/predictions_test.csv` (voir le README), comparer Proba_Retard et IsDelayed_Reel.
