import pandas as pd

# Charger le CSV en gardant les codes commune en texte
df = pd.read_csv(
    "taux-chomage-com.csv",
    encoding="utf-8",
    dtype={"code_com": str}
)

# Nettoyer les espaces éventuels
df["code_com"] = df["code_com"].str.strip()

# Garder uniquement les communes du Nord (59)
df_nord = df[df["code_com"].str.startswith("59")]

# Colonnes utiles
resultat = df_nord[[
    "annee",
    "code_com",
    "nom_territoire",
    "valeur"
]].copy()

# Renommer les colonnes
resultat.columns = [
    "annee",
    "code_commune",
    "commune",
    "taux_chomage"
]

# Trier
resultat = resultat.sort_values(
    by=["annee", "commune"]
)

# Export CSV
resultat.to_csv(
    "taux_chomage_nord_communes_annees.csv",
    index=False,
    encoding="utf-8-sig"
)

print("CSV généré avec succès")
print(f"Nombre de lignes : {len(resultat)}")