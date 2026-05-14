import pickle
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

# =========================================================
# CONFIG
# =========================================================

FEATURES = [
    "annee",
    "population",
    "taux_chomage",
    "taux_infraction_pour_mille"
]

TARGETS = [
    "voix_EG",
    "voix_G",
    "voix_C",
    "voix_D",
    "voix_ED"
]

# Paramètres repris de Orange / ton script actuel
MODEL_PARAMS = {
    "n_estimators": 100,
    "max_depth": 11,
    "min_samples_split": 5,
    "random_state": 42,
    "n_jobs": -1
}

# =========================================================
# LOAD DATA
# =========================================================

df = pd.read_csv(DATA_PATH)

X = df[FEATURES].copy()

print("Dataset chargé :", df.shape)
print("Features :", FEATURES)
print("Targets :", TARGETS)

# =========================================================
# TRAIN + SAVE ALL MODELS
# =========================================================

for target in TARGETS:
    print(f"\n--- Entraînement du modèle pour {target} ---")

    y = df[target].copy()

    model = RandomForestRegressor(**MODEL_PARAMS)
    model.fit(X, y)

    model_path = MODELS_DIR / f"model_{target.lower()}.pkl"

    with open(model_path, "wb") as f:
        pickle.dump({
            "model": model,
            "features": FEATURES,
            "target": target,
            "model_name": "RandomForestRegressor",
            "orange_params": {
                "n_estimators": MODEL_PARAMS["n_estimators"],
                "max_depth": MODEL_PARAMS["max_depth"],
                "min_samples_split": MODEL_PARAMS["min_samples_split"]
            }
        }, f)

    print(f"Modèle sauvegardé dans : {model_path}")