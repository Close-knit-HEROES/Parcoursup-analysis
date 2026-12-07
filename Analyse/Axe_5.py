# import des packages
import os
from dotenv import load_dotenv, find_dotenv
import snowflake.connector
import pandas as pd

# chargement des paramètres Snowflake
load_dotenv()

conn = snowflake.connector.connect(
    account="CQUEADP-IF55848",
    user="4C6FEF63@GMAIL.COM",
    authenticator="PROGRAMMATIC_ACCESS_TOKEN",
    token=os.environ["SNOWFLAKE_TOKEN"],
    warehouse="PARCOURSUP",
    database="PCS_DATA",
    schema="STAGING",
    enable_server_session_keep_alive_auto_detection=False,
)

# Liste des requêtes SQL
# ============================================================
# PROJET PARCOURSUP 2024 - 2025
# AXE 5 : DISPARITÉS SOCIALES ET DE GENRE
# Issue GitHub : #83
# Auteur : Emilie Farah
# ============================================================

# OBJECTIF :
# Identifier les éventuelles différences d'accès aux formations
# selon le sexe et le statut de boursier.

# Périmètre :
# Académies de Lille et d'Amiens
# Sessions 2024 et 2025


# ============================================================
# QUESTION 1
# Les filles et les garçons formulent-ils autant de voeux
# et se dirigent-ils vers les mêmes formations ?
# ============================================================

# 1A - Répartition du nombre de voeux selon le sexe

# Tables utilisées :
# effectif_general

# Requête :

repartition_voeux_sexe = """
SELECT
    eg.session,
    SUM(eg.voe_tot) AS total_des_voeux,
    SUM(eg.voe_tot_f) AS voeux_filles,
    SUM(eg.voe_tot - eg.voe_tot_f) AS voeux_garcons,
    ROUND(SUM(eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    ROUND(SUM(eg.voe_tot - eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_garcons
FROM effectif_general eg
GROUP BY eg.session
ORDER BY eg.session ASC;
"""

# Interprétation des résultats :
#
# Les filles représentent la majorité des voeux
# sur les deux années étudiées.
#
# Leur part passe de 56,55 % en 2024 à 57,04 % en 2025,
# soit une augmentation de 0,49 point de pourcentage.
#
# Le nombre de voeux augmente pour les deux sexes.
# La répartition reste relativement stable.

# Limites méthodologiques :
#
# Un candidat pouvant formuler plusieurs voeux,
# ces résultats ne permettent pas de comparer
# le nombre de voeux par candidat selon le sexe.
# ============================================================
# 1B - Répartition des voeux selon le sexe et la formation
# ============================================================

# Tables utilisées :
# effectif_general
# formation

# Requête :

voeux_par_formation = """
SELECT
    eg.session,
    SUM(eg.voe_tot) AS total_des_voeux,
    SUM(eg.voe_tot_f) AS voeux_filles,
    SUM(eg.voe_tot - eg.voe_tot_f) AS voeux_garcons,
    ROUND(SUM(eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    ROUND(SUM(eg.voe_tot - eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_garcons,
    f.lib_for_voe_ins
FROM effectif_general eg
JOIN formation f
ON eg.cod_aff_form = f.cod_aff_form
AND eg.session = f.session
GROUP BY eg.session, f.lib_for_voe_ins
ORDER BY eg.session ASC, total_des_voeux DESC;
"""


# Tris complémentaires utilisés pour comparer
# les formations les plus demandées selon le sexe :
#
# ORDER BY eg.session ASC, voeux_filles DESC;
# ORDER BY eg.session ASC, voeux_garcons DESC;
# ORDER BY eg.session DESC, voeux_filles DESC;
# ORDER BY eg.session DESC, voeux_garcons DESC;


# Interprétation des résultats :
#
# Les formations de santé occupent les deux premières
# places chez les filles comme chez les garçons
# en 2024 et en 2025.
#
# Cependant, des différences apparaissent dans les
# autres choix de formation.
#
# Les filles formulent davantage de voeux en psychologie,
# en droit et dans les sciences pour la santé.
#
# Les garçons sont davantage représentés dans les
# formations d'ingénieurs, scientifiques et sportives.
#
# Ces tendances restent relativement stables
# entre 2024 et 2025.
#
# En psychologie, la part des voeux féminins passe
# de 83,86 % à 84,38 %.
#
# En STAPS (portail), la part des voeux masculins
# passe de 67,37 % à 69,79 %.


