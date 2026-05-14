import pickle
import pandas as pd
from pathlib import Path

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
INPUT_PATH = BASE_DIR / "data" / "prediction_input.csv"
OUTPUT_PATH = BASE_DIR / "outputs" / "predictions_finales_voix_all.csv"

# =========================================================
# CONFIG
# =========================================================

TARGETS = [
    "voix_EG",
    "voix_G",
    "voix_C",
    "voix_D",
    "voix_ED"
]

# =========================================================
# LOAD INPUT
# =========================================================

df_input = pd.read_csv(INPUT_PATH)
df_output = df_input.copy()

# =========================================================
# PREDICT ALL TARGETS
# =========================================================

for target_name in TARGETS:
    model_path = MODELS_DIR / f"model_{target_name.lower()}.pkl"

    with open(model_path, "rb") as f:
        saved = pickle.load(f)

    model = saved["model"]
    features = saved["features"]
    target = saved["target"]

    missing_cols = [col for col in features if col not in df_input.columns]
    if missing_cols:
        raise ValueError(
            f"Colonnes manquantes dans prediction_input.csv pour {target} : {missing_cols}\n"
            f"Colonnes attendues : {features}\n"
            f"Colonnes trouvées : {df_input.columns.tolist()}"
        )

    X = df_input[features].copy()
    predictions = model.predict(X)

    df_output[f"{target}_predit"] = predictions

OUTPUT_PATH.parent.mkdir(exist_ok=True)
df_output.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

print(f"Prédictions exportées : {OUTPUT_PATH}")
print(df_output.head())