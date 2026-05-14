import pickle
import pandas as pd
from pathlib import Path

from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

MODEL_PATH = MODELS_DIR / "model_gagnant.pkl"

# =========================================================
# CONFIG MODELE
# =========================================================

TARGET = "gagnant_famille"

FEATURES = [
    "population",
    "taux_chomage",
    "taux_infraction_pour_mille"
]

# =========================================================
# LOAD DATA
# =========================================================

df = pd.read_csv(DATA_PATH)

# sécurité : enlever NaN éventuels
df = df.dropna(subset=FEATURES + [TARGET])

X = df[FEATURES].copy()
y = df[TARGET].copy()

# encodage label
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print("Dataset chargé :", df.shape)
print("Features :", FEATURES)
print("Target :", TARGET)
print("Classes :", list(label_encoder.classes_))

# =========================================================
# MODELE
# =========================================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("mlp", MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        solver="adam",
        alpha=0.0005,
        learning_rate="adaptive",
        max_iter=2000,
        random_state=42
    ))
])

# =========================================================
# TRAIN FINAL MODEL
# =========================================================

model.fit(X, y_encoded)

# =========================================================
# SAVE MODEL
# =========================================================

with open(MODEL_PATH, "wb") as f:
    pickle.dump({
        "model": model,
        "features": FEATURES,
        "target": TARGET,
        "label_encoder": label_encoder,
        "model_name": "MLPClassifier",
        "params": {
            "hidden_layer_sizes": (64, 32),
            "activation": "relu",
            "solver": "adam",
            "alpha": 0.0005,
            "learning_rate": "adaptive",
            "max_iter": 2000
        }
    }, f)

print(f"Modèle sauvegardé dans : {MODEL_PATH}")