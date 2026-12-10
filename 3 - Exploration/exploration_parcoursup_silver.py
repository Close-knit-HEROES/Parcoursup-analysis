import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# 1. Configuration de la page (toujours en premier)
st.set_page_config(
    page_title="Dashboard Parcoursup - Hauts-de-France",
    page_icon="🎓",
    layout="wide"
)

# 2. Définition de la fonction de chargement
@st.cache_data
def load_data(file_path):
    df = pd.read_csv(file_path, sep=None, engine="python")
    df.columns = [col.lstrip('\ufeff') for col in df.columns]
    
    # Création d'indicateurs métiers calculés
    df["total_admis"] = df["acc_pp"] + df["acc_pc"]
    df["taux_remplissage"] = (df["total_admis"] / df["capa_fin"].replace(0, pd.NA)) * 100
    df["ratio_tension"] = df["voe_tot"] / df["capa_fin"].replace(0, pd.NA)
    df["pct_voeux_f"] = (df["voe_tot_f"] / df["voe_tot"].replace(0, pd.NA)) * 100
    
    # Part de vœux boursiers en phase principale
    voeux_brs_pp = df["nb_voe_pp_bg_brs"] + df["nb_voe_pp_bt_brs"] + df["nb_voe_pp_bp_brs"]
    df["pct_voeux_brs_pp"] = (voeux_brs_pp / df["nb_voe_pp"].replace(0, pd.NA)) * 100
    
    return df

# 3. Résolution du chemin vers 1 - Data's/staging/parcoursup_silver.csv
BASE_DIR = Path(__file__).resolve().parent
csv_path = (BASE_DIR / "../1 - Data's/staging/parcoursup_silver.csv").resolve()

if not csv_path.exists():
    st.error(f"Fichier introuvable à l'adresse : {csv_path}")
    st.stop()

# 4. Appel unique avec le bon chemin
df = load_data(csv_path)

# --- BARRE LATÉRALE : FILTRES ---
st.sidebar.header("🔍 Filtres d'analyse")

sessions = sorted(df["session"].unique())
selected_session = st.sidebar.multiselect("Session", sessions, default=sessions)

departements = sorted(df["dep_lib"].unique())
selected_dep = st.sidebar.multiselect("Département", departements, default=departements)

contrats = sorted(df["contrat_etab"].unique())
selected_contrat = st.sidebar.multiselect("Type d'établissement", contrats, default=contrats)

search_form = st.sidebar.text_input("Rechercher une formation (ex: BTS, Infirmier, Licence)")

# Filtrage du DataFrame
mask = (
    df["session"].isin(selected_session) &
    df["dep_lib"].isin(selected_dep) &
    df["contrat_etab"].isin(selected_contrat)
)
if search_form:
    mask &= df["lib_for_voe_ins"].str.contains(search_form, case=False, na=False)

df_filtered = df[mask].copy()

# --- EN-TÊTE & KPIS ---
st.title("🎓 Analyse Métier Parcoursup — Hauts-de-France")
st.markdown("Exploration de l'attractivité, de la sélectivité et de l'ouverture sociale des formations.")

if df_filtered.empty:
    st.warning("Aucune donnée ne correspond aux filtres sélectionnés.")
    st.stop()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Formations", f"{len(df_filtered):,}".replace(",", " "))
col2.metric("Capacité totale", f"{int(df_filtered['capa_fin'].sum()):,}".replace(",", " "))
col3.metric("Vœux totaux", f"{int(df_filtered['voe_tot'].sum()):,}".replace(",", " "))
col4.metric("Tension moyenne", f"{df_filtered['ratio_tension'].mean():.1f} vœux/place")
col5.metric("Taux remplissage moyen", f"{df_filtered['taux_remplissage'].mean():.1f} %")

st.divider()

# --- ONGLETS D'ANALYSE MÉTIER ---
tab1, tab2, tab3, tab4 = st.tabs([
    "Attractivité & Tension",
    "Ouverture Sociale & Parité",
    "Efficacité & Mobilité",
    "Données Détaillées"
])

