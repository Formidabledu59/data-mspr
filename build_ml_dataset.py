import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

# =========================================================
# CONFIG
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DB_USER = "msprdatabloc3"
DB_PASSWORD = "Dev123?"
DB_HOST = "mysql-msprdatabloc3.alwaysdata.net"
DB_NAME = "msprdatabloc3_warehouse"

print("🔧 Connexion MySQL pour dataset ML...")
engine = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}",
    echo=False
)
try:
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    print(f"✅ Connexion OK sur {DB_HOST}/{DB_NAME}")
except Exception as e:
    print("❌ Erreur de connexion :", e)
    raise

# =========================================================
# 1. RÉCUPÉRER LA FAMILLE POLITIQUE GAGNANTE PAR COMMUNE/ANNÉE
# =========================================================

print("📥 Lecture des résultats électoraux (famille gagnante par commune/année)...")

sql_res = """
SELECT
    fr.id_commune,
    dc.nom_commune,
    dt.annee,
    df.code_famille,
    df.libelle_famille,
    fr.voix_famille,
    fr.pct_voix_famille
FROM fact_resultats fr
JOIN dim_temps dt
    ON fr.id_temps = dt.id_temps
JOIN dim_famille_politique df
    ON fr.id_famille = df.id_famille
JOIN dim_commune dc
    ON fr.id_commune = dc.id_commune
WHERE dt.type_evenement = 'presidentielle'
  AND dt.tour = 1;
"""

df_res = pd.read_sql(sql_res, engine)
print(f"  ↪ lignes fact_resultats (toutes familles) : {len(df_res)}")

# On garde la famille avec le plus de % de voix par commune + année
df_res_sorted = df_res.sort_values(["id_commune", "annee", "pct_voix_famille"], ascending=[True, True, False])
winners = df_res_sorted.groupby(["id_commune", "annee"], as_index=False).head(1).copy()

winners = winners.rename(columns={
    "code_famille": "famille_code_gagnante",
    "libelle_famille": "famille_libelle_gagnante",
    "voix_famille": "voix_famille_gagnante",
    "pct_voix_famille": "pct_voix_famille_gagnante"
})

print(f"  ↪ lignes (commune x année) après sélection du gagnant : {len(winners)}")
print("  ↪ exemples :")
print(winners[["nom_commune", "annee", "famille_libelle_gagnante", "pct_voix_famille_gagnante"]].head(5))

# =========================================================
# 2. JOINDRE AVEC FACT_SOCIOECO
# =========================================================

print("📥 Lecture des données socio-éco...")

sql_soc = """
SELECT
    fs.id_commune,
    fs.annee,
    fs.population,
    fs.taux_chomage,
    fs.taux_infraction_total
FROM fact_socioeco fs;
"""

df_soc = pd.read_sql(sql_soc, engine)
print(f"  ↪ lignes socio-éco : {len(df_soc)}")
print("  ↪ années socio-éco disponibles :", sorted(df_soc["annee"].dropna().unique())[:10], "...")

print("🔗 Jointure gagnant + socio-éco sur (id_commune, annee)...")
df_ml = winners.merge(
    df_soc,
    on=["id_commune", "annee"],
    how="left",
    suffixes=("", "_soc")
)

print(f"  ↪ lignes après jointure : {len(df_ml)}")

# =========================================================
# 3. FILTRER LES ANNÉES UTILES POUR LE ML
#    (ex : garder seulement les années où on a infractions/chômage)
# =========================================================

# Ici on garde uniquement les lignes où les 3 features sont présents
# et les années récentes (>= 2016) pour avoir infractions
print("🧹 Nettoyage pour dataset ML (filtre années et valeurs manquantes)...")

before = len(df_ml)

df_ml = df_ml[df_ml["annee"] >= 2016]
df_ml = df_ml.dropna(subset=["population", "taux_chomage", "taux_infraction_total"])

after = len(df_ml)
print(f"  ↪ lignes avant nettoyage : {before}, après : {after}")
print("  ↪ répartition années dans le dataset ML :", df_ml["annee"].value_counts().sort_index())

# =========================================================
# 4. PRÉPARER LES COLONNES FINALES POUR ML
# =========================================================

# On garde uniquement ce qui est utile au ML
df_ml_final = df_ml[[
    "id_commune",
    "nom_commune",
    "annee",
    "population",
    "taux_chomage",
    "taux_infraction_total",
    "famille_code_gagnante",
    "famille_libelle_gagnante",
    "pct_voix_famille_gagnante"
]].copy()

# On peut créer une colonne "target" plus explicite pour Orange / scikit-learn
df_ml_final = df_ml_final.rename(columns={
    "famille_libelle_gagnante": "target_famille",
})

print("🧾 Aperçu des colonnes du dataset ML :")
print(df_ml_final.head(10))

# =========================================================
# 5. EXPORT CSV
# =========================================================

OUTPUT_DIR = BASE_DIR / "warehouse"
OUTPUT_DIR.mkdir(exist_ok=True)

output_path = OUTPUT_DIR / "dataset_ml.csv"
df_ml_final.to_csv(output_path, index=False, encoding="utf-8")

print("✅ Dataset ML exporté vers :", output_path)
print("   Colonnes :", list(df_ml_final.columns))
print("=== 🎯 Dataset ML prêt pour Orange et Python ===")