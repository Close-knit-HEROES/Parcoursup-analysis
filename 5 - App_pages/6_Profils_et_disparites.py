import streamlit as st
import pandas as pd
import plotly.express as px

from utils import COULEURS_ACADEMIES, COULEURS_ANNEES, COULEURS_VOIES


# ==============================================================================
# PARAMÈTRES GRAPHIQUES
# ==============================================================================

TYPES_BAC = ["Général", "Technologique", "Professionnel"]

SUFFIXES_BAC = {
    "Général": "bg",
    "Technologique": "bt",
    "Professionnel": "bp"
}

COULEURS_SEXE = {
    "Filles": "#9474B4",
    "Garçons": "#206C75"
}

COULEURS_BOURSIERS = {
    "Boursiers": "#9474B4",
    "Non-boursiers": "#206C75"
}

COULEURS_COMPARAISON = ["#9474B4", "#206C75"]


# ==============================================================================
# FONCTIONS UTILITAIRES
# ==============================================================================

def calculer_taux(numerateur, denominateur):
    if pd.notna(denominateur) and denominateur > 0:
        return numerateur / denominateur * 100
    return float("nan")


def formater_taux(valeur):
    return f"{valeur:.2f} %" if pd.notna(valeur) else "N/D"


def formater_ecart(valeur):
    return f"{valeur:+.2f} points" if pd.notna(valeur) else "N/D"


def configurer_graphique_taux(fig, titre_y, hauteur=350):
    fig.update_yaxes(
        range=[0, 100],
        ticksuffix="%"
    )

    fig.update_layout(
        height=hauteur,
        xaxis_title=None,
        yaxis_title=titre_y,
        legend_title_text=None,
        bargap=0.50,
        bargroupgap=0.15
    )

    fig.update_traces(
        texttemplate="%{y:.2f} %",
        textposition="outside",
        cliponaxis=False
    )

    return fig


def configurer_graphique_volumes(fig, maximum=None):
    fig.update_yaxes(autorange="reversed")

    fig.update_layout(
        height=500,
        xaxis_title="Nombre de vœux",
        yaxis_title=None,
        separators=", ",
        bargap=0.30
    )

    fig.update_traces(
        texttemplate="%{x:,.0f}",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_xaxes(tickformat=",.0f")

    if maximum is not None and pd.notna(maximum):
        fig.update_xaxes(
            range=[0, max(1, maximum * 1.15)]
        )

    return fig


def configurer_graphique_ecarts(fig, valeurs):
    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray"
    )

    fig.update_layout(
        height=300,
        showlegend=False,
        xaxis_title="Écart en points de pourcentage",
        yaxis_title=None,
        bargap=0.50
    )

    fig.update_traces(
        texttemplate="%{x:+.2f} pts",
        textposition="outside",
        cliponaxis=False
    )

    fig.update_yaxes(
        categoryorder="array",
        categoryarray=["Professionnel", "Technologique", "Général"]
    )

    maximum = valeurs.abs().max()

    if pd.notna(maximum):
        limite = max(1, maximum * 1.25)
        fig.update_xaxes(range=[-limite, limite])

    return fig


# ==============================================================================
# PRÉSENTATION DE LA PAGE
# ==============================================================================
from pathlib import Path

image_disparites = (
    Path(__file__).resolve().parents[1]
     / "6 - Images"
   / "disparites.png"
)

if image_disparites.is_file():
    st.image(str(image_disparites), use_container_width=True)
st.title("Des profils différents, les mêmes chances ?")

st.caption("Académies de Lille et d'Amiens · Sessions 2024 et 2025")
st.markdown("""
Cette page analyse les différences d'accès aux formations
sur Parcoursup selon le profil des candidats :
type de baccalauréat, sexe et statut de boursier.

L'objectif est d'identifier les disparités observées afin
d'orienter les actions d'accompagnement des candidats,
sans établir de lien de causalité.
""")
col1, col2, col3 = st.columns(3)

