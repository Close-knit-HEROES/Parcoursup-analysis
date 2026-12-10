# ==============================================================================
# PAGE 7 - CROISEMENT BAC / PARCOURSUP (SQL SNOWFLAKE + FALLBACK CSV)
# ==============================================================================

from decimal import Decimal
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import COULEURS_ACADEMIES

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ANALYSE_DIR = PROJECT_ROOT / "4 - Analyse"
if str(ANALYSE_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSE_DIR))

# ==============================================================================
# CHARTE GRAPHIQUE - PIGEON IRISÉ (8 - Doc/charte_graphique.md)
# ==============================================================================

GRIS_ARDOISE = "#454B56"   # Titres, navigation et session 2024
GRIS_PLUME = "#89919E"     # Éléments secondaires
GRIS_PERLE = "#DCE0E6"     # Grilles et séparateurs
BLEU_IRISE = "#206C75"     # Couleur principale (Lille / Général / Bac)
VERT_CANARD = "#398F83"    # Couleur complémentaire (Professionnel / Parcoursup)
MAUVE_IRISE = "#9474B4"    # Couleur secondaire (Amiens / Technologique)
BLANC = "#FFFFFF"          # Fond principal des graphiques
ROSE_FRAMBOISE = "#C34E83" # Session 2025
GRIS_FONCE = "#252A34"     # Texte principal

COULEURS_ANNEES = {
    "2024": GRIS_ARDOISE,
    "2025": ROSE_FRAMBOISE,
}

COULEURS_VOIES = {
    "Général": BLEU_IRISE,
    "Technologique": MAUVE_IRISE,
    "Professionnel": VERT_CANARD,
}

COULEURS_SOURCES = {
    "Baccalauréat (bacheliers)": BLEU_IRISE,
    "Parcoursup (néobacheliers admis)": VERT_CANARD,
    "Bacheliers admis": BLEU_IRISE,
    "Capacités Parcoursup": VERT_CANARD,
    "Vœux Parcoursup": GRIS_PLUME,
}

ORDRE_VOIES = ["Général", "Technologique", "Professionnel"]


def _appliquer_charte_plotly(fig, is_pct: bool = False):
    """Applique uniformément la charte Pigeon irisé (8 - Doc/charte_graphique.md & .streamlit/config.toml)."""
    fig.update_layout(
        font=dict(family="Arial, sans-serif", color=GRIS_FONCE, size=13),
        title_font=dict(family="Arial, sans-serif", color=GRIS_ARDOISE, size=16),
        title_y=0.96,
        title_yanchor="top",
        title_pad=dict(b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=BLANC,
        separators=", ",
        bargap=0.35,
        bargroupgap=0.15,
        barcornerradius=6,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.03,
            xanchor="right",
            x=1,
            font=dict(color=GRIS_FONCE),
        ),
        margin=dict(t=105, b=40, l=40, r=20),
    )
    fig.update_xaxes(type="category", showgrid=False, linecolor=GRIS_PERLE, tickfont=dict(color=GRIS_FONCE))
    yaxis_kwargs = dict(gridcolor=GRIS_PERLE, zerolinecolor=GRIS_PLUME, tickfont=dict(color=GRIS_FONCE))
    if is_pct:
        yaxis_kwargs["ticksuffix"] = " %"
    fig.update_yaxes(**yaxis_kwargs)
    return fig

# ==============================================================================
# REQUÊTES SQL SNOWFLAKE (ISSUES DE 4 - Analyse/6_PCS_BAC.py)
# ==============================================================================

# ------------------------------------------------------------------------------
# Question 1 : L'évolution du nombre de bacheliers entre 2024 et 2025
# s'accompagne-t-elle d'une évolution des capacités d'accueil sur Parcoursup ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Compare, par académie, l'évolution 2024 → 2025 du nombre de bacheliers admis
# (resultats_bac) à celle des capacités d'accueil, des vœux et de la part de
# néo-bacheliers de la même académie dans Parcoursup (CTE bac_acad, pcs_acad
# et combine, puis auto-jointure 2024 / 2025).
REQ_Q1 = """
WITH bac_acad AS (
    SELECT
        libelle_academie AS academie,
        session,
        SUM(nb_inscrits) AS bac_inscrits,
        SUM(nb_presents) AS bac_presents,
        SUM(nb_admis_totaux) AS bacheliers_admis
    FROM resultats_bac
    WHERE libelle_academie IN ('Lille', 'Amiens')
      AND session IN (2024, 2025)
    GROUP BY libelle_academie, session
),
pcs_acad AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        COUNT(DISTINCT l.cod_aff_form) AS nb_formations,
        SUM(f.capa_fin) AS capacite_parcoursup,
        SUM(eg.voe_tot) AS total_voeux,
        SUM(a.acc_neobac) AS admis_neobac,
        SUM(l.acc_aca_orig) AS admis_neobac_meme_acad,
        ROUND(SUM(l.acc_aca_orig) * 100.0 / NULLIF(SUM(a.acc_neobac), 0), 2) AS pct_neobac_meme_acad
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
),
combine AS (
    SELECT
        b.academie,
        b.session,
        b.bac_inscrits,
        b.bacheliers_admis,
        p.nb_formations,
        p.capacite_parcoursup,
        p.total_voeux,
        p.admis_neobac,
        p.admis_neobac_meme_acad,
        p.pct_neobac_meme_acad,
        ROUND(p.capacite_parcoursup * 1.0 / NULLIF(b.bacheliers_admis, 0), 2) AS ratio_capa_par_bachelier
    FROM bac_acad b
    JOIN pcs_acad p
        ON b.academie = p.academie AND b.session = p.session
)
SELECT
    c24.academie,
    c24.bacheliers_admis AS bacheliers_2024,
    c25.bacheliers_admis AS bacheliers_2025,
    (c25.bacheliers_admis - c24.bacheliers_admis) AS diff_bacheliers,
    ROUND((c25.bacheliers_admis - c24.bacheliers_admis) * 100.0 / NULLIF(c24.bacheliers_admis, 0), 2) AS evol_bacheliers_pct,
    c24.capacite_parcoursup AS capa_pcs_2024,
    c25.capacite_parcoursup AS capa_pcs_2025,
    (c25.capacite_parcoursup - c24.capacite_parcoursup) AS diff_capa_pcs,
    ROUND((c25.capacite_parcoursup - c24.capacite_parcoursup) * 100.0 / NULLIF(c24.capacite_parcoursup, 0), 2) AS evol_capa_pcs_pct,
    c24.total_voeux AS voeux_pcs_2024,
    c25.total_voeux AS voeux_pcs_2025,
    ROUND((c25.total_voeux - c24.total_voeux) * 100.0 / NULLIF(c24.total_voeux, 0), 2) AS evol_voeux_pcs_pct,
    c24.ratio_capa_par_bachelier AS ratio_capa_bac_2024,
    c25.ratio_capa_par_bachelier AS ratio_capa_bac_2025,
    c24.pct_neobac_meme_acad AS pct_meme_acad_2024,
    c25.pct_neobac_meme_acad AS pct_meme_acad_2025
FROM combine c24
JOIN combine c25
    ON c24.academie = c25.academie
   AND c24.session = 2024
   AND c25.session = 2025
ORDER BY c24.academie;
"""
# RÉSULTAT ET EXPLICATION :
# - Amiens : bacheliers +0,39 % (18 819 -> 18 892) vs capacités -1,34 %
#   (16 566 -> 16 344) ; ratio 0,88 -> 0,87 place/bachelier.
# - Lille  : bacheliers -0,39 % (41 957 -> 41 794) vs capacités -0,30 %
#   (58 650 -> 58 473) ; ratio stable à 1,40 place/bachelier malgré +7,81 % de vœux.
# -> L'offre locale est rigide et ne suit pas la dynamique de la demande.

