# ==============================================================================
# CHARGEMENT & PRÉPARATION DES DONNÉES (CSV SILVER LOCAUX OU FALLBACK SNOWFLAKE)
# ==============================================================================

# ==============================================================================
# IMPORTATION DES BIBLIOTHÈQUES
# ==============================================================================
# Gestion des variables d'environnement
# Gestion des chemins vers les fichiers et dossiers
# Recherche et chargement du fichier .env
# Manipulation et préparation des données
# Création des graphiques interactifs
# Création du dashboard Streamlit

import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# CHARGEMENT DES VARIABLES D'ENVIRONNEMENT
# ==============================================================================

# Recherche du fichier .env
dotenv_path = find_dotenv()

# Si le fichier est trouvé, chargement des variables d'environnement
if dotenv_path:
    load_dotenv(dotenv_path)

# Sinon, recherche du fichier .env dans le dossier Exploration
else:
    fallback_env = Path(__file__).resolve().parent / "Exploration" / ".env"

    # Vérification de l'existence du fichier avant son chargement
    if fallback_env.exists():
        load_dotenv(fallback_env)

# Chemins vers les fichiers CSV
BAC_CSV_PATH = Path("data/staging/bac_silver.csv")
PCS_CSV_PATH = Path("data/staging/parcoursup_silver.csv")

# ==============================================================================
# FONCTION DE CHARGEMENT DES DONNÉES
# ==============================================================================

# Mise en cache des données pour éviter les chargements répétitifs
# et améliorer les performances du dashboard.
# Affichage d'un message pendant le chargement.

@st.cache_data(show_spinner="Chargement des données...")
def charger_donnees():
    if BAC_CSV_PATH.exists() and PCS_CSV_PATH.exists():
        df_bac = pd.read_csv(BAC_CSV_PATH, sep=";")
        df_pcs = pd.read_csv(PCS_CSV_PATH, sep=";")
        mode = "CSV locaux (data/staging)"
    else:
        import snowflake.connector
        # Connexion à Snowflake pour récupérer les données
        # lorsque les fichiers CSV locaux sont indisponibles.
        # Authentification sécurisée grâce au token stocké
        # dans les variables d'environnement.

        sf_account = os.getenv("SNOWFLAKE_ACCOUNT")
        sf_user = os.getenv("SNOWFLAKE_USER") or os.getenv("user")
        sf_token = os.getenv("SNOWFLAKE_TOKEN")
        if not sf_account or not sf_user or not sf_token:
            raise ValueError(
                "Variables d'environnement Snowflake manquantes "
                "(SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_TOKEN)."
            )

        conn = snowflake.connector.connect(
            account=sf_account,
            user=sf_user,
            authenticator="PROGRAMMATIC_ACCESS_TOKEN",
            token=sf_token,
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE", "PARCOURSUP"),
            database=os.getenv("SNOWFLAKE_DATABASE", "PCS_DATA"),
            schema=os.getenv("SNOWFLAKE_SCHEMA", "STAGING"),
            enable_server_session_keep_alive_auto_detection=False,
        )
        try:
            cur = conn.cursor()
            cur.execute("USE SCHEMA PCS_DATA.STAGING")
            cur.execute("SELECT * FROM resultats_bac")
            df_bac = cur.fetch_pandas_all()
            df_bac.columns = [c.lower() for c in df_bac.columns]

             # Récupération des données Parcoursup
            # Regroupement des informations des différentes tables
            # à partir de la table principale localisation.
            # Utilisation de LEFT JOIN pour conserver toutes les formations.
            # Jointures sur le code de formation et l'année de session.
            cur.execute(
                """
                SELECT
                    l.*,
                    f.lib_for_voe_ins, f.capa_fin,
                    e.g_ea_lib_vx, e.contrat_etab,
                    eg.voe_tot, eg.voe_tot_f,
                    epp.nb_voe_pp, epp.nb_voe_pp_bg, epp.nb_voe_pp_bt, epp.nb_voe_pp_bp,
                    epp.nb_voe_pp_bg_brs, epp.nb_voe_pp_bt_brs, epp.nb_voe_pp_bp_brs,
                    epc.nb_voe_pc, epc.nb_voe_pc_bg, epc.nb_voe_pc_bt, epc.nb_voe_pc_bp, epc.nb_cla_pc,
                    ce.nb_cla_pp, ce.nb_cla_pp_bg, ce.nb_cla_pp_bt, ce.nb_cla_pp_bp,
                    ce.nb_cla_pp_bg_brs, ce.nb_cla_pp_bt_brs, ce.nb_cla_pp_bp_brs,
                    p.prop_tot_bg, p.prop_tot_bt, p.prop_tot_bp, p.prop_tot_at, p.pct_acc_debutpp,
                    a.acc_pp, a.acc_pc, a.acc_neobac, a.acc_bg, a.acc_bt, a.acc_bp, a.pct_f
                FROM localisation l
                LEFT JOIN formation f ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
                LEFT JOIN etablissement e ON l.cod_aff_form = e.cod_aff_form AND l.session = e.session
                LEFT JOIN effectif_general eg ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
                LEFT JOIN effectif_phase_principale epp ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
                LEFT JOIN effectif_phase_complementaire epc ON l.cod_aff_form = epc.cod_aff_form AND l.session = epc.session
                LEFT JOIN classement_etablissement ce ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
                LEFT JOIN proposition p ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
                LEFT JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
                """
            )
            df_pcs = cur.fetch_pandas_all()
            df_pcs.columns = [c.lower() for c in df_pcs.columns]
            mode = "Snowflake (PCS_DATA.STAGING)"
        finally:
            cur.close()
            conn.close()

    # Standardisation commune (issue de votre code initial)
    df_bac["source"] = "Bac"
    df_pcs["source"] = "Parcoursup"
    df_bac["academie"] = df_bac["libelle_academie"]
    df_pcs["academie"] = df_pcs["acad_mies"]