def carte_profil(colonne, icone, titre, valeur, couleur):
    colonne.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CBD5DB;
            border-radius: 16px;
            padding: 22px;
            min-height: 155px;
            color: #203E48;
        ">
            <div style="font-size: 30px;">{icone}</div>
            <div style="font-size: 15px; margin-top: 12px;">
                {titre}
            </div>
            <div style="font-size: 23px; font-weight: 700;
                        margin-top: 12px;">
                {valeur}
            </div>
        </div>
    """)

carte_profil(
    col1, "🎓", "Parcours scolaire",
    "Type de bac", "#EDE8F2"
)

carte_profil(
    col2, "👥", "Choix d'orientation",
    "Filles et garçons", "#E4ECEE"
)

carte_profil(
    col3, "⚖️", "Égalité des chances",
    "Statut de boursier", "#E4ECE9"
)

st.divider()


# ==============================================================================
# RÉCUPÉRATION DES DONNÉES FILTRÉES
# ==============================================================================

df_pcs = st.session_state["df_pcs_filtre"].copy()

if df_pcs.empty:
    st.info("Aucune donnée disponible pour les filtres sélectionnés.")
    st.stop()

st.divider()


# ==============================================================================
# 1. DISPARITÉS SELON LE TYPE DE BACCALAURÉAT
# ==============================================================================

st.header("Disparités selon le type de baccalauréat")

st.subheader("Taux de proposition par type de bac")


# ------------------------------------------------------------------------------
# 1.1 Taux de proposition
# ------------------------------------------------------------------------------

resultats_bac = []

for type_bac, suffixe in SUFFIXES_BAC.items():

    # Vœux cumulés des deux phases
    voeux = (
        df_pcs[f"nb_voe_pp_{suffixe}"] +
        df_pcs[f"nb_voe_pc_{suffixe}"]
    ).sum()

    propositions = df_pcs[f"prop_tot_{suffixe}"].sum()

    admis = df_pcs[f"acc_{suffixe}"].sum()

    taux = calculer_taux(propositions, voeux)

    resultats_bac.append({
        "Type de bac": type_bac,
        "Vœux": voeux,
        "Propositions": propositions,
        "Admis": admis,
        "Taux de proposition": taux
    })

df_taux_bac = pd.DataFrame(resultats_bac)

# Affichage des KPI
colonnes = st.columns(3)

for i, (_, ligne) in enumerate(df_taux_bac.iterrows()):

    colonnes[i].metric(
        label=f"Bac {ligne['Type de bac'].lower()}",
        value=formater_taux(ligne["Taux de proposition"])
    )

# Graphique
fig_taux_bac = px.bar(
    df_taux_bac,
    x="Type de bac",
    y="Taux de proposition",
    color="Type de bac",
    color_discrete_map=COULEURS_VOIES,
    category_orders={"Type de bac": TYPES_BAC},
    text_auto=".2f"
)

fig_taux_bac = configurer_graphique_taux(
    fig_taux_bac,
    "Taux de proposition"
)

fig_taux_bac.update_layout(showlegend=False)

taux_bac_valides = df_taux_bac["Taux de proposition"].dropna()
if not taux_bac_valides.empty:
    min_tb = float(taux_bac_valides.min())
    max_tb = float(taux_bac_valides.max())
    if min_tb >= 38 and max_tb <= 46:
        fig_taux_bac.update_yaxes(range=[38, 46], ticksuffix=" %")
    else:
        fig_taux_bac.update_yaxes(
            range=[max(0.0, min_tb - 2.0), min(100.0, max_tb + 2.0)],
            ticksuffix=" %",
        )

st.plotly_chart(fig_taux_bac, use_container_width=True)

st.caption(
    "Les taux sont calculés à partir des propositions et des vœux "
    "cumulés en phase principale et complémentaire. "
    "Ils ne représentent pas des probabilités individuelles d'admission. "
    "Échelle verticale zoomée pour mieux visualiser les écarts."
)


# ------------------------------------------------------------------------------
# 1.2 Répartition des vœux et des admis
# ------------------------------------------------------------------------------

st.subheader("Répartition des vœux et des admis par type de bac")

total_voeux_bac = df_taux_bac["Vœux"].sum()
total_admis_bac = df_taux_bac["Admis"].sum()

resultats_repartition = []

for _, ligne in df_taux_bac.iterrows():

    resultats_repartition.append({
        "Catégorie": "Vœux",
        "Type de bac": ligne["Type de bac"],
        "Part": calculer_taux(
            ligne["Vœux"],
            total_voeux_bac
        )
    })

    resultats_repartition.append({
        "Catégorie": "Admis",
        "Type de bac": ligne["Type de bac"],
        "Part": calculer_taux(
            ligne["Admis"],
            total_admis_bac
        )
    })

df_repartition_bac = pd.DataFrame(resultats_repartition)

fig_repartition_bac = px.bar(
    df_repartition_bac,
    x="Part",
    y="Catégorie",
    color="Type de bac",
    color_discrete_map=COULEURS_VOIES,
    category_orders={"Type de bac": TYPES_BAC},
    orientation="h",
    barmode="stack",
    text_auto=".2f"
)

fig_repartition_bac.update_xaxes(
    range=[0, 100],
    ticksuffix="%"
)

fig_repartition_bac.update_layout(
    height=300,
    xaxis_title="Répartition",
    yaxis_title=None,
    legend_title_text="Type de bac",
    bargap=0.40
)

fig_repartition_bac.update_traces(
    texttemplate="%{x:.2f} %",
    textposition="inside"
)

st.plotly_chart(
    fig_repartition_bac,
    use_container_width=True
)

st.caption(
    "La répartition concerne uniquement les baccalauréats "
    "généraux, technologiques et professionnels. "
    "Les vœux ne correspondent pas à des candidats uniques."
)


# ------------------------------------------------------------------------------
# 1.3 Formations les plus demandées par type de bac
# ------------------------------------------------------------------------------

st.subheader("Formations les plus demandées selon le type de bac")

type_bac = st.selectbox(
    "Sélectionner un type de baccalauréat",
    TYPES_BAC,
    key="top_formations_bac"
)

colonne_voeux = f"nb_voe_pp_{SUFFIXES_BAC[type_bac]}"

df_top_formations = (
    df_pcs.groupby(
        "lib_for_voe_ins",
        as_index=False
    )[colonne_voeux]
    .sum()
    .sort_values(colonne_voeux, ascending=False)
    .head(10)
)

df_top_formations = df_top_formations.rename(columns={
    "lib_for_voe_ins": "Formation",
    colonne_voeux: "Nombre de vœux"
})

fig_top_formations = px.bar(
    df_top_formations,
    x="Nombre de vœux",
    y="Formation",
    orientation="h",
    color_discrete_sequence=[COULEURS_VOIES[type_bac]],
    text_auto=True
)

fig_top_formations = configurer_graphique_volumes(
    fig_top_formations,
    df_top_formations["Nombre de vœux"].max()
)

st.plotly_chart(
    fig_top_formations,
    use_container_width=True
)

st.caption(
    "Les vœux concernent uniquement la phase principale. "
    "Les volumes dépendent notamment des effectifs de chaque type "
    "de bac et ne suffisent pas à mesurer les préférences des candidats."
)


# ------------------------------------------------------------------------------
# 1.4 Comparaison des taux à formations équivalentes
# ------------------------------------------------------------------------------

st.subheader("Comparaison des taux à formations équivalentes")

df_comparaison_bac = df_pcs.copy()

# Calcul des vœux cumulés avant regroupement
for suffixe in SUFFIXES_BAC.values():

    df_comparaison_bac[f"voeux_{suffixe}"] = (
        df_comparaison_bac[f"nb_voe_pp_{suffixe}"] +
        df_comparaison_bac[f"nb_voe_pc_{suffixe}"]
    )

df_comparaison_bac = df_comparaison_bac.groupby(
    "lib_for_voe_ins",
    as_index=False
)[[
    "voeux_bg",
    "voeux_bt",
    "voeux_bp",
    "prop_tot_bg",
    "prop_tot_bt",
    "prop_tot_bp"
]].sum()

# Seuil minimum de 30 vœux pour chaque type de bac
df_comparaison_bac = df_comparaison_bac[
    (df_comparaison_bac["voeux_bg"] >= 30) &
    (df_comparaison_bac["voeux_bt"] >= 30) &
    (df_comparaison_bac["voeux_bp"] >= 30)
].copy()

if not df_comparaison_bac.empty:

    formation_choisie = st.selectbox(
        "Sélectionner une formation",
        sorted(df_comparaison_bac["lib_for_voe_ins"].unique()),
        key="comparaison_formation_bac"
    )

    df_formation_choisie = df_comparaison_bac[
        df_comparaison_bac["lib_for_voe_ins"] == formation_choisie
    ].iloc[0]

    resultats_formation = []

    for type_bac, suffixe in SUFFIXES_BAC.items():

        resultats_formation.append({
            "Type de bac": type_bac,
            "Taux de proposition": calculer_taux(
                df_formation_choisie[f"prop_tot_{suffixe}"],
                df_formation_choisie[f"voeux_{suffixe}"]
            )
        })

    df_taux_formation = pd.DataFrame(resultats_formation)

    fig_comparaison_bac = px.bar(
        df_taux_formation,
        x="Type de bac",
        y="Taux de proposition",
        color="Type de bac",
        color_discrete_map=COULEURS_VOIES,
        category_orders={"Type de bac": TYPES_BAC},
        text_auto=".2f"
    )

    fig_comparaison_bac = configurer_graphique_taux(
        fig_comparaison_bac,
        "Taux de proposition"
    )

    fig_comparaison_bac.update_layout(showlegend=False)

    taux_form_valides = df_taux_formation["Taux de proposition"].dropna()
    if not taux_form_valides.empty:
        min_tf = float(taux_form_valides.min())
        max_tf = float(taux_form_valides.max())
        if min_tf >= 12 and max_tf <= 18:
            fig_comparaison_bac.update_yaxes(range=[12, 18], ticksuffix=" %")
        else:
            fig_comparaison_bac.update_yaxes(
                range=[max(0.0, min_tf - 2.0), min(100.0, max_tf + 3.0)],
                ticksuffix=" %",
            )

    st.plotly_chart(
        fig_comparaison_bac,
        use_container_width=True
    )

else:
    st.info(
        "Aucune formation ne respecte le seuil "
        "de 30 vœux par type de bac."
    )

st.caption(
    "Seules les formations comptant au moins 30 vœux par type "
    "de bac sont comparées. Un même intitulé ne correspond pas "
    "nécessairement au même établissement ni à la même année."
)


# ------------------------------------------------------------------------------
# 1.5 Évolution des taux selon l'académie et l'année
# ------------------------------------------------------------------------------

st.subheader("Évolution des taux de proposition")

resultats_evolution_bac = []

for (annee, academie), groupe in df_pcs.groupby(
    ["session", "academie"]
):

    for type_bac, suffixe in SUFFIXES_BAC.items():

        voeux = (
            groupe[f"nb_voe_pp_{suffixe}"] +
            groupe[f"nb_voe_pc_{suffixe}"]
        ).sum()

        propositions = groupe[f"prop_tot_{suffixe}"].sum()

        resultats_evolution_bac.append({
            "Année": str(annee),
            "Académie": academie,
            "Type de bac": type_bac,
            "Taux de proposition": calculer_taux(
                propositions,
                voeux
            )
        })

df_evolution_bac = pd.DataFrame(resultats_evolution_bac)

if not df_evolution_bac.empty:

    fig_evolution_bac = px.bar(
        df_evolution_bac,
        x="Année",
        y="Taux de proposition",
        color="Type de bac",
        color_discrete_map=COULEURS_VOIES,
        category_orders={"Type de bac": TYPES_BAC},
        facet_col="Académie",
        barmode="group",
        text_auto=".2f"
    )

    fig_evolution_bac = configurer_graphique_taux(
        fig_evolution_bac,
        "Taux de proposition",
        hauteur=400
    )

    fig_evolution_bac.update_xaxes(type="category")
    taux_ev_valides = df_evolution_bac["Taux de proposition"].dropna()
    if not taux_ev_valides.empty:
        min_ev = float(taux_ev_valides.min())
        max_ev = float(taux_ev_valides.max())
        if min_ev >= 36 and max_ev <= 50:
            fig_evolution_bac.update_yaxes(range=[36, 50], ticksuffix=" %")
        else:
            fig_evolution_bac.update_yaxes(
                range=[max(0.0, min_ev - 2.0), min(100.0, max_ev + 3.0)],
                ticksuffix=" %",
            )

    fig_evolution_bac.for_each_annotation(
        lambda a: a.update(text=a.text.split("=")[-1])
    )

    st.plotly_chart(
        fig_evolution_bac,
        use_container_width=True
    )

st.caption(
    "La comparaison tient compte des années et des académies "
    "sélectionnées dans les filtres globaux."
)


# ------------------------------------------------------------------------------
# 1.6 Constats métier
# ------------------------------------------------------------------------------

st.subheader("Constats métier")

df_taux_bac_valides = df_taux_bac.dropna(
    subset=["Taux de proposition"]
)

if len(df_taux_bac_valides) >= 2:

    ligne_max = df_taux_bac_valides.loc[
        df_taux_bac_valides["Taux de proposition"].idxmax()
    ]

    ligne_min = df_taux_bac_valides.loc[
        df_taux_bac_valides["Taux de proposition"].idxmin()
    ]

    taux_max = ligne_max["Taux de proposition"]
    taux_min = ligne_min["Taux de proposition"]

    ecart_bac = taux_max - taux_min

    st.markdown(f"""
    - Le bac **{ligne_max['Type de bac'].lower()}** présente
      le taux de proposition le plus élevé ({taux_max:.2f} %).
    - Le bac **{ligne_min['Type de bac'].lower()}** présente
      le taux de proposition le plus faible ({taux_min:.2f} %).
    - L'écart entre ces deux types de bac est de
      **{ecart_bac:.2f} points de pourcentage**.
    """)

st.info(
    "Ces différences peuvent orienter les actions d'accompagnement "
    "des candidats. Elles doivent cependant être interprétées en tenant "
    "compte des formations demandées et ne démontrent pas une préférence "
    "des établissements pour un type de baccalauréat."
)


# ==============================================================================
# 2. DIFFÉRENCES D'ORIENTATION SELON LE SEXE
# ==============================================================================

st.divider()

st.header("Différences d'orientation selon le sexe")


# ------------------------------------------------------------------------------
# 2.1 Répartition des vœux selon le sexe
# ------------------------------------------------------------------------------

st.subheader("Répartition des vœux selon le sexe")

# Conservation des lignes avec des effectifs exploitables
df_sexe = df_pcs.dropna(
    subset=["voe_tot", "voe_tot_f"]
).copy()

df_sexe = df_sexe[
    (df_sexe["voe_tot"] >= 0) &
    (df_sexe["voe_tot_f"] >= 0) &
    (df_sexe["voe_tot_f"] <= df_sexe["voe_tot"])
].copy()

total_voeux_sexe = df_sexe["voe_tot"].sum()
voeux_filles = df_sexe["voe_tot_f"].sum()

voeux_garcons = (
    df_sexe["voe_tot"] - df_sexe["voe_tot_f"]
).sum()

part_voeux_filles = calculer_taux(
    voeux_filles,
    total_voeux_sexe
)

part_voeux_garcons = calculer_taux(
    voeux_garcons,
    total_voeux_sexe
)

col1, col2 = st.columns(2)

col1.metric(
    "Part des vœux des filles",
    formater_taux(part_voeux_filles)
)

col2.metric(
    "Part des vœux des garçons",
    formater_taux(part_voeux_garcons)
)

df_voeux_sexe = df_sexe.groupby(
    "session",
    as_index=False
)[["voe_tot", "voe_tot_f"]].sum()

df_voeux_sexe = df_voeux_sexe[
    df_voeux_sexe["voe_tot"] > 0
].copy()

df_voeux_sexe["Filles"] = (
    df_voeux_sexe["voe_tot_f"] /
    df_voeux_sexe["voe_tot"] * 100
)

df_voeux_sexe["Garçons"] = (
    100 - df_voeux_sexe["Filles"]
)

fig_voeux_sexe = px.bar(
    df_voeux_sexe,
    x="session",
    y=["Filles", "Garçons"],
    barmode="stack",
    color_discrete_sequence=COULEURS_COMPARAISON,
    text_auto=".2f"
)

fig_voeux_sexe.update_xaxes(type="category")

fig_voeux_sexe.update_yaxes(
    range=[0, 100],
    ticksuffix="%"
)

fig_voeux_sexe.update_layout(
    height=350,
    xaxis_title=None,
    yaxis_title="Part des vœux",
    legend_title_text=None,
    bargap=0.50
)

fig_voeux_sexe.update_traces(
    texttemplate="%{y:.2f} %",
    textposition="inside"
)

st.plotly_chart(
    fig_voeux_sexe,
    use_container_width=True
)

st.caption(
    "Les pourcentages représentent la répartition des vœux "
    "et non celle des candidats uniques."
)


# ------------------------------------------------------------------------------
# 2.2 Formations les plus demandées selon le sexe
# ------------------------------------------------------------------------------

st.subheader("Formations les plus demandées selon le sexe")

df_orientation_sexe = df_sexe.groupby(
    "lib_for_voe_ins",
    as_index=False
)[["voe_tot", "voe_tot_f"]].sum()

df_orientation_sexe["voeux_garcons"] = (
    df_orientation_sexe["voe_tot"] -
    df_orientation_sexe["voe_tot_f"]
)

df_top_filles = df_orientation_sexe.sort_values(
    "voe_tot_f",
    ascending=False
).head(10)

df_top_garcons = df_orientation_sexe.sort_values(
    "voeux_garcons",
    ascending=False
).head(10)

max_voeux_sexe = max(
    df_top_filles["voe_tot_f"].max(),
    df_top_garcons["voeux_garcons"].max()
)

# Graphique des filles
fig_top_filles = px.bar(
    df_top_filles,
    x="voe_tot_f",
    y="lib_for_voe_ins",
    orientation="h",
    title="Top 10 des formations — Filles",
    color_discrete_sequence=[COULEURS_SEXE["Filles"]],
    text_auto=True
)

fig_top_filles = configurer_graphique_volumes(
    fig_top_filles,
    max_voeux_sexe
)

st.plotly_chart(
    fig_top_filles,
    use_container_width=True
)

# Graphique des garçons
fig_top_garcons = px.bar(
    df_top_garcons,
    x="voeux_garcons",
    y="lib_for_voe_ins",
    orientation="h",
    title="Top 10 des formations — Garçons",
    color_discrete_sequence=[COULEURS_SEXE["Garçons"]],
    text_auto=True
)

fig_top_garcons = configurer_graphique_volumes(
    fig_top_garcons,
    max_voeux_sexe
)

st.plotly_chart(
    fig_top_garcons,
    use_container_width=True
)

st.caption(
    "Les classements reposent sur les volumes de vœux. "
    "Les différences d'effectifs entre filles et garçons "
    "doivent être prises en compte dans leur interprétation."
)


# ------------------------------------------------------------------------------
# 2.3 Proportions de filles et de garçons par formation
# ------------------------------------------------------------------------------

st.subheader("Répartition des vœux selon le sexe par formation")

# Seuil minimum de 30 vœux au total
df_proportions_sexe = df_orientation_sexe[
    df_orientation_sexe["voe_tot"] >= 30
].copy()

if not df_proportions_sexe.empty:

    df_proportions_sexe["Filles"] = (
        df_proportions_sexe["voe_tot_f"] /
        df_proportions_sexe["voe_tot"] * 100
    )

    df_proportions_sexe["Garçons"] = (
        100 - df_proportions_sexe["Filles"]
    )

    formation_sexe = st.selectbox(
        "Sélectionner une formation",
        sorted(df_proportions_sexe["lib_for_voe_ins"].unique()),
        key="proportions_formation_sexe"
    )

    df_formation_sexe = df_sexe[
        df_sexe["lib_for_voe_ins"] == formation_sexe
    ].groupby(
        "session",
        as_index=False
    )[["voe_tot", "voe_tot_f"]].sum()

    df_formation_sexe = df_formation_sexe[
        df_formation_sexe["voe_tot"] >= 30
    ].copy()

    if not df_formation_sexe.empty:

        df_formation_sexe["Filles"] = (
            df_formation_sexe["voe_tot_f"] /
            df_formation_sexe["voe_tot"] * 100
        )

        df_formation_sexe["Garçons"] = (
            100 - df_formation_sexe["Filles"]
        )

        fig_formation_sexe = px.bar(
            df_formation_sexe,
            x="session",
            y=["Filles", "Garçons"],
            barmode="stack",
            color_discrete_sequence=COULEURS_COMPARAISON,
            text_auto=".2f"
        )

        fig_formation_sexe.update_xaxes(type="category")

        fig_formation_sexe.update_yaxes(
            range=[0, 100],
            ticksuffix="%"
        )

        fig_formation_sexe.update_layout(
            height=350,
            xaxis_title=None,
            yaxis_title="Part des vœux",
            legend_title_text=None,
            bargap=0.50
        )

        fig_formation_sexe.update_traces(
            texttemplate="%{y:.2f} %",
            textposition="inside"
        )

        st.plotly_chart(
            fig_formation_sexe,
            use_container_width=True
        )

    else:
        st.info(
            "Aucune année ne respecte le seuil de 30 vœux "
            "pour cette formation."
        )

else:
    st.info("Aucune formation ne respecte le seuil minimum.")

st.caption(
    "Seules les années comptant au moins 30 vœux pour la "
    "formation sélectionnée sont affichées. Les proportions "
    "décrivent la composition des vœux, et non une probabilité "
    "individuelle de choisir cette formation."
)


# ------------------------------------------------------------------------------
# 2.4 Comparaison des vœux et des admis selon le sexe
# ------------------------------------------------------------------------------

st.subheader("Comparaison des vœux et des admis selon le sexe")

df_sexe["total_admis_sexe"] = (
    df_sexe["acc_pp"] + df_sexe["acc_pc"]
)

# Vérification des pourcentages exploitables
masque_admis_valides = (
    df_sexe["pct_f"].between(0, 100) &
    df_sexe["total_admis_sexe"].notna() &
    (df_sexe["total_admis_sexe"] >= 0)
)

df_sexe["admis_valides"] = (
    df_sexe["total_admis_sexe"].where(
        masque_admis_valides
    )
)

# Estimation du nombre de filles parmi les admis
df_sexe["admis_filles_estimes"] = (
    df_sexe["admis_valides"] *
    df_sexe["pct_f"] / 100
)

df_admis_sexe = df_sexe.groupby(
    "session",
    as_index=False
)[[
    "voe_tot",
    "voe_tot_f",
    "admis_valides",
    "admis_filles_estimes"
]].sum()

df_admis_sexe["Part des filles parmi les vœux"] = (
    df_admis_sexe["voe_tot_f"] /
    df_admis_sexe["voe_tot"].where(
        df_admis_sexe["voe_tot"] > 0
    ) * 100
)

df_admis_sexe["Part des filles parmi les admis"] = (
    df_admis_sexe["admis_filles_estimes"] /
    df_admis_sexe["admis_valides"].where(
        df_admis_sexe["admis_valides"] > 0
    ) * 100
)

fig_admis_sexe = px.bar(
    df_admis_sexe,
    x="session",
    y=[
        "Part des filles parmi les vœux",
        "Part des filles parmi les admis"
    ],
    barmode="group",
    color_discrete_sequence=COULEURS_COMPARAISON,
    text_auto=".2f"
)

fig_admis_sexe.update_xaxes(type="category")

fig_admis_sexe = configurer_graphique_taux(
    fig_admis_sexe,
    "Part des filles"
)

sexe_vals = pd.concat([
    df_admis_sexe["Part des filles parmi les vœux"],
    df_admis_sexe["Part des filles parmi les admis"],
]).dropna()
if not sexe_vals.empty:
    min_sx = float(sexe_vals.min())
    max_sx = float(sexe_vals.max())
    if min_sx >= 54 and max_sx <= 58:
        fig_admis_sexe.update_yaxes(range=[54, 58], ticksuffix=" %")
    else:
        fig_admis_sexe.update_yaxes(
            range=[max(0.0, min_sx - 1.5), min(100.0, max_sx + 1.5)],
            ticksuffix=" %",
        )

st.plotly_chart(
    fig_admis_sexe,
    use_container_width=True
)

st.caption(
    "La part des filles parmi les admis est calculée à partir "
    "d'une moyenne pondérée par les effectifs admis. "
    "Les pourcentages sources peuvent être arrondis. "
    "Cette comparaison ne constitue pas un taux individuel d'admission."
)


# ------------------------------------------------------------------------------
# 2.5 Écarts de représentation
# ------------------------------------------------------------------------------

df_admis_sexe["Écart"] = (
    df_admis_sexe["Part des filles parmi les admis"] -
    df_admis_sexe["Part des filles parmi les vœux"]
)

st.markdown("**Écart de représentation des filles**")

colonnes = st.columns(max(1, len(df_admis_sexe)))

for i, (_, ligne) in enumerate(df_admis_sexe.iterrows()):

    colonnes[i].metric(
        label=f"Année {int(ligne['session'])}",
        value=formater_ecart(ligne["Écart"])
    )


# ------------------------------------------------------------------------------
# 2.6 Écarts selon l'académie et l'année
# ------------------------------------------------------------------------------

st.subheader("Écarts de représentation selon l'académie")

df_ecarts_sexe_academie = df_sexe.groupby(
    ["session", "academie"],
    as_index=False
)[[
    "voe_tot",
    "voe_tot_f",
    "admis_valides",
    "admis_filles_estimes"
]].sum()

df_ecarts_sexe_academie["Part des filles parmi les vœux"] = (
    df_ecarts_sexe_academie["voe_tot_f"] /
    df_ecarts_sexe_academie["voe_tot"].where(
        df_ecarts_sexe_academie["voe_tot"] > 0
    ) * 100
)

df_ecarts_sexe_academie["Part des filles parmi les admis"] = (
    df_ecarts_sexe_academie["admis_filles_estimes"] /
    df_ecarts_sexe_academie["admis_valides"].where(
        df_ecarts_sexe_academie["admis_valides"] > 0
    ) * 100
)

df_ecarts_sexe_academie["Écart"] = (
    df_ecarts_sexe_academie["Part des filles parmi les admis"] -
    df_ecarts_sexe_academie["Part des filles parmi les vœux"]
)

fig_ecarts_sexe_academie = px.bar(
    df_ecarts_sexe_academie,
    x="session",
    y="Écart",
    color="academie",
    color_discrete_map=COULEURS_ACADEMIES,
    barmode="group",
    text_auto=".2f"
)

fig_ecarts_sexe_academie.update_xaxes(type="category")

fig_ecarts_sexe_academie.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray"
)

fig_ecarts_sexe_academie.update_layout(
    height=350,
    xaxis_title=None,
    yaxis_title="Écart en points de pourcentage",
    legend_title_text="Académie",
    bargap=0.50,
    bargroupgap=0.15
)

fig_ecarts_sexe_academie.update_traces(
    texttemplate="%{y:+.2f} pts",
    textposition="outside",
    cliponaxis=False
)

st.plotly_chart(
    fig_ecarts_sexe_academie,
    use_container_width=True
)

st.caption(
    "Un écart négatif signifie que la part des filles parmi "
    "les admis est inférieure à leur part parmi les vœux."
)


# ------------------------------------------------------------------------------
# 2.7 Constats métier
# ------------------------------------------------------------------------------

st.subheader("Constats métier")

if pd.notna(part_voeux_filles):

    st.markdown(f"""
    - Les filles représentent **{part_voeux_filles:.2f} %**
      des vœux formulés sur le périmètre sélectionné.
    """)

for _, ligne in df_admis_sexe.iterrows():

    if pd.notna(ligne["Écart"]):

        st.markdown(f"""
        - En **{int(ligne['session'])}**, l'écart entre la part
          des filles parmi les admis et parmi les vœux est de
          **{ligne['Écart']:+.2f} points de pourcentage**.
        """)

if not df_top_filles.empty and not df_top_garcons.empty:

    st.markdown(f"""
    - La formation la plus demandée par les filles est
      **{df_top_filles.iloc[0]['lib_for_voe_ins']}**.
    - La formation la plus demandée par les garçons est
      **{df_top_garcons.iloc[0]['lib_for_voe_ins']}**.
    """)

st.info(
    "Les différences observées peuvent aider à identifier "
    "des besoins d'accompagnement à l'orientation. "
    "Elles ne permettent cependant pas de conclure à une "
    "discrimination liée au sexe."
)


# ==============================================================================
# 3. DISPARITÉS ENTRE BOURSIERS ET NON-BOURSIERS
# ==============================================================================

st.divider()

st.header("Disparités entre boursiers et non-boursiers")


# ------------------------------------------------------------------------------
# 3.1 Exclusion de l'anomalie identifiée
# ------------------------------------------------------------------------------

masque_anomalie = (
    (df_pcs["cod_aff_form"].astype(str) == "25331") &
    (df_pcs["session"] == 2024)
)

nombre_anomalies = masque_anomalie.sum()

df_boursiers = df_pcs[
    ~masque_anomalie
].copy()


# ------------------------------------------------------------------------------
# 3.2 Fonction de calcul des taux de classement
# ------------------------------------------------------------------------------

def calculer_taux_boursiers(df):

    resultats = []

    for type_bac, suffixe in SUFFIXES_BAC.items():

        colonnes_requises = [
            f"nb_voe_pp_{suffixe}",
            f"nb_voe_pp_{suffixe}_brs",
            f"nb_cla_pp_{suffixe}",
            f"nb_cla_pp_{suffixe}_brs"
        ]

        groupe = df.dropna(
            subset=colonnes_requises
        )

        voeux_brs = groupe[
            f"nb_voe_pp_{suffixe}_brs"
        ].sum()

        classes_brs = groupe[
            f"nb_cla_pp_{suffixe}_brs"
        ].sum()

        voeux_non_brs = (
            groupe[f"nb_voe_pp_{suffixe}"].sum() -
            voeux_brs
        )

        classes_non_brs = (
            groupe[f"nb_cla_pp_{suffixe}"].sum() -
            classes_brs
        )

        taux_brs = calculer_taux(
            classes_brs,
            voeux_brs
        )

        taux_non_brs = calculer_taux(
            classes_non_brs,
            voeux_non_brs
        )

        resultats.append({
            "Type de bac": type_bac,
            "Boursiers": taux_brs,
            "Non-boursiers": taux_non_brs,
            "Écart": taux_brs - taux_non_brs
        })

    return pd.DataFrame(resultats)


# ------------------------------------------------------------------------------
# 3.3 Taux de classement selon le statut de boursier
# ------------------------------------------------------------------------------

st.subheader("Taux de classement selon le statut de boursier")

df_taux_boursiers = calculer_taux_boursiers(df_boursiers)

fig_boursiers = px.bar(
    df_taux_boursiers,
    x="Type de bac",
    y=["Boursiers", "Non-boursiers"],
    barmode="group",
    color_discrete_sequence=COULEURS_COMPARAISON,
    category_orders={"Type de bac": TYPES_BAC},
    text_auto=".2f"
)

fig_boursiers = configurer_graphique_taux(
    fig_boursiers,
    "Taux de classement",
    hauteur=400
)

brs_vals = pd.concat([
    df_taux_boursiers["Boursiers"],
    df_taux_boursiers["Non-boursiers"],
]).dropna()
if not brs_vals.empty:
    min_br = float(brs_vals.min())
    max_br = float(brs_vals.max())
    if min_br >= 73 and max_br <= 86:
        fig_boursiers.update_yaxes(range=[73, 86], ticksuffix=" %")
    else:
        fig_boursiers.update_yaxes(
            range=[max(0.0, min_br - 2.0), min(100.0, max_br + 3.0)],
            ticksuffix=" %",
        )

st.plotly_chart(
    fig_boursiers,
    use_container_width=True
)

st.caption(
    "Les taux de classement sont calculés uniquement sur les "
    "vœux de la phase principale."
)

if nombre_anomalies > 0:

    st.caption(
        "Une formation-session présentant une incohérence "
        "dans ses effectifs a été exclue."
    )


# ------------------------------------------------------------------------------
# 3.4 Écarts globaux de classement
# ------------------------------------------------------------------------------

st.subheader("Écarts de classement selon le type de bac")

colonnes_boursiers = st.columns(3)

for i, (_, ligne) in enumerate(df_taux_boursiers.iterrows()):

    colonnes_boursiers[i].metric(
        label=f"Bac {ligne['Type de bac'].lower()}",
        value=formater_ecart(ligne["Écart"])
    )

fig_ecarts_boursiers = px.bar(
    df_taux_boursiers,
    x="Écart",
    y="Type de bac",
    orientation="h",
    color="Type de bac",
    color_discrete_map=COULEURS_VOIES,
    text_auto=".2f"
)

fig_ecarts_boursiers = configurer_graphique_ecarts(
    fig_ecarts_boursiers,
    df_taux_boursiers["Écart"]
)

st.plotly_chart(
    fig_ecarts_boursiers,
    use_container_width=True
)

st.caption(
    "Un écart négatif indique un taux de classement inférieur "
    "pour les boursiers. Un écart positif indique un taux supérieur."
)


# ------------------------------------------------------------------------------
# 3.5 Comparaison à formation et année identiques
# ------------------------------------------------------------------------------

st.subheader("Comparaison à formation et année identiques")

resultats_comparaison_brs = []

for type_bac, suffixe in SUFFIXES_BAC.items():

    colonnes_requises = [
        f"nb_voe_pp_{suffixe}",
        f"nb_voe_pp_{suffixe}_brs",
        f"nb_cla_pp_{suffixe}",
        f"nb_cla_pp_{suffixe}_brs"
    ]

    df_comparaison_brs = df_boursiers.dropna(
        subset=colonnes_requises
    ).copy()

    df_comparaison_brs["voeux_brs"] = (
        df_comparaison_brs[f"nb_voe_pp_{suffixe}_brs"]
    )

    df_comparaison_brs["classes_brs"] = (
        df_comparaison_brs[f"nb_cla_pp_{suffixe}_brs"]
    )

    df_comparaison_brs["voeux_non_brs"] = (
        df_comparaison_brs[f"nb_voe_pp_{suffixe}"] -
        df_comparaison_brs["voeux_brs"]
    )

    df_comparaison_brs["classes_non_brs"] = (
        df_comparaison_brs[f"nb_cla_pp_{suffixe}"] -
        df_comparaison_brs["classes_brs"]
    )

    # Seuil minimum de 10 vœux dans chaque groupe
    df_comparaison_brs = df_comparaison_brs[
        (df_comparaison_brs["voeux_brs"] >= 10) &
        (df_comparaison_brs["voeux_non_brs"] >= 10)
    ].copy()

    df_comparaison_brs["taux_brs"] = (
        df_comparaison_brs["classes_brs"] /
        df_comparaison_brs["voeux_brs"] * 100
    )

    df_comparaison_brs["taux_non_brs"] = (
        df_comparaison_brs["classes_non_brs"] /
        df_comparaison_brs["voeux_non_brs"] * 100
    )

    df_comparaison_brs["Écart"] = (
        df_comparaison_brs["taux_brs"] -
        df_comparaison_brs["taux_non_brs"]
    )

    df_comparaison_brs["Type de bac"] = type_bac

    resultats_comparaison_brs.append(
        df_comparaison_brs
    )

df_ecarts_formations_brs = pd.concat(
    resultats_comparaison_brs,
    ignore_index=True
)

df_moyenne_ecarts_brs = df_ecarts_formations_brs.groupby(
    "Type de bac",
    as_index=False
).agg(
    ecart_moyen=("Écart", "mean"),
    nombre_formations=("Écart", "count")
)

df_moyenne_ecarts_brs = (
    df_moyenne_ecarts_brs
    .set_index("Type de bac")
    .reindex(TYPES_BAC)
    .reset_index()
)

df_moyenne_ecarts_brs["nombre_formations"] = (
    df_moyenne_ecarts_brs["nombre_formations"]
    .fillna(0)
    .astype(int)
)

if not df_ecarts_formations_brs.empty:

    # KPI des écarts moyens
    colonnes = st.columns(3)

    for i, (_, ligne) in enumerate(
        df_moyenne_ecarts_brs.iterrows()
    ):

        colonnes[i].metric(
            label=f"Bac {ligne['Type de bac'].lower()}",
            value=formater_ecart(ligne["ecart_moyen"])
        )

        colonnes[i].caption(
            f"{ligne['nombre_formations']:,} formations-sessions"
            .replace(",", " ")
        )

    # Graphique des écarts moyens
    fig_moyenne_ecarts_brs = px.bar(
        df_moyenne_ecarts_brs,
        x="ecart_moyen",
        y="Type de bac",
        color="Type de bac",
        color_discrete_map=COULEURS_VOIES,
        orientation="h",
        text_auto=".2f"
    )

    fig_moyenne_ecarts_brs = configurer_graphique_ecarts(
        fig_moyenne_ecarts_brs,
        df_moyenne_ecarts_brs["ecart_moyen"]
    )

    st.plotly_chart(
        fig_moyenne_ecarts_brs,
        use_container_width=True
    )

    # Tableau récapitulatif
    st.dataframe(
        df_moyenne_ecarts_brs,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Type de bac": "Type de bac",
            "ecart_moyen": st.column_config.NumberColumn(
                "Écart moyen (points)",
                format="%.2f"
            ),
            "nombre_formations": "Formations-sessions retenues"
        }
    )

else:

    st.info(
        "Aucune formation ne respecte le seuil de "
        "10 vœux dans chacun des deux groupes."
    )

st.caption(
    "Chaque formation-session retenue possède le même poids "
    "dans le calcul de l'écart moyen. Le seuil de 10 vœux "
    "par groupe limite les comparaisons sur de faibles effectifs "
    "sans garantir leur fiabilité statistique."
)


# ------------------------------------------------------------------------------
# 3.6 Comparaison détaillée par formation-session
# ------------------------------------------------------------------------------

st.subheader("Explorer les écarts par formation")

bac_boursiers = st.selectbox(
    "Sélectionner un type de baccalauréat",
    TYPES_BAC,
    key="exploration_boursiers_bac"
)

df_detail_brs = df_ecarts_formations_brs[
    df_ecarts_formations_brs["Type de bac"] == bac_boursiers
].copy()

if not df_detail_brs.empty:

    df_detail_brs["Formation"] = (
        df_detail_brs["lib_for_voe_ins"].astype(str) +
        " — " +
        df_detail_brs["academie"].astype(str) +
        " — " +
        df_detail_brs["session"].astype(str) +
        " — ID " +
        df_detail_brs["cod_aff_form"].astype(str)
    )

    formation_brs = st.selectbox(
        "Sélectionner une formation-session",
        sorted(df_detail_brs["Formation"].unique()),
        key="exploration_boursiers_formation"
    )

    ligne_formation = df_detail_brs[
        df_detail_brs["Formation"] == formation_brs
    ].iloc[0]

    df_graphique_formation_brs = pd.DataFrame({
        "Statut": ["Boursiers", "Non-boursiers"],
        "Taux de classement": [
            ligne_formation["taux_brs"],
            ligne_formation["taux_non_brs"]
        ],
        "Nombre de vœux": [
            ligne_formation["voeux_brs"],
            ligne_formation["voeux_non_brs"]
        ]
    })

    fig_detail_brs = px.bar(
        df_graphique_formation_brs,
        x="Statut",
        y="Taux de classement",
        color="Statut",
        color_discrete_map=COULEURS_BOURSIERS,
        hover_data=["Nombre de vœux"],
        text_auto=".2f"
    )

    fig_detail_brs = configurer_graphique_taux(
        fig_detail_brs,
        "Taux de classement"
    )

    fig_detail_brs.update_layout(showlegend=False)

    detail_brs_vals = df_graphique_formation_brs["Taux de classement"].dropna()
    if not detail_brs_vals.empty:
        min_db = float(detail_brs_vals.min())
        max_db = float(detail_brs_vals.max())
        if min_db >= 8 and max_db <= 25:
            fig_detail_brs.update_yaxes(range=[8, 25], ticksuffix=" %")
        else:
            fig_detail_brs.update_yaxes(
                range=[max(0.0, min_db - 2.0), min(100.0, max_db + 3.0)],
                ticksuffix=" %",
            )

    st.plotly_chart(
        fig_detail_brs,
        use_container_width=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Vœux des boursiers",
        f"{ligne_formation['voeux_brs']:,.0f}".replace(",", " ")
    )

    col2.metric(
        "Vœux des non-boursiers",
        f"{ligne_formation['voeux_non_brs']:,.0f}".replace(",", " ")
    )

    col3.metric(
        "Écart de classement",
        formater_ecart(ligne_formation["Écart"])
    )

else:

    st.info(
        "Aucune formation disponible pour ce type de bac "
        "avec les filtres et les seuils sélectionnés."
    )

st.caption(
    "La comparaison porte sur une même formation-session, "
    "pour un même type de baccalauréat. Les autres caractéristiques "
    "des candidats ne sont pas contrôlées."
)


# ------------------------------------------------------------------------------
# 3.7 Évolution des écarts selon l'académie et l'année
# ------------------------------------------------------------------------------

st.subheader("Évolution des écarts de classement")

resultats_evolution_brs = []

for (annee, academie), groupe in df_boursiers.groupby(
    ["session", "academie"]
):

    df_groupe = calculer_taux_boursiers(groupe)

    df_groupe["Année"] = str(annee)
    df_groupe["Académie"] = academie

    resultats_evolution_brs.append(df_groupe)

if resultats_evolution_brs:

    df_evolution_brs = pd.concat(
        resultats_evolution_brs,
        ignore_index=True
    )

    type_bac_evolution = st.selectbox(
        "Sélectionner un type de bac pour comparer les écarts",
        TYPES_BAC,
        key="evolution_boursiers_bac"
    )

    df_evolution_brs_filtre = df_evolution_brs[
        df_evolution_brs["Type de bac"] == type_bac_evolution
    ]

    fig_evolution_brs = px.bar(
        df_evolution_brs_filtre,
        x="Année",
        y="Écart",
        color="Académie",
        color_discrete_map=COULEURS_ACADEMIES,
        barmode="group",
        text_auto=".2f"
    )

    fig_evolution_brs.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    fig_evolution_brs.update_layout(
        height=350,
        xaxis_title=None,
        yaxis_title="Écart en points de pourcentage",
        legend_title_text="Académie",
        bargap=0.50,
        bargroupgap=0.15
    )

    fig_evolution_brs.update_traces(
        texttemplate="%{y:+.2f} pts",
        textposition="outside",
        cliponaxis=False
    )

    st.plotly_chart(
        fig_evolution_brs,
        use_container_width=True
    )

else:
    st.info("Aucune donnée disponible pour cette comparaison.")

st.caption(
    "Les écarts présentés ici sont calculés à partir des "
    "effectifs cumulés par académie et par année. "
    "Ils ne correspondent pas à la moyenne des écarts par formation."
)


# ------------------------------------------------------------------------------
# 3.8 Constats métier
# ------------------------------------------------------------------------------

st.subheader("Constats métier")

for _, ligne in df_taux_boursiers.iterrows():

    if pd.notna(ligne["Écart"]):

        st.markdown(f"""
        - Pour le bac **{ligne['Type de bac'].lower()}**,
          le taux de classement est de **{ligne['Boursiers']:.2f} %**
          chez les boursiers contre **{ligne['Non-boursiers']:.2f} %**
          chez les non-boursiers, soit un écart de
          **{ligne['Écart']:+.2f} points de pourcentage**.
        """)

st.markdown("**À formation et année identiques :**")

for _, ligne in df_moyenne_ecarts_brs.iterrows():

    if pd.notna(ligne["ecart_moyen"]):

        nombre_formations = (
            f"{ligne['nombre_formations']:,}".replace(",", " ")
        )

        st.markdown(f"""
        - Pour le bac **{ligne['Type de bac'].lower()}**,
          l'écart moyen est de
          **{ligne['ecart_moyen']:+.2f} points**
          sur {nombre_formations} formations-sessions retenues.
        """)

st.info(
    "Ces écarts peuvent aider à identifier les publics nécessitant "
    "un accompagnement renforcé. Ils doivent être interprétés en "
    "tenant compte des formations demandées, des effectifs et des "
    "caractéristiques des candidats. Ils ne démontrent pas une "
    "discrimination liée au statut de boursier."
)


# ==============================================================================
# 4. SYNTHÈSE ET PISTES D'ACCOMPAGNEMENT
# ==============================================================================

st.divider()

st.header("Synthèse et pistes d'accompagnement")

st.markdown("""
Les analyses présentées permettent d'identifier plusieurs
dimensions des disparités d'accès aux formations.

