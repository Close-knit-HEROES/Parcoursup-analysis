# ============================================================
# PAGE 5 - PROCESSUS D'ADMISSION
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from utils import COULEURS_ANNEES, COULEURS_ACADEMIES

# ============================================================
# RÉCUPÉRATION DES DONNÉES
# ============================================================

df_pcs = st.session_state["df_pcs_filtre"].copy()

df_pcs["session"] = df_pcs["session"].astype(str)

COULEURS_PHASES = {
    "Phase principale": "#454B56",
    "Phase complémentaire": "#398F83"
}

# ============================================================
# PRÉSENTATION DE LA PAGE
# ============================================================

st.title("Processus d'admission")

st.markdown(
    "Analyse des vœux, des propositions et des admissions "
    "sur Parcoursup dans les académies de Lille et d'Amiens, "
    "pour les sessions 2024 et 2025."
)

st.divider()

# ============================================================
# FILTRE SPÉCIFIQUE
# ============================================================

formations = sorted(
    df_pcs["lib_for_voe_ins"].dropna().unique()
)

formation_selectionnee = st.selectbox(
    "Formation",
    ["Toutes les formations"] + list(formations)
)

if formation_selectionnee != "Toutes les formations":
    df_pcs = df_pcs[
        df_pcs["lib_for_voe_ins"] == formation_selectionnee
    ].copy()

if df_pcs.empty:
    st.warning("Aucune donnée pour les filtres sélectionnés.")
    st.stop()

# ============================================================
# CALCUL DES PROPOSITIONS ET DES ADMISSIONS
# ============================================================

# Les boursiers sont déjà inclus dans les effectifs totaux
df_pcs["nb_propositions"] = (
    df_pcs["prop_tot_bg"]
    + df_pcs["prop_tot_bt"]
    + df_pcs["prop_tot_bp"]
    + df_pcs["prop_tot_at"]
)

df_pcs["nb_admissions"] = (
    df_pcs["acc_pp"] + df_pcs["acc_pc"]
)

# ============================================================
# CALCUL DES INDICATEURS CLÉS
# ============================================================

nb_voeux = df_pcs["voe_tot"].sum()
nb_propositions = df_pcs["nb_propositions"].sum()
nb_admissions = df_pcs["nb_admissions"].sum()

if nb_voeux > 0:
    ratio_propositions = nb_propositions / nb_voeux * 100
else:
    ratio_propositions = None

# ============================================================
# AFFICHAGE DES KPI
# ============================================================

st.subheader("Les chiffres clés")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Vœux formulés",
    f"{nb_voeux:,.0f}".replace(",", " ")
)

col2.metric(
    "Propositions",
    f"{nb_propositions:,.0f}".replace(",", " ")
)

col3.metric(
    "Admissions",
    f"{nb_admissions:,.0f}".replace(",", " ")
)

col4.metric(
    "Ratio propositions / vœux",
    f"{ratio_propositions:.2f} %".replace(".", ",")
    if ratio_propositions is not None
    else "N/A"
)

st.caption(
    "Les vœux et les propositions ne correspondent pas "
    "à des candidats uniques. Leur ratio ne représente "
    "pas une probabilité individuelle d'admission."
)

# ============================================================
# AGRÉGATION DES DONNÉES PAR ANNÉE
# ============================================================

df_evolution = df_pcs.groupby("session")[
    [
        "voe_tot",
        "nb_propositions",
        "nb_admissions",
        "acc_pp",
        "acc_pc"
    ]
].sum().reset_index()

# ============================================================
# GRAPHIQUE 1 - ÉVOLUTION DES EFFECTIFS
# ============================================================

st.divider()
st.subheader("Évolution des vœux, propositions et admissions")

df_effectifs = df_evolution[
    [
        "session",
        "voe_tot",
        "nb_propositions",
        "nb_admissions"
    ]
].rename(
    columns={
        "voe_tot": "Vœux",
        "nb_propositions": "Propositions",
        "nb_admissions": "Admissions"
    }
)

