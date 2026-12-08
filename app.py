# ==============================================================================
# IMPORTATION DES BIBLIOTHÈQUES ET DES FONCTIONS COMMUNES
# ==============================================================================

# Bibliothèque permettant de créer notre application web
import streamlit as st
# Récupération des fonctions définies dans utils.py
from utils import charger_donnees, appliquer_filtres

# ==============================================================================
# CONFIGURATION DE L'APPLICATION
# ==============================================================================

st.set_page_config(
    page_title="Baccalauréat & Parcoursup",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CHARGEMENT DES DONNÉES
# ==============================================================================

# Récupération des données du Bac, de Parcoursup et de leur source
df_bac, df_pcs, mode = charger_donnees()

# ==============================================================================
# BARRE LATÉRALE - SIDEBAR
# ==============================================================================

# Affichage du titre du dashboard dans la barre latérale
st.sidebar.title("Baccalauréat & Parcoursup")

# Affichage de la source des données utilisée
st.sidebar.caption(f"Source : {mode}")

# Séparation visuelle
st.sidebar.divider()

# Titre de la section des filtres communs
st.sidebar.header("Filtres globaux")

# Sélection de l'année d'analyse
annee = st.sidebar.selectbox(
    "Année",
    ["Toutes les années", 2024, 2025],
)

# Sélection de l'académie à analyser
academie = st.sidebar.selectbox(
    "Académie",
    ["Toutes les académies", "Lille", "Amiens"],
)

# ==============================================================================
# APPLICATION DES FILTRES GLOBAUX
# ==============================================================================

# Application des filtres sur les données du Baccalauréat
df_bac_filtre = appliquer_filtres(df_bac, annee, academie)

# Application des filtres sur les données de Parcoursup
df_pcs_filtre = appliquer_filtres(df_pcs, annee, academie)

# ==============================================================================
# PARTAGE DES DONNÉES ENTRE LES PAGES
# ==============================================================================

# Stockage des données originales
st.session_state["df_bac"] = df_bac
st.session_state["df_pcs"] = df_pcs

# Stockage des données filtrées
st.session_state["df_bac_filtre"] = df_bac_filtre
st.session_state["df_pcs_filtre"] = df_pcs_filtre

# Stockage des filtres sélectionnés
st.session_state["annee"] = annee
st.session_state["academie"] = academie

# ==============================================================================
# EXPORT DES DONNÉES FILTRÉES
# ==============================================================================

st.sidebar.divider()
st.sidebar.header("Export des données")

# Sélection du jeu de données à télécharger
choix_export = st.sidebar.selectbox(
    "Jeu de données à exporter",
    ["Baccalauréat", "Parcoursup"],
)

# Récupération du DataFrame filtré à exporter
if choix_export == "Baccalauréat":
    df_export = df_bac_filtre
else:
    df_export = df_pcs_filtre

# Suppression des colonnes entièrement vides
df_export = df_export.dropna(axis=1, how="all")

# Conversion des données au format CSV
csv = df_export.to_csv(index=False, sep=";").encode("utf-8-sig")

# Bouton de téléchargement des données filtrées
st.sidebar.download_button(
    label="📥 Télécharger les données filtrées",
    data=csv,
    file_name="export_bac_parcoursup.csv",
    mime="text/csv",
)

# ==============================================================================
# DÉFINITION DES PAGES DU DASHBOARD
# ==============================================================================

pages = [
    st.Page("pages/1_Vue_ensemble.py", title="Vue d'ensemble", icon="🏠"),
    st.Page("pages/2_Baccalaureat.py", title="Baccalauréat", icon="🎓"),
    st.Page("pages/3_Offre_et_demande.py", title="Offre et demande", icon="📊"),
    st.Page("pages/4_Comparaison_academies.py", title="Comparaison des académies", icon="📍"),
    st.Page("pages/5_Processus_admission.py", title="Processus d'admission", icon="📈"),
    st.Page("pages/6_Profils_et_disparites.py", title="Profils et disparités", icon="👥"),
    st.Page("pages/7_Croisement_Bac_Parcoursup.py", title="Croisement Bac / Parcoursup", icon="🔗"),
    st.Page("pages/8_Exploration.py", title="Exploration des données", icon="🔍"),
    st.Page("pages/9_Methodologie.py", title="Méthodologie et limites", icon="📚"),
]

# ==============================================================================
# NAVIGATION MULTIPAGE
# ==============================================================================

# Création du menu de navigation dans la barre latérale
navigation = st.navigation(pages)

# Exécution de la page sélectionnée par l'utilisateur
navigation.run()


