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

MODEL_PATH = MODELS_DIR / "model_voix_ed.pkl"

# =========================================================
# CONFIG MODELE
# =========================================================

TARGET = "voix_ED"

FEATURES = [
    "annee",
    "population",
    "taux_chomage",
    "taux_infraction_pour_mille"
]

# Paramètres repris de Orange
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=11,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1
)

# =========================================================
# LOAD DATA
# =========================================================

df = pd.read_csv(DATA_PATH)

X = df[FEATURES].copy()
y = df[TARGET].copy()

print("Dataset chargé :", df.shape)
print("Features :", FEATURES)
print("Target :", TARGET)

# =========================================================
# TRAIN FINAL MODEL
# =========================================================

model.fit(X, y)

# =========================================================
# SAVE MODEL
# =========================================================

with open(MODEL_PATH, "wb") as f:
    pickle.dump({
        "model": model,
        "features": FEATURES,
        "target": TARGET,
        "model_name": "RandomForestRegressor",
        "orange_params": {
            "n_estimators": 100,
            "max_depth": 11,
            "min_samples_split": 5
        }
    }, f)

print(f"Modèle sauvegardé dans : {MODEL_PATH}")