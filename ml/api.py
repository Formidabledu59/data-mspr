import pickle
import pandas as pd
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

TARGETS = [
    "voix_EG",
    "voix_G",
    "voix_C",
    "voix_D",
    "voix_ED"
]


# =========================================================
# LOAD MODELS
# =========================================================

loaded_models = {}

for target_name in TARGETS:
    model_path = MODELS_DIR / f"model_{target_name.lower()}.pkl"

    with open(model_path, "rb") as f:
        saved = pickle.load(f)

    loaded_models[target_name] = {
        "model": saved["model"],
        "features": saved["features"],
        "target": saved["target"]
    }

reference_features = loaded_models[TARGETS[0]]["features"]


# =========================================================
# FASTAPI
# =========================================================

app = FastAPI(
    title="Electio Analytics API",
    description="API de prédiction du nombre de voix par courant politique",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# INPUT MODEL
# =========================================================

class PredictionInput(BaseModel):
    annee: int = Field(..., example=2027)
    tour: int = Field(1, example=1)
    inscrits: float = Field(..., example=15000)
    population: float = Field(..., example=12000)
    taux_chomage: float = Field(..., example=8.4)
    taux_infraction_pour_mille: float = Field(..., example=12.1)


# =========================================================
# ROUTES
# =========================================================

@app.get("/")
def root():
    return {
        "message": "API de prédiction multi-courants politiques",
        "targets_disponibles": TARGETS,
        "features_attendues": reference_features
    }


@app.post("/predict")
def predict(data: PredictionInput):
    input_dict = {
        "annee": data.annee,
        "tour": data.tour,
        "inscrits": data.inscrits,
        "population": data.population,
        "taux_chomage": data.taux_chomage,
        "taux_infraction_pour_mille": data.taux_infraction_pour_mille
    }

    input_df = pd.DataFrame([input_dict])

    missing_cols = [col for col in reference_features if col not in input_df.columns]
    if missing_cols:
        return {
            "error": "Colonnes manquantes pour les modèles",
            "missing_cols": missing_cols,
            "features_attendues": reference_features,
            "colonnes_recues": input_df.columns.tolist()
        }

    predictions = {}

    for target_name in TARGETS:
        model = loaded_models[target_name]["model"]
        features = loaded_models[target_name]["features"]

        model_input = input_df[features].copy()
        pred_value = model.predict(model_input)[0]

        predictions[f"{target_name}_predit"] = round(float(pred_value), 2)

    gagnant_famille_predite = max(predictions, key=predictions.get).replace("_predit", "")
    total_voix_predites = round(sum(predictions.values()), 2)

    return {
        "input": input_dict,
        "predictions": predictions,
        "gagnant_famille_predite": gagnant_famille_predite,
        "total_voix_predites": total_voix_predites
    }