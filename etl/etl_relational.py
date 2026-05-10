import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

# =========================================================
# CONFIG
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
COMMUNE_FILE = DATA_DIR / "commune" / "communes_nord_reference.csv"
POP_FILE = DATA_DIR / "population" / "population_communes_nord_2006_2023.csv"
CHOMAGE_FILE = DATA_DIR / "chomage" / "taux_chomage_nord_communes_annees.csv"
INFRACTION_FILE = DATA_DIR / "infraction" / "infractions_communes_nord_2016_2024.csv"
ELECT_2017_FILE = DATA_DIR / "PR17_BVot_T1_FE" / "elections_presidentielles_2017_tour1_nord.csv"
ELECT_2022_FILE = DATA_DIR / "PR22_BVot_T1_FE" / "elections_presidentielles_2022_tour1_nord.csv"

DB_USER = "msprdatabloc3"
DB_PASSWORD = "Dev123?"
DB_HOST = "mysql-msprdatabloc3.alwaysdata.net"
DB_NAME = "msprdatabloc3_warehouse"

print("🔧 Connexion MySQL (schéma relationnel)...")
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
# UTILS
# =========================================================

def normalize_code_commune(series: pd.Series) -> pd.Series:
    """Code INSEE sur 5 chiffres."""
    return series.astype(str).str.strip().str.zfill(5)

def normalize_code_commune_3digits(series: pd.Series) -> pd.Series:
    """Codes communes élections (3 chiffres) -> 59xxx."""
    return "59" + series.astype(str).str.strip().str.zfill(3)

def to_float_fr(series: pd.Series) -> pd.Series:
    """Conversion float avec virgule en point."""
    return pd.to_numeric(series.astype(str).str.replace(",", ".", regex=False), errors="coerce")

# mapping candidat -> famille politique
CANDIDAT_FAMILLE = {
    # Extrême gauche
    "ARTHAUD": "EG",
    "POUTOU": "EG",

    # Gauche
    "MELENCHON": "G",
    "MÉLENCHON": "G",
    "HAMON": "G",
    "ROUSSEL": "G",
    "HIDALGO": "G",
    "JADOT": "G",

    # Centre
    "MACRON": "C",
    "LASSALLE": "C",
    "CHEMINADE": "C",

    # Droite
    "FILLON": "D",
    "DUPONT-AIGNAN": "D",
    "ASSELINEAU": "D",
    "PÉCRESSE": "D",
    "PECRESSE": "D",

    # Extrême droite
    "LE PEN": "ED",
    "ZEMMOUR": "ED",
}

# =========================================================
# LOADERS
# =========================================================

