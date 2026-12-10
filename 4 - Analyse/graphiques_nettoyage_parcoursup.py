import pandas as pd
import plotly.express as px
from pathlib import Path

# Chemin vers la racine du projet
racine = Path(__file__).resolve().parent.parent

# Chargement des données brutes
df_brut_2024 = pd.read_csv(
    racine / "1 - Data's/raw/parcoursup-2024-brut.csv",
    sep=";",
    dtype=str,
    keep_default_na=False
)

df_brut_2025 = pd.read_csv(
    racine / "1 - Data's/raw/parcoursup-2025-brut.csv",
    sep=";",
    dtype=str,
    keep_default_na=False
)

# Chargement des données nettoyées
df_clean_2024 = pd.read_csv(
    racine / "1 - Data's/staging/parcoursup_2024_silver.csv",
    sep=";",
    dtype=str,
    keep_default_na=False
)

df_clean_2025 = pd.read_csv(
    racine / "1 - Data's/staging/parcoursup_2025_silver.csv",
    sep=";",
    dtype=str,
    keep_default_na=False
)

# Charte graphique Pigeon irisé
couleurs = ["#89919E", "#206C75"]


# GRAPHIQUE 1 - Nombre de lignes

df_lignes = pd.DataFrame({
    "Année": ["2024", "2024", "2025", "2025"],
    "Etape": [
        "Données brutes", "Données filtrées",
        "Données brutes", "Données filtrées"
    ],
    "Nombre de lignes": [
        len(df_brut_2024),
        len(df_clean_2024),
        len(df_brut_2025),
        len(df_clean_2025)
    ]
})

fig_lignes = px.bar(
    df_lignes,
    x="Année",
    y="Nombre de lignes",
    color="Etape",
    barmode="group",
    text="Nombre de lignes",
    title="Parcoursup - Volume avant et après filtrage régional",
    template="plotly_white",
    color_discrete_sequence=couleurs
)

fig_lignes.update_layout(
    height=400,
    font=dict(family="Arial", size=13, color="#252A34")
)

fig_lignes.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig_lignes.show()


# GRAPHIQUE 2 - Nombre de colonnes

df_colonnes = pd.DataFrame({
    "Année": ["2024", "2024", "2025", "2025"],
    "Etape": [
        "Données brutes", "Données nettoyées",
        "Données brutes", "Données nettoyées"
    ],
    "Nombre de colonnes": [
        df_brut_2024.shape[1],
        df_clean_2024.shape[1],
        df_brut_2025.shape[1],
        df_clean_2025.shape[1]
    ]
})

fig_colonnes = px.bar(
    df_colonnes,
    x="Année",
    y="Nombre de colonnes",
    color="Etape",
    barmode="group",
    text="Nombre de colonnes",
    title="Parcoursup - Sélection des colonnes utiles",
    template="plotly_white",
    color_discrete_sequence=couleurs
)

fig_colonnes.update_layout(
    height=400,
    font=dict(family="Arial", size=13, color="#252A34")
)

fig_colonnes.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig_colonnes.show()


# GRAPHIQUE 3 - Valeurs manquantes

# Fonction de comptage des valeurs manquantes
# Prend en compte les NaN et les chaînes de caractères vides
def taux_manquantes(df):
    vides = df.isna() | df.apply(
        lambda col: col.str.strip() == ""
    )
    return vides.sum().sum() / df.size * 100


df_manquantes = pd.DataFrame({
    "Année": ["2024", "2024", "2025", "2025"],
    "Etape": [
        "Données brutes", "Données nettoyées",
        "Données brutes", "Données nettoyées"
    ],
    "Taux de valeurs manquantes": [
        taux_manquantes(df_brut_2024),
        taux_manquantes(df_clean_2024),
        taux_manquantes(df_brut_2025),
        taux_manquantes(df_clean_2025)
    ]
})

fig_manquantes = px.bar(
    df_manquantes,
    x="Année",
    y="Taux de valeurs manquantes",
    color="Etape",
    barmode="group",
    text="Taux de valeurs manquantes",
    title="Parcoursup - Valeurs manquantes avant et après traitement",
    template="plotly_white",
    color_discrete_sequence=couleurs
)

fig_manquantes.update_layout(
    height=400,
    font=dict(family="Arial", size=13, color="#252A34"),
    yaxis=dict(ticksuffix="%")
)

fig_manquantes.update_traces(
    texttemplate="%{y:.2f} %",
    textposition="outside",
    cliponaxis=False
)

fig_manquantes.show()