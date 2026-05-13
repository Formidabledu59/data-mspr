import pickle
import pandas as pd
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "model_voix_ed.pkl"

with open(MODEL_PATH, "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
features = saved["features"]
target = saved["target"]

app = FastAPI(
    title="Electio Analytics API",
    description="API de prédiction du nombre de voix ED",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictionInput(BaseModel):
    annee: int = Field(..., example=2027)
    tour: int = Field(..., example=1)
    inscrits: float = Field(..., example=15000)
    exprimes: float = Field(..., example=11000)
    population: float = Field(..., example=12000)
    taux_chomage: float = Field(..., example=8.4)
    taux_infraction_pour_mille: float = Field(..., example=12.1)

@app.get("/")
def root():
    return {
        "message": "API de prédiction voix_ED",
        "target": target,
        "features_attendues": features
    }

@app.post("/predict")
def predict(data: PredictionInput):
    input_dict = {
        "annee": data.annee,
        "tour": data.tour,
        "inscrits": data.inscrits,
        "exprimes": data.exprimes,
        "population": data.population,
        "taux_chomage": data.taux_chomage,
        "taux_infraction_pour_mille": data.taux_infraction_pour_mille
    }

    input_df = pd.DataFrame([input_dict])

    missing_cols = [col for col in features if col not in input_df.columns]
    if missing_cols:
        return {
            "error": "Colonnes manquantes pour le modèle",
            "missing_cols": missing_cols,
            "features_attendues": features,
            "colonnes_recues": input_df.columns.tolist()
        }

    input_df = input_df[features]

    prediction = model.predict(input_df)[0]

    return {
        "input": input_dict,
        "prediction_voix_ED": round(float(prediction), 2)
    }