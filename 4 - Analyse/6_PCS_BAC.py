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
# Axe 6 : Croisement Baccalauréat & Parcoursup (2024 - 2025)
# Objectif : mettre en relation les résultats du baccalauréat et l'accès aux
# formations du supérieur dans les académies de Lille et d'Amiens.
# Note méthodologique : Aucun suivi individuel n'est possible entre les deux
# jeux de données ; les comparaisons reposent sur des agrégats par académie,
# session et type de bac, en intégrant les indicateurs de mobilité géographique.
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
req_q1 = """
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
req_q2 = """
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
req_q3 = """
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
        ROUND(AVG(p.pct_acc_debutpp), 2) AS pct_admis_debut_pp_moyen,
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
    b.taux_reussite_bac_pct,
    b.bacheliers_admis,
    p.capacite_pcs,
    p.pression_voeux_par_place,
    p.taux_remplissage_pcs_pct,
    p.admis_neobac,
    p.admis_neobac_meme_acad,
    p.part_meme_academie_pct,
    ROUND(p.admis_neobac * 100.0 / NULLIF(b.bacheliers_admis, 0), 2) AS ratio_neobac_admis_sur_bacheliers_pct,
    ROUND(p.admis_neobac_meme_acad * 100.0 / NULLIF(b.bacheliers_admis, 0), 2) AS taux_absorption_locale_pct,
    p.part_neobac_parmi_admis_pct,
    p.taux_proposition_neobac_pp_pct,
    p.pct_admis_debut_pp_moyen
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
req_q4 = """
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
    bv.taux_reussite_bac_pct,
    bv.bacheliers_admis,
    pf.voeux_pp,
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
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1 = client.query(req_q1)
    df_q2 = client.query(req_q2)
    df_q3 = client.query(req_q3)
    df_q4 = client.query(req_q4)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Question 1 : Évolution bacheliers vs capacités d'accueil", df_q1),
#     ("Question 2 : Répartition par voie (Bac vs Admis Parcoursup)", df_q2),
#     ("Question 3 : Réussite au bac vs accès au supérieur (Lille vs Amiens)", df_q3),
#     ("Question 4 : Écarts entre types de bac (Bac vs Parcoursup)", df_q4),
# ]

# afficher_resultats(resultats)
