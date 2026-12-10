"""Tableau de bord Bac & Parcoursup (Lille & Amiens — 2024-2025)

Lancement : streamlit run app.py
"""

import os
from pathlib import Path
import sys
from dotenv import load_dotenv, find_dotenv
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from auth import render_sidebar_user, require_authentication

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
    fallback_env = PROJECT_ROOT / "3 - Exploration" / ".env"
    if fallback_env.exists():
        load_dotenv(fallback_env)

# ==============================================================================
# AUTHENTIFICATION
# ==============================================================================
if not require_authentication(
    app_title="Tableau de bord Bac & Parcoursup",
    subtitle="Connectez-vous avec un compte autorisé pour accéder aux données.",
):
    st.stop()


# ==============================================================================
# CHARGEMENT DES DONNÉES (CSV SILVER LOCAUX OU FALLBACK SNOWFLAKE)
# ==============================================================================
BAC_CSV_PATH = PROJECT_ROOT / "1 - Data's" / "staging" / "bac_silver.csv"
PCS_CSV_PATH = PROJECT_ROOT / "1 - Data's" / "staging" / "parcoursup_silver.csv"


@st.cache_data(show_spinner="Chargement des données...")
def charger_donnees():
    if BAC_CSV_PATH.exists() and PCS_CSV_PATH.exists():
        df_bac = pd.read_csv(BAC_CSV_PATH, sep=";")
        df_pcs = pd.read_csv(PCS_CSV_PATH, sep=";")
        mode = "CSV locaux (1 - Data's/staging)"
    else:
        import snowflake.connector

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

    # Colonnes calculées utiles sur Parcoursup
    df_pcs["admis_total"] = df_pcs["acc_pp"].fillna(0) + df_pcs["acc_pc"].fillna(0)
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


df_bac_raw, df_pcs_raw, source_mode = charger_donnees()


# ==============================================================================
# BARRE LATÉRALE : NAVIGATION, FILTRES & EXPORT CSV
# ==============================================================================
st.sidebar.title("🎓 Bac & Parcoursup")
st.sidebar.caption(f"Source : {source_mode}")
render_sidebar_user()

page = st.sidebar.radio(
    "Navigation",
    [
        "1. Vue d'ensemble & Capacités",
        "2. Voies, Séries & Accès au Supérieur",
        "3. Sélectivité, Tensions & Public/Privé",
        "4. Équité : Genre, Boursiers & Statuts",
        "5. Explorateur CSV & Export",
    ],
)

st.sidebar.divider()
st.sidebar.subheader("Filtres globaux")

annee = st.sidebar.selectbox(
    "Année à afficher :",
    options=["Toutes les années", 2024, 2025],
)

academie = st.sidebar.selectbox(
    "Académie à afficher :",
    options=["Toutes les académies", "Amiens", "Lille"],
)


def appliquer_filtres(df: pd.DataFrame) -> pd.DataFrame:
    out = df[df["academie"].isin(["Lille", "Amiens"]) & df["session"].isin([2024, 2025])].copy()
    if annee != "Toutes les années":
        out = out[out["session"] == annee]
    if academie != "Toutes les académies":
        out = out[out["academie"] == academie]
    return out


df_bac = appliquer_filtres(df_bac_raw)
df_pcs = appliquer_filtres(df_pcs_raw)

# Bloc d'export CSV dans la sidebar (synchronisé avec vos filtres)
st.sidebar.divider()
st.sidebar.subheader("Export rapide")
choix_export = st.sidebar.selectbox(
    "Jeu de données à exporter :",
    options=["Bac", "Parcoursup"],
)
df_export = (df_bac if choix_export == "Bac" else df_pcs).dropna(axis=1, how="all")
csv_bytes = df_export.to_csv(index=False, sep=";").encode("utf-8")

st.sidebar.download_button(
    label=f"📥 Télécharger {choix_export} ({len(df_export)} lignes)",
    data=csv_bytes,
    file_name=f"export_{choix_export.lower()}_{academie}_{annee}.csv".replace(" ", "_"),
    mime="text/csv",
)


