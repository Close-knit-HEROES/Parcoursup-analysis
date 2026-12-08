# import des packages
import sys
from pathlib import Path

# Permet de trouver affichage.py et snowflake_client.py même s'ils sont à la racine du projet
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(override=True)

from affichage import afficher_resultats
from snowflake_client import SnowflakeClient

# connexion centralisée
client = SnowflakeClient()

# ==============================================================================
# PROJET PARCOURSUP 2024 - 2025
# AXE 5 : DISPARITÉS SOCIALES ET DE GENRE
# Issue GitHub : #83 | Auteur : Emilie Farah (source : Axe_5.sql)
# ==============================================================================
# OBJECTIF :
# Identifier les éventuelles différences d'accès aux formations selon le sexe
# et le statut de boursier.
# Périmètre : Académies de Lille et d'Amiens, Sessions 2024 et 2025.

# ==============================================================================
# QUESTION 1 : Les filles et les garçons formulent-ils autant de voeux et se
# dirigent-ils vers les mêmes formations ?
# ==============================================================================

# ------------------------------------------------------------------------------
# 1A - Répartition du nombre de voeux selon le sexe
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les voeux par session et sépare ceux des filles (voe_tot_f) de
# ceux des garçons (voe_tot − voe_tot_f), avec la part de chaque sexe.
# Table utilisée : effectif_general
q1a_voeux_par_sexe = """
SELECT
    eg.session,
    SUM(eg.voe_tot) AS total_des_voeux,
    SUM(eg.voe_tot_f) AS voeux_filles,
    SUM(eg.voe_tot - eg.voe_tot_f) AS voeux_garcons,
    ROUND(SUM(eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    ROUND(SUM(eg.voe_tot - eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_garcons
FROM effectif_general eg
GROUP BY eg.session
ORDER BY eg.session ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Les filles représentent la majorité des voeux sur les deux années : leur part
# passe de 56,55 % en 2024 à 57,04 % en 2025 (+0,49 point). Le nombre de voeux
# augmente pour les deux sexes et la répartition reste relativement stable.
# Limite : un candidat pouvant formuler plusieurs voeux, on ne peut pas comparer
# le nombre de voeux par candidat selon le sexe.

# ------------------------------------------------------------------------------
# 1B - Répartition des voeux selon le sexe et la formation
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Même calcul que 1A, détaillé par formation (lib_for_voe_ins), pour voir vers
# quelles formations se dirigent les filles et les garçons.
# Tables utilisées : effectif_general, formation
# Tris complémentaires possibles : voeux_filles DESC / voeux_garcons DESC.
q1b_voeux_sexe_formation = """
SELECT
    eg.session,
    SUM(eg.voe_tot) AS total_des_voeux,
    SUM(eg.voe_tot_f) AS voeux_filles,
    SUM(eg.voe_tot - eg.voe_tot_f) AS voeux_garcons,
    ROUND(SUM(eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    ROUND(SUM(eg.voe_tot - eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_garcons,
    f.lib_for_voe_ins
FROM effectif_general eg
JOIN formation f
    ON eg.cod_aff_form = f.cod_aff_form
    AND eg.session = f.session
GROUP BY eg.session, f.lib_for_voe_ins
ORDER BY eg.session ASC, total_des_voeux DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Les formations de santé occupent les deux premières places chez les filles comme
# chez les garçons en 2024 et 2025. Des écarts nets apparaissent sur les autres choix :
# - Filles davantage présentes en psychologie (83,86 % -> 84,38 %), droit et sciences
#   pour la santé.
# - Garçons davantage représentés dans les formations d'ingénieurs, scientifiques et
#   sportives (STAPS portail : 67,37 % -> 69,79 % de voeux masculins).
# Limite : dépend de l'offre de formation et n'explique pas les motivations.

# ------------------------------------------------------------------------------
# QUESTION 2 : La proportion de filles parmi les admis correspond-elle à leur
# proportion parmi les candidats ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Compare la part des filles parmi les voeux (effectif_general) à leur part
# parmi les admis, estimée par une moyenne de pct_f pondérée par le nombre
# d'admis (acc_pp + acc_pc).
# Tables utilisées : effectif_general, admis
q2_proportion_filles_admis = """
SELECT
    eg.session,
    ROUND(SUM(eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(
        SUM((a.acc_pp + a.acc_pc) * a.pct_f) * 1.0
        / NULLIF(SUM(a.acc_pp + a.acc_pc), 0),
        2
    ) AS pct_filles_admises
FROM effectif_general eg
JOIN admis a
    ON eg.cod_aff_form = a.cod_aff_form
    AND eg.session = a.session
GROUP BY eg.session
ORDER BY eg.session ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Les filles sont majoritaires parmi les admis en 2024 (54,94 %) et en 2025 (55,13 %).
# Toutefois, leur part parmi les admis est inférieure à leur part parmi les voeux :
# écart de -1,61 point en 2024 et de -1,91 point en 2025 (+0,30 pt de creusement).
# Limites : ne permet pas de conclure à une discrimination ; pct_filles_admises est
# une estimation obtenue par moyenne pondérée. Contrôle des valeurs NULL à effectuer.

# ------------------------------------------------------------------------------
# QUESTION 3 : Observe-t-on des différences dans les taux de classement en phase
# principale entre boursiers et non-boursiers, à type de bac équivalent ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de classement en phase principale (classés / voeux) des
# boursiers et des non-boursiers, séparément pour chaque type de bac (général,
# technologique, professionnel).
# Tables utilisées : effectif_phase_principale, classement_etablissement
q3_classement_boursiers_bac = """
SELECT
    ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2) AS boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2) AS non_boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2) AS boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2) AS non_boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2) AS boursiers_bac_professionnel,
    ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2) AS non_boursiers_bac_professionnel
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
    ON epp.cod_aff_form = ce.cod_aff_form
    AND epp.session = ce.session;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Sur 2024 et 2025 cumulées :