# ------------------------------------------------------------------------------
# Question 2 : La répartition des nouveaux bacheliers selon la voie (générale,
# technologique, professionnelle) correspond-elle à celle des néobacheliers
# admis sur Parcoursup ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Compare, par académie, session et voie, la répartition des bacheliers admis
# à celle des néo-bacheliers admis sur Parcoursup (UNION ALL des trois types
# de bac), avec l'écart de parts en points et le ratio admis Parcoursup /
# bacheliers.
REQ_Q2 = """
WITH bac_voie AS (
    SELECT
        libelle_academie AS academie,
        session,
        voie AS type_bac,
        SUM(nb_admis_totaux) AS bacheliers_admis
    FROM resultats_bac
    WHERE libelle_academie IN ('Lille', 'Amiens')
      AND session IN (2024, 2025)
    GROUP BY libelle_academie, session, voie
),
bac_tot AS (
    SELECT
        academie,
        session,
        SUM(bacheliers_admis) AS total_bacheliers
    FROM bac_voie
    GROUP BY academie, session
),
pcs_voie AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Général' AS type_bac,
        SUM(a.acc_bg) AS admis_pcs_neobac
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
    UNION ALL
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Technologique' AS type_bac,
        SUM(a.acc_bt) AS admis_pcs_neobac
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
    UNION ALL
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Professionnel' AS type_bac,
        SUM(a.acc_bp) AS admis_pcs_neobac
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
),
pcs_tot AS (
    SELECT
        academie,
        session,
        SUM(admis_pcs_neobac) AS total_admis_pcs_neobac
    FROM pcs_voie
    GROUP BY academie, session
)
SELECT
    bv.academie,
    bv.session,
    bv.type_bac,
    bv.bacheliers_admis,
    ROUND(bv.bacheliers_admis * 100.0 / NULLIF(bt.total_bacheliers, 0), 2) AS part_bacheliers_pct,
    pv.admis_pcs_neobac,
    ROUND(pv.admis_pcs_neobac * 100.0 / NULLIF(pt.total_admis_pcs_neobac, 0), 2) AS part_admis_pcs_pct,
    ROUND(
        (pv.admis_pcs_neobac * 100.0 / NULLIF(pt.total_admis_pcs_neobac, 0))
        - (bv.bacheliers_admis * 100.0 / NULLIF(bt.total_bacheliers, 0)),
        2
    ) AS ecart_pcs_moins_bac_pts,
    ROUND(pv.admis_pcs_neobac * 100.0 / NULLIF(bv.bacheliers_admis, 0), 2) AS ratio_admis_pcs_sur_bacheliers_pct
FROM bac_voie bv
JOIN bac_tot bt
    ON bv.academie = bt.academie AND bv.session = bt.session
JOIN pcs_voie pv
    ON bv.academie = pv.academie AND bv.session = pv.session AND bv.type_bac = pv.type_bac
JOIN pcs_tot pt
    ON bv.academie = pt.academie AND bv.session = pt.session
ORDER BY bv.academie, bv.session, bv.type_bac;
"""
# RÉSULTAT ET EXPLICATION :
# - Surreprésentation nette de la voie générale (+10 à +17 pts sur Parcoursup)
#   et sous-représentation de la voie professionnelle (-12 à -16 pts).
# - Lille affiche un ratio admis PCS / bacheliers généraux de 113,34 % en 2025
#   (forte attractivité entrante), contre ~30 à 37 % en voie professionnelle.

# ------------------------------------------------------------------------------
# Question 3 : Les différences de réussite au bac entre les deux académies
# s'accompagnent-elles de différences dans l'accès aux formations du supérieur ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Rapproche, par académie et session, la réussite et l'absentéisme au bac de
# l'accès au supérieur : capacité, pression des vœux, taux de remplissage,
# part de néo-bacheliers, mobilité (même académie), taux de proposition et
# capacité d'absorption locale.
REQ_Q3 = """
WITH bac_perf AS (
    SELECT
        libelle_academie AS academie,
        session,
        SUM(nb_inscrits) AS bac_inscrits,
        SUM(nb_presents) AS bac_presents,
        SUM(nb_admis_totaux) AS bacheliers_admis,
        ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite_bac_pct,
        ROUND(SUM(nb_inscrits - nb_presents) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_absenteisme_bac_pct
    FROM resultats_bac
    WHERE libelle_academie IN ('Lille', 'Amiens')
      AND session IN (2024, 2025)
    GROUP BY libelle_academie, session
),
pcs_acces AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        SUM(f.capa_fin) AS capacite_pcs,
        SUM(eg.voe_tot) AS voeux_pcs,
        ROUND(SUM(eg.voe_tot) * 1.0 / NULLIF(SUM(f.capa_fin), 0), 2) AS pression_voeux_par_place,
        SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS total_admis_pcs,
        ROUND(SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / NULLIF(SUM(f.capa_fin), 0), 2) AS taux_remplissage_pcs_pct,
        SUM(a.acc_neobac) AS admis_neobac,
        ROUND(SUM(a.acc_neobac) * 100.0 / NULLIF(SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)), 0), 2) AS part_neobac_parmi_admis_pct,
        SUM(l.acc_aca_orig) AS admis_neobac_meme_acad,
        ROUND(SUM(l.acc_aca_orig) * 100.0 / NULLIF(SUM(a.acc_neobac), 0), 2) AS part_meme_academie_pct,
        SUM(p.prop_tot_bg) + SUM(p.prop_tot_bt) + SUM(p.prop_tot_bp) AS prop_neobac_tot,
        SUM(epp.nb_voe_pp_bg) + SUM(epp.nb_voe_pp_bt) + SUM(epp.nb_voe_pp_bp) AS voeux_neobac_pp_tot,
        ROUND(
            (SUM(p.prop_tot_bg) + SUM(p.prop_tot_bt) + SUM(p.prop_tot_bp)) * 100.0
            / NULLIF(SUM(epp.nb_voe_pp_bg) + SUM(epp.nb_voe_pp_bt) + SUM(epp.nb_voe_pp_bp), 0),
            2
        ) AS taux_proposition_neobac_pp_pct
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN effectif_phase_principale epp
        ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN proposition p
        ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
)
SELECT
    b.academie,
    b.session,
    b.bac_presents,
    b.taux_reussite_bac_pct,
    b.bacheliers_admis,
    p.capacite_pcs,
    p.voeux_pcs,
    p.total_admis_pcs,
    p.pression_voeux_par_place,
    p.taux_remplissage_pcs_pct,
    p.admis_neobac,
    p.admis_neobac_meme_acad,
    p.part_meme_academie_pct,
    ROUND(p.admis_neobac * 100.0 / NULLIF(b.bacheliers_admis, 0), 2) AS ratio_neobac_admis_sur_bacheliers_pct,
    ROUND(p.admis_neobac_meme_acad * 100.0 / NULLIF(b.bacheliers_admis, 0), 2) AS taux_absorption_locale_pct,
    p.part_neobac_parmi_admis_pct,
    p.prop_neobac_tot,
    p.voeux_neobac_pp_tot,
    p.taux_proposition_neobac_pp_pct
FROM bac_perf b
JOIN pcs_acces p
    ON b.academie = p.academie AND b.session = p.session
ORDER BY b.session, b.academie;
"""
# RÉSULTAT ET EXPLICATION :
# - Réussite au bac supérieure à Lille (+1,37 pt en 2024 ; +1,41 pt en 2025).
# - Capacité d'absorption locale plus forte à Lille (65,84 % vs 45,66 % à
#   Amiens en 2025), mais pression des vœux plus élevée (13,70 vs 11,65) et
#   taux de remplissage global plus faible (85,60 % vs 89,95 %).