def clear_tables():
    print("🧨 Vidage des tables relationnelles...")
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in [
            "elections_commune_famille",
            "infractions_commune",
            "chomage_commune",
            "population_commune",
            "commune"
        ]:
            conn.execute(text(f"TRUNCATE TABLE {table}"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    print("✅ Tables vidées")

def load_communes():
    print("📥 Chargement des communes...")
    df = pd.read_csv(COMMUNE_FILE, sep=";", dtype=str)

    # garder uniquement les 'Commune'
    if "type" in df.columns:
        df = df[df["type"] == "Commune"].copy()

    # normaliser le code
    if "code" in df.columns:
        df["code"] = normalize_code_commune(df["code"])

    df = df.dropna(subset=["code"])
    df = df.drop_duplicates(subset=["code"])

    communes_df = pd.DataFrame({
        "code_commune": df["code"],
        "nom_commune": df["intitule"]
    })

    with engine.begin() as conn:
        communes_df.to_sql("commune", conn, if_exists="append", index=False)

    print(f"✅ Communes insérées : {len(communes_df)}")

def load_population():
    print("📥 Chargement population_commune...")
    df = pd.read_csv(POP_FILE, sep=";", dtype=str)

    # filtrer population municipale par commune
    if "GEO_OBJECT" in df.columns and "POPREF_MEASURE" in df.columns:
        df = df[(df["GEO_OBJECT"] == "COM") & (df["POPREF_MEASURE"] == "PMUN")].copy()

    if "GEO" in df.columns:
        df["GEO"] = normalize_code_commune(df["GEO"])

    if "TIME_PERIOD" in df.columns:
        df["TIME_PERIOD"] = pd.to_numeric(df["TIME_PERIOD"], errors="coerce")

    if "OBS_VALUE" in df.columns:
        df["OBS_VALUE"] = pd.to_numeric(df["OBS_VALUE"], errors="coerce")

    df = df.dropna(subset=["GEO", "TIME_PERIOD", "OBS_VALUE"])

    pop_df = pd.DataFrame({
        "code_commune": df["GEO"],
        "annee": df["TIME_PERIOD"].astype(int),
        "population": df["OBS_VALUE"].astype(int)
    })

    with engine.begin() as conn:
        pop_df.to_sql("population_commune", conn, if_exists="append", index=False)
    print(f"✅ population_commune : {len(pop_df)} lignes")

def load_chomage():
    print("📥 Chargement chomage_commune...")
    df = pd.read_csv(CHOMAGE_FILE, dtype=str)

    if "code_commune" in df.columns:
        df["code_commune"] = normalize_code_commune(df["code_commune"])

    if "annee" in df.columns:
        df["annee"] = pd.to_numeric(df["annee"], errors="coerce")

    if "taux_chomage" in df.columns:
        df["taux_chomage"] = pd.to_numeric(df["taux_chomage"], errors="coerce")

    df = df.dropna(subset=["code_commune", "annee", "taux_chomage"])
    df = df.drop_duplicates(subset=["code_commune", "annee"])

    chom_df = pd.DataFrame({
        "code_commune": df["code_commune"],
        "annee": df["annee"].astype(int),
        "taux_chomage": df["taux_chomage"]
    })

    with engine.begin() as conn:
        chom_df.to_sql("chomage_commune", conn, if_exists="append", index=False)
    print(f"✅ chomage_commune : {len(chom_df)} lignes")

def load_infractions():
    print("📥 Chargement infractions_commune...")
    df = pd.read_csv(INFRACTION_FILE, sep=";", dtype=str)

    if "CODGEO_2025" in df.columns:
        df["CODGEO_2025"] = normalize_code_commune(df["CODGEO_2025"])

    if "annee" in df.columns:
        df["annee"] = pd.to_numeric(df["annee"], errors="coerce")

    if "taux_pour_mille" in df.columns:
        df["taux_pour_mille"] = to_float_fr(df["taux_pour_mille"])

    if "est_diffuse" in df.columns:
        df = df[df["est_diffuse"] == "diff"].copy()

    df = df.dropna(subset=["CODGEO_2025", "annee", "taux_pour_mille"])

    # Agrégation par commune + année (taux global)
    grouped = df.groupby(["CODGEO_2025", "annee"], as_index=False).agg(
        taux_infraction_pour_mille=("taux_pour_mille", "sum")
    )

    infra_df = pd.DataFrame({
        "code_commune": grouped["CODGEO_2025"],
        "annee": grouped["annee"].astype(int),
        "taux_infraction_pour_mille": grouped["taux_infraction_pour_mille"]
    })

    with engine.begin() as conn:
        infra_df.to_sql("infractions_commune", conn, if_exists="append", index=False)
    print(f"✅ infractions_commune : {len(infra_df)} lignes (après agrégation par commune/année)")

def aggregate_elections_file(path: Path, annee: int) -> pd.DataFrame:
    print(f"📥 Lecture élections brutes {annee} : {path.name}")

    df = pd.read_csv(path, sep=";", dtype=str)

    # =====================================================
    # FILTRE DÉPARTEMENT NORD
    # =====================================================

    if "Code du département" in df.columns:
        df = df[df["Code du département"] == "59"].copy()

    # =====================================================
    # NORMALISATION CODE COMMUNE
    # =====================================================

    if "Code de la commune" in df.columns:
        df["Code de la commune"] = normalize_code_commune_3digits(
            df["Code de la commune"]
        )

    # =====================================================
    # CONVERSION NUMÉRIQUE
    # =====================================================

    numeric_cols = ["Inscrits", "Exprimés"]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # =====================================================
    # AGRÉGATION COMMUNALE
    # (une seule fois par bureau)
    # =====================================================

    commune_totaux = (
        df.groupby("Code de la commune", as_index=False)
        .agg(
            inscrits=("Inscrits", "sum"),
            exprimes=("Exprimés", "sum")
        )
        .rename(columns={
            "Code de la commune": "code_commune"
        })
    )

    # =====================================================
    # TRANSFORMATION LONG FORMAT CANDIDATS
    # =====================================================

    lignes = []

    for i in range(1, 30):

        nom_col = f"Nom {i}"
        voix_col = f"Voix {i}"

        if nom_col not in df.columns or voix_col not in df.columns:
            continue

        sub = df[[
            "Code de la commune",
            nom_col,
            voix_col
        ]].copy()

        sub = sub.rename(columns={
            "Code de la commune": "code_commune",
            nom_col: "nom_candidat",
            voix_col: "voix"
        })

        sub["voix"] = pd.to_numeric(sub["voix"], errors="coerce")

        lignes.append(sub)

    if not lignes:
        raise RuntimeError(
            "Impossible de trouver les colonnes Nom i / Voix i."
        )

    long_df = pd.concat(lignes, ignore_index=True)

    long_df = long_df.dropna(
        subset=["code_commune", "nom_candidat", "voix"]
    )

    # =====================================================
    # NORMALISATION NOM CANDIDAT
    # =====================================================

    long_df["nom_candidat_clean"] = (
        long_df["nom_candidat"]
        .str.upper()
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("ascii")
    )

    # =====================================================
    # MAPPING FAMILLE POLITIQUE
    # =====================================================

    def map_famille(nom):
        for key, fam in CANDIDAT_FAMILLE.items():
            if key.upper() in nom:
                return fam
        return None

    long_df["code_famille"] = long_df["nom_candidat_clean"].apply(
        map_famille
    )

    long_df = long_df.dropna(subset=["code_famille"])

    # =====================================================
    # AGRÉGATION VOIX PAR FAMILLE
    # =====================================================

    voix_grouped = (
        long_df.groupby(
            ["code_commune", "code_famille"],
            as_index=False
        )
        .agg(
            voix_famille=("voix", "sum")
        )
    )

    # =====================================================
    # MERGE AVEC LES TOTAUX COMMUNAUX
    # =====================================================

    final_df = voix_grouped.merge(
        commune_totaux,
        on="code_commune",
        how="left"
    )

    # =====================================================
    # MÉTADONNÉES
    # =====================================================

    final_df["annee"] = annee
    final_df["tour"] = 1
    final_df["type_evenement"] = "presidentielle"

    # =====================================================
    # ORDRE FINAL
    # =====================================================

    final_df = final_df[[
        "code_commune",
        "annee",
        "tour",
        "type_evenement",
        "code_famille",
        "inscrits",
        "exprimes",
        "voix_famille"
    ]]

    return final_df

def load_elections():
    print("📥 Chargement elections_commune_famille (2017 + 2022)...")
    df2017 = aggregate_elections_file(ELECT_2017_FILE, 2017)
    df2022 = aggregate_elections_file(ELECT_2022_FILE, 2022)

    all_df = pd.concat([df2017, df2022], ignore_index=True)

    # filtrer sur les communes présentes dans la table commune
    with engine.connect() as conn:
        communes = pd.read_sql("SELECT code_commune FROM commune", conn)
    valid_codes = set(communes["code_commune"])

    before = len(all_df)
    all_df = all_df[all_df["code_commune"].isin(valid_codes)].copy()
    after = len(all_df)
    print(f"✅ Filtrage communes : {after}/{before} lignes gardées (match avec table commune)")

    with engine.begin() as conn:
        all_df.to_sql("elections_commune_famille", conn, if_exists="append", index=False)
    print(f"✅ elections_commune_famille : {len(all_df)} lignes")

# =========================================================
# MAIN
# =========================================================

def main():
    print("=== 🚀 ETL N°1 : données brutes -> schéma relationnel ===")
    clear_tables()
    load_communes()
    load_population()
    load_chomage()
    load_infractions()
    load_elections()
    print("=== ✅ ETL relationnel terminé ===")

if __name__ == "__main__":
    main()