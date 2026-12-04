# Analyse de la performance et prédiction de retards de vols aériens

Projet BI (ISG Bizerte, 3LIG) réalisé avec Power BI et Python sur le dataset Kaggle
[US DOT Flight Delays](https://www.kaggle.com/datasets/usdot/flight-delays/data) (vols aux États-Unis en 2015).

**Équipe :** Oubaid Elhefiane, Mohamed Aziz Sahbani, Med Amine Gharbi, Ezer Medini, Sinda Moussaoui

## Objectifs

1. **Analyser la performance** des vols : taux de retard, retard moyen, annulations, causes de retard, par compagnie, aéroport et période.
2. **Prédire les retards** : estimer, avant le vol, la probabilité qu'un vol arrive avec plus de 15 minutes de retard.

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| `data/` | Instructions pour télécharger les données (CSV non versionnés) |
| `powerquery/` | Code M de préparation des 3 tables (`flights`, `airlines`, `airports`) |
| `dax/` | Table Calendar et mesures DAX |
| `powerbi/` | Fichier `.pbix` du rapport et captures d'écran |
| `prediction/` | Script Python du modèle de prédiction |
| `docs/` | Guide pas à pas pour reconstruire le rapport Power BI |

## Prérequis

- Power BI Desktop (Windows)
- Python 3.9 ou plus récent

## Installation

```bash
git clone <URL_DU_DEPOT>
cd projet-retards-vols
pip install -r requirements.txt
```

Puis télécharger les données (voir `data/README.md`) et les placer dans `data/`.

## Exécution

**1. Prédiction (Python)**

```bash
python prediction/prediction_retards.py            # échantillon de 500 000 vols
python prediction/prediction_retards.py --sample 0 # tous les vols (plus long)
```

Le script nettoie les données (vols réalisés, aéroports à code IATA), entraîne un modèle
`HistGradientBoostingClassifier` et écrit `prediction/predictions_test.csv` et `prediction/metrics.json`.
Seules les informations connues avant le vol sont utilisées (mois, jour de la semaine, heure prévue,
distance, durée prévue, compagnie, aéroports) ; le retard au départ est volontairement exclu.

**2. Rapport (Power BI)**

Suivre `docs/guide_power_bi.md` : import avec `powerquery/*.m`, table `Calendar`, relations, mesures `dax/mesures.dax`,
puis pages du rapport. Pour afficher les prédictions, importer `prediction/predictions_test.csv` dans Power BI.

## Résultats

Voir les captures dans `powerbi/` et les métriques du modèle dans `prediction/metrics.json`.
