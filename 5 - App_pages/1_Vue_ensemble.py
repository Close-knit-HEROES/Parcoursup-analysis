# ==============================================================================
# IMPORTATION DES BIBLIOTHÈQUES
# ==============================================================================

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Importation des couleurs communes du projet
from utils import COULEURS_ACADEMIES

# ==============================================================================
# RÉCUPÉRATION DES DONNÉES ET DES FILTRES
# ==============================================================================

# Récupération des données filtrées
df_bac = st.session_state["df_bac_filtre"].copy()
df_pcs = st.session_state["df_pcs_filtre"].copy()

# Récupération des filtres sélectionnés
annee = st.session_state["annee"]
academie = st.session_state["academie"]

# Récupération des données pour la comparaison annuelle
df_bac_evolution = st.session_state["df_bac"].copy()
df_pcs_evolution = st.session_state["df_pcs"].copy()

# Conservation du filtre géographique
if academie != "Toutes les académies":
    df_bac_evolution = df_bac_evolution[
        df_bac_evolution["academie"] == academie
    ]

    df_pcs_evolution = df_pcs_evolution[
        df_pcs_evolution["academie"] == academie
    ]

# ==============================================================================
# BANNIÈRE ET TITRE DE LA PAGE
# ==============================================================================

st.title("Observatoire Bac & Parcoursup")
st.caption("By Close-knit HEROES")

# Chemin vers la bannière d'accueil
chemin_image = (
    Path(__file__).resolve().parents[1]
    / "6 - Images"
    / "banniere_accueil.jpg"
)

# Création de deux colonnes
col_texte, col_image = st.columns([1, 1.4], vertical_alignment="center")

with col_texte:
    st.markdown("**HAUTS-DE-FRANCE · 2024–2025**")

    st.header("Et après le Bac, quelle direction ?")

    st.markdown("""
    Comprendre les parcours d'aujourd'hui pour construire
    les opportunités de demain.
    """)

with col_image:
    st.image(str(chemin_image), use_container_width=True)
    st.caption("Illustration générée par IA")
# ==============================================================================
# CONTEXTE ET PROBLÉMATIQUE MÉTIER
# ==============================================================================

st.header("Contexte de l'étude")

st.markdown("""
Le passage du baccalauréat à l'enseignement supérieur constitue
une étape importante dans le parcours des élèves.

Ce dashboard analyse les résultats du baccalauréat ainsi que
les données de Parcoursup dans les académies de Lille et d'Amiens
pour les années 2024 et 2025.

L'objectif est de mieux comprendre les dynamiques de réussite,
d'orientation et d'accès à l'enseignement supérieur.
""")

st.subheader("Problématique métier")

st.info("""
Comment les résultats du baccalauréat, l'offre de formation
et les choix d'orientation sur Parcoursup permettent-ils
de comprendre les dynamiques d'accès à l'enseignement supérieur
dans les académies de Lille et d'Amiens ?
""")

st.divider()

# ==============================================================================
# PÉRIMÈTRE ET SOURCES DE DONNÉES
# ==============================================================================

st.header("Périmètre de l'étude")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("📍 Géographie")
    st.markdown("""
    - Académie de Lille
    - Académie d'Amiens
    """)

with col2:
    st.subheader("📅 Période")
    st.markdown("""
    - Session 2024
    - Session 2025
    """)

with col3:
    st.subheader("📂 Sources")
    st.markdown("""
    - [Baccalauréat](https://www.data.gouv.fr/explore/le-baccalaureat-par-academie)
    - [Parcoursup 2024](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup_2024/view/)
    - [Parcoursup 2025](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup/view/)
    """)

st.divider()

# ==============================================================================
# CALCUL DES INDICATEURS CLÉS (KPI)
# ==============================================================================

# Nombre de diplômés du baccalauréat
nb_diplomes = df_bac["nb_admis_totaux"].sum()

# Nombre de places proposées sur Parcoursup
nb_places = df_pcs["capa_fin"].sum()

# Nombre de vœux formulés
nb_voeux = df_pcs["voe_tot"].sum()

# Nombre de propositions d'admission
nb_propositions = df_pcs["propositions_totales"].sum()

# Nombre d'admissions
nb_admissions = df_pcs["admis_total"].sum()

# ==============================================================================
# CALCUL DES ÉVOLUTIONS ENTRE 2024 ET 2025
# ==============================================================================

