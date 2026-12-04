"""
Prédiction des retards de vols (retard à l'arrivée > 15 minutes).

Lance depuis la racine du dépôt :
    python prediction/prediction_retards.py
    python prediction/prediction_retards.py --sample 0     (tous les vols, plus long)

Entrée  : data/flights.csv
Sorties : prediction/predictions_test.csv  (à importer dans Power BI)
          prediction/metrics.json
"""
import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

RACINE = Path(__file__).resolve().parent.parent
COLONNES = ["YEAR", "MONTH", "DAY", "DAY_OF_WEEK", "AIRLINE", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT",
            "SCHEDULED_DEPARTURE", "SCHEDULED_TIME", "DISTANCE", "ARRIVAL_DELAY", "CANCELLED", "DIVERTED"]
SEUIL_RETARD = 15      # minutes
NB_AEROPORTS = 200     # les autres aéroports sont regroupés dans "AUTRE"


def charger_donnees(chemin, taille_echantillon):
    df = pd.read_csv(chemin, usecols=COLONNES,
                     dtype={"ORIGIN_AIRPORT": str, "DESTINATION_AIRPORT": str})
    # Même nettoyage que dans Power Query : vols réalisés, codes aéroport à 3 lettres
    df = df[(df["CANCELLED"] == 0) & (df["DIVERTED"] == 0)]
    df = df[(df["ORIGIN_AIRPORT"].str.len() == 3) & (df["DESTINATION_AIRPORT"].str.len() == 3)]
    df = df.dropna(subset=["ARRIVAL_DELAY"])
    if 0 < taille_echantillon < len(df):
        df = df.sample(taille_echantillon, random_state=42)
    return df.reset_index(drop=True)


def preparer_variables(df):
    X = pd.DataFrame({
        "MONTH": df["MONTH"],
        "DAY_OF_WEEK": df["DAY_OF_WEEK"],
        "DepHour": df["SCHEDULED_DEPARTURE"] // 100,
        "DISTANCE": df["DISTANCE"],
        "SCHEDULED_TIME": df["SCHEDULED_TIME"],
        "AIRLINE": df["AIRLINE"],
        "ORIGIN_AIRPORT": df["ORIGIN_AIRPORT"],
        "DESTINATION_AIRPORT": df["DESTINATION_AIRPORT"],
    })
    # On regroupe les aéroports rares pour limiter le nombre de catégories
    frequents = pd.concat([df["ORIGIN_AIRPORT"], df["DESTINATION_AIRPORT"]]).value_counts().head(NB_AEROPORTS).index
    for col in ["ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]:
        X[col] = X[col].where(X[col].isin(frequents), "AUTRE")
    for col in ["AIRLINE", "ORIGIN_AIRPORT", "DESTINATION_AIRPORT"]:
        X[col] = X[col].astype("category")
    return X


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(RACINE / "data" / "flights.csv"))
    parser.add_argument("--sample", type=int, default=500000,
                        help="nombre de vols utilisés (0 = tous)")
    args = parser.parse_args()

    print("Chargement des données...")
    df = charger_donnees(args.data, args.sample)
    y = (df["ARRIVAL_DELAY"] > SEUIL_RETARD).astype(int)
    X = preparer_variables(df)
    print(f"{len(df):,} vols, taux de retard = {y.mean():.1%}")

    X_train, X_test, y_train, y_test, df_train, df_test = train_test_split(
        X, y, df, test_size=0.2, random_state=42, stratify=y)

    print("Entraînement du modèle...")
    # DEPARTURE_DELAY n'est volontairement pas utilisé : on ne le connaît pas avant le vol
    modele = HistGradientBoostingClassifier(categorical_features="from_dtype",
                                            class_weight="balanced", random_state=42)
    modele.fit(X_train, y_train)

    proba = modele.predict_proba(X_test)[:, 1]
    pred = (proba >= 0.5).astype(int)
    metriques = {
        "nb_vols_utilises": int(len(df)),
        "taux_de_retard": round(float(y.mean()), 4),
        "accuracy": round(float(accuracy_score(y_test, pred)), 4),
        "accuracy_si_on_predit_toujours_pas_de_retard": round(float(1 - y_test.mean()), 4),
        "precision": round(float(precision_score(y_test, pred)), 4),
        "recall": round(float(recall_score(y_test, pred)), 4),
        "f1": round(float(f1_score(y_test, pred)), 4),
        "auc": round(float(roc_auc_score(y_test, proba)), 4),
    }
    print(json.dumps(metriques, indent=2))

    sortie = pd.DataFrame({
        "FlightDate": pd.to_datetime(df_test[["YEAR", "MONTH", "DAY"]].rename(columns=str.lower)).dt.date,
        "AIRLINE": df_test["AIRLINE"],
        "ORIGIN_AIRPORT": df_test["ORIGIN_AIRPORT"],
        "DESTINATION_AIRPORT": df_test["DESTINATION_AIRPORT"],
        "IsDelayed_Reel": y_test,
        "Proba_Retard": proba.round(4),
        "Prediction": pred,
    })
    sortie.to_csv(RACINE / "prediction" / "predictions_test.csv", index=False)
    (RACINE / "prediction" / "metrics.json").write_text(json.dumps(metriques, indent=2), encoding="utf-8")
    print("Fichiers écrits dans prediction/")


if __name__ == "__main__":
    main()
