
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
from pathlib import Path

image_offre = (
    Path(__file__).resolve().parents[1]
    / "6 - Images"
    / "offre_demande.jpg"
)

if image_offre.is_file():
    st.image(str(image_offre), width="stretch")
st.title("Offre et demande")

st.header("Quand les ambitions rencontrent les places disponibles")

st.markdown(
    "Chaque année, les candidats formulent leurs vœux "
    "pour construire leur avenir. Mais les capacités "
    "d'accueil répondent-elles à leurs aspirations ?"
)

st.caption(
    "Académies de Lille et d'Amiens · Sessions 2024 et 2025"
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

st.subheader("L'offre et la demande en quatre chiffres")

st.caption(
    "Les indicateurs évoluent selon les filtres sélectionnés."
)

def carte_kpi(titre, valeur, icone, couleur):
    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CDD5DC;
            border-radius: 16px;
            padding: 22px;
            min-height: 180px;
            color: #203E48;
        ">
            <div style="font-size: 30px;">
                {icone}
            </div>

            <div style="
                font-size: 15px;
                font-weight: 600;
                margin-top: 15px;
            ">
                {titre}
            </div>

            <div style="
                font-size: 30px;
                font-weight: 700;
                margin-top: 20px;
            ">
                {valeur}
            </div>
        </div>
    """)


col1, col2, col3, col4 = st.columns(4)

with col1:
    carte_kpi(
        "Offres de formation",
        f"{nb_formations:,}".replace(",", " "),
        "📚",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Places disponibles",
        f"{nb_places:,}".replace(",", " "),
        "🏛️",
        "#E4ECE9"
    )

with col3:
    carte_kpi(
        "Vœux formulés",
        f"{nb_voeux:,}".replace(",", " "),
        "📋",
        "#E4ECEE"
    )

with col4:
    carte_kpi(
        "Vœux par place",
        f"{taux_tension:.2f}".replace(".", ",")
        if taux_tension is not None else "N/A",
        "🎯",
        "#E4E8ED"
    )

st.caption(
    "Le nombre de vœux ne correspond pas au nombre "
    "de candidats uniques. L'indicateur de tension "
    "exclut les formations sans capacité positive."
)
# ============================================================
# GRAPHIQUE 1 - ÉVOLUTION DES CAPACITÉS D'ACCUEIL
# ============================================================

st.divider()

st.subheader("Combien de places pour les étudiants de demain ?")

st.markdown(
    "Avant d'explorer les choix des candidats, "
    "observons comment évoluent les capacités d'accueil "
    "des formations de notre territoire."
)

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
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6,
    showlegend=False,
    separators=", ",
    xaxis=dict(type="category"),
)

min_cap = float(df_evolution_pcs["capa_fin"].min())
max_cap = float(df_evolution_pcs["capa_fin"].max())
if max_cap > 0:
    y_min = 60_000 if min_cap >= 60_000 else max(0.0, min_cap * 0.80)
    y_max = max_cap * 1.04 if min_cap >= 60_000 else max_cap * 1.06
    fig_capacite.update_yaxes(range=[y_min, y_max])

fig_capacite.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="outside"
)

st.plotly_chart(fig_capacite)
st.caption("Échelle verticale zoomée pour mieux visualiser l'évolution entre les sessions.")

# Interprétation dynamique
meilleure_capacite = df_evolution_pcs.loc[
    df_evolution_pcs["capa_fin"].idxmax()
]

st.info(
    f"💡 **Ce qu'il faut retenir :** "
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

st.subheader("Des ambitions qui évoluent")

st.markdown(
    "Les choix d'orientation évoluent-ils d'une année "
    "à l'autre ? Observons la dynamique de la demande "
    "à travers le nombre de vœux formulés."
)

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
    showlegend=False,
    separators=", ",
    xaxis=dict(type="category"),
)

min_voeux = float(df_evolution_pcs["voe_tot"].min())
max_voeux = float(df_evolution_pcs["voe_tot"].max())
if max_voeux > 0:
    y_min_v = 800_000 if min_voeux >= 800_000 else max(0.0, min_voeux * 0.80)
    y_max_v = max(1_000_000.0, max_voeux * 1.03) if min_voeux >= 800_000 else max_voeux * 1.06
    fig_voeux.update_yaxes(range=[y_min_v, y_max_v])

fig_voeux.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="outside"
)

st.plotly_chart(fig_voeux)
st.caption("Échelle verticale zoomée pour mieux visualiser l'évolution entre les sessions.")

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

        st.info(
            f"💡 **Ce qu'il faut retenir :** "
            f"Entre les deux sessions, le nombre de vœux "
            f"évolue de **{variation:+.2f} %**."
        )

# ============================================================
# GRAPHIQUE 3 - TOP 10 DES FORMATIONS LES PLUS DEMANDÉES
# ============================================================

st.divider()

st.subheader("Les formations qui attirent le plus")

st.markdown(
    "Quelles formations suscitent le plus d'intérêt ? "
    "Découvrons les dix formations qui concentrent "
    "le plus grand nombre de vœux sur le périmètre sélectionné."
)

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

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"La formation la plus demandée sur le périmètre "
        f"sélectionné est **{formation_top['lib_for_voe_ins']}**, "
        f"avec **{formation_top['voe_tot']:,.0f} vœux**."
        .replace(",", " ")
    )

# ============================================================
# GRAPHIQUE 4 - TOP 10 DES FORMATIONS LES PLUS EN TENSION
# ============================================================

st.divider()

st.subheader("Beaucoup de vœux, peu de places")

st.markdown(
    "Une formation très demandée n'est pas nécessairement "
    "la plus en tension. Pour mieux comprendre la pression "
    "sur les formations, comparons le nombre de vœux "
    "au nombre de places disponibles."
)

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

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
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

st.subheader("L'offre répond-elle à la demande ?")

st.markdown(
    "Mettons maintenant en relation les capacités d'accueil "
    "et les vœux formulés pour identifier les offres "
    "présentant les déséquilibres les plus marqués."
)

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

st.info(
    "💡 **Comment lire ce graphique ?** "
    "Chaque point représente une offre de formation pour "
    "une session donnée. Ce graphique permet de repérer "
    "les offres dont la demande est particulièrement "
    "importante au regard de leur capacité d'accueil. "
    "Survolez les points pour découvrir les formations."
)

# ============================================================
# PERSPECTIVES MÉTIER
# ============================================================

st.divider()

st.subheader("Des données à la décision")

st.markdown(
    "L'analyse de l'offre et de la demande permet "
    "d'identifier les formations sous tension et "
    "d'alimenter la réflexion sur l'adaptation des "
    "capacités d'accueil aux besoins du territoire."
)

st.markdown(
    "**Pistes de réflexion :**\n"
    "- Examiner les capacités des formations les plus en tension.\n"
    "- Adapter l'information et l'accompagnement à l'orientation.\n"
    "- Suivre l'évolution des besoins à chaque nouvelle session."
)

st.divider()

st.caption(
    "Les analyses reposent sur les données Parcoursup "
    "2024 et 2025. Les résultats sont agrégés selon les "
    "filtres sélectionnés. Les vœux ne représentent pas "
    "des candidats uniques."
)