# Limites méthodologiques :
#
# Le nombre de voeux dépend également de l'offre
# de formation. Ces résultats ne permettent pas
# d'expliquer les motivations des candidats.
# ============================================================
# QUESTION 2
# La proportion de filles parmi les admis correspond-elle
# à leur proportion parmi les candidats ?
# ============================================================

# Tables utilisées :
# effectif_general
# admis

# Requête :

proportion_filles_admises = """
SELECT
    eg.session,
    ROUND(SUM(eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(
        SUM((a.acc_pp + a.acc_pc) * a.pct_f) * 1.0
        / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2
    ) AS pct_filles_admises
FROM effectif_general eg
JOIN admis a
ON eg.cod_aff_form = a.cod_aff_form
AND eg.session = a.session
GROUP BY eg.session
ORDER BY eg.session ASC;
"""


# Interprétation des résultats :
#
# Les filles sont majoritaires parmi les admis
# en 2024 (54,94 %) et en 2025 (55,13 %).
#
# Cependant, leur représentation parmi les admis
# est inférieure à leur représentation parmi les voeux.
#
# Cet écart est de 1,61 point en 2024
# et de 1,91 point en 2025.
#
# Il augmente donc de 0,30 point.


# Limites méthodologiques :
#
# Ces résultats ne permettent pas de conclure
# à une discrimination ou à une différence
# de probabilité individuelle d'admission.
#
# La part des filles admises est une estimation
# obtenue par moyenne pondérée.


# Vérification de la qualité des données :
#
# Contrôle des valeurs NULL restant à effectuer.
# ============================================================
# QUESTION 3
# Observe-t-on des différences dans les taux de classement
# en phase principale entre les candidats boursiers et
# non-boursiers, à type de bac équivalent ?
# ============================================================

# Tables utilisées :
# effectif_phase_principale
# classement_etablissement

# Requête :

classement_boursiers = """
SELECT
    ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2)
        AS boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2)
        AS non_boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2)
        AS boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2)
        AS non_boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2)
        AS boursiers_bac_professionnel,
    ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2)
        AS non_boursiers_bac_professionnel
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
ON epp.cod_aff_form = ce.cod_aff_form
AND epp.session = ce.session;
"""


# Interprétation des résultats :
#
# Sur les années 2024 et 2025 cumulées, les candidats
# boursiers et non-boursiers du bac général présentent
# des taux de classement quasiment identiques
# (84,59 % contre 84,58 %).
#
# En revanche, les candidats boursiers présentent
# un taux de classement inférieur pour les deux autres
# types de bac.
#
# Bac technologique :
# 73,43 % contre 79,93 %, soit un écart de 6,50 points.
#
# Bac professionnel :
# 75,97 % contre 79,58 %, soit un écart de 3,61 points.
#
# L'écart le plus important concerne donc les candidats
# issus du bac technologique.
#
# Ces résultats ne permettent pas de conclure à une
# discrimination, car les formations demandées et
# les profils des candidats peuvent être différents.


# ============================================================
# VÉRIFICATION DE LA QUALITÉ DES DONNÉES
# ============================================================

# Les contrôles effectués ont permis de constater :
#
# Aucune valeur NULL dans les 12 colonnes utilisées.
# Aucun effectif négatif.
# Aucun effectif de boursiers supérieur à l'effectif
# total correspondant.
#
# Une seule ligne présente un effectif de candidats
# classés supérieur à celui des candidats.


# ============================================================
# IDENTIFICATION DE L'ANOMALIE
# ============================================================

# Code formation : 25331
# Session : 2024
# Académie : Amiens
# Formation : Licence - Arts plastiques -
# Parcours Histoire de l'Art et Archéologie.
#
# Bac technologique :
# 70 candidats pour 71 classés.
#
# Boursiers :
# 18 candidats pour 18 classés.
#
# Non-boursiers :
# 52 candidats pour 53 classés.
#
# Le taux de classement des non-boursiers atteint
# donc 101,92 %, ce qui constitue une incohérence
# pour cet indicateur.
#
# L'origine de cette anomalie reste à vérifier
# dans le fichier source.


