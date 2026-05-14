import pickle
import pandas as pd
import numpy as np
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.model_selection import cross_val_predict, cross_validate, KFold
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODELS_DIR = BASE_DIR / "models"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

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
# LOAD DATA
# =========================================================

df = pd.read_csv(DATA_PATH)

summary_rows = []

# =========================================================
# EVALUATE ALL MODELS
# =========================================================

for target_name in TARGETS:
    print(f"\n=== Evaluation du modèle {target_name} ===")

    model_path = MODELS_DIR / f"model_{target_name.lower()}.pkl"

    with open(model_path, "rb") as f:
        saved = pickle.load(f)

    model = saved["model"]
    features = saved["features"]
    target = saved["target"]

    X = df[features].copy()
    y = df[target].copy()

    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    scores = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring={
            "mse": "neg_mean_squared_error",
            "mae": "neg_mean_absolute_error",
            "r2": "r2"
        },
        return_train_score=False
    )

    y_pred_cv = cross_val_predict(model, X, y, cv=cv)

    mse = mean_squared_error(y, y_pred_cv)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y, y_pred_cv)
    r2 = r2_score(y, y_pred_cv)

    metrics_text = f"""
Evaluation du modèle Random Forest
==================================

Target : {target}
Features : {features}

Cross-validation : 5 folds

MSE global : {mse:.4f}
RMSE global : {rmse:.4f}
MAE global : {mae:.4f}
R2 global : {r2:.4f}

MSE CV mean : {(-scores["test_mse"]).mean():.4f}
MAE CV mean : {(-scores["test_mae"]).mean():.4f}
R2 CV mean : {scores["test_r2"].mean():.4f}
R2 CV std : {scores["test_r2"].std():.4f}
"""

    metrics_path = OUTPUT_DIR / f"metrics_{target.lower()}.txt"
    with open(metrics_path, "w", encoding="utf-8") as f:
        f.write(metrics_text)

    print(metrics_text)

    # Export predictions test
    df_pred = df[["id_commune", "code_commune"] + features].copy()
    df_pred[f"{target}_reel"] = y
    df_pred[f"{target}_predit"] = y_pred_cv
    df_pred["erreur"] = df_pred[f"{target}_reel"] - df_pred[f"{target}_predit"]
    df_pred["erreur_absolue"] = np.abs(df_pred["erreur"])

    df_pred.to_csv(
        OUTPUT_DIR / f"predictions_test_{target.lower()}.csv",
        index=False,
        encoding="utf-8"
    )

    # Graphe reel vs predit
    plt.figure(figsize=(8, 6))
    plt.scatter(y, y_pred_cv, alpha=0.7)
    plt.xlabel("Valeurs réelles")
    plt.ylabel("Valeurs prédites")
    plt.title(f"Random Forest - Réel vs Prédit ({target})")
    plt.grid(True, alpha=0.3)

    min_val = min(y.min(), y_pred_cv.min())
    max_val = max(y.max(), y_pred_cv.max())
    plt.plot([min_val, max_val], [min_val, max_val], "r--")

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"real_vs_pred_{target.lower()}.png", dpi=150)
    plt.close()

    # Importance des variables
    if hasattr(model, "feature_importances_"):
        model.fit(X, y)
        importances = model.feature_importances_
        idx = np.argsort(importances)

        plt.figure(figsize=(8, 5))
        plt.barh(np.array(features)[idx], importances[idx])
        plt.xlabel("Importance")
        plt.title(f"Importance des variables - {target}")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / f"feature_importance_{target.lower()}.png", dpi=150)
        plt.close()

    summary_rows.append({
        "target": target,
        "mse": mse,
        "rmse": rmse,
        "mae": mae,
        "r2": r2,
        "mse_cv_mean": (-scores["test_mse"]).mean(),
        "mae_cv_mean": (-scores["test_mae"]).mean(),
        "r2_cv_mean": scores["test_r2"].mean(),
        "r2_cv_std": scores["test_r2"].std()
    })

# =========================================================
# GLOBAL SUMMARY
# =========================================================

df_summary = pd.DataFrame(summary_rows)
df_summary.to_csv(OUTPUT_DIR / "metrics_summary_voix_all.csv", index=False, encoding="utf-8")

print(f"\nRésultats générés dans : {OUTPUT_DIR}")
print(df_summary)