import pickle
import pandas as pd
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

MODEL_PATH = MODELS_DIR / "model_gagnant.pkl"

TARGET = "gagnant_famille"

FEATURES = [
    "annee",
    "inscrits",
    "population",
    "taux_chomage",
    "taux_infraction_pour_mille",
]

MODEL_PARAMS = {
    "n_estimators": 300,
    "max_depth": 10,
    "min_samples_split": 5,
    "class_weight": "balanced",
    "random_state": 42,
    "n_jobs": -1,
}

df = pd.read_csv(DATA_PATH)
df = df.dropna(subset=FEATURES + [TARGET])

X = df[FEATURES].copy()
y = df[TARGET].copy()

label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print(f"Dataset chargé : {df.shape}")
print(f"Features        : {FEATURES}")
print(f"Target          : {TARGET}")
print(f"Classes         : {list(label_encoder.classes_)}")
print("\nDistribution des classes :")
for c in label_encoder.classes_:
    n = (y == c).sum()
    print(f"  {c:<3} : {n:>4} communes ({n/len(y)*100:.1f}%)")

model = RandomForestClassifier(**MODEL_PARAMS)

print("\nEntraînement du modèle...")
model.fit(X, y_encoded)
print("Modèle entraîné.")

print("\nImportance des features :")
importances = sorted(
    zip(FEATURES, model.feature_importances_),
    key=lambda x: x[1],
    reverse=True,
)
for feat, imp in importances:
    bar = "█" * int(imp * 50)
    print(f"  {feat:<30} {imp:.4f} {bar}")

with open(MODEL_PATH, "wb") as f:
    pickle.dump(
        {
            "model": model,
            "features": FEATURES,
            "target": TARGET,
            "label_encoder": label_encoder,
            "model_name": "RandomForestClassifier",
            "params": MODEL_PARAMS,
            "notes": (
                "Modèle v2 : RandomForest class_weight=balanced, "
                "features = annee, inscrits, population, taux_chomage, taux_infraction_pour_mille."
            ),
        },
        f,
    )

print(f"\nModèle sauvegardé dans : {MODEL_PATH}")