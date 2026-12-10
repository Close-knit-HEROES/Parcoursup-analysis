
# ============================================================
# PAGE 4 - COMPARAISON DES ACADÉMIES
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from pathlib import Path
from utils import COULEURS_ACADEMIES, COULEURS_ANNEES


# ============================================================
# RÉCUPÉRATION DES DONNÉES
# ============================================================

# Conservation des deux académies pour la comparaison
df_pcs = st.session_state["df_pcs"].copy()

annee = st.session_state["annee"]

df_pcs["academie"] = (
    df_pcs["acad_mies"].str.strip().str.title()
)

df_pcs["session"] = df_pcs["session"].astype(str)


# ============================================================
# PRÉSENTATION DE LA PAGE
# ============================================================

image_academies = (
    Path(__file__).resolve().parents[1]
    / "6 - Images"
    / "academies.jpg"
)

if image_academies.is_file():
    st.image(str(image_academies), use_container_width=True)

st.title("Un territoire, deux réalités")

st.markdown(
    "Lille et Amiens : deux académies confrontées aux mêmes "
    "enjeux, mais à des dynamiques différentes. "
    "Explorons les capacités d'accueil, les choix des candidats "
    "et les différences d'accès à l'enseignement supérieur."
)

st.caption(
    "Académies de Lille et d'Amiens · Sessions 2024 et 2025"
)

st.info(
    "Cette page conserve volontairement les deux académies "
    "afin de permettre leur comparaison. "
    "Le filtre global par académie n'est pas appliqué ici."
)

st.divider()


# ============================================================
# FILTRES
# ============================================================

if str(annee) in ["2024", "2025"]:
    df_pcs = df_pcs[df_pcs["session"] == str(annee)]

df_pcs = df_pcs[
    df_pcs["academie"].isin(["Lille", "Amiens"])
].copy()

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

# Exclusion des capacités non positives pour la tension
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

df_comparaison["ratio_propositions"] = (
    df_comparaison["nb_propositions"]
    / df_comparaison["voe_tot"].replace(0, np.nan)
    * 100
).round(2)


# ============================================================
# FONCTIONS D'AFFICHAGE
# ============================================================

def format_nombre(valeur):
    return f"{valeur:,.0f}".replace(",", " ")


def format_decimal(valeur):
    if valeur is None or pd.isna(valeur):
        return "N/A"

    return f"{valeur:.2f}".replace(".", ",")


