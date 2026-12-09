# ============================================================
# PAGE 4 - COMPARAISON DES ACADÉMIES
# ============================================================

# Importation des bibliothèques
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Importation des couleurs communes
from utils import COULEURS_ACADEMIES, COULEURS_ANNEES

# ============================================================
# RÉCUPÉRATION DES DONNÉES
# ============================================================

# Utilisation des données non filtrées par académie
# afin de conserver Lille et Amiens pour la comparaison
df_pcs = st.session_state["df_pcs"].copy()

annee = st.session_state["annee"]

# Harmonisation des noms des académies
df_pcs["academie"] = (
    df_pcs["acad_mies"].str.strip().str.title()
)

df_pcs["session"] = df_pcs["session"].astype(str)

# ============================================================
# PRÉSENTATION DE LA PAGE
# ============================================================

st.title("Comparaison des académies")

st.markdown(
    "Comparaison des académies de Lille et d'Amiens "
    "en matière de capacités d'accueil, de demande, "
    "de tension et de propositions d'admission."
)

st.info(
    "Cette page conserve les deux académies afin de "
    "permettre leur comparaison. Le filtre global "
    "par académie n'est pas appliqué ici."
)

st.divider()

# ============================================================
# FILTRES
# ============================================================

# Application du filtre année
if str(annee) in ["2024", "2025"]:
    df_pcs = df_pcs[df_pcs["session"] == str(annee)]

# Conservation des deux académies étudiées
df_pcs = df_pcs[
    df_pcs["academie"].isin(["Lille", "Amiens"])
].copy()

# Filtre spécifique par formation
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
# CALCUL DES PROPOSITIONS D'ADMISSION
# ============================================================

# Addition des propositions par type de baccalauréat
# Les boursiers sont déjà inclus dans les effectifs totaux
df_pcs["nb_propositions"] = (
    df_pcs["prop_tot_bg"]
    + df_pcs["prop_tot_bt"]
    + df_pcs["prop_tot_bp"]
    + df_pcs["prop_tot_at"]
)

# ============================================================
# CALCUL DES INDICATEURS PAR ACADÉMIE
# ============================================================

df_comparaison = df_pcs.groupby(
    ["session", "academie"]
)[
    ["capa_fin", "voe_tot", "nb_propositions"]
].sum().reset_index()

# Exclusion des capacités nulles ou égales à zéro
# uniquement pour le calcul de la tension
df_tension = df_pcs[
    df_pcs["capa_fin"] > 0
].copy()

df_tension_academie = df_tension.groupby(
    ["session", "academie"]
)[
    ["capa_fin", "voe_tot"]
].sum().reset_index()

df_tension_academie["tension"] = (
    df_tension_academie["voe_tot"]
    / df_tension_academie["capa_fin"]
).round(2)

# Calcul du ratio propositions / vœux
df_comparaison["ratio_propositions"] = (
    df_comparaison["nb_propositions"]
    / df_comparaison["voe_tot"].replace(0, np.nan)
    * 100
).round(2)

# ============================================================
# AFFICHAGE DES INDICATEURS CLÉS
# ============================================================

st.subheader("Les chiffres clés par académie")

col_lille, col_amiens = st.columns(2)

for nom_academie, colonne in [
    ("Lille", col_lille),
    ("Amiens", col_amiens)
]:

    df_academie = df_pcs[
        df_pcs["academie"] == nom_academie
    ]

    df_academie_tension = df_academie[
        df_academie["capa_fin"] > 0
    ]

    nb_offres = len(df_academie)
    nb_places = df_academie["capa_fin"].sum()
    nb_voeux = df_academie["voe_tot"].sum()
    nb_propositions = df_academie["nb_propositions"].sum()

    capacite_tension = df_academie_tension["capa_fin"].sum()

    if capacite_tension > 0:
        tension = (
            df_academie_tension["voe_tot"].sum()
            / capacite_tension
        )
    else:
        tension = None

    if nb_voeux > 0:
        ratio = nb_propositions / nb_voeux * 100
    else:
        ratio = None

    with colonne:

        st.subheader(nom_academie)

        st.metric(
            "Offres de formation",
            f"{nb_offres:,}".replace(",", " ")
        )

        st.metric(
            "Places disponibles",
            f"{nb_places:,}".replace(",", " ")
        )

        st.metric(
            "Vœux formulés",
            f"{nb_voeux:,}".replace(",", " ")
        )

        st.metric(
            "Vœux par place",
            f"{tension:.2f}" if tension is not None else "N/A"
        )

        st.metric(
            "Ratio propositions / vœux",
            f"{ratio:.2f} %" if ratio is not None else "N/A"
        )