def calculer_evolution(df, colonne):

    # Calcul du total pour chaque année
    valeur_2024 = df[df["session"] == 2024][colonne].sum()
    valeur_2025 = df[df["session"] == 2025][colonne].sum()

    # Éviter une division par zéro
    if valeur_2024 == 0:
        return None

    # Calcul du pourcentage d'évolution
    return (valeur_2025 - valeur_2024) / valeur_2024 * 100


# Évolution des cinq indicateurs
evolution_diplomes = calculer_evolution(df_bac_evolution, "nb_admis_totaux")
evolution_places = calculer_evolution(df_pcs_evolution, "capa_fin")
evolution_voeux = calculer_evolution(df_pcs_evolution, "voe_tot")
evolution_propositions = calculer_evolution(df_pcs_evolution, "propositions_totales")
evolution_admissions = calculer_evolution(df_pcs_evolution, "admis_total")

# ==============================================================================
# AFFICHAGE DES INDICATEURS CLÉS
# ==============================================================================

st.header("Les chiffres qui racontent notre territoire")

st.caption(
    "Les indicateurs suivent les filtres sélectionnés. "
    "Les évolutions comparent les sessions 2025 et 2024."
)

# Fonction de formatage des pourcentages
def formater_evolution(valeur):
    if valeur is None:
        return "Non calculable"
    return f"{valeur:+.2f} %"


# Fonction de création des cartes KPI
def carte_kpi(titre, valeur, evolution, icone, couleur):

    valeur_formatee = f"{valeur:,.0f}".replace(",", " ")

    st.html(f"""
        <div style="
            background-color: {couleur};
            padding: 18px;
            border-radius: 14px;
            border: 1px solid #D0D8DE;
            min-height: 220px;
            color: #203E48;
        ">
            <div style="font-size: 30px;">
                {icone}
            </div>

            <div style="font-size: 14px; font-weight: 600;
                        margin-top: 10px; min-height: 42px;">
                {titre}
            </div>

            <div style="font-size: 26px; font-weight: 700;">
                {valeur_formatee}
            </div>

            <hr style="border: 0;
                       border-top: 1px solid #C7D0D5;
                       margin: 12px 0;">

            <div style="font-size: 14px;">
                {formater_evolution(evolution)}
            </div>

            <div style="font-size: 11px;">
                2025 vs 2024
            </div>
        </div>
    """)

# Création des cinq colonnes
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    carte_kpi(
        "Diplômés du Bac",
        nb_diplomes,
        evolution_diplomes,
        "🎓",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Places proposées",
        nb_places,
        evolution_places,
        "🏛️",
        "#E4ECE9"
    )

with col3:
    carte_kpi(
        "Vœux formulés",
        nb_voeux,
        evolution_voeux,
        "📋",
        "#E4ECEE"
    )

with col4:
    carte_kpi(
        "Propositions d'admission",
        nb_propositions,
        evolution_propositions,
        "✉️",
        "#E4E8ED"
    )

with col5:
    carte_kpi(
        "Admissions",
        nb_admissions,
        evolution_admissions,
        "🎯",
        "#E8E3ED"
    )

st.divider()
# ==============================================================================
# NAVIGATION VISUELLE
# ==============================================================================

st.header("Explorez les parcours de demain")

st.caption(
    "Six angles d'analyse pour mieux comprendre "
    "l'accès à l'enseignement supérieur."
)

dossier_images = Path(__file__).resolve().parents[1] / "6 - Images"


# Fonction de création des cartes de navigation
def carte_navigation(image, titre, description, page):

    with st.container(border=True):

        chemin = dossier_images / image

        if chemin.exists():
            st.image(str(chemin), width="stretch")

        st.subheader(titre)

        st.markdown(description)

        st.page_link(page, label="Explorer →")


# Première rangée
col1, col2, col3 = st.columns(3)

with col1:
    carte_navigation(
        "baccalaureat.jpg",
        "Baccalauréat",
        "Comprendre la réussite scolaire.",
        "5 - App_pages/2_Baccalaureat.py"
    )

with col2:
    carte_navigation(
        "offre_demande.jpg",
        "Offre et demande",
        "Identifier les formations sous tension.",
        "5 - App_pages/3_Offre_et_demande.py"
    )

with col3:
    carte_navigation(
        "academies.jpg",
        "Les académies",
        "Comparer les territoires de Lille et d'Amiens.",
        "5 - App_pages/4_Comparaison_academies.py"
    )


