"""Tableau de bord Parcoursup

Lancement :  streamlit run app.py

"""

import pandas as pd
import numpy as np
import plotly.express as px  # noqa: F401 — servira aux étapes 2 et 4, ne pas supprimer
import streamlit as st

@st.cache_data
def charger_donnees():
    df_bac = pd.read_csv("data/staging/bac_silver.csv", sep=";")
    df_pcs = pd.read_csv("data/staging/parcoursup_silver.csv",sep =";")

    df_bac["source"] = "Bac"
    df_pcs["source"] = "Parcoursup"

    # Fusion des deux tables
    df = pd.concat([df_bac, df_pcs], ignore_index=True)

    # Traitement commun désactivé : colonne absente des données
    # df["etape_rejet"] = df["etape_rejet"].fillna("TEXT")
    return df

df_total = charger_donnees()

choix = st.sidebar.selectbox(
    "Jeu de données à afficher :",
    options=["Les deux", "Bac", "Parcoursup"]
)
if choix == "Les deux":
    df = df_total
else:
    df = df_total[df_total["source"] == choix]

df = df.dropna(axis=1, how="all")

csv = df.to_csv(index=False).encode("utf-8")
telecharger = st.sidebar.download_button(
    label="📥 Télécharger les données filtrées (CSV)",
    data=csv,
    file_name="export_bac_parcoursup.csv",
    mime="text/csv"
)



st.dataframe(df)