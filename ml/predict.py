import pickle
import pandas as pd
from pathlib import Path

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "model_voix_ed.pkl"
INPUT_PATH = BASE_DIR / "data" / "prediction_input.csv"
OUTPUT_PATH = BASE_DIR / "outputs" / "predictions_finales_voix_ed.csv"

# =========================================================
# LOAD MODEL
# =========================================================

with open(MODEL_PATH, "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
features = saved["features"]
target = saved["target"]

# =========================================================
# LOAD INPUT
# =========================================================

df_input = pd.read_csv(INPUT_PATH)

X = df_input[features].copy()

# =========================================================
# PREDICT
# =========================================================

predictions = model.predict(X)

df_output = df_input.copy()
df_output[f"{target}_predit"] = predictions

OUTPUT_PATH.parent.mkdir(exist_ok=True)
df_output.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

print(f"Prédictions exportées : {OUTPUT_PATH}")
print(df_output.head())