# - Bac général : taux quasi identiques (84,59 % boursiers vs 84,58 % non-boursiers).
# - Bac technologique : 73,43 % vs 79,93 % (écart de -6,50 points).
# - Bac professionnel : 75,97 % vs 79,58 % (écart de -3,61 points).
#
# Qualité, anomalie et analyse de sensibilité :
# Aucune valeur NULL dans les 12 colonnes, aucun effectif négatif. Une seule ligne
# présente un nombre de classés > candidats : formation 25331 (2024, Amiens, Licence
# Arts plastiques - Histoire de l'Art et Archéologie) avec 53 classés pour 52
# non-boursiers en bac technologique (101,92 %).
# Son exclusion temporaire modifie au maximum les taux arrondis de 0,01 pt
# (84,58 / 84,57 ; 73,42 / 79,93 ; 75,97 / 79,57), sans impact sur les conclusions.

# ------------------------------------------------------------------------------
# QUESTION 4 : À formations comparables, les candidats boursiers et non-boursiers
# présentent-ils les mêmes taux de classement en phase principale ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule les mêmes taux par formation et par session, avec le nombre de
# boursiers et de non-boursiers, puis l'écart (boursiers − non-boursiers)
# uniquement lorsque chaque groupe compte au moins 10 candidats. La formation
# 25331 (2024), anomalie de données, est exclue.
# Tables utilisées : effectif_phase_principale, classement_etablissement, formation
q4_classement_formations_comparables = """
WITH taux_classement AS (
    SELECT
        f.cod_aff_form,
        f.lib_for_voe_ins,
        f.session,
        SUM(epp.nb_voe_pp_bg_brs) AS nb_boursiers_bg,
        SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs) AS nb_non_boursiers_bg,
        SUM(epp.nb_voe_pp_bt_brs) AS nb_boursiers_bt,
        SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs) AS nb_non_boursiers_bt,
        SUM(epp.nb_voe_pp_bp_brs) AS nb_boursiers_bp,
        SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs) AS nb_non_boursiers_bp,
        ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2) AS boursiers_bac_general,
        ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2) AS non_boursiers_bac_general,
        ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2) AS boursiers_bac_technologique,
        ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2) AS non_boursiers_bac_technologique,
        ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2) AS boursiers_bac_professionnel,
        ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2) AS non_boursiers_bac_professionnel
    FROM effectif_phase_principale epp
    JOIN classement_etablissement ce
        ON epp.cod_aff_form = ce.cod_aff_form
        AND epp.session = ce.session
    JOIN formation f
        ON epp.cod_aff_form = f.cod_aff_form
        AND epp.session = f.session
    GROUP BY f.cod_aff_form, f.lib_for_voe_ins, f.session
)
SELECT
    *,
    CASE
        WHEN nb_boursiers_bg >= 10 AND nb_non_boursiers_bg >= 10
        THEN boursiers_bac_general - non_boursiers_bac_general
    END AS ecart_bg,
    CASE
        WHEN nb_boursiers_bt >= 10 AND nb_non_boursiers_bt >= 10
        THEN boursiers_bac_technologique - non_boursiers_bac_technologique
    END AS ecart_bt,
    CASE
        WHEN nb_boursiers_bp >= 10 AND nb_non_boursiers_bp >= 10
        THEN boursiers_bac_professionnel - non_boursiers_bac_professionnel
    END AS ecart_bp
FROM taux_classement
WHERE NOT (cod_aff_form = '25331' AND session = 2024);
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Comparaison intra-formation (seuil >= 10 boursiers et >= 10 non-boursiers,
# formation 25331 en 2024 exclue temporairement) :
# Écarts moyens provisoires : bac général -6,41 pts ; bac techno -5,03 pts ;
# bac professionnel -2,29 pts. En moyenne non pondérée par formation-session, les
# boursiers ont des taux de classement inférieurs pour les trois types de bac.
# Limites : seuil de 10 purement méthodologique ; ne démontre pas une discrimination.

# ==============================================================================
# QUESTION 5 : Ces écarts varient-ils selon l'académie et entre 2024 et 2025 ?
# ==============================================================================

# ------------------------------------------------------------------------------
# 5A - Comparaison des écarts selon le statut de boursier
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule les taux de classement boursiers / non-boursiers et leurs écarts par
# académie et par session (formation 25331 en 2024 exclue).
# Tables utilisées : effectif_phase_principale, classement_etablissement, localisation
q5a_ecarts_boursiers_acad_annee = """
WITH taux_classement AS (
    SELECT
        l.acad_mies,
        l.session,
        ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2) AS boursiers_bac_general,
        ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2) AS non_boursiers_bac_general,
        ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2) AS boursiers_bac_technologique,
        ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2) AS non_boursiers_bac_technologique,
        ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2) AS boursiers_bac_professionnel,
        ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 / NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2) AS non_boursiers_bac_professionnel
    FROM effectif_phase_principale epp
    JOIN classement_etablissement ce
        ON epp.cod_aff_form = ce.cod_aff_form
        AND epp.session = ce.session
    JOIN localisation l
        ON epp.cod_aff_form = l.cod_aff_form
        AND epp.session = l.session
    WHERE NOT (epp.cod_aff_form = '25331' AND epp.session = 2024)
    GROUP BY l.acad_mies, l.session
)
SELECT
    *,
    ROUND(boursiers_bac_general - non_boursiers_bac_general, 2) AS ecart_bg,
    ROUND(boursiers_bac_technologique - non_boursiers_bac_technologique, 2) AS ecart_bt,
    ROUND(boursiers_bac_professionnel - non_boursiers_bac_professionnel, 2) AS ecart_bp
