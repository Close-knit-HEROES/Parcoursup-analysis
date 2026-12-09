# ============================================================
# PAGE 3 - OFFRE ET DEMANDE
# ============================================================

# Importation des bibliothèques
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Importation des couleurs communes
from utils import COULEURS_ACADEMIES, COULEURS_ANNEES

# ============================================================
# RÉCUPÉRATION DES DONNÉES ET DES FILTRES
# ============================================================

df_pcs = st.session_state["df_pcs_filtre"].copy()

annee = st.session_state["annee"]
academie = st.session_state["academie"]

# ============================================================
# PRÉSENTATION DE LA PAGE
# ============================================================

st.title("Offre et demande")

st.markdown(
    "Analyse des capacités d'accueil, de la demande et de la "
    "tension des formations Parcoursup dans les académies "
    "de Lille et d'Amiens pour les sessions 2024 et 2025."
)

st.divider()

# ============================================================
# FILTRE SPÉCIFIQUE - FORMATION
# ============================================================

formations = sorted(df_pcs["lib_for_voe_ins"].dropna().unique())

options_formations = ["Toutes les formations"] + list(formations)

formation_selectionnee = st.selectbox(
    "Formation",
    options_formations
)

if formation_selectionnee != "Toutes les formations":
    df_pcs = df_pcs[
        df_pcs["lib_for_voe_ins"] == formation_selectionnee
    ]

# Vérification du périmètre sélectionné
if df_pcs.empty:
    st.warning("Aucune donnée pour les filtres sélectionnés.")
    st.stop()

# ============================================================
# CALCUL DES INDICATEURS CLÉS
# ============================================================

nb_formations = len(df_pcs)
nb_places = df_pcs["capa_fin"].sum()
nb_voeux = df_pcs["voe_tot"].sum()

# Exclusion des capacités nulles ou égales à zéro
# pour le calcul de la tension
df_tension = df_pcs[df_pcs["capa_fin"] > 0].copy()

if df_tension["capa_fin"].sum() > 0:
    taux_tension = (
        df_tension["voe_tot"].sum()
        / df_tension["capa_fin"].sum()
    )
else:
    taux_tension = None

# ============================================================
# AFFICHAGE DES INDICATEURS CLÉS
# ============================================================

st.subheader("Les chiffres clés")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Offres de formation",
    f"{nb_formations:,}".replace(",", " ")
)

col2.metric(
    "Places disponibles",
    f"{nb_places:,}".replace(",", " ")
)

col3.metric(
    "Vœux formulés",
    f"{nb_voeux:,}".replace(",", " ")
)

if taux_tension is not None:
    col4.metric(
        "Vœux par place",
        f"{taux_tension:.2f}".replace(".", ",")
    )
else:
    col4.metric("Vœux par place", "N/A")

st.caption(
    "Le nombre de vœux ne correspond pas au nombre "
    "de candidats uniques. L'indicateur de tension "
    "exclut les formations sans capacité positive."
)
# ============================================================
# GRAPHIQUE 1 - ÉVOLUTION DES CAPACITÉS D'ACCUEIL
# ============================================================

st.divider()
st.subheader("Évolution des capacités d'accueil")

df_evolution_pcs = df_pcs.groupby("session")[
    ["capa_fin", "voe_tot"]
].sum().reset_index()

df_evolution_pcs["session"] = (
    df_evolution_pcs["session"].astype(str)
)

fig_capacite = px.bar(
    df_evolution_pcs,
    x="session",
    y="capa_fin",
    color="session",
    color_discrete_map=COULEURS_ANNEES,
    text="capa_fin",
    labels={
        "session": "Année",
        "capa_fin": "Nombre de places"
    }
)

fig_capacite.update_layout(
    bargap=0.45,
    barcornerradius=6,
    showlegend=False
)

fig_capacite.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_capacite)

# Interprétation dynamique
meilleure_capacite = df_evolution_pcs.loc[
    df_evolution_pcs["capa_fin"].idxmax()
]

st.markdown(
    f"La capacité d'accueil la plus élevée sur le périmètre "
    f"sélectionné est observée en "
    f"**{meilleure_capacite['session']}**, avec "
    f"**{meilleure_capacite['capa_fin']:,.0f} places**."
    .replace(",", " ")
)
# ============================================================
# GRAPHIQUE 2 - ÉVOLUTION DU NOMBRE DE VŒUX
# ============================================================

st.divider()
st.subheader("Évolution du nombre de vœux")

fig_voeux = px.bar(
    df_evolution_pcs,
    x="session",
    y="voe_tot",
    color="session",
    color_discrete_map=COULEURS_ANNEES,
    text="voe_tot",
    labels={
        "session": "Année",
        "voe_tot": "Nombre de vœux"
    }
)

fig_voeux.update_layout(
    bargap=0.45,
    barcornerradius=6,
    showlegend=False
)

fig_voeux.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_voeux)