df_effectifs = df_effectifs.melt(
    id_vars="session",
    var_name="indicateur",
    value_name="effectif"
)

fig_effectifs = px.bar(
    df_effectifs,
    x="indicateur",
    y="effectif",
    color="session",
    barmode="group",
    color_discrete_map=COULEURS_ANNEES,
    text="effectif",
    labels={
        "indicateur": "Indicateur",
        "effectif": "Effectif",
        "session": "Année"
    }
)

fig_effectifs.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

fig_effectifs.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="auto"
)

st.plotly_chart(fig_effectifs)

st.markdown(
    f"Sur le périmètre sélectionné, "
    f"**{nb_propositions:,.0f} propositions** "
    f"et **{nb_admissions:,.0f} admissions** "
    f"sont recensées."
    .replace(",", " ")
)

st.caption(
    "Ces volumes ne constituent pas un suivi individuel "
    "des candidats entre les différentes étapes."
)

# ============================================================
# GRAPHIQUE 2 - RATIO PROPOSITIONS / VŒUX
# ============================================================

st.divider()
st.subheader("Évolution du ratio propositions / vœux")

df_evolution["ratio_propositions"] = (
    df_evolution["nb_propositions"]
    / df_evolution["voe_tot"].replace(0, np.nan)
    * 100
).round(2)

fig_ratio = px.bar(
    df_evolution,
    x="session",
    y="ratio_propositions",
    color="session",
    color_discrete_map=COULEURS_ANNEES,
    text="ratio_propositions",
    labels={
        "session": "Année",
        "ratio_propositions": "Ratio propositions / vœux (%)"
    }
)

fig_ratio.update_layout(
    bargap=0.45,
    barcornerradius=6,
    showlegend=False,
    yaxis_rangemode="tozero"
)

fig_ratio.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="inside"
)

st.plotly_chart(fig_ratio)

# Interprétation dynamique
df_ratio_valide = df_evolution.dropna(
    subset=["ratio_propositions"]
).sort_values("session")

if len(df_ratio_valide) == 2:

    ratio_depart = df_ratio_valide.iloc[0]["ratio_propositions"]
    ratio_fin = df_ratio_valide.iloc[-1]["ratio_propositions"]

    ecart = ratio_fin - ratio_depart

    st.markdown(
        f"Entre les deux sessions, le ratio "
        f"propositions/vœux évolue de "
        f"**{ecart:+.2f} points de pourcentage**."
    )

# ============================================================
# GRAPHIQUE 3 - ADMISSIONS PAR PHASE
# ============================================================

st.divider()
st.subheader("Nombre d'admissions par phase")

df_phases = df_evolution[
    ["session", "acc_pp", "acc_pc"]
].rename(
    columns={
        "acc_pp": "Phase principale",
        "acc_pc": "Phase complémentaire"
    }
)

df_phases = df_phases.melt(
    id_vars="session",
    var_name="phase",
    value_name="nb_admissions"
)

fig_phases = px.bar(
    df_phases,
    x="session",
    y="nb_admissions",
    color="phase",
    barmode="stack",
    color_discrete_map=COULEURS_PHASES,
    text="nb_admissions",
    labels={
        "session": "Année",
        "nb_admissions": "Nombre d'admissions",
        "phase": "Phase d'admission"
    }
)

fig_phases.update_layout(
    bargap=0.45,
    barcornerradius=6
)

fig_phases.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_phases)

nb_pp = df_pcs["acc_pp"].sum()
nb_pc = df_pcs["acc_pc"].sum()

st.markdown(
    f"La phase principale représente "
    f"**{nb_pp:,.0f} admissions**, contre "
    f"**{nb_pc:,.0f} admissions** "
    f"en phase complémentaire."
    .replace(",", " ")
)

# ============================================================
# GRAPHIQUE 4 - RÉPARTITION DES ADMISSIONS PAR PHASE
# ============================================================

st.divider()
st.subheader("Répartition des admissions par phase")

