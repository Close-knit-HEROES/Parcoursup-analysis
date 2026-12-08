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
# Objectif : Mettre en relation les résultats du baccalauréat et l'accès aux
# formations du supérieur dans les académies de Lille et d'Amiens (2024-2025).
# Note méthodologique : Aucun suivi individuel n'est possible entre les deux
# jeux de données ; les comparaisons reposent sur des agrégats par académie,
# session et type de bac, en intégrant les indicateurs de mobilité géographique.
# ==============================================================================

# ==============================================================================
# PRÉCAUTION MÉTHODOLOGIQUE
# ==============================================================================
# Les tables `resultats_bac` et Parcoursup ne comportent pas d'identifiant individuel
# permettant de suivre un même élève du lycée vers l'enseignement supérieur.
# De plus, Parcoursup recense les candidats admis dans les formations d'une académie
# (y compris les entrants venus d'autres académies : 21,25 % à Amiens et 23,35 % à
# Lille en 2025), tandis que des bacheliers locaux partent étudier hors académie ou
# hors Parcoursup. Les indicateurs ci-dessous intègrent donc la mobilité (`acc_aca_orig`).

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
# - Amiens :
#   * Bacheliers admis        : 18 819 -> 18 892 (+73 ; +0,39 %)
#   * Capacités Parcoursup    : 16 566 -> 16 344 (-222 places ; -1,34 %)
#   * Ratio places/bachelier  : 0,88 -> 0,87 | Vœux Parcoursup : +0,09 %
#   * Mobilité (même acad.)   : 77,13 % (2024) -> 78,75 % (2025) des néo-bacheliers admis
#   -> Non : alors que le nombre de bacheliers augmente légèrement (+0,39 %), les
#      capacités d'accueil locales reculent de 1,34 % et restent inférieures au vivier
#      local de bacheliers (mobilité sortante vers d'autres académies ou hors Parcoursup).
#
# - Lille :
#   * Bacheliers admis        : 41 957 -> 41 794 (-163 ; -0,39 %)
#   * Capacités Parcoursup    : 58 650 -> 58 473 (-177 places ; -0,30 %)
#   * Ratio places/bachelier  : 1,40 -> 1,40 | Vœux Parcoursup : +7,81 %
#   * Mobilité (même acad.)   : 74,63 % (2024) -> 76,65 % (2025) des néo-bacheliers admis
#   -> Partiellement en proportion : la baisse des capacités (-0,30 %) est très proche
#      de celle des bacheliers (-0,39 %), mais l'offre lilloise excède largement le
#      vivier local (1,40 place/bachelier, attirant ~23 à 25 % d'entrants extérieurs)
#      et n'augmente pas malgré la forte hausse des vœux (+7,81 %).