# ============================================================
# ANALYSE DE SENSIBILITÉ
# ============================================================

# Afin de mesurer l'impact de cette anomalie,
# les six taux ont été recalculés en excluant
# temporairement la formation 25331 pour l'année 2024.
#
# Résultats avec / sans cette formation :
#
# Bac général :
# Boursiers     : 84,59 % / 84,58 %
# Non-boursiers : 84,58 % / 84,57 %
#
# Bac technologique :
# Boursiers     : 73,43 % / 73,42 %
# Non-boursiers : 79,93 % / 79,93 %
#
# Bac professionnel :
# Boursiers     : 75,97 % / 75,97 %
# Non-boursiers : 79,58 % / 79,57 %
#
# La variation maximale observée sur les taux arrondis
# est de 0,01 point de pourcentage.
#
# L'exclusion de cette formation ne remet donc pas
# en cause les conclusions globales de cette analyse.
#
# Les données sont provisoirement conservées en l'état
# dans la requête principale de la question 3,
# dans l'attente d'une vérification du fichier source
# et d'une décision collective de l'équipe.


# Limites méthodologiques :
#
# Cet indicateur mesure le taux de classement en phase
# principale et non le taux de proposition d'admission.
#
# Les résultats sont calculés à partir des effectifs
# cumulés par formation et non de candidats uniques.
#
# Les différences observées peuvent notamment être liées
# aux formations demandées et aux profils des candidats.
#
# Une comparaison à formations équivalentes est donc
# nécessaire pour approfondir ces résultats.
# ============================================================
# QUESTION 4
# À formations comparables, les candidats boursiers et
# non-boursiers présentent-ils les mêmes taux de classement
# en phase principale ?
# ============================================================

# Tables utilisées :
# effectif_phase_principale
# classement_etablissement
# formation

# Requête :

formations_comparables = """
WITH taux_classement AS (
SELECT
    f.cod_aff_form,
    f.lib_for_voe_ins,
    f.session,
    SUM(epp.nb_voe_pp_bg_brs) AS nb_boursiers_bg,
    SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs)
        AS nb_non_boursiers_bg,
    SUM(epp.nb_voe_pp_bt_brs) AS nb_boursiers_bt,
    SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs)
        AS nb_non_boursiers_bt,
    SUM(epp.nb_voe_pp_bp_brs) AS nb_boursiers_bp,
    SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs)
        AS nb_non_boursiers_bp,
    ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2)
        AS boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2)
        AS non_boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2)
        AS boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2)
        AS non_boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2)
        AS boursiers_bac_professionnel,
    ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2)
        AS non_boursiers_bac_professionnel
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
ON epp.cod_aff_form = ce.cod_aff_form
AND epp.session = ce.session
JOIN formation f
ON epp.cod_aff_form = f.cod_aff_form
AND epp.session = f.session
GROUP BY f.cod_aff_form, f.lib_for_voe_ins, f.session
)
SELECT *,
    CASE WHEN nb_boursiers_bg >= 10
         AND nb_non_boursiers_bg >= 10
         THEN boursiers_bac_general
              - non_boursiers_bac_general
    END AS ecart_bg,
    CASE WHEN nb_boursiers_bt >= 10
         AND nb_non_boursiers_bt >= 10
         THEN boursiers_bac_technologique
              - non_boursiers_bac_technologique
    END AS ecart_bt,
    CASE WHEN nb_boursiers_bp >= 10
         AND nb_non_boursiers_bp >= 10
         THEN boursiers_bac_professionnel
              - non_boursiers_bac_professionnel
    END AS ecart_bp
FROM taux_classement
WHERE NOT (cod_aff_form = '25331' AND session = 2024);
"""


# Interprétation des résultats :
#
# La comparaison est réalisée au sein de chaque
# formation et pour une même année et un même type de bac.
#
# Seules les catégories comportant au moins 10 candidats
# boursiers et 10 candidats non-boursiers sont retenues
# pour le calcul des écarts.
#
# Écarts moyens de taux de classement
# (résultats provisoires à confirmer par SQL) :
#
# Bac général       : -6,41 points.
# Bac technologique : -5,03 points.
# Bac professionnel : -2,29 points.
#
# Les premiers résultats indiquent que les boursiers
# présentent en moyenne des taux de classement inférieurs
# pour les trois types de bac.
#
# Chaque formation-session possède le même poids
# dans le calcul de l'écart moyen.
#
# La formation 25331 en 2024 est exclue temporairement
# en raison de l'anomalie précédemment identifiée.