st.caption(
    "Les vœux ne représentent pas des candidats uniques. "
    "Le ratio propositions/vœux ne constitue pas "
    "une probabilité individuelle d'admission."
)

# ============================================================
# GRAPHIQUE 1 - CAPACITÉS D'ACCUEIL
# ============================================================

st.divider()
st.subheader("Capacités d'accueil par académie")

fig_capacite = px.bar(
    df_comparaison,
    x="session",
    y="capa_fin",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    text="capa_fin",
    labels={
        "session": "Année",
        "capa_fin": "Nombre de places",
        "academie": "Académie"
    }
)

fig_capacite.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

fig_capacite.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_capacite)

# Interprétation dynamique
df_capacite_totale = df_pcs.groupby(
    "academie"
)["capa_fin"].sum()

if len(df_capacite_totale) == 2:

    academie_max = df_capacite_totale.idxmax()
    capacite_max = df_capacite_totale.max()
    ecart = (
        df_capacite_totale.max()
        - df_capacite_totale.min()
    )

    st.markdown(
        f"L'académie de **{academie_max}** dispose "
        f"de la capacité d'accueil la plus élevée, "
        f"avec **{capacite_max:,.0f} places** et un "
        f"écart de **{ecart:,.0f} places** avec "
        f"l'autre académie."
        .replace(",", " ")
    )

# ============================================================
# GRAPHIQUE 2 - NOMBRE DE VŒUX
# ============================================================

st.divider()
st.subheader("Nombre de vœux par académie")

fig_voeux = px.bar(
    df_comparaison,
    x="session",
    y="voe_tot",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    text="voe_tot",
    labels={
        "session": "Année",
        "voe_tot": "Nombre de vœux",
        "academie": "Académie"
    }
)

fig_voeux.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

fig_voeux.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="inside"
)

st.plotly_chart(fig_voeux)

# Interprétation dynamique
df_voeux_totaux = df_pcs.groupby(
    "academie"
)["voe_tot"].sum()

if len(df_voeux_totaux) == 2:

    academie_max = df_voeux_totaux.idxmax()
    voeux_max = df_voeux_totaux.max()

    st.markdown(
        f"L'académie de **{academie_max}** concentre "
        f"le plus grand nombre de vœux, avec "
        f"**{voeux_max:,.0f} vœux** sur le périmètre "
        f"sélectionné."
        .replace(",", " ")
    )

# ============================================================
# GRAPHIQUE 3 - COMPARAISON DE LA TENSION
# ============================================================

st.divider()
st.subheader("Tension des formations par académie")

fig_tension = px.bar(
    df_tension_academie,
    x="session",
    y="tension",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    text="tension",
    labels={
        "session": "Année",
        "tension": "Nombre de vœux par place",
        "academie": "Académie"
    }
)

fig_tension.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6
)

fig_tension.update_traces(
    texttemplate="%{text:.2f}",
    textposition="inside"
)

st.plotly_chart(fig_tension)

# Interprétation dynamique
if not df_tension_academie.empty:

    tension_max = df_tension_academie.loc[
        df_tension_academie["tension"].idxmax()
    ]

    st.markdown(
        f"La tension la plus élevée est observée "
        f"dans l'académie de "
        f"**{tension_max['academie']}**, en "
        f"{tension_max['session']}, avec "
        f"**{tension_max['tension']:.2f} vœux par place**."
    )

st.caption(
    "La tension est calculée en divisant le nombre "
    "de vœux par la capacité d'accueil. Les offres "
    "sans capacité positive sont exclues."
)

# ============================================================
# GRAPHIQUE 4 - RATIO PROPOSITIONS / VŒUX
# ============================================================

st.divider()
st.subheader("Ratio propositions / vœux par académie")

fig_propositions = px.bar(
    df_comparaison,
    x="session",
    y="ratio_propositions",
    color="academie",
    barmode="group",
    color_discrete_map=COULEURS_ACADEMIES,
    text="ratio_propositions",
    labels={
        "session": "Année",
        "ratio_propositions": "Ratio propositions / vœux (%)",
        "academie": "Académie"
    }
)

fig_propositions.update_layout(
    bargap=0.35,
    bargroupgap=0.15,
    barcornerradius=6,
    yaxis_rangemode="tozero"
)

fig_propositions.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="inside"
)

st.plotly_chart(fig_propositions)

# Interprétation dynamique
df_ratio_valide = df_comparaison.dropna(
    subset=["ratio_propositions"]
)