# ------------------------------------------------------------------------------
# Question 2 : La répartition des nouveaux bacheliers selon la voie (générale,
# technologique, professionnelle) correspond-elle à celle des néobacheliers admis sur Parcoursup ?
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
# Non : il existe un fort déséquilibre en faveur de la voie générale et au détriment
# de la voie professionnelle dans les deux académies et sur les deux sessions :
#
# - Amiens :
#   * 2024 : Général 51,26 % au bac vs 62,57 % des néo-bac admis Parcoursup (+11,30 pts)
#            Techno  20,49 % au bac vs 22,28 % sur Parcoursup (+1,79 pt)
#            Pro     28,25 % au bac vs 15,15 % sur Parcoursup (-13,10 pts)
#   * 2025 : Général 50,35 % au bac vs 60,71 % sur Parcoursup (+10,36 pts)
#            Techno  20,59 % au bac vs 22,70 % sur Parcoursup (+2,11 pts)
#            Pro     29,06 % au bac vs 16,59 % sur Parcoursup (-12,47 pts)
#
# - Lille :
#   * 2024 : Général 52,48 % au bac vs 69,91 % sur Parcoursup (+17,42 pts)
#            Techno  19,92 % au bac vs 18,51 % sur Parcoursup (-1,40 pt)
#            Pro     27,60 % au bac vs 11,58 % sur Parcoursup (-16,02 pts)
#   * 2025 : Général 52,75 % au bac vs 69,60 % sur Parcoursup (+16,85 pts)
#            Techno  19,07 % au bac vs 18,18 % sur Parcoursup (-0,89 pt)
#            Pro     28,18 % au bac vs 12,23 % sur Parcoursup (-15,96 pts)
#
# -> En tenant compte de la mobilité : à Lille, on compte même plus de néo-bacheliers
#    généraux admis sur Parcoursup (24 986 en 2025) que de bacheliers généraux produits
#    par l'académie (22 045, soit un ratio de 113,34 %), traduisant une forte
#    attractivité entrante. À l'inverse, seuls ~30 à 37 % de l'équivalent du vivier de
#    bacheliers professionnels sont admis sur Parcoursup dans leur académie (insertion
#    professionnelle directe ou poursuites hors Parcoursup).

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
# Oui, avec un contraste entre capacité d'absorption (nettement supérieure à Lille) et
# taux de remplissage / sélectivité des vœux :
# - Réussite au bac : Lille devance Amiens (+1,37 pt en 2024 : 90,56 % vs 89,19 % ;
#   +1,41 pt en 2025 : 90,91 % vs 89,50 %).
# - Capacité d'absorption et mobilité :
#   * Ratio admis néo-bac / bacheliers produits : 85,08 % (2024) et 85,90 % (2025) à
#     Lille, contre 56,28 % et 57,99 % à Amiens.
#   * Même en isolant les admis issus de la même académie (`acc_aca_orig / bacheliers`),
#     le taux d'absorption locale atteint 63,50 % -> 65,84 % à Lille contre
#     43,41 % -> 45,66 % à Amiens (effet de densité d'offre universitaire à Lille et
#     mobilité sortante plus forte depuis Amiens vers Lille ou l'Île-de-France).
# - Dynamique d'accès sur Parcoursup :
#   * Lille reçoit plus de propositions dès l'ouverture de la PP (moyenne 41,15 % vs
#     34,65 % à Amiens en 2025) mais subit une pression plus forte (13,70 vs 11,65
#     vœux/place) et un taux de proposition par vœu légèrement moindre (42,17 % vs
#     45,26 % en 2025).
#   * Le taux de remplissage global est paradoxalement plus élevé à Amiens (89,95 %
#     vs 85,60 % en 2025), du fait d'une offre locale plus restreinte rapportée au vivier.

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
# Oui, la hiérarchie est conservée et même amplifiée dans les volumes d'admission, mais
# inversée sur le taux de transformation proposition -> acceptation :
# - Hiérarchie au bac (taux de réussite 2025) :
#   * Amiens : Général 95,56 % > Techno 88,59 % > Pro 81,16 % (écart G-P : +14,40 pts)
#   * Lille  : Général 96,72 % > Techno 90,87 % > Pro 81,76 % (écart G-P : +14,96 pts)
# - Répercussion sur Parcoursup (2025) :
#   1) Poids dans les néo-bacheliers admis (écart G-P encore plus marqué) :
#      Amiens : Général 60,71 % > Techno 22,70 % > Pro 16,59 % (écart G-P : +44,12 pts)
#      Lille  : Général 69,60 % > Techno 18,18 % > Pro 12,23 % (écart G-P : +57,37 pts)
#   2) Taux de classement en phase principale (`nb_cla_pp / nb_voe_pp`) :
#      Amiens : Général 88,15 % > Pro 82,87 % ~ Techno 82,35 %
#      Lille  : Général 83,70 % > Techno 76,33 % > Pro 74,86 %
#   3) Ratio admis Parcoursup / bacheliers de la voie (incluant mobilité entrante) :
#      Amiens : Général 69,92 % > Techno 63,93 % >> Pro 33,10 %
#      Lille  : Général 113,34 % > Techno 81,87 % >> Pro 37,26 %
#   4) Nuance sur le taux d'acceptation des propositions (`acc / prop_tot`, 2025) :
#      Les bacheliers professionnels acceptent davantage leurs propositions (24,74 % à
#      Amiens, 23,88 % à Lille) que les technologiques (20,88 % ; 19,04 %) et surtout
#      que les généraux (16,36 % ; 13,63 %), car ces derniers formulent nettement plus
#      de vœux et reçoivent plusieurs propositions simultanées.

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
