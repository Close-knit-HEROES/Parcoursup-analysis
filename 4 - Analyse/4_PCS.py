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
# AXE : Type de baccalauréat et accès aux formations du supérieur
# Périmètre : Lille et Amiens, 2024 et 2025 (données déjà filtrées).
# (source : analyse4_pcs.sql)
# ==============================================================================
# bg : bac général
# bt : bac technologique
# bp : bac professionnel
# nb_voe_pp : candidatures en phase principale
# nb_voe_pc : phase complémentaire
# prop_tot : candidats ayant reçu une proposition, acceptée ou non.
# acc : admis
# cod_aff_form : code de formation
# session : année.
# Les jointures utilisent le code de formation et la session pour éviter
# de mélanger les années. Les taux portent sur les candidatures cumulées,
# non sur des personnes distinctes. NULLIF évite la division par zéro.

# ------------------------------------------------------------------------------
# QUESTION 1 : Quelles formations sont les plus demandées selon le bac ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Compte, pour chaque intitulé de formation, les vœux de phase principale des
# bacheliers généraux, technologiques et professionnels, triés par vœux
# généraux décroissants.
# lib_for_voe_ins : intitulé détaillé de la formation.
q1_formations_demandees_bac = """
SELECT
    f.lib_for_voe_ins AS formation,
    SUM(e.nb_voe_pp_bg) AS voeux_generaux,
    SUM(e.nb_voe_pp_bt) AS voeux_technologiques,
    SUM(e.nb_voe_pp_bp) AS voeux_professionnels
FROM formation f
INNER JOIN effectif_phase_principale e
    ON f.cod_aff_form = e.cod_aff_form
    AND f.session = e.session
GROUP BY f.lib_for_voe_ins
ORDER BY voeux_generaux DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : 516 intitulés.
# Général : PASS 151611 ; infirmier 54570 ; ingénieur bac général 47172.
# Technologique : infirmier 49141 ; BUT techniques de commercialisation 11702 ; BTS MCO 10313.
# Professionnel : infirmier 34174 ; BTS MCO 8651 ; BTS NDRC 6956.
# Les BTS figurent parmi les formations les plus demandées par les bacs pro,
# les BUT et BTS par les bacs techno, la santé et les formations longues par les généraux.
# Limites : phase principale uniquement, effectifs différents selon le bac,
# variantes d'intitulés non regroupées ; les volumes ne mesurent pas seuls les préférences.

# ------------------------------------------------------------------------------
# QUESTION 2 : Observe-t-on des différences dans les taux de proposition ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# e : effectifs phase principale
# c : effectifs phase complémentaire
# p : propositions
# On additionne les deux phases car prop_tot ne distingue pas les phases.
q2_taux_proposition_bac = """
SELECT
    SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg) AS voeux_generaux,
    SUM(p.prop_tot_bg) AS propositions_generales,
    ROUND(100.0 * SUM(p.prop_tot_bg) / NULLIF(SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg), 0), 2) AS taux_general,
    SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt) AS voeux_technologiques,
    SUM(p.prop_tot_bt) AS propositions_technologiques,
    ROUND(100.0 * SUM(p.prop_tot_bt) / NULLIF(SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt), 0), 2) AS taux_technologique,
    SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp) AS voeux_professionnels,
    SUM(p.prop_tot_bp) AS propositions_professionnelles,
    ROUND(100.0 * SUM(p.prop_tot_bp) / NULLIF(SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp), 0), 2) AS taux_professionnel
FROM effectif_phase_principale e
INNER JOIN effectif_phase_complementaire c
    ON e.cod_aff_form = c.cod_aff_form
    AND e.session = c.session
INNER JOIN proposition p
    ON e.cod_aff_form = p.cod_aff_form
    AND e.session = p.session;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats (candidatures ; propositions ; taux) :
# Général : 1002413 ; 452671 ; 45.16 %.
# Technologique : 248484 ; 94918 ; 38.20 %.
# Professionnel : 127858 ; 52753 ; 41.26 %.
# Écart général/technologique : 6.96 points. Le bac pro arrive deuxième.
# Les formations demandées peuvent expliquer une partie des écarts.