# ==============================================================================
# PAGE 1 : VUE D'ENSEMBLE & CAPACITÉS
# ==============================================================================
if page == "1. Vue d'ensemble & Capacités":
    st.title("📊 Vue d'ensemble : Résultats du Bac vs Offre Parcoursup")
    st.markdown(
        f"**Périmètre actif :** {academie} • {annee}"
    )

    inscrits_bac = int(df_bac["nb_inscrits"].sum())
    presents_bac = int(df_bac["nb_presents"].sum())
    admis_bac = int(df_bac["nb_admis_totaux"].sum())
    taux_reussite = round(admis_bac * 100 / presents_bac, 2) if presents_bac else 0

    capa_pcs = int(df_pcs["capa_fin"].sum())
    voeux_pcs = int(df_pcs["voe_tot"].sum())
    admis_pcs = int(df_pcs["admis_total"].sum())
    pression = round(voeux_pcs / capa_pcs, 2) if capa_pcs else 0
    remplissage = round(admis_pcs * 100 / capa_pcs, 2) if capa_pcs else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Bacheliers admis", f"{admis_bac:,}".replace(",", " "), f"Réussite : {taux_reussite} %")
    c2.metric("Places Parcoursup", f"{capa_pcs:,}".replace(",", " "), f"Ratio places/bac : {round(capa_pcs / admis_bac, 2) if admis_bac else 0}")
    c3.metric("Vœux formulés", f"{voeux_pcs:,}".replace(",", " "), f"{pression} vœux / place")
    c4.metric("Taux de remplissage", f"{remplissage} %", f"{admis_pcs:,}".replace(",", " ") + " admis")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Bacheliers admis vs Capacités & Néo-bacheliers admis")
        g_bac = df_bac.groupby(["academie", "session"], as_index=False)["nb_admis_totaux"].sum()
        g_pcs = df_pcs.groupby(["academie", "session"], as_index=False)[["capa_fin", "acc_neobac"]].sum()
        df_comp = pd.merge(g_bac, g_pcs, on=["academie", "session"])
        df_comp["label"] = df_comp["academie"] + " (" + df_comp["session"].astype(str) + ")"

        df_melt = df_comp.melt(
            id_vars="label",
            value_vars=["nb_admis_totaux", "capa_fin", "acc_neobac"],
            var_name="Indicateur",
            value_name="Effectif",
        )
        df_melt["Indicateur"] = df_melt["Indicateur"].map(
            {
                "nb_admis_totaux": "Bacheliers admis",
                "capa_fin": "Places Parcoursup",
                "acc_neobac": "Néo-bacheliers admis PCS",
            }
        )
        fig = px.bar(df_melt, x="label", y="Effectif", color="Indicateur", barmode="group", text_auto=".2s")
        fig.update_layout(xaxis_title="", yaxis_title="Effectif", legend_title="")
        st.plotly_chart(fig, width="stretch")

    with col2:
        st.subheader("Ancrage local & Remplissage Parcoursup (%)")
        g_loc = df_pcs.groupby(["academie", "session"], as_index=False)[["acc_aca_orig", "acc_neobac", "admis_total", "capa_fin"]].sum()
        g_loc["pct_meme_acad"] = (g_loc["acc_aca_orig"] * 100 / g_loc["acc_neobac"]).round(2)
        g_loc["taux_remplissage_pct"] = (g_loc["admis_total"] * 100 / g_loc["capa_fin"]).round(2)
        g_loc["label"] = g_loc["academie"] + " (" + g_loc["session"].astype(str) + ")"

        fig2 = px.bar(
            g_loc,
            x="label",
            y=["pct_meme_acad", "taux_remplissage_pct"],
            barmode="group",
            text_auto=True,
            labels={"value": "Pourcentage (%)", "label": "", "variable": ""},
        )
        fig2.for_each_trace(
            lambda t: t.update(
                name="Admis issus de la même académie (%)"
                if t.name == "pct_meme_acad"
                else "Taux de remplissage global (%)"
            )
        )
        st.plotly_chart(fig2, width="stretch")