# Interprétation dynamique
if len(df_evolution_pcs) == 2:
    evolution_voeux = df_evolution_pcs.sort_values("session")

    voeux_depart = evolution_voeux.iloc[0]["voe_tot"]
    voeux_fin = evolution_voeux.iloc[-1]["voe_tot"]

    if voeux_depart > 0:
        variation = (
            (voeux_fin - voeux_depart)
            / voeux_depart * 100
        )

        st.markdown(
            f"Entre les deux sessions, le nombre de vœux "
            f"évolue de **{variation:+.2f} %**."
        )
# ============================================================
# GRAPHIQUE 3 - TOP 10 DES FORMATIONS LES PLUS DEMANDÉES
# ============================================================

st.divider()
st.subheader("Les 10 formations les plus demandées")

df_top_voeux = (
    df_pcs.groupby("lib_for_voe_ins")["voe_tot"]
    .sum()
    .reset_index()
    .nlargest(10, "voe_tot")
    .sort_values("voe_tot")
)

fig_top_voeux = px.bar(
    df_top_voeux,
    x="voe_tot",
    y="lib_for_voe_ins",
    orientation="h",
    text="voe_tot",
    color_discrete_sequence=["#206C75"],
    labels={
        "voe_tot": "Nombre de vœux",
        "lib_for_voe_ins": "Formation"
    }
)

fig_top_voeux.update_layout(
    bargap=0.35,
    barcornerradius=6,
    height=550
)

fig_top_voeux.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_top_voeux)

# Interprétation dynamique
if not df_top_voeux.empty:
    formation_top = df_top_voeux.iloc[-1]

    st.markdown(
        f"La formation la plus demandée sur le périmètre "
        f"sélectionné est **{formation_top['lib_for_voe_ins']}**, "
        f"avec **{formation_top['voe_tot']:,.0f} vœux**."
        .replace(",", " ")
    )
# ============================================================
# GRAPHIQUE 4 - TOP 10 DES FORMATIONS LES PLUS EN TENSION
# ============================================================

st.divider()
st.subheader("Les 10 formations les plus en tension")

df_top_tension = df_tension.groupby("lib_for_voe_ins")[
    ["capa_fin", "voe_tot"]
].sum().reset_index()

df_top_tension["tension"] = (
    df_top_tension["voe_tot"]
    / df_top_tension["capa_fin"]
).round(2)

df_top_tension = (
    df_top_tension
    .nlargest(10, "tension")
    .sort_values("tension")
)

fig_top_tension = px.bar(
    df_top_tension,
    x="tension",
    y="lib_for_voe_ins",
    orientation="h",
    text="tension",
    color_discrete_sequence=["#206C75"],
    labels={
        "tension": "Nombre de vœux par place",
        "lib_for_voe_ins": "Formation"
    }
)

fig_top_tension.update_layout(
    bargap=0.35,
    barcornerradius=6,
    height=550
)

fig_top_tension.update_traces(
    texttemplate="%{text:.2f}",
    textposition="inside"
)

st.plotly_chart(fig_top_tension)

# Interprétation dynamique
if not df_top_tension.empty:
    formation_tension = df_top_tension.iloc[-1]

    st.markdown(
        f"La formation présentant la tension la plus élevée "
        f"est **{formation_tension['lib_for_voe_ins']}**, "
        f"avec **{formation_tension['tension']:.2f} "
        f"vœux par place**."
    )

st.caption(
    "Une tension élevée traduit une demande importante "
    "par rapport à la capacité d'accueil. Elle ne constitue "
    "pas une probabilité individuelle d'admission."
)
# ============================================================
# GRAPHIQUE 5 - RELATION ENTRE CAPACITÉ ET DEMANDE
# ============================================================

st.divider()
st.subheader("Relation entre capacité d'accueil et demande")
df_tension["academie"] = (
    df_tension["acad_mies"].str.strip().str.title()
)
fig_relation = px.scatter(
    df_tension,
    x="capa_fin",
    y="voe_tot",
    color="academie",
    color_discrete_map=COULEURS_ACADEMIES,
    hover_name="lib_for_voe_ins",
    hover_data=["g_ea_lib_vx", "session"],
    opacity=0.65,
    labels={
        "capa_fin": "Nombre de places",
        "voe_tot": "Nombre de vœux",
        "academie": "Académie",
        "g_ea_lib_vx": "Établissement",
        "session": "Année"
    }
)

fig_relation.update_traces(
    marker=dict(size=8)
)

fig_relation.update_layout(
    height=500
)

st.plotly_chart(fig_relation)

st.markdown(
    "Chaque point représente une offre de formation pour "
    "une session donnée. Ce graphique permet de repérer "
    "les offres dont la demande est particulièrement "
    "importante au regard de leur capacité d'accueil."
)

st.divider()

st.caption(
    "Les analyses reposent sur les données Parcoursup "
    "2024 et 2025. Les résultats sont agrégés selon les "
    "filtres sélectionnés. Les vœux ne représentent pas "
    "des candidats uniques."
)