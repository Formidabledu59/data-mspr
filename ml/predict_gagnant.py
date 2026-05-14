import pickle
import pandas as pd
from pathlib import Path

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "model_gagnant.pkl"
INPUT_PATH = BASE_DIR / "data" / "prediction_input.csv"
OUTPUT_PATH = BASE_DIR / "outputs" / "predictions_finales_gagnant.csv"

# =========================================================
# LOAD MODEL
# =========================================================

with open(MODEL_PATH, "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
features = saved["features"]
target = saved["target"]
label_encoder = saved["label_encoder"]

# =========================================================
# LOAD INPUT
# =========================================================

df_input = pd.read_csv(INPUT_PATH)

missing_cols = [col for col in features if col not in df_input.columns]
if missing_cols:
    raise ValueError(
        f"Colonnes manquantes dans prediction_input.csv : {missing_cols}\n"
        f"Colonnes attendues : {features}\n"
        f"Colonnes trouvées : {df_input.columns.tolist()}"
    )

X = df_input[features].copy()

# =========================================================
# PREDICT
# =========================================================

predictions_encoded = model.predict(X)
predictions_labels = label_encoder.inverse_transform(predictions_encoded)

df_output = df_input.copy()
df_output[f"{target}_predit"] = predictions_labels

OUTPUT_PATH.parent.mkdir(exist_ok=True)
df_output.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

print(f"Prédictions exportées : {OUTPUT_PATH}")
print(df_output.head())