Elles peuvent servir d'appui aux acteurs de l'orientation
pour adapter leurs actions d'accompagnement.
""")

with st.expander("Accompagnement selon le type de baccalauréat"):

    st.markdown("""
    - Identifier les formations présentant des écarts importants
      de taux de proposition selon le type de bac.
    - Renforcer l'information sur les attendus des formations.
    - Accompagner les candidats dans la diversification de leurs vœux.
    - Tenir compte des différences de parcours scolaires.
    """)

with st.expander("Accompagnement selon le sexe"):

    st.markdown("""
    - Identifier les formations dans lesquelles les filles ou
      les garçons sont peu représentés parmi les vœux.
    - Favoriser la découverte de formations moins envisagées.
    - Sensibiliser aux stéréotypes associés à certaines filières.
    - Encourager la diversification des choix d'orientation.
    """)

with st.expander("Accompagnement des candidats boursiers"):

    st.markdown("""
    - Identifier les formations présentant des écarts de classement.
    - Renforcer l'accompagnement dans la préparation des candidatures.
    - Améliorer l'information sur les aides financières disponibles.
    - Approfondir l'analyse des formations présentant des écarts
      persistants avant de proposer des actions ciblées.
    """)


# ==============================================================================
# 5. LIMITES MÉTHODOLOGIQUES
# ==============================================================================

st.divider()

st.header("Limites méthodologiques")

with st.expander("Vœux et candidats uniques"):

    st.markdown("""
    Un candidat peut formuler plusieurs vœux.

    Les volumes de vœux ne correspondent donc pas au nombre
    de candidats uniques. Les cumuls des phases principale
    et complémentaire peuvent également compter plusieurs
    candidatures d'une même personne.
    """)

with st.expander("Taux de proposition, classement et admission"):

    st.markdown("""
    Ces trois indicateurs décrivent des étapes différentes
    du processus Parcoursup.

    - Le taux de proposition rapporte les propositions aux vœux.
    - Le taux de classement rapporte les vœux classés aux vœux.
    - Les admis correspondent aux candidats ayant accepté
      une proposition selon la définition des données sources.

    Ces indicateurs ne doivent pas être confondus avec
    des probabilités individuelles d'admission.
    """)

with st.expander("Comparaison des formations"):

    st.markdown("""
    Les comparaisons par intitulé peuvent regrouper plusieurs
    établissements et plusieurs années.

    Les comparaisons entre boursiers et non-boursiers à
    formation et année identiques utilisent les formations-sessions.

    Elles ne contrôlent pas l'ensemble des caractéristiques
    individuelles des candidats.
    """)

with st.expander("Seuils minimums et faibles effectifs"):

    st.markdown("""
    Plusieurs seuils sont appliqués pour limiter les comparaisons
    reposant sur de faibles effectifs :

    - 30 vœux par type de bac pour comparer les taux de proposition.
    - 30 vœux au total par formation et année pour les proportions
      selon le sexe.
    - 10 vœux de boursiers et 10 vœux de non-boursiers pour les
      comparaisons à formation et année identiques.

    Ces seuils ne garantissent pas la significativité statistique
    des écarts observés.
    """)

with st.expander("Moyenne pondérée et moyenne simple"):

    st.markdown("""
    La part des filles parmi les admis est calculée à partir
    d'une moyenne pondérée par les effectifs admis.

    Les taux globaux de classement des boursiers et non-boursiers
    sont calculés à partir des effectifs cumulés.

    Les écarts moyens par formation-session sont calculés
    avec une moyenne simple : chaque formation-session
    retenue possède le même poids.

    Ces méthodes répondent à des objectifs différents.
    """)

with st.expander("Qualité des données"):

    st.markdown("""
    Les résultats dépendent de la qualité des données sources.

    Une incohérence identifiée dans les effectifs de classement
    de la formation 25331 en 2024 a conduit à son exclusion
    des analyses relatives aux boursiers.

    Les pourcentages de filles parmi les admis peuvent être
    arrondis dans les données sources.

    Les intitulés de formation doivent également être
    harmonisés pour éviter les regroupements incomplets.
    """)

with st.expander("Absence de lien de causalité"):

    st.markdown("""
    Les analyses reposent sur des données agrégées.

    Elles ne permettent pas d'isoler l'effet du type de bac,
    du sexe ou du statut de boursier sur l'accès aux formations.

    Les écarts observés constituent des constats descriptifs
    et ne démontrent pas une discrimination.
    """)