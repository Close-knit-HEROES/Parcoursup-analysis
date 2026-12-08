import streamlit as st
from utils import charger_donnees, appliquer_filtres

# ==============================================================================
# 1. CONFIGURATION DE L'APPLICATION
# ==============================================================================

st.set_page_config(
    page_title="Baccalauréat & Parcoursup",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. CHARGEMENT DES DONNÉES
# ==============================================================================

df_bac, df_pcs, mode = charger_donnees()

# ==============================================================================
# 3. DÉFINITION DES PAGES
# ==============================================================================

pages = [
    st.Page(
        "pages/1_Vue_ensemble.py",
        title="Vue d'ensemble",
        icon="🏠"
    ),
    st.Page(
        "pages/2_Baccalaureat.py",
        title="Baccalauréat",
        icon="🎓"
    ),
    st.Page(
        "pages/3_Offre_et_demande.py",
        title="Offre et demande",
        icon="📊"
    ),
    st.Page(
        "pages/4_Comparaison_academies.py",
        title="Comparaison des académies",
        icon="📍"
    ),
    st.Page(
        "pages/5_Processus_admission.py",
        title="Processus d'admission",
        icon="📈"
    ),
    st.Page(
        "pages/6_Profils_et_disparites.py",
        title="Profils et disparités",
        icon="👥"
    ),
    st.Page(
        "pages/7_Croisement_Bac_Parcoursup.py",
        title="Croisement Bac / Parcoursup",
        icon="🔗"
    ),
    st.Page(
        "pages/8_Exploration.py",
        title="Exploration des données",
        icon="🔍"
    ),
    st.Page(
        "pages/9_Methodologie.py",
        title="Méthodologie et limites",
        icon="📚"
    ),
]

# Masquer le menu de navigation automatique
navigation = st.navigation(pages, position="hidden")

# ==============================================================================
# 4. BARRE LATÉRALE ET NAVIGATION PERSONNALISÉE
# ==============================================================================

st.sidebar.title("🎓 Baccalauréat & Parcoursup")
st.sidebar.caption(f"Source : {mode}")

st.sidebar.divider()

# Affichage des liens vers les différentes pages
for page in pages:
    st.sidebar.page_link(page)

st.sidebar.divider()

# ==============================================================================
# 5. FILTRES GLOBAUX
# ==============================================================================

st.sidebar.header("Filtres globaux")

annee = st.sidebar.selectbox(
    "Année",
    ["Toutes les années", 2024, 2025]
)

academie = st.sidebar.selectbox(
    "Académie",
    ["Toutes les académies", "Lille", "Amiens"]
)

# Application des filtres aux deux jeux de données
df_bac_filtre = appliquer_filtres(df_bac, annee, academie)
df_pcs_filtre = appliquer_filtres(df_pcs, annee, academie)

# ==============================================================================
# 6. PARTAGE DES DONNÉES ENTRE LES PAGES
# ==============================================================================

st.session_state["df_bac"] = df_bac
st.session_state["df_pcs"] = df_pcs

st.session_state["df_bac_filtre"] = df_bac_filtre
st.session_state["df_pcs_filtre"] = df_pcs_filtre

st.session_state["annee"] = annee
st.session_state["academie"] = academie

# ==============================================================================
# 7. EXPORT DES DONNÉES
# ==============================================================================

st.sidebar.divider()
st.sidebar.header("Export des données")

choix_export = st.sidebar.selectbox(
    "Jeu de données à exporter",
    ["Baccalauréat", "Parcoursup"]
)

if choix_export == "Baccalauréat":
    df_export = df_bac_filtre
else:
    df_export = df_pcs_filtre

# Suppression des colonnes entièrement vides
df_export = df_export.dropna(axis=1, how="all")

# Conversion des données en CSV
csv = df_export.to_csv(
    index=False,
    sep=";"
).encode("utf-8-sig")

# Bouton de téléchargement
st.sidebar.download_button(
    label="📥 Télécharger les données filtrées",
    data=csv,
    file_name="export_bac_parcoursup.csv",
    mime="text/csv"
)

# ==============================================================================
# 8. EXÉCUTION DE LA PAGE SÉLECTIONNÉE
# ==============================================================================

navigation.run()