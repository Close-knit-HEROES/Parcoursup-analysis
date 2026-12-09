# ==============================================================================
# PAGE 2 - BACCALAURÉAT
# ==============================================================================

# Importation des bibliothèques
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
# Importation des couleurs communes
from utils import COULEURS_ACADEMIES

# ==============================================================================
# RÉCUPÉRATION DES DONNÉES ET DES FILTRES
# ==============================================================================

df_bac = st.session_state["df_bac_filtre"].copy()

annee = st.session_state["annee"]
academie = st.session_state["academie"]

# ==============================================================================
# CHARTE GRAPHIQUE - PIGEON IRISÉ
# ==============================================================================

COULEURS_ANNEES = {
    "2024": "#454B56",
    "2025": "#C34E83"
}
COULEURS_VOIES = {
    "Générale": "#206C75",
    "Technologique": "#9474B4",
    "Professionnelle": "#398F83"
}

# ==============================================================================
# PRÉSENTATION DE LA PAGE
# ==============================================================================

st.title("Baccalauréat")

st.markdown(
    "Analyse des résultats du baccalauréat dans les académies "
    "de Lille et d'Amiens pour les sessions 2024 et 2025."
)

st.divider()
# ==============================================================================
# FILTRE SPÉCIFIQUE - VOIE DU BACCALAURÉAT
# ==============================================================================

voies=df_bac["voie"].unique()
options_voies = ["Toutes les voies"] + list(voies)
voie_selectionnee = st.selectbox("voie du baccalauréat",options_voies)
if voie_selectionnee!= "Toutes les voies" :
    df_bac = df_bac[df_bac["voie"] == voie_selectionnee]
    

# ==============================================================================
# CALCUL DES INDICATEURS (KPI)
# ==============================================================================
nb_inscrits = df_bac["nb_inscrits"].sum()
nb_presents = df_bac["nb_presents"].sum()
nb_admis = df_bac["nb_admis_totaux"].sum()
if nb_presents>0:
    taux_reussite = round(nb_admis / nb_presents * 100, 2)
else :
    taux_reussite=None
# ==============================================================================
# AFFICHAGE DES INDICATEURS (KPI)
# ==============================================================================

st.subheader("Les chiffres clés")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Candidats inscrits", f"{nb_inscrits:,}".replace(",", " "))
col2.metric("Candidats présents",f"{nb_presents:,}".replace(",", " "))
col3.metric("Diplômés",f"{nb_admis:,}".replace(",", " "))
if taux_reussite is not None:
    col4.metric("Taux de réussite", f"{taux_reussite:.2f} %".replace(".", ","))
else:
    col4.metric("Taux de réussite", "N/A")

# ==============================================================================
# GRAPHIQUE 1 - ÉVOLUTION DES EFFECTIFS
# ==============================================================================

st.divider()
st.subheader("Évolution des effectifs du baccalauréat")

df_evolution = df_bac.groupby("session")[
    ["nb_inscrits", "nb_presents", "nb_admis_totaux", "nb_refuses_totaux"]
].sum().reset_index()

df_evolution = df_evolution.rename(columns={
    "nb_inscrits":"Inscrits",
    "nb_presents":"Présents",
    "nb_admis_totaux":"Diplômés",
    "nb_refuses_totaux":"Refusés"
    })
df_evolution=df_evolution.melt(
    id_vars="session",
    var_name="indicateur",
    value_name="effectif"
)
# Conversion des années en texte
df_evolution["session"] = df_evolution["session"].astype(str)

# Création du graphique en barres groupées
fig_evolution = px.bar(
    df_evolution,
    x="indicateur",
    y="effectif",
    color="session",
    barmode="group",
    color_discrete_map=COULEURS_ANNEES,
    labels={
        "indicateur": "Indicateurs",
        "effectif": "Nombre de candidats",
        "session": "Année"
    }
)

# Affichage du graphique dans Streamlit
fig_evolution.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)
st.plotly_chart(fig_evolution)
# ==============================================================================
# GRAPHIQUE 2 - TAUX DE RÉUSSITE PAR ACADÉMIE
# ==============================================================================

st.divider()
st.subheader("Taux de réussite par académie")
df_reussite_academie = df_bac.groupby(["session", "academie"])[
    ["nb_presents", "nb_admis_totaux"]
].sum().reset_index()

df_reussite_academie["taux_reussite"] = (
    df_reussite_academie["nb_admis_totaux"]
    / df_reussite_academie["nb_presents"].replace(0, np.nan)
    * 100
).round(2)

st.write(df_reussite_academie)