# Limites méthodologiques :
#
# Le seuil de 10 candidats est un choix méthodologique.
#
# Ce seuil permet de limiter l'influence des très faibles
# effectifs, mais ne garantit pas la significativité
# statistique des écarts.
#
# Ces résultats ne permettent pas de conclure
# à une discrimination.


# Vérification complémentaire :
#
# Synthèse des écarts moyens à confirmer par SQL.
# ============================================================
# QUESTION 5
# Ces écarts varient-ils selon l'académie
# et entre 2024 et 2025 ?
# ============================================================

# 5A - Comparaison des écarts selon le statut de boursier

# Tables utilisées :
# effectif_phase_principale
# classement_etablissement
# localisation

# Requête :

ecarts_boursiers_academie = """
WITH taux_classement AS (
SELECT
    l.acad_mies,
    l.session,
    ROUND(SUM(ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2)
        AS boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0), 2)
        AS non_boursiers_bac_general,
    ROUND(SUM(ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2)
        AS boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0), 2)
        AS non_boursiers_bac_technologique,
    ROUND(SUM(ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2)
        AS boursiers_bac_professionnel,
    ROUND(SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0 /
        NULLIF(SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0), 2)
        AS non_boursiers_bac_professionnel
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
ON epp.cod_aff_form = ce.cod_aff_form
AND epp.session = ce.session
JOIN localisation l
ON epp.cod_aff_form = l.cod_aff_form
AND epp.session = l.session
WHERE NOT (
    epp.cod_aff_form = '25331'
    AND epp.session = 2024
)
GROUP BY l.acad_mies, l.session
)
SELECT *,
    ROUND(boursiers_bac_general
        - non_boursiers_bac_general, 2) AS ecart_bg,
    ROUND(boursiers_bac_technologique
        - non_boursiers_bac_technologique, 2) AS ecart_bt,
    ROUND(boursiers_bac_professionnel
        - non_boursiers_bac_professionnel, 2) AS ecart_bp
FROM taux_classement
ORDER BY acad_mies, session ASC;
"""


# Interprétation des résultats :
#
# Bac général :
#
# Les écarts de taux de classement entre boursiers et
# non-boursiers restent faibles dans les deux académies.
#
# Ils sont favorables aux boursiers à Amiens et légèrement
# défavorables aux boursiers à Lille.
#
# Bac technologique :
#
# Les écarts sont systématiquement défavorables aux boursiers
# dans les deux académies et pour les deux années.
#
# Ils sont plus importants à Lille qu'à Amiens.
#
# Bac professionnel :
#
# Les écarts sont défavorables aux boursiers dans les deux
# académies.
#
# A Lille, cet écart se creuse entre 2024 et 2025,
# passant de -1,43 à -4,92 points, soit une aggravation
# de 3,49 points de pourcentage.


# Analyse de sensibilité :
#
# La formation 25331 présentant une anomalie appartient
# à l'académie d'Amiens en 2024.
#
# Son exclusion temporaire entraîne une variation maximale
# de 0,07 point sur les taux de classement et de 0,03 point
# sur les écarts entre boursiers et non-boursiers.
#
# Cette exclusion ne modifie pas les conclusions générales.
#
# La requête ci-dessus conserve cette exclusion temporaire.
# La décision définitive reste à prendre avec l'équipe.


# Limites méthodologiques :
#
# Les résultats portent sur les taux de classement et non
# sur les taux de proposition ou d'admission.
#
# Les différences de formations demandées et d'effectifs
# doivent être prises en compte.
#
# Les résultats sont agrégés par académie et par année.
# Ils ne constituent pas une comparaison à formations
# équivalentes au sein de chaque académie.
#
# Ces écarts ne permettent pas de conclure à une discrimination.


# ============================================================
# 5B - Comparaison des écarts selon le sexe
# ============================================================

# Tables utilisées :
# effectif_general
# admis
# localisation

# Requête :