# ==========================================================================
# CRÉATION DES COLONNES CALCULÉES PARCOURSUP
# ==========================================================================
    # Calcul du nombre total d'admis :
    # phase principale + phase complémentaire.
    # Remplacement des valeurs manquantes par 0 pour le calcul.

    df_pcs["admis_total"] = df_pcs["acc_pp"].fillna(0) + df_pcs["acc_pc"].fillna(0)

    # Calcul du nombre total de propositions d'admission
    # pour toutes les catégories de candidats.
    # Remplacement des valeurs manquantes par 0 pour le calcul.
    df_pcs["propositions_totales"] = (
        df_pcs["prop_tot_bg"].fillna(0)
        + df_pcs["prop_tot_bt"].fillna(0)
        + df_pcs["prop_tot_bp"].fillna(0)
        + df_pcs["prop_tot_at"].fillna(0)
    )
    if "contrat_etab" in df_pcs.columns:
        df_pcs["secteur"] = np.where(
            df_pcs["contrat_etab"].fillna("").str.lower().str.contains("public"),
            "Public",
            "Privé",
        )

    return df_bac, df_pcs, mode

# ==============================================================================
# FILTRAGE COMMUN DES DONNÉES
# ==============================================================================

def appliquer_filtres(df, annee, academie):
    # Limitation des données au périmètre du projet
    out = df[df["academie"].isin(["Lille", "Amiens"]) & df["session"].isin([2024, 2025])].copy()
        # Filtrage selon l'année sélectionnée par l'utilisateur
    if annee != "Toutes les années":
        out = out[out["session"] == annee]
        # Filtrage selon l'académie sélectionnée par l'utilisateur
    if academie != "Toutes les académies":
        out = out[out["academie"] == academie]
        # Retour du DataFrame après application des filtres
    return out

# ==============================================================================
# CHARTE GRAPHIQUE - PIGEON IRISÉ
# ==============================================================================

# Association d'une couleur à chaque académie
# Permet de conserver les mêmes couleurs sur toutes les pages du dashboard.
#
# Pour réutiliser ce dictionnaire dans une page Streamlit :
# from utils import COULEURS_ACADEMIES
#
# Dans un graphique Plotly, utiliser les paramètres :
# color="academie"
# color_discrete_map=COULEURS_ACADEMIES

COULEURS_ACADEMIES = {
    "Lille": "#206C75",
    "Amiens": "#9474B4",
}
# Association d'une couleur à chaque année
COULEURS_ANNEES = {
    "2024": "#454B56",
    "2025": "#C34E83"
}

# Association d'une couleur à chaque voie du baccalauréat
COULEURS_VOIES = {
    "Général": "#456BA8",
    "Technologique": "#C58B45",
    "Professionnel": "#398F83"
}