FROM taux_classement
ORDER BY acad_mies, session ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# - Bac général : écarts faibles, favorables aux boursiers à Amiens et légèrement
#   défavorables à Lille.
# - Bac technologique : systématiquement défavorables aux boursiers dans les deux
#   académies et années, plus marqués à Lille qu'à Amiens.
# - Bac professionnel : défavorables dans les deux académies ; à Lille, l'écart se
#   creuse de -1,43 à -4,92 pts entre 2024 et 2025 (aggravation de 3,49 pts).
# Sensibilité (25331 exclue à Amiens 2024) : variation <= 0,07 pt sur taux et 0,03 pt
# sur écarts. Agrégats par académie/année (pas à formations équivalentes).

# ------------------------------------------------------------------------------
# 5B - Comparaison des écarts selon le sexe
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule, par académie et par session, la part de filles parmi les voeux et
# parmi les admis (estimée par moyenne pondérée), puis l'écart (admises −
# voeux).
# Tables utilisées : effectif_general, admis, localisation
q5b_ecarts_sexe_acad_annee = """
WITH taux_filles AS (
    SELECT
        l.acad_mies,
        l.session,
        ROUND(SUM(eg.voe_tot_f) * 100.0 / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
        SUM(a.acc_pp + a.acc_pc) AS total_admis,
        ROUND(
            SUM((a.acc_pp + a.acc_pc) * a.pct_f) * 1.0
            / NULLIF(SUM(a.acc_pp + a.acc_pc), 0),
            2
        ) AS pct_filles_admises
    FROM effectif_general eg
    JOIN admis a
        ON eg.cod_aff_form = a.cod_aff_form
        AND eg.session = a.session
    JOIN localisation l
        ON eg.cod_aff_form = l.cod_aff_form
        AND eg.session = l.session
    GROUP BY l.acad_mies, l.session
)
SELECT
    *,
    ROUND(pct_filles_admises - pct_filles, 2) AS ecart_filles
FROM taux_filles
ORDER BY acad_mies, session ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Interprétation des résultats :
# Dans les deux académies et sur les deux années, la part de filles parmi les admis
# est inférieure à leur part parmi les voeux :
# - Amiens : -1,98 pt (2024) -> -2,82 pts (2025), soit un creusement de 0,84 pt.
# - Lille  : -1,50 pt (2024) -> -1,70 pt (2025), soit un creusement de 0,20 pt.
# L'écart est plus fort à Amiens qu'à Lille et augmente dans les deux académies.
# Limites : voeux != candidats uniques ; part admises estimée par moyenne pondérée.
# Contrôles restant à effectuer : valeurs NULL (Q2, Q5B), confirmation de 25331 (Q3/Q5A),
# calcul SQL des écarts moyens (Q4).

# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1a = client.query(q1a_voeux_par_sexe)
    df_q1b = client.query(q1b_voeux_sexe_formation)
    df_q2 = client.query(q2_proportion_filles_admis)
    df_q3 = client.query(q3_classement_boursiers_bac)
    df_q4 = client.query(q4_classement_formations_comparables)
    df_q5a = client.query(q5a_ecarts_boursiers_acad_annee)
    df_q5b = client.query(q5b_ecarts_sexe_acad_annee)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Q1A. Répartition des voeux par sexe", df_q1a),
#     ("Q1B. Voeux par sexe et formation", df_q1b, 20),
#     ("Q2. Proportion de filles parmi les voeux vs les admis", df_q2),
#     ("Q3. Taux de classement boursiers vs non-boursiers par bac", df_q3),
#     ("Q4. Écarts intra-formation boursiers vs non-boursiers", df_q4, 15),
#     ("Q5A. Écarts boursiers vs non-boursiers par académie et session", df_q5a),
#     ("Q5B. Écarts filles (admis vs voeux) par académie et session", df_q5b),
# ]

# afficher_resultats(resultats)