df_phases["total_admissions"] = (
    df_phases.groupby("session")["nb_admissions"]
    .transform("sum")
)

df_phases["part_admissions"] = (
    df_phases["nb_admissions"]
    / df_phases["total_admissions"].replace(0, np.nan)
    * 100
).round(2)

fig_repartition = px.bar(
    df_phases,
    x="session",
    y="part_admissions",
    color="phase",
    barmode="stack",
    color_discrete_map=COULEURS_PHASES,
    text="part_admissions",
    labels={
        "session": "Année",
        "part_admissions": "Part des admissions (%)",
        "phase": "Phase d'admission"
    }
)

fig_repartition.update_layout(
    bargap=0.45,
    barcornerradius=6,
    yaxis_range=[0, 100]
)

fig_repartition.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="inside"
)

st.plotly_chart(fig_repartition)

if nb_admissions > 0:

    part_pp = nb_pp / nb_admissions * 100
    part_pc = nb_pc / nb_admissions * 100

    st.markdown(
        f"Sur le périmètre sélectionné, "
        f"**{part_pp:.2f} %** des admissions "
        f"interviennent en phase principale et "
        f"**{part_pc:.2f} %** en phase complémentaire."
    )

# ============================================================
# GRAPHIQUE 5 - FORMATIONS ET PHASE COMPLÉMENTAIRE
# ============================================================

st.divider()

st.subheader(
    "Formations recrutant le plus en phase complémentaire"
)

# Regroupement par intitulé de formation
df_formations = df_pcs.groupby("lib_for_voe_ins")[
    ["acc_pp", "acc_pc", "nb_admissions"]
].sum().reset_index()

# Seuil minimal pour limiter les ratios
# calculés sur de très petits effectifs
df_formations = df_formations[
    df_formations["nb_admissions"] >= 20
].copy()

df_formations["part_pc"] = (
    df_formations["acc_pc"]
    / df_formations["nb_admissions"]
    * 100
).round(2)

df_top_pc = (
    df_formations
    .nlargest(10, "part_pc")
    .sort_values("part_pc")
)

if not df_top_pc.empty:

    fig_top_pc = px.bar(
        df_top_pc,
        x="part_pc",
        y="lib_for_voe_ins",
        orientation="h",
        text="part_pc",
        color_discrete_sequence=[
            COULEURS_PHASES["Phase complémentaire"]
        ],
        hover_data=["acc_pc", "nb_admissions"],
        labels={
            "part_pc": "Part des admissions en phase complémentaire (%)",
            "lib_for_voe_ins": "Formation",
            "acc_pc": "Admissions en phase complémentaire",
            "nb_admissions": "Admissions totales"
        }
    )

    fig_top_pc.update_layout(
        bargap=0.35,
        barcornerradius=6,
        height=550,
        xaxis_range=[0, 100]
    )

    fig_top_pc.update_traces(
        texttemplate="%{text:.2f} %",
        textposition="inside"
    )

    st.plotly_chart(fig_top_pc)

    formation_max = df_top_pc.iloc[-1]

    st.markdown(
        f"La formation présentant la part la plus élevée "
        f"d'admissions en phase complémentaire est "
        f"**{formation_max['lib_for_voe_ins']}**, "
        f"avec **{formation_max['part_pc']:.2f} %**."
    )

else:
    st.info(
        "Aucune formation ne possède au moins "
        "20 admissions sur le périmètre sélectionné."
    )

st.caption(
    "Le classement concerne les intitulés de formation "
    "totalisant au moins 20 admissions sur le périmètre "
    "sélectionné."
)

# ============================================================
# PRÉCISIONS MÉTHODOLOGIQUES
# ============================================================

st.divider()

st.caption(
    "Les admissions totales correspondent à la somme "
    "des admissions en phase principale et complémentaire. "
    "Les propositions sont calculées à partir des effectifs "
    "par type de baccalauréat, sans compter deux fois "
    "les candidats boursiers. Les résultats sont descriptifs "
    "et ne permettent pas de mesurer les chances "
    "individuelles d'admission."
)