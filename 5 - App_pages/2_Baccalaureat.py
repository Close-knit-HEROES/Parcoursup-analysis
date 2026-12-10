# ==============================================================================
# PAGE 2 - BACCALAURÉAT
# ==============================================================================

# Importation des bibliothèques
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
# Importation des couleurs communes
from utils import COULEURS_ACADEMIES, COULEURS_ANNEES, COULEURS_VOIES

# ==============================================================================
# RÉCUPÉRATION DES DONNÉES ET DES FILTRES
# ==============================================================================

df_bac = st.session_state["df_bac_filtre"].copy()

annee = st.session_state["annee"]
academie = st.session_state["academie"]

# ==============================================================================
# PRÉSENTATION DE LA PAGE
# ==============================================================================

from pathlib import Path

chemin_image = (
    Path(__file__).resolve().parents[1]
    / "6 - Images"
    / "baccalaureat.jpg"
)

col_texte, col_image = st.columns([1, 1])

with col_texte:
    st.caption("01 — LE POINT DE DÉPART")

    st.title("Le Bac, première étape vers l'avenir")

    st.markdown(
        "Comprendre la réussite des élèves, "
        "les différences entre les voies du baccalauréat "
        "et les dynamiques de notre territoire."
    )

    st.caption("Académies de Lille et d'Amiens · 2024–2025")

with col_image:
    if chemin_image.exists():
        st.image(
            str(chemin_image),
            use_container_width=True
        )
        st.caption("Illustration générée par IA")

st.divider()
# ==============================================================================
# FILTRE SPÉCIFIQUE - VOIE DU BACCALAURÉAT
# ==============================================================================

voies=df_bac["voie"].unique()
options_voies = ["Toutes les voies"] + list(voies)
voie_selectionnee = st.selectbox("voie du baccalauréat",options_voies)
if voie_selectionnee!= "Toutes les voies" :
    df_bac = df_bac[df_bac["voie"] == voie_selectionnee]
    

# ==============================================================================
# CALCUL DES INDICATEURS (KPI)
# ==============================================================================
nb_inscrits = df_bac["nb_inscrits"].sum()
nb_presents = df_bac["nb_presents"].sum()
nb_admis = df_bac["nb_admis_totaux"].sum()
if nb_presents>0:
    taux_reussite = round(nb_admis / nb_presents * 100, 2)
else :
    taux_reussite=None
# ==============================================================================
# AFFICHAGE DES INDICATEURS (KPI)
# ==============================================================================

st.subheader("La réussite scolaire en chiffres")