# ------------------------------------------------------------------------------
# Question 4 : Les écarts observés entre les types de bac au baccalauréat
# se retrouvent-ils dans les admissions sur Parcoursup ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Pour chaque académie, session et type de bac, compare le taux de réussite au
# bac au parcours Parcoursup : vœux en phase principale, taux de classement,
# taux de proposition, admis, part dans les admis néo-bacheliers et taux
# d'acceptation des propositions.
REQ_Q4 = """
WITH bac_voie AS (
    SELECT
        libelle_academie AS academie,
        session,
        voie AS type_bac,
        SUM(nb_presents) AS bac_presents,
        SUM(nb_admis_totaux) AS bacheliers_admis,
        ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite_bac_pct
    FROM resultats_bac
    WHERE libelle_academie IN ('Lille', 'Amiens')
      AND session IN (2024, 2025)
    GROUP BY libelle_academie, session, voie
),
pcs_funnel_voie AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Général' AS type_bac,
        SUM(epp.nb_voe_pp_bg) AS voeux_pp,
        SUM(ce.nb_cla_pp_bg) AS classes_pp,
        SUM(p.prop_tot_bg) AS propositions,
        SUM(a.acc_bg) AS admis_pcs
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN effectif_phase_principale epp ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN classement_etablissement ce ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
    LEFT JOIN proposition p ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
    UNION ALL
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Technologique' AS type_bac,
        SUM(epp.nb_voe_pp_bt) AS voeux_pp,
        SUM(ce.nb_cla_pp_bt) AS classes_pp,
        SUM(p.prop_tot_bt) AS propositions,
        SUM(a.acc_bt) AS admis_pcs
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN effectif_phase_principale epp ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN classement_etablissement ce ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
    LEFT JOIN proposition p ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
    UNION ALL
    SELECT
        l.acad_mies AS academie,
        l.session,
        'Professionnel' AS type_bac,
        SUM(epp.nb_voe_pp_bp) AS voeux_pp,
        SUM(ce.nb_cla_pp_bp) AS classes_pp,
        SUM(p.prop_tot_bp) AS propositions,
        SUM(a.acc_bp) AS admis_pcs
    FROM localisation l
    JOIN admis a ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN effectif_phase_principale epp ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN classement_etablissement ce ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
    LEFT JOIN proposition p ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens') AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
),
pcs_tot AS (
    SELECT
        academie,
        session,
        SUM(admis_pcs) AS total_admis_neobac
    FROM pcs_funnel_voie
    GROUP BY academie, session
)
SELECT
    bv.academie,
    bv.session,
    bv.type_bac,
    bv.bac_presents,
    bv.taux_reussite_bac_pct,
    bv.bacheliers_admis,
    pf.voeux_pp,
    pf.classes_pp,
    pf.propositions,
    ROUND(pf.classes_pp * 100.0 / NULLIF(pf.voeux_pp, 0), 2) AS taux_classement_pp_pct,
    ROUND(pf.propositions * 100.0 / NULLIF(pf.voeux_pp, 0), 2) AS taux_proposition_sur_voeux_pp_pct,
    pf.admis_pcs,
    ROUND(pf.admis_pcs * 100.0 / NULLIF(pt.total_admis_neobac, 0), 2) AS part_dans_admis_neobac_pct,
    ROUND(pf.admis_pcs * 100.0 / NULLIF(pf.propositions, 0), 2) AS taux_acceptation_sur_prop_pct,
    ROUND(pf.admis_pcs * 100.0 / NULLIF(bv.bacheliers_admis, 0), 2) AS ratio_admis_pcs_sur_bacheliers_pct
FROM bac_voie bv
JOIN pcs_funnel_voie pf
    ON bv.academie = pf.academie AND bv.session = pf.session AND bv.type_bac = pf.type_bac
JOIN pcs_tot pt
    ON bv.academie = pt.academie AND bv.session = pt.session
ORDER BY bv.academie, bv.session, bv.taux_reussite_bac_pct DESC;
"""
# RÉSULTAT ET EXPLICATION :
# - La hiérarchie Général > Technologique > Professionnel observée au bac est
#   conservée et amplifiée dans les volumes d'admission Parcoursup.
# - En revanche, le taux d'acceptation des propositions (`acc / prop_tot`) est
#   plus élevé chez les bacheliers professionnels (~24-25 %) que chez les
#   généraux (~14-16 %), ces derniers arbitrant entre plusieurs propositions.


# ==============================================================================
# UTILITAIRES DE FORMATAGE ET DE CHARGEMENT (SQL SNOWFLAKE + FALLBACK CSV)
# ==============================================================================

def _fmt_int(val: float) -> str:
    return f"{int(round(val)):,}".replace(",", " ")


def _fmt_pct(val: float, signed: bool = False) -> str:
    if pd.isna(val):
        return "N/A"
    signe = "+" if signed and val > 0 else ""
    return f"{signe}{val:.2f} %".replace(".", ",")


def _safe_pct(num: float, den: float) -> float:
    return (num / den * 100.0) if den and den > 0 else np.nan


def _normaliser_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.lower() for c in out.columns]
    for col in out.columns:
        if out[col].dtype == "object":
            non_null = out[col].dropna()
            if not non_null.empty and isinstance(non_null.iloc[0], Decimal):
                out[col] = out[col].astype(float)
    return out


@st.cache_data(ttl=3600, show_spinner="Exécution des requêtes SQL Snowflake...")
def _executer_requetes_snowflake() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    from snowflake_client import SnowflakeClient

    client = SnowflakeClient()
    try:
        q1 = _normaliser_df(client.query(REQ_Q1))
        q2 = _normaliser_df(client.query(REQ_Q2))
        q3 = _normaliser_df(client.query(REQ_Q3))
        q4 = _normaliser_df(client.query(REQ_Q4))
    finally:
        client.close()
    return q1, q2, q3, q4


