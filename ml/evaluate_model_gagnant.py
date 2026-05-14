import pickle
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

from sklearn.model_selection import cross_val_predict, cross_validate, StratifiedKFold
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODEL_PATH = BASE_DIR / "models" / "model_gagnant.pkl"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

# =========================================================
# LOAD DATA + MODEL
# =========================================================

df = pd.read_csv(DATA_PATH)

with open(MODEL_PATH, "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
features = saved["features"]
target = saved["target"]
label_encoder = saved["label_encoder"]

# =========================================================
# ALIGNEMENT FEATURES (IMPORTANT)
# =========================================================

df = df.dropna(subset=features + [target])

X = df[features].copy()
y = df[target].copy()
y_encoded = label_encoder.transform(y)

# =========================================================
# CROSS VALIDATION
# =========================================================

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

scores = cross_validate(
    model,
    X,
    y_encoded,
    cv=cv,
    scoring={
        "accuracy": "accuracy",
        "precision_macro": "precision_macro",
        "recall_macro": "recall_macro",
        "f1_macro": "f1_macro"
    }
)

y_pred_cv = cross_val_predict(model, X, y_encoded, cv=cv)

# =========================================================
# METRICS
# =========================================================

accuracy = accuracy_score(y_encoded, y_pred_cv)
precision = precision_score(y_encoded, y_pred_cv, average="macro", zero_division=0)
recall = recall_score(y_encoded, y_pred_cv, average="macro", zero_division=0)
f1 = f1_score(y_encoded, y_pred_cv, average="macro", zero_division=0)

target_names = list(label_encoder.classes_)

report = classification_report(
    y_encoded,
    y_pred_cv,
    target_names=target_names,
    zero_division=0
)

metrics_text = f"""
Evaluation du modèle gagnant - MLPClassifier
===========================================

Target : {target}
Features : {features}

Cross-validation : 5 folds

Accuracy globale : {accuracy:.4f}
Precision macro : {precision:.4f}
Recall macro : {recall:.4f}
F1 macro : {f1:.4f}

Accuracy CV mean : {scores["test_accuracy"].mean():.4f}
Accuracy CV std : {scores["test_accuracy"].std():.4f}
Precision CV mean : {scores["test_precision_macro"].mean():.4f}
Recall CV mean : {scores["test_recall_macro"].mean():.4f}
F1 CV mean : {scores["test_f1_macro"].mean():.4f}

Rapport de classification :
{report}
"""

metrics_path = OUTPUT_DIR / "metrics_gagnant.txt"
with open(metrics_path, "w", encoding="utf-8") as f:
    f.write(metrics_text)

print(metrics_text)

# =========================================================
# EXPORT PREDICTIONS CV
# =========================================================

df_pred = df.copy()
df_pred["gagnant_reel"] = y
df_pred["gagnant_predit"] = label_encoder.inverse_transform(y_pred_cv)
df_pred["correct"] = df_pred["gagnant_reel"] == df_pred["gagnant_predit"]

df_pred.to_csv(
    OUTPUT_DIR / "predictions_test_gagnant.csv",
    index=False,
    encoding="utf-8"
)

# =========================================================
# CONFUSION MATRIX
# =========================================================

cm = confusion_matrix(y_encoded, y_pred_cv)

fig, ax = plt.subplots(figsize=(8, 6))
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=target_names)
disp.plot(ax=ax, cmap="Blues", colorbar=False)

plt.title("Matrice de confusion - Modèle gagnant")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "confusion_matrix_gagnant.png", dpi=150)
plt.close()

print(f"Résultats générés dans : {OUTPUT_DIR}")