def carte_kpi(titre, valeur, icone, couleur):
    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #D0D5DC;
            border-radius: 14px;
            padding: 20px;
            min-height: 180px;
            color: #203E48;
        ">
            <div style="font-size: 30px;">
                {icone}
            </div>
            <div style="
                font-size: 14px;
                font-weight: 600;
                margin-top: 15px;
                min-height: 42px;
            ">
                {titre}
            </div>
            <div style="
                font-size: 26px;
                font-weight: 700;
            ">
                {valeur}
            </div>
        </div>
    """)

col1, col2, col3, col4 = st.columns(4)

with col1:
    carte_kpi(
        "Candidats inscrits",
        f"{nb_inscrits:,}".replace(",", " "),
        "📝",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Candidats présents",
        f"{nb_presents:,}".replace(",", " "),
        "👥",
        "#E4ECEE"
    )

with col3:
    carte_kpi(
        "Diplômés",
        f"{nb_admis:,}".replace(",", " "),
        "🎓",
        "#E4ECE9"
    )

with col4:
    carte_kpi(
        "Taux de réussite",
        f"{taux_reussite:.2f} %".replace(".", ",")
        if taux_reussite is not None else "N/A",
        "🎯",
        "#E4E8ED"
    )

# ==============================================================================
# GRAPHIQUE 1 - ÉVOLUTION DES EFFECTIFS
# ==============================================================================

st.divider()
st.subheader("Évolution des effectifs du baccalauréat")

df_evolution = df_bac.groupby("session")[
    ["nb_inscrits", "nb_presents", "nb_admis_totaux", "nb_refuses_totaux"]
].sum().reset_index()

df_evolution = df_evolution.rename(columns={
    "nb_inscrits":"Inscrits",
    "nb_presents":"Présents",
    "nb_admis_totaux":"Diplômés",
    "nb_refuses_totaux":"Refusés"
    })
df_evolution=df_evolution.melt(
    id_vars="session",
    var_name="indicateur",
    value_name="effectif"
)
# Conversion des années en texte
df_evolution["session"] = df_evolution["session"].astype(str)

# Création du graphique en barres groupées
fig_evolution = px.bar(
    df_evolution,
    x="indicateur",
    y="effectif",
    color="session",
    barmode="group",
    color_discrete_map=COULEURS_ANNEES,
    labels={
        "indicateur": "Indicateurs",
        "effectif": "Nombre de candidats",
        "session": "Année"
    }
)

# Affichage du graphique dans Streamlit
fig_evolution.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)
st.subheader("Du candidat au diplômé")

st.markdown(
    "De l'inscription aux résultats, découvrons "
    "les grandes étapes du baccalauréat."
)

st.plotly_chart(fig_evolution)

st.info(
    f"💡 **Ce qu'il faut retenir :** "
    f"Sur le périmètre sélectionné, "
    f"{nb_inscrits:,} candidats sont inscrits au baccalauréat "
    f"et {nb_admis:,} obtiennent leur diplôme."
    .replace(",", " ")
)
# ==============================================================================
# GRAPHIQUE 2 - TAUX DE RÉUSSITE PAR ACADÉMIE
# ==============================================================================

st.divider()
st.subheader("Lille et Amiens : deux territoires, quels résultats ?")

st.markdown(
    "La réussite au baccalauréat est-elle la même "
    "dans les deux académies de notre région ?"
)
df_reussite_academie = df_bac.groupby(["session", "academie"])[
    ["nb_presents", "nb_admis_totaux"]
].sum().reset_index()

df_reussite_academie["taux_reussite"] = (
    df_reussite_academie["nb_admis_totaux"]
    / df_reussite_academie["nb_presents"].replace(0, np.nan)
    * 100
).round(2)

fig_reussite_academie = px.bar(
df_reussite_academie,
x="session",
y='taux_reussite',
color="academie",
barmode="group",
color_discrete_map=COULEURS_ACADEMIES,
text="taux_reussite",
labels= {"session":"Année",
        "taux_reussite":"Taux de réussite (%)",
        "academie":"Académie"
         }
)
# Affichage du graphique dans Streamlit
fig_reussite_academie.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6,
    separators=", ",
    xaxis=dict(type="category"),
)
taux_valides = df_reussite_academie["taux_reussite"].dropna()
if not taux_valides.empty:
    min_tb = float(taux_valides.min())
    max_tb = float(taux_valides.max())
    if min_tb >= 88 and max_tb <= 91.5:
        fig_reussite_academie.update_yaxes(range=[88, 91.5], ticksuffix=" %")
    else:
        y_min_bac = max(0.0, float(np.floor((min_tb - 4) / 5) * 5))
        y_max_bac = min(100.0, float(np.ceil((max_tb + 2) / 5) * 5))
        fig_reussite_academie.update_yaxes(range=[y_min_bac, y_max_bac], ticksuffix=" %")
else:
    fig_reussite_academie.update_yaxes(range=[0, 100], ticksuffix=" %")

fig_reussite_academie.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="outside"
)
st.plotly_chart(fig_reussite_academie)
st.caption("Échelle verticale zoomée pour mieux visualiser les écarts entre académies et sessions.")
if not df_reussite_academie.dropna(subset=["taux_reussite"]).empty:
    meilleur_resultat = (
        df_reussite_academie
        .dropna(subset=["taux_reussite"])
        .sort_values("taux_reussite", ascending=False)
        .iloc[0]
    )

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"Sur le périmètre sélectionné, le taux de réussite "
        f"le plus élevé est observé dans l'académie de "
        f"**{meilleur_resultat['academie']}**, en "
        f"{meilleur_resultat['session']}, avec "
        f"**{meilleur_resultat['taux_reussite']:.2f} %**."
    )

# ==============================================================================
# GRAPHIQUE 3 - TAUX DE RÉUSSITE PAR VOIE
# ==============================================================================

st.divider()
st.subheader("Toutes les voies mènent-elles à la même réussite ?")

st.markdown(
    "Baccalauréat général, technologique ou professionnel : "
    "explorons les différences de réussite entre ces trois voies."
)
df_reussite_par_voie = df_bac.groupby(["session", "voie"])[
    ["nb_presents", "nb_admis_totaux"]
].sum().reset_index()

df_reussite_par_voie["taux_reussite"] = (
    df_reussite_par_voie["nb_admis_totaux"]
    / df_reussite_par_voie["nb_presents"].replace(0, np.nan)
    * 100
).round(2) 

# Conversion des années en chaînes de caractères
df_reussite_par_voie["session"] = df_reussite_par_voie["session"].astype(str)

# Création du graphique
fig_reussite_par_voie = px.bar(
    df_reussite_par_voie,
    x="taux_reussite",
    y="voie",
    orientation="h",
    color="session",
    barmode="group",
    color_discrete_map=COULEURS_ANNEES,
    text="taux_reussite",
    labels={
        "session": "Année",
        "taux_reussite": "Taux de réussite (%)",
        "voie": "Voie du baccalauréat"
    }
)
# Affichage du graphique dans Streamlit
fig_reussite_par_voie.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6,
    separators=", ",
)
voies_vals = df_reussite_par_voie["taux_reussite"].dropna()
if not voies_vals.empty:
    min_v = float(voies_vals.min())
    max_v = float(voies_vals.max())
    if min_v >= 81 and max_v <= 97.5:
        fig_reussite_par_voie.update_xaxes(range=[81, 97.5], ticksuffix=" %")
    else:
        fig_reussite_par_voie.update_xaxes(
            range=[max(0.0, min_v - 2.0), min(100.0, max_v + 2.0)],
            ticksuffix=" %",
        )
else:
    fig_reussite_par_voie.update_xaxes(range=[0, 100], ticksuffix=" %")

fig_reussite_par_voie.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="outside"
)
st.plotly_chart(fig_reussite_par_voie)
st.caption("Échelle horizontale zoomée pour mieux visualiser les écarts entre voies et sessions.")
if not df_reussite_par_voie.dropna(subset=["taux_reussite"]).empty:
    meilleure_voie = (
        df_reussite_par_voie
        .dropna(subset=["taux_reussite"])
        .sort_values("taux_reussite", ascending=False)
        .iloc[0]
    )

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"Sur le périmètre sélectionné, la voie "
        f"**{meilleure_voie['voie'].lower()}** présente "
        f"le taux de réussite le plus élevé, avec "
        f"**{meilleure_voie['taux_reussite']:.2f} %** "
        f"en {meilleure_voie['session']}."
    )
# ==============================================================================
# GRAPHIQUE 4 - RÉPARTITION DES DIPLÔMÉS PAR VOIE
# ==============================================================================

st.divider()
st.subheader("Le portrait de nos bacheliers")

st.markdown(
    "Comment les diplômés se répartissent-ils entre "
    "les voies générale, technologique et professionnelle ?"
)
df_repartition_diplomes = df_bac.groupby(["voie","session"])[
    ["nb_admis_totaux"]
].sum().reset_index()

df_repartition_diplomes["total_diplomes"] = (
    df_repartition_diplomes.groupby("session")["nb_admis_totaux"].transform("sum")
)
df_repartition_diplomes["part_diplomes"] = (
    df_repartition_diplomes["nb_admis_totaux"]
    / df_repartition_diplomes["total_diplomes"].replace(0, np.nan)
    * 100
).round(2)

# Conversion des années en chaînes de caractères
df_repartition_diplomes["session"] = (
    df_repartition_diplomes["session"].astype(str)
)

# Création du graphique
fig_repartition_diplomes = px.bar(
    df_repartition_diplomes,
    x="session",
    y="part_diplomes",
    orientation="v",
    color="voie",
    barmode="stack",
    color_discrete_map=COULEURS_VOIES,
    text="part_diplomes",
    labels={
        "session": "Année",
        "part_diplomes": "Part des diplômés (%)",
        "voie": "Voie du baccalauréat"
    }
)

# Personnalisation du graphique
fig_repartition_diplomes.update_layout(
    bargap=0.45,
    barcornerradius=6,
    yaxis_range=[0, 100]
)

# Affichage des pourcentages
fig_repartition_diplomes.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="inside"
)

# Affichage du graphique dans Streamlit
st.plotly_chart(fig_repartition_diplomes)
if not df_repartition_diplomes.dropna(subset=["part_diplomes"]).empty:
    voie_majoritaire = (
        df_repartition_diplomes
        .dropna(subset=["part_diplomes"])
        .sort_values("part_diplomes", ascending=False)
        .iloc[0]
    )

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"La part de diplômés la plus élevée sur le périmètre "
        f"sélectionné concerne la voie "
        f"**{voie_majoritaire['voie'].lower()}**, avec "
        f"**{voie_majoritaire['part_diplomes']:.2f} %** "
        f"en {voie_majoritaire['session']}."
    )
    st.divider()

st.caption(
    "Le taux de réussite est calculé en rapportant le nombre "
    "de diplômés au nombre de candidats présents. "
    "La répartition des diplômés est calculée par année "
    "sur le périmètre sélectionné. "
    "Les résultats présentés sont descriptifs et ne permettent "
    "pas d'établir de relation de causalité."
)