# ------------------------------------------------------------------------------
# QUESTION 3 : À formations équivalentes, quels bacs ont les meilleurs taux ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Même calcul que Q2, regroupé par intitulé de formation.
# HAVING filtre les résultats après GROUP BY, contrairement à WHERE
# qui filtre les lignes avant le regroupement. On conserve au moins
# 30 candidatures par type de bac pour limiter les effets des faibles effectifs.
# Ce seuil est un choix méthodologique, pas une garantie statistique.
q3_taux_formations_equivalentes = """
SELECT
    f.lib_for_voe_ins AS formation,
    SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg) AS voeux_generaux,
    ROUND(100.0 * SUM(p.prop_tot_bg) / NULLIF(SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg), 0), 2) AS taux_general,
    SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt) AS voeux_technologiques,
    ROUND(100.0 * SUM(p.prop_tot_bt) / NULLIF(SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt), 0), 2) AS taux_technologique,
    SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp) AS voeux_professionnels,
    ROUND(100.0 * SUM(p.prop_tot_bp) / NULLIF(SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp), 0), 2) AS taux_professionnel
FROM formation f
INNER JOIN effectif_phase_principale e
    ON f.cod_aff_form = e.cod_aff_form
    AND f.session = e.session
INNER JOIN effectif_phase_complementaire c
    ON f.cod_aff_form = c.cod_aff_form
    AND f.session = c.session
INNER JOIN proposition p
    ON f.cod_aff_form = p.cod_aff_form
    AND f.session = p.session
GROUP BY f.lib_for_voe_ins
HAVING SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg) >= 30
   AND SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt) >= 30
   AND SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp) >= 30
ORDER BY formation;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : 238 intitulés. Exemples (général ; techno ; pro) :
# Licence informatique : 73.08 ; 40.16 ; 32.35 %.
# BUT informatique : 35.67 ; 44.28 ; 1.38 %.
# BTS gestion de la PME : 49.37 ; 38.15 ; 64.44 %.
# Infirmier : 52.48 ; 39.54 ; 29.23 %.
# BTS maintenance véhicules, voitures particulières : 10.37 ; 52.63 ; 61.38 %.
# Les généraux ont souvent de meilleurs taux en licence, les technologiques
# en BUT et les professionnels en BTS, avec des exceptions.
# Même intitulé ne signifie pas même établissement ni même année.

# ------------------------------------------------------------------------------
# QUESTION 4 : La répartition des admis correspond-elle à celle des vœux ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# acc_bg, acc_bt, acc_bp : admis issus des trois types de bac.
# CTE effectifs : calcule les volumes par bac.
# CTE totaux : conserve ces volumes et calcule les totaux des trois bacs.
# UNION ALL rassemble verticalement les trois SELECT sans supprimer de lignes.
q4_repartition_voeux_vs_admis = """
WITH effectifs AS (
    SELECT
        SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg) AS voeux_bg,
        SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt) AS voeux_bt,
        SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp) AS voeux_bp,
        SUM(a.acc_bg) AS admis_bg,
        SUM(a.acc_bt) AS admis_bt,
        SUM(a.acc_bp) AS admis_bp
    FROM effectif_phase_principale e
    INNER JOIN effectif_phase_complementaire c
        ON e.cod_aff_form = c.cod_aff_form
        AND e.session = c.session
    INNER JOIN admis a
        ON e.cod_aff_form = a.cod_aff_form
        AND e.session = a.session
),
totaux AS (
    SELECT
        *,
        voeux_bg + voeux_bt + voeux_bp AS total_voeux,
        admis_bg + admis_bt + admis_bp AS total_admis
    FROM effectifs
)
SELECT
    'Général' AS type_bac,
    voeux_bg AS nb_voeux,
    admis_bg AS nb_admis,
    ROUND(100.0 * voeux_bg / NULLIF(total_voeux, 0), 2) AS pct_voeux,
    ROUND(100.0 * admis_bg / NULLIF(total_admis, 0), 2) AS pct_admis
FROM totaux
UNION ALL
SELECT
    'Technologique',
    voeux_bt,
    admis_bt,
    ROUND(100.0 * voeux_bt / NULLIF(total_voeux, 0), 2),
    ROUND(100.0 * admis_bt / NULLIF(total_admis, 0), 2)
FROM totaux
UNION ALL
SELECT
    'Professionnel',
    voeux_bp,
    admis_bp,
    ROUND(100.0 * voeux_bp / NULLIF(total_voeux, 0), 2),
    ROUND(100.0 * admis_bp / NULLIF(total_admis, 0), 2)