# Deuxième rangée
col4, col5, col6 = st.columns(3)

with col4:
    carte_navigation(
        "admission.jpg",
        "Les admissions",
        "Décrypter le processus d'admission.",
        "5 - App_pages/5_Processus_admission.py"
    )

with col5:
    carte_navigation(
        "disparites.png",
        "Profils et disparités",
        "Comprendre les écarts entre les profils.",
        "5 - App_pages/6_Profils_et_disparites.py"
    )

with col6:
    carte_navigation(
        "croisement.jpg",
        "Du Bac à Parcoursup",
        "Mettre en perspective les deux dispositifs.",
        "5 - App_pages/7_Croisement_Bac_Parcoursup.py"
    )

st.caption("Illustrations générées par IA.")

st.divider()

# ==============================================================================
# GRAPHIQUES DE SYNTHÈSE
# ==============================================================================

st.header("Évolution et comparaison des académies")

col_graph1, col_graph2 = st.columns(2)

# Regroupement des diplômés par année et par académie
df_diplomes = df_bac.groupby(
    ["session", "academie"],
    as_index=False
)["nb_admis_totaux"].sum()

# Création du graphique
fig_diplomes = px.bar(
    df_diplomes,
    x="session",
    y="nb_admis_totaux",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    title="Nombre de diplômés du baccalauréat",
    labels={
        "session": "Année",
        "nb_admis_totaux": "Nombre de diplômés",
        "academie": "Académie"
    },
    text_auto=True
)

# Affichage des années sans décimales
fig_diplomes.update_xaxes(type="category")
# Espacement entre les barres
fig_diplomes.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

# Affichage du graphique dans Streamlit
col_graph1.plotly_chart(fig_diplomes, use_container_width=True)

# ==============================================================================
# TENSION SUR LES FORMATIONS PARCOURSUP
# ==============================================================================

# Regroupement des données par année et par académie
df_tension = df_pcs[df_pcs["capa_fin"] > 0].groupby(
    ["session", "academie"],
    as_index=False
)[["voe_tot", "capa_fin"]].sum()

# Calcul du nombre de vœux par place
df_tension["tension"] = (
    df_tension["voe_tot"] / df_tension["capa_fin"]
)

# Création du graphique
fig_tension = px.bar(
    df_tension,
    x="session",
    y="tension",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    title="Nombre de vœux par place disponible",
    labels={
        "session": "Année",
        "tension": "Vœux par place",
        "academie": "Académie"
    },
    text_auto=".2f"
)

# Personnalisation du graphique
fig_tension.update_xaxes(type="category")

fig_tension.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

# Affichage du graphique
col_graph2.plotly_chart(fig_tension, use_container_width=True)

col_graph2.caption(
    "Les formations dont la capacité d'accueil est nulle "
    "ou manquante sont exclues du calcul."
)

# ==============================================================================
# TAUX DE RÉUSSITE AU BACCALAURÉAT
# ==============================================================================

# Création de la deuxième ligne de graphiques
col_graph3, col_graph4 = st.columns(2)

# Regroupement des effectifs par année et par académie
df_reussite = df_bac.groupby(
    ["session", "academie"],
    as_index=False
)[["nb_admis_totaux", "nb_presents"]].sum()

# Exclusion des groupes sans candidat présent
df_reussite = df_reussite[df_reussite["nb_presents"] > 0].copy()

# Calcul du taux de réussite
df_reussite["taux_reussite"] = (
    df_reussite["nb_admis_totaux"] /
    df_reussite["nb_presents"] * 100
)

# Création du graphique
fig_reussite = px.bar(
    df_reussite,
    x="session",
    y="taux_reussite",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    title="Taux de réussite au baccalauréat",
    labels={
        "session": "Année",
        "taux_reussite": "Taux de réussite (%)",
        "academie": "Académie"
    },
    text_auto=".2f"
)

# Personnalisation du graphique
fig_reussite.update_xaxes(type="category")