def _construire_fallback_csv(
    df_bac_all: pd.DataFrame,
    df_pcs_all: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    bac = df_bac_all[
        df_bac_all["academie"].isin(["Lille", "Amiens"]) & df_bac_all["session"].isin([2024, 2025])
    ].copy()
    pcs = df_pcs_all[
        df_pcs_all["academie"].isin(["Lille", "Amiens"]) & df_pcs_all["session"].isin([2024, 2025])
    ].copy()

    # Q1
    rows_q1 = []
    for aca in ["Amiens", "Lille"]:
        b24 = bac[(bac["academie"] == aca) & (bac["session"] == 2024)]["nb_admis_totaux"].sum()
        b25 = bac[(bac["academie"] == aca) & (bac["session"] == 2025)]["nb_admis_totaux"].sum()
        p24 = pcs[(pcs["academie"] == aca) & (pcs["session"] == 2024)]
        p25 = pcs[(pcs["academie"] == aca) & (pcs["session"] == 2025)]
        c24, c25 = p24["capa_fin"].sum(), p25["capa_fin"].sum()
        v24, v25 = p24["voe_tot"].sum(), p25["voe_tot"].sum()
        m24 = _safe_pct(p24["acc_aca_orig"].sum(), p24["acc_neobac"].sum()) if "acc_aca_orig" in p24.columns else np.nan
        m25 = _safe_pct(p25["acc_aca_orig"].sum(), p25["acc_neobac"].sum()) if "acc_aca_orig" in p25.columns else np.nan
        rows_q1.append(
            {
                "academie": aca,
                "bacheliers_2024": b24,
                "bacheliers_2025": b25,
                "diff_bacheliers": b25 - b24,
                "evol_bacheliers_pct": round(_safe_pct(b25 - b24, b24), 2),
                "capa_pcs_2024": c24,
                "capa_pcs_2025": c25,
                "diff_capa_pcs": c25 - c24,
                "evol_capa_pcs_pct": round(_safe_pct(c25 - c24, c24), 2),
                "voeux_pcs_2024": v24,
                "voeux_pcs_2025": v25,
                "evol_voeux_pcs_pct": round(_safe_pct(v25 - v24, v24), 2),
                "ratio_capa_bac_2024": round(c24 / b24, 2) if b24 else np.nan,
                "ratio_capa_bac_2025": round(c25 / b25, 2) if b25 else np.nan,
                "pct_meme_acad_2024": round(m24, 2) if not pd.isna(m24) else np.nan,
                "pct_meme_acad_2025": round(m25, 2) if not pd.isna(m25) else np.nan,
            }
        )
    df_q1 = pd.DataFrame(rows_q1)

    # Q2 & Q4
    mapping_voie = {
        "Général": ("nb_voe_pp_bg", "nb_cla_pp_bg", "prop_tot_bg", "acc_bg"),
        "Technologique": ("nb_voe_pp_bt", "nb_cla_pp_bt", "prop_tot_bt", "acc_bt"),
        "Professionnel": ("nb_voe_pp_bp", "nb_cla_pp_bp", "prop_tot_bp", "acc_bp"),
    }
    rows_q2, rows_q4 = [], []
    for aca in ["Amiens", "Lille"]:
        for sess in [2024, 2025]:
            b_as = bac[(bac["academie"] == aca) & (bac["session"] == sess)]
            p_as = pcs[(pcs["academie"] == aca) & (pcs["session"] == sess)]
            tot_bac = b_as["nb_admis_totaux"].sum()
            tot_pcs = p_as["acc_bg"].sum() + p_as["acc_bt"].sum() + p_as["acc_bp"].sum()
            for v in ORDRE_VOIES:
                b_v = b_as[b_as["voie"] == v]
                b_pres = b_v["nb_presents"].sum()
                b_adm = b_v["nb_admis_totaux"].sum()
                col_voe, col_cla, col_prop, col_acc = mapping_voie[v]
                voe_pp = p_as[col_voe].sum()
                cla_pp = p_as[col_cla].sum()
                prop = p_as[col_prop].sum()
                acc = p_as[col_acc].sum()
                part_b = _safe_pct(b_adm, tot_bac)
                part_p = _safe_pct(acc, tot_pcs)
                rows_q2.append(
                    {
                        "academie": aca,
                        "session": sess,
                        "type_bac": v,
                        "bacheliers_admis": b_adm,
                        "part_bacheliers_pct": round(part_b, 2),
                        "admis_pcs_neobac": acc,
                        "part_admis_pcs_pct": round(part_p, 2),
                        "ecart_pcs_moins_bac_pts": round(part_p - part_b, 2),
                        "ratio_admis_pcs_sur_bacheliers_pct": round(_safe_pct(acc, b_adm), 2),
                    }
                )
                rows_q4.append(
                    {
                        "academie": aca,
                        "session": sess,
                        "type_bac": v,
                        "bac_presents": b_pres,
                        "taux_reussite_bac_pct": round(_safe_pct(b_adm, b_pres), 2),
                        "bacheliers_admis": b_adm,
                        "voeux_pp": voe_pp,
                        "classes_pp": cla_pp,
                        "propositions": prop,
                        "taux_classement_pp_pct": round(_safe_pct(cla_pp, voe_pp), 2),
                        "taux_proposition_sur_voeux_pp_pct": round(_safe_pct(prop, voe_pp), 2),
                        "admis_pcs": acc,
                        "part_dans_admis_neobac_pct": round(part_p, 2),
                        "taux_acceptation_sur_prop_pct": round(_safe_pct(acc, prop), 2),
                        "ratio_admis_pcs_sur_bacheliers_pct": round(_safe_pct(acc, b_adm), 2),
                    }
                )
    df_q2 = pd.DataFrame(rows_q2)
    df_q4 = pd.DataFrame(rows_q4)

    # Q3
    rows_q3 = []
    for sess in [2024, 2025]:
        for aca in ["Amiens", "Lille"]:
            b_as = bac[(bac["academie"] == aca) & (bac["session"] == sess)]
            p_as = pcs[(pcs["academie"] == aca) & (pcs["session"] == sess)]
            b_pres = b_as["nb_presents"].sum()
            b_adm = b_as["nb_admis_totaux"].sum()
            capa = p_as["capa_fin"].sum()
            voeux = p_as["voe_tot"].sum()
            admis_tot = p_as["admis_total"].sum()
            neobac = p_as["acc_neobac"].sum()
            meme_acad = p_as["acc_aca_orig"].sum() if "acc_aca_orig" in p_as.columns else np.nan
            prop_nb = p_as["prop_tot_bg"].sum() + p_as["prop_tot_bt"].sum() + p_as["prop_tot_bp"].sum()
            voe_nb = p_as["nb_voe_pp_bg"].sum() + p_as["nb_voe_pp_bt"].sum() + p_as["nb_voe_pp_bp"].sum()
            rows_q3.append(
                {
                    "academie": aca,
                    "session": sess,
                    "bac_presents": b_pres,
                    "taux_reussite_bac_pct": round(_safe_pct(b_adm, b_pres), 2),
                    "bacheliers_admis": b_adm,
                    "capacite_pcs": capa,
                    "voeux_pcs": voeux,
                    "total_admis_pcs": admis_tot,
                    "pression_voeux_par_place": round(voeux / capa, 2) if capa else np.nan,
                    "taux_remplissage_pcs_pct": round(_safe_pct(admis_tot, capa), 2),
                    "admis_neobac": neobac,
                    "admis_neobac_meme_acad": meme_acad,
                    "part_meme_academie_pct": round(_safe_pct(meme_acad, neobac), 2) if not pd.isna(meme_acad) else np.nan,
                    "ratio_neobac_admis_sur_bacheliers_pct": round(_safe_pct(neobac, b_adm), 2),
                    "taux_absorption_locale_pct": round(_safe_pct(meme_acad, b_adm), 2) if not pd.isna(meme_acad) else np.nan,
                    "part_neobac_parmi_admis_pct": round(_safe_pct(neobac, admis_tot), 2),
                    "prop_neobac_tot": prop_nb,
                    "voeux_neobac_pp_tot": voe_nb,
                    "taux_proposition_neobac_pp_pct": round(_safe_pct(prop_nb, voe_nb), 2),
                }
            )
    df_q3 = pd.DataFrame(rows_q3)
    return df_q1, df_q2, df_q3, df_q4


def _filtrer_df_sql(df: pd.DataFrame, annee, academie) -> pd.DataFrame:
    out = df.copy()
    if "session" in out.columns and annee != "Toutes les années":
        out = out[out["session"] == annee]
    if "academie" in out.columns and academie != "Toutes les académies":
        out = out[out["academie"] == academie]
    return out


# ==============================================================================
# CHARGEMENT DES DONNÉES (SQL SNOWFLAKE PRIORITAIRE, FALLBACK CSV LOCAL)
# ==============================================================================

df_bac_all = st.session_state["df_bac"]
df_pcs_all = st.session_state["df_pcs"]
annee = st.session_state["annee"]
academie = st.session_state["academie"]

try:
    df_q1_sql, df_q2_sql, df_q3_sql, df_q4_sql = _executer_requetes_snowflake()
    source_sql = "Snowflake SQL (PCS_DATA.STAGING — cache 1 h)"
except Exception:
    df_q1_sql, df_q2_sql, df_q3_sql, df_q4_sql = _construire_fallback_csv(df_bac_all, df_pcs_all)
    source_sql = "Fallback CSV locaux (Snowflake indisponible)"

# ==============================================================================
# ==============================================================================
# PRÉSENTATION DE LA PAGE & AVERTISSEMENT MÉTHODOLOGIQUE
# ==============================================================================

from pathlib import Path
from html import escape

image_croisement = (
    Path(__file__).resolve().parents[1]
    / "6 - Images"
    / "croisement.jpg"
)

if image_croisement.is_file():
    st.image(str(image_croisement), use_container_width=True)

st.title("Du baccalauréat à l'enseignement supérieur")

st.caption(
    "Académies de Lille et d'Amiens · Sessions 2024 et 2025"
)

st.markdown(
    "**Objectif :** mettre en relation les résultats du baccalauréat et l'accès "
    "aux formations de l'enseignement supérieur dans les académies de **Lille** "
    "et d'**Amiens** (sessions 2024 et 2025)."
)

st.info(
    "**Avertissement méthodologique :** les jeux de données du Baccalauréat et "
    "de Parcoursup ne permettent pas de suivre individuellement les candidats. "
    "Toutes les comparaisons ci-dessous reposent sur des **données agrégées** "
    "(par académie, année et type de bac) et doivent être interprétées en tenant "
    "compte de la **mobilité géographique** des candidats (des bacheliers d'une "
    "académie pouvant intégrer une formation hors académie, et inversement) ainsi "
    "que des poursuites d'études hors Parcoursup (apprentissage, insertion directe, "
    "formations hors plateforme)."
)

st.caption(
    f"Source de la page : **{source_sql}** | "
    f"Périmètre actif : **Année = {annee}** | **Académie = {academie}**"
)

st.divider()

# ==============================================================================
# INDICATEURS CLÉS DU PÉRIMÈTRE FILTRÉ (ISSUS DE Q3 SQL)
# ==============================================================================

df_kpi = _filtrer_df_sql(df_q3_sql, annee, academie)

nb_bacheliers = df_kpi["bacheliers_admis"].sum()
nb_presents = df_kpi["bac_presents"].sum()
taux_reussite_bac = _safe_pct(nb_bacheliers, nb_presents)
capa_totale = df_kpi["capacite_pcs"].sum()
admis_neobac = df_kpi["admis_neobac"].sum()

ratio_capa_bac = (
    capa_totale / nb_bacheliers
    if nb_bacheliers > 0 else np.nan
)

# Fonction de création des cartes KPI

def carte_kpi(titre, valeur, icone, couleur, detail=""):
    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CBD5DB;
            border-radius: 18px;
            padding: 24px;
            min-height: 220px;
            color: #203E48;
        ">
            <div style="
                font-size: 30px;
                margin-bottom: 16px;
            ">
                {icone}
            </div>

            <div style="
                font-size: 16px;
                font-weight: 600;
                min-height: 48px;
            ">
                {escape(titre)}
            </div>

            <div style="
                font-size: 28px;
                font-weight: 700;
            ">
                {escape(str(valeur))}
            </div>

            <div style="
                font-size: 13px;
                margin-top: 8px;
            ">
                {escape(detail)}
            </div>
        </div>
    """)


st.subheader("Du bac à Parcoursup en quatre chiffres")

st.caption(
    "Les indicateurs évoluent selon les filtres sélectionnés."
)

k1, k2, k3, k4 = st.columns(4)

with k1:
    carte_kpi(
        "Bacheliers admis",
        f"{_fmt_int(nb_bacheliers)} Réussite : {_fmt_pct(taux_reussite_bac)}",
        "🎓",
        "#EDE8F2",
    )

with k2:
    carte_kpi(
        "Places disponibles",
        _fmt_int(capa_totale),
        "🏛️", 
        "#E4ECE9"
    )

with k3:
    carte_kpi(
        "Néobacheliers admis",
        _fmt_int(admis_neobac),
        "👥",
        "#E4ECEE"
    )

with k4:
    carte_kpi(
        "Places par bachelier",
        f"{ratio_capa_bac:.2f}".replace(".", ",")
        if not pd.isna(ratio_capa_bac) else "N/A",
        "🎯",
        "#E4E8ED"
    )

st.divider()
# ==============================================================================
# QUESTION 1 — ÉVOLUTION 2024 → 2025 : BACHELIERS VS CAPACITÉS PARCOURSUP
# ==============================================================================

st.header("1. Évolution 2024–2025 : nombre de bacheliers et capacités d'accueil")
st.markdown(
    "*L'évolution du nombre de bacheliers entre 2024 et 2025 s'accompagne-t-elle "
    "d'une évolution comparable des capacités d'accueil sur Parcoursup ?*"
)
st.markdown(
    "**Description :** compare, par académie, l'évolution 2024 → 2025 du nombre de "
    "bacheliers admis (`resultats_bac`) à celle des capacités d'accueil, des vœux "
    "et de la part de néobacheliers issus de la même académie sur Parcoursup."
)
with st.expander("Voir la requête SQL (Question 1)"):
    st.code(REQ_Q1.strip(), language="sql")

if annee != "Toutes les années":
    st.caption(
        "Pour mesurer l'évolution 2024 → 2025, cette section compare toujours les "
        f"deux sessions sur l'académie sélectionnée (**{academie}**)."
    )

df_q1_view = _filtrer_df_sql(df_q1_sql, "Toutes les années", academie)

lignes_q1 = []
for _, row in df_q1_view.iterrows():
    lignes_q1.append(
        {
            "Académie": row["academie"],
            "Bacheliers 2024": int(round(row["bacheliers_2024"])),
            "Bacheliers 2025": int(round(row["bacheliers_2025"])),
            "Évolution bacheliers (%)": round(float(row["evol_bacheliers_pct"]), 2),
            "Capacités 2024": int(round(row["capa_pcs_2024"])),
            "Capacités 2025": int(round(row["capa_pcs_2025"])),
            "Évolution capacités (%)": round(float(row["evol_capa_pcs_pct"]), 2),
            "Évolution vœux (%)": round(float(row["evol_voeux_pcs_pct"]), 2),
            "Ratio capa/bac 2024": round(float(row["ratio_capa_bac_2024"]), 2),
            "Ratio capa/bac 2025": round(float(row["ratio_capa_bac_2025"]), 2),
        }
    )

if len(df_q1_view) > 1:
    b24 = df_q1_view["bacheliers_2024"].sum()
    b25 = df_q1_view["bacheliers_2025"].sum()
    c24 = df_q1_view["capa_pcs_2024"].sum()
    c25 = df_q1_view["capa_pcs_2025"].sum()
    v24 = df_q1_view["voeux_pcs_2024"].sum()
    v25 = df_q1_view["voeux_pcs_2025"].sum()
    lignes_q1.append(
        {
            "Académie": "Total (Lille + Amiens)",
            "Bacheliers 2024": int(round(b24)),
            "Bacheliers 2025": int(round(b25)),
            "Évolution bacheliers (%)": round(_safe_pct(b25 - b24, b24), 2),
            "Capacités 2024": int(round(c24)),
            "Capacités 2025": int(round(c25)),
            "Évolution capacités (%)": round(_safe_pct(c25 - c24, c24), 2),
            "Évolution vœux (%)": round(_safe_pct(v25 - v24, v24), 2),
            "Ratio capa/bac 2024": round(c24 / b24, 2) if b24 else np.nan,
            "Ratio capa/bac 2025": round(c25 / b25, 2) if b25 else np.nan,
        }
    )

df_q1_table = pd.DataFrame(lignes_q1)

col_q1_g1, col_q1_g2 = st.columns(2)

with col_q1_g1:
    df_q1_evol = df_q1_table.melt(
        id_vars="Académie",
        value_vars=["Évolution bacheliers (%)", "Évolution capacités (%)", "Évolution vœux (%)"],
        var_name="Indicateur",
        value_name="Évolution (%)",
    )
    df_q1_evol["Indicateur"] = df_q1_evol["Indicateur"].map(
        {
            "Évolution bacheliers (%)": "Bacheliers admis",
            "Évolution capacités (%)": "Capacités Parcoursup",
            "Évolution vœux (%)": "Vœux Parcoursup",
        }
    )
    fig_q1_evol = px.bar(
        df_q1_evol,
        x="Académie",
        y="Évolution (%)",
        color="Indicateur",
        barmode="group",
        text_auto=".2f",
        color_discrete_map=COULEURS_SOURCES,
        title="Variation 2024 → 2025 : Bacheliers, Capacités et Vœux (%)",
    )
    fig_q1_evol.add_hline(y=0, line_dash="dash", line_color=GRIS_PLUME)
    fig_q1_evol.update_traces(texttemplate="%{y:+.2f} %", textposition="outside")
    fig_q1_evol.update_layout(legend_title_text="")
    _appliquer_charte_plotly(fig_q1_evol, is_pct=True)
    st.plotly_chart(fig_q1_evol, width="stretch")

with col_q1_g2:
    df_vol = pd.DataFrame(
        [
            {"Session": "2024", "Indicateur": "Bacheliers admis", "Volume": df_q1_view["bacheliers_2024"].sum()},
            {"Session": "2025", "Indicateur": "Bacheliers admis", "Volume": df_q1_view["bacheliers_2025"].sum()},
            {"Session": "2024", "Indicateur": "Capacités Parcoursup", "Volume": df_q1_view["capa_pcs_2024"].sum()},
            {"Session": "2025", "Indicateur": "Capacités Parcoursup", "Volume": df_q1_view["capa_pcs_2025"].sum()},
        ]
    )
    fig_q1_vol = px.bar(
        df_vol,
        x="Indicateur",
        y="Volume",
        color="Session",
        barmode="group",
        text_auto=True,
        color_discrete_map=COULEURS_ANNEES,
        title=f"Volumes 2024 vs 2025 ({academie})",
        labels={"Indicateur": "", "Volume": "Effectif / Places", "Session": "Session"},
    )
    fig_q1_vol.update_traces(texttemplate="%{y:,.0f}", textposition="outside")
    fig_q1_vol.update_layout(legend_title_text="")
    _appliquer_charte_plotly(fig_q1_vol)
    st.plotly_chart(fig_q1_vol, width="stretch")

st.dataframe(df_q1_table, width="stretch", hide_index=True)

st.subheader("Résultat et interprétation")
st.markdown(
    "- **Amiens :** bacheliers **+0,39 %** (18 819 → 18 892) contre des capacités "
    "en baisse de **-1,34 %** (16 566 → 16 344), soit un ratio qui passe de **0,88** "
    "à **0,87** place par bachelier.\n"
    "- **Lille :** bacheliers **-0,39 %** (41 957 → 41 794) et capacités **-0,30 %** "
    "(58 650 → 58 473) ; le ratio reste stable à **1,40** place par bachelier malgré "
    "une hausse marquée des vœux (**+7,81 %**).\n"
    "- **Conclusion :** l'offre locale de places évolue peu et reste rigide face "
    "à la dynamique de la demande sur Parcoursup."
)

st.divider()

# ==============================================================================
# QUESTION 2 — RÉPARTITION PAR VOIE : NOUVEAUX BACHELIERS VS ADMIS PARCOURSUP
# ==============================================================================

st.header("2. Répartition par voie : bacheliers vs néobacheliers admis sur Parcoursup")
st.markdown(
    "*La répartition des nouveaux bacheliers selon la voie générale, technologique "
    "ou professionnelle correspond-elle à celle des néobacheliers admis sur Parcoursup ?*"
)
st.markdown(
    "**Description :** compare, par académie, session et voie (`Général`, "
    "`Technologique`, `Professionnel`), la répartition des nouveaux bacheliers à "
    "celle des néobacheliers admis sur Parcoursup, avec l'écart de parts en points "
    "et le ratio admis Parcoursup / bacheliers."
)
with st.expander("Voir la requête SQL (Question 2)"):
    st.code(REQ_Q2.strip(), language="sql")

df_q2_filtre = _filtrer_df_sql(df_q2_sql, annee, academie)
q2_agg = (
    df_q2_filtre.groupby("type_bac", as_index=False)[["bacheliers_admis", "admis_pcs_neobac"]]
    .sum()
)
tot_bac_q2 = q2_agg["bacheliers_admis"].sum()
tot_pcs_q2 = q2_agg["admis_pcs_neobac"].sum()

lignes_q2 = []
for v in ORDRE_VOIES:
    sub = q2_agg[q2_agg["type_bac"] == v]
    eff_bac = float(sub["bacheliers_admis"].sum())
    eff_pcs = float(sub["admis_pcs_neobac"].sum())
    part_bac = _safe_pct(eff_bac, tot_bac_q2)
    part_pcs = _safe_pct(eff_pcs, tot_pcs_q2)
    lignes_q2.append(
        {
            "Voie": v,
            "Bacheliers admis": int(round(eff_bac)),
            "Part au Bac (%)": round(part_bac, 2) if not pd.isna(part_bac) else np.nan,
            "Néobacheliers admis Parcoursup": int(round(eff_pcs)),
            "Part admis Parcoursup (%)": round(part_pcs, 2) if not pd.isna(part_pcs) else np.nan,
            "Écart Parcoursup - Bac (pts)": (
                round(part_pcs - part_bac, 2)
                if not pd.isna(part_bac) and not pd.isna(part_pcs)
                else np.nan
            ),
            "Ratio admis PCS / bacheliers (%)": round(_safe_pct(eff_pcs, eff_bac), 2),
        }
    )

df_q2_table = pd.DataFrame(lignes_q2)

col_q2_g1, col_q2_g2 = st.columns(2)

with col_q2_g1:
    df_q2_melt = df_q2_table.melt(
        id_vars="Voie",
        value_vars=["Part au Bac (%)", "Part admis Parcoursup (%)"],
        var_name="Source",
        value_name="Part (%)",
    )
    df_q2_melt["Source"] = df_q2_melt["Source"].map(
        {
            "Part au Bac (%)": "Baccalauréat (bacheliers)",
            "Part admis Parcoursup (%)": "Parcoursup (néobacheliers admis)",
        }
    )
    fig_q2_part = px.bar(
        df_q2_melt,
        x="Voie",
        y="Part (%)",
        color="Source",
        barmode="group",
        category_orders={"Voie": ORDRE_VOIES},
        color_discrete_map=COULEURS_SOURCES,
        text_auto=".1f",
        title="Structure par voie : Baccalauréat vs Admis Parcoursup (%)",
    )
    fig_q2_part.update_traces(texttemplate="%{y:.1f} %", textposition="outside")
    fig_q2_part.update_layout(legend_title_text="", yaxis_range=[0, 82])
    _appliquer_charte_plotly(fig_q2_part, is_pct=True)
    st.plotly_chart(fig_q2_part, width="stretch")

with col_q2_g2:
    fig_q2_ecart = px.bar(
        df_q2_table,
        x="Voie",
        y="Écart Parcoursup - Bac (pts)",
        color="Voie",
        category_orders={"Voie": ORDRE_VOIES},
        color_discrete_map=COULEURS_VOIES,
        text_auto=".2f",
        title="Sur- ou sous-représentation sur Parcoursup (points de %)",
    )
    fig_q2_ecart.add_hline(y=0, line_dash="dash", line_color=GRIS_PLUME)
    fig_q2_ecart.update_traces(texttemplate="%{y:+.1f} pts", textposition="outside")
    fig_q2_ecart.update_layout(showlegend=False)
    _appliquer_charte_plotly(fig_q2_ecart)
    st.plotly_chart(fig_q2_ecart, width="stretch")

st.dataframe(df_q2_table, width="stretch", hide_index=True)

st.subheader("Résultat et interprétation")
st.markdown(
    "- **Sur-représentation nette de la voie générale** (+10 à +17 points sur "
    "Parcoursup par rapport à son poids au baccalauréat).\n"
    "- **Sous-représentation marquée de la voie professionnelle** (-12 à -16 points), "
    "qui reflète une orientation plus fréquente vers l'apprentissage (hors jeu de "
    "données Parcoursup) ou l'insertion professionnelle directe.\n"
    "- **Mobilité entrante :** à Lille, le ratio admis Parcoursup / bacheliers "
    "généraux atteint **113,34 %** en 2025 (forte attractivité hors académie), "
    "contre environ **30 à 37 %** en voie professionnelle."
)

st.divider()

# ==============================================================================
# QUESTION 3 — DIFFÉRENCES ENTRE ACADÉMIES : RÉUSSITE AU BAC VS ACCÈS AU SUPÉRIEUR
# ==============================================================================

st.header("3. Comparaison des académies : réussite au bac et accès au supérieur")
st.markdown(
    "*Les différences de réussite au bac entre Lille et Amiens s'accompagnent-elles "
    "de différences dans l'accès aux formations du supérieur ?*"
)
st.markdown(
    "**Description :** rapproche, par académie et session, le taux de réussite au "
    "baccalauréat des principaux indicateurs d'accès au supérieur : capacités, "
    "pression des vœux, taux de remplissage, mobilité géographique (part d'admis "
    "issus de la même académie) et taux d'absorption locale."
)
with st.expander("Voir la requête SQL (Question 3)"):
    st.code(REQ_Q3.strip(), language="sql")

if academie != "Toutes les académies":
    st.caption(
        "Pour comparer les deux territoires, cette section affiche toujours "
        f"**Lille** et **Amiens** sur le périmètre d'année sélectionné (**{annee}**)."
    )

df_q3_filtre = _filtrer_df_sql(df_q3_sql, annee, "Toutes les académies")

lignes_q3 = []
for aca in ["Lille", "Amiens"]:
    sub = df_q3_filtre[df_q3_filtre["academie"] == aca]
    b_pres = sub["bac_presents"].sum()
    b_adm = sub["bacheliers_admis"].sum()
    capa = sub["capacite_pcs"].sum()
    voeux = sub["voeux_pcs"].sum()
    admis_tot = sub["total_admis_pcs"].sum()
    neobac = sub["admis_neobac"].sum()
    meme_acad = sub["admis_neobac_meme_acad"].sum()
    prop_nb = sub["prop_neobac_tot"].sum()
    voe_nb = sub["voeux_neobac_pp_tot"].sum()

    lignes_q3.append(
        {
            "Académie": aca,
            "Taux de réussite au Bac (%)": round(_safe_pct(b_adm, b_pres), 2),
            "Bacheliers admis": int(round(b_adm)),
            "Capacités Parcoursup": int(round(capa)),
            "Capacités / Bachelier": round(capa / b_adm, 2) if b_adm else np.nan,
            "Pression (vœux / place)": round(voeux / capa, 2) if capa else np.nan,
            "Taux de remplissage (%)": round(_safe_pct(admis_tot, capa), 2),
            "Admis issus de l'académie (%)": round(_safe_pct(meme_acad, neobac), 2),
            "Taux d'absorption locale (%)": round(_safe_pct(meme_acad, b_adm), 2),
            "Taux de proposition néobac PP (%)": round(_safe_pct(prop_nb, voe_nb), 2),
        }
    )

df_q3_table = pd.DataFrame(lignes_q3)

col_q3_g1, col_q3_g2 = st.columns(2)

with col_q3_g1:
    df_q3_taux = df_q3_table.melt(
        id_vars="Académie",
        value_vars=[
            "Taux de réussite au Bac (%)",
            "Taux de remplissage (%)",
            "Admis issus de l'académie (%)",
            "Taux d'absorption locale (%)",
        ],
        var_name="Indicateur",
        value_name="Pourcentage (%)",
    )
    fig_q3_taux = px.bar(
        df_q3_taux,
        x="Indicateur",
        y="Pourcentage (%)",
        color="Académie",
        barmode="group",
        color_discrete_map=COULEURS_ACADEMIES,
        text_auto=".1f",
        title="Réussite au Bac, remplissage et ancrage territorial (%)",
    )
    fig_q3_taux.update_traces(texttemplate="%{y:.1f} %", textposition="outside")
    fig_q3_taux.update_layout(xaxis_title="", yaxis_range=[0, 108])
    _appliquer_charte_plotly(fig_q3_taux, is_pct=True)
    st.plotly_chart(fig_q3_taux, width="stretch")

with col_q3_g2:
    df_q3_tension = df_q3_table.melt(
        id_vars="Académie",
        value_vars=[
            "Pression (vœux / place)",
            "Capacités / Bachelier"
        ],
        var_name="Indicateur",
        value_name="Ratio",
    )

    fig_q3_tension = px.bar(
        df_q3_tension,
        x="Indicateur",
        y="Ratio",
        color="Académie",
        barmode="group",
        color_discrete_map=COULEURS_ACADEMIES,
        text_auto=".2f",
        title="Tension de la demande et offre relative (ratios)",
    )

    fig_q3_tension.update_traces(
        textposition="outside"
    )

    fig_q3_tension.update_layout(
        xaxis_title=""
    )

    _appliquer_charte_plotly(fig_q3_tension)

    st.plotly_chart(fig_q3_tension, width="stretch")

st.dataframe(df_q3_table, width="stretch", hide_index=True)
st.subheader("Résultat et interprétation")
st.markdown(
    "- **Réussite au bac :** supérieure à **Lille** (+1,37 pt en 2024 et +1,41 pt "
    "en 2025 par rapport à Amiens).\n"
    "- **Capacité d'absorption locale :** nettement plus élevée à Lille "
    "(**65,84 %** des bacheliers absorbés localement contre **45,66 %** à Amiens "
    "en 2025), portée par une offre universitaire plus dense.\n"
    "- **Tension vs remplissage :** la pression des vœux est plus forte à Lille "
    "(**13,70** vs **11,65** vœux/place), tandis que le taux de remplissage global "
    "est plus élevé à Amiens (**89,95 %** vs **85,60 %**)."
)

st.divider()

# ==============================================================================
# QUESTION 4 — ÉCARTS ENTRE TYPES DE BAC : DU BAC AUX ADMISSIONS PARCOURSUP
# ==============================================================================

st.header("4. Écarts selon le type de bac : du baccalauréat aux admissions Parcoursup")
st.markdown(
    "*Les écarts observés entre les types de bac lors de l'analyse des résultats "
    "du baccalauréat se retrouvent-ils dans les admissions sur Parcoursup ?*"
)
st.markdown(
    "**Description :** compare, pour chaque type de bac (`Général`, "
    "`Technologique`, `Professionnel`), le taux de réussite au baccalauréat aux "
    "étapes agrégées sur Parcoursup : taux de classement en phase principale, "
    "propositions par rapport aux vœux, taux d'acceptation et part parmi les admis."
)
with st.expander("Voir la requête SQL (Question 4)"):
    st.code(REQ_Q4.strip(), language="sql")

df_q4_filtre = _filtrer_df_sql(df_q4_sql, annee, academie)
q4_agg = (
    df_q4_filtre.groupby("type_bac", as_index=False)[
        ["bac_presents", "bacheliers_admis", "voeux_pp", "classes_pp", "propositions", "admis_pcs"]
    ]
    .sum()
)
tot_admis_q4 = q4_agg["admis_pcs"].sum()

lignes_q4 = []
for v in ORDRE_VOIES:
    sub = q4_agg[q4_agg["type_bac"] == v]
    b_pres = float(sub["bac_presents"].sum())
    b_adm = float(sub["bacheliers_admis"].sum())
    voe_pp = float(sub["voeux_pp"].sum())
    cla_pp = float(sub["classes_pp"].sum())
    prop = float(sub["propositions"].sum())
    acc = float(sub["admis_pcs"].sum())

    lignes_q4.append(
        {
            "Type de bac": v,
            "Réussite au Bac (%)": round(_safe_pct(b_adm, b_pres), 2),
            "Taux de classement PP (%)": round(_safe_pct(cla_pp, voe_pp), 2),
            "Propositions / vœux PP (%)": round(_safe_pct(prop, voe_pp), 2),
            "Admis / propositions (%)": round(_safe_pct(acc, prop), 2),
            "Part dans les admis néobacheliers (%)": round(_safe_pct(acc, tot_admis_q4), 2),
            "Ratio admis PCS / bacheliers (%)": round(_safe_pct(acc, b_adm), 2),
        }
    )

df_q4_table = pd.DataFrame(lignes_q4)

df_q4_melt = df_q4_table.melt(
    id_vars="Type de bac",
    value_vars=[
        "Réussite au Bac (%)",
        "Taux de classement PP (%)",
        "Propositions / vœux PP (%)",
        "Part dans les admis néobacheliers (%)",
    ],
    var_name="Étape",
    value_name="Pourcentage (%)",
)

fig_q4 = px.bar(
    df_q4_melt,
    x="Étape",
    y="Pourcentage (%)",
    color="Type de bac",
    barmode="group",
    category_orders={"Type de bac": ORDRE_VOIES},
    color_discrete_map=COULEURS_VOIES,
    text_auto=".1f",
    title="Comparaison des trajectoires agrégées par type de bac (%)",
)
fig_q4.update_traces(texttemplate="%{y:.1f} %", textposition="outside")
fig_q4.update_layout(xaxis_title="", yaxis_range=[0, 108])
_appliquer_charte_plotly(fig_q4, is_pct=True)
st.plotly_chart(fig_q4, width="stretch")

st.dataframe(df_q4_table, width="stretch", hide_index=True)

st.subheader("Résultat et interprétation")
st.markdown(
    "- **Hiérarchie conservée et amplifiée :** l'ordre **Général > Technologique > "
    "Professionnel** observé dans la réussite au baccalauréat se retrouve et "
    "s'accentue dans le classement, les propositions et les volumes d'admission "
    "sur Parcoursup.\n"
    "- **Arbitrage des propositions :** le taux d'acceptation des propositions "
    "(`admis / propositions`) est en revanche plus élevé chez les bacheliers "
    "professionnels (~24–25 %) que chez les bacheliers généraux (~14–16 %), ces "
    "derniers recevant davantage de propositions multiples entre lesquelles ils arbitrent."
)
