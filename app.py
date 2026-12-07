"""Tableau de bord Parcoursup

Lancement :  streamlit run app.py

"""

import pandas as pd
import numpy as np
import plotly.express as px  # noqa: F401 — servira aux étapes 2 et 4, ne pas supprimer
import streamlit as st

@st.cache_data
def charger_donnees():
    df_bac = pd.read_csv("data/staging/bac_silver.csv"),
    df_pcs = pd.read_csv("data/staging/parcoursup_silver.csv")

    df_bac["source"] = "Bac"
    df_pcs["source"] = "Parcoursup"

    # Fusion des deux tables
    df = pd.concat([df_bac, df_pcs], ignore_index=True)

    # Traitement commun appliqué une seule fois aux deux jeux de données
    df["etape_rejet"] = df["etape_rejet"].fillna("TEXT")

df_total = charger_donnees()

choix = st.sidebar.selectbox(
    "Jeu de données à afficher :",
    options=["Les deux", "Bac", "Parcoursup"]
)

csv = df_filtre.to_csv(index=False).encode("utf-8")
telecharger = st.sidebar.download_button(
    label="📥 Télécharger les données filtrées (CSV)",
    data=csv,
    file_name="export_bac_parcoursup.csv",
    mime="text/csv"
)

if choix == "Les deux":
    df = df_total
else:
    df = df_total[df_total["source"] == choix]

st.dataframe(df)