if not df_reussite["taux_reussite"].dropna().empty:
    y_min_r = max(0.0, float(int((df_reussite["taux_reussite"].min() - 4) // 5) * 5))
    y_max_r = min(100.0, float(int(((df_reussite["taux_reussite"].max() + 2) // 5) + 1) * 5))
    fig_reussite.update_yaxes(range=[y_min_r, y_max_r], ticksuffix=" %")
else:
    fig_reussite.update_yaxes(range=[0, 100], ticksuffix=" %")

fig_reussite.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

# Affichage du graphique
col_graph3.plotly_chart(
    fig_reussite,
    use_container_width=True
)

# ==============================================================================
# ADMISSIONS SUR PARCOURSUP
# ==============================================================================

# Regroupement des admissions par année et par académie
df_admissions = df_pcs.groupby(
    ["session", "academie"],
    as_index=False
)["admis_total"].sum()

# Création du graphique
fig_admissions = px.bar(
    df_admissions,
    x="session",
    y="admis_total",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    title="Nombre d'admissions sur Parcoursup",
    labels={
        "session": "Année",
        "admis_total": "Nombre d'admissions",
        "academie": "Académie"
    },
    text_auto=True
)

# Personnalisation du graphique
fig_admissions.update_xaxes(type="category")

fig_admissions.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

# Affichage dans la quatrième colonne
col_graph4.plotly_chart(
    fig_admissions,
    use_container_width=True
)

# ==============================================================================
# PRINCIPAUX CONSTATS MÉTIER
# ==============================================================================

st.header("Principaux constats métier")

st.caption(
    "Les constats d'évolution comparent 2024 et 2025 "
    "pour le périmètre géographique sélectionné."
)

st.subheader("🎓 Réussite au baccalauréat")

st.markdown(f"""
Le nombre de diplômés du baccalauréat présente une évolution
de **{formater_evolution(evolution_diplomes)}** entre 2024 et 2025.
""")

# Calcul du taux de réussite pour chaque année
df_taux_annuel = df_bac_evolution.groupby("session")[
    ["nb_admis_totaux", "nb_presents"]
].sum()

df_taux_annuel["taux_reussite"] = (
    df_taux_annuel["nb_admis_totaux"] /
    df_taux_annuel["nb_presents"] * 100
)

# Récupération des taux de réussite
taux_2024 = df_taux_annuel.loc[2024, "taux_reussite"]
taux_2025 = df_taux_annuel.loc[2025, "taux_reussite"]

# Calcul de l'écart en points de pourcentage
ecart_reussite = taux_2025 - taux_2024

# Affichage du constat
st.markdown(f"""
Le taux de réussite passe de **{taux_2024:.2f} % en 2024**
à **{taux_2025:.2f} % en 2025**, soit une évolution de
**{ecart_reussite:+.2f} point(s) de pourcentage**.
""")

# Constat sur l'offre et la demande
st.subheader("📊 Tension sur Parcoursup")

st.markdown(f"""
Entre 2024 et 2025 :

- Le nombre de places proposées évolue de
  **{formater_evolution(evolution_places)}**.
- Le nombre de vœux formulés évolue de
  **{formater_evolution(evolution_voeux)}**.
""")

# Interprétation dynamique des évolutions
if evolution_voeux is not None and evolution_places is not None:

    if evolution_voeux > evolution_places:
        st.markdown("""
        La demande évolue plus rapidement que l'offre,
        ce qui suggère une augmentation de la pression
        sur les formations.
        """)

    elif evolution_voeux < evolution_places:
        st.markdown("""
        L'offre évolue plus rapidement que la demande,
        ce qui suggère une diminution de la pression
        sur les formations.
        """)

    else:
        st.markdown("""
        L'offre et la demande évoluent au même rythme.
        """)

# Constat sur les admissions
st.subheader("🎓 Accès à l'enseignement supérieur")

st.markdown(f"""
Entre 2024 et 2025 :

- Le nombre de propositions d'admission évolue de
  **{formater_evolution(evolution_propositions)}**.
- Le nombre d'admissions évolue de
  **{formater_evolution(evolution_admissions)}**.
""")

# Interprétation dynamique des admissions
if evolution_admissions is not None:

    if evolution_admissions > 0:
        st.markdown("""
        Le nombre d'admissions augmente entre les deux sessions.
        """)

    elif evolution_admissions < 0:
        st.markdown("""
        Le nombre d'admissions diminue entre les deux sessions.
        """)

    else:
        st.markdown("""
        Le nombre d'admissions reste stable entre les deux sessions.
        """)

st.caption("""
Les données du baccalauréat et de Parcoursup sont agrégées.
Elles ne permettent pas de suivre individuellement le parcours
des élèves entre l'obtention du baccalauréat et leur admission
dans l'enseignement supérieur.
""")

st.divider()