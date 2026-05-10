import pandas as pd
from sqlalchemy import create_engine, text

DB_USER = "msprdatabloc3"
DB_PASSWORD = "Dev123?"
DB_HOST = "mysql-msprdatabloc3.alwaysdata.net"
DB_NAME = "msprdatabloc3_warehouse"

engine = create_engine(
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}",
    echo=False
)

def clear_star():
    print("🧨 Vidage du schéma étoile...")
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in [
            "fact_resultats_electoraux",
            "dim_famille_politique",
            "dim_temps",
            "dim_commune"
        ]:
            conn.execute(text(f"TRUNCATE TABLE {table}"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    print("✅ Schéma étoile vidé")

def load_dim_commune():
    print("📥 Chargement dim_commune...")
    df = pd.read_sql("""
        SELECT code_commune, nom_commune
        FROM commune
        ORDER BY code_commune
    """, engine)

    df.to_sql("dim_commune", engine, if_exists="append", index=False)
    print(f"✅ dim_commune : {len(df)} lignes")

def load_dim_temps():
    print("📥 Chargement dim_temps...")
    df = pd.read_sql("""
        SELECT DISTINCT annee
        FROM elections_commune_famille
        ORDER BY annee
    """, engine)

    df["label_annee"] = df["annee"].astype(str)
    df.to_sql("dim_temps", engine, if_exists="append", index=False)
    print(f"✅ dim_temps : {len(df)} lignes")

def load_dim_famille():
    print("📥 Chargement dim_famille_politique...")
    df = pd.read_sql("""
        SELECT code_famille, libelle_famille
        FROM famille_politique
        ORDER BY code_famille
    """, engine)

    df.to_sql("dim_famille_politique", engine, if_exists="append", index=False)
    print(f"✅ dim_famille_politique : {len(df)} lignes")

def build_chomage_complete():
    print("🛠️ Construction chômage en escalier...")
    chomage = pd.read_sql("""
        SELECT code_commune, annee, taux_chomage
        FROM chomage_commune
        ORDER BY code_commune, annee
    """, engine)

    annees = pd.read_sql("""
        SELECT DISTINCT annee
        FROM elections_commune_famille
        ORDER BY annee
    """, engine)["annee"].tolist()

    communes = pd.read_sql("""
        SELECT DISTINCT code_commune
        FROM commune
        ORDER BY code_commune
    """, engine)["code_commune"].tolist()

    grille = pd.MultiIndex.from_product(
        [communes, annees],
        names=["code_commune", "annee"]
    ).to_frame(index=False)

    full = grille.merge(chomage, on=["code_commune", "annee"], how="left")
    full = full.sort_values(["code_commune", "annee"])
    full["taux_chomage"] = full.groupby("code_commune")["taux_chomage"].ffill().bfill()

    return full

def load_fact():
    print("📥 Chargement fact_resultats_electoraux...")

    elections = pd.read_sql("""
        SELECT code_commune, annee, tour, type_evenement,
               code_famille, inscrits, exprimes, voix_famille
        FROM elections_commune_famille
    """, engine)

    population = pd.read_sql("""
        SELECT code_commune, annee, population
        FROM population_commune
    """, engine)

    infractions = pd.read_sql("""
        SELECT code_commune, annee, taux_infraction_pour_mille
        FROM infractions_commune
    """, engine)

    chomage_full = build_chomage_complete()

    dim_commune = pd.read_sql("""
        SELECT id_commune, code_commune
        FROM dim_commune
    """, engine)

    dim_temps = pd.read_sql("""
        SELECT id_temps, annee
        FROM dim_temps
    """, engine)

    dim_famille = pd.read_sql("""
        SELECT id_famille, code_famille
        FROM dim_famille_politique
    """, engine)

    fact = elections.merge(population, on=["code_commune", "annee"], how="inner")
    fact = fact.merge(chomage_full, on=["code_commune", "annee"], how="inner")
    fact = fact.merge(infractions, on=["code_commune", "annee"], how="inner")

    fact = fact.merge(dim_commune, on="code_commune", how="inner")
    fact = fact.merge(dim_temps, on="annee", how="inner")
    fact = fact.merge(dim_famille, on="code_famille", how="inner")

    fact = fact[[
        "id_commune",
        "id_temps",
        "id_famille",
        "tour",
        "type_evenement",
        "inscrits",
        "exprimes",
        "voix_famille",
        "population",
        "taux_chomage",
        "taux_infraction_pour_mille"
    ]].dropna()

    fact["tour"] = fact["tour"].astype(int)
    fact["inscrits"] = fact["inscrits"].astype(int)
    fact["exprimes"] = fact["exprimes"].astype(int)
    fact["voix_famille"] = fact["voix_famille"].astype(int)
    fact["population"] = fact["population"].astype(int)

    fact.to_sql("fact_resultats_electoraux", engine, if_exists="append", index=False)
    print(f"✅ fact_resultats_electoraux : {len(fact)} lignes")

def main():
    print("=== 🚀 ETL N°2 : relationnel -> schéma étoile ===")
    clear_star()
    load_dim_commune()
    load_dim_temps()
    load_dim_famille()
    load_fact()
    print("=== ✅ ETL étoile terminé ===")

if __name__ == "__main__":
    main()