FROM totaux;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats (vœux ; admis ; part vœux ; part admis) :
# Général : 1002413 ; 63219 ; 72.70 % ; 67.87 %.
# Technologique : 248484 ; 17981 ; 18.02 % ; 19.30 %.
# Professionnel : 127858 ; 11945 ; 9.27 % ; 12.82 %.
# Totaux : 1378755 candidatures et 93145 admis.
# Écarts de parts (admis moins vœux) : -4.83, +1.28, +3.55 points.
# Les généraux restent majoritaires ; les deux autres bacs ont une part
# des admis supérieure à leur part des candidatures. Ce ne sont pas des taux
# individuels d'admission : une personne peut formuler plusieurs vœux.

# ------------------------------------------------------------------------------
# QUESTION 5 : Les écarts se retrouvent-ils dans les deux académies et années ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# acad_mies : académie de l'établissement (pas celle d'origine du candidat).
# session : année ; GROUP BY académie et session donne quatre groupes.
q5_ecarts_academie_session = """
SELECT
    l.acad_mies AS academie,
    l.session,
    SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg) AS voeux_generaux,
    ROUND(100.0 * SUM(p.prop_tot_bg) / NULLIF(SUM(e.nb_voe_pp_bg + c.nb_voe_pc_bg), 0), 2) AS taux_general,
    SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt) AS voeux_technologiques,
    ROUND(100.0 * SUM(p.prop_tot_bt) / NULLIF(SUM(e.nb_voe_pp_bt + c.nb_voe_pc_bt), 0), 2) AS taux_technologique,
    SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp) AS voeux_professionnels,
    ROUND(100.0 * SUM(p.prop_tot_bp) / NULLIF(SUM(e.nb_voe_pp_bp + c.nb_voe_pc_bp), 0), 2) AS taux_professionnel
FROM localisation l
INNER JOIN effectif_phase_principale e
    ON l.cod_aff_form = e.cod_aff_form
    AND l.session = e.session
INNER JOIN effectif_phase_complementaire c
    ON l.cod_aff_form = c.cod_aff_form
    AND l.session = c.session
INNER JOIN proposition p
    ON l.cod_aff_form = p.cod_aff_form
    AND l.session = p.session
GROUP BY l.acad_mies, l.session
ORDER BY l.acad_mies, l.session;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats (vœux général ; taux ; vœux techno ; taux ; vœux pro ; taux) :
# Amiens 2024 : 85325 ; 48.08 ; 30071 ; 42.44 ; 16215 ; 44.69.
# Amiens 2025 : 87034 ; 46.72 ; 31351 ; 37.99 ; 17117 ; 42.90.
# Lille 2024 : 403465 ; 46.52 ; 92238 ; 39.01 ; 44646 ; 44.30.
# Lille 2025 : 426589 ; 42.97 ; 94824 ; 36.14 ; 49880 ; 36.85.
# Évolution en points (général ; techno ; pro) :
# Amiens : -1.36 ; -4.45 ; -1.79. Lille : -3.55 ; -2.87 ; -7.45.
# Même classement partout : général, professionnel, technologique.
# Amiens présente des taux supérieurs à Lille pour chaque bac et année.
# Tous les taux diminuent et tous les volumes de candidatures augmentent.
# Il faudrait étudier les capacités et propositions pour expliquer ces baisses.

# ==============================================================================
# CONCLUSION GÉNÉRALE
# ==============================================================================
# Le type de bac est associé à des différences de taux de proposition.
# Le classement global varie selon les formations demandées : aucun bac
# n'a systématiquement les meilleurs taux. L'académie et l'année comptent aussi.
# Limites : candidatures cumulées, possibles répétitions entre phases et formations,
# regroupement par intitulé, seuil de 30 choisi pour Q3, autres profils exclus.
# Les résultats ne démontrent ni une causalité ni une préférence des établissements.

# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1 = client.query(q1_formations_demandees_bac)
    df_q2 = client.query(q2_taux_proposition_bac)
    df_q3 = client.query(q3_taux_formations_equivalentes)
    df_q4 = client.query(q4_repartition_voeux_vs_admis)
    df_q5 = client.query(q5_ecarts_academie_session)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Q1. Formations les plus demandées selon le bac", df_q1, 20),
#     ("Q2. Taux de proposition par type de bac", df_q2),
#     ("Q3. Taux à formations équivalentes", df_q3, 20),
#     ("Q4. Répartition des vœux vs admis par type de bac", df_q4),
#     ("Q5. Écarts par académie et par année", df_q5),
# ]

# afficher_resultats(resultats)
