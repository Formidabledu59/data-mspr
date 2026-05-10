import pandas as pd
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# =========================================================
# CONFIG
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR / "warehouse" / "dataset_ml.csv"  # adapte si besoin

print("📥 Chargement du dataset ML depuis", DATASET_PATH)
df = pd.read_csv(DATASET_PATH)

print("  ↪ nombre de lignes :", len(df))
print("  ↪ années :", df["annee"].value_counts().sort_index())

# =========================================================
# 1. PRÉPARATION DES FEATURES ET DE LA TARGET
# =========================================================

# Features numériques
feature_cols = [
    "population",
    "taux_chomage",
    "taux_infraction_total",
    "delta_population",
    "delta_taux_chomage",
    "delta_taux_infraction_total",
    "annee",   # on garde aussi l'année comme feature
]

X = df[feature_cols].copy()
y = df["target_famille"].copy()

print("🎯 Target (familles politiques) :")
print(y.value_counts())

# Encodage des labels (texte -> chiffres)
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

print("  ↪ classes encodées :", list(label_encoder.classes_))

# =========================================================
# 2. SPLIT TRAIN/TEST
#    Option 1 : mélange aléatoire (stratifié)
#    Option 2 : train=2017, test=2022 pour simuler prédiction future
# =========================================================

# Option 2 : train 2017, test 2022 (plus logique pour ton cas)
train_mask = df["annee"] == 2017
test_mask = df["annee"] == 2022

X_train = X[train_mask]
X_test = X[test_mask]
y_train = y_encoded[train_mask]
y_test = y_encoded[test_mask]

print("🧪 Split train/test (train=2017, test=2022) :")
print("  ↪ X_train :", X_train.shape, "| X_test :", X_test.shape)

# =========================================================
# 3. ENTRAÎNEMENT DU MODELE
# =========================================================

clf = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,
    random_state=42,
    class_weight="balanced_subsample",
)

print("🚀 Entraînement du RandomForest...")
clf.fit(X_train, y_train)
print("✅ Modèle entraîné")

# =========================================================
# 4. ÉVALUATION SUR LE JEU DE TEST (2022)
# =========================================================

print("📊 Évaluation sur le jeu de test (2022)...")

y_pred = clf.predict(X_test)

print("=== Rapport de classification (par famille) ===")
print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))

print("=== Matrice de confusion ===")
cm = confusion_matrix(y_test, y_pred)
cm_df = pd.DataFrame(cm, index=label_encoder.classes_, columns=label_encoder.classes_)
print(cm_df)

# =========================================================
# 5. EXEMPLE DE PRÉDICTION POUR UNE COMMUNE
# =========================================================

def predict_for_row(row):
    """Prédire la famille gagnante pour une ligne du dataset."""
    x = row[feature_cols].values.reshape(1, -1)
    y_hat = clf.predict(x)[0]
    proba = clf.predict_proba(x)[0]
    label = label_encoder.inverse_transform([y_hat])[0]
    proba_per_class = dict(zip(label_encoder.classes_, proba))
    return label, proba_per_class

# Exemple : première ligne de 2022
if not X_test.empty:
    example_row = df[test_mask].iloc[0]
    print("\n🔮 Exemple de prédiction pour une commune en 2022 :")
    print("  Commune :", example_row["nom_commune"])
    print("  Année   :", example_row["annee"])
    print("  Réel    :", example_row["target_famille"])

    label_pred, proba_pred = predict_for_row(example_row)
    print("  Prédit  :", label_pred)
    print("  Probabilités par famille :")
    for fam, p in proba_pred.items():
        print(f"    - {fam} : {p:.3f}")