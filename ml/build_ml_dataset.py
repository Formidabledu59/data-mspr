import pandas as pd
from sqlalchemy import create_engine
from pathlib import Path


# =========================================================
# CONFIG BDD
# =========================================================

DB_USER = "msprdatabloc3"
DB_PASSWORD = "Dev123?"
DB_HOST = "mysql-msprdatabloc3.alwaysdata.net"
DB_NAME = "msprdatabloc3_warehouse"

engine = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}",
    echo=False
)

# =========================================================
# PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# =========================================================
# BUILD DATASET ML - VERSION NOMBRES BRUTS
# =========================================================

def build_ml_dataset(output_path: Path = DATA_DIR / "ml_dataset_elections_nb_voix.csv"):
    print("Extraction des données depuis le schéma étoile...")

    query = """
        SELECT
            f.id_commune,
            c.code_commune,
            t.annee,
            f.tour,
            fp.code_famille,
            f.inscrits,
            f.exprimes,
            f.voix_famille,
            f.population,
            f.taux_chomage,
            f.taux_infraction_pour_mille
        FROM fact_resultats_electoraux f
        JOIN dim_commune c
            ON c.id_commune = f.id_commune
        JOIN dim_temps t
            ON t.id_temps = f.id_temps
        JOIN dim_famille_politique fp
            ON fp.id_famille = f.id_famille
        WHERE f.type_evenement = 'presidentielle'
    """

    df = pd.read_sql(query, engine)

    # =====================================================
    # INDEX DE BASE : 1 LIGNE = COMMUNE x ANNEE x TOUR
    # =====================================================

    base_index_cols = [
        "id_commune",
        "code_commune",
        "annee",
        "tour",
        "inscrits",
        "exprimes",
        "population",
        "taux_chomage",
        "taux_infraction_pour_mille",
    ]

    # =====================================================
    # PIVOTAGE DES VOIX PAR FAMILLE POLITIQUE
    # =====================================================

    pivot = df.pivot_table(
        index=base_index_cols,
        columns="code_famille",
        values="voix_famille",
        aggfunc="sum"
    ).reset_index()

    pivot.columns.name = None

    # Renommage des colonnes familles
    pivot = pivot.rename(
        columns={
            "EG": "voix_EG",
            "G": "voix_G",
            "C": "voix_C",
            "D": "voix_D",
            "ED": "voix_ED",
        }
    )

    # Ajouter les colonnes manquantes si une famille n'existe pas
    target_cols = ["voix_EG", "voix_G", "voix_C", "voix_D", "voix_ED"]
    for col in target_cols:
        if col not in pivot.columns:
            pivot[col] = 0

    pivot[target_cols] = pivot[target_cols].fillna(0).astype(int)

    # =====================================================
    # COLONNE GAGNANT FAMILLE POLITIQUE
    # =====================================================

    pivot["gagnant_famille"] = (
        pivot[target_cols]
        .idxmax(axis=1)
        .str.replace("voix_", "", regex=False)
    )

    # Ordre final des colonnes
    ordered_cols = base_index_cols + target_cols + ["gagnant_famille"]
    pivot = pivot[ordered_cols]

    # Export CSV
    pivot.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Dataset ML exporté dans {output_path} ({len(pivot)} lignes)")

    return pivot


if __name__ == "__main__":
    build_ml_dataset()