if not df_ratio_valide.empty:

    ratio_max = df_ratio_valide.loc[
        df_ratio_valide["ratio_propositions"].idxmax()
    ]

    st.markdown(
        f"Le ratio propositions/vœux le plus élevé "
        f"est observé dans l'académie de "
        f"**{ratio_max['academie']}**, en "
        f"{ratio_max['session']}, avec "
        f"**{ratio_max['ratio_propositions']:.2f} %**."
    )

st.caption(
    "Ce ratio compare deux volumes agrégés. "
    "Il ne mesure pas les chances individuelles "
    "d'obtenir une proposition."
)

# ============================================================
# GRAPHIQUE 5 - COMPARAISON DES FORMATIONS COMMUNES
# ============================================================

st.divider()
st.subheader("Comparaison des formations de même intitulé")

df_formations = df_pcs.groupby(
    ["lib_for_voe_ins", "academie"]
)[
    ["voe_tot", "nb_propositions"]
].sum().reset_index()

df_formations["ratio_propositions"] = (
    df_formations["nb_propositions"]
    / df_formations["voe_tot"].replace(0, np.nan)
    * 100
)

# Transformation du tableau :
# une colonne pour Lille et une colonne pour Amiens
df_formations_communes = df_formations.pivot(
    index="lib_for_voe_ins",
    columns="academie",
    values="ratio_propositions"
).reset_index()

if {"Lille", "Amiens"}.issubset(
    df_formations_communes.columns
):

    df_formations_communes = (
        df_formations_communes.dropna(
            subset=["Lille", "Amiens"]
        ).copy()
    )

    if not df_formations_communes.empty:

        # Calcul de l'écart en points de pourcentage
        df_formations_communes["ecart"] = (
            df_formations_communes["Lille"]
            - df_formations_communes["Amiens"]
        ).round(2)

        df_formations_communes["ecart_absolu"] = (
            df_formations_communes["ecart"].abs()
        )

        nb_communes = len(df_formations_communes)

        nb_lille = (
            df_formations_communes["ecart"] > 0
        ).sum()

        nb_amiens = (
            df_formations_communes["ecart"] < 0
        ).sum()

        nb_egalite = (
            df_formations_communes["ecart"] == 0
        ).sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Intitulés comparables", nb_communes)
        col2.metric("Ratio supérieur à Lille", nb_lille)
        col3.metric("Ratio supérieur à Amiens", nb_amiens)
        col4.metric("Égalité", nb_egalite)

        # Sélection des dix écarts les plus importants
        df_top_ecarts = (
            df_formations_communes
            .nlargest(10, "ecart_absolu")
            .sort_values("ecart")
            .copy()
        )

        df_top_ecarts["academie"] = np.where(
            df_top_ecarts["ecart"] > 0,
            "Lille",
            np.where(
                df_top_ecarts["ecart"] < 0,
                "Amiens",
                "Égalité"
            )
        )

        fig_ecarts = px.bar(
            df_top_ecarts,
            x="ecart",
            y="lib_for_voe_ins",
            orientation="h",
            color="academie",
            color_discrete_map={
                **COULEURS_ACADEMIES,
                "Égalité": "#89919E"
            },
            text="ecart",
            hover_data=["Lille", "Amiens"],
            labels={
                "ecart": "Écart Lille - Amiens (points)",
                "lib_for_voe_ins": "Formation",
                "academie": "Ratio supérieur"
            }
        )

        fig_ecarts.update_layout(
            barmode="relative",
            bargap=0.35,
            barcornerradius=6,
            height=600
        )

        fig_ecarts.update_traces(
            texttemplate="%{text:+.2f}",
            textposition="auto"
        )

        fig_ecarts.add_vline(
            x=0,
            line_color="#89919E"
        )

        st.plotly_chart(fig_ecarts)

        st.markdown(
            f"Parmi les **{nb_communes} intitulés "
            f"comparables**, {nb_lille} présentent "
            f"un ratio supérieur à Lille, "
            f"{nb_amiens} un ratio supérieur à Amiens "
            f"et {nb_egalite} un ratio identique "
            f"à deux décimales près."
        )

    else:
        st.info(
            "Aucune formation commune avec un ratio "
            "calculable dans les deux académies."
        )

else:
    st.info(
        "La formation sélectionnée n'est pas proposée "
        "dans les deux académies sur ce périmètre."
    )

# ============================================================
# PRÉCISIONS MÉTHODOLOGIQUES
# ============================================================

st.divider()

st.caption(
    "Les formations sont comparées à partir de leur "
    "intitulé. Un intitulé identique ne garantit pas "
    "des conditions d'admission identiques. Les écarts "
    "observés peuvent notamment dépendre des capacités, "
    "des établissements et des profils des candidats. "
    "Les résultats ne permettent pas d'établir "
    "une relation de causalité."
)