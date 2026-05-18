import pickle
import pandas as pd
from pathlib import Path

from sklearn.model_selection import cross_val_predict, cross_validate, StratifiedKFold
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from sklearn.dummy import DummyClassifier

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "ml_dataset_elections_nb_voix.csv"
MODEL_PATH = BASE_DIR / "models" / "model_gagnant.pkl"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_PATH)

with open(MODEL_PATH, "rb") as f:
    saved = pickle.load(f)

model = saved["model"]
features = saved["features"]
target = saved["target"]
label_encoder = saved["label_encoder"]

df = df.dropna(subset=features + [target])
X = df[features].copy()
y = df[target].copy()
y_encoded = label_encoder.transform(y)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

print("=" * 60)
print("BASELINE 1 : Classe majoritaire")
print("=" * 60)

dummy = DummyClassifier(strategy="most_frequent", random_state=42)
y_pred_dummy = cross_val_predict(dummy, X, y_encoded, cv=cv)

acc_dummy = accuracy_score(y_encoded, y_pred_dummy)
bacc_dummy = balanced_accuracy_score(y_encoded, y_pred_dummy)
print(f"Accuracy         : {acc_dummy:.4f}")
print(f"Balanced accuracy: {bacc_dummy:.4f}")

print("\n" + "=" * 60)
print("BASELINE 2 : Gagnant année précédente")
print("=" * 60)

df_sorted = df.sort_values(["code_commune", "annee"]).reset_index(drop=True)
df_sorted["gagnant_precedent"] = df_sorted.groupby("code_commune")[target].shift(1)

mode_global = df[target].mode().iloc[0]
df_sorted["gagnant_precedent"] = df_sorted["gagnant_precedent"].fillna(mode_global)

y_true_b2 = label_encoder.transform(df_sorted[target])
y_pred_b2 = label_encoder.transform(df_sorted["gagnant_precedent"])

acc_b2 = accuracy_score(y_true_b2, y_pred_b2)
bacc_b2 = balanced_accuracy_score(y_true_b2, y_pred_b2)
print(f"Accuracy         : {acc_b2:.4f}")
print(f"Balanced accuracy: {bacc_b2:.4f}")

print("\n" + "=" * 60)
print("MODELE FINAL : RandomForest balanced")
print("=" * 60)

scores = cross_validate(
    model,
    X,
    y_encoded,
    cv=cv,
    scoring={
        "accuracy": "accuracy",
        "balanced_accuracy": "balanced_accuracy",
        "precision_macro": "precision_macro",
        "recall_macro": "recall_macro",
        "f1_macro": "f1_macro",
    },
)

y_pred_cv = cross_val_predict(model, X, y_encoded, cv=cv)

accuracy = accuracy_score(y_encoded, y_pred_cv)
bal_accuracy = balanced_accuracy_score(y_encoded, y_pred_cv)
precision = precision_score(y_encoded, y_pred_cv, average="macro", zero_division=0)
recall = recall_score(y_encoded, y_pred_cv, average="macro", zero_division=0)
f1 = f1_score(y_encoded, y_pred_cv, average="macro", zero_division=0)

target_names = list(label_encoder.classes_)

report = classification_report(
    y_encoded,
    y_pred_cv,
    target_names=target_names,
    zero_division=0,
)

cm = confusion_matrix(y_encoded, y_pred_cv)
cm_df = pd.DataFrame(cm, index=target_names, columns=target_names)
cm_df.index.name = "Réel \\ Prédit"

recap_classes = []
for i, c in enumerate(target_names):
    mask = y_encoded == i
    n_reel = mask.sum()
    n_pred = (y_pred_cv == i).sum()
    rec = (y_pred_cv[mask] == i).sum() / n_reel if n_reel > 0 else 0
    recap_classes.append(
        {
            "classe": c,
            "n_reel": int(n_reel),
            "n_predit": int(n_pred),
            "recall_pct": round(rec * 100, 1),
        }
    )

metrics_text = f"""
Évaluation du modèle gagnant — RandomForestClassifier (balanced)
================================================================

Target           : {target}
Features         : {features}
Cross-validation : 5 folds stratifiés

COMPARAISON AVEC LES BASELINES
------------------------------
                        Accuracy   Balanced acc
Baseline 1 (classe maj) : {acc_dummy:.4f}    {bacc_dummy:.4f}
Baseline 2 (recopie N-1): {acc_b2:.4f}    {bacc_b2:.4f}
Notre modèle            : {accuracy:.4f}    {bal_accuracy:.4f}

METRIQUES GLOBALES DU MODELE
----------------------------
Accuracy          : {accuracy:.4f}
Balanced accuracy : {bal_accuracy:.4f}
Precision macro   : {precision:.4f}
Recall macro      : {recall:.4f}
F1 macro          : {f1:.4f}

METRIQUES EN CROSS-VALIDATION (moyenne ± écart-type)
----------------------------------------------------
Accuracy CV       : {scores["test_accuracy"].mean():.4f} ± {scores["test_accuracy"].std():.4f}
Balanced acc CV   : {scores["test_balanced_accuracy"].mean():.4f} ± {scores["test_balanced_accuracy"].std():.4f}
Precision CV      : {scores["test_precision_macro"].mean():.4f} ± {scores["test_precision_macro"].std():.4f}
Recall CV         : {scores["test_recall_macro"].mean():.4f} ± {scores["test_recall_macro"].std():.4f}
F1 CV             : {scores["test_f1_macro"].mean():.4f} ± {scores["test_f1_macro"].std():.4f}

RAPPORT DE CLASSIFICATION DETAILLE
----------------------------------
{report}

RECAP PAR CLASSE
----------------
{pd.DataFrame(recap_classes).to_string(index=False)}

MATRICE DE CONFUSION
--------------------
{cm_df.to_string()}
"""

metrics_path = OUTPUT_DIR / "metrics_gagnant.txt"
with open(metrics_path, "w", encoding="utf-8") as f:
    f.write(metrics_text)

print(metrics_text)

cm_df.to_csv(OUTPUT_DIR / "confusion_matrix_gagnant.csv", encoding="utf-8")

df_pred = df.copy()
df_pred["gagnant_reel"] = y
df_pred["gagnant_predit"] = label_encoder.inverse_transform(y_pred_cv)
df_pred["correct"] = df_pred["gagnant_reel"] == df_pred["gagnant_predit"]

df_pred.to_csv(
    OUTPUT_DIR / "predictions_test_gagnant.csv",
    index=False,
    encoding="utf-8",
)

print(f"\nFichiers générés dans : {OUTPUT_DIR}")
print("  - metrics_gagnant.txt")
print("  - confusion_matrix_gagnant.csv")
print("  - predictions_test_gagnant.csv")