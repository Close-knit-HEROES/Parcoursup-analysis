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
    df_bac["academie"] = df_bac["libelle_academie"]
    df_pcs["academie"] = df_pcs["acad_mies"]

    return df_bac, df_pcs

df_bac, df_pcs = charger_donnees()

choix = st.sidebar.selectbox(
    "Jeu de données à afficher :",
    options=["Bac", "Parcoursup"]
)
if choix == "Bac":
    df = df_bac
else:
    df = df_pcs

annee = st.sidebar.selectbox(
    "Année à afficher :",
    options=["Toutes les années", 2024, 2025]
)
if annee != "Toutes les années":
    df = df[df["session"] == annee]
academie = st.sidebar.selectbox(
    "Académie à afficher :",
    options=["Toutes les académies","Amiens","Lille"]

)
if academie != "Toutes les académies":
    df = df[df["academie"] == academie]
df = df.dropna(axis=1, how="all")

csv = df.to_csv(index=False).encode("utf-8")
telecharger = st.sidebar.download_button(
    label="📥 Télécharger les données filtrées (CSV)",
    data=csv,
    file_name="export_bac_parcoursup.csv",
    mime="text/csv"
)


st.metric("Nombre de lignes sélectionnées", len(df))
st.dataframe(df)