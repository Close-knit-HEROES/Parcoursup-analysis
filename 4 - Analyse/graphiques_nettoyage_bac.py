import pandas as pd
import plotly.express as px
from pathlib import Path
# Chemin vers la racine du projet
racine = Path(__file__).resolve().parent.parent

# Chargement des données brutes
df_brut = pd.read_csv(
    racine / "1 - Data's/raw/fr-en-baccalaureat-par-academie.csv",
    sep=";",
    keep_default_na=False
)

# Chargement des données nettoyées
df_clean = pd.read_csv(
    racine / "1 - Data's/staging/bac_silver.csv",
    sep=";",
    keep_default_na=False
)
df_lignes = pd.DataFrame({
    "Etape": ["Données brutes", "Données filtrées"],
    "Nombre de lignes": [len(df_brut), len(df_clean)]
    
})
fig_lignes = px.bar(
    df_lignes,
    x="Nombre de lignes",
    y="Etape",
    orientation="h",
    title="Bac - Volume de données avant et après filtrage",
    text="Nombre de lignes",
    template="plotly_white",
    color="Etape",
    color_discrete_sequence=["#89919E","#206c75"]
)
fig_lignes.update_layout(
    showlegend=False,
    height=350,
    font=dict(
    family="Arial",
    size=13,
    color="#252A34"
)
)

fig_lignes.update_traces(
    textposition="outside",
    cliponaxis=False  
)
fig_lignes.show()

# Comparaison du nombre de colonnes avant et après nettoyage
df_colonnes = pd.DataFrame({
    "Etape": ["Données brutes", "Données nettoyées"],
    "Nombre de colonnes": [df_brut.shape[1], df_clean.shape[1]]
})

# Création du graphique
fig_colonnes = px.bar(
    df_colonnes,
    x="Etape",
    y="Nombre de colonnes",
    orientation="v",
    title="Bac - Nombre de colonnes avant et après nettoyage",
    text="Nombre de colonnes",
    template="plotly_white",
    color="Etape",
    color_discrete_sequence=["#89919E", "#206C75"]
)

# Personnalisation du graphique
fig_colonnes.update_layout(
    showlegend=False,
    height=350,
    font=dict(
        family="Arial",
        size=13,
        color="#252A34"
    )
)

fig_colonnes.update_traces(
    textposition="outside",
    cliponaxis=False
)

# Affichage du graphique
fig_colonnes.show()
# Filtrage des données brutes sur le périmètre étudié
df_perimetre = df_brut[
    (df_brut["Session"].isin([2024, 2025])) &
    (df_brut["Libellé académie"].isin(["LILLE", "AMIENS"]))
]

# Comparaison du nombre de libellés distincts
df_series = pd.DataFrame({
    "Etape": ["Avant harmonisation", "Après harmonisation"],
    "Nombre de séries": [
        df_perimetre["Série"].nunique(),
        df_clean["serie"].nunique()
    ]
})

fig_series = px.bar(
    df_series,
    x="Etape",
    y="Nombre de séries",
    title="Bac - Harmonisation des séries",
    text="Nombre de séries",
    template="plotly_white",
    color="Etape",
    color_discrete_sequence=["#89919E", "#206C75"]
)

fig_series.update_layout(
    showlegend=False,
    height=350,
    font=dict(family="Arial", size=13, color="#252A34")
)

fig_series.update_traces(
    textposition="outside",
    cliponaxis=False
)

fig_series.show()
# Vérification de la cohérence des effectifs
df_controles = pd.DataFrame({
    "Controle": [
        "Présents <= Inscrits",
        "Admis <= Présents",
        "Admis + Refusés = Présents"
    ],
    "Taux de conformité": [
        (df_clean["nb_presents"] <=
         df_clean["nb_inscrits"]).mean() * 100,

        (df_clean["nb_admis_totaux"] <=
         df_clean["nb_presents"]).mean() * 100,

        ((df_clean["nb_admis_totaux"] +
          df_clean["nb_refuses_totaux"]) ==
         df_clean["nb_presents"]).mean() * 100
    ]
})

fig_controles = px.bar(
    df_controles,
    x="Taux de conformité",
    y="Controle",
    orientation="h",
    title="Bac - Contrôles de cohérence des effectifs",
    text="Taux de conformité",
    template="plotly_white",
    color_discrete_sequence=["#398F83"]
)

fig_controles.update_layout(
    showlegend=False,
    height=350,
    font=dict(family="Arial", size=13, color="#252A34"),
    xaxis=dict(range=[0, 115], ticksuffix="%")
)

fig_controles.update_traces(
    texttemplate="%{x:.0f} %",
    textposition="outside",
    cliponaxis=False
)

fig_controles.show()