ecarts_sexe_academie = """
WITH taux_filles AS (
SELECT
    l.acad_mies,
    l.session,
    ROUND(SUM(eg.voe_tot_f) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2) AS pct_filles,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(
        SUM((a.acc_pp + a.acc_pc) * a.pct_f) * 1.0
        / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2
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
SELECT *,
    ROUND(pct_filles_admises - pct_filles, 2)
        AS ecart_filles
FROM taux_filles
ORDER BY acad_mies, session ASC;
"""


# Interprétation des résultats :
#
# Dans les deux académies et pour les deux années,
# la proportion de filles parmi les admis est inférieure
# à leur proportion parmi les voeux formulés.
#
# Académie d'Amiens :
#
# L'écart passe de -1,98 point en 2024 à -2,82 points
# en 2025, soit un creusement de 0,84 point.
#
# Académie de Lille :
#
# L'écart passe de -1,50 point en 2024 à -1,70 point
# en 2025, soit un creusement de 0,20 point.
#
# L'écart est donc plus important à Amiens qu'à Lille
# et augmente dans les deux académies entre 2024 et 2025.


# Limites méthodologiques :
#
# Les voeux ne correspondent pas à des candidats uniques.
#
# La proportion de filles parmi les admis est estimée
# à partir de pourcentages pondérés par les effectifs.
#
# Ces résultats ne représentent pas des taux individuels
# d'admission et ne permettent pas de conclure
# à une discrimination selon le sexe.


# Vérification de la qualité des données :
#
# Contrôle des valeurs NULL restant à effectuer.


# ============================================================
# CONCLUSION GÉNÉRALE
# ============================================================

# À compléter après les derniers contrôles.


# ============================================================
# LIMITES GÉNÉRALES DE L'ANALYSE
# ============================================================

# À compléter après les derniers contrôles.


# ============================================================
# CONTRÔLES RESTANT À EFFECTUER
# ============================================================

# Question 2 :
# Vérification des valeurs NULL.

# Question 3 :
# Confirmation de l'origine de l'anomalie 25331 en 2024.

# Question 4 :
# Calcul SQL des écarts moyens et des effectifs retenus.

# Question 5A :
# Harmonisation du traitement de l'anomalie avec l'équipe.

# Question 5B :
# Vérification des valeurs NULL.

# Finalisation de la conclusion générale.
# Finalisation des limites méthodologiques générales.
# Test des requêtes dans Snowflake.
# Enregistrement dans VS Code.
# Commit, push et pull request sur GitHub.


# ============================================================
# EXÉCUTION DES REQUÊTES SQL
# ============================================================

cur = conn.cursor()

try:

    # Question 1A
    cur.execute(repartition_voeux_sexe)
    df_1a = cur.fetch_pandas_all()

    # Question 1B
    cur.execute(voeux_par_formation)
    df_1b = cur.fetch_pandas_all()

    # Question 2
    cur.execute(proportion_filles_admises)
    df_2 = cur.fetch_pandas_all()

    # Question 3
    cur.execute(classement_boursiers)
    df_3 = cur.fetch_pandas_all()

    # Question 4
    cur.execute(formations_comparables)
    df_4 = cur.fetch_pandas_all()

    # Question 5A
    cur.execute(ecarts_boursiers_academie)
    df_5a = cur.fetch_pandas_all()

    # Question 5B
    cur.execute(ecarts_sexe_academie)
    df_5b = cur.fetch_pandas_all()

finally:
    cur.close()
    conn.close()


# ============================================================
# AFFICHAGE DES RÉSULTATS
# ============================================================

print("\nQUESTION 1A - Répartition des voeux selon le sexe")
print(df_1a.head())

print("\nQUESTION 1B - Répartition des voeux par formation")
print(df_1b.head())

print("\nQUESTION 2 - Proportion de filles parmi les admis")
print(df_2.head())

print("\nQUESTION 3 - Classement des boursiers et non-boursiers")
print(df_3.head())

print("\nQUESTION 4 - Comparaison à formations équivalentes")
print(df_4.head())

print("\nQUESTION 5A - Écarts sociaux par académie")
print(df_5a.head())

print("\nQUESTION 5B - Écarts de genre par académie")
print(df_5b.head())


# ============================================================
# FIN DU SCRIPT - AXE 5
# ============================================================