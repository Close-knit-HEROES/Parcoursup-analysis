import os
from pathlib import Path
import sys
from dotenv import load_dotenv, find_dotenv
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth import is_authenticated, render_login_page, render_sidebar_user
from utils import appliquer_filtres, charger_donnees

# ==============================================================================
# CONFIGURATION DE LA PAGE
# ==============================================================================
st.set_page_config(
    page_title="Tableau de bord Bac & Parcoursup — Lille & Amiens",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

dotenv_path = find_dotenv()
if dotenv_path:
    load_dotenv(dotenv_path)
else:
    for candidate_env in (
        PROJECT_ROOT / ".env",
        PROJECT_ROOT / "4 - Analyse" / ".env",
        PROJECT_ROOT / "3 - Exploration" / ".env",
    ):
        if candidate_env.exists():
            load_dotenv(candidate_env)
            break


# ==============================================================================
# CONNEXION SNOWFLAKE (MISE EN CACHE PAR RESSOURCE)
# ==============================================================================
@st.cache_resource
def get_snowflake_connection():
    """Ouvre et met en cache la connexion Snowflake via token PAT (`st.secrets` ou `.env`)."""
    sf_secrets = {}
    try:
        sf_secrets = dict(st.secrets.get("snowflake", {}))
    except Exception:
        sf_secrets = {}

    def _cfg(secret_key: str, *env_keys: str, default: str | None = None) -> str | None:
        val = sf_secrets.get(secret_key)
        if val:
            return str(val).strip()
        for k in env_keys:
            val = os.getenv(k)
            if val:
                return val.strip()
        return default

    account = _cfg("account", "SNOWFLAKE_ACCOUNT")
    user = _cfg("user", "SNOWFLAKE_USER", "user")
    token = _cfg("token", "SNOWFLAKE_TOKEN", "SNOWFLAKE_PAT") or _cfg("pat", "SNOWFLAKE_PAT")
    if not account or not user or not token:
        return None

    try:
        import snowflake.connector

        return snowflake.connector.connect(
            account=account,
            user=user,
            authenticator="PROGRAMMATIC_ACCESS_TOKEN",
            token=token,
            role=_cfg("role", "SNOWFLAKE_ROLE"),
            warehouse=_cfg("warehouse", "SNOWFLAKE_WAREHOUSE", default="PARCOURSUP"),
            database=_cfg("database", "SNOWFLAKE_DATABASE", default="PCS_DATA"),
            schema=_cfg("schema", "SNOWFLAKE_SCHEMA", default="STAGING"),
            login_timeout=10,
            network_timeout=15,
            enable_server_session_keep_alive_auto_detection=False,
        )
    except Exception:
        return None

# ==============================================================================
# AUTHENTIFICATION
# ==============================================================================
if not is_authenticated():
    def _page_connexion() -> None:
        render_login_page(
            app_title="Tableau de bord Bac & Parcoursup",
            subtitle="Connectez-vous avec un compte autorisé pour accéder aux données.",
        )

    navigation = st.navigation(
        [st.Page(_page_connexion, title="Connexion", icon=":material/lock:")],
        position="hidden",
    )
    navigation.run()
    st.stop()

# ==============================================================================
# 2. CONNEXION SNOWFLAKE & CHARGEMENT DES DONNÉES
# ==============================================================================

st.session_state["snowflake_conn"] = get_snowflake_connection()
df_bac, df_pcs, mode = charger_donnees()

# ==============================================================================
# 3. DÉFINITION DES PAGES
# ==============================================================================

pages = [
    st.Page(
        "5 - App_pages/1_Vue_ensemble.py",
        title="Vue d'ensemble",
        icon="🏠"
    ),
    st.Page(
        "5 - App_pages/2_Baccalaureat.py",
        title="Baccalauréat",
        icon="🎓"
    ),
    st.Page(
        "5 - App_pages/3_Offre_et_demande.py",
        title="Offre et demande",
        icon="📊"
    ),
    st.Page(
        "5 - App_pages/4_Comparaison_academies.py",
        title="Comparaison des académies",
        icon="📍"
    ),
    st.Page(
        "5 - App_pages/5_Processus_admission.py",
        title="Processus d'admission",
        icon="📈"
    ),
    st.Page(
        "5 - App_pages/6_Profils_et_disparites.py",
        title="Profils et disparités",
        icon="👥"
    ),
    st.Page(
        "5 - App_pages/7_Croisement_Bac_Parcoursup.py",
        title="Croisement Bac / Parcoursup",
        icon="🔗"
    ),
    st.Page(
        "5 - App_pages/8_Exploration.py",
        title="Exploration des données",
        icon="🔍"
    ),
    st.Page(
        "5 - App_pages/9_Methodologie.py",
        title="Méthodologie et limites",
        icon="📚"
    ),
]

# Masquer le menu de navigation automatique
navigation = st.navigation(pages, position="hidden")

# ==============================================================================
# 4. BARRE LATÉRALE ET NAVIGATION PERSONNALISÉE
# ==============================================================================
# Identité visuelle Close-knit HEROES
chemin_logo = PROJECT_ROOT / "6 - Images" / "logo_heroes.png"

if chemin_logo.exists():
    from PIL import Image

    logo = Image.open(chemin_logo).convert("RGBA")

    fond = Image.new("RGBA", logo.size, "#E4E8ED")
    fond.alpha_composite(logo)

   # Suppression des marges transparentes du logo
zone_logo = logo.getbbox()

if zone_logo:
    fond = fond.crop(zone_logo)

st.sidebar.image(fond.convert("RGB"), width=220)

st.sidebar.title("Baccalauréat & Parcoursup")
st.sidebar.caption(f"Source : {mode}")
render_sidebar_user()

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