# ==============================================================================
# PAGE 2 : VOIES, SÉRIES & ACCÈS AU SUPÉRIEUR
# ==============================================================================
elif page == "2. Voies, Séries & Accès au Supérieur":
    st.title("🛤️ Voies, Séries & Continuité vers l'Enseignement Supérieur")

    # Agrégation Bac par voie
    g_voie = df_bac.groupby(["academie", "voie"], as_index=False)[["nb_inscrits", "nb_presents", "nb_admis_totaux"]].sum()
    g_voie["taux_reussite_pct"] = (g_voie["nb_admis_totaux"] * 100 / g_voie["nb_presents"]).round(2)

    # Agrégation Parcoursup par type de bac
    pcs_voies = pd.DataFrame(
        {
            "type_bac": ["Général", "Technologique", "Professionnel"],
            "voeux": [
                (df_pcs["nb_voe_pp_bg"].fillna(0) + df_pcs["nb_voe_pc_bg"].fillna(0)).sum(),
                (df_pcs["nb_voe_pp_bt"].fillna(0) + df_pcs["nb_voe_pc_bt"].fillna(0)).sum(),
                (df_pcs["nb_voe_pp_bp"].fillna(0) + df_pcs["nb_voe_pc_bp"].fillna(0)).sum(),
            ],
            "propositions": [
                df_pcs["prop_tot_bg"].fillna(0).sum(),
                df_pcs["prop_tot_bt"].fillna(0).sum(),
                df_pcs["prop_tot_bp"].fillna(0).sum(),
            ],
            "admis_neobac": [
                df_pcs["acc_bg"].fillna(0).sum(),
                df_pcs["acc_bt"].fillna(0).sum(),
                df_pcs["acc_bp"].fillna(0).sum(),
            ],
        }
    )
    pcs_voies["taux_proposition_pct"] = (pcs_voies["propositions"] * 100 / pcs_voies["voeux"]).round(2)

    col1, col2 = st.columns(2)
    with col1:
        fig_reussite = px.bar(
            g_voie,
            x="voie",
            y="taux_reussite_pct",
            color="academie",
            barmode="group",
            text_auto=True,
            title="Taux de réussite au Bac par voie (%)",
            labels={"taux_reussite_pct": "Réussite (%)", "voie": "Voie"},
        )
        st.plotly_chart(fig_reussite, width="stretch")

    with col2:
        fig_prop = px.bar(
            pcs_voies,
            x="type_bac",
            y="taux_proposition_pct",
            color="type_bac",
            text_auto=True,
            title="Taux de proposition Parcoursup par type de bac (%)",
            labels={"taux_proposition_pct": "Taux de proposition (%)", "type_bac": "Type de bac"},
        )
        fig_prop.update_layout(showlegend=False)
        st.plotly_chart(fig_prop, width="stretch")

    st.subheader("Déséquilibre entre bacheliers produits et néo-bacheliers admis sur Parcoursup")
    bac_part = df_bac.groupby("voie", as_index=False)["nb_admis_totaux"].sum().rename(columns={"voie": "type_bac"})
    bac_part["part_bac_pct"] = (bac_part["nb_admis_totaux"] * 100 / bac_part["nb_admis_totaux"].sum()).round(2)
    pcs_voies["part_pcs_pct"] = (pcs_voies["admis_neobac"] * 100 / pcs_voies["admis_neobac"].sum()).round(2)

    df_shift = pd.merge(bac_part, pcs_voies, on="type_bac")
    df_shift["ecart_pts"] = (df_shift["part_pcs_pct"] - df_shift["part_bac_pct"]).round(2)

    c1, c2 = st.columns([3, 2])
    with c1:
        fig_shift = go.Figure(
            data=[
                go.Bar(name="Part parmi les bacheliers (%)", x=df_shift["type_bac"], y=df_shift["part_bac_pct"], text=df_shift["part_bac_pct"], textposition="auto"),
                go.Bar(name="Part parmi les admis Parcoursup (%)", x=df_shift["type_bac"], y=df_shift["part_pcs_pct"], text=df_shift["part_pcs_pct"], textposition="auto"),
            ]
        )
        fig_shift.update_layout(barmode="group", yaxis_title="Part (%)")
        st.plotly_chart(fig_shift, width="stretch")

    with c2:
        st.dataframe(
            df_shift[["type_bac", "nb_admis_totaux", "part_bac_pct", "admis_neobac", "part_pcs_pct", "ecart_pts"]],
            width="stretch",
            hide_index=True,
        )

    st.divider()
    col_s, col_f = st.columns(2)
    with col_s:
        st.subheader("Réussite & Effectifs par série")
        g_ser = df_bac.groupby("serie", as_index=False)[["nb_inscrits", "nb_presents", "nb_admis_totaux"]].sum()
        g_ser["taux_reussite_pct"] = (g_ser["nb_admis_totaux"] * 100 / g_ser["nb_presents"]).round(2)
        g_ser = g_ser.sort_values("nb_inscrits", ascending=True)
        fig_ser = px.bar(
            g_ser,
            x="nb_inscrits",
            y="serie",
            orientation="h",
            color="taux_reussite_pct",
            color_continuous_scale="Tealgrn",
            text="taux_reussite_pct",
            labels={"nb_inscrits": "Candidats inscrits", "serie": "", "taux_reussite_pct": "Réussite (%)"},
        )
        st.plotly_chart(fig_ser, width="stretch")

    with col_f:
        st.subheader("Top 10 formations demandées selon le Bac")
        bac_choice = st.selectbox(
            "Type de baccalauréat",
            ["nb_voe_pp_bg", "nb_voe_pp_bt", "nb_voe_pp_bp"],
            format_func=lambda x: {"nb_voe_pp_bg": "Bac Général", "nb_voe_pp_bt": "Bac Technologique", "nb_voe_pp_bp": "Bac Professionnel"}[x],
        )
        top_form = (
            df_pcs.groupby("lib_for_voe_ins", as_index=False)[[bac_choice]]
            .sum()
            .sort_values(bac_choice, ascending=False)
            .head(10)
        )
        st.dataframe(top_form, width="stretch", hide_index=True)


# ==============================================================================
# PAGE 3 : SÉLECTIVITÉ, TENSIONS & PUBLIC / PRIVÉ
# ==============================================================================
elif page == "3. Sélectivité, Tensions & Public/Privé":
    st.title("🎯 Processus d'Admission, Tensions & Public vs Privé")

    st.subheader("1. Entonnoir du processus d'admission")
    voeux = df_pcs["voe_tot"].sum()
    classes_pp = df_pcs["nb_cla_pp"].sum()
    propositions = df_pcs["propositions_totales"].sum()
    admis_pp = df_pcs["acc_pp"].sum()
    admis_pc = df_pcs["acc_pc"].sum()
    admis_tot = admis_pp + admis_pc

    c1, c2 = st.columns([3, 2])
    with c1:
        fig_f = go.Figure(
            go.Funnel(
                y=["Vœux formulés", "Classés en phase principale", "Propositions reçues", "Admis (PP + PC)"],
                x=[voeux, classes_pp, propositions, admis_tot],
                textinfo="value+percent initial",
            )
        )
        st.plotly_chart(fig_f, width="stretch")

    with c2:
        st.metric("Admissions Phase Principale", f"{int(admis_pp):,}".replace(",", " "), f"{round(admis_pp * 100 / admis_tot, 2) if admis_tot else 0} % des admis")
        st.metric("Admissions Phase Complémentaire", f"{int(admis_pc):,}".replace(",", " "), f"{round(admis_pc * 100 / admis_tot, 2) if admis_tot else 0} % des admis")

    st.divider()
    st.subheader("2. Cartographie des tensions & formations paradoxales (capacité ≥ 15)")
    df_t = df_pcs[df_pcs["capa_fin"] >= 15].copy()
    df_t["ratio_voeux_place"] = (df_t["voe_tot"] / df_t["capa_fin"]).round(2)
    df_t["taux_classes_pp_pct"] = (df_t["nb_cla_pp"] * 100 / df_t["nb_voe_pp"].replace(0, np.nan)).round(2)
    df_t["taux_remplissage_pct"] = (df_t["admis_total"] * 100 / df_t["capa_fin"]).round(2)
    df_t["part_admis_pc_pct"] = (df_t["acc_pc"] * 100 / df_t["admis_total"].replace(0, np.nan)).round(2)

    cols_show = ["academie", "session", "g_ea_lib_vx", "secteur", "lib_for_voe_ins", "capa_fin", "voe_tot", "ratio_voeux_place", "taux_remplissage_pct"]

    tab1, tab2, tab3 = st.tabs(
        [
            "🔥 Top formations les plus sollicitées",
            "⚠️ Formations paradoxales (forte demande, sous-remplies)",
            "🛟 Plus dépendantes de la Phase Complémentaire",
        ]
    )
    with tab1:
        st.dataframe(df_t.sort_values("ratio_voeux_place", ascending=False)[cols_show].head(15), width="stretch", hide_index=True)

    with tab2:
        paradox = df_t[(df_t["ratio_voeux_place"] >= 5.0) & (df_t["taux_remplissage_pct"] < 80.0)].sort_values("ratio_voeux_place", ascending=False)
        st.caption(f"**{len(paradox)} formations-sessions** ont ≥ 5 vœux/place mais un remplissage < 80 %.")
        st.dataframe(
            paradox[["academie", "session", "g_ea_lib_vx", "secteur", "lib_for_voe_ins", "capa_fin", "ratio_voeux_place", "taux_classes_pp_pct", "taux_remplissage_pct"]].head(20),
            width="stretch",
            hide_index=True,
        )

    with tab3:
        dep_pc = df_t[df_t["admis_total"] >= 20].sort_values("part_admis_pc_pct", ascending=False)
        st.dataframe(
            dep_pc[["academie", "session", "g_ea_lib_vx", "lib_for_voe_ins", "capa_fin", "taux_remplissage_pct", "part_admis_pc_pct"]].head(15),
            width="stretch",
            hide_index=True,
        )

    st.divider()
    st.subheader("3. Public vs Privé à filières comparables")
    g_sec = df_pcs[df_pcs["capa_fin"] > 0].groupby(["academie", "lib_for_voe_ins", "secteur"], as_index=False)[["capa_fin", "voe_tot", "admis_total"]].sum()
    g_sec["pression"] = (g_sec["voe_tot"] / g_sec["capa_fin"]).round(2)
    g_sec["remplissage_pct"] = (g_sec["admis_total"] * 100 / g_sec["capa_fin"]).round(2)

    pub = g_sec[g_sec["secteur"] == "Public"]
    prv = g_sec[g_sec["secteur"] == "Privé"]
    df_pp = pd.merge(pub, prv, on=["academie", "lib_for_voe_ins"], suffixes=("_public", "_prive"))

    if not df_pp.empty:
        c1, c2 = st.columns(2)
        with c1:
            fig_pp = px.scatter(
                df_pp,
                x="pression_public",
                y="pression_prive",
                size="capa_fin_public",
                color="academie",
                hover_name="lib_for_voe_ins",
                title="Pression (vœux/place) : Public vs Privé",
                labels={"pression_public": "Vœux / place (Public)", "pression_prive": "Vœux / place (Privé)"},
            )
            max_v = max(df_pp["pression_public"].max(), df_pp["pression_prive"].max())
            fig_pp.add_shape(type="line", x0=0, y0=0, x1=max_v, y1=max_v, line=dict(dash="dash", color="gray"))
            st.plotly_chart(fig_pp, width="stretch")
        with c2:
            st.dataframe(
                df_pp[["academie", "lib_for_voe_ins", "capa_fin_public", "pression_public", "remplissage_pct_public", "capa_fin_prive", "pression_prive", "remplissage_pct_prive"]].head(15),
                width="stretch",
                hide_index=True,
            )


# ==============================================================================
# PAGE 4 : ÉQUITÉ (GENRE, BOURSIERS, STATUTS)
# ==============================================================================
elif page == "4. Équité : Genre, Boursiers & Statuts":
    st.title("⚖️ Disparités de Genre, Statut Boursier & Profils de Candidats")

    st.subheader("1. Filles vs Garçons : Réussite par voie au Bac & Parité sur Parcoursup")
    col1, col2 = st.columns(2)
    with col1:
        g_gb = df_bac.groupby(["voie", "sexe"], as_index=False)[["nb_admis_totaux", "nb_presents"]].sum()
        g_gb["taux_reussite_pct"] = (g_gb["nb_admis_totaux"] * 100 / g_gb["nb_presents"]).round(2)
        fig_gb = px.bar(
            g_gb,
            x="voie",
            y="taux_reussite_pct",
            color="sexe",
            barmode="group",
            text_auto=True,
            title="Taux de réussite au Bac par voie et sexe (%)",
            labels={"taux_reussite_pct": "Réussite (%)", "voie": "Voie"},
        )
        st.plotly_chart(fig_gb, width="stretch")

    with col2:
        g_gp = df_pcs.groupby(["academie", "session"], as_index=False).apply(
            lambda x: pd.Series(
                {
                    "pct_filles_voeux": round(x["voe_tot_f"].sum() * 100 / x["voe_tot"].sum(), 2),
                    "pct_filles_admises": round((x["admis_total"] * x["pct_f"]).sum() / x["admis_total"].sum(), 2),
                }
            ),
            include_groups=False,
        )
        g_gp["label"] = g_gp["academie"] + " (" + g_gp["session"].astype(str) + ")"
        g_gp_m = g_gp.melt(id_vars="label", value_vars=["pct_filles_voeux", "pct_filles_admises"], var_name="Indicateur", value_name="Part (%)")
        g_gp_m["Indicateur"] = g_gp_m["Indicateur"].map(
            {"pct_filles_voeux": "Part des filles dans les vœux (%)", "pct_filles_admises": "Part des filles parmi les admis (%)"}
        )
        fig_gp = px.bar(g_gp_m, x="label", y="Part (%)", color="Indicateur", barmode="group", text_auto=True, title="Parcoursup : Filles dans les vœux vs admis")
        fig_gp.update_yaxes(range=[45, 62])
        st.plotly_chart(fig_gp, width="stretch")

    st.divider()
    st.subheader("2. Taux de classement en phase principale : Boursiers vs Non-boursiers")
    # Exclusion anomalie 25331 (session 2024)
    df_brs_clean = df_pcs[~((df_pcs["cod_aff_form"].astype(str) == "25331") & (df_pcs["session"] == 2024))]

    def taux(num, den):
        return round(num.sum() * 100 / den.sum(), 2) if den.sum() else 0

    df_brs_chart = pd.DataFrame(
        {
            "Type de bac": ["Général", "Général", "Technologique", "Technologique", "Professionnel", "Professionnel"],
            "Statut": ["Boursiers", "Non-boursiers"] * 3,
            "Taux de classement (%)": [
                taux(df_brs_clean["nb_cla_pp_bg_brs"], df_brs_clean["nb_voe_pp_bg_brs"]),
                taux(df_brs_clean["nb_cla_pp_bg"] - df_brs_clean["nb_cla_pp_bg_brs"], df_brs_clean["nb_voe_pp_bg"] - df_brs_clean["nb_voe_pp_bg_brs"]),
                taux(df_brs_clean["nb_cla_pp_bt_brs"], df_brs_clean["nb_voe_pp_bt_brs"]),
                taux(df_brs_clean["nb_cla_pp_bt"] - df_brs_clean["nb_cla_pp_bt_brs"], df_brs_clean["nb_voe_pp_bt"] - df_brs_clean["nb_voe_pp_bt_brs"]),
                taux(df_brs_clean["nb_cla_pp_bp_brs"], df_brs_clean["nb_voe_pp_bp_brs"]),
                taux(df_brs_clean["nb_cla_pp_bp"] - df_brs_clean["nb_cla_pp_bp_brs"], df_brs_clean["nb_voe_pp_bp"] - df_brs_clean["nb_voe_pp_bp_brs"]),
            ],
        }
    )
    fig_brs = px.bar(df_brs_chart, x="Type de bac", y="Taux de classement (%)", color="Statut", barmode="group", text_auto=True)
    st.plotly_chart(fig_brs, width="stretch")

    st.divider()
    st.subheader("3. Réussite & Absentéisme selon le statut des candidats au Bac")
    g_stat = df_bac.groupby("statut_candidat", as_index=False)[["nb_inscrits", "nb_presents", "nb_admis_totaux"]].sum()
    g_stat["taux_reussite_pct"] = (g_stat["nb_admis_totaux"] * 100 / g_stat["nb_presents"]).round(2)
    g_stat["taux_absenteisme_pct"] = ((g_stat["nb_inscrits"] - g_stat["nb_presents"]) * 100 / g_stat["nb_inscrits"]).round(2)
    st.dataframe(g_stat.sort_values("nb_inscrits", ascending=False), width="stretch", hide_index=True)


# ==============================================================================
# PAGE 5 : EXPLORATEUR CSV & EXPORT (VOTRE MODULE INITIAL)
# ==============================================================================
elif page == "5. Explorateur CSV & Export":
    st.title("🗂️ Explorateur de données brutes (Silver)")

    choix = st.radio(
        "Jeu de données à afficher :",
        options=["Bac", "Parcoursup"],
        horizontal=True,
    )

    df_view = (df_bac if choix == "Bac" else df_pcs).dropna(axis=1, how="all")

    c1, c2, c3 = st.columns([1, 1, 2])
    c1.metric("Nombre de lignes sélectionnées", f"{len(df_view):,}".replace(",", " "))
    c2.metric("Nombre de colonnes", len(df_view.columns))

    recherche = c3.text_input("Filtrer par mot-clé (ex. Infirmier, STI2D, Lille...) :", "")
    if recherche:
        mask = df_view.astype(str).apply(lambda col: col.str.contains(recherche, case=False, na=False)).any(axis=1)
        df_view = df_view[mask]

    csv = df_view.to_csv(index=False, sep=";").encode("utf-8")
    st.download_button(
        label="📥 Télécharger la sélection filtrée (CSV)",
        data=csv,
        file_name=f"export_{choix.lower()}_filtre.csv",
        mime="text/csv",
    )

    st.dataframe(df_view, width="stretch")