# ONGLET 1 : ATTRACTIVITÉ & TENSION
with tab1:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Top 10 des formations les plus en tension")
        top_tension = (
            df_filtered.groupby("lib_for_voe_ins", as_index=False)
            .agg(
                voe_tot=("voe_tot", "sum"),
                capa_fin=("capa_fin", "sum"),
                ratio_tension=("ratio_tension", "mean")
            )
            .query("capa_fin >= 20")
            .sort_values("ratio_tension", ascending=False)
            .head(10)
        )
        fig_tension = px.bar(
            top_tension,
            x="ratio_tension",
            y="lib_for_voe_ins",
            orientation="h",
            labels={"ratio_tension": "Vœux par place", "lib_for_voe_ins": ""},
            color="ratio_tension",
            color_continuous_scale="Blues"
        )
        fig_tension.update_layout(yaxis={'categoryorder': 'total ascending'}, showlegend=False)
        st.plotly_chart(fig_tension, width="stretch")

    with c2:
        st.subheader("Capacité vs Vœux par département")
        dep_summary = df_filtered.groupby(["dep_lib", "session"], as_index=False).agg(
            capa_fin=("capa_fin", "sum"),
            voe_tot=("voe_tot", "sum"),
            total_admis=("total_admis", "sum")
        )
        dep_summary["session"] = dep_summary["session"].astype(str)
        fig_dep = px.bar(
            dep_summary,
            x="dep_lib",
            y="voe_tot",
            color="session",
            barmode="group",
            labels={"dep_lib": "Département", "voe_tot": "Volume de vœux", "session": "Session"}
        )
        st.plotly_chart(fig_dep, width="stretch")

# ONGLET 2 : OUVERTURE SOCIALE & PARITÉ
with tab2:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Origine des admis par type d'établissement")
        orig_bac = df_filtered.groupby("contrat_etab", as_index=False)[
            ["part_acces_gen", "part_acces_tec", "part_acces_pro"]
        ].mean()
        orig_melted = orig_bac.melt(
            id_vars="contrat_etab",
            var_name="Filière",
            value_name="Pourcentage"
        )
        mapping_filiere = {
            "part_acces_gen": "Bac Général",
            "part_acces_tec": "Bac Technologique",
            "part_acces_pro": "Bac Professionnel"
        }
        orig_melted["Filière"] = orig_melted["Filière"].map(mapping_filiere)
        fig_bac = px.bar(
            orig_melted,
            x="contrat_etab",
            y="Pourcentage",
            color="Filière",
            labels={"contrat_etab": "Contrat", "Pourcentage": "% moyen d'admis"}
        )
        st.plotly_chart(fig_bac, width="stretch")

    with c2:
        st.subheader("Vœux boursiers (%) vs Admis boursiers (%)")
        fig_brs = px.scatter(
            df_filtered.dropna(subset=["pct_voeux_brs_pp", "pct_bours"]),
            x="pct_voeux_brs_pp",
            y="pct_bours",
            color="contrat_etab",
            hover_data=["g_ea_lib_vx", "lib_for_voe_ins"],
            labels={
                "pct_voeux_brs_pp": "% Boursiers dans les vœux (PP)",
                "pct_bours": "% Boursiers parmi les admis",
                "contrat_etab": "Contrat"
            },
            opacity=0.6
        )
        fig_brs.add_shape(type="line", x0=0, y0=0, x1=100, y1=100, line=dict(dash="dash", color="gray"))
        st.plotly_chart(fig_brs, width="stretch")

# ONGLET 3 : EFFICACITÉ & MOBILITÉ
with tab3:
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Dynamique d'acceptation au cours de la procédure")
        timing_df = df_filtered.groupby("contrat_etab", as_index=False)[
            ["pct_acc_debutpp", "pct_acc_datebac", "pct_acc_finpp"]
        ].mean().melt(id_vars="contrat_etab", var_name="Étape", value_name="Taux cumulé (%)")
        
        mapping_etape = {
            "pct_acc_debutpp": "1. Début Phase Principale",
            "pct_acc_datebac": "2. Résultats du Bac",
            "pct_acc_finpp": "3. Fin Phase Principale"
        }
        timing_df["Étape"] = timing_df["Étape"].map(mapping_etape)
        fig_time = px.line(
            timing_df,
            x="Étape",
            y="Taux cumulé (%)",
            color="contrat_etab",
            markers=True,
            labels={"contrat_etab": "Contrat"}
        )
        st.plotly_chart(fig_time, width="stretch")

    with c2:
        st.subheader("Ancrage local (% d'admis issus de l'académie)")
        fig_aca = px.box(
            df_filtered,
            x="dep_lib",
            y="pct_aca_orig",
            color="dep_lib",
            labels={"dep_lib": "Département", "pct_aca_orig": "% Admis de l'académie"}
        )
        fig_aca.update_layout(showlegend=False)
        st.plotly_chart(fig_aca, width="stretch")

# ONGLET 4 : EXPLORATEUR DE DONNÉES
with tab4:
    st.subheader("Tableau récapitulatif des formations filtrées")
    cols_to_show = [
        "session", "dep_lib", "ville_etab", "g_ea_lib_vx", "contrat_etab",
        "lib_for_voe_ins", "capa_fin", "voe_tot", "total_admis",
        "ratio_tension", "taux_remplissage", "pct_bours", "pct_f"
    ]
    st.dataframe(
        df_filtered[cols_to_show].sort_values("voe_tot", ascending=False),
        width="stretch"
    )