def carte_kpi(titre, valeur, icone, couleur):

    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CBD5DB;
            border-radius: 14px;
            padding: 18px;
            min-height: 145px;
            color: #203E48;
        ">
            <div style="font-size: 25px;">
                {icone}
            </div>

            <div style="
                font-size: 14px;
                font-weight: 500;
                min-height: 42px;
                margin-top: 8px;
            ">
                {titre}
            </div>

            <div style="
                font-size: 28px;
                font-weight: 700;
            ">
                {valeur}
            </div>
        </div>
    """)


def panneau_academie(nom, couleur, fond, indicateurs):

    lignes = ""

    for titre, valeur, icone in indicateurs:

        lignes += f"""
            <div style="
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 12px;
                padding: 16px 0;
                border-bottom: 1px solid #CBD5DB;
            ">
                <div style="
                    font-size: 15px;
                    color: #24343D;
                ">
                    {icone} {titre}
                </div>

                <div style="
                    font-size: 25px;
                    font-weight: 700;
                    color: {couleur};
                    white-space: nowrap;
                ">
                    {valeur}
                </div>
            </div>
        """

    st.html(f"""
        <div style="
            background-color: {fond};
            border: 1px solid #CBD5DB;
            border-radius: 16px;
            overflow: hidden;
        ">
            <div style="
                background-color: {couleur};
                color: white;
                padding: 20px;
                text-align: center;
                font-size: 28px;
                font-weight: 700;
            ">
                Académie de {nom}
            </div>

            <div style="padding: 10px 24px 24px;">
                {lignes}
            </div>
        </div>
    """)


# ============================================================
# INDICATEURS CLÉS PAR ACADÉMIE
# ============================================================

st.subheader("Lille et Amiens face à face")

st.markdown(
    "Deux territoires, cinq indicateurs pour comprendre "
    "leurs différences."
)

st.caption(
    "Les indicateurs évoluent selon l'année "
    "et la formation sélectionnées."
)

col_lille, col_amiens = st.columns(2)

for nom_academie, colonne, fond in [
    ("Lille", col_lille, "#E4ECEE"),
    ("Amiens", col_amiens, "#EDE8F2")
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

    ratio_affiche = (
        f"{format_decimal(ratio)} %"
        if ratio is not None
        else "N/A"
    )

    indicateurs = [
        (
            "Offres de formation",
            format_nombre(nb_offres),
            "📚"
        ),
        (
            "Places disponibles",
            format_nombre(nb_places),
            "🏛️"
        ),
        (
            "Vœux formulés",
            format_nombre(nb_voeux),
            "📋"
        ),
        (
            "Vœux par place",
            format_decimal(tension),
            "🎯"
        ),
        (
            "Ratio propositions / vœux",
            ratio_affiche,
            "✉️"
        )
    ]

    with colonne:

        panneau_academie(
            nom_academie,
            COULEURS_ACADEMIES[nom_academie],
            fond,
            indicateurs
        )

        if df_academie.empty:
            st.caption(
                "Aucune offre sur le périmètre sélectionné."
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

st.subheader("Où se concentrent les places ?")

st.markdown(
    "Commençons par observer les capacités d'accueil "
    "des formations dans les deux académies."
)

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

    if ecart == 0:

        st.info(
            "💡 **Ce qu'il faut retenir :** "
            "Les deux académies disposent de la même "
            "capacité d'accueil sur le périmètre sélectionné."
        )

    else:

        st.info(
            f"💡 **Ce qu'il faut retenir :** "
            f"L'académie de **{academie_max}** dispose "
            f"de la capacité d'accueil la plus élevée, "
            f"avec **{format_nombre(capacite_max)} places** "
            f"et un écart de **{format_nombre(ecart)} places** "
            f"avec l'autre académie."
        )


# ============================================================
# GRAPHIQUE 2 - NOMBRE DE VŒUX
# ============================================================

st.divider()

st.subheader("Quels territoires attirent le plus de vœux ?")

st.markdown(
    "Au-delà du nombre de places proposées, "
    "observons comment se répartissent les vœux "
    "formulés par les candidats."
)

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

    if df_voeux_totaux.nunique() == 1:

        st.info(
            "💡 **Ce qu'il faut retenir :** "
            "Les deux académies enregistrent le même "
            "nombre de vœux sur le périmètre sélectionné."
        )

    else:

        st.info(
            f"💡 **Ce qu'il faut retenir :** "
            f"L'académie de **{academie_max}** concentre "
            f"le plus grand nombre de vœux, avec "
            f"**{format_nombre(voeux_max)} vœux** "
            f"sur le périmètre sélectionné."
        )


# ============================================================
# GRAPHIQUE 3 - COMPARAISON DE LA TENSION
# ============================================================

st.divider()

st.subheader("Où la pression est-elle la plus forte ?")

st.markdown(
    "Disposer de davantage de places ne signifie pas "
    "nécessairement que la pression est moins importante. "
    "Comparons le nombre de vœux par place."
)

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
    barcornerradius=6,
    separators=", ",
    xaxis=dict(type="category"),
)

tensions_val = df_tension_academie["tension"].dropna()
if not tensions_val.empty:
    min_t = float(tensions_val.min())
    max_t = float(tensions_val.max())
    if min_t >= 11 and max_t <= 14:
        fig_tension.update_yaxes(range=[11, 14])
    else:
        fig_tension.update_yaxes(range=[max(0.0, min_t * 0.85), max_t * 1.08])

fig_tension.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

st.plotly_chart(fig_tension)
st.caption("Échelle verticale zoomée pour mieux visualiser les écarts de tension entre académies.")

# Interprétation dynamique
if not df_tension_academie.empty:

    tension_max = df_tension_academie.loc[
        df_tension_academie["tension"].idxmax()
    ]

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"La tension maximale observée est de "
        f"**{format_decimal(tension_max['tension'])} "
        f"vœux par place**, notamment dans l'académie de "
        f"**{tension_max['academie']}**, "
        f"en {tension_max['session']}."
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

st.subheader("Des propositions d'admission différentes ?")

st.markdown(
    "Après avoir étudié l'offre et la demande, "
    "comparons le volume de propositions d'admission "
    "rapporté au nombre de vœux formulés."
)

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
    separators=", ",
    xaxis=dict(type="category"),
)

ratios_valides = df_comparaison["ratio_propositions"].dropna()
if not ratios_valides.empty:
    min_r = float(ratios_valides.min())
    max_r = float(ratios_valides.max())
    if min_r >= 37 and max_r <= 42:
        fig_propositions.update_yaxes(range=[37, 42], ticksuffix=" %")
    else:
        fig_propositions.update_yaxes(
            range=[max(0.0, min_r - 3.0), min(100.0, max_r + 3.0)],
            ticksuffix=" %",
        )

fig_propositions.update_traces(
    texttemplate="%{text:.2f} %",
    textposition="inside"
)

st.plotly_chart(fig_propositions)
st.caption("Échelle verticale zoomée pour mieux visualiser les écarts entre académies et sessions.")

# Interprétation dynamique
df_ratio_valide = df_comparaison.dropna(
    subset=["ratio_propositions"]
)

if not df_ratio_valide.empty:

    ratio_max = df_ratio_valide.loc[
        df_ratio_valide["ratio_propositions"].idxmax()
    ]

    st.info(
        f"💡 **Ce qu'il faut retenir :** "
        f"Le ratio propositions/vœux maximal est de "
        f"**{format_decimal(ratio_max['ratio_propositions'])} %**, "
        f"notamment dans l'académie de "
        f"**{ratio_max['academie']}**, "
        f"en {ratio_max['session']}."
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

st.subheader("Même formation, mêmes perspectives ?")

st.markdown(
    "Allons plus loin en comparant les formations "
    "de même intitulé présentes dans les deux académies. "
    "Leurs ratios de propositions sont-ils similaires ?"
)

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

# Une colonne pour Lille et une colonne pour Amiens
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

        # Écart en points de pourcentage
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

        # Cartes KPI
        col1, col2, col3, col4 = st.columns(4)

        with col1:

            carte_kpi(
                "Intitulés comparables",
                format_nombre(nb_communes),
                "📚",
                "#E4E8ED"
            )

        with col2:

            carte_kpi(
                "Ratio supérieur à Lille",
                format_nombre(nb_lille),
                "📍",
                "#E4ECEE"
            )

        with col3:

            carte_kpi(
                "Ratio supérieur à Amiens",
                format_nombre(nb_amiens),
                "📍",
                "#EDE8F2"
            )

        with col4:

            carte_kpi(
                "Égalité",
                format_nombre(nb_egalite),
                "⚖️",
                "#E4ECE9"
            )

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

        st.info(
            f"💡 **Ce qu'il faut retenir :** "
            f"Parmi les **{nb_communes} intitulés comparables**, "
            f"**{nb_lille}** présentent un ratio supérieur "
            f"à Lille, **{nb_amiens}** un ratio supérieur "
            f"à Amiens et **{nb_egalite}** un ratio "
            f"identique à deux décimales près."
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

st.subheader("Comprendre les limites de la comparaison")

st.caption(
    "Les formations sont comparées à partir de leur "
    "intitulé. Un intitulé identique ne garantit pas "
    "des conditions d'admission identiques. Les écarts "
    "observés peuvent notamment dépendre des capacités, "
    "des établissements et des profils des candidats. "
    "Les résultats ne permettent pas d'établir "
    "